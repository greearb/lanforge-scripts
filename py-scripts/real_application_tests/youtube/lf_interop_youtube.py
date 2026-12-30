#!/usr/bin/env python3
"""
    NAME: lf_interop_youtube.py

    PURPOSE: lf_interop_youtube.py provides the available devices and allows the user to run YouTube on selected devices by specifying the video URL and duration.

    EXAMPLE-1:
    Command Line Interface to run YouTube with the specified URL and duration:
    python3 lf_interop_youtube.py \
    --mgr 192.168.214.219 \
    --url "https://youtu.be/BHACKCNDMW8?si=psTEUzrc77p38aU1" \
    --duration 1 \
    --res 1080p \
    --upstream_port 1.1.eth1

        CASE-1:
        If the given duration is longer than the actual video duration, the video will loop.

        CASE-2:
        If the given duration is shorter than the actual video duration, the video will stop after the specified duration.

    EXAMPLE-2:
    Command Line Interface to run YouTube on multiple devices:
    python3 lf_interop_youtube.py \
    --mgr 192.168.214.219 \
    --url "https://youtu.be/BHACKCNDMW8?si=psTEUzrc77p38aU1" \
    --duration 2 \
    --res 1080p \
    --upstream_port 1.1.eth1 \
    --resources 1.13,1.14


    EXAMPLE-3:
    Command Line Interface to run YouTube without post-cleanup of cross-connections:
    python3 lf_interop_youtube.py \
    --mgr 192.168.214.219 \
    --url "https://youtu.be/BHACKCNDMW8?si=psTEUzrc77p38aU1" \
    --duration 2 \
    --res 1080p \
    --upstream_port 1.1.eth1 \
    --resources 1.13,1.14 \
    --no_post_cleanup

    EXAMPLE-4:
    Command Line Interface to run YouTube with multiple groups and profiles:
    python3 lf_interop_youtube.py --mgr 192.168.204.74 --url "https://youtu.be/BHACKCNDMW8?si=psTEUzrc77p38aU1" --duration 1
    --group_name group1,group2 --profile_name netgear5g,netgear2g --file_name grplaptops.csv --upstream_port 1.1.eth1

    EXAMPLE-5:
    Command Line Interface to run YouTube with Device Configuration:
    python3 lf_interop_youtube.py --mgr 192.168.204.74 --url "https://youtu.be/BHACKCNDMW8?si=psTEUzrc77p38aU1" --duration 1
    --ssid NETGEAR_2g_wpa2 --passwd Password@123 --encryp wpa2 --upstream_port 1.1.eth1 --config

    EXAMPLE-6:
    Command Line Interface to run the Test along with IOT without device list
    python3 lf_interop_youtube.py --mgr 192.168.207.78 --url https://youtu.be/BHACKCNDMW8?si=psTEUzrc77p38aU1 --duration 1
    --test_name Youtube --res 144p --upstream_port 192.168.200.191 --iot_test --iot_testname "youtubeIot"

    EXAMPLE-7:
    Command Line Interface to run the Test along with IOT with device list
    python3 lf_interop_youtube.py --mgr 192.168.207.78 --url https://youtu.be/BHACKCNDMW8?si=psTEUzrc77p38aU1 --duration 1
    --test_name Youtube --res 144p --upstream_port 192.168.200.191 --iot_test --iot_testname "youtubeIot" --iot_device_list "switch.smart_plug_1_socket_1"

    Example-8:
    Command Line Interface to run the new Test at each coordinate with Robo

    python3 lf_interop_youtube.py \
    --mgr 192.168.214.219 \
    --upstream_port 1.1.eth1 \
    --url "https://youtu.be/BHACKCNDMW8?si=psTEUzrc77p38aU1" \
    --duration 1 \
    --res 1080p \
    --resources 1.13,1.14 \
    --do_robo \
    --robo_ip 192.168.50.10 \
    --coordinates c1,c2,c3


    Example-9:
    Command Line Interface to run the new Test with Robo and rotating to user specified angles at each coordinate

    python3 py-scripts/real_application_tests/youtube/lf_interop_youtube.py \
    --mgr 192.168.214.219 \
    --upstream_port 1.1.eth1 \
    --url "https://youtu.be/BHACKCNDMW8?si=psTEUzrc77p38aU1" \
    --duration 1 \
    --res 1080p \
    --resources 1.13,1.14 \
    --do_robo \
    --robo_ip 192.168.50.10 \
    --coordinates c1,c2,c3 \
    --rotations 0,90,180,270

    Example-9:
    Command Line Interface to run the Test with Robo bandsteering
    python3 lf_interop_youtube.py --mgr 192.168.207.78 --url "https://youtu.be/BHACKCNDMW8?si=mjPduPJ5a7KmCUAS" --duration 1  --upstream_port 192.168.204.90 --res 144p
    --do_robo --robo_ip 192.168.200.101 --coordinates 3,2,1 --rotations "" --robot_wait_duration 1 --do_bandsteering --cycles 2
    --bssids 94:A6:7E:74:26:22,94:A6:7E:74:26:31

    Example-10:
    Command Line Interface to run the Test while the robot moves through the points (continuous robot run, no band steering)
    python3 lf_interop_youtube.py --mgr 192.168.207.78 --url "https://youtu.be/BHACKCNDMW8?si=mjPduPJ5a7KmCUAS" --upstream_port 192.168.204.90 --res 144p
    --do_robo --robo_ip 192.168.200.101 --coordinates 3,2,1 --robot_wait_duration 1 --measurement_mode continuous --cycles 2

    Example-11:
    Command Line Interface to run the Test with Robo roaming between nodes
    python3 lf_interop_youtube.py --mgr 192.168.207.78 --url "https://youtu.be/BHACKCNDMW8?si=mjPduPJ5a7KmCUAS" --upstream_port 192.168.204.90 --res 144p
    --do_robo --robo_ip 192.168.200.101 --coordinates root,node1,node2 --robot_wait_duration 1 --do_roaming --cycles 2
    --bssids '{"root":{"2g":"94:A6:7E:74:26:11","5g":"94:A6:7E:74:26:12"},"node1":{"2g":"94:A6:7E:74:26:21","5g":"94:A6:7E:74:26:22"}}'

    Example-12:
    Command Line Interface to run the Test with Robo roaming between nodes and per-client graphs
    python3 lf_interop_youtube.py --mgr 192.168.207.78 --url "https://youtu.be/BHACKCNDMW8?si=mjPduPJ5a7KmCUAS" --upstream_port 192.168.204.90 --res 144p
    --do_robo --robo_ip 192.168.200.101 --coordinates root,node1,node2 --robot_wait_duration 1 --do_roaming --cycles 2 --per_client_graphs
    --bssids '{"root":{"2g":"94:A6:7E:74:26:11","5g":"94:A6:7E:74:26:12"},"node1":{"2g":"94:A6:7E:74:26:21","5g":"94:A6:7E:74:26:22"}}'

    Example-13:
    Command Line Interface to run the Test with Robo roaming, embedding robot markers on a floor-plan image via --robo_coordinates_json from webui
    python3 lf_interop_youtube.py --mgr 192.168.207.75 --url "https://youtu.be/QhmPJ70ojOk?si=C5aiUZUi8OcQ3F9L" --duration 1 --resources 1.59.wlan0,1.65.wlan0,1.30.wlan0
    --do_webUI --ui_report_dir /home/litin/Document/local/interop-webGUI/results/y767483 --test_name y767483 --upstream_port 192.168.50.178 --res 144p
    --do_robo --robo_ip 127.0.0.1:5000 --coordinates 23,15 --rotations "" --robot_wait_duration 1 --do_roaming --cycles 1
    --bssids '{"root":{"2g":"8C:90:2D:26:15:66","5g":"8C:90:2D:26:15:67"},"node1":{"2g":"8C:90:2D:26:16:26","5g":"8C:90:2D:26:16:27"}}'
    --robo_coordinates_json /home/litin/Document/local/interop-webGUI/results/y767483/robo_coordinates.json --per_client_graphs



    SCRIPT CLASSIFICATION: Test

    NOTES:
    1. Use './lf_interop_youtube.py --help' to see command line usage and options.
    2. Always specify the duration in minutes (for example: --duration 3 indicates a duration of 3 minutes).
    3. If --resources are not given after passing the CLI, a list of available devices (laptops) will be displayed on the terminal.
    4. Enter the resource numbers separated by commas (,) in the resource argument.
    5. For --url, you can specify the YouTube URL (e.g., https://youtu.be/BHACKCNDMW8?si=psTEUzrc77p38aU1).
    6. iOS devices are tested using Cesium. Run this script on the LANforge the iOS devices are plugged into.
       Keep the iOS devices unlocked (set Auto-Lock to Never). The LANforge app is configured with the upstream IP
       and started before the test if it is not connected, and after every test.
       iOS devices are skipped in robot runs. --res is set on iPhones, but not on iPads.

"""
import argparse
import time
import sys
import os
import pandas as pd
import importlib
import logging
import csv
import asyncio
import json
import shutil
import glob
import base64
from datetime import datetime, timedelta
from flask import Flask, request, jsonify
import pickle
from threading import Event, Lock, Thread
import traceback
import platform
import signal
import shlex
import subprocess
from uuid import uuid4
from collections import Counter
from html import escape
import re
from urllib import error as urllib_error
from urllib import request as urllib_request
logger = logging.getLogger(__name__)
log = logging.getLogger('werkzeug')
log.setLevel(logging.ERROR)
YOUTUBE_STATS_URL = "http://127.0.0.1:5002/youtube_stats"

sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../..'))
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../../..")))
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../py-json")))


# Import LANforge-related modules

# Import LF logger configuration module
lf_logger_config = importlib.import_module("py-scripts.lf_logger_config")

# Import realm module
realm = importlib.import_module("py-json.realm")
Realm = realm.Realm
LFUtils = importlib.import_module("py-json.LANforge.LFUtils")

# Import base interop profile module
base = importlib.import_module('py-scripts.lf_base_interop_profile')
base_RealDevice = base.RealDevice

DeviceConfig = importlib.import_module("py-scripts.DeviceConfig")

# Importing report and LANforge modules
from report_v2.lf_report_v2 import lf_report  # noqa: E402
from report_v2.lf_graph_v2 import lf_bar_graph, lf_bar_graph_horizontal, lf_line_graph, lf_pie_graph  # noqa: E402
lf_base_interop_profile = importlib.import_module("py-scripts.lf_base_interop_profile")
robo_base_class = importlib.import_module("py-scripts.lf_base_robo")
FloorPlanMarkers = importlib.import_module("py-scripts.lf_floor_plan_markers").FloorPlanMarkers
lf_interop_ping = importlib.import_module("py-scripts.lf_interop_ping")
ClientAnalysis = importlib.import_module("py-scripts.lf_wifi_msgs").ClientAnalysis

# Accessing specific classes
RealDevice = lf_base_interop_profile.RealDevice

from IOT.iot_helper import start_iot_thread, with_iot_params_in_table, add_iot_report_section  # noqa: E402

WINDOWS_REAL_APP_DIR = r".\local\real_application_test\youtube"
LINUX_REAL_APP_DIR = "./local/real_application_test/youtube"
MACOS_REAL_APP_DIR = "./local/real_application_test/youtube"
YOUTUBE_SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
ANDROID_TEST_SCRIPT = os.path.join(
    YOUTUBE_SCRIPT_DIR,
    "youtube_android_test.py",
)
IOS_TEST_SCRIPT = os.path.join(
    YOUTUBE_SCRIPT_DIR,
    "youtube_ios_cesium_test.py",
)


class WebUIStopRequested(Exception):
    """Unwind the active test loop and continue through final reporting."""


class AllEndpointsUnreachable(Exception):
    """Unwind after every monitored endpoint is absent for 40 seconds."""


