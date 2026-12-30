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


# Here serial will be in the form of 1.3.RZ8RB24HXNE instead of RZ8RB24HXNE Since ADB helpers only work with serials like RZ8RB24HXNE
# ----------------- ADB helpers -----------------
def adb_shell(serial, *args):
    return subprocess.run(
        ["adb", "-s", serial, "shell", *args],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)


def adb_run(serial, *args):
    return subprocess.run(["adb", "-s", serial, "shell", *args])


def adb_pull(serial, remote_path, local_path):
    return subprocess.run(
        ["adb", "-s", serial, "pull", remote_path, local_path],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)


def dump_ui(serial, remote_xml):
    out = adb_shell(serial, "uiautomator", "dump", "--compressed", remote_xml)
    if out.stderr.strip():
        print(f"[{serial}] uiautomator dump stderr: {out.stderr.strip()}")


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
        self.WAIT_DURATION = 50
        self.REMOTE_XML = f"/sdcard/{UI_XML_NAME}"
        self.PACKAGE_NAME = "org.zwanoo.android.speedtest"

    def get_connected_devices(self):
        out = subprocess.run(["adb", "devices"], capture_output=True, text=True).stdout
        lines = out.strip().split("\n")[1:]
        return [line.split()[0] for line in lines if "device" in line and "unauthorized" not in line]

    def launch_speedtest_app(self, serial):
        print(f"[{serial}] Launching Speedtest app...")
        #  adb -s J0AA002436J82910421 shell monkey -p org.zwanoo.android.speedtest -c android.intent.category.LAUNCHER 1
        adb_run(serial, "monkey", "-p", self.PACKAGE_NAME, "-c", "android.intent.category.LAUNCHER", "1")

        time.sleep(10)

    def tap_go_button(self, serial):
        try:
            size = adb_shell(serial, "wm", "size").stdout
            m = re.search(r'(\d+)\s*x\s*(\d+)', size)
            w, h = map(int, m.groups())

            # Tap coordinates based on screen size
            taps = [
                (int(w * 0.50), int(h * 0.42)),
                (int(w * 0.52), int(h * 0.44)),
                (int(w * 0.48), int(h * 0.40)),

                # Additional taps around the button
                # (350, 650),
                # (650, 350),
            ]
        except Exception:
            # Fallback tap coordinates (hardcoded)
            taps = [
                (530, 930), (360, 610), (540, 900), (580, 1000),
                (610, 360), (360, 610), (370, 675)]  # Tab Go button

        # Execute tap attempts
        for x, y in taps:
            adb_run(serial, "input", "tap", str(x), str(y))
            time.sleep(0.2)

    def stop_speedtest_app(self, serial):
        print(f"[{serial}] Stopping Speedtest app?")
        adb_run(serial, "am", "force-stop", self.PACKAGE_NAME)

    def dump_and_parse_results(self, serial, retries=6, delay=4):
        # local_dir = Path("adb_results")
        # local_dir.mkdir(exist_ok=True)
        local_xml = Path(f"{serial}_{UI_XML_NAME}")
        tokens = None
        for attempt in range(1, retries + 1):
            dump_ui(serial, self.REMOTE_XML)
            adb_pull(serial, self.REMOTE_XML, str(local_xml))

            if local_xml.exists() and local_xml.stat().st_size > 0:
                xml_text = local_xml.read_text(encoding="utf-8", errors="ignore")
                if attempt == 1:
                    tokens, _ = parse_visible_tokens_and_nodes(xml_text)
                    print(f"[{serial}] Preview tokens (attempt {attempt}):\n" + "\n".join(tokens[:40]) + "\n")
                res = parse_speedtest_from_xml(xml_text)

                # ? Accept as soon as download & upload are present
                if res.get("download_mbps") and res.get("upload_mbps"):
                    if res.get("ping_ms") is None and res.get("idle_ms"):
                        res["ping_ms"] = res["idle_ms"]
                    return res

            print(f"[{serial}] Results not ready (try {attempt}/{retries})?")
            print(tokens[:40] if tokens else "No tokens yet")
            time.sleep(delay)
        return None

    def detect_and_handle_error_popup(self, serial):
        """Detect Ookla 'Test failed to complete' error popup and tap OK if visible."""
        dump_ui(serial, self.REMOTE_XML)
        local_xml = Path(f"{serial}_{UI_XML_NAME}")
        adb_pull(serial, self.REMOTE_XML, str(local_xml))
        if not local_xml.exists():
            return False

        xml_text = local_xml.read_text(encoding="utf-8", errors="ignore")
        tokens, nodes = parse_visible_tokens_and_nodes(xml_text)
        if any("Test failed to complete" in t or "check your connection" in t for t in tokens):
            print(f"[{serial}] Detected Ookla connection error popup. Tapping OK...")
            for n in nodes:
                if n["text"].lower() == "ok" and n["bounds"]:
                    x = (n["bounds"][0] + n["bounds"][2]) // 2
                    y = (n["bounds"][1] + n["bounds"][3]) // 2
                    adb_run(serial, "input", "tap", str(x), str(y))
                    time.sleep(1)
                    return True
            # Fallback tap in bottom-center if 'OK' bounds not found
            size = adb_shell(serial, "wm", "size").stdout
            m = re.search(r'(\d+)\s*x\s*(\d+)', size)
            if m:
                w, h = map(int, m.groups())
                adb_run(serial, "input", "tap", str(w // 2), str(int(h * 0.8)))
                time.sleep(1)
            return True
        return False

    def run_speedtest_on_device(self, serial, ip, post_url):
        # reduce animations to help dumps
        for k in ("window_animation_scale", "transition_animation_scale", "animator_duration_scale"):
            adb_run(serial, "settings", "put", "global", k, "0")

        # Waiting a bit before launching app
        self.stop_speedtest_app(serial)
        self.launch_speedtest_app(serial)
        self.tap_go_button(serial)

        time.sleep(self.WAIT_DURATION)

        print(f"[{serial}] Reading results from UI")
        results = self.dump_and_parse_results(serial)

        if not (results and results.get("download_mbps") and results.get("upload_mbps")):
            results = self.dump_and_parse_results(serial)
            print(f"[{serial}] Falling back to Share Clipboard parse ")
            print(f"[{serial}] Reading results from UI")

        if not results:
            print(f"[{serial}] Could not parse results.")
            return None

        d = results.get("download_mbps") or "0.00"
        u = results.get("upload_mbps") or "0.00"
        p = results.get("ping_ms") or "0.00"
        il = results.get("idle_ms") or "N/A"
        dl = results.get("download_latency_ms") or "N/A"
        ul = results.get("upload_latency_ms") or "N/A"

        # Print exactly like desktop
        print(f" Download Speed     : {d} Mbps")
        print(f" Upload Speed       : {u} Mbps")
        print(f" Idle Latency       : {il} ms")
        print(f" Download Latency   : {dl} ms")
        print(f" Upload Latency     : {ul} ms")

        self.stop_speedtest_app(serial)

        payload = {
            "ip": ip,
            "hostname": None,
            "serial": serial,
            "download_mbps": d,
            "upload_mbps": u,
            "idle_ms": il,
            "download_latency_ms": dl,
            "upload_latency_ms": ul,
        }
        maybe_post(post_url, payload)
        return {"serial": serial, "download": d, "upload": u, "ping": p,
                "idle": il, "dlat": dl, "ulat": ul}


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
        devices = [s.strip() for s in args.adb_devices.split(',')] if args.adb_devices else android.get_connected_devices()
        if not devices:
            print("No connected ADB devices found.")
            return
        print(f"Found {len(devices)} device(s): {devices}")

        results = []
        with concurrent.futures.ThreadPoolExecutor() as ex:
            # TODO: since ip takes only one value, we are passing same ip to all android devices this needs to be fixed if we run for multiple devices at once
            for f in concurrent.futures.as_completed([ex.submit(android.run_speedtest_on_device, s, args.ip, args.post_url) for s in devices]):
                r = f.result()
                if r:
                    results.append(r)


if __name__ == "__main__":
    main()
