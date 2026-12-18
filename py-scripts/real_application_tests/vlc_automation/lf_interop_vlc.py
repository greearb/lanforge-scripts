#!/usr/bin/env python3
"""
NAME: lf_interop_vlc.py

PURPOSE:
lf_interop_vlc.py sets up a VLC media streaming interoperability test using LANforge.
It streams video -- from a clustered host device, from this LANforge machine itself
(--host_media), or from an external/WAN source (--external_source) -- to multiple
Windows/Linux/macOS/Android client devices over Wi-Fi multicast, and reports per-device
playback stats (frames displayed/lost, bitrate, buffering events).

EXAMPLE-1:
Stream a video from a specific clustered host resource to the selected clients:
python3 lf_interop_vlc.py --video_name 'C:\\Users\\Administrator\\Downloads\\sample.mp4' --duration 300 --mcast_port 1234 --mcast_addr 239.255.0.1 --host_res 1.13 --server_ip 192.168.0.57

EXAMPLE-2:
Same, but let the script pick the first non-Android selected device as host:
python3 lf_interop_vlc.py --video_name 'C:\\Users\\Administrator\\Downloads\\sample.mp4' --duration 300 --mcast_port 1234 --mcast_addr 239.255.0.1 --server_ip 192.168.0.57

EXAMPLE-3:
Run with every selected device as a client only (no host is started):
python3 lf_interop_vlc.py --duration 300 --mcast_port 1234 --mcast_addr 239.255.0.1 --server_ip 192.168.0.57

EXAMPLE-4:
Nokia/WAN-hosted external multicast source -- guarantees no clustered device is ever
picked as host, even if --host_res/--video_name are also passed:
python3 lf_interop_vlc.py --duration 300 --mcast_addr 239.255.0.1 --mcast_port 1234 --server_ip 192.168.0.57 --external_source

EXAMPLE-5:
Host two media files locally on this LANforge machine, rotating between them every 60s
(--host_media/--host_iface/--host_rotate), with laptop clients in simple playback mode
(--client_simple) and Android clients in simple/no-UI mode (--android_simple):
python3 lf_interop_vlc.py --mgr 192.168.207.75 --server_ip 192.168.207.75 \
    --mcast_addr 239.255.0.1 --mcast_port 1234 \
    --host_media "/home/lanforge/QA_TEST_VIDEO.mp4,/home/lanforge/testvideo.mp4" \
    --host_iface eth1 --host_rotate --client_script_dir /Users/lanforge --client_simple \
    --switch_mode time --switch_value 60 --external_source --android_simple --duration 120

EXAMPLE-6:
Robot run: measure for 60s at each point (and at each rotation angle, if given):
python3 lf_interop_vlc.py --mgr 192.168.207.75 --server_ip 192.168.207.75 --external_source \
    --device_list 1.13,1.14 --duration 60 --do_robo --robo_ip 192.168.200.101 \
    --coordinates 1,2,3 --rotations 0,90

EXAMPLE-7:
Continuous robot run: keep the video playing while the robot goes through the points twice:
python3 lf_interop_vlc.py --mgr 192.168.207.75 --server_ip 192.168.207.75 --external_source \
    --device_list 1.13,1.14 --do_robo --robo_ip 192.168.200.101 --coordinates 1,2,3 \
    --measurement_mode continuous --cycles 2

EXAMPLE-8:
Band steering: as above, and report each client's BSSID changes:
python3 lf_interop_vlc.py --mgr 192.168.207.75 --server_ip 192.168.207.75 --external_source \
    --device_list 1.13,1.14 --do_robo --robo_ip 192.168.200.101 --coordinates 1,2,3 \
    --do_bandsteering --bssids 94:A6:7E:74:26:22,94:A6:7E:74:26:31 --cycles 2

EXAMPLE-9:
Roaming: report each client's moves between mesh nodes:
python3 lf_interop_vlc.py --mgr 192.168.207.75 --server_ip 192.168.207.75 --external_source \
    --device_list 1.13,1.14 --do_robo --robo_ip 192.168.200.101 --coordinates root,node1,node2 \
    --do_roaming --cycles 2 \
    --bssids '{"root":{"2g":"94:A6:7E:74:26:22","5g":"94:A6:7E:74:26:31"},"node1":{"5g":"94:A6:7E:74:27:31"}}'

SCRIPT_CLASSIFICATION: Test

NOTES:
1. Use './lf_interop_vlc.py --help' to see full command line usage and options.
2. --duration and --switch_value (in "time" switch mode) are both in seconds.
3. If --host_res/--video_name/devices aren't given, the script interactively lists
   available resources and prompts you to select which ones to use.
4. --external_source and --host_media are independent: --external_source only controls
   whether a clustered resource is picked as host; --host_media additionally makes this
   LANforge machine itself serve the stream, so the two are commonly used together.
5. --device_list selects the devices without prompting. The web UI passes it together
   with --do_webUI, --report_dir and --testname.
"""

import sys
import os
import threading
import time
import importlib
import logging
import argparse
import subprocess
import struct
from datetime import datetime, timedelta
import pandas as pd
import requests
from tabulate import tabulate
from flask import Flask, request, jsonify
import socket
import json
import shutil
import tempfile
import base64
import csv
import glob
import html as html_lib
import re
from collections import Counter
from html import escape

if sys.version_info[0] != 3:
    print("This script requires Python3")
    exit()

sys.path.append(os.path.join(os.path.abspath(__file__ + "../../../")))


def _add_repo_root_to_path():
    """Put the lanforge-scripts root (the folder holding py-json) on sys.path.

    The line above only works for scripts sitting directly in py-scripts/. This
    script lives deeper (py-scripts/real_application_tests/vlc_automation/), so
    walk up from this file until py-json is found. That makes the script run
    from any shell without PYTHONPATH being set. py-scripts/ is added as well,
    for the report_v2 package, and py-json for the modules the background ping uses.
    """
    folder = os.path.dirname(os.path.abspath(__file__))
    while True:
        if os.path.isdir(os.path.join(folder, "py-json")):
            for path in (folder, os.path.join(folder, "py-scripts"), os.path.join(folder, "py-json")):
                if path not in sys.path:
                    sys.path.append(path)
            return
        parent = os.path.dirname(folder)
        if parent == folder:
            return
        folder = parent


_add_repo_root_to_path()
realm = importlib.import_module("py-json.realm")
Realm = realm.Realm

lf_report = importlib.import_module("report_v2.lf_report_v2").lf_report

lf_graph = importlib.import_module("report_v2.lf_graph_v2")
lf_bar_graph_horizontal = lf_graph.lf_bar_graph_horizontal
lf_bar_graph = lf_graph.lf_bar_graph

lf_logger_config = importlib.import_module("py-scripts.lf_logger_config")

robo_base_class = importlib.import_module("py-scripts.lf_base_robo")
floor_plan_markers = importlib.import_module("py-scripts.lf_floor_plan_markers")
FloorPlanMarkers = floor_plan_markers.FloorPlanMarkers

logger = logging.getLogger(__name__)

# MACs Android reports when the interop app can't read the real one (no Location
# permission / MAC randomisation). Every phone in that state shares them, so never match on them.
PLACEHOLDER_MACS = {"", "00:00:00:00:00:00", "02:00:00:00:00:00", "none"}

# Host-rotation switch statistics: the "post" snapshot is the first client sample this many
# seconds after the new stream is confirmed; a sample older/later than SNAPSHOT_MAX_AGE_S
# from its target is not used (the table then shows n/a instead of a misleading number).
POST_SWITCH_DELAY_S = 8
SNAPSHOT_MAX_AGE_S = 10
SERIES_MAX_SAMPLES = 5000

ROBOT_CLIENT_DURATION = 999999
SERIES_MAX_SAMPLES_ROBOT = 200000
SAMPLE_INTERVAL_S = 3
# Playback counters older than this are not attributed to a sample.
STATS_MAX_AGE_S = 15
CLIENT_START_TIMEOUT_S = 60
CLIENT_START_WAIT_NO_STATS_S = 15
CLIENT_RELEASE_WAIT_S = 20
COORDINATE_DWELL_S = 10
LIVE_VIEW_TIMEOUT_S = 60
LIVE_VIEW_TITLES = {"bitrate": "Input Bitrate (kb/s)", "rssi": "RSSI (dBm)"}

ROBO_CSV_HEADERS = ["TimeStamp", "Device", "Port", "Coordinate", "Angle", "BSSID", "Channel", "RSSI",
                    "X", "Y", "From_Coord", "To_Coord",
                    "Frames_Displayed", "Frames_Lost", "Buffers_Lost", "Bitrate_kbps"]
STATS_CSV_HEADERS = ["TimeStamp", "Device", "Port", "Device_Type", "MAC", "Channel", "RSSI", "Link_Rate",
                     "Active_Stream", "Video_Decoded", "Audio_Decoded", "Frames_Displayed", "Frames_Lost",
                     "Buffers_Played", "Buffers_Lost", "Discontinuities", "Bitrate_kbps",
                     "Framerate_fps", "Stall_Events"]
BSSID_PATTERN = re.compile(r"^([0-9A-F]{2}:){5}[0-9A-F]{2}$")

# Path of the run log mirrored by setup_run_log(); copied into <report>/log/ at the end.
RUN_LOG_PATH = None


# BaseException, not Exception: the shared robot class catches Exception around its loops and
# would otherwise swallow the stop and keep going.
class RobotStopRequested(BaseException):
    """Raised to end a robot run that was stopped."""


def parse_roaming_bssids(text):
    """Read the --do_roaming form of --bssids, {node: {band: bssid}}. Raises ValueError."""
    example = '{"root":{"2g":"AA:BB:CC:DD:EE:11","5g":"AA:BB:CC:DD:EE:22"},"node1":{"2g":"AA:BB:CC:DD:EE:33"}}'
    try:
        data = json.loads(text or "")
    except ValueError as e:
        raise ValueError(f"--bssids must be a JSON string like '{example}' with --do_roaming: {e}")
    if not (isinstance(data, dict) and data and all(isinstance(b, dict) and b for b in data.values())):
        raise ValueError(f"--bssids must map each node to its band BSSIDs, like '{example}'")
    mapping = {}
    seen = set()
    for node, bands in data.items():
        mapping[node] = {}
        for band, bssid in bands.items():
            value = str(bssid).strip().upper()
            if not BSSID_PATTERN.match(value):
                raise ValueError(f"--bssids: '{bssid}' ({node} {band}) is not a BSSID")
            if value in seen:
                raise ValueError(f"--bssids: {value} is listed more than once")
            seen.add(value)
            mapping[node][band] = value
    return mapping


def is_associated(bssid):
    return bool(BSSID_PATTERN.match(bssid)) and bssid != "00:00:00:00:00:00"


def counter_increase(values):
    """Total growth of a cumulative counter across samples, tolerating counter resets
    (VLC restarts its counters when the input changes). None without any value."""
    present = [v for v in values if v is not None]
    if not present:
        return None
    total = 0
    for prev, cur in zip(present, present[1:]):
        total += cur - prev if cur >= prev else cur
    return total


def mean_of(values):
    present = [v for v in values if v is not None]
    return round(sum(present) / len(present), 1) if present else None


def unique_text(values):
    """Distinct usable values in order of appearance, joined for a table cell."""
    seen = []
    for v in values:
        if v not in ("NA", "", None) and str(v) not in seen:
            seen.append(str(v))
    return ", ".join(seen) if seen else "NA"


def show_number(value):
    return "n/a" if value is None else f"{value:g}"


LOG_FORMAT = "%(asctime)s %(levelname)-8s %(message)s  [%(filename)s:%(lineno)d]"
LOG_DATE_FORMAT = "%Y-%m-%d %H:%M:%S"


def use_readable_log_times():
    """Show the console log lines with a date and time instead of the epoch seconds the shared
    logger setup prints."""
    for handler in logging.getLogger().handlers:
        if isinstance(handler, logging.StreamHandler) and not isinstance(handler, logging.FileHandler):
            handler.setFormatter(logging.Formatter(LOG_FORMAT, LOG_DATE_FORMAT))


def setup_run_log():
    """Mirror everything logged during this run into one file, so it can be saved next to
    the report for later debugging."""
    global RUN_LOG_PATH
    try:
        path = os.path.join(tempfile.gettempdir(),
                            f"vlc_run_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{os.getpid()}.log")
        handler = logging.FileHandler(path, encoding="utf-8")
        handler.setFormatter(logging.Formatter(LOG_FORMAT, LOG_DATE_FORMAT))
        logging.getLogger().addHandler(handler)
        if not logger.propagate:
            logger.addHandler(handler)
        RUN_LOG_PATH = path
    except Exception as e:
        logger.warning(f"[LOG] Could not start the run log file: {e}")


