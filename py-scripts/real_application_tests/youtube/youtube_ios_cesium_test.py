#!/usr/bin/env python3
"""
    NAME: youtube_ios_cesium_test.py

    PURPOSE: youtube_ios_cesium_test.py plays a YouTube video on one iOS device using Cesium and
    posts its Stats for Nerds data to the Flask server of lf_interop_youtube.py (/youtube_stats).
    lf_interop_youtube.py starts it as a subprocess for each selected iOS device.

    EXAMPLE:
    /usr/bin/python3 youtube_ios_cesium_test.py --udid 00008110-0001592C1EB8401E
    --url "https://youtu.be/BHACKCNDMW8?si=psTEUzrc77p38aU1" --duration 2 --host 127.0.0.1
    --device_name 00008110-0001592C1EB8401E

    SCRIPT CLASSIFICATION: Test

    NOTES:
    1. Run this on the LANforge the iOS device is plugged into. Cesium control and the
       Stats for Nerds reader (pymobiledevice3) only work on that machine.
    2. The YouTube app must be installed, and opened once to clear any sign-in or consent screens.
    3. Duration is in minutes and starts once Stats for Nerds is visible.
    4. Only values shown on the screen are posted. Missing values are left out, so the
       report shows them as NA.
    5. --res is not applied. YouTube chooses the resolution.
"""

import argparse
import asyncio
import io
import logging
import re
import signal
import sys
import threading
import time
from datetime import datetime

import requests

YOUTUBE_BUNDLE_ID = "com.google.ios.youtube"
START_ATTEMPTS = 3      # tries to open the video and show Stats for Nerds
AD_WAIT = 30            # seconds to wait for ads before opening the player settings
MAX_MISSES = 8          # reads in a row without stats before the video is reopened
MAX_RESTARTS = 2
SCAN_TIMEOUT = 5        # seconds for one read of the screen

logger = logging.getLogger("youtube_ios")

STAT_PATTERN = re.compile(
    r"\b(conn speed|readahead|framedrop|net activity|view(?:port)?|video|audio)\s*:\s*([^\n]+)", re.IGNORECASE)
# Matches "Skip", "Skip ad" and "Skip ads", but not player controls such as "Skip forward 10 seconds"
SKIP_AD_PATTERN = re.compile(r"^\s*skip(?:\s+ads?)?\s*(?:,.*)?$", re.IGNORECASE)
AD_PATTERN = re.compile(r"^\s*(sponsored|visit advertiser)\b", re.IGNORECASE)


def extract_video_id(url):
    """Return the 11-character YouTube video ID, or None if the URL does not have one."""
    match = re.search(r"(?:[?&]v=|youtu\.be/|/embed/|/live/|/shorts/)([0-9A-Za-z_-]{11})(?![0-9A-Za-z_-])", url)
    return match.group(1) if match else None


