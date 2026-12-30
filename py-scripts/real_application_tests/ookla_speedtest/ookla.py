#!/usr/bin/env python3
import logging
import time
import csv
import tempfile
import argparse
import subprocess
import concurrent.futures
import re
import os
from pathlib import Path

try:
    import requests
except ImportError:
    requests = None


logger = logging.getLogger(__name__)
UI_XML_NAME = "speedtest_view.xml"


# ----------------- ADB helpers -----------------
def adb_shell(serial, *args):
    return subprocess.run(
        ["adb", "-s", serial, "shell", *args],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)


def adb_run(serial, *args):
    return subprocess.run(["adb", "-s", serial, "shell", *args])


def read_adb_ui_xml(serial):
    """Return only a complete hierarchy from this capture."""
    remote_xml = f"/sdcard/{UI_XML_NAME}"
    # UIAutomator can exit with status 0 on an idle timeout and leave the old file intact.
    clear = adb_shell(serial, "rm", "-f", remote_xml)
    if clear.returncode:
        logger.warning("[%s] Could not clear previous UI dump: %s", serial, clear.stderr.strip())
        return ""

    dump = adb_shell(serial, "uiautomator", "dump", "--compressed", remote_xml)
    message = (dump.stderr or dump.stdout).strip()
    if dump.returncode or "error:" in message.lower():
        logger.warning("[%s] UI capture failed: %s", serial, message)
        return ""

    result = adb_shell(serial, "cat", remote_xml)
    if result.returncode or not result.stdout.rstrip().endswith("</hierarchy>"):
        logger.warning("[%s] Missing or incomplete UI dump: %s", serial, result.stderr.strip())
        return ""
    return result.stdout


def read_android_ui_xml(serial):
    """Use UIAutomator2 if the shell command cannot capture a busy screen."""
    xml_text = read_adb_ui_xml(serial)
    if xml_text:
        return xml_text

    try:
        import uiautomator2
    except ImportError:
        logger.warning("[%s] uiautomator2 unavailable; will retry with ADB", serial)
        return ""

    logger.info("[%s] Retrying UI capture with uiautomator2", serial)
    device = None
    try:
        device = uiautomator2.connect(serial)
        return device.dump_hierarchy(compressed=True)
    except Exception as error:
        logger.warning("[%s] uiautomator2 capture failed: %s", serial, error)
        return ""
    finally:
        if device is not None:
            try:
                device.stop_uiautomator()
            except Exception as error:
                logger.warning("[%s] uiautomator2 cleanup failed: %s", serial, error)


# ----------------- Parsing helpers -----------------
def parse_visible_tokens_and_nodes(xml_text):
    tokens, nodes = [], []
    for node_match in re.finditer(r'<node[^>]+>', xml_text):
        node = node_match.group(0)
        text_match = re.search(r'text="([^"]*)"', node)
        description_match = re.search(r'content-desc="([^"]*)"', node)
        bounds_match = re.search(r'bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', node)
        node_text = (
            text_match.group(1) if text_match and text_match.group(1).strip()
            else description_match.group(1) if description_match and description_match.group(1).strip()
            else "")

        if node_text:
            normalized_text = (node_text.replace("\u202f", " ").replace("\xa0", " ").replace(",", ".").strip())
            tokens.append(normalized_text)
            bounds = tuple(map(int, bounds_match.groups())) if bounds_match else None
            nodes.append({"text": normalized_text, "bounds": bounds})
    return tokens, nodes


def extract_first_measurement(pattern, text):
    match = pattern.search(text)
    return match.group(1) if match else None


