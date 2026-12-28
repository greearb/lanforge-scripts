#!/usr/bin/env python3
from ppadb.client import Client as AdbClient
import uiautomator2 as u2
import xml.etree.ElementTree as ET
import re
import time
from datetime import datetime
import argparse
from concurrent.futures import ThreadPoolExecutor
import requests
import json
import logging
import pytesseract
import cv2
import subprocess
import os
from pathlib import Path

LOG_FILE_PATH = os.path.abspath("youtube_test.log")
XML_OUTPUT_DIR = Path(__file__).resolve().parent

logging.basicConfig(
    filename=LOG_FILE_PATH,
    filemode='w',
    level=logging.INFO,
    format='%(asctime)s %(levelname)-8s [%(threadName)s] %(message)s'
)
logger = logging.getLogger(__name__)

AUTO_SCREEN_RESOLUTION_HEIGHTS = (144, 240, 360, 480, 720, 1080, 1440, 2160)


class Adb:
    def __init__(self, host="127.0.0.1", port=5037, upstream_port=None):
        """Initialize ADB clients and per-device test state."""
        self.host = host
        self.port = port
        self.client = AdbClient(host=self.host, port=self.port)
        self.devices = {}
        self.adb_serials = {}
        self.u2_sessions = {}
        self.stats = {}
        self.optimal_resolutions = {}
        self.auto_screen_resolutions = {}
        self.upstream_port = upstream_port
        self.test_serials = []
        self.stop_signal = False

    def save_ui_xml(self, serial, stage, xml_content=None):
        """Save the latest failed UI for a device."""
        safe_serial = re.sub(r"[^A-Za-z0-9_.-]+", "_", str(serial))
        output_path = XML_OUTPUT_DIR / f"stats_for_nerds_{safe_serial}.xml"

        try:
            if xml_content is None:
                xml_content = self.u2_sessions[serial].dump_hierarchy(
                    compressed=False
                )
            output_path.write_text(xml_content, encoding="utf-8")
            logger.info(
                "[%s] Saved %s UI XML: %s", serial, stage, output_path
            )
            return output_path
        except Exception:
            logger.exception(
                "[%s] Failed to save diagnostic UI XML for stage %s",
                serial,
                stage,
            )
            return None

    def upload_test_log(self):
        """Upload one combined log for all Android devices in this test."""
        for handler in logging.getLogger().handlers:
            handler.flush()
        try:
            with open(LOG_FILE_PATH, "rb") as log_file:
                response = requests.post(
                    f"http://{self.upstream_port}:5002/upload_youtube_log",
                    data={"device_name": "android", "device_type": "android"},
                    files={"log_file": ("youtube_test.log", log_file, "text/plain")},
                    timeout=30,
                )
            if response.status_code != 200:
                logger.error(
                    "Failed to upload Android YouTube log: "
                    "HTTP %s",
                    response.status_code,
                )
        except Exception as exc:
            logger.error("Failed to upload Android YouTube log: %s", exc)

    def get_devices(self):
        """Return list of connected ADB serials without side-effects."""
        devices = self.client.devices()
        return [d.serial for d in devices]

    def connect_devices(self):
        """Connect to devices and create uiautomator2 sessions."""
        connected_serials = []
        for serial in self.test_serials:
            try:
                device = self.client.device(serial)
                self.devices[serial] = device
                self.adb_serials[serial] = serial
                self.u2_sessions[serial] = u2.connect(serial)
                connected_serials.append(serial)
                logger.info("[%s] Device connected", serial)
            except Exception:
                logger.exception("[%s] Device connection failed", serial)
                self.devices.pop(serial, None)
                self.adb_serials.pop(serial, None)
                self.u2_sessions.pop(serial, None)
        return connected_serials

    def execute_cmd(self, device_serial, cmd):
        """Run an ADB shell command on the selected device."""
        return self.devices[device_serial].shell(cmd)

    def execute_tap(self, device_serial, x, y):
        """Tap the specified screen coordinates on a device."""
        self.devices[device_serial].input_tap(x, y)

    def execute_keyevent(self, device_serial, key_code):
        """Send an Android key event to a device."""
        self.devices[device_serial].input_keyevent(key_code)

    def open_interop_app(self, serial):
        """Open the Interop app and enter its test room."""
        d = self.u2_sessions[serial]
        d.app_start("com.candela.wecan")
        count = 0
        while "com.candela.wecan:id/enter_button" not in d.dump_hierarchy():
            time.sleep(1)
            logger.debug("[%s] Waiting for Interop app", d.serial)
            count += 1
            if count > 15:
                raise Exception(
                    f"? Interop app did not load in time for device {d.serial}"
                )
        enter_test_room = d(resourceId="com.candela.wecan:id/enter_button")
        if enter_test_room.wait(timeout=10):
            enter_test_room.click()
        else:
            raise Exception(
                f"Enter button not found in Interop app for device {d.serial}"
            )
        logger.info("[%s] Interop app opened", d.serial)

    def enable_stats_for_nerds(self, serial, try_loop_video=True):
        """
        Enable "Stats for nerds" in YouTube player on the given device.

        Opens the player menu and attempts to locate the option using
        multiple paths (direct, More, Settings, Advanced) with scrolling
        and regex-based matching for robustness across UI variations.

        Args:
            serial (str): Device serial number.
            try_loop_video (bool): Attempt to enable looping in the More menu.

        Returns:
            bool: True if enabled successfully, else False.
        """
        d = self.u2_sessions[serial]
        sheet = d(resourceId="com.google.android.youtube:id/design_bottom_sheet")

        def stats_panel_visible():
            """Return whether the Stats for nerds overlay is currently visible."""
            try:
                root = ET.fromstring(d.dump_hierarchy(compressed=True))
                text = " ".join(
                    node.attrib.get("text", "") for node in root.iter("node")
                )
                return "Video format:" in text and "Dropped frames:" in text
            except Exception:
                return False

        def scroll_player_menu():
            """Scroll inside the YouTube sheet, including in landscape."""
            menu_list = sheet.child(scrollable=True)
            if menu_list.exists:
                menu_list.swipe("up", steps=20)
            elif sheet.exists:
                sheet.swipe("up", steps=20)
            else:
                d.swipe_ext("up", scale=0.5)

        def find_and_click_stats(allow_scroll=True):
            """Find and select Stats for nerds."""
            attempts = 6 if allow_scroll else 1
            label = r"(?i)^\s*stats\s+for\s+nerds\s*$"
            stats_row = d(descriptionMatches=label, clickable=True)
            stats_text = d(textMatches=label)
            for attempt in range(attempts):
                if stats_panel_visible():
                    return True
                # After a swipe, give the newly visible row time to attach.
                clicked = stats_row.click_exists(timeout=0.4 if attempt else 0)
                if not clicked:
                    clicked = stats_text.click_exists(timeout=0)
                if clicked:
                    for _ in range(6):
                        if stats_panel_visible():
                            return True
                        time.sleep(0.5)
                    return False

                # Scroll only inside submenus.
                if allow_scroll and attempt < attempts - 1:
                    scroll_player_menu()

            return False

        if stats_panel_visible():
            logger.info("[%s] Stats for nerds already enabled", serial)
            return True

        def enable_loop_video():
            """Return whether a tap on Loop video was attempted."""
            loop_label = r"(?i)^\s*loop\s+video\b"
            tapped = False
            try:
                for state in ("on", "off"):
                    loop_row = d(
                        descriptionMatches=loop_label + rf".*\bis\s+{state}\s*$",
                        clickable=True,
                    )
                    if loop_row.exists:
                        if state == "off":
                            tapped = True
                            loop_row.click()
                        return tapped

                # Some versions expose the state as a native checkable control.
                loop_switch = d(descriptionMatches=loop_label + ".*", checkable=True)
                if not loop_switch.exists:
                    loop_switch = d(textMatches=loop_label + r"\s*$", checkable=True)
                if loop_switch.exists:
                    if not loop_switch.info["checked"]:
                        tapped = True
                        loop_switch.click()
                    return tapped

                logger.warning("[%s] Loop video switch or its state not found", serial)
            except Exception:
                logger.exception("[%s] Could not enable Loop video", serial)
            return tapped

        # Step 1: Make sure player controls are visible
        overflow = d(resourceId="com.google.android.youtube:id/player_overflow_button")
        for _ in range(2):
            if overflow.exists:
                break
            d.click(0.5, 0.5)
            if overflow.wait(timeout=0.5):
                break

        settings_icon = d(descriptionMatches="(?i).*settings.*")

        if overflow.exists:
            overflow.click()
        elif settings_icon.exists:
            logger.debug("[%s] Opening player settings", serial)
            settings_icon.click()
        else:
            logger.warning("[%s] Player menu button not found", serial)
            self.save_ui_xml(serial, "player_menu_button_not_found")
            return False

        # Check both options on each screen before scrolling the player menu.
        max_menu_swipes = 3
        for attempt in range(max_menu_swipes + 1):
            if find_and_click_stats(allow_scroll=False):
                logger.info("[%s] Stats for nerds enabled (direct path)", serial)
                return True

            more_btn = d(textMatches=r"(?i)^\s*more\s*$")
            if not more_btn.exists:
                # Avoid matching "More options".
                more_btn = d(descriptionMatches=r"(?i)^\s*more\s*$")
            if more_btn.exists:
                break
            if attempt < max_menu_swipes:
                logger.debug("[%s] Scrolling player menu for More", serial)
                scroll_player_menu()
                time.sleep(0.4)

        if more_btn.exists:
            more_btn.click()
            # Confirm that the submenu opened.
            if more_btn.wait_gone(timeout=3):
                loop_tapped = try_loop_video and enable_loop_video()
                if loop_tapped and sheet.wait_gone(timeout=1):
                    logger.info("[%s] Loop video closed More; reopening for Stats for nerds", serial)
                    return self.enable_stats_for_nerds(serial, try_loop_video=False)
                if find_and_click_stats(allow_scroll=True):
                    logger.info("[%s] Stats for nerds enabled (More path)", serial)
                    return True
                if loop_tapped:
                    logger.info("[%s] Reopening player menu to find Stats for nerds after Loop video", serial)
                    return self.enable_stats_for_nerds(serial, try_loop_video=False)
            else:
                logger.warning("[%s] More menu did not open", serial)

        # Step 4: Try clicking "Settings"
        settings_btn = d(textMatches="(?i).*settings.*")
        if settings_btn.exists:
            settings_btn.click()
            time.sleep(1)

            if find_and_click_stats(allow_scroll=True):
                logger.info("[%s] Stats for nerds enabled (Settings path)", serial)
                return True

        # Step 5: Try clicking "Advanced"
        advanced_btn = d(textMatches="(?i).*advanced.*")
        if advanced_btn.exists:
            advanced_btn.click()
            time.sleep(1)

            if find_and_click_stats(allow_scroll=True):
                logger.info("[%s] Stats for nerds enabled (Advanced path)", serial)
                return True

        logger.warning("[%s] Stats for nerds option not found", serial)
        self.save_ui_xml(serial, "option_not_found")
        return False

    def wait_for_video_ui(self, serial, timeout=120):
        """Advance through the pre-roll ad sequence and wait for the player."""
        d = self.u2_sessions[serial]
        deadline = time.monotonic() + timeout
        youtube_id = "com.google.android.youtube:id/"
        skip_label = r"(?i)^skip(?:\s+ads?)?$"
        next_label = r"(?i)^next(?:\s+ad)?(?:\s*[›❯»>⏭▶]\ufe0f?)?$"
        skip_controls = (
            d(resourceIdMatches=youtube_id + r"(?:modern_)?skip_ad_button(?:_container)?"),
            d(textMatches=skip_label),
            d(descriptionMatches=skip_label),
        )
        next_controls = (
            d(resourceId=youtube_id + "ad_next_button"),
            d(textMatches=next_label),
            d(descriptionMatches=next_label),
            d(textMatches=r"^[›❯»>⏭▶]\ufe0f?$", clickable=True),
        )
        ad_label = r"(?i)^(?:ad(?:\s+\d+\s+of\s+\d+)?|sponsored)(?:\s*[·•].*)?$"
        ad_markers = (
            d(textMatches=ad_label),
            d(descriptionMatches=ad_label),
            d(textMatches=r"(?i)^visit advertiser$"),
        )
        overflow = d(resourceId=youtube_id + "player_overflow_button")
        ready_samples = 0

        while time.monotonic() < deadline:
            if self.check_stop_signal():
                logger.info("[%s] Stop requested while waiting for video UI", serial)
                return False

            ad_playing = any(marker.exists for marker in ad_markers)
            # The regular player also has a Next control.
            controls = skip_controls + next_controls if ad_playing else skip_controls
            for control in controls:
                if control.click_exists(timeout=0):
                    logger.info("[%s] Clicked ad advance control: %s", serial, control.selector)
                    ready_samples = 0
                    break
            else:
                if not ad_playing and overflow.exists:
                    # Require a stable player across brief gaps between ads.
                    ready_samples += 1
                    if ready_samples >= 3:
                        logger.info("[%s] Video UI ready", serial)
                        return True
                else:
                    ready_samples = 0

            time.sleep(1)

        logger.warning("[%s] Timed out waiting for video UI", serial)
        self.save_ui_xml(serial, "video_ui_timeout")
        return False

    def send_stats_to_server(self, device_serial, stats):
        """Send one device's newly collected statistics to the report server."""
        url = f"http://{self.upstream_port}:5002/youtube_stats"
        headers = {"Content-Type": "application/json"}
        try:
            response = requests.post(
                url,
                headers=headers,
                data=json.dumps({device_serial: stats}),
            )
            if response.status_code == 200:
                logger.debug("[%s] Stats uploaded successfully", device_serial)
            else:
                logger.warning(
                    "[%s] Stats upload failed: HTTP %s",
                    device_serial,
                    response.status_code,
                )
        except Exception as e:
            logger.warning("[%s] Stats upload error: %s", device_serial, e)

    def fetch_stats_for_nerds(self, device_serial):
        """Read and parse YouTube Stats for nerds for one device."""
        # Get the UI dump directly via uiautomator2
        d = self.u2_sessions[device_serial]
        xml_content = d.dump_hierarchy(compressed=True)

        # Parse XML
        try:
            root = ET.fromstring(xml_content)
        except ET.ParseError:
            self.save_ui_xml(device_serial, "xml_parse_failed", xml_content)
            raise

        raw_stats = ""
        for node in root.iter("node"):
            text = node.attrib.get("text", "")
            if text:
                raw_stats += text + " "

        stats = {}
        patterns = {
            "Device Serial": r"Device:\s*(.*?)\s*CPN:",
            "video_format": r"Video format:\s*(.*?)\s*Audio format:",
            "audio_format": r"Audio format:\s*(.*?)\s*Volume/Normalized:",
            "Bandwidth (Mbps)": r"Bandwidth:\s*([0-9.]+)\s*(kbps|mbps)",
            "readahead (s)": r"Readahead:\s*([0-9.]+)\s*s",
            "viewport": r"Viewport:\s*(.*?)\s*Dropped frames:",
            "dropped_frames": r"Dropped frames:\s*([0-9]+)\s*/\s*([0-9]+)",
        }

        for key, pattern in patterns.items():
            match = re.search(pattern, raw_stats, re.IGNORECASE | re.DOTALL)
            if match:
                if key == "dropped_frames":
                    stats["DroppedFrames"] = int(match.group(1))
                    stats["TotalFrames"] = int(match.group(2))

                elif key == "Bandwidth (Mbps)":
                    value = float(match.group(1))
                    unit = match.group(2).lower()
                    if unit == "kbps":
                        value /= 1000  # normalize to mbps
                    stats[key] = round(value, 2)

                elif key == "readahead (s)":
                    stats["BufferHealth"] = float(match.group(1))

                elif key == "viewport":
                    value = match.group(1).strip()
                    stats["Viewport"] = value

                else:
                    value = match.group(1).strip()
                    # Clean extras
                    if key == "video_format":
                        value = re.sub(r"\[.*?\]", "", value).strip()
                        stats["CurrentRes"] = value
                    if key == "volume_normalized":
                        value = re.sub(r"\[Copy debug info\]", "", value).strip()
                        stats[key] = value

        optimal_resolution = self.optimal_resolutions.get(device_serial)
        screen_resolution = self.auto_screen_resolutions.get(device_serial)
        if not optimal_resolution and screen_resolution and "CurrentRes" in stats:
            dimensions = re.search(
                r"(\d+)\s*x\s*(\d+)", stats["CurrentRes"], re.IGNORECASE
            )
            if dimensions:
                current_height = min(int(dimensions.group(1)), int(dimensions.group(2)))
                screen_height = int(screen_resolution[:-1])
                if current_height >= screen_height:
                    optimal_resolution = screen_resolution
                    self.optimal_resolutions[device_serial] = optimal_resolution
                    logger.info(
                        "[%s] Observed %sp playback confirms Auto optimal %s",
                        device_serial,
                        current_height,
                        optimal_resolution,
                    )
        if optimal_resolution:
            stats["OptimalRes"] = optimal_resolution
        stats["Timestamp"] = datetime.now().strftime("%H:%M:%S")
        self.stats[device_serial] = stats
        self.send_stats_to_server(device_serial, stats)

    def rotate_to_landscape(self, serial):
        """Rotate a device to landscape and verify the resulting orientation."""
        self.execute_cmd(
            serial,
            "content insert --uri content://settings/system --bind name:s:accelerometer_rotation --bind value:i:0",
        )
        self.execute_cmd(
            serial,
            "content insert --uri content://settings/system --bind name:s:user_rotation --bind value:i:1",
        )

        time.sleep(2)

        orientation = self.execute_cmd(
            serial, "dumpsys input | grep -i SurfaceOrientation"
        )
        logger.debug("[%s] Primary rotation result: %s", serial, orientation.strip())

        if "SurfaceOrientation: 1" in orientation:
            logger.info("[%s] Landscape rotation verified (primary method)", serial)
            return True

        self.execute_cmd(serial, "wm user-rotation free")
        time.sleep(1)
        self.execute_cmd(serial, "wm user-rotation lock 1")
        time.sleep(2)

        orientation = self.execute_cmd(
            serial, "dumpsys input | grep -i SurfaceOrientation"
        )
        logger.debug("[%s] Fallback rotation result: %s", serial, orientation.strip())

        if "SurfaceOrientation: 1" in orientation:
            logger.info("[%s] Landscape rotation verified (fallback method)", serial)
            return True

        logger.warning("[%s] Unable to verify landscape rotation", serial)
        return False

    def check_stop_signal(self):
        """Check the stop signal from the Flask server."""
        if self.stop_signal:
            return True
        try:
            endpoint_url = f"http://{self.upstream_port}:5002/check_stop"

            response = requests.get(endpoint_url, timeout=3)
            if response.status_code == 200:

                stop_signal_from_server = response.json().get("stop", False)

                if stop_signal_from_server:
                    self.stop_signal = True
                    logger.info("Stop signal received; ending test")
                else:
                    logger.debug("No stop signal received")
            return self.stop_signal
        except Exception as e:
            logger.warning("Unable to check stop signal: %s", e)
            return self.stop_signal

    def wait_or_stop(self, seconds):
        """Wait in short intervals so WebUI stop requests are handled promptly."""
        deadline = time.time() + seconds
        while time.time() < deadline:
            if self.check_stop_signal():
                return True
            time.sleep(min(1, max(0, deadline - time.time())))
        return self.check_stop_signal()

    def run_on_device(self, serial, video_url, delay, duration, resolution):
        """Run YouTube playback and statistics collection on one device."""
        safe_serial = re.sub(r"[^A-Za-z0-9_.-]+", "_", str(serial))
        diagnostic_xml = XML_OUTPUT_DIR / f"stats_for_nerds_{safe_serial}.xml"
        diagnostic_xml.unlink(missing_ok=True)
        self.optimal_resolutions.pop(serial, None)
        self.auto_screen_resolutions.pop(serial, None)

        try:
            logger.info(
                "[%s] Test started (delay=%ss, duration=%ss, resolution=%s)",
                serial, delay, duration, resolution or "auto",
            )
            # Force-stop YouTube app if running
            logger.info("[%s] Resetting YouTube app", serial)
            self.execute_cmd(serial, "am force-stop com.google.android.youtube")
            if self.wait_or_stop(10):
                return

            # Launch YouTube video
            logger.info("[%s] Launching video", serial)
            self.execute_cmd(
                serial,
                f"am start -a android.intent.action.VIEW -d {video_url} com.google.android.youtube",
            )
            if self.wait_or_stop(delay):
                return

            # Disable auto-rotate
            self.execute_cmd(
                serial,
                "content insert --uri content://settings/system --bind name:s:accelerometer_rotation --bind value:i:0",
            )
            if self.check_stop_signal():
                return

            # Wait for video UI and try skipping ads if present.
            self.wait_for_video_ui(serial)
            if self.check_stop_signal():
                return
            if resolution and resolution.strip().lower() != "auto":
                logger.info("[%s] Applying requested resolution %s", serial, resolution)
                self.set_resolution(serial, resolution)
                if self.check_stop_signal():
                    return
            else:
                try:
                    auto_selected = self.set_resolution(serial, "Auto")
                except Exception:
                    logger.exception(
                        "[%s] Could not confirm Auto quality; leaving quality unchanged",
                        serial,
                    )
                    auto_selected = False
                if auto_selected:
                    self.optimal_resolutions[serial] = self.get_auto_optimal_resolution(serial)
                else:
                    logger.warning(
                        "[%s] Auto quality was not confirmed; continuing without an Auto resolution target",
                        serial,
                    )
                if self.check_stop_signal():
                    return

            # Rotate screen to landscape and use wm as a fallback if needed.
            self.rotate_to_landscape(serial)
            if self.check_stop_signal():
                return

            stats_enabled = self.enable_stats_for_nerds(serial)
            if not stats_enabled:
                logger.warning(
                    "[%s] Continuing playback without confirmed Stats for nerds",
                    serial,
                )
            if self.check_stop_signal():
                return

            end_time = time.time() + duration
            while time.time() < end_time and not self.check_stop_signal():
                self.fetch_stats_for_nerds(serial)
                if self.wait_or_stop(1):
                    break
        except Exception:
            logger.exception("[%s] Test failed with an unexpected error", serial)
            self.save_ui_xml(serial, "test_failed")
            raise
        finally:
            try:
                self.execute_cmd(serial, "am force-stop com.google.android.youtube")
            except Exception:
                logger.exception("[%s] Failed to stop YouTube", serial)
            try:
                self.open_interop_app(serial)
            except Exception:
                logger.exception("[%s] Failed to reopen Interop app", serial)
            logger.info("[%s] Test cleanup completed", serial)

    def run_on_multiple_devices(
        self, device_serials, video_url, delay, duration, resolution, max_workers=5
    ):
        """Run the YouTube automation concurrently on the selected devices."""
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = [
                executor.submit(self.run_on_device, serial, video_url, delay, duration, resolution)
                for serial in device_serials
            ]
            # Wait for all to complete
            for future in futures:
                future.result()

    def get_rows(self, serial, visible_only=False):
        """
        Extract clickable rows from YouTube bottom sheet / RecyclerView.
        """
        d = self.u2_sessions[serial]
        xml = d.dump_hierarchy(compressed=False)
        safe_serial = re.sub(r"[^A-Za-z0-9_.-]+", "_", str(serial))
        (XML_OUTPUT_DIR / f"debug_ui_{safe_serial}.xml").write_text(xml, encoding="utf-8")
        root = ET.fromstring(xml)

        def bounds_of(node):
            values = re.findall(r"-?\d+", node.attrib.get("bounds", ""))
            return tuple(map(int, values)) if len(values) == 4 else None

        recycler = next((node for node in root.iter("node") if
                         node.attrib.get("resource-id", "").endswith(":id/bottom_sheet_list")
                         or node.attrib.get("class") in (
                             "android.support.v7.widget.RecyclerView",
                             "androidx.recyclerview.widget.RecyclerView")), None)
        if recycler is None:
            logger.warning("[%s] Resolution menu RecyclerView not found", serial)
            return []

        clip = bounds_of(recycler)
        if clip is None:
            return []
        rows = []
        for child in recycler.iter("node"):
            if child.attrib.get("class") != "android.view.ViewGroup":
                continue
            if child.attrib.get("clickable") != "true":
                continue
            rect = bounds_of(child)
            if rect is None:
                continue
            x1, y1, x2, y2 = rect
            vx1, vy1 = max(x1, clip[0]), max(y1, clip[1])
            vx2, vy2 = min(x2, clip[2]), min(y2, clip[3])
            if vx2 <= vx1 or vy2 <= vy1:
                continue
            if visible_only and child.attrib.get("visible-to-user") == "false":
                continue
            rows.append({
                "x1": vx1, "y1": vy1, "x2": vx2, "y2": vy2,
                "adapter_index": int(child.attrib.get("index", -1)),
                "label": " ".join(
                    value
                    for node in child.iter("node")
                    for value in (node.attrib.get("text", ""),
                                  node.attrib.get("content-desc", ""))
                    if value
                ),
            })
        rows.sort(key=lambda row: (row["y1"], row["x1"]))
        logger.debug("[%s] Visible clickable row bounds: %s", serial, rows)
        return rows

    def click_row(self, serial, row):
        """Click the center of a validated YouTube settings row."""

        d = self.u2_sessions[serial]

        # calculate center
        cx = (row["x1"] + row["x2"]) // 2
        cy = (row["y1"] + row["y2"]) // 2

        width, height = d.window_size()

        logger.debug(
            "[%s] Clicking row: index=%s center=(%s,%s) screen=(%s,%s)",
            serial, row["adapter_index"], cx, cy, width, height,
        )

        if cx < 10 or cx > width - 10:
            logger.warning("[%s] Resolution row has invalid X coordinate: %s", serial, cx)
            return False

        if cy < 50 or cy > height - 50:
            logger.warning("[%s] Resolution row has invalid Y coordinate: %s", serial, cy)
            return False

        d.click(cx, cy)

        logger.debug("[%s] Row clicked successfully", serial)

        return True

    def _read_screen_ocr(self, serial, bounds=None):
        """Read words from the screen or a crop, returning screen coordinates."""
        pytesseract.pytesseract.tesseract_cmd = "/usr/bin/tesseract"

        safe_serial = re.sub(r"[^A-Za-z0-9_.-]+", "_", str(serial))
        screenshot_file = XML_OUTPUT_DIR / f"resolution_screen_{safe_serial}.png"
        processed_file = XML_OUTPUT_DIR / f"processed_{safe_serial}.png"
        try:
            with open(screenshot_file, "wb") as f:
                subprocess.run(
                    ["adb", "-s", serial, "exec-out", "screencap", "-p"],
                    stdout=f, check=True,
                )
            img = cv2.imread(str(screenshot_file))
            if img is None:
                logger.error("[%s] Quality menu screenshot could not be read", serial)
                return []
            left, top = 0, 0
            if bounds is not None:
                left, top, right, bottom = bounds
                img = img[top:bottom, left:right]
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            thresh = cv2.threshold(gray, 150, 255, cv2.THRESH_BINARY)[1]
            if bounds is not None and cv2.mean(thresh)[0] < 128:
                thresh = cv2.bitwise_not(thresh)
            cv2.imwrite(str(processed_file), thresh)
            data = pytesseract.image_to_data(
                thresh, output_type=pytesseract.Output.DICT,
                config="--psm 11",
            )
        except Exception:
            logger.exception("[%s] Quality menu screenshot/OCR failed", serial)
            return []

        return [
            (word.strip(), left + data["left"][i] + data["width"][i] // 2,
             top + data["top"][i] + data["height"][i] // 2)
            for i, word in enumerate(data["text"]) if word.strip()
        ]

    def _find_quality_row_with_ocr(self, serial, rows, label):
        """Match a menu label only when OCR identifies a single visible row."""
        if not rows:
            return None

        bounds = (
            min(row["x1"] for row in rows), min(row["y1"] for row in rows),
            max(row["x2"] for row in rows), max(row["y2"] for row in rows),
        )
        words = self._read_screen_ocr(serial, bounds=bounds)
        matches = [
            row for row in rows
            if any(word.casefold() == label.casefold()
                   and row["x1"] <= x < row["x2"]
                   and row["y1"] <= y < row["y2"]
                   for word, x, y in words)
        ]
        if len(matches) == 1:
            logger.info("[%s] Found %s quality row using OCR", serial, label)
            return matches[0]

        logger.warning("[%s] OCR matched %s quality rows for %s", serial, len(matches), label)
        return None

    def detect_resolutions_with_ocr(self, serial, with_positions=False):
        """Return available resolution labels, optionally with screen coordinates."""
        found = []
        for word, x, y in self._read_screen_ocr(serial):
            match = re.search(r"(?<!\d)(\d{3,4})\s*[pP](?:\d{2,3})?(?!\w)", word)
            if not match:
                continue
            label = f"{match.group(1)}p"
            found.append({"resolution": label, "x": x, "y": y})

        resolutions = list(dict.fromkeys(item["resolution"] for item in found))
        logger.info("[%s] Resolutions detected: %s", serial, resolutions)
        logger.debug("[%s] OCR resolution coordinates: %s", serial, found)
        return found if with_positions else resolutions

    def open_quality_menu(self, serial):
        """Open the YouTube Quality menu for fixed or automatic selection."""
        d = self.u2_sessions[serial]
        for _ in range(2):
            overflow = d(
                resourceId="com.google.android.youtube:id/player_overflow_button"
            )
            if overflow.exists:
                break
            d.click(0.5, 0.5)
            time.sleep(1)
        if not overflow.exists:
            logger.warning("[%s] Player menu button not found", serial)
            return False

        overflow.click()
        time.sleep(1)
        quality = d(textMatches="(?i).*quality.*")
        if not quality.exists:
            quality = d(descriptionMatches="(?i).*quality.*")
        if not quality.wait(timeout=5):
            logger.warning("[%s] Quality option not found", serial)
            self.close_quality_sheets(serial)
            return False

        quality.click()
        time.sleep(1.5)
        return True

    def close_quality_sheets(self, serial):
        """Close any open YouTube quality sheets without changing playback."""
        try:
            d = self.u2_sessions[serial]
            for _ in range(2):
                sheet = d(resourceId="com.google.android.youtube:id/design_bottom_sheet")
                if not sheet.exists:
                    break
                d.press("back")
                time.sleep(0.5)
        except Exception:
            logger.exception("[%s] Failed to close the YouTube quality menu", serial)

    def open_advanced_quality_menu(self, serial):
        """Open Advanced by label or use the last visible quality row."""
        if not self.open_quality_menu(serial):
            return False

        rows = self.get_rows(serial, visible_only=True)
        advanced_row = next(
            (row for row in rows
             if re.search(r"\badvanced\b", row.get("label", ""), re.IGNORECASE)),
            None,
        )
        if advanced_row is None and rows:
            advanced_row = rows[-1]
        if advanced_row is None or not self.click_row(serial, advanced_row):
            logger.warning("[%s] Advanced quality menu unavailable", serial)
            self.close_quality_sheets(serial)
            return False

        time.sleep(2)
        return True

    def get_auto_optimal_resolution(self, serial):
        """Return Auto's screen-capped maximum video resolution for scoring."""
        try:
            output = self.execute_cmd(serial, "wm size")
        except Exception:
            logger.exception("[%s] Failed to query physical screen size", serial)
            return None

        if isinstance(output, bytes):
            output = output.decode(errors="replace")
        match = re.search(
            r"Physical size:\s*(\d+)\s*x\s*(\d+)",
            str(output),
            re.IGNORECASE,
        )
        if not match:
            logger.warning(
                "[%s] Physical screen size not found in wm output: %r",
                serial,
                output,
            )
            return None

        short_edge = min(int(match.group(1)), int(match.group(2)))
        supported = [
            height for height in AUTO_SCREEN_RESOLUTION_HEIGHTS
            if height <= short_edge
        ]
        if not supported:
            logger.warning(
                "[%s] Screen short edge %sp is below every scoring tier",
                serial,
                short_edge,
            )
            return None

        screen_height = max(supported)
        logger.info(
            "[%s] Physical screen size is %sx%s; screen optimal is %sp",
            serial,
            match.group(1),
            match.group(2),
            screen_height,
        )
        self.auto_screen_resolutions[serial] = f"{screen_height}p"

        try:
            d = self.u2_sessions[serial]
            if not self.open_advanced_quality_menu(serial):
                return None

            # Drag the visible list toward its beginning without retaining a
            # stale UiObject selector across YouTube bottom-sheet transitions.
            for _ in range(2):
                rows = self.get_rows(serial, visible_only=True)
                if not rows:
                    break
                x = (rows[0]["x1"] + rows[0]["x2"]) // 2
                d.swipe(x, rows[0]["y1"] + 20, x, rows[-1]["y2"] - 20, 0.3)
                time.sleep(0.3)
            labels = self.detect_resolutions_with_ocr(serial)
            heights = []
            for label in labels:
                match = re.fullmatch(r"(\d{3,4})p", label, re.IGNORECASE)
                if match:
                    heights.append(int(match.group(1)))
            if not heights:
                logger.warning("[%s] No video resolutions detected in Advanced quality menu", serial)
                return None

            video_height = max(heights)
            optimal = f"{min(screen_height, video_height)}p"
            logger.info(
                "[%s] Video maximum is %sp; Android Auto optimal is %s",
                serial,
                video_height,
                optimal,
            )
            return optimal
        except Exception:
            logger.exception("[%s] Failed to determine Android Auto optimal resolution", serial)
            return None
        finally:
            self.close_quality_sheets(serial)

    def set_resolution(self, serial, resolution):
        """
        Set the video playback resolution on YouTube.

        Navigates through the YouTube player settings and opens the quality
        options. Selects Auto directly, or chooses a fixed resolution from the
        advanced menu using OCR-based detection and row mapping.

        Args:
            serial (str): Device serial number.
            resolution (str): Desired resolution (e.g., "720p", "1080p").

        Returns:
            bool: True if resolution was successfully set, False otherwise.
        """

        auto_resolution = not resolution or resolution.strip().lower() == "auto"
        resolution = resolution or "Auto"

        logger.info("[%s] Setting resolution to %s", serial, resolution)

        if auto_resolution:
            if not self.open_quality_menu(serial):
                return False
            try:
                d = self.u2_sessions[serial]
                auto_pattern = r"(?i)^\s*auto\b.*"
                auto = d(textMatches=auto_pattern)
                if not auto.exists:
                    auto = d(descriptionMatches=auto_pattern)
                if auto.wait(timeout=3):
                    auto.click()
                else:
                    rows = self.get_rows(serial, visible_only=True)
                    auto_row = next(
                        (row for row in rows if re.match(auto_pattern, row.get("label", ""))),
                        None,
                    )
                    if auto_row is None:
                        auto_row = self._find_quality_row_with_ocr(serial, rows, "Auto")
                    if auto_row is None or not self.click_row(serial, auto_row):
                        logger.warning("[%s] Auto quality option not found; leaving quality unchanged", serial)
                        return False
                logger.info("[%s] YouTube quality set to Auto", serial)
                time.sleep(0.5)
                return True
            finally:
                self.close_quality_sheets(serial)

        if not self.open_advanced_quality_menu(serial):
            return False

        d = self.u2_sessions[serial]
        logger.debug("[%s] Detecting resolutions using OCR", serial)

        resolution = resolution.strip()
        requested = re.match(r"^(\d{3,4})p(?:\d{2,3})?$", resolution, re.I)
        target = f"{requested.group(1)}p" if requested else resolution
        for attempt in range(2):
            labels = self.detect_resolutions_with_ocr(serial, with_positions=True)
            rows = self.get_rows(serial, visible_only=True)
            logger.info("[%s] Resolution attempt %s: OCR=%s, rows=%s",
                        serial, attempt + 1,
                        [item["resolution"] for item in labels], len(rows))

            for item in labels:
                if item["resolution"] != target:
                    continue
                matches = [row for row in rows if
                           row["x1"] <= item["x"] <= row["x2"] and
                           row["y1"] <= item["y"] <= row["y2"]]
                if matches:
                    row = min(matches, key=lambda match:
                              (match["x2"] - match["x1"]) * (match["y2"] - match["y1"]))
                    logger.info("[%s] Selecting %s at OCR=(%s,%s), row=%s",
                                serial, target, item["x"], item["y"], row)
                    return self.click_row(serial, row)
                logger.warning("[%s] OCR found %s at (%s,%s) but matched no rows",
                               serial, target, item["x"], item["y"])

            if attempt == 0:
                logger.info("[%s] %s not mapped; scrolling once", serial, target)
                resolution_list = d(resourceId="com.google.android.youtube:id/bottom_sheet_list")
                if not resolution_list.exists:
                    logger.warning("[%s] Resolution list not found", serial)
                    return False
                try:
                    resolution_list.scroll.forward(steps=20)
                except Exception:
                    logger.exception("[%s] Failed to scroll resolution list", serial)
                    return False
                time.sleep(1.5)

        logger.warning("[%s] Requested resolution %s not mapped after one scroll", serial, target)
        return False


if __name__ == "__main__":

    parser = argparse.ArgumentParser(
        description="Play YouTube video automation with ad skipping"
    )
    parser.add_argument(
        "--url", type=str, required=True, help="YouTube video URL to play"
    )
    parser.add_argument(
        "--duration", type=int, default=30, help="Video play duration in Minutes"
    )
    parser.add_argument(
        "--delay",
        type=int,
        default=0,
        help="Delay before starting video playback (in seconds)",
    )
    parser.add_argument(
        "--devices",
        type=str,
        required=True,
        help="Comma-separated list of device serials to run the test on",
    )
    parser.add_argument(
        "--upstream_port",
        type=str,
        required=True,
        help="Upstream port for LANforge",
    )
    parser.add_argument(
        "--resolution",
        type=str,
        default="Auto",
        help="Desired resolution; defaults to YouTube automatic quality",
    )

    args = parser.parse_args()

    video_url = args.url  # https://youtu.be/ID2zk0M5U7s?si=hECC-d8tSb5JdiTd
    duration = int(args.duration) * 60  # minutes to seconds
    resolution = args.resolution
    delay = args.delay
    adb_client = Adb(upstream_port=args.upstream_port)
    device_serials = adb_client.get_devices()
    requested = args.devices.split(",")
    test_serials = [s for s in requested if s in device_serials]
    logger.info("Test requested for devices: %s", requested)
    logger.debug("ADB devices discovered: %s", device_serials)
    missing_serials = [s for s in requested if s not in device_serials]
    if missing_serials:
        logger.warning("Requested devices not found: %s", missing_serials)
    adb_client.test_serials = test_serials
    connected_serials = adb_client.connect_devices()
    try:
        if connected_serials:
            adb_client.run_on_multiple_devices(
                connected_serials,
                video_url,
                delay,
                duration,
                resolution,
                max_workers=len(connected_serials),
            )
        else:
            logger.error("No requested Android devices are available; test not run")
    finally:
        if test_serials:
            adb_client.upload_test_log()