class VLCStream(Realm):
    def __init__(self,
                 manager_ip=None,
                 port=8080,
                 mcast_addr="239.255.0.1",
                 mcast_port="1234",
                 host_res=None,
                 video_name=None,
                 duration=60,
                 fserver="localhost",
                 fport=5959,
                 extra_streams=None,
                 switch_mode="time",
                 switch_value=30,
                 external_source=False,
                 adb_map=None,
                 android_no_stats=False,
                 android_simple=False,
                 host_media=None,
                 host_iface=None,
                 host_gui=False,
                 host_vb=None,
                 host_rotate=False,
                 android_script=None,
                 client_script_dir=None,
                 client_simple=False,
                 post_switch_delay=POST_SWITCH_DELAY_S,
                 device_list=None,
                 do_webui=False,
                 report_dir=None,
                 test_name=None,
                 do_robo=False,
                 robo_ip=None,
                 coordinates=None,
                 rotations=None,
                 measurement_mode="per_point",
                 cycles=1,
                 do_bandsteering=False,
                 bssids=None,
                 robot_wait_duration=1,
                 get_live_view=False,
                 total_floors=0,
                 robo_coordinates_json=None,
                 do_roaming=False,
                 roaming_bssids=None,
                 wifi_analysis=False,
                 enable_bg_ping=False,
                 bg_ping_target=None,
                 bg_ping_interval=1.0,
                 _debug_on=False):
        super().__init__(lfclient_host=manager_ip,
                         debug_=_debug_on)
        self.manager_ip = manager_ip
        self.manager_port = port
        # Wi-Fi message analysis and a ping from the clients, both running next to the stream
        self.wifi_analysis_enabled = wifi_analysis
        self.wifi_analysis = None
        self.wifi_analysis_stats = {}
        self.wifi_analysis_log = None
        self.enable_bg_ping = enable_bg_ping
        self.bg_ping_target = bg_ping_target
        self.bg_ping_interval = bg_ping_interval
        self.background_ping = None
        self.background_ping_stopped = False
        self.devices_data = {}
        self.generic_endps_profile = self.new_generic_endp_profile()
        self.generic_endps_profile.type = 'generic'
        self.generic_endps_profile.cmd = ' '
        self.result_json = {}
        self.stop_time = None
        self.start_time = None
        self.mcast_addr = mcast_addr
        self.mcast_port = mcast_port
        self.host_res = host_res
        self.video_name = video_name
        self.duration = duration
        self.fserver = fserver
        self.fport = fport
        # Extra (ip, port) streams beyond mcast_addr/mcast_port for laptop-client
        # switching -- 0 to 4 entries (5 streams total max).
        self.extra_streams = extra_streams or []
        self.switch_mode = switch_mode
        self.switch_value = switch_value
        # True for Nokia/WAN-hosted sources: no device from this run's pool is
        # ever selected as host (see get_resource_data).
        self.external_source = external_source
        # Manual ANDROID_RESOURCE_ID -> adb_id overrides (see get_resource_data).
        self.adb_map = adb_map or {}
        # Skip Android UI stat-scraping -- the gestures can disturb playback.
        self.android_no_stats = android_no_stats
        # Playback-only Android mode: plain adb, no uiautomator2, no stats.
        self.android_simple = android_simple
        # Local multicast hosting on this machine (LANforge), so one command
        # both serves the streams and runs the client test.
        self.host_media = host_media or []
        # Accept several interfaces since one can only reach its own subnet
        # (e.g. laptops on one, phones on another).
        if isinstance(host_iface, str):
            self.host_ifaces = [i.strip() for i in host_iface.split(",") if i.strip()]
        else:
            self.host_ifaces = list(host_iface or [])
        self.host_iface = self.host_ifaces[0] if self.host_ifaces else None
        self.host_gui = host_gui
        self.host_vb = host_vb
        self.host_procs = []
        # Host-side rotation: play each media file in turn on the SAME group,
        # stopping one before the next -- works even on Android, which can't switch client-side.
        self.host_rotate = host_rotate
        # Absolute path to vlc_android.py -- a relative path can resolve against
        # LANforge's working dir and run a stale copy. Defaults to the copy beside this script.
        self.android_script = android_script or os.path.join(
            os.path.dirname(os.path.abspath(__file__)), "vlc_android.py")
        # Directory holding ctvlc.py/ctvlc.bash on the laptop clients -- needed since
        # LANforge runs generic endpoints from its own working dir, not the script's.
        self.client_script_dir = (client_script_dir or "").rstrip("/")
        # Laptop clients play only -- no RC socket, no stats.
        self.client_simple = client_simple
        # Seconds after a host-rotation switch before the post-switch stats snapshot.
        self.post_switch_delay = post_switch_delay
        self.run_stamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        self.rotation_t0 = None
        self.rotate_stop = threading.Event()
        self.rotate_thread = None
        self.current_media_idx = 0
        self.app = Flask(__name__)
        self.stats = {}
        # Every stats sample per client, stamped on arrival: [{"t": epoch, "stats": {...}}].
        # self.stats keeps only the latest; transition pre/post snapshots come from this.
        self.series = {}
        self.series_lock = threading.Lock()
        self.transitions = {}
        self.android_errors = {}
        # Resource ids ("1.13") to test; when given, nothing is asked interactively.
        self.device_list = [d.strip() for d in (device_list or "").split(",") if d.strip()]
        self.do_webui = do_webui
        self.report_dir = report_dir
        self.test_name = test_name
        self.stop_signal = False
        self.do_roaming = do_roaming
        self.do_bandsteering = do_bandsteering
        self.do_robo = do_robo or do_roaming or do_bandsteering
        self.robo_ip = robo_ip
        self.coordinates = list(coordinates or [])
        self.cycles = cycles
        # {node: {band: bssid}}, as returned by parse_roaming_bssids()
        self.roaming_bssids = roaming_bssids or {}
        self.bssid_to_node = {bssid: node for node, bands in self.roaming_bssids.items()
                              for bssid in bands.values()}
        # Band steering and roaming always keep moving; there is nothing to measure per point.
        self.continuous = do_bandsteering or do_roaming or measurement_mode == "continuous"
        self.rotations = [] if self.continuous else list(rotations or [])
        self.bssids = [b.strip().upper() for b in (bssids or []) if b.strip()]
        if do_roaming:
            self.bssids = list(self.bssid_to_node)
        self.robot_wait_duration = robot_wait_duration
        self.get_live_view = get_live_view
        self.total_floors = total_floors
        if self.do_robo:
            self.floor_plan = FloorPlanMarkers(FloorPlanMarkers.parse_json(robo_coordinates_json),
                                               selected_coordinates=self.coordinates)
        self.robo = None
        self.robo_coordinate = ""
        self.robo_angle = ""
        self.robo_measuring = False
        self.robo_finished = False
        # (from, to) of the leg in progress; it lasts until the robot sets off again.
        self.robo_leg = ("", "")
        # (cycle number, start, end) of every completed cycle.
        self.cycle_log = []
        self.robo_reached = []
        self.robo_unreachable = []
        # Per-point mode: one entry per completed measurement window.
        self.robo_windows = []
        # Every recorded sample, in time order.
        self.robo_rows = []
        self.robo_data_dir = None
        self.robo_csv_files = []
        self.sampler_stop = threading.Event()
        self.sampler_thread = None
        # Set when a robot run is over, to tell the clients to close VLC.
        self.release_clients = False
        self.series_limit = SERIES_MAX_SAMPLES_ROBOT if self.do_robo else SERIES_MAX_SAMPLES

    @property
    def client_duration(self):
        """Seconds hosts and clients are told to play. A robot run ends when the robot is done."""
        return ROBOT_CLIENT_DURATION if self.do_robo else self.duration

    def update_webui_running_json(self, values):
        """Merge `values` into the web UI's running JSON of this test instance."""
        path = os.path.join(self.report_dir, "..", "..", "Running_instances", f"{self.manager_ip}_{self.test_name}_running.json")
        try:
            with open(path) as fh:
                data = json.load(fh)
            data.update(values)
            with open(path, "w") as fh:
                json.dump(data, fh, indent=4)
        except (OSError, ValueError) as e:
            logger.warning(f"[WEBUI] Could not update {path}: {e}")

    def update_webui_devices(self):
        """Tell the web UI which devices were configured for this run."""
        types = [d['device type'] for d in self.devices_data.values()]
        self.update_webui_running_json({
            "configured_devices": [d.get('hostname') for d in self.devices_data.values()],
            "device_list": [f"{d.get('hostname')} ({d['device type']})" for d in self.devices_data.values()],
            "no_of_devices": (f"Total({len(types)}) : W({types.count('Windows')}),"
                              f"L({types.count('Linux/Interop')}),M({types.count('Mac OS')}),"
                              f"A({types.count('Android')})"),
            "configuration_status": "configured",
        })

    def stop_requested(self):
        """True once the web UI asked this run to stop."""
        if self.stop_signal:
            return True
        if not self.do_webui:
            return False
        try:
            with open(os.path.join(self.report_dir, "..", "..", "Running_instances", f"{self.manager_ip}_{self.test_name}_running.json")) as fh:
                status = json.load(fh).get("status", "Running")
        except (OSError, ValueError):
            # Missing or half-written file is not a stop request.
            return False
        return status != "Running"

    def live_client_stats(self):
        """Latest playback counters per client device, for the web UI's live charts."""
        data = {}
        # Per-point robot runs also tell the web UI where the robot is measuring, for the live heatmaps
        wifi = self.robo_wifi_stats() if self.do_robo and self.get_live_view else {}
        for eid, device in list(self.devices_data.items()):
            if self.host_res and self.host_res == eid:
                continue
            name = device.get("hostname") or eid
            if name in data:
                name = f"{name} ({eid})"
            stats = self.stats.get(eid) or {}
            data[name] = {
                "frames_displayed": self._to_num(stats.get("frames_displayed")),
                "frames_lost": self._to_num(stats.get("frames_lost")),
                "buffers_played": self._to_num(stats.get("buffers_played")),
                "buffers_lost": self._to_num(stats.get("buffers_lost")),
                "bitrate": self._sample_metrics(stats).get("bitrate"),
            }
            if wifi:
                data[name].update({
                    "rssi": self._to_num(wifi.get(eid, {}).get("RSSI")),
                    "current_cord": self.robo_coordinate if self.robo_measuring else "",
                    "current_angle": self.robo_angle if self.robo_angle != "" else 0,
                    "rotations_enabled": bool(self.rotations),
                    "robo_finished": self.robo_finished,
                })
        return data

    def get_port_data(self, resource_data):
        # Only returns real device ports that are not phantom and are up.
        # TODO: add an option to also detect down ports.
        resource_id = list(resource_data.keys())
        ports = self.json_get('/ports/all')['interfaces']
        matched_resources = set()
        for port_data_dict in ports:
            port_id = list(port_data_dict.keys())[0]
            port_id_parts = port_id.split('.')
            resource = port_id_parts[0] + '.' + port_id_parts[1]

            # Skip any non-real devices we have decided to not track
            if resource not in resource_id:
                continue

            # Need to unpack resource data dict of encapsulating dict that contains it
            port_data_dict = port_data_dict[port_id]

            if 'phantom' not in port_data_dict or 'down' not in port_data_dict or 'parent dev' not in port_data_dict:
                logger.error('Malformed json response for endpoint /ports/all')
                raise ValueError('Malformed json response for endpoint /ports/all')

            # Skip phantom or down ports
            if port_data_dict['phantom'] or port_data_dict['down']:
                continue

            # TODO: Support more than one station per real device
            if port_data_dict['parent dev'] != 'wiphy0':
                continue

            if resource in resource_data:
                matched_resources.add(resource)
                self.devices_data[port_id] = {'device type': None, 'cmd': None, 'ip': None}
                self.devices_data[port_id]['device type'] = resource_data[resource]['device type']
                self.devices_data[port_id]['ip'] = resource_data[resource]['ctrl-ip']
                # WiFi station's own address (distinct from ctrl-ip) -- clients must join
                # multicast on this or the OS picks Ethernet and receives nothing.
                self.devices_data[port_id]['sta_ip'] = port_data_dict.get('ip')
                self.devices_data[port_id]['hostname'] = resource_data[resource]['hostname'] if resource_data[resource]['device type'] != 'Android' else resource_data[resource]['user']
                self.devices_data[port_id]['rssi'] = port_data_dict['signal']
                self.devices_data[port_id]['channel'] = port_data_dict['channel']
                self.devices_data[port_id]['mac'] = port_data_dict['mac']
                self.devices_data[port_id]['link rate'] = port_data_dict['rx-rate']
                self.devices_data[port_id]['adb_id'] = None if resource_data[resource]['device type'] != 'Android' else resource_data[resource].get('adb_id')
                # Used only by resolve_missing_adb_ids(); app-id exists in both /resource/all and /adb/devices.
                self.devices_data[port_id]['res_eid'] = resource
                self.devices_data[port_id]['app-id'] = str(resource_data[resource].get('app-id', '') or '').strip()

        # A selected resource can still silently vanish here if its WiFi station
        # port failed the phantom/down/wiphy0 checks above -- report exactly why.
        for resource in resource_id:
            if resource in matched_resources:
                continue
            label = resource_data[resource].get('hostname') or resource_data[resource].get('user') or resource
            candidates = []
            for port_data_dict in ports:
                port_id = list(port_data_dict.keys())[0]
                parts = port_id.split('.')
                if len(parts) >= 2 and f"{parts[0]}.{parts[1]}" == resource:
                    pd = port_data_dict[port_id]
                    candidates.append(
                        f"{port_id}: phantom={pd.get('phantom')} down={pd.get('down')} "
                        f"parent_dev={pd.get('parent dev')!r}"
                    )
            if candidates:
                logger.warning(f"[PORTS] {resource} ({label}) was selected but every candidate port failed the "
                               f"phantom/down/wiphy0 check, so it's being dropped from this test:")
                for c in candidates:
                    logger.warning(f"  {c}")
            else:
                logger.warning(f"[PORTS] {resource} ({label}) was selected but /ports/all has no port entry "
                               f"for it at all -- it's being dropped from this test.")

        logger.info(self.devices_data)

    def filter_devices(self, resources_list):
        resource_data = {}
        for resource_data_dict in resources_list:
            resource_id = list(resource_data_dict.keys())[0]
            resource_data_dict = resource_data_dict[resource_id]

            devices = ['Linux/Interop', 'Windows', 'Mac OS', 'Android']
            if resource_data_dict['device type'] in devices and resource_data_dict.get('phantom') is False:
                resource_data[resource_id] = resource_data_dict

        # Sort devices so Android appears last
        sorted_resource_data = dict(
            sorted(
                resource_data.items(),
                key=lambda item: item[1]['device type'].lower() == "android"
            )
        )

        return sorted_resource_data

    def _json_get_retry(self, endpoint, attempts=3, delay=2):
        """GET a LANforge JSON endpoint, retrying on transient failures."""
        last_err = None
        for attempt in range(1, attempts + 1):
            try:
                return self.json_get(endpoint)
            except Exception as e:
                last_err = e
                logger.warning(f"json_get {endpoint} failed (attempt {attempt}/{attempts}): {e}")
                if attempt < attempts:
                    time.sleep(delay)
        raise RuntimeError(f"json_get {endpoint} failed after {attempts} attempts: {last_err}")

    def get_resource_data(self):
        # /adb/devices serializes "phantom" as a string, not the bool /resource/all uses,
        # so `x is False` would silently reject every entry -- normalize both before comparing.
        def _is_not_phantom(value):
            if isinstance(value, bool):
                return value is False
            return str(value).strip().lower() == "false"

        # Step 1: Get resource data
        resources_list = self._json_get_retry("/resource/all")["resources"]
        adb_device_list = self._json_get_retry("/adb/devices")["devices"]

        logger.info(f"\n[ADB] /adb/devices returned {len(adb_device_list)} entr{'y' if len(adb_device_list) == 1 else 'ies'}:")
        for adb_device in adb_device_list:
            _adb_id = list(adb_device.keys())[0]
            _v = adb_device[_adb_id]
            logger.info(f"  adb_id={_adb_id!r}  resource-id={_v.get('resource-id')!r}  phantom={_v.get('phantom')!r}")

        matched_resource_ids = set()
        for adb_device in adb_device_list:
            adb_id = list(adb_device.keys())[0]
            adb_values = adb_device[adb_id]
            # Normalize both sides -- guards against str/whitespace/type mismatches
            # between how /adb/devices and /resource/all represent the same id.
            resource_id = str(adb_values.get("resource-id", "")).strip()
            for resource_data_dict in resources_list:
                res_id = list(resource_data_dict.keys())[0]
                if str(res_id).strip() == resource_id and _is_not_phantom(adb_values.get("phantom")):
                    resource_data_dict[res_id]["adb_id"] = adb_id
                    matched_resource_ids.add(res_id)
                    break

        # Manual fallback: --adb_map lets an operator hand-map an Android resource to
        # its adb_id when the automatic match above misses it. Applied last, so it wins.
        if self.adb_map:
            for res_id, mapped_adb_id in self.adb_map.items():
                for resource_data_dict in resources_list:
                    if list(resource_data_dict.keys())[0] == res_id:
                        resource_data_dict[res_id]["adb_id"] = mapped_adb_id
                        matched_resource_ids.add(res_id)
                        logger.info(f"[ADB] Manually mapped {res_id} -> {mapped_adb_id} (--adb_map override)")
                        break

        # Flag Android resources the resource-id match missed -- not final, a
        # MAC-address fallback below may still resolve them once port data loads.
        for resource_data_dict in resources_list:
            res_id = list(resource_data_dict.keys())[0]
            info = resource_data_dict[res_id]
            if info.get("device type") == "Android" and res_id not in matched_resource_ids:
                logger.info(f"[ADB] {res_id} ({info.get('hostname') or info.get('user')}) didn't match by "
                            f"resource-id -- will retry by MAC address once port data loads.")

        resource_data = self.filter_devices(resources_list)

        headers = ["Index", "Resource ID", "Hostname", "IP", "Device Type"]
        rows = []
        resource_keys = list(resource_data.keys())

        for i, res_id in enumerate(resource_keys):
            res = resource_data[res_id]
            rows.append([
                i + 1,
                res_id,
                res.get("hostname", "N/A"),
                res.get("ctrl-ip", "N/A"),
                res.get("device type", "N/A"),
            ])

        logger.info("Available Devices:")
        logger.info(tabulate(rows, headers=headers, tablefmt="fancy_grid", disable_numparse=True))

        # Step 3: Device selection -- from --device_list, else ask the user
        if self.device_list:
            selected_ids = [res_id for res_id in self.device_list if res_id in resource_data]
            missing = [res_id for res_id in self.device_list if res_id not in resource_data]
            if missing:
                logger.warning(f"Requested devices not available (phantom, unsupported or unknown): {missing}")
            if not selected_ids:
                logger.error("None of the requested devices are available. Aborting test.")
                sys.exit(1)
        else:
            selection = input("Select devices (example: 1,3,5): ")
            selected_indices = [int(i.strip()) - 1 for i in selection.split(',') if i.strip().isdigit()]
            selected_ids = [resource_keys[i] for i in selected_indices if 0 <= i < len(resource_keys)]
        self.selected_devices_ordered = selected_ids
        selected_resources = {res_id: resource_data[res_id] for res_id in selected_ids}
        logger.info(f"\n Selected Devices:\n{selected_resources}")

        # Step 4: Proceed with port collection
        self.get_port_data(selected_resources)

        # Fallback chain for any Android the resource-id pass missed.
        self.resolve_missing_adb_ids(adb_device_list)

        # Select one device as host
        device_ids = list(self.devices_data.keys())
        host_id = None

        def is_android(device_id):
            return self.devices_data[device_id]['device type'].lower() == "android"

        if self.external_source:
            # External source: no device from this pool is ever selected as host,
            # regardless of --host_res/--video_name -- every device runs as a client.
            host_id = None
            self.host_res = None
            logger.info("External multicast source mode (--external_source): all selected "
                        "devices will run as clients; no clustered resource laptop will be "
                        "used as the VLC host.")
        else:
            while True:
                if self.host_res:
                    for dev_id in device_ids:
                        if dev_id.startswith(self.host_res + '.'):
                            if is_android(dev_id):
                                logger.warning("Android device cannot be selected as HOST.")
                                self.host_res = None
                                break
                            host_id = dev_id
                            self.host_res = host_id
                            break

                elif self.video_name:
                    # Default host is first NON-Android device
                    non_android_hosts = [d for d in device_ids if not is_android(d)]

                    if not non_android_hosts:
                        logger.error("No valid non-Android devices available to act as host.")
                        sys.exit(1)

                    host_id = non_android_hosts[0]
                    self.host_res = host_id
                    logger.info(f"Using first non-Android device as host: {host_id}")

                else:
                    logger.info("No host specified and no video stream — all devices are clients")
                    break

                if host_id:
                    break

                # Nobody to ask in a non-interactive run
                if self.device_list:
                    logger.error("The requested host is not an available non-Android device. Aborting test.")
                    sys.exit(1)

                # Prompt reselection
                logger.info("\nAvailable NON-Android devices:")
                for idx, dev_id in enumerate(device_ids):
                    if not is_android(dev_id):
                        info = self.devices_data[dev_id]
                        logger.info(f"{idx}: {dev_id} ({info['device type']})")

                try:
                    idx = int(input("Select a NON-Android device index to use as host: "))
                    candidate = device_ids[idx]
                    if is_android(candidate):
                        logger.warning("Android device cannot be host. Try again.")
                    else:
                        host_id = candidate
                        self.host_res = host_id
                except Exception:
                    logger.warning("Invalid selection. Try again.")

        # Step 5: Assign vlc streaming command by OS
        if self.devices_data:
            for device in self.devices_data:
                info = self.devices_data[device]
                os_type = info['device type'].lower()
                is_host = device == host_id
                if is_host:
                    if "linux" in os_type:
                        cmd = (
                            f'su -l lanforge ctvlc.bash {device.split(".")[2]} host "{self.video_name}" {self.mcast_addr} {self.mcast_port} {self.client_duration} {device} {self.fserver}:{self.fport}'
                        )
                    elif "windows" in os_type:
                        cmd = (
                            f'py ctvlc.py host --media "{self.video_name}" '
                            f'--mcast_ip "{self.mcast_addr}" --port {self.mcast_port} --duration {self.client_duration} --fserver {self.fserver}:{self.fport} --client_id {device}'
                        )
                    elif "mac" in os_type:
                        cmd = (
                            f'bash ctvlc.bash {device.split(".")[2]} host "{self.video_name}" "{self.mcast_addr}" {self.mcast_port} {self.client_duration} {device} {self.fserver}:{self.fport}'
                        )
                    elif "android" in os_type:
                        adb_id = info.get("adb_id")
                        if not adb_id:
                            logger.warning(f"No adb_id found for Android device {device}. Skipping command assignment.")
                            continue
                        cmd = (
                            f'python3 vlc_android.py --serial {adb_id.split(".")[-1]} --'
                            f'adb -s {adb_id} shell am start -n org.videolan.vlc/org.videolan.vlc.gui.video.VideoPlayerActivity '
                            f'-e vlc_args "--intf=rc --extraintf=rc --rc-host=localhost:{self.fport} --loop '
                            f'--sout=#duplicate{{dst=display,dst=std{{access=udp,mux=ts,dst={self.mcast_addr}:{self.mcast_port}}}}} --input-repeat=9999" '
                            f'-e input "{self.video_name}"'
                        )
                else:  # Client vlc udp://@239.255.0.1:1234 -vvv
                    # Optional additional streams + switch config (laptop
                    # clients only -- see the ctvlc.py/ctvlc.bash multi-stream support).
                    dual_bash_args = ""
                    dual_win_args = ""
                    # In host-rotation mode content changes at the source on one group,
                    # so clients must stay on that URL -- a playlist would fight the rotation.
                    if self.extra_streams and not self.host_rotate:
                        extra_streams_str = ",".join(f"{ip}:{port}" for ip, port in self.extra_streams)
                        dual_bash_args = f' "{extra_streams_str}" {self.switch_mode} {self.switch_value}'
                        switch_flag = (
                            f'--switch_every {self.switch_value}' if self.switch_mode == "iteration"
                            else f'--switch_interval {self.switch_value}'
                        )
                        dual_win_args = f' --extra_streams "{extra_streams_str}" --switch_mode {self.switch_mode} {switch_flag}'

                    # Join multicast on the WiFi station, not whichever
                    # interface the OS would pick (usually wired Ethernet).
                    prefix = f"{self.client_script_dir}/" if self.client_script_dir else ""
                    simple_bash = " simple" if self.client_simple else ""
                    simple_win = " --simple" if self.client_simple else ""
                    sta_ip = info.get("sta_ip")
                    miface_arg = f' --miface_addr {sta_ip}' if sta_ip else ''
                    if not sta_ip:
                        logger.warning(f"{device}: no station IP known, so the client will let the OS "
                                       f"choose its multicast interface. If it has both Ethernet and WiFi it "
                                       f"may join on Ethernet and receive nothing.")

                    if "linux" in os_type:
                        cmd = (
                            f'su -l lanforge {prefix}ctvlc.bash {device.split(".")[2]} client - {self.mcast_addr} {self.mcast_port} '
                            f'{self.client_duration} {device} {self.fserver}:{self.fport}{dual_bash_args}'
                        )
                    elif "windows" in os_type:
                        cmd = (
                            f'py -u {prefix}ctvlc.py client '
                            f'--mcast_ip {self.mcast_addr} --port {self.mcast_port} --duration {self.client_duration} --fserver {self.fserver}:{self.fport} '
                            f'--client_id {device}{miface_arg}{dual_win_args}{simple_win}'
                        )
                    elif "mac" in os_type:
                        # mac's ctvlc.bash always expects 3 positional extra-stream slots,
                        # unlike linux -- fall back to empty placeholders when unset.
                        mac_dual_args = dual_bash_args or ' "" "" ""'
                        cmd = (
                            f'bash {prefix}ctvlc.bash {device.split(".")[2]} client - {self.mcast_addr} {self.mcast_port} '
                            f'{self.client_duration} {device} {self.fserver}:{self.fport}{mac_dual_args} ""{simple_bash}'
                        )
                    elif "android" in os_type:
                        adb_id = info.get("adb_id")
                        if not adb_id:
                            logger.warning(f"No adb_id found for Android device {device}. Skipping command assignment.")
                            continue
                        cmd = (
                            f'python3 {self.android_script} --serial {adb_id.split(".")[-1]} --mcast_ip {self.mcast_addr} --port {self.mcast_port} '
                            f'--duration {self.client_duration} --fserver {self.manager_ip}:{self.fport} --client_id {device}'
                            + (' --simple' if self.android_simple else '')
                            + (' --no_stats' if self.android_no_stats else '')
                        )
                logger.info(self.devices_data[device])
                self.devices_data[device]['cmd'] = cmd
        else:
            logger.warning("No compatible devices found.")

        logger.info("\nFinal Device Commands for vlc streaming:")
        for device, info in self.devices_data.items():
            logger.info(f"{device} → {info['ip']} ({info['device type']}): {info['cmd']}")

    def all_stream_targets(self):
        """Every configured stream as (ip, port), primary first."""
        return [(self.mcast_addr, self.mcast_port)] + list(self.extra_streams)

    @staticmethod
    def multicast_has_traffic(mcast_ip, port, iface_ip=None, seconds=3):
        """Join a multicast group as a real receiver and report whether data arrives.
        Needs no root (unlike tcpdump) and proves the stream is actually on the network."""
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM, socket.IPPROTO_UDP)
        try:
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            sock.bind(("", int(port)))
            mreq = struct.pack("4s4s", socket.inet_aton(mcast_ip),
                               socket.inet_aton(iface_ip or "0.0.0.0"))
            sock.setsockopt(socket.IPPROTO_IP, socket.IP_ADD_MEMBERSHIP, mreq)
            sock.settimeout(1.0)
            total = 0
            end = time.time() + seconds
            while time.time() < end:
                try:
                    data, _ = sock.recvfrom(65535)
                    total += len(data)
                except socket.timeout:
                    continue
            return total
        except Exception as e:
            logger.warning(f"[HOST] Could not check {mcast_ip}:{port} -- {e}")
            return 0
        finally:
            sock.close()

    def start_local_hosts(self):
        """Launch one local VLC per configured stream on this machine. Media files map in
        order onto the streams: first file to --mcast_addr/--mcast_port, rest to --extra_streams."""
        if not self.host_media:
            return

        targets = self.all_stream_targets()
        if len(self.host_media) > len(targets):
            logger.error(f"{len(self.host_media)} media files given but only {len(targets)} "
                         f"stream(s) configured. Add more via --extra_streams, or pass fewer files.")
            sys.exit(1)

        logger.info("\n[HOST] Pre-cleanup: killing any old VLC processes on this machine...")
        subprocess.run(["pkill", "-9", "vlc"], capture_output=True)
        time.sleep(1)

        env = dict(os.environ)
        if self.host_gui:
            # VLC's Qt interface needs a display; :1 is what ctvlc.bash has
            # always used on LANforge.
            env.setdefault("DISPLAY", ":1")

        # Hosts must outlive the client run, or clients lose the stream
        # partway through.
        host_duration = self.client_duration + 120

        for idx, media in enumerate(self.host_media):
            if not os.path.isfile(media):
                logger.error(f"Media file not found: {media}")
                self.stop_local_hosts()
                sys.exit(1)

            ip, port = targets[idx]
            logger.info(f"[HOST] Stream {idx + 1}: {media} -> {ip}:{port}")

            # One host per interface, so a single run can serve client
            # networks that no single interface reaches.
            ifaces = self.host_ifaces or [None]
            for j, iface in enumerate(ifaces):
                cmd = [
                    sys.executable, "ctvlc.py", "host",
                    "--media", media,
                    "--mcast_ip", str(ip),
                    "--port", str(port),
                    # Every host needs its own RC port, or a later ctvlc.py
                    # would connect to an earlier VLC's socket instead of its own.
                    "--rc_port", str(4212 + (idx * len(ifaces)) + j),
                    "--duration", str(host_duration),
                    "--client_id", f"wan_host{idx + 1}",
                ]
                if iface:
                    cmd += ["--miface", iface]
                    logger.info(f"[HOST]   out {iface}")
                if not self.host_gui:
                    cmd.append("--headless")
                if self.host_vb:
                    cmd += ["--vb", str(self.host_vb)]

                # Hosts deliberately do NOT report stats to the collector:
                # they aren't devices under test, and their POSTs are noise.
                proc = subprocess.Popen(cmd, env=env,
                                        stdout=subprocess.DEVNULL,
                                        stderr=subprocess.DEVNULL)
                self.host_procs.append(proc)

        logger.info("[HOST] Waiting for streams to come up...")
        time.sleep(8)

        all_ok = True
        if all(p.poll() is not None for p in self.host_procs):
            logger.error("[HOST] Every host process exited immediately. "
                         "Is VLC installed on this machine? Try: which vlc")
            all_ok = False

        for _idx, (ip, port) in enumerate(targets[:len(self.host_media)]):
            for iface in (self.host_ifaces or [None]):
                iface_ip = self.local_ip_for_iface(iface) if iface else None
                label = f"{ip}:{port}" + (f" via {iface}" if iface else "")
                total = self.multicast_has_traffic(ip, port, iface_ip)
                if total:
                    logger.info(f"[HOST] {label} is transmitting ({total/1024:.0f} KiB sampled)")
                else:
                    logger.warning(f"[HOST] {label} -- no traffic detected. Clients on that "
                                   f"network will receive nothing.")
                    all_ok = False

        if not all_ok:
            logger.warning("[HOST] One or more streams are not transmitting -- continuing anyway, "
                           "but expect clients to report zero bytes.")

    @staticmethod
    def local_ip_for_iface(iface):
        """Best-effort local IPv4 for an interface name, for the join check."""
        try:
            out = subprocess.run(["ip", "-4", "-o", "addr", "show", iface],
                                 capture_output=True, text=True).stdout
            for part in out.split():
                if "/" in part and part.count(".") == 3:
                    return part.split("/")[0]
        except Exception:
            pass
        return None

    def _launch_one_host(self, media, ip, port, rc_port, duration, iface=None):
        """Launch a single VLC host process and return it."""
        env = dict(os.environ)
        if self.host_gui:
            env.setdefault("DISPLAY", ":1")

        cmd = [
            sys.executable, "ctvlc.py", "host",
            "--media", media,
            "--mcast_ip", str(ip),
            "--port", str(port),
            "--rc_port", str(rc_port),
            "--duration", str(duration),
            "--client_id", "wan_host_rotate",
        ]
        if iface:
            cmd += ["--miface", iface]
        if not self.host_gui:
            cmd.append("--headless")
        if self.host_vb:
            cmd += ["--vb", str(self.host_vb)]

        return subprocess.Popen(cmd, env=env,
                                stdout=subprocess.DEVNULL,
                                stderr=subprocess.DEVNULL)

    def _launch_on_all_ifaces(self, media, ip, port, duration):
        """Launch one VLC host per configured interface. Each needs its own RC port so a
        later ctvlc.py cannot connect to an earlier VLC's socket."""
        ifaces = self.host_ifaces or [None]
        procs = []
        for i, iface in enumerate(ifaces):
            procs.append(self._launch_one_host(media, ip, port, 4212 + i, duration, iface=iface))
            if iface:
                logger.info(f"[HOST]   out {iface} (rc_port {4212 + i})")
        return procs

    def _wait_stream_up(self, ip, port, timeout=10):
        """Return the time the group was first seen transmitting again (accurate to ~1 s),
        or None if nothing arrived within `timeout` seconds."""
        iface = self.host_ifaces[0] if self.host_ifaces else None
        iface_ip = self.local_ip_for_iface(iface) if iface else None
        end = time.time() + timeout
        while time.time() < end and not self.rotate_stop.is_set():
            if self.multicast_has_traffic(ip, port, iface_ip, seconds=1):
                return time.time()
        return None

    def _rotation_loop(self, ip, port, host_duration):
        """Cycle through the media files on one multicast group, recording each switch
        (scheduled / started / stopped / confirmed-up times) so it lands in the report."""
        interval = self.switch_value if self.switch_mode == "time" else max(self.switch_value * 3, 10)
        if self.switch_mode == "iteration":
            logger.info(f"[ROTATE] switch_mode=iteration -> switching every ~{interval}s "
                        f"({self.switch_value} poll cycles at ~3s each)")

        t0 = self.rotation_t0 or time.time()
        n = 0
        while not self.rotate_stop.is_set():
            n += 1
            # Wait for an ABSOLUTE deadline (t0 + n*interval), not a fixed sleep, so the time
            # each switch itself takes never pushes later switches back.
            scheduled = t0 + n * interval
            if self.rotate_stop.wait(timeout=max(0.0, scheduled - time.time())):
                break

            start = time.time()
            if start - scheduled > 1.0:
                logger.warning(f"[ROTATE] Switch #{n} is {start - scheduled:.1f}s behind schedule "
                               f"(interval {interval}s is shorter than a switch takes).")
            from_idx = self.current_media_idx
            to_idx = (from_idx + 1) % len(self.host_media)

            logger.info(f"[ROTATE] Switching source: {os.path.basename(self.host_media[from_idx])} "
                        f"-> {os.path.basename(self.host_media[to_idx])} on {ip}:{port}")

            # Stop the current source before starting the next, so only one
            # thing is ever transmitting on this group.
            for proc in self.host_procs:
                try:
                    proc.terminate()
                except Exception:
                    pass
            time.sleep(1)
            subprocess.run(["pkill", "-9", "vlc"], capture_output=True)
            time.sleep(1)
            stopped = time.time()

            self.host_procs = self._launch_on_all_ifaces(
                self.host_media[to_idx], ip, port, host_duration)
            self.current_media_idx = to_idx
            up = self._wait_stream_up(ip, port)
            if up is None and not self.rotate_stop.is_set():
                logger.warning(f"[ROTATE] Switch #{n}: new stream was not seen transmitting within 10s.")

            logger.info(f"[ROTATE] Switch #{n}: scheduled +{scheduled - t0:.1f}s, started "
                        f"+{start - t0:.1f}s, new stream up "
                        f"{'+%.1fs' % (up - t0) if up else 'NOT CONFIRMED'}")

            # The orchestrator knows exactly when it switched, so these timestamps are
            # authoritative. pre_switch_stats is kept for compatibility but is empty here;
            # the report derives pre/post values from the per-client sample series instead.
            self.transitions.setdefault("host_rotation", []).append({
                "transition": True,
                "switch_number": n,
                "switch_time": start,
                "scheduled_time": scheduled,
                "stopped_time": stopped,
                "up_time": up,
                "switch_delay_s": start - scheduled,
                "outage_s": (up - start) if up else None,
                "switch_mode": self.switch_mode,
                "from_stream": from_idx + 1,
                "to_stream": to_idx + 1,
                "from_url": os.path.basename(self.host_media[from_idx]),
                "to_url": os.path.basename(self.host_media[to_idx]),
                "confirmed_playing": f"{ip}:{port}",
                "pre_switch_stats": {},
            })

    def start_host_rotation(self):
        """Host-side rotation: one multicast group, media files played in turn. Every
        client (laptop and Android) stays on the same URL and just sees the content change."""
        ip, port = self.mcast_addr, self.mcast_port
        host_duration = self.client_duration + 120

        logger.info("\n[ROTATE] Host-side stream rotation")
        logger.info(f"[ROTATE] Group: {ip}:{port}   Media: "
                    f"{', '.join(os.path.basename(m) for m in self.host_media)}")
        logger.info(f"[ROTATE] Switching every {self.switch_value}"
                    f"{'s' if self.switch_mode == 'time' else ' poll cycles'}")

        logger.info("[HOST] Pre-cleanup: killing any old VLC processes on this machine...")
        subprocess.run(["pkill", "-9", "vlc"], capture_output=True)
        time.sleep(1)

        for media in self.host_media:
            if not os.path.isfile(media):
                logger.error(f"Media file not found: {media}")
                sys.exit(1)

        self.host_procs = self._launch_on_all_ifaces(
            self.host_media[0], ip, port, host_duration)
        self.current_media_idx = 0

        logger.info("[HOST] Waiting for the first stream to come up...")
        time.sleep(8)

        for iface in (self.host_ifaces or [None]):
            iface_ip = self.local_ip_for_iface(iface) if iface else None
            total = self.multicast_has_traffic(ip, port, iface_ip)
            label = f"{ip}:{port}" + (f" via {iface}" if iface else "")
            if total:
                logger.info(f"[HOST] {label} is transmitting ({total/1024:.0f} KiB sampled)")
            else:
                logger.warning(f"[HOST] {label} -- no traffic detected. Check that this "
                               f"interface is on the network your clients are on.")

        # Timer starts in begin_rotation_clock() once clients are running; device selection is
        # interactive and would otherwise burn the first interval while the prompt waits.
        self._rotation_args = (ip, port, host_duration)

    def begin_rotation_clock(self):
        """Start the rotation timer; no-op unless --host_rotate set up a host."""
        if not getattr(self, "_rotation_args", None):
            return
        if self.rotate_thread and self.rotate_thread.is_alive():
            return
        ip, port, host_duration = self._rotation_args
        self.rotate_stop.clear()
        self.rotation_t0 = time.time()
        self.rotate_thread = threading.Thread(
            target=self._rotation_loop, args=(ip, port, host_duration), daemon=True)
        self.rotate_thread.start()
        logger.info(f"[ROTATE] Clock started -- first switch in {self.switch_value}"
                    f"{'s' if self.switch_mode == 'time' else ' poll cycles'}.")

    def stop_local_hosts(self):
        """Stop any VLC hosts this script started."""
        self.rotate_stop.set()
        if self.rotate_thread and self.rotate_thread.is_alive():
            self.rotate_thread.join(timeout=5)
        if not self.host_procs:
            return
        logger.info("[HOST] Stopping local streams...")
        for proc in self.host_procs:
            try:
                proc.terminate()
            except Exception:
                pass
        time.sleep(2)
        subprocess.run(["pkill", "-9", "vlc"], capture_output=True)
        self.host_procs = []

    def start_generic(self):
        self.generic_endps_profile.start_cx()
        self.start_time = datetime.now()

    def stop_generic(self):
        self.generic_endps_profile.stop_cx()
        self.stop_time = datetime.now()

    def create_android(self, lanforge_res, ports=None, sleep_time=.5, debug_=False, suppress_related_commands_=None, real_client_os_types=None):
        if ports and real_client_os_types and len(real_client_os_types) == 0:
            logger.error('Real client operating systems types is empty list')
            raise ValueError('Real client operating systems types is empty list')
        created_cx = []
        created_endp = []

        if not ports:
            ports = []

        if self.debug:
            debug_ = True

        post_data = []
        endp_tpls = []
        for port_name in ports:
            port_info = self.name_to_eid(port_name)
            resource = port_info[1]
            shelf = port_info[0]
            if real_client_os_types:
                name = port_name
            else:
                name = port_info[2]

            gen_name_a = "%s-%s" % ('vlc', '_'.join(port_name.split('.')))
            endp_tpls.append((shelf, resource, name, gen_name_a))

        logger.info(f"endp_tpls {endp_tpls}")
        for endp_tpl in endp_tpls:
            shelf = endp_tpl[0]
            resource = endp_tpl[1]
            if real_client_os_types:
                name = endp_tpl[2].split('.')[2]
            else:
                name = endp_tpl[2]
            gen_name_a = endp_tpl[3]

            data = {
                "alias": gen_name_a,
                "shelf": shelf,
                "resource": lanforge_res,
                "port": 'eth0',
                "type": "gen_generic"
            }
            self.json_post("cli-json/add_gen_endp", data, debug_=self.debug)

        self.json_post("/cli-json/nc_show_endpoints", {"endpoint": "all"})
        if sleep_time:
            time.sleep(sleep_time)

        for endp_tpl in endp_tpls:
            gen_name_a = endp_tpl[3]
            self.generic_endps_profile.set_flags(gen_name_a, "ClearPortOnStart", 1)

        for endp_tpl in endp_tpls:
            name = endp_tpl[2]
            gen_name_a = endp_tpl[3]
            cx_name = "CX_%s-%s" % ("generic", gen_name_a)
            data = {
                "alias": cx_name,
                "test_mgr": "default_tm",
                "tx_endp": gen_name_a
            }
            post_data.append(data)
            created_cx.append(cx_name)
            created_endp.append(gen_name_a)

        for data in post_data:
            url = "/cli-json/add_cx"
            self.json_post(url, data, debug_=debug_, suppress_related_commands_=suppress_related_commands_)
        if sleep_time:
            time.sleep(sleep_time)

        for data in post_data:
            self.json_post("/cli-json/show_cx", {
                "test_mgr": "default_tm",
                "cross_connect": data["alias"]
            })
        return True, created_cx, created_endp

    @staticmethod
    def _adb_value(values, *names):
        """First non-empty value among `names`, lower-cased and stripped."""
        for n in names:
            v = values.get(n)
            if v not in (None, ""):
                return str(v).strip().lower()
        return ""

    def resolve_missing_adb_ids(self, adb_device_list):
        """Give every Android port an adb_id, trying weaker rules in turn: app-id, WiFi MAC
        (placeholders ignored), model/name, then elimination. Only adb entries LANforge has
        not bound to another resource are considered. Each match logs the rule that fired."""
        def not_phantom(value):
            if isinstance(value, bool):
                return value is False
            return str(value).strip().lower() == "false"

        unmatched = [(pid, info) for pid, info in self.devices_data.items()
                     if str(info.get("device type", "")).lower() == "android" and not info.get("adb_id")]
        if not unmatched:
            return

        claimed = {i.get("adb_id") for i in self.devices_data.values() if i.get("adb_id")}
        available = []
        for entry in adb_device_list:
            adb_id = list(entry.keys())[0]
            if adb_id not in claimed and not_phantom(entry[adb_id].get("phantom")):
                available.append((adb_id, entry[adb_id]))

        if not available:
            for pid, _info in unmatched:
                logger.warning(f"[ADB] {pid}: no unclaimed, non-phantom /adb/devices entry left to match.")
            return

        def candidates(info):
            mine = str(info.get("res_eid", "")).strip()
            return [(a, v) for a, v in available
                    if not str(v.get("resource-id", "") or "").strip()
                    or str(v.get("resource-id")).strip() == mine]

        def claim(info, pid, adb_id, rule, detail):
            info["adb_id"] = adb_id
            available[:] = [(a, v) for a, v in available if a != adb_id]
            logger.info(f"[ADB] Matched {pid} -> {adb_id} by {rule} ({detail})")

        def squash(text):
            return "".join(ch for ch in str(text).lower() if ch.isalnum())

        for pid, info in unmatched:                                   # 1. app-id
            app_id = str(info.get("app-id", "") or "").strip()
            if app_id and app_id != "0":
                for adb_id, v in candidates(info):
                    if self._adb_value(v, "app-id", "app_id") == app_id.lower():
                        claim(info, pid, adb_id, "app-id", app_id)
                        break

        for pid, info in unmatched:                                   # 2. WiFi MAC
            if info.get("adb_id"):
                continue
            port_mac = str(info.get("mac", "") or "").strip().lower()
            if port_mac in PLACEHOLDER_MACS:
                if port_mac:
                    logger.info(f"[ADB] {pid}: MAC is a placeholder ({port_mac}); grant the interop "
                                f"app Location permission to expose the real one.")
                continue
            for adb_id, v in candidates(info):
                adb_mac = self._adb_value(v, "wifi mac", "mac", "mac address", "sta mac", "station mac")
                if adb_mac and adb_mac not in PLACEHOLDER_MACS and adb_mac == port_mac:
                    claim(info, pid, adb_id, "MAC address", port_mac)
                    break

        for pid, info in unmatched:                                   # 3. model / name
            if info.get("adb_id"):
                continue
            haystack = squash(f"{info.get('hostname', '')} {info.get('hw version', '')}")
            hits = []
            for adb_id, v in candidates(info):
                for field in ("model", "product", "name", "user-name", "device"):
                    needle = squash(self._adb_value(v, field))
                    if haystack and len(needle) >= 4 and needle in haystack:
                        hits.append((adb_id, field, needle))
                        break
            if len(hits) == 1:   # two phones of one model would otherwise be paired by chance
                claim(info, pid, hits[0][0], f"name ({hits[0][1]})", hits[0][2])
            elif len(hits) > 1:
                logger.info(f"[ADB] {pid}: name rule matched {len(hits)} entries -- too ambiguous.")

        still = [(pid, info) for pid, info in unmatched if not info.get("adb_id")]   # 4. elimination
        if len(still) == 1 and len(candidates(still[0][1])) == 1:
            pid, info = still[0]
            claim(info, pid, candidates(info)[0][0], "elimination", "sole unmatched phone and sole free adb entry")
            still = []

        for pid, info in still:
            logger.warning(f"[ADB] {pid} ({info.get('hostname')}): no adb_id after all fallbacks. "
                           f"Free adb entries: {[a for a, _v in available] or 'none'}. "
                           f"Use --adb_map \"{info.get('res_eid', pid)}=<adb_id>\".")

    def expected_endpoint_names(self):
        """
        The endpoint/CX names this run will create, derived from the same
        naming rules create() and create_android() use.
        """
        pairs = []
        for eid, device in self.devices_data.items():
            if device.get("device type", "").lower() == "android":
                # create_android(): endpoint "vlc-1_45_wlan0",
                # cross-connect "CX_generic-vlc-1_45_wlan0".
                endp = "vlc-%s" % "_".join(eid.split("."))
                cx = f"CX_generic-{endp}"
            else:
                # Laptops: endpoint "generic-1.50.en0",
                # cross-connect "CX_generic-1.50.en0" -- note the "generic-"
                # prefix is NOT doubled.
                endp = f"generic-{eid}"
                cx = f"CX_generic-{eid}"
            pairs.append((cx, endp))
        return pairs

    def remove_stale_endpoints(self):
        """Delete cross-connects/endpoints this run is about to create, if a previous run
        left them behind -- LANforge won't let a leftover CX be reassigned a new command."""
        logger.info("[CLEANUP] Removing stale generic cross-connects from previous runs...")

        pairs = self.expected_endpoint_names()
        if not pairs:
            logger.info("[CLEANUP] No devices selected yet -- nothing to clean.")
            return

        # Deletes are sent for every expected name; LANforge answers rv 22 for ones that never
        # existed and LFRequest logs a multi-line error for each. Hide just those during cleanup.
        class _QuietDeletes(logging.Filter):
            def filter(self, record):
                return not (record.filename == "LFRequest.py" and
                            ("rm_cx" in record.getMessage() or "rm_endp" in record.getMessage()))

        quiet = _QuietDeletes()
        handlers = list(logging.getLogger().handlers)
        for h in handlers:
            h.addFilter(quiet)
        try:
            for cx_name, _ in pairs:
                try:
                    self.json_post("cli-json/rm_cx",
                                   {"test_mgr": "default_tm", "cx_name": cx_name})
                except Exception as e:
                    logger.warning(f"[CLEANUP] rm_cx {cx_name}: {e}")

            # LANforge needs a moment to release endpoints from a removed CX.
            time.sleep(3)

            for _, endp_name in pairs:
                try:
                    self.json_post("cli-json/rm_endp", {"endp_name": endp_name})
                except Exception as e:
                    logger.warning(f"[CLEANUP] rm_endp {endp_name}: {e}")

            time.sleep(2)
        finally:
            for h in handlers:
                h.removeFilter(quiet)

        # Confirm they're actually gone -- a surviving CX silently pins the device to
        # its original command, which is exactly the failure this cleanup prevents.
        survivors = []
        for cx_name, _ in pairs:
            try:
                still_there = self.json_get(f"/cx/{cx_name}")
            except Exception:
                still_there = None
            if still_there and isinstance(still_there, dict):
                body = str(still_there).lower()
                if cx_name.lower() in body and "not found" not in body:
                    survivors.append(cx_name)

        if survivors:
            logger.warning("[CLEANUP] These cross-connects could NOT be removed:")
            for cx_name in survivors:
                logger.warning(f"    {cx_name}")
            logger.warning("    Those devices will keep running the command from the run that first")
            logger.warning("    created the CX -- new options will NOT take effect. Delete them by hand")
            logger.warning("    in the LANforge GUI (Generic tab), or stop the test manager, then re-run.")
        else:
            logger.info(f"[CLEANUP] Sent delete for {len(pairs)} cross-connect/endpoint pair(s); "
                        f"names that never existed are ignored by LANforge.")

        self.generic_endps_profile.created_cx = []
        self.generic_endps_profile.created_endp = []

    def create(self):
        device_types = [device['device type'] for device in self.devices_data.values()]
        logger.info(device_types)
        for device_id, device in self.devices_data.items():
            if not device.get("cmd"):
                # No command was built for this device (usually a missing Android adb_id,
                # see get_resource_data) -- skip it rather than crash the whole run.
                logger.warning(f"[SKIP] {device_id}: no command was generated for this device "
                               f"(device type={device.get('device type')}, adb_id={device.get('adb_id')}). "
                               f"Not creating a generic endpoint for it.")
                continue
            try:
                if device['device type'].lower() == "android":
                    if not device.get("adb_id"):
                        logger.warning(f"[SKIP] {device_id}: Android device has no adb_id, cannot create its endpoint.")
                        continue
                    status, created_cx, created_endp = self.create_android(lanforge_res=device["adb_id"].split(".")[1], ports=[device_id], real_client_os_types=['Linux'])
                    logger.info(f"return from android create {status} {created_cx} {created_endp}")
                    self.generic_endps_profile.created_endp.extend(created_endp)
                    self.generic_endps_profile.created_cx.extend(created_cx)
                    self.generic_endps_profile.set_cmd(created_endp[0], cmd=device["cmd"])
                else:
                    new_cx_index = len(self.generic_endps_profile.created_cx)
                    self.generic_endps_profile.create(ports=[device_id], real_client_os_types=device["device type"])
                    self.generic_endps_profile.set_cmd(self.generic_endps_profile.created_endp[new_cx_index], cmd=device["cmd"])
            except Exception as e:
                # One device's endpoint/CX creation failing (e.g. a transient LANforge
                # API error) shouldn't stop every other device from being set up.
                logger.error(f"[SKIP] {device_id}: failed to create generic endpoint: {e}")

        logger.info(self.generic_endps_profile.created_endp)

    def cleanup(self):
        self.generic_endps_profile.cleanup()
        self.generic_endps_profile.created_cx = []
        self.generic_endps_profile.created_endp = []

    def _record_stats(self, client_id, stats):
        """Keep the latest sample (self.stats) AND append it, timestamped, to the series."""
        self.stats[client_id] = stats
        with self.series_lock:
            samples = self.series.setdefault(client_id, [])
            if len(samples) < self.series_limit:
                samples.append({"t": time.time(), "stats": stats})

    @staticmethod
    def _to_num(value):
        """Leading number of a VLC stat such as '163 kb/s' or '355'; None if absent."""
        try:
            return float(str(value).replace(",", "").split()[0])
        except Exception:
            return None

    def _sample_metrics(self, stats):
        """The comparable counters from one sample. Laptops report frames/discontinuities;
        Android (simple mode) reports only a throughput figure, so the rest are None."""
        if not isinstance(stats, dict):
            return {}
        parsed = stats.get("parsed")
        if isinstance(parsed, dict):
            rate = self._to_num(parsed.get("demux_bitrate_kbps"))
            if rate is None:
                rate = self._to_num(parsed.get("input_bitrate_kbps"))
            return {"frames_displayed": None, "frames_lost": None,
                    "discontinuities": None, "bitrate": rate}
        rate = self._to_num(stats.get("demux_bitrate"))
        if rate is None:
            rate = self._to_num(stats.get("input_bitrate"))
        return {"frames_displayed": self._to_num(stats.get("frames_displayed")),
                "frames_lost": self._to_num(stats.get("frames_lost")),
                "discontinuities": self._to_num(stats.get("discontinuities")),
                "bitrate": rate}

    def _series_copy(self, eid):
        with self.series_lock:
            return list(self.series.get(eid, []))

    def _sample_before(self, eid, t):
        """Closest sample at or before time t, if it is recent enough to mean anything."""
        best = None
        for smp in self._series_copy(eid):
            if smp["t"] <= t:
                best = smp
            else:
                break
        return best if best and t - best["t"] <= SNAPSHOT_MAX_AGE_S else None

    def _sample_after(self, eid, t, not_after=None):
        """First sample at or after time t (within SNAPSHOT_MAX_AGE_S), and before not_after."""
        for smp in self._series_copy(eid):
            if smp["t"] >= t:
                if smp["t"] - t > SNAPSHOT_MAX_AGE_S:
                    return None
                if not_after is not None and smp["t"] >= not_after:
                    return None
                return smp
        return None

    @staticmethod
    def _fmt_change(pre, post, unit=""):
        """'355 -> 410' -- missing pieces shown as n/a rather than as a false zero."""
        if pre is None and post is None:
            return "n/a"
        if pre is None or post is None:
            return f"{'n/a' if pre is None else format(pre, 'g')} -> " \
                   f"{'n/a' if post is None else format(post, 'g')}{unit}"
        return f"{pre:g} -> {post:g}{unit}"

    @staticmethod
    def _clock(t):
        return datetime.fromtimestamp(t).strftime("%H:%M:%S") if t else "N/A"

    def _stream_label(self, index):
        """Media filename for a 1-based stream number when we know the files, else the number."""
        try:
            i = int(index)
            if self.host_media and 1 <= i <= len(self.host_media):
                return os.path.basename(self.host_media[i - 1])
        except Exception:
            pass
        return index

    def _media_playing_at(self, t):
        """Which file the host was transmitting at time t (host rotation only)."""
        if not self.host_media:
            return None
        name = os.path.basename(self.host_media[0])
        for ev in self.transitions.get("host_rotation", []):
            if t >= (ev.get("up_time") or ev.get("switch_time") or 0):
                name = ev.get("to_url", name)
            else:
                break
        return name

    def extract_rotation_timeline_rows(self):
        """One row per host-rotation switch: scheduled vs actual times, delay and outage."""
        rows = []
        for ev in self.transitions.get("host_rotation", []):
            up = ev.get("up_time")
            rows.append({
                "Transition #": ev.get("switch_number", len(rows) + 1),
                "Switch": f"{ev.get('from_url', '')} -> {ev.get('to_url', '')}",
                "Scheduled": self._clock(ev.get("scheduled_time")),
                "Switch Started": self._clock(ev.get("switch_time")),
                "Old Stream Stopped": self._clock(ev.get("stopped_time")),
                "New Stream Up": self._clock(up) if up else "not confirmed",
                "Switch Delay (s)": f"{ev.get('switch_delay_s', 0):.2f}",
                "Outage Gap (s)": f"{ev['outage_s']:.1f}" if ev.get("outage_s") is not None else "n/a",
            })
        return rows

    def extract_rotation_transition_rows(self):
        """One row per switch per device: counters just before vs shortly after the switch,
        and the change. VLC's counters are cumulative, so the change is what is meaningful."""
        events = self.transitions.get("host_rotation", [])
        rows = []
        for i, ev in enumerate(events):
            start = ev.get("switch_time")
            up = ev.get("up_time") or start
            nxt = events[i + 1].get("switch_time") if i + 1 < len(events) else None
            for eid, device in self.devices_data.items():
                if self.host_res and self.host_res == eid:
                    continue
                pre_s = self._sample_before(eid, start) if start else None
                post_s = self._sample_after(eid, up + self.post_switch_delay, nxt) if up else None
                pre = self._sample_metrics(pre_s["stats"]) if pre_s else {}
                post = self._sample_metrics(post_s["stats"]) if post_s else {}
                rows.append({
                    "Device Name": device.get("hostname", eid),
                    "Transition #": ev.get("switch_number", i + 1),
                    "Switched At": self._clock(start),
                    "Switch": f"{ev.get('from_url', '')} -> {ev.get('to_url', '')}",
                    "Frames Displayed (pre -> post)": self._fmt_change(
                        pre.get("frames_displayed"), post.get("frames_displayed")),
                    "Frames Lost (pre -> post)": self._fmt_change(
                        pre.get("frames_lost"), post.get("frames_lost")),
                    "Discontinuities (pre -> post)": self._fmt_change(
                        pre.get("discontinuities"), post.get("discontinuities")),
                    "Bitrate kb/s (pre -> post)": self._fmt_change(
                        pre.get("bitrate"), post.get("bitrate")),
                })
        return rows

    def _debug_snapshot(self):
        """Everything the run collected, for offline debugging (written to <report>/log/)."""
        def iso(t):
            return datetime.fromtimestamp(t).isoformat(timespec="milliseconds") if t else None
        with self.series_lock:
            series = {eid: [{"t": smp["t"], "time": iso(smp["t"]), "stats": smp["stats"]}
                            for smp in samples] for eid, samples in self.series.items()}
        return {
            "script_version": globals().get("SCRIPT_VERSION"),
            "argv": sys.argv,
            "run_started": str(getattr(self, "start_time", None)),
            "run_stopped": str(getattr(self, "stop_time", None)),
            "config": {
                "mcast_addr": self.mcast_addr, "mcast_port": self.mcast_port,
                "duration": self.duration, "switch_mode": self.switch_mode,
                "switch_value": self.switch_value, "host_media": self.host_media,
                "host_ifaces": self.host_ifaces, "host_rotate": self.host_rotate,
                "external_source": self.external_source, "android_simple": self.android_simple,
                "client_simple": self.client_simple, "post_switch_delay": self.post_switch_delay,
                "rotation_t0": iso(self.rotation_t0),
            },
            "devices": self.devices_data,
            "final_stats": self.stats,
            "android_errors": self.android_errors,
            "host_rotation_events": self.transitions.get("host_rotation", []),
            "client_transition_events": {k: v for k, v in self.transitions.items()
                                         if k != "host_rotation"},
            "stats_series": series,
        }

    def save_run_artifacts(self):
        """Copy the run log and a JSON dump of the collected data into <report>/log/. Safe to
        call more than once (the last call, after shutdown, holds the complete log)."""
        try:
            base = getattr(self, "report_path_date_time", None) or os.path.join(
                self.report_dir or "", f"VLC_Streaming_Run_{self.run_stamp}")
            log_dir = os.path.join(base, "log")
            os.makedirs(log_dir, exist_ok=True)
            for h in logging.getLogger().handlers:
                try:
                    h.flush()
                except Exception:
                    pass
            if RUN_LOG_PATH and os.path.isfile(RUN_LOG_PATH):
                shutil.copyfile(RUN_LOG_PATH, os.path.join(log_dir, "vlc_run.log"))
            with open(os.path.join(log_dir, "debug_data.json"), "w", encoding="utf-8") as fh:
                json.dump(self._debug_snapshot(), fh, indent=2, default=str)
            logger.info(f"[LOG] Run log and debug data saved in {log_dir}")
        except Exception as e:
            logger.warning(f"[LOG] Could not save run log / debug data: {e}")

    def start_flask_server(self):

        @self.app.route('/stats', methods=['POST'])
        def upload_stats():
            temp_data = request.get_json()
            for client_id, stats in temp_data.items():
                if isinstance(stats, dict) and stats.get("transition"):
                    # Stream-switch event -- keep every one of these (not just
                    # the latest), so the report can list each transition.
                    self.transitions.setdefault(client_id, []).append(stats)
                elif isinstance(stats, dict) and stats.get("automation_failed"):
                    self.android_errors[client_id] = stats.get("error", "unknown error")
                    logger.error(f"[ANDROID] {client_id}: {self.android_errors[client_id]}")
                else:
                    self._record_stats(client_id, stats)
            logger.info(f"[STATS] received from {', '.join(temp_data.keys())} "
                        f"({len(self.stats)} client(s) reporting)")
            reply = {"status": "success"}
            if self.release_clients:
                reply["stop"] = True
            return jsonify(reply), 200

        # New route to check the health of the Flask server
        @self.app.route('/check_health', methods=['GET'])
        def check_health():
            # Include our PID so wait_for_flask can tell OUR server apart from
            # an orphaned earlier run that is also listening on this port.
            return jsonify({"status": "healthy", "pid": os.getpid()}), 200

        @self.app.route('/check_stop', methods=['GET'])
        def check_stop():
            return jsonify({"stop": self.stop_signal or self.release_clients})

        @self.app.route('/get_vlc_data', methods=['GET'])
        def get_vlc_data():
            return jsonify(self.live_client_stats())

        @self.app.route('/stop_vlc', methods=['GET'])
        def stop_vlc():
            logger.info("Stopping the test through web UI")
            self.stop_signal = True
            return jsonify({"message": "Stopping VLC Test"}), 200

        try:
            # werkzeug's per-request logging would print a line for every ~3s stats
            # POST, burying the interactive device-selection prompt -- keep it quiet.
            logging.getLogger('werkzeug').setLevel(logging.ERROR)
            self.app.run(host='0.0.0.0', port=5959, debug=False, threaded=True, use_reloader=False)

        except Exception as e:
            logger.error(f"Error starting Flask server: {e}")
            sys.exit(0)

    def check_external_streams(self):
        """Report which of the configured external streams carry traffic. Returns the ones that do not."""
        iface = self.host_ifaces[0] if self.host_ifaces else None
        iface_ip = self.local_ip_for_iface(iface) if iface else None
        silent = []
        for ip, port in self.all_stream_targets():
            total = self.multicast_has_traffic(ip, port, iface_ip)
            if total:
                logger.info(f"[PREFLIGHT] External stream {ip}:{port} is transmitting ({total / 1024:.0f} KiB sampled)")
            else:
                silent.append(f"{ip}:{port}")
                logger.warning(f"[PREFLIGHT] No traffic seen on external stream {ip}:{port}. Clients that switch to it "
                               f"will receive nothing. Check that the source is running, or that this machine is on "
                               f"the same multicast network as the clients.")
        return silent

    def preflight_checks(self):
        """Fail fast, loudly, and with a fix -- before launching anything. Every one of
        these has silently produced a "ran but collected nothing" result at least once."""
        problems = []

        # 1. Stats port already taken? An orphaned run from a crash would still
        #    answer /check_health, so this run's clients report to it instead.
        probe = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        probe.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            probe.bind(("0.0.0.0", 5959))
        except OSError:
            problems.append(
                "Port 5959 is already in use -- most likely an orphaned "
                "lf_interop_vlc.py from an earlier run. It will answer the health "
                "check and swallow every client's stats, so this run would collect "
                "nothing.\n"
                "      Fix:  pkill -f lf_interop_vlc.py     (then re-run)\n"
                "      Check: sudo lsof -i :5959"
            )
        finally:
            probe.close()

        # 2. Scripts the clients will be told to run must exist.
        if not os.path.isfile("ctvlc.py"):
            problems.append(
                f"ctvlc.py not found in {os.getcwd()} -- laptop clients are launched with a "
                f"relative path, so it must sit beside this script. It lives in the "
                f"real-applications repo (vlc/); copy the latest one here and onto every laptop client."
            )

        if not os.path.isfile(self.android_script):
            problems.append(
                f"vlc_android.py not found at {self.android_script}. Set --android_script to "
                f"its real location on the machine with the phones attached."
            )
        else:
            # Catch a stale copy directly: current vlc_android.py makes uiautomator2
            # optional, so a missing marker means phones will hit ModuleNotFoundError.
            try:
                with open(self.android_script) as fh:
                    body = fh.read()
                if "U2_AVAILABLE" not in body:
                    problems.append(
                        f"{self.android_script} is an OLD version (no optional-uiautomator2 "
                        f"support). Android will fail with "
                        f"ModuleNotFoundError: No module named 'uiautomator2'.\n"
                        f"      Fix: deploy the current vlc_android.py to that path.\n"
                        f"      Find other copies: find / -name vlc_android.py 2>/dev/null"
                    )
            except Exception as e:
                logger.warning(f"[PREFLIGHT] Could not inspect {self.android_script}: {e}")

        # 3. Local hosting prerequisites.
        if self.host_media:
            for media in self.host_media:
                if not os.path.isfile(media):
                    problems.append(f"Media file not found: {media}")

            from shutil import which
            if which("vlc") is None:
                problems.append(
                    "VLC is not installed on this machine, so --host_media cannot "
                    "serve anything. Check with: which vlc"
                )

            if not self.host_ifaces:
                logger.warning("[PREFLIGHT] --host_media given without --host_iface. The OS "
                               "routing table will pick the outbound interface, which may not be "
                               "the network your clients are on.")

            targets = self.all_stream_targets()
            if not self.host_rotate and len(self.host_media) > len(targets):
                problems.append(
                    f"{len(self.host_media)} media files but only {len(targets)} stream(s) "
                    f"configured. Add --extra_streams, or use --host_rotate to play them "
                    f"in turn on one group."
                )

        # 4. External streams that clients will switch between must all be on the network.
        #    A warning only: this machine may not be on the clients' multicast network.
        if self.external_source and self.extra_streams and not self.host_media:
            self.check_external_streams()

        if problems:
            logger.error("\n" + "=" * 70)
            logger.error("PREFLIGHT FAILED -- fix these before running:")
            logger.error("=" * 70)
            for i, p in enumerate(problems, 1):
                logger.error(f"  {i}. {p}")
            logger.error("=" * 70 + "\n")
            sys.exit(1)

        logger.info("[PREFLIGHT] OK")

    def run_flask_server(self):
        flask_thread = threading.Thread(target=self.start_flask_server)
        flask_thread.daemon = True
        flask_thread.start()
        self.wait_for_flask()

    def wait_for_flask(self, url="http://127.0.0.1:5959/check_health", timeout=10):
        """Wait until the Flask server is up, but exit if it takes longer than `timeout` seconds."""
        start_time = time.time()  # Record the start time
        while time.time() - start_time < timeout:
            try:
                response = requests.get(url, timeout=1)
                if response.status_code == 200:
                    served_by = None
                    try:
                        served_by = response.json().get("pid")
                    except Exception:
                        pass
                    if served_by is not None and served_by != os.getpid():
                        logger.error(
                            f" Port 5959 is answering, but from PID {served_by}, not this "
                            f"process ({os.getpid()}). An orphaned lf_interop_vlc.py is "
                            f"holding the port and would receive all client stats. "
                            f"Run: pkill -f lf_interop_vlc.py")
                        sys.exit(1)
                    logger.info("✅ Flask server is up and running!")
                    return
            except requests.exceptions.ConnectionError:
                time.sleep(1)
        logger.error(" Flask server did not start within 10 seconds. Exiting.")
        sys.exit(1)

    def generate_test_setup_info(self):
        """Build the test-setup-info dict shown in the report's Input Parameters table."""
        mac = 0
        linux = 0
        win = 0
        android = 0
        device_list = []
        for devices in self.devices_data.values():
            if devices['device type'].lower() == "linux/interop":
                linux += 1
            elif devices['device type'].lower() == "windows":
                win += 1
            elif devices['device type'].lower() == "mac os":
                mac += 1
            elif devices['device type'].lower() == "android":
                android += 1
            device_list.append(devices["hostname"])

        test_setup_info = {
            'Test name': "VLC Streaming Test",
            'Devies': device_list,
            'No of Devices': f'Total ({mac+linux+win+android}) Windows({win}),Linux({linux}),Mac({mac}),Android({android})',
            "Test Duration (min)": self.duration/60,
            "Host ID": ("External source (no clustered host)" if self.external_source else self.host_res),
            "Test Type": "Video+Audio",
            "Multicast Port": self.mcast_port,
            "Multicast Address": self.mcast_addr
        }
        if self.extra_streams:
            total_streams = 1 + len(self.extra_streams)
            test_setup_info["Total Streams"] = total_streams
            test_setup_info["Additional Streams"] = ", ".join(
                f"{ip}:{port}" for ip, port in self.extra_streams
            )
            test_setup_info["Switch Mode"] = self.switch_mode
            test_setup_info["Switch Value"] = (
                f"{self.switch_value}s" if self.switch_mode == "time" else f"{self.switch_value} polls"
            )
        if self.host_rotate and self.host_media:
            test_setup_info["Host Media (rotation order)"] = ", ".join(
                os.path.basename(m) for m in self.host_media)
            test_setup_info["Switch Mode"] = self.switch_mode
            test_setup_info["Switch Value"] = (
                f"{self.switch_value}s" if self.switch_mode == "time" else f"{self.switch_value} polls"
            )
        if self.do_robo:
            duration = test_setup_info.pop("Test Duration (min)", None)
            test_setup_info["Robot Mode"] = self.robo_mode_name
            test_setup_info["Robot IP"] = self.robo_ip
            test_setup_info["Robot Points"] = ", ".join(self.coordinates)
            if self.continuous:
                test_setup_info["Cycles"] = self.cycles
            else:
                test_setup_info["Duration per Point (min)"] = round(duration, 2) if duration is not None else "n/a"
                if self.rotations:
                    test_setup_info["Rotation Angles"] = ", ".join(f"{a:g}" for a in self.rotations)
            if self.do_roaming:
                test_setup_info["Roaming Nodes"] = ", ".join(f"{node} ({', '.join(bands)})"
                                                             for node, bands in self.roaming_bssids.items())
            elif self.bssids:
                test_setup_info["BSSIDs"] = ", ".join(self.bssids)
        return test_setup_info

    def _active_stream_for(self, eid, stats):
        """Name of the stream a client was last seen on. Host rotation: the file the host was
        transmitting at that client's last sample. Otherwise the client's own stream number,
        shown as the media filename when we know which file maps to it."""
        if self.host_rotate and self.host_media:
            samples = self._series_copy(eid)
            if samples:
                return self._media_playing_at(samples[-1]["t"]) or "-"
        value = stats.get("active_stream", "-")
        return self._stream_label(value) if value != "-" else value

    def start_analysis(self):
        """Start the Wi-Fi analysis and the background ping on the clients, if they were asked for.
        Neither stops the test when it can't be started."""
        clients = self.robo_client_ids()
        if self.wifi_analysis_enabled and clients:
            try:
                ClientAnalysis = importlib.import_module("lf_wifi_msgs").ClientAnalysis
                resources = list(dict.fromkeys(".".join(eid.split(".")[:2]) for eid in clients))
                self.wifi_analysis = ClientAnalysis(host=self.manager_ip, port=self.manager_port, device_list=resources)
                if self.wifi_analysis.setup_device_entries():
                    self.wifi_analysis.start_monitoring()
                else:
                    logger.warning("[WIFI] None of the devices resolved to one LANforge knows, so there is no Wi-Fi analysis")
                    self.wifi_analysis = None
            except (Exception, SystemExit) as e:
                logger.warning(f"[WIFI] Wi-Fi analysis could not be started: {e}")
                self.wifi_analysis = None
        if self.enable_bg_ping and clients:
            try:
                ping = importlib.import_module("py-scripts.lf_interop_ping")
                self.background_ping = ping.Ping(host=self.manager_ip, port=self.manager_port,
                                                 target=self.bg_ping_target or self.fserver,
                                                 interval=self.bg_ping_interval,
                                                 sta_list=[], real=True, virtual=False, duration=0)
                if not self.background_ping.start_background_ping(clients):
                    self.background_ping = None
            except (Exception, SystemExit) as e:
                logger.warning(f"[PING] Background ping could not be started: {e}")
                self.background_ping = None

    def stop_analysis(self):
        """Stop what start_analysis started and keep the results for the report."""
        if self.wifi_analysis:
            try:
                name = getattr(self.wifi_analysis, "_monitor_file_name", None)
                if name:
                    self.wifi_analysis_log = os.path.join("Wifi_Messages", name)
                self.wifi_analysis_stats = self.wifi_analysis.stop_monitoring()
            except (Exception, SystemExit) as e:
                logger.warning(f"[WIFI] Wi-Fi analysis results could not be collected: {e}")
            self.wifi_analysis = None
        if self.background_ping and not self.background_ping_stopped:
            self.background_ping_stopped = True
            try:
                self.background_ping.stop_background_ping()
            except Exception as e:
                logger.warning(f"[PING] Background ping could not be stopped cleanly: {e}")

    def cleanup_analysis(self):
        if self.background_ping:
            try:
                self.background_ping.cleanup()
            except Exception as e:
                logger.warning(f"[PING] Background ping cleanup failed: {e}")

    def add_analysis_to_report(self, report):
        """Wi-Fi connectivity analysis and background ping sections."""
        if self.wifi_analysis_log and os.path.exists(self.wifi_analysis_log):
            try:
                shutil.copy(self.wifi_analysis_log, os.path.join(report.path_date_time, "wifi_analysis_messages.json"))
            except OSError as e:
                logger.warning(f"[WIFI] The Wi-Fi messages could not be copied to the report folder: {e}")
        if self.wifi_analysis_stats:
            try:
                ClientAnalysis = importlib.import_module("lf_wifi_msgs").ClientAnalysis
                devices, attempts, disconnected, scanning, rejected, connected, _, _ = \
                    ClientAnalysis.stats_to_lists(self.wifi_analysis_stats)
                names = [self.devices_data.get(d, {}).get("hostname") or d for d in devices]
                categories = ["Disconnected", "Scans", "Association Attempts", "Association Rejected", "Connected"]
                totals = [sum(disconnected), sum(scanning), sum(attempts), sum(rejected), sum(connected)]
                report.set_obj_html(_obj_title="Client Connectivity Event Summary",
                                    _obj="Connection-related events seen on the clients' Wi-Fi during the test. They show how "
                                         "stable the clients' connection was while the stream played.")
                report.build_objective()
                colors = ['#e74c3c', '#f1c40f', '#e67e22', '#95a5a6', '#27ae60']
                graph = lf_bar_graph(
                    _data_set=[[value if index == series else 0 for index, value in enumerate(totals)]
                               for series in range(len(categories))],
                    _xaxis_name="", _yaxis_name="Count", _xaxis_categories=categories, _label=categories,
                    _graph_image_name="vlc_wifi_connectivity_status", _graph_title="Client Connectivity Status",
                    _stacked=True, _color=colors, _color_name=colors)
                report.set_graph_image(graph.build_bar_graph())
                report.move_graph_image()
                report.build_graph()
                report.set_table_title("Wifi Connectivity Analysis")
                report.build_table_title()
                self.robo_table(report, [{"Device": name, "Association Attempts": a, "Disconnected": d, "Scanning": sc,
                                          "Association Rejection": r, "Connected": c}
                                         for name, a, d, sc, r, c in zip(names, attempts, disconnected, scanning, rejected, connected)])
            except Exception as e:
                logger.warning(f"[WIFI] The Wi-Fi analysis could not be added to the report: {e}")
        if self.background_ping:
            self.background_ping.add_background_ping_to_report(report)

    def connectivity_findings(self):
        """Findings from the Wi-Fi analysis and the background ping."""
        findings = []
        if self.wifi_analysis_stats:
            try:
                ClientAnalysis = importlib.import_module("lf_wifi_msgs").ClientAnalysis
                devices, _, disconnected, _, _, connected, _, _ = ClientAnalysis.stats_to_lists(self.wifi_analysis_stats)
                total, drops = len(devices), sum(disconnected)
                gone = sum(1 for count in connected if count == 0)
                if total and drops and not gone:
                    findings.append(("warning", f"Clients disconnected {drops} time(s) during the test, but all {total} reconnected."))
                elif total and drops:
                    findings.append(("critical", f"Clients disconnected {drops} time(s); {gone} of {total} did not reconnect."))
            except Exception as e:
                logger.warning(f"[WIFI] Connectivity findings could not be computed: {e}")
        if self.background_ping and self.background_ping.bg_stats:
            rows = list(self.background_ping.bg_stats.values())
            losses = [row["loss_percent"] for row in rows if row.get("sent")]
            silent = sum(1 for row in rows if not row.get("sent"))
            if losses:
                average = sum(losses) / len(losses)
                if average <= 0:
                    findings.append(("positive", "No packet loss on the background ping."))
                elif average < 2:
                    findings.append(("positive", f"Packet loss on the background ping was minimal ({average:.1f}% on average)."))
                elif average < 10:
                    findings.append(("warning", f"Packet loss on the background ping was moderate ({average:.1f}% on average)."))
                else:
                    findings.append(("critical", f"Packet loss on the background ping was high ({average:.1f}% on average)."))
            if silent:
                findings.append(("warning", f"{silent} client(s) never sent a ping, so their connectivity could not be verified."))
        return findings

    def client_name(self, eid):
        return html_lib.escape(str(self.devices_data.get(eid, {}).get("hostname") or eid))

    def playback_findings(self):
        """Findings about how the clients played the stream."""
        findings = []
        clients = self.robo_client_ids()
        reporting = [eid for eid in clients if self.stats.get(eid)]
        if clients and not reporting:
            findings.append(("critical", "No client reported playback statistics, so the stream quality could not be assessed."))
        elif len(reporting) < len(clients):
            silent = ", ".join(self.client_name(e) for e in clients if e not in reporting)
            findings.append(("warning", f"{len(clients) - len(reporting)} of {len(clients)} client(s) never reported "
                                        f"playback statistics: {silent}."))
        for client, error in self.android_errors.items():
            findings.append(("critical", f"Android client {html_lib.escape(str(client))} could not run VLC: {html_lib.escape(str(error))}."))

        losses = []
        stalls = []
        for eid in reporting:
            stats = self.stats[eid]
            shown, lost = self._to_num(stats.get("frames_displayed")), self._to_num(stats.get("frames_lost"))
            if shown is not None and lost is not None and shown + lost > 0:
                losses.append((self.client_name(eid), 100.0 * lost / (shown + lost), lost))
            parsed = stats.get("parsed") if isinstance(stats.get("parsed"), dict) else {}
            count = self._to_num(parsed.get("stall_events_so_far"))
            if count is not None:
                stalls.append((self.client_name(eid), count))
        lossy = sorted((entry for entry in losses if entry[1] >= 1), key=lambda entry: -entry[1])
        if losses and not lossy:
            findings.append(("positive", f"Frame loss stayed under 1% on every laptop client (average {sum(entry[1] for entry in losses) / len(losses):.2f}%)."))
        for name, percent, lost in lossy[:3]:
            findings.append(("critical" if percent >= 5 else "warning", f"{name} lost {percent:.1f}% of its video frames ({lost:g} frames)."))
        if len(lossy) > 3:
            findings.append(("warning", f"{len(lossy) - 3} more client(s) lost 1% or more of their frames."))
        buffering = [entry for entry in stalls if entry[1] > 0]
        if stalls and not buffering:
            findings.append(("positive", "No possible buffering events on any Android client."))
        for name, count in buffering:
            findings.append(("warning", f"Android client {name} had {count:g} possible buffering event(s)."))

        events = self.transitions.get("host_rotation", [])
        if events:
            outages = [e["outage_s"] for e in events if e.get("outage_s") is not None]
            text = f"The hosted stream was switched {len(events)} time(s)"
            if outages:
                text += f"; it was down for {max(outages):.1f} s at most ({sum(outages) / len(outages):.1f} s on average) during a switch"
            findings.append(("neutral", text + "."))
            unconfirmed = [e for e in events if not e.get("up_time")]
            if unconfirmed:
                findings.append(("warning", f"The new stream was not confirmed after {len(unconfirmed)} switch(es)."))
        return findings

    def signal_findings(self):
        """Findings about the clients' signal strength, from the robot samples when there are any."""
        readings = {}
        for row in self.robo_rows:
            value = self._to_num(row.get("RSSI"))
            if value is not None and is_associated(row.get("BSSID", "")):
                readings.setdefault(row["Port"], []).append(abs(value))
        if not readings:
            for eid in self.robo_client_ids():
                value = self._to_num(self.devices_data[eid].get("rssi"))
                if value is not None:
                    readings[eid] = [abs(value)]
        if not readings:
            return []
        averages = {eid: sum(values) / len(values) for eid, values in readings.items()}
        weak = [eid for eid, value in averages.items() if value > 65]
        if not weak:
            return []
        names = ", ".join(self.client_name(e) for e in weak)
        return [("warning", f"{len(weak)} of {len(averages)} client(s) had weak signal (average RSSI below -65 dBm), "
                            f"which may have affected their playback: {names}.")]

    def robot_findings(self):
        """Findings about the robot run, roaming and band steering."""
        if not self.do_robo:
            return []
        findings = []
        if self.robo_unreachable:
            findings.append(("warning", f"The robot could not reach point(s) {', '.join(self.robo_unreachable)}, so they were skipped."))
        if self.robo_reached:
            findings.append(("neutral", f"The robot reached {len(self.robo_reached)} point(s) in the run ({self.robo_mode_name})."))
        if self.continuous and self.cycle_log:
            findings.append(("neutral" if len(self.cycle_log) >= self.cycles else "warning",
                             f"Completed {len(self.cycle_log)} of {self.cycles} cycle(s)."))
        if self.robo and self.robo.charging_timestamps:
            findings.append(("neutral", f"The robot went to charge {len(self.robo.charging_timestamps)} time(s) during the test."))
        if not self.robo_rows and self.continuous:
            findings.append(("critical", "No samples were collected while the robot moved."))
            return findings

        per_client = {}
        for port in self.robo_client_ids():
            per_client[port] = [r for r in self.robo_rows if r["Port"] == port]
        if self.do_roaming:
            roams, steers, gaps, lost = 0, 0, [], 0
            for rows in per_client.values():
                for previous, row in self.robo_roaming_events(rows):
                    if previous["Node"] != row["Node"]:
                        roams += 1
                        gaps.append(row["Epoch"] - previous["Epoch"])
                        window = [r for r in rows if previous["Epoch"] <= r["Epoch"] <= row["Epoch"]]
                        lost += counter_increase(r["Frames_Lost"] for r in window) or 0
                    else:
                        steers += 1
            if not roams:
                seen = unique_text(r["BSSID"] for r in self.robo_rows if is_associated(r["BSSID"]))
                findings.append(("warning", f"No roam between the listed APs was observed. The clients were on: {seen}."))
            else:
                findings.append(("positive", f"{roams} roam(s) between APs were observed across {len(per_client)} client(s)"
                                             + (f", plus {steers} band steer(s)." if steers else ".")))
                longest = max(gaps)
                findings.append(("warning" if longest > 5 else "positive",
                                 f"The longest roam took {longest:.1f} s; {lost:g} video frame(s) were lost during roams."))
        if self.do_bandsteering:
            steered = 0
            for rows in per_client.values():
                changes = self.robo_bssid_changes(rows)
                steered += len([1 for _, row in changes if not self.bssids or row["BSSID"] in self.bssids])
            if steered:
                findings.append(("positive", f"{steered} band steering event(s) were observed across {len(per_client)} client(s)."))
            else:
                seen = unique_text(r["BSSID"] for r in self.robo_rows if is_associated(r["BSSID"]))
                findings.append(("warning", f"No band steering was observed; the clients stayed on {seen}."))
        return findings

    def add_key_findings(self, report):
        """A short, plain-English summary of what the test showed, most important first."""
        findings = (self.playback_findings() + self.signal_findings() + self.robot_findings()
                    + self.connectivity_findings())
        order = {"critical": 0, "warning": 1, "neutral": 2, "positive": 3}
        findings.sort(key=lambda finding: order[finding[0]])
        if findings:
            report.build_findings_card("Key Findings", [{"type": kind, "text": text} for kind, text in findings])

    def write_stats_csvs(self, folder):
        """One CSV per client with every playback sample the test collected. Returns the file names."""
        names = []
        for eid in self.robo_client_ids():
            samples = self._series_copy(eid)
            if not samples:
                continue
            device = self.devices_data[eid]
            name = re.sub(r"[^A-Za-z0-9_.-]+", "_", f"{device.get('hostname') or eid}_{eid}") + "_vlc_stats_report.csv"
            try:
                with open(os.path.join(folder, name), "w", newline="", encoding="utf-8") as fh:
                    writer = csv.DictWriter(fh, fieldnames=STATS_CSV_HEADERS)
                    writer.writeheader()
                    for sample in samples:
                        stats = sample["stats"]
                        parsed = stats.get("parsed") if isinstance(stats.get("parsed"), dict) else {}
                        if self.host_rotate and self.host_media:
                            stream = self._media_playing_at(sample["t"]) or "-"
                        else:
                            stream = self._stream_label(stats.get("active_stream", "-")) if stats.get("active_stream", "-") != "-" else "-"
                        row = {
                            "TimeStamp": datetime.fromtimestamp(sample["t"]).strftime("%Y-%m-%d %H:%M:%S"),
                            "Device": device.get("hostname") or eid,
                            "Port": eid,
                            "Device_Type": device.get("device type"),
                            "MAC": device.get("mac"),
                            "Channel": device.get("channel"),
                            "RSSI": device.get("rssi"),
                            "Link_Rate": device.get("link rate"),
                            "Active_Stream": stream,
                            "Video_Decoded": stats.get("video_decoded"),
                            "Audio_Decoded": stats.get("audio_decoded"),
                            "Frames_Displayed": stats.get("frames_displayed"),
                            "Frames_Lost": stats.get("frames_lost"),
                            "Buffers_Played": stats.get("buffers_played"),
                            "Buffers_Lost": stats.get("buffers_lost"),
                            "Discontinuities": stats.get("discontinuities"),
                            "Bitrate_kbps": self._sample_metrics(stats).get("bitrate"),
                            "Framerate_fps": parsed.get("framerate_fps"),
                            "Stall_Events": parsed.get("stall_events_so_far"),
                        }
                        writer.writerow({k: ("NA" if v in (None, "") else v) for k, v in row.items()})
                names.append(name)
            except OSError as e:
                logger.warning(f"[CSV] Could not write {name}: {e}")
        return names

    def extract_data_for_reporting_for_laptop_clients(self):

        hostname, device_type, mac, channel, rssi, link = [], [], [], [], [], []
        video_decoded,  frames_displayed, frames_lost = [], [], []
        audio_decoded = []
        active_stream = []

        for eid, device in self.devices_data.items():
            if self.host_res and self.host_res == eid:
                # skipping host
                continue
            if device['device type'].lower() == "android":
                continue
            hostname.append(device.get("hostname", ""))
            device_type.append(device.get("device type", ""))
            mac.append(device.get("mac", ""))
            channel.append(device.get("channel", ""))
            rssi.append(device.get("rssi", ""))
            link.append(device.get("link rate", ""))

            stats = self.stats.get(eid)
            if stats:
                video_decoded.append(stats.get("video_decoded", "0"))
                audio_decoded.append(stats.get("audio_decoded", "0"))
                frames_displayed.append(stats.get("frames_displayed", "0"))
                frames_lost.append(stats.get("frames_lost", "0"))
                active_stream.append(self._active_stream_for(eid, stats))
            else:
                video_decoded.append("0")
                audio_decoded.append("0")
                frames_displayed.append("0")
                frames_lost.append("0")
                active_stream.append("-")
        return {
            "hostnames": hostname,
            "device_types": device_type,
            "mac": mac,
            "channel": channel,
            "rssi": rssi,
            "link": link,
            "video_decoded": video_decoded,
            "frames_displayed": frames_displayed,
            "frames_lost": frames_lost,
            "audio_decoded": audio_decoded,
            "active_stream": active_stream
        }

    def extract_data_for_reporting_for_android_clients(self):
        hostname, device_type, mac, channel, rssi, link = [], [], [], [], [], []
        video_codec, audio_codec, audio_channels, audio_sample_rate = [], [], [], []
        demux_bitrate, input_bitrate = [], []
        framerate, buffering_events = [], []
        vlc_foreground = []
        for eid, device in self.devices_data.items():
            if device['device type'].lower() != "android":
                # skipping non-android clients
                continue
            hostname.append(device.get("hostname", ""))
            device_type.append(device.get("device type", ""))
            mac.append(device.get("mac", ""))
            channel.append(device.get("channel", ""))
            rssi.append(device.get("rssi", ""))
            link.append(device.get("link rate", ""))

            stats = self.stats.get(eid)
            # stats["parsed"] holds demux_bitrate_kbps, input_bitrate_kbps, video_codec,
            # audio_codec, channels, sample_rate_hz, framerate_fps, elapsed_time_sec (see vlc_android.py).
            stats = stats.get("parsed") if stats else None
            if stats:
                video_codec.append(stats.get("video_codec", "N/A"))
                audio_codec.append(stats.get("audio_codec", "N/A"))
                audio_channels.append(stats.get("channels", "N/A"))
                audio_sample_rate.append(stats.get("sample_rate_hz", "N/A"))
                demux_bitrate.append(stats.get("demux_bitrate_kbps", "0"))
                input_bitrate.append(stats.get("input_bitrate_kbps", "0"))
                framerate.append(stats.get("framerate_fps", "N/A"))
                buffering_events.append(stats.get("stall_events_so_far", "N/A"))
                fg = stats.get("vlc_in_foreground")
                vlc_foreground.append("Yes" if fg is True else ("No" if fg is False else "N/A"))
            else:
                video_codec.append("N/A")
                audio_codec.append("N/A")
                audio_channels.append("N/A")
                audio_sample_rate.append("N/A")
                demux_bitrate.append("0")
                input_bitrate.append("0")
                framerate.append("N/A")
                buffering_events.append("N/A")
                vlc_foreground.append("N/A")
        return {
            "hostnames": hostname,
            "device_types": device_type,
            "mac": mac,
            "channel": channel,
            "rssi": rssi,
            "link": link,
            "video_codec": video_codec,
            "audio_codec": audio_codec,
            "audio_channels": audio_channels,
            "audio_sample_rate": audio_sample_rate,
            "demux_bitrate": demux_bitrate,
            "input_bitrate": input_bitrate,
            "framerate": framerate,
            "buffering_events": buffering_events,
            "vlc_foreground": vlc_foreground
        }

    def extract_data_for_reporting_for_host(self):
        hostname, device_type, mac, channel, rssi, link = [], [], [], [], [], []
        input_bytes_read = []
        input_bitrate = []
        demux_bytes_read = []
        demux_bitrate = []
        discontinuities = []

        for eid, device in self.devices_data.items():
            if eid != self.host_res:
                # skipping client that is not host
                continue
            hostname.append(device.get("hostname", ""))
            device_type.append(device.get("device type", ""))
            mac.append(device.get("mac", ""))
            channel.append(device.get("channel", ""))
            rssi.append(device.get("rssi", ""))
            link.append(device.get("link rate", ""))

            stats = self.stats.get(eid)

            if stats:
                input_bytes_read.append(stats.get("input_bytes_read", "0 KiB"))

                input_bitrate.append(stats.get("input_bitrate", "0 kb/s"))

                demux_bytes_read.append(stats.get("demux_bytes_read", "0 KiB"))

                demux_bitrate.append(stats.get("demux_bitrate", "0 kb/s"))

                discontinuities.append(stats.get("discontinuities", "Constant"))
            else:
                input_bytes_read.append("0 KiB")
                input_bitrate.append("0 kb/s")
                demux_bytes_read.append("0 KiB")
                demux_bitrate.append("0 kb/s")
                discontinuities.append("0")

        return {
            "hostnames": hostname,
            "device_types": device_type,
            "mac": mac,
            "channel": channel,
            "rssi": rssi,
            "link": link,
            "input_bytes_read": input_bytes_read,
            "input_bitrate": input_bitrate,
            "demux_bytes_read": demux_bytes_read,
            "demux_bitrate": demux_bitrate,
            "discontinuities": discontinuities,
        }

    def extract_transition_data(self):
        """Flatten every captured stream-switch event into one row per transition,
        per device, for the 'Stream Transition Events' report table."""
        rows = []
        for eid, events in self.transitions.items():
            if eid == "host_rotation":
                continue  # host-rotation switches have their own tables, built from the series
            hostname = self.devices_data.get(eid, {}).get("hostname", eid)
            for i, ev in enumerate(events, start=1):
                pre = ev.get("pre_switch_stats") or {}
                switch_time = ev.get("switch_time")
                time_str = (
                    datetime.fromtimestamp(switch_time).strftime("%H:%M:%S")
                    if switch_time else "N/A"
                )
                rows.append({
                    "Device Name": hostname,
                    "Transition #": i,
                    "Time": time_str,
                    "From Stream": self._stream_label(ev.get("from_stream", "")),
                    "To Stream": self._stream_label(ev.get("to_stream", "")),
                    "Frames Displayed (pre-switch)": pre.get("frames_displayed", "0"),
                    "Frames Lost (pre-switch)": pre.get("frames_lost", "0"),
                    "Demux Bitrate (pre-switch)": pre.get("demux_bitrate", "0 kb/s"),
                })
        return rows

    def build_configuration_cards(self, report, test_setup_info):
        """Test configuration card and device summary card of the report."""
        items = []
        for label, value in test_setup_info.items():
            if label in ("Devies", "No of Devices"):
                continue
            if isinstance(value, (list, tuple)):
                value = ", ".join(str(part) for part in value)
            items.append({"label": escape(str(label)), "value": escape(str(value))})
        report.build_info_card(title="Test Configuration", items=items)
        platforms = {"android": "Android", "windows": "Windows", "linux/interop": "Linux", "mac os": "macOS"}
        report.build_device_summary_card([
            {"name": device.get("hostname") or eid,
             "platform": platforms.get(str(device.get("device type")).lower(), str(device.get("device type")))}
            for eid, device in self.devices_data.items()
        ])

    def build_device_metrics_table(self, report_obj, device_info, metrics):
        """device_info: dict with Device Name/Type/Mac/Channel/RSSI keys.
        metrics: list of (metric, value) tuples."""
        rowspan_count = len(metrics)

        # first metric row with device info
        first_metric = metrics[0]
        html_rows = f"""
        <tr>
        <td rowspan="{rowspan_count}">{device_info.get('Device Name', '')}</td>
        <td rowspan="{rowspan_count}">{device_info.get('Device Type', '')}</td>
        <td rowspan="{rowspan_count}">{device_info.get('Mac Address', '')}</td>
        <td rowspan="{rowspan_count}">{device_info.get('Channel', '')}</td>
        <td rowspan="{rowspan_count}">{device_info.get('RSSI (dBm)', '')}</td>
        <td>{first_metric[0]}</td>
        <td>{first_metric[1]}</td>
        </tr>
        """

        # remaining metric rows without device info
        for metric in metrics[1:]:
            html_rows += f"""
        <tr>
        <td>{metric[0]}</td>
        <td>{metric[1]}</td>
        </tr>
        """

        # full table with headers
        table_html = f"""
        <div class='table-wrap'>
        <table class='data-table'>
        <tr>
            <th>Device Name</th>
            <th>Device Type</th>
            <th>Mac Address</th>
            <th>Channel</th>
            <th>RSSI (dBm)</th>
            <th>Metric</th>
            <th>Value</th>
        </tr>
        {html_rows}
        </table>
        </div>
        """

        report_obj.html += table_html

    def print_run_summary(self):
        """One line per selected device: did it report, and did it actually receive
        anything? Reading the raw stats dict to answer that is too easy to get wrong."""
        logger.info("\n" + "=" * 72)
        logger.info("RUN SUMMARY")
        logger.info("=" * 72)

        for eid, device in self.devices_data.items():
            dtype = device.get("device type", "?")
            stats = self.stats.get(eid)

            if not stats:
                logger.warning(f"  {eid:<18} {dtype:<14} NO DATA -- never reported to the collector")
                continue

            if device.get("device type", "").lower() == "android":
                parsed = stats.get("parsed", {}) if isinstance(stats, dict) else {}
                rate = parsed.get("input_bitrate_kbps")
                fg = parsed.get("vlc_in_foreground")
                if rate:
                    logger.info(f"  {eid:<18} {dtype:<14} RECEIVING  ~{rate} kb/s on wlan0, "
                                f"VLC foreground={fg}")
                else:
                    logger.info(f"  {eid:<18} {dtype:<14} reported, but no throughput measured")
                continue

            def as_int(v):
                try:
                    return int(float(str(v).split()[0]))
                except Exception:
                    return 0

            read = as_int(stats.get("input_bytes_read", "0"))
            shown = as_int(stats.get("frames_displayed", "0"))
            disc = stats.get("discontinuities", "0")
            if read == 0:
                logger.warning(f"  {eid:<18} {dtype:<14} NO TRAFFIC -- 0 bytes read. The stream is not "
                               f"reaching this device.")
            elif shown == 0:
                logger.warning(f"  {eid:<18} {dtype:<14} PARTIAL -- {read} KiB read but 0 frames "
                               f"displayed ({disc} discontinuities). Too much loss to decode video.")
            else:
                logger.info(f"  {eid:<18} {dtype:<14} PLAYING -- {shown} frames displayed, "
                            f"{read} KiB read, {disc} discontinuities")

        if self.android_errors:
            logger.error("\n  Android automation errors:")
            for eid, msg in self.android_errors.items():
                logger.error(f"    {eid}: {msg}")

        logger.info("=" * 72 + "\n")

    def report_overview(self):
        """Purpose of the test, worded for the way it was run."""
        overview = (
            "The Candela VLC streaming test evaluates how an Access Point carries video and audio streams to real "
            "clients (Windows, Linux, macOS and Android). It checks that streams start, play steadily and are "
            "decoded cleanly, using frames displayed and lost, audio buffers played and lost, and input bitrate. "
            "An AP that handles its clients well should show few lost frames and buffers and a steady bitrate "
            "under varying Wi-Fi conditions.")
        if self.do_roaming:
            overview += (
                " In this run the clients keep streaming while the robot carries them between the coverage areas "
                "of different APs, so the report also shows each roam and the streaming quality around it.")
        elif self.do_bandsteering:
            overview += (
                " In this run the clients keep streaming while the robot moves them, so the report also shows "
                "whether the AP steers them between its bands and the streaming quality around each change.")
        elif self.do_robo:
            overview += (
                " In this run the clients are carried by a robot to the chosen points and measured at each one.")
        return overview

    def create_report(self):
        try:

            report = lf_report(_output_pdf='VLC_Streaming_Report.pdf',
                               _output_html='VLC_Streaming_Report.html',
                               _results_dir_name="VLC_Streaming_Report",
                               _path=self.report_dir if self.do_webui else '')
            self.report_path_date_time = report.path_date_time

            report.set_title("LANforge Interop<br>VLC Streaming Test<br>"
                             "<span style='font-size:0.45em; font-weight:400;'>(Real Client Video Streaming Validation)</span>")
            report.build_banner()

            report.set_obj_html(_obj_title="Test Overview", _obj=self.report_overview())
            report.build_objective()

            try:
                self.add_key_findings(report)
            except Exception as e:
                logger.warning(f"[REPORT] Key findings could not be added: {e}", exc_info=True)

            final_data = self.extract_data_for_reporting_for_laptop_clients()
            android_data = self.extract_data_for_reporting_for_android_clients()
            if len(final_data["hostnames"]) == 0:
                logger.info("No client data available for report generation.Continuing without client data.")
            else:
                report.set_table_title("Video Frames per Device")
                report.build_table_title()

                bar_graph_horizontal = lf_bar_graph_horizontal(
                    _data_set=[[int(float(x)) for x in final_data["frames_lost"]], [int(float(x)) for x in final_data["frames_displayed"]]],
                    _xaxis_name="No of Frames",
                    _yaxis_name="Device Name",
                    _yaxis_categories=final_data["hostnames"],
                    _graph_title="Video Frames Displayed/Lost per Device",
                    _graph_image_name="video_frames_per_device",
                    _label=["Frames Lost", "Frames Displayed"]
                )
                graph_image = bar_graph_horizontal.build_bar_graph_horizontal()
                report.set_graph_image(graph_image)
                report.move_graph_image()
                report.build_graph()

                report.set_obj_html(_obj_title="Test Results For Clients(Laptops)",
                                    _obj="The table below provides detailed information of both the Audio and Video Playback statistics of laptop device acting as clients.")
                report.build_objective()
                final_test_results = {

                    "Device Name": final_data["hostnames"],
                    "Device Type": final_data["device_types"],
                    "MAC Address": final_data["mac"],
                    "Channel": final_data["channel"],
                    "RSSI": final_data["rssi"],
                    "Link Rate": final_data["link"],
                    "Video Decoded ": final_data["video_decoded"],
                    "Frames Displayed ": final_data["frames_displayed"],
                    "Frames Lost ": final_data["frames_lost"],
                    "Audio Decoded ": final_data["audio_decoded"],
                    "Active Stream (last sample)": final_data["active_stream"],
                }

                test_results_df = pd.DataFrame(final_test_results)
                report.set_table_dataframe(test_results_df)
                report.build_table()
            if len(android_data["hostnames"]) == 0:
                logger.info("No Android client data available for report generation.Continuing without Android client data.")
            else:
                report.set_table_title("Test Results For Clients(Androids)")
                report.build_table_title()

                android_test_results = {

                    "Device Name": android_data["hostnames"],
                    "Device Type": android_data["device_types"],
                    "MAC Address": android_data["mac"],
                    "Channel": android_data["channel"],
                    "RSSI": android_data["rssi"],
                    "Link Rate": android_data["link"],
                    "Video Codec": android_data["video_codec"],
                    "Audio Codec": android_data["audio_codec"],
                    "Audio Channels": android_data["audio_channels"],
                    "Audio Sample Rate (Hz)": android_data["audio_sample_rate"],
                    "Demux Bitrate (kb/s)": android_data["demux_bitrate"],
                    "Input Bitrate (kb/s)": android_data["input_bitrate"],
                    "Framerate (fps)": android_data["framerate"],
                    "Possible Buffering Events": android_data["buffering_events"],
                    "VLC Playing": android_data["vlc_foreground"],
                }

                android_test_results_df = pd.DataFrame(android_test_results)
                android_test_results_df = android_test_results_df.fillna("None")

                report.set_table_dataframe(android_test_results_df)
                report.build_table()

                report.set_obj_html(_obj_title="Note", _obj=(
                    "VLC statistics on Android devices show audio parameters such as channel count and" +
                    " sample rate as zero due to Media Codec limitations in Android. This behavior is application-specific and " +
                    "does not indicate an issue with audio decoding or streaming quality. Unlike the laptop clients, the Android " +
                    "VLC app has no interface that reports exact frame-drop or buffer-loss counts, so \"Possible Buffering " +
                    "Events\" is a derived signal instead of a direct count: it increments whenever the on-screen playback " +
                    "position advances noticeably slower than real time between two polls, which is the closest available " +
                    "indicator of a stall or rebuffer on this platform. When Android runs in "
                    "playback-only mode (--android_simple), VLC's decode counters are not "
                    "reachable at all, so codec fields read N/A and the Input Bitrate column "
                    "instead reports bytes received on the phone's wlan0 interface, sampled "
                    "over adb. Note that figure covers all wlan0 traffic, not only this "
                    "multicast group -- during a dedicated streaming test the stream dominates, "
                    "but it is not a stream-isolated measurement."))
                report.build_objective()

                if self.android_errors:
                    error_lines = "; ".join(f"{eid}: {msg}" for eid, msg in self.android_errors.items())
                    report.set_obj_html(_obj_title="Android Automation Failure", _obj=(
                        f"Android automation reported a failure on "
                        f"{len(self.android_errors)} device(s) -- that's why their row(s) above show no "
                        f"data rather than genuine playback stats: {error_lines}"))
                    report.build_objective()
            if self.host_res:
                report.set_table_title("Test Result For Host")
                report.build_table_title()
                report_data = self.extract_data_for_reporting_for_host()

                for i in range(len(report_data["hostnames"])):
                    device_info = {
                        "Device Name": report_data["hostnames"][i],
                        "Device Type": report_data["device_types"][i],
                        "Mac Address": report_data["mac"][i],
                        "Channel": report_data["channel"][i],
                        "RSSI (dBm)": report_data["rssi"][i],
                    }
                    metrics = [
                        ("Input bytes read", report_data["input_bytes_read"][i]),
                        ("Input bitrate", report_data["input_bitrate"][i]),
                        ("Demux bytes read", report_data["demux_bytes_read"][i]),
                        ("Demux bitrate", report_data["demux_bitrate"][i]),
                        ("Discontinuities", report_data["discontinuities"][i]),
                    ]
                    self.build_device_metrics_table(report, device_info, metrics)

            timeline_rows = self.extract_rotation_timeline_rows()
            if timeline_rows:
                report.set_obj_html(_obj_title="Host Rotation Timeline", _obj=(
                    "Each row is one switch of the hosted media. 'Switch Delay' is how late the switch "
                    "started versus its schedule; 'Outage Gap' is the time from the switch starting "
                    "until the new stream was seen transmitting again (accurate to about 1 s). "
                    "The gap is the deliberate stop and relaunch of the host."))
                report.build_objective()
                report.set_table_dataframe(pd.DataFrame(timeline_rows))
                report.build_table()

            rotation_rows = self.extract_rotation_transition_rows()
            if rotation_rows:
                report.set_obj_html(_obj_title="Stream Transition Events (Host Rotation)", _obj=(
                    f"Per device and per switch: the last sample before the switch compared with the first "
                    f"sample at least {self.post_switch_delay}s after the new stream came up. Frame and "
                    f"discontinuity counters are cumulative, so the number in brackets is the change over "
                    f"that window. n/a means no usable sample was received in the window, or the device "
                    f"(for example Android in simple mode) does not report that counter."))
                report.build_objective()
                report.set_table_dataframe(pd.DataFrame(rotation_rows))
                report.build_table()

            transition_rows = self.extract_transition_data()
            if transition_rows:
                report.set_obj_html(_obj_title="Stream Transition Events", _obj=(
                    "The table below lists every automatic switch between the two configured " +
                    "multicast streams, together with the stats captured for the outgoing stream " +
                    "immediately before each switch."))
                report.build_objective()
                transitions_df = pd.DataFrame(transition_rows)
                report.set_table_dataframe(transitions_df)
                report.build_table()

            self.write_stats_csvs(report.path_date_time)

            if self.do_robo:
                self.add_robo_report_sections(report)

            self.add_analysis_to_report(report)

            self.build_configuration_cards(report, self.generate_test_setup_info())

            report.build_footer()
            report.write_html()
            report.write_pdf(_page_width="420mm", _page_height="420mm")
            self.save_run_artifacts()
        except Exception as e:
            logger.error(f"Error in create_report function {e}", exc_info=True)

    # Robot, roaming and band steering

    @property
    def robo_mode_name(self):
        features = [name for name, enabled in (("Roaming", self.do_roaming),
                                               ("Band Steering", self.do_bandsteering)) if enabled]
        if features:
            return f"{' and '.join(features)} (continuous)"
        return "Robot (continuous)" if self.continuous else "Robot (per point)"

    def robo_connect(self):
        """Reach the robot and set up its run. Raises if the robot can't be reached."""
        self.robo = robo_base_class.RobotClass(robo_ip=self.robo_ip, angle_list=self.rotations)
        self.robo.coordinate_list = self.coordinates
        self.robo.total_cycles = self.cycles
        self.robo.time_to_reach = int(float(self.robot_wait_duration) * 60)

        if self.do_webui:
            report_dir = os.path.abspath(self.report_dir)
            self.robo.runtime_dir = report_dir
            self.robo.ip = self.manager_ip
            self.robo.testname = self.test_name
            self.robo.nav_data_path = os.path.join(os.path.dirname(os.path.dirname(report_dir)),
                                                   "nav_data.json")
            self.robo_data_dir = report_dir
            os.makedirs(self.robo_data_dir, exist_ok=True)
        else:
            self.robo_data_dir = tempfile.mkdtemp(prefix=f"vlc_robot_{self.run_stamp}_")

    def robo_run(self):
        """Start the clients, drive the robot, then stop the clients."""
        started = False
        try:
            path = None
            if self.continuous:
                # Reach the starting point before any playback is measured.
                self.robo_check_stop()
                self.robo_wait_for_battery()
                path = self.robo.get_coordinates_list()
                self.robo_check_stop()
                if not path:
                    logger.error("[ROBOT] No point could be reached -- ending the test.")
                    return
                self.robo_reached.append(self.robo.from_coordinate)
                self.robo_coordinate = self.robo.from_coordinate
                self.robo_leg = (self.robo_coordinate, self.robo_coordinate)

            self.start_analysis()
            self.start_generic()
            started = True
            self.begin_rotation_clock()
            self.robo_wait_for_clients()

            if self.continuous:
                self.robo_run_continuous(path)
            else:
                self.robo_run_per_point()
            logger.info("[ROBOT] Robot run completed.")
        except RobotStopRequested as e:
            logger.info(f"[ROBOT] Robot run stopped: {e}")
        except Exception as e:
            logger.error(f"[ROBOT] Robot run failed: {e}", exc_info=True)
        finally:
            self.robo_stop_sampler()
            if started:
                self.robo_release_clients()
                self.stop_analysis()
            self.robo_finished = True

    def robo_run_per_point(self):
        for coordinate in self.coordinates:
            self.robo_check_stop()
            self.robo_wait_for_battery()
            if not self.robo_move(coordinate):
                continue
            for angle in (self.rotations or [None]):
                if not self.robo_measure(coordinate, angle):
                    break

    def robo_measure(self, coordinate, angle):
        """Record one window of --duration seconds at a point (and angle). False if the point
        can't be returned to after the robot went to charge."""
        while True:
            self.robo_check_stop()
            if self.robo_wait_for_battery() and not self.robo_move(coordinate):
                return False
            if angle is not None:
                if not self.robo.rotate_angle(angle_degree=angle):
                    logger.warning(f"[ROBOT] Rotation to {angle} at {coordinate} was not confirmed.")
                self.robo_check_stop()
            self.robo_coordinate = coordinate
            self.robo_angle = "" if angle is None else angle
            self.robo_measuring = True
            label = f"point {coordinate}" + ("" if angle is None else f", angle {angle}")
            logger.info(f"[ROBOT] Measuring at {label} for {self.duration}s")

            rows = []
            interrupted = False
            start = time.time()
            end = start + self.duration
            try:
                while time.time() < end:
                    self.robo_check_stop()
                    if self.robo_wait_for_battery():
                        interrupted = True
                        break
                    rows.extend(self.robo_sample())
                    time.sleep(max(0.0, min(SAMPLE_INTERVAL_S, end - time.time())))
            finally:
                self.robo_measuring = False
                # Also keeps what was collected when the run is stopped mid-window; a window cut
                # short by a battery pause is discarded and measured again.
                if not interrupted and rows:
                    self.robo_record(rows)
                    self.robo_windows.append({"coordinate": coordinate, "angle": angle,
                                              "start": start, "end": time.time(), "rows": rows})
            if not interrupted:
                return True
            logger.info(f"[ROBOT] Battery pause during {label} -- measuring it again.")
            if not self.robo_move(coordinate):
                return False

    def robo_run_continuous(self, path):
        self.robo_start_sampler()
        cycle = 1
        self.robo.current_cycle = cycle
        cycle_start = datetime.now()
        logger.info(f"[ROBOT] Starting cycle {cycle} of {self.cycles}")
        # The path is the tail of the full tour (points repeated per cycle, then the start
        # again), so a cycle ends wherever its position in that tour is a whole lap.
        points = len(self.coordinates)
        offset = points * self.cycles + 1 - len(path)
        for position, coordinate in enumerate(path, offset):
            self.robo_check_stop()
            self.robo_wait_for_battery()
            matched = self.robo_move(coordinate)
            if matched:
                self.robo_sleep(COORDINATE_DWELL_S)
            if position % points == 0:
                self.cycle_log.append((cycle, cycle_start, datetime.now()))
                cycle_start = datetime.now()
                logger.info(f"[ROBOT] Completed cycle {cycle} of {self.cycles}")
                if cycle < self.cycles:
                    cycle += 1
                    self.robo.current_cycle = cycle
                    logger.info(f"[ROBOT] Starting cycle {cycle} of {self.cycles}")

    def robo_check_stop(self):
        if self.stop_requested():
            raise RobotStopRequested("stop requested from the web UI")

    def robo_sleep(self, seconds):
        end = time.time() + seconds
        while time.time() < end:
            self.robo_check_stop()
            time.sleep(max(0.0, min(1, end - time.time())))

    def robo_wait_for_battery(self):
        """Blocks while the robot charges. True if it had to go and charge."""
        paused, stopped, _ = self.robo.wait_for_battery(monitor_function=self.robo_check_stop)
        if stopped:
            raise RobotStopRequested("stopped while checking the robot battery")
        return paused

    def robo_move(self, coordinate):
        logger.info(f"[ROBOT] Moving to point {coordinate}")
        self.robo_leg = (self.robo_coordinate, coordinate)
        matched, abort = self.robo.move_to_coordinate(coord=coordinate,
                                                      monitor_function=self.robo_check_stop)
        self.robo_check_stop()
        if abort:
            raise RobotStopRequested("the robot aborted the movement or stopped responding")
        if matched:
            self.robo_coordinate = coordinate
            self.robo_reached.append(coordinate)
            logger.info(f"[ROBOT] Reached point {coordinate}")
        else:
            self.robo_unreachable.append(coordinate)
            logger.warning(f"[ROBOT] Could not reach point {coordinate} -- skipping it.")
        return matched

    def robo_client_ids(self):
        return [eid for eid in self.devices_data if eid != self.host_res]

    def robo_wait_for_clients(self):
        expected = []
        for eid in self.robo_client_ids():
            if self.devices_data[eid].get("device type", "").lower() == "android":
                reports = not self.android_no_stats
            else:
                reports = not self.client_simple
            if reports:
                expected.append(eid)
        if not expected:
            logger.info(f"[ROBOT] Giving the clients {CLIENT_START_WAIT_NO_STATS_S}s to start playback.")
            self.robo_sleep(CLIENT_START_WAIT_NO_STATS_S)
            return
        end = time.time() + CLIENT_START_TIMEOUT_S
        while time.time() < end:
            missing = [eid for eid in expected if eid not in self.stats]
            if not missing:
                return
            self.robo_sleep(1)
        logger.warning(f"[ROBOT] No statistics yet from {missing} -- continuing without waiting further.")

    def robo_release_clients(self):
        """Ask the clients to close VLC themselves, then stop their cross-connects."""
        self.release_clients = True
        logger.info(f"[ROBOT] Waiting {CLIENT_RELEASE_WAIT_S}s for the clients to finish.")
        try:
            time.sleep(CLIENT_RELEASE_WAIT_S)
        finally:
            self.stop_generic()

    def robo_wifi_stats(self):
        """Current Wi-Fi association of every client port, keyed by port id."""
        wifi = {}
        try:
            for entry in self.json_get("/ports/all/")["interfaces"]:
                for port_id, data in entry.items():
                    if port_id in self.devices_data:
                        wifi[port_id] = {
                            "BSSID": str(data.get("ap") or "NA").upper(),
                            "Channel": data.get("channel") or "NA",
                            "RSSI": str(data.get("signal") or "NA").replace("dBm", "").strip(),
                        }
        except Exception as e:
            logger.warning(f"[ROBOT] Could not read port data: {e}")
        return wifi

    def robo_latest_stats(self, eid, now):
        with self.series_lock:
            samples = self.series.get(eid)
            latest = samples[-1] if samples else None
        if latest and now - latest["t"] <= STATS_MAX_AGE_S:
            return latest["stats"]
        return {}

    def robo_sample(self):
        """One row per client: where the robot is, what the client is associated to, and
        how its playback is doing."""
        wifi = self.robo_wifi_stats()
        x, y, from_coord, to_coord = self.robo.get_robot_pose()
        # The robot class leaves from == to once it arrives; the wait there belongs to the leg.
        if not to_coord or from_coord == to_coord:
            from_coord, to_coord = self.robo_leg
        now = time.time()
        stamp = datetime.fromtimestamp(now).strftime("%Y-%m-%d %H:%M:%S")
        rows = []
        for eid in self.robo_client_ids():
            stats = self.robo_latest_stats(eid, now)
            metrics = self._sample_metrics(stats) if stats else {}
            row = {"TimeStamp": stamp,
                   "Epoch": now,
                   "Device": self.devices_data[eid].get("hostname") or eid,
                   "Port": eid,
                   "Coordinate": self.robo_coordinate,
                   "Angle": self.robo_angle,
                   "X": x, "Y": y,
                   "From_Coord": from_coord if self.continuous else "",
                   "To_Coord": to_coord if self.continuous else "",
                   "Frames_Displayed": metrics.get("frames_displayed"),
                   "Frames_Lost": metrics.get("frames_lost"),
                   "Buffers_Lost": self._to_num(stats.get("buffers_lost")),
                   "Bitrate_kbps": metrics.get("bitrate")}
            row.update({k: "NA" for k in ("BSSID", "Channel", "RSSI")})
            row.update(wifi.get(eid, {}))
            if self.do_roaming:
                row["Node"] = self.bssid_to_node.get(row["BSSID"], "NA")
            rows.append(row)
        return rows

    def robo_record(self, rows):
        """Keep the rows and append them to the per-device CSV files."""
        self.robo_rows.extend(rows)
        headers = ROBO_CSV_HEADERS + (["Node"] if self.do_roaming else [])
        try:
            for row in rows:
                name = re.sub(r"[^A-Za-z0-9_.-]+", "_", f"{row['Device']}_{row['Port']}")
                path = os.path.join(self.robo_data_dir, f"{name}_vlc_robot_report.csv")
                first = path not in self.robo_csv_files
                with open(path, "w" if first else "a", newline="", encoding="utf-8") as fh:
                    writer = csv.DictWriter(fh, fieldnames=headers)
                    if first:
                        writer.writeheader()
                        self.robo_csv_files.append(path)
                    writer.writerow({k: ("NA" if row.get(k) is None else row.get(k)) for k in headers})
        except OSError as e:
            logger.warning(f"[ROBOT] Could not write the robot CSV: {e}")

    def robo_start_sampler(self):
        def loop():
            while not self.sampler_stop.is_set():
                try:
                    self.robo_record(self.robo_sample())
                except Exception as e:
                    logger.warning(f"[ROBOT] Sampling failed: {e}")
                self.sampler_stop.wait(SAMPLE_INTERVAL_S)

        self.sampler_stop.clear()
        self.sampler_thread = threading.Thread(target=loop, daemon=True)
        self.sampler_thread.start()

    def robo_stop_sampler(self):
        self.sampler_stop.set()
        if self.sampler_thread and self.sampler_thread.is_alive():
            self.sampler_thread.join(timeout=15)

    def add_robo_report_sections(self, report):
        """Add every robot section to the report. A failing section doesn't stop the others."""
        for section in (self.add_robo_summary, self.add_robo_floor_plan, self.add_robo_results,
                        self.add_robo_roaming, self.add_robo_bandsteering, self.add_robo_cycles,
                        self.add_robo_charging, self.add_robo_live_view):
            try:
                section(report)
            except Exception as e:
                logger.error(f"[ROBOT] Report section {section.__name__} failed: {e}", exc_info=True)
        for path in self.robo_csv_files:
            try:
                shutil.copy(path, report.path_date_time)
            except (OSError, shutil.Error) as e:
                logger.warning(f"[ROBOT] Could not copy {path} into the report: {e}")

    @staticmethod
    def robo_title(report, title, text=" "):
        report.set_obj_html(_obj_title=title, _obj=text)
        report.build_objective()

    @staticmethod
    def robo_table(report, rows):
        report.set_table_dataframe(pd.DataFrame(rows))
        report.build_table()

    def add_robo_summary(self, report):
        self.robo_title(report, "Robot Test Summary",
                        f"Mode: {self.robo_mode_name}. Points reached, in order: "
                        f"{', '.join(self.robo_reached) or 'none'}. Points not reached: "
                        f"{', '.join(self.robo_unreachable) or 'none'}.")

    def robo_summarise(self, rows, previous=None):
        """Table columns describing one device over a set of samples. `previous` is the
        sample before them, so counter growth between two sets is not lost."""
        counted = ([previous] if previous else []) + rows
        return {
            "BSSID": unique_text(r["BSSID"] for r in rows),
            "Channel": unique_text(r["Channel"] for r in rows),
            "Avg RSSI (dBm)": show_number(mean_of(self._to_num(r["RSSI"]) for r in rows)),
            "Frames Displayed": show_number(counter_increase(r["Frames_Displayed"] for r in counted)),
            "Frames Lost": show_number(counter_increase(r["Frames_Lost"] for r in counted)),
            "Buffers Lost": show_number(counter_increase(r["Buffers_Lost"] for r in counted)),
            "Avg Bitrate (kb/s)": show_number(mean_of(r["Bitrate_kbps"] for r in rows)),
        }

    def add_robo_results(self, report):
        if not self.robo_rows:
            self.robo_title(report, "Robot Results", "No samples were collected.")
            return
        table = []
        if self.continuous:
            self.robo_title(report, "Results per Robot Leg",
                            "One row per device for every leg the robot travelled (including the stop at "
                            "its destination). Frame and buffer counts are the growth during that leg; "
                            "n/a means the device did not report that value.")
            for port in self.robo_client_ids():
                legs = []
                for row in (r for r in self.robo_rows if r["Port"] == port):
                    leg = (row["From_Coord"] or "-", row["To_Coord"] or "-")
                    if not legs or legs[-1][0] != leg:
                        legs.append((leg, []))
                    legs[-1][1].append(row)
                previous = None
                for (from_coord, to_coord), rows in legs:
                    entry = {"Device Name": rows[0]["Device"], "From": from_coord, "To": to_coord,
                             "Started": rows[0]["TimeStamp"]}
                    if self.do_roaming:
                        entry["Node"] = unique_text(r["Node"] for r in rows)
                    entry.update(self.robo_summarise(rows, previous))
                    previous = rows[-1]
                    table.append(entry)
        else:
            self.robo_title(report, "Results per Robot Point",
                            "One row per device for every point (and angle) measured. Frame and buffer "
                            "counts are the growth during that measurement; n/a means the device did not "
                            "report that value.")
            for window in self.robo_windows:
                for port in self.robo_client_ids():
                    rows = [r for r in window["rows"] if r["Port"] == port]
                    if not rows:
                        continue
                    entry = {"Point": window["coordinate"]}
                    if self.rotations:
                        entry["Angle"] = f"{window['angle']:g}"
                    entry["Device Name"] = rows[0]["Device"]
                    entry.update(self.robo_summarise(rows))
                    table.append(entry)
        self.robo_table(report, table)

    @staticmethod
    def robo_bssid_changes(rows):
        """Samples at which the device moved to a different BSSID, with the previous one."""
        changes = []
        previous = None
        for row in rows:
            bssid = row["BSSID"]
            # Disassociated samples are skipped, so a drop and rejoin of one BSSID isn't a change.
            if not is_associated(bssid):
                continue
            if previous and bssid != previous:
                changes.append((previous, row))
            previous = bssid
        return changes

    def robo_roaming_events(self, rows):
        """(previous sample, sample) for each move between two mapped BSSIDs."""
        events = []
        previous = None
        for row in rows:
            if not is_associated(row["BSSID"]):
                continue
            if row["BSSID"] not in self.bssid_to_node:
                # Time spent on an unlisted AP: the next listed one isn't a direct move.
                previous = None
                continue
            if previous and row["BSSID"] != previous["BSSID"]:
                events.append((previous, row))
            previous = row
        return events

    def robo_node_visits(self, rows):
        """Split one device's samples into visits: runs of samples on the same node. A visit is
        (label, samples, the sample before it). Label is the node, "Unlisted AP" for a BSSID
        not given in --bssids, or "Not connected"."""
        visits = []
        previous = None
        for row in rows:
            if not is_associated(row["BSSID"]):
                label = "Not connected"
            else:
                label = self.bssid_to_node.get(row["BSSID"], "Unlisted AP")
            if not visits or visits[-1][0] != label:
                visits.append((label, [], previous))
            visits[-1][1].append(row)
            previous = row
        return visits

    def robo_roaming_overview(self, devices):
        """Summary table (one row per device) and per-node table (one row per device and node)."""
        summary = []
        per_node = []
        for name, rows, events in devices:
            visits = self.robo_node_visits(rows)
            roams = [(a, b) for a, b in events if a["Node"] != b["Node"]]
            steers = [(a, b) for a, b in events if a["Node"] == b["Node"]]
            gaps = [b["Epoch"] - a["Epoch"] for a, b in roams]
            seconds = {}
            for label, visit, _ in visits:
                seconds[label] = seconds.get(label, 0) + visit[-1]["Epoch"] - visit[0]["Epoch"] + SAMPLE_INTERVAL_S
            summary.append({
                "Device Name": name,
                "Roams": len(roams),
                "Band Steers": len(steers),
                "Avg Roam Gap (s)": show_number(round(sum(gaps) / len(gaps), 1)) if gaps else "n/a",
                "Longest Roam Gap (s)": show_number(round(max(gaps), 1)) if gaps else "n/a",
                "Time Not Connected (s)": show_number(round(seconds.get("Not connected", 0))),
                "Time On Unlisted APs (s)": show_number(round(seconds.get("Unlisted AP", 0))),
            })
            for label in list(self.roaming_bssids) + ["Unlisted AP"]:
                node_visits = [(v, before) for lab, v, before in visits if lab == label]
                if not node_visits:
                    continue
                every = [r for v, _ in node_visits for r in v]
                lost = [counter_increase(r["Frames_Lost"] for r in ([before] if before else []) + v)
                        for v, before in node_visits]
                buffers = [counter_increase(r["Buffers_Lost"] for r in ([before] if before else []) + v)
                           for v, before in node_visits]
                per_node.append({
                    "Device Name": name,
                    "Node": label,
                    "Visits": len(node_visits),
                    "Time On Node (s)": show_number(round(seconds.get(label, 0))),
                    "BSSIDs": unique_text(r["BSSID"] for r in every),
                    "Avg RSSI (dBm)": show_number(mean_of(self._to_num(r["RSSI"]) for r in every)),
                    "Avg Bitrate (kb/s)": show_number(mean_of(r["Bitrate_kbps"] for r in every)),
                    "Frames Lost": show_number(sum(x for x in lost if x is not None) if any(x is not None for x in lost) else None),
                    "Buffers Lost": show_number(sum(x for x in buffers if x is not None) if any(x is not None for x in buffers) else None),
                })
        return summary, per_node

    @staticmethod
    def robo_roam_impact(rows, previous, row):
        """Streaming counters between the last sample on the old AP and the first on the new one."""
        window = [r for r in rows if previous["Epoch"] <= r["Epoch"] <= row["Epoch"]]
        return (show_number(counter_increase(r["Frames_Lost"] for r in window)),
                show_number(counter_increase(r["Buffers_Lost"] for r in window)))

    def add_robo_roaming(self, report):
        if not self.do_roaming:
            return
        nodes = list(self.roaming_bssids)
        report.set_table_title("Roaming APs / BSSIDs")
        report.build_table_title()
        self.robo_table(report, [{"AP / Node": node, "Band": band.upper(), "BSSID": bssid}
                                 for node, bands in self.roaming_bssids.items()
                                 for band, bssid in bands.items()])

        devices = []
        for port in self.robo_client_ids():
            rows = [r for r in self.robo_rows if r["Port"] == port]
            if not rows:
                continue
            name = rows[0]["Device"]
            if name in [d[0] for d in devices]:
                name = f"{name} ({port})"
            devices.append((name, rows, self.robo_roaming_events(rows)))
        if not devices:
            self.robo_title(report, "Roaming Results", "No samples were collected.")
            return

        summary, per_node = self.robo_roaming_overview(devices)
        self.robo_title(report, "Roaming Summary",
                        "Per client: roams between nodes, band steers within a node, and the gap between "
                        "the last sample on the old AP and the first on the new one (it includes any time "
                        "the client was not connected). Gaps are accurate to the sampling interval.")
        self.robo_table(report, summary)
        self.robo_title(report, "Streaming Quality per Node",
                        "How the stream did while each client was on each node. Frame and buffer losses "
                        "are the growth of VLC's counters during the visits to the node.")
        self.robo_table(report, per_node)

        self.robo_title(report, "Roaming Events Distribution Across Access Points",
                        "How often each client roamed to each node while the robot moved. A change of "
                        "BSSID within one node is band steering and is not counted here.")
        counts = []
        for _, _, events in devices:
            arrivals = Counter(row["Node"] for previous, row in events if row["Node"] != previous["Node"])
            counts.append([float(arrivals.get(node, 0)) for node in nodes])
        graph = lf_bar_graph(
            _data_set=counts,
            _xaxis_name="Node",
            _yaxis_name="Number of Roams",
            _xaxis_categories=nodes,
            _label=[name for name, _, _ in devices],
            _graph_image_name="vlc_roam_count",
            _graph_title="Roam count - All Devices",
            _force_series_colors=True)
        report.set_graph_image(graph.build_bar_graph())
        report.move_graph_image()
        report.build_graph()

        for name, rows, events in devices:
            if not events:
                seen = unique_text(r["BSSID"] for r in rows if is_associated(r["BSSID"]))
                self.robo_title(report, f"Roaming Results for {name}",
                                "No roaming events observed. BSSIDs this client was connected to: "
                                f"{seen}. Roams are counted only between the BSSIDs given in --bssids.")
                continue
            self.robo_title(report, f"Roaming Results for {name}")
            table = []
            for previous, row in events:
                frames_lost, buffers_lost = self.robo_roam_impact(rows, previous, row)
                table.append({
                    "Timestamp": row["TimeStamp"],
                    "Event Type": "Roaming" if row["Node"] != previous["Node"] else "Band Steering",
                    "From Node": previous["Node"],
                    "From BSSID": previous["BSSID"],
                    "To Node": row["Node"],
                    "To BSSID": row["BSSID"],
                    "From Channel": previous["Channel"],
                    "To Channel": row["Channel"],
                    "Gap (s)": show_number(round(row["Epoch"] - previous["Epoch"], 1)),
                    "RSSI Before (dBm)": previous["RSSI"],
                    "RSSI After (dBm)": row["RSSI"],
                    "Bitrate Before (kb/s)": show_number(previous["Bitrate_kbps"]),
                    "Bitrate After (kb/s)": show_number(row["Bitrate_kbps"]),
                    "Frames Lost During Roam": frames_lost,
                    "Buffers Lost During Roam": buffers_lost,
                    "From Coordinate": row["From_Coord"] or "-",
                    "To Coordinate": row["To_Coord"] or "-",
                })
            self.robo_table(report, table)

        unlisted = unique_text(r["BSSID"] for r in self.robo_rows
                               if is_associated(r["BSSID"]) and r["BSSID"] not in self.bssid_to_node)
        if unlisted != "NA":
            self.robo_title(report, "BSSIDs Not Listed in --bssids",
                            f"Clients also connected to: {unlisted}. Moves to or from these are not counted.")

    def add_robo_cycles(self, report):
        if not ((self.do_roaming or self.do_bandsteering) and self.cycle_log):
            return
        self.robo_title(report, "Cycle Summary",
                        f"Total cycles completed: {len(self.cycle_log)} of {self.cycles}.")
        table = []
        for number, start, end in self.cycle_log:
            minutes, seconds = divmod(int((end - start).total_seconds()), 60)
            table.append({"Cycle": number,
                          "Start Time": start.strftime("%Y-%m-%d %H:%M:%S"),
                          "End Time": end.strftime("%Y-%m-%d %H:%M:%S"),
                          "Time Taken": f"{minutes} min {seconds:02d} sec"})
        self.robo_table(report, table)

    def add_robo_bandsteering(self, report):
        if not self.do_bandsteering:
            return
        self.robo_title(report, "Band Steering Statistics",
                        "BSSID changes observed for each client while the robot moved between points.")
        for port in self.robo_client_ids():
            rows = [r for r in self.robo_rows if r["Port"] == port]
            if not rows:
                continue
            device = rows[0]["Device"]
            changes = self.robo_bssid_changes(rows)
            if self.bssids:
                changes = [(prev, row) for prev, row in changes if row["BSSID"] in self.bssids]
            counts = Counter(row["BSSID"] for _, row in changes)
            names = self.bssids or sorted(counts)

            if names:
                self.robo_title(report, f"BSSID Change Count of Client {device}")
                graph = lf_bar_graph(
                    _data_set=[[float(counts.get(name, 0)) for name in names]],
                    _xaxis_name="BSSID",
                    _yaxis_name="Number of Changes",
                    _xaxis_categories=names,
                    _label=["BSSID changes"],
                    _graph_image_name=f"vlc_bssid_change_count_{port.replace('.', '_')}",
                    _graph_title=f"BSSID change count for device: {device}")
                report.set_graph_image(graph.build_bar_graph())
                report.move_graph_image()
                report.build_graph()

            # With no change the count chart is all zeros, so also show where the client spent its time
            time_on = {}
            for row, following in zip(rows, rows[1:] + [None]):
                if is_associated(row["BSSID"]):
                    step = min(following["Epoch"] - row["Epoch"], 2 * SAMPLE_INTERVAL_S) if following else SAMPLE_INTERVAL_S
                    time_on[row["BSSID"]] = time_on.get(row["BSSID"], 0) + step
            time_names = list(self.bssids) + sorted(b for b in time_on if b not in self.bssids)
            if time_names:
                self.robo_title(report, f"Time Connected to Each BSSID for Client {device}",
                                "Seconds the client spent on each BSSID. A BSSID that is not in --bssids is "
                                "shown too, so a client that never reaches the listed ones is still visible.")
                graph = lf_bar_graph(
                    _data_set=[[round(time_on.get(name, 0), 1) for name in time_names]],
                    _xaxis_name="BSSID",
                    _yaxis_name="Time Connected (s)",
                    _xaxis_categories=time_names,
                    _label=["Time connected (s)"],
                    _graph_image_name=f"vlc_bssid_time_{port.replace('.', '_')}",
                    _graph_title=f"Time connected to each BSSID for device: {device}")
                report.set_graph_image(graph.build_bar_graph())
                report.move_graph_image()
                report.build_graph()

            if not changes:
                seen = unique_text(r["BSSID"] for r in rows if is_associated(r["BSSID"]))
                channels = unique_text(r["Channel"] for r in rows)
                rssi = [self._to_num(r["RSSI"]) for r in rows]
                rssi = [v for v in rssi if v is not None]
                never = [b for b in self.bssids if b not in seen.split(", ")]
                text = (f"No band steering events observed. The client stayed on BSSID {seen} "
                        f"(channel {channels}) for the whole run")
                if rssi:
                    text += f", with RSSI between {min(rssi):g} and {max(rssi):g} dBm"
                text += "."
                if never:
                    text += f" It never connected to: {', '.join(never)}."
                self.robo_title(report, f"Band Steering Results for {device}", text)
                continue
            self.robo_title(report, f"Band Steering Results for {device}")
            self.robo_table(report, [{
                "TimeStamp": row["TimeStamp"],
                "From BSSID": previous,
                "To BSSID": row["BSSID"],
                "Channel": row["Channel"],
                "RSSI (dBm)": row["RSSI"],
                "From Coordinate": row["From_Coord"] or "-",
                "To Coordinate": row["To_Coord"] or "-",
                "Robot X": row["X"],
                "Robot Y": row["Y"],
            } for previous, row in changes])

    def add_robo_charging(self, report):
        if not self.robo or not self.robo.charging_timestamps:
            self.robo_title(report, "Charging Timestamps", "Robot did not go to charge during this test.")
            return
        self.robo_title(report, "Charging Timestamps")
        self.robo_table(report, [{"S.No": i, "Charge Dock Arrival": arrival.strftime("%Y-%m-%d %H:%M:%S"),
                                  "Charging Completed": completed.strftime("%Y-%m-%d %H:%M:%S")}
                                 for i, (arrival, completed) in enumerate(self.robo.charging_timestamps, 1)])

    @staticmethod
    def robo_image_html(title, path):
        with open(path, "rb") as fh:
            data = base64.b64encode(fh.read()).decode("ascii")
        return (f'<div style="page-break-before: always;"></div><h3>{title}</h3>'
                f"<div class='chart-card'><img src='data:image/png;base64,{data}' alt='' /></div>")

    def add_robo_floor_plan(self, report):
        if not self.floor_plan.has_valid_coordinates():
            return
        for floor_id, path in self.floor_plan.render_floor_images(os.path.abspath(report.path_date_time)):
            report.html += self.robo_image_html(f"Floor Plan (Floor {floor_id})", path)

    def add_robo_live_view(self, report):
        """Heatmaps produced by the test house web UI, named <test>_<metric>_<floor>.png."""
        if not (self.do_webui and self.get_live_view):
            return
        image_dir = os.path.join(os.path.abspath(self.report_dir), "live_view_images")
        for floor in range(1, self.total_floors + 1):
            pattern = os.path.join(image_dir, f"{glob.escape(self.test_name)}_*_{floor}.png")
            end = time.time() + LIVE_VIEW_TIMEOUT_S
            while not glob.glob(pattern) and time.time() < end:
                time.sleep(1)
            paths = sorted(glob.glob(pattern))
            if not paths:
                logger.warning(f"[ROBOT] No live view images for floor {floor} in {image_dir}")
                continue
            for path in paths:
                metric = os.path.basename(path)[len(self.test_name) + 1:-len(f"_{floor}.png")]
                title = f"Live View - {LIVE_VIEW_TITLES.get(metric, metric.replace('_', ' ').title())} (Floor {floor})"
                report.html += self.robo_image_html(title, path)