def parse_speedtest_from_xml(xml_text):
    tokens, _ = parse_visible_tokens_and_nodes(xml_text)

    speed_pattern = re.compile(r'(\d+(?:\.\d+)?)\s*(?:Mbps|Mb/s|megabits?\s+per\s+second)', re.I)
    latency_pattern = re.compile(r'(\d+(?:\.\d+)?)\s*(?:ms|milliseconds)', re.I)

    download_mbps = upload_mbps = ping_ms = None
    labeled_latency = re.compile(r"\b(idle|download|upload) (?:ping result|latency)\b[\s:=-]*" + latency_pattern.pattern)
    latencies = {}

    unlabeled_speeds = []
    for token in tokens:
        label = token.lower()
        # A single accessibility description can contain both speed labels.
        for part in re.split(r"(?=\b(?:download|upload)\b)", label):
            speed = extract_first_measurement(speed_pattern, part)
            if speed is None:
                continue
            if part.startswith("download"):
                download_mbps = download_mbps or speed
            elif part.startswith("upload"):
                upload_mbps = upload_mbps or speed
            else:
                unlabeled_speeds.append(speed)

        if ping_ms is None and ("ping" in label and "result" not in label):
            ping_ms = extract_first_measurement(latency_pattern, token)
        # Android may expose one combined description or a node per latency.
        for name, value in labeled_latency.findall(label):
            latencies.setdefault(name, value)

    # Use screen order only when both readings are unlabeled and unambiguous.
    if download_mbps is None and upload_mbps is None and len(unlabeled_speeds) == 2:
        download_mbps, upload_mbps = unlabeled_speeds

    return {
        "download_mbps": download_mbps,
        "upload_mbps": upload_mbps,
        "ping_ms": ping_ms or latencies.get("idle"),
        "idle_ms": latencies.get("idle"),
        "download_latency_ms": latencies.get("download"),
        "upload_latency_ms": latencies.get("upload"),
    }