def parse_stats(captions):
    """
    Convert on-screen Stats for Nerds text into the /youtube_stats format.

    Returns:
        dict or None: Only the values found on the screen, or None if Stats for Nerds is not visible.
    """
    raw = {}
    for caption in captions:
        for name, value in STAT_PATTERN.findall(caption):
            raw.setdefault(name.lower(), value.strip())

    # "Video:" or "View:" can be part of other text, so these two fields confirm the overlay is open
    if "conn speed" not in raw and "readahead" not in raw:
        return None

    stats = {"Timestamp": datetime.now().strftime("%H:%M:%S")}

    match = re.search(r"([\d,]+(?:\.\d+)?)\s*([kmg]?)(?:bps|b/s)?", raw.get("conn speed", ""), re.IGNORECASE)
    if match:
        scale = {"": 1, "k": 1, "m": 1000, "g": 1000000}[match.group(2).lower()]
        stats["ConnectionSpeedKbps"] = round(float(match.group(1).replace(",", "")) * scale, 2)

    # iOS has no separate buffer health, readahead is the closest value
    match = re.search(r"([\d,]+(?:\.\d+)?)\s*(ms)?", raw.get("readahead", ""), re.IGNORECASE)
    if match:
        seconds = float(match.group(1).replace(",", ""))
        stats["BufferHealth"] = round(seconds / 1000 if match.group(2) else seconds, 2)

    # Some versions only show the dropped frames. A rate such as "0 fps" is not a frame count.
    framedrop = raw.get("framedrop", "")
    match = re.search(r"(\d+)\s*/\s*(\d+)", framedrop)
    if match:
        stats["DroppedFrames"] = int(match.group(1))
        stats["TotalFrames"] = int(match.group(2))
    elif re.fullmatch(r"\d+", framedrop):
        stats["DroppedFrames"] = int(framedrop)

    match = re.search(r"([\d,]+(?:\.\d+)?)\s*(KB|MB|GB)", raw.get("net activity", ""), re.IGNORECASE)
    if match:
        scale = {"KB": 1, "MB": 1024, "GB": 1024 * 1024}[match.group(2).upper()]
        stats["NetworkActivityKB"] = round(float(match.group(1).replace(",", "")) * scale, 2)

    video = raw.get("video", "")
    match = re.search(r"\b(\d{3,4})p\d*\b", video, re.IGNORECASE)
    if match:
        stats["CurrentRes"] = f"{match.group(1)}p"
    else:
        match = re.search(r"\b(\d{3,4})\s*x\s*(\d{3,4})\b", video, re.IGNORECASE)
        if match:
            stats["CurrentRes"] = f"{match.group(1)}x{match.group(2)}"
    match = re.search(r"\b(av01|av1|vp0?9|avc1|h\.?264|hvc1|hev1|hevc)", video, re.IGNORECASE)
    if match:
        stats["VideoCodec"] = match.group(1)
    match = re.search(r"\b(opus|mp4a|aac)", raw.get("audio", ""), re.IGNORECASE)
    if match:
        stats["AudioCodec"] = match.group(1)

    viewport = raw.get("viewport") or raw.get("view")
    if viewport:
        viewport = re.sub(r"\bSBDL\b", "", viewport, flags=re.IGNORECASE).strip(" /")
        if viewport:
            stats["Viewport"] = viewport
    return stats


class ScreenReader:
    """Reads the text on the iOS screen over USB, using Apple's accessibility service."""

    def __init__(self, udid):
        self.udid = udid
        self.loop = asyncio.new_event_loop()
        self.audit = None

    async def _scan(self, captions):
        from pymobiledevice3.lockdown import create_using_usbmux
        from pymobiledevice3.services.accessibilityaudit import AccessibilityAudit
        if self.audit is None:
            self.audit = AccessibilityAudit(await create_using_usbmux(serial=self.udid))
        async for element in self.audit.iter_elements():
            if element.caption:
                captions.append(element.caption)

    def read(self):
        """Return the text found on the screen. A slow read returns what was found before the timeout."""
        captions = []
        try:
            self.loop.run_until_complete(asyncio.wait_for(self._scan(captions), timeout=SCAN_TIMEOUT))
        except (asyncio.TimeoutError, TimeoutError):
            logger.debug("Screen read timed out after %d item(s)", len(captions))
        except Exception as error:
            logger.warning("Unable to read the screen: %s: %s", type(error).__name__, error)
            self.reset()
        return captions

    def reset(self):
        """Close the connection. The next read opens a new one."""
        if self.audit is not None:
            try:
                self.loop.run_until_complete(asyncio.wait_for(self.audit.close(), timeout=SCAN_TIMEOUT))
            except Exception as error:
                logger.debug("Unable to close the accessibility session: %s", error)
            self.audit = None

    def close(self):
        self.reset()
        self.loop.close()


