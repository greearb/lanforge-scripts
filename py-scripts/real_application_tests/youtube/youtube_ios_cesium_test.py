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
       It needs the Cesium SDK (cesium_ios) and pymobiledevice3. On LANforge, update_dependencies.py
       installs pymobiledevice3 and Cesium's "setup.sh --lanforge" installs the SDK into LANforge's Python.
    2. The YouTube app must be installed, and opened once to clear any sign-in or consent screens.
    3. Duration is in minutes and starts once Stats for Nerds is visible.
    4. Only values shown on the screen are posted. Missing values are left out, so the
       report shows them as NA.
    5. --res is set from the player menu (Quality > Advanced) on iPhone. It needs tesseract, and YouTube in
       English. If an option is not found, the video plays in the resolution YouTube chooses. It is not set on iPad.
    6. Skip and the resolution options are only tapped where their text is found on the screen.
       The player buttons are found from the player: showing the controls darkens the player, so two
       screenshots give its top edge on any screen size or layout.
    7. Stats for nerds must be turned on in YouTube (Settings > General), or it is not in the player menu.
    8. Cesium cannot open YouTube while a YouTube update is waiting in the App Store. Update YouTube first.
"""

import argparse
import asyncio
import csv
import io
import logging
import os
import re
import signal
import subprocess
import sys
import threading
import time
from datetime import datetime

import requests

YOUTUBE_BUNDLE_ID = "com.google.ios.youtube"
START_ATTEMPTS = 3      # tries to open the video and show Stats for Nerds
AD_WAIT = 90            # seconds to wait for ads before opening the player settings
MIN_WORD_CONFIDENCE = 40
MAX_MISSES = 8          # reads in a row without stats before the video is reopened
MAX_RESTARTS = 2
SCAN_TIMEOUT = 5        # seconds for one read of the screen
SETTINGS_TRIES = 3      # tries to open the player settings
FULLSCREEN_TRIES = 3    # tries to switch the video to full screen
# Player buttons, in points from the right edge and from the top or bottom of the player
SETTINGS_FROM_RIGHT, SETTINGS_BELOW_TOP = 25, 33
FULLSCREEN_FROM_RIGHT, FULLSCREEN_ABOVE_BOTTOM = 25, 28

logger = logging.getLogger("youtube_ios")

STAT_PATTERN = re.compile(
    r"\b(conn speed|readahead|framedrop|net activity|view(?:port)?|video|audio)\s*:\s*([^\n]+)", re.IGNORECASE)
OCR_STAT_PATTERN = re.compile(
    r"^\W*(conn\.? ?speed|readahead|framedrop|net\.? ?activity|view(?:port)?|video|audio)\s*[:;.,]?\s+(.+)$",
    re.IGNORECASE)
# Matches "Skip", "Skip ad" and "Skip ads", but not player controls such as "Skip forward 10 seconds"
SKIP_AD_PATTERN = re.compile(r"^\s*skip(?:\s+ads?)?\s*(?:,.*)?$", re.IGNORECASE)
# Matches "Sponsored, 2 of 2, 12 seconds remaining", but not sponsored items below the video
AD_PATTERN = re.compile(r"^\s*(?:sponsored|ad)\b.*\bremaining\b", re.IGNORECASE)
STATS_ITEM_PATTERN = re.compile(r"^\s*stats for nerds\b", re.IGNORECASE)
# Other items of the menu that has Stats for nerds, used to know that this menu is open
STATS_MENU_PATTERN = re.compile(r"^\s*(?:help and feedback|loop video|sleep timer|stable volume|ambient mode)\b",
                                re.IGNORECASE)


class SetupError(Exception):
    """A device setting stops the test. Opening the video again does not help."""


def is_ad_playing(captions):
    return any(AD_PATTERN.match(caption) or SKIP_AD_PATTERN.match(caption) for caption in captions)


def parse_words(tsv):
    """Convert tesseract TSV output into a list of (word, x, y). Positions are a fraction (0 to 1) of the screen."""
    rows = list(csv.DictReader(io.StringIO(tsv), delimiter="\t", quoting=csv.QUOTE_NONE))
    page = next((row for row in rows if row["level"] == "1"), None)
    if page is None:
        return []
    width, height = int(page["width"]), int(page["height"])
    words = []
    for row in rows:
        word = (row["text"] or "").strip(" .,:;|()[]<>")
        if row["level"] == "5" and word and float(row["conf"]) >= MIN_WORD_CONFIDENCE:
            words.append((word, (int(row["left"]) + int(row["width"]) / 2) / width,
                          (int(row["top"]) + int(row["height"]) / 2) / height))
    return words


def parse_lines(tsv):
    """Convert tesseract TSV output into lines of text, in reading order."""
    lines = {}
    for row in csv.DictReader(io.StringIO(tsv), delimiter="\t", quoting=csv.QUOTE_NONE):
        word = (row["text"] or "").strip()
        if row["level"] == "5" and word and float(row["conf"]) >= 0:
            key = (int(row["block_num"]), int(row["par_num"]), int(row["line_num"]))
            lines.setdefault(key, []).append(word)
    return [" ".join(words) for _, words in sorted(lines.items())]


def stats_lines(lines):
    """
    Write OCR lines of Stats for Nerds the way the accessibility read gives them ("Name: value").
    OCR can read the colon after a name as another mark or miss it.
    """
    result = []
    for line in lines:
        match = OCR_STAT_PATTERN.match(line)
        result.append(f"{match.group(1)}: {match.group(2)}" if match else line)
    return result


def find_word(words, pattern, min_x=0, min_y=0, exclude_row=None):
    """
    Find a word that is on the screen exactly once.

    Args:
        words (list): (word, x, y) from parse_words().
        pattern (str): Regular expression for the whole word.
        min_x, min_y (float): Ignore words to the left of or above this position.
        exclude_row (str): Ignore words in the same row as this word.

    Returns:
        tuple or None: (x, y), or None if the word is not found or there is more than one.
    """
    excluded = [y for word, _, y in words if exclude_row and re.fullmatch(exclude_row, word, re.IGNORECASE)]
    matches = [(x, y) for word, x, y in words
               if re.fullmatch(pattern, word, re.IGNORECASE) and x >= min_x and y >= min_y
               and not any(abs(y - row) < 0.015 for row in excluded)]
    return matches[0] if len(matches) == 1 else None


def find_nearest_word(words, pattern, x, y, min_y=0):
    """Find the word nearest to (x, y), for a menu item that can also be shown elsewhere on the screen."""
    matches = [(wx, wy) for word, wx, wy in words if re.fullmatch(pattern, word, re.IGNORECASE) and wy >= min_y]
    return min(matches, key=lambda m: (m[0] - x) ** 2 + (m[1] - y) ** 2) if matches else None


def gray_rows(image):
    """Mean brightness of each row of a small grey copy of a screenshot."""
    small = image.convert("L").resize((120, max(1, round(120 * image.height / image.width))))
    pixels = small.load()
    return [sum(pixels[x, y] for x in range(small.width)) / small.width for y in range(small.height)], small


def first_moving_band(before, after):
    """Middle of the first band of rows that changed between two screenshots, as a fraction of the height."""
    from PIL import ImageChops
    diff = ImageChops.difference(gray_rows(before)[1], gray_rows(after)[1]).point(lambda v: 255 if v > 25 else 0)
    pixels = diff.load()
    rows = [sum(1 for x in range(diff.width) if pixels[x, y]) / diff.width > 0.10 for y in range(diff.height)]
    top = next((y for y, changed in enumerate(rows) if changed), None)
    if top is None:
        return None
    bottom = top
    while bottom + 1 < len(rows) and rows[bottom + 1]:
        bottom += 1
    return (top + bottom + 1) / 2 / len(rows)


def darkened_top(before, after):
    """
    Top of the longest run of rows that got darker, as a fraction of the height.
    Showing the player controls darkens the whole player and nothing else.
    """
    rows_before, _ = gray_rows(before)
    rows_after, _ = gray_rows(after)
    dark = [b > 12 and a < b * 0.85 for b, a in zip(rows_before, rows_after)]
    best, y = None, 0
    while y < len(dark):
        if dark[y]:
            top, gap = y, 0
            while y < len(dark) and gap <= 2:
                gap = 0 if dark[y] else gap + 1
                y += 1
            if best is None or y - top > best[1] - best[0]:
                best = (top, y)
        y += 1
    return best[0] / len(dark) if best else None


def band_brightness_change(before, after, top, bottom):
    """Change in brightness of the rows between top and bottom (fractions of the height), e.g. -0.3 is 30% darker."""
    rows_before, _ = gray_rows(before)
    rows_after, _ = gray_rows(after)
    first, last = int(top * len(rows_before)), max(int(top * len(rows_before)) + 1, int(bottom * len(rows_before)))
    mean_before = sum(rows_before[first:last]) / (last - first)
    mean_after = sum(rows_after[first:last]) / (last - first)
    return (mean_after - mean_before) / mean_before if mean_before > 12 else 0


def is_fullscreen(viewport, screen_size):
    """
    True if the Stats for Nerds viewport ("2532x1170") fills the screen, False if it is the small player.
    None if the viewport is not known.
    """
    match = re.match(r"\s*(\d+)\s*x\s*(\d+)", viewport or "")
    if not match or not screen_size:
        return None
    return max(int(match.group(1)), int(match.group(2))) >= 0.9 * max(screen_size)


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

    def __init__(self, device, reader, video_id, duration, host, device_name, stats_interval, resolution=None):
        self.device = device
        self.reader = reader
        self.video_url = f"https://www.youtube.com/watch?v={video_id}"
        self.duration = duration
        self.server = f"http://{host}:5002"
        self.device_name = device_name
        self.stats_interval = stats_interval
        self.is_tablet = device.is_tablet
        self.resolution = resolution
        self.stop_event = threading.Event()
        self.player_top = None      # top of the player, as a fraction of the screen height
        self.screen_size = None     # screenshot size in pixels
        self.settings_at_usual_position = False  # the settings button was found only at its usual position
        self.stats_from_ocr = False  # Stats for Nerds was read from a screenshot
        self.screen_lines = []      # text of the last screenshot read, for the log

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

    def read_words(self):
        """Read the words on the screen and their positions from a screenshot."""
        try:
            result = subprocess.run(["tesseract", "stdin", "stdout", "--psm", "11", "tsv"],
                                    input=self.device.screenshot(), capture_output=True, timeout=20, check=True)
            return parse_words(result.stdout.decode("utf-8", errors="ignore"))
        except Exception as error:
            logger.warning("Unable to read the words on the screen: %s", error)
            return []

    def read_lines(self):
        """Read the lines of text that are visible on the screen, from a screenshot."""
        try:
            result = subprocess.run(["tesseract", "stdin", "stdout", "--psm", "11", "tsv"],
                                    input=self.device.screenshot(), capture_output=True, timeout=20, check=True)
            return parse_lines(result.stdout.decode("utf-8", errors="ignore"))
        except Exception as error:
            logger.warning("Unable to read the text on the screen: %s", error)
            return []

    def stats_from_screenshot(self):
        """
        Read Stats for Nerds from a screenshot. The accessibility read can miss it on some devices,
        as it can start below the player and scroll down the page.

        Returns:
            dict or None: The stats, or None if Stats for Nerds is not visible.
        """
        self.screen_lines = self.read_lines()
        stats = parse_stats(stats_lines(self.screen_lines))
        if stats and not self.stats_from_ocr:
            self.stats_from_ocr = True
            logger.info("Stats for Nerds is read from screenshots, as the screen read does not include it. "
                        "Text read: %s", [line for line in self.screen_lines if OCR_STAT_PATTERN.match(line)])
        return stats

    def read_stats(self):
        """
        Read Stats for Nerds from the screen.

        Returns:
            tuple: (stats or None, captions of the accessibility read)
        """
        self.screen_lines = []
        captions = self.reader.read()
        stats = parse_stats(captions)
        if stats is None and not is_ad_playing(captions):
            stats = self.stats_from_screenshot()
        return stats, captions

    def skip_ad(self, captions):
        """Tap Skip, but only if the button is available and its text is found exactly once."""
        if not any(SKIP_AD_PATTERN.match(caption) for caption in captions):
            return
        position = find_word(self.read_words(), r"skip", min_x=0.5)  # Skip is on the right of the player
        if position is None:
            logger.info("The Skip button was not clearly found, waiting for the ad to end")
            return
        logger.info("Skipping ad at (%.2f, %.2f)", *position)
        try:
            self.device.tap(*position)
        except Exception as error:
            logger.warning("Unable to tap the Skip button: %s", error)

    def wait_for_ads(self):
        """Wait until no ad is playing. Returns False if an ad is still playing after AD_WAIT seconds."""
        end_time = time.monotonic() + AD_WAIT
        clear_reads = 0
        while True:
            captions = self.reader.read()
            if is_ad_playing(captions):
                clear_reads = 0
                self.skip_ad(captions)
            elif captions:
                clear_reads += 1
                if clear_reads == 2:  # one clear read can be the gap between two ads
                    return True
            if time.monotonic() >= end_time or self.wait_or_stop(1):
                return False

    def tap_text(self, text, fx, fy):
        """Tap text found on the screen, or the given position if it is not found."""
        try:
            self.device.tap_element(text)
        except Exception as error:
            logger.info("'%s' was not found on the screen (%s), using its usual position", text, error)
            self.device.tap(fx, fy)

    def screenshot(self):
        from PIL import Image
        image = Image.open(io.BytesIO(self.device.screenshot()))
        self.screen_size = image.size
        return image

    def player_position(self, from_right, from_top):
        """Screen position of a point in the player, given in points from its right edge and top."""
        width, height = self.screen_size
        scale = 2 if self.is_tablet else 3  # screenshot pixels per point
        return 1 - from_right * scale / width, self.player_top + from_top * scale / height

    def show_controls_in_known_player(self):
        """
        Show the player controls when the top of the player is already known.

        No screen read is needed, so the page under the player does not scroll.

        Returns:
            bool: True if the controls are shown.
        """
        width, height = self.screen_size
        top = self.player_top
        bottom = top + width * 9 / 16 / height  # the player is 16:9 and as wide as the screen
        for _ in range(2):
            before = self.screenshot()
            self.device.tap(0.50, (top + bottom) / 2)
            after = self.screenshot()
            change = band_brightness_change(before, after, top, bottom)
            if change < -0.12:
                return True  # the player got darker, the controls are shown
            # Brighter: the controls were shown and the tap hid them, so tap again
        return False

    def show_controls(self):
        """
        Show the player controls and find the top of the player.

        Returns:
            bool: True if the controls are shown and the top of the player is known.
        """
        if self.player_top is not None and self.screen_size and self.show_controls_in_known_player():
            return True
        if any("Hides player controls" in caption for caption in self.reader.read()):
            time.sleep(4)  # wait for the controls to hide, tapping now would hide them
        before = self.screenshot()
        time.sleep(0.6)
        after = self.screenshot()
        middle = first_moving_band(before, after)  # the playing video
        if middle is None:
            logger.info("The video is not moving, the player was not found")
            return False
        self.device.tap(0.50, middle)
        shown = self.screenshot()
        top = darkened_top(after, shown)
        if top is None:
            logger.info("The player controls did not appear")
            return False
        self.player_top = top
        return True

    def enter_fullscreen(self):
        """Switch the video to full screen, and check it using the viewport in Stats for Nerds."""
        for attempt in range(1, FULLSCREEN_TRIES + 1):
            if self.player_top is not None and self.show_controls():
                width, height = self.screen_size
                player_height = width * 9 / 16 / (2 if self.is_tablet else 3)  # in points, the player is 16:9
                self.device.tap(*self.player_position(FULLSCREEN_FROM_RIGHT, player_height - FULLSCREEN_ABOVE_BOTTOM))
            else:
                self.device.tap(0.50, 0.20)  # show the player controls
                time.sleep(0.4)
                self.device.tap(*((0.966, 0.377) if self.is_tablet else (0.94, 0.255)))
            time.sleep(1.5)
            viewport = (self.read_stats()[0] or {}).get("Viewport")
            fullscreen = is_fullscreen(viewport, self.screen_size)
            if fullscreen is not False:
                return  # full screen, or the viewport is not shown and it cannot be checked
            logger.info("The video is not in full screen yet, viewport %s (%d/%d)", viewport, attempt, FULLSCREEN_TRIES)
            if self.should_stop():
                return
        logger.warning("The video could not be switched to full screen. Stats are collected in the small player.")

    def open_player_settings(self):
        """
        Open the player settings and check that the menu is open.

        Returns:
            list or None: The words on the screen, or None if the menu did not open.
        """
        if self.settings_at_usual_position:
            # On this device the button was found only at its usual position before, so try it first
            self.player_top = None
            self.tap_settings_at_usual_position()
            words = self.read_words()
            if find_word(words, r"quality") or find_word(words, r"captions"):
                return words
            logger.info("The player settings did not open at the usual position of the button")
        for attempt in range(1, SETTINGS_TRIES + 1):
            if self.show_controls():
                self.device.tap(*self.player_position(SETTINGS_FROM_RIGHT, SETTINGS_BELOW_TOP))
                time.sleep(1.2)
                words = self.read_words()
                if find_word(words, r"quality") or find_word(words, r"captions"):
                    return words
            logger.info("The player settings did not open (%d/%d)", attempt, SETTINGS_TRIES)
            if self.should_stop():
                return None
        # Last try: the positions from Cesium's YouTube test (youtube_automation_driverless.py)
        self.player_top = None
        self.tap_settings_at_usual_position()
        words = self.read_words()
        if find_word(words, r"quality") or find_word(words, r"captions"):
            if not self.settings_at_usual_position:
                self.settings_at_usual_position = True
                logger.info("The player settings opened at the usual position of the button. "
                            "This position is tried first from now on.")
            return words
        logger.warning("The player settings could not be opened")
        return None

    def tap_settings_at_usual_position(self):
        if self.is_tablet:
            self.device.tap(0.50, 0.50)  # show the player controls
            time.sleep(0.5)
            self.device.tap(0.958, 0.035)
        else:
            self.device.tap(0.50, 0.20)  # show the player controls
            time.sleep(0.4)
            self.device.tap(0.93, 0.10)
        time.sleep(1.2)

    def tap_stats_for_nerds(self, fx, fy):
        """Tap Stats for nerds. Raises SetupError if its menu is open but it is not in the menu."""
        captions = self.reader.read()
        if (not any(STATS_ITEM_PATTERN.match(caption) for caption in captions)
                and any(STATS_MENU_PATTERN.match(caption) for caption in captions)):
            raise SetupError("Stats for nerds is not in the YouTube player menu. Turn it on in YouTube "
                             "(Settings > General > Stats for nerds) and run the test again.")
        self.tap_text("Stats for nerds", fx, fy)

    def open_stats_for_nerds(self):
        words = self.open_player_settings()
        if words is None:
            return
        # "More" is in the settings menu, the one nearest to the settings button
        settings_x, settings_y = (self.player_position(SETTINGS_FROM_RIGHT, SETTINGS_BELOW_TOP)
                                  if self.player_top is not None else (0.9, 0.1))
        position = find_nearest_word(words, r"more", settings_x, settings_y, min_y=settings_y)
        if position is None:
            position = (0.580, 0.247) if self.is_tablet else (0.20, 0.92)
            logger.info("'More' was not found on the screen, using its usual position")
        self.device.tap(*position)
        time.sleep(1.2)
        self.tap_stats_for_nerds(*((0.576, 0.296) if self.is_tablet else (0.30, 0.92)))
        time.sleep(1)

    def set_resolution(self):
        """
        Select the resolution from Quality > Advanced in the player settings.

        Returns:
            bool: False if an option is not clearly found. A menu can still be open.
        """
        words = self.open_player_settings()
        if words is None:
            return False
        for name, pattern, min_y in (("Quality", r"quality", 0.4), ("Advanced", r"advanced", 0.4),
                                     (self.resolution, rf"{self.resolution}\d*", 0.25)):
            # "1080p Premium" needs a YouTube Premium account
            if name != "Quality":
                words = self.read_words()
            position = find_word(words, pattern, min_y=min_y, exclude_row=r"premium|current")
            if position is None and name == self.resolution:
                self.device.swipe(0.50, 0.85, 0.50, 0.65)  # lower resolutions can be further down the list
                time.sleep(1)
                words = self.read_words()
                position = find_word(words, pattern, min_y=min_y, exclude_row=r"premium|current")
            if position is None:
                logger.warning("'%s' was not clearly found in the menu. Words on the screen: %s",
                               name, [word for word, _, y in words if y >= min_y][:40])
                return False
            logger.info("Selecting '%s' at (%.2f, %.2f)", name, *position)
            self.device.tap(*position)
            time.sleep(1.5)
        return True

    def start_playback(self):
        """Open the video in full screen. Returns True only when Stats for Nerds is visible."""
        attempts = START_ATTEMPTS + (1 if self.resolution else 0)  # one more, in case the resolution cannot be set
        for attempt in range(1, attempts + 1):
            logger.info("Opening %s (attempt %d/%d)", self.video_url, attempt, attempts)
            try:
                self.close_youtube()
                if self.wait_or_stop(1):
                    return False
                self.device.launch_app(YOUTUBE_BUNDLE_ID, url=self.video_url)
                if self.wait_or_stop(4):
                    return False
                ads_ended = self.wait_for_ads()
                if self.should_stop():
                    return False
                if not ads_ended:
                    # Tapping the player settings during an ad can open the ad's own menu
                    logger.warning("An ad is still playing or the screen could not be read. Opening the video again.")
                    continue
                if self.resolution and not self.set_resolution():
                    logger.warning("%s could not be set. Opening the video again without setting the resolution.",
                                   self.resolution)
                    self.resolution = None
                    continue

                # Stats for Nerds is opened before full screen, where the player is found the same way on all devices
                self.open_stats_for_nerds()
                stats, captions = self.read_stats()
                if stats:
                    self.enter_fullscreen()
                    logger.info("Stats for Nerds is visible")
                    return True
                logger.warning("Stats for Nerds is not visible. Text on the screen: %s", captions[:40])
                if self.screen_lines:
                    logger.warning("Text visible in a screenshot: %s", self.screen_lines[:60])
            except SetupError as error:
                logger.error("%s", error)
                return False
            except Exception as error:
                if "never answered" in str(error):
                    logger.error("Cesium could not open YouTube (%s). This happens when a YouTube update is waiting "
                                 "in the App Store. Update YouTube in the App Store on this device and run the test "
                                 "again.", error)
                    return False
                if "is not installed" in str(error):
                    logger.error("The YouTube app (%s) is not installed on this device. Install it, open it once "
                                 "and run the test again.", YOUTUBE_BUNDLE_ID)
                    return False
                logger.error("Unable to start the video: %s", error)
            if self.should_stop():
                return False
        logger.error("Stats for Nerds could not be opened after %d attempts. The text on the screen after each "
                     "attempt is in this log. Check that Stats for nerds is turned on in YouTube (Settings > "
                     "General) and no sign-in or consent screen is open.", attempts)
        return False

    def collect_stats(self):
        samples = misses = restarts = resolution_samples = 0
        end_time = time.monotonic() + self.duration
        logger.info("Collecting stats for %d seconds", self.duration)
        while time.monotonic() < end_time and not self.should_stop():
            stats, captions = self.read_stats()
            if stats:
                if samples == 0:
                    # Keeps the original text in the log, to check the values in the report against it
                    logger.info("First Stats for Nerds sample: %s",
                                captions if parse_stats(captions) else
                                [line for line in self.screen_lines if OCR_STAT_PATTERN.match(line)])
                self.post_stats(stats)
                samples += 1
                resolution_samples += stats.get("CurrentRes") == self.resolution
                misses = 0
            elif is_ad_playing(captions):
                logger.info("An ad is playing")
            else:
                misses += 1
                logger.warning("Stats for Nerds not found (%d/%d)", misses, MAX_MISSES)
                if misses == MAX_MISSES:
                    logger.warning("Text on the screen: %s", captions[:40])
                    logger.warning("Text visible in a screenshot: %s", self.screen_lines[:60])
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
        if self.resolution:
            logger.info("The video played in %s in %d of %d sample(s)", self.resolution, resolution_samples, samples)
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
    parser.add_argument("--res", default="Auto", help="Resolution such as 1080p, or Auto (default)")
    parser.add_argument("--stats_interval", type=float, default=3, help="Seconds between stats samples (default: 3)")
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

        try:
            import pymobiledevice3  # noqa: F401
        except ImportError as error:
            logger.error("%s. pymobiledevice3 is not installed for %s. Run update_dependencies.py, "
                         "or run this with a Python that has it.", error, sys.executable)
            return 1
        try:
            import cesium_ios
            from cesium_ios import IOSDevice
        except ImportError as error:
            logger.error("%s. The Cesium SDK (cesium_ios) is not installed for %s. Install Cesium with "
                         "'sudo ./setup.sh --lanforge', which installs the SDK into LANforge's Python, "
                         "and run the test again.", error, sys.executable)
            return 1
        logger.info("Using the Cesium SDK %s from %s", getattr(cesium_ios, "__version__", "(unknown version)"),
                    os.path.dirname(cesium_ios.__file__))

        if args.udid not in IOSDevice.get_connected_devices():
            logger.error("This iOS device is not connected to this machine. Run the test on the LANforge it is "
                         "plugged into, and check that Cesium is running there.")
            return 1

        device = IOSDevice(udid=args.udid)
        resolution = args.res.strip().lower()
        if resolution == "auto":
            resolution = None
        elif not re.fullmatch(r"\d{3,4}p", resolution) or device.is_tablet:
            logger.warning("--res %s cannot be set on this device. YouTube will choose the resolution.", args.res)
            resolution = None

        test = YouTubeIosTest(
            device=device, reader=ScreenReader(args.udid), video_id=video_id,
            duration=args.duration * 60, host=args.host, device_name=args.device_name,
            stats_interval=args.stats_interval, resolution=resolution)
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
