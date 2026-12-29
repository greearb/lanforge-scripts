#!/usr/bin/env python3
"""
NAME:       lf_interop_qos.py

PURPOSE:    lf_interop_qos.py will provide the available devices and allows user to run the qos traffic
            with particular tos on particular devices in upload, download directions.

NOTES:      1. Use './lf_interop_qos.py --help' to see command line usage and options
            2. Please pass tos in CAPITALS as shown :"BK,VI,BE,VO"
            3. Please enter the download or upload rate in bps
            4. After passing cli, a list will be displayed on terminal which contains available resources to run test.
            The following sentence will be displayed
            Enter the desired resources to run the test:
            Please enter the port numbers seperated by commas ','.
            Example:
            Enter the desired resources to run the test:1.10,1.11,1.12,1.13,1.202,1.203,1.303

EXAMPLES:   # Command Line Interface to run download scenario with tos : Voice
            ./lf_interop_qos.py --ap_name Cisco --mgr 192.168.209.223 --mgr_port 8080 --ssid Cisco
                --passwd cisco@123 --security wpa2 --upstream eth1 --test_duration 1m --download 1000000 --upload 0
                --traffic_type lf_udp --tos "VO"

            # Command Line Interface to run download scenario with tos : Voice and Video
            ./lf_interop_qos.py --ap_name Cisco --mgr 192.168.209.223 --mgr_port 8080 --ssid Cisco
                --passwd cisco@123 --security wpa2 --upstream eth1 --test_duration 1m --download 1000000 --upload 0
                --traffic_type lf_udp --tos "VO,VI"

            # Load scenario with tos : Background, Besteffort, Video and Voice
            ./lf_interop_qos.py --ap_name Cisco --mgr 192.168.209.223 --mgr_port 8080 --ssid Cisco
                --passwd cisco@123 --security wpa2 --upstream eth1 --test_duration 1m --download 0 --upload 1000000
                --traffic_type lf_udp --tos "BK,BE,VI,VO"

            # Command Line Interface to run bi-directional scenario with tos : Video and Voice
            ./lf_interop_qos.py --ap_name Cisco --mgr 192.168.209.223 --mgr_port 8080 --ssid Cisco
                --passwd cisco@123 --security wpa2 --upstream eth1 --test_duration 1m --download 1000000 --upload 1000000
                --traffic_type lf_udp --tos "VI,VO"

            # Command Line Interface to run upload scenario by setting the same expected Pass/Fail value for all devices
            ./lf_interop_qos.py  --ap_name Cisco --mgr 192.168.244.97 --test_duration 1m --upstream_port eth1 --upload 1000000
                --mgr_port 8080 --traffic_type lf_udp --tos "VI,VO,BE,BK" --ssid DLI-LPC992 --passwd Password@123
                --security wpa2 --expected_passfail_value 0.3

            # Command Line Interface to run upload scenario by setting device specific Pass/Fail values in the csv file
            ./lf_interop_qos.py  --ap_name Cisco --mgr 192.168.244.97 --test_duration 1m --upstream_port eth1 --upload 1000000
                --mgr_port 8080 --traffic_type lf_udp --tos "VI,VO,BE,BK" --ssid DLI-LPC992 --passwd Password@123
                --security wpa2 --device_csv_name device_config.csv

            # Command Line Interface to run upload scenario by Configuring Real Devices with SSID, Password, and Security
            ./lf_interop_qos.py  --ap_name Cisco --mgr 192.168.244.97 --test_duration 1m --upstream_port eth1 --upload 1000000
                --mgr_port 8080 --traffic_type lf_udp --tos "VI,VO,BE,BK" --ssid DLI-LPC992 --passwd Password@123
                --security wpa2 --config

            # Command Line Interface to run upload scenario by setting the same expected Pass/Fail value for all devices with configuration
            ./lf_interop_qos.py  --ap_name Cisco --mgr 192.168.244.97 --test_duration 1m --upstream_port eth1 --upload 1000000
                --mgr_port 8080 --traffic_type lf_udp --tos "VI,VO,BE,BK" --ssid DLI-LPC992 --passwd Password@123
                --security wpa2 --config --expected_passfail_value 0.3

            # Command Line Interface to run upload scenario by Configuring Devices in Groups with Specific Profiles
            ./lf_interop_qos.py  --ap_name Cisco --mgr 192.168.244.97 --test_duration 1m --upstream_port eth1 --upload 1000000
                --mgr_port 8080 --traffic_type lf_udp --tos "VI,VO,BE,BK" --file_name g219 --group_name grp1 --profile_name Open3

            # Command Line Interface to run upload scenario by Configuring Devices in Groups with Specific Profiles with expected Pass/Fail values
            ./lf_interop_qos.py  --ap_name Cisco --mgr 192.168.244.97 --test_duration 1m --upstream_port eth1 --upload 1000000
                --mgr_port 8080 --traffic_type lf_udp --tos "VI,VO,BE,BK" --file_name g219 --group_name grp1 --profile_name Open3
                --expected_passfail_value 0.3 --wait_time 30

            # Command Line Interface to run the Test along with IOT without device list
            ./lf_interop_qos.py --mgr 192.168.207.78 --upstream_port eth1 --security None --ssid "NETGEAR_2G_wpa2" --passwd "" --traffic_type lf_tcp --download 10000000
                --upload 0 --test_duration 1m --tos VO,VI,BE,BK --device_list 1.5,1.13
                --iot_test --iot_testname "IotTest" --iot_delay 5

            # Command Line Interface to run the Test along with IOT with device list
            ./lf_interop_qos.py --mgr 192.168.207.78 --upstream_port eth1 --security None --ssid "NETGEAR_2G_wpa2" --passwd "" --traffic_type lf_tcp --download 10000000
                --upload 0 --test_duration 1m --tos VO,VI,BE,BK --device_list 1.13 --iot_test --iot_ip 127.0.0.1 --iot_port 8000 --iot_iterations 1
                --iot_delay 5 --iot_device_list "switch.smart_plug_1_socket_1" --iot_testname "QosWithIot" --iot_increment ""

            # Command Line Interface to run the QOS Test along with Robot by enabling rotation at the specified coordinates
            ./lf_interop_qos.py  --ap_name Cisco --mgr 192.168.207.78 --test_duration 1m --upstream_port eth1 --upload 1000000 --mgr_port 8080 --traffic_type lf_udp
                --tos "VI,VO,BE,BK" --ssid DLI-LPC992 --passwd Password@123 --security wpa2 --robot_ip 192.168.204.101 --rotation 30,90 --coordinate 3,4 --robot_test

            # Command Line Interface to run the QOS Test along with Robot at the specified coordinates without any rotation
            ./lf_interop_qos.py  --ap_name Cisco --mgr 192.168.207.78 --test_duration 1m --upstream_port eth1 --upload 1000000 --mgr_port 8080 --traffic_type lf_udp
                --tos "VI,VO,BE,BK" --ssid DLI-LPC992 --passwd Password@123 --security wpa2 --robot_ip 192.168.204.101 --coordinate 3,4 --robot_test

            # Command Line Interface to run the QOS Test along with Robot by enabling band steering at the specified coordinates.
            ./lf_interop_qos.py  --ap_name Cisco --mgr 192.168.207.78 --test_duration 1m --upstream_port eth1 --upload 1000000 --mgr_port 8080 --traffic_type lf_udp
                --tos "VI,VO,BE,BK" --ssid DLI-LPC992 --passwd Password@123 --security wpa2 --robot_ip 192.168.204.101 --coordinate 3,4 --robot_test --do_bandsteering
                --cycles 1 --bssids 7a:1d:35:c8:da:b9

            # Command Line Interface to run the QOS Test along with Robot roaming between nodes at the specified coordinates.
            ./lf_interop_qos.py  --ap_name Cisco --mgr 192.168.207.78 --upstream_port eth1 --upload 1000000 --mgr_port 8080 --traffic_type lf_udp
                --tos "VI,VO,BE,BK" --ssid DLI-LPC992 --passwd Password@123 --security wpa2 --robot_ip 192.168.204.101 --coordinate root,node1,node2 --robot_test --do_roaming
                --cycles 2 --bssids '{"root":{"2g":"94:A6:7E:74:26:11","5g":"94:A6:7E:74:26:12"},"node1":{"2g":"94:A6:7E:74:26:21","5g":"94:A6:7E:74:26:22"}}'

            # Command Line Interface to run the QOS Test along with Robot roaming between nodes on the given devices with background ping, wifi analysis and per client graphs.
            python3 lf_interop_qos.py --ap_name Cisco --mgr 192.168.206.99 --upstream_port eth1 --upload 10000000 --mgr_port 8080
                --traffic_type lf_udp --tos "VI,VO,BE,BK" --ssid DLI-LPC992 --passwd Password@123 --security wpa2 --robot_ip 192.168.204.87
                --coordinate 10,3 --robot_test --do_roaming --cycles 5 --device_list 1.12,1.13 --wifi_analysis --enable_bg_ping --per_client_graphs
                --bssids '{"root":{"2g":"8C:90:2D:26:15:66","5g":"8C:90:2D:26:15:67"},"node1":{"2g":"8C:90:2D:26:16:26","5g":"8C:90:2D:26:16:27"}}'

            # Command Line Interface to run the QOS Test along with Robot roaming, embedding robot markers on a floor-plan image via --robo_coordinates_json from webui
            python3 -u lf_interop_qos.py --mgr 192.168.206.99 --upstream_port 1.eth1 --security None --ssid "VOYAGER" --passwd "" --traffic_type lf_tcp
                --download 10000000 --upload 0 --tos VO,VI,BE,BK --device_list 1.65 --test_name qos4567
                --result_dir /home/litin/Document/local/interop-webGUI/results/qos4567 --dowebgui True --robot_test --coordinate 31,26
                --robot_ip 192.168.204.74 --do_roaming --cycles 1 --duration_to_skip 60
                --bssids '{"root":{"2g":"8C:90:2D:26:15:66","5g":"8C:90:2D:26:15:67"},"node1":{"2g":"8C:90:2D:26:16:26","5g":"8C:90:2D:26:16:27"}}'
                --robo_coordinates_json '{"floors": {"f1": {"real_devices": {}, "robo_coordinates": {
                "10": {"x": 521.9096472062139, "y": 633.1044769417636, "os_type": null, "device_selected": "false"},
                "13": {"x": 339.35399782162926, "y": 342.4128711006383, "os_type": null, "device_selected": "false"},
                "26": {"x": 1154.0183725509348, "y": 595.2104375433465, "os_type": null, "device_selected": "true"},
                "27": {"x": 981.7113780904756, "y": 173.25908407378714, "os_type": null, "device_selected": "false"},
                "31": {"x": 253.39818386169136, "y": 703.859571239958, "os_type": null, "device_selected": "true"}},
                "ap": {}, "lanforge": {}, "image_details": {"bg_img": "floor_plan_small_cs.png", "width": 1720, "height": 1030}}},
                "background_image_details": {"bg_img": "floor_plan_small_cs.png", "width": 1720, "height": 1030}}'

            # Command Line Interface to run upload scenario for Real clients with background ping and wifi analysis
            python3 lf_interop_qos.py --mgr 192.168.207.75 --upstream_port eth1 --tos "BK,BE,VI,VO" --traffic_type lf_udp
                --download 0 --upload 10000000 --test_duration 2m --enable_bg_ping --wifi_analysis

            # Command Line Interface to run download scenario for Real clients with background ping and wifi analysis
            python3 lf_interop_qos.py --mgr 192.168.207.75 --upstream_port eth1 --tos "BK,BE,VI,VO" --traffic_type lf_udp
                --download 10000000 --upload 0 --test_duration 2m --enable_bg_ping --wifi_analysis

SCRIPT_CLASSIFICATION:
            Test

SCRIPT_CATEGORIES:
            Performance,  Functional, Report Generation

STATUS:     BETA RELEASE

VERIFIED_ON:
            Working date:   26/07/2023
            Build version:  5.4.8
            Kernel version: 6.2.16+

LICENSE:    Free to distribute and modify. LANforge systems must be licensed.
            Copyright (C) 2020-2026 Candela Technologies Inc
"""

from lf_base_robo import RobotClass
from lf_floor_plan_markers import FloorPlanMarkers
import time
import argparse
import base64
import sys
import os
import pandas as pd
import importlib
import itertools
import copy
import logging
import json
import shutil
import asyncio
import csv
import re
from datetime import datetime, timedelta
from collections import defaultdict
import threading
from collections import OrderedDict, Counter

if sys.version_info[0] != 3:
    print("This script requires Python 3")
    exit(1)

if 'py-json' not in sys.path:
    sys.path.append(os.path.join(os.path.abspath('..'), 'py-json'))

# For whatever reason this import is required to run....but isn't directly used
from LANforge import LFUtils  # noqa: F401
realm = importlib.import_module("py-json.realm")
Realm = realm.Realm
# legacy PNG charts: only used for the legacy report objects lf_mixed_traffic / lf_multi_traffic / throughput_webgui hand in (see graph_classes())
from lf_graph import lf_bar_graph, lf_bar_graph_horizontal  # noqa: E402
# Modern reporting (report_v2): the same report / chart modules lf_ftp.py and lf_interop_throughput.py use
from report_v2.lf_report_v2 import lf_report as lf_report_modern  # noqa: E402
from report_v2 import lf_graph_v2  # noqa: E402
from lf_wifi_msgs import ClientAnalysis  # noqa: E402

logger = logging.getLogger(__name__)
lf_logger_config = importlib.import_module("py-scripts.lf_logger_config")
# Importing DeviceConfig to apply device configurations for ADB devices and laptops
DeviceConfig = importlib.import_module("py-scripts.DeviceConfig")
# Background ping on the real clients (--enable_bg_ping), same as lf_interop_throughput.py
lf_interop_ping = importlib.import_module("py-scripts.lf_interop_ping")

iot_scripts_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../local/interop-webGUI/IoT/scripts/"))
if os.path.exists(iot_scripts_path):
    sys.path.insert(0, iot_scripts_path)
    from test_automation import Automation  # noqa: E402