class YouTubeIosTest:

    def __init__(self, device, reader, video_id, duration, host, device_name, stats_interval):
        self.device = device
        self.reader = reader
        self.video_url = f"https://www.youtube.com/watch?v={video_id}"
        self.duration = duration
        self.server = f"http://{host}:5002"
        self.device_name = device_name
        self.stats_interval = stats_interval
        self.is_tablet = device.is_tablet
        self.stop_event = threading.Event()

    def should_stop(self):
        """Check for a signal, or a stop request from lf_interop_youtube.py."""
        if not self.stop_event.is_set():
            try:
                if requests.get(f"{self.server}/check_stop", timeout=3).json().get("stop", False):
                    logger.info("Stop requested by lf_interop_youtube.py")
                    self.stop_event.set()
            except (requests.RequestException, ValueError) as error:
                logger.debug("Unable to check the stop request: %s", error)
        return self.stop_event.is_set()

    def wait_or_stop(self, seconds):
        end_time = time.monotonic() + seconds
        while not self.should_stop():
            remaining = end_time - time.monotonic()
            if remaining <= 0:
                return False
            self.stop_event.wait(min(1, remaining))
        return True

    def post_stats(self, stats):
        try:
            response = requests.post(f"{self.server}/youtube_stats", json={self.device_name: stats}, timeout=5)
            response.raise_for_status()
        except requests.RequestException as error:
            logger.warning("Unable to post stats: %s", error)

    def close_youtube(self):
        try:
            self.device.terminate_app(YOUTUBE_BUNDLE_ID)
        except Exception as error:
            logger.warning("Unable to close YouTube: %s", error)

    def skip_ad(self, captions):
        """Tap the Skip button if it is on the screen."""
        if not any(SKIP_AD_PATTERN.match(caption) for caption in captions):
            return False
        logger.info("Skipping ad")
        try:
            self.device.tap(0.88, 0.62 if self.is_tablet else 0.80)
        except Exception as error:
            logger.warning("Unable to tap the Skip button: %s", error)
        return True

    def wait_for_ads(self):
        end_time = time.monotonic() + AD_WAIT
        while time.monotonic() < end_time:
            captions = self.reader.read()
            if not self.skip_ad(captions) and not any(AD_PATTERN.match(caption) for caption in captions):
                return
            if self.wait_or_stop(2):
                return

    def tap_text(self, text, fx, fy):
        """Tap text found on the screen, or the given position if it is not found."""
        try:
            self.device.tap_element(text)
        except Exception as error:
            logger.info("'%s' was not found on the screen (%s), using its usual position", text, error)
            self.device.tap(fx, fy)

    def enter_fullscreen(self):
        self.device.tap(0.50, 0.20)  # show the player controls
        time.sleep(0.4)
        if self.is_tablet:
            self.device.tap(0.966, 0.377)
        else:
            self.device.tap(0.94, 0.255)
        time.sleep(1.5)

    def open_stats_for_nerds(self):
        """The tap positions are from Cesium's YouTube test (youtube_automation_driverless.py)."""
        if self.is_tablet:
            self.device.tap(0.50, 0.50)  # show the player controls
            time.sleep(0.5)
            self.device.tap(0.958, 0.035)  # settings
            time.sleep(1.2)
            self.tap_text("More", 0.580, 0.247)
            time.sleep(1.2)
            self.tap_text("Stats for nerds", 0.576, 0.296)
            time.sleep(1)
            self.device.tap(0.50, 0.50)  # resume the video
        else:
            self.device.tap(0.50, 0.20)  # show the player controls
            time.sleep(0.4)
            self.device.tap(0.93, 0.10)  # settings
            time.sleep(1.2)
            self.device.tap(0.20, 0.92)  # More
            time.sleep(1.2)
            self.tap_text("Stats for nerds", 0.30, 0.92)
        time.sleep(1)

    def start_playback(self):
        """Open the video in full screen. Returns True only when Stats for Nerds is visible."""
        for attempt in range(1, START_ATTEMPTS + 1):
            logger.info("Opening %s (attempt %d/%d)", self.video_url, attempt, START_ATTEMPTS)
            try:
                self.close_youtube()
                if self.wait_or_stop(1):
                    return False
                self.device.launch_app(YOUTUBE_BUNDLE_ID, url=self.video_url)
                if self.wait_or_stop(4):
                    return False
                self.wait_for_ads()
                if self.should_stop():
                    return False

                # On iPad the settings button is found in full screen. On iPhone, full screen
                # rotates the display, so Stats for Nerds is opened first.
                if self.is_tablet:
                    self.enter_fullscreen()
                self.open_stats_for_nerds()
                captions = self.reader.read()
                if parse_stats(captions):
                    if not self.is_tablet:
                        self.enter_fullscreen()
                    logger.info("Stats for Nerds is visible")
                    return True
                logger.warning("Stats for Nerds is not visible. Text on the screen: %s", captions[:40])
            except Exception as error:
                if "is not installed" in str(error):
                    logger.error("The YouTube app (%s) is not installed on this device. Install it, open it once "
                                 "and run the test again.", YOUTUBE_BUNDLE_ID)
                    return False
                logger.error("Unable to start the video: %s", error)
            if self.should_stop():
                return False
        logger.error("Stats for Nerds could not be opened after %d attempts. Check that the YouTube app is "
                     "installed and no sign-in or consent screen is open.", START_ATTEMPTS)
        return False

    def collect_stats(self):
        samples = misses = restarts = 0
        end_time = time.monotonic() + self.duration
        logger.info("Collecting stats for %d seconds", self.duration)
        while time.monotonic() < end_time and not self.should_stop():
            captions = self.reader.read()
            stats = parse_stats(captions)
            if stats:
                if samples == 0:
                    # Keeps the original text in the log, to check the values in the report against it
                    logger.info("First Stats for Nerds sample: %s", captions)
                self.post_stats(stats)
                samples += 1
                misses = 0
            else:
                misses += 1
                logger.warning("Stats for Nerds not found (%d/%d)", misses, MAX_MISSES)
            self.skip_ad(captions)

            if misses >= MAX_MISSES:
                if restarts >= MAX_RESTARTS:
                    logger.error("Stats for Nerds was lost again after reopening the video %d times", restarts)
                    return False
                restarts += 1
                misses = 0
                self.reader.reset()
                if not self.start_playback():
                    return self.stop_event.is_set()
            if self.wait_or_stop(self.stats_interval):
                break
        logger.info("Collected %d sample(s)", samples)
        return samples > 0 or self.stop_event.is_set()

    def run(self):
        try:
            if not self.start_playback():
                return self.stop_event.is_set()
            return self.collect_stats()
        except Exception:
            logger.exception("The iOS YouTube test failed")
            return False
        finally:
            self.close_youtube()
            self.reader.close()