class Youtube(Realm):
    """
    Class for automating YouTube streaming tests using LANforge.
    """

    def __init__(self,
                 host=None,
                 port=None,
                 url=None,
                 duration=0,
                 lanforge_password='lanforge',
                 sta_list=None,
                 do_webUI=False,
                 ui_report_dir=None,
                 debug=False,
                 stats_api_response=None,
                 resolution=None,
                 ap_name=None,
                 ssid=None,
                 security=None,
                 band=None,
                 base_dir=None,
                 test_name=None,
                 upstream_port=None,
                 config=None,
                 selected_groups=None,
                 selected_profiles=None,
                 config_obj=None,
                 robo_ip="127.0.0.1",
                 coordinates_list=None,
                 angles_list=None,
                 do_robo=False,
                 cycles=None,
                 bssids=None,
                 do_bandsteering=False,
                 do_roaming=False,
                 roaming_bssids=None,
                 robo_coordinates_json=None,
                 per_client_graphs=False,
                 measurement_mode="per_point",
                 current_cord="",
                 current_angle="NA",
                 rotations_enabled=False,
                 scoring=False,
                 windows_dir=WINDOWS_REAL_APP_DIR,
                 linux_dir=LINUX_REAL_APP_DIR,
                 mac_dir=MACOS_REAL_APP_DIR,
                 clients_type="real",
                 num_sta=0,
                 radio="wiphy0",
                 existing_sta_list="",
                 use_existing_sta_list=False,
                 passwd=None,
                 virtual_network=None,
                 enable_ios=False,
                 ios_python=None,
                 ):
        """
        Initialize the YouTube streaming test parameters.
        Args:
            host (str): Hostname or IP address of the LANforge GUI.
            port (int): Port number for LANforge HTTP service.
            url (str): YouTube URL for streaming.
            duration (int): Duration of the test in seconds.
            lanforge_password (str): LANforge password for authentication.
            sta_list (list): List of station names or identifiers.
            do_webUI (bool): Flag indicating if triggered from LANforge webUI.
            ui_report_dir (str): Directory path to store webUI reports.
            debug (bool): Enable debugging output if True.
            stats_api_response (dict): Placeholder for API response statistics.
            windows_dir (str): YouTube application directory on Windows clients.
            linux_dir (str): YouTube application directory on Linux clients.
            mac_dir (str): YouTube application directory on macOS clients.
            enable_ios (bool): Include iOS devices. The caller must also call start_ios_automations(),
                wait for ios_automations_running() and call stop_ios_automations().
            ios_python (str): Python with pymobiledevice3 and the Cesium SDK (cesium_ios), used to run
                youtube_ios_cesium_test.py. Default: the Python running this script. On LANforge, Cesium's
                "setup.sh --lanforge" installs the SDK into LANforge's Python.
        """
        super().__init__(lfclient_host=host,
                         lfclient_port=port)
        self.host = host
        self.lanforge_password = lanforge_password
        self.port = port
        self.url = url
        self.duration = duration
        self.lfclient_host = host
        self.lfclient_port = port
        self.debug = debug
        self.scoring = scoring
        self.windows_dir = windows_dir
        self.linux_dir = linux_dir
        self.mac_dir = mac_dir
        self.virtual = clients_type == "virtual"
        self.mixed = clients_type == "both"
        self.has_virtual_clients = self.virtual or self.mixed
        self.sta_list = (sta_list or []) if self.has_virtual_clients else sta_list
        self.num_sta = num_sta
        self.radio = radio
        self.existing_sta_list = existing_sta_list
        self.use_existing_sta_list = use_existing_sta_list
        self.virtual_network = virtual_network or (ssid, security, passwd)
        self.virtual_ip_map = {}
        self.virtual_stations_by_name = {}
        self.virtual_run_id = uuid4().hex[:10] if self.has_virtual_clients else None
        self.virtual_cxs_running = False
        self.http_profile = self.new_http_profile() if self.has_virtual_clients else None
        self.station_profile = self.new_station_profile() if self.has_virtual_clients else None
        self.real_sta_list = []
        self.real_sta_data_dict = {}
        self.linux = 0
        self.windows = 0
        self.mac = 0
        self.to_coordinate = ""
        self.from_coordinate = ""
        self.result_json = {}
        self.generic_endps_profile = self.new_generic_endp_profile()
        self.generic_endps_profile.type = 'youtube'
        self.generic_endps_profile.name_prefix = "yt"
        self.endpoint_last_status = {}
        self.Devices = None
        self.start_time = None
        self.stop_time = None
        self.do_webUI = do_webUI
        self.ui_report_dir = ui_report_dir
        self.devices = None if self.virtual else base_RealDevice(manager_ip=self.host, selected_bands=[])
        self.device_names = []
        self.resolution = resolution or "Auto"
        self.do_bandsteering = do_bandsteering
        self.do_roaming = do_roaming
        self.per_client_graphs = per_client_graphs
        # measurement mode: 'per_point' plays at each point, 'continuous' keeps the video playing while the robot moves.
        # Band steering and roaming always move continuously; do_bandsteering/do_roaming only add their own tracking report.
        self.is_continuous_run = do_bandsteering or do_roaming or (do_robo and measurement_mode == "continuous")
        self.cycle_log = []
        self.bssids = bssids or []
        # {node: {band: bssid}}, e.g. {"root": {"2g": "AA:..", "5g": "BB:.."}, "node1": {"2g": "CC:.."}}
        self.roaming_bssids = roaming_bssids if roaming_bssids else {}
        # bssid -> node, used to tell which AP/node a client is currently on
        self.bssid_to_node = {
            bssid.strip().lower(): node
            for node, bands_map in self.roaming_bssids.items()
            for bssid in bands_map.values()
        }
        # bssid -> band (e.g. "2g", "5g", "6g"), from the same --bssids mapping
        self.bssid_to_band = {
            bssid.strip().lower(): band
            for bands_map in self.roaming_bssids.values()
            for band, bssid in bands_map.items()
        }
        self.ap_name = ap_name
        self.ssid = ssid
        self.security = security
        self.band = band
        self.est_end_time = None
        self.all_stop = False
        self.keys = []
        self.hostname_os_combination = None
        self.test_name = test_name
        if self.do_webUI:
            self.base_dir = os.path.abspath(os.path.join(ui_report_dir, "../../"))
            self.test_name = test_name

        self.final_data = None
        self.stats_api_response = {}
        self.upstream_port = upstream_port
        self.stop_signal = False
        self.config = config
        self.selected_groups = selected_groups
        self.selected_profiles = selected_profiles
        self.config_obj = config_obj
        self.serial_list = []
        self.android_serial_by_resource = {}
        self.user_list = []
        self.lanforge_port_list = set()
        self.lanforge_os_type = list()
        self.android = 0
        self.ios = 0
        self.enable_ios = enable_ios
        self.ios_python = ios_python or sys.executable
        self.ios_udid_map = {}  # app resource (1.46) -> UDID
        self.ios_adb_map = {}  # UDID -> (shelf, resource) the device is plugged into
        self.ios_user_names = {}  # UDID -> user name, only used to show the device in the report
        self.ios_processes = {}  # UDID -> subprocess
        self.ios_deadline = None
        self.android_log_received = Event()
        self.playback_stats_lock = Lock()
        self.playback_stats_start_time = None
        self.playback_stats_end_time = None
        self.connectivity_started = False
        self.connectivity_end_time = None
        self.background_ping = None
        self.wifi_interface_list = []
        self.devices_list = []
        self.hostname_to_station_map = {}
        self.csv_headers = [
            "Instance Name", "TimeStamp", "Viewport", "DroppedFrames",
            "TotalFrames", "CurrentRes", "OptimalRes", "BufferHealth",
            "VideoCodec", "AudioCodec", "ConnectionSpeedKbps",
            "NetworkActivityKB", "LiveLatency(sec)", "Bandwidth (Mbps)"
        ]
        if do_robo and not self.is_continuous_run:
            self.csv_headers.append("Angle")
        if self.is_continuous_run:
            self.csv_headers.extend([
                "BSSID", "Channel", "RSSI", "X", "Y", "From_Coord", "To_Coord"
            ])

        if self.has_virtual_clients:
            self.csv_headers.extend(["MAC", "BSSID", "RSSI", "Channel", "Mode", "SSID", "Link Rate"])

        self.do_robo = do_robo
        self.robo_ip = robo_ip
        self.coordinates_list = coordinates_list or []
        self.robo_coordinates = FloorPlanMarkers(robo_coordinates_json, selected_coordinates=self.coordinates_list if do_robo else None)
        self.angles_list = angles_list or []
        self.current_cord = current_cord
        self.current_angle = current_angle
        self.rotations_enabled = rotations_enabled
        self.pause = False
        self.cycles = cycles
        if self.do_robo:
            self.robo_obj = robo_base_class.RobotClass(
                robo_ip=self.robo_ip,
                angle_list=angles_list
            )

    def stop(self):
        self.stop_signal = True

    def configure_virtual_stations(self):
        """Create or validate stations for a standalone virtual-client test."""
        if self.use_existing_sta_list:
            requested = [
                station.strip() for station in self.existing_sta_list.split(',')
                if station.strip()
            ]
            valid_stations = []
            for station in requested:
                try:
                    shelf, resource, port = self.name_to_eid(station)[:3]
                    eid = f"{shelf}.{resource}.{port}"
                    response = self.json_get(
                        f"/port/{shelf}/{resource}/{port}?fields=ip,down,phantom,parent+dev,port+type"
                    )
                    interface = (response or {}).get("interface") or {}
                    is_down = str(interface.get("down", True)).lower() == "true"
                    is_phantom = str(interface.get("phantom", True)).lower() == "true"
                    port_type = str(interface.get("port type", interface.get("type", "")))
                    port_type = port_type.strip().upper().replace("_", "-").replace(" ", "-")
                    if (eid not in self.real_sta_list
                            and port_type in {"STA", "WIFI-STA", "WIFI-STATION"}
                            and interface.get("ip") not in (None, "", "0.0.0.0")
                            and not is_down
                            and not is_phantom
                            and interface.get("parent dev")):
                        valid_stations.append(eid)
                    else:
                        logger.warning("Ignoring unavailable virtual station %s", station)
                except (IndexError, TypeError, ValueError, KeyError):
                    logger.warning("Ignoring invalid virtual station %s", station)
            if not valid_stations:
                raise RuntimeError("No usable stations were found in --existing_sta_list")
            self.sta_list = list(dict.fromkeys(valid_stations))
            logger.info("Using %d existing virtual station(s)", len(self.sta_list))
            return

        self.sta_list = LFUtils.port_name_series(
            prefix=f"yt{self.virtual_run_id[:7]}-",
            start_id=0,
            end_id=self.num_sta - 1,
            padding_number=100000,
            radio=self.radio,
        )
        logger.info("Creating %d virtual station(s) on %s", len(self.sta_list), self.radio)
        security_aliases = {
            "psk": "wpa",
            "psk2": "wpa2",
            "sae": "wpa3",
            "psk2jsae": "wpa2,wpa3",
        }
        station_ssid, security, station_password = self.virtual_network
        station_security = security_aliases.get(security.lower(), security.lower())
        supported_security = {
            "open", "owe", "wep", "wpa", "wpa2", "wpa3", "wpa2,wpa3"
        }
        if station_security not in supported_security:
            raise ValueError(
                f"Unsupported virtual-station security type: {security}"
            )
        if station_security in {"open", "owe"} and not station_password:
            station_password = "[BLANK]"
        self.station_profile.use_security(
            security_type=station_security,
            ssid=station_ssid,
            passwd=station_password,
        )
        self.station_profile.set_number_template("00000")
        self.station_profile.set_command_flag("add_sta", "create_admin_down", 1)
        self.station_profile.set_command_param("set_port", "report_timer", 1500)
        self.station_profile.set_command_flag("set_port", "rpt_timer", 1)
        occupied = [station for station in self.sta_list if self.port_exists(station)]
        if occupied:
            raise RuntimeError(f"Station names already in use: {', '.join(occupied)}")
        self.station_profile.create(
            radio=self.radio,
            sta_names_=self.sta_list,
            debug=self.debug,
        )
        self.station_profile.admin_up()
        if not self.wait_for_ip(self.sta_list):
            raise RuntimeError("One or more virtual stations failed to obtain an IP address")

    def build_virtual_l4(self):
        """Create the YouTube L4 endpoints used by virtual stations."""
        url = self.url.strip()
        if url.startswith("https://"):
            endpoint_url = f"dl https://{url[len('https://'):]} /dev/null"
        else:
            endpoint_url = f"dl http://{url.removeprefix('http://')} /dev/null"

        logger.info("Creating YouTube L4 endpoints for %d virtual station(s)", len(self.sta_list))
        cx_requests = []
        for station in self.sta_list:
            shelf, resource, port = self.name_to_eid(station)[:3]
            if str(shelf) == "1":
                self.http_profile.port_util.set_http(port_name=port, resource=resource, on=True)
            else:
                self.json_post("cli-json/set_port", {
                    "shelf": shelf,
                    "resource": resource,
                    "port": port,
                    "current_flags": 0x200000000000,
                    "interest": 0x8000000,
                }, debug_=self.debug)
            resource_name = str(resource) if str(shelf) == "1" else f"{shelf}_{resource}"
            endpoint_name = f"yt_{port}_http{resource_name}_{self.virtual_run_id}_l4"
            cx_name = f"CX_{endpoint_name}"
            response = self.json_post(
                "cli-json/add_l4_endp",
                {
                    "alias": endpoint_name,
                    "shelf": shelf,
                    "resource": resource,
                    "port": port,
                    "type": "l4_generic",
                    "timeout": 1000,
                    "url_rate": 100,
                    "url": endpoint_url,
                    "proxy_auth_type": 0x12200,
                    "quiesce_after": 0,
                    "max_speed": 0,
                },
                debug_=self.debug,
            )
            if response is None:
                raise RuntimeError(f"Unable to create virtual endpoint {endpoint_name} on {station}")
            self.http_profile.created_endp.append(endpoint_name)
            time.sleep(.5)
            if self.mixed:
                endpoint = self.json_get(f"/layer4/{endpoint_name}")
                if not endpoint or "empty" in endpoint:
                    raise RuntimeError(f"LANforge did not create virtual endpoint {endpoint_name}")
            response = self.json_post(
                "cli-json/set_l4_endp",
                {
                    "alias": endpoint_name,
                    "media_source": "1",
                    "media_quality": "0",
                },
                debug_=self.debug,
            )
            if response is None:
                raise RuntimeError(f"Unable to configure YouTube media on {endpoint_name}")
            cx_requests.append({
                "alias": cx_name,
                "test_mgr": "default_tm",
                "tx_endp": endpoint_name,
                "rx_endp": "NA",
            })

        for cx_request in cx_requests:
            response = self.json_post("/cli-json/add_cx", cx_request, debug_=self.debug)
            if response is None:
                raise RuntimeError(f"Unable to create virtual CX {cx_request['alias']}")
            self.http_profile.created_cx[cx_request["tx_endp"]] = cx_request["alias"]
            time.sleep(.5)
        logger.info("Created %d virtual YouTube CX(s)", len(self.http_profile.created_cx))

    def start_virtual_cxs(self):
        """Send the L4 playback start command for virtual and mixed runs."""
        if not self.http_profile.created_cx:
            raise RuntimeError("No virtual YouTube CXs were created")
        self.wait_stop_aware(0, "before virtual YouTube CX startup")
        self.virtual_cxs_running = True
        self.http_profile.start_cx()

    def stop_virtual_cxs(self):
        if self.virtual_cxs_running:
            try:
                self.http_profile.stop_cx()
                self.virtual_cxs_running = False
            except Exception:
                logger.exception("Unable to stop virtual YouTube CXs")

    def map_virtual_station_ips(self):
        """Map stats-source IP addresses to stable station aliases."""
        self.virtual_ip_map = {}
        for station in self.sta_list:
            shelf, resource, port = self.name_to_eid(station)[:3]
            response = self.json_get(f"/port/{shelf}/{resource}/{port}?fields=ip")
            interface = (response or {}).get("interface") or {}
            ip_address = interface.get("ip")
            if not ip_address or ip_address == "0.0.0.0":
                raise RuntimeError(f"Virtual station {station} does not have an IP address")
            if ip_address in self.virtual_ip_map:
                raise RuntimeError(f"Duplicate virtual station IP: {ip_address}")
            if ip_address in getattr(self, "real_sta_hostname", []):
                raise RuntimeError(f"Virtual station IP matches a real client name: {ip_address}")
            self.virtual_ip_map[ip_address] = self.virtual_station_names[station]
        logger.info("Mapped statistics for %d virtual station(s)", len(self.virtual_ip_map))

    def register_virtual_clients(self):
        """Assign report names without changing the real-client execution lists."""
        aliases = [station.rsplit('.', 1)[-1] for station in self.sta_list]
        counts = Counter(aliases)
        used_names = set(getattr(self, "real_sta_hostname", []))
        self.virtual_station_names = {}
        for station, alias in zip(self.sta_list, aliases):
            name = alias if counts[alias] == 1 and alias not in used_names else station
            while name in used_names:
                name = f"virtual-{name}"
            used_names.add(name)
            self.virtual_station_names[station] = name
            self.virtual_stations_by_name[name] = station

    def add_virtual_report_clients(self):
        """Merge virtual client metadata into the common report inputs."""
        wifi_stats = self.get_youtube_lf_wifi_stats()
        if self.virtual:
            for field in ("real_sta_hostname", "real_sta_os_types", "hostname_os_combination",
                          "mac_list", "rssi_list", "link_rate_list", "ssid_list"):
                setattr(self, field, [])
        for name, station in self.virtual_stations_by_name.items():
            self.real_sta_hostname.append(name)
            self.real_sta_os_types.append("virtual")
            self.hostname_os_combination.append(f"{name} (virtual)")
            stats = wifi_stats.get(station, {})
            self.mac_list.append(stats.get("MAC", "NA"))
            self.rssi_list.append(stats.get("RSSI", "NA"))
            self.link_rate_list.append(stats.get("RxRate", "NA"))
            self.ssid_list.append(stats.get("SSID", "NA"))

    def prepare_virtual_clients(self):
        """Provision stations, register their report identities and create L4 CXs."""
        self.configure_virtual_stations()
        self.register_virtual_clients()
        self.map_virtual_station_ips()
        self.build_virtual_l4()

    def run_virtual_test(self):
        """Run standalone LANforge L4 YouTube playback."""
        self.handle_flask_server()
        self.prepare_virtual_clients()
        if self.do_webUI:
            self.update_webui()
        self.wait_stop_aware(5, "before virtual YouTube CX startup")
        self.start_virtual_cxs()
        self.start_time = datetime.now()
        self.wait_stop_aware(20, "for virtual YouTube playback initialization")
        logger.info("Running virtual YouTube playback for %d minute(s)", self.duration)
        self.wait_stop_aware(self.duration * 60, "during virtual YouTube playback")

    def cleanup(self):
        """
        Cleans up generic endpoints associated with the YouTube streaming test.

        This method iterates through the list of real stations (STA) and appends
        corresponding endpoint names to the `created_cx` and `created_endp` lists
        of the `generic_endps_profile`. It then performs cleanup operations on
        these endpoints and clears the lists afterwards.

        """
        # Append CX and endpoint names for each real station to be cleaned up
        for station in self.real_sta_list:
            self.generic_endps_profile.created_cx.append(
                'CX_yt-{}'.format(station))
            self.generic_endps_profile.created_endp.append(
                'yt-{}'.format(station))

        # Log cleanup initiation
        # Perform cleanup on generic endpoints
        self.generic_endps_profile.cleanup()
        # Clear the lists of created CX and endpoints after cleanup
        self.generic_endps_profile.created_cx = []
        self.generic_endps_profile.created_endp = []
        # Log cleanup completion

    def check_tab_exists(self):
        """
        Checks if the 'generic' tab exists by making a JSON GET request.
        Returns:
        - True if the 'generic' tab exists (response is not None).
        - False if the 'generic' tab does not exist (response is None).
        """
        # Make a JSON GET request to check the existence of the 'generic' tab
        response = self.json_get("generic")
        # Check if the response is None (indicating the tab does not exist)
        if response is None:
            return False
        else:
            return True

    def generic_endpoint_exists(self, endpoint_name):
        """Return whether LANforge currently has the generic endpoint."""
        response = self.json_get(f"/generic/{endpoint_name}")
        return bool(response and "endpoint" in response)

    def pre_cleanup_stale_youtube_endpoints(self, ports):
        """Remove stale YouTube CX/endpoint pairs before creating them.

        YouTube creates desktop and Android LANforge endpoints through
        GenCXProfile.create() with real-client OS types, so both use names
        based on the complete port EID, for example ``yt-1.40.wlan0`` and
        ``CX_yt-1.40.wlan0``.
        """
        prefix = self.generic_endps_profile.name_prefix
        for port_name in ports:
            endpoint_name = f"{prefix}-{port_name}"
            cx_name = f"CX_{prefix}-{port_name}"

            if not self.generic_endpoint_exists(endpoint_name):
                continue

            logging.info(
                "Removing stale YouTube CX %s before endpoint creation",
                cx_name,
            )
            self.json_post(
                "cli-json/rm_cx",
                {"test_mgr": "default_tm", "cx_name": cx_name},
            )
            logging.info(
                "Removing stale YouTube endpoint %s before endpoint creation",
                endpoint_name,
            )
            self.json_post(
                "cli-json/rm_endp",
                {"endp_name": endpoint_name},
            )

    def create_generic_endp(self):
        """
        Create and configure generic endpoints for real client YouTube tests.

        This method creates generic endpoints for all real client stations defined
        in `self.real_sta_list` using the generic endpoints profile. Once endpoints
        are successfully created, it assigns an OS-specific YouTube streaming
        command to each endpoint based on the client operating system.

        Behavior:
        - Creates generic endpoints with a small delay between creations
        - Applies different execution commands for Windows, Linux, and macOS clients
        - Associates each command with the corresponding created endpoint

        OS-specific command handling:
        - Windows: Executes 'youtube_stream.bat'
        - Linux: Executes 'ctyt.bash' as the 'lanforge' user
        - macOS: Executes 'ctyt.bash' as the 'lanforge' user

        Dependencies:
        - self.real_sta_list: List of real client stations
        - self.real_sta_os_types: Operating system type for each client
        - self.real_sta_hostname: Hostnames for real clients
        - self.generic_endps_profile: Generic endpoint profile object
        - self.wifi_interface_list: Wifi interface names used for Linux clients

        Side Effects:
        - Creates generic endpoints via the profile
        - Sets execution commands for each created endpoint
        - Terminates the process if endpoint creation fails

        Returns:
            None
        """
        self.get_device_data()
        self.get_android_device_data()
        self.process_device_data()

        # iOS devices do not use generic endpoints, start_ios_automations() starts their test
        generic_sta_list = [sta for sta, os_type in zip(self.real_sta_list, self.real_sta_os_types) if os_type != 'ios']
        generic_os_types = [os_type for os_type in self.real_sta_os_types if os_type != 'ios']

        self.pre_cleanup_stale_youtube_endpoints(generic_sta_list)
        if self.generic_endps_profile.create(ports=generic_sta_list, sleep_time=.5, real_client_os_types=generic_os_types,):
            logging.info('Real client generic endpoint creation completed.')
        else:
            logging.error('Real client generic endpoint creation failed.')
            exit(0)

        endp_idx = -1
        for i in range(0, len(self.real_sta_os_types)):
            if self.real_sta_os_types[i] == 'ios':
                continue
            endp_idx += 1
            if self.real_sta_os_types[i] == 'windows':
                cmd = (
                    fr'"{self.windows_dir}\youtube_stream.bat" '
                    '--url "%s" --host "%s" --device_name "%s" --duration %s --res "%s"'
                    % (
                        self.url,
                        self.upstream_port,
                        self.real_sta_hostname[i],
                        self.duration,
                        self.resolution,
                    )
                )
                self.generic_endps_profile.set_cmd(self.generic_endps_profile.created_endp[endp_idx], cmd)
            elif self.real_sta_os_types[i] == 'linux':
                linux_command = " ".join(shlex.quote(str(argument)) for argument in [
                    os.path.join(self.linux_dir, "ctyt.bash"),
                    self.wifi_interface_list[i],
                    self.url,
                    self.upstream_port,
                    self.real_sta_hostname[i],
                    self.duration,
                    self.resolution,
                ])
                cmd = f"su -l lanforge -c {shlex.quote(linux_command)}"
                self.generic_endps_profile.set_cmd(self.generic_endps_profile.created_endp[endp_idx], cmd)

            elif self.real_sta_os_types[i] == 'macos':
                cmd = " ".join(shlex.quote(str(argument)) for argument in [
                    "sudo", "-H", "-u", "lanforge", "bash",
                    os.path.join(self.mac_dir, "ctyt.bash"),
                    "--url",
                    self.url,
                    "--host",
                    self.upstream_port,
                    "--device_name",
                    self.real_sta_hostname[i],
                    "--duration",
                    self.duration,
                    "--res",
                    self.resolution,
                ])
                self.generic_endps_profile.set_cmd(self.generic_endps_profile.created_endp[endp_idx], cmd)

        self.pre_cleanup_stale_youtube_endpoints(self.lanforge_port_list)
        if self.generic_endps_profile.create(ports=self.lanforge_port_list, sleep_time=.5, real_client_os_types=self.lanforge_os_type,):
            logging.info('Real client generic endpoint creation completed.')
        else:
            logging.error('Real client generic endpoint creation failed.')
            exit(0)

        for i in range(0, len(self.lanforge_os_type)):
            cmd = (
                "su - lanforge -c "
                "\"cd '%s' && "
                "python3 '%s' "
                "--url '%s' --duration '%s' --devices '%s' --upstream_port '%s' --resolution '%s'\""
            ) % (
                YOUTUBE_SCRIPT_DIR,
                ANDROID_TEST_SCRIPT,
                self.url,
                self.duration,
                self.serial_list_str,
                self.host,
                self.resolution,
            )
            logging.info(
                "Configured YouTube streaming command for %d Android device(s)",
                len(self.lanforge_os_type),
            )
            logger.debug("Android YouTube command: %s", cmd)
            self.generic_endps_profile.set_cmd(self.generic_endps_profile.created_endp[-(i + 1)], cmd)

    def select_real_devices(self, real_devices, real_sta_list=None, base_interop_obj=None):
        """
        Selects real devices for testing.

        Args:
        - real_devices (RealDevice): Instance of RealDevice containing devices information.
        - real_sta_list (list, optional): List of specific real station names to select for testing.
        - base_interop_obj (object, optional): Base interop object to set for Devices.

        Returns:
        - list: selected non-iOS station names with device metadata, in selection order.
        """
        real_devices.get_devices()
        # Query and retrieve all user-defined real stations if `real_sta_list` is not provided
        if real_sta_list is None:
            self.real_sta_list, _, _ = real_devices.query_user()
        else:
            if self.enable_ios:
                self.connect_ios_apps(real_sta_list)
            interface_data = self.json_get_with_retry("/port/all")
            interfaces = interface_data["interfaces"]
            final_device_list = []  # Initialize the list

            for device in real_sta_list:
                for interface_dict in interfaces:
                    for key, value in interface_dict.items():
                        key_parts = key.split(".")
                        extracted_key = ".".join(key_parts[:2])
                        if extracted_key == device and self._is_usable_port(value):
                            final_device_list.append(key)
                            break

            self.real_sta_list = final_device_list

        if base_interop_obj is not None:
            self.Devices = base_interop_obj

        # Log an error and exit if no real stations are selected for testing
        if len(self.real_sta_list) == 0:
            logger.error('There are no real devices in this testbed. Aborting test')
            exit(0)

        real_devices.get_devices()
        selected_station_data = {}
        for sta_name in self.filter_ios_devices(self.real_sta_list):
            if sta_name not in real_devices.devices_data:
                logger.error(f"Real station '{sta_name}' not in devices data, ignoring it from testing")
                continue

            selected_station_data[sta_name] = real_devices.devices_data[sta_name]

        self.real_sta_data_dict = selected_station_data
        self.real_sta_list = list(selected_station_data)
        if not self.real_sta_list:
            logger.error('No usable real devices are available. Aborting test')
            exit(0)

        return self.real_sta_list

    @staticmethod
    def sum_reset_counter(values):
        """Sum cumulative-counter segment maxima, ignoring unavailable samples."""
        valid_values = []
        for value in values:
            try:
                counter = int(float(value))
            except (TypeError, ValueError, OverflowError):
                continue
            if counter >= 0:
                valid_values.append(counter)

        if not valid_values:
            return 0

        previous = valid_values[0]
        segment_max = previous
        total = 0

        for current in valid_values[1:]:
            if current < previous:
                total += segment_max
                segment_max = current
            else:
                segment_max = max(segment_max, current)
            previous = current

        return int(total + segment_max)

    def calculate_device_score(self, df, os_type="laptop"):
        """
        Calculate device score based on YouTube streaming metrics.

        Metrics:
        - Connection Speed
        - Buffer Health
        - Dropped Frames
        - Resolution Stability
        - Network Activity (Laptop only)
        - Protocol
        - Bandwidth
        """
        is_android = os_type.lower() == "android"

        # 1. CONFIGURABLE SPEED TABLE
        speed_db = {
            "2160p": 20,
            "1440p": 12,
            "1080p": 8,
            "720p": 5,
            "480p": 3,
            "360p": 2,
            "240p": 1,
            "144p": 0.5
        }

        # 2. AVERAGES
        if is_android:
            if "Bandwidth (Mbps)" in df:
                speed_series = pd.to_numeric(
                    df["Bandwidth (Mbps)"],
                    errors="coerce"
                )
                avg_speed = speed_series.mean()
            else:
                avg_speed = 0
        else:
            if "ConnectionSpeedKbps" in df:
                speed_series = pd.to_numeric(
                    df["ConnectionSpeedKbps"],
                    errors="coerce"
                ) / 1000
                avg_speed = speed_series.mean()
            else:
                avg_speed = 0

        if pd.isna(avg_speed):
            avg_speed = 0
        avg_buffer = df["BufferHealth"].mean() if "BufferHealth" in df else 0
        resolution = str(self.resolution).strip().lower()
        auto_resolution = self._auto_resolution_requested()
        android_optimal_height = None
        if is_android and auto_resolution and "OptimalRes" in df:
            optimal_heights = df["OptimalRes"].map(self._resolution_height).dropna()
            if not optimal_heights.empty:
                android_optimal_height = int(optimal_heights.mode().iloc[0])
                resolution = f"{android_optimal_height}p"
        recommended_speed = speed_db.get(resolution, 5)

        # 3. CONNECTION SPEED SCORE
        if avg_speed >= recommended_speed:
            speed_score = 5
        else:
            speed_score = (avg_speed / recommended_speed) * 5

        # 4. BUFFER HEALTH SCORE
        if avg_buffer >= 10:
            buffer_score = 5
        else:
            buffer_score = (avg_buffer / 10) * 5

        # 5. DROPPED FRAME LOGIC (RESET SAFE)
        total_dropped = self.sum_reset_counter(df["DroppedFrames"])
        total_frames = self.sum_reset_counter(df["TotalFrames"])

        drop_percent = (total_dropped / total_frames) * 100 if total_frames > 0 else 0

        if drop_percent >= 10:
            drop_score = 0
        else:
            drop_score = ((10 - drop_percent) / 10) * 5
        # 6. RESOLUTION STABILITY
        if is_android:
            target_height = (android_optimal_height if auto_resolution
                             else self._resolution_height(resolution))
            current_heights = df["CurrentRes"].map(self._resolution_height)
            matches = current_heights.ge(target_height).sum() if target_height is not None else 0

            stability_percent = (matches / len(df)) * 100 if len(df) > 0 else 0

        else:
            if "CurrentRes" in df and "OptimalRes" in df:
                current_heights = df["CurrentRes"].map(self._resolution_height)
                optimal_heights = df["OptimalRes"].map(self._resolution_height)
                matches = current_heights.ge(optimal_heights).sum()
                stability_percent = (matches / len(df)) * 100
            else:
                stability_percent = 0

        resolution_score = (stability_percent / 100) * 5

        # 7. NETWORK ACTIVITY (Laptop Only)
        if not is_android and "NetworkActivityKB" in df:
            net_series = df["NetworkActivityKB"]
            net_series = net_series[net_series > 0]

            if len(net_series) > 0:
                avg_net = net_series.mean()
                deviation = abs(net_series - avg_net)
                avg_dev = deviation.mean()
                fluctuation = (avg_dev / avg_net) * 100
            else:
                fluctuation = 0

            if fluctuation <= 10:
                network_score = 5
            elif fluctuation <= 20:
                network_score = 4
            elif fluctuation <= 30:
                network_score = 3
            elif fluctuation <= 40:
                network_score = 2
            elif fluctuation <= 50:
                network_score = 1
            else:
                network_score = 0
        else:
            network_score = None

        # 8. PROTOCOL
        protocol_score = 5

        # 9. WEIGHT HANDLING
        laptop_weights = {
            "speed": 30,
            "buffer": 20,
            "drop": 20,
            "resolution": 15,
            "network": 10,
            "protocol": 5
        }

        if is_android:
            multiplier = 100 / 90
            weights = {
                "speed": 30 * multiplier,
                "buffer": 20 * multiplier,
                "drop": 20 * multiplier,
                "resolution": 15 * multiplier,
                "protocol": 5 * multiplier
            }
        elif os_type.lower() == "ios":
            # The requested resolution may not be available on iOS, and total frames may not be shown.
            # Leave out what was not measured and share its weight between the other metrics.
            weights = dict(laptop_weights, resolution=0)
            stability_percent = None
            resolution_score = 0
            if total_frames <= 0:
                weights["drop"] = 0
                drop_percent = None
                drop_score = 0
            multiplier = 100 / sum(weights.values())
            weights = {metric: weight * multiplier for metric, weight in weights.items()}
        else:
            weights = laptop_weights

        # 10. FINAL WEIGHTED SCORE
        weighted_total = (
            speed_score * weights["speed"] +
            buffer_score * weights["buffer"] +
            drop_score * weights["drop"] +
            resolution_score * weights["resolution"] +
            protocol_score * weights["protocol"]
        )

        if not is_android:
            weighted_total += network_score * weights["network"]

        overall_score = weighted_total / 5

        return {
            "avg_speed": round(avg_speed, 2),
            "avg_buffer": round(avg_buffer, 2),
            "drop_percent": round(drop_percent, 2) if drop_percent is not None else None,
            "stability_percent": round(stability_percent, 2) if stability_percent is not None else None,
            "fluctuation": round(fluctuation if not is_android else 0, 2),

            "speed_score": round(speed_score, 2),
            "buffer_score": round(buffer_score, 2),
            "drop_score": round(drop_score, 2),
            "resolution_score": round(resolution_score, 2),
            "network_score": network_score,
            "protocol_score": protocol_score,

            "weights": weights,
            "overall_score": round(overall_score, 2)
        }

    def process_device_data(self):
        """
        Populate hostnames, OS types, and per-OS device counts for real stations.

        Android devices use the active serial mapped by LANforge resource ID,
        while other OS types use their reported hostnames. Also builds a combined
        hostname-OS list for display and updates OS counters.

        Returns:
            None
        """

        self.real_sta_os_types = []
        self.real_sta_hostname = []

        for sta_name, sta_info in self.real_sta_data_dict.items():
            os_type = sta_info.get('ostype', '')
            # RealDevice reports iOS devices as macOS
            ios_udid = self.ios_udid_map.get('.'.join(sta_name.split('.')[:2]))
            if ios_udid:
                os_type = 'ios'
            self.real_sta_os_types.append(os_type)

            if os_type.lower() == "android":
                resource_id = '.'.join(sta_name.split('.')[:2])
                self.real_sta_hostname.append(
                    self.android_serial_by_resource.get(
                        resource_id, sta_info.get('hostname', 'NA')))
            elif ios_udid:
                self.real_sta_hostname.append(ios_udid)
            else:
                self.real_sta_hostname.append(sta_info.get('hostname', 'NA'))

        self.hostname_os_combination = [
            f"{hostname} ({os_type})"
            for hostname, os_type in zip(self.real_sta_hostname, self.real_sta_os_types)
        ]
        self.hostname_to_station_map = dict(
            zip(self.real_sta_hostname, self.real_sta_list)
        )

        for i in range(0, len(self.real_sta_os_types)):

            if self.real_sta_os_types[i] == 'windows':
                self.windows = self.windows + 1
            elif self.real_sta_os_types[i] == 'linux':
                self.linux = self.linux + 1
            elif self.real_sta_os_types[i] == 'macos':
                self.mac = self.mac + 1
            elif self.real_sta_os_types[i] == 'android':
                self.android = self.android + 1
            elif self.real_sta_os_types[i] == 'ios':
                self.ios = self.ios + 1

    def update_webui(self):
        """
        Updates the WebUI with the current device configuration information.
        Displays the configured device list and operating system summary.
        """
        virtual_names = list(self.virtual_stations_by_name)
        names = getattr(self, "real_sta_hostname", []) + virtual_names
        if not names:
            logging.error("No device is available to run the test")
            obj = {
                "status": "Stopped",
                "configuration_status": "configured"
            }
            self.updating_webui_runningjson(obj)
            return
        else:
            obj = {
                "configured_devices": names,
                "configuration_status": "configured",
                "no_of_devices": (
                    f"Total({len(names)}) : Real({len(self.real_sta_list)}),"
                    f" Virtual({len(self.sta_list)})" if self.has_virtual_clients else
                    f' Total({len(self.real_sta_os_types)}) : W({self.windows}),L({self.linux}),M({self.mac}),A({self.android}),iOS({self.ios})'
                ),
                "device_list": (self.hostname_os_combination or []) + [f"{name} (virtual)" for name in virtual_names]

            }
            self.updating_webui_runningjson(obj)

    @staticmethod
    def _is_usable_port(port_data):
        return (not port_data["phantom"] and not port_data["down"]
                and port_data["parent dev"] != "" and port_data["ip"] != "0.0.0.0")

    def start_ios_app(self, app_resource, udid):
        """
        Open the LANforge app on an iOS device and apply its configuration, which also connects it.

        Args:
            app_resource (str): Resource of the LANforge app, for example 1.46.
            udid (str): UDID of the device.
        """
        try:
            shelf, resource = self.ios_adb_map[udid]
            user_name = self.ios_user_names.get(udid)
            realm = ((self.json_get("/") or {}).get("VersionInfo") or {}).get("Realm")
            if not realm or not user_name:
                logger.error("The LANforge app cannot be started on %s, the realm (%s) or user name (%s) is missing",
                             udid, realm, user_name)
                return
            # The app needs all of these keys.
            config = {
                "mgt_dev": "en0",
                "lfVersion": "5.5.4",
                "unique_id": udid,
                "realm": str(realm),
                "resource": app_resource.split(".")[1],
                "conn_mgr": self.upstream_port,
                "user": user_name,
            }
            logger.info("Applying the LANforge app configuration on %s: %s", udid, config)
            # Do not send __stop_app or __enter_testroom after this, they can leave the app disconnected
            self.json_post("cli-json/adb_bt", {
                "shelf": shelf,
                "resource": resource,
                "adb_id": udid,
                "keystrokes": "__apply_cfg " + json.dumps(config, separators=(",", ":")),
            })
        except Exception:
            logger.exception("Unable to start the LANforge app on %s", udid)

    def connect_ios_apps(self, devices, timeout=90):
        """
        Start the LANforge app on selected iOS devices that are not connected.

        Devices with phantom ports are not selected for the test, so this waits for their ports.

        Args:
            devices (list): Selected resources, for example ['1.46'].
            timeout (int): Seconds to wait. Connecting can take more than 30 seconds.
        """
        def get_disconnected(resources):
            interfaces = self.json_get_with_retry("/port/all")["interfaces"]
            connected = {".".join(port.split(".")[:2]) for interface in interfaces
                         for port, port_data in interface.items() if self._is_usable_port(port_data)}
            return [resource for resource in resources if resource not in connected]

        waiting = []
        for app_resource in get_disconnected(dict.fromkeys(".".join(str(device).split(".")[:2]) for device in devices)):
            udid = self.get_ios_udid(app_resource)  # None if this is not an iOS device connected over USB
            if udid:
                logger.info("Starting the LANforge app on iOS device %s (UDID: %s)", app_resource, udid)
                self.start_ios_app(app_resource, udid)
                waiting.append(app_resource)

        deadline = time.monotonic() + timeout
        while waiting:
            self.wait_stop_aware(5, "while waiting for the LANforge app on iOS devices")
            waiting = get_disconnected(waiting)
            if waiting and time.monotonic() >= deadline:
                logger.error("The LANforge app did not connect on iOS device(s) %s. Unlock the device and check that it "
                             "can reach the upstream IP %s.", ", ".join(waiting), self.upstream_port)
                return

    def start_ios_automations(self):
        """Start youtube_ios_cesium_test.py as a subprocess for each selected iOS device."""
        udids = dict.fromkeys(
            hostname for hostname, os_type in zip(self.real_sta_hostname, self.real_sta_os_types) if os_type == 'ios')
        if not udids:
            return
        # Ads, setting the resolution and opening Stats for Nerds happen before the duration starts.
        # Allow 10 extra minutes for them.
        self.ios_deadline = time.monotonic() + int(self.duration) * 60 + 600
        try:
            check = subprocess.run([self.ios_python, '-c', 'import cesium_ios, pymobiledevice3'],
                                   capture_output=True, text=True, timeout=60)
            error = (check.stderr.strip().splitlines() or [""])[-1] if check.returncode != 0 else None
        except (OSError, subprocess.TimeoutExpired) as exc:
            error = str(exc)
        if error is not None:
            logger.warning("The Cesium SDK (cesium_ios) or pymobiledevice3 is not installed for %s, so the iOS YouTube "
                           "test will fail on: %s. Run update_dependencies.py, then install Cesium with "
                           "'sudo ./setup.sh --lanforge', or choose another Python with --ios_python. Error: %s",
                           self.ios_python, ", ".join(udids), error)
        for udid in udids:
            cmd = [
                self.ios_python, IOS_TEST_SCRIPT,
                '--udid', udid,
                '--url', self.url,
                '--duration', str(self.duration),
                '--host', '127.0.0.1',  # this script's Flask server, the subprocess runs on the same machine
                '--device_name', udid,
                '--res', self.resolution or 'Auto',
            ]
            try:
                self.ios_processes[udid] = subprocess.Popen(cmd)
                logger.info("Started iOS YouTube test for %s, PID: %d", udid, self.ios_processes[udid].pid)
            except OSError as error:
                logger.error("Unable to start the iOS YouTube test for %s: %s", udid, error)

    def ios_automations_running(self):
        """Check whether any iOS test is still running within its time limit."""
        running = [udid for udid, process in self.ios_processes.items() if process.poll() is None]
        if running and time.monotonic() >= self.ios_deadline:
            logger.warning("iOS YouTube test did not finish in time on: %s", ", ".join(running))
            return False
        return bool(running)

    def stop_ios_automations(self, timeout=30):
        """Stop the iOS tests that are still running, then start the LANforge app on each device."""
        for process in self.ios_processes.values():
            if process.poll() is None:
                process.terminate()  # the test closes YouTube and uploads its log before it exits

        app_resources = {udid: app_resource for app_resource, udid in self.ios_udid_map.items()}
        deadline = time.monotonic() + timeout
        for udid, process in self.ios_processes.items():
            try:
                process.wait(timeout=max(0, deadline - time.monotonic()))
            except subprocess.TimeoutExpired:
                logger.warning("iOS YouTube test on %s did not stop, YouTube may still be open. Killing it.", udid)
                process.kill()
                process.wait()
            if process.returncode != 0:
                logger.error("iOS YouTube test failed on %s (exit code %s)", udid, process.returncode)
            self.start_ios_app(app_resources[udid], udid)
        self.ios_processes = {}

    def start_generic(self):
        """
        Starts the generic endpoints' connections and sets the start time.

        Steps:
        1. Starts the connections of generic endpoints using `self.generic_endps_profile.start_cx()`.
        2. Sets the start time (`self.start_time`) to the current datetime.

        """
        # A robot test can reuse endpoint names across coordinates and angles.
        # Do not carry completion-wait timers from an earlier run into this one.
        self._gen_cx_stall_since = {}
        self._gen_cx_timed_out = set()

        if self.android:
            self.android_log_received.clear()

        # Start the connections of generic endpoints
        self.generic_endps_profile.start_cx()
        # Set the start time to the current datetime
        self.start_time = datetime.now()
        logging.info(
            "YouTube streaming started at %s",
            datetime.now().astimezone().isoformat(timespec="seconds"),
        )

    def stop_generic_cx(self,):
        self.generic_endps_profile.stop_cx()
        self.stop_time = datetime.now()

    def wait_for_android_shutdown(self, timeout=30):
        """Give Android time to stop YouTube and upload its combined log."""
        if not self.android:
            return True
        if self.android_log_received.wait(timeout=timeout):
            logger.info("Android shutdown completed and test log was received.")
            return True
        logger.warning(
            "Android did not upload its test log within %s seconds; "
            "force-stopping the generic CX.",
            timeout,
        )
        return False

    def wait_stop_aware(self, duration, context, poll_interval=0.25):
        """Wait for a fixed delay while honoring WebUI stop requests."""
        deadline = time.monotonic() + duration
        while True:
            if self.stop_signal:
                logger.info("WebUI stop requested %s.", context)
                raise WebUIStopRequested
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                return
            time.sleep(min(poll_interval, remaining))

    def check_robo_stop(self):
        """Robot callback that immediately unwinds a WebUI-stopped test."""
        if self.stop_signal:
            logger.info(
                "WebUI stop requested during robot battery/movement handling; "
                "unwinding directly to report generation."
            )
            raise WebUIStopRequested
        return {}

    def finalize_test_run(self, args, iot_summary=None):
        """Stop clients, generate the report, then clean up the test."""
        self.stop()
        if self.has_virtual_clients:
            self.stop_virtual_cxs()
        try:
            self.stop_ios_automations()
            if args.do_webUI:
                self.stop_webui_test()
            if not self.virtual:
                logger.info("Waiting 10 seconds for client cleanup and log uploads")
                time.sleep(10)
                self.stop_connectivity_monitoring()
                self.stop_wifi_analysis()
            if self.has_virtual_clients:
                if self.start_time is None:
                    return
                self.add_virtual_report_clients()
            if not getattr(self, "real_sta_os_types", None):
                logger.error("No devices were tested, so no report was created")
                return
            if args.do_robo and not self.is_continuous_run:
                self.create_robo_report()
            else:
                self.create_report(
                    self.stats_api_response,
                    self.ui_report_dir if args.do_webUI else "",
                    iot_summary=iot_summary,
                )
            logger.info("YouTube report generated: %s", self.report_path_date_time)
        finally:
            if not self.virtual:
                try:
                    self.generic_endps_profile.stop_cx()
                except Exception:
                    logger.exception("Unable to stop all YouTube CXs during cleanup")
            if not args.no_post_cleanup:
                if self.has_virtual_clients:
                    self.cleanup_virtual_clients()
                if not self.virtual:
                    try:
                        self.generic_endps_profile.cleanup()
                    except Exception:
                        logger.exception("Unable to clean up all YouTube endpoints")
                if getattr(self, 'background_ping', None):
                    try:
                        self.background_ping.cleanup()
                    except (Exception, SystemExit):
                        logger.exception("Unable to clean up background ping endpoints")

    def cleanup_virtual_clients(self):
        try:
            self.http_profile.cleanup()
        except Exception:
            logger.exception("Unable to clean up virtual YouTube endpoints")
        for endpoint in self.http_profile.created_endp:
            if endpoint not in self.http_profile.created_cx:
                try:
                    self.json_post("cli-json/rm_endp", {"endp_name": endpoint})
                except Exception:
                    logger.exception("Unable to clean up virtual YouTube endpoint %s", endpoint)
        if not self.use_existing_sta_list:
            try:
                self.station_profile.cleanup()
            except Exception:
                logger.exception("Unable to clean up virtual stations")

    def get_youtube_lf_wifi_stats(self):
        """
        Returns dict: { sta_name : { BSSID, RSSI, channel, mode, tx_rate, rx_rate } }
        """
        lf_stats_map = {}
        interfaces_dict = {}

        try:
            port_data = self.json_get("/ports/all/")["interfaces"]
            for port in port_data:
                interfaces_dict.update(port)
        except Exception as e:
            logger.error(f"Error fetching port data: {e}")
            return lf_stats_map

        for sta in (self.sta_list if self.has_virtual_clients else self.real_sta_list):
            lf_stats_map[sta] = {
                "BSSID": "NA",
                "RSSI": "NA",
                "Channel": "NA",
                "Mode": "NA",
                "TxRate": "NA",
                "RxRate": "NA",
                "SSID": "NA",
                "MAC": "NA",
            }

            if sta in interfaces_dict:
                data = interfaces_dict[sta]

                sig = data.get("signal", "NA")
                if "dBm" in str(sig):
                    lf_stats_map[sta]["RSSI"] = sig.split(" ")[0]
                else:
                    lf_stats_map[sta]["RSSI"] = sig

                lf_stats_map[sta]["Channel"] = data.get("channel", "NA")
                lf_stats_map[sta]["Mode"] = data.get("mode", "NA")
                lf_stats_map[sta]["TxRate"] = data.get("tx-rate", "NA")
                lf_stats_map[sta]["RxRate"] = data.get("rx-rate", "NA")
                lf_stats_map[sta]["BSSID"] = data.get("ap", "NA")
                lf_stats_map[sta]["SSID"] = data.get("ssid", "NA")
                lf_stats_map[sta]["MAC"] = data.get("mac", "NA")

        return lf_stats_map

    def __getstate__(self):
        """lf_multi_traffic.py copies this object to its main process (multiprocessing pickles it).
        Attributes that can't be pickled (locks, events, live monitoring objects with threads) become None;
        __setstate__ makes fresh locks. Collected results (stats, CSV paths, report paths) are kept."""
        state = {}
        for key, value in self.__dict__.items():
            try:
                pickle.dumps(value)
                state[key] = value
            except Exception:
                state[key] = None
        return state

    def __setstate__(self, state):
        self.__dict__.update(state)
        self.android_log_received = Event()
        self.playback_stats_lock = Lock()

    def start_flask_server(self):
        """
        Starts a Flask server with API endpoints for YouTube statistics.
        """
        app = Flask(__name__)

        @app.route('/upload_youtube_log', methods=['POST'])
        def upload_youtube_log():
            """Store a client log for inclusion in the active test report."""
            device_name = request.form.get('device_name', '').strip()
            device_type = request.form.get('device_type', 'client').strip().lower()
            log_kind = request.form.get('log_kind', 'test').strip().lower()
            log_file = request.files.get('log_file')

            if not device_name or log_file is None:
                return jsonify({"error": "device_name and log_file are required"}), 400

            safe_device_name = re.sub(r'[^A-Za-z0-9_.-]+', '_', device_name)
            safe_device_type = re.sub(r'[^A-Za-z0-9_.-]+', '_', device_type)
            safe_log_kind = re.sub(r'[^A-Za-z0-9_.-]+', '_', log_kind)
            log_directory = (
                self.ui_report_dir
                if self.do_webUI and self.ui_report_dir
                else os.path.dirname(os.path.abspath(__file__))
            )
            os.makedirs(log_directory, exist_ok=True)
            if safe_device_type == 'android':
                log_filename = "android_youtube_test.log"
            elif safe_log_kind == 'debug':
                log_filename = f"{safe_device_name}_client_youtube_debug.log"
            else:
                log_filename = (
                    f"{safe_device_name}_{safe_device_type}_youtube_test.log"
                )
            log_path = os.path.join(log_directory, log_filename)

            try:
                log_file.save(log_path)
            except OSError as exc:
                logger.exception("Unable to store YouTube log for %s", device_name)
                return jsonify({"error": str(exc)}), 500

            if log_path not in self.devices_list:
                self.devices_list.append(log_path)
            if safe_device_type == 'android':
                self.android_log_received.set()
            logger.info("Received YouTube test log for %s: %s", device_name, log_path)
            return jsonify({"message": "Log uploaded successfully"}), 200

        @app.route('/check_stop', methods=['GET'])
        def check_stop():
            return jsonify({"stop": self.stop_signal})

        @app.route('/stop_yt', methods=['GET'])
        def stop_yt():
            """
            Request that the main test flow stop and perform its normal cleanup
            and report generation.
            """
            if self.stop_signal:
                return jsonify({"message": "YouTube test stop is already in progress"}), 200

            logger.info("Stopping the test through WebUI")
            self.stop_signal = True

            return jsonify({"message": "YouTube test stop requested"}), 200

        @app.route('/youtube_stats', methods=['GET', 'POST'])
        def youtube_stats():
            """
            API endpoint to get or post YouTube statistics.
            - GET: Returns the current YouTube stats.
            - POST: Updates the stats or clears them based on the provided data.
            """
            if request.method == 'POST':
                data = request.json
                received_at = time.time()

                # Clear data if requested
                if data.get("clear_data"):
                    self.stats_api_response = {}
                    with self.playback_stats_lock:
                        self.playback_stats_start_time = None
                        self.playback_stats_end_time = None
                    return jsonify({"message": "Data cleared"}), 200

                received_stats = False
                virtual_wifi = None
                for key, value in data.items():
                    if key == "stop":
                        continue
                    device_name = key
                    stats = value
                    if self.has_virtual_clients:
                        device_name = self.virtual_ip_map.get(key, key)
                        station = self.virtual_stations_by_name.get(device_name)
                        if not isinstance(value, dict) or (self.virtual and station is None):
                            continue
                    else:
                        station = None
                    if station is not None:
                        if virtual_wifi is None:
                            virtual_wifi = self.get_youtube_lf_wifi_stats()
                        wifi = virtual_wifi.get(station, {})
                        stats = {
                            **value,
                            **{field: wifi.get(field, "NA") for field in
                               ("MAC", "BSSID", "RSSI", "Channel", "Mode", "SSID")},
                            "Link Rate": wifi.get("RxRate", "NA"),
                        }
                    received_stats = True
                    stop = data.get("stop", False)

                    if device_name not in self.stats_api_response:
                        self.stats_api_response[device_name] = {}
                    self.stats_api_response[device_name] = {
                        **stats,
                        "stop": stop
                    }

                    if self.do_robo:
                        self.stats_api_response[device_name]["current_angle"] = self.current_angle
                        self.stats_api_response[device_name]["current_cord"] = self.current_cord
                        self.stats_api_response[device_name]["rotations_enabled"] = self.rotations_enabled
                        stats["Angle"] = self.current_angle

                    if self.do_robo and self.is_continuous_run:
                        lf_wifi_map = self.get_youtube_lf_wifi_stats()
                        sta_name = self.hostname_to_station_map.get(device_name)
                        if sta_name in lf_wifi_map:
                            stats["BSSID"] = lf_wifi_map[sta_name]["BSSID"]
                            stats["Channel"] = lf_wifi_map[sta_name]["Channel"]
                            stats["RSSI"] = lf_wifi_map[sta_name]["RSSI"]
                        else:
                            stats["BSSID"] = "NA"
                            stats["Channel"] = "NA"
                            stats["RSSI"] = "NA"

                        x, y, _fromc, _toc = self.robo_obj.get_robot_pose()
                        stats["X"] = x
                        stats["Y"] = y
                        stats["From_Coord"] = self.from_coordinate
                        stats["To_Coord"] = self.to_coordinate

                    if self.do_robo and self.current_cord != "" and not self.is_continuous_run:
                        csv_filename = f"{self.current_cord}_{device_name}_youtube_stats_report.csv"
                    else:
                        csv_filename = f"{device_name}_youtube_stats_report.csv"

                    if self.do_webUI:
                        csv_file_path = os.path.join(self.ui_report_dir, csv_filename)
                    else:
                        current_path = os.path.dirname(os.path.abspath(__file__))
                        csv_file_path = os.path.join(current_path, csv_filename)

                    first_sample_for_run = csv_file_path not in self.devices_list
                    if first_sample_for_run:
                        self.devices_list.append(csv_file_path)

                    file_exists = os.path.isfile(csv_file_path)
                    timestamp = stats.get("Timestamp", "")

                    mode = 'w' if first_sample_for_run else 'a'
                    with open(csv_file_path, mode=mode, newline='') as file:
                        writer = csv.writer(file)
                        if first_sample_for_run or not file_exists:
                            writer.writerow(self.csv_headers)
                        row = [device_name, timestamp]
                        for header in self.csv_headers[2:]:
                            row.append(stats.get(header, "NA"))
                        writer.writerow(row)

                if received_stats:
                    with self.playback_stats_lock:
                        if (self.playback_stats_start_time is None
                                or received_at < self.playback_stats_start_time):
                            self.playback_stats_start_time = received_at
                        if (self.playback_stats_end_time is None
                                or received_at > self.playback_stats_end_time):
                            self.playback_stats_end_time = received_at

                return jsonify({"message": "Stats updated"}), 200

            elif request.method == 'GET':
                return jsonify(self.stats_api_response), 200

            return jsonify({"error": "Invalid request"}), 400

        @app.route('/read_youtube_data_from_csv', methods=['GET'])
        def read_youtube_data_from_csv():
            """
            API endpoint to read YouTube data from CSV files and return the last row for each device.
            """
            device_data = {}
            for csv_file_path in list(self.devices_list):
                if not csv_file_path.endswith("_youtube_stats_report.csv"):
                    continue
                if not os.path.isfile(csv_file_path):
                    continue

                try:
                    df = pd.read_csv(csv_file_path)
                except (OSError, pd.errors.EmptyDataError, pd.errors.ParserError) as exc:
                    logger.warning(
                        "Unable to read live YouTube data from %s: %s",
                        csv_file_path,
                        exc,
                    )
                    continue

                if not df.empty:
                    # Convert NumPy scalars and NaN into values Flask can encode.
                    last_row = json.loads(df.iloc[-1].to_json())
                    device_name = os.path.basename(csv_file_path).split('_youtube_stats_report')[0]
                    device_data[device_name] = last_row
            return jsonify({"result": device_data}), 200

        # useful to simulate wait for battery charging
        @app.route('/pause_true', methods=['GET'])
        def pause_true():
            self.pause = True
            return jsonify({"pause": self.pause})

        # useful to simulate wait for battery charging
        @app.route('/pause_false', methods=['GET'])
        def pause_false():
            self.pause = False
            return jsonify({"pause": self.pause})

        def run_flask():
            app.run(host="0.0.0.0", port=5002, debug=False, use_reloader=False)

        # Run the Flask server in a separate thread to avoid blocking
        flask_thread = Thread(target=run_flask)
        flask_thread.daemon = True
        flask_thread.start()

    def stop_previous_flask_server(self, port=5002):
        """Stop processes already listening on the YouTube statistics port."""
        current_os = platform.system()
        if current_os not in ["Linux", "Darwin"]:
            logger.warning(
                "Unsupported OS %s; cannot automatically clear port %s.",
                current_os,
                port,
            )
            return

        logger.info("Checking whether port %s is already in use.", port)
        try:
            result = subprocess.run(
                ["lsof", "-t", f"-iTCP:{port}", "-sTCP:LISTEN"],
                capture_output=True,
                text=True,
                check=False,
            )
        except OSError as exc:
            logger.warning("Unable to inspect port %s: %s", port, exc)
            return

        pids = [pid for pid in result.stdout.splitlines() if pid.strip()]
        if not pids:
            logger.info("Port %s is clear and ready for the Flask server.", port)
            return

        for pid_text in pids:
            try:
                pid = int(pid_text)
                logger.warning(
                    "Stopping previous process %s listening on port %s.",
                    pid,
                    port,
                )
                os.kill(pid, signal.SIGKILL)
            except (OSError, ValueError) as exc:
                logger.warning(
                    "Could not stop process %s on port %s: %s",
                    pid_text,
                    port,
                    exc,
                )

    def wait_for_flask(
        self,
        url=YOUTUBE_STATS_URL,
        timeout=10,
    ):
        """Wait until the YouTube statistics server responds successfully."""
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            try:
                with urllib_request.urlopen(url, timeout=1) as response:
                    if response.status == 200:
                        logger.info("YouTube statistics server is ready on port 5002.")
                        return
            except (urllib_error.URLError, OSError):
                time.sleep(1)

        raise RuntimeError(
            f"YouTube statistics server did not start within {timeout} seconds"
        )

    def handle_flask_server(self):
        """Clear port 5002, start Flask, and verify it before the test starts."""
        self.stop_previous_flask_server(port=5002)
        time.sleep(5)
        self.start_flask_server()
        self.wait_for_flask()

    def move_files(self, source_file, dest_dir):
        # Ensure the source file exists
        if not os.path.isfile(source_file):
            logger.warning(
                "Skipping report artifact because source file does not exist or "
                "is not a regular file: %s",
                source_file,
            )
            return

        # Keep uploaded client logs separate from reports, CSVs, and graphs.
        filename = os.path.basename(source_file)
        if filename.endswith(("_youtube_test.log", "_youtube_debug.log")):
            dest_dir = os.path.join(dest_dir, "client_logs")

        # Ensure the destination directory exists
        if not os.path.exists(dest_dir) and os.path.basename(dest_dir) == "client_logs":
            try:
                os.makedirs(dest_dir, exist_ok=True)
            except OSError as exc:
                logger.error(
                    "Cannot create client log directory %s: %s",
                    dest_dir,
                    exc,
                )
                return

        if not os.path.exists(dest_dir):
            logger.error(
                "Cannot move report artifact %s because destination directory "
                "does not exist: %s",
                source_file,
                dest_dir,
            )
            return

        try:
            dest_file = os.path.join(dest_dir, filename)
            shutil.move(source_file, dest_file)

            logging.info(f"Successfully moved '{source_file}' to '{dest_file}'.")

        except (OSError, shutil.Error) as e:
            logger.error(
                "Failed to move report artifact %s to %s: %s",
                source_file,
                dest_dir,
                e,
            )

    def updating_webui_runningjson(self, obj):
        data = {}
        file_path = self.ui_report_dir + "/../../Running_instances/{}_{}_running.json".format(self.host, self.test_name)

        # Wait up to three minutes for the WebGUI to create the running file.
        wait_timeout = 180
        wait_deadline = time.monotonic() + wait_timeout
        while not os.path.exists(file_path):
            if time.monotonic() >= wait_deadline:
                logging.error(
                    "Running JSON file was not created by the WebGUI within %s "
                    "seconds: %s. Skipping this status update.",
                    wait_timeout,
                    file_path,
                )
                return
            logging.info("Waiting for Running JSON file to be created")
            time.sleep(1)
        logging.info("Running JSON file created")
        # the WebGUI may still be writing the file (it is created empty first); retry briefly
        for attempt in range(10):
            try:
                with open(file_path, 'r') as file:
                    data = json.load(file)
                break
            except ValueError:
                if attempt == 9:
                    logging.error("Running JSON file is not valid JSON: %s. Skipping this status update.", file_path)
                    return
                time.sleep(0.5)

        for key in obj:
            data[key] = obj[key]

        with open(file_path, 'w') as file:
            json.dump(data, file, indent=4)

    def _report_client_name(self, hostname):
        """Return the name shown in the report: the user name for Android and iOS devices that have one."""
        ios_name = self.ios_user_names.get(hostname)
        if ios_name:
            other_names = [self.ios_user_names.get(other) or other for other in self.real_sta_hostname if other != hostname]
            return f"{ios_name} ({hostname[-6:]})" if ios_name in other_names else ios_name
        station = self.hostname_to_station_map.get(hostname)
        device = self.real_sta_data_dict.get(station, {})
        if device.get('ostype', '').lower() == 'android':
            return (device.get('user') or '').strip() or hostname
        return hostname

    def add_bandsteering_summary_to_report(self, report):
        """Adds the "Overall Band Steer Events Occurred Per Client" pie chart to the report,
        showing how many band-steer events each client had during the test.

        Args:
            report (lf_report): report to add the chart to.

        Example:
            self.add_bandsteering_summary_to_report(report)
        """
        report_dir = self.report_path_date_time
        if not report_dir or not os.path.isdir(report_dir):
            return
        csv_files = glob.glob(os.path.join(report_dir, "*_youtube_stats_report.csv"))
        if not csv_files:
            return

        wanted = {bssid.strip().lower() for bssid in self.bssids} if self.bssids else None
        event_counts = {}
        for csv_file_path in csv_files:
            try:
                df = pd.read_csv(csv_file_path)
            except Exception as e:
                logging.error(f"Unable to read CSV {csv_file_path}: {e}", exc_info=True)
                continue
            if "BSSID" not in df.columns:
                continue
            device_name = os.path.basename(csv_file_path).split("_youtube_stats_report")[0]
            bssid_series = df["BSSID"].fillna("NA").astype(str)
            previous_bssid = bssid_series.shift()
            steered = bssid_series != previous_bssid
            if wanted:
                normalised = bssid_series.str.strip().str.lower()
                steered &= normalised.shift().isin(wanted) & normalised.isin(wanted)
            else:
                steered &= (previous_bssid != "NA") & (bssid_series != "NA")
            event_counts[device_name] = int(steered.sum())

        if not event_counts:
            return

        report.set_obj_html(
            _obj_title="Overall Band Steer Events Occurred Per Client",
            _obj="The chart below shows how many times each client was steered between the tracked "
                 "BSSIDs during the test.")
        report.build_objective()
        pie = lf_pie_graph(
            _data_set=list(event_counts.values()),
            _label=[self._report_client_name(name) for name in event_counts],
            _graph_title="Overall Band Steer Events Occurred Per Client",
            _graph_image_name="youtube_bandsteer_events_summary",
            _label_formatter="{c}",
        )
        report.set_graph_image(pie.build_pie_graph())
        report.build_graph()

    def add_bandsteering_report_section(self, report=None):
        """
        Bandsteering reporting (Robo-style):
        Reads all youtube stats CSVs from report directory and builds:
        - BSSID change count graph per device
        - Table of BSSID change events
        """
        if report is None:
            logging.error("Bandsteering report: report object is None")
            return

        if not self.do_bandsteering:
            logging.info("Bandsteering report skipped: do_bandsteering is False")
            return

        report_dir = self.report_path_date_time
        if not report_dir or not os.path.isdir(report_dir):
            logging.error(f"Bandsteering report: invalid report dir: {report_dir}")
            return

        logging.info(f"Bandsteering report dir: {report_dir}")

        csv_files = glob.glob(os.path.join(report_dir, "*_youtube_stats_report.csv"))
        logging.info(f"Bandsteering CSV files found: {csv_files}")

        if not csv_files:
            logging.warning("No youtube_stats_report CSVs found in report dir for bandsteering")
            return

        report.set_obj_html(
            _obj_title="Band Steering Statistics",
            _obj="This section summarizes BSSID changes observed while the robot moved between coordinates."
        )
        report.build_objective()

        self.add_bandsteering_summary_to_report(report)

        allowed_bssids = set(self.bssids)

        for csv_file_path in csv_files:
            try:
                df = pd.read_csv(csv_file_path)
            except Exception as e:
                logging.error(f"Unable to read CSV {csv_file_path}: {e}", exc_info=True)
                continue

            required_cols = {"TimeStamp", "BSSID", "From_Coord", "To_Coord", "Channel"}
            if not required_cols.issubset(df.columns):
                logging.warning(f"Skipping {csv_file_path}: missing {required_cols - set(df.columns)}")
                continue

            device_name = os.path.basename(csv_file_path).split("_youtube_stats_report")[0]
            display_name = escape(self._report_client_name(device_name))

            df["BSSID"] = df["BSSID"].fillna("NA").astype(str)
            df["TimeStamp"] = df["TimeStamp"].fillna("NA").astype(str)
            df["From_Coord"] = df["From_Coord"].fillna("NA").astype(str)
            df["To_Coord"] = df["To_Coord"].fillna("NA").astype(str)
            df["Channel"] = df["Channel"].fillna("NA").astype(str)

            # A steer moves between two tracked BSSIDs, so both the previous and current row must be one of them.
            bssid_series = df["BSSID"]
            previous_bssid = bssid_series.shift()
            previous_channel = df["Channel"].shift()
            steered = bssid_series != previous_bssid
            if allowed_bssids:
                # LANforge reports the AP in whatever case the driver gives it, so compare normalised.
                wanted = {bssid.strip().lower() for bssid in self.bssids}
                normalised = bssid_series.str.strip().str.lower()
                steered &= normalised.shift().isin(wanted) & normalised.isin(wanted)
            else:
                steered &= (previous_bssid != "NA") & (bssid_series != "NA")

            skip_table = not steered.any()

            if skip_table:
                # Initialize all BSSID counts to zero if no events found
                final_bssid_counts = {bssid: 0 for bssid in self.bssids}
            else:
                filtered_df = df.loc[steered]
                from_bssid_list = previous_bssid[steered].tolist()
                bssid_list = filtered_df["BSSID"].tolist()
                from_channel_list = previous_channel[steered].tolist()
                channel_list = filtered_df["Channel"].tolist()
                timestamp_list = filtered_df["TimeStamp"].tolist()
                from_coordinate_list = filtered_df["From_Coord"].tolist()
                to_coordinate_list = filtered_df["To_Coord"].tolist()

                steered_counts = Counter(str(bssid).strip().lower() for bssid in bssid_list)
                # Ensure all configured BSSIDs are present in final count (default = 0)
                final_bssid_counts = {
                    bssid: steered_counts.get(bssid.strip().lower(), 0)
                    for bssid in self.bssids
                }

            x_axis = list(final_bssid_counts.keys())
            y_axis = [[float(value)] for value in final_bssid_counts.values()]

            report.set_obj_html(
                _obj_title=f"BSSID Change Count Of The Client {display_name}",
                _obj=" "
            )
            report.build_objective()

            graph = lf_bar_graph(
                _data_set=y_axis,
                _xaxis_name="BSSID",
                _yaxis_name="Number of Changes",
                _xaxis_categories=[""],
                _xaxis_label=x_axis,
                _graph_image_name=f"youtube_bssid_change_count_{device_name}",
                _label=x_axis,
                _xaxis_step=1,
                _graph_title=f"YouTube Bandsteering: BSSID change count for device : {display_name}",
                _title_size=16,
                _bar_width=0.15,
                _figsize=(18, 6),
                _dpi=96,
                _show_bar_value=True,
                _enable_csv=True,
            )

            graph_png = graph.build_bar_graph()
            report.set_graph_image(graph_png)
            report.move_graph_image()
            report.set_csv_filename(f"{graph.graph_image_name}.csv")
            report.move_csv_file()
            report.build_graph()

            if skip_table:
                report.set_obj_html(
                    _obj_title=f"Band Steering Results for {display_name}",
                    _obj="No band steering events observed for the configured BSSID list."
                )
                report.build_objective()
                continue

            report.set_obj_html(
                _obj_title=f"Band Steering Results for {display_name}",
                _obj=" "
            )
            report.build_objective()

            table_df = pd.DataFrame({
                "TimeStamp": timestamp_list,
                "From BSSID": from_bssid_list,
                "To BSSID": bssid_list,
                "From Channel": from_channel_list,
                "To Channel": channel_list,
                "From Coordinate": from_coordinate_list,
                "To Coordinate": to_coordinate_list,
            })

            report.set_table_dataframe(table_df)
            report.build_table()

    def get_roaming_stats(self, report=None):
        """
        Builds the roaming events table and the roam-count chart. A BSSID change to a
        different node (self.bssid_to_node) is a roam; a BSSID change within the same
        node (a band change) is a band steer. Both show up in the events table, tagged
        by an "Event Type" column; only roams count toward the roam-count chart.
        """
        if report is None:
            logging.error("Roaming report: report object is None")
            return

        report_dir = self.report_path_date_time
        if not report_dir or not os.path.isdir(report_dir):
            logging.error(f"Roaming report: invalid report dir: {report_dir}")
            return

        csv_files = glob.glob(os.path.join(report_dir, "*_youtube_stats_report.csv"))
        if not csv_files:
            logging.warning("No youtube_stats_report CSVs found in report dir for roaming")
            return

        report.set_obj_html(_obj_title="Roaming Results", _obj=" ")
        report.build_objective()

        node_names = list(self.roaming_bssids.keys())
        if len(node_names) <= 1:
            node_list_text = "".join(node_names)
        elif len(node_names) == 2:
            node_list_text = " and ".join(node_names)
        else:
            node_list_text = ", ".join(node_names[:-1]) + ", and " + node_names[-1]

        report.set_obj_html(
            _obj_title="Roaming Events Distribution Across Access Points",
            _obj=(
                "This chart illustrates the distribution of roaming events for each client across the "
                "access points on the test floor. It provides a summary of client roaming behavior by "
                "indicating how frequently each device transitioned between {node_list} during the "
                "test.".format(node_list=node_list_text)
            )
        )
        report.build_objective()

        def to_node(bssid):
            return self.bssid_to_node.get(str(bssid).strip().lower()) if bssid != "NA" else None

        device_names = []
        combined_counts = []
        per_device_tables = []

        for csv_file_path in csv_files:
            try:
                df = pd.read_csv(csv_file_path, dtype={"From_Coord": str, "To_Coord": str})
            except Exception as e:
                logging.error(f"Unable to read CSV {csv_file_path}: {e}", exc_info=True)
                continue

            required_cols = {"TimeStamp", "BSSID", "From_Coord", "To_Coord", "Channel"}
            if not required_cols.issubset(df.columns):
                logging.warning(f"Skipping {csv_file_path}: missing {required_cols - set(df.columns)}")
                continue

            device_name = os.path.basename(csv_file_path).split("_youtube_stats_report")[0]

            df["BSSID"] = df["BSSID"].fillna("NA").astype(str)
            df["TimeStamp"] = df["TimeStamp"].fillna("NA").astype(str)
            df["From_Coord"] = df["From_Coord"].fillna("NA").astype(str)
            df["To_Coord"] = df["To_Coord"].fillna("NA").astype(str)
            df["Channel"] = df["Channel"].fillna("NA").astype(str)

            bssid_series = df["BSSID"]
            previous_bssid = bssid_series.shift()
            previous_channel = df["Channel"].shift()
            node_series = bssid_series.map(to_node)
            previous_node = node_series.shift()

            known = previous_node.notna() & node_series.notna()
            roamed = known & (previous_node != node_series)
            band_steered = known & (previous_node == node_series) & (previous_bssid != bssid_series)
            transitioned = roamed | band_steered
            filtered_df = df.loc[transitioned]

            from_bssid_list = previous_bssid[transitioned].tolist()
            bssid_list = filtered_df["BSSID"].tolist()
            from_node_list = previous_node[transitioned].tolist()
            node_list = node_series[transitioned].tolist()
            from_channel_list = previous_channel[transitioned].tolist()
            channel_list = filtered_df["Channel"].tolist()
            timestamp_list = filtered_df["TimeStamp"].tolist()
            from_coordinate_list = filtered_df["From_Coord"].tolist()
            to_coordinate_list = filtered_df["To_Coord"].tolist()
            event_type_list = ["Roaming" if is_roam else "Band Steering" for is_roam in roamed[transitioned].tolist()]

            node_counts = Counter(node_series[roamed].tolist())
            device_names.append(device_name)
            combined_counts.append([float(node_counts.get(node, 0)) for node in node_names])

            per_device_tables.append((device_name, {
                "TimeStamp": timestamp_list,
                "Event Type": event_type_list,
                "From Node": from_node_list,
                "From BSSID": from_bssid_list,
                "To Node": node_list,
                "To BSSID": bssid_list,
                "From Channel": from_channel_list,
                "To Channel": channel_list,
                "From Coordinate": from_coordinate_list,
                "To Coordinate": to_coordinate_list,
            }))

        if device_names:
            base_colors = ['steelblue', 'orange', 'seagreen', 'firebrick', 'purple',
                           'saddlebrown', 'orchid', 'gray', 'olive', 'teal']
            bar_colors = [base_colors[i % len(base_colors)] for i in range(len(device_names))]
            graph = lf_bar_graph(_data_set=combined_counts,
                                 _xaxis_name="Node",
                                 _yaxis_name="Number of Roams",
                                 _xaxis_categories=node_names,
                                 _graph_image_name="youtube_roam_count_combined",
                                 _label=[self._report_client_name(name) for name in device_names],
                                 _xaxis_step=1,
                                 _graph_title="Roam count – All Devices",
                                 _title_size=16,
                                 _color_edge='black',
                                 _bar_width=min(0.8 / len(device_names), 0.25),
                                 _figsize=(12, 6),
                                 _legend_loc="best",
                                 _legend_box=(1.0, 1.0),
                                 _dpi=96,
                                 _show_bar_value=True,
                                 _color=bar_colors,
                                 _color_name=bar_colors,
                                 )

            graph_png = graph.build_bar_graph()
            # Keep the original client identifiers in the CSV headers.
            csv_data = {graph.xaxis_name: node_names}
            csv_data.update(zip(device_names, combined_counts))
            pd.DataFrame(csv_data).to_csv(f"{graph.graph_image_name}.csv", index=False,
                                          encoding="utf-8", na_rep="NA", float_format="%.2f")
            report.set_graph_image(graph_png)
            report.move_graph_image()
            report.set_csv_filename(graph.graph_image_name)
            report.move_csv_file()
            report.build_graph()

        for device_name, table_df in per_device_tables:
            report.set_obj_html(
                _obj_title=f"Roaming Results for {escape(self._report_client_name(device_name))}",
                _obj=" ")
            report.build_objective()
            report.set_table_dataframe(pd.DataFrame(table_df))
            report.build_table()

    def add_robo_coordinates_images_to_report(self, report):
        """Adds the rendered floor-plan images (marked with each robot's coordinates) to the
        report, one per floor that has usable robo_coordinates.

        Args:
            report (lf_report): report to add the images to.

        Example:
            self.add_robo_coordinates_images_to_report(report)
        """
        output_dir = os.path.abspath(report.path_date_time) if hasattr(report, 'path_date_time') else os.path.abspath(self.report_path_date_time)
        rendered_images = self.robo_coordinates.render_floor_images(output_dir)

        for floor_id, image_path in rendered_images:
            with open(image_path, "rb") as image_file:
                image_base64 = base64.b64encode(image_file.read()).decode("ascii")
            report.set_custom_html(
                f"<h3>Floor Plan (Floor {floor_id})</h3>"
                f"<div class='chart-card'><img src='data:image/png;base64,{image_base64}' alt='' /></div>")
            report.build_custom()

    @staticmethod
    def _resolution_height(value):
        """Return the video height represented by a Stats for Nerds value."""
        text = str(value)
        dimensions = re.search(r"(\d+)\s*x\s*(\d+)", text, re.IGNORECASE)
        if dimensions:
            return min(int(dimensions.group(1)), int(dimensions.group(2)))
        label = re.fullmatch(r"\s*(\d+)p\s*", text, re.IGNORECASE)
        if label:
            return int(label.group(1))
        return None

    def _auto_resolution_requested(self):
        """Return whether this run uses YouTube automatic quality."""
        return str(self.resolution).strip().lower() == "auto"

    @staticmethod
    def _rssi_value(value):
        """Return a valid negative RSSI value, or ``None`` when unavailable."""
        signal = pd.to_numeric(
            re.sub(r"\s*dBm\s*$", "", str(value), flags=re.IGNORECASE),
            errors="coerce",
        )
        return float(signal) if pd.notna(signal) and -127 <= signal < 0 else None

    @staticmethod
    def _elapsed_seconds(values):
        """Preserve sampling gaps and unwrap midnight in time-only CSV timestamps."""
        times = pd.to_datetime(values, format="%H:%M:%S", errors="coerce")
        seconds = times.dt.hour * 3600 + times.dt.minute * 60 + times.dt.second
        rollover = (seconds.diff() < -43200).cumsum() * 86400
        elapsed = seconds + rollover
        valid = elapsed.dropna()
        return elapsed - valid.iloc[0] if not valid.empty else elapsed

    @staticmethod
    def _score_rating(score):
        """Rate scores as Excellent >=90, Good >=75, Average >=60, otherwise Poor."""
        if score >= 90:
            return "Excellent"
        if score >= 75:
            return "Good"
        if score >= 60:
            return "Average"
        return "Poor"

    @staticmethod
    def _rating_html(rating):
        """Use the same rating colors for the overall verdict and client tables."""
        colors = {
            "Excellent": "#1e7e34", "Good": "#28a745",
            "Average": "#f1c40f", "Poor": "#e74c3c",
        }
        label = escape(str(rating))
        color = colors.get(rating)
        return (f"<span style='color:{color}; font-weight:800;'>{label}</span>"
                if color else label)

    def _ios_unavailable_text(self, metrics, field, is_available):
        """Return a message naming the iOS devices that do not have a field, or an empty string."""
        names = [escape(self._report_client_name(name))
                 for name, os_type in zip(self.real_sta_hostname, self.real_sta_os_types)
                 if os_type == 'ios' and metrics.get(name) and not is_available(metrics[name])]
        return f"{field} not available for iOS: {', '.join(names)}." if names else ""

    def _build_client_metrics_table(self, rows):
        frame = pd.DataFrame(rows)
        frame["Device Name"] = frame["Device Name"].map(self._report_client_name)
        for column in frame.columns:
            frame[column] = frame[column].map(
                self._rating_html if column == "Rating" else lambda value: escape(str(value)))
        rating_note = (
            "<p style='margin:0 0 8px; font-size:13px; text-align:left;'>"
            "Note: Rating (based on Overall Score): Excellent &ge; 90, Good 75&ndash;89.99, "
            "Average 60&ndash;74.99, Poor &lt; 60</p>"
        )
        self.report.set_custom_html(rating_note + frame.to_html(index=False, escape=False, justify="center"))
        self.report.build_custom()
        self.report.set_custom_html("")

    @staticmethod
    def _overall_score_rating(score):
        """Rate the test average separately from individual client scores."""
        if score >= 90:
            return "Excellent"
        if score >= 80:
            return "Good"
        if score >= 70:
            return "Average"
        return "Poor"

    def _youtube_report_metrics(self):
        """Build per-client report metrics strictly from collected raw CSV rows."""
        # Cache each file only for this report build; preserve file and row order.
        client_frames = {}
        file_groups = {}
        for csv_file_path in self.devices_list:
            if not csv_file_path.endswith("_youtube_stats_report.csv"):
                continue
            if csv_file_path not in file_groups:
                try:
                    frame = pd.read_csv(csv_file_path)
                except (OSError, pd.errors.EmptyDataError, pd.errors.ParserError) as exc:
                    logger.warning("Unable to read report data %s: %s", csv_file_path, exc)
                    file_groups[csv_file_path] = {}
                    continue
                file_groups[csv_file_path] = (
                    dict(tuple(frame.groupby(frame["Instance Name"].astype(str), sort=False)))
                    if "Instance Name" in frame.columns else {})
            for name, frame in file_groups[csv_file_path].items():
                client_frames.setdefault(name, []).append(frame)

        auto_resolution = self._auto_resolution_requested()
        metrics = {}
        for hostname, os_type in zip(self.real_sta_hostname, self.real_sta_os_types):
            frames = client_frames.get(str(hostname), [])

            if not frames:
                metrics[hostname] = None
                continue

            data = pd.concat(frames, ignore_index=True)
            for column in ("BufferHealth", "ConnectionSpeedKbps", "NetworkActivityKB", "Bandwidth (Mbps)"):
                if column in data:
                    data[column] = pd.to_numeric(data[column], errors="coerce")
            # iOS may not show total frames, so any buffer or speed value counts as streaming data
            has_ios_stats = os_type.lower() == "ios" and any(
                column in data and data[column].notna().any() for column in ("BufferHealth", "ConnectionSpeedKbps"))
            if not has_ios_stats and (
                    "TotalFrames" not in data or self.sum_reset_counter(data["TotalFrames"]) <= 0):
                logger.warning("Skipping %s report metrics: no rendered frames were recorded", hostname)
                metrics[hostname] = None
                continue
            required = ["BufferHealth", "DroppedFrames", "TotalFrames", "CurrentRes"]
            if os_type.lower() == "android":
                required += ["Bandwidth (Mbps)"]
                if auto_resolution:
                    required += ["OptimalRes"]
            else:
                required += ["ConnectionSpeedKbps", "NetworkActivityKB", "OptimalRes"]
            if os_type.lower() == "ios":
                required = ["BufferHealth", "ConnectionSpeedKbps", "NetworkActivityKB"]
            missing = [column for column in required
                       if column not in data or data[column].isna().all()]
            score_input = data.copy()
            for column in required:
                if column not in score_input:
                    score_input[column] = float("nan")
            score_data = self.calculate_device_score(score_input, os_type=os_type)
            resolution_counts = {}
            if auto_resolution and "CurrentRes" in data and "TimeStamp" in data:
                resolution_heights = data["CurrentRes"].map(self._resolution_height)
                elapsed = self._elapsed_seconds(data["TimeStamp"])
                # Attribute each observed interval to its starting resolution.
                durations = elapsed.shift(-1) - elapsed
                valid = (durations.gt(0) & elapsed.notna()
                         & resolution_heights.between(144, 2160, inclusive="both"))
                if valid.any():
                    totals = durations[valid].groupby(resolution_heights[valid]).sum()
                    resolution_counts = {
                        f"{int(height)}p": percent
                        for height, percent in (totals / totals.sum() * 100).items()
                    }
            network = data["NetworkActivityKB"].mean() if "NetworkActivityKB" in data else float("nan")
            metrics[hostname] = {
                "data": data,
                "score": score_data["overall_score"] if not missing else None,
                "rating": self._score_rating(score_data["overall_score"]) if not missing else "Incomplete data",
                "missing": missing,
                "drop_percent": score_data["drop_percent"],
                "avg_buffer": score_data["avg_buffer"],
                "network_activity": round(network, 2) if pd.notna(network) else None,
                "resolutions": resolution_counts,
            }
        return metrics

    def _client_observations(self, hostname, item, rssi):
        """Reference-style observations; thresholds affect wording only, not scores.

        RSSI: strong >=-67, moderate >=-75 dBm. Buffer reserve: >=10 s.
        Frame drops: zero, <=0.1 negligible, <1 low, <10 elevated,
        <50 very high, otherwise extremely high. Ping loss <=2% is low.
        """
        signal = self._rssi_value(rssi)
        valid_signal = signal is not None
        if valid_signal:
            strength = "Strong" if signal >= -67 else "Moderate" if signal >= -75 else "Weak"
            network_text = f"{strength} measured RSSI ({signal:g} dBm)"
        else:
            network_text = "RSSI unavailable"
        loss = self._background_ping_loss(hostname)
        if loss is not None:
            network_text += f"; {'low' if loss <= 2 else 'elevated'} ping packet loss ({loss:.2f}%)"
        else:
            network_text += "; connectivity unverified (no valid background-ping measurements)"
        observations = [network_text]

        data = item["data"]
        values = pd.to_numeric(data.get("BufferHealth", pd.Series(dtype=float)), errors="coerce")
        buffers = values.dropna()
        healthy_buffer = not buffers.empty and not values.isna().any() and bool((buffers >= 10).all())
        if buffers.empty:
            observations.append("Buffer health unavailable")
        elif healthy_buffer:
            observations.append(f"Healthy sampled buffer reserve (average {buffers.mean():.2f}s; minimum {buffers.min():.2f}s)")
        else:
            text = f"Average buffer health {buffers.mean():.2f}s; minimum {buffers.min():.2f}s"
            if (buffers < 10).any():
                text += "; low-buffer samples below 10s observed"
            if values.isna().any():
                text += "; some buffer samples unavailable"
            observations.append(text)

        drop = None
        if not {"DroppedFrames", "TotalFrames"}.intersection(item["missing"]):
            total = self.sum_reset_counter(data["TotalFrames"])
            if total > 0:
                drop = 100 * self.sum_reset_counter(data["DroppedFrames"]) / total
        ios_without_drop = drop is None and hostname in self.ios_adb_map
        if ios_without_drop:
            observations.append("Dropped frames (%) not available on iOS")
        elif drop is None:
            observations.append("Dropped-frame measurements unavailable")
        else:
            description = ("No" if drop == 0 else "Negligible" if drop <= 0.1 else
                           "Low" if drop < 1 else "Elevated" if drop < 10 else
                           "Very high" if drop < 50 else "Extremely high")
            percentage = "<0.01" if 0 < drop < 0.005 else f"{drop:.2f}"
            observations.append(f"{description} dropped frames ({percentage}%)")

        if drop is not None and drop >= 10:
            if healthy_buffer and valid_signal and signal >= -67 and loss is not None and loss <= 2:
                observations.append("High frame loss indicates playback degradation despite healthy buffer reserve, strong measured RSSI, and low ping loss")
            else:
                observations.append("High frame loss indicates playback degradation; review client and network conditions")
        elif drop is not None and drop < 1 and healthy_buffer:
            observations.append("Sampled buffer and frame measurements are consistent with smooth playback")
        elif drop is not None and (drop >= 1 or (not buffers.empty and (buffers < 10).any())):
            observations.append("Elevated frame loss or low buffer reserve may affect playback smoothness")
        elif not ios_without_drop:
            observations.append("Available measurements are insufficient to assess playback smoothness")

        if item["missing"]:
            labels = {"ConnectionSpeedKbps": "connection speed", "NetworkActivityKB": "network activity",
                      "BufferHealth": "buffer health", "DroppedFrames": "dropped frames",
                      "TotalFrames": "total frames", "CurrentRes": "current resolution",
                      "OptimalRes": "optimal resolution", "Bandwidth (Mbps)": "bandwidth"}
            observations.append("Score unavailable; missing: " + ", ".join(
                labels.get(column, column) for column in item["missing"]))
        return observations

    def _test_summary_findings(self, metrics):
        """Summarize client ratings, buffer health, packet loss, and signal strength.

        Summary-only thresholds: low buffer <10 s (the scorer's full-credit
        boundary), minimal frame drops <1%, low ping loss <=2%, strong RSSI
        >=-67 dBm. These describe observations, not proof of uninterrupted video
        or a diagnosis of the AP. Zero transmitted packets are missing evidence.
        """
        names = self.real_sta_hostname
        measured = [metrics[name] for name in names if metrics.get(name)]
        scored = [item for item in measured if item["score"] is not None]
        good = sum(item["rating"] in ("Good", "Excellent") for item in scored)
        if scored:
            ratings = (f"{good} of {len(scored)} scored clients ({100 * good / len(scored):.0f}%) "
                       "achieved Good or Excellent ratings. ")
        else:
            ratings = "No clients had sufficient measurements for a streaming score. "
        ratings += (f"{len(measured)} of {len(names)} configured clients supplied streaming data; "
                    f"{len(scored)} of {len(names)} could be scored.")
        drops = [item["drop_percent"] for item in measured
                 if "DroppedFrames" not in item["missing"] and pd.notna(item["drop_percent"])]
        if drops:
            ratings += (f" Dropped frames remained below 1% on {sum(value < 1 for value in drops)} "
                        f"of {len(drops)} clients with frame measurements.")

        averages = [item["avg_buffer"] for item in measured if pd.notna(item["avg_buffer"])]
        buffers = []
        missing_buffer_samples = False
        for item in measured:
            data = item["data"]
            if "BufferHealth" not in data:
                missing_buffer_samples = True
                continue
            values = pd.to_numeric(data["BufferHealth"], errors="coerce")
            missing_buffer_samples |= bool(values.isna().any())
            if values.notna().any():
                buffers.append(values.dropna())
        low_buffer_clients = sum(bool((values < 10).any()) for values in buffers)
        if averages:
            # Compare the same two-decimal values displayed in the report so
            # visually identical averages are summarized as identical.
            displayed_averages = [round(value, 2) for value in averages]
            repeated_average, repeated_count = Counter(displayed_averages).most_common(1)[0]
            if len(displayed_averages) == 1:
                buffer_text = ("Single client with an average buffer health of "
                               f"{displayed_averages[0]:.2f} seconds. ")
            elif repeated_count > 1:
                buffer_text = (f"{repeated_count} out of {len(displayed_averages)} clients have the same "
                               f"average buffer health of {repeated_average:.2f} seconds. ")
            else:
                buffer_text = (f"Per-client average buffer health ranged from {min(displayed_averages):.2f} to "
                               f"{max(displayed_averages):.2f} seconds. ")
            if low_buffer_clients:
                buffer_text += (f"Buffer fell below 10 seconds on {low_buffer_clients} of "
                                f"{len(buffers)} clients.")
            else:
                buffer_text += "All available buffer samples remained at or above 10 seconds, indicating healthy playback reserve."
        else:
            buffer_text = "Buffer health could not be assessed because no valid buffer measurements were collected."
        if missing_buffer_samples:
            buffer_text += " Some buffer samples were unavailable."

        ping_stats = self._background_ping_results()
        losses = []
        for name in names:
            loss = self._background_ping_loss(name, ping_stats)
            if loss is not None:
                losses.append(loss)
        if losses:
            low_loss = sum(loss <= 2 for loss in losses)
            connectivity = (f"Packet loss was 2% or less on {low_loss} of {len(losses)} measured clients "
                            f"(loss range: {min(losses):.2f}% to {max(losses):.2f}%).")
            if low_loss < len(losses):
                connectivity += f" {len(losses) - low_loss} clients exceeded 2% packet loss."
            if len(losses) < len(names):
                connectivity += f" Connectivity could not be assessed for {len(names) - len(losses)} clients."
        else:
            connectivity = "Wireless connectivity could not be assessed because no valid transmitted-packet measurements were available."

        signals = []
        for index, _ in enumerate(names):
            raw_rssi = self.rssi_list[index] if index < len(self.rssi_list) else None
            signal_value = self._rssi_value(raw_rssi)
            if signal_value is not None:
                signals.append(signal_value)
        if signals:
            strong = sum(value >= -67 for value in signals)
            repeated_signal, repeated_count = Counter(signals).most_common(1)[0]
            if len(signals) == 1:
                signal = f"Measured signal strength of the single client is {signals[0]:g} dBm."
            elif repeated_count > 1:
                signal = (f"{repeated_count} out of {len(signals)} clients have a measured signal strength "
                          f"of {repeated_signal:g} dBm.")
            else:
                signal = (f"Measured signal strength ranged from {min(signals):g} to "
                          f"{max(signals):g} dBm.")
            signal += (f" {strong} of {len(signals)} clients with RSSI measurements met the strong-signal "
                       "summary threshold (at least -67 dBm).")
            if len(signals) < len(names):
                signal += f" RSSI was unavailable or invalid for {len(names) - len(signals)} configured clients."
        else:
            signal = "Signal strength could not be assessed because no valid RSSI measurements were available."

        return [ratings, buffer_text, connectivity, signal]

    def _build_dropped_frames_percentage_graph(self, report, metrics):
        names = [name for name in self.real_sta_hostname
                 if metrics.get(name) and metrics[name]["drop_percent"] is not None]
        if not names:
            return
        values = [metrics[name]["drop_percent"] for name in names]
        graph = lf_bar_graph_horizontal(
            _data_set=[values],
            _xaxis_name="Dropped Frames (%)",
            _yaxis_name="Wireless Clients",
            _yaxis_categories=[self._report_client_name(name) for name in names],
            _graph_image_name="youtube-dropped-frames",
            _label=["Dropped Frames (%)"])
        report.set_graph_image(graph.build_bar_graph_horizontal())
        report.build_graph()

    def _build_resolution_distribution_graph(self, report, metrics):
        if not self._auto_resolution_requested():
            return
        names = [name for name in self.real_sta_hostname if metrics.get(name)]
        observed = {resolution for name in names for resolution in metrics[name]["resolutions"]}
        resolutions = sorted(
            (resolution for resolution in observed
             if re.fullmatch(r"\d+p", resolution) and 144 <= int(resolution[:-1]) <= 2160),
            key=lambda value: int(value[:-1]),
        )
        if not names or not resolutions:
            return
        ios_text = self._ios_unavailable_text(metrics, "Video resolution", lambda item: item["resolutions"])
        report.set_obj_html(
            _obj_title="Video Playback Resolution Distribution Across Devices",
            _obj=("The graph below illustrates the distribution of video playback resolutions observed across "
                  "each device during the test. The X-axis represents the percentage of playback time at different "
                  "resolutions, while the Y-axis lists the individual device identifiers. Each stacked segment "
                  "represents a specific resolution level (144p to 2160p), helping users understand how video "
                  "quality varied across devices during the test."
                  + (" " + ios_text if ios_text else "")))
        report.build_objective()
        graph = lf_bar_graph_horizontal(
            _data_set=[
                [round(metrics[name]["resolutions"].get(resolution, 0.0), 2) for name in names]
                for resolution in resolutions],
            _xaxis_name="VIDEO RESOLUTION PERCENTAGE",
            _yaxis_name="WIRELESS CLIENTS",
            _yaxis_categories=[self._report_client_name(name) for name in names],
            _graph_image_name="youtube-resolution-distribution",
            _label=resolutions,
            _stacked=True)
        report.set_graph_image(graph.build_bar_graph_horizontal())
        report.build_graph()

    def _build_buffer_health_graph(self, report, hostname, timestamps, buffer_health, suffix="", clock_times=None):
        """Use numeric elapsed seconds so irregular sampling gaps remain visible."""
        values = pd.to_numeric(buffer_health, errors="coerce")
        valid = timestamps.notna() & values.notna()
        if not valid.any():
            return
        chart_id = re.sub(r"[^A-Za-z0-9_-]+", "_", f"youtube-buffer-{hostname}{suffix}")
        clock_options = {}
        if clock_times is not None:
            clocks = pd.to_datetime(clock_times, format="%H:%M:%S", errors="coerce").dropna()
            if not clocks.empty:
                first = clocks.iloc[0]
                offset = first.hour * 3600 + first.minute * 60 + first.second
                clock_options["clockOffsetSeconds"] = offset
                reference = (datetime.fromtimestamp(self.playback_stats_start_time)
                             if self.playback_stats_start_time is not None else self.start_time)
                if reference is not None:
                    # Pick the date that puts the first CSV clock time closest to playback start.
                    clock_options["clockDate"] = (reference + timedelta(hours=12, seconds=-offset)).date().isoformat()
        payload = {
            "xAxisType": "value", **clock_options,
            "series": [{"name": "Buffer Health", "data": [
                [float(timestamp), float(value)]
                for timestamp, value in zip(timestamps[valid], values[valid])
            ]}],
        }
        x_name = "Time (HH:MM:SS)" if clock_options else "Elapsed Time (s)"
        if "clockDate" in clock_options:
            x_name = ""
        chart_html = """
            <div class='chart-card'>
              <h3>{title}</h3>
              <div id='{chart_id}' class='chart'></div>
              <script>
                (function (id, data) {{
                  window.__lfModernReport.renderLineChart(id, data, {y_name}, {x_name});
                  if (!data.clockDate) return;
                  var chart = window.echarts.getInstanceByDom(document.getElementById(id));
                  var midnight = Date.parse(data.clockDate + "T00:00:00Z");
                  var dateFormat = new Intl.DateTimeFormat("en-GB", {{
                    timeZone: "UTC", day: "2-digit", month: "2-digit", hour: "2-digit",
                    minute: "2-digit", second: "2-digit", hour12: true
                  }});
                  function label(seconds) {{
                    var time = midnight + Math.round(Number(seconds) + data.clockOffsetSeconds) * 1000;
                    return dateFormat.format(time).replace(",", "").toUpperCase();
                  }}
                  chart.setOption({{
                    xAxis: {{axisLabel: {{formatter: label, hideOverlap: true}},
                      axisPointer: {{label: {{formatter: function (p) {{ return label(p.value); }}}}}}}},
                    tooltip: {{formatter: function (points) {{
                      var point = points[0];
                      return label(point.value[0]) + "<br/>" + point.marker + point.seriesName + ": " + point.value[1];
                    }}}}
                  }});
                }})({chart_id_json}, {payload});
              </script>
            </div>
            """.format(
                title=escape(f"Buffer Health vs Time Graph for {self._report_client_name(hostname)}"),
                chart_id=chart_id,
                chart_id_json=json.dumps(chart_id),
                payload=json.dumps(payload),
                y_name=json.dumps("Buffer Health (Seconds)"),
                x_name=json.dumps(x_name))
        report.set_graph_image(chart_html)
        report.build_graph()

    def resolve_wifi_analysis_device_names(self, devices):
        """Resolve analyzed station ports to the configured YouTube client names."""
        station_to_hostname = {
            station: hostname for hostname, station in self.hostname_to_station_map.items()
        }
        resource_to_hostname = {
            ".".join(station.split(".")[:2]): hostname
            for station, hostname in station_to_hostname.items()
        }
        return [self._report_client_name(station_to_hostname.get(
            device, resource_to_hostname.get(".".join(device.split(".")[:2]), device)))
            for device in devices]

    def start_connectivity_monitoring(self, args):
        """Start requested connectivity monitoring once for this test."""
        wifi_analysis_requested = getattr(args, "wifi_analysis", False)
        if self.connectivity_started or not (args.enable_bg_ping or wifi_analysis_requested):
            return

        self.connectivity_started = True
        logger.info("Starting requested YouTube connectivity monitoring")
        if args.enable_bg_ping:
            try:
                self.background_ping = lf_interop_ping.Ping(
                    host=args.mgr, port=args.mgr_port,
                    target=args.bg_ping_target or args.upstream_port,
                    interval=args.bg_ping_interval,
                    sta_list=[], duration=0,
                    real=True, virtual=False,
                    debug=getattr(args, "debug", False))
                if not self.background_ping.start_background_ping(self.real_sta_list):
                    self.background_ping = None
            except (Exception, SystemExit) as error:
                logger.warning("Background ping could not be started: %s", error)
                self.background_ping = None
        if wifi_analysis_requested:
            self.start_wifi_analysis(
                host=args.mgr, port=args.mgr_port, device_list=self.real_sta_list)

    def stop_connectivity_monitoring(self):
        """Freeze the Wi-Fi window and stop ping before report/cleanup work."""
        if self.connectivity_end_time is not None:
            return
        self.connectivity_end_time = int(time.time() * 1000)
        if self.background_ping:
            try:
                self.background_ping.stop_background_ping()
            except (Exception, SystemExit) as error:
                logger.warning("Background ping could not be stopped cleanly: %s", error)

    def start_wifi_analysis(self, host, port, device_list):
        """Start live Wi-Fi message monitoring for the devices under test."""
        self.wifi_analysis = None
        self.wifi_analysis_stats = {}
        self.wifi_analysis_log = None
        self.wifi_analysis_monitoring = False
        if not device_list:
            return
        try:
            resource_ids = list(dict.fromkeys(
                ".".join(device.split(".")[:2]) for device in device_list))
            self.wifi_analysis = ClientAnalysis(
                host=host, port=port, device_list=resource_ids,
                debug=getattr(self, "debug", False))
            self.wifi_analysis.start_monitoring()
            self.wifi_analysis_monitoring = True
        except (Exception, SystemExit) as error:
            logger.warning("Wifi connectivity analysis could not be started: %s", error)
            self.wifi_analysis = None

    def stop_wifi_analysis(self):
        """Stop live Wi-Fi monitoring and retain its per-device statistics."""
        if not getattr(self, 'wifi_analysis_monitoring', False):
            return
        self.wifi_analysis_monitoring = False
        if self.wifi_analysis._monitor_file_name:
            self.wifi_analysis_log = os.path.join(
                "Wifi_Messages", self.wifi_analysis._monitor_file_name)
        try:
            self.wifi_analysis_stats = self.wifi_analysis.stop_monitoring()
        except (Exception, SystemExit) as error:
            logger.warning("Wifi connectivity analysis results could not be collected: %s", error)

    def _playback_stats_window(self):
        """Return the server-observed first/latest playback-stat arrival times."""
        with self.playback_stats_lock:
            start_time = self.playback_stats_start_time
            end_time = self.playback_stats_end_time
        if start_time is None or end_time is None or end_time < start_time:
            return None
        return start_time, end_time

    def _filtered_wifi_analysis(self, window):
        """Limit collected Wi-Fi messages and derived counts to the playback window."""
        stats = getattr(self, 'wifi_analysis_stats', None)
        analysis = getattr(self, 'wifi_analysis', None)
        messages = getattr(analysis, 'device_messages', None) if analysis else None
        if not stats or not messages:
            return stats, None

        start_ms, end_ms = (int(value * 1000) for value in window)
        filtered_messages = {}
        filtered_stats = {device: dict(values) for device, values in stats.items()}
        for device, categories in messages.items():
            filtered_messages[device] = {}
            for category, entries in categories.items():
                filtered_messages[device][category] = []
                for entry in entries:
                    try:
                        timestamp = int(entry.get("timestamp"))
                    except (TypeError, ValueError):
                        continue
                    if start_ms <= timestamp <= end_ms:
                        filtered_messages[device][category].append(entry)

            if device in filtered_stats:
                counts = {
                    category: len(entries)
                    for category, entries in filtered_messages[device].items()
                }
                filtered_stats[device].update(
                    analysis._finalize_device_counts(device, counts))
        return filtered_stats, filtered_messages

    def add_wifi_analysis_to_report(self, report, window):
        """Append Wi-Fi events measured during the playback-stat window."""
        wifi_stats, filtered_messages = self._filtered_wifi_analysis(window)
        wifi_analysis_log = getattr(self, 'wifi_analysis_log', None)
        if filtered_messages is not None:
            try:
                with open(os.path.join(report.path_date_time, "wifi_analysis_messages.json"),
                          "w", encoding="utf-8") as log_file:
                    json.dump(filtered_messages, log_file)
            except OSError as error:
                logger.warning("Filtered wifi analysis messages could not be saved: %s", error)
            try:
                csv_rows = [[message["timestamp"],
                             datetime.fromtimestamp(int(message["timestamp"]) / 1000).strftime("%Y-%m-%d %H:%M:%S.%f")[:-3],
                             port_name, event, message["text"]]
                            for port_name, events in filtered_messages.items()
                            for event, messages in events.items()
                            for message in messages]
                csv_rows.sort(key=lambda row: int(row[0]))
                with open(os.path.join(report.path_date_time, "wifi_analysis_messages.csv"),
                          "w", newline="", encoding="utf-8") as csv_file:
                    csv_writer = csv.writer(csv_file)
                    csv_writer.writerow(["Timestamp (ms)", "Date Time", "Client", "Event", "Message"])
                    csv_writer.writerows(csv_rows)
            except (OSError, ValueError, KeyError) as error:
                logger.warning("Filtered wifi analysis messages could not be saved as CSV: %s", error)
        elif wifi_analysis_log and os.path.exists(wifi_analysis_log):
            try:
                shutil.copy(wifi_analysis_log, os.path.join(
                    report.path_date_time, "wifi_analysis_messages.json"))
            except OSError as error:
                logger.warning("Wifi analysis messages could not be copied to the report folder: %s", error)
            wifi_analysis_csv = os.path.splitext(wifi_analysis_log)[0] + ".csv"
            if os.path.exists(wifi_analysis_csv):
                try:
                    shutil.copy(wifi_analysis_csv, os.path.join(
                        report.path_date_time, "wifi_analysis_messages.csv"))
                except OSError as error:
                    logger.warning("Wifi analysis messages CSV could not be copied to the report folder: %s", error)
        if not wifi_stats:
            return
        try:
            devices, connect_attempt, disconnected, scanning, association_rejection, connected, remarks, cx_time = \
                ClientAnalysis.stats_to_lists(wifi_stats)
            devices = self.resolve_wifi_analysis_device_names(devices)

            categories = ["Disconnected", "Scans", "Association Attempts", "Association Rejected", "Connected"]
            totals = [sum(disconnected), sum(scanning), sum(connect_attempt), sum(association_rejection), sum(connected)]
            # Red=Disconnected, Yellow=Scans, Orange=Association Attempts, Grey=Rejected, Green=Connected.
            colors = ['#e74c3c', '#f1c40f', '#e67e22', '#95a5a6', '#27ae60']

            report.set_obj_html(
                _obj_title="Client Connectivity Event Summary",
                _obj="This graph summarizes connection-related events observed between the first and latest "
                     "YouTube playback statistics received by the test. "
                     "These metrics provide insight into client stability and wireless connectivity performance.")
            report.build_objective()
            # One named+colored series per category (stacked, so still full bar width) instead of one combined series, so each category gets its own legend entry.
            data_set = [[value if i == series_index else 0 for i, value in enumerate(totals)]
                        for series_index in range(len(categories))]
            graph = lf_bar_graph(_data_set=data_set,
                                 _xaxis_name="",
                                 _yaxis_name="Count",
                                 _xaxis_categories=categories,
                                 _graph_image_name="wifi_connectivity_status",
                                 _label=categories,
                                 _graph_title="Client Connectivity Status",
                                 _title_size=16,
                                 _color_edge='black',
                                 _bar_width=0.5,
                                 _figsize=(10, 6),
                                 _legend_loc="best",
                                 _dpi=96,
                                 _show_bar_value=True,
                                 _enable_csv=True,
                                 _stacked=True,
                                 _color=colors,
                                 _color_name=colors)
            graph_png = graph.build_bar_graph()
            report.set_graph_image(graph_png)
            report.move_graph_image()
            report.set_csv_filename(f"{graph.graph_image_name}.csv")
            report.move_csv_file()
            report.build_graph()

            dataframe = pd.DataFrame({
                "Device": [self._report_client_name(name) for name in devices],
                "Association Attempts": connect_attempt,
                "Disconnected": disconnected,
                "Scanning": scanning,
                "Association Rejection": association_rejection,
                "Connected": connected,
            })
            report.set_table_title("Wifi Connectivity Analysis")
            report.build_table_title()
            report.set_table_dataframe(dataframe)
            report.build_table()
        except Exception as e:
            logger.warning("Wifi connectivity analysis could not be added to the report: %s", e)

    def _add_connectivity_report(self, report):
        """Add YouTube Wi-Fi analysis and the shared background-ping report."""
        window = self._playback_stats_window()
        if window is not None:
            self.add_wifi_analysis_to_report(report, window)
        ping = getattr(self, "background_ping", None)
        if ping:
            for device, stats in (getattr(ping, "bg_stats", None) or {}).items():
                ios_udid = self.ios_udid_map.get(".".join(device.split(".")[:2]))
                if ios_udid:
                    stats["name"] = self._report_client_name(ios_udid)
            ping.add_background_ping_to_report(
                report, csv_file=os.path.join(report.path_date_time, "client_connectivity_ping_statistics.csv"), date_axis=True)

    def _background_ping_results(self):
        """Return the finalized results collected by the shared ping helper."""
        ping = getattr(self, "background_ping", None)
        return (getattr(ping, "bg_stats", None) or {}) if ping else {}

    def _background_ping_loss(self, hostname, results=None):
        """Return valid packet loss for a client, or ``None`` when unavailable."""
        results = self._background_ping_results() if results is None else results
        station = self.hostname_to_station_map.get(hostname)
        row = results.get(station, {})
        sent = pd.to_numeric(row.get("sent"), errors="coerce")
        received = pd.to_numeric(row.get("recv"), errors="coerce")
        if pd.notna(sent) and pd.notna(received) and sent > 0 and 0 <= received <= sent:
            return 100 * (sent - received) / sent
        return None

    def _add_ios_notes_to_report(self, report, metrics):
        """Add only the notes that apply to the iOS devices in this report."""
        items = [metrics[name] for name, os_type in zip(self.real_sta_hostname, self.real_sta_os_types)
                 if os_type == 'ios' and metrics.get(name)]
        notes = []
        if any(pd.notna(item["avg_buffer"]) for item in items):
            notes.append("Buffer health on iOS is YouTube's Readahead value.")
        buffer_text = self._ios_unavailable_text(metrics, "Buffer health", lambda item: pd.notna(item["avg_buffer"]))
        if buffer_text:
            notes.append(buffer_text)
        if self.resolution and self.resolution.lower() != 'auto':
            names = [escape(self._report_client_name(name))
                     for name, os_type in zip(self.real_sta_hostname, self.real_sta_os_types)
                     if os_type == 'ios' and metrics.get(name) and metrics[name]["resolutions"]
                     and self.resolution.lower() not in metrics[name]["resolutions"]]
            if names:
                notes.append(f"The video did not play in the requested resolution ({escape(self.resolution)}) on iOS: "
                             f"{', '.join(names)}.")
        if any(item["score"] is not None for item in items):
            notes.append("iOS scores do not use all the metrics used for other platforms, so they are not directly "
                         "comparable.")
        if notes:
            report.set_custom_html("<h3>iOS Notes:</h3><ul>" + "".join(f"<li>{note}</li>" for note in notes) + "</ul>")
            report.build_custom()
            report.set_custom_html("")

    def _build_configuration_card(self, report, configuration):
        items = []
        for label, value in configuration.items():
            if label in {"Configured Devices", "Number of Devices", "No of Devices :"}:
                continue
            if isinstance(value, (list, tuple)):
                value = ", ".join(str(part) for part in value)
            items.append({"label": escape(str(label)), "value": escape(str(value))})
        report.build_info_card(title="Test Configuration", items=items)
        platforms = {"android": "Android", "windows": "Windows", "linux": "Linux",
                     "macos": "macOS", "ios": "iOS"}
        report.build_device_summary_card([
            {"name": escape(str(self._report_client_name(name))),
             "platform": platforms.get(str(platform).lower(), str(platform))}
            for name, platform in zip(self.real_sta_hostname, self.real_sta_os_types)
        ])

    @staticmethod
    def _add_youtube_report_style(report):
        report.set_custom_html("""<style>
            .table-wrap { width: 100%; box-shadow: var(--shadow); }
            .youtube-observations { width: 100%; table-layout: fixed; }
            .youtube-observations th:nth-child(1) { width: 23%; }
            .youtube-observations th:nth-child(2) { width: 60%; }
            .youtube-observations th:nth-child(3) { width: 17%; }
            table.data-table.youtube-observations td { overflow-wrap: anywhere; text-align: left; }
            .info-item-value { overflow-wrap: anywhere; }
            .youtube-results-heading {
                margin: 24px 0 12px; padding-bottom: 8px;
                font-size: 24px; font-weight: 700;
                border-bottom: 1px solid #dbe2ea;
                break-after: avoid; page-break-after: avoid;
            }
            .youtube-results-heading + .info-card { margin-top: 0; padding-top: 8px; }
        </style>""")
        report.build_custom()
        report.set_custom_html("")

    def create_report(self, data=None, ui_report_dir=None, iot_summary=None):
        ui_report_dir = ui_report_dir or self.ui_report_dir

        if self.do_webUI:
            self.report = lf_report(_output_pdf='youtube_streaming.pdf',
                                    _output_html='youtube_streaming.html',
                                    _results_dir_name="youtube_streaming_report",
                                    _path=ui_report_dir)
        else:
            self.report = lf_report(_output_pdf='youtube_streaming.pdf',
                                    _output_html='youtube_streaming.html',
                                    _results_dir_name="youtube_streaming_report",
                                    _path='')
        self.report_path = self.report.path
        self.report_path_date_time = self.report.path_date_time

        # setting report title
        client_label = "Mixed Real and Virtual" if self.mixed else ("Virtual" if self.virtual else "Real")
        self.report.set_title(
            'LANforge Interop<br>YouTube Streaming Test Including IoT Devices'
            if iot_summary else
            'LANforge Interop<br>YouTube Streaming Test<br>'
            f'<span style="font-size:0.55em;">({client_label} Client Performance Validation)</span>')
        self.report.build_banner()
        self._add_youtube_report_style(self.report)
        # objective and description
        if iot_summary:
            self.report.set_obj_html(
                _obj_title='Test Overview',
                _obj=(
                    "The Candela YouTube Streaming Test Including IoT Devices is designed to evaluate an Access Point's "
                    "performance and stability when handling both Real clients (Windows, Linux, MacBook, Android, iOS) and IoT "
                    "devices (controlled via Home Assistant). "
                    "For Real clients, the test simulates real-world streaming scenarios by playing YouTube videos and "
                    "collecting key statistics such as video resolution, buffer health, total frames, and dropped frames to "
                    "validate smooth playback across multiple devices and operating systems. "
                    "For IoT clients, the test concurrently executes device-specific actions (e.g., camera streaming, switch "
                    "toggling, lock/unlock) and monitors success rate, latency, and failure rate. The goal is to ensure that "
                    "the AP can sustain high-quality YouTube streaming performance for Real clients while reliably supporting "
                    "IoT device operations with consistent responsiveness and control."
                )
            )
        elif self.do_roaming:
            self.report.set_obj_html(
                _obj_title='Test Overview',
                _obj=(
                    "The Candela YouTube Streaming Test with Roaming evaluates an Access Point's ability to "
                    "deliver consistent video playback quality and maintain seamless client connectivity "
                    "during roaming. Real client devices continuously stream YouTube video while moving "
                    "between the coverage areas of multiple APs. The test measures video resolution, buffer "
                    "health, dropped frames, and RSSI to verify that the APs provide uninterrupted service and "
                    "smooth handoffs throughout the test. An optimally performing AP deployment should enable "
                    "clients to roam seamlessly between APs with minimal latency and negligible impact on "
                    "playback quality."
                )
            )
        else:
            self.report.set_obj_html(
                _obj_title='Test Overview',
                _obj=(
                    "The objective is to conduct an automated YouTube streaming test across "
                    + ("real devices and LANforge virtual stations " if self.mixed else
                       "LANforge virtual stations " if self.virtual else
                       "real devices, including iOS devices, " if self.ios else "multiple Android devices and laptops ") +
                    "to gather streaming performance statistics. The test will collect key metrics related to video playback "
                    "behavior, quality, buffering, and stability. Additionally, automated graphs will be generated using the collected data."
                )
            )
        self.report.build_objective()

        if self.config:

            # Test setup info
            test_setup_info = {
                'Test Name': 'YouTube Streaming Test',
                'Duration (in Minutes)': self.duration,
                'Resolution': self.resolution,
                'Configured Devices': self.hostname_os_combination,
                'No of Devices :': f' Total({len(self.real_sta_os_types)}) : W({self.windows}),L({self.linux}),M({self.mac}),A({self.android}),iOS({self.ios})',
                "Video URL": self.url,
                "SSID": self.ssid,
                "Security": self.security,

            }

        elif len(self.selected_groups) > 0 and len(self.selected_profiles) > 0:
            gp_pairs = zip(self.selected_groups, self.selected_profiles)
            gp_map = ", ".join(f"{group} -> {profile}" for group, profile in gp_pairs)

            # Test setup info
            test_setup_info = {
                'Test Name': 'YouTube Streaming Test',
                'Duration (in Minutes)': self.duration,
                'Resolution': self.resolution,
                "Configuration": gp_map,
                'Configured Devices': self.hostname_os_combination,
                'No of Devices :': f' Total({len(self.real_sta_os_types)}) : W({self.windows}),L({self.linux}),M({self.mac}),A({self.android}),iOS({self.ios})',
                "Video URL": self.url,

            }
        else:
            # Test setup info
            test_setup_info = {
                'Test Name': 'YouTube Streaming Test',
                'Duration (in Minutes)': self.duration,
                'Resolution': self.resolution,
                'Configured Devices': self.hostname_os_combination,
                'No of Devices :': f' Total({len(self.real_sta_os_types)}) : W({self.windows}),L({self.linux}),M({self.mac}),A({self.android}),iOS({self.ios})',
                "Video URL": self.url,

            }
        if iot_summary:
            test_setup_info['Test Name'] = 'YouTube Streaming Test with IoT Devices'
            test_setup_info = with_iot_params_in_table(test_setup_info, iot_summary)
        if not self.is_continuous_run:
            total_seconds = int(float(self.duration) * 60)
            test_setup_info['Traffic Duration (hh:mm:ss)'] = (
                f"{total_seconds // 3600:02d}:{total_seconds % 3600 // 60:02d}:{total_seconds % 60:02d}")
        test_setup_info['Video Resolution'] = test_setup_info.pop('Resolution')
        test_setup_info['Number of Devices'] = test_setup_info.pop('No of Devices :')
        if self.has_virtual_clients:
            test_setup_info['Number of Devices'] = (
                f"Total({len(self.real_sta_hostname)}) : Real({len(self.real_sta_list)}), Virtual({len(self.sta_list)})"
            )
            test_setup_info['Video Resolution'] = (
                f"Real: {self.resolution}; Virtual: Automatic (LANforge L4)" if self.mixed else
                "Automatic (LANforge L4)"
            )
            if not self.use_existing_sta_list:
                test_setup_info["Virtual Station SSID"], test_setup_info["Virtual Station Security"], _ = self.virtual_network
        test_setup_info.pop('Duration (in Minutes)', None)
        if self.is_continuous_run:
            test_setup_info['Robot IP'] = self.robo_ip
            test_setup_info['Coordinates'] = self.coordinates_list
            test_setup_info['Total Cycles'] = self.cycles

        metrics = self._youtube_report_metrics()
        measured = [(name, item) for name, item in metrics.items() if item]
        scored = [(name, item) for name, item in measured if item["score"] is not None]
        average_score = sum(item["score"] for _, item in scored) / len(scored) if scored else None
        average_text = f"{average_score:.2f}%" if average_score is not None else "Unavailable"
        # Rate the same scored clients used in the average, even if others lack data.
        overall_rating = (self._overall_score_rating(average_score)
                          if scored else "Incomplete data")
        rating_html = self._rating_html(overall_rating)
        self.report.build_info_card(title="Overall Test Verdict", items=[
            {"label": "Total Devices Configured", "value": len(self.real_sta_hostname)},
            {"label": "Devices with Streaming Data", "value": len(measured)},
            {"label": "Devices with Complete Scoring Data", "value": len(scored)},
            {"label": "Average YouTube Streaming Score (Scored Devices)", "value": average_text},
            {"label": "Overall Rating", "value": rating_html},
        ])
        findings = self._test_summary_findings(metrics)
        self.report.set_obj_html(_obj_title="Key Findings", _obj="<ul>" + "".join(
            f"<li>{escape(finding)}</li>" for finding in findings) + "</ul>")
        self.report.build_objective()

        if self.is_continuous_run and self.robo_coordinates.has_valid_coordinates():
            self.add_robo_coordinates_images_to_report(self.report)
        if self.do_roaming and self.roaming_bssids:
            self.report.set_table_title("Roaming APs / BSSIDs")
            self.report.build_table_title()
            nodes, node_bands, ap_bssids = [], [], []
            for node, band_map in self.roaming_bssids.items():
                for band, bssid in band_map.items():
                    nodes.append(node)
                    node_bands.append(band.upper())
                    ap_bssids.append(bssid)
            self.report.set_table_dataframe(pd.DataFrame({
                'AP / Node': nodes,
                'Band': node_bands,
                'BSSID': ap_bssids,
            }))
            self.report.build_table()

        self.report.set_custom_html('<h2 class="youtube-results-heading">Test Results</h2>')
        self.report.build_custom()
        self.report.set_custom_html("")
        drop_text = ("The graph below illustrates the percentage of dropped video frames observed for each wireless "
                     "device during the test. The X-axis represents the dropped frame percentage, while the Y-axis lists "
                     "the individual wireless client devices.")
        ios_text = self._ios_unavailable_text(
            metrics, "Dropped frames (%)", lambda item: item["drop_percent"] is not None)
        if ios_text:
            has_graph = any(item["drop_percent"] is not None for _, item in measured)
            drop_text = f"{drop_text} {ios_text}" if has_graph else ios_text
        self.report.set_obj_html(_obj_title="Dropped Frames per Device (%)", _obj=drop_text)
        self.report.build_objective()
        self._build_dropped_frames_percentage_graph(self.report, metrics)

        self._build_resolution_distribution_graph(self.report, metrics)

        table_rows = []
        observation_rows = []
        for index, hostname in enumerate(self.real_sta_hostname):
            item = metrics.get(hostname)
            mac = self.mac_list[index] if index < len(self.mac_list) else "NA"
            ssid = self.ssid_list[index] if index < len(self.ssid_list) else "NA"
            rssi = self.rssi_list[index] if index < len(self.rssi_list) else "NA"
            rssi = re.sub(r"\s*dBm\s*$", "", str(rssi), flags=re.IGNORECASE)
            if not item:
                table_rows.append({"Device Name": hostname, "MAC": mac, "SSID": ssid, "RSSI (dBm)": rssi,
                                   "Avg Buffer Health (s)": "Unavailable", "Dropped Frames (%)": "Unavailable",
                                   "Avg Network Activity (KB)": "Unavailable", "Score": "Unavailable",
                                   "Rating": "No streaming data"})
                observation_rows.append({"Device Name": hostname, "Rating": "No streaming data",
                                         "Observations": "No valid streaming samples were collected; inspect the client log."})
                continue
            is_ios = self.real_sta_os_types[index].lower() == "ios"
            unavailable = "Not available" if is_ios else "Unavailable"
            network = item["network_activity"] if item["network_activity"] is not None else (
                "Not applicable" if self.real_sta_os_types[index].lower() == "android" else unavailable)
            table_rows.append({
                "Device Name": hostname, "MAC": mac, "SSID": ssid, "RSSI (dBm)": rssi,
                "Avg Buffer Health (s)": unavailable if is_ios and pd.isna(item["avg_buffer"]) else item["avg_buffer"],
                "Dropped Frames (%)": item["drop_percent"] if item["drop_percent"] is not None else unavailable,
                "Avg Network Activity (KB)": network,
                "Score": item["score"] if item["score"] is not None else "Unavailable", "Rating": item["rating"],
            })
            observations = self._client_observations(hostname, item, rssi)
            observation_rows.append({
                "Device Name": hostname, "Rating": item["rating"],
                "Observations": "<br>\u2022 " + "<br>\u2022 ".join(escape(text) for text in observations),
            })

        if table_rows and self.selected_groups and self.selected_profiles:
            groups_devices_map = self.config_obj.get_groups_devices(
                data=self.selected_groups, groupdevmap=True)
            for group in self.selected_groups:
                group_rows = [row for row in table_rows
                              if row["Device Name"] in groups_devices_map.get(group, [])]
                if group_rows:
                    self.report.set_table_title(
                        f"Per-client Streaming Performance Metrics and Ratings - {group}")
                    self.report.build_table_title()
                    self._build_client_metrics_table(group_rows)
            virtual_rows = [row for row in table_rows if row["Device Name"] in self.virtual_stations_by_name]
            if virtual_rows:
                self.report.set_table_title("Per-client Streaming Performance Metrics and Ratings - Virtual Clients")
                self.report.build_table_title()
                self._build_client_metrics_table(virtual_rows)
        elif table_rows:
            self.report.set_table_title("Per-client Streaming Performance Metrics and Ratings")
            self.report.build_table_title()
            self._build_client_metrics_table(table_rows)
        self.report.set_table_title("Per-client Observations")
        self.report.build_table_title()
        if observation_rows:
            observations_frame = pd.DataFrame(
                observation_rows, columns=["Device Name", "Observations", "Rating"])
            observations_frame["Device Name"] = observations_frame["Device Name"].map(
                lambda name: escape(str(self._report_client_name(name))))
            observations_frame["Rating"] = observations_frame["Rating"].map(self._rating_html)
            observations_html = observations_frame.to_html(
                index=False, escape=False, justify="center", classes="data-table youtube-observations")
            self.report.set_custom_html("<div class='table-wrap'>" + observations_html + "</div>")
            self.report.build_custom()
            self.report.set_custom_html("")

        if self.ios:
            self._add_ios_notes_to_report(self.report, metrics)

        # Match the report specification: connectivity analysis precedes the
        # per-client buffer-health timelines.
        if not self.is_continuous_run:
            self._add_connectivity_report(self.report)

        for file_path in self.devices_list:
            self.move_files(file_path, self.report_path_date_time)

        original_dir = os.getcwd()

        csv_files = [f for f in os.listdir(self.report_path_date_time) if f.endswith('_youtube_stats_report.csv')]
        os.chdir(self.report_path_date_time)

        for file_name in csv_files:
            data = pd.read_csv(file_name)
            report_device_name = file_name.removesuffix('_youtube_stats_report.csv')
            if "Instance Name" in data.columns and not data.empty:
                instance_names = data["Instance Name"].dropna().astype(str)
                if not instance_names.empty:
                    report_device_name = instance_names.iloc[0]
            if (self.scoring and file_name.endswith("_youtube_stats_report.csv")
                    and metrics.get(report_device_name)
                    and metrics[report_device_name]["score"] is not None):
                device_name = report_device_name
                if device_name not in self.real_sta_hostname:
                    device_name = file_name.split('_youtube_stats_report.csv')[0]

                if device_name in self.real_sta_hostname:
                    os_type = self.real_sta_os_types[
                        self.real_sta_hostname.index(device_name)
                    ]

                    score_data = self.calculate_device_score(
                        data,
                        os_type=os_type
                    )

                    weights = score_data["weights"]

                    rows = [
                        [
                            "Average Connection Speed",
                            score_data["avg_speed"],
                            score_data["speed_score"],
                            round(weights["speed"], 2),
                            round(score_data["speed_score"] * weights["speed"], 2),
                        ],
                        [
                            "Average Buffer Health",
                            score_data["avg_buffer"],
                            score_data["buffer_score"],
                            round(weights["buffer"], 2),
                            round(score_data["buffer_score"] * weights["buffer"], 2),
                        ],
                        [
                            "Dropped Frame %",
                            score_data["drop_percent"],
                            score_data["drop_score"],
                            round(weights["drop"], 2),
                            round(score_data["drop_score"] * weights["drop"], 2),
                        ],
                        [
                            "Resolution Stability %",
                            score_data["stability_percent"],
                            score_data["resolution_score"],
                            round(weights["resolution"], 2),
                            round(score_data["resolution_score"] * weights["resolution"], 2),
                        ],
                        [
                            "Protocol",
                            5,
                            score_data["protocol_score"],
                            round(weights["protocol"], 2),
                            round(score_data["protocol_score"] * weights["protocol"], 2),
                        ],
                    ]

                    if score_data["network_score"] is not None:
                        rows.append(
                            [
                                "Network Activity (Fluctuation %)",
                                score_data["fluctuation"],
                                score_data["network_score"],
                                round(weights["network"], 2),
                                round(
                                    score_data["network_score"] * weights["network"],
                                    2
                                ),
                            ]
                        )

                    score_df = pd.DataFrame(
                        rows,
                        columns=[
                            "Metric",
                            "Achieved Value",
                            "Calculated Score",
                            "Weightage",
                            "Weighted Score",
                        ],
                    )

                    score_df.loc[len(score_df)] = [
                        "Overall Weighted Score",
                        "",
                        "",
                        "",
                        score_data["overall_score"],
                    ]

                    score_df.to_csv(
                        f"{file_name.split('.')[0]}_score.csv",
                        index=False
                    )
                else:
                    logging.warning(
                        f"Skipping scoring for {file_name}: device not found in configured hostnames"
                    )
            timestamps = self._elapsed_seconds(data['TimeStamp'])
            buffer_health = pd.to_numeric(data['BufferHealth'], errors='coerce')
            valid_samples = buffer_health.notna() & timestamps.notna()
            timestamps = timestamps[valid_samples]
            buffer_health = buffer_health[valid_samples]
            if buffer_health.empty:
                logging.warning("No valid buffer-health samples found in %s", file_name)
                continue

            self._build_buffer_health_graph(
                self.report, self._report_client_name(report_device_name), timestamps, buffer_health,
                clock_times=data['TimeStamp'])

        os.chdir(original_dir)
        if iot_summary:
            add_iot_report_section(self.report, iot_summary)

        if self.do_bandsteering:
            self.add_bandsteering_report_section(report=self.report)
        if self.do_roaming:
            self.get_roaming_stats(report=self.report)
        if self.is_continuous_run and self.cycle_log:
            self.report.set_table_title("{} Cycle Summary".format("Roaming" if self.do_roaming else "Band Steering"))
            self.report.build_table_title()
            self.report.set_custom_html("<p>Total Cycles Completed: {} of {}</p>".format(len(self.cycle_log), self.cycles))
            self.report.build_custom()
            cycle_numbers, start_times, end_times, time_taken = [], [], [], []
            for cycle_num, start, end in self.cycle_log:
                cycle_numbers.append(cycle_num)
                start_times.append(start.strftime("%d/%m %I:%M:%S %p"))
                end_times.append(end.strftime("%d/%m %I:%M:%S %p"))
                total_seconds = int((end - start).total_seconds())
                minutes, seconds = divmod(total_seconds, 60)
                time_taken.append("{} min {:02d} sec".format(minutes, seconds))
            self.report.set_table_dataframe(pd.DataFrame({
                "Iteration": cycle_numbers,
                "Start Time": start_times,
                "End Time": end_times,
                "Time Taken": time_taken,
            }))
            self.report.build_table()
        if self.do_robo and self.is_continuous_run and len(self.robo_obj.charging_timestamps) != 0:
            self.report.set_obj_html(_obj_title="Charging Timestamps", _obj="")
            self.report.build_objective()
            df = pd.DataFrame(
                self.robo_obj.charging_timestamps,
                columns=[
                    "charge_dock_arrival_timestamp",
                    "charging_completion_timestamp"
                ]
            )
            df.insert(0, "S.No", range(1, len(df) + 1))
            self.report.set_table_dataframe(df)
            self.report.build_table()
        if self.is_continuous_run and self.per_client_graphs:
            band_categories = ["2.4 GHz", "5 GHz", "6 GHz"]
            band_key_to_index = {'2': 0, '5': 1, '6': 2}
            report_dir = self.report_path_date_time
            csv_files = glob.glob(os.path.join(report_dir, "*_youtube_stats_report.csv")) if report_dir else []
            for csv_file_path in csv_files:
                try:
                    client_df = pd.read_csv(csv_file_path)
                except Exception as e:
                    logging.error(f"Unable to read CSV {csv_file_path}: {e}", exc_info=True)
                    continue
                required_cols = {"TimeStamp", "BSSID", "Channel", "RSSI"}
                if not required_cols.issubset(client_df.columns) or client_df.empty:
                    continue
                device_name = os.path.basename(csv_file_path).split("_youtube_stats_report")[0]
                display_name = escape(self._report_client_name(device_name))

                client_timestamps = client_df["TimeStamp"].values.tolist()
                client_channel = [int(channel) if pd.notna(channel) and channel > 0 else None
                                  for channel in pd.to_numeric(client_df["Channel"], errors='coerce')]
                client_bssid = client_df["BSSID"].values.tolist()
                client_rssi = [rssi if pd.notna(rssi) else None for rssi in pd.to_numeric(client_df["RSSI"], errors='coerce')]

                def band_index(bssid, channel, band_key_to_index=band_key_to_index):
                    if self.do_roaming:
                        band_key = self.bssid_to_band.get(str(bssid).strip().lower())
                        digits = ''.join(ch for ch in (band_key or '') if ch.isdigit())
                        if digits in band_key_to_index:
                            return band_key_to_index[digits]
                    if channel is None:
                        return None
                    return 0 if channel <= 14 else 1

                client_band = [band_index(bssid, channel) for bssid, channel in zip(client_bssid, client_channel)]

                self.report.set_obj_html(
                    _obj_title=f"Real Time Band - {display_name}",
                    _obj=f"The graph below illustrates the Wi-Fi band {display_name} was connected to "
                         f"throughout the test. The X-axis represents time, while the Y-axis "
                         f"indicates the band (2.4 GHz, 5 GHz, or 6 GHz).")
                self.report.build_objective()
                graph_png = lf_line_graph(
                    _data_set=[client_band],
                    _xaxis_name="Time",
                    _yaxis_name="Band",
                    _xaxis_categories=client_timestamps,
                    _yaxis_categories=band_categories,
                    _label=["Band"],
                    _graph_image_name=f"youtube_line_graph_band_{device_name}",
                ).build_line_graph()
                self.report.set_graph_image(graph_png)
                self.report.move_graph_image()
                self.report.build_graph()

                self.report.set_obj_html(
                    _obj_title=f"Real Time WiFi Channel - {display_name}",
                    _obj=f"The graph below illustrates the Wi-Fi channel {display_name} was connected to "
                         f"throughout the test. The X-axis represents time, while the Y-axis "
                         f"indicates the channel number.")
                self.report.build_objective()
                graph_png = lf_line_graph(
                    _data_set=[client_channel],
                    _xaxis_name="Time",
                    _yaxis_name="WiFi Channel",
                    _xaxis_categories=client_timestamps,
                    _label=["Channel"],
                    _graph_image_name=f"youtube_line_graph_channel_{device_name}",
                ).build_line_graph()
                self.report.set_graph_image(graph_png)
                self.report.move_graph_image()
                self.report.build_graph()

                self.report.set_obj_html(
                    _obj_title=f"Real Time RSSI - {display_name}",
                    _obj=f"The graph below illustrates the received signal strength (RSSI) of "
                         f"{display_name} throughout the test. "
                         f"The X-axis represents time, while the Y-axis indicates the signal "
                         f"strength in dBm.")
                self.report.build_objective()
                graph_png = lf_line_graph(
                    _data_set=[client_rssi],
                    _xaxis_name="Time",
                    _yaxis_name="RSSI (dBm)",
                    _xaxis_categories=client_timestamps,
                    _label=["RSSI"],
                    _graph_image_name=f"youtube_line_graph_rssi_{device_name}",
                ).build_line_graph()
                self.report.set_graph_image(graph_png)
                self.report.move_graph_image()
                self.report.build_graph()
        if self.is_continuous_run:
            self._add_connectivity_report(self.report)

        # Keep configuration last, matching the approved report sequence.
        self._build_configuration_card(self.report, test_setup_info)

        # Closing
        self.report.build_footer()
        self.report.write_html()
        self.report.write_pdf(_page_width="420mm", _page_height="420mm")

    def json_get_with_retry(self, url, wait_time=40, poll_interval=5):
        """
        Calls self.json_get(url), retrying every poll_interval seconds for up
        to wait_time seconds if LANforge returns no response. Aborts the test
        if it still hasn't responded once wait_time has elapsed.
        """
        start_time = time.time()
        response = self.json_get(url)
        while response is None and (time.time() - start_time) < wait_time:
            logger.warning(f"GET {url} returned no response from LANforge; retrying...")
            time.sleep(poll_interval)
            response = self.json_get(url)

        if response is None:
            logger.error(
                f"GET {url} returned no response from LANforge after waiting "
                f"{wait_time} seconds. Aborting test."
            )
            exit(1)

        return response

    def write_endpoint_status_csv(self, csv_file, endpoint_name, status,
                                  api_response=None):
        """Append an endpoint status change to the monitoring CSV."""
        file_exists = os.path.isfile(csv_file) and os.path.getsize(csv_file) > 0
        with open(csv_file, mode="a", newline="") as csv_handle:
            writer = csv.writer(csv_handle)
            if not file_exists:
                writer.writerow([
                    "timestamp", "endpoint_name", "status", "api_response"
                ])
            writer.writerow([
                datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                endpoint_name,
                status,
                json.dumps(api_response, default=str, sort_keys=True),
            ])

    def monitor_endpoint_status_changes(self, wait_time=40, poll_interval=5):
        """
        Record endpoint status changes.  If every endpoint disappears, retry
        for ``wait_time`` seconds and then unwind to report generation.
        """
        current_path = self.ui_report_dir if self.do_webUI else os.path.dirname(os.path.abspath(__file__))
        csv_file = os.path.join(current_path, "endpoint_status_changes.csv")
        if csv_file not in self.devices_list:
            self.devices_list.append(csv_file)
        created_endp = self.generic_endps_profile.created_endp
        if self.ios and not created_endp:
            return True  # only iOS devices are selected, they do not use endpoints
        start_time = time.time()
        while True:
            if self.stop_signal:
                logger.info(
                    "WebUI stop requested while waiting for endpoint data; "
                    "unwinding directly to report generation."
                )
                raise WebUIStopRequested

            endpoint_data = {}
            endpoint_responses = {}
            for gen_endp in created_endp:
                if self.stop_signal:
                    logger.info(
                        "WebUI stop requested during endpoint polling; "
                        "unwinding directly to report generation."
                    )
                    raise WebUIStopRequested
                generic_endpoint = self.json_get(f"/generic/{gen_endp}")
                endpoint_responses[gen_endp] = generic_endpoint
                if generic_endpoint and "endpoint" in generic_endpoint:
                    endpoint_data[gen_endp] = generic_endpoint

            newly_missing = [
                gen_endp for gen_endp in created_endp
                if gen_endp not in endpoint_data
                and self.endpoint_last_status.get(gen_endp) != "MISSING"
            ]
            missing_url = f"/generic/{','.join(sorted(set(created_endp)))}"
            present_keys = []
            if newly_missing:
                try:
                    combined_response = self.json_get(missing_url)
                    if combined_response and "endpoints" in combined_response:
                        present_keys = [
                            name for endpoint in combined_response["endpoints"]
                            for name in endpoint
                        ]
                    elif combined_response and "endpoint" in combined_response:
                        present_keys = list(endpoint_data)
                except Exception:
                    logger.exception(
                        "Unable to retrieve combined endpoint status from %s",
                        missing_url,
                    )

            for gen_endp in created_endp:
                generic_endpoint = endpoint_data.get(gen_endp)
                current_status = (
                    generic_endpoint["endpoint"].get("status", "")
                    if generic_endpoint else "MISSING"
                )
                if self.endpoint_last_status.get(gen_endp) != current_status:
                    if current_status == "MISSING":
                        logger.info(
                            "Endpoint '%s' is unavailable (endpoint_present=False). "
                            "It may have been deleted, may not have been created, "
                            "or may be temporarily disconnected. Continuing to "
                            "monitor it.\nURL: %s\nEndpoint keys present: %s",
                            gen_endp,
                            missing_url,
                            present_keys,
                        )
                    else:
                        logger.info(
                            "Endpoint %s status changed to: %s",
                            gen_endp,
                            current_status,
                        )
                    self.write_endpoint_status_csv(
                        csv_file,
                        gen_endp,
                        current_status,
                        (present_keys if current_status == "MISSING" else
                         endpoint_responses.get(gen_endp)),
                    )
                    self.endpoint_last_status[gen_endp] = current_status

            if endpoint_data:
                return True

            missing_for = time.time() - start_time
            if missing_for >= wait_time:
                logger.error(
                    "All %s generic endpoint(s) have been unreachable for %.0fs "
                    "(limit %ss) - stopping the test.",
                    len(created_endp),
                    missing_for,
                    wait_time,
                )
                self.write_endpoint_status_csv(
                    csv_file,
                    "ALL",
                    "ALL_ENDPOINTS_UNREACHABLE",
                    endpoint_responses,
                )
                raise AllEndpointsUnreachable(
                    f"All generic endpoints were unreachable for {wait_time} seconds"
                )

            logger.warning(
                "All %s generic endpoint(s) are unreachable - retrying... "
                "%.0fs/%ss before giving up and stopping the test.",
                len(created_endp),
                missing_for,
                wait_time,
            )
            # Sleep in short intervals so a WebUI stop is acted on promptly,
            # even while this method is in its missing-endpoint retry window.
            retry_deadline = time.monotonic() + poll_interval
            while time.monotonic() < retry_deadline:
                if self.stop_signal:
                    logger.info(
                        "WebUI stop requested while waiting for endpoint data; "
                        "unwinding directly to report generation."
                    )
                    raise WebUIStopRequested
                remaining = retry_deadline - time.monotonic()
                if remaining <= 0:
                    break
                time.sleep(min(0.25, remaining))

    def check_gen_cx(self, stall_timeout=300):
        """Check whether all generic endpoints have reached an idle state.
        Treat unresponsive or stalled endpoints as resolved after stall_timeout.
        """
        if not hasattr(self, "_gen_cx_stall_since"):
            self._gen_cx_stall_since = {}
        if not hasattr(self, "_gen_cx_timed_out"):
            self._gen_cx_timed_out = set()

        idle_statuses = {"Stopped", "WAITING", "NO-CX", "PHANTOM", "FTM_WAIT"}
        now = time.monotonic()
        ready = True

        try:
            for gen_endp in set(self.generic_endps_profile.created_endp):
                generic_endpoint = self.json_get(f"/generic/{gen_endp}")

                if not generic_endpoint or "endpoint" not in generic_endpoint:
                    endp_status = None
                else:
                    endp_status = generic_endpoint["endpoint"].get("status", "")

                if endp_status in idle_statuses:
                    self._gen_cx_stall_since.pop(gen_endp, None)
                    self._gen_cx_timed_out.discard(gen_endp)
                    continue

                if gen_endp in self._gen_cx_timed_out:
                    continue

                stall_start = self._gen_cx_stall_since.setdefault(gen_endp, now)
                stalled_for = now - stall_start
                if stalled_for >= stall_timeout:
                    logger.warning(
                        "Endpoint %s remained unresolved with status %r for %.0f "
                        "seconds (limit: %s); continuing without waiting for it",
                        gen_endp,
                        endp_status,
                        stalled_for,
                        stall_timeout,
                    )
                    self._gen_cx_timed_out.add(gen_endp)
                    continue

                ready = False

            return ready
        except Exception:
            logger.exception("Error while checking generic endpoint status")
            return False

    def change_port_to_ip(self, upstream_port):
        """
        Convert a given port name to its corresponding IP address if it's not already an IP.

        This function checks whether the provided `upstream_port` is a valid IPv4 address.
        If it's not, it attempts to extract the IP address of the port by resolving it
        via the internal `name_to_eid()` method and then querying the IP using `json_get()`.

        Args:
            upstream_port (str): The name or IP of the upstream port. This could be a
            LANforge port name like '1.1.eth1' or an IP address.

        Returns:
            str: The resolved IP address if the port name was converted successfully,
            otherwise returns the original input if it was already an IP or
            if resolution fails.

        Logs:
            - A warning if the port is not Ethernet or IP resolution fails.
            - Info logs for the resolved or passed IP.

        """
        if upstream_port.count('.') != 3:
            target_port_list = self.name_to_eid(upstream_port)
            shelf, resource, port, _ = target_port_list
            response = self.json_get_with_retry(f'/port/{shelf}/{resource}/{port}?fields=ip')
            try:
                target_port_ip = response['interface']['ip']
                upstream_port = target_port_ip
            except KeyError as e:
                logger.error(
                    "/port/%s/%s/%s/?fields=ip response is not in the expected format, missing key %s. "
                    "Data received:\n%s",
                    shelf,
                    resource,
                    port,
                    e,
                    json.dumps(response, indent=2, default=str),
                )
                exit(1)
            except Exception as e:
                logging.warning(f'Could not resolve IP for port {upstream_port}: {e}. Proceeding with the given upstream_port {upstream_port}.')
                logging.warning(f'The upstream port is not an ethernet port. Proceeding with the given upstream_port {upstream_port}.')
            logging.info(f"Upstream port IP {upstream_port}")
        else:
            logging.info(f"Upstream port IP {upstream_port}")

        self.upstream_port = upstream_port

        return upstream_port

    def filter_ios_devices(self, device_list):
        """
        Filters out iOS devices that cannot be tested, and records the UDID of those that can.

        iOS devices are kept only if enable_ios is set and they are connected to LANforge over USB.

        This method accepts a list or comma-separated string of device identifiers and removes
        devices identified as iOS (Apple) based on their hardware version, app ID, and kernel info
        fetched via the `/resource/{shelf}/{resource}` API endpoint.

        Supported input formats for each device:
        - "shelf.resource"
        - "shelf.resource.port"
        - "resource" (assumes shelf = 1)

        iOS devices are identified if:
        - 'Apple' is found in the hardware version, and
        - `app-id` is not empty and is either non-zero or the kernel is empty

        Args:
            device_list (Union[list[str], str]): A list or comma-separated string of devices to be filtered.

        Returns:
            Union[list[str], str]: The devices that can be tested, as a list,
                                or a comma-separated string if the input was a string.

        Logs:
            - Warnings for invalid formats or missing device data.
            - Info when an iOS device is skipped.
            - Exceptions if errors occur during processing.

        """
        modified_device_list = device_list
        if isinstance(device_list, str):
            modified_device_list = device_list.split(',')

        filtered_list = []

        for device in modified_device_list:
            device = str(device).strip()
            try:
                if device.count('.') == 1:
                    shelf, resource = device.split('.')
                elif device.count('.') == 2:
                    shelf, resource, port = device.split('.')
                elif device.count('.') == 0:
                    shelf, resource = 1, device
                else:
                    logger.warning("Invalid device format: %s", device)
                    continue

                device_data_resp = self.json_get(f'/resource/{shelf}/{resource}')
                if not device_data_resp or 'resource' not in device_data_resp:
                    logger.warning("Device data not found for %s", device)
                    continue

                device_data = device_data_resp['resource']
                hw_version = device_data.get('hw version', '')
                app_id = device_data.get('app-id', '')
                kernel = device_data.get('kernel', '')

                if 'Apple' in hw_version and app_id != '' and (app_id != '0' or kernel == ''):
                    if not self.enable_ios:
                        logger.info("%s is an iOS device. iOS devices are not supported in this test.", device)
                        continue
                    udid = self.get_ios_udid(f"{shelf}.{resource}")
                    if not udid:
                        logger.error("%s is an iOS device, but it is not connected to LANforge over USB. Skipping it.", device)
                        continue
                    self.ios_udid_map[f"{shelf}.{resource}"] = udid
                    logger.info("%s is an iOS device (UDID: %s)", device, udid)
                filtered_list.append(device)

            except Exception as e:
                logger.exception(f"Error processing device {device}: {e}")
                continue

        if isinstance(device_list, str):
            filtered_list = ','.join(filtered_list)

        self.device_list = filtered_list
        return filtered_list

    def get_ios_udid(self, app_resource):
        """
        Find the UDID of an iOS device from the resource of its LANforge app.

        Args:
            app_resource (str): Resource of the LANforge app on the device, for example 1.46.

        Returns:
            str or None: The UDID, or None if the device is not connected to LANforge over USB.
        """
        devices = (self.json_get('/adb') or {}).get('devices', [])
        if isinstance(devices, dict):
            devices = [{devices.get('name', ''): devices}]
        for device in devices:
            for name, device_data in device.items():
                if (device_data.get('device-type') == 'iOS'
                        and device_data.get('resource-id') == app_resource
                        and str(device_data.get('phantom')).lower() == 'false'):
                    shelf, resource, udid = name.split('.', 2)
                    self.ios_adb_map[udid] = (int(shelf), int(resource))
                    self.ios_user_names[udid] = (device_data.get('user-name') or '').strip()
                    return udid
        return None

    def get_android_device_data(self):
        """
        Fetch and process Android device information from the ADB interop API.

        This method queries the '/adb' endpoint to retrieve connected Android
        device details, matches devices against the configured user list,
        and extracts relevant metadata for test execution.

        Behavior:
        - Supports both dictionary and list response formats from the API
        - Filters devices based on matching 'user-name' entries
        - Extracts device serial numbers and LANforge resource IDs
        - Builds LANforge port identifiers in the format: 1.<resource>.eth0
        - Populates internal lists used for endpoint and test setup

        Side Effects:
        - Updates self.serial_list with Android device serial numbers
        - Updates self.lanforge_port_list with LANforge port identifiers
        - Sets self.lanforge_os_type to 'Linux' for all discovered devices
        - Generates a comma-separated serial string in self.serial_list_str

        Returns:
            None
        """
        interop_data = self.json_get_with_retry('/adb')
        self.android_serial_by_resource = {}
        try:
            interop_mobile_data = interop_data.get('devices', {})

            if isinstance(interop_mobile_data, dict):
                for user in self.user_list:
                    if user != '':
                        if (interop_mobile_data.get('user-name') == user
                                and str(interop_mobile_data.get('phantom', False)).lower() != 'true'
                                and interop_mobile_data.get('device-type') != 'iOS'):

                            serial = interop_mobile_data.get('name', '')
                            resource = serial.split('.')[1]
                            serial_no = serial.split('.')[2]
                            if serial_no not in self.serial_list:
                                self.serial_list.append(serial_no)
                            resource_id = interop_mobile_data.get('resource-id', '')
                            if resource_id:
                                self.android_serial_by_resource[str(resource_id)] = serial_no
                            lanforge_port = f"1.{resource}.eth0"
                            self.lanforge_port_list.add(lanforge_port)

            else:
                for user in self.user_list:
                    if user != '':
                        for mobile_device in interop_mobile_data:
                            for serial, device_data in mobile_device.items():
                                if (device_data.get('user-name') == user
                                        and str(device_data.get('phantom', False)).lower() != 'true'
                                        and device_data.get('device-type') != 'iOS'):
                                    resource = serial.split('.')[1]
                                    serial_no = serial.split('.')[2]
                                    if serial_no not in self.serial_list:
                                        self.serial_list.append(serial_no)
                                    resource_id = device_data.get('resource-id', '')
                                    if resource_id:
                                        self.android_serial_by_resource[str(resource_id)] = serial_no
                                    lanforge_port = f"1.{resource}.eth0"
                                    self.lanforge_port_list.add(lanforge_port)
                                    break

            self.lanforge_port_list = list(self.lanforge_port_list)
            self.lanforge_os_type = ["Linux"] * len(self.lanforge_port_list)
            self.serial_list_str = ','.join(self.serial_list)
        except KeyError as e:
            logger.error(
                "/adb response is not in the expected format, missing key %s. "
                "Data received:\n%s",
                e,
                json.dumps(interop_data, indent=2, default=str),
            )
            exit(1)
        except Exception as e:
            logger.error(
                f"Unexpected error while parsing /adb response: {e}",
                exc_info=True,
            )
            exit(1)

    def get_device_data(self):
        """
        Collect and correlate device, resource, and port information for real stations.

        This method gathers metadata for devices listed in `self.real_sta_list` by:
        1. Extracting user-specified resource identifiers from real station entries.
        2. Querying the '/resource/all' API to map resources to device names,
        controller IPs, EIDs, and associated users.
        3. Querying the '/port/all' API to locate ports belonging to the matched
        resources, preserving the order defined by the real station list.
        4. Extracting wireless-specific attributes for ports associated with
        the 'wiphy0' parent device.

        The method builds several internal lists that are later used for endpoint
        creation, test execution, and result processing.

        Side Effects:
        - Populates self.device_names with matched device hostnames
        - Populates self.user_list with users associated with each resource
        - Populates self.mac_list with MAC addresses for wireless ports
        - Populates self.rssi_list with signal strength values
        - Populates self.link_rate_list with RX link rates
        - Populates self.ssid_list with SSID values
        - Populates self.wifi_interface_list with wireless interface names for Linux endpoint commands

        Notes:
        - The method preserves the order of devices as specified in
        `self.real_sta_list`.
        - Only ports whose parent device is 'wiphy0' are considered wireless
        and used to collect RSSI, MAC, link rate, and SSID information.
        - This method does not return any value; all results are stored as
        instance attributes.

        Returns:
            None
        """

        ports_list = []
        user_resources = ['.'.join(item.split('.')[:2]) for item in self.real_sta_list]
        self.device_names = []
        self.user_list = []

        # Step 1: Retrieve information about all resources
        response = self.json_get_with_retry("/resource/all")
        try:
            resource_data_list = response.get("resources", [])

            # Step 2: Match user-specified resources with available resources in order.
            for user_resource in user_resources:
                for resource_entry in resource_data_list:
                    for resource_key, resource_values in resource_entry.items():
                        if resource_key == user_resource:
                            self.device_names.append(resource_values['hostname'])
                            ports_list.append({
                                'eid': resource_values['eid'],
                                'ctrl-ip': resource_values['ctrl-ip']
                            })
                            self.user_list.append(resource_values['user'])
                            break
                    else:
                        continue
                    break
                else:
                    logger.error(
                        f"Resource {user_resource} not found in LANforge response. Aborting test."
                    )
                    logger.info(
                        "LANforge resources fetched from /resource/all:\n%s",
                        json.dumps(resource_data_list, indent=2, default=str),
                    )
                    exit(1)
        except KeyError as e:
            logger.error(
                f"/resource/all response is not in the expected format, missing key {e}. "
                "Data received:\n%s",
                json.dumps(response, indent=2, default=str),
            )
            exit(1)
        except Exception as e:
            logger.error(
                f"Unexpected error while parsing /resource/all response: {e}",
                exc_info=True,
            )
            exit(1)

        self.mac_list = []
        self.rssi_list = []
        self.link_rate_list = []
        self.ssid_list = []
        self.wifi_interface_list = []

        # Step 3: Retrieve port information
        response_port = self.json_get_with_retry("/port/all")
        try:
            interfaces_list = response_port.get('interfaces', [])

            # Step 4: Match ports associated with retrieved resources in the order of ports_list
            for port_entry in ports_list:
                expected_eid = port_entry['eid']
                matched_ports = []
                mac = "NA"
                rssi = "NA"
                link_rate = "NA"
                ssid = "NA"
                wifi_interface = "NA"

                for interface in interfaces_list:
                    for port, port_data in interface.items():
                        if '.'.join(port.split('.')[:2]) == expected_eid:
                            matched_ports.append((port, port_data))

                for port_name, port_data in matched_ports:
                    if port_data.get("parent dev") == 'wiphy0' and not port_data.get('down') and port_data.get('ip') != '0.0.0.0':
                        mac = port_data.get("mac") or "NA"
                        rssi = port_data.get("signal")
                        if rssi is None or str(rssi).strip().upper() in ("", "NA"):
                            rssi = "NA"
                        else:
                            rssi_text = str(rssi).strip()
                            rssi = rssi_text if "dbm" in rssi_text.lower() else f"{rssi_text} dBm"
                        link_rate = port_data.get("rx-rate") if port_data.get("rx-rate") is not None else "NA"
                        ssid = port_data.get("ssid") or "NA"
                        port_parts = port_name.split('.')
                        wifi_interface = port_parts[2] if len(port_parts) > 2 else "NA"
                        break

                self.mac_list.append(mac)
                self.rssi_list.append(rssi)
                self.link_rate_list.append(link_rate)
                self.ssid_list.append(ssid)
                self.wifi_interface_list.append(wifi_interface)

                if wifi_interface == "NA":
                    logger.warning(
                        "No active wiphy0 interface with a valid IP was found for "
                        "resource %s; network details will be reported as NA",
                        expected_eid,
                    )
        except KeyError as e:
            logger.error(
                f"/port/all response is not in the expected format, missing key {e}. "
                "Data received:\n%s",
                json.dumps(response_port, indent=2, default=str),
            )
            exit(1)
        except Exception as e:
            logger.error(
                f"Unexpected error while parsing /port/all response: {e}",
                exc_info=True,
            )
            exit(1)

    def perform_robo_test(self, args):
        if self.do_webUI:
            base_dir = os.path.dirname(os.path.dirname(self.ui_report_dir))
            nav_data = os.path.join(base_dir, 'nav_data.json')  # To generate nav_data.json in webgui folder
            self.robo_obj.nav_data_path = nav_data
        for coordinate in self.coordinates_list:
            if self.stop_signal:
                break
            self.robo_obj.wait_for_battery()
            matched, aborted = self.robo_obj.move_to_coordinate(coord=coordinate)
            if self.stop_signal:
                raise WebUIStopRequested
            if not matched:
                continue
            self.current_cord = coordinate
            self.start_connectivity_monitoring(args)
            if self.rotations_enabled:
                for angle in self.angles_list:
                    if self.stop_signal:
                        break
                    self.robo_obj.wait_for_battery()
                    self.robo_obj.rotate_angle(angle_degree=angle)
                    self.current_angle = angle
                    self.start_generic()
                    duration = self.duration
                    end_time = datetime.now() + timedelta(minutes=duration)
                    logging.info(
                        "Starting data collection for coordinate %s and angle %s at %s",
                        coordinate,
                        angle,
                        datetime.now().astimezone().isoformat(timespec="seconds"),
                    )
                    while (datetime.now() < end_time or not self.check_gen_cx()) and not self.stop_signal:
                        pause, _ = self.robo_obj.wait_for_battery()
                        if pause:
                            self.delete_existing_csvs_for_current_point()
                            self.generic_endps_profile.stop_cx()
                            self.start_generic()
                            end_time = datetime.now() + timedelta(minutes=self.duration)

                        self.monitor_endpoint_status_changes()
                        time.sleep(5)

                    if self.stop_signal:
                        logging.info(
                            "Robot YouTube stop requested; deferring CX shutdown "
                            "to common finalization so clients can upload logs."
                        )
                        return
                    self.generic_endps_profile.stop_cx()
                    logging.info(
                        "Finished data collection for coordinate %s and angle %s at %s",
                        coordinate,
                        angle,
                        datetime.now().astimezone().isoformat(timespec="seconds"),
                    )

            else:
                self.start_generic()
                duration = self.duration
                end_time = datetime.now() + timedelta(minutes=duration)
                logging.info(
                    "Starting data collection for coordinate %s at %s",
                    coordinate,
                    datetime.now().astimezone().isoformat(timespec="seconds"),
                )

                while (datetime.now() < end_time or not self.check_gen_cx()) and not self.stop_signal:
                    pause, _ = self.robo_obj.wait_for_battery()
                    if pause:
                        self.delete_existing_csvs_for_current_point()
                        self.generic_endps_profile.stop_cx()
                        self.start_generic()
                        end_time = datetime.now() + timedelta(minutes=self.duration)

                    self.monitor_endpoint_status_changes()
                    time.sleep(5)

                if self.stop_signal:
                    logging.info(
                        "Robot YouTube stop requested; deferring CX shutdown to "
                        "common finalization so clients can upload logs."
                    )
                    return
                self.generic_endps_profile.stop_cx()
                logging.info(
                    "Finished data collection for coordinate %s at %s",
                    coordinate,
                    datetime.now().astimezone().isoformat(timespec="seconds"),
                )

    def perform_robo_bandsteering_test(self, args):
        # Continuous robot run: band steering/roaming keep their own wording, otherwise it is a continuous measurement
        if self.do_roaming:
            logging.info(
                "Starting roaming robot YouTube test at %s",
                datetime.now().astimezone().isoformat(timespec="seconds"),
            )
        elif self.do_bandsteering:
            logging.info(
                "Starting band-steering robot YouTube test at %s",
                datetime.now().astimezone().isoformat(timespec="seconds"),
            )
        else:
            logging.info(
                "Starting robot YouTube test with continuous measurement at %s",
                datetime.now().astimezone().isoformat(timespec="seconds"),
            )

        self.robo_obj.total_cycles = self.cycles
        self.robo_obj.coordinate_list = self.coordinates_list
        coordinate_list_with_robo = self.robo_obj.get_coordinates_list()
        self.wait_stop_aware(5, "before coordinate traversal")
        curr_cycle = 1
        cycle_start_time = datetime.now()
        cycle_just_closed = False
        logger.info("Starting cycle {} of {}".format(curr_cycle, self.cycles))
        for coordinate in coordinate_list_with_robo:
            cycle_just_closed = False
            if self.stop_signal:
                break
            logging.info(f"Moving robot to coordinate: {coordinate}")
            if self.to_coordinate == "":
                self.to_coordinate = coordinate
                self.start_generic()
                self.start_connectivity_monitoring(args)
            else:
                self.from_coordinate = self.to_coordinate
                self.to_coordinate = coordinate

            self.robo_obj.wait_for_battery(
                monitor_function=self.check_robo_stop
            )

            matched, abort = self.robo_obj.move_to_coordinate(
                coord=coordinate,
                monitor_function=self.check_robo_stop,
            )
            if self.stop_signal:
                raise WebUIStopRequested
            if matched:
                logger.info("Reached the coordinate {}".format(coordinate))
            if abort:
                break
            if coordinate == self.coordinates_list[0]:
                cycle_end_time = datetime.now()
                self.cycle_log.append((curr_cycle, cycle_start_time, cycle_end_time))
                logger.info("Completed cycle {} of {}".format(curr_cycle, self.cycles))
                curr_cycle += 1
                cycle_start_time = cycle_end_time
                cycle_just_closed = True
                if curr_cycle > int(self.cycles):
                    logger.info("Completed all {} cycles".format(self.cycles))
                else:
                    logger.info("Starting cycle {} of {}".format(curr_cycle, self.cycles))
            if not matched:
                continue
            self.current_cord = coordinate

            # Monitor endpoints during the existing dwell so band-steering
            # follows the same stop and reporting behavior as other modes.
            coordinate_dwell_deadline = time.monotonic() + 10
            while time.monotonic() < coordinate_dwell_deadline:
                self.monitor_endpoint_status_changes()
                remaining = coordinate_dwell_deadline - time.monotonic()
                if remaining <= 0:
                    break
                dwell_poll_deadline = time.monotonic() + min(1, remaining)
                while time.monotonic() < dwell_poll_deadline:
                    if self.stop_signal:
                        logger.info(
                            "WebUI stop requested during endpoint "
                            "monitoring; unwinding directly to report generation."
                        )
                        raise WebUIStopRequested
                    sleep_remaining = dwell_poll_deadline - time.monotonic()
                    if sleep_remaining <= 0:
                        break
                    time.sleep(min(0.25, sleep_remaining))

        if curr_cycle <= int(self.cycles) and not cycle_just_closed:
            self.cycle_log.append((curr_cycle, cycle_start_time, datetime.now()))

        if self.stop_signal:
            if self.do_roaming:
                logging.info(
                    "Roaming test stopped before all coordinates completed at %s",
                    datetime.now().astimezone().isoformat(timespec="seconds"),
                )
            elif self.do_bandsteering:
                logging.info(
                    "Band-steering test stopped before all coordinates completed at %s",
                    datetime.now().astimezone().isoformat(timespec="seconds"),
                )
            else:
                logging.info(
                    "Robot YouTube test with continuous measurement stopped before all coordinates completed at %s",
                    datetime.now().astimezone().isoformat(timespec="seconds"),
                )
        else:
            if self.do_roaming:
                logging.info(
                    "All roaming coordinates completed at %s; stopping the test",
                    datetime.now().astimezone().isoformat(timespec="seconds"),
                )
            elif self.do_bandsteering:
                logging.info(
                    "All band-steering coordinates completed at %s; stopping the test",
                    datetime.now().astimezone().isoformat(timespec="seconds"),
                )
            else:
                logging.info(
                    "All coordinates completed for continuous measurement at %s; stopping the test",
                    datetime.now().astimezone().isoformat(timespec="seconds"),
                )
        self.stop_bandsteering_test()

    def stop_bandsteering_test(self):
        if self.do_roaming:
            logging.info("Stopping Roaming YouTube Test")
        elif self.do_bandsteering:
            logging.info("Stopping Band-Steering YouTube Test")
        else:
            logging.info("Stopping robot YouTube test with continuous measurement")

        # Common finalization waits for client uploads and cleans endpoints once.
        self.stop_signal = True

        if self.do_roaming:
            logging.info("Roaming Test stopped")
        elif self.do_bandsteering:
            logging.info("Band-Steering Test stopped")
        else:
            logging.info("Robot YouTube test with continuous measurement stopped")

    def remove_angle_data_from_csv(self, csv_file_path):
        if self.rotations_enabled:
            if not os.path.exists(csv_file_path):
                logging.info(f"CSV not found: {csv_file_path}")
                return

            try:
                df = pd.read_csv(csv_file_path)
            except Exception as e:
                logging.info(f"Unable to read CSV {csv_file_path}: {e}")
                return

            if "Angle" not in df.columns:
                logging.info(f"No Angle column in CSV: {csv_file_path}")
                return

            df["Angle"] = pd.to_numeric(df["Angle"], errors="coerce")
            df_filtered = df[df["Angle"] != float(self.current_angle)]
            df_filtered.to_csv(csv_file_path, index=False)

            logging.info(f"Removed all rows for angle {self.current_angle} from {csv_file_path}.")

    def delete_existing_csvs_for_current_point(self):
        """
        Deletes existing CSV files for the current coordinate and angle.

        This method constructs the expected CSV file names based on the current
        coordinate and angle, checks if they exist in the appropriate directory,
        and deletes them if found. It handles both web UI and non-web UI scenarios.

        """
        for device_name, _ in self.stats_api_response.items():
            if self.do_webUI:
                csv_file_path = os.path.join(self.ui_report_dir, f"{self.current_cord}_{device_name}_youtube_stats_report.csv")
                if self.rotations_enabled:
                    self.remove_angle_data_from_csv(csv_file_path)
                else:
                    if os.path.isfile(csv_file_path):
                        os.remove(csv_file_path)
                        logging.info(f"Deleted existing CSV file: {csv_file_path}")

            else:
                current_path = os.path.dirname(os.path.abspath(__file__))
                csv_file_path = os.path.join(current_path, f"{self.current_cord}_{device_name}_youtube_stats_report.csv")
                if self.rotations_enabled:
                    self.remove_angle_data_from_csv(csv_file_path)
                else:
                    if os.path.isfile(csv_file_path):
                        os.remove(csv_file_path)
                        logging.info(f"Deleted existing CSV file: {csv_file_path}")

    def create_robo_report(self):
        if self.do_webUI:
            self.report = lf_report(_output_pdf='youtube_streaming.pdf',
                                    _output_html='youtube_streaming.html',
                                    _results_dir_name="youtube_streaming_report",
                                    _path=self.ui_report_dir)
        else:
            self.report = lf_report(_output_pdf='youtube_streaming.pdf',
                                    _output_html='youtube_streaming.html',
                                    _results_dir_name="youtube_streaming_report",
                                    _path='')
        self.report_path = self.report.path
        self.report_path_date_time = self.report.path_date_time

        self.report.set_title('Youtube Streaming Report')
        self.report.build_banner()
        self._add_youtube_report_style(self.report)

        self.report.set_obj_html(_obj_title='Objective',
                                 _obj='''The Objective is to conduct automated Youtube Video Streaming test across multiple laptops to gather statistics. The test
                            will collect these statistics. Additionally,automated graphs will be generated using the collected data.
                            ''')
        self.report.build_objective()

        if self.config:
            test_setup_info = {
                'Test Name': 'YouTube Streaming Test',
                'Duration (in Minutes)': self.duration if not self.is_continuous_run else "NA",
                'Resolution': self.resolution,
                'Configured Devices': self.hostname_os_combination,
                'No of Devices :': f' Total({len(self.real_sta_os_types)}) : W({self.windows}),L({self.linux}),M({self.mac}),A({self.android}),iOS({self.ios})',
                "Video URL": self.url,
                "SSID": self.ssid,
                "Security": self.security,

            }

        elif len(self.selected_groups) > 0 and len(self.selected_profiles) > 0:
            gp_pairs = zip(self.selected_groups, self.selected_profiles)
            gp_map = ", ".join(f"{group} -> {profile}" for group, profile in gp_pairs)

            test_setup_info = {
                'Test Name': 'YouTube Streaming Test',
                'Duration (in Minutes)': self.duration if not self.is_continuous_run else "NA",
                'Resolution': self.resolution,
                "Configuration": gp_map,
                'Configured Devices': self.hostname_os_combination,
                'No of Devices :': f' Total({len(self.real_sta_os_types)}) : W({self.windows}),L({self.linux}),M({self.mac}),A({self.android}),iOS({self.ios})',
                "Video URL": self.url,

            }
        else:
            test_setup_info = {
                'Test Name': 'YouTube Streaming Test',
                'Duration (in Minutes)': self.duration if not self.is_continuous_run else "NA",
                'Resolution': self.resolution,
                'Configured Devices': self.hostname_os_combination,
                'No of Devices :': f' Total({len(self.real_sta_os_types)}) : W({self.windows}),L({self.linux}),M({self.mac}),A({self.android}),iOS({self.ios})',
                "Video URL": self.url,

            }

        if self.do_webUI:
            for file_name in os.listdir(self.ui_report_dir):
                if file_name.endswith('.csv'):
                    source_file = os.path.join(self.ui_report_dir, file_name)
                    self.move_files(source_file, self.report_path_date_time)
        else:
            for file_name in os.listdir('.'):
                if file_name.endswith('.csv'):
                    self.move_files(file_name, self.report_path_date_time)

        # Connectivity precedes playback timelines in the report specification.
        self._add_connectivity_report(self.report)

        original_dir = os.getcwd()
        os.chdir(self.report_path_date_time)

        for coordinate in self.coordinates_list:
            if self.rotations_enabled:
                for angle in self.angles_list:
                    self.add_frames_graphs_to_report(coordinate, angle)
            else:
                self.add_frames_graphs_to_report(coordinate, "NA")

        for hostname in self.real_sta_hostname:
            self.add_buffer_health_graphs_to_report(hostname)
        if self.do_webUI:
            self.add_live_view_images_to_report()

        os.chdir(original_dir)

        self._build_configuration_card(self.report, test_setup_info)

        self.report.build_custom()
        self.report.build_footer()
        self.report.write_html()
        self.report.write_pdf(_page_width="420mm", _page_height="420mm")

    def add_buffer_health_graphs_to_report(self, hostname):
        all_csv_files = glob.glob("*.csv")
        filtered_csv_files = [f for f in all_csv_files if f.endswith(f"{hostname}_youtube_stats_report.csv")]

        if not filtered_csv_files:
            logging.warning(f"No CSV files found for hostname {hostname} to create buffer health graph")
            return

        frames = []

        for coord in self.coordinates_list:
            for file_name in filtered_csv_files:
                if file_name.startswith(f"{coord}_"):
                    try:
                        df = pd.read_csv(file_name)
                        df["SourceFile"] = file_name
                        frames.append(df)
                    except Exception as e:
                        logging.error(f"Error reading {file_name}: {e}")
                        continue

        combined_data = pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()

        try:
            combined_data['TimeStamp'] = pd.to_datetime(combined_data['TimeStamp'], format="%H:%M:%S").dt.time
        except Exception as e:
            logging.error(f"Error converting timestamps for hostname {hostname} while creating buffer health graph: {e}")
            return

        combined_data = combined_data.drop_duplicates(subset='TimeStamp', keep='first')

        timestamps = combined_data['TimeStamp'].apply(lambda time_value: time_value.strftime('%H:%M:%S'))
        buffer_health = combined_data['BufferHealth']

        self._build_buffer_health_graph(
            self.report, hostname, self._elapsed_seconds(timestamps), buffer_health,
            suffix="-combined", clock_times=timestamps)

    def add_frames_graphs_to_report(self, current_cord, current_angle):
        """
            Reads all CSV files in the current directory that start with '<current_cord>_',
            filters rows up to current_angle, and collects stats:
            - Instance Name
            - Reset-aware Total Frames
            - Reset-aware Dropped Frames
            - Viewport
            - Current Resolution
            - Optimal Resolution
            - Max Buffer Health
            - Min Buffer Health
        """
        prefix = f"{current_cord}_"
        all_csv_files = glob.glob("*.csv")

        filtered_csv_files = [f for f in all_csv_files if f.startswith(prefix)]
        if not filtered_csv_files:
            logging.info(f"No CSV files found starting with '{prefix}'.")
            return {}

        result_dict = {}

        for csv_file in filtered_csv_files:
            try:
                try:
                    df = pd.read_csv(csv_file)
                except FileNotFoundError:
                    logging.info(f"CSV file not found: {csv_file}")
                    continue

                required_cols = {
                    "Angle", "Instance Name", "TotalFrames", "DroppedFrames",
                    "Viewport", "CurrentRes", "OptimalRes", "BufferHealth"
                }
                missing = required_cols - set(df.columns)
                if missing:
                    logging.info(f"Skipping {csv_file}: missing columns {missing}")
                    continue

                df["Angle"] = pd.to_numeric(df["Angle"], errors="coerce")
                if current_angle == "NA":
                    df_filtered = df
                else:
                    df_filtered = df[df["Angle"] == float(current_angle)]

                if df_filtered.empty:
                    logging.info(f"No data <= {current_angle}° in {csv_file}.")
                    continue

                instance_name = df_filtered["Instance Name"].iloc[0]
                viewport = df_filtered["Viewport"].iloc[-1]
                current_res = df_filtered["CurrentRes"].iloc[-1]
                optimal_res = df_filtered["OptimalRes"].iloc[-1]
                total_frames = self.sum_reset_counter(df_filtered["TotalFrames"])
                dropped_frames = self.sum_reset_counter(df_filtered["DroppedFrames"])
                max_buffer_health = df_filtered["BufferHealth"].max()
                min_buffer_health = df_filtered["BufferHealth"].min()

                result_dict[instance_name] = {
                    "Viewport": viewport,
                    "Current Resolution": current_res,
                    "Optimal Resolution": optimal_res,
                    "Total Frames": total_frames,
                    "Dropped Frames": dropped_frames,
                    "Max Buffer Health": round(float(max_buffer_health), 2),
                    "Min Buffer Health": round(float(min_buffer_health), 2),
                }
                logging.info(f"Processed {csv_file}: {instance_name}")

            except Exception as e:
                logging.info(f"Error reading {csv_file}: {e}")

        graph_title = (
            f"Total Frames vs Dropped Frames at coordinate: {current_cord}"
            if current_angle == "NA" else
            f"Total Frames vs Dropped Frames at coordinate: {current_cord} and angle: {current_angle}°")
        if not result_dict:
            if self.rotations_enabled:
                logging.info(f"No valid data found for coordinate: {current_cord} and angle: {current_angle}. Skipping Frames graph generation.")
            else:
                logging.info(f"No valid data found for coordinate: {current_cord}. Skipping Frames graph generation.")
            return
        x_fig_size = 25
        y_fig_size = len(result_dict) * .5 + 4

        hostnames = list(result_dict.keys())
        display_names = [self._report_client_name(name) for name in hostnames]
        total_frames_list = [result_dict[host]["Total Frames"] for host in hostnames]
        dropped_frames_list = [result_dict[host]["Dropped Frames"] for host in hostnames]
        viewport_list = [result_dict[host]["Viewport"] for host in hostnames]
        current_res_list = [result_dict[host]["Current Resolution"] for host in hostnames]
        max_buffer_health_list = [result_dict[host]["Max Buffer Health"] for host in hostnames]
        min_buffer_health_list = [result_dict[host]["Min Buffer Health"] for host in hostnames]

        graph = lf_bar_graph_horizontal(_data_set=[dropped_frames_list, total_frames_list],
                                        _xaxis_name="No of Frames",
                                        _yaxis_name="Devices",
                                        _yaxis_categories=hostnames,
                                        _yaxis_label=display_names,
                                        _graph_title=graph_title,
                                        _graph_image_name=f"Dropped Frames vs Total Frames_{current_cord}_{current_angle}",
                                        _label=["dropped Frames", "Total Frames"],
                                        _color=None,
                                        _color_edge='red',
                                        _figsize=(x_fig_size, y_fig_size),
                                        _show_bar_value=True,
                                        _text_font=6,
                                        _text_rotation=True,
                                        _enable_csv=True,
                                        _legend_loc="upper right",
                                        _legend_box=(1.1, 1),
                                        )
        graph_image = graph.build_bar_graph_horizontal()
        self.report.set_graph_image(graph_image)
        self.report.build_graph()
        if self.rotations_enabled:
            self.report.set_table_title(f'Test Results for coordinate: {current_cord} and angle: {current_angle}°')
        else:
            self.report.set_table_title(f'Test Results for coordinate: {current_cord}')
        self.report.build_table_title()

        test_results = {
            "Hostname": display_names,
            "ViewPort": viewport_list,
            "Video Resoultion": current_res_list,
            "Max Buffer Health (Seconds)": max_buffer_health_list,
            "Min Buffer health (Seconds)": min_buffer_health_list,
            "Total Frames": total_frames_list,
            "Dropped Frames": dropped_frames_list,

        }

        test_results_df = pd.DataFrame(test_results)
        self.report.set_table_dataframe(test_results_df)
        self.report.build_table()

        logging.info("\nSummary for all devices:")
        for key, value in result_dict.items():
            logging.info(f"{key}: {value}")

    def add_live_view_images_to_report(self):
        """
        This function looks for live view images for each floor
        in the 'live_view_images' folder within `self.ui_report_dir`.
        It waits up to 60 seconds for each image. If an image is found,
        it's added to the report on a new page; otherwise, it's skipped.
        """
        url_image_path = os.path.join(self.ui_report_dir, "live_view_images", f"yt_{self.test_name}_1.png")
        timeout = 120  # seconds
        start_time = time.time()

        while not os.path.exists(url_image_path):
            if time.time() - start_time > timeout:
                logging.info(f"Live view Images not found in the respective folder {url_image_path} within 120 seconds. Skipping live view image addition to the report.")
                break
            time.sleep(1)
        if os.path.exists(url_image_path):
            html_content = (
                '<div style="page-break-before: always;"></div>'
                f'<img src="file://{url_image_path}" style="width:1200px; height:800px;"></img>'
            )

            self.report.set_custom_html(html_content)

    def stop_webui_test(self):
        try:
            file = f"{self.ui_report_dir}/running_status.json"
            with open(file, 'r') as file_handle:
                data = json.load(file_handle)
            data['status'] = "Completed"
            with open(file, 'w') as file_handle:
                json.dump(data, file_handle, indent=4)
            logging.info("WebUI test status updated to Completed.")
        except Exception as e:
            logging.error(f"Error in stop_webui_test function {e}", exc_info=True)