class ThroughputQOS(Realm):
    def __init__(self,
                 tos,
                 ssid=None,
                 security=None,
                 password=None,
                 name_prefix=None,
                 upstream=None,
                 num_stations=10,
                 host="localhost",
                 file_name=None,
                 profile_name=None,
                 group_name=None,
                 port=8080,
                 test_name=None,
                 device_list=None,
                 result_dir=None,
                 ap_name="",
                 traffic_type=None,
                 direction="",
                 side_a_min_rate=0, side_a_max_rate=0,
                 side_b_min_rate=56, side_b_max_rate=0,
                 number_template="00000",
                 test_duration="2m",
                 use_ht160=False,
                 _debug_on=False,
                 _exit_on_error=False,
                 _exit_on_fail=False,
                 dowebgui=False,
                 ip="localhost",
                 user_list=None,
                 real_client_list=None,
                 real_client_list1=None,
                 hw_list=None,
                 laptop_list=None,
                 android_list=None,
                 mac_list=None,
                 windows_list=None,
                 linux_list=None,
                 total_resources_list=None,
                 working_resources_list=None,
                 hostname_list=None,
                 username_list=None,
                 eid_list=None,
                 devices_available=None,
                 input_devices_list=None,
                 mac_id1_list=None,
                 mac_id_list=None,
                 eap_method=None,
                 eap_identity=None,
                 ieee80211=None,
                 ieee80211u=None,
                 ieee80211w=None,
                 enable_pkc=None,
                 bss_transition=None,
                 power_save=None,
                 disable_ofdma=None,
                 roam_ft_ds=None,
                 key_management=None,
                 pairwise=None,
                 private_key=None,
                 ca_cert=None,
                 client_cert=None,
                 pk_passwd=None,
                 pac_file=None,
                 config=False,
                 csv_direction=None,
                 expected_passfail_val=None,
                 csv_name=None,
                 wait_time=60,
                 get_live_view=False,
                 total_floors=0,
                 robot_test=False,
                 robot_ip=None,
                 coordinate=None,
                 rotation=None,
                 rotation_enabled=None,
                 angle_list=None,
                 do_bandsteering=False,
                 do_roaming=False,
                 cycles=None,
                 bssids=None,
                 roaming_bssids=None,
                 duration_to_skip=None,
                 robo_coordinates_json=None,
                 per_client_graphs=False,
                 measurement_mode="per_point"):
        super().__init__(lfclient_host=host,
                         lfclient_port=port)
        self.ssid_list = []
        self.upstream = upstream
        self.host = host
        self.port = port
        self.test_name = test_name
        self.device_list = device_list if device_list else []
        self.result_dir = result_dir
        self.ssid = ssid
        self.security = security
        self.password = password
        self.num_stations = num_stations
        self.ap_name = ap_name
        self.traffic_type = traffic_type
        self.direction = direction
        self.tos = tos.split(",")
        self.number_template = number_template
        self.debug = _debug_on
        self.name_prefix = name_prefix
        self.test_duration = test_duration
        self.station_profile = self.new_station_profile()
        self.cx_profile = self.new_l3_cx_profile()
        self.station_profile.lfclient_url = self.lfclient_url
        self.station_profile.ssid = self.ssid
        self.station_profile.ssid_pass = self.password
        self.station_profile.security = self.security
        self.station_profile.number_template_ = self.number_template
        self.station_profile.debug = self.debug
        self.station_profile.use_ht160 = use_ht160
        self.cx_profile.host = self.host
        self.cx_profile.port = self.port
        self.cx_profile.name_prefix = self.name_prefix
        self.cx_profile.side_a_min_bps = side_a_min_rate
        self.cx_profile.side_a_max_bps = side_a_max_rate
        self.cx_profile.side_b_min_bps = side_b_min_rate
        self.cx_profile.side_b_max_bps = side_b_max_rate
        self.hw_list = hw_list if hw_list else []
        self.laptop_list = laptop_list if laptop_list else []
        self.android_list = android_list if android_list else []
        self.mac_list = mac_list if mac_list else []
        self.windows_list = windows_list if windows_list else []
        self.linux_list = linux_list if linux_list else []
        self.total_resources_list = total_resources_list if total_resources_list else []
        self.working_resources_list = working_resources_list if working_resources_list else []
        self.hostname_list = hostname_list if hostname_list else []
        self.username_list = username_list if username_list else []
        self.eid_list = eid_list if eid_list else []
        self.devices_available = devices_available if devices_available else []
        self.input_devices_list = input_devices_list if input_devices_list else []
        self.real_client_list = real_client_list if real_client_list else []
        self.real_client_list1 = real_client_list1 if real_client_list1 else []
        self.user_list = user_list if user_list else []
        self.mac_id_list = mac_id_list if mac_id_list else []
        self.mac_id1_list = mac_id1_list if mac_id1_list else []
        self.dowebgui = dowebgui
        self.ip = ip
        self.device_found = False
        self.profile_name = profile_name
        self.file_name = file_name
        self.group_name = group_name
        self.eap_method = eap_method
        self.eap_identity = eap_identity
        self.ieee80211 = ieee80211
        self.ieee80211u = ieee80211u
        self.ieee80211w = ieee80211w
        self.enable_pkc = enable_pkc
        self.bss_transition = bss_transition
        self.power_save = power_save
        self.disable_ofdma = disable_ofdma
        self.roam_ft_ds = roam_ft_ds
        self.key_management = key_management
        self.pairwise = pairwise
        self.private_key = private_key
        self.ca_cert = ca_cert
        self.client_cert = client_cert
        self.pk_passwd = pk_passwd
        self.pac_file = pac_file
        self.csv_direction = csv_direction
        self.expected_passfail_val = expected_passfail_val
        self.csv_name = csv_name
        self.wait_time = wait_time
        self.group_device_map = {}
        self.config = config
        self.get_live_view = get_live_view
        self.total_floors = total_floors
        self.qos_data = {}
        self.throughput_data = []
        self.band_steering_df = []
        self.missing_cx_logged = set()
        self.missing_signal_logged = set()
        self.cx_endpoint_lookup_failed_logged = set()
        self.cx_not_running_logged = set()
        self.monitor_start_time = None
        self.device_issue_log = []
        self.actual_monitoring_duration_seconds = 0
        self.all_devices_stopped = False
        self.do_bandsteering = do_bandsteering
        self.do_roaming = do_roaming
        self.per_client_graphs = per_client_graphs
        # measurement mode: 'per_point' runs traffic at each point, 'continuous' keeps it running while the robot moves.
        # Band steering and roaming always move continuously; do_bandsteering/do_roaming only add their own tracking report.
        self.is_continuous_run = do_bandsteering or do_roaming or (robot_test and measurement_mode == "continuous")
        self.cycle_log = []
        self.bssids = bssids.split(",") if bssids else []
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
        # Modern real-client report: only main() turns real_modern on (standalone real run or continuous robot run), so direct callers
        # (lf_mixed_traffic / lf_multi_traffic / webgui) keep the existing report content. The ping / wifi analysis objects stay None
        # unless main() starts them (--enable_bg_ping / --wifi_analysis), which also keeps this object picklable for lf_mixed_traffic.
        self.real_modern = False
        self.background_ping = None
        self.wifi_analysis = None
        self.wifi_analysis_stats = {}
        self.wifi_analysis_log = None
        self.wifi_analysis_monitoring = False
        # Initializing robot test parameters
        self.robot_test = robot_test
        self.cycles = cycles
        if robot_test:
            if self.dowebgui:
                self.get_live_view = True if not self.is_continuous_run else False
            self.robot_ip = robot_ip
            self.coordinate = coordinate
            self.rotation = rotation
            self.test_stopped_by_user = False
            self.coordinate_list = coordinate.split(',')
            self.rotation_list = rotation.split(',')
            self.current_coordinate = None
            self.current_angle = None
            self.angle_list = angle_list
            self.rotation_enabled = rotation_enabled
            self.robot = RobotClass(robo_ip=self.robot_ip, angle_list=self.angle_list)
            self.last_rotated_angles = []
            self.charge_point_name = None
            self.robot.coordinate_list = self.coordinate_list
            self.robot.time_to_reach = duration_to_skip
            self.robot.total_cycles = cycles
        self.robo_coordinates = FloorPlanMarkers(robo_coordinates_json, selected_coordinates=self.coordinate_list if robot_test else None)

    def os_type(self):
        response = self.json_get("/resource/all")
        for key, value in response.items():
            if key == "resources":
                for element in value:
                    for _a, b in element.items():
                        if "Apple" in b['hw version']:
                            if b['kernel'] == '':
                                self.hw_list.append('iOS')
                            else:
                                self.hw_list.append(b['hw version'])
                        else:
                            self.hw_list.append(b['hw version'])
        for hw_version in self.hw_list:
            if "Win" in hw_version:
                self.windows_list.append(hw_version)
            elif "Linux" in hw_version:
                self.linux_list.append(hw_version)
            elif "Apple" in hw_version:
                self.mac_list.append(hw_version)
            elif "iOS" in hw_version:
                self.mac_list.append(hw_version)
            else:
                if hw_version != "":
                    self.android_list.append(hw_version)
        self.laptop_list = self.windows_list + self.linux_list + self.mac_list

    def phantom_check(self):
        obj = DeviceConfig.DeviceConfig(lanforge_ip=self.host, file_name=self.file_name, wait_time=self.wait_time)
        config_devices = {}
        upstream = self.change_port_to_ip(self.upstream)
        config_dict = {
            'ssid': self.ssid,
            'passwd': self.password,
            'enc': self.security,
            'eap_method': self.eap_method,
            'eap_identity': self.eap_identity,
            'ieee80211': self.ieee80211,
            'ieee80211u': self.ieee80211u,
            'ieee80211w': self.ieee80211w,
            'enable_pkc': self.enable_pkc,
            'bss_transition': self.bss_transition,
            'power_save': self.power_save,
            'disable_ofdma': self.disable_ofdma,
            'roam_ft_ds': self.roam_ft_ds,
            'key_management': self.key_management,
            'pairwise': self.pairwise,
            'private_key': self.private_key,
            'ca_cert': self.ca_cert,
            'client_cert': self.client_cert,
            'pk_passwd': self.pk_passwd,
            'pac_file': self.pac_file,
            'server_ip': upstream,
        }
        # Case 1: Group name, file name, and profile name are provided
        if self.group_name and self.file_name and self.device_list == [] and self.profile_name:
            selected_groups = self.group_name.split(',')
            selected_profiles = self.profile_name.split(',')
            for i in range(len(selected_groups)):
                config_devices[selected_groups[i]] = selected_profiles[i]
            obj.initiate_group()
            self.group_device_map = obj.get_groups_devices(data=selected_groups, groupdevmap=True)
            # Configure devices in the selected group with the selected profile
            self.device_list = asyncio.run(obj.connectivity(config=config_devices, upstream=upstream))
        # Case 2: Device list is already provided
        elif self.device_list != []:
            all_devices = obj.get_all_devices()
            self.device_list = self.device_list.split(',')
            # If config is false, the test will exclude all inactive devices
            if self.config:
                # If config is True, attempt to bring up all devices in the list and perform tests on those that become active
                # Configure devices in the device list with the provided SSID, Password and Security
                self.device_list = asyncio.run(obj.connectivity(device_list=self.device_list, wifi_config=config_dict))
        # Case 3: Device list is empty but config flag is True — prompt the user to input device details for configuration
        elif self.device_list == [] and self.config:
            all_devices = obj.get_all_devices()
            device_list = []
            for device in all_devices:
                if device["type"] == 'laptop':
                    device_list.append(device["shelf"] + '.' + device["resource"] + " " + device["hostname"])
                else:
                    device_list.append(device["eid"] + " " + device["serial"])
            logger.info(f"Available devices: {device_list}")
            self.device_list = input("Enter the desired resources to run the test:").split(',')

            if self.config:
                # Configure devices entered by the user with the provided SSID, Password and Security
                self.device_list = asyncio.run(obj.connectivity(device_list=self.device_list, wifi_config=config_dict))
        port_eid_list, same_eid_list, original_port_list = [], [], []
        response = self.json_get("/resource/all")
        for key, value in response.items():
            if key == "resources":
                for element in value:
                    for _a, b in element.items():
                        if b['phantom'] is False:
                            self.working_resources_list.append(b["hw version"])
                            if "Win" in b['hw version']:
                                self.eid_list.append(b['eid'])
                                self.windows_list.append(b['hw version'])
                                self.devices_available.append(b['eid'] + " " + 'Win' + " " + b['hostname'])
                            elif "Linux" in b['hw version']:
                                if ('ct' not in b['hostname']):
                                    if ('lf' not in b['hostname']):
                                        self.eid_list.append(b['eid'])
                                        self.linux_list.append(b['hw version'])
                                        self.devices_available.append(b['eid'] + " " + 'Lin' + " " + b['hostname'])
                            elif "Apple" in b['hw version']:
                                if b['kernel'] == '':
                                    self.eid_list.append(b['eid'])
                                    self.mac_list.append(b['hw version'])
                                    self.devices_available.append(b['eid'] + " " + 'iOS' + " " + b['hostname'])
                                else:
                                    self.eid_list.append(b['eid'])
                                    self.mac_list.append(b['hw version'])
                                    self.devices_available.append(b['eid'] + " " + 'Mac' + " " + b['hostname'])
                            else:
                                self.eid_list.append(b['eid'])
                                self.android_list.append(b['hw version'])
                                self.devices_available.append(b['eid'] + " " + 'android' + " " + b['user'])

        # All the available resources are fetched from resource mgr tab ----

        response_port = self.json_get("/port/all")

        for interface in response_port['interfaces']:
            for port, port_data in interface.items():
                if (not port_data['phantom'] and not port_data['down'] and port_data['parent dev'] == "wiphy0" and port_data['alias'] != 'p2p0'):
                    for id in self.eid_list:
                        if (id + '.' in port):
                            original_port_list.append(port)
                            port_eid_list.append(str(self.name_to_eid(port)[0]) + '.' + str(self.name_to_eid(port)[1]))
                            self.mac_id1_list.append(str(self.name_to_eid(port)[0]) + '.' + str(self.name_to_eid(port)[1]) + ' ' + port_data['mac'])

        for i in range(len(self.eid_list)):
            for j in range(len(port_eid_list)):
                if self.eid_list[i] == port_eid_list[j]:
                    same_eid_list.append(self.eid_list[i])
        same_eid_list = [_eid + ' ' for _eid in same_eid_list]

        # All the available ports from port manager are fetched from port manager tab ---

        for eid in same_eid_list:
            for device in self.devices_available:
                if eid in device:
                    print(eid + ' ' + device)
                    if device not in self.user_list:
                        self.user_list.append(device)
        # checking for the availability of selected devices to run test
        obj.adb_obj.get_devices()
        logging.info(self.user_list)
        # Case 4: Config is False, no device list is provided, and no group is selected
        if self.config is False and len(self.device_list) == 0 and self.group_name is None:
            logger.info("AVAILABLE DEVICES TO RUN TEST : {}".format(self.user_list))
            # Prompt the user to manually input devices for running the test
            self.device_list = input("Enter the desired resources to run the test:").split(',')
        if len(self.device_list) == 0:
            devices_list = ""

        if len(self.device_list) != 0:
            devices_list = self.device_list
            available_list = []
            not_available = []
            for input_device in devices_list:
                found = False
                for device in self.devices_available:
                    if input_device + " " in device:
                        available_list.append(input_device)
                        found = True
                        break
                if found is False:
                    not_available.append(input_device)
                    logger.warning(input_device + " is not available to run test")

            if len(available_list) > 0:

                logger.info("Test is initiated on devices: {}".format(available_list))
                devices_list = ','.join(available_list)
                self.device_found = True
            else:
                devices_list = ""
                self.device_found = False
                logger.warning("Test can not be initiated on any selected devices")

        if devices_list == "" or devices_list == ",":
            logger.error("Selected Devices are not available in the lanforge. devices_list: '%s'", devices_list)
            exit(1)
        resource_eid_list = devices_list.split(',')
        logger.info(f"devices list {devices_list}")
        resource_eid_list2 = [eid + ' ' for eid in resource_eid_list]
        resource_eid_list1 = [resource + '.' for resource in resource_eid_list]
        logger.info(f"resource eid list {resource_eid_list}")

        # User desired eids are fetched ---

        for eid in resource_eid_list1:
            for ports_m in original_port_list:
                if eid in ports_m:
                    self.input_devices_list.append(ports_m)
        logger.info("INPUT DEVICES LIST {}".format(self.input_devices_list))

        # user desired real client list 1.1 wlan0 ---

        for i in resource_eid_list2:
            for j in range(len(self.user_list)):
                if i in self.user_list[j]:
                    if self.user_list[j] not in self.real_client_list:
                        self.real_client_list.append(self.user_list[j])
                        self.real_client_list1.append((self.user_list[j])[:25])
        logger.info("REAL CLIENT LIST{}".format(self.real_client_list))

        self.num_stations = len(self.real_client_list)

        for eid in resource_eid_list2:
            for i in self.mac_id1_list:
                if eid in i:
                    self.mac_id_list.append(i.split(' ', 1)[1])
        logger.info("MAC ID LIST {}" .format(self.mac_id_list))
        return self.input_devices_list, self.real_client_list, self.mac_id_list, config_devices
        # user desired real client list 1.1 OnePlus, 1.1 Apple for report generation ---

    def start(self, print_pass=False, print_fail=False):
        if len(self.cx_profile.created_cx) > 0:
            for cx in self.cx_profile.created_cx.keys():
                req_url = "cli-json/set_cx_report_timer"
                data = {
                    "test_mgr": "all",
                    "cx_name": cx,
                    "milliseconds": 1000
                }
                self.json_post(req_url, data)
        self.cx_profile.start_cx()

    def change_port_to_ip(self, upstream_port):
        if upstream_port.count('.') != 3:
            target_port_list = self.name_to_eid(upstream_port)
            shelf, resource, port, _ = target_port_list
            try:
                target_port_ip = self.json_get(f'/port/{shelf}/{resource}/{port}?fields=ip')['interface']['ip']
                upstream_port = target_port_ip
            except Exception:
                logging.warning(f'The upstream port is not an ethernet port. Proceeding with the given upstream_port {upstream_port}.')
            logging.info(f"Upstream port IP {upstream_port}")
        else:
            logging.info(f"Upstream port IP {upstream_port}")

        return upstream_port

    def updating_webui_runningjson(self, obj):
        data = {}
        with open(self.result_dir + "/../../Running_instances/{}_{}_running.json".format(self.host, self.test_name),
                  'r') as file:
            data = json.load(file)
            for key in obj:
                data[key] = obj[key]
        with open(self.result_dir + "/../../Running_instances/{}_{}_running.json".format(self.host, self.test_name),
                  'w') as file:
            json.dump(data, file, indent=4)

    def stop(self):
        self.cx_profile.stop_cx()
        self.station_profile.admin_down()

    def pre_cleanup(self):
        # self.cx_profile.cleanup_prefix()
        self.cx_profile.cleanup()

    def cleanup(self):
        self.cx_profile.cleanup()

    def port_label_from_cx_name(self, cx_name):
        """Extracts the leading resource id (e.g. "1.16") from a CX name for device issue reports."""
        match = re.match(r'^[0-9]+\.[0-9]+', cx_name)
        return match.group() if match else cx_name

    def record_device_issue(self, device, issue, api_response=None):
        """Records a timestamped device issue, later written to the clients_issue.csv."""
        self.device_issue_log.append({
            "Time": datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            "Device": device,
            "Issue": issue,
            "API Response": api_response if api_response is not None else '',
        })

    @staticmethod
    def _parse_float(value):
        """Converts value to float, returning 0.0 when it is blank or non-numeric."""
        if (isinstance(value, str) and not value.replace('.', '', 1).isdigit()) or value is None:
            return 0.0
        return float(value)

    def format_monitoring_duration(self):
        """Formats the actual time spent monitoring as "Xm Ys"."""
        total_seconds = int(self.actual_monitoring_duration_seconds)
        minutes, seconds = divmod(total_seconds, 60)
        return "{}m {}s".format(minutes, seconds)

    def build(self):
        self.create_cx()
        print("cx build finished")

    def create_cx(self):
        direction = ''
        if (int(self.cx_profile.side_b_min_bps)) != 0 and (int(self.cx_profile.side_a_min_bps)) != 0:
            self.direction = "Bi-direction"
            direction = 'Bi-di'
        elif int(self.cx_profile.side_b_min_bps) != 0:
            self.direction = "Download"
            direction = 'DL'
        else:
            if int(self.cx_profile.side_a_min_bps) != 0:
                self.direction = "Upload"
                direction = 'UL'
        traffic_type = (self.traffic_type.strip("lf_")).upper()
        traffic_direction_list, cx_list, traffic_type_list = [], [], []
        for _client in range(len(self.real_client_list)):
            traffic_direction_list.append(direction)
            traffic_type_list.append(traffic_type)
        logger.info("tos: {}".format(self.tos))

        for ip_tos in self.tos:
            for i in self.real_client_list1:
                for j in traffic_direction_list:
                    for k in traffic_type_list:
                        cxs = "%s_%s_%s_%s" % (i, k, j, ip_tos)
                        cx_names = cxs.replace(" ", "")
                cx_list.append(cx_names)
        logger.info('cx_list {}'.format(cx_list))
        count = 0
        for ip_tos in range(len(self.tos)):
            for device in range(len(self.input_devices_list)):
                logger.info("## ip_tos: {}".format(ip_tos))
                logger.info("Creating connections for endpoint type: %s TOS: %s  cx-count: %s" % (
                    self.traffic_type, self.tos[ip_tos], self.cx_profile.get_cx_count()))
                self.cx_profile.create(endp_type=self.traffic_type, side_a=[self.input_devices_list[device]],
                                       side_b=self.upstream,
                                       sleep_time=0, tos=self.tos[ip_tos], cx_name="%s-%i" % (cx_list[count], len(self.cx_profile.created_cx)))
                count += 1
            logger.info("cross connections with TOS type created.")

    def monitor_cx(self):
        """
        This function waits for up to 20 iterations to allow all CXs (connections) to be created.

        If some CXs are still not created after 20 iterations, then the CXs related to that device are removed,
        along with their associated client and MAC entries from all relevant lists.
        """

        max_retry = 20
        current_retry = 0
        while current_retry < max_retry:
            not_running_cx = []
            overallresponse = self.json_get('/cx/all')  # Get all current CXs from the layer-3 tab
            created_cx_list = list(self.cx_profile.created_cx.keys())
            l3_existing_cx = list(overallresponse.keys())
            count_of_cx = 0
            for created_cxs in created_cx_list:
                if created_cxs in l3_existing_cx:
                    count_of_cx += 1
                else:
                    # Extract base device name (e.g., from '1.16androidsamsunga7_UDP_UL_BE-8' to '1.16androidsamsunga7')
                    # to track the whole device if any TOS-based CX fails.
                    not_running_cx.append(created_cxs.split('_')[0])   # CX was not created
            if count_of_cx == len(created_cx_list):
                break
            logger.info(f"Try {current_retry + 1} out of 20: Waiting for the cross-connection to be created.")
            time.sleep(2)
            current_retry += 1
        # A device with several missing CXs (one per TOS) is listed once per missing CX: keep each device once.
        not_running_cx = list(dict.fromkeys(not_running_cx))
        cxs_to_remove = []

        # Collect all CXs related to the failed device (from `not_running_cx`),
        # including those created for other TOS types, and add them to `cxs_to_remove` (each CX once).
        for cx in self.cx_profile.created_cx:
            if any(not_created_cx in cx for not_created_cx in not_running_cx):
                cxs_to_remove.append(cx)

        # Remove each failed CX and delete it from the created CX tracking dictionary.
        for cx in cxs_to_remove:
            logger.info(f"Removing failed CX: {cx}")
            super().rm_cx(cx)
            self.cx_profile.created_cx.pop(cx, None)

        devices_to_be_removed = []
        for item in not_running_cx:
            match = re.match(r'^[0-9.]+', item)
            if match:
                devices_to_be_removed.append(match.group())

        # If there are devices to remove, filter them out from all related client and MAC lists
        # to keep the lists consistent with the currently considered devices.
        if len(devices_to_be_removed) != 0:
            self.real_client_list1 = [item for item in self.real_client_list1 if item.split()[0] not in devices_to_be_removed]
            self.input_devices_list = [item for item in self.input_devices_list if item.split('.')[0] + '.' + item.split('.')[1] not in devices_to_be_removed]
            filtered = [(dev, mac) for dev, mac in zip(self.real_client_list, self.mac_id_list) if dev.split()[0] not in devices_to_be_removed]
            self.real_client_list, self.mac_id_list = zip(*filtered) if filtered else ([], [])
            self.real_client_list = list(self.real_client_list)
            self.mac_id_list = list(self.mac_id_list)
            self.num_stations = len(self.real_client_list)

    def wait_for_any_cx_recovery(self, timeout=40, poll_interval=5):
        """Polls for any CX to reappear (or a user stop) for up to `timeout` seconds.

        Returns True on recovery or stop, False if the timeout elapses with none.
        """
        wait_start = datetime.now()
        cx_list = list(self.cx_profile.created_cx.keys())
        while (datetime.now() - wait_start).total_seconds() < timeout:
            time.sleep(poll_interval)
            if self.dowebgui == "True":
                with open(self.result_dir + "/../../Running_instances/{}_{}_running.json".format(
                        self.ip, self.test_name), 'r') as file:
                    data = json.load(file)
                    if data["status"] != "Running":
                        logger.info("Test is stopped by the user during the device-recovery wait.")
                        self.test_stopped_by_user = True
                        return True
            try:
                # 'endpoint' is a single dict (not a list) when there's only one CX; normalize to a list
                endp_api_url = '/endp/list?fields=rx rate (last),rx drop %25,name'
                endp_response = self.json_get(endp_api_url)
                endpoint_data = endp_response['endpoint']
                l3_endp_data = endpoint_data if isinstance(endpoint_data, list) else [endpoint_data]
                matched_cx = {next(iter(i.items()))[0][0:-2] for i in l3_endp_data}
            except Exception:
                matched_cx = set()
            elapsed = (datetime.now() - wait_start).total_seconds()
            if any(cx in matched_cx for cx in cx_list):
                logger.info("Device(s) responded again after {:.0f}s, resuming.".format(elapsed))
                return True
            logger.warning("Still no devices responding after {:.0f}s, retrying...".format(elapsed))
        return False

    def monitor(self, curr_coordinate=None, curr_rotation=None, monitor_charge_time=None):
        # TODO: Fix this. This is poor style
        throughput, upload, download, upload_throughput, download_throughput, connections_upload, connections_download, avg_upload, avg_download, avg_upload_throughput, avg_download_throughput, connections_download_avg, connections_upload_avg, avg_drop_a, avg_drop_b, dropa_connections, dropb_connections = {  # noqa: E501
        }, [], [], [], [], {}, {}, [], [], [], [], {}, {}, [], [], {}, {}
        if self.robot_test:
            curr_coordinate = self.current_coordinate
        # Initialized seperate variables for average values for report changes
        drop_a, drop_a_per, drop_b, drop_b_per, avg_drop_b_per, avg_drop_a_per = [], [], [], [], [], []
        if (self.test_duration is None) or (int(self.test_duration) <= 1):
            raise ValueError("Monitor test duration should be > 1 second")
        if self.cx_profile.created_cx is None:
            raise ValueError("Monitor needs a list of Layer 3 connections")
        # monitor columns
        start_time = datetime.now()
        if self.is_continuous_run:
            # Band steering/roaming invokes monitor() repeatedly as a per-tick callback within one
            # continuous session, so only set this once for the whole session.
            if self.monitor_start_time is None:
                self.monitor_start_time = start_time
        else:
            # Every other robot_test flow (plain coordinate loop, rotation loop) calls
            # monitor() once per coordinate/rotation, with CXs freshly restarted just before
            # each call - restart the grace period each time instead of only on the very
            # first coordinate.
            self.monitor_start_time = start_time
        test_start_time = datetime.now().strftime("%Y %d %H:%M:%S")
        if not self.is_continuous_run:
            print("Test started at: ", test_start_time)
            print("Monitoring cx and endpoints")
        end_time = start_time + timedelta(seconds=int(self.test_duration))
        if not self.robot_test:
            self.overall = []
            self.df_for_webui = []
        index = -1
        connections_upload = dict.fromkeys(list(self.cx_profile.created_cx.keys()), float(0))
        connections_download = dict.fromkeys(list(self.cx_profile.created_cx.keys()), float(0))
        connections_upload_realtime = dict.fromkeys(list(self.cx_profile.created_cx.keys()), float(0))
        connections_download_realtime = dict.fromkeys(list(self.cx_profile.created_cx.keys()), float(0))
        # Initialize dictionaries for average values of connections (upload, download and drop)
        connections_upload_avg = dict.fromkeys(list(self.cx_profile.created_cx.keys()), float(0))
        connections_download_avg = dict.fromkeys(list(self.cx_profile.created_cx.keys()), float(0))
        dropa_connections = dict.fromkeys(list(self.cx_profile.created_cx.keys()), float(0))
        dropb_connections = dict.fromkeys(list(self.cx_profile.created_cx.keys()), float(0))
        [(upload.append([]), download.append([]), drop_a.append([]), drop_b.append([]), avg_upload.append([]), avg_download.append([]), avg_drop_a.append([]), avg_drop_b.append([])) for i in
         range(len(self.cx_profile.created_cx))]
        if self.dowebgui == "True":
            runtime_dir = self.result_dir
        # added a dictionary to store real time data
        self.real_time_data = {}
        for endp in connections_download_realtime.keys():
            self.real_time_data.update(
                {
                    endp: {
                        'BE': {
                            'time': [],
                            'bps rx a': [],
                            'bps rx b': [],
                            'rx drop % a': [],
                            'rx drop % b': []
                        },
                        'BK': {
                            'time': [],
                            'bps rx a': [],
                            'bps rx b': [],
                            'rx drop % a': [],
                            'rx drop % b': []
                        },
                        'VI': {
                            'time': [],
                            'bps rx a': [],
                            'bps rx b': [],
                            'rx drop % a': [],
                            'rx drop % b': []
                        },
                        'VO': {
                            'time': [],
                            'bps rx a': [],
                            'bps rx b': [],
                            'rx drop % a': [],
                            'rx drop % b': []
                        }
                    }
                }
            )
        previous_time = datetime.now()
        time_break = 0
        # Added background_run to allow the test to continue running, bypassing the duration limit for nile requirement.
        rates_data = defaultdict(list)
        individual_device_data = {}
        cx_list = list(self.cx_profile.created_cx.keys())
        for cx in cx_list:
            columns = ['bps rx a', 'bps rx b']
            individual_device_data[cx] = pd.DataFrame(columns=columns)
        while datetime.now() < end_time or getattr(self, "background_run", None):
            if self.all_devices_stopped:
                # already gave up on recovery earlier; don't re-run the 40s wait on every
                # band-steering/roaming tick
                if self.is_continuous_run:
                    return pd.DataFrame(self.band_steering_df)
                break
            if self.robot_test:
                # monitor_charge_time is None on the bandsteering monitor_function tick, so
                # skip this check instead of crashing on None.
                if self.rotation_enabled and monitor_charge_time is not None:
                    if (datetime.now() - monitor_charge_time).total_seconds() >= 300:
                        logger.info("Checking battery status (5-minute interval)...")
                        pause_start = datetime.now()
                        pause = False
                        # Check battery level: if below 20% robot charges fully before resuming
                        pause, test_stopped_by_user = self.robot.wait_for_battery(stop=self.stop)
                        if test_stopped_by_user:
                            break
                        if pause:
                            # Return robot to the last saved coordinate after charging
                            reached = self.robot.move_to_coordinate(curr_coordinate)
                            if not reached:
                                test_stopped_by_user = True
                                break
                            if self.rotation_enabled:
                                # Restore robot's previous orientation before resuming the test
                                rotation_moni = self.robot.rotate_angle(curr_rotation)
                                if not rotation_moni:
                                    test_stopped_by_user = True
                                    break
                            self.start(False, False)
                            pause_end = datetime.now()
                            charge_pause = pause_end - pause_start
                            end_time += charge_pause
                            # overall_end_time += charge_pause
                            previous_time = datetime.now()
                        monitor_charge_time = datetime.now()
            index += 1
            current_time = datetime.now()
            # removed the fields query from endp so that the cx names will be given in the reponse as keys instead of cx_ids
            t_response = {}
            overallresponse = self.json_get('/cx/all')

            try:
                # for dynamic data, taken rx rate (last) from layer3 endp tab
                # 'endpoint' is a single dict (not a list) when there's only one CX; normalize to a list
                endp_api_url = '/endp/list?fields=rx rate (last),rx drop %25,name'
                endp_response = self.json_get(endp_api_url)
                endpoint_data = endp_response['endpoint']
                l3_endp_data = endpoint_data if isinstance(endpoint_data, list) else [endpoint_data]
                port_mgr_data = self.json_get('/ports/all/')['interfaces']
                matched_ports = set()
                for value in port_mgr_data:
                    for port, port_data in value.items():
                        if port_data['parent dev'] == "wiphy0" and port in self.input_devices_list:
                            matched_ports.add(port)
                            rates_data['.'.join(port.split('.')[:2]) + ' rx_rate'].append(port_data['rx-rate'])
                            rates_data['.'.join(port.split('.')[:2]) + ' tx_rate'].append(port_data['tx-rate'])
                            rates_data['.'.join(port.split('.')[:2]) + ' RSSI'].append(port_data['signal'])
                            rates_data['.'.join(port.split('.')[:2]) + ' BSSID'].append(port_data['ap'])
                            rates_data['.'.join(port.split('.')[:2]) + ' Channel'].append(port_data['channel'])
                # warn once when a device's port drops out, and log once when it reappears
                for port in self.input_devices_list:
                    if port not in matched_ports:
                        if port not in self.missing_signal_logged:
                            logger.warning(
                                "Signal data for device on port {} is unavailable, it may have "
                                "disconnected. Continuing the test with the remaining devices.".format(port)
                            )
                            self.missing_signal_logged.add(port)
                            self.record_device_issue(
                                port,
                                "Signal data unavailable (device may have disconnected)",
                                api_response=[key for interface in port_mgr_data
                                              if isinstance(interface, dict) for key in interface])
                    elif port in self.missing_signal_logged:
                        logger.info("Signal data for device on port {} is available again.".format(port))
                        self.missing_signal_logged.discard(port)
                cx_list = list(self.cx_profile.created_cx.keys())
                # t_response data order - [rx rate(last)_A,rx rate(last)_B,rx drop % A,rx drop %B] A or B will considered based upon the name in L3 Endps tab
                for cx in cx_list:
                    t_response[cx] = [0, 0, 0.0, 0.0]
                matched_cx = set()
                for cx in cx_list:
                    # track which side (A/B) each tos actually got data for this round
                    tos_sides_seen = {}
                    for i in l3_endp_data:
                        key, cx_data = next(iter(i.items()))
                        cx_name = key[0:-2]
                        if cx == cx_name:
                            matched_cx.add(cx_name)
                            traffic_tos = key.split('_')[-1].split('-')[0]
                            endp = key[-1]
                            tos_sides_seen.setdefault(traffic_tos, set()).add(endp)

                            if endp == 'A':
                                rx_rate_a = self._parse_float(cx_data['rx rate (last)'])
                                self.real_time_data[cx_name][traffic_tos]['bps rx a'].append(rx_rate_a / 1000000)
                                t_response[cx_name][0] = rx_rate_a
                                rx_drop_a = self._parse_float(cx_data['rx drop %'])
                                self.real_time_data[cx_name][traffic_tos]['rx drop % a'].append(rx_drop_a)
                                t_response[cx_name][2] = rx_drop_a
                            elif endp == 'B':
                                rx_rate_b = self._parse_float(cx_data['rx rate (last)'])
                                self.real_time_data[cx_name][traffic_tos]['bps rx b'].append(rx_rate_b / 1000000)
                                t_response[cx_name][1] = rx_rate_b
                                rx_drop_b = self._parse_float(cx_data['rx drop %'])
                                self.real_time_data[cx_name][traffic_tos]['rx drop % b'].append(rx_drop_b)
                                t_response[cx_name][3] = rx_drop_b
                    # fill 0 for whichever side didn't report, so every list for this tos stays the same length
                    for traffic_tos, sides in tos_sides_seen.items():
                        tos_data = self.real_time_data[cx][traffic_tos]
                        if 'A' not in sides:
                            tos_data['bps rx a'].append(0.0)
                            tos_data['rx drop % a'].append(0.0)
                        if 'B' not in sides:
                            tos_data['bps rx b'].append(0.0)
                            tos_data['rx drop % b'].append(0.0)
                        tos_data['time'].append(datetime.now().strftime('%H:%M:%S'))
                # warn once when a CX drops out of this tick's data, and log once when it reappears
                for cx in cx_list:
                    if cx not in matched_cx:
                        if cx not in self.missing_cx_logged:
                            # log the response's CX names, not the full (possibly large) response
                            response_keys = [key for endpoint in l3_endp_data
                                             if isinstance(endpoint, dict)
                                             for key in endpoint]
                            logger.warning(
                                "CX '{}' is missing from the monitoring data, the device may have "
                                "disconnected or its connection was not created. Continuing the test "
                                "with the remaining devices.\n"
                                "URL     : {}\n"
                                "Response keys: {}".format(cx, endp_api_url, response_keys)
                            )
                            self.missing_cx_logged.add(cx)
                            self.record_device_issue(self.port_label_from_cx_name(cx),
                                                     "CX '{}' missing from monitoring data".format(cx),
                                                     api_response=response_keys)
                    elif cx in self.missing_cx_logged:
                        logger.info("CX '{}' data is available again.".format(cx))
                        self.missing_cx_logged.discard(cx)
                # warn once when a CX's state isn't 'Run' (10s grace period after monitor start),
                # and log once when it's running again
                past_grace_period = (self.monitor_start_time is None or (datetime.now() - self.monitor_start_time).total_seconds() >= 10)
                for cx in cx_list:
                    cx_state = overallresponse.get(cx, {}).get('state') if isinstance(overallresponse, dict) else None
                    if cx_state is not None and cx_state != 'Run':
                        if past_grace_period and cx not in self.cx_not_running_logged:
                            logger.warning("CX '{}' status is '{}', not running.".format(cx, cx_state))
                            self.cx_not_running_logged.add(cx)
                            self.record_device_issue(
                                self.port_label_from_cx_name(cx),
                                "CX '{}' status is '{}', not running".format(cx, cx_state),
                                api_response=overallresponse.get(cx, {}))
                    elif cx_state == 'Run' and cx in self.cx_not_running_logged:
                        logger.info("CX '{}' status is back to running.".format(cx))
                        self.cx_not_running_logged.discard(cx)
            except Exception as e:
                logger.info(overallresponse)
                logger.error(f"None type response{e}")

            # If every device stopped responding, retry for 40s before ending this monitor loop
            # gracefully (not a test failure) with whatever data was already collected.
            if self.cx_profile.created_cx and len(self.missing_cx_logged) == len(self.cx_profile.created_cx):
                logger.warning("All devices have stopped responding during monitoring, retrying "
                               "for up to 40 seconds before ending the monitor loop.")
                if not self.wait_for_any_cx_recovery(timeout=40, poll_interval=5):
                    logger.error("No devices responded within 40 seconds during monitoring, "
                                 "ending the monitor loop gracefully; the test will continue with "
                                 "the data collected so far.")
                    self.all_devices_stopped = True
                    # Mark the WebUI as completed instead of leaving it at a later planned
                    # navigation state.
                    if self.robot_test:
                        self.robot.update_nav_data_for_all_cxs_stopped()
                    if self.is_continuous_run:
                        self.actual_monitoring_duration_seconds = (datetime.now() - self.monitor_start_time).total_seconds()
                        return pd.DataFrame(self.band_steering_df)
                    break
            response1 = t_response
            response_values = list(response1.values())
            for value_index in range(len(response1.values())):
                throughput[value_index] = response_values[value_index]
            temp_upload = []
            temp_download = []
            temp_drop_a = []
            temp_drop_b = []
            for _i in range(len(self.cx_profile.created_cx)):
                temp_upload.append([])
                temp_download.append([])
                temp_drop_a.append([])
                temp_drop_b.append([])
            for i in range(len(throughput)):
                temp_upload[i].append(throughput[i][1])
                temp_download[i].append(throughput[i][0])
                temp_drop_a[i].append(throughput[i][2])
                temp_drop_b[i].append(throughput[i][3])
            upload_throughput = [float(f"{(sum(i) / 1000000) / len(i): .2f}") for i in temp_upload]
            download_throughput = [float(f"{(sum(i) / 1000000) / len(i): .2f}") for i in temp_download]
            drop_a_per = [float(round(sum(i) / len(i), 2)) for i in temp_drop_a]
            drop_b_per = [float(round(sum(i) / len(i), 2)) for i in temp_drop_b]
            keys = list(connections_upload_realtime.keys())
            keys = list(connections_download_realtime.keys())
            for i in range(len(download_throughput)):
                connections_download_realtime.update({keys[i]: float(f"{(download_throughput[i]):.2f}")})
            for i in range(len(upload_throughput)):
                connections_upload_realtime.update({keys[i]: float(f"{(upload_throughput[i]):.2f}")})
            real_time_qos = self.evaluate_qos(connections_download_realtime, connections_upload_realtime,
                                              drop_a_per, drop_b_per)
            time_difference = abs(end_time - datetime.now())
            total_hours = time_difference.total_seconds() / 3600
            remaining_minutes = (total_hours % 1) * 60
            for key1, key2 in zip(real_time_qos[0], real_time_qos[1]):
                if self.direction == "Bi-direction":
                    self.overall.append({
                        "BE_dl": real_time_qos[0][key1]["beQOS"],
                        "BE_ul": real_time_qos[1][key2]["beQOS"],
                        "BK_dl": real_time_qos[0][key1]["bkQOS"],
                        "BK_ul": real_time_qos[1][key2]["bkQOS"],
                        "VI_dl": real_time_qos[0][key1]["videoQOS"],
                        "VI_ul": real_time_qos[1][key2]["videoQOS"],
                        "VO_dl": real_time_qos[0][key1]["voiceQOS"],
                        "VO_ul": real_time_qos[1][key2]["voiceQOS"],
                        "timestamp": datetime.now().strftime("%d/%m %I:%M:%S %p"),
                        "start_time": start_time.strftime("%d/%m %I:%M:%S %p"),
                        "end_time": end_time.strftime("%d/%m %I:%M:%S %p"),
                        "remaining_time": [
                            str(int(total_hours)) + " hr and " + str(int(remaining_minutes)) + " min" if int(
                                total_hours) != 0 or int(remaining_minutes) != 0 else '<1 min'][0],
                        'status': 'Running'
                    })
                    # Appending current angle if rotation is enabled for the robot test
                    if self.robot_test and self.rotation_enabled:
                        self.overall[-1]["angle"] = self.current_angle
                    # Appending latest rx_rate, tx_rate, and signal (RSSI) values to the most recent self.overall entry
                    for col_keys, col_values in rates_data.items():
                        self.overall[-1].update({
                            col_keys: col_values[-1]})
                    if self.is_continuous_run:
                        robot_x, robot_y, prev_coord, nex_coord = self.robot.get_robot_pose()
                        self.overall[-1]["robot_x"] = robot_x
                        self.overall[-1]["robot_y"] = robot_y
                        self.overall[-1]["from_coordinate"] = prev_coord
                        self.overall[-1]["to_coordinate"] = nex_coord
                    # Appending the data according to the time gap (for webgui)
                    if not self.is_continuous_run and self.dowebgui and (current_time - previous_time).total_seconds() >= time_break:
                        self.df_for_webui.append(self.overall[-1])
                        previous_time = current_time

                elif self.direction == "Upload":
                    self.overall.append({
                        "BE_dl": 0,
                        "BE_ul": real_time_qos[1][key2]["beQOS"],
                        "BK_dl": 0,
                        "BK_ul": real_time_qos[1][key2]["bkQOS"],
                        "VI_dl": 0,
                        "VI_ul": real_time_qos[1][key2]["videoQOS"],
                        "VO_dl": 0,
                        "VO_ul": real_time_qos[1][key2]["voiceQOS"],
                        "timestamp": datetime.now().strftime("%d/%m %I:%M:%S %p"),
                        "start_time": start_time.strftime("%d/%m %I:%M:%S %p"),
                        "end_time": end_time.strftime("%d/%m %I:%M:%S %p"),
                        "remaining_time": [
                            str(int(total_hours)) + " hr and " + str(int(remaining_minutes)) + " min" if int(
                                total_hours) != 0 or int(remaining_minutes) != 0 else '<1 min'][0],
                        'status': 'Running'
                    })
                    # Appending current angle if rotation is enabled for the robot test
                    if self.robot_test and self.rotation_enabled:
                        self.overall[-1]["angle"] = self.current_angle
                    # Appending latest rx_rate, tx_rate, and signal (RSSI) values to the most recent self.overall entry
                    for col_keys, col_values in rates_data.items():
                        self.overall[-1].update({
                            col_keys: col_values[-1]})
                    if self.is_continuous_run:
                        robot_x, robot_y, prev_coord, nex_coord = self.robot.get_robot_pose()
                        self.overall[-1]["robot_x"] = robot_x
                        self.overall[-1]["robot_y"] = robot_y
                        self.overall[-1]["from_coordinate"] = prev_coord
                        self.overall[-1]["to_coordinate"] = nex_coord
                    # Appending the data according to the time gap (for webgui)
                    if not self.is_continuous_run and self.dowebgui and (current_time - previous_time).total_seconds() >= time_break:
                        self.df_for_webui.append(self.overall[-1])
                        previous_time = current_time
                else:
                    self.overall.append({
                        "BE_dl": real_time_qos[0][key1]["beQOS"],
                        "BE_ul": 0,
                        "BK_dl": real_time_qos[0][key1]["bkQOS"],
                        "BK_ul": 0,
                        "VI_dl": real_time_qos[0][key1]["videoQOS"],
                        "VI_ul": 0,
                        "VO_dl": real_time_qos[0][key1]["voiceQOS"],
                        "VO_ul": 0,
                        "timestamp": datetime.now().strftime("%d/%m %I:%M:%S %p"),
                        "start_time": start_time.strftime("%d/%m %I:%M:%S %p"),
                        "end_time": end_time.strftime("%d/%m %I:%M:%S %p"),
                        "remaining_time": [
                            str(int(total_hours)) + " hr and " + str(int(remaining_minutes)) + " min" if int(
                                total_hours) != 0 or int(remaining_minutes) != 0 else '<1 min'][0],
                        'status': 'Running'
                    })
                    # Appending current angle if rotation is enabled for the robot test
                    if self.robot_test and self.rotation_enabled:
                        self.overall[-1]["angle"] = self.current_angle
                    # Appending latest rx_rate, tx_rate, and signal (RSSI) values to the most recent self.overall entry
                    for col_keys, col_values in rates_data.items():
                        self.overall[-1].update({
                            col_keys: col_values[-1]})
                    if self.is_continuous_run:
                        robot_x, robot_y, prev_coord, nex_coord = self.robot.get_robot_pose()
                        self.overall[-1]["robot_x"] = robot_x
                        self.overall[-1]["robot_y"] = robot_y
                        self.overall[-1]["from_coordinate"] = prev_coord
                        self.overall[-1]["to_coordinate"] = nex_coord
                    # Appending the data according to the time gap (for webgui)
                    if not self.is_continuous_run and self.dowebgui and (current_time - previous_time).total_seconds() >= time_break:
                        self.df_for_webui.append(self.overall[-1])
                        previous_time = current_time
            if self.is_continuous_run:
                self.band_steering_df.append(self.overall[-1])
            if self.dowebgui == "True":
                if not self.is_continuous_run:
                    for key, value in t_response.items():
                        row_data = [value[0], value[1]]
                        individual_device_data[key].loc[len(individual_device_data[key])] = row_data
                    for port, df in individual_device_data.items():
                        df.to_csv(f"{runtime_dir}/{port}.csv", index=False)
                    df1 = pd.DataFrame(self.df_for_webui)
                if not self.robot_test:
                    df1.to_csv('{}/overall_throughput.csv'.format(runtime_dir), index=False)
                else:
                    if self.is_continuous_run:
                        df1 = pd.DataFrame(self.band_steering_df)
                        df1.to_csv('{}/overall_throughput.csv'.format(runtime_dir), index=False)
                    else:
                        df1.to_csv('{}/overall_throughput_{}.csv'.format(runtime_dir, curr_coordinate), index=False)
                with open(runtime_dir + "/../../Running_instances/{}_{}_running.json".format(self.ip, self.test_name), 'r') as file:
                    data = json.load(file)
                    if data["status"] != "Running":
                        self.test_stopped_by_user = True
                        logger.warning('Test is stopped by the user')
                        if self.is_continuous_run:
                            df = pd.DataFrame(self.band_steering_df)
                            self.throughput_data.append(throughput.copy())
                            # accumulate real monitoring time so the report shows actual duration, not just configured
                            self.actual_monitoring_duration_seconds = (datetime.now() - self.monitor_start_time).total_seconds()
                            return df
                        break
                # Adjust time_gap based on elapsed time since start (for webui)
                d = datetime.now()
                if d - start_time <= timedelta(hours=1):
                    time_break = 5
                elif d - start_time > timedelta(hours=1) or d - start_time <= timedelta(
                        hours=6):
                    if end_time - d < timedelta(seconds=10):
                        time_break = 5
                    else:
                        time_break = 10
                elif d - start_time > timedelta(hours=6) or d - start_time <= timedelta(
                        hours=12):
                    if end_time - d < timedelta(seconds=30):
                        time_break = 5
                    else:
                        time_break = 30
                elif d - start_time > timedelta(hours=12) or d - start_time <= timedelta(
                        hours=24):
                    if end_time - d < timedelta(seconds=60):
                        time_break = 5
                    else:
                        time_break = 60
                elif d - start_time > timedelta(hours=24) or d - start_time <= timedelta(
                        hours=48):
                    if end_time - d < timedelta(seconds=60):
                        time_break = 5
                    else:
                        time_break = 90
                elif d - start_time > timedelta(hours=48):
                    if end_time - d < timedelta(seconds=120):
                        time_break = 5
                    else:
                        time_break = 120
            else:
                if self.is_continuous_run:
                    df1 = pd.DataFrame(self.band_steering_df)
                    df1.to_csv('overall_throughput.csv', index=False)
                time_break = 1
            # average upload download and drop is calculated
            for ind, _k in enumerate(throughput):
                avg_upload[ind].append(throughput[ind][1])
                avg_download[ind].append(throughput[ind][0])
                avg_drop_a[ind].append(throughput[ind][2])
                avg_drop_b[ind].append(throughput[ind][3])

            # Reusing monitor logic for band steering/roaming, but only need one record per call,
            # so return after first iteration instead of running for full duration
            if self.is_continuous_run:
                df = pd.DataFrame(self.band_steering_df)
                self.throughput_data.append(throughput.copy())
                # accumulate real monitoring time so the report shows actual duration, not just configured
                self.actual_monitoring_duration_seconds = (datetime.now() - self.monitor_start_time).total_seconds()
                return df

        if self.robot_test and self.dowebgui and self.df_for_webui:
            last_entry = self.df_for_webui[-1].copy()
            last_entry["status"] = "Stopped"
            last_entry["timestamp"] = datetime.now().strftime("%d/%m %I:%M:%S %p")
            last_entry["remaining_time"] = "0"
            last_entry["end_time"] = last_entry["timestamp"]
            self.df_for_webui.append(last_entry)
            df1 = pd.DataFrame(self.df_for_webui)
            df1.to_csv('{}/overall_throughput_{}.csv'.format(runtime_dir, curr_coordinate), index=False)

        # Rounding of the results upto 2 decimals. A list is empty if the loop ended before any
        # data was collected (e.g. all devices stopped) - treat that as 0, not divide-by-zero.
        avg_upload_throughput = [float(f"{(sum(i) / 1000000) / len(i): .2f}") if i else 0.0 for i in avg_upload]
        avg_download_throughput = [float(f"{(sum(i) / 1000000) / len(i): .2f}") if i else 0.0 for i in avg_download]
        avg_drop_a_per = [float(round(sum(i) / len(i), 2)) if i else 0.0 for i in avg_drop_a]
        avg_drop_b_per = [float(round(sum(i) / len(i), 2)) if i else 0.0 for i in avg_drop_b]
        upload_throughput, download_throughput = avg_upload_throughput, avg_download_throughput
        drop_a_per, drop_b_per = avg_drop_a_per, avg_drop_b_per
        keys = list(connections_upload.keys())
        keys = list(connections_download.keys())
        # Updated the calculated values to the respective connections in dictionary
        for i in range(len(download_throughput)):
            connections_download.update({keys[i]: download_throughput[i]})
        for i in range(len(upload_throughput)):
            connections_upload.update({keys[i]: upload_throughput[i]})
        for i in range(len(avg_download_throughput)):
            connections_download_avg.update({keys[i]: avg_download_throughput[i]})
        for i in range(len(avg_upload_throughput)):
            connections_upload_avg.update({keys[i]: avg_upload_throughput[i]})
        for i in range(len(avg_drop_a_per)):
            dropa_connections.update({keys[i]: avg_drop_a_per[i]})
        for i in range(len(avg_drop_b_per)):
            dropb_connections.update({keys[i]: avg_drop_b_per[i]})
        self.connections_download, self.connections_upload, self.drop_a_per, self.drop_b_per = connections_download, connections_upload, drop_a_per, drop_b_per
        # accumulate real monitoring time so the report shows actual duration, not just configured
        self.actual_monitoring_duration_seconds += (datetime.now() - start_time).total_seconds()
        return connections_download, connections_upload, drop_a_per, drop_b_per, connections_download_avg, connections_upload_avg, dropa_connections, dropb_connections

    def evaluate_qos(self, connections_download, connections_upload, drop_a_per, drop_b_per):
        case_upload = ""
        case_download = ""
        tos_download = {'VI': [], 'VO': [], 'BK': [], 'BE': []}
        tx_b_download = {'BK': [], 'BE': [], 'VI': [], 'VO': []}
        rx_a_download = {'BK': [], 'BE': [], 'VI': [], 'VO': []}
        tx_endps_download = {}
        rx_endps_download = {}
        tos_upload = {'VI': [], 'VO': [], 'BK': [], 'BE': []}
        tx_b_upload = {'BK': [], 'BE': [], 'VI': [], 'VO': []}
        rx_a_upload = {'BK': [], 'BE': [], 'VI': [], 'VO': []}
        tx_endps_upload = {}
        rx_endps_upload = {}
        tos_drop_dict = {'rx_drop_a': {'BK': [], 'BE': [], 'VI': [], 'VO': []},
                         'rx_drop_b': {'BK': [], 'BE': [], 'VI': [], 'VO': []}}
        if int(self.cx_profile.side_b_min_bps) != 0:
            case_download = str(int(self.cx_profile.side_b_min_bps) / 1000000)
        if int(self.cx_profile.side_a_min_bps) != 0:
            case_upload = str(int(self.cx_profile.side_a_min_bps) / 1000000)
        if len(self.cx_profile.created_cx.keys()) > 0:
            # added tos value in the fields query
            endp_data = self.json_get('endp/all?fields=name,tx+pkts+ll,rx+pkts+ll,delay,tos')
            endp_data.pop("handler")
            endp_data.pop("uri")
            if ('endpoint' not in endp_data.keys()):
                logging.warning('Malformed response for /endp/all?fields=name,tx+pkts+ll,rx+pkts+ll,delay,tos')
            else:
                endps = endp_data['endpoint']
                if int(self.cx_profile.side_b_min_bps) != 0:
                    for endp in endps:
                        if (list(endp.keys())[0].endswith('-A')):
                            rx_endps_download.update(endp)
                        elif (list(endp.keys())[0].endswith('-B')):
                            tx_endps_download.update(endp)
                    # for i in range(len(endps)):
                    #     if i < len(endps) // 2:
                    #         tx_endps_download.update(endps[i])
                    #     if i >= len(endps) // 2:
                    #         rx_endps_download.update(endps[i])
                    for sta in self.cx_profile.created_cx.keys():
                        temp = sta.rsplit('-', 1)
                        current_tos = temp[0].split('_')[-1]  # slicing TOS from CX name
                        temp = int(temp[1])
                        counter = 0
                        # Added exception handling for occasional cx misses observed during the test, which were affecting the overall test execution.
                        try:
                            if int(self.cx_profile.side_b_min_bps) != 0:
                                tos_download[current_tos].append(connections_download[sta])
                                tos_drop_dict['rx_drop_a'][current_tos].append(drop_a_per[counter])
                                tx_b_download[current_tos].append(int(f"{tx_endps_download['%s-B' % sta]['tx pkts ll']}"))
                                rx_a_download[current_tos].append(int(f"{rx_endps_download['%s-A' % sta]['rx pkts ll']}"))
                            else:
                                tos_download[current_tos].append(float(0))
                                tos_drop_dict['rx_drop_a'][current_tos].append(float(0))
                                tx_b_download[current_tos].append(int(0))
                                rx_a_download[current_tos].append(int(0))
                        # log "CX Not Found" once per occurrence instead of on every tick
                        except Exception:
                            if sta not in self.cx_endpoint_lookup_failed_logged:
                                logger.warning(
                                    "%s-A/B : Endpoint Not Found\n"
                                    "Endpoint keys: %s",
                                    sta,
                                    [key for endpoint in endps if isinstance(endpoint, dict) for key in endpoint],
                                )
                                self.cx_endpoint_lookup_failed_logged.add(sta)
                        else:
                            if sta in self.cx_endpoint_lookup_failed_logged:
                                logger.info(f'{sta}-A/B : Endpoint data is available again.')
                                self.cx_endpoint_lookup_failed_logged.discard(sta)
                        counter += 1
                    tos_download.update({"bkQOS": float(f"{sum(tos_download['BK']):.2f}")})
                    tos_download.update({"beQOS": float(f"{sum(tos_download['BE']):.2f}")})
                    tos_download.update({"videoQOS": float(f"{sum(tos_download['VI']):.2f}")})
                    tos_download.update({"voiceQOS": float(f"{sum(tos_download['VO']):.2f}")})
                    tos_download.update({'tx_b': tx_b_download})
                    tos_download.update({'rx_a': rx_a_download})
                if int(self.cx_profile.side_a_min_bps) != 0:
                    for endp in endps:
                        if (list(endp.keys())[0].endswith('-A')):
                            rx_endps_upload.update(endp)
                        elif (list(endp.keys())[0].endswith('-B')):
                            tx_endps_upload.update(endp)
                    # for i in range(len(endps)):
                    #     if i < len(endps) // 2:
                    #         tx_endps_upload.update(endps[i])
                    #     if i >= len(endps) // 2:
                    #         rx_endps_upload.update(endps[i])
                    for sta in self.cx_profile.created_cx.keys():
                        temp = sta.rsplit('-', 1)
                        current_tos = temp[0].split('_')[-1]
                        temp = int(temp[1])
                        counter = 0
                        # An endpoint can be missing from the response for a moment: skip it instead of stopping the test, as for the download.
                        try:
                            if int(self.cx_profile.side_a_min_bps) != 0:
                                tos_upload[current_tos].append(connections_upload[sta])
                                tos_drop_dict['rx_drop_b'][current_tos].append(drop_b_per[counter])
                                tx_b_upload[current_tos].append(int(f"{tx_endps_upload['%s-B' % sta]['tx pkts ll']}"))
                                rx_a_upload[current_tos].append(int(f"{rx_endps_upload['%s-A' % sta]['rx pkts ll']}"))
                            else:
                                tos_upload[current_tos].append(float(0))
                                tos_drop_dict['rx_drop_b'][current_tos].append(float(0))
                                tx_b_upload[current_tos].append(int(0))
                                rx_a_upload[current_tos].append(int(0))
                        # log "CX Not Found" once per occurrence instead of on every tick
                        except Exception:
                            if sta not in self.cx_endpoint_lookup_failed_logged:
                                logger.warning(
                                    "%s-A/B : Endpoint Not Found\n"
                                    "Endpoint keys: %s",
                                    sta,
                                    [key for endpoint in endps if isinstance(endpoint, dict) for key in endpoint],
                                )
                                self.cx_endpoint_lookup_failed_logged.add(sta)
                        else:
                            if sta in self.cx_endpoint_lookup_failed_logged:
                                logger.info(f'{sta}-A/B : Endpoint data is available again.')
                                self.cx_endpoint_lookup_failed_logged.discard(sta)
                        counter += 1
                    tos_upload.update({"bkQOS": float(f"{sum(tos_upload['BK']):.2f}")})
                    tos_upload.update({"beQOS": float(f"{sum(tos_upload['BE']):.2f}")})
                    tos_upload.update({"videoQOS": float(f"{sum(tos_upload['VI']):.2f}")})
                    tos_upload.update({"voiceQOS": float(f"{sum(tos_upload['VO']):.2f}")})
                    tos_upload.update({'tx_b': tx_b_upload})
                    tos_upload.update({'rx_a': rx_a_upload})

        else:
            print("no RX values available to evaluate QOS")
        key_upload = case_upload + " " + "Mbps"
        key_download = case_download + " " + "Mbps"
        return {key_download: tos_download}, {key_upload: tos_upload}, {"drop_per": tos_drop_dict}

    def set_report_data(self, data):
        rate_down = str(str(int(self.cx_profile.side_b_min_bps) / 1000000) + ' ' + 'Mbps')
        rate_up = str(str(int(self.cx_profile.side_a_min_bps) / 1000000) + ' ' + 'Mbps')
        res = {}
        if data is not None:
            res.update(data)
        else:
            print("No Data found to generate report!")
            exit(1)
        table_df = {}
        graph_df = {}
        download_throughput, upload_throughput = [], []
        upload_throughput_df, download_throughput_df = [[], [], [], []], [[], [], [], []]
        if int(self.cx_profile.side_a_min_bps) != 0:
            print(res['test_results'][0][1])
            upload_throughput.append(
                "BK : {}, BE : {}, VI: {}, VO: {}".format(res['test_results'][0][1][rate_up]["bkQOS"],
                                                          res['test_results'][0][1][rate_up]["beQOS"],
                                                          res['test_results'][0][1][rate_up][
                    "videoQOS"],
                    res['test_results'][0][1][rate_up][
                    "voiceQOS"]))
            upload_throughput_df[0].append(res['test_results'][0][1][rate_up]['bkQOS'])
            upload_throughput_df[1].append(res['test_results'][0][1][rate_up]['beQOS'])
            upload_throughput_df[2].append(res['test_results'][0][1][rate_up]['videoQOS'])
            upload_throughput_df[3].append(res['test_results'][0][1][rate_up]['voiceQOS'])
            table_df.update({"No of Stations": []})
            table_df.update({"Observed average throughput for load {}".format(rate_up + "-upload"): []})
            graph_df.update({rate_up: upload_throughput_df})

            table_df.update({"No of Stations": str(len(self.input_devices_list))})
            table_df["Observed average throughput for load {}".format(rate_up + "-upload")].append(upload_throughput[0])
            res_copy = copy.copy(res)
            res_copy.update({"throughput_table_df": table_df})
            res_copy.update({"graph_df": graph_df})
        if int(self.cx_profile.side_b_min_bps) != 0:
            print(res['test_results'][0][0])
            download_throughput.append(
                "BK : {}, BE : {}, VI: {}, VO: {}".format(res['test_results'][0][0][rate_down]["bkQOS"],
                                                          res['test_results'][0][0][rate_down]["beQOS"],
                                                          res['test_results'][0][0][rate_down][
                    "videoQOS"],
                    res['test_results'][0][0][rate_down][
                    "voiceQOS"]))
            download_throughput_df[0].append(res['test_results'][0][0][rate_down]['bkQOS'])
            download_throughput_df[1].append(res['test_results'][0][0][rate_down]['beQOS'])
            download_throughput_df[2].append(res['test_results'][0][0][rate_down]['videoQOS'])
            download_throughput_df[3].append(res['test_results'][0][0][rate_down]['voiceQOS'])
            table_df.update({"No of Stations": []})
            table_df.update({"Observed average throughput for load {}".format(rate_down + "-download"): []})
            graph_df.update({rate_down + "download": download_throughput_df})
            # print("...........graph_df",graph_df)
            table_df.update({"No of Stations": str(len(self.input_devices_list))})
            table_df["Observed average throughput for load {}".format(rate_down + "-download")].append(download_throughput[0])
            res_copy = copy.copy(res)
            res_copy.update({"throughput_table_df": table_df})
            res_copy.update({"graph_df": graph_df})
        return res_copy

    def generate_graph_data_set(self, data):
        data_set, overall_list = [], []
        overall_throughput = [[], [], [], []]
        load = ''
        rate_down = str(str(int(self.cx_profile.side_b_min_bps) / 1000000) + ' ' + 'Mbps')
        rate_up = str(str(int(self.cx_profile.side_a_min_bps) / 1000000) + ' ' + 'Mbps')
        if self.direction == 'Upload':
            load = rate_up
        else:
            if self.direction == "Download":
                load = rate_down
        res = self.set_report_data(data)
        if self.direction == "Bi-direction":
            load = 'Upload' + ':' + rate_up + ',' + 'Download' + ':' + rate_down
            for key in res["graph_df"]:
                for j in range(len(res['graph_df'][key])):
                    overall_list.append(res['graph_df'][key][j])
            overall_throughput[0].append(round(sum(overall_list[0] + overall_list[4]), 2))
            overall_throughput[1].append(round(sum(overall_list[1] + overall_list[5]), 2))
            overall_throughput[2].append(round(sum(overall_list[2] + overall_list[6]), 2))
            overall_throughput[3].append(round(sum(overall_list[3] + overall_list[7]), 2))
            data_set = overall_throughput
        else:
            data_set = list(res["graph_df"].values())[0]
        return data_set, load, res

    def get_ssid_list(self, station_names):
        ssid_list = []
        port_data = self.json_get('/ports/all/')['interfaces']
        interfaces_dict = dict()
        for port in port_data:
            interfaces_dict.update(port)
        for sta in station_names:
            if sta in interfaces_dict:
                ssid_list.append(interfaces_dict[sta]['ssid'])
            else:
                ssid_list.append('-')
        return ssid_list

    # ---- Modern reporting for the standalone real-client run (report_v2) ----
    # Wi-Fi connectivity analysis (--wifi_analysis) and background ping (--enable_bg_ping): the same functions lf_interop_throughput.py uses
    def start_wifi_analysis(self, host, port, device_list):
        """Starts live Wi-Fi message monitoring (ClientAnalysis) for the devices under test.
        If no device can be resolved, it logs a warning and skips the analysis instead of
        stopping the test.

        Args:
            host (str): LANforge manager IP.
            port (int): LANforge GUI REST port.
            device_list (list): port names of the devices under test, e.g. ["1.10.wlan0"].

        Example:
            self.start_wifi_analysis(host="192.168.1.31", port=8080, device_list=self.input_devices_list)
        """
        self.wifi_analysis = None
        self.wifi_analysis_stats = {}
        self.wifi_analysis_log = None
        self.wifi_analysis_monitoring = False
        if not device_list:
            return
        try:
            # ClientAnalysis needs resource IDs like '1.10'
            resource_ids = list(dict.fromkeys(".".join(name.split(".")[:2]) for name in device_list))
            self.wifi_analysis = ClientAnalysis(host=host, port=port, device_list=resource_ids,
                                                debug=self.debug)
            # start_monitoring() exits if no device is found
            if not self.wifi_analysis.setup_device_entries():
                logger.warning("None of the wifi connectivity analysis devices resolved to a device LANforge knows about")
                self.wifi_analysis = None
                return
            self.wifi_analysis.start_monitoring()
            self.wifi_analysis_monitoring = True
        except (Exception, SystemExit) as error:
            logger.warning("Wifi connectivity analysis could not be started: %s", error)
            self.wifi_analysis = None

    def stop_wifi_analysis(self):
        """Stops the live Wi-Fi monitoring and stores the per-device stats in
        self.wifi_analysis_stats. Does nothing if monitoring was not started.

        Example:
            self.stop_wifi_analysis()
        """
        if not getattr(self, 'wifi_analysis_monitoring', False):
            return
        self.wifi_analysis_monitoring = False
        if self.wifi_analysis._monitor_file_name:
            self.wifi_analysis_log = os.path.join("Wifi_Messages", self.wifi_analysis._monitor_file_name)
        try:
            self.wifi_analysis_stats = self.wifi_analysis.stop_monitoring()
        except (Exception, SystemExit) as error:
            logger.warning("Wifi connectivity analysis results could not be collected: %s", error)

    def add_wifi_analysis_to_report(self, report):
        """Adds the "Client Connectivity Event Summary" bar graph and the Wi-Fi connectivity
        analysis table to the report. Does nothing if there are no Wi-Fi analysis stats.

        Args:
            report (lf_report): report to add the section to.

        Example:
            self.add_wifi_analysis_to_report(report)
        """
        wifi_analysis_log = getattr(self, 'wifi_analysis_log', None)
        if wifi_analysis_log and os.path.exists(wifi_analysis_log):
            try:
                shutil.copy(wifi_analysis_log, os.path.join(report.path_date_time, "wifi_analysis_messages.json"))
            except OSError as error:
                logger.warning("Wifi analysis messages could not be copied to the report folder: %s", error)
        if wifi_analysis_log and os.path.exists(os.path.splitext(wifi_analysis_log)[0] + ".csv"):
            try:
                shutil.copy(os.path.splitext(wifi_analysis_log)[0] + ".csv",
                            os.path.join(report.path_date_time, "wifi_analysis_messages.csv"))
            except OSError as error:
                logger.warning("Wifi analysis messages CSV could not be copied to the report folder: %s", error)
        if not getattr(self, 'wifi_analysis_stats', None):
            return
        try:
            devices, connect_attempt, disconnected, scanning, association_rejection, connected, remarks, cx_time = \
                ClientAnalysis.stats_to_lists(self.wifi_analysis_stats)
            port_to_name = {}
            for port_name, entry in zip(self.input_devices_list, self.real_client_list):
                parts = entry.split(" ")
                if parts and parts[-1]:
                    port_to_name[port_name] = parts[-1]
            devices = [port_to_name.get(port_name, port_name) for port_name in devices]

            categories = ["Disconnected", "Scans", "Association Attempts", "Association Rejected", "Connected"]
            totals = [sum(disconnected), sum(scanning), sum(connect_attempt), sum(association_rejection), sum(connected)]
            # Colors per connection event
            colors = ['#e74c3c', '#f1c40f', '#e67e22', '#95a5a6', '#27ae60']

            report.set_obj_html(
                _obj_title="Client Connectivity Event Summary",
                _obj="This graph summarizes connection-related events observed during the QoS test. "
                     "These metrics provide insight into client stability and wireless connectivity performance.")
            report.build_objective()
            # One series per event for the legend
            data_set = [[value if index == series_index else 0 for index, value in enumerate(totals)]
                        for series_index in range(len(categories))]
            graph = lf_graph_v2.lf_bar_graph(_data_set=data_set,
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
            report.set_csv_filename(graph.graph_image_name + ".csv")
            report.move_csv_file()
            report.build_graph()

            dataframe = pd.DataFrame({
                "Device": devices,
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
        except Exception as error:
            logger.warning("Wifi connectivity analysis could not be added to the report: %s", error)

    def get_channel_and_rssi_list(self, station_names):
        """Live channel/RSSI snapshot per device port (mirrors get_ssid_list's /ports/all/
        lookup); the RSSI values feed the signal-quality bullet of Key Findings."""
        channel_list = []
        rssi_list = []
        port_data = self.json_get('/ports/all/')['interfaces']
        interfaces_dict = dict()
        for port in port_data:
            interfaces_dict.update(port)
        for sta in station_names:
            data = interfaces_dict.get(sta)
            if data:
                sig = data.get('signal', '-')
                rssi_list.append(str(sig).split(" ")[0] if "dBm" in str(sig) else str(sig))
                channel_value = str(data.get('channel', ''))
                channel_list.append('NA' if channel_value in ('', '0', '-1') else channel_value)
            else:
                rssi_list.append('-')
                channel_list.append('-')
        return channel_list, rssi_list

    def get_priority_rating(self, tos_throughput, tos_list):
        """Rates the selected TOS against VO > VI > BE > BK with QA's priority checks, one check per pair of selected TOS.

        Returns expected_order, sorted_tos (highest throughput first), actual_order (e.g. 'VO > VI = BE'), throughput, priority_check_results
        [(higher, lower, result)], passed_priority_checks, score (None if not rated), rating, missing_tos (0 Mbps).
        """
        selected_tos = {tos.strip().upper() for tos in tos_list}
        expected_order = [tos for tos in ('VO', 'VI', 'BE', 'BK') if tos in selected_tos]
        throughput = {tos: tos_throughput.get(tos) or 0 for tos in expected_order}
        missing_tos = [tos for tos in expected_order if throughput[tos] <= 0]

        priority_check_results = []
        for higher, lower in itertools.combinations(expected_order, 2):
            if higher in missing_tos or lower in missing_tos:
                result = 'No Data'
            elif throughput[higher] == throughput[lower]:
                result = 'Tie'
            else:
                result = 'Pass' if throughput[higher] > throughput[lower] else 'Fail'
            priority_check_results.append((higher, lower, result))

        # Excellent: all checks pass, Good: 2/3 or more, Average: 1/3 or more, else Poor (for 6 checks: 6, 4-5, 2-3, 0-1)
        total_priority_checks = len(priority_check_results)
        passed_priority_checks = sum(result == 'Pass' for _, _, result in priority_check_results)
        score = round(passed_priority_checks * 100 / total_priority_checks, 1) if total_priority_checks and not missing_tos else None
        if missing_tos:
            rating = 'Insufficient Data'
        elif not total_priority_checks:
            rating = 'Not Rated'
        elif passed_priority_checks == total_priority_checks:
            rating = 'Excellent'
        elif passed_priority_checks * 3 >= total_priority_checks * 2:
            rating = 'Good'
        elif passed_priority_checks * 3 >= total_priority_checks:
            rating = 'Average'
        else:
            rating = 'Poor'

        # Actual order, highest first; a tie is joined with '=' (sorted() keeps tied TOS in expected order)
        tos_with_data = {tos: mbps for tos, mbps in throughput.items() if tos not in missing_tos}
        sorted_tos = sorted(tos_with_data, key=tos_with_data.get, reverse=True)
        order_parts = sorted_tos[:1]
        for higher, lower in zip(sorted_tos, sorted_tos[1:]):
            order_parts += ['=' if tos_with_data[higher] == tos_with_data[lower] else '>', lower]
        return {'expected_order': expected_order, 'sorted_tos': sorted_tos, 'actual_order': ' '.join(order_parts) or 'N/A', 'throughput': throughput,
                'priority_check_results': priority_check_results, 'passed_priority_checks': passed_priority_checks, 'score': score, 'rating': rating, 'missing_tos': missing_tos}

    def get_priority_table(self, priority_result):
        """Returns the Priority Validation Table columns: one row per expected priority level and the TOS that came there.

        Status: check or cross, Tie for equal throughput, No Data for a TOS with 0 Mbps (the other TOS are compared among themselves).
        """
        expected_tos, observed_tos = priority_result['expected_order'], priority_result['sorted_tos']
        throughput, missing_tos = priority_result['throughput'], priority_result['missing_tos']
        expected_with_data = [tos for tos in expected_tos if tos not in missing_tos]

        table = {"Priority Level": [], "Expected Order": [], "Observed Order": [], "Status": []}
        rank = 0
        for level, tos in enumerate(expected_tos, start=1):
            table["Priority Level"].append(level)
            table["Expected Order"].append(self.REAL_TOS_LOOK[tos][0])
            if tos in missing_tos:
                table["Observed Order"].append("No Data")
                table["Status"].append("No Data")
                continue
            observed = observed_tos[rank]
            table["Observed Order"].append(self.REAL_TOS_LOOK[observed][0])
            # observed_tos is sorted, so a TOS with the same throughput as another one is a tie
            if sum(throughput[other] == throughput[observed] for other in observed_tos) > 1:
                table["Status"].append("Tie")
            else:
                # expected_with_data[rank] is the TOS expected at this place once the no-data TOS are left out
                table["Status"].append("\u2714" if observed == expected_with_data[rank] else "\u2718")
            rank += 1
        return table

    def build_test_summary(self, priority_order, expected_order, overall_rating, vo_val, vi_val, be_val, bk_val, rssi_values=None):
        """Builds a handful of plain-English narrative sentences giving an executive-level
        overview of the whole QoS test -- traffic-class prioritization, achieved bandwidth,
        connectivity/reconnection, packet loss, and signal quality -- each derived from this
        test's actual measurements, plus an overall verdict. Mirrors
        lf_interop_throughput.Throughput.build_test_summary()'s approach for the bullets that
        aren't QoS-specific (connectivity, packet loss, signal quality).

        Args:
            priority_order: the selected TOS with data, highest throughput first (e.g. ['VO', 'VI', 'BE', 'BK']).
            expected_order: the selected TOS in expected order (e.g. ['VO', 'BE'] for --tos VO,BE).
            overall_rating: QA's priority rating (Excellent/Good/Average/Poor, Insufficient Data or Not Rated).
            vo_val/vi_val/be_val/bk_val: achieved throughput (Mbps) per traffic class.
            rssi_values: this test's client RSSI readings (same style as
                get_channel_and_rssi_list()'s rssi_list -- signed dBm as str/float, '-' for unknown).

        Returns:
            A list of plain strings, most important first.
        """
        summary = []

        # 1. Traffic-class priority ordering vs. the expected order of the selected TOS (e.g. VO > VI > BE > BK).
        tos_names = {'VO': 'Voice', 'VI': 'Video', 'BE': 'Best Effort', 'BK': 'Background'}
        expected_text = " > ".join(tos_names[tos] for tos in expected_order)
        actual_text = " > ".join(priority_order)
        if len(expected_order) < 2:
            pass  # only one TOS selected: no order to check
        elif priority_order == expected_order:
            summary.append(
                "QoS prioritization was successfully validated: traffic classes were served in the "
                "expected order ({expected}).".format(expected=expected_text))
        elif len(expected_order) > 2 and set(priority_order[:2]) == set(expected_order[:2]):
            lower_tos = expected_order[2:]
            summary.append(
                "QoS prioritization was partially validated: {top} traffic led the observed "
                "order ({order}), though {lower} {verb} not fully deprioritized as expected.".format(
                    top=" and ".join(tos_names[tos] for tos in expected_order[:2]), order=actual_text,
                    lower="/".join(tos_names[tos] for tos in lower_tos), verb="were" if len(lower_tos) > 1 else "was"))
        else:
            summary.append(
                "QoS prioritization was not maintained: the observed throughput order was {order}, "
                "which does not match the expected {expected} "
                "priority.".format(order=actual_text, expected=expected_text))

        # 2. Which class actually received the most bandwidth.
        class_vals = {"Voice (VO)": vo_val, "Video (VI)": vi_val, "Best Effort (BE)": be_val, "Background (BK)": bk_val}
        top_class = max(class_vals, key=class_vals.get)
        if top_class in ("Voice (VO)", "Video (VI)"):
            summary.append(
                "{cls} traffic received the highest bandwidth ({val} Mbps), aligning with expected QoS "
                "standards.".format(cls=top_class, val=class_vals[top_class]))
        else:
            summary.append(
                "{cls} traffic received the highest bandwidth ({val} Mbps), which does not align with "
                "expected QoS standards -- Voice/Video traffic should typically lead.".format(
                    cls=top_class, val=class_vals[top_class]))

        # 3. Connectivity / reconnection, from the wifi connectivity analysis.
        wifi_analysis_stats = getattr(self, 'wifi_analysis_stats', None)
        wifi_analysis = getattr(self, 'wifi_analysis', None)
        if wifi_analysis_stats and wifi_analysis:
            try:
                devices, connect_attempt, disconnected, scanning, association_rejection, connected, remarks, cx_time = \
                    wifi_analysis.stats_to_lists(wifi_analysis_stats)
                total_devices = len(devices)
                total_disconnects = sum(disconnected)
                never_connected = sum(1 for c in connected if c == 0)
                plural = "" if total_devices == 1 else "s"
                if total_devices:
                    if not total_disconnects:
                        summary.append(
                            "All {total} client{s} maintained a stable wireless connection throughout the "
                            "test, with no disconnections observed.".format(total=total_devices, s=plural))
                    elif not never_connected:
                        summary.append(
                            "During the test, clients experienced {n} connect/disconnect event(s); however, "
                            "all {total} client{s} were able to reconnect successfully by the end of the "
                            "test.".format(n=total_disconnects, total=total_devices, s=plural))
                    else:
                        summary.append(
                            "During the test, clients experienced {n} connect/disconnect event(s); {never} "
                            "of {total} client{s} did not reconnect by the end of the test.".format(
                                n=total_disconnects, never=never_connected, total=total_devices, s=plural))
            except Exception as e:
                logger.warning("Key findings connectivity bullet could not be computed: %s", e)

        # 4. Packet loss, from the background ping.
        background_ping = getattr(self, 'background_ping', None)
        if background_ping and background_ping.bg_stats:
            rows = list(background_ping.bg_stats.values())
            loss_values = [row['loss_percent'] for row in rows if row['sent']]
            if loss_values:
                avg_loss = sum(loss_values) / len(loss_values)
                if avg_loss <= 0:
                    summary.append(
                        "No packet loss was observed on the background ping for any client, indicating "
                        "fully reliable communication under load.")
                elif avg_loss < 2:
                    summary.append(
                        "Packet loss was minimal, averaging {avg:.1f}% across all clients, indicating "
                        "reliable communication under load.".format(avg=avg_loss))
                elif avg_loss < 10:
                    summary.append(
                        "Packet loss was moderate, averaging {avg:.1f}% across all clients.".format(avg=avg_loss))
                else:
                    summary.append(
                        "Packet loss was significant, averaging {avg:.1f}% across all clients, indicating "
                        "unreliable communication under load.".format(avg=avg_loss))

        # 5. Signal quality, from RSSI (same Excellent/Good/Fair/Poor cutoffs as the
        # per-device RSSI table: weak means worse than -65 dBm).
        readings = []
        for v in (rssi_values or []):
            try:
                readings.append(abs(float(v)))
            except (TypeError, ValueError):
                continue
        if readings:
            weak = sum(1 for v in readings if v > 65)
            if not weak:
                summary.append(
                    "Signal strength and link quality were consistent, with no clients showing weak "
                    "signal (RSSI worse than -65 dBm) during the test.")
            else:
                summary.append(
                    "{weak} of {total} client(s) showed weak signal (RSSI worse than -65 dBm) during "
                    "the test, which may have impacted their throughput results.".format(
                        weak=weak, total=len(readings)))

        # 6. Overall verdict, in QA's wording for each priority rating.
        last_line = {
            "Excellent": "Overall, the AP demonstrated excellent QoS performance.",
            "Good": "Overall, the AP demonstrated good QoS performance with minor priority deviations.",
            "Average": "Overall, the AP demonstrated average QoS performance with multiple priority deviations.",
            "Poor": "Overall, the AP demonstrated poor QoS performance, as the expected priority was not maintained.",
            "Insufficient Data": "Overall, the QoS priority could not be rated because one or more selected traffic classes had no throughput.",
            "Not Rated": "Overall, no QoS priority rating applies because only one traffic class was tested.",
        }
        summary.append(last_line[overall_rating])

        return summary

    def add_test_summary_to_report(self, report, priority_order, expected_order, overall_rating, vo_val, vi_val, be_val, bk_val, rssi_values=None):
        """Appends the "Key Findings" card (see build_test_summary()) to the report as a plain
        bulleted list. Safe to call unconditionally.
        """
        try:
            summary = self.build_test_summary(priority_order, expected_order, overall_rating, vo_val, vi_val, be_val, bk_val,
                                              rssi_values=rssi_values)
            if not summary:
                return
            items = "".join("<li style='font-size:14px; color:var(--ink); line-height:1.5;'>{}</li>".format(point)
                            for point in summary)
            report.set_custom_html(
                "<div class='info-card'><div class='info-card-header'>Key Findings</div>"
                "<ul style='margin:0; padding-left:20px; display:flex; flex-direction:column; "
                "gap:10px;'>{}</ul></div>".format(items))
            report.build_custom()
        except Exception as e:
            logger.warning("Key findings could not be added to the report: %s", e)

    def get_real_summary_values(self, data_set):
        """Throughput per traffic class (VO, VI, BE, BK), total and the priority rating (get_priority_rating()) of a run,
        from data_set (see generate_graph_data_set()). Used by the verdict card, Key Findings and the summary of
        lf_mixed_traffic.py."""
        # Determine VO, VI, BE, BK values
        # data_set is always [BK_list, BE_list, VI_list, VO_list] regardless of
        # direction (see generate_graph_data_set/set_report_data).
        bk_val = data_set[0][0]
        be_val = data_set[1][0]
        vi_val = data_set[2][0]
        vo_val = data_set[3][0]

        total_aggregate = vo_val + vi_val + be_val + bk_val

        # QA's priority rating of the selected TOS against VO > VI > BE > BK
        priority_result = self.get_priority_rating({'VO': vo_val, 'VI': vi_val, 'BE': be_val, 'BK': bk_val}, self.tos)
        return {'vo': vo_val, 'vi': vi_val, 'be': be_val, 'bk': bk_val, 'total': total_aggregate, 'priority_result': priority_result}

    def get_verdict_summary(self, data_set):
        """The overall result of the test as {'rating', 'score'} (score: the priority score, N/A when it is not rated),
        for a report that sums up several tests (lf_mixed_traffic.py)."""
        priority_result = self.get_real_summary_values(data_set)['priority_result']
        score = priority_result['score']
        return {'rating': priority_result['rating'], 'score': "N/A" if score is None else "{:g}%".format(score)}

    def add_verdict_to_report(self, report, data_set, load, title="Overall Test Verdict"):
        """Adds the verdict card (achieved load per traffic class, total, priority order, score and rating) and the Key Findings."""
        values = self.get_real_summary_values(data_set)
        vo_val, vi_val, be_val, bk_val = values['vo'], values['vi'], values['be'], values['bk']
        total_aggregate, priority_result = values['total'], values['priority_result']
        rating, expected_order, missing_tos = priority_result['rating'], priority_result['expected_order'], priority_result['missing_tos']
        priority_check_results, passed_priority_checks = priority_result['priority_check_results'], priority_result['passed_priority_checks']
        # Selected TOS by throughput, highest first, for the Key Findings bullets (expected order if all are 0 Mbps)
        priority_order = priority_result['sorted_tos'] or expected_order
        logger.info("QoS priority rating: %s, %s of %s priority checks passed, actual order %s",
                    rating, passed_priority_checks, len(priority_check_results), priority_result['actual_order'])

        # Color-code only the rating text in the Overall Test Verdict card (grey for Insufficient Data / Not Rated).
        rating_colors = {label: color for _, label, color in lf_report_modern.SCORE_RATING_BANDS}
        overall_rating_html = "<span style='color:{}; font-weight:800;'>{}</span>".format(rating_colors.get(rating, "#757575"), rating)
        score_text = "N/A" if priority_result['score'] is None else "{}/{} ({}%)".format(
            passed_priority_checks, len(priority_check_results), priority_result['score'])
        actual_order_text = priority_result['actual_order'] + (" (no data: {})".format(", ".join(missing_tos)) if missing_tos else "")

        # --- Overall Test Verdict Info Card ---
        # Achieved Load gets its own box per TOS class instead of one cramped
        # "X Mbps (VO) / Y Mbps (VI) / ..." string, so each value is readable at a glance.
        verdict_data = {
            "Total Devices Tested": str(self.num_stations),
            "Intended Load": f"{load} per TOS per client" if "Upload" not in load else f"{load} per TOS",
            "Achieved Load (VO)": f"{vo_val} Mbps",
            "Achieved Load (VI)": f"{vi_val} Mbps",
            "Achieved Load (BE)": f"{be_val} Mbps",
            "Achieved Load (BK)": f"{bk_val} Mbps",
            "Total Aggregate Throughput": f"{total_aggregate:.2f} Mbps",
            "Expected Priority Order": " > ".join(expected_order),
            "Priority Order Observed": actual_order_text,
            "Priority Score": score_text,
            "Overall Rating": overall_rating_html
        }
        report.build_info_card(
            title=title,
            items=[{"label": label, "value": value} for label, value in verdict_data.items()]
        )

        # live RSSI snapshot of the clients, only used by the signal-quality bullet of Key Findings
        channel_list, rssi_list = self.get_channel_and_rssi_list(self.input_devices_list)
        self.add_test_summary_to_report(report, priority_order=priority_order, expected_order=expected_order, overall_rating=rating,
                                        vo_val=vo_val, vi_val=vi_val, be_val=be_val, bk_val=bk_val,
                                        rssi_values=rssi_list)

    def add_results_to_report(self, report, data_set):
        """Adds the Test Results: the QoS throughput distribution graph and the Priority Validation table."""
        values = self.get_real_summary_values(data_set)
        vo_val, vi_val, be_val, bk_val = values['vo'], values['vi'], values['be'], values['bk']
        priority_result = values['priority_result']

        # --- Test Results - QoS Throughput Distribution ---
        report.set_obj_html(
            _obj_title="Test Results",
            _obj="<b>QoS Throughput Distribution</b><br>The graph below illustrates the throughput "
                 "distribution across different QoS traffic classes. The X axis represents the traffic "
                 "classes (VO, VI, BE, BK), while the Y-axis indicates the achieved throughput in Mbps."
        )
        report.build_objective()

        # One category per traffic class (not one category holding 4 series) so the
        # bars spread across the full chart width instead of clustering in the middle.
        overall_throughput_data = [
            [vo_val, vi_val, be_val, bk_val]
        ]

        graph = lf_graph_v2.lf_bar_graph(_data_set=overall_throughput_data,
                                         _xaxis_name="Traffic Class",
                                         _yaxis_name="Throughput Attained (Mbps)",
                                         _xaxis_categories=["VO", "VI", "BE", "BK"],
                                         _xaxis_label=["VO", "VI", "BE", "BK"],
                                         _graph_image_name="qos_throughput_dist",
                                         _label=["Throughput (Mbps)"],
                                         _xaxis_step=1,
                                         _graph_title="",
                                         _title_size=16,
                                         _color=['#1f6f58', '#2f80ed', '#f1b24a', '#1d9a8a'],
                                         _color_edge='black',
                                         _bar_width=0.15,
                                         _figsize=(10, 6),
                                         _legend_loc="best",
                                         _legend_box=(1.0, 1.0),
                                         _dpi=96,
                                         _show_bar_value=True,
                                         _enable_csv=True,
                                         _color_name=['#1f6f58', '#2f80ed', '#f1b24a', '#1d9a8a'])
        graph_png = graph.build_bar_graph()
        report.set_graph_image(graph_png)
        report.move_graph_image()
        report.set_csv_filename(graph.graph_image_name + ".csv")
        report.move_csv_file()
        report.build_graph()

        # --- Priority Validation Table: one row per priority level of the selected TOS (none when only one TOS ran) ---
        if priority_result['priority_check_results']:
            report.set_table_title("Priority Validation Table")
            report.build_table_title()
            report.set_table_dataframe(pd.DataFrame(self.get_priority_table(priority_result)))
            report.rating_build_table("Status", {"\u2714": "#1a7a2e", "\u2718": "#e53935", "Tie": "#f0c040", "No Data": "#757575"})

    def build_real_summary(self, report, data_set, load):
        """Real-client report (tdr content): Overall Test Verdict card, Key Findings, QoS throughput distribution chart and
        Priority Validation table. Only called when self.real_modern is set (standalone real-client or continuous robot run); other scenarios keep their existing content.
        """
        # Hide global table search bar for cleaner report
        report.set_custom_html('<style>.table-search-bar { display: none !important; }</style>')
        report.build_custom()

        self.add_verdict_to_report(report, data_set, load)

        if self.is_continuous_run and self.robo_coordinates.has_valid_coordinates():
            self.add_robo_coordinates_images_to_report(report)
        if self.do_roaming and self.roaming_bssids:
            report.set_table_title("Roaming APs / BSSIDs")
            report.build_table_title()
            nodes, node_bands, ap_bssids = [], [], []
            for node, band_map in self.roaming_bssids.items():
                for band, bssid in band_map.items():
                    nodes.append(node)
                    node_bands.append(band.upper())
                    ap_bssids.append(bssid)
            report.set_table_dataframe(pd.DataFrame({
                'AP / Node': nodes,
                'Band': node_bands,
                'BSSID': ap_bssids,
            }))
            report.build_table()

        if self.do_bandsteering and self.bssids:
            band_order = ["2.4 GHz", "5 GHz", "6 GHz"]
            ap_bssids, node_bands = [], []
            for index, bssid in enumerate(self.bssids):
                ap_bssids.append(bssid)
                node_bands.append(band_order[index] if index < len(band_order) else "Unknown")
            report.set_table_title("Band Steering BSSIDs")
            report.build_table_title()
            report.set_table_dataframe(pd.DataFrame({
                'BSSID': ap_bssids,
                'Band': node_bands,
            }))
            report.build_table()

        self.add_results_to_report(report, data_set)

    # Real-client report look per traffic class (tdr): name, bar colour, colour of the upload bar in Bi-direction
    REAL_TOS_LOOK = {'VO': ('Voice (VO)', '#1f6f58', 'lightgrey'), 'VI': ('Video (VI)', '#2f80ed', 'lightskyblue'),
                     'BE': ('Best Effort (BE)', '#f1b24a', 'mistyrose'), 'BK': ('Background (BK)', '#1d9a8a', 'wheat')}

    def real_tos_look(self, tos, labels):
        """Returns (title, description, colors, legend labels) of the per-client chart of one traffic class in the real-client report."""
        name, color, upload_color = self.REAL_TOS_LOOK[tos]
        title = "Per Client Average Throughput \u2013 {}".format(name)
        text = ("The graph below illustrates the average throughput achieved by each client for {} traffic. "
                "The X-axis represents individual client identifiers, while the Y-axis indicates throughput in Mbps.").format(name)
        if self.direction == "Bi-direction":
            return title, text, [color, upload_color], labels
        return title, text, [color], [self.direction]

    # Builds a per-TOS table dict, including only the UL or DL columns that were actually tested
    # (Bi-direction includes both; Upload/Download only includes its own side).
    def build_direction_dataframe(self, clients, macids, ssids, tos_list, uploads, downloads,
                                  avg_uploads, avg_downloads, drop_b, drop_a):
        dataframe = {
            # e.g. "1.100 android GalaxyTabA9" -> "GalaxyTabA9", matching the FTP report style
            "Client Name": [str(c).split(" ")[-1] for c in clients],
            "MAC Address": macids,
            "SSID": ssids,
            "Traffic": tos_list,
        }
        if self.direction in ("Upload", "Bi-direction"):
            dataframe["Offered UL Rate (Mbps)"] = uploads
        if self.direction in ("Download", "Bi-direction"):
            dataframe["Offered DL Rate (Mbps)"] = downloads
        if self.direction in ("Upload", "Bi-direction"):
            dataframe["Average UL Throughput Attained (Mbps)"] = avg_uploads
        if self.direction in ("Download", "Bi-direction"):
            dataframe["Average DL Throughput Attained (Mbps)"] = avg_downloads
        if self.direction in ("Upload", "Bi-direction"):
            dataframe["UL Drop (%)"] = drop_b
        if self.direction in ("Download", "Bi-direction"):
            dataframe["DL Drop (%)"] = drop_a
        return dataframe

    def build_qos_table(self, report):
        """Builds the table set on the report; in the real-client report the PASS/FAIL cells are shown as coloured badges (report_v2 rating table)."""
        if self.real_modern and ' Status ' in report.dataframe.columns:
            report.rating_build_table(' Status ', {'PASS': '#1a7a2e', 'FAIL': '#e53935'})
        else:
            report.build_table()

    def generate_report(self, data, input_setup_info, connections_download_avg, connections_upload_avg, avg_drop_a, avg_drop_b, report_path='', result_dir_name='Qos_Test_report',
                        selected_real_clients_names=None, config_devices="", iot_summary=None):
        # getting ssid list for devices, on which the test ran
        self.ssid_list = self.get_ssid_list(self.input_devices_list)

        if selected_real_clients_names is not None:
            self.num_stations = selected_real_clients_names
        data_set, load, res = self.generate_graph_data_set(data)
        # standalone real-client run (set by main()) -> tdr modern content; robo / bandsteering / mixed callers keep the existing content (built with report_v2)
        real = self.real_modern
        report = lf_report_modern(_output_pdf="interop_qos.pdf", _output_html="interop_qos.html", _path=report_path,
                                  _results_dir_name=result_dir_name)
        lf_bar_graph = graph_classes(report)[0]  # interactive report_v2 chart for this report
        report_path = report.path
        report_path_date_time = report.path_date_time
        print("path: {}".format(report_path))
        print("path_date_time: {}".format(report_path_date_time))
        report.set_title("Interop QOS")
        if real:  # tdr modern title
            report.set_title("LANforge Interop<br>QoS Test{}<br><span style='font-size:0.45em; font-weight:400;'>(Real Client Performance Validation)</span>"
                             .format(" Including IoT Devices" if iot_summary else ""))
        report.build_banner()
        # objective title and description
        if iot_summary:
            report.set_obj_html(
                _obj_title="Objective",
                _obj=(
                    "The Candela QoS (Quality of Service) Test Including IoT Devices is designed to evaluate an Access Point’s "
                    "performance and stability under specific QoS settings while handling both Real clients (Android, Windows, "
                    "Linux, iOS) and IoT devices (controlled via Home Assistant). "
                    "For Real clients, the test measures maximum achievable throughput across different traffic types (voice, "
                    "video, best effort, background) to ensure airtime fairness and validate that the AP can sustain high "
                    "traffic volumes while meeting QoS standards. "
                    "For IoT clients, the test concurrently executes device-specific actions (e.g., camera streaming, switch "
                    "toggling, lock/unlock) and monitors task execution success rate, latency, and failure rate. The goal is to "
                    "confirm that the AP can maintain QoS prioritization for Real client traffic while reliably supporting "
                    "multiple IoT devices with consistent responsiveness and control."
                )
            )
        else:
            report.set_obj_html(_obj_title="Objective",
                                _obj="The objective of the QoS (Quality of Service) traffic throughput test is to measure the maximum"
                                " achievable throughput of a network under specific QoS settings and conditions.By conducting"
                                " this test, we aim to assess the capacity of network to handle high volumes of traffic while"
                                " maintaining acceptable performance levels,ensuring that the network meets the required QoS"
                                " standards and can adequately support the expected user demands.")
        if real:  # tdr "Test Overview" wording (the IoT text stays as it is, only its heading changes)
            if self.do_roaming:
                overview_text = (
                    "The Candela QoS Test with Roaming evaluates an Access Point's ability to maintain "
                    "QoS prioritization and deliver consistent per-class throughput while real clients "
                    "roam continuously between the coverage areas of multiple APs. The test generates "
                    "simultaneous traffic for Voice (VO), Video (VI), Best Effort (BE), and Background "
                    "(BK) classes and measures throughput, drop rate, and connectivity to verify that the "
                    "APs maintain traffic prioritization and provide smooth handoffs throughout roaming."
                )
            else:
                overview_text = report.objective if iot_summary else (
                    "The Candela QoS test is designed to measure an Access Point's ability to prioritize different types of "
                    "traffic across real clients such as Android, Linux, Windows, MacBook and iOS devices. The test "
                    "generates simultaneous traffic for multiple QoS classes including Voice (VO), Video (VI), Best Effort "
                    "(BE), and Background (BK), and evaluates how effectively the AP enforces traffic prioritization "
                    "under load."
                )
            report.set_obj_html(_obj_title="Test Overview", _obj=overview_text)
        report.build_objective()
        if real:  # Overall Test Verdict, Key Findings, QoS throughput chart and Priority Validation table (tdr)
            self.build_real_summary(report, data_set, load)
        # Initialize counts and lists for device types
        android_devices, windows_devices, linux_devices, ios_devices, ios_mob_devices = 0, 0, 0, 0, 0
        all_devices_names = []
        device_type = []
        total_devices = ""
        for i in self.real_client_list:
            split_device_name = i.split(" ")
            if 'android' in split_device_name:
                all_devices_names.append(split_device_name[2] + ("(Android)"))
                device_type.append("Android")
                android_devices += 1
            elif 'Win' in split_device_name:
                all_devices_names.append(split_device_name[2] + ("(Windows)"))
                device_type.append("Windows")
                windows_devices += 1
            elif 'Lin' in split_device_name:
                all_devices_names.append(split_device_name[2] + ("(Linux)"))
                device_type.append("Linux")
                linux_devices += 1
            elif 'Mac' in split_device_name:
                all_devices_names.append(split_device_name[2] + ("(Mac)"))
                device_type.append("Mac")
                ios_devices += 1
            elif 'iOS' in split_device_name:
                all_devices_names.append(split_device_name[2] + ("(iOS)"))
                device_type.append("iOS")
                ios_mob_devices += 1

        # Build total_devices string based on counts
        if android_devices > 0:
            total_devices += f" Android({android_devices})"
        if windows_devices > 0:
            total_devices += f" Windows({windows_devices})"
        if linux_devices > 0:
            total_devices += f" Linux({linux_devices})"
        if ios_devices > 0:
            total_devices += f" Mac({ios_devices})"
        if ios_mob_devices > 0:
            total_devices += f" iOS({ios_mob_devices})"

        # Test setup information table for devices in device list
        if config_devices == "":
            test_setup_info = {
                "Device List": ", ".join(all_devices_names),
                "Number of Stations": "Total" + f"({self.num_stations})" + total_devices,
                "Traffic Duration in minutes": round(int(self.test_duration) / 60, 2),
                "Protocol": (self.traffic_type.strip("lf_")).upper(),
                "Traffic Direction": self.direction,
                "TOS": self.tos,
                "Per TOS Load in Mbps": load
            }
        # Test setup information table for devices in groups
        else:
            group_names = ', '.join(config_devices.keys())
            profile_names = ', '.join(config_devices.values())
            configmap = "Groups:" + group_names + " -> Profiles:" + profile_names
            test_setup_info = {
                'Configuration': configmap,
                "Traffic Duration in minutes": round(int(self.test_duration) / 60, 2),
                "Protocol": (self.traffic_type.strip("lf_")).upper(),
                "Traffic Direction": self.direction,
                "TOS": self.tos,
                "Per TOS Load in Mbps": load
            }
        ap_mentioned = any(arg.startswith("--ap_name") or arg.startswith("-ap_name") for arg in sys.argv) or (
            self.ap_name and self.ap_name not in ("Test-AP", "None", "none", ""))
        security_mentioned = any(arg.startswith("--security") for arg in sys.argv) or (
            self.security and self.security not in ("open", "None", "none", ""))
        ssid_mentioned = any(arg.startswith("--ssid") for arg in sys.argv) or bool(
            self.ssid and self.ssid not in ("None", "none", ""))

        if ap_mentioned and self.ap_name and self.ap_name not in ("None", "none", ""):
            test_setup_info["AP Model"] = self.ap_name
        if ssid_mentioned and self.ssid and self.ssid not in ("None", "none", ""):
            test_setup_info["SSID"] = self.ssid
        if security_mentioned and self.security and self.security not in ("None", "none", ""):
            test_setup_info["Security"] = self.security
        print(res["throughput_table_df"])
        if self.is_continuous_run:
            del test_setup_info["Traffic Duration in minutes"]
            test_setup_info["Robot IP"] = self.robot_ip
            test_setup_info["Selected Coordinates"] = self.coordinate_list
            test_setup_info["no of cycles"] = self.cycles

        if iot_summary:
            test_setup_info = with_iot_params_in_table(test_setup_info, iot_summary)
        if real:  # tdr: devices are listed in the Device Summary card and this table moves to the end of the report
            test_setup_info.pop("Device List", None)
            test_setup_info.pop("Number of Stations", None)
        else:  # existing content, the overall table / graph are replaced by the verdict card / QoS chart for real
            if not self.robot_test:  # robot (band steering) runs show Test Configuration at the end of the report
                add_setup_table(report, test_setup_info, "Test Configuration")
            report.set_table_title(
                f"Overall observed average {self.direction.lower()} throughput for all TOS i.e BK | BE | Video (VI) | Voice (VO)")
            report.build_table_title()
            df_throughput = pd.DataFrame(res["throughput_table_df"])
            report.set_table_dataframe(df_throughput)
            report.build_table()
            for _key in res["graph_df"]:
                report.set_obj_html(
                    _obj_title=f"Overall observed average {self.direction.lower()} throughput for {len(self.input_devices_list)} clients with different TOS.",
                    _obj=f"The below graph represents overall observed average {self.direction.lower()} throughput (averaged over the test duration) for all "
                    "connected stations running BK, BE, VO, VI traffic with different "
                    f"intended loads{load} per tos")
            report.build_objective()
            graph = lf_bar_graph(_data_set=data_set,
                                 _xaxis_name="Load per Type of Service",
                                 _yaxis_name="Throughput (Mbps)",
                                 _xaxis_categories=["BK,BE,VI,VO"],
                                 _xaxis_label=['1 Mbps', '2 Mbps', '3 Mbps', '4 Mbps', '5 Mbps'],
                                 _graph_image_name=f"tos_download_{_key}Hz",
                                 _label=["BK", "BE", "VI", "VO"],
                                 _xaxis_step=1,
                                 _graph_title=f"Overall observed average {self.direction.lower()} throughput – BK,BE,VO,VI traffic streams",
                                 _title_size=16,
                                 _color=['orange', 'lightcoral', 'steelblue', 'lightgrey'],
                                 _color_edge='black',
                                 _bar_width=0.15,
                                 _figsize=(18, 6),
                                 _legend_loc="best",
                                 _legend_box=(1.0, 1.0),
                                 _dpi=96,
                                 _show_bar_value=True,
                                 _enable_csv=True,
                                 _color_name=['orange', 'lightcoral', 'steelblue', 'lightgrey'])
            graph_png = graph.build_bar_graph()
            print("graph name {}".format(graph.graph_image_name))
            report.set_graph_image(graph_png)
            # need to move the graph image to the results directory
            report.move_graph_image()
            report.set_csv_filename(graph.graph_image_name + ".csv")
            report.move_csv_file()
            report.build_graph()
        self.generate_individual_graph(res, report, connections_download_avg, connections_upload_avg, avg_drop_a, avg_drop_b)
        if self.do_bandsteering:
            self.add_bandsteering_summary_to_report(report, self.band_steering_df)
            self.get_bandsteering_stats(report=report, data=self.band_steering_df)
        if self.do_roaming:
            self.get_roaming_stats(report=report, data=self.band_steering_df)
        if self.is_continuous_run and self.cycle_log:
            report.set_table_title("{} Cycle Summary".format("Roaming" if self.do_roaming else "Band Steering" if self.do_bandsteering else "Continuous Run"))
            report.build_table_title()
            report.set_custom_html("<p>Total Cycles Completed: {} of {}</p>".format(len(self.cycle_log), self.cycles))
            report.build_custom()
            cycle_numbers, start_times, end_times, time_taken = [], [], [], []
            for cycle_num, start, end in self.cycle_log:
                cycle_numbers.append(cycle_num)
                start_times.append(start.strftime("%d/%m %I:%M:%S %p"))
                end_times.append(end.strftime("%d/%m %I:%M:%S %p"))
                total_seconds = int((end - start).total_seconds())
                minutes, seconds = divmod(total_seconds, 60)
                time_taken.append("{} min {:02d} sec".format(minutes, seconds))
            report.set_table_dataframe(pd.DataFrame({
                "Iteration": cycle_numbers,
                "Start Time": start_times,
                "End Time": end_times,
                "Time Taken": time_taken,
            }))
            report.build_table()
        # To add charging timestamps of robot in report when bandsteering/roaming is enabled
        if self.is_continuous_run and len(self.robot.charging_timestamps) != 0:
            report.set_obj_html(_obj_title="Charging Timestamps",
                                _obj="")
            report.build_objective()
            df = pd.DataFrame(
                self.robot.charging_timestamps,
                columns=[
                    "charge_dock_arrival_timestamp",
                    "charging_completion_timestamp"
                ]
            )
            # Add S.No column
            df.insert(0, "S.No", range(1, len(df) + 1))
            report.set_table_dataframe(df)
            report.build_table()
        if self.is_continuous_run and self.per_client_graphs:
            band_categories = ["2.4 GHz", "5 GHz", "6 GHz"]
            band_key_to_index = {'2': 0, '5': 1, '6': 2}
            client_df = pd.DataFrame(self.band_steering_df).rename(columns={"timestamp": "TIMESTAMP"})
            bssid_cols = [c for c in client_df.columns if "BSSID" in c]
            channel_cols = [c for c in client_df.columns if "Channel" in c]
            rssi_cols = [c for c in client_df.columns if "RSSI" in c]
            for col in bssid_cols:
                device_name = col.replace("BSSID", "").strip()
                channel_col = next((c for c in channel_cols if device_name in c), None)
                rssi_col = next((c for c in rssi_cols if device_name in c), None)
                if not channel_col or not rssi_col or client_df.empty:
                    continue
                # Client name to show in the report: username for Android, hostname for laptops
                client_name = next((entry.split(" ")[-1] for entry in self.real_client_list
                                    if entry.split(" ")[0] == device_name), device_name)

                client_timestamps = client_df["TIMESTAMP"].values.tolist()
                client_channel = [int(channel) if pd.notna(channel) and channel > 0 else None
                                  for channel in pd.to_numeric(client_df[channel_col], errors='coerce')]
                client_bssid = client_df[col].values.tolist()
                client_rssi = [rssi if pd.notna(rssi) else None
                               for rssi in pd.to_numeric(client_df[rssi_col].astype(str).str.replace("dBm", "").str.strip(), errors='coerce')]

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

                report.set_obj_html(
                    # Use the client name(Username for androids, Hostname for laptops) to identify in report
                    _obj_title=f"Real Time Band - {client_name}",
                    _obj=f"The graph below illustrates the Wi-Fi band {client_name} was connected to "
                         f"throughout the test. The X-axis represents time, while the Y-axis "
                         f"indicates the band (2.4 GHz, 5 GHz, or 6 GHz).")
                report.build_objective()
                graph_png = lf_graph_v2.lf_line_graph(
                    _data_set=[client_band],
                    _xaxis_name="Time",
                    _yaxis_name="Band",
                    _xaxis_categories=client_timestamps,
                    _yaxis_categories=band_categories,
                    _label=["Band"],
                    _graph_image_name=f"line_graph_band_{device_name}",
                ).build_line_graph()
                report.set_graph_image(graph_png)
                report.move_graph_image()
                report.build_graph()

                report.set_obj_html(
                    _obj_title=f"Real Time WiFi Channel - {client_name}",
                    _obj=f"The graph below illustrates the Wi-Fi channel {client_name} was connected to "
                         f"throughout the test. The X-axis represents time, while the Y-axis "
                         f"indicates the channel number.")
                report.build_objective()
                graph_png = lf_graph_v2.lf_line_graph(
                    _data_set=[client_channel],
                    _xaxis_name="Time",
                    _yaxis_name="WiFi Channel",
                    _xaxis_categories=client_timestamps,
                    _label=["Channel"],
                    _graph_image_name=f"line_graph_channel_{device_name}",
                ).build_line_graph()
                report.set_graph_image(graph_png)
                report.move_graph_image()
                report.build_graph()

                report.set_obj_html(
                    _obj_title=f"Real Time RSSI - {client_name}",
                    _obj=f"The graph below illustrates the received signal strength (RSSI) of "
                         f"{client_name} throughout the test. "
                         f"The X-axis represents time, while the Y-axis indicates the signal "
                         f"strength in dBm.")
                report.build_objective()
                graph_png = lf_graph_v2.lf_line_graph(
                    _data_set=[client_rssi],
                    _xaxis_name="Time",
                    _yaxis_name="RSSI (dBm)",
                    _xaxis_categories=client_timestamps,
                    _label=["RSSI"],
                    _graph_image_name=f"line_graph_rssi_{device_name}",
                ).build_line_graph()
                report.set_graph_image(graph_png)
                report.move_graph_image()
                report.build_graph()
        if not real and not self.robot_test:  # robot runs add it at the end, after Test Configuration
            add_setup_table(report, input_setup_info, "Information")

        if iot_summary:
            self.build_iot_report_section(report, iot_summary)
        if self.robot_test and not real:  # robot runs: Test Configuration and Information at the end of the report
            add_setup_table(report, test_setup_info, "Test Configuration")
            add_setup_table(report, input_setup_info, "Information")
        if real:  # tdr: opt-in wifi analysis / background ping sections, then the Test Configuration and Device Summary cards at the end
            self.add_wifi_analysis_to_report(report)
            if self.background_ping:
                # Add background ping timeline and stats using shared method from lf_interop_ping.py
                self.background_ping.add_background_ping_to_report(
                    report, csv_file=os.path.join(report.path_date_time, "client_connectivity_ping_statistics.csv"), date_axis=True)
            report.build_info_card(title="Test Configuration", items=[{"label": label, "value": str(value)} for label, value in test_setup_info.items()])
            report.build_device_summary_card([{"name": name.split("(")[0], "platform": platform} for name, platform in zip(all_devices_names, device_type)])
        # recorded device issues in csv
        if self.device_issue_log:
            issues_df = pd.DataFrame(self.device_issue_log)
            issues_df.to_csv(os.path.join(report_path_date_time, "clients_issue.csv"), index=False)
        report.build_footer()
        report.write_html()
        report.write_pdf()
        logger.info("Monitoring Duration: {}".format(self.format_monitoring_duration()))

    # Generates a separate table in the report for each group, including its respective devices.
    def generate_dataframe(self, groupdevlist, clients_list, mac, ssid, tos, upload, download, individual_upload,
                           individual_download, test_input, individual_drop_b, individual_drop_a, pass_fail_list):
        clients = []
        macids = []
        ssids = []
        tos_a = []
        uploads = []
        downloads = []
        individual_uploads = []
        individual_downloads = []
        individual_b_drop = []
        individual_a_drop = []
        input_list = []
        status = []
        interop_tab_data = self.json_get('/adb/')["devices"]
        for i in range(len(clients_list)):
            for j in groupdevlist:
                # For a string like "1.360 Lin test3":
                # - clients_list[i].split(" ")[2] gives 'test3' (device name)
                # - clients_list[i].split(" ")[1] gives 'Lin' (OS type)
                # This condition filters out Android clients and matches device name with j
                if j == clients_list[i].split(" ")[2] and clients_list[i].split(" ")[1] != 'android':
                    clients.append(clients_list[i])
                    macids.append(mac[i])
                    ssids.append(ssid[i])
                    tos_a.append(tos[i])
                    uploads.append(upload[i])
                    downloads.append(download[i])
                    individual_uploads.append(individual_upload[i])
                    individual_downloads.append(individual_download[i])
                    if self.direction == "Bi-direction":
                        individual_b_drop.append(individual_drop_b[i])
                        individual_a_drop.append(individual_drop_a[i])
                    elif self.direction == "Download":
                        individual_a_drop.append(individual_drop_a[i])
                    else:
                        individual_b_drop.append(individual_drop_b[i])
                    if self.expected_passfail_val or self.csv_name:
                        input_list.append(test_input[i])
                        status.append(pass_fail_list[i])
                # For a string like 1.15 android samsungmob:
                # - clients_list[i].split(' ')[2] (e.g., 'samsungmob') matches item['user-name']
                # - The group name (e.g., 'RZCTA09CTXF') matches with item['name'].split('.')[2]
                else:
                    for dev in interop_tab_data:
                        for item in dev.values():
                            if item['user-name'] == clients_list[i].split(' ')[2] and j == item['name'].split('.')[2]:
                                clients.append(clients_list[i])
                                macids.append(mac[i])
                                ssids.append(ssid[i])
                                tos_a.append(tos[i])
                                uploads.append(upload[i])
                                downloads.append(download[i])
                                individual_uploads.append(individual_upload[i])
                                individual_downloads.append(individual_download[i])
                                if self.direction == "Bi-direction":
                                    individual_b_drop.append(individual_drop_b[i])
                                    individual_a_drop.append(individual_drop_a[i])
                                elif self.direction == "Download":
                                    individual_a_drop.append(individual_drop_a[i])
                                else:
                                    individual_b_drop.append(individual_drop_b[i])
                                if self.expected_passfail_val or self.csv_name:
                                    input_list.append(test_input[i])
                                    status.append(pass_fail_list[i])
        if len(clients) != 0:
            bk_dataframe = {
                " Client Name ": clients,
                " MAC ": macids,
                " SSID ": ssids,
                " Type of traffic ": tos_a,
                " Offered upload rate(Mbps) ": uploads,
                " Offered download rate(Mbps) ": downloads,
                " Observed average upload rate(Mbps) ": individual_uploads,
                " Observed average download rate(Mbps)": individual_downloads,

            }
            if self.direction == "Bi-direction":
                bk_dataframe[" Observed average upload drop (%)"] = individual_b_drop
                bk_dataframe[" Observed average download drop (%)"] = individual_a_drop
            else:
                if self.direction == "Upload":
                    bk_dataframe[" Observed average upload drop (%)"] = individual_b_drop
                    bk_dataframe[" Observed average download drop (%)"] = [0.0] * len(individual_b_drop)
                elif self.direction == "Download":
                    bk_dataframe[" Observed average upload drop (%)"] = [0.0] * len(individual_a_drop)
                    bk_dataframe[" Observed average download drop (%)"] = individual_a_drop

            if self.real_modern:  # tdr table style for the real-client report (short client names, only the tested direction's columns)
                bk_dataframe = self.build_direction_dataframe(clients, macids, ssids, tos_a, uploads, downloads, individual_uploads,
                                                              individual_downloads, individual_b_drop, individual_a_drop)
            if self.expected_passfail_val or self.csv_name:
                bk_dataframe[" Expected " + self.direction + " rate(Mbps)"] = input_list
                bk_dataframe[" Status "] = status
            return bk_dataframe
        else:
            return None

    def get_live_view_images(self, multicast_exists=False):
        """
        This function looks for throughput and RSSI images for each floor
        in the 'live_view_images' folder within `self.result_dir`.
        It waits up to **60 seconds** for each image. If an image is found,then,
        their name/path will be stored for the report purposes,otherwise, it's skipped.

        Parameters:
        multicast_exists (bool): Indicates whether multicast traffic is present during the test.
        When running Testhouse with mixed traffic , such as both QoS and multicast,
        the overall report may show duplicate RSSI live view images, since the RSSI values are identical for both the tests.
        """
        image_paths_by_tos = {}      # { "BE": [img1, img2, ...], "VO": [...], ... }
        rssi_image_paths_by_floor = {} if not multicast_exists else {}  # Empty if skipping RSSI
        # Robot currently supports single-floor testing only, So setting the floors value to 1
        if self.robot_test:
            self.total_floors = 1
        for floor in range(int(self.total_floors)):
            for tos in self.tos:
                timeout = 200  # seconds

                throughput_image_path = os.path.join(self.result_dir, "live_view_images", f"{self.test_name}_throughput_{tos}_{floor + 1}.png")

                if not multicast_exists:
                    rssi_image_path = os.path.join(self.result_dir, "live_view_images", f"{self.test_name}_rssi_{floor + 1}.png")

                start_time = time.time()

                while True:
                    throughput_ready = os.path.exists(throughput_image_path)
                    rssi_ready = True if multicast_exists else os.path.exists(rssi_image_path)

                    if throughput_ready and rssi_ready:
                        break

                    if time.time() - start_time > timeout:
                        print(f"Timeout: Images for TOS '{tos}' on Floor {floor + 1} not found within 200 seconds.")
                        break
                    time.sleep(1)

                if throughput_ready:
                    image_paths_by_tos.setdefault(tos, []).append(throughput_image_path)

            # Only check and store RSSI if not multicast
            if not multicast_exists and os.path.exists(rssi_image_path):
                rssi_image_paths_by_floor[floor + 1] = rssi_image_path

        return image_paths_by_tos, rssi_image_paths_by_floor

    def generate_individual_graph(self, res, report, connections_download_avg, connections_upload_avg, avg_drop_a, avg_drop_b, totalfloors=None, multicast_exists=False, graph_no=''):
        # Required when generate_individual_graph() called explicitly from mixed traffic
        if totalfloors is not None:
            self.total_floors = totalfloors
        load = ""
        upload_list, download_list, individual_upload_list, individual_download_list = [], [], [], []
        individual_set, colors, labels = [], [], []
        individual_drop_a_list, individual_drop_b_list = [], []
        list1 = [[], [], [], []]
        data_set = {}
        # report_v2 report -> interactive charts; a legacy report handed in by lf_mixed_traffic / lf_multi_traffic / webgui keeps its PNG charts
        lf_bar_graph_horizontal = graph_classes(report)[1]
        # real-client report (tdr): per-class look, short client names, direction-only tables; never for robo / bandsteering / mixed callers
        real = self.real_modern and hasattr(report, 'build_info_card')
        # "1.100 android Pixel" -> "Pixel" for the chart labels (the real-client report also uses them as chart data / csv)
        short_names = [str(c).split(" ")[-1] for c in self.real_client_list1]
        client_display_names = short_names if real else self.real_client_list1
        marks = {}  # where each traffic class block starts in report.html (the real-client report lists them in tdr order)
        try:
            if (self.dowebgui and self.get_live_view) or multicast_exists:
                tos_images, rssi_images = self.get_live_view_images()
        except Exception:
            logger.error("Live View images not found")
        # Initialized dictionaries to store average upload ,download and drop values with respect to tos
        avg_res = {'Upload': {
            'VO': [],
            'VI': [],
            'BE': [],
            'BK': []
        },
            'Download': {
            'VO': [],
                'VI': [],
                'BE': [],
                'BK': []
        }
        }
        drop_res = {'drop_a': {
            'VO': [],
            'VI': [],
            'BE': [],
            'BK': []
        },
            'drop_b': {
            'VO': [],
                'VI': [],
                'BE': [],
                'BK': []
        }
        }
        rate_down = str(str(int(self.cx_profile.side_b_min_bps) / 1000000) + ' ' + 'Mbps')
        rate_up = str(str(int(self.cx_profile.side_a_min_bps) / 1000000) + ' ' + 'Mbps')
        # Updated the dictionaries with the respective average upload download and drop values for a particular tos
        # EXAMPLE DATA FOR UPLOAD:
        # {'1.10androidSamsung_M21_UDP_UL_VI-0': 1.0, '1.10androidSamsung_M21_UDP_UL_VO-1': 0.96,'1.10androidSamsung_M21_UDP_UL_BE- 2': 0.78,'1.10androidSamsung_M21_UDP_UL_BK-3': 1.0}
        if self.direction == 'Upload':
            load = rate_up
            data_set = res['test_results'][0][1]
            for _client in range(len(self.real_client_list)):
                individual_download_list.append('0.0')
                individual_drop_a_list.append('0.0')
            for key, val in connections_upload_avg.items():
                tos = key.split('_')[-1].split('-')[0]
                avg_res[self.direction][tos].append(val)
            for key, val in avg_drop_b.items():
                tos = key.split('_')[-1].split('-')[0]
                drop_res['drop_b'][tos].append(val)
        else:
            if self.direction == 'Download':
                load = rate_down
                data_set = res['test_results'][0][0]
                for _client in range(len(self.real_client_list)):
                    individual_upload_list.append('0.0')
                    individual_drop_b_list.append('0.0')
                for key, val in connections_download_avg.items():
                    tos = key.split('_')[-1].split('-')[0]
                    avg_res[self.direction][tos].append(val)
                for key, val in avg_drop_a.items():
                    tos = key.split('_')[-1].split('-')[0]
                    drop_res['drop_a'][tos].append(val)
        tos_type = ['Background', 'Besteffort', 'Video', 'Voice']
        load_list = []
        traffic_type_list = []
        traffic_direction_list = []
        bk_tos_list = []
        be_tos_list = []
        vi_tos_list = []
        vo_tos_list = []
        traffic_type = (self.traffic_type.strip("lf_")).upper()
        for _client in range(len(self.real_client_list)):
            upload_list.append(rate_up)
            download_list.append(rate_down)
            traffic_type_list.append(traffic_type.upper())
            bk_tos_list.append(tos_type[0])
            be_tos_list.append(tos_type[1])
            vi_tos_list.append(tos_type[2])
            vo_tos_list.append(tos_type[3])
            load_list.append(load)
            traffic_direction_list.append(self.direction)
        # print(traffic_type_list,traffic_direction_list,bk_tos_list,be_tos_list,vi_tos_list,vo_tos_list)
        if self.direction == "Bi-direction":
            load = 'Upload' + ':' + rate_up + ',' + 'Download' + ':' + rate_down
            for key in res['test_results'][0][0]:
                list1[0].append(res['test_results'][0][0][key]['VI'])
                list1[1].append(res['test_results'][0][0][key]['VO'])
                list1[2].append(res['test_results'][0][0][key]['BK'])
                list1[3].append(res['test_results'][0][0][key]['BE'])
            for key in res['test_results'][0][1]:
                list1[0].append(res['test_results'][0][1][key]['VI'])
                list1[1].append(res['test_results'][0][1][key]['VO'])
                list1[2].append(res['test_results'][0][1][key]['BK'])
                list1[3].append(res['test_results'][0][1][key]['BE'])
            for key, val in connections_upload_avg.items():
                tos = key.split('_')[-1].split('-')[0]
                avg_res['Upload'][tos].append(val)
            for key, val in connections_download_avg.items():
                tos = key.split('_')[-1].split('-')[0]
                avg_res['Download'][tos].append(val)
            for key, val in avg_drop_b.items():
                tos = key.split('_')[-1].split('-')[0]
                drop_res['drop_b'][tos].append(val)
            for key, val in avg_drop_a.items():
                tos = key.split('_')[-1].split('-')[0]
                drop_res['drop_a'][tos].append(val)
        x_fig_size = 15
        y_fig_size = len(self.real_client_list1) * .5 + 4
        if len(res.keys()) > 0:
            if "throughput_table_df" in res:
                res.pop("throughput_table_df")
            if "graph_df" in res:
                res.pop("graph_df")
                # If a CSV filename is provided, retrieve the expected values for each device from the CSV file
                if not self.expected_passfail_val and self.csv_name:
                    test_input_list = self.get_csv_expected_val()
                if "BK" in self.tos:
                    marks['BK'] = len(report.html)
                    if self.direction == "Bi-direction":
                        individual_set = list1[2]
                        individual_download_list = avg_res['Download']['BK']
                        individual_upload_list = avg_res['Upload']['BK']
                        individual_drop_a_list = drop_res['drop_a']['BK']
                        individual_drop_b_list = drop_res['drop_b']['BK']
                        colors = ['orange', 'wheat']
                        labels = ["Download", "Upload"]
                    else:
                        individual_set = [data_set[load]['BK']]
                        colors = ['orange']
                        labels = ['BK']
                        if self.direction == "Upload":
                            individual_upload_list = avg_res['Upload']['BK']
                            individual_drop_b_list = drop_res['drop_b']['BK']
                        elif self.direction == "Download":
                            individual_download_list = avg_res['Download']['BK']
                            individual_drop_a_list = drop_res['drop_a']['BK']
                    report.set_obj_html(
                        _obj_title=f"Individual observed average {self.direction.lower()} throughput with intended load {load}/station for traffic BK.",
                        _obj=f"The below graph represents individual observed average throughput (averaged over the test duration) for {len(self.input_devices_list)} clients running BK "
                        f"traffic. X-axis shows “Throughput in Mbps” and Y-axis shows “Client names”.")
                    if real:  # tdr look of this traffic class
                        title, text, colors, labels = self.real_tos_look('BK', labels)
                        report.set_obj_html(_obj_title=title, _obj=text)
                    report.build_objective()
                    # print(upload_list, download_list, individual_download_list, individual_upload_list)
                    graph = lf_bar_graph_horizontal(_data_set=individual_set, _xaxis_name="Throughput in Mbps",
                                                    _yaxis_name="Client names",
                                                    _yaxis_categories=client_display_names,
                                                    _yaxis_label=client_display_names,
                                                    _label=labels,
                                                    _yaxis_step=1,
                                                    _yticks_font=8,
                                                    _yticks_rotation=None,
                                                    _graph_title=f"Individual observed average {self.direction.lower()} throughput for BK traffic",
                                                    _title_size=16,
                                                    _figsize=(x_fig_size, y_fig_size),
                                                    _legend_loc="best",
                                                    _legend_box=(1.0, 1.0),
                                                    _color_name=colors,
                                                    _show_bar_value=True,
                                                    _enable_csv=True,
                                                    _graph_image_name="bk_{}{}".format(self.direction, graph_no), _color_edge=['black'],
                                                    _color=colors)
                    if real:  # tdr axis names / chart title
                        graph.xaxis_name, graph.yaxis_name, graph.title = "Average Throughput Attained", "Wireless Clients", title
                    graph_png = graph.build_bar_graph_horizontal()
                    print("graph name {}".format(graph.graph_image_name))
                    report.set_graph_image(graph_png)
                    # need to move the graph image to the results
                    report.move_graph_image()
                    report.set_csv_filename(graph.graph_image_name + ".csv")
                    report.move_csv_file()
                    report.build_graph()
                    if (self.dowebgui and self.get_live_view) or multicast_exists:
                        if not self.robot_test:
                            for image_path in tos_images['BK']:
                                self.add_live_view_image_to_report(report, image_path, "BK heatmap")
                    individual_avgupload_list = []
                    individual_avgdownload_list = []
                    for i in range(len(individual_upload_list)):
                        individual_avgupload_list.append(str(str(individual_upload_list[i]) + ' ' + 'Mbps'))
                    for j in range(len(individual_download_list)):
                        individual_avgdownload_list.append(str(str(individual_download_list[j]) + ' ' + 'Mbps'))
                    if self.expected_passfail_val:
                        test_input_list = [self.expected_passfail_val for val in range(len(self.real_client_list))]
                    # Calculating the pass/fail criteria when either expected_passfail_val or csv_name is provided
                    if self.expected_passfail_val or self.csv_name:
                        pass_fail_list = self.get_pass_fail_list(test_input_list, individual_avgupload_list, individual_avgdownload_list)

                    if self.group_name:
                        for key, val in self.group_device_map.items():
                            if self.expected_passfail_val or self.csv_name:
                                dataframe = self.generate_dataframe(
                                    val,
                                    self.real_client_list,
                                    self.mac_id_list,
                                    self.ssid_list,
                                    bk_tos_list,
                                    upload_list,
                                    download_list,
                                    individual_avgupload_list,
                                    individual_avgdownload_list,
                                    test_input_list,
                                    individual_drop_b_list,
                                    individual_drop_a_list,
                                    pass_fail_list)
                            else:
                                dataframe = self.generate_dataframe(
                                    val,
                                    self.real_client_list,
                                    self.mac_id_list,
                                    self.ssid_list,
                                    bk_tos_list,
                                    upload_list,
                                    download_list,
                                    individual_avgupload_list,
                                    individual_avgdownload_list,
                                    [],
                                    individual_drop_b_list,
                                    individual_drop_a_list,
                                    [])
                            if dataframe:
                                report.set_obj_html("", "Group: {}".format(key))
                                report.build_objective()
                                print("dataframe", dataframe)
                                dataframe1 = pd.DataFrame(dataframe)
                                report.set_table_dataframe(dataframe1)
                                self.build_qos_table(report)
                    else:
                        bk_dataframe = {
                            " Client Name ": self.real_client_list,
                            " MAC ": self.mac_id_list,
                            " SSID ": self.ssid_list,
                            " Type of traffic ": bk_tos_list,
                            " Offered upload rate ": upload_list,
                            " Offered download rate ": download_list,
                            " Observed average upload rate ": individual_avgupload_list,
                            " Observed average download rate": individual_avgdownload_list,
                        }
                        bk_dataframe[" Observed average upload drop (%)"] = individual_drop_b_list
                        bk_dataframe[" Observed average download drop (%)"] = individual_drop_a_list
                        if real:  # tdr table style (short client names, only the tested direction's columns)
                            bk_dataframe = self.build_direction_dataframe(
                                self.real_client_list, self.mac_id_list, self.ssid_list, bk_tos_list, upload_list, download_list,
                                individual_avgupload_list, individual_avgdownload_list, individual_drop_b_list, individual_drop_a_list)
                        if self.expected_passfail_val or self.csv_name:
                            bk_dataframe[" Expected " + self.direction + " rate(Mbps)"] = test_input_list
                            bk_dataframe[" Status "] = pass_fail_list
                        dataframe1 = pd.DataFrame(bk_dataframe)
                        report.set_table_dataframe(dataframe1)
                        self.build_qos_table(report)
                logger.info("Graph and table for BK tos are built")
                if "BE" in self.tos:
                    marks['BE'] = len(report.html)
                    if self.direction == "Bi-direction":
                        individual_set = list1[3]
                        individual_download_list = avg_res['Download']['BE']
                        individual_upload_list = avg_res['Upload']['BE']
                        individual_drop_a_list = drop_res['drop_a']['BE']
                        individual_drop_b_list = drop_res['drop_b']['BE']
                        colors = ['lightcoral', 'mistyrose']
                        labels = ['Download', 'Upload']
                    else:
                        individual_set = [data_set[load]['BE']]
                        colors = ['violet']
                        labels = ['BE']
                        if self.direction == "Upload":
                            individual_upload_list = avg_res['Upload']['BE']
                            individual_drop_b_list = drop_res['drop_b']['BE']
                        elif self.direction == "Download":
                            individual_download_list = avg_res['Download']['BE']
                            individual_drop_a_list = drop_res['drop_a']['BE']
                    report.set_obj_html(
                        _obj_title=f"Individual observed average {self.direction.lower()} throughput with intended load {load}/station for traffic BE.",
                        _obj=f"The below graph represents individual observed average throughput (averaged over the test duration) for {len(self.input_devices_list)} clients running BE "
                        f"traffic. X-axis shows “Throughput in Mbps” and Y-axis shows "
                        f"“Client names”.")
                    # print("individual set",individual_set)
                    if real:  # tdr look of this traffic class
                        title, text, colors, labels = self.real_tos_look('BE', labels)
                        report.set_obj_html(_obj_title=title, _obj=text)
                    report.build_objective()
                    graph = lf_bar_graph_horizontal(_data_set=individual_set, _yaxis_name="Client names",
                                                    _xaxis_name="Throughput in Mbps",
                                                    _yaxis_categories=client_display_names,
                                                    _yaxis_label=client_display_names,
                                                    _label=labels,
                                                    _yaxis_step=1,
                                                    _yticks_font=8,
                                                    _yticks_rotation=None,
                                                    _graph_title=f"Individual observed average {self.direction.lower()} throughput for BE traffic",
                                                    _title_size=16,
                                                    _figsize=(x_fig_size, y_fig_size),
                                                    _legend_loc="best",
                                                    _legend_box=(1.0, 1.0),
                                                    _color_name=colors,
                                                    _show_bar_value=True,
                                                    _enable_csv=True,
                                                    _graph_image_name="be_{}{}".format(self.direction, graph_no), _color_edge=['black'],
                                                    _color=colors)
                    if real:  # tdr axis names / chart title
                        graph.xaxis_name, graph.yaxis_name, graph.title = "Average Throughput Attained", "Wireless Clients", title
                    graph_png = graph.build_bar_graph_horizontal()
                    print("graph name {}".format(graph.graph_image_name))
                    report.set_graph_image(graph_png)
                    # need to move the graph image to the results
                    report.move_graph_image()
                    report.set_csv_filename(graph.graph_image_name + ".csv")
                    report.move_csv_file()
                    report.build_graph()
                    if (self.dowebgui and self.get_live_view) or multicast_exists:
                        if not self.robot_test:
                            for image_path in tos_images['BE']:
                                self.add_live_view_image_to_report(report, image_path, "BE heatmap")
                    individual_avgupload_list = []
                    individual_avgdownload_list = []
                    for i in range(len(individual_upload_list)):
                        individual_avgupload_list.append(str(str(individual_upload_list[i]) + ' ' + 'Mbps'))
                    for j in range(len(individual_download_list)):
                        individual_avgdownload_list.append(str(str(individual_download_list[j]) + ' ' + 'Mbps'))
                    if self.expected_passfail_val:
                        test_input_list = [self.expected_passfail_val for val in range(len(self.real_client_list))]
                    # Calculating the pass/fail criteria when either expected_passfail_val or csv_name is provided
                    if self.expected_passfail_val or self.csv_name:
                        pass_fail_list = self.get_pass_fail_list(test_input_list, individual_avgupload_list, individual_avgdownload_list)
                    if self.group_name:
                        for key, val in self.group_device_map.items():
                            if self.expected_passfail_val or self.csv_name:
                                dataframe = self.generate_dataframe(
                                    val,
                                    self.real_client_list,
                                    self.mac_id_list,
                                    self.ssid_list,
                                    be_tos_list,
                                    upload_list,
                                    download_list,
                                    individual_avgupload_list,
                                    individual_avgdownload_list,
                                    test_input_list,
                                    individual_drop_b_list,
                                    individual_drop_a_list,
                                    pass_fail_list)
                            else:
                                dataframe = self.generate_dataframe(
                                    val,
                                    self.real_client_list,
                                    self.mac_id_list,
                                    self.ssid_list,
                                    be_tos_list,
                                    upload_list,
                                    download_list,
                                    individual_avgupload_list,
                                    individual_avgdownload_list,
                                    [],
                                    individual_drop_b_list,
                                    individual_drop_a_list,
                                    [])
                            if dataframe:
                                report.set_obj_html("", "Group: {}".format(key))
                                report.build_objective()
                                dataframe1 = pd.DataFrame(dataframe)
                                report.set_table_dataframe(dataframe1)
                                self.build_qos_table(report)
                    else:
                        be_dataframe = {
                            " Client Name ": self.real_client_list,
                            " MAC ": self.mac_id_list,
                            " SSID ": self.ssid_list,
                            " Type of traffic ": be_tos_list,
                            " Offered upload rate ": upload_list,
                            " Offered download rate ": download_list,
                            " Observed average upload rate ": individual_avgupload_list,
                            " Observed average download rate": individual_avgdownload_list,
                        }
                        be_dataframe[" Observed average upload drop (%)"] = individual_drop_b_list
                        be_dataframe[" Observed average download drop (%)"] = individual_drop_a_list
                        if real:  # tdr table style (short client names, only the tested direction's columns)
                            be_dataframe = self.build_direction_dataframe(
                                self.real_client_list, self.mac_id_list, self.ssid_list, be_tos_list, upload_list, download_list,
                                individual_avgupload_list, individual_avgdownload_list, individual_drop_b_list, individual_drop_a_list)
                        if self.expected_passfail_val or self.csv_name:
                            be_dataframe[" Expected " + self.direction + " rate(Mbps)"] = test_input_list
                            be_dataframe[" Status "] = pass_fail_list
                        dataframe2 = pd.DataFrame(be_dataframe)
                        report.set_table_dataframe(dataframe2)
                        self.build_qos_table(report)
                logger.info("Graph and table for BE tos are built")
                if "VI" in self.tos:
                    marks['VI'] = len(report.html)
                    if self.direction == "Bi-direction":
                        individual_set = list1[0]
                        individual_download_list = avg_res['Download']['VI']
                        individual_upload_list = avg_res['Upload']['VI']
                        individual_drop_a_list = drop_res['drop_a']['VI']
                        individual_drop_b_list = drop_res['drop_b']['VI']
                        colors = ['steelblue', 'lightskyblue']
                        labels = ['Download', 'Upload']
                    else:
                        individual_set = [data_set[load]['VI']]
                        colors = ['steelblue']
                        labels = ['VI']
                        if self.direction == "Upload":
                            individual_upload_list = avg_res['Upload']['VI']
                            individual_drop_b_list = drop_res['drop_b']['VI']
                        elif self.direction == "Download":
                            individual_download_list = avg_res['Download']['VI']
                            individual_drop_a_list = drop_res['drop_a']['VI']
                    report.set_obj_html(
                        _obj_title=f"Individual observed average {self.direction.lower()} throughput with intended load {load}/station for traffic VI.",
                        _obj=f"The below graph represents individual observed average throughput (averaged over the test duration) for {len(self.input_devices_list)} clients running VI "
                        f"traffic. X-axis shows “Throughput in Mbps” and Y-axis shows "
                        f"“Client names”.")
                    if real:  # tdr look of this traffic class
                        title, text, colors, labels = self.real_tos_look('VI', labels)
                        report.set_obj_html(_obj_title=title, _obj=text)
                    report.build_objective()
                    graph = lf_bar_graph_horizontal(_data_set=individual_set, _yaxis_name="Client names",
                                                    _xaxis_name="Throughput in Mbps",
                                                    _yaxis_categories=client_display_names,
                                                    _yaxis_label=client_display_names,
                                                    _label=labels,
                                                    _yaxis_step=1,
                                                    _yticks_font=8,
                                                    _yticks_rotation=None,
                                                    _graph_title=f"Individual observed average {self.direction.lower()} throughput for VI traffic",
                                                    _title_size=16,
                                                    _figsize=(x_fig_size, y_fig_size),
                                                    _legend_loc="best",
                                                    _legend_box=(1.0, 1.0),
                                                    _show_bar_value=True,
                                                    _color_name=colors,
                                                    _enable_csv=True,
                                                    _graph_image_name="video_{}{}".format(self.direction, graph_no),
                                                    _color_edge=['black'],
                                                    _color=colors)
                    if real:  # tdr axis names / chart title
                        graph.xaxis_name, graph.yaxis_name, graph.title = "Average Throughput Attained", "Wireless Clients", title
                    graph_png = graph.build_bar_graph_horizontal()
                    print("graph name {}".format(graph.graph_image_name))
                    report.set_graph_image(graph_png)
                    # need to move the graph image to the results
                    report.move_graph_image()
                    report.set_csv_filename(graph.graph_image_name + ".csv")
                    report.move_csv_file()
                    report.build_graph()
                    if (self.dowebgui and self.get_live_view) or multicast_exists:
                        if not self.robot_test:
                            for image_path in tos_images['VI']:
                                self.add_live_view_image_to_report(report, image_path, "VI heatmap")
                    individual_avgupload_list = []
                    individual_avgdownload_list = []
                    for i in range(len(individual_upload_list)):
                        individual_avgupload_list.append(str(str(individual_upload_list[i]) + ' ' + 'Mbps'))
                    for j in range(len(individual_download_list)):
                        individual_avgdownload_list.append(str(str(individual_download_list[j]) + ' ' + 'Mbps'))
                    if self.expected_passfail_val:
                        test_input_list = [self.expected_passfail_val for val in range(len(self.real_client_list))]
                    # Calculating the pass/fail criteria when either expected_passfail_val or csv_name is provided
                    if self.expected_passfail_val or self.csv_name:
                        pass_fail_list = self.get_pass_fail_list(test_input_list, individual_avgupload_list, individual_avgdownload_list)
                    if self.group_name:
                        for key, val in self.group_device_map.items():
                            if self.expected_passfail_val or self.csv_name:
                                dataframe = self.generate_dataframe(
                                    val,
                                    self.real_client_list,
                                    self.mac_id_list,
                                    self.ssid_list,
                                    vi_tos_list,
                                    upload_list,
                                    download_list,
                                    individual_avgupload_list,
                                    individual_avgdownload_list,
                                    test_input_list,
                                    individual_drop_b_list,
                                    individual_drop_a_list,
                                    pass_fail_list)
                            else:
                                dataframe = self.generate_dataframe(
                                    val,
                                    self.real_client_list,
                                    self.mac_id_list,
                                    self.ssid_list,
                                    vi_tos_list,
                                    upload_list,
                                    download_list,
                                    individual_avgupload_list,
                                    individual_avgdownload_list,
                                    [],
                                    individual_drop_b_list,
                                    individual_drop_a_list,
                                    [])
                            if dataframe:
                                report.set_obj_html("", "Group: {}".format(key))
                                report.build_objective()
                                dataframe1 = pd.DataFrame(dataframe)
                                report.set_table_dataframe(dataframe1)
                                self.build_qos_table(report)
                    else:
                        vi_dataframe = {
                            " Client Name ": self.real_client_list,
                            " MAC ": self.mac_id_list,
                            " SSID ": self.ssid_list,
                            " Type of traffic ": vi_tos_list,
                            " Offered upload rate ": upload_list,
                            " Offered download rate ": download_list,
                            " Observed average upload rate ": individual_avgupload_list,
                            " Observed average download rate": individual_avgdownload_list,
                        }
                        vi_dataframe[" Observed average upload drop (%)"] = individual_drop_b_list
                        vi_dataframe[" Observed average download drop (%)"] = individual_drop_a_list
                        if real:  # tdr table style (short client names, only the tested direction's columns)
                            vi_dataframe = self.build_direction_dataframe(
                                self.real_client_list, self.mac_id_list, self.ssid_list, vi_tos_list, upload_list, download_list,
                                individual_avgupload_list, individual_avgdownload_list, individual_drop_b_list, individual_drop_a_list)
                        if self.expected_passfail_val or self.csv_name:
                            vi_dataframe[" Expected " + self.direction + " rate(Mbps)"] = test_input_list
                            vi_dataframe[" Status "] = pass_fail_list
                        dataframe3 = pd.DataFrame(vi_dataframe)
                        report.set_table_dataframe(dataframe3)
                        self.build_qos_table(report)
                logger.info("Graph and table for VI tos are built")
                if "VO" in self.tos:
                    marks['VO'] = len(report.html)
                    if self.direction == "Bi-direction":
                        individual_set = list1[1]
                        individual_download_list = avg_res['Download']['VO']
                        individual_upload_list = avg_res['Upload']['VO']
                        individual_drop_a_list = drop_res['drop_a']['VO']
                        individual_drop_b_list = drop_res['drop_b']['VO']
                        colors = ['grey', 'lightgrey']
                        labels = ['Download', 'Upload']
                    else:
                        individual_set = [data_set[load]['VO']]
                        colors = ['grey']
                        labels = ['VO']
                        if self.direction == "Upload":
                            individual_upload_list = avg_res['Upload']['VO']
                            individual_drop_b_list = drop_res['drop_b']['VO']
                        elif self.direction == "Download":
                            individual_download_list = avg_res['Download']['VO']
                            individual_drop_a_list = drop_res['drop_a']['VO']
                    report.set_obj_html(
                        _obj_title=f"Individual observed average {self.direction.lower()} throughput with intended load {load}/station for traffic VO.",
                        _obj=f"The below graph represents individual observed average throughput (averaged over the test duration) for {len(self.input_devices_list)} clients running VO "
                        f"traffic. X-axis shows “Throughput in Mbps” and Y-axis shows "
                        f"“Client names”.")
                    if real:  # tdr look of this traffic class
                        title, text, colors, labels = self.real_tos_look('VO', labels)
                        report.set_obj_html(_obj_title=title, _obj=text)
                    report.build_objective()
                    graph = lf_bar_graph_horizontal(_data_set=individual_set, _yaxis_name="Client names",
                                                    _xaxis_name="Throughput in Mbps",
                                                    _yaxis_categories=client_display_names,
                                                    _yaxis_label=client_display_names,
                                                    _label=labels,
                                                    _yaxis_step=1,
                                                    _yticks_font=8,
                                                    _graph_title=f"Individual observed average {self.direction.lower()} throughput for VO traffic",
                                                    _title_size=16,
                                                    _figsize=(x_fig_size, y_fig_size),
                                                    _yticks_rotation=None,
                                                    _legend_loc="best",
                                                    _legend_box=(1.0, 1.0),
                                                    _show_bar_value=True,
                                                    _color_name=colors,
                                                    _enable_csv=True,
                                                    _graph_image_name="voice_{}{}".format(self.direction, graph_no),
                                                    _color_edge=['black'],
                                                    _color=colors)
                    if real:  # tdr axis names / chart title
                        graph.xaxis_name, graph.yaxis_name, graph.title = "Average Throughput Attained", "Wireless Clients", title
                    graph_png = graph.build_bar_graph_horizontal()
                    print("graph name {}".format(graph.graph_image_name))
                    report.set_graph_image(graph_png)
                    # need to move the graph image to the results
                    report.move_graph_image()
                    report.set_csv_filename(graph.graph_image_name + ".csv")
                    report.move_csv_file()
                    report.build_graph()
                    if (self.dowebgui and self.get_live_view) or multicast_exists:
                        if not self.robot_test:
                            for image_path in tos_images['VO']:
                                self.add_live_view_image_to_report(report, image_path, "VO heatmap")
                    individual_avgupload_list = []
                    individual_avgdownload_list = []
                    for i in range(len(individual_upload_list)):
                        individual_avgupload_list.append(str(str(individual_upload_list[i]) + ' ' + 'Mbps'))
                    for j in range(len(individual_download_list)):
                        individual_avgdownload_list.append(str(str(individual_download_list[j]) + ' ' + 'Mbps'))
                    if self.expected_passfail_val:
                        pass_fail_list = []
                        test_input_list = [self.expected_passfail_val for val in range(len(self.real_client_list))]
                    # Calculating the pass/fail criteria when either expected_passfail_val or csv_name is provided
                    if self.expected_passfail_val or self.csv_name:
                        pass_fail_list = self.get_pass_fail_list(test_input_list, individual_avgupload_list, individual_avgdownload_list)
                    if self.group_name:
                        for key, val in self.group_device_map.items():
                            if self.expected_passfail_val or self.csv_name:
                                dataframe = self.generate_dataframe(
                                    val,
                                    self.real_client_list,
                                    self.mac_id_list,
                                    self.ssid_list,
                                    vo_tos_list,
                                    upload_list,
                                    download_list,
                                    individual_avgupload_list,
                                    individual_avgdownload_list,
                                    test_input_list,
                                    individual_drop_b_list,
                                    individual_drop_a_list,
                                    pass_fail_list)
                            else:
                                dataframe = self.generate_dataframe(
                                    val,
                                    self.real_client_list,
                                    self.mac_id_list,
                                    self.ssid_list,
                                    vo_tos_list,
                                    upload_list,
                                    download_list,
                                    individual_avgupload_list,
                                    individual_avgdownload_list,
                                    [],
                                    individual_drop_b_list,
                                    individual_drop_a_list,
                                    [])
                            if dataframe:
                                report.set_obj_html("", "Group: {}".format(key))
                                report.build_objective()
                                dataframe1 = pd.DataFrame(dataframe)
                                report.set_table_dataframe(dataframe1)
                                self.build_qos_table(report)
                    else:
                        vo_dataframe = {
                            " Client Name ": self.real_client_list,
                            " MAC ": self.mac_id_list,
                            " SSID ": self.ssid_list,
                            " Type of traffic ": vo_tos_list,
                            " Offered upload rate ": upload_list,
                            " Offered download rate ": download_list,
                            " Observed average upload rate ": individual_avgupload_list,
                            " Observed average download rate": individual_avgdownload_list
                        }
                        vo_dataframe[" Observed average upload drop (%)"] = individual_drop_b_list
                        vo_dataframe[" Observed average download drop (%)"] = individual_drop_a_list
                        if real:  # tdr table style (short client names, only the tested direction's columns)
                            vo_dataframe = self.build_direction_dataframe(
                                self.real_client_list, self.mac_id_list, self.ssid_list, vo_tos_list, upload_list, download_list,
                                individual_avgupload_list, individual_avgdownload_list, individual_drop_b_list, individual_drop_a_list)
                        if self.expected_passfail_val or self.csv_name:
                            vo_dataframe[" Expected " + self.direction + " rate(Mbps)"] = test_input_list
                            vo_dataframe[" Status "] = pass_fail_list
                        dataframe4 = pd.DataFrame(vo_dataframe)
                        report.set_table_dataframe(dataframe4)
                        self.build_qos_table(report)
                logger.info("Graph and table for VO tos are built")
            if real and marks:  # re-order the class blocks that were just built, nothing else in the report moves
                built = [tos for tos in ('BK', 'BE', 'VI', 'VO') if tos in marks]
                starts = [marks[tos] for tos in built] + [len(report.html)]
                parts = {tos: report.html[starts[i]:starts[i + 1]] for i, tos in enumerate(built)}
                report.html = report.html[:starts[0]] + ''.join(parts[tos] for tos in ('VO', 'VI', 'BE', 'BK') if tos in parts) + report.html[starts[-1]:]
            if self.dowebgui and self.get_live_view and not multicast_exists:
                if not self.robot_test:
                    for _floor, rssi_image_path in rssi_images.items():
                        if os.path.exists(rssi_image_path):
                            self.add_live_view_image_to_report(report, rssi_image_path, "RSSI heatmap")
        else:
            print("No individual graph to generate.")
        # storing overall throughput CSV in the report directory
        logger.info('Storing real time values in a CSV')
        df1 = pd.DataFrame(self.overall)
        df1.to_csv('{}/overall_throughput{}.csv'.format(report.path_date_time, graph_no))
        # storing real time data for CXs in seperate CSVs
        for cx in self.real_time_data:
            for tos in self.real_time_data[cx]:
                if tos in self.tos and len(self.real_time_data[cx][tos]['time']) != 0:
                    try:
                        cx_df = pd.DataFrame(self.real_time_data[cx][tos])
                        cx_df.to_csv('{}/{}_{}_realtime_data{}.csv'.format(report.path_date_time, cx, tos, graph_no), index=False)
                    except Exception as e:
                        column_lengths = {key: len(val) for key, val in self.real_time_data[cx][tos].items()}
                        logger.warning(f'Failed to write real-time CSV for cx {cx} tos {tos}: {e} (column lengths: {column_lengths})')

    def get_pass_fail_list(self, test_input_list, individual_avgupload_list, individual_avgdownload_list):
        pass_fail_list = []
        for i in range(len(test_input_list)):
            if self.csv_direction.split('_')[2] == 'BiDi':
                if float(test_input_list[i]) <= float(individual_avgupload_list[i].split(' ')[0]) + float(individual_avgdownload_list[i].split(' ')[0]):
                    pass_fail_list.append('PASS')
                else:
                    pass_fail_list.append('FAIL')
            elif self.csv_direction.split('_')[2] == 'UL':
                if float(test_input_list[i]) <= float(individual_avgupload_list[i].split(' ')[0]):
                    pass_fail_list.append('PASS')
                else:
                    pass_fail_list.append('FAIL')
            else:
                if float(test_input_list[i]) <= float(individual_avgdownload_list[i].split(' ')[0]):
                    pass_fail_list.append('PASS')
                else:
                    pass_fail_list.append('FAIL')
        return pass_fail_list

    def get_csv_expected_val(self):
        res_list = []
        test_input_list = []
        interop_tab_data = self.json_get('/adb/')["devices"]
        for client in self.real_client_list:
            if client.split(' ')[1] != 'android':
                res_list.append(client.split(' ')[2])
            else:
                for dev in interop_tab_data:
                    for item in dev.values():
                        if item['user-name'] == client.split(' ')[2]:
                            res_list.append(item['name'].split('.')[2])

        with open(self.csv_name, mode='r') as file:
            reader = csv.DictReader(file)
            rows = list(reader)
        for device in res_list:
            found = False
            for row in rows:
                if row['DeviceList'] == device and row[self.csv_direction + ' Mbps'].strip() != '':
                    test_input_list.append(row[self.csv_direction + ' Mbps'])
                    found = True
                    break
            if not found:
                logging.error(f"{self.csv_direction} value for Device {device} not found in CSV. Using default value 0.3")
                test_input_list.append(0.3)
        return test_input_list

    def copy_reports_to_home_dir(self):
        curr_path = self.result_dir
        home_dir = os.path.expanduser("~")
        out_folder_name = "WebGui_Reports"
        new_path = os.path.join(home_dir, out_folder_name)
        # webgui directory creation
        if not os.path.exists(new_path):
            os.makedirs(new_path)
        test_name = self.test_name
        test_name_dir = os.path.join(new_path, test_name)
        # in webgui-reports DIR creating a directory with test name
        if not os.path.exists(test_name_dir):
            os.makedirs(test_name_dir)
        shutil.copytree(curr_path, test_name_dir, dirs_exist_ok=True)

    def generate_individual_coordinate(self, report, data, connections_download_avg, connections_upload_avg, avg_drop_a, avg_drop_b, coordinate, angle):
        """
        Processes QoS data and generates a report (table and bar graph) for a
        specific robot coordinate and rotation angle.
        """
        lf_bar_graph = graph_classes(report)[0]  # interactive chart for a report_v2 report, PNG chart for the legacy report lf_multi_traffic passes in
        res = self.set_report_data(data)
        data_set, load, res = self.generate_graph_data_set(data)
        report.set_table_title(
            f"Overall observed average {self.direction.lower()} throughput for all TOS i.e BK | BE | Video (VI) | Voice (VO)")
        report.build_table_title()
        df_throughput = pd.DataFrame(res["throughput_table_df"])
        report.set_table_dataframe(df_throughput)
        report.build_table()
        for _key in res["graph_df"]:
            report.set_obj_html(
                _obj_title=f"Overall observed average {self.direction.lower()} throughput for {len(self.input_devices_list)} clients with different TOS.",
                _obj=f"The below graph represents overall observed average {self.direction.lower()} throughput (averaged over the test duration) for all "
                "connected stations running BK, BE, VO, VI traffic with different "
                f"intended loads{load} per tos")
        report.build_objective()
        if self.rotation_enabled:
            graph_image_name = f"tos_{_key}_coord{self.coordinate_list[coordinate]}_angle{self.rotation_list[angle]}Hz"
            graph_title = (f"Overall observed average {self.direction.lower()} throughput – BK,BE,VO,VI traffic streams at "
                           f"Coordinate: {self.coordinate_list[coordinate]} | Rotation Angle: {self.rotation_list[angle]}°")
            graph_no = "_{}_{}".format(self.coordinate_list[coordinate], self.rotation_list[angle])
        else:
            graph_image_name = f"tos_{_key}_coord{self.coordinate_list[coordinate]}Hz"
            graph_title = f"Overall observed average {self.direction.lower()} throughput – BK,BE,VO,VI traffic streams at Coordinate: {self.coordinate_list[coordinate]}"
            graph_no = "_{}".format(self.coordinate_list[coordinate])
        graph = lf_bar_graph(_data_set=data_set,
                             _xaxis_name="Load per Type of Service",
                             _yaxis_name="Throughput (Mbps)",
                             _xaxis_categories=["BK,BE,VI,VO"],
                             _xaxis_label=['1 Mbps', '2 Mbps', '3 Mbps', '4 Mbps', '5 Mbps'],
                             _graph_image_name=graph_image_name,
                             _label=["BK", "BE", "VI", "VO"],
                             _xaxis_step=1,
                             _graph_title=graph_title,
                             _title_size=16,
                             _color=['orange', 'lightcoral', 'steelblue', 'lightgrey'],
                             _color_edge='black',
                             _bar_width=0.15,
                             _figsize=(18, 6),
                             _legend_loc="best",
                             _legend_box=(1.0, 1.0),
                             _dpi=96,
                             _show_bar_value=True,
                             _enable_csv=True,
                             _color_name=['orange', 'lightcoral', 'steelblue', 'lightgrey'])
        graph_png = graph.build_bar_graph()
        print("graph name {}".format(graph.graph_image_name))
        report.set_graph_image(graph_png)
        # need to move the graph image to the results directory
        report.move_graph_image()
        report.set_csv_filename(graph.graph_image_name + ".csv")
        report.move_csv_file()
        report.build_graph()
        self.generate_individual_graph(res, report, connections_download_avg, connections_upload_avg, avg_drop_a, avg_drop_b, graph_no=graph_no)

    def add_live_view_image_to_report(self, report, image_path, title):
        """Adds one live view (heatmap) image to the report on a new page.

        The image is embedded in the HTML as a base64 data URI, so the report is a single self-contained file.
        A "file://" link only resolves for the PDF (rendered from the local file); the HTML report is served
        over http by the WebGUI, where the browser blocks "file://" and the path would be the viewer's disk.
        If the image is missing, a short note takes its place and the rest of the report is still built.

        Args:
            report (lf_report): report to add the image to.
            image_path (str): path of the PNG, or None when no image was collected.
            title (str): what the image shows, used in the "not available" note, e.g. "VO heatmap (Floor 1)".

        Example:
            self.add_live_view_image_to_report(report, "live_view_images/test_rssi_1.png", "RSSI heatmap (Floor 1)")
        """
        try:
            with open(image_path, "rb") as image_file:
                image_base64 = base64.b64encode(image_file.read()).decode("ascii")
        except (OSError, TypeError):
            logger.warning("Live view image not found for %s: %s", title, image_path)
            report.set_custom_html("<p><i>{} is not available - the capture may have failed or the browser was "
                                   "closed before it was uploaded.</i></p>".format(title))
            report.build_custom()
            return
        # max-width keeps a wide image inside the page
        report.set_custom_html("<div class='chart-card' style='page-break-before: always;'>"
                               "<img src='data:image/png;base64,{}' alt='{}' style='max-width: 100%;' /></div>".format(image_base64, title))
        report.build_custom()

    def generate_report_for_robo(self, coordinate_list=None, angle_list=None, passed_coordinates=None):
        """
        Creates the final PDF and HTML report. It combines the results from every robot
        coordinate into one document.
        """
        self.ssid_list = self.get_ssid_list(self.input_devices_list)
        load = ''
        rate_down = str(str(int(self.cx_profile.side_b_min_bps) / 1000000) + ' ' + 'Mbps')
        rate_up = str(str(int(self.cx_profile.side_a_min_bps) / 1000000) + ' ' + 'Mbps')
        if self.direction == 'Upload':
            load = rate_up
        else:
            if self.direction == "Download":
                load = rate_down
        # res = self.set_report_data(data)
        if self.direction == "Bi-direction":
            load = 'Upload' + ':' + rate_up + ',' + 'Download' + ':' + rate_down
        # if selected_real_clients_names is not None:
        #     self.num_stations = selected_real_clients_names
        # data_set, load, res = self.generate_graph_data_set(data)
        report = lf_report_modern(_output_pdf="interop_qos.pdf", _output_html="interop_qos.html", _path=self.result_dir,
                                  _results_dir_name="Qos_Test_report")
        report_path = report.path
        report_path_date_time = report.path_date_time
        print("path: {}".format(report_path))
        print("path_date_time: {}".format(report_path_date_time))
        report.set_title("Interop QOS")
        report.build_banner()
        # objective title and description
        report.set_obj_html(_obj_title="Objective",
                            _obj="The objective of the QoS (Quality of Service) traffic throughput test is to measure the maximum"
                            " achievable throughput of a network under specific QoS settings and conditions.By conducting"
                            " this test, we aim to assess the capacity of network to handle high volumes of traffic while"
                            " maintaining acceptable performance levels,ensuring that the network meets the required QoS"
                            " standards and can adequately support the expected user demands.")
        report.build_objective()
        # Initialize counts and lists for device types
        android_devices, windows_devices, linux_devices, ios_devices, ios_mob_devices = 0, 0, 0, 0, 0
        all_devices_names = []
        device_type = []
        total_devices = ""
        for i in self.real_client_list:
            split_device_name = i.split(" ")
            if 'android' in split_device_name:
                all_devices_names.append(split_device_name[2] + ("(Android)"))
                device_type.append("Android")
                android_devices += 1
            elif 'Win' in split_device_name:
                all_devices_names.append(split_device_name[2] + ("(Windows)"))
                device_type.append("Windows")
                windows_devices += 1
            elif 'Lin' in split_device_name:
                all_devices_names.append(split_device_name[2] + ("(Linux)"))
                device_type.append("Linux")
                linux_devices += 1
            elif 'Mac' in split_device_name:
                all_devices_names.append(split_device_name[2] + ("(Mac)"))
                device_type.append("Mac")
                ios_devices += 1
            elif 'iOS' in split_device_name:
                all_devices_names.append(split_device_name[2] + ("(iOS)"))
                device_type.append("iOS")
                ios_mob_devices += 1

        # Build total_devices string based on counts
        if android_devices > 0:
            total_devices += f" Android({android_devices})"
        if windows_devices > 0:
            total_devices += f" Windows({windows_devices})"
        if linux_devices > 0:
            total_devices += f" Linux({linux_devices})"
        if ios_devices > 0:
            total_devices += f" Mac({ios_devices})"
        if ios_mob_devices > 0:
            total_devices += f" iOS({ios_mob_devices})"

        # Test setup information table for devices in device list
        if self.qos_data["configuration"] == "" or self.qos_data["configuration"] == {}:
            test_setup_info = {
                "Device List": ", ".join(all_devices_names),
                "Number of Stations": "Total" + f"({self.num_stations})" + total_devices,
                "Traffic Duration in minutes": round(int(self.test_duration) / 60, 2),
                "Protocol": (self.traffic_type.strip("lf_")).upper(),
                "Traffic Direction": self.direction,
                "TOS": self.tos,
                "Per TOS Load in Mbps": load,
                "Coordinates": self.coordinate_list
            }
            if self.rotation_enabled:
                test_setup_info["Rotations"] = self.rotation_list
        # Test setup information table for devices in groups
        else:
            group_names = ', '.join(self.qos_data["configuration"].keys())
            profile_names = ', '.join(self.qos_data["configuration"].values())
            configmap = "Groups:" + group_names + " -> Profiles:" + profile_names
            test_setup_info = {
                'Configuration': configmap,
                "Traffic Duration in minutes": round(int(self.test_duration) / 60, 2),
                "Protocol": (self.traffic_type.strip("lf_")).upper(),
                "Traffic Direction": self.direction,
                "TOS": self.tos,
                "Per TOS Load in Mbps": load
            }
        ap_mentioned = any(arg.startswith("--ap_name") or arg.startswith("-ap_name") for arg in sys.argv) or (
            self.ap_name and self.ap_name not in ("Test-AP", "None", "none", ""))
        security_mentioned = any(arg.startswith("--security") for arg in sys.argv) or (
            self.security and self.security not in ("open", "None", "none", ""))
        ssid_mentioned = any(arg.startswith("--ssid") for arg in sys.argv) or bool(
            self.ssid and self.ssid not in ("None", "none", ""))

        if ap_mentioned and self.ap_name and self.ap_name not in ("None", "none", ""):
            test_setup_info["AP Model"] = self.ap_name
        if ssid_mentioned and self.ssid and self.ssid not in ("None", "none", ""):
            test_setup_info["SSID"] = self.ssid
        if security_mentioned and self.security and self.security not in ("None", "none", ""):
            test_setup_info["Security"] = self.security
        # The Test Configuration card is added at the end of the report (after the coordinate results)
        if self.dowebgui:
            tos_images, rssi_images = self.get_live_view_images()
            for tos_val in self.tos:
                # A missing image is expected after the collection timeout. Do not prevent the
                # remainder of the report from being created, a note is shown in its place.
                image_paths = tos_images.get(tos_val, [])
                if not image_paths:
                    self.add_live_view_image_to_report(report, None, "{} heatmap".format(tos_val))
                    continue
                for floor, image_path in enumerate(image_paths, start=1):
                    self.add_live_view_image_to_report(report, image_path, "{} heatmap (Floor {})".format(tos_val, floor))
            for floor, rssi_image_path in rssi_images.items():
                self.add_live_view_image_to_report(report, rssi_image_path, "RSSI heatmap (Floor {})".format(floor))

        for coordinate in range(len(passed_coordinates)):
            if self.rotation_enabled:
                for angle in range(len(self.rotation_list)):
                    # Test may have stopped before ever reaching/monitoring this
                    # coordinate/angle combination - skip it instead of crashing.
                    if (self.coordinate_list[coordinate] not in self.qos_data
                            or self.rotation_list[angle] not in self.qos_data[self.coordinate_list[coordinate]]):
                        continue
                    report.set_obj_html(_obj_title=f"Coordinate: {self.coordinate_list[coordinate]} | Rotation Angle: {self.rotation_list[angle]}°",
                                        _obj="")
                    report.build_objective()
                    data = self.qos_data[self.coordinate_list[coordinate]][self.rotation_list[angle]]["data"]
                    connections_download_avg = self.qos_data[self.coordinate_list[coordinate]][self.rotation_list[angle]]["connections_download_avg"]
                    connections_upload_avg = self.qos_data[self.coordinate_list[coordinate]][self.rotation_list[angle]]["connections_upload_avg"]
                    avg_drop_a = self.qos_data[self.coordinate_list[coordinate]][self.rotation_list[angle]]["avg_drop_a"]
                    avg_drop_b = self.qos_data[self.coordinate_list[coordinate]][self.rotation_list[angle]]["avg_drop_b"]
                    self.generate_individual_coordinate(report, data, connections_download_avg, connections_upload_avg, avg_drop_a, avg_drop_b, coordinate, angle)
            else:
                # Test may have stopped before ever reaching/monitoring this coordinate -
                # skip it instead of crashing.
                if self.coordinate_list[coordinate] not in self.qos_data:
                    continue
                report.set_obj_html(_obj_title=f"Coordinate: {self.coordinate_list[coordinate]}",
                                    _obj="")
                report.build_objective()
                data = self.qos_data[self.coordinate_list[coordinate]]["data"]
                connections_download_avg = self.qos_data[self.coordinate_list[coordinate]]["connections_download_avg"]
                connections_upload_avg = self.qos_data[self.coordinate_list[coordinate]]["connections_upload_avg"]
                avg_drop_a = self.qos_data[self.coordinate_list[coordinate]]["avg_drop_a"]
                avg_drop_b = self.qos_data[self.coordinate_list[coordinate]]["avg_drop_b"]
                self.generate_individual_coordinate(report, data, connections_download_avg, connections_upload_avg, avg_drop_a, avg_drop_b, coordinate, None)
        self.add_wifi_analysis_to_report(report)
        if self.background_ping:
            self.background_ping.add_background_ping_to_report(
                report, csv_file=os.path.join(report.path_date_time, "client_connectivity_ping_statistics.csv"), date_axis=True)
        input_setup_info = {
            "contact": "support@candelatech.com"
        }
        add_setup_table(report, test_setup_info, "Test Configuration")
        add_setup_table(report, input_setup_info, "Information")
        # any recorded device issues in the report folder
        if self.device_issue_log:
            issues_df = pd.DataFrame(self.device_issue_log)
            issues_df.to_csv(os.path.join(report_path_date_time, "clients_issue.csv"), index=False)
        report.build_footer()
        report.write_html()
        report.write_pdf()
        logger.info("Monitoring Duration: {}".format(self.format_monitoring_duration()))

    def add_bandsteering_summary_to_report(self, report, data):
        """Adds the "Overall Band Steer Events Occurred Per Client" pie chart to the report,
        showing how many band-steer events each client had during the test.

        Args:
            report (lf_report): report to add the chart to.
            data (list): self.band_steering_df - a list of per-tick row dicts with
                per-device "<device> BSSID" columns.

        Example:
            self.add_bandsteering_summary_to_report(report, self.band_steering_df)
        """
        df = pd.DataFrame(data)
        bssid_cols = [c for c in df.columns if "BSSID" in c]

        event_counts = {}
        for col in bssid_cols:
            device_name = col.replace("BSSID", "").strip()
            bssid_series = df[col].astype(object)
            previous_bssid = bssid_series.shift()
            steered = bssid_series != previous_bssid
            if self.bssids:
                wanted = {bssid.strip().lower() for bssid in self.bssids}
                normalised = bssid_series.map(lambda bssid: str(bssid).strip().lower())
                steered &= normalised.shift().isin(wanted) & normalised.isin(wanted)
            else:
                steered &= previous_bssid.notna() & (previous_bssid != '-') & (bssid_series != '-')
            event_counts[device_name] = int(steered.sum())

        report.set_obj_html(
            _obj_title="Overall Band Steer Events Occurred Per Client",
            _obj="The chart below shows how many times each client was steered between the tracked "
                 "BSSIDs during the test.")
        report.build_objective()
        # robot_test/do_bandsteering never runs through the legacy lf_mixed_traffic/lf_multi_traffic
        # report path, so this can use the report_v2 pie chart directly rather than graph_classes().
        pie = lf_graph_v2.lf_pie_graph(
            _data_set=list(event_counts.values()),
            _label=[next((entry.split(" ")[-1] for entry in self.real_client_list if entry.split(" ")[0] == device_id), device_id)
                    for device_id in event_counts],
            _graph_title="Overall Band Steer Events Occurred Per Client",
            _graph_image_name="bandsteer_events_summary",
            _label_formatter="{c}",
        )
        report.set_graph_image(pie.build_pie_graph())
        report.build_graph()

    def get_bandsteering_stats(self, report=None, data=None):
        """
        Generate Band Steering statistics and reports for each device.

        This function processes per-device connection data to:
        - Detect BSSID transitions (band steering events) between two tracked BSSIDs
        - Count occurrences of each configured BSSID
        - Generate a bar graph showing BSSID change counts
        - Create a detailed table of band steering events (if any)

        Args:
            data (dict): {
                dev_name: pandas.DataFrame,
                ...
            }

            report (lf_report object)

        Expected DataFrame Columns:
            - timestamp
            - BSSID
            - Channel
            - from_coordinate
            - to_coordinate

        Behavior:
            - A steer moves between two tracked BSSIDs, so both the previous and current row
              must be one of the configured BSSIDs (self.bssids), compared case-insensitively
            - Ignores consecutive duplicate BSSID entries
            - Skips table generation if no valid band steering events are found
            - Always generates a graph (even if counts are zero)

        Output:
            Adds band steering statistics to the report for each device, including:
            - Bar graph of BSSID change counts per device
            - Table of band steering transitions)
        """
        lf_bar_graph = graph_classes(report)[0]  # interactive chart for a report_v2 report, PNG chart for the legacy report lf_multi_traffic passes in

        df = pd.DataFrame(data)

        rename_map = {
            "timestamp": "TIMESTAMP",
            "from_coordinate": "From Coordinate",
            "to_coordinate": "To Coordinate",
        }
        df.rename(columns=rename_map, inplace=True)

        bssid_cols = [c for c in df.columns if "BSSID" in c]
        channel_cols = [c for c in df.columns if "Channel" in c]

        for col in bssid_cols:
            device_name = col.replace("BSSID", "").strip()
            channel_col = next(
                (c for c in channel_cols if device_name in c), None
            )
            client_name = next((entry.split(" ")[-1] for entry in self.real_client_list
                                if entry.split(" ")[0] == device_name), device_name)

            # A steer moves between two tracked BSSIDs, so both the previous and current row must be one of them.
            bssid_series = df[col].astype(object)
            previous_bssid = bssid_series.shift()
            previous_channel = df[channel_col].astype(object).shift() if channel_col else None
            steered = bssid_series != previous_bssid
            if self.bssids:
                # LANforge reports the AP in whatever case the driver gives it, so compare normalised.
                wanted = {bssid.strip().lower() for bssid in self.bssids}
                normalised = bssid_series.map(lambda bssid: str(bssid).strip().lower())
                steered &= normalised.shift().isin(wanted) & normalised.isin(wanted)
            else:
                steered &= previous_bssid.notna() & (previous_bssid != '-') & (bssid_series != '-')

            skip_table = not steered.any()

            if skip_table:
                # Initialize all BSSID counts to zero if no events found
                final_bssid_counts = {bssid: 0 for bssid in self.bssids}
            else:
                filtered_df = df.loc[steered]
                from_bssid_list = previous_bssid[steered].tolist()
                bssid_list = filtered_df[col].tolist()
                from_channel_list = previous_channel[steered].tolist() if channel_col else []
                channel_list = filtered_df[channel_col].tolist() if channel_col else []
                timestamp_list = filtered_df["TIMESTAMP"].tolist()
                from_coordinate_list = filtered_df["From Coordinate"].tolist()
                to_coordinate_list = filtered_df["To Coordinate"].tolist()

                steered_counts = Counter(str(bssid).strip().lower() for bssid in bssid_list)
                # Ensure all configured BSSIDs are present in final count (default = 0)
                final_bssid_counts = {
                    bssid: steered_counts.get(bssid.strip().lower(), 0)
                    for bssid in self.bssids
                }

            x_axis = list(final_bssid_counts.keys())
            y_axis = [[float(v)] for v in final_bssid_counts.values()]

            report.set_obj_html(
                _obj_title=f"BSSID Change Count Of The Client {client_name}",
                _obj=" "
            )
            report.build_objective()

            graph = lf_bar_graph(
                _data_set=y_axis,
                _xaxis_name="BSSID",
                _yaxis_name="Number of Changes",
                _xaxis_categories=[""],
                _xaxis_label=x_axis,
                _graph_image_name=f"bssid_change_count_{device_name}",
                _label=x_axis,
                _xaxis_step=1,
                _graph_title=f"BSSID change count for device :  {client_name}",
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
            report.set_csv_filename(graph.graph_image_name + ".csv")
            report.move_csv_file()
            report.build_graph()

            # If no band steering events, show informational message
            if skip_table:
                report.set_obj_html(
                    _obj_title=f"Band Steering Results for {client_name}",
                    _obj="No band steering events observed for the configured BSSID list."
                )
                report.build_objective()
                continue

            report.set_obj_html(
                _obj_title=f"Band Steering Results for {client_name}",
                _obj=" "
            )
            report.build_objective()

            table_df = pd.DataFrame({
                "Timestamp": timestamp_list,
                "From BSSID": from_bssid_list,
                "To BSSID": bssid_list,
                "From Channel": from_channel_list,
                "To Channel": channel_list,
                "From Coordinate": from_coordinate_list,
                "To Coordinate": to_coordinate_list
            })

            report.set_table_dataframe(table_df)
            report.build_table()

    def get_roaming_stats(self, report=None, data=None):
        """
        Builds the roaming events table and the roam-count chart. A BSSID change to a
        different node (self.bssid_to_node) is a roam; a BSSID change within the same
        node (a band change) is a band steer. Both show up in the events table, tagged
        by an "Event Type" column; only roams count toward the roam-count chart.
        """
        lf_bar_graph = graph_classes(report)[0]  # see add_bandsteering_summary_to_report: robot_test never runs through the legacy report path

        df = pd.DataFrame(data)

        rename_map = {
            "timestamp": "TIMESTAMP",
            "from_coordinate": "From Coordinate",
            "to_coordinate": "To Coordinate",
        }
        df.rename(columns=rename_map, inplace=True)

        bssid_cols = [c for c in df.columns if "BSSID" in c]
        channel_cols = [c for c in df.columns if "Channel" in c]

        def to_node(bssid):
            return self.bssid_to_node.get(str(bssid).strip().lower())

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

        device_names = []
        combined_counts = []
        per_device_tables = []

        for col in bssid_cols:
            device_name = col.replace("BSSID", "").strip()
            channel_col = next((c for c in channel_cols if device_name in c), None)
            client_name = next((entry.split(" ")[-1] for entry in self.real_client_list
                                if entry.split(" ")[0] == device_name), device_name)

            bssid_series = df[col].astype(object)
            previous_bssid = bssid_series.shift()
            previous_channel = df[channel_col].astype(object).shift() if channel_col else None
            node_series = bssid_series.map(to_node)
            previous_node = node_series.shift()

            known = previous_node.notna() & node_series.notna()
            roamed = known & (previous_node != node_series)
            band_steered = known & (previous_node == node_series) & (previous_bssid != bssid_series)
            transitioned = roamed | band_steered
            filtered_df = df.loc[transitioned]

            from_bssid_list = previous_bssid[transitioned].tolist()
            bssid_list = filtered_df[col].tolist()
            from_node_list = previous_node[transitioned].tolist()
            node_list = node_series[transitioned].tolist()
            from_channel_list = previous_channel[transitioned].tolist() if channel_col else []
            channel_list = filtered_df[channel_col].tolist() if channel_col else []
            timestamp_list = filtered_df["TIMESTAMP"].tolist()
            from_coordinate_list = filtered_df["From Coordinate"].tolist()
            to_coordinate_list = filtered_df["To Coordinate"].tolist()
            event_type_list = ["Roaming" if is_roam else "Band Steering" for is_roam in roamed[transitioned].tolist()]

            node_counts = Counter(node_series[roamed].tolist())
            device_names.append(client_name)
            combined_counts.append([float(node_counts.get(node, 0)) for node in node_names])

            per_device_tables.append((client_name, {
                "Timestamp": timestamp_list,
                "Event Type": event_type_list,
                "From Node": from_node_list,
                "From BSSID": from_bssid_list,
                "To Node": node_list,
                "To BSSID": bssid_list,
                "From Channel": from_channel_list,
                "To Channel": channel_list,
                "From Coordinate": from_coordinate_list,
                "To Coordinate": to_coordinate_list
            }))

        if device_names:
            base_colors = ['steelblue', 'orange', 'seagreen', 'firebrick', 'purple',
                           'saddlebrown', 'orchid', 'gray', 'olive', 'teal']
            bar_colors = [base_colors[i % len(base_colors)] for i in range(len(device_names))]
            graph = lf_bar_graph(_data_set=combined_counts,
                                 _xaxis_name="Node",
                                 _yaxis_name="Number of Roams",
                                 _xaxis_categories=node_names,
                                 _graph_image_name="roam_count_combined",
                                 _label=device_names,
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
                                 _enable_csv=True,
                                 _color=bar_colors,
                                 _color_name=bar_colors,
                                 )

            graph_png = graph.build_bar_graph()
            report.set_graph_image(graph_png)
            report.move_graph_image()
            report.set_csv_filename(graph.graph_image_name)
            report.move_csv_file()
            report.build_graph()

        for device_name, table_df in per_device_tables:
            report.set_obj_html(
                _obj_title=f"Roaming Results for {device_name}",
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
        output_dir = os.path.abspath(report.path_date_time) if hasattr(report, 'path_date_time') else os.path.abspath(self.result_dir)
        rendered_images = self.robo_coordinates.render_floor_images(output_dir)

        for floor_id, image_path in rendered_images:
            with open(image_path, "rb") as image_file:
                image_base64 = base64.b64encode(image_file.read()).decode("ascii")
            report.set_custom_html(
                f"<h3>Floor Plan (Floor {floor_id})</h3>"
                f"<div class='chart-card'><img src='data:image/png;base64,{image_base64}' alt='' /></div>")
            report.build_custom()

    def perform_robo(self, args):
        """
        It handles moving the robot to each coordinate,
        checking battery levels, rotating at each spot, and collecting Wi-Fi
        performance data to build the final report.
        """
        if (self.rotation_list[0] != ""):
            self.rotation_enabled = True
        # coordinate list to track coordinates where the test needs to be triggered
        coord_list = []
        test_stopped_by_user = False
        if self.coordinate:
            coord_list = self.coordinate_list
            if self.dowebgui:
                base_dir = os.path.dirname(os.path.dirname(self.result_dir))
                nav_data = os.path.join(base_dir, 'nav_data.json')  # To generate nav_data.json in webgui folder
                with open(nav_data, "w") as file:
                    json.dump({}, file)
                self.robot.nav_data_path = nav_data
                self.robot.runtime_dir = self.result_dir
                self.robot.ip = self.host
                self.robot.testname = self.test_name
            passed_coord_list = []
            abort = False
        if self.is_continuous_run:
            self.overall = []
            self.df_for_webui = []
            cycle_coords = self.robot.get_coordinates_list()
            self.start(False, False)
            if (len(cycle_coords) == 0):
                logger.info("Test aborted")
                exit(0)
            self.robot.do_bandsteering = True
            if args.enable_bg_ping and self.background_ping is None:
                self.background_ping = lf_interop_ping.Ping(host=args.mgr, port=args.mgr_port, target=args.bg_ping_target or args.upstream_port, interval=args.bg_ping_interval,
                                                            sta_list=[], real=True, virtual=False, duration=0)
                if not self.background_ping.start_background_ping(self.input_devices_list):
                    self.background_ping = None
            cycles = self.cycles
            curr_cycle = 1
            cycle_start_time = datetime.now()
            cycle_just_closed = False
            logger.info("Current Cycle {}".format(curr_cycle))
            for coordinate in cycle_coords:
                cycle_just_closed = False
                if self.test_stopped_by_user or self.all_devices_stopped:
                    break
                # Before moving to next coordinate, check if battery is sufficient
                pause_coord, test_stopped_by_user, band_steering_data = self.robot.wait_for_battery(monitor_function=lambda: self.monitor())
                if test_stopped_by_user or self.all_devices_stopped:
                    break
                matched, abort, band_steering_data = self.robot.move_to_coordinate(
                    coordinate,
                    monitor_function=lambda: self.monitor()
                )
                if self.all_devices_stopped:
                    if self.do_roaming:
                        logger.warning("Roaming test stopped because no devices recovered within 40 seconds.")
                    else:
                        logger.warning("Band-steering test stopped because no devices recovered within 40 seconds.")
                    break
                if matched:
                    logger.info("Reached the coordinate {}".format(coordinate))
                    if coordinate == coord_list[0]:
                        cycle_end_time = datetime.now()
                        self.cycle_log.append((curr_cycle, cycle_start_time, cycle_end_time))
                        curr_cycle += 1
                        cycle_start_time = cycle_end_time
                        cycle_just_closed = True
                        if curr_cycle > cycles:
                            logger.info("Completed all {} cycles".format(self.cycles))
                        else:
                            logger.info("current cycle {}".format(curr_cycle))
                if abort:
                    break
            if curr_cycle <= int(cycles) and not cycle_just_closed:
                self.cycle_log.append((curr_cycle, cycle_start_time, datetime.now()))
            self.stop()
            upload = []
            download = []
            drop_a = []
            drop_b = []
            avg_upload = []
            avg_download = []
            avg_drop_a = []
            avg_drop_b = []
            [(upload.append([]), download.append([]), drop_a.append([]), drop_b.append([]), avg_upload.append([]), avg_download.append([]), avg_drop_a.append([]), avg_drop_b.append([])) for i in
             range(len(self.cx_profile.created_cx))]
            dropa_connections = dict.fromkeys(list(self.cx_profile.created_cx.keys()), float(0))
            dropb_connections = dict.fromkeys(list(self.cx_profile.created_cx.keys()), float(0))
            connections_upload = dict.fromkeys(list(self.cx_profile.created_cx.keys()), float(0))
            connections_download = dict.fromkeys(list(self.cx_profile.created_cx.keys()), float(0))
            connections_upload_avg = dict.fromkeys(list(self.cx_profile.created_cx.keys()), float(0))
            connections_download_avg = dict.fromkeys(list(self.cx_profile.created_cx.keys()), float(0))
            # # rx_rate list is calculated
            for thpt in self.throughput_data:
                for ind, _k in enumerate(thpt):
                    avg_upload[ind].append(thpt[ind][1])
                    avg_download[ind].append(thpt[ind][0])
                    avg_drop_a[ind].append(thpt[ind][2])
                    avg_drop_b[ind].append(thpt[ind][3])
                    upload[ind].append(thpt[ind][1])
                    download[ind].append(thpt[ind][0])
                    drop_a[ind].append(thpt[ind][2])
                    drop_b[ind].append(thpt[ind][3])

            # A timeout can stop band steering before a monitoring sample is collected.
            # Preserve the stopped-test report by representing those empty values as zero.
            upload_throughput = [float(f"{(sum(i) / 1000000) / len(i): .2f}") if i else 0.0 for i in upload]
            download_throughput = [float(f"{(sum(i) / 1000000) / len(i): .2f}") if i else 0.0 for i in download]
            drop_a_per = [float(round(sum(i) / len(i), 2)) if i else 0.0 for i in drop_a]
            drop_b_per = [float(round(sum(i) / len(i), 2)) if i else 0.0 for i in drop_b]
            avg_upload_throughput = [float(f"{(sum(i) / 1000000) / len(i): .2f}") if i else 0.0 for i in avg_upload]
            avg_download_throughput = [float(f"{(sum(i) / 1000000) / len(i): .2f}") if i else 0.0 for i in avg_download]
            avg_drop_a_per = [float(round(sum(i) / len(i), 2)) if i else 0.0 for i in avg_drop_a]
            avg_drop_b_per = [float(round(sum(i) / len(i), 2)) if i else 0.0 for i in avg_drop_b]
            keys = list(connections_download.keys())
            # Updated the calculated values to the respective connections in dictionary
            for i in range(len(download_throughput)):
                connections_download.update({keys[i]: download_throughput[i]})
            for i in range(len(upload_throughput)):
                connections_upload.update({keys[i]: upload_throughput[i]})
            for i in range(len(avg_download_throughput)):
                connections_download_avg.update({keys[i]: avg_download_throughput[i]})
            for i in range(len(avg_upload_throughput)):
                connections_upload_avg.update({keys[i]: avg_upload_throughput[i]})
            for i in range(len(avg_drop_a_per)):
                dropa_connections.update({keys[i]: avg_drop_a_per[i]})
            for i in range(len(avg_drop_b_per)):
                dropb_connections.update({keys[i]: avg_drop_b_per[i]})
            test_results = {'test_results': []}
            data = {}
            test_results['test_results'].append(self.evaluate_qos(connections_download, connections_upload, drop_a_per, drop_b_per))
            data.update(test_results)
            input_setup_info = {
                "contact": "support@candelatech.com"
            }
            if self.dowebgui == "True" and self.overall:
                last_entry = self.overall[len(self.overall) - 1]
                last_entry["status"] = "Stopped"
                last_entry["timestamp"] = datetime.now().strftime("%d/%m %I:%M:%S %p")
                last_entry["remaining_time"] = "0"
                last_entry["end_time"] = last_entry["timestamp"]
                self.band_steering_df.append(
                    last_entry
                )
                df1 = pd.DataFrame(self.band_steering_df)
                df1.to_csv('{}/overall_throughput.csv'.format(self.result_dir, ), index=False)
            if self.background_ping:
                self.background_ping.stop_background_ping()
            self.stop_wifi_analysis()
            self.generate_report(
                data=data,
                input_setup_info=input_setup_info,
                report_path=self.result_dir,
                connections_upload_avg=connections_upload_avg,
                connections_download_avg=connections_download_avg,
                avg_drop_a=dropa_connections,
                avg_drop_b=dropb_connections)
            if self.background_ping:
                self.background_ping.cleanup()
            return
        for coordinate in coord_list:
            if self.robot_ip:
                if self.test_stopped_by_user or self.all_devices_stopped:
                    if self.all_devices_stopped:
                        logger.warning("Robot test stopped because no devices recovered within 40 seconds.")
                    break
                # Before moving to next coordinate, check if battery is sufficient
                pause_coord, test_stopped_by_user = self.robot.wait_for_battery()
                if test_stopped_by_user:
                    break
                matched, abort = self.robot.move_to_coordinate(coordinate)

                if matched:
                    logger.info("Reached the coordinate {}".format(coordinate))
                if abort:
                    break
                passed_coord_list.append(coordinate)

                if matched:
                    self.overall = []
                    self.df_for_webui = []
                    if args.enable_bg_ping and self.background_ping is None:
                        self.background_ping = lf_interop_ping.Ping(host=args.mgr, port=args.mgr_port, target=args.bg_ping_target or args.upstream_port, interval=args.bg_ping_interval,
                                                                    sta_list=[], real=True, virtual=False, duration=0)
                        if not self.background_ping.start_background_ping(self.input_devices_list):
                            self.background_ping = None
                    # If rotations are not allowed
                    if not self.rotation_enabled:
                        test_results = {'test_results': []}
                        data = {}
                        input_setup_info = {
                            "contact": "support@candelatech.com"
                        }
                        self.current_coordinate = coordinate
                        self.start(False, False)
                        time.sleep(10)
                        connections_download, connections_upload, drop_a_per, drop_b_per, connections_download_avg, connections_upload_avg, avg_drop_a, avg_drop_b = self.monitor(
                            curr_coordinate=coordinate)
                        self.stop()
                        time.sleep(5)
                        test_results['test_results'].append(self.evaluate_qos(connections_download, connections_upload, drop_a_per, drop_b_per))
                        data.update(test_results)
                        params = {
                            "data": None,
                            "input_setup_info": None,
                            "connections_download_avg": None,
                            "connections_upload_avg": None,
                            "avg_drop_a": None,
                            "avg_drop_b": None,
                            "report_path": "",
                            "result_dir_name": "Qos_Test_report",
                            "selected_real_clients_names": None,
                            "config_devices": ""
                        }

                        params.update({
                            "data": data,
                            "input_setup_info": input_setup_info,
                            "report_path": (
                                self.result_dir
                                if self.dowebgui else ""
                            ),
                            "connections_upload_avg": connections_upload_avg,
                            "connections_download_avg": connections_download_avg,
                            "avg_drop_a": avg_drop_a,
                            "avg_drop_b": avg_drop_b
                        })
                        self.qos_data[coordinate] = params

                    # If rotations are enabled
                    else:
                        exit_from_monitor = False
                        for angle in range(len(self.rotation_list)):
                            test_results = {'test_results': []}
                            data = {}
                            input_setup_info = {
                                "contact": "support@candelatech.com"
                            }
                            self.last_rotated_angles = []
                            self.current_coordinate = coordinate
                            self.current_angle = self.angle_list[angle]
                            pause_angle, test_stopped_by_user = self.robot.wait_for_battery(stop=self.stop)
                            if test_stopped_by_user:
                                break
                            if pause_angle:
                                reached = self.robot.move_to_coordinate(coordinate)
                                if not reached:
                                    test_stopped_by_user = True
                                    break
                            final_angle = self.robot.angle_list[angle]
                            rotation = self.robot.rotate_angle(self.current_angle)
                            if not rotation:
                                exit_from_monitor = True
                            if exit_from_monitor:
                                break
                            if final_angle not in self.last_rotated_angles:
                                self.last_rotated_angles.append(final_angle)
                            self.start(False, False)
                            monitor_charge_time = datetime.now()
                            connections_download, connections_upload, drop_a_per, drop_b_per, connections_download_avg, connections_upload_avg, avg_drop_a, avg_drop_b = self.monitor(
                                curr_coordinate=coordinate, curr_rotation=self.current_angle, monitor_charge_time=monitor_charge_time)
                            self.stop()
                            time.sleep(5)
                            test_results['test_results'].append(self.evaluate_qos(connections_download, connections_upload, drop_a_per, drop_b_per))
                            data.update(test_results)
                            params = {
                                "data": None,
                                "input_setup_info": None,
                                "connections_download_avg": None,
                                "connections_upload_avg": None,
                                "avg_drop_a": None,
                                "avg_drop_b": None,
                                "report_path": "",
                                "result_dir_name": "Qos_Test_report",
                                "selected_real_clients_names": None,
                                "config_devices": ""
                            }

                            params.update({
                                "data": data,
                                "input_setup_info": input_setup_info,
                                "report_path": (
                                    self.result_dir
                                    if self.dowebgui else ""
                                ),
                                "connections_upload_avg": connections_upload_avg,
                                "connections_download_avg": connections_download_avg,
                                "avg_drop_a": avg_drop_a,
                                "avg_drop_b": avg_drop_b
                            })
                            if coordinate not in self.qos_data:
                                self.qos_data[coordinate] = {}
                            self.qos_data[coordinate][self.rotation_list[angle]] = params
                            if self.all_devices_stopped:
                                logger.warning("Stopping remaining robot-test rotations because no devices recovered within 40 seconds.")
                                break

                # Do not let the outer coordinate loop move to another coordinate after all
                # devices stopped responding for 40 seconds during this coordinate's monitoring.
                if self.all_devices_stopped:
                    break

        if self.background_ping:
            self.background_ping.stop_background_ping()
        self.stop_wifi_analysis()
        self.generate_report_for_robo(coordinate_list=coord_list, angle_list=self.rotation_list, passed_coordinates=passed_coord_list)
        if self.background_ping:
            self.background_ping.cleanup()

    def build_iot_report_section(self, report, iot_summary):
        """
        Handles all IoT-related charts, tables, and increment-wise reports.
        """
        outdir = report.path_date_time
        os.makedirs(outdir, exist_ok=True)

        def copy_into_report(raw_path, new_name):
            """Resolve and copy image into report dir."""
            if not raw_path:
                return None

            abs_src = os.path.abspath(raw_path)
            if not os.path.exists(abs_src):
                # Search recursively under 'results' if absolute path missing
                for root, _, files in os.walk(os.path.join(os.getcwd(), "results")):
                    if os.path.basename(raw_path) in files:
                        abs_src = os.path.join(root, os.path.basename(raw_path))
                        break
                else:
                    return None

            dst = os.path.join(outdir, new_name)
            if os.path.abspath(abs_src) != os.path.abspath(dst):
                shutil.copy2(abs_src, dst)
            return new_name

        # section header
        report.set_custom_html('<div style="page-break-before: always;"></div>')
        report.build_custom()
        report.set_custom_html('<h2><u>IoT Results</u></h2>')
        report.build_custom()

        # Statistics
        stats_png = copy_into_report(iot_summary.get("statistics_img"), "iot_statistics.png")
        if stats_png:
            report.build_chart_title("Test Statistics")
            report.set_custom_html(f'<img src="{stats_png}" style="width:100%; height:auto;">')
            report.build_custom()

        # Request vs Latency
        rvl_png = copy_into_report(iot_summary.get("req_vs_latency_img"), "iot_request_vs_latency.png")
        if rvl_png:
            report.build_chart_title("Request vs Average Latency")
            report.set_custom_html(f'<img src="{rvl_png}" style="width:100%;">')
            report.build_custom()

        # Overall results table
        ort = iot_summary.get("overall_result_table") or {}
        if ort:
            rows = [{
                "Device": dev,
                "Min Latency (ms)": stats.get("min_latency"),
                "Avg Latency (ms)": stats.get("avg_latency"),
                "Max Latency (ms)": stats.get("max_latency"),
                "Total Iterations": stats.get("total_iterations"),
                "Success Iters": stats.get("success_iterations"),
                "Failed Iters": stats.get("failed_iterations"),
                "No-Response Iters": stats.get("no_response_iterations"),
            } for dev, stats in ort.items()]

            df_overall = pd.DataFrame(rows).round(2)

            report.set_custom_html('<div style="page-break-inside: avoid;">')
            report.build_custom()
            report.set_obj_html(_obj_title="Overall IoT Result Table", _obj=" ")
            report.build_objective()
            report.set_table_dataframe(df_overall)
            report.build_table()
            report.set_custom_html('</div>')
            report.build_custom()

        # Increment reports
        inc = iot_summary.get("increment_reports") or {}
        if inc:
            report.set_custom_html('<h3>Reports by Increment Steps</h3>')
            report.build_custom()

            for step_name, rep in inc.items():

                report.set_custom_html(f'<h4><u>{step_name.replace("_", " ")}</u></h4>')
                report.build_custom()

                # Latency graph
                lat_png = copy_into_report(rep.get("latency_graph"), f"iot_{step_name}_latency.png")
                if lat_png:
                    report.build_chart_title("Average Latency")
                    report.set_custom_html(f'<img src="{lat_png}" style="width:100%; height:auto;">')
                    report.build_custom()

                # Success count graph
                res_png = copy_into_report(rep.get("result_graph"), f"iot_{step_name}_results.png")
                if res_png:
                    report.build_chart_title("Success Count")
                    report.set_custom_html(f'<img src="{res_png}" style="width:100%; height:auto;">')
                    report.build_custom()

                # Tabular data for detailed iteration-level results
                data_rows = rep.get("data") or []
                if data_rows:
                    df = pd.DataFrame(data_rows).rename(
                        columns={"latency__ms": "Latency_ms", "latency_ms": "Latency_ms"}
                    )
                    if "Latency_ms" in df.columns:
                        df["Latency_ms"] = pd.to_numeric(df["Latency_ms"], errors="coerce").round(3)
                    if "Result" in df.columns:
                        df["Result"] = df["Result"].map(lambda x: "Success" if bool(x) else "Failure")

                    desired_cols = ["Iteration", "Device", "Current State", "Latency_ms", "Result"]
                    df = df[[c for c in desired_cols if c in df.columns]]

                    report.set_table_dataframe(df)
                    report.build_table()

                report.set_custom_html('<hr>')
                report.build_custom()


def validate_args(args):
    if args.group_name:
        selected_groups = args.group_name.split(',')
    else:
        selected_groups = []
    if args.profile_name:
        selected_profiles = args.profile_name.split(',')
    else:
        selected_profiles = []
    if args.config and args.group_name is None:
        if args.ssid is None:
            logger.error('Specify SSID for confiuration, Password(Optional for "open" type security) , Security')
            exit(1)
        elif args.ssid and args.passwd == '[BLANK]' and args.security.lower() != 'open':
            logger.error('Please provide valid passwd and security configuration')
            exit(1)
        elif args.ssid and args.passwd:
            if args.security is None:
                logger.error('Security must be provided when SSID and Password specified')
                exit(1)
    if args.device_csv_name and args.expected_passfail_value:
        logger.error("Enter either --device_csv_name or --expected_passfail_value")
        exit(1)
    if args.group_name and (args.file_name is None or args.profile_name is None):
        logger.error("Please provide file name and profile name for group configuration")
        exit(1)
    elif args.file_name and (args.group_name is None or args.profile_name is None):
        logger.error("Please provide group name and profile name for file configuration")
        exit(1)
    elif args.profile_name and (args.group_name is None or args.file_name is None):
        logger.error("Please provide group name and file name for profile configuration")
        exit(1)

    if len(selected_groups) != len(selected_profiles):
        logger.error("Number of groups should match number of profiles")
    elif args.group_name and args.profile_name and args.file_name and args.device_list != []:
        logger.error("Either group name or device list should be entered, not both")
    elif args.ssid and args.profile_name:
        logger.error("Either SSID or profile name should be given")
    elif args.device_list != [] and (args.ssid is None or args.passwd is None or args.security is None):
        logger.error("Please provide ssid password and security when device list is given")
    elif args.file_name and (args.group_name is None or args.profile_name is None):
        logger.error("Please enter the correct set of arguments")
        exit(1)
    elif args.config and args.group_name is None and (args.ssid is None or (args.passwd is None and args.security is None) or (args.passwd is None and args.security.lower() != 'open')):
        logger.error("Please provide ssid password and security for configuring devices")
        exit(1)


def graph_classes(report):
    """Chart classes matching the report: a report_v2 (modern) report gets interactive charts, while a legacy report handed in by
    lf_mixed_traffic / lf_multi_traffic / throughput_webgui keeps its PNG charts (report_v2 chart markup would break a legacy report)."""
    if hasattr(report, 'build_info_card'):
        return lf_graph_v2.lf_bar_graph, lf_graph_v2.lf_bar_graph_horizontal
    return lf_bar_graph, lf_bar_graph_horizontal


def add_setup_table(report, test_setup_data, value):
    """report_v2 has no test_setup_table(): show the same key / value rows as an info card; a legacy report keeps its table."""
    if hasattr(report, 'test_setup_table'):
        report.test_setup_table(test_setup_data=test_setup_data, value=value)
    else:
        report.build_info_card(title=value, items=[{"label": key, "value": str(val)} for key, val in test_setup_data.items()])


def with_iot_params_in_table(base: dict, iot_summary) -> dict:
    """
    Append IoT params into the existing Throughput Input Parameters table.
    Adds: IoT Test name, IoT Iterations, IoT Delay (s), IoT Increment.
    Accepts dict or JSON string.
    """
    try:
        if not iot_summary:
            return base
        if isinstance(iot_summary, str):
            try:
                iot_summary = json.loads(iot_summary)
            except Exception:
                start = iot_summary.find("{")
                end = iot_summary.rfind("}")
                if start == -1 or end == -1 or end <= start:
                    return base
                try:
                    iot_summary = json.loads(iot_summary[start:end + 1])
                except Exception:
                    return base

        ti = (iot_summary.get("test_input_table") or {})
        out = OrderedDict(base)
        out["Iot Device List"] = ti.get("Device List", "")
        out["IoT Iterations"] = ti.get("Iterations", "")
        out["IoT Delay (s)"] = ti.get("Delay (seconds)", "")
        out["IoT Increment"] = ti.get("Increment Pattern", "")
        return out
    except Exception:
        return base


def trigger_iot(ip, port, iterations, delay, device_list, testname, increment):
    """
    Entry point to start the IoT test in a separate thread.
    This function is called from the throughput test script when IoT testing
    is enabled. It wraps the asynchronous `run_iot()`.
    """
    asyncio.run(run_iot(ip, port, iterations, delay, device_list, testname, increment))


async def run_iot(ip: str = '127.0.0.1',
                  port: str = '8000',
                  iterations: int = 1,
                  delay: int = 5,
                  device_list: str = '',
                  testname: str = '',
                  increment: str = ''):
    try:

        if delay < 5:
            logger.error('The minimum delay should be 5 seconds.')
            exit(1)

        if device_list != '':
            device_list = device_list.split(',')
        else:
            device_list = None
        # Parse and validate increment pattern if provided
        if increment:
            print("the increment is : ", increment)
            try:
                increment = list(map(int, increment.split(',')))
                if any(i < 1 for i in increment):
                    logger.error('Increment values must be positive integers')
                    exit(1)
            except ValueError:
                logger.error('Invalid increment format. Please provide comma-separated integers (e.g., "1,3,5")')
                exit(1)

        testname = testname

        # Ensure test name is unique (avoid overwriting previous results)
        if testname in os.listdir('../../local/interop-webGUI/IoT/scripts/results/'):
            logger.error('Test with same name already existing. Please give a different testname.')
            exit(1)
        automation = Automation(ip=ip,
                                port=port,
                                iterations=iterations,
                                delay=delay,
                                device_list=device_list,
                                testname=testname,
                                increment=increment)

        # fetch the available iot devices
        automation.devices = await automation.fetch_iot_devices()

        # select the iot devices for testing
        automation.select_iot_devices()

        # run the iot test on selected devices
        automation.run_test()

        # generate the iot report
        automation.generate_report()

    except Exception as e:
        logger.error(f"Iot Test failed: {str(e)}")
        raise

    await automation.session.close()

    logger.info('Iot Test Completed.')


def main():
    help_summary = '''\
    The Interop QoS test is designed to measure performance of an Access Point
    while running traffic with different types of services like voice, video, best effort, background.
    The test allows the user to run layer3 traffic for different ToS in upload, download and bi-direction scenarios between AP and real devices.
    Throughputs for all the ToS are reported for individual devices along with the overall throughput for each ToS.
    The expected behavior is for the AP to be able to prioritize the ToS in an order of voice,video,best effort and background.

    The test will create stations, create CX traffic between upstream port and stations, run traffic and generate a report.
    '''
    parser = argparse.ArgumentParser(
        prog='throughput_QOS.py',
        formatter_class=argparse.RawTextHelpFormatter,
        epilog='''\
            Provides the available devices list and allows user to run the qos traffic
            with particular tos on particular devices in upload, download directions.
            ''',
        description=r'''\
NAME:       lf_interop_qos.py

PURPOSE:    lf_interop_qos.py will provide the available devices and allows user to run the qos traffic
            with particular tos on particular devices in upload, download directions.

NOTES:      1. Use './lf_interop_qos.py --help' to see command line usage and options
            2. Please pass tos in CAPITALS as shown :"BK,VI,BE,VO"
            3. Please enter the download or upload rate in bps
            4. After passing cli, a list will be displayed on terminal which contains available resources to run test.
            The following sentence will be displayed
            Enter the desired resources to run the test:
            Please enter the port numbers seperated by commas ','.
            Example:
            Enter the desired resources to run the test:1.10,1.11,1.12,1.13,1.202,1.203,1.303

EXAMPLES:   # Command Line Interface to run download scenario with tos : Voice
            ./lf_interop_qos.py --ap_name Cisco --mgr 192.168.209.223 --mgr_port 8080 --ssid Cisco
                --passwd cisco@123 --security wpa2 --upstream eth1 --test_duration 1m --download 1000000 --upload 0
                --traffic_type lf_udp --tos "VO"

            # Command Line Interface to run download scenario with tos : Voice and Video
            ./lf_interop_qos.py --ap_name Cisco --mgr 192.168.209.223 --mgr_port 8080 --ssid Cisco
                --passwd cisco@123 --security wpa2 --upstream eth1 --test_duration 1m --download 1000000 --upload 0
                --traffic_type lf_udp --tos "VO,VI"

            # Load scenario with tos : Background, Besteffort, Video and Voice
            ./lf_interop_qos.py --ap_name Cisco --mgr 192.168.209.223 --mgr_port 8080 --ssid Cisco
                --passwd cisco@123 --security wpa2 --upstream eth1 --test_duration 1m --download 0 --upload 1000000
                --traffic_type lf_udp --tos "BK,BE,VI,VO"

            # Command Line Interface to run bi-directional scenario with tos : Video and Voice
            ./lf_interop_qos.py --ap_name Cisco --mgr 192.168.209.223 --mgr_port 8080 --ssid Cisco
                --passwd cisco@123 --security wpa2 --upstream eth1 --test_duration 1m --download 1000000 --upload 1000000
                --traffic_type lf_udp --tos "VI,VO"

            # Command Line Interface to run upload scenario by setting the same expected Pass/Fail value for all devices
            ./lf_interop_qos.py  --ap_name Cisco --mgr 192.168.244.97 --test_duration 1m --upstream_port eth1 --upload 1000000
                --mgr_port 8080 --traffic_type lf_udp --tos "VI,VO,BE,BK" --ssid DLI-LPC992 --passwd Password@123
                --security wpa2 --expected_passfail_value 0.3

            # Command Line Interface to run upload scenario by setting device specific Pass/Fail values in the csv file
            ./lf_interop_qos.py  --ap_name Cisco --mgr 192.168.244.97 --test_duration 1m --upstream_port eth1 --upload 1000000
                --mgr_port 8080 --traffic_type lf_udp --tos "VI,VO,BE,BK" --ssid DLI-LPC992 --passwd Password@123
                --security wpa2 --device_csv_name device_config.csv

            # Command Line Interface to run upload scenario by Configuring Real Devices with SSID, Password, and Security
            ./lf_interop_qos.py  --ap_name Cisco --mgr 192.168.244.97 --test_duration 1m --upstream_port eth1 --upload 1000000
                --mgr_port 8080 --traffic_type lf_udp --tos "VI,VO,BE,BK" --ssid DLI-LPC992 --passwd Password@123
                --security wpa2 --config

            # Command Line Interface to run upload scenario by setting the same expected Pass/Fail value for all devices with configuration
            ./lf_interop_qos.py  --ap_name Cisco --mgr 192.168.244.97 --test_duration 1m --upstream_port eth1 --upload 1000000
                --mgr_port 8080 --traffic_type lf_udp --tos "VI,VO,BE,BK" --ssid DLI-LPC992 --passwd Password@123
                --security wpa2 --config --expected_passfail_value 0.3

            # Command Line Interface to run upload scenario by Configuring Devices in Groups with Specific Profiles
            ./lf_interop_qos.py  --ap_name Cisco --mgr 192.168.244.97 --test_duration 1m --upstream_port eth1 --upload 1000000
                --mgr_port 8080 --traffic_type lf_udp --tos "VI,VO,BE,BK" --file_name g219 --group_name grp1 --profile_name Open3

            # Command Line Interface to run upload scenario by Configuring Devices in Groups with Specific Profiles with expected Pass/Fail values
            ./lf_interop_qos.py  --ap_name Cisco --mgr 192.168.244.97 --test_duration 1m --upstream_port eth1 --upload 1000000
                --mgr_port 8080 --traffic_type lf_udp --tos "VI,VO,BE,BK" --file_name g219 --group_name grp1 --profile_name Open3
                --expected_passfail_value 0.3 --wait_time 30

            # Command Line Interface to run the QOS Test along with Robot roaming between nodes at the specified coordinates.
            ./lf_interop_qos.py  --ap_name Cisco --mgr 192.168.207.78 --upstream_port eth1 --upload 1000000 --mgr_port 8080 --traffic_type lf_udp
                --tos "VI,VO,BE,BK" --ssid DLI-LPC992 --passwd Password@123 --security wpa2 --robot_ip 192.168.204.101 --coordinate root,node1,node2 --robot_test --do_roaming
                --cycles 2 --bssids '{"root":{"2g":"94:A6:7E:74:26:11","5g":"94:A6:7E:74:26:12"},"node1":{"2g":"94:A6:7E:74:26:21","5g":"94:A6:7E:74:26:22"}}'

            # Command Line Interface to run the QOS Test along with Robot roaming between nodes on the given devices with background ping, wifi analysis and per client graphs.
            python3 lf_interop_qos.py --ap_name Cisco --mgr 192.168.206.99 --upstream_port eth1 --upload 10000000 --mgr_port 8080
                --traffic_type lf_udp --tos "VI,VO,BE,BK" --ssid DLI-LPC992 --passwd Password@123 --security wpa2 --robot_ip 192.168.204.87
                --coordinate 10,3 --robot_test --do_roaming --cycles 5 --device_list 1.12,1.13 --wifi_analysis --enable_bg_ping --per_client_graphs
                --bssids '{"root":{"2g":"8C:90:2D:26:15:66","5g":"8C:90:2D:26:15:67"},"node1":{"2g":"8C:90:2D:26:16:26","5g":"8C:90:2D:26:16:27"}}'

            # Command Line Interface to run the QOS Test along with Robot roaming, embedding robot markers on a floor-plan image via --robo_coordinates_json from webui
            python3 -u lf_interop_qos.py --mgr 192.168.206.99 --upstream_port 1.eth1 --security None --ssid "VOYAGER" --passwd "" --traffic_type lf_tcp
                --download 10000000 --upload 0 --tos VO,VI,BE,BK --device_list 1.65 --test_name qos4567
                --result_dir /home/litin/Document/local/interop-webGUI/results/qos4567 --dowebgui True --robot_test --coordinate 31,26
                --robot_ip 192.168.204.74 --do_roaming --cycles 1 --duration_to_skip 60
                --bssids '{"root":{"2g":"8C:90:2D:26:15:66","5g":"8C:90:2D:26:15:67"},"node1":{"2g":"8C:90:2D:26:16:26","5g":"8C:90:2D:26:16:27"}}'
                --robo_coordinates_json '{"floors": {"f1": {"real_devices": {}, "robo_coordinates": {
                "10": {"x": 521.9096472062139, "y": 633.1044769417636, "os_type": null, "device_selected": "false"},
                "13": {"x": 339.35399782162926, "y": 342.4128711006383, "os_type": null, "device_selected": "false"},
                "26": {"x": 1154.0183725509348, "y": 595.2104375433465, "os_type": null, "device_selected": "true"},
                "27": {"x": 981.7113780904756, "y": 173.25908407378714, "os_type": null, "device_selected": "false"},
                "31": {"x": 253.39818386169136, "y": 703.859571239958, "os_type": null, "device_selected": "true"}},
                "ap": {}, "lanforge": {}, "image_details": {"bg_img": "floor_plan_small_cs.png", "width": 1720, "height": 1030}}},
                "background_image_details": {"bg_img": "floor_plan_small_cs.png", "width": 1720, "height": 1030}}'

SCRIPT_CLASSIFICATION:
            Test

SCRIPT_CATEGORIES:
            Performance,  Functional, Report Generation

STATUS:     BETA RELEASE

VERIFIED_ON:
            Working date:   26/07/2023
            Build version:  5.4.8
            Kernel version: 6.2.16+

LICENSE:    Free to distribute and modify. LANforge systems must be licensed.
            Copyright (C) 2020-2026 Candela Technologies Inc
''')

    required = parser.add_argument_group('Required arguments to run lf_interop_qos.py')
    optional = parser.add_argument_group('Optional arguments to run lf_interop_qos.py')
    optional.add_argument('--device_list',
                          help='Enter the devices on which the test should be run', default=[])
    optional.add_argument('--test_name',
                          help='Specify test name to store the runtime csv results', default=None)
    optional.add_argument('--result_dir',
                          help='Specify the result dir to store the runtime logs', default='')
    required.add_argument('--mgr',
                          '--lfmgr',
                          default='localhost',
                          help='hostname for where LANforge GUI is running')
    required.add_argument('--mgr_port',
                          '--port',
                          default=8080,
                          help='port LANforge GUI HTTP service is running on')
    required.add_argument('--upstream_port',
                          '-u',
                          default='eth1',
                          help='non-station port that generates traffic: <resource>.<port>, e.g: 1.eth1')
    required.add_argument('--security',
                          default="open",
                          help='WiFi Security protocol: < open | wep | wpa | wpa2 | wpa3 >')
    required.add_argument('--ssid',
                          help='WiFi SSID for script objects to associate to')
    required.add_argument('--passwd',
                          '--password',
                          '--key',
                          default="[BLANK]",
                          help='WiFi passphrase/password/key')
    required.add_argument('--traffic_type', help='Select the Traffic Type [lf_udp, lf_tcp]', required=False)
    required.add_argument('--upload', help='--upload traffic load per connection (upload rate)')
    required.add_argument('--download', help='--download traffic load per connection (download rate)')
    required.add_argument('--test_duration', help='--test_duration sets the duration of the test', default="2m")
    required.add_argument('--ap_name', help="AP Model Name", default="Test-AP")
    required.add_argument('--tos', help='Enter the tos. Example1 : "BK,BE,VI,VO" , Example2 : "BK,VO", Example3 : "VI" ')
    required.add_argument('--dowebgui', help="If true will execute script for webgui", default=False)
    optional.add_argument('-d',
                          '--debug',
                          action="store_true",
                          help='Enable debugging')
    parser.add_argument('--help_summary', help='Show summary of what this script does', default=None,
                        action="store_true")
    required.add_argument('--group_name', type=str, help='Specify the groups name that contains a list of devices. Example: group1,group2')
    required.add_argument('--profile_name', type=str, help='Specify the profile name to apply configurations to the devices.')
    required.add_argument('--file_name', type=str, help='Specify the file name containing group details. Example:file1')
    optional.add_argument("--eap_method", type=str, default='DEFAULT', help="Specify the EAP method for authentication.")
    optional.add_argument("--eap_identity", type=str, default='', help="Specify the EAP identity for authentication.")
    optional.add_argument("--ieee8021x", action="store_true", help='Enables 802.1X enterprise authentication for test stations.')
    optional.add_argument("--ieee80211u", action="store_true", help='Enables IEEE 802.11u (Hotspot 2.0) support.')
    optional.add_argument("--ieee80211w", type=int, default=1, help='Enables IEEE 802.11w (Management Frame Protection) support.')
    optional.add_argument("--enable_pkc", action="store_true", help='Enables pkc support.')
    optional.add_argument("--bss_transition", action="store_true", help='Enables BSS transition support.')
    optional.add_argument("--power_save", action="store_true", help='Enables power-saving features.')
    optional.add_argument("--disable_ofdma", action="store_true", help='Disables OFDMA support.')
    optional.add_argument("--roam_ft_ds", action="store_true", help='Enables fast BSS transition (FT) support')
    optional.add_argument("--key_management", type=str, default='DEFAULT', help='Specify the key management method (e.g., WPA-PSK, WPA-EAP')
    optional.add_argument("--pairwise", type=str, default='NA')
    optional.add_argument("--private_key", type=str, default='NA', help='Specify EAP private key certificate file.')
    optional.add_argument("--ca_cert", type=str, default='NA', help='Specifiy the CA certificate file name')
    optional.add_argument("--client_cert", type=str, default='NA', help='Specify the client certificate file name')
    optional.add_argument("--pk_passwd", type=str, default='NA', help='Specify the password for the private key')
    optional.add_argument("--pac_file", type=str, default='NA', help='Specify the pac file name')
    optional.add_argument('--expected_passfail_value', help='Enter the expected throughput ', default=None)
    optional.add_argument('--device_csv_name', type=str, help='Enter the csv name to store expected values', default=None)
    optional.add_argument("--wait_time", type=int, help="Enter the maximum wait time for configurations to apply", default=60)
    optional.add_argument("--config", action="store_true", help="Specify for configuring the devices")
    optional.add_argument('--get_live_view', help="If true will heatmap will be generated from testhouse automation WebGui ", action='store_true')
    optional.add_argument('--total_floors', help="Total floors from testhouse automation WebGui ", default="0")
    # Args for robot testing
    optional.add_argument("--robot_test", help='to trigger robot test', action='store_true')
    optional.add_argument('--robot_ip', type=str, default='localhost', help='hostname for where Robot server is running')
    optional.add_argument('--coordinate', type=str, default='', help="The coordinate contains list of coordinates to be ")
    optional.add_argument('--rotation', type=str, default='', help="The set of angles to rotate at a particular point")
    optional.add_argument('--do_bandsteering', help='Enable bandsteering', action='store_true')
    optional.add_argument('--do_roaming', help='Enable roaming (always a continuous robot run). --bssids must then be a JSON string mapping each node '
                                               'to its band BSSIDs, e.g. \'{"root":{"2g":"AA:BB:CC:DD:EE:11","5g":"AA:BB:CC:DD:EE:22"},'
                                               '"node1":{"2g":"AA:BB:CC:DD:EE:33"}}\'', action='store_true')
    optional.add_argument('--measurement_mode', choices=['per_point', 'continuous'], default='per_point',
                          help="Robot measurement mode: 'per_point' runs the test at each point (and angle), "
                               "'continuous' keeps the test running while the robot moves through the points --cycles times "
                               "(--test_duration is not used and defaults to 1m)")
    optional.add_argument('--per_client_graphs', action='store_true',
                          help='Add per-client Band/WiFi Channel/RSSI graphs during bandsteering/roaming runs. Off by default.')
    optional.add_argument('--cycles', type=int, default=1, help='No of cycles to perform band steering/roaming')
    optional.add_argument('--bssids', type=str, default='', help='Comma separated list of BSSIDs to be used for the test. '
                                                                 'With --do_roaming, a JSON string of {node: {band: bssid}} instead - see --do_roaming help')
    optional.add_argument("--duration_to_skip", type=int, help='Specify the maximum time in seconds to skip a point if there is an obstacle', default=60)
    optional.add_argument('--robo_coordinates_json', default=None,
                          help='Path to a JSON file (or an inline JSON string) with floor/robot-coordinate data, used to draw robot '
                               'markers on the floor-plan image in the report. Only used when --do_bandsteering or --do_roaming is also set.')
    # IOT ARGS
    parser.add_argument('--iot_test', help="If true will execute script for iot", action='store_true')
    optional.add_argument('--iot_ip',
                          default='127.0.0.1',
                          help='IP of the server')

    optional.add_argument('--iot_port',
                          default='8000',
                          help='Port of the server')
    optional.add_argument('--iot_iterations',
                          type=int,
                          default=1,
                          help='Iterations to run the test')

    optional.add_argument('--iot_delay',
                          type=int,
                          default=5,
                          help='Delay in seconds between iterations (min. 5 seconds)')

    optional.add_argument('--iot_device_list',
                          type=str,
                          default='',
                          help='Entity IDs of the devices to include in testing (comma separated)')

    optional.add_argument('--iot_testname',
                          type=str,
                          default='',
                          help='Testname for reporting')

    optional.add_argument('--iot_increment',
                          type=str,
                          default='',
                          help='Comma-separated list of device counts to incrementally test (e.g., "1,3,5")')

    # Real-client report extras (standalone run only), same options as lf_interop_throughput.py / lf_ftp.py
    optional.add_argument('--wifi_analysis', '--wifi-analysis', dest='wifi_analysis', action='store_true',
                          help='Analyze real-client wifi-msgs (connects/disconnects/scans/association rejections) '
                               'for the duration of the test and include the results in the report')
    bg_ping_args = parser.add_argument_group('Background ping')
    bg_ping_args.add_argument('--enable_bg_ping', '--bg_ping', dest='enable_bg_ping', action='store_true',
                              help='Run a ping on the real clients in the background while the test runs and report its statistics at the end of the report')
    bg_ping_args.add_argument('--bg_ping_target', type=str, default=None,
                              help='IP, domain name or LANforge port the background ping should target. Defaults to the upstream port of the test when not given')
    bg_ping_args.add_argument('--bg_ping_interval', type=float, default=1,
                              help='Packet interval of the background ping in seconds. Defaults to 1')

    args = parser.parse_args()

    # help summary
    if args.help_summary:
        print(help_summary)
        exit(0)
    print("--------------------------------------------")
    print(args)
    print("--------------------------------------------")
    # TODO: set up logger
    # logger_config = lf_logger_config.lf_logger_config()

    roaming_bssids = {}
    if args.do_roaming:
        if args.bssids:
            try:
                roaming_bssids = json.loads(args.bssids)
            except json.JSONDecodeError as e:
                logger.error("--bssids must be a JSON string like "
                             "'{\"root\":{\"2g\":\"AA:BB:CC:DD:EE:11\"},\"node1\":{\"2g\":\"AA:BB:CC:DD:EE:22\"}}' "
                             "when --do_roaming is set: %s", e)
                exit(1)
        args.bssids = ""

    robo_coordinates_json = FloorPlanMarkers.parse_json(args.robo_coordinates_json)

    test_results = {'test_results': []}

    loads = {}
    data = {}
    rotation_enabled = False
    angle_list = []

    if args.rotation:
        angle_list = args.rotation.split(',')
        rotation_enabled = True

    if args.download and args.upload:
        loads = {'upload': str(args.upload).split(","), 'download': str(args.download).split(",")}
        loads_data = loads["download"]
    elif args.download:
        loads = {'upload': [], 'download': str(args.download).split(",")}
        for _i in range(len(args.download)):
            loads['upload'].append(0)
        loads_data = loads["download"]
    else:
        if args.upload:
            loads = {'upload': str(args.upload).split(","), 'download': []}
            for _i in range(len(args.upload)):
                loads['download'].append(0)
            loads_data = loads["upload"]
    if args.download and args.upload:
        direction = 'L3_' + args.traffic_type.split('_')[1].upper() + '_BiDi'
    elif args.upload:
        direction = 'L3_' + args.traffic_type.split('_')[1].upper() + '_UL'
    else:
        direction = 'L3_' + args.traffic_type.split('_')[1].upper() + '_DL'

    validate_args(args)
    # Continuous robot run lasts until the robot finishes its laps, so --test_duration is not used there (default 1m)
    if args.robot_test and args.measurement_mode == "continuous":
        args.test_duration = "1m"
    if args.test_duration.endswith('s') or args.test_duration.endswith('S'):
        args.test_duration = int(args.test_duration[0:-1])
    elif args.test_duration.endswith('m') or args.test_duration.endswith('M'):
        args.test_duration = int(args.test_duration[0:-1]) * 60
    elif args.test_duration.endswith('h') or args.test_duration.endswith('H'):
        args.test_duration = int(args.test_duration[0:-1]) * 60 * 60
    elif args.test_duration.endswith(''):
        args.test_duration = int(args.test_duration)
    if args.iot_test:
        iot_ip = args.iot_ip
        iot_port = args.iot_port
        iot_iterations = args.iot_iterations
        iot_delay = args.iot_delay
        iot_device_list = args.iot_device_list
        iot_testname = args.iot_testname
        iot_increment = args.iot_increment

    for index in range(len(loads_data)):
        throughput_qos = ThroughputQOS(host=args.mgr,
                                       ip=args.mgr,
                                       port=args.mgr_port,
                                       number_template="0000",
                                       ap_name=args.ap_name,
                                       name_prefix="TOS-",
                                       upstream=args.upstream_port,
                                       ssid=args.ssid,
                                       password=args.passwd,
                                       security=args.security,
                                       test_duration=args.test_duration,
                                       use_ht160=False,
                                       side_a_min_rate=int(loads['upload'][index]),
                                       side_b_min_rate=int(loads['download'][index]),
                                       traffic_type=args.traffic_type,
                                       tos=args.tos,
                                       csv_direction=direction,
                                       dowebgui=args.dowebgui,
                                       test_name=args.test_name,
                                       result_dir=args.result_dir,
                                       device_list=args.device_list,
                                       _debug_on=args.debug,
                                       group_name=args.group_name,
                                       profile_name=args.profile_name,
                                       file_name=args.file_name,
                                       eap_method=args.eap_method,
                                       eap_identity=args.eap_identity,
                                       ieee80211=args.ieee8021x,
                                       ieee80211u=args.ieee80211u,
                                       ieee80211w=args.ieee80211w,
                                       enable_pkc=args.enable_pkc,
                                       bss_transition=args.bss_transition,
                                       power_save=args.power_save,
                                       disable_ofdma=args.disable_ofdma,
                                       roam_ft_ds=args.roam_ft_ds,
                                       key_management=args.key_management,
                                       pairwise=args.pairwise,
                                       private_key=args.private_key,
                                       ca_cert=args.ca_cert,
                                       client_cert=args.client_cert,
                                       pk_passwd=args.pk_passwd,
                                       pac_file=args.pac_file,
                                       expected_passfail_val=args.expected_passfail_value,
                                       csv_name=args.device_csv_name,
                                       wait_time=args.wait_time,
                                       config=args.config,
                                       get_live_view=args.get_live_view,
                                       total_floors=args.total_floors,
                                       robot_test=args.robot_test,
                                       robot_ip=args.robot_ip,
                                       coordinate=args.coordinate,
                                       rotation=args.rotation,
                                       rotation_enabled=rotation_enabled,
                                       angle_list=angle_list,
                                       do_bandsteering=args.do_bandsteering,
                                       do_roaming=args.do_roaming,
                                       cycles=args.cycles,
                                       bssids=args.bssids,
                                       roaming_bssids=roaming_bssids,
                                       duration_to_skip=args.duration_to_skip,
                                       robo_coordinates_json=robo_coordinates_json,
                                       per_client_graphs=args.per_client_graphs,
                                       measurement_mode=args.measurement_mode
                                       )
        # tdr modern real-client report for the standalone and continuous robot (bandsteering/roaming) runs; per-point robot runs keep their existing report content
        throughput_qos.real_modern = not args.robot_test or throughput_qos.is_continuous_run
        throughput_qos.os_type()
        _, configured_device, _, configuration = throughput_qos.phantom_check()
        throughput_qos.qos_data["configuration"] = configuration
        if args.dowebgui and args.group_name:
            if len(configured_device) == 0:
                logger.warning("No device is available to run the test")
                obj1 = {
                    "status": "Stopped",
                    "configuration_status": "configured"
                }
                throughput_qos.updating_webui_runningjson(obj1)
                return
            else:
                obj1 = {
                    "configured_devices": configured_device,
                    "configuration_status": "configured"
                }
                throughput_qos.updating_webui_runningjson(obj1)

        if args.iot_test:
            if args.iot_iterations > 1:
                thread = threading.Thread(target=trigger_iot, args=(iot_ip, iot_port, iot_iterations, iot_delay, iot_device_list, iot_testname, iot_increment))
                thread.start()
            else:
                total_secs = int(args.test_duration)
                iot_iterations = max(1, total_secs // args.iot_delay)
                iot_thread = threading.Thread(
                    target=trigger_iot,
                    args=(
                        args.iot_ip,
                        args.iot_port,
                        iot_iterations,
                        args.iot_delay,
                        args.iot_device_list,
                        args.iot_testname,
                        args.iot_increment
                    ),
                    daemon=True
                )
                iot_thread.start()
        # checking if we have atleast one device available for running test
        if throughput_qos.dowebgui == "True":
            if throughput_qos.device_found is False:
                logger.warning("No Device is available to run the test hence aborting the test")
                df1 = pd.DataFrame([{
                    "BE_dl": 0,
                    "BE_ul": 0,
                    "BK_dl": 0,
                    "BK_ul": 0,
                    "VI_dl": 0,
                    "VI_ul": 0,
                    "VO_dl": 0,
                    "VO_ul": 0,
                    "timestamp": datetime.now().strftime('%H:%M:%S'),
                    'status': 'Stopped'
                }]
                )
                df1.to_csv('{}/overall_throughput.csv'.format(throughput_qos.result_dir), index=False)
                raise ValueError("Aborting the test....")
        throughput_qos.build()
        throughput_qos.monitor_cx()
        if args.robot_test:
            if args.wifi_analysis:
                throughput_qos.start_wifi_analysis(host=args.mgr, port=args.mgr_port, device_list=throughput_qos.input_devices_list)
            throughput_qos.perform_robo(args)
            exit(1)
        if args.wifi_analysis:  # wifi events from just before the traffic starts, with the device list left after monitor_cx()
            throughput_qos.start_wifi_analysis(host=args.mgr, port=args.mgr_port, device_list=throughput_qos.input_devices_list)
        throughput_qos.start(False, False)
        time.sleep(10)
        if args.enable_bg_ping:  # right before monitor(), so the ping window matches the monitored traffic window (same Ping setup as lf_interop_throughput.py)
            throughput_qos.background_ping = lf_interop_ping.Ping(host=args.mgr, port=args.mgr_port, target=args.bg_ping_target or args.upstream_port, interval=args.bg_ping_interval,
                                                                  sta_list=[], real=True, virtual=False, duration=0)
            if not throughput_qos.background_ping.start_background_ping(throughput_qos.input_devices_list):
                throughput_qos.background_ping = None
        connections_download, connections_upload, drop_a_per, drop_b_per, connections_download_avg, connections_upload_avg, avg_drop_a, avg_drop_b = throughput_qos.monitor()
        if throughput_qos.background_ping:
            throughput_qos.background_ping.stop_background_ping()
        throughput_qos.stop()
        throughput_qos.stop_wifi_analysis()
        time.sleep(5)
        test_results['test_results'].append(throughput_qos.evaluate_qos(connections_download, connections_upload, drop_a_per, drop_b_per))
        data.update(test_results)
    test_end_time = datetime.now().strftime("%Y %d %H:%M:%S")
    print("Test ended at: ", test_end_time)

    input_setup_info = {
        "contact": "support@candelatech.com"
    }
    throughput_qos.cleanup()
    iot_summary = None
    if args.iot_test and args.iot_testname:
        base = os.path.join("results", args.iot_testname)
        p = os.path.join(base, "iot_summary.json")
        if os.path.exists(p):
            with open(p) as f:
                iot_summary = json.load(f)

    # Update webgui running json with latest entry and test status completed
    if throughput_qos.dowebgui == "True":
        last_entry = throughput_qos.overall[len(throughput_qos.overall) - 1]
        last_entry["status"] = "Stopped"
        last_entry["timestamp"] = datetime.now().strftime("%d/%m %I:%M:%S %p")
        last_entry["remaining_time"] = "0"
        last_entry["end_time"] = last_entry["timestamp"]
        throughput_qos.df_for_webui.append(
            last_entry
        )
        df1 = pd.DataFrame(throughput_qos.df_for_webui)
        df1.to_csv('{}/overall_throughput.csv'.format(args.result_dir, ), index=False)
    if args.group_name:
        throughput_qos.generate_report(
            data=data,
            input_setup_info=input_setup_info,
            report_path=throughput_qos.result_dir,
            connections_upload_avg=connections_upload_avg,
            connections_download_avg=connections_download_avg,
            avg_drop_a=avg_drop_a,
            avg_drop_b=avg_drop_b, config_devices=configuration, iot_summary=iot_summary)
    else:
        throughput_qos.generate_report(
            data=data,
            input_setup_info=input_setup_info,
            report_path=throughput_qos.result_dir,
            connections_upload_avg=connections_upload_avg,
            connections_download_avg=connections_download_avg,
            avg_drop_a=avg_drop_a,
            avg_drop_b=avg_drop_b, iot_summary=iot_summary)

    if throughput_qos.background_ping:
        throughput_qos.background_ping.cleanup()
    # Update webgui running json with latest entry and test status completed
    if throughput_qos.dowebgui == "True":
        # copying to home directory i.e home/user_name
        throughput_qos.copy_reports_to_home_dir()


if __name__ == "__main__":
    main()