# ----------------- Android runner -----------------
class SpeedtestAdb:
    def __init__(self):
        self.WAIT_DURATION = 35
        self.PACKAGE_NAME = "org.zwanoo.android.speedtest"

    def get_connected_devices(self):
        out = subprocess.run(["adb", "devices"], capture_output=True, text=True).stdout
        lines = out.strip().split("\n")[1:]
        return [line.split()[0] for line in lines if "device" in line and "unauthorized" not in line]

    def launch_speedtest_app(self, serial):
        logger.info("[%s] Launching Speedtest app...", serial)
        adb_run(serial, "monkey", "-p", self.PACKAGE_NAME, "-c", "android.intent.category.LAUNCHER", "1")

        time.sleep(10)

    def tap_go_button(self, serial):
        xml_text = read_android_ui_xml(serial)
        _, nodes = parse_visible_tokens_and_nodes(xml_text)
        for node in nodes:
            if node["text"].lower() in ("start a speedtest", "go") and node["bounds"]:
                self.tap_center(serial, node["bounds"])
                return

        # Older versions may not expose an accessibility label for GO.
        size = adb_shell(serial, "wm", "size").stdout
        match = re.search(r"(\d+)\s*x\s*(\d+)", size)
        if not match:
            raise RuntimeError(f"[{serial}] Cannot locate GO or determine screen size")
        width, height = map(int, match.groups())
        logger.warning("[%s] GO label unavailable, using screen position", serial)
        adb_run(serial, "input", "tap", str(width // 2), str(int(height * 0.42)))

    @staticmethod
    def tap_center(serial, bounds):
        left, top, right, bottom = bounds
        adb_run(serial, "input", "tap", str((left + right) // 2), str((top + bottom) // 2))

    def stop_speedtest_app(self, serial):
        logger.info("[%s] Stopping Speedtest app.", serial)
        adb_run(serial, "am", "force-stop", self.PACKAGE_NAME)

    def dump_and_parse_results(self, serial, deadline, delay=4):
        """Read both speeds or signal a retry when Ookla reports a connection failure."""
        attempt = 0
        while time.monotonic() < deadline:
            attempt += 1
            xml_text = read_android_ui_xml(serial)
            if xml_text:
                if self.detect_and_handle_error_popup(serial, xml_text):
                    return None
                measurements = parse_speedtest_from_xml(xml_text)
                if measurements["download_mbps"] is not None and measurements["upload_mbps"] is not None:
                    return measurements
                logger.info("[%s] Capture %d: waiting for both speeds (download=%s, upload=%s)",
                            serial, attempt, measurements["download_mbps"], measurements["upload_mbps"])
            else:
                logger.info("[%s] Capture %d failed, retrying the same test", serial, attempt)
            time.sleep(delay)
        raise TimeoutError(f"[{serial}] Missing download or upload before the deadline")

    def detect_and_handle_error_popup(self, serial, xml_text):
        """Dismiss the Speedtest connection error if its OK button is visible."""
        if "test failed to complete" not in xml_text.lower() and "check your connection" not in xml_text.lower():
            return False
        logger.warning("[%s] Ookla reported a connection error", serial)
        _, nodes = parse_visible_tokens_and_nodes(xml_text)
        for node in nodes:
            if node["text"].lower() == "ok" and node["bounds"]:
                self.tap_center(serial, node["bounds"])
                break
        return True

    def run_speedtest_on_device(self, serial, ip, post_url):
        # reduce animations to help dumps
        for animation_setting in ("window_animation_scale", "transition_animation_scale", "animator_duration_scale"):
            adb_run(serial, "settings", "put", "global", animation_setting, "0")

        # Leave time for cleanup and the POST before the controller stops the endpoint.
        deadline = time.monotonic() + 180
        try:
            for attempt in range(2):
                self.stop_speedtest_app(serial)
                self.launch_speedtest_app(serial)
                self.tap_go_button(serial)
                time.sleep(self.WAIT_DURATION)
                results = self.dump_and_parse_results(serial, deadline)
                if results is not None:
                    break
                if attempt or deadline - time.monotonic() < self.WAIT_DURATION + 15:
                    raise RuntimeError(f"[{serial}] Ookla could not complete the test")
                logger.info("[%s] Retrying Speedtest after connection error", serial)
        finally:
            self.stop_speedtest_app(serial)

        download_mbps = results["download_mbps"]
        upload_mbps = results["upload_mbps"]
        ping_ms = results.get("ping_ms") or "N/A"
        idle_latency_ms = results.get("idle_ms") or "N/A"
        download_latency_ms = results.get("download_latency_ms") or "N/A"
        upload_latency_ms = results.get("upload_latency_ms") or "N/A"

        # Print exactly like desktop
        print(f" Download Speed     : {download_mbps} Mbps")
        print(f" Upload Speed       : {upload_mbps} Mbps")
        print(f" Idle Latency       : {idle_latency_ms} ms")
        print(f" Download Latency   : {download_latency_ms} ms")
        print(f" Upload Latency     : {upload_latency_ms} ms")

        payload = {
            "ip": ip,
            "hostname": None,
            "serial": serial,
            "download_mbps": download_mbps,
            "upload_mbps": upload_mbps,
            "idle_ms": idle_latency_ms,
            "download_latency_ms": download_latency_ms,
            "upload_latency_ms": upload_latency_ms,
        }
        maybe_post(post_url, payload)
        return {"serial": serial, "download": download_mbps, "upload": upload_mbps, "ping": ping_ms,
                "idle": idle_latency_ms, "dlat": download_latency_ms, "ulat": upload_latency_ms}


# ----------------- Desktop Selenium -----------------
GO_BUTTON_SELECTOR = "button[aria-label^='start speed test']"
RESULT_XPATHS = (
    "//p[starts-with(normalize-space(), 'Download ')]/following-sibling::h3[1]",
    "//p[starts-with(normalize-space(), 'Upload ')]/following-sibling::h3[1]",
    "//*[@aria-label='Idle Latency']/following-sibling::span[1]",
    "//*[@aria-label='Download Latency']/following-sibling::span[1]",
    "//*[@aria-label='Upload Latency']/following-sibling::span[1]",
)


def click_go_if_unobstructed(browser):
    """Click GO only when the button or a child occupies its center."""
    from selenium.webdriver.common.by import By

    # Consent or a layout change can replace GO or leave it under the header.
    button = browser.find_element(By.CSS_SELECTOR, GO_BUTTON_SELECTOR)
    if not button.is_displayed() or not button.is_enabled():
        return False
    is_unobstructed = browser.execute_script("""
        const button = arguments[0];
        button.scrollIntoView({block: 'center', inline: 'center', behavior: 'instant'});
        const bounds = button.getBoundingClientRect();
        const centerElement = document.elementFromPoint(
            bounds.left + bounds.width / 2, bounds.top + bounds.height / 2
        );
        return centerElement !== null && button.contains(centerElement);
    """, button)
    if not is_unobstructed:
        return False
    button.click()
    return True


def read_browser_results(browser):
    """Return normalized measurements or None while any field is missing."""
    from selenium.common.exceptions import NoSuchElementException, StaleElementReferenceException
    from selenium.webdriver.common.by import By

    try:
        measurements = tuple(
            browser.find_element(By.XPATH, path).text.strip().replace(",", ".")
            for path in RESULT_XPATHS
        )
    except (NoSuchElementException, StaleElementReferenceException):
        return None
    if not all(re.fullmatch(r"[0-9]+(?:\.[0-9]+)?", value) for value in measurements):
        return None
    return measurements


def wait_for_stable_results(browser, timeout=90, poll_interval=2):
    """Wait for two consecutive, identical sets of numeric measurements."""
    from selenium.common.exceptions import TimeoutException

    deadline = time.monotonic() + timeout
    previous_reading = None
    while True:
        current_reading = read_browser_results(browser)
        if current_reading is not None and current_reading == previous_reading:
            return current_reading
        previous_reading = current_reading
        remaining_seconds = deadline - time.monotonic()
        if remaining_seconds <= 0:
            raise TimeoutException("Speedtest measurements did not stabilize")
        time.sleep(min(poll_interval, remaining_seconds))


def speed_test_by_ookla():
    from selenium import webdriver
    from selenium.common.exceptions import (
        ElementClickInterceptedException,
        StaleElementReferenceException,
        TimeoutException,
    )
    from selenium.webdriver.common.by import By
    from selenium.webdriver.chrome.options import Options
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC

    chrome_options = Options()
    chrome_preferences = {
        "profile.managed_default_content_settings.notifications": 1,
        "profile.managed_default_content_settings.geolocation": 1,
        "profile.managed_default_content_settings.media_stream": 1,
    }
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--disable-notifications")
    chrome_options.add_experimental_option("prefs", chrome_preferences)
    chrome_options.add_argument("--disable-blink-features=AutomationControlled")
    chrome_options.add_argument("--new-window")
    chrome_options.add_argument("--start-maximized")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--disable-extensions")
    chrome_options.add_argument("--disable-infobars")

    # ChromeDriver owns the temporary profile and removes it on quit.
    driver = webdriver.Chrome(options=chrome_options)
    go_locator = (By.CSS_SELECTOR, GO_BUTTON_SELECTOR)

    try:
        driver.get("https://www.speedtest.net/")
        try:
            consent_button = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable((By.ID, "onetrust-accept-btn-handler"))
            )
            try:
                consent_button.click()
            except ElementClickInterceptedException:
                driver.execute_script("arguments[0].click();", consent_button)
            WebDriverWait(driver, 10).until(
                EC.invisibility_of_element_located((By.ID, "onetrust-banner-sdk"))
            )
        except (TimeoutException, StaleElementReferenceException):
            logger.info("Cookie banner absent or changed")

        WebDriverWait(driver, 60).until(EC.element_to_be_clickable(go_locator))
        try:
            WebDriverWait(driver, 10, ignored_exceptions=(
                StaleElementReferenceException, ElementClickInterceptedException
            )).until(click_go_if_unobstructed)
        except TimeoutException:
            logger.info("GO remained obstructed; using DOM click.")
            button = WebDriverWait(driver, 10).until(EC.element_to_be_clickable(go_locator))
            driver.execute_script("arguments[0].click();", button)

        logger.info("Speedtest started; waiting for stable result values.")
        measurements = wait_for_stable_results(driver)
        for label, value, unit in zip(
            ("Download Speed", "Upload Speed", "Idle Latency", "Download Latency", "Upload Latency"),
            measurements, ("Mbps", "Mbps", "ms", "ms", "ms")
        ):
            logger.info("%s: %s %s", label, value, unit)
        return measurements
    except Exception:
        # The deployment folder may be read-only on managed laptops.
        try:
            diagnostics_dir = Path(tempfile.mkdtemp(prefix="ookla_diagnostics_"))
            logger.error("Speedtest failed at %s. Diagnostics: %s", driver.current_url, diagnostics_dir)
            driver.save_screenshot(str(diagnostics_dir / "speedtest.png"))
            (diagnostics_dir / "speedtest.html").write_text(driver.page_source, encoding="utf-8")
        except Exception as error:
            logger.warning("Could not save browser diagnostics: %s", error)
        raise
    finally:
        driver.quit()


# ----------------- speedtest-cli -----------------
def speed_test_using_cli():
    try:
        result = subprocess.run(
            ["speedtest-cli", "--csv"],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True)
        fields = next(csv.reader([result.stdout.strip()]))
        # speedtest-cli CSV columns 5–7 are ping (ms), download and upload (bit/s).
        ping_text, download_bps, upload_bps = fields[5:8]
        download_mbps = float(download_bps) / 1_000_000
        upload_mbps = float(upload_bps) / 1_000_000
        ping_ms = float(ping_text)
        print(f"\nDownload: {download_mbps:.2f} Mbps")
        print(f"Upload  : {upload_mbps:.2f} Mbps")
        print(f"Ping    : {ping_ms:.2f} ms")
        return f"{download_mbps:.2f}", f"{upload_mbps:.2f}", f"{ping_ms:.2f}"
    except subprocess.CalledProcessError as e:
        logger.error("Error running speedtest-cli: %s", e.stderr)
        raise


# ----------------- main -----------------
def parse_args():
    parser = argparse.ArgumentParser(description='Speed Test')
    parser.add_argument('--type', choices=['cli', 'ookla', 'adb'], default='ookla')
    parser.add_argument('--adb_devices', help='Comma-separated ADB serials (default: all connected)')
    parser.add_argument('--ip', help='Device IP address to include in the results')
    parser.add_argument('--post_url', help='Optional: POST results JSON to this URL')
    return parser.parse_args()


def maybe_post(post_url, payload):
    if not post_url:
        return
    if requests is None:
        raise RuntimeError("Install requests to submit Speedtest results with --post_url")
    response = requests.post(post_url, json=payload, timeout=5)
    response.raise_for_status()
    logger.info("Submitted Speedtest results for %s (HTTP %s)", payload.get("ip"), response.status_code)


def main():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
    args = parse_args()
    if args.type != 'adb':
        if args.type == 'ookla':
            (download_mbps, upload_mbps, idle_latency_ms,
             download_latency_ms, upload_latency_ms) = speed_test_by_ookla()
        else:
            download_mbps, upload_mbps, ping_ms = speed_test_using_cli()
            idle_latency_ms = ping_ms
            download_latency_ms = upload_latency_ms = "N/A"

        payload = {
            "ip": args.ip,
            "hostname": os.environ.get("COMPUTERNAME") or os.popen("hostname").read().strip(),
            "serial": None,
            "download_mbps": str(download_mbps),
            "upload_mbps": str(upload_mbps),
            "idle_ms": str(idle_latency_ms).replace(" ms", ""),
            "download_latency_ms": str(download_latency_ms).replace(" ms", ""),
            "upload_latency_ms": str(upload_latency_ms).replace(" ms", ""),
        }
        maybe_post(args.post_url, payload)
        return

    else:
        android = SpeedtestAdb()
        devices = (
            [serial.strip() for serial in args.adb_devices.split(',')]
            if args.adb_devices else android.get_connected_devices()
        )
        if not devices:
            logger.error("No connected ADB devices found.")
            return
        logger.info("Found %d device(s): %s", len(devices), devices)

        with concurrent.futures.ThreadPoolExecutor() as executor:
            tasks = [
                executor.submit(android.run_speedtest_on_device, serial, args.ip, args.post_url)
                for serial in devices
            ]
            for task in concurrent.futures.as_completed(tasks):
                task.result()  # Propagate errors from the device worker.


if __name__ == "__main__":
    main()