SCRIPT_VERSION = "2026-12-03 (robot, roaming and band steering)"


def main():
    print(f"[VERSION] lf_interop_vlc.py {SCRIPT_VERSION}")
    print(f"[VERSION] running from: {os.path.abspath(__file__)}")

    help_summary = '''\
    VLC media streaming interoperability test: streams video from a host device
    to multiple Windows/Linux/macOS/Android clients over Wi-Fi multicast and
    reports per-device playback stats (frames, bitrate, buffering). Supports
    robot, roaming and band-steering runs.
    '''

    parser = argparse.ArgumentParser(
        prog='lf_interop_vlc.py',
        formatter_class=argparse.RawTextHelpFormatter,
        description=r'''
NAME: lf_interop_vlc.py

PURPOSE:
lf_interop_vlc.py sets up a VLC media streaming interoperability test using LANforge.
It streams video -- from a clustered host device, from this LANforge machine itself
(--host_media), or from an external/WAN source (--external_source) -- to multiple
Windows/Linux/macOS/Android client devices over Wi-Fi multicast, and reports per-device
playback stats (frames displayed/lost, bitrate, buffering events).

EXAMPLE-1:
Stream a video from a specific clustered host resource to the selected clients:
python3 lf_interop_vlc.py --video_name 'C:\Users\Administrator\Downloads\sample.mp4' --duration 300 --mcast_port 1234 --mcast_addr 239.255.0.1 --host_res 1.13 --server_ip 192.168.0.57

EXAMPLE-2:
Same, but let the script pick the first non-Android selected device as host:
python3 lf_interop_vlc.py --video_name 'C:\Users\Administrator\Downloads\sample.mp4' --duration 300 --mcast_port 1234 --mcast_addr 239.255.0.1 --server_ip 192.168.0.57

EXAMPLE-3:
Run with every selected device as a client only (no host is started):
python3 lf_interop_vlc.py --duration 300 --mcast_port 1234 --mcast_addr 239.255.0.1 --server_ip 192.168.0.57

EXAMPLE-4:
Nokia/WAN-hosted external multicast source -- guarantees no clustered device is ever
picked as host, even if --host_res/--video_name are also passed:
python3 lf_interop_vlc.py --duration 300 --mcast_addr 239.255.0.1 --mcast_port 1234 --server_ip 192.168.0.57 --external_source

EXAMPLE-5:
Host two media files locally on this LANforge machine, rotating between them every 60s
(--host_media/--host_iface/--host_rotate), with laptop clients in simple playback mode
(--client_simple) and Android clients in simple/no-UI mode (--android_simple):
python3 lf_interop_vlc.py --mgr 192.168.207.75 --server_ip 192.168.207.75 \
    --mcast_addr 239.255.0.1 --mcast_port 1234 \
    --host_media "/home/lanforge/QA_TEST_VIDEO.mp4,/home/lanforge/testvideo.mp4" \
    --host_iface eth1 --host_rotate --client_script_dir /Users/lanforge --client_simple \
    --switch_mode time --switch_value 60 --external_source --android_simple --duration 120

EXAMPLE-6:
Robot run: measure for 60s at each point (and at each rotation angle, if given):
python3 lf_interop_vlc.py --mgr 192.168.207.75 --server_ip 192.168.207.75 --external_source \
    --device_list 1.13,1.14 --duration 60 --do_robo --robo_ip 192.168.200.101 \
    --coordinates 1,2,3 --rotations 0,90

EXAMPLE-7:
Continuous robot run: keep the video playing while the robot goes through the points twice:
python3 lf_interop_vlc.py --mgr 192.168.207.75 --server_ip 192.168.207.75 --external_source \
    --device_list 1.13,1.14 --do_robo --robo_ip 192.168.200.101 --coordinates 1,2,3 \
    --measurement_mode continuous --cycles 2

EXAMPLE-8:
Band steering: as above, and report each client's BSSID changes:
python3 lf_interop_vlc.py --mgr 192.168.207.75 --server_ip 192.168.207.75 --external_source \
    --device_list 1.13,1.14 --do_robo --robo_ip 192.168.200.101 --coordinates 1,2,3 \
    --do_bandsteering --bssids 94:A6:7E:74:26:22,94:A6:7E:74:26:31 --cycles 2

EXAMPLE-9:
Roaming: report each client's moves between mesh nodes:
python3 lf_interop_vlc.py --mgr 192.168.207.75 --server_ip 192.168.207.75 --external_source \
    --device_list 1.13,1.14 --do_robo --robo_ip 192.168.200.101 --coordinates root,node1,node2 \
    --do_roaming --cycles 2 \
    --bssids '{"root":{"2g":"94:A6:7E:74:26:22","5g":"94:A6:7E:74:26:31"},"node1":{"5g":"94:A6:7E:74:27:31"}}'

SCRIPT_CLASSIFICATION: Test

NOTES:
1. Use './lf_interop_vlc.py --help' to see full command line usage and options.
2. --duration and --switch_value (in "time" switch mode) are both in seconds.
3. If --host_res/--video_name/devices aren't given, the script interactively lists
   available resources and prompts you to select which ones to use.
4. --external_source and --host_media are independent: --external_source only controls
   whether a clustered resource is picked as host; --host_media additionally makes this
   LANforge machine itself serve the stream, so the two are commonly used together.
        ''')
    optional = parser.add_argument_group('Optional arguments')

    optional.add_argument('--mgr',
                          type=str,
                          help='hostname where LANforge GUI is running',
                          default='localhost')
    optional.add_argument('--mcast_addr',
                          type=str,
                          help='IP for streaming video on host',
                          default='239.255.0.1')
    optional.add_argument('--mcast_port',
                          type=str,
                          help='Port for streaming video on host',
                          default='1234')
    optional.add_argument('--host_res',
                          type=str,
                          help='host resource id to broadcast the video the video',
                          default=None)
    optional.add_argument('--video_name',
                          type=str,
                          help='Video file name to strema on host',
                          default=None)
    optional.add_argument('--duration',
                          type=int,
                          help='duration of test',
                          default=60)
    optional.add_argument('--server_ip',
                          type=str,
                          help='server ip on which client will request',
                          default="0.0.0.0")
    optional.add_argument('--server_port',
                          type=int,
                          help='port of flask server',
                          default=5959)
    optional.add_argument('--extra_streams',
                          type=str,
                          help='Comma-separated ip:port pairs for additional streams beyond --mcast_addr/--mcast_port, '
                               'enables multi-stream switching for laptop (Windows/Linux/macOS) clients. '
                               'e.g. "239.255.0.2:1234,239.255.0.3:1234" -- 1 to 4 extra streams (5 total max).',
                          default=None)
    optional.add_argument('--mcast_addr2',
                          type=str,
                          help='[deprecated, still supported] second stream IP -- equivalent to putting it '
                               'first in --extra_streams',
                          default=None)
    optional.add_argument('--mcast_port2',
                          type=str,
                          help='[deprecated, still supported] second stream port',
                          default=None)
    optional.add_argument('--switch_mode',
                          type=str,
                          choices=['time', 'iteration'],
                          help='switch trigger: elapsed seconds ("time") or poll-cycle count ("iteration")',
                          default='time')
    optional.add_argument('--switch_value',
                          type=int,
                          help='seconds between switches (time mode) or poll cycles between switches (iteration mode)',
                          default=30)
    optional.add_argument('--post_switch_delay',
                          type=int,
                          default=POST_SWITCH_DELAY_S,
                          help='Host rotation: seconds after the new stream is confirmed before the post-switch '
                               'stats snapshot is taken (default %(default)s)')
    optional.add_argument('--external_source',
                          action="store_true",
                          help='Multicast source is external (Nokia-provided or WAN/LANforge-hosted) -- '
                               'no device in this run is ever selected as host, regardless of --host_res/--video_name')
    optional.add_argument('--adb_map',
                          type=str,
                          default=None,
                          help='Manual override when automatic ADB resource matching misses a device: '
                               'comma-separated ANDROID_RESOURCE_ID=ADB_ID pairs, e.g. '
                               '"1.11=1.4.HX98210001,1.1=1.4.ZY10020002"')
    optional.add_argument('--android_no_stats',
                          action="store_true",
                          help='Let Android clients play the stream without scraping the VLC Video '
                               'Information panel. The scraping gestures can disturb playback -- use '
                               'this when smooth Android playback matters more than per-device stats.')
    optional.add_argument('--android_simple',
                          action="store_true",
                          help='Android clients use playback-only mode: plain adb, no uiautomator2, '
                               'no UI gestures, no stats. The most reliable way to get the stream '
                               'actually playing on phones.')
    optional.add_argument('--host_media',
                          type=str,
                          default=None,
                          help='Comma-separated media files to host as multicast streams from THIS '
                               'machine, mapped in order onto the configured streams (first file to '
                               '--mcast_addr/--mcast_port, rest to --extra_streams). Starts the VLC '
                               'hosts, verifies traffic, and stops them at the end -- no separate '
                               'host_streams.bash run needed.')
    optional.add_argument('--host_iface',
                          type=str,
                          default=None,
                          help='Interface(s) to send the hosted multicast out of, e.g. eth1, or '
                               '"eth0,eth1" to serve client networks that no single interface '
                               'reaches. Overrides the routing table.')
    optional.add_argument('--host_gui',
                          action="store_true",
                          help='Show a VLC window for each hosted stream (needs a display; uses '
                               'DISPLAY=:1). Default is headless -- multicast output only.')
    optional.add_argument('--host_vb',
                          type=int,
                          default=None,
                          help='Transcode hosted video to this bitrate in kb/s (e.g. 800). Lower '
                               'bitrates survive multicast-over-WiFi far better.')
    optional.add_argument('--host_rotate',
                          action="store_true",
                          help='Host-side switching: play each --host_media file in turn on ONE '
                               'multicast group, stopping each source before starting the next. '
                               'Clients stay on a single URL the whole test, so this works on every '
                               'platform including Android. Interval comes from --switch_value.')
    optional.add_argument('--android_script',
                          type=str,
                          default=None,
                          help='Absolute path to vlc_android.py on the resource machine that has '
                               'the phones attached. Defaults to the copy beside this script. Set '
                               'this if that machine keeps them somewhere else.')
    optional.add_argument('--no_cleanup',
                          action="store_true",
                          help='Skip removing stale generic cross-connects before the run. Only use '
                               'this if something else on the LANforge is relying on existing '
                               'CX_generic-* cross-connects -- otherwise leftovers from earlier runs '
                               'make LANforge reject this run\'s commands.')
    optional.add_argument('--client_script_dir',
                          type=str,
                          default=None,
                          help='Directory containing ctvlc.py/ctvlc.bash ON THE LAPTOP CLIENTS, '
                               'e.g. /Users/lanforge. LANforge runs generic endpoints from its own '
                               'working directory, so without this a bare "bash ctvlc.bash" can '
                               'fail silently and the device reports nothing.')
    optional.add_argument('--client_simple',
                          action="store_true",
                          help='Laptop clients just play the stream -- no RC socket, no stats. '
                               'Equivalent to launching VLC by hand. Use when playback matters '
                               'more than per-device statistics (mirrors --android_simple).')
    optional.add_argument('--device_list',
                          type=str,
                          default=None,
                          help='Comma-separated resource ids to test, e.g. "1.13,1.14". Skips the '
                               'interactive device selection.')
    optional.add_argument('--do_webUI',
                          action="store_true",
                          help='The test is run from the web UI')
    optional.add_argument('--report_dir',
                          type=str,
                          default=None,
                          help='Directory the report is created in when run from the web UI')
    optional.add_argument('--testname',
                          type=str,
                          default=None,
                          help='Test instance name when run from the web UI')
    robo = parser.add_argument_group('Robot arguments')
    robo.add_argument('--do_robo',
                      action="store_true",
                      help='Run the test with the robot')
    robo.add_argument('--robo_ip', type=str, help='IP of the robot')
    robo.add_argument('--coordinates', type=str, help='Comma-separated robot point names')
    robo.add_argument('--rotations',
                      type=str,
                      help='Comma-separated rotation angles in degrees to measure at each point '
                           '(per_point mode only)')
    robo.add_argument('--measurement_mode',
                      choices=['per_point', 'continuous'],
                      default='per_point',
                      help="'per_point' measures for --duration seconds at each point (and angle); "
                           "'continuous' measures while the robot goes through the points --cycles "
                           "times (--duration is not used)")
    robo.add_argument('--cycles',
                      type=int,
                      default=1,
                      help='Times the robot goes through the points in a continuous or band-steering run')
    robo.add_argument('--robot_wait_duration',
                      type=float,
                      default=1,
                      help='Minutes the robot may be stuck before a point is skipped')
    robo.add_argument('--do_roaming',
                      action="store_true",
                      help='Roaming run with the robot (always continuous). --bssids must then map each '
                           'node to its band BSSIDs')
    robo.add_argument('--do_bandsteering',
                      action="store_true",
                      help='Band-steering run with the robot (always continuous)')
    robo.add_argument('--bssids',
                      type=str,
                      help='Comma-separated BSSIDs to report for band steering. With --do_roaming, a JSON '
                           'string of {node: {band: bssid}}, e.g. '
                           '\'{"root":{"2g":"AA:BB:CC:DD:EE:11"},"node1":{"2g":"AA:BB:CC:DD:EE:22"}}\'')
    robo.add_argument('--get_live_view',
                      action="store_true",
                      help='Add the test house web UI heatmaps to the report')
    robo.add_argument('--total_floors', type=int, default=0, help='Number of floors in the test house')
    robo.add_argument('--robo_coordinates_json',
                      type=str,
                      default=None,
                      help='Path to a JSON file (or an inline JSON string) with floor and robot point '
                           'data, used to draw the points on the floor plan in the report')
    extras = parser.add_argument_group('Wi-Fi analysis and background ping')
    extras.add_argument('--wifi_analysis', action='store_true',
                        help='Analyze the Wi-Fi messages of the clients (connects, disconnects, scans, association '
                             'rejections) during the test and add the result to the report')
    extras.add_argument('--enable_bg_ping', action='store_true',
                        help='Ping from the clients in the background while the test runs and add the statistics to the report')
    extras.add_argument('--bg_ping_target', type=str, default=None,
                        help='IP, domain name or LANforge port the background ping targets. Defaults to --server_ip')
    extras.add_argument('--bg_ping_interval', type=float, default=1,
                        help='Seconds between two background pings. Defaults to 1')
    parser.add_argument('--help_summary', default=None, action="store_true", help='Show summary of what this script does')
    parser.add_argument('--lf_logger_config_json', help='--lf_logger_config_json <json file>, json configuration of logger')

    args = parser.parse_args()

    if args.do_webUI and not (args.device_list and args.report_dir and args.testname):
        parser.error("--do_webUI requires --device_list, --report_dir and --testname")

    if args.help_summary:
        logger.info(help_summary)
        sys.exit(0)

    use_robot = args.do_robo or args.do_roaming or args.do_bandsteering
    coordinates = [c.strip() for c in (args.coordinates or "").split(",") if c.strip()]
    try:
        rotations = [float(a) for a in (args.rotations or "").split(",") if a.strip()]
    except ValueError:
        parser.error("--rotations must be comma-separated angles in degrees")
    if use_robot:
        if not (args.robo_ip and coordinates):
            parser.error("--do_robo, --do_roaming and --do_bandsteering require --robo_ip and --coordinates")
        if args.cycles < 1:
            parser.error("--cycles must be at least 1")
        if args.duration <= 0:
            parser.error("--duration must be greater than 0")
    roaming_bssids = {}
    bssids = (args.bssids or "").split(",")
    if args.do_roaming:
        try:
            roaming_bssids = parse_roaming_bssids(args.bssids)
        except ValueError as e:
            parser.error(str(e))
        bssids = []

    logger_config = lf_logger_config.lf_logger_config()
    if args.lf_logger_config_json:
        logger_config.lf_logger_config_json = args.lf_logger_config_json
        logger_config.load_lf_logger_config()
    else:
        use_readable_log_times()

    # After the logger config is loaded, so the run-log handler is not discarded by it.
    setup_run_log()
    logger.info(f"[VERSION] lf_interop_vlc.py {SCRIPT_VERSION}")
    logger.info(f"[RUN] command: {' '.join(sys.argv)}")

    if args.mgr is None:
        fetched_local_ip = socket.gethostbyname(socket.gethostname())
        logger.info(f"No --mgr provided. Using local IP address: {fetched_local_ip}")
        args.mgr = fetched_local_ip

    adb_map = {}
    if args.adb_map:
        for pair in args.adb_map.split(","):
            pair = pair.strip()
            if not pair:
                continue
            if "=" not in pair:
                logger.warning(f"Ignoring malformed --adb_map entry (expected RES_ID=ADB_ID): {pair}")
                continue
            res_id, mapped_adb_id = pair.split("=", 1)
            adb_map[res_id.strip()] = mapped_adb_id.strip()

    extra_streams = []
    if args.mcast_addr2 and args.mcast_port2:
        extra_streams.append((args.mcast_addr2, args.mcast_port2))
    if args.extra_streams:
        for pair in args.extra_streams.split(","):
            pair = pair.strip()
            if not pair:
                continue
            if ":" not in pair:
                logger.error(f"Malformed --extra_streams entry (expected ip:port): {pair}")
                sys.exit(1)
            ip, port = pair.rsplit(":", 1)
            extra_streams.append((ip.strip(), port.strip()))
        if len(extra_streams) > 4:
            logger.error(f"{len(extra_streams)} extra streams given -- 4 extra (5 total) is the max supported.")
            sys.exit(1)

    host_media = []
    if args.host_media:
        host_media = [m.strip() for m in args.host_media.split(",") if m.strip()]

    vlc_stream_obj = VLCStream(
        manager_ip=args.mgr, mcast_addr=args.mcast_addr, mcast_port=args.mcast_port,
        video_name=args.video_name, host_res=args.host_res, duration=args.duration,
        fserver=args.server_ip, fport=args.server_port, extra_streams=extra_streams,
        switch_mode=args.switch_mode, switch_value=args.switch_value, external_source=args.external_source,
        adb_map=adb_map, android_no_stats=args.android_no_stats, android_simple=args.android_simple,
        host_media=host_media, host_iface=args.host_iface, host_gui=args.host_gui, host_vb=args.host_vb,
        host_rotate=args.host_rotate, android_script=args.android_script,
        client_script_dir=args.client_script_dir, client_simple=args.client_simple,
        post_switch_delay=args.post_switch_delay, device_list=args.device_list,
        do_webui=args.do_webUI, report_dir=args.report_dir, test_name=args.testname,
        do_robo=use_robot, robo_ip=args.robo_ip, coordinates=coordinates, rotations=rotations,
        measurement_mode=args.measurement_mode, cycles=args.cycles,
        do_bandsteering=args.do_bandsteering, bssids=bssids,
        do_roaming=args.do_roaming, roaming_bssids=roaming_bssids,
        robot_wait_duration=args.robot_wait_duration, get_live_view=args.get_live_view,
        total_floors=args.total_floors, robo_coordinates_json=args.robo_coordinates_json,
        wifi_analysis=args.wifi_analysis, enable_bg_ping=args.enable_bg_ping,
        bg_ping_target=args.bg_ping_target, bg_ping_interval=args.bg_ping_interval)
    vlc_stream_obj.preflight_checks()
    if use_robot:
        try:
            vlc_stream_obj.robo_connect()
        except Exception as e:
            logger.error(f"[ROBOT] Cannot use the robot at {args.robo_ip}: {e}")
            sys.exit(1)
    vlc_stream_obj.run_flask_server()
    try:
        # Start the local multicast hosts (if --host_media was given) before
        # the clients, so the streams are already live when clients subscribe.
        if args.host_rotate:
            if not host_media:
                logger.error("--host_rotate requires --host_media with at least one file.")
                sys.exit(1)
            if len(host_media) < 2:
                logger.warning("--host_rotate with a single media file: nothing to rotate to.")
            vlc_stream_obj.start_host_rotation()
        else:
            vlc_stream_obj.start_local_hosts()
        vlc_stream_obj.get_resource_data()
        if args.do_webUI:
            vlc_stream_obj.update_webui_devices()
        if not args.no_cleanup:
            vlc_stream_obj.remove_stale_endpoints()
        vlc_stream_obj.create()
        if vlc_stream_obj.do_robo:
            # Starts and stops the clients itself, around the robot's movement.
            vlc_stream_obj.robo_run()
        else:
            vlc_stream_obj.start_analysis()
            vlc_stream_obj.start_generic()
            vlc_stream_obj.begin_rotation_clock()
            logger.info("starting test")
            logger.info(vlc_stream_obj.start_time)
            start = datetime.now()
            end = start + timedelta(seconds=args.duration)
            stopped_early = False
            while datetime.now() < end:
                if vlc_stream_obj.stop_requested():
                    logger.info("Stop requested from the web UI -- ending the test early.")
                    stopped_early = True
                    break
                time.sleep(1)
            if not stopped_early:
                # Grace period for the clients' last samples
                time.sleep(20)

            vlc_stream_obj.stop_generic()
            vlc_stream_obj.stop_analysis()

        vlc_stream_obj.print_run_summary()
        vlc_stream_obj.create_report()
    finally:
        # Always stop the hosts we started, including on Ctrl+C or an error --
        # otherwise stale VLC processes hold the RC ports for the next run.
        vlc_stream_obj.stop_local_hosts()
        vlc_stream_obj.stop_analysis()
        vlc_stream_obj.cleanup_analysis()
        # Last, so the saved log includes the shutdown lines.
        vlc_stream_obj.save_run_artifacts()


if __name__ == "__main__":
    main()