def main():
    iot_summary = None
    args = None
    youtube = None
    try:
        help_summary = '''\
        Youtube streaming automation
    '''
        parser = argparse.ArgumentParser(
            prog='lf_interop_youtube.py',
            formatter_class=argparse.RawTextHelpFormatter,
            epilog='''
            Allows user to run the youtube streaming test on a target resource for the given duration.
        ''',
            description="""
NAME: lf_interop_youtube.py

PURPOSE: lf_interop_youtube.py provides the available devices and allows the user to run YouTube on selected devices by specifying the video URL and duration.

EXAMPLE-1:
Command Line Interface to run YouTube with the specified URL and duration:
python3 lf_interop_youtube.py --mgr 192.168.214.219 --url "https://youtu.be/BHACKCNDMW8?si=psTEUzrc77p38aU1" --duration 1 --res 1080p --upstream_port 1.1.eth1

    CASE-1:
    If the given duration is longer than the actual video duration, the video will loop.

    CASE-2:
    If the given duration is shorter than the actual video duration, the video will stop after the specified duration.

EXAMPLE-2:
Command Line Interface to run YouTube on multiple devices:
python3 lf_interop_youtube.py --mgr 192.168.214.219 --url "https://youtu.be/BHACKCNDMW8?si=psTEUzrc77p38aU1" --duration 2 --res 1080p --upstream_port 1.1.eth1 --resources 1.13,1.14


EXAMPLE-3:
Command Line Interface to run YouTube without post-cleanup of cross-connections:
python3 lf_interop_youtube.py --mgr 192.168.214.219 --url "https://youtu.be/BHACKCNDMW8?si=psTEUzrc77p38aU1" --duration 2 --res 1080p
--upstream_port 1.1.eth1 --resources 1.13,1.14 --no_post_cleanup

EXAMPLE-4:
Command Line Interface to run YouTube with multiple groups and profiles:
python3 lf_interop_youtube.py --mgr 192.168.204.74 --url "https://youtu.be/BHACKCNDMW8?si=psTEUzrc77p38aU1" --duration 1
--group_name group1,group2 --profile_name netgear5g,netgear2g --file_name grplaptops.csv --upstream_port 1.1.eth1

EXAMPLE-5:
Command Line Interface to run YouTube with Device Configuration:
python3 lf_interop_youtube.py --mgr 192.168.204.74 --url "https://youtu.be/BHACKCNDMW8?si=psTEUzrc77p38aU1" --duration 1
--ssid NETGEAR_2g_wpa2 --passwd Password@123 --encryp wpa2 --upstream_port 1.1.eth1 --config

Example-6:
Command Line Interface to run the new Test at each coordinate with Robo

python3 lf_interop_youtube.py \
--mgr 192.168.214.219 \
--upstream_port 1.1.eth1 \
--url "https://youtu.be/BHACKCNDMW8?si=psTEUzrc77p38aU1" \
--duration 1 \
--res 1080p \
--resources 1.13,1.14 \
--do_robo \
--robo_ip 192.168.50.10 \
--coordinates c1,c2,c3


Example-7:
Command Line Interface to run the new Test with Robo and rotating to user specified angles at each coordinate

python3 py-scripts/real_application_tests/youtube/lf_interop_youtube.py \
--mgr 192.168.214.219 \
--upstream_port 1.1.eth1 \
--url "https://youtu.be/BHACKCNDMW8?si=psTEUzrc77p38aU1" \
--duration 1 \
--res 1080p \
--resources 1.13,1.14 \
--do_robo \
--robo_ip 192.168.50.10 \
--coordinates c1,c2,c3 \
--rotations 0,90,180,270


Example-8:
Run virtual clients only using an existing station.
python3 lf_interop_youtube.py --mgr 192.168.214.219 --upstream_port 1.1.eth1 \
  --url 'https://youtu.be/BHACKCNDMW8' --duration 1 --clients_type virtual \
  --use_existing_sta_list --existing_sta_list 1.1.sta00000

Example-9:
Run a real client alongside an existing virtual station.
python3 lf_interop_youtube.py --mgr 192.168.214.219 --upstream_port 1.1.eth1 \
  --url 'https://youtu.be/BHACKCNDMW8' --duration 1 --clients_type both \
  --resources 1.13 --res 480p --use_existing_sta_list --existing_sta_list 1.1.sta00000

Example-10:
Create and configure two virtual stations on a WPA2 network.
python3 lf_interop_youtube.py --mgr 192.168.207.75 --upstream_port 1.1.eth1 \
  --url 'https://youtu.be/08tDJtvpZTY?si=BRQNVvfSITgKD7HJ' --duration 2 \
  --clients_type virtual --num_sta 2 --radio wiphy0 \
  --ssid 'NETGEAR_2G_WPA2' --passwd 'PASSWORD@123' --encryp wpa2

Example-11:
Command Line Interface to run the Test with Robo band steering
python3 lf_interop_youtube.py --mgr 192.168.207.78 --url "https://youtu.be/BHACKCNDMW8?si=mjPduPJ5a7KmCUAS" --duration 1 --upstream_port 192.168.204.90 --res 144p
--do_robo --robo_ip 192.168.200.101 --coordinates 3,2,1 --rotations "" --robot_wait_duration 1 --do_bandsteering --cycles 2
--bssids 94:A6:7E:74:26:22,94:A6:7E:74:26:31

Example-12:
Command Line Interface to run the Test with Robo roaming between nodes
python3 lf_interop_youtube.py --mgr 192.168.207.78 --url "https://youtu.be/BHACKCNDMW8?si=mjPduPJ5a7KmCUAS" --upstream_port 192.168.204.90 --res 144p
--do_robo --robo_ip 192.168.200.101 --coordinates root,node1,node2 --robot_wait_duration 1 --do_roaming --cycles 2
--bssids '{"root":{"2g":"94:A6:7E:74:26:11","5g":"94:A6:7E:74:26:12"},"node1":{"2g":"94:A6:7E:74:26:21","5g":"94:A6:7E:74:26:22"}}'

Example-13:
Command Line Interface to run the Test with Robo roaming between nodes and per-client graphs
python3 lf_interop_youtube.py --mgr 192.168.207.78 --url "https://youtu.be/BHACKCNDMW8?si=mjPduPJ5a7KmCUAS" --upstream_port 192.168.204.90 --res 144p
--do_robo --robo_ip 192.168.200.101 --coordinates root,node1,node2 --robot_wait_duration 1 --do_roaming --cycles 2 --per_client_graphs
--bssids '{"root":{"2g":"94:A6:7E:74:26:11","5g":"94:A6:7E:74:26:12"},"node1":{"2g":"94:A6:7E:74:26:21","5g":"94:A6:7E:74:26:22"}}'

Example-14:
Command Line Interface to run the Test with Robo roaming, embedding robot markers on a floor-plan image via --robo_coordinates_json from webui
python3 lf_interop_youtube.py --mgr 192.168.207.75 --url "https://youtu.be/QhmPJ70ojOk?si=C5aiUZUi8OcQ3F9L" --duration 1 --resources 1.59.wlan0,1.65.wlan0,1.30.wlan0
--do_webUI --ui_report_dir /home/litin/Document/local/interop-webGUI/results/y767483 --test_name y767483 --upstream_port 192.168.50.178 --res 144p
--do_robo --robo_ip 127.0.0.1:5000 --coordinates 23,15 --rotations "" --robot_wait_duration 1 --do_roaming --cycles 1
--bssids '{"root":{"2g":"8C:90:2D:26:15:66","5g":"8C:90:2D:26:15:67"},"node1":{"2g":"8C:90:2D:26:16:26","5g":"8C:90:2D:26:16:27"}}'
--robo_coordinates_json /home/litin/Document/local/interop-webGUI/results/y767483/robo_coordinates.json --per_client_graphs

SCRIPT CLASSIFICATION: Test

NOTES:
1. Use './lf_interop_youtube.py --help' to see command line usage and options.
2. Always specify the duration in minutes (for example: --duration 3 indicates a duration of 3 minutes).
3. If --resources are not given after passing the CLI, a list of available devices (laptops) will be displayed on the terminal.
4. Enter the resource numbers separated by commas (,) in the resource argument.
5. For --url, you can specify the YouTube URL (e.g., https://youtu.be/BHACKCNDMW8?si=psTEUzrc77p38aU1).

"""
        )

        # Define required arguments group
        required = parser.add_argument_group('Required arguments')
        # Define optional arguments group
        optional = parser.add_argument_group('Optional arguments')
        # Define webUI specific arguments group
        webUI_args = parser.add_argument_group('webUI arguments')
        # Define robo specific arguments group
        robo = parser.add_argument_group('robo arguments')

        # Add required arguments
        required.add_argument('--mgr', type=str, help="hostname where LANforge GUI is running", required=True)
        required.add_argument('--url', type=str, help='youtube url', required=True)
        required.add_argument('--duration', type=int, help='duration in minutes (not needed for a continuous robot run)')
        required.add_argument('--ap_name', type=str, default="TIP", help="Name of the AP in which we run the test")
        required.add_argument('--sec', type=str, default="wpa2", help="security type used")
        required.add_argument('--band', type=str, default="5GHZ", help="Name of the Frequency band used")
        required.add_argument('--test_name', type=str, help="Test name while running through webgui")
        required.add_argument('--upstream_port', type=str, help='Specify The Upstream Port name or IP address', required=True)

        # Add optional arguments
        optional.add_argument('--resources', help='Specify the real device ports seperated by comma')
        optional.add_argument('--no_pre_cleanup', action="store_true", help='specify this flag to stop cleaning up generic cxs before the test')
        optional.add_argument('--no_post_cleanup', action="store_true", help='specify this flag to stop cleaning up generic cxs after the test')
        optional.add_argument('--debug', action="store_true", help='Enable debugging')
        optional.add_argument('--mgr_port', type=str, default=8080, help='port on which LANforge HTTP service is running')
        optional.add_argument('--windows_dir', default=WINDOWS_REAL_APP_DIR,
                              help='YouTube application directory on Windows clients')
        optional.add_argument('--linux_dir', default=LINUX_REAL_APP_DIR,
                              help='YouTube application directory on Linux clients')
        optional.add_argument('--mac_dir', default=MACOS_REAL_APP_DIR,
                              help='YouTube application directory on macOS clients')
        optional.add_argument('--ios_python', default=None,
                              help='Python with pymobiledevice3 and the Cesium SDK, used to run the iOS test. '
                                   'Default: the Python running this script')
        parser.add_argument('--log_level', default=None, help='Set logging level: debug | info | warning | error | critical')
        parser.add_argument(
            '--res', default='Auto',
            help="Video resolution such as 144p, 240p, 720p, 1080p, or Auto (default)")
        parser.add_argument("--lf_logger_config_json", help="--lf_logger_config_json <json file> , json configuration of logger")

        # Add webUI specific arguments
        webUI_args.add_argument('--ui_report_dir', default=None, help='Specify the results directory to store the reports for webUI')
        webUI_args.add_argument('--do_webUI', action='store_true', help='specify this flag when triggering a test from webUI')

        # Arguments Related to Device Configurations
        parser.add_argument('--file_name', help="File name for DeviceConfig")
        parser.add_argument('--group_name', type=str, help='specify the group name')
        parser.add_argument('--profile_name', type=str, help='specify the profile name')
        parser.add_argument("--ssid", default=None, help='specify ssid on which the test will be running')
        parser.add_argument("--passwd", default=None, help='specify encryption password  on which the test will '
                            'be running')
        parser.add_argument("--encryp", default=None, help='specify the encryption type  on which the test will be '
                            'running eg :open|psk|psk2|sae|psk2jsae')

        parser.add_argument("--eap_method", type=str, default='DEFAULT', help="Specify the EAP method for authentication.")
        parser.add_argument("--eap_identity", type=str, default='DEFAULT', help="Specify the EAP identity for authentication.")
        parser.add_argument("--ieee8021x", action="store_true", help='Enables IEEE 802.1x support.')
        parser.add_argument("--ieee80211u", action="store_true", help='Enables IEEE 802.11u (Hotspot 2.0) support.')
        parser.add_argument("--ieee80211w", type=int, default=1, help='Enables IEEE 802.11w (Management Frame Protection) support.')
        parser.add_argument("--enable_pkc", action="store_true", help='Enables pkc support.')
        parser.add_argument("--bss_transition", action="store_true", help='Enables BSS transition support.')
        parser.add_argument("--power_save", action="store_true", help='Enables power-saving features.')
        parser.add_argument("--disable_ofdma", action="store_true", help='Disables OFDMA support.')
        parser.add_argument("--roam_ft_ds", action="store_true", help='Enables fast BSS transition (FT) support')
        parser.add_argument("--key_management", type=str, default='DEFAULT', help='Specify the key management method (e.g., WPA-PSK, WPA-EAP)')
        parser.add_argument("--pairwise", type=str, default='NA', help='Specify the pairwise cipher')
        parser.add_argument("--private_key", type=str, default='NA', help='Specify EAP private key certificate file.')
        parser.add_argument("--ca_cert", type=str, default='NA', help='Specify the CA certificate file name')
        parser.add_argument("--client_cert", type=str, default='NA', help='Specify the client certificate file name')
        parser.add_argument("--pk_passwd", type=str, default='NA', help='Specify the password for the private key')
        parser.add_argument("--pac_file", type=str, default='NA', help='Specify the pac file name')
        parser.add_argument('--help_summary', help='Show summary of what this script does', default=None)
        parser.add_argument("--expected_passfail_value", help="Specify the expected urlcount value for pass/fail")
        parser.add_argument("--device_csv_name", type=str, help="Specify the device csv name for pass/fail", default=None)
        parser.add_argument('--config', action='store_true', help='specify this flag whether to config devices or not')
        parser.add_argument('--scoring', action='store_true', help='Generate per-device YouTube scoring CSV files')
        parser.add_argument("--wait_time", type=int, help="Specify the time for configuration", default=60)
        virtual_clients = parser.add_argument_group("Virtual clients")
        virtual_clients.add_argument('--clients_type', choices=['real', 'virtual', 'both'], default='real',
                                     help="Client types to run together in standalone mode")
        virtual_clients.add_argument('--num_sta', type=int, help="Number of virtual stations to create")
        virtual_clients.add_argument('--radio', default='wiphy0', help="Radio for new virtual stations")
        virtual_clients.add_argument('--existing_sta_list', default='', help="Comma-separated station EIDs")
        virtual_clients.add_argument('--use_existing_sta_list', action='store_true')
        virtual_clients.add_argument('--virtual_ssid', help="SSID for new virtual stations, defaults to --ssid")
        virtual_clients.add_argument('--virtual_encryp', help="Security for new virtual stations, defaults to --encryp")
        virtual_clients.add_argument('--virtual_passwd', help="Password for new virtual stations, defaults to --passwd")
        # IOT ARGS
        parser.add_argument('--iot_test', help="If true will execute script for iot", action='store_true')

        optional.add_argument('--iot_ip', default='127.0.0.1', help='IP of the server')

        optional.add_argument('--iot_port', default='8000', help='Port of the server')

        optional.add_argument('--iot_iterations', type=int, default=1, help='Iterations to run the test')

        optional.add_argument('--iot_delay', type=int, default=5, help='Delay in seconds between iterations (min. 5 seconds)')

        optional.add_argument('--iot_device_list', type=str, default='', help='Entity IDs of the devices to include in testing (comma separated)')

        optional.add_argument('--iot_testname', type=str, default='', help='Testname for reporting')

        optional.add_argument('--iot_increment', type=str, default='', help='Comma-separated list of device counts to incrementally test (e.g., "1,3,5")')

        robo.add_argument('--robot_wait_duration', help='Robot wait duration in seconds at obstacle', default="1")
        robo.add_argument('--robo_ip', type=str, help='Specify the robo ip')
        robo.add_argument('--coordinates', help='Comma-separated list of coordinate point names')
        robo.add_argument('--rotations', help='Comma-separated list of rotation angles (in degrees)')
        robo.add_argument('--do_robo', help='Specify this flag to perform the test with robo', action='store_true')
        robo.add_argument('--do_bandsteering', help='Specify this flag to perform Bandsteering Scenario', action='store_true')
        robo.add_argument('--do_roaming', help='Enable roaming (always a continuous robot run). --bssids must then be a JSON string mapping each node '
                                               'to its band BSSIDs, e.g. \'{"root":{"2g":"AA:BB:CC:DD:EE:11","5g":"AA:BB:CC:DD:EE:22"},'
                                               '"node1":{"2g":"AA:BB:CC:DD:EE:33"}}\'', action='store_true')
        robo.add_argument('--per_client_graphs', action='store_true',
                          help='Add per-client Band/WiFi Channel/RSSI graphs during bandsteering/roaming runs. Off by default.')
        robo.add_argument('--bssids', type=str, help='Comma-separated list of BSSIDs for bandsteering test. '
                                                     'With --do_roaming, a JSON string of {node: {band: bssid}} instead - see --do_roaming help')
        robo.add_argument('--measurement_mode', choices=['per_point', 'continuous'], default='per_point',
                          help="Robot measurement mode: 'per_point' plays the video at each point (and angle), "
                               "'continuous' keeps the video playing while the robot moves through the points --cycles times "
                               "(--duration is not used)")
        robo.add_argument('--cycles', type=int, default=1,
                          help='Number of times the robot goes through the points in a continuous, bandsteering, or roaming run')
        robo.add_argument('--robo_coordinates_json', default=None,
                          help='Path to a JSON file (or an inline JSON string) with floor/robot-coordinate data, used to draw robot '
                               'markers on the floor-plan image in the report. Only used when --do_bandsteering or --do_roaming is also set.')

        parser.add_argument(
            '--wifi_analysis', action='store_true',
            help='Analyze real-client Wi-Fi connection, disconnection, scan, and association '
                 'rejection events during streaming and include them in the report')
        background_ping = parser.add_argument_group('Background ping')
        background_ping.add_argument(
            '--enable_bg_ping', action='store_true',
            help='Run a ping on the real clients in the background while the test runs and report its statistics')
        background_ping.add_argument(
            '--bg_ping_target', type=str, default=None,
            help='IP, domain name or LANforge port to ping; defaults to the upstream port')
        background_ping.add_argument(
            '--bg_ping_interval', type=float, default=1,
            help='Background ping packet interval in seconds; defaults to 1')
        args = parser.parse_args()

        if args.help_summary:
            logging.info(help_summary)
            exit(0)

        # set the logger level to debug
        logger_config = lf_logger_config.lf_logger_config()

        if args.log_level:
            logger_config.set_level(level=args.log_level)

        if args.lf_logger_config_json:
            logger_config.lf_logger_config_json = args.lf_logger_config_json
            logger_config.load_lf_logger_config()

        rotations_enabled = False
        if args.do_robo:
            args.coordinates = args.coordinates.split(',') if args.coordinates else []
            args.rotations = [float(angle) for angle in args.rotations.split(',')] if args.rotations else []
            if args.rotations:
                rotations_enabled = True

        mgr_ip = args.mgr
        mgr_port = args.mgr_port
        url = args.url
        # continuous robot run (band steering, roaming, or measurement mode 'continuous'): the video plays until the robot finishes its laps
        is_continuous_run = args.do_bandsteering or args.do_roaming or (args.do_robo and args.measurement_mode == "continuous")
        if args.duration is None and not is_continuous_run:
            parser.error("--duration is required unless the robot runs continuously")
        duration = args.duration
        bssids = None
        roaming_bssids = {}
        if is_continuous_run:
            args.duration = 999999
        if args.do_roaming:
            if args.bssids:
                try:
                    roaming_bssids = json.loads(args.bssids)
                except json.JSONDecodeError as e:
                    logging.error("--bssids must be a JSON string like "
                                  "'{\"root\":{\"2g\":\"AA:BB:CC:DD:EE:11\"},\"node1\":{\"2g\":\"AA:BB:CC:DD:EE:22\"}}' "
                                  "when --do_roaming is set: %s", e)
                    exit(1)
            bssids = []
        elif args.do_bandsteering:
            bssids = args.bssids.split(',') if args.bssids else []

        robo_coordinates_json = FloorPlanMarkers.parse_json(args.robo_coordinates_json)

        do_webUI = args.do_webUI
        ui_report_dir = args.ui_report_dir
        debug = args.debug

        # Print debug information if debugging is enabled
        if debug:
            logging.info('''Specified configuration:
            ip:                       {}
            port:                     {}
            Duration:                 {}
            debug:                    {}
            '''.format(mgr_ip, mgr_port, duration, debug))

        youtube_options = dict(
            host=mgr_ip, port=mgr_port, url=url, duration=args.duration, debug=debug,
            do_webUI=do_webUI, ui_report_dir=ui_report_dir, upstream_port=args.upstream_port,
            test_name=args.test_name, resolution=args.res, ap_name=args.ap_name, band=args.band,
            ssid=args.ssid, security=args.encryp, scoring=args.scoring,
        )
        if args.clients_type != 'real':
            if args.do_robo or args.do_bandsteering:
                parser.error("Virtual and mixed client runs require standalone mode")
            if args.clients_type == 'virtual' and (args.iot_test or args.wifi_analysis or args.enable_bg_ping):
                parser.error("Virtual clients require standalone mode without real-client monitoring")
            if args.duration is None or args.duration <= 0:
                parser.error("--duration must be positive for virtual clients")
            virtual_ssid = args.virtual_ssid or args.ssid
            virtual_security = args.virtual_encryp or args.encryp
            virtual_password = args.virtual_passwd if args.virtual_passwd is not None else args.passwd
            if args.use_existing_sta_list:
                if not any(station.strip() for station in args.existing_sta_list.split(',')):
                    parser.error("--existing_sta_list is required with --use_existing_sta_list")
            else:
                if not args.num_sta or args.num_sta < 1:
                    parser.error("--num_sta must be greater than zero")
                if not virtual_ssid or not virtual_security:
                    parser.error("Virtual station creation requires --virtual_ssid and --virtual_encryp (or --ssid and --encryp)")
                if virtual_security.lower() not in {'open', 'owe'} and not virtual_password:
                    parser.error("--virtual_passwd or --passwd is required unless virtual security is open or OWE")
            youtube_options.update({
                "clients_type": args.clients_type,
                "num_sta": args.num_sta,
                "radio": args.radio,
                "existing_sta_list": args.existing_sta_list,
                "use_existing_sta_list": args.use_existing_sta_list,
                "virtual_network": (virtual_ssid, virtual_security, virtual_password),
            })
        if args.clients_type == 'virtual':
            youtube_options.update(ssid=virtual_ssid, security=virtual_security)
            youtube = Youtube(
                config=not args.use_existing_sta_list, selected_groups=[], selected_profiles=[],
                **youtube_options,
            )
            youtube.run_virtual_test()
            return

        if True:

            if args.expected_passfail_value is not None and args.device_csv_name is not None:
                logging.error("Specify either expected_passfail_value or device_csv_name")
                exit(1)

            group_inputs = (args.group_name, args.profile_name, args.file_name)
            if any(value is not None for value in group_inputs) and not all(
                    value is not None for value in group_inputs):
                parser.error(
                    "--group_name, --profile_name, and --file_name must be provided together")

            if args.group_name is not None:
                args.group_name = args.group_name.strip()
                selected_groups = args.group_name.split(',')
            else:
                selected_groups = []

            if args.profile_name is not None:
                args.profile_name = args.profile_name.strip()
                selected_profiles = args.profile_name.split(',')
            else:
                selected_profiles = []

            if len(selected_groups) != len(selected_profiles):
                logging.error("Number of groups should match number of profiles")
                exit(0)

            elif args.group_name is not None and args.profile_name is not None and args.file_name is not None and args.resources is not None:
                logging.error("Either group name or device list should be entered not both")
                exit(0)
            elif args.ssid is not None and args.profile_name is not None:
                logging.error("Either ssid or profile name should be given")
                exit(0)
            elif args.config and (
                    args.ssid is None or args.encryp is None
                    or (args.passwd is None and args.encryp.lower() not in {"open", "owe"})):
                logging.error("Please provide ssid password and security for configuration of devices")
                exit(0)

            Devices = RealDevice(manager_ip=mgr_ip,
                                 server_ip='192.168.1.61',
                                 ssid_2g='Test Configured',
                                 passwd_2g='',
                                 encryption_2g='',
                                 ssid_5g='Test Configured',
                                 passwd_5g='',
                                 encryption_5g='',
                                 ssid_6g='Test Configured',
                                 passwd_6g='',
                                 encryption_6g='',
                                 selected_bands=['5G'])
            Devices.get_devices()

            # Create a YouTube object with the specified parameters

            youtube = Youtube(
                sta_list=[],
                config=args.config,
                selected_groups=selected_groups,
                selected_profiles=selected_profiles,
                robo_ip=args.robo_ip,
                coordinates_list=args.coordinates,
                angles_list=args.rotations,
                do_robo=args.do_robo,
                cycles=args.cycles,
                do_bandsteering=args.do_bandsteering,
                do_roaming=args.do_roaming,
                roaming_bssids=roaming_bssids,
                per_client_graphs=args.per_client_graphs,
                robo_coordinates_json=robo_coordinates_json,
                measurement_mode=args.measurement_mode,
                bssids=bssids,
                rotations_enabled=rotations_enabled,
                windows_dir=args.windows_dir,
                linux_dir=args.linux_dir,
                mac_dir=args.mac_dir,
                enable_ios=not args.do_robo,
                ios_python=args.ios_python,
                **youtube_options)
            youtube.handle_flask_server()
            args.upstream_port = youtube.change_port_to_ip(args.upstream_port)

            resources = []
            youtube.Devices = Devices
            group_configuration = (
                args.group_name is not None
                and args.file_name is not None
                and args.profile_name is not None
            )
            config_obj = None
            if args.config or group_configuration:
                new_filename = args.file_name.removesuffix(".csv") if args.file_name else None
                config_obj = DeviceConfig.DeviceConfig(
                    lanforge_ip=args.mgr,
                    file_name=new_filename,
                    wait_time=args.wait_time,
                )
                youtube.config_obj = config_obj
                if not args.expected_passfail_value and args.device_csv_name is None:
                    config_obj.device_csv_file(csv_name="device.csv")

            if group_configuration:
                selected_groups = args.group_name.split(',')
                selected_profiles = args.profile_name.split(',')
                config_devices = {}
                for i in range(len(selected_groups)):
                    config_devices[selected_groups[i]] = selected_profiles[i]

                config_obj.initiate_group()

                asyncio.run(config_obj.connectivity(config_devices))

                adbresponse = config_obj.adb_obj.get_devices()
                resource_manager = config_obj.laptop_obj.get_devices()
                all_res = {}
                df1 = config_obj.display_groups(config_obj.groups)
                groups_list = df1.to_dict(orient='list')
                group_devices = {}

                for adb in adbresponse:
                    group_devices[adb['serial']] = adb['eid']
                for res in resource_manager:
                    all_res[res['hostname']] = res['shelf'] + '.' + res['resource']
                eid_list = []
                for grp_name in groups_list.keys():
                    for g_name in selected_groups:
                        if grp_name == g_name:
                            for j in groups_list[grp_name]:
                                if j in group_devices.keys():
                                    eid_list.append(group_devices[j])
                                elif j in all_res.keys():
                                    eid_list.append(all_res[j])
                args.resources = ",".join(id for id in eid_list)
            else:
                config_dict = {
                    'ssid': args.ssid,
                    'passwd': args.passwd,
                    'enc': args.encryp,
                    'eap_method': args.eap_method,
                    'eap_identity': args.eap_identity,
                    'ieee80211': args.ieee8021x,
                    'ieee80211u': args.ieee80211u,
                    'ieee80211w': args.ieee80211w,
                    'enable_pkc': args.enable_pkc,
                    'bss_transition': args.bss_transition,
                    'power_save': args.power_save,
                    'disable_ofdma': args.disable_ofdma,
                    'roam_ft_ds': args.roam_ft_ds,
                    'key_management': args.key_management,
                    'pairwise': args.pairwise,
                    'private_key': args.private_key,
                    'ca_cert': args.ca_cert,
                    'client_cert': args.client_cert,
                    'pk_passwd': args.pk_passwd,
                    'pac_file': args.pac_file,
                    'server_ip': args.upstream_port,
                }
                if args.resources:
                    if args.config:
                        dev_list = args.resources.split(',')
                        asyncio.run(config_obj.connectivity(device_list=dev_list, wifi_config=config_dict))
                elif args.config:
                    all_devices = config_obj.get_all_devices()
                    device_list = []
                    for device in all_devices:
                        if device["type"] != 'laptop':
                            device_list.append(device["shelf"] + '.' + device["resource"] + " " + device["serial"])
                        elif device["type"] == 'laptop':
                            device_list.append(device["shelf"] + '.' + device["resource"] + " " + device["hostname"])

                    print("Available devices:")
                    for device in device_list:
                        print(device)

                    args.resources = input("Enter the desired resources to run the test:")
                    dev1_list = args.resources.split(',')
                    asyncio.run(config_obj.connectivity(device_list=dev1_list, wifi_config=config_dict))

            if not do_webUI:
                if args.resources:
                    resources = [r.strip() for r in args.resources.split(',')]
                    resources = [r for r in resources if len(r.split('.')) > 1]

                    youtube.select_real_devices(real_devices=Devices, real_sta_list=resources, base_interop_obj=Devices)

                else:
                    youtube.select_real_devices(real_devices=Devices)
            else:
                resources = [r.strip() for r in args.resources.split(',')]

                extracted_parts = [res.split('.')[:2] for res in resources]
                formatted_parts = ['.'.join(parts) for parts in extracted_parts]
                youtube.select_real_devices(real_devices=Devices, real_sta_list=formatted_parts, base_interop_obj=Devices)

            if args.iot_test:
                start_iot_thread(args)

            # Perform pre-test cleanup if not skipped
            if not args.no_pre_cleanup:
                youtube.cleanup()

            # Check if the required tab exists, and exit if not
            if not youtube.check_tab_exists():
                logging.error('Generic Tab is not available.\nAborting the test.')
                exit(0)

            if len(youtube.real_sta_list) > 0:
                logging.info(
                    "Creating YouTube endpoints for selected interfaces: %s",
                    ", ".join(youtube.real_sta_list),
                )
                youtube.create_generic_endp()
            else:
                logging.error("No usable real devices are available")
                exit(0)

            if youtube.mixed:
                youtube.prepare_virtual_clients()

            if args.do_webUI:
                youtube.update_webui()

            if is_continuous_run:
                logging.info("YouTube streaming will run until all robot cycles finish")
            else:
                logging.info(
                    "YouTube streaming is configured to run for %d minute(s)",
                    duration,
                )

            logging.info("Waiting 10 seconds before starting YouTube streaming")
            youtube.wait_stop_aware(10, "before YouTube streaming started")

            # Start only the optional monitoring requested for this test.
            if not args.do_robo:
                youtube.start_connectivity_monitoring(args)

            youtube.start_time = datetime.now()
            if args.do_robo:
                if is_continuous_run:
                    youtube.perform_robo_bandsteering_test(args)
                else:
                    youtube.perform_robo_test(args)
            else:
                youtube.start_generic()
                youtube.start_ios_automations()
                end_time = datetime.now() + timedelta(minutes=args.duration)
                if youtube.mixed:
                    youtube.start_virtual_cxs()

                while (datetime.now() < end_time or not youtube.check_gen_cx()
                       or youtube.ios_automations_running()) and not youtube.stop_signal:
                    if (youtube.ios and not youtube.mixed and not youtube.generic_endps_profile.created_endp
                            and not youtube.ios_automations_running()):
                        logging.info("All iOS tests have ended and no other devices are selected. Ending the test.")
                        break
                    if youtube.mixed and datetime.now() >= end_time:
                        youtube.stop_virtual_cxs()
                    youtube.monitor_endpoint_status_changes()
                    time.sleep(1)

                if youtube.mixed:
                    youtube.stop_virtual_cxs()
                if not youtube.stop_signal:
                    youtube.generic_endps_profile.stop_cx()
                logging.info(
                    "YouTube streaming finished at %s",
                    datetime.now().astimezone().isoformat(timespec="seconds"),
                )

            if args.iot_test and args.iot_testname:
                base = os.path.join("results", args.iot_testname)
                p = os.path.join(base, "iot_summary.json")
                if os.path.exists(p):
                    with open(p) as f:
                        iot_summary = json.load(f)

            logging.info("Stopping the YouTube test")
    except WebUIStopRequested:
        logging.info(
            "WebUI stop acknowledged during endpoint retry; entering report generation."
        )
    except AllEndpointsUnreachable as exc:
        logging.error("%s; entering report generation.", exc)
    except Exception as e:
        logging.error(f"Error occured {e}")
        tb_str = traceback.format_exc()  # capture traceback as string
        logger.error("An exception occurred:\n%s", tb_str)
    finally:
        if (
            args is not None
            and youtube is not None
            and not ('--help' in sys.argv or '-h' in sys.argv)
        ):
            youtube.finalize_test_run(args, iot_summary=iot_summary)
            logging.info(
                "YouTube test and report generation completed at %s",
                datetime.now().astimezone().isoformat(timespec="seconds"),
            )


if __name__ == "__main__":
    main()