def upload_log(host, device_name, log_text):
    try:
        response = requests.post(
            f"http://{host}:5002/upload_youtube_log",
            data={"device_name": device_name, "device_type": "ios"},
            files={"log_file": ("youtube_ios_test.log", log_text.encode("utf-8"))},
            timeout=10)
        response.raise_for_status()
    except requests.RequestException as error:
        logger.warning("Unable to upload the log: %s", error)


def main():
    parser = argparse.ArgumentParser(description="Play YouTube on an iOS device using Cesium and report Stats for Nerds")
    parser.add_argument("--udid", required=True, help="iOS device UDID")
    parser.add_argument("--url", required=True, help="YouTube video URL")
    parser.add_argument("--duration", type=int, required=True, help="Test duration in minutes")
    parser.add_argument("--host", default="127.0.0.1", help="IP address of the machine running lf_interop_youtube.py")
    parser.add_argument("--device_name", required=True, help="Device name used in the report")
    parser.add_argument("--stats_interval", type=float, default=3, help="Seconds between stats samples (default: 3)")
    parser.add_argument("--cesium_sdk_dir", default="/home/lanforge/ios_dev/cesium-ios/cesium_sdk",
                        help="Directory that contains the cesium_ios Python package")
    args = parser.parse_args()

    log_buffer = io.StringIO()
    logging.basicConfig(
        level=logging.INFO,
        format=f"%(asctime)s %(levelname)-8s [iOS {args.udid[-8:]}] %(message)s",
        handlers=[logging.StreamHandler(), logging.StreamHandler(log_buffer)])

    success = False
    try:
        video_id = extract_video_id(args.url)
        if not video_id:
            logger.error("No YouTube video ID found in the URL: %s", args.url)
            return 1

        sys.path.insert(0, args.cesium_sdk_dir)
        try:
            import pymobiledevice3  # noqa: F401
            from cesium_ios import IOSDevice
        except ImportError as error:
            logger.error("%s. Run this with a Python that has pymobiledevice3 (such as /usr/bin/python3), "
                         "and check --cesium_sdk_dir (%s).", error, args.cesium_sdk_dir)
            return 1

        if args.udid not in IOSDevice.get_connected_devices():
            logger.error("This iOS device is not connected to this machine. Run the test on the LANforge it is "
                         "plugged into, and check that Cesium is running there.")
            return 1

        test = YouTubeIosTest(
            device=IOSDevice(udid=args.udid), reader=ScreenReader(args.udid), video_id=video_id,
            duration=args.duration * 60, host=args.host, device_name=args.device_name,
            stats_interval=args.stats_interval)
        # lf_interop_youtube.py sends SIGTERM to stop the test. Setting the event lets run() close YouTube.
        for signal_number in (signal.SIGINT, signal.SIGTERM):
            signal.signal(signal_number, lambda *_: test.stop_event.set())
        success = test.run()
    except Exception:
        logger.exception("Unable to run the iOS YouTube test")
    finally:
        logger.info("iOS YouTube test %s", "completed" if success else "failed")
        upload_log(args.host, args.device_name, log_buffer.getvalue())
    return 0 if success else 1


if __name__ == "__main__":
    sys.exit(main())
