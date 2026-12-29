#!/usr/bin/env python3
"""
    NAME: lf_interop_throughput.py

    PURPOSE: lf_interop_throughput.py will provide the available devices and allows user to run the wifi capacity test
    on particular devices by specifying direction as upload, download and bidirectional including different types of loads and incremental capacity.
    Will also run the interoperability test on particular devices by specifying direction as upload, download and bidirectional.

    TO PERFORM THROUGHPUT TEST:

        EXAMPLE-1:
        Command Line Interface to run download scenario with desired resources
        python3 lf_interop_throughput.py --mgr 192.168.214.219 --mgr_port 8080 --upstream_port eth1 --test_duration 1m --download 1000000 --traffic_type lf_udp --device_list 1.10,1.12

        EXAMPLE-2:
        Command Line Interface to run download scenario with incremental capacity
        python3 lf_interop_throughput.py --mgr 192.168.214.219 --mgr_port 8080 --security wpa2 --upstream_port eth1 --test_duration 1m --download 1000000
        --traffic_type lf_udp --incremental_capacity 1,2

        EXAMPLE-3:
        Command Line Interface to run upload scenario with packet size
        python3 lf_interop_throughput.py --mgr 192.168.214.219 --mgr_port 8080 --security wpa2 --upstream_port eth1 --test_duration 1m --download 0 --upload 1000000 --traffic_type lf_udp --packet_size 17  # noqa: E501

        EXAMPLE-4:
        Command Line Interface to run bi-directional scenario with load_type intended load
        python3 lf_interop_throughput.py --mgr 192.168.214.219 --mgr_port 8080 --security wpa2 --upstream_port eth1 --test_duration 1m --download 1000000 --upload 1000000
        --traffic_type lf_udp --load_type wc_intended_load

        EXAMPLE-5:
        Command Line Interface to run bi-directional scenario with report_timer
        python3 lf_interop_throughput.py --mgr 192.168.214.219 --mgr_port 8080 --security wpa2 --upstream_port eth1 --test_duration 1m --download 1000000 --upload 1000000
        --traffic_type lf_udp --report_timer 5s

        EXAMPLE-6:
        Command Line Interface to run bi-directional scenario in Interop web-GUI
        python3 lf_interop_throughput.py --mgr 192.168.214.219 --mgr_port 8080 --security wpa2 --upstream_port eth1 --test_duration 1m --download 1000000 --upload 1000000
        --traffic_type lf_udp --report_timer 5s --dowebgui

        EXAMPLE-7:
        Command Line Interface to run the test with precleanup
        python3 lf_interop_throughput.py --mgr 192.168.214.219 --mgr_port 8080  --upstream_port eth1 --test_duration 1m --download 1000000 --traffic_type lf_udp --precleanup

        EXAMPLE-8:
        Command Line Interface to run the test with postcleanup
        python3 lf_interop_throughput.py --mgr 192.168.214.219 --mgr_port 8080  --upstream_port eth1 --test_duration 1m --download 1000000 --traffic_type lf_udp --postcleanup

        EXAMPLE-9:
        Command Line Interface to run the test with incremental_capacity by raising incremental flag
        python3 lf_interop_throughput.py --mgr 192.168.214.219 --mgr_port 8080  --upstream_port eth1 --test_duration 1m --download 1000000 --traffic_type lf_udp --incremental

        EXAMPLE-10:
        Command Line Interface to run the test with expected pass/fail value
        python3 lf_interop_throughput.py --mgr 192.168.204.74 --mgr_port 8080 --upstream_port eth1 --test_duration 1m --download 1000000 --traffic_type lf_udp
        --device_list 1.11,1.12,1.360,1.400 --expected_passfail_value 5

        EXAMPLE-11:
        Command Line Interface to run the test with expected pass/fail csv for individual device
        python3 lf_interop_throughput.py --mgr 192.168.204.74 --mgr_port 8080 --upstream_port eth1 --test_duration 1m --download 1000000 --traffic_type lf_udp
        --device_list 1.11,1.12,1.360,1.400 --device_csv_name clab.csv

        EXAMPLE-12:
        Command Line Interface to run download scenario for Real clients with Groups and Profiles
        python3 lf_interop_throughput.py --mgr 192.168.204.74 --mgr_port 8080 --upstream_port eth1 --test_duration 1m --download 100000000 --upload 100000000
        --traffic_type lf_udp --report_timer 1s --device_csv clab.csv --file_name gr204 --group_name g3,g4 --profile_name n1,n1

        EXAMPLE-13:
        Command Line Interface to run download scenario for Real clients with device list and config
        python3 lf_interop_throughput.py --mgr 192.168.204.74 --mgr_port 8080 --upstream_port eth1 --test_duration 1m --download 1000000
        --traffic_type lf_udp --ssid NETGEAR_2G_wpa2 --passwd Password@123 --security wpa2 --config --device_list 1.10,1.11,1.12

        EXAMPLE-14:
        Command Line Interface to run download scenario with desired resources at desired points using robo
        python3 lf_interop_throughput.py --mgr 192.168.207.78 --mgr_port 8080 --upstream_port eth1 --test_duration 1m --download 1000000 --traffic_type lf_udp
        --robot_ip 192.168.204.101 --coordinate 3,4

        EXAMPLE-15:
        Command Line Interface to run download scenario with desired resources at desired points with rotations using robo
        python3 lf_interop_throughput.py --mgr 192.168.207.78 --mgr_port 8080 --upstream_port eth1 --test_duration 1m --download 1000000 --traffic_type lf_udp
        --robot_ip 192.168.204.101 --coordinate 3,4 --rotation 30,60,90

        EXAMPLE-16:
        Command Line Interface to run download scenario with desired resources at desired points with bandsteering using robo
        python3 lf_interop_throughput.py --mgr 192.168.207.78 --mgr_port 8080 --upstream_port eth1 --test_duration 1m --download 1000000 --traffic_type lf_udp
        --robot_ip 192.168.204.144 --coordinate 3,4 --do_bandsteering --total_cycles 2 --bssids 94:A6:7E:74:26:33,94:A6:7E:74:26:22

        EXAMPLE-17:
        Command Line Interface to run download scenario with a background ping on the real clients
        python3 lf_interop_throughput.py --mgr 192.168.207.75 --mgr_port 8080 --upstream_port eth1 --test_duration 1m --download 1000000 --traffic_type lf_tcp
        --device_list 1.20,1.59,1.65 --enable_bg_ping --bg_ping_target 1.1.eth1

        EXAMPLE-18:
        Command Line Interface to run download scenario while the robot moves through the points (continuous robot run, no band steering)
        python3 lf_interop_throughput.py --mgr 192.168.207.78 --mgr_port 8080 --upstream_port eth1 --download 1000000 --traffic_type lf_udp
        --robot_ip 192.168.204.144 --coordinate 3,4 --measurement_mode continuous --total_cycles 2

        EXAMPLE-19:
        Command Line Interface to run bidirectional scenario with Wi-Fi analysis and background ping on the real clients
        python3 lf_interop_throughput.py --mgr 192.168.207.75 --mgr_port 8080 --security wpa2 --upstream_port eth1 --test_duration 2m --download 10000000
        --upload 10000000 --traffic_type lf_udp --wifi_analysis --enable_bg_ping --precleanup --postcleanup

        EXAMPLE-20:
        Command Line Interface to run download scenario with desired resources at desired points with roaming using robo
        python3 lf_interop_throughput.py --mgr 192.168.207.78 --mgr_port 8080 --upstream_port eth1 --test_duration 1m --download 1000000 --traffic_type lf_udp
        --robot_ip 192.168.204.144 --coordinate root,node1,node2 --do_roaming --total_cycles 2
        --bssids '{"root":{"2g":"94:A6:7E:74:26:11","5g":"94:A6:7E:74:26:12"},"node1":{"2g":"94:A6:7E:74:26:21","5g":"94:A6:7E:74:26:22"},"node2":{"2g":"94:A6:7E:74:26:31"}}'

        EXAMPLE-21:
        Command Line Interface to run download scenario with roaming using robo and per-client graphs
        python3 lf_interop_throughput.py --mgr 192.168.207.78 --mgr_port 8080 --upstream_port eth1 --test_duration 1m --download 1000000 --traffic_type lf_udp
        --robot_ip 192.168.204.144 --coordinate root,node1,node2 --do_roaming --total_cycles 2 --per_client_graphs
        --bssids '{"root":{"2g":"94:A6:7E:74:26:11","5g":"94:A6:7E:74:26:12"},"node1":{"2g":"94:A6:7E:74:26:21","5g":"94:A6:7E:74:26:22"},"node2":{"2g":"94:A6:7E:74:26:31"}}'

    TO PERFORM INTEROPERABILITY TEST:

        EXAMPLE-1:
        Command Line Interface to run download scenario with desired resources
        python3 lf_interop_throughput.py --mgr 192.168.214.219 --mgr_port 8080  --upstream_port eth1 --test_duration 1m --download 1000000 --traffic_type lf_udp --do_interoperability --device_list 1.10,1.12  # noqa: E501

        EXAMPLE-2:
        Command Line Interface to run bi-directional scenario in Interop web-GUI
        python3 lf_interop_throughput.py --mgr 192.168.214.219 --mgr_port 8080 --security wpa2 --upstream_port eth1 --test_duration 1m --download 1000000 --upload 1000000
        --traffic_type lf_udp --do_interoperability --dowebgui

        EXAMPLE-3:
        Command Line Interface to run the test with precleanup
        python3 lf_interop_throughput.py --mgr 192.168.214.219 --mgr_port 8080  --upstream_port eth1 --test_duration 1m --download 1000000 --traffic_type lf_udp --do_interoperability --precleanup

        EXAMPLE-4:
        Command Line Interface to run the test with postcleanup
        python3 lf_interop_throughput.py --mgr 192.168.214.219 --mgr_port 8080  --upstream_port eth1 --test_duration 1m --download 1000000 --traffic_type lf_udp --do_interoperability --postcleanup

        EXAMPLE-5:
        Command Line Interface to run the test with expected pass/fail value
        python3 lf_interop_throughput.py --mgr 192.168.204.74 --mgr_port 8080 --upstream_port eth1 --test_duration 1m --download 1000000 --traffic_type lf_udp
        --device_list 1.11,1.12,1.360,1.400 --expected_passfail_value 5 --do_interoperability

        EXAMPLE-6:
        Command Line Interface to run the test with expected pass/fail csv for individual device
        python3 lf_interop_throughput.py --mgr 192.168.204.74 --mgr_port 8080 --upstream_port eth1 --test_duration 1m --download 1000000 --traffic_type lf_udp
        --device_list 1.11,1.12,1.360,1.400 --device_csv_name clab.csv --do_interoperability

        EXAMPLE-7:
        Command Line Interface to run download scenario for Real clients with Groups and Profiles
        python3 lf_interop_throughput.py --mgr 192.168.204.74 --mgr_port 8080 --upstream_port eth1 --test_duration 1m --download 100000000 --upload 100000000
        --traffic_type lf_udp --report_timer 1s --device_csv clab.csv --file_name gr204 --group_name g3,g4 --profile_name n1,n1 --do_interoperability

        EXAMPLE-8:
        Command Line Interface to run download scenario for Real clients with device list and config
        python3 lf_interop_throughput.py --mgr 192.168.204.74 --mgr_port 8080 --upstream_port eth1 --test_duration 1m --download 1000000 --traffic_type lf_udp
        --ssid NETGEAR_2G_wpa2 --passwd Password@123 --security wpa2 --config --device_list 1.10,1.11,1.12 --do_interoperability

        EXAMPLE-9:
        Command Line Interface to run the test with individual configuration
        python3 lf_interop_throughput.py --mgr 192.168.204.74 --mgr_port 8080 --upstream_port eth0 --test_duration 30s --traffic_type lf_udp --ssid NETGEAR_2G_wpa2
        --passwd Password@123 --security wpa2 --do_interoperability --device_list 1.15,1.400 --download 10000000 --interoperability_config

        EXAMPLE-10:
        Command Line Interface to run interoperability test with Wi-Fi analysis and background ping
        python3 lf_interop_throughput.py --mgr 192.168.220.125 --mgr_port 8080 --upstream_port eth2 --test_duration 1m --download 2000000000 --traffic_type lf_udp
        --do_interoperability --wifi_analysis --enable_bg_ping

    TO PERFORM TEST WITH IOT:
        EXAMPLE-1:
        Command Line Interface to run the Test along with IOT without device list
        python3 -u lf_interop_throughput.py --mgr 192.168.204.75 --upstream_port eth1 --ssid "" --passwd "" --traffic_type lf_tcp --download 10000000 --upload 0 --test_duration 60
        --packet_size 1500 --load_type wc_per_client_load --precleanup --postcleanup --iot_test --iot_iterations 1 --iot_delay 5 --iot_testname "testname"

        EXAMPLE-2:
        Command Line Interface to run the Test along with IOT with device list
        python3 -u lf_interop_throughput.py --mgr 192.168.204.75 --upstream_port eth1 --ssid "" --passwd "" --traffic_type lf_tcp --download 10000000 --upload 0
        --test_duration 60 --device_list 1.400 --test_name testname --packet_size 1500 --load_type wc_per_client_load --precleanup --postcleanup --iot_test --iot_iterations 1
        --iot_delay 5 --iot_device_list "switch.smart_plug_1_socket_1,switch.smart_plug_2_socket_1" --iot_testname "testname" --iot_increment "1,5"

    SCRIPT_CLASSIFICATION :  Test

    SCRIPT_CATEGORIES:   Performance,  Functional, Report Generation

    NOTES:
    1.Use './lf_interop_throughput.py --help' to see command line usage and options
    2.Please enter the download or upload rate in bps
    3.Inorder to perform intended load please pass 'wc_intended_load' in load_type argument.
    4.Please pass incremental values seperated by commas ',' in incremental_capacity argument
    5.Please enter packet_size in bps.
    6.After passing cli, a list will be displayed on terminal which contains available resources to run test.
    The following sentence will be displayed
    Enter the desired resources to run the test:
    Please enter the port numbers seperated by commas ','.
    Example:
    Enter the desired resources to run the test:1.10,1.11,1.12,1.13,1.202,1.203,1.303

    STATUS: BETA RELEASE

    VERIFIED_ON:
    Working date - 26/07/2024
    Build version - 5.4.8
    kernel version - 6.2.16+

    License: Free to distribute and modify. LANforge systems must be licensed.
    Copyright (C) 2020-2026 Candela Technologies Inc.

"""


import sys
import os
import pandas as pd
import importlib
import logging
import json
import shutil
import base64
import asyncio
import csv
import re
import threading
from collections import OrderedDict
from lf_base_robo import RobotClass
from lf_floor_plan_markers import FloorPlanMarkers
from collections import Counter
logger = logging.getLogger(__name__)

if sys.version_info[0] != 3:
    print("This script requires Python 3")
    exit(1)

if 'py-json' not in sys.path:
    sys.path.append(os.path.join(os.path.abspath('..'), 'py-json'))

import time  # noqa: E402
import argparse  # noqa: E402
from LANforge import LFUtils  # noqa: F401 E402
realm = importlib.import_module("py-json.realm")
Realm = realm.Realm
# from lf_report import lf_report  # noqa: E402
from lf_wifi_msgs import ClientAnalysis  # noqa: E402
# from lf_graph import lf_bar_graph_horizontal, lf_bar_graph  # noqa: E402
# from lf_graph import lf_line_graph  # noqa: E402
from report_v2.lf_report_v2 import lf_report  # noqa: E402
from report_v2.lf_graph_v2 import (lf_bar_graph, lf_bar_graph_horizontal,  # noqa: E402
                                   lf_line_graph, lf_pie_graph)

from datetime import datetime, timedelta  # noqa: E402

DeviceConfig = importlib.import_module("py-scripts.DeviceConfig")
lf_interop_ping = importlib.import_module("py-scripts.lf_interop_ping")
lf_logger_config = importlib.import_module("py-scripts.lf_logger_config")

iot_scripts_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../local/interop-webGUI/IoT/scripts/"))
if os.path.exists(iot_scripts_path):
    sys.path.insert(0, iot_scripts_path)
    from test_automation import Automation  # noqa: E402


_last_appended_rows = {}


def append_latest_row(dataframe, csv_path):
    """Append a new last row once, without rewriting the CSV."""
    if dataframe.empty:
        return

    latest_row = dataframe.tail(1)
    row_signature = latest_row.to_csv(index=False, header=False)
    csv_path = os.path.abspath(csv_path)
    if _last_appended_rows.get(csv_path) == row_signature:
        return

    write_header = not os.path.exists(csv_path) or os.path.getsize(csv_path) == 0
    latest_row.to_csv(csv_path, mode='a', header=write_header, index=False)
    _last_appended_rows[csv_path] = row_signature


class Throughput(Realm):
    def __init__(self,
                 tos,
                 ssid=None,
                 security=None,
                 password=None,
                 name_prefix=None,
                 upstream=None,
                 num_stations=10,
                 host="localhost",
                 port=8080,
                 test_name=None,
                 device_list=None,
                 result_dir=None,
                 ap_name="",
                 traffic_type=None,
                 incremental_capacity=None,
                 incremental=False,
                 # packet_size=None,
                 report_timer="2m",
                 direction="",
                 side_a_min_rate=0, side_a_max_rate=0,
                 side_b_min_rate=56, side_b_max_rate=0,
                 side_a_min_pdu=-1, side_b_min_pdu=-1,
                 number_template="00000",
                 test_duration="2m",
                 use_ht160=False,
                 load_type=None,
                 _debug_on=False,
                 dowebgui=False,
                 precleanup=False,
                 do_interoperability=False,
                 get_live_view=False,
                 total_floors=0,
                 interoperability_config=False,
                 ip="localhost",
                 csv_direction='',
                 device_csv_name=None,
                 expected_passfail_value=None,
                 file_name=None, group_name=None, profile_name=None,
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
                 wait_time=60,
                 config=False,
                 user_list=None, real_client_list=None, real_client_list1=None, hw_list=None, laptop_list=None, android_list=None, mac_list=None, windows_list=None, linux_list=None,
                 total_resources_list=None, working_resources_list=None, hostname_list=None, username_list=None, eid_list=None,
                 devices_available=None, input_devices_list=None, mac_id1_list=None, mac_id_list=None, overall_avg_rssi=None,
                 coordinate_list=None, rotation_enabled=None, robo_ip=None, angle_list=None, do_bandsteering=False, do_roaming=False, total_cycles=1, bssids=None,
                 roaming_bssids=None, duration_to_skip=None, measurement_mode="per_point", robo_coordinates_json=None,
                 per_client_graphs=False):
        super().__init__(lfclient_host=host,
                         lfclient_port=port)
        self.ssid_list = []
        self.signal_list = []
        self.channel_list = []
        self.mode_list = []
        self.link_speed_list = []
        self.background_run = None
        self.stop_test = False
        self.upstream = upstream
        self.host = host
        self.port = port
        self.test_name = test_name
        self.device_list = device_list if device_list is not None else []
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
        self.incremental_capacity = incremental_capacity
        self.load_type = load_type
        self.debug = _debug_on
        self.name_prefix = name_prefix
        self.test_duration = test_duration
        self.report_timer = report_timer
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
        self.cx_profile.side_a_min_pdu = side_a_min_pdu
        self.cx_profile.side_b_min_pdu = side_b_min_pdu
        self.hw_list = hw_list if hw_list is not None else []
        self.laptop_list = laptop_list if laptop_list is not None else []
        self.android_list = android_list if android_list is not None else []
        self.mac_list = mac_list if mac_list is not None else []
        self.windows_list = windows_list if windows_list is not None else []
        self.linux_list = linux_list if linux_list is not None else []
        self.total_resources_list = total_resources_list if total_resources_list is not None else []
        self.working_resources_list = working_resources_list if working_resources_list is not None else []
        self.hostname_list = hostname_list if hostname_list is not None else []
        self.username_list = username_list if username_list is not None else []
        self.eid_list = eid_list if eid_list is not None else []
        self.devices_available = devices_available if devices_available is not None else []
        self.input_devices_list = input_devices_list if input_devices_list is not None else []
        self.real_client_list = real_client_list if real_client_list is not None else []
        self.real_client_list1 = real_client_list1 if real_client_list1 is not None else []
        self.user_list = user_list if user_list is not None else []
        self.mac_id_list = mac_id_list if mac_id_list is not None else []
        self.mac_id1_list = mac_id1_list if mac_id1_list is not None else []
        self.overall_avg_rssi = overall_avg_rssi if overall_avg_rssi is not None else []
        self.dowebgui = dowebgui
        self.do_interoperability = do_interoperability
        self.get_live_view = get_live_view
        self.total_floors = total_floors
        self.ip = ip
        self.device_found = False
        self.gave_incremental = False
        self.incremental = incremental
        self.precleanup = precleanup
        self.csv_direction = csv_direction
        self.expected_passfail_value = expected_passfail_value
        self.device_csv_name = device_csv_name
        self.file_name = file_name
        self.group_name = group_name
        self.profile_name = profile_name
        # for advanced config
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
        self.wait_time = wait_time
        self.config = config
        self.configdevices = {}
        self.group_device_map = {}
        self.config_dict = {}
        self.configured_devices_check = {}
        self.interoperability_config = interoperability_config
        self.do_bandsteering = do_bandsteering
        self.do_roaming = do_roaming
        self.per_client_graphs = per_client_graphs
        self.robo_coordinates = FloorPlanMarkers(robo_coordinates_json, selected_coordinates=coordinate_list)
        # measurement mode: 'per_point' stops and measures at each point, 'continuous' keeps traffic running while the robot moves.
        # Band steering and roaming always move continuously; do_bandsteering/do_roaming only add their own tracking report.
        self.is_continuous_run = do_bandsteering or do_roaming or measurement_mode == "continuous"
        self.total_cycles = total_cycles
        self.bssids = bssids if bssids else []
        # {node: {band: bssid}}, e.g. {"root": {"2g": "AA:..", "5g": "BB:.."}, "node1": {"2g": "CC:.."}}
        self.roaming_bssids = roaming_bssids if roaming_bssids else {}
        # bssid -> node, used to tell which AP/node a client is currently on
        self.bssid_to_node = {
            bssid.strip().lower(): node
            for node, bands in self.roaming_bssids.items()
            for bssid in bands.values()
        }
        # bssid -> band (e.g. "2g", "5g", "6g"), from the same --bssids mapping
        self.bssid_to_band = {
            bssid.strip().lower(): band
            for bands in self.roaming_bssids.values()
            for band, bssid in bands.items()
        }
        # Keep monitoring output stable when a client disconnects or temporarily disappears
        # from LANforge.  Reports still retain one row per configured client.
        # Track CX availability and state changes across monitoring iterations.
        self.missing_cx_logged = set()
        self.cx_missing_until_running = set()
        self.all_devices_stopped = False
        self.missing_signal_logged = set()
        self.last_cx_status = {}
        self.cx_has_run = set()
        self.device_issue_log = []
        self.actual_monitoring_duration_seconds = 0
        self.monitoring_started_with_available_cx = False
        self.stopped_by_user = False
        self.pre_monitoring_missing_logged = False
        self.last_monitor_url = None
        self.last_monitor_present_keys = []
        self.current_iteration_cxs = []
        self.monitor_start_time = None
        self.background_ping = None
        # Variables related to Robo
        self.robo_ip = robo_ip
        self.angle_list = angle_list if angle_list else [0]
        if self.robo_ip:
            self.robot = RobotClass(robo_ip=self.robo_ip, angle_list=self.angle_list)
            self.rotation_enabled = rotation_enabled
            self.coordinate_list = coordinate_list if coordinate_list else [0]
            self.current_coordinate = None
            self.current_angle = None
            self.charge_point_name = None
            self.coordinates_completed = []
            # One (coordinate, cycle) tuple per point actually visited, so a
            # multi-cycle run can report every visit instead of just the last.
            self.coordinate_visits = []
            # Points whose measurement ran to the end (not cut short by Stop) - matches the
            # webGUI's own "point finished" rule, which decides whether it captures a heatmap.
            self.coordinates_finished = []
            self.current_cycle = 1
            self.cycle_log = []
            self.battery_log = {}
            self.robot.time_to_reach = int(duration_to_skip) * 60
            self.robot.coordinate_list = self.coordinate_list
            self.robot.total_cycles = self.total_cycles

    def record_device_issue(self, device, issue, api_response=""):
        """Append a timestamped device/issue entry, later written out as clients_issue.csv."""
        if isinstance(api_response, (dict, list, tuple)):
            api_response = json.dumps(api_response, sort_keys=True, default=str)
        self.device_issue_log.append({
            "Time": datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            "Device": device,
            "Issue": issue,
            "API Response": api_response,
        })

    def should_stop_for_missing_cx(self, active_cxs=None, timeout=40, poll_interval=5):
        """Return True when every CX active in this iteration fails to recover."""
        if self.stop_test:
            logger.info("Stop already requested; skipping missing-CX recovery wait.")
            return True
        active_cxs = set(active_cxs or self.current_iteration_cxs)
        if not active_cxs:
            return False
        if not active_cxs.issubset(self.missing_cx_logged):
            return False
        logger.warning("All CXs active in the current iteration are missing from monitoring data.")
        if not self.wait_for_any_cx_recovery(active_cxs, timeout, poll_interval):
            logger.error("No active CX recovered after the retry window; skipping the current iteration.")
            if self.is_continuous_run:
                self.stop_test = True
                self.all_devices_stopped = True
                if self.robo_ip:
                    self.robot.update_nav_data_for_all_cxs_stopped()
            return True
        return self.stop_test

    def wait_for_any_cx_recovery(self, active_cxs, timeout=40, poll_interval=5):
        """Wait briefly for a CX to recover, while honoring WebUI stop requests."""
        active_cxs = set(active_cxs)
        wait_start = datetime.now()
        while (datetime.now() - wait_start).total_seconds() < timeout:
            time.sleep(poll_interval)
            if self.dowebgui:
                running_file = os.path.join(
                    self.result_dir, "../../Running_instances/{}_{}_running.json".format(self.ip, self.test_name))
                try:
                    with open(running_file, 'r') as file:
                        if json.load(file).get("status") != "Running":
                            logger.info("Test was stopped by the user during the CX recovery wait.")
                            self.stop_test = True
                            self.stopped_by_user = True
                            return True
                except (FileNotFoundError, json.JSONDecodeError) as error:
                    logger.warning("Unable to read WebUI test status during CX recovery: %s", error)
            self.get_layer3_endp_data(active_cxs)
            elapsed = (datetime.now() - wait_start).total_seconds()
            if not active_cxs.issubset(self.missing_cx_logged):
                logger.info("Device(s) responded again after {:.0f}s, resuming.".format(elapsed))
                return True
            logger.warning("Still no devices responding after {:.0f}s, retrying...".format(elapsed))
        return False

    def format_monitoring_duration(self):
        """Render self.actual_monitoring_duration_seconds as an 'Xm Ys' string for logging."""
        total_seconds = int(self.actual_monitoring_duration_seconds)
        minutes, seconds = divmod(total_seconds, 60)
        return "{}m {}s".format(minutes, seconds)

    def ensure_monitoring_data_collected(self):
        """Require monitoring data unless the user explicitly stopped the test."""
        if not self.monitoring_started_with_available_cx and not self.stopped_by_user:
            raise RuntimeError("All active CXs were missing in every iteration; no monitoring data was collected.")

    def precheck_all_created_cx_endpoints(self, timeout=40, poll_interval=5):
        """Require at least one created CX endpoint before starting iterations."""
        # Validate global endpoint availability independently of CX run state.
        all_created_cxs = set(self.cx_profile.created_cx.keys())
        if not all_created_cxs:
            raise RuntimeError("No CXs were created; monitoring cannot start.")
        self.get_layer3_endp_data(all_created_cxs)
        if not all_created_cxs.issubset(self.missing_cx_logged):
            return True
        logger.warning("All created CX endpoints are missing before monitoring; retrying before starting iterations.")
        if self.wait_for_any_cx_recovery(all_created_cxs, timeout, poll_interval):
            return not self.stop_test
        raise RuntimeError(
            "All {} created CX(s) are missing before monitoring; no endpoint was available after retries.".format(
                len(all_created_cxs)))

    def append_stopped_monitor_row(self, dataframe, iteration, incremental_capacity_list, overall_start_time):
        """Append a final Stopped row when WebUI stops during endpoint retries."""
        if (not dataframe.empty and 'status' in dataframe.columns and
                dataframe.iloc[-1].get('status') == 'Stopped'):
            return dataframe
        timestamp = datetime.now().strftime("%d/%m %I:%M:%S %p")
        row = {column: 0 for column in dataframe.columns}
        row.update({'Iteration': iteration + 1, 'TIMESTAMP': timestamp,
                    'Start_time': overall_start_time.strftime("%d/%m %I:%M:%S %p"),
                    'End_time': timestamp, 'Remaining_Time': 0,
                    'Incremental_list': ', '.join(str(n) for n in incremental_capacity_list),
                    'status': 'Stopped'})
        if 'Angle' in dataframe.columns:
            row['Angle'] = self.current_angle if self.current_angle is not None else 0
        dataframe.loc[len(dataframe)] = [row[column] for column in dataframe.columns]
        if self.dowebgui:
            runtime_csv = 'overall_throughput.csv' if self.group_name else 'throughput_data.csv'
            if self.robo_ip and self.current_coordinate is not None:
                runtime_csv = '{}_{}'.format(self.current_coordinate, runtime_csv)
            dataframe.to_csv(os.path.join(self.result_dir, runtime_csv), index=False)
        return dataframe

    def perform_robo(self, args, clients_to_run):
        """
        Execute robot-assisted throughput testing across multiple coordinates and angles.

        The robot navigates to each configured coordinate, monitors battery status,
        optionally performs angle-based rotation,on selected clients and generates
        final performance reports.

        Args:
            args (Namespace): Parsed command-line arguments
            clients_to_run (list): List of client identifiers used for throughput testing.

        Returns:
            None
        """
        if args.dowebgui and args.coordinate is not None:
            base_dir = os.path.dirname(os.path.dirname(args.result_dir))
            nav_data = os.path.join(base_dir, 'nav_data.json')  # To generate nav_data.json in webgui folder
            with open(nav_data, "w") as file:
                json.dump({}, file)
            self.robot.nav_data_path = nav_data
            self.robot.runtime_dir = args.result_dir
            self.robot.ip = args.mgr
            self.robot.testname = args.test_name
        iterations_before_test_stopped_by_user = []
        test_stopped_by_user = False

        if not self.precheck_all_created_cx_endpoints():
            self.stop()
            return

        # continuous robot run (band steering or measurement mode 'continuous'): traffic runs while the robot moves
        if self.is_continuous_run:
            # checking the battery status of robot before moving to a point
            self.robot.wait_for_battery()
            self.robot.total_cycles = self.total_cycles
            self.robot.coordinate_list = self.coordinate_list

            # Fetch coordinates list based on cycles
            coordinate_list_with_robo = self.robot.get_coordinates_list()
            if (len(coordinate_list_with_robo) == 0):
                logger.info("Test aborted")
                exit(1)
            self.robot.do_bandsteering = True
            is_device_configured = True
            columns = []
            to_run_cxs, to_run_cxs_len, created_cx_lists_keys, incremental_capacity_list = self.get_incremental_capacity_list()
            if self.load_type == "wc_intended_load":
                # Perform intended load for the current iteration
                self.perform_intended_load(0, incremental_capacity_list)

            for client in clients_to_run:
                columns.extend([
                    f'Download{client}', f'Upload{client}',
                    f'Rx % Drop {client}', f'Tx % Drop{client}',
                    f'Average RTT {client}', f'RSSI {client}',
                    f'Tx-Rate {client}', f'Rx-Rate {client}', f'BSSID {client}', f'Channel {client}'
                ])

            columns.extend([
                'Overall Download', 'Overall Upload',
                'Overall Rx % Drop', 'Overall Tx % Drop',
                'Iteration', 'TIMESTAMP', 'Start_time',
                'End_time', 'Remaining_Time',
                'Incremental_list', 'status', 'Robot X', 'Robot Y', 'From Coordinate', 'To Coordinate'
            ])

            individual_df = pd.DataFrame(columns=columns)
            device_names = []
            # start cx
            for cx in to_run_cxs:
                self.start_specific(cx)
                device_names = created_cx_lists_keys[:to_run_cxs_len[-1][-1]]

            if args.enable_bg_ping:
                self.background_ping = lf_interop_ping.Ping(host=args.mgr, port=args.mgr_port, target=args.bg_ping_target or args.upstream_port, interval=args.bg_ping_interval,
                                                            sta_list=[], real=True, virtual=False, duration=0)
                if not self.background_ping.start_background_ping(self.input_devices_list):
                    self.background_ping = None

            overall_start_time = datetime.now()
            overall_end_time = overall_start_time + timedelta(seconds=int(args.test_duration) * len(incremental_capacity_list))
            curr_cycle = 1
            cycle_start_time = datetime.now()
            cycle_just_closed = False
            logger.info("Starting cycle {} of {}".format(curr_cycle, self.total_cycles))
            # Iterate through all the points and monitoring throughput,bandsteering stats and as well as robot position
            for coord_index, coord in enumerate(coordinate_list_with_robo):
                cycle_just_closed = False
                if self.stop_test:
                    logger.info("Stopping continuous robot run because all CXs are missing or the test was stopped.")
                    break
                pause, stopped = self.robot.wait_for_battery(lambda: self.monitor(
                    0,
                    individual_df,
                    device_names,
                    incremental_capacity_list,
                    overall_start_time,
                    overall_end_time,
                    is_device_configured
                )
                )
                if self.stop_test or stopped:
                    break

                matched, abort, all_dataframes = self.robot.move_to_coordinate(
                    coord,
                    monitor_function=lambda: self.monitor(
                        0,
                        individual_df,
                        device_names,
                        incremental_capacity_list,
                        overall_start_time,
                        overall_end_time,
                        is_device_configured
                    )
                )
                if abort or self.stop_test:
                    break

                if coord == self.coordinate_list[0] and coord_index > 0:
                    cycle_end_time = datetime.now()
                    self.cycle_log.append((curr_cycle, cycle_start_time, cycle_end_time))
                    logger.info("Completed cycle {} of {}".format(curr_cycle, self.total_cycles))
                    curr_cycle += 1
                    cycle_start_time = cycle_end_time
                    cycle_just_closed = True
                    if curr_cycle > int(self.total_cycles):
                        logger.info("Completed all {} cycles".format(self.total_cycles))
                    else:
                        logger.info("Starting cycle {} of {}".format(curr_cycle, self.total_cycles))

                if not matched:
                    continue
            if curr_cycle <= int(self.total_cycles) and not cycle_just_closed:
                self.cycle_log.append((curr_cycle, cycle_start_time, datetime.now()))
            # Generate the report only when monitoring collected rows.
            collected_dataframes = [df for df in all_dataframes if isinstance(df, pd.DataFrame)]
            if not collected_dataframes or all(df.empty for df in collected_dataframes):
                if self.background_ping:
                    self.background_ping.stop_background_ping()
                self.stop()
                if args.postcleanup:
                    self.cleanup()
                raise RuntimeError("All active CXs were missing; no continuous robot run monitoring data was collected.")
            all_dataframes = pd.concat(collected_dataframes, ignore_index=True)
            last_idx = all_dataframes.index[-1]

            all_dataframes.loc[last_idx, "status"] = "Stopped"

            last_row_df = all_dataframes.loc[[last_idx]]
            if self.dowebgui:
                last_row_df.to_csv(f"{args.result_dir}/throughput_data.csv", mode="a", header=False, index=False)
            if self.background_ping:
                self.background_ping.stop_background_ping()
            self.stop()
            if args.postcleanup:
                self.cleanup()
            self.ensure_monitoring_data_collected()
            iterations_before_test_stopped_by_user.append(0)
            self.stop_wifi_analysis()
            self.generate_report(list(set(iterations_before_test_stopped_by_user)), incremental_capacity_list, data=all_dataframes, data1=to_run_cxs_len, report_path=self.result_dir)
            if self.background_ping:
                self.background_ping.cleanup()
            if self.dowebgui:
                # copying to home directory i.e home/user_name
                self.copy_reports_to_home_dir()
            exit(1)

        # 0/negative would skip every visit and leave the report inputs unset - run at least one cycle
        total_cycles = max(1, int(self.total_cycles)) if self.total_cycles else 1
        points_per_cycle = len(self.coordinate_list)
        for visit_index, coord in enumerate(self.coordinate_list * total_cycles):
            self.current_cycle = (visit_index // points_per_cycle) + 1
            self.robot.current_cycle = self.current_cycle
            if total_cycles > 1 and visit_index % points_per_cycle == 0:
                logger.info("Starting cycle {} of {}".format(self.current_cycle, total_cycles))
            if self.stop_test:
                logger.info("Stopping robot run because all CXs are missing or the test was stopped.")
                break
            # checking the battery status of robot before moving to a point
            pause_coord, test_stopped_by_user = self.robot.wait_for_battery()
            if test_stopped_by_user:
                break

            # move the robot to specified coordinate and tracking the current coordinate and set of coordinates completed
            matched, abort = self.robot.move_to_coordinate(coord)
            if matched:
                self.current_coordinate = coord
                if coord not in self.coordinates_completed:
                    self.coordinates_completed.append(coord)
                self.coordinate_visits.append((coord, self.current_cycle))
                if total_cycles > 1:
                    logger.info("Reached the point {} (cycle {} of {})".format(coord, self.current_cycle, total_cycles))
                else:
                    logger.info("Reached the point {}".format(coord))
            if abort:
                break
            # To skip a point if there is an obstacle
            if not matched:
                continue
            individual_dataframe_column = []

            to_run_cxs, to_run_cxs_len, created_cx_lists_keys, incremental_capacity_list = self.get_incremental_capacity_list()

            for i in range(len(clients_to_run)):

                # Extend individual_dataframe_column with dynamically generated column names
                individual_dataframe_column.extend([f'Download{clients_to_run[i]}', f'Upload{clients_to_run[i]}', f'Rx % Drop  {clients_to_run[i]}',
                                                    f'Tx % Drop{clients_to_run[i]}', f'Average RTT {clients_to_run[i]}', f'RSSI {clients_to_run[i]}',
                                                    f'Tx-Rate {clients_to_run[i]} ', f'Rx-Rate {clients_to_run[i]}'])

            if self.rotation_enabled:

                individual_dataframe_column.extend(['Overall Download', 'Overall Upload', 'Overall Rx % Drop ', 'Overall Tx % Drop', 'Iteration',
                                                    'TIMESTAMP', 'Start_time', 'End_time', 'Remaining_Time', 'Incremental_list', 'Angle', 'status'])

            else:
                individual_dataframe_column.extend(['Overall Download', 'Overall Upload', 'Overall Rx % Drop ', 'Overall Tx % Drop', 'Iteration',
                                                    'TIMESTAMP', 'Start_time', 'End_time', 'Remaining_Time', 'Incremental_list', 'status'])
            individual_df = pd.DataFrame(columns=individual_dataframe_column)

            # Multi-cycle: wipe the previous cycle's rows from the per-coordinate CSV the webGUI polls, the moment we arrive
            # before CX setup. Its last row still reads status 'Stopped' from the prior visit, so without this
            # the webGUI charts that stale data and marks this visit finished before it has run.
            if total_cycles > 1 and self.dowebgui and not self.group_name and self.result_dir:
                individual_df.to_csv('{}/{}_throughput_data.csv'.format(self.result_dir, coord), index=False)
                individual_df.to_csv('{}_throughput_data.csv'.format(coord), index=False)

            overall_start_time = datetime.now()
            overall_end_time = overall_start_time + timedelta(seconds=int(args.test_duration) * len(incremental_capacity_list))

            for i in range(len(to_run_cxs)):
                is_device_configured = True
                if args.do_interoperability:
                    # To get resource of device under test in interoperability
                    device_to_run_resource = self.extract_digits_until_alpha(to_run_cxs[i][0])

                # Check the load type specified by the user
                if args.load_type == "wc_intended_load":
                    # Perform intended load for the current iteration
                    self.perform_intended_load(i, incremental_capacity_list)
                    if i != 0:

                        # Stop throughput testing if not the first iteration
                        self.stop()

                    # Start specific connections for the current iteration
                    self.start_specific(created_cx_lists_keys[:incremental_capacity_list[i]])
                else:
                    if args.do_interoperability and i != 0:
                        self.stop_specific(to_run_cxs[i - 1])
                        time.sleep(5)
                    elif not args.do_interoperability and i != 0:
                        # Reset the previous cumulative CX set before the next capacity.
                        self.stop_specific(created_cx_lists_keys[:incremental_capacity_list[i - 1]])
                    if args.interoperability_config:
                        if args.do_interoperability and i == 0:
                            # To disconnect all the selected devices at the starting selected
                            self.disconnect_all_devices()
                        if args.do_interoperability and "iOS" not in to_run_cxs[i][0]:
                            logger.info("Configuring device of resource{}".format(to_run_cxs[i][0]))
                            # To configure device which is under test
                            is_device_configured = self.configure_specific([device_to_run_resource])
                    if is_device_configured:
                        # Start cumulative CXs for capacity tests or isolated CXs for interoperability.
                        if args.do_interoperability:
                            self.start_specific(to_run_cxs[i])
                        else:
                            self.start_specific(created_cx_lists_keys[:incremental_capacity_list[i]])

                if args.enable_bg_ping and i == 0:
                    self.background_ping = lf_interop_ping.Ping(host=args.mgr, port=args.mgr_port, target=args.bg_ping_target or args.upstream_port, interval=args.bg_ping_interval,
                                                                sta_list=[], real=True, virtual=False, duration=0)
                    if not self.background_ping.start_background_ping(self.input_devices_list):
                        self.background_ping = None

                # Determine device names based on the current iteration
                if args.do_interoperability and args.load_type != "wc_intended_load":
                    device_names = list(to_run_cxs[i])
                else:
                    device_names = created_cx_lists_keys[:to_run_cxs_len[i][-1]]

                # Monitor throughput and capture all dataframes and test stop status
                all_dataframes, test_stopped_by_user = self.monitor_for_robo(i, individual_df, device_names, incremental_capacity_list, overall_start_time, overall_end_time, is_device_configured)
                if args.do_interoperability and "iOS" not in to_run_cxs[i][0] and args.interoperability_config:
                    # Disconnecting device after running the test
                    self.disconnect_all_devices([device_to_run_resource])
                # Check if the test was stopped by the user
                if test_stopped_by_user is False:

                    # Append current iteration index to iterations_before_test_stopped_by_user
                    iterations_before_test_stopped_by_user.append(i)
                else:

                    # Append current iteration index to iterations_before_test_stopped_by_user
                    iterations_before_test_stopped_by_user.append(i)
                    break

            # Stop the whole robot run on a user stop or an unrecoverable CX loss.
            if test_stopped_by_user:
                break
            if coord not in self.coordinates_finished:
                self.coordinates_finished.append(coord)

            # Beyond the first cycle, a later revisit to this same coordinate overwrites {coord}_throughput_data.csv
            # before generate_report_robo reads it, so preserve this visit's data under a cycle-tagged name.
            if total_cycles > 1:
                visit_csv = '{}_throughput_data.csv'.format(self.current_coordinate)
                if os.path.exists(visit_csv):
                    shutil.copyfile(visit_csv, 'coordinate_{}_cycle_{}_throughput_data.csv'.format(self.current_coordinate, self.current_cycle))
            self.stop()
        if self.background_ping:
            self.background_ping.stop_background_ping()
        if args.postcleanup:
            self.cleanup()

        self.ensure_monitoring_data_collected()

        # Mark nav_data.json as completed for the Web UI.
        if args.dowebgui:
            with open(nav_data, 'r') as x:
                navdata = json.load(x)
                navdata['status'] = ''
                navdata['Canbee_location'] = ''
                navdata['Canbee_angle'] = ''
                navdata['Test_status'] = 'Completed'
                # Last cycle the robot actually reached a point in - the loop bumps current_cycle before its stop checks,
                # so a stop at a cycle boundary must not report the cycle that never started.
                navdata['current_cycle'] = self.coordinate_visits[-1][1] if self.coordinate_visits else 1
                navdata['total_cycles'] = total_cycles
            with open(nav_data, 'w') as x:
                json.dump(navdata, x, indent=4)
        # Test_status=Completed above only means "measurements done" - the webGUI still has to
        # upload the final heatmap screenshots. report_generated tells the webGUI when the report is actually on disk.
        report_generated = False
        try:
            self.generate_report_robo(list(set(iterations_before_test_stopped_by_user)), incremental_capacity_list, data=all_dataframes, data1=to_run_cxs_len, report_path=self.result_dir)
            if self.dowebgui:
                # copying to home directory i.e home/user_name
                self.copy_reports_to_home_dir()
            report_generated = True
        finally:
            if args.dowebgui:
                with open(nav_data, 'r') as x:
                    navdata = json.load(x)
                navdata['report_generated'] = report_generated
                with open(nav_data, 'w') as x:
                    json.dump(navdata, x, indent=4)
        if self.background_ping:
            self.background_ping.cleanup()

    def os_type(self):
        """
        Determines OS type of selected devices.

        """
        response = self.json_get("/resource/all")
        if "resources" not in response.keys():
            logger.error("There are no real devices.")
            exit(1)

        for key, value in response.items():
            if key == "resources":
                for element in value:
                    for _, b in element.items():
                        if "Apple" in b['hw version']:
                            if b['kernel'] == '':
                                self.hw_list.append('iOS')
                            else:
                                self.hw_list.append(b['hw version'])
                        else:
                            self.hw_list.append(b['hw version'])
        # print(self.hw_list)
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

    def disconnect_all_devices(self, devices_to_disconnect=None):
        """
        Disconnects either all devices or a specific list of devices from Wi-Fi networks.
        """
        obj = DeviceConfig.DeviceConfig(lanforge_ip=self.host, file_name=self.file_name, wait_time=self.wait_time)
        # all_devices = obj.get_all_devices()
        # GET ANDROIDS FROM DEVICE LIST
        adb_obj = DeviceConfig.ADB_DEVICES(lanforge_ip=self.host)

        async def do_disconnect():
            all_devices = obj.get_all_devices()
            # TO DISCONNECT ALL DEVICES
            if devices_to_disconnect is None:
                android_resources = [d for d in all_devices if d.get('os') == 'Android' and d.get('eid') in self.device_list]
                if len(android_resources) > 0:
                    # TO STOP APP FOR ALL DEVICES FOR ANDROIDS
                    await adb_obj.stop_app(port_list=android_resources)
                # TO FORGET ALL NETWORKS FOR ALL OS TYPES
                await obj.connectivity(device_list=self.device_list, wifi_config=self.config_dict, disconnect=True)
                if len(android_resources) > 0:
                    adb_obj.set_wifi_state(port_list=android_resources, state='disable')

            # TO DISCONNECT SPECIFIC DEVICES
            else:
                android_resources = [d for d in all_devices if d.get('os') == 'Android' and d.get('eid') in devices_to_disconnect]
                if len(android_resources) > 0:
                    # To disable stop app for androids
                    await adb_obj.stop_app(port_list=android_resources)
                await obj.connectivity(device_list=devices_to_disconnect, wifi_config=self.config_dict, disconnect=True)
                if len(android_resources) > 0:
                    # To disable wifi for androids
                    adb_obj.set_wifi_state(port_list=android_resources, state='disable')

        asyncio.run(do_disconnect())

    def configure_specific(self, device_to_configure_list):
        """
        Configure specific devices using the provided list of device IDs or names.
        """
        obj = DeviceConfig.DeviceConfig(lanforge_ip=self.host, file_name=self.file_name, wait_time=self.wait_time)
        all_devices = obj.get_all_devices()
        android_resources = [d for d in all_devices if (d.get('os') == 'Android') and d.get('eid') in device_to_configure_list]
        laptop_resources = [d for d in all_devices if (d.get('os') != 'Android') and '1.' + d.get('resource') in device_to_configure_list]
        devices_connected = asyncio.run(obj.connectivity(device_list=device_to_configure_list, wifi_config=self.config_dict))
        if len(devices_connected) > 0:
            if android_resources:
                self.configured_devices_check[android_resources[0]['user-name']] = True
            elif laptop_resources:
                self.configured_devices_check[laptop_resources[0]['hostname']] = True
            return True
        else:
            if android_resources:
                self.configured_devices_check[android_resources[0]['user-name']] = False
            elif laptop_resources:
                self.configured_devices_check[laptop_resources[0]['hostname']] = False
            return False

    def extract_digits_until_alpha(self, s):
        """
        Extracts digits (including decimals) from the start of a string until the first alphabet.
        """
        match = re.match(r'^[\d.]+', s)
        return match.group() if match else ''

    def phantom_check(self):
        """
        Checks for non-phantom resources and ports, categorizes them, and prepares a list of available devices for testing.

        """
        port_eid_list, same_eid_list, original_port_list = [], [], []
        interop_response = self.json_get("/adb")
        obj = DeviceConfig.DeviceConfig(lanforge_ip=self.host, file_name=self.file_name, wait_time=self.wait_time)
        upstream_port_ip = self.change_port_to_ip(self.upstream)
        config_devices = {}
        self.config_dict = {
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
            'server_ip': upstream_port_ip
        }
        # When groups and profiles specified for configuration
        if self.group_name and self.file_name and self.device_list == [] and self.profile_name:
            selected_groups = self.group_name.split(',')
            selected_profiles = self.profile_name.split(',')
            for i in range(len(selected_groups)):
                config_devices[selected_groups[i]] = selected_profiles[i]
            self.configdevices = config_devices
            obj.initiate_group()
            self.group_device_map = obj.get_groups_devices(data=selected_groups, groupdevmap=True)
            # Configuration of group of devices for the corresponding profiles
            self.device_list = asyncio.run(obj.connectivity(config_devices, upstream=upstream_port_ip))
        # Configuration of devices with SSID,Password and Security when device list is specified
        elif self.device_list != []:

            all_devices = obj.get_all_devices()

            self.device_list = self.device_list.split(',')
            if self.config:
                self.device_list = asyncio.run(obj.connectivity(device_list=self.device_list, wifi_config=self.config_dict))
        # Configuration of devices with SSID , Password and Security when the device list is not specified
        elif self.device_list == [] and self.config:
            all_devices = obj.get_all_devices()
            device_list = []
            for device in all_devices:
                if device["type"] == 'laptop':
                    device_list.append(device["shelf"] + '.' + device["resource"] + " " + device["hostname"])
                else:
                    device_list.append(device["shelf"] + '.' + device["resource"] + " " + device["serial"])
            logger.info("AVAILABLE RESOURCES {}".format(device_list))
            self.device_list = input("Select the desired resources to run the test:").split(',')
            if self.config:
                self.device_list = asyncio.run(obj.connectivity(device_list=self.device_list, wifi_config=self.config_dict))

        # Retrieve all resources from the LANforge
        response = self.json_get("/resource/all")

        if "resources" not in response.keys():
            logger.error("There are no real devices.")
            raise RuntimeError("'resources' key not found in /resource/all response; no real devices available. Response: {}".format(response))

        # Iterate over the response to categorize resources
        for key, value in response.items():
            if key == "resources":
                for element in value:
                    for (_, b) in element.items():

                        # Check if the resource is not phantom
                        if b['phantom'] is False:
                            self.working_resources_list.append(b["hw version"])

                            # Categorize based on hw version (type of device)
                            if "Win" in b['hw version']:
                                self.eid_list.append(b['eid'])
                                self.windows_list.append(b['hw version'])
                                self.devices_available.append(b['eid'] + " " + 'Win' + " " + b['hostname'])
                            elif "Linux" in b['hw version']:
                                if 'ct' not in b['hostname']:
                                    if 'lf' not in b['hostname']:
                                        self.eid_list.append(b['eid'])
                                        self.linux_list.append(b['hw version'])
                                        self.devices_available.append(b['eid'] + " " + 'Lin' + " " + b['hostname'])
                            elif "Apple" in b['hw version']:
                                if b['kernel'] == '':
                                    self.eid_list.append(b['eid'])
                                    self.mac_list.append(b['hw version'])
                                    if "devices" in interop_response.keys():
                                        interop_devices = interop_response['devices']
                                        # Extract usernames of devices that match the current eid
                                        if len([v['user-name'] for d in interop_devices for k, v in d.items() if v.get('resource-id') == b['eid']]) == 0:
                                            self.devices_available.append(b['eid'] + " " + 'iOS' + " " + b['hostname'])
                                        # If username is found
                                        else:
                                            ios_username = [v['user-name'] for d in interop_devices for k, v in d.items() if v.get('resource-id') == b['eid']][0]
                                            self.devices_available.append(b['eid'] + " " + 'iOS' + " " + ios_username)
                                    else:
                                        self.devices_available.append(b['eid'] + " " + 'iOS' + " " + b['hostname'])
                                else:
                                    self.eid_list.append(b['eid'])
                                    self.mac_list.append(b['hw version'])
                                    # self.hostname_list.append(b['eid']+ " " +b['hostname'])
                                    self.devices_available.append(b['eid'] + " " + 'Mac' + " " + b['hostname'])
                            else:
                                self.eid_list.append(b['eid'])
                                self.android_list.append(b['hw version'])
                                self.devices_available.append(b['eid'] + " " + 'android' + " " + b['user'])

        # Retrieve all ports from the endpoint
        response_port = self.json_get("/port/all")
        if "interfaces" not in response_port.keys():
            logger.error("Error: 'interfaces' key not found in port data")
            raise RuntimeError("'interfaces' key not found in /port/all response; no port data available. Response: {}".format(response_port))

        # mac_id1_list=[]

        # Iterate over port information to filter and categorize ports
        for interface in response_port['interfaces']:
            for port, port_data in interface.items():

                # Select valid Wi-Fi ports: must be non-phantom, parent dev 'wiphy0', alias not 'p2p0';
                # include down ports only when interoperability_config is enabled
                if (not port_data['phantom'] and ((not self.interoperability_config and not port_data['down']) or (
                        self.interoperability_config)) and port_data['parent dev'] == "wiphy0" and port_data['alias'] != 'p2p0'):
                    # Check if the port's parent device matches with an eid in the eid_list
                    for id in self.eid_list:
                        if id + '.' in port:
                            original_port_list.append(port)
                            port_eid_list.append(str(self.name_to_eid(port)[0]) + '.' + str(self.name_to_eid(port)[1]))
                            self.mac_id1_list.append(str(self.name_to_eid(port)[0]) + '.' + str(self.name_to_eid(port)[1]) + ' ' + port_data['mac'])

        # Check for matching eids between eid_list and port_eid_list
        for i in range(len(self.eid_list)):
            for j in range(len(port_eid_list)):
                if self.eid_list[i] == port_eid_list[j]:
                    same_eid_list.append(self.eid_list[i])
        same_eid_list = [_eid + ' ' for _eid in same_eid_list]

        for eid in same_eid_list:
            for device in self.devices_available:
                if eid in device:
                    self.user_list.append(device)

        configure_list = []
        if len(self.device_list) == 0 and self.config is False and self.group_name is None:
            logger.info("AVAILABLE DEVICES TO RUN TEST : {}".format(self.user_list))
            self.device_list = input("Select the desired resources to run the test:").split(',')
        # If self.device_list is provided, check availability against devices_available
        if len(self.device_list) != 0:
            devices_list = self.device_list
            available_list = []
            not_available = []

            # Iterate over each input device in devices_list
            for input_device in devices_list:
                found = False

                # Check if input_device exists in devices_available
                for device in self.devices_available:
                    if input_device + " " in device:
                        available_list.append(input_device)
                        found = True
                        break
                if found is False:
                    not_available.append(input_device)
                    if self.device_list != "all":
                        logger.warning(input_device + " is not available to run the test")

            for dev in available_list:
                for user in self.user_list:
                    if dev == user.split(" ")[0]:
                        if user not in configure_list:
                            configure_list.append(user)
            # If available_list is not empty, log info and set self.device_found to True
            if len(available_list) > 0:
                logger.info("Test is intiated on these devices {}".format(available_list))
                devices_list = ','.join(available_list)
                self.device_found = True
            else:
                devices_list = ""
                self.device_found = False
                if self.device_list != "all":
                    logger.warning("Test can not be initiated on any selected devices")
                    raise RuntimeError("No devices available to continue the test")

        else:
            devices_list = ","

        # If no devices are selected or only comma is entered, log an error and return False
        if devices_list == "all":
            devices_list = ""
        if (devices_list == ","):
            logger.error("Selected Devices are not available in the lanforge")
            return False, self.real_client_list

        # Split devices_list into resource_eid_list
        resource_eid_list = devices_list.split(',')
        logger.info("devices list {} {}".format(devices_list, resource_eid_list))
        resource_eid_list2 = [eid + ' ' for eid in resource_eid_list]

        # Create resource_eid_list1 by appending dot to each eid in resource_eid_list
        resource_eid_list1 = [resource + '.' for resource in resource_eid_list]
        logger.info("resource eid list {}".format(resource_eid_list1))

        # print("resource_eid_list2",resource_eid_list2)

        # Iterate over resource_eid_list1 and original_port_list to populate input_devices_list
        for eid in resource_eid_list1:
            for ports_m in original_port_list:
                if eid in ports_m:
                    self.input_devices_list.append(ports_m)
        logger.info("INPUT DEVICES LIST {}".format(self.input_devices_list))

        for i in resource_eid_list2:
            for j in range(len(self.user_list)):
                if i in self.user_list[j]:
                    self.real_client_list.append(self.user_list[j])
                    self.real_client_list1.append(self.user_list[j][:25])
        # print("real_client_list",self.real_client_list)
        # print("real_client_list1",self.real_client_list1)

        self.num_stations = len(self.real_client_list)

        # Iterate over resource_eid_list2 and mac_id1_list to populate mac_id_list
        for eid in resource_eid_list2:
            for i in self.mac_id1_list:
                if eid in i:
                    self.mac_id_list.append(i.split(' ', 1)[1])
        # Runtime data for webui for configuration
        if self.dowebgui and not self.interoperability_config:
            if len(configure_list) == 0:
                logger.info("No device is available to run the test")
                obj = {
                    "status": "Stopped",
                    "configuration_status": "configured"
                }
                self.updating_webui_runningjson(obj)
                return False, self.real_client_list
            else:
                obj = {
                    "configured_devices": configure_list,
                    "configuration_status": "configured"
                }
                self.updating_webui_runningjson(obj)

        # Check if incremental_capacity is provided and ensure selected devices are sufficient
        if (len(self.incremental_capacity) > 0 and int(self.incremental_capacity.split(',')[-1]) > len(self.mac_id_list)):
            if not self.config and not self.interoperability_config:
                if len(self.mac_id_list) == 0:
                    logger.error("Devices selected is less than given incremental capacity")
                    raise RuntimeError("Devices selected (0) is less than given incremental capacity ({})".format(self.incremental_capacity))
                configured_devices = len(self.mac_id_list)
                given_capacity = list(map(int, self.incremental_capacity.split(",")))
                adjusted_capacity = [cap for cap in given_capacity if cap <= configured_devices]
                if configured_devices not in adjusted_capacity:
                    adjusted_capacity.append(configured_devices)
                logger.warning("Devices selected ({}) is less than given incremental capacity, running test with available devices instead: {}".format(
                    configured_devices, ",".join(map(str, adjusted_capacity))))
                self.incremental_capacity = ",".join(map(str, adjusted_capacity))
                return True, self.real_client_list
            elif (self.config and not self.do_interoperability):
                configured_devices = len(self.mac_id_list)
                given_capacity = list(map(int, self.incremental_capacity.split(",")))
                adjusted_capacity = [cap for cap in given_capacity if cap <= configured_devices]
                if configured_devices not in adjusted_capacity:
                    adjusted_capacity.append(configured_devices)

                self.incremental_capacity = ",".join(map(str, adjusted_capacity))
                return True, self.real_client_list
        else:
            return True, self.real_client_list

    # Updates the status in the running.json file while running a test from the Web UI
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

    def get_signal_and_channel_data(self, station_names):
        """
        Retrieves signal strength, channel, mode, and link speed data for the specified stations.

        """

        signal_list, channel_list, mode_list, link_speed_list, rx_rate_list, bssid_list = [], [], [], [], [], []
        interfaces_dict = dict()
        try:
            port_data = self.json_get('/ports/all/')['interfaces']
        except KeyError:
            logger.error("Error: 'interfaces' key not found in port data")
            exit(1)

        for port in port_data:
            interfaces_dict.update(port)
        for sta in station_names:
            if sta not in interfaces_dict:
                if sta not in self.missing_signal_logged:
                    logger.warning("Signal data for station '%s' is unavailable; continuing with default metrics.", sta)
                    self.missing_signal_logged.add(sta)
                    self.record_device_issue(sta, "Signal data unavailable (device may have disconnected)")
            elif sta in self.missing_signal_logged:
                logger.info("Signal data for station '%s' is available again.", sta)
                self.missing_signal_logged.discard(sta)
        for sta in station_names:
            if sta in interfaces_dict:
                if "dBm" in interfaces_dict[sta]['signal']:
                    signal_list.append(interfaces_dict[sta]['signal'].split(" ")[0])
                else:
                    signal_list.append(interfaces_dict[sta]['signal'])
            else:
                signal_list.append('-')
        for sta in station_names:
            if sta in interfaces_dict:
                channel_value = str(interfaces_dict[sta].get('channel', ''))
                if channel_value in ('', '0', '-1'):
                    channel_list.append('NA')
                else:
                    channel_list.append(interfaces_dict[sta]['channel'])
            else:
                channel_list.append('-')
        for sta in station_names:
            if sta in interfaces_dict:
                mode_list.append(interfaces_dict[sta]['mode'])
            else:
                mode_list.append('-')
        for sta in station_names:
            if sta in interfaces_dict:
                link_speed_list.append(interfaces_dict[sta]['tx-rate'])
            else:
                link_speed_list.append('-')
        for sta in station_names:
            if sta in interfaces_dict:
                rx_rate_list.append(interfaces_dict[sta]['rx-rate'])
            else:
                rx_rate_list.append('-')
        for sta in station_names:
            if sta in interfaces_dict:
                bssid_list.append(interfaces_dict[sta]['ap'])
            else:
                bssid_list.append('-')
        return signal_list, channel_list, mode_list, link_speed_list, rx_rate_list, bssid_list

    def get_ssid_list(self, station_names):
        """
        Retrieves the SSID for the specified stations.

        """
        ssid_list = []

        try:
            port_data = self.json_get('/ports/all/')['interfaces']
        except KeyError:
            logger.error("Error: 'interfaces' key not found in port data")
            exit(1)

        interfaces_dict = dict()
        for port in port_data:
            interfaces_dict.update(port)
        for sta in station_names:
            if sta in interfaces_dict:
                ssid_list.append(interfaces_dict[sta]['ssid'])
            else:
                ssid_list.append('-')
        return ssid_list

    def build(self):
        """
        Builds and creates the connection profile.

        """
        self.create_cx()
        logger.info("cx build finished")
        return self.cx_profile.created_cx

    def create_cx(self):
        direction = ''

        # Determine direction based on side_a_min_bps and side_b_min_bps
        if int(self.cx_profile.side_b_min_bps) != 2560 and int(self.cx_profile.side_a_min_bps) != 2560:
            self.direction = "Bi-direction"
            direction = 'Bi-di'
        elif int(self.cx_profile.side_b_min_bps) != 2560:
            self.direction = "Download"
            direction = 'DL'
        else:
            if int(self.cx_profile.side_a_min_bps) != 2560:
                self.direction = "Upload"
                direction = 'UL'
        traffic_type = (self.traffic_type.strip("lf_")).upper()
        traffic_direction_list, cx_list, traffic_type_list = [], [], []
        for _ in range(len(self.real_client_list)):
            traffic_direction_list.append(direction)
            traffic_type_list.append(traffic_type)

        # Construct connection names
        for _ in self.tos:
            for i in self.real_client_list1:
                for j in traffic_direction_list:
                    for k in traffic_type_list:
                        cxs = "%s_%s_%s" % (i, k, j)
                        cx_names = cxs.replace(" ", "")
                cx_list.append(cx_names)
        logger.info('cx_list{}'.format(cx_list))
        count = 0

        # creating duplicate created_cx's for precleanup of CX's if there are already existed
        if self.precleanup is True:
            self.cx_profile.created_cx = {k: [k + '-A', k + '-B'] for k in cx_list}
            self.pre_cleanup()

        # for ip_tos in range(len(self.tos)):
        for device in range(len(self.input_devices_list)):
            logger.info("Creating connections for endpoint type: %s cx-count: %s" % (
                self.traffic_type, self.cx_profile.get_cx_count()))
            self.cx_profile.create(endp_type=self.traffic_type, side_a=[self.input_devices_list[device]],
                                   side_b=self.upstream, sleep_time=0, cx_name="%s" % (cx_list[count]))
            count += 1
        logger.info("cross connections with created")

    # def start(self,print_pass=False, print_fail=False):
    #     if(len(self.cx_profile.created_cx))>0:
    #         # print(type(self.cx_profile.created_cx),self.cx_profile.created_cx.keys())
    #         for cx in self.cx_profile.created_cx.keys():
    #             req_url = "cli-json/set_cx_report_timer"
    #             data = {
    #                 "test_mgr": "all",
    #                 "cx_name": cx,
    #                 "milliseconds": 1000
    #             }
    #             self.json_post(req_url, data)
    #     self.cx_profile.start_cx()

    def start_specific(self, cx_list):
        """
        Starts specific connections from the given list and sets a report timer for them.

        """
        logging.info("Test started at : {0} ".format(datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
        if len(self.cx_profile.created_cx) > 0:
            for cx in cx_list:
                req_url = "cli-json/set_cx_report_timer"
                data = {
                    "test_mgr": "all",
                    "cx_name": cx,
                    "milliseconds": 1000
                }
                self.json_post(req_url, data)
        logger.info("Starting CXs...")
        for cx_name in cx_list:
            if self.debug:
                logger.debug("cx-name: {cx_name}".format(cx_name=cx_name))
            self.json_post("/cli-json/set_cx_state", {
                "test_mgr": "default_tm",
                "cx_name": cx_name,
                "cx_state": "RUNNING"
            }, debug_=self.debug)
        # Re-sync local CX state with LANforge right after starting, so the very first
        # get_layer3_endp_data() poll sees each CX's real state instead of a stale one.
        self.cx_profile.refresh_cx()
        # self.cx_profile.start_cx_specific(cx_list)

    def stop_specific(self, cx_list):
        logger.info("Stopping specific CXs...")
        for cx_name in cx_list:
            if self.debug:
                logger.debug("cx-name: {cx_name}".format(cx_name=cx_name))
            self.json_post("/cli-json/set_cx_state", {
                "test_mgr": "default_tm",
                "cx_name": cx_name,
                "cx_state": "STOPPED"
            }, debug_=self.debug)
        self.clear_endp_counters()

    def clear_endp_counters(self):
        """Clear all endpoint counters after CXs stop."""
        self.json_post("/cli-json/clear_endp_counters", {
            "endp_name": "all"
        }, debug_=self.debug)

    def stop(self):

        self.cx_profile.stop_cx()
        self.clear_endp_counters()
        self.station_profile.admin_down()

    def remove_missing_cx(self):
        """Remove locally tracked CXs absent from the current Layer-3 CX list."""
        # Refresh Layer-3 CX availability before modifying the local CX profile.
        if not self.cx_profile.created_cx:
            return
        try:
            cx_response = self.json_get('/cx/all')
        except Exception as error:
            logger.warning("Unable to refresh the Layer-3 CX list before cleanup: %s", error)
            return
        if not isinstance(cx_response, dict) or not cx_response:
            logger.warning("Unable to refresh the Layer-3 CX list before cleanup; unexpected response: %s", cx_response)
            return
        created_cxs = set(self.cx_profile.created_cx.keys())
        metadata_keys = {'handler', 'uri', 'buttons', 'empty'}
        available_cxs = set(cx_response.keys()) - metadata_keys
        for value in cx_response.values():
            entries = value if isinstance(value, list) else [value]
            for entry in entries:
                if isinstance(entry, dict) and entry.get('name'):
                    available_cxs.add(entry['name'])
        available_cxs.intersection_update(created_cxs)
        missing_cxs = created_cxs - available_cxs
        if missing_cxs:
            logger.warning(
                "Excluding %s CX(s) missing from the current Layer-3 response: %s",
                len(missing_cxs), sorted(missing_cxs)
            )
            for cx in missing_cxs:
                self.cx_profile.created_cx.pop(cx, None)

    def pre_cleanup(self):
        self.cx_profile.cleanup()

    def cleanup(self):
        if self.robo_ip:
            self.remove_missing_cx()
        logger.info("cleanup done")
        self.cx_profile.cleanup()

    def get_layer3_endp_data(self, active_cxs=None):
        """
        Fetches Layer 3 endpoint data for all created cross connections.

        Returns:
            dict: A dictionary with  Each key corresponds to
            the index of a each device in the order of cx_list, and its value is a list of 5 elements:
            [0]: RX rate (last) at the A endpoint
            [1]: RX rate (last) at the B endpoint
            [2]: RX drop percentage at the A endpoint
            [3]: RX drop percentage at the B endpoint
            [4]: Status of the Device ("Run" or "Stopped")
        """
        cx_list = list(self.cx_profile.created_cx.keys())
        active_cxs = set(active_cxs or self.current_iteration_cxs or cx_list)
        endpoint_names = [endpoint for cx in cx_list if cx in active_cxs
                          for endpoint in (cx + '-A', cx + '-B')]
        monitor_url = '/endp/{}/list?fields=rx rate (last),rx drop %25,name,run'.format(','.join(endpoint_names))
        endpoint_response = {}
        cx_response = {}
        try:
            endpoint_response = self.json_get(monitor_url) or {}
            cx_response = self.json_get('/cx/all') or {}
        except Exception as e:
            # Partial /endp response is expected for phantom clients; continue with default metrics.
            logger.error("Endpoint not fetched from API: %s", e)

        self.last_monitor_url = monitor_url
        # Normalize the two response shapes /endp/.../list can return into one name->metrics lookup.
        endpoint_data = endpoint_response.get('endpoint', []) if isinstance(endpoint_response, dict) else []
        if isinstance(endpoint_data, dict):
            endpoint_data = [endpoint_data]
        elif not isinstance(endpoint_data, (list, tuple)):
            endpoint_data = []

        metrics_by_endpoint = {}
        for item in endpoint_data:
            if not isinstance(item, dict):
                continue
            if 'name' in item:
                value = item
                name = value.get('name')
                if name:
                    metrics_by_endpoint[name] = value
            else:
                for name, value in item.items():
                    if isinstance(value, dict):
                        metrics_by_endpoint[value.get('name', name)] = value

        self.last_monitor_present_keys = sorted(metrics_by_endpoint.keys())

        rtt_by_cx = {}
        state_by_cx = {}
        cx_object_by_name = {}
        # /cx/all keys its entries by index, not by name, so look up 'name' per value.
        if isinstance(cx_response, dict):
            for value in cx_response.values():
                if isinstance(value, dict) and value.get('name'):
                    rtt_by_cx[value['name']] = value.get('avg rtt', 0)
                    state_by_cx[value['name']] = value.get("state", "Stopped")
                    cx_object_by_name[value['name']] = value

        throughput = {}
        # Suppress "not running" warnings for the first 10s so fresh CXs don't false-positive.
        past_grace_period = (self.monitor_start_time is None or
                             (datetime.now() - self.monitor_start_time).total_seconds() >= 10)
        for index, cx in enumerate(cx_list):
            endp_a, endp_b = cx + '-A', cx + '-B'
            a_metrics = metrics_by_endpoint.get(endp_a)
            b_metrics = metrics_by_endpoint.get(endp_b)
            cx_is_present = a_metrics is not None or b_metrics is not None
            cx_is_active = cx in active_cxs
            if cx_is_active and not cx_is_present:
                if cx not in self.missing_cx_logged:
                    logger.warning("CX '%s' is missing from monitoring data; continuing with the remaining devices.\nURL                  : %s\nEndpoint keys present: %s",
                                   cx, monitor_url, self.last_monitor_present_keys)
                    self.missing_cx_logged.add(cx)
                    self.cx_missing_until_running.add(cx)
                    self.record_device_issue(cx, "CX missing from monitoring data", self.last_monitor_present_keys)
            elif cx_is_active and cx in self.missing_cx_logged:
                logger.info("CX '%s' data is available again.", cx)
                self.missing_cx_logged.discard(cx)

            running = any(bool(metrics and metrics.get('run')) for metrics in (a_metrics, b_metrics))
            status = 'Run' if running else state_by_cx.get(cx, "Stopped")
            previous_status = self.last_cx_status.get(cx)
            if cx_is_active and cx_is_present:
                # Ignore the expected initial Stopped/Waiting-to-Run transition.
                if status == 'Run' and cx not in self.cx_has_run:
                    self.last_cx_status[cx] = status
                    self.cx_has_run.add(cx)
                elif previous_status is None:
                    self.last_cx_status[cx] = status
                elif status != previous_status:
                    missing_and_not_running = cx in self.cx_missing_until_running and status != 'Run'
                    if not missing_and_not_running:
                        issue = "Status ({}->{})".format(previous_status, status)
                        if status == 'Run':
                            logger.info("CX '%s' %s.", cx, issue)
                        elif past_grace_period:
                            logger.warning("CX '%s' %s.", cx, issue)
                        self.record_device_issue(cx, issue, cx_object_by_name.get(cx, {}))
                        self.last_cx_status[cx] = status
                if status == 'Run':
                    self.cx_missing_until_running.discard(cx)

            throughput[index] = [
                (a_metrics or {}).get('rx rate (last)', 0),
                (b_metrics or {}).get('rx rate (last)', 0),
                (a_metrics or {}).get('rx drop %', 0),
                (b_metrics or {}).get('rx drop %', 0),
                status,
                rtt_by_cx.get(cx, 0),
            ]
        return throughput

    def monitor(self, iteration, individual_df, device_names, incremental_capacity_list, overall_start_time, overall_end_time, is_device_configured):
        # Skip re-polling once a stop is already decided while the robot is still moving.
        if self.is_continuous_run and self.stop_test:
            return individual_df, True
        individual_df_for_webui = individual_df.copy()  # for webui
        throughput, upload, download, upload_throughput, download_throughput, connections_upload, connections_download = {}, [], [], [], [], {}, {}
        drop_a, drop_a_per, drop_b, drop_b_per, state, state_of_device, avg_rtt = [], [], [], [], [], [], []  # noqa: F841
        test_stopped_by_user = False
        if (self.test_duration is None) or (int(self.test_duration) <= 1):
            raise ValueError("Monitor test duration should be > 1 second")
        if self.cx_profile.created_cx is None:
            raise ValueError("Monitor needs a list of Layer 3 connections")

        # Restrict missing and status checks to CXs used by this iteration.
        self.current_iteration_cxs = list(device_names)

        start_time = datetime.now()
        if self.monitor_start_time is None:
            self.monitor_start_time = start_time

        logger.info("Monitoring cx and endpoints")
        end_time = start_time + timedelta(seconds=int(self.test_duration))
        self.overall = []

        # Don't start an interval if every CX is already missing; give recovery a chance first.
        if self.cx_profile.created_cx:
            self.get_layer3_endp_data(self.current_iteration_cxs)
            if self.should_stop_for_missing_cx(self.current_iteration_cxs):
                if self.stopped_by_user:
                    individual_df = self.append_stopped_monitor_row(
                        individual_df, iteration, incremental_capacity_list, overall_start_time)
                # Propagate missing CX failure to stop band-steering coordinates.
                return individual_df, True if self.is_continuous_run else self.stop_test
            self.monitoring_started_with_available_cx = True
            missing_active_cxs = set(self.current_iteration_cxs).intersection(self.missing_cx_logged)
            if missing_active_cxs and not self.pre_monitoring_missing_logged:
                logger.warning("Missing before monitoring; continuing with %s device(s): %s\nURL                  : %s\nEndpoint keys present: %s",
                               len(self.current_iteration_cxs) - len(missing_active_cxs),
                               sorted(missing_active_cxs), self.last_monitor_url,
                               self.last_monitor_present_keys)
                self.pre_monitoring_missing_logged = True

        # Initialize variables for real-time connections data
        index = -1
        connections_upload = dict.fromkeys(list(self.cx_profile.created_cx.keys()), float(0))
        connections_download = dict.fromkeys(list(self.cx_profile.created_cx.keys()), float(0))
        connections_upload_realtime = dict.fromkeys(list(self.cx_profile.created_cx.keys()), float(0))
        connections_download_realtime = dict.fromkeys(list(self.cx_profile.created_cx.keys()), float(0))

        # Initialize lists for throughput and drops for each connection
        [(upload.append([]), download.append([]), drop_a.append([]), drop_b.append([]), state.append([]), avg_rtt.append([])) for i in range(len(self.cx_profile.created_cx))]

        # If using web GUI, set runtime directory
        if self.dowebgui:
            runtime_dir = self.result_dir
        previous_time = datetime.now()
        time_break = 0
        # Continuously collect data until end time is reached
        while datetime.now() < end_time:
            if self.all_devices_stopped and self.is_continuous_run:
                logger.info("All devices previously stopped during bandsteering; returning early.")
                return individual_df, True
            index += 1
            current_time = datetime.now()
            signal_list, channel_list, mode_list, link_speed_list, rx_rate_list, bssid_list = self.get_signal_and_channel_data(self.input_devices_list)
            signal_list = [int(i) if str(i).lstrip('-').isdigit() else 0 for i in signal_list]
            if self.stop_test:
                logger.info("Stop already requested; ending monitoring interval.")
                test_stopped_by_user = True
                break
            throughput[index] = self.get_layer3_endp_data(self.current_iteration_cxs)
            if self.current_iteration_cxs and self.should_stop_for_missing_cx(self.current_iteration_cxs):
                # Propagate missing CX failure to stop band-steering coordinates.
                test_stopped_by_user = True if self.is_continuous_run else self.stop_test
                break
            # Check if next sleep would overshoot the end_time
            is_last_iteration = ((current_time + timedelta(seconds=1 if self.dowebgui else self.report_timer)) >= end_time)
            # For the WebUI, data is appended as "STOPPED" outside the loop.
            # To prevent the last record from being duplicated, break before exiting the loop.
            if is_last_iteration:
                break

            if self.dowebgui:
                time.sleep(1)  # for each second data in csv while ensuring webgui
                individual_df_data = []
                temp_upload, temp_download, temp_drop_a, temp_drop_b, temp_avg_rtt = [], [], [], [], []

                # Initialize temporary lists for each connection
                [(temp_upload.append([]), temp_download.append([]), temp_drop_a.append([]), temp_drop_b.append([]), temp_avg_rtt.append([])) for
                    i in range(len(self.cx_profile.created_cx))]

                # Populate temporary lists with current throughput data
                for i in range(len(throughput[index])):
                    if throughput[index][i][4] != 'Run':
                        temp_upload[i].append(0)
                        temp_download[i].append(0)
                        temp_drop_a[i].append(0)
                        temp_drop_b[i].append(0)
                        temp_avg_rtt[i].append(0)
                    else:
                        temp_upload[i].append(throughput[index][i][1])
                        temp_download[i].append(throughput[index][i][0])
                        temp_drop_a[i].append(throughput[index][i][2])
                        temp_drop_b[i].append(throughput[index][i][3])
                        temp_avg_rtt[i].append(throughput[index][i][5])
                # Calculate average throughput and drop percentages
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
                # time_difference = abs(end_time - datetime.now())
                overall_time_difference = abs(overall_end_time - datetime.now())
                overall_total_hours = overall_time_difference.total_seconds() / 3600
                overall_remaining_minutes = (overall_total_hours % 1) * 60
                timestamp = datetime.now().strftime("%d/%m %I:%M:%S %p")
                remaining_minutes_instrf = [str(int(overall_total_hours)) + " hr and " + str(int(overall_remaining_minutes)) +
                                            " min" if int(overall_total_hours) != 0 or int(overall_remaining_minutes) != 0 else '<1 min'][0]
                if remaining_minutes_instrf != '<1 min':
                    remaining_minutes_instrf = str(overall_time_difference).split(".")[0]
                # Storing individual device throughput data(download, upload, Rx % drop , Tx % drop) to dataframe
                for i in range(len(download_throughput)):
                    individual_df_data.extend([download_throughput[i], upload_throughput[i], drop_a_per[i], drop_b_per[i],
                                              temp_avg_rtt[i][0], int(signal_list[i]), link_speed_list[i], rx_rate_list[i], bssid_list[i], channel_list[i]])

                # Storing Overall throughput data for all devices and also start time, end time, remaining time and status of test running
                individual_df_data.extend([round(sum(download_throughput),
                                                 2),
                                           round(sum(upload_throughput),
                                                 2),
                                           sum(drop_a_per),
                                           sum(drop_a_per),
                                           iteration + 1,
                                           timestamp,
                                           overall_start_time.strftime("%d/%m %I:%M:%S %p"),
                                           overall_end_time.strftime("%d/%m %I:%M:%S %p"),
                                           remaining_minutes_instrf,
                                           ', '.join(str(n) for n in incremental_capacity_list),
                                           'Running'])
                if self.is_continuous_run:
                    robot_x, robot_y, from_coordinate, to_coordinate = self.robot.get_robot_pose()
                    individual_df_data.extend([robot_x, robot_y, from_coordinate, to_coordinate])

                # Appending the data according to the time gap (for webgui)
                if (current_time - previous_time).total_seconds() >= time_break:
                    individual_df_for_webui.loc[len(individual_df_for_webui)] = individual_df_data
                    if self.do_interoperability and self.group_name is None:
                        latest_row = pd.DataFrame([individual_df_data], columns=individual_df.columns)
                        append_latest_row(latest_row, '{}/throughput_data.csv'.format(runtime_dir))
                    elif self.group_name is None:
                        individual_df.to_csv('{}/throughput_data.csv'.format(runtime_dir), index=False)
                    else:
                        individual_df.to_csv('{}/overall_throughput.csv'.format(runtime_dir), index=False)
                    previous_time = current_time

                # Append data to individual_df and save to CSV
                individual_df.loc[len(individual_df)] = individual_df_data

                # Check if test was stopped by the user.
                try:
                    with open(runtime_dir + "/../../Running_instances/{}_{}_running.json".format(self.ip, self.test_name),
                              'r') as file:
                        stopped_by_webui = json.load(file).get("status") != "Running"
                except (FileNotFoundError, ValueError):
                    stopped_by_webui = True
                if stopped_by_webui:
                    logger.warning('Test is stopped by the user')
                    test_stopped_by_user = True
                    self.stopped_by_user = True
                    if self.is_continuous_run:
                        self.actual_monitoring_duration_seconds = (datetime.now() - self.monitor_start_time).total_seconds()
                        return individual_df, test_stopped_by_user
                    break
                if self.is_continuous_run:
                    self.actual_monitoring_duration_seconds = (datetime.now() - self.monitor_start_time).total_seconds()
                    return individual_df, test_stopped_by_user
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

                # If not using web GUI, sleep based on report timer
                individual_df_data = []
                time.sleep(self.report_timer)

                # Aggregate data from throughput

                for _, key in enumerate(throughput):
                    for i in range(len(throughput[key])):
                        upload[i], download[i], drop_a[i], drop_b[i], avg_rtt[i] = [], [], [], [], []
                        if throughput[key][i][4] != 'Run':
                            upload[i].append(0)
                            download[i].append(0)
                            drop_a[i].append(0)
                            drop_b[i].append(0)
                            avg_rtt[i].append(0)
                        else:
                            upload[i].append(throughput[key][i][1])
                            download[i].append(throughput[key][i][0])
                            drop_a[i].append(throughput[key][i][2])
                            drop_b[i].append(throughput[key][i][3])
                            avg_rtt[i].append(throughput[key][i][5])
                # Calculate average throughput and drop percentages
                upload_throughput = [float(f"{(sum(i) / 1000000) / len(i): .2f}") for i in upload]
                download_throughput = [float(f"{(sum(i) / 1000000) / len(i): .2f}") for i in download]
                drop_a_per = [float(round(sum(i) / len(i), 2)) for i in drop_a]
                drop_b_per = [float(round(sum(i) / len(i), 2)) for i in drop_b]

                # Calculate overall time difference and timestamp
                timestamp = datetime.now().strftime("%d/%m %I:%M:%S %p")
                # # time_difference = abs(end_time - datetime.now())
                overall_time_difference = abs(overall_end_time - datetime.now())
                # # total_hours = time_difference.total_seconds() / 3600
                overall_total_hours = overall_time_difference.total_seconds() / 3600
                overall_remaining_minutes = (overall_total_hours % 1) * 60
                remaining_minutes_instrf = [str(int(overall_total_hours)) + " hr and " + str(int(overall_remaining_minutes)) +
                                            " min" if int(overall_total_hours) != 0 or int(overall_remaining_minutes) != 0 else '<1 min'][0]
                if remaining_minutes_instrf != '<1 min':
                    remaining_minutes_instrf = str(overall_time_difference).split(".")[0]
                # Storing individual device throughput data(download, upload, Rx % drop , Tx % drop) to dataframe
                for i in range(len(download_throughput)):
                    individual_df_data.extend([download_throughput[i], upload_throughput[i], drop_a_per[i], drop_b_per[i], avg_rtt[i][0],
                                              int(signal_list[i]), link_speed_list[i], rx_rate_list[i], bssid_list[i], channel_list[i]])

                # Storing Overall throughput data for all devices and also start time, end time, remaining time and status of test running
                individual_df_data.extend([round(sum(download_throughput),
                                                 2),
                                           round(sum(upload_throughput),
                                                 2),
                                           sum(drop_a_per),
                                           sum(drop_a_per),
                                           iteration + 1,
                                           timestamp,
                                           overall_start_time.strftime("%d/%m %I:%M:%S %p"),
                                           overall_end_time.strftime("%d/%m %I:%M:%S %p"),
                                           remaining_minutes_instrf,
                                           ', '.join(str(n) for n in incremental_capacity_list),
                                           'Running'])
                if self.is_continuous_run:
                    robot_x, robot_y, from_coordinate, to_coordinate = self.robot.get_robot_pose()
                    individual_df_data.extend([robot_x, robot_y, from_coordinate, to_coordinate])
                individual_df.loc[len(individual_df)] = individual_df_data
                individual_df.to_csv('throughput_data.csv', index=False)
                if self.is_continuous_run:
                    self.actual_monitoring_duration_seconds = (datetime.now() - self.monitor_start_time).total_seconds()
                    return individual_df, test_stopped_by_user

            if self.stop_test:
                test_stopped_by_user = True
                break
            if not self.background_run and self.background_run is not None:
                break
            # Exit the loop if the device is not connected or configured to match the provided SSID
            if not is_device_configured and self.interoperability_config:
                break

        # individual_df = individual_df[1:-1]
        # individual_df_for_webui = individual_df_for_webui[1:-1]
        for _, key in enumerate(throughput):
            for i in range(len(throughput[key])):
                upload[i], download[i], drop_a[i], drop_b[i], avg_rtt[i] = [], [], [], [], []
                if throughput[key][i][4] != 'Run':
                    upload[i].append(0)
                    download[i].append(0)
                    drop_a[i].append(0)
                    drop_b[i].append(0)
                    avg_rtt[i].append(0)
                else:
                    upload[i].append(throughput[key][i][1])
                    download[i].append(throughput[key][i][0])
                    drop_a[i].append(throughput[key][i][2])
                    drop_b[i].append(throughput[key][i][3])
                    avg_rtt[i].append(throughput[key][i][5])

        individual_df_data = []
        upload_throughput = [float(f"{(sum(i) / 1000000) / len(i): .2f}") for i in upload]
        download_throughput = [float(f"{(sum(i) / 1000000) / len(i): .2f}") for i in download]
        drop_a_per = [float(round(sum(i) / len(i), 2)) for i in drop_a]
        drop_b_per = [float(round(sum(i) / len(i), 2)) for i in drop_b]
        signal_list, channel_list, mode_list, link_speed_list, rx_rate_list, bssid_list = self.get_signal_and_channel_data(self.input_devices_list)
        signal_list = [int(i) if str(i).lstrip('-').isdigit() else 0 for i in signal_list]

        # Storing individual device throughput data(download, upload, Rx % drop , Tx % drop) to dataframe after test stopped
        for i in range(len(download_throughput)):
            individual_df_data.extend([download_throughput[i], upload_throughput[i], drop_a_per[i], drop_b_per[i], avg_rtt[i][0],
                                      int(signal_list[i]), link_speed_list[i], rx_rate_list[i], bssid_list[i], channel_list[i]])
        timestamp = datetime.now().strftime("%d/%m %I:%M:%S %p")

        # If it's the last iteration, append final metrics and 'Stopped' status
        if iteration + 1 == len(incremental_capacity_list):

            individual_df_data.extend([round(sum(download_throughput), 2), round(sum(upload_throughput), 2), sum(drop_a_per), sum(drop_a_per), iteration + 1, timestamp,
                                      overall_start_time.strftime("%d/%m %I:%M:%S %p"), timestamp, 0, ', '.join(str(n) for n in incremental_capacity_list), 'Stopped'])

        # If the test was stopped by the user, append metrics and 'Stopped' status
        elif test_stopped_by_user:

            individual_df_data.extend([round(sum(download_throughput), 2), round(sum(upload_throughput), 2), sum(drop_a_per), sum(drop_a_per), iteration + 1, timestamp,
                                      overall_start_time.strftime("%d/%m %I:%M:%S %p"), timestamp, 0, ', '.join(str(n) for n in incremental_capacity_list), 'Stopped'])

        # Otherwise, append metrics and 'Stopped' status with overall end time
        else:
            individual_df_data.extend([round(sum(download_throughput),
                                             2),
                                       round(sum(upload_throughput),
                                             2),
                                       sum(drop_a_per),
                                       sum(drop_a_per),
                                       iteration + 1,
                                       timestamp,
                                       overall_start_time.strftime("%d/%m %I:%M:%S %p"),
                                       overall_end_time.strftime("%d/%m %I:%M:%S %p"),
                                       remaining_minutes_instrf,
                                       ', '.join(str(n) for n in incremental_capacity_list),
                                       'Stopped'])
        individual_df.loc[len(individual_df)] = individual_df_data
        if self.dowebgui:
            individual_df_for_webui.loc[len(individual_df_for_webui)] = individual_df_data

        # Save individual_df to CSV based on web GUI status
        if self.dowebgui:
            if self.group_name:
                individual_df_for_webui.to_csv('{}/overall_throughput.csv'.format(runtime_dir), index=False)
                individual_df.to_csv('overall_throughput.csv', index=False)
            else:
                if self.do_interoperability:
                    append_latest_row(individual_df, '{}/throughput_data.csv'.format(runtime_dir))
                else:
                    individual_df.to_csv('{}/throughput_data.csv'.format(runtime_dir), index=False)
                individual_df.to_csv('throughput_data.csv', index=False)
        else:
            individual_df.to_csv('throughput_data.csv', index=False)

        keys = list(connections_upload.keys())
        keys = list(connections_download.keys())

        for i in range(len(download_throughput)):
            connections_download.update({keys[i]: float(f"{(download_throughput[i]):.2f}")})
        for i in range(len(upload_throughput)):
            connections_upload.update({keys[i]: float(f"{(upload_throughput[i]):.2f}")})

        self.actual_monitoring_duration_seconds += (datetime.now() - start_time).total_seconds()
        return individual_df, test_stopped_by_user

    def monitor_for_robo(self, iteration, individual_df, device_names, incremental_capacity_list, overall_start_time, overall_end_time, is_device_configured):
        """
        Monitor Layer-3 connections during robot-based throughput testing and
        continuously update metrics for Web UI and reports.

        Args:
            iteration (int): Current test iteration index.
            individual_df (DataFrame): DataFrame used to store throughput metrics.
            device_names (list): List of device names involved in the test.
            incremental_capacity_list (list): List of incremental client counts per iteration.
            overall_start_time (datetime): Overall test start time.
            overall_end_time (datetime): Overall test end time.
            is_device_configured (bool): Indicates whether the device is configured correctly.

        Returns:
            tuple: Updated DataFrame with throughput data and a flag indicating
                whether the test was stopped by the user.
        """
        individual_df_for_webui = individual_df.copy()  # for webui
        throughput, upload, download, upload_throughput, download_throughput, connections_upload, connections_download = {}, [], [], [], [], {}, {}
        drop_a, drop_a_per, drop_b, drop_b_per, state, state_of_device, avg_rtt = [], [], [], [], [], [], []  # noqa: F841
        test_stopped_by_user = False
        if (self.test_duration is None) or (int(self.test_duration) <= 1):
            raise ValueError("Monitor test duration should be > 1 second")
        if self.cx_profile.created_cx is None:
            raise ValueError("Monitor needs a list of Layer 3 connections")

        # Restrict missing and status checks to CXs used by this robot iteration.
        self.current_iteration_cxs = list(device_names)

        start_time = datetime.now()
        if self.monitor_start_time is None:
            self.monitor_start_time = start_time

        logger.info("Monitoring cx and endpoints")
        end_time = start_time + timedelta(seconds=int(self.test_duration))
        self.overall = []

        if self.cx_profile.created_cx:
            self.get_layer3_endp_data(self.current_iteration_cxs)
            if self.should_stop_for_missing_cx(self.current_iteration_cxs):
                if self.stopped_by_user:
                    individual_df = self.append_stopped_monitor_row(
                        individual_df, iteration, incremental_capacity_list, overall_start_time)
                # End robot monitoring so collected data can proceed to report generation.
                return individual_df, True
            self.monitoring_started_with_available_cx = True

        # Initialize variables for real-time connections data
        index = -1
        connections_upload = dict.fromkeys(list(self.cx_profile.created_cx.keys()), float(0))
        connections_download = dict.fromkeys(list(self.cx_profile.created_cx.keys()), float(0))
        connections_upload_realtime = dict.fromkeys(list(self.cx_profile.created_cx.keys()), float(0))
        connections_download_realtime = dict.fromkeys(list(self.cx_profile.created_cx.keys()), float(0))

        # Initialize lists for throughput and drops for each connection
        [(upload.append([]), download.append([]), drop_a.append([]), drop_b.append([]), state.append([]), avg_rtt.append([])) for i in range(len(self.cx_profile.created_cx))]

        # If using web GUI, set runtime directory
        if self.dowebgui:
            runtime_dir = self.result_dir
        previous_time = datetime.now()
        time_break = 0

        # Initialize the varaible to track the charge time of the robot
        monitor_charge_time = datetime.now()
        pause_angle = False

        # Iterate through rotation angles.
        # When no rotation is specified, angle_list defaults to [0],
        # ensuring a single execution similar to normal throughput tests.
        measured_angle = None
        for j in range(len(self.angle_list)):

            # Check robot battery status before proceeding to monitor
            pause_angle, test_stopped_by_user = self.robot.wait_for_battery(stop=self.stop)

            if test_stopped_by_user:
                break

            if pause_angle:
                # If rotation was paused due to battery low condition,
                # move the robot back to the current coordinate before continuing
                reached = self.robot.move_to_coordinate(self.current_coordinate)
                if not reached:
                    test_stopped_by_user = True
                    break

            # start and stop of cx for each rotation
            if j != 0:
                self.start_specific(self.cx_profile.created_cx)

            # Perform rotation only when rotation is enabled
            if self.rotation_enabled:
                rotation = self.robot.rotate_angle(self.angle_list[j])
                if not rotation:
                    if self.robot.runtime_dir is not None and self.robot.check_test_status():
                        test_stopped_by_user = True
                    break
                end_time = datetime.now() + timedelta(seconds=int(self.test_duration))
                self.current_angle = self.angle_list[j]
                measured_angle = self.angle_list[j]

            # Continuously collect data until end time is reached
            while datetime.now() < end_time:
                if self.all_devices_stopped and self.is_continuous_run:
                    logger.info("All devices previously stopped during bandsteering; returning early.")
                    return individual_df, True
                index += 1
                current_time = datetime.now()
                signal_list, channel_list, mode_list, link_speed_list, rx_rate_list, bssid_list = self.get_signal_and_channel_data(self.input_devices_list)
                signal_list = [int(i) if str(i).lstrip('-').isdigit() else 0 for i in signal_list]
                if self.stop_test:
                    logger.info("Stop already requested; ending monitoring interval.")
                    test_stopped_by_user = True
                    break
                throughput[index] = self.get_layer3_endp_data(self.current_iteration_cxs)
                if self.current_iteration_cxs and self.should_stop_for_missing_cx(self.current_iteration_cxs):
                    # End robot monitoring so collected data can proceed to report generation.
                    test_stopped_by_user = True
                    break
                # Check if next sleep would overshoot the end_time
                is_last_iteration = ((current_time + timedelta(seconds=1 if self.dowebgui else self.report_timer)) >= end_time)
                # For the WebUI, data is appended as "STOPPED" outside the loop.
                # To prevent the last record from being duplicated, break before exiting the loop.
                if is_last_iteration:
                    break
                # Periodically monitor robot battery status (every 5 minutes).
                # If charging is required, pause the test, recover robot position/angle,
                # resume traffic, and adjust test timing to account for the charging pause.
                if (datetime.now() - monitor_charge_time).total_seconds() >= 300:
                    logger.info("Checking battery status (5-minute interval)...")
                    pause_start = datetime.now()
                    pause = False
                    timestamp = datetime.now().strftime("%d/%m %I:%M:%S %p")
                    pause, test_stopped_by_user = self.robot.wait_for_battery(stop=self.stop)

                    if test_stopped_by_user:
                        break

                    if pause:
                        reached, abort = self.robot.move_to_coordinate(self.current_coordinate)
                        if not reached:
                            test_stopped_by_user = True
                            break
                        if self.rotation_enabled:
                            self.battery_log[self.current_coordinate] = {}
                            self.battery_log[self.current_coordinate][float(self.angle_list[j])] = timestamp
                            rotation_moni = self.robot.rotate_angle(self.angle_list[j])
                            if not rotation_moni:
                                test_stopped_by_user = True
                                break
                        else:
                            self.battery_log[self.current_coordinate] = timestamp
                        self.start_specific(self.cx_profile.created_cx)
                        pause_end = datetime.now()
                        charge_pause = pause_end - pause_start
                        end_time += charge_pause
                        overall_end_time += charge_pause
                        previous_time = datetime.now()
                    monitor_charge_time = datetime.now()

                if self.dowebgui:
                    time.sleep(1)  # for each second data in csv while ensuring webgui
                    individual_df_data = []
                    temp_upload, temp_download, temp_drop_a, temp_drop_b, temp_avg_rtt = [], [], [], [], []

                    # Initialize temporary lists for each connection
                    [(temp_upload.append([]), temp_download.append([]), temp_drop_a.append([]), temp_drop_b.append([]), temp_avg_rtt.append([])) for
                        i in range(len(self.cx_profile.created_cx))]

                    # Populate temporary lists with current throughput data
                    for i in range(len(throughput[index])):
                        if throughput[index][i][4] != 'Run':
                            temp_upload[i].append(0)
                            temp_download[i].append(0)
                            temp_drop_a[i].append(0)
                            temp_drop_b[i].append(0)
                            temp_avg_rtt[i].append(0)
                        else:
                            temp_upload[i].append(throughput[index][i][1])
                            temp_download[i].append(throughput[index][i][0])
                            temp_drop_a[i].append(throughput[index][i][2])
                            temp_drop_b[i].append(throughput[index][i][3])
                            temp_avg_rtt[i].append(throughput[index][i][5])
                    # Calculate average throughput and drop percentages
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
                    # time_difference = abs(end_time - datetime.now())
                    overall_time_difference = abs(overall_end_time - datetime.now())
                    overall_total_hours = overall_time_difference.total_seconds() / 3600
                    overall_remaining_minutes = (overall_total_hours % 1) * 60
                    timestamp = datetime.now().strftime("%d/%m %I:%M:%S %p")
                    remaining_minutes_instrf = [str(int(overall_total_hours)) + " hr and " + str(int(overall_remaining_minutes)) +
                                                " min" if int(overall_total_hours) != 0 or int(overall_remaining_minutes) != 0 else '<1 min'][0]
                    if remaining_minutes_instrf != '<1 min':
                        remaining_minutes_instrf = str(overall_time_difference).split(".")[0]
                    # Storing individual device throughput data(download, upload, Rx % drop , Tx % drop) to dataframe
                    for i in range(len(download_throughput)):
                        individual_df_data.extend([download_throughput[i], upload_throughput[i], drop_a_per[i], drop_b_per[i],
                                                   temp_avg_rtt[i][0], int(signal_list[i]), link_speed_list[i], rx_rate_list[i]])

                    # Storing Overall throughput data for all devices and also start time, end time, remaining time and status of test running
                    if self.rotation_enabled:
                        individual_df_data.extend([round(sum(download_throughput),
                                                         2),
                                                   round(sum(upload_throughput),
                                                         2),
                                                   sum(drop_a_per),
                                                   sum(drop_a_per),
                                                   iteration + 1,
                                                   timestamp,
                                                   overall_start_time.strftime("%d/%m %I:%M:%S %p"),
                                                   overall_end_time.strftime("%d/%m %I:%M:%S %p"),
                                                   remaining_minutes_instrf,
                                                   ', '.join(str(n) for n in incremental_capacity_list),
                                                   self.angle_list[j],
                                                   'Running'])
                    else:
                        individual_df_data.extend([round(sum(download_throughput),
                                                         2),
                                                   round(sum(upload_throughput),
                                                         2),
                                                   sum(drop_a_per),
                                                   sum(drop_a_per),
                                                   iteration + 1,
                                                   timestamp,
                                                   overall_start_time.strftime("%d/%m %I:%M:%S %p"),
                                                   overall_end_time.strftime("%d/%m %I:%M:%S %p"),
                                                   remaining_minutes_instrf,
                                                   ', '.join(str(n) for n in incremental_capacity_list),
                                                   'Running'])
                    # Appending the data according to the time gap (for webgui)
                    if (current_time - previous_time).total_seconds() >= time_break:
                        individual_df_for_webui.loc[len(individual_df_for_webui)] = individual_df_data
                        if self.group_name is None:
                            individual_df_for_webui.to_csv('{}/{}_throughput_data.csv'.format(runtime_dir, self.current_coordinate), index=False)
                        else:
                            individual_df_for_webui.to_csv('{}/{}_overall_throughput.csv'.format(runtime_dir, self.current_coordinate), index=False)
                        previous_time = current_time

                    # Append data to individual_df and save to CSV
                    individual_df.loc[len(individual_df)] = individual_df_data

                    # Check if test was stopped by the user. The webGUI STOP deletes the Running_instances JSON,
                    # so a missing/unreadable file also means "stopped"
                    try:
                        with open(runtime_dir + "/../../Running_instances/{}_{}_running.json".format(self.ip, self.test_name),
                                  'r') as file:
                            stopped_by_webui = json.load(file).get("status") != "Running"
                    except (FileNotFoundError, ValueError):
                        stopped_by_webui = True
                    if stopped_by_webui:
                        logger.warning('Test is stopped by the user')
                        test_stopped_by_user = True
                        self.stopped_by_user = True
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

                    # If not using web GUI, sleep based on report timer
                    individual_df_data = []
                    time.sleep(self.report_timer)

                    # Aggregate data from throughput

                    for _, key in enumerate(throughput):
                        for i in range(len(throughput[key])):
                            upload[i], download[i], drop_a[i], drop_b[i], avg_rtt[i] = [], [], [], [], []
                            if throughput[key][i][4] != 'Run':
                                upload[i].append(0)
                                download[i].append(0)
                                drop_a[i].append(0)
                                drop_b[i].append(0)
                                avg_rtt[i].append(0)
                            else:
                                upload[i].append(throughput[key][i][1])
                                download[i].append(throughput[key][i][0])
                                drop_a[i].append(throughput[key][i][2])
                                drop_b[i].append(throughput[key][i][3])
                                avg_rtt[i].append(throughput[key][i][5])
                    # Calculate average throughput and drop percentages
                    upload_throughput = [float(f"{(sum(i) / 1000000) / len(i): .2f}") for i in upload]
                    download_throughput = [float(f"{(sum(i) / 1000000) / len(i): .2f}") for i in download]
                    drop_a_per = [float(round(sum(i) / len(i), 2)) for i in drop_a]
                    drop_b_per = [float(round(sum(i) / len(i), 2)) for i in drop_b]

                    # Calculate overall time difference and timestamp
                    timestamp = datetime.now().strftime("%d/%m %I:%M:%S %p")
                    # # time_difference = abs(end_time - datetime.now())
                    overall_time_difference = abs(overall_end_time - datetime.now())
                    # # total_hours = time_difference.total_seconds() / 3600
                    overall_total_hours = overall_time_difference.total_seconds() / 3600
                    overall_remaining_minutes = (overall_total_hours % 1) * 60
                    remaining_minutes_instrf = [str(int(overall_total_hours)) + " hr and " + str(int(overall_remaining_minutes)) +
                                                " min" if int(overall_total_hours) != 0 or int(overall_remaining_minutes) != 0 else '<1 min'][0]
                    if remaining_minutes_instrf != '<1 min':
                        remaining_minutes_instrf = str(overall_time_difference).split(".")[0]
                    # Storing individual device throughput data(download, upload, Rx % drop , Tx % drop) to dataframe
                    for i in range(len(download_throughput)):
                        individual_df_data.extend([download_throughput[i], upload_throughput[i], drop_a_per[i], drop_b_per[i], avg_rtt[i][0], int(signal_list[i]), link_speed_list[i], rx_rate_list[i]])

                    # Storing Overall throughput data for all devices and also start time, end time, remaining time and status of test running
                    if self.rotation_enabled:
                        individual_df_data.extend([round(sum(download_throughput),
                                                         2),
                                                   round(sum(upload_throughput),
                                                         2),
                                                   sum(drop_a_per),
                                                   sum(drop_a_per),
                                                   iteration + 1,
                                                   timestamp,
                                                   overall_start_time.strftime("%d/%m %I:%M:%S %p"),
                                                   overall_end_time.strftime("%d/%m %I:%M:%S %p"),
                                                   remaining_minutes_instrf,
                                                   ', '.join(str(n) for n in incremental_capacity_list),
                                                   self.angle_list[j],
                                                   'Running'])
                    else:
                        individual_df_data.extend([round(sum(download_throughput),
                                                         2),
                                                   round(sum(upload_throughput),
                                                         2),
                                                   sum(drop_a_per),
                                                   sum(drop_a_per),
                                                   iteration + 1,
                                                   timestamp,
                                                   overall_start_time.strftime("%d/%m %I:%M:%S %p"),
                                                   overall_end_time.strftime("%d/%m %I:%M:%S %p"),
                                                   remaining_minutes_instrf,
                                                   ', '.join(str(n) for n in incremental_capacity_list),
                                                   'Running'])

                    individual_df.loc[len(individual_df)] = individual_df_data
                    individual_df.to_csv('{}_throughput_data.csv'.format(self.current_coordinate), index=False)

                if self.stop_test:
                    test_stopped_by_user = True
                    break
                if not self.background_run and self.background_run is not None:
                    break
                # Exit the loop if the device is not connected or configured to match the provided SSID
                if not is_device_configured and self.interoperability_config:
                    break

            # individual_df = individual_df[1:-1]
            # individual_df_for_webui = individual_df_for_webui[1:-1]
            for _, key in enumerate(throughput):
                for i in range(len(throughput[key])):
                    upload[i], download[i], drop_a[i], drop_b[i], avg_rtt[i] = [], [], [], [], []
                    if throughput[key][i][4] != 'Run':
                        upload[i].append(0)
                        download[i].append(0)
                        drop_a[i].append(0)
                        drop_b[i].append(0)
                        avg_rtt[i].append(0)
                    else:
                        upload[i].append(throughput[key][i][1])
                        download[i].append(throughput[key][i][0])
                        drop_a[i].append(throughput[key][i][2])
                        drop_b[i].append(throughput[key][i][3])
                        avg_rtt[i].append(throughput[key][i][5])

            if self.rotation_enabled:
                self.stop()

            if test_stopped_by_user:
                break
        individual_df_data = []
        stopped_row_angle = measured_angle if measured_angle is not None else self.angle_list[j]
        upload_throughput = [float(f"{(sum(i) / 1000000) / len(i): .2f}") if i else 0.0 for i in upload]
        download_throughput = [float(f"{(sum(i) / 1000000) / len(i): .2f}") if i else 0.0 for i in download]
        drop_a_per = [float(round(sum(i) / len(i), 2)) if i else 0.0 for i in drop_a]
        drop_b_per = [float(round(sum(i) / len(i), 2)) if i else 0.0 for i in drop_b]
        signal_list, channel_list, mode_list, link_speed_list, rx_rate_list, bssid_list = self.get_signal_and_channel_data(self.input_devices_list)
        signal_list = [int(i) if str(i).lstrip('-').isdigit() else 0 for i in signal_list]

        # Storing individual device throughput data(download, upload, Rx % drop , Tx % drop) to dataframe after test stopped
        for i in range(len(download_throughput)):
            individual_df_data.extend([download_throughput[i], upload_throughput[i], drop_a_per[i], drop_b_per[i],
                                       avg_rtt[i][0] if avg_rtt[i] else 0, int(signal_list[i]), link_speed_list[i], rx_rate_list[i]])
        timestamp = datetime.now().strftime("%d/%m %I:%M:%S %p")

        # If it's the last iteration, append final metrics and 'Stopped' status
        if iteration + 1 == len(incremental_capacity_list):
            if self.rotation_enabled:
                individual_df_data.extend([round(sum(download_throughput), 2), round(sum(upload_throughput), 2), sum(drop_a_per), sum(drop_a_per), iteration + 1, timestamp,
                                           overall_start_time.strftime("%d/%m %I:%M:%S %p"), timestamp, 0, ', '.join(str(n) for n in incremental_capacity_list), stopped_row_angle, 'Stopped'])

            else:
                individual_df_data.extend([round(sum(download_throughput), 2), round(sum(upload_throughput), 2), sum(drop_a_per), sum(drop_a_per), iteration + 1, timestamp,
                                           overall_start_time.strftime("%d/%m %I:%M:%S %p"), timestamp, 0, ', '.join(str(n) for n in incremental_capacity_list), 'Stopped'])

        # If the test was stopped by the user, append metrics and 'Stopped' status
        elif test_stopped_by_user:
            if self.rotation_enabled:
                individual_df_data.extend([round(sum(download_throughput), 2), round(sum(upload_throughput), 2), sum(drop_a_per), sum(drop_a_per), iteration + 1, timestamp,
                                           overall_start_time.strftime("%d/%m %I:%M:%S %p"), timestamp, 0, ', '.join(str(n) for n in incremental_capacity_list), stopped_row_angle, 'Stopped'])
            else:
                individual_df_data.extend([round(sum(download_throughput), 2), round(sum(upload_throughput), 2), sum(drop_a_per), sum(drop_a_per), iteration + 1, timestamp,
                                           overall_start_time.strftime("%d/%m %I:%M:%S %p"), timestamp, 0, ', '.join(str(n) for n in incremental_capacity_list), 'Stopped'])

        # Otherwise, append metrics and 'Stopped' status with overall end time
        else:
            if self.rotation_enabled:
                individual_df_data.extend([round(sum(download_throughput),
                                                 2),
                                           round(sum(upload_throughput),
                                                 2),
                                           sum(drop_a_per),
                                           sum(drop_a_per),
                                           iteration + 1,
                                           timestamp,
                                           overall_start_time.strftime("%d/%m %I:%M:%S %p"),
                                           overall_end_time.strftime("%d/%m %I:%M:%S %p"),
                                           remaining_minutes_instrf,
                                           ', '.join(str(n) for n in incremental_capacity_list),
                                           stopped_row_angle,
                                           'Stopped'])
            else:
                individual_df_data.extend([round(sum(download_throughput),
                                                 2),
                                           round(sum(upload_throughput),
                                                 2),
                                           sum(drop_a_per),
                                           sum(drop_a_per),
                                           iteration + 1,
                                           timestamp,
                                           overall_start_time.strftime("%d/%m %I:%M:%S %p"),
                                           overall_end_time.strftime("%d/%m %I:%M:%S %p"),
                                           remaining_minutes_instrf,
                                           ', '.join(str(n) for n in incremental_capacity_list),
                                           'Stopped'])

        individual_df.loc[len(individual_df)] = individual_df_data
        if self.dowebgui:
            individual_df_for_webui.loc[len(individual_df_for_webui)] = individual_df_data

        # Save individual_df to CSV based on web GUI status
        if self.dowebgui:
            if self.group_name:
                individual_df_for_webui.to_csv('{}/{}_overall_throughput.csv'.format(runtime_dir, self.current_coordinate), index=False)
                individual_df.to_csv('{}_overall_throughput.csv', index=False)
            else:
                individual_df_for_webui.to_csv('{}/{}_throughput_data.csv'.format(runtime_dir, self.current_coordinate), index=False)
                individual_df.to_csv('{}_throughput_data.csv'.format(self.current_coordinate), index=False)
        else:
            individual_df.to_csv('{}_throughput_data.csv'.format(self.current_coordinate), index=False)

        # Update the running Web GUI JSON with list of coordinates completed.
        # If the webGUI already removed it (STOP), there's nothing to update.
        if self.dowebgui and self.robo_ip:
            try:
                with open(runtime_dir + "/../../Running_instances/{}_{}_running.json".format(self.ip, self.test_name),
                          'r') as file:
                    data = json.load(file)
                    coordinate_list = data['current_coordinate']
                    if self.current_coordinate not in coordinate_list:
                        coordinate_list.append(self.current_coordinate)
                    data['current_coordinate'] = coordinate_list
                with open(runtime_dir + "/../../Running_instances/{}_{}_running.json".format(self.ip, self.test_name), 'w') as file:
                    json.dump(data, file, indent=4)
            except (FileNotFoundError, ValueError):
                pass

        keys = list(connections_upload.keys())
        keys = list(connections_download.keys())

        for i in range(len(download_throughput)):
            connections_download.update({keys[i]: float(f"{(download_throughput[i]):.2f}")})
        for i in range(len(upload_throughput)):
            connections_upload.update({keys[i]: float(f"{(upload_throughput[i]):.2f}")})

        self.actual_monitoring_duration_seconds += (datetime.now() - start_time).total_seconds()
        return individual_df, test_stopped_by_user

    def perform_intended_load(self, iteration, incremental_capacity_list):
        """
        Configures the intended load for each connection endpoint based on the provided iteration and incremental capacity.

        """

        for k in self.cx_profile.created_cx.values():
            endp_side_a = {
                "alias": k[0],
                # # "shelf": side_a_shelf,
                # # "resource": side_a_resource,
                # # "port": side_a_info[2],
                # # "type": endp_type,
                "min_rate": int(int(self.cx_profile.side_a_min_bps) / int(incremental_capacity_list[iteration])),
                # # "max_rate": int(int(self.cx_profile.side_a_max_bps)/int(incremental_capacity_list[iteration])),
                # # "min_pkt": self.side_a_min_pdu,
                # # "max_pkt": self.side_a_max_pdu,
                # # "ip_port": ip_port_a,
                # # "multi_conn": self.mconn_A,
            }
            endp_side_b = {
                "alias": k[1],
                # # "shelf": side_b_shelf,
                # # "resource": side_b_resource,
                # # "port": side_b_info[2],
                # # "type": endp_type,
                "min_rate": int(int(self.cx_profile.side_b_min_bps) / int(incremental_capacity_list[iteration])),
                # # "max_rate": int(int(self.cx_profile.side_b_max_bps)/int(incremental_capacity_list[iteration])),
                # # "min_pkt": self.side_b_min_pdu,
                # # "max_pkt": self.side_b_max_pdu,
                # # "ip_port": ip_port_b,
                # # "multi_conn": self.mconn_B,
            }

            # POST endpoint configuration for side_a and side_b

            url = "/cli-json/add_endp"
            self.json_post(_req_url=url,
                           _data=endp_side_a,
                           # #   debug_=debug_,
                           # #  suppress_related_commands_=suppress_related_commands
                           )
            self.json_post(_req_url=url,
                           _data=endp_side_b,
                           # # debug_=debug_,
                           # # suppress_related_commands_=suppress_related_commands
                           )

    def check_incremental_list(self):
        """
        Checks and generates a list of incremental capacities for connections.

        """
        if (len(self.incremental_capacity) == 0 and self.do_interoperability is not True and self.incremental):
            self.incremental_capacity = input("Enter the incremental load to run the test:")

        cx_incremental_capacity_lists = []
        incremental_capacity_list_values = []
        device_list_length = len(self.mac_id_list)

        # Check if 'incremental_capacity' is not specified

        if len(self.incremental_capacity) == 0:
            incremental_capacity_1 = [device_list_length]

        elif device_list_length != 0 and len(self.incremental_capacity.split(",")) > 0:
            device_list_length = len(self.mac_id_list)
            incremental_capacity_length = len(self.incremental_capacity.split(","))

            # Handle single incremental capacity specification

            if incremental_capacity_length == 1:
                temp_incremental_capacity_list = []
                incremental_capacity = int(self.incremental_capacity.split(",")[0])

                # Generate incremental capacity list

                for i in range(incremental_capacity, device_list_length):
                    if i % incremental_capacity == 0:
                        temp_incremental_capacity_list.append(i)

                # Ensure the last capacity covers all devices

                if device_list_length not in temp_incremental_capacity_list:
                    temp_incremental_capacity_list.append(device_list_length)
                incremental_capacity_1 = temp_incremental_capacity_list

            # Handle multiple incremental capacities specification

            else:
                incremental_capacity_1 = self.incremental_capacity.split(",")
        # Generate lists of incremental capacities

        for i in range(len(incremental_capacity_1)):
            new_cx_list = []
            if i == 0:
                x = 1
            else:
                x = cx_incremental_capacity_lists[-1][-1] + 1
            for j in range(x, int(incremental_capacity_1[i]) + 1):
                new_cx_list.append(j)
            incremental_capacity_list_values.append(new_cx_list[-1])
            cx_incremental_capacity_lists.append(new_cx_list)

        # Check completeness: last capacity list should cover all devices
        if incremental_capacity_list_values[-1] == device_list_length:
            return True
        else:
            return False

    def get_incremental_capacity_list(self):
        """

        Generates lists of incremental capacities and connection names for the created connections.

        """

        cx_incremental_capacity_lists, cx_incremental_capacity_names_lists, incremental_capacity_list_values = [], [], []

        created_cx_lists_keys = list(self.cx_profile.created_cx.keys())
        device_list_length = len(created_cx_lists_keys)

        # Check if incremental capacity is not provided
        if len(self.incremental_capacity) == 0:
            incremental_capacity_1 = [device_list_length]

        # Check if device list is not empty and incremental capacity is provided
        elif device_list_length != 0 and len(self.incremental_capacity.split(",")) > 0:
            device_list_length = len(created_cx_lists_keys)
            incremental_capacity_length = len(self.incremental_capacity.split(","))

            # Handle case with a single incremental capacity value
            if incremental_capacity_length == 1:
                temp_incremental_capacity_list = []
                incremental_capacity = int(self.incremental_capacity.split(",")[0])

                # Calculate increments based on the provided capacity
                for i in range(incremental_capacity, device_list_length):
                    if i % incremental_capacity == 0:
                        temp_incremental_capacity_list.append(i)

                # Ensure the device list length itself is included in the increments
                if device_list_length not in temp_incremental_capacity_list:
                    temp_incremental_capacity_list.append(device_list_length)
                incremental_capacity_1 = temp_incremental_capacity_list

            # Handle case with multiple incremental capacity values
            else:
                incremental_capacity_1 = self.incremental_capacity.split(",")

        # Generate lists of incremental capacities and connection names

        for i in range(len(incremental_capacity_1)):
            new_cx_list = []
            new_cx_names_list = []
            if i == 0:
                x = 1
            else:
                x = cx_incremental_capacity_lists[-1][-1] + 1

            # Generate capacity list and corresponding names

            for j in range(x, int(incremental_capacity_1[i]) + 1):
                new_cx_list.append(j)
                new_cx_names_list.append(created_cx_lists_keys[j - 1])

            # Track the last capacity value for each list
            incremental_capacity_list_values.append(new_cx_list[-1])
            cx_incremental_capacity_lists.append(new_cx_list)
            cx_incremental_capacity_names_lists.append(new_cx_names_list)
        return cx_incremental_capacity_names_lists, cx_incremental_capacity_lists, created_cx_lists_keys, incremental_capacity_list_values

    INTENDED_LOAD_COLOR = "#2f80ed"

    def filter_direction_fields(self, fields):
        """Removes the fields that belong to the traffic direction that was not run, e.g. the
        upload fields in a Download-only test. Bidirectional tests keep every field.

        Args:
            fields (dict): {label: value} for a report card or table.

        Returns:
            dict: the same fields without the inactive direction's entries.

        Example:
            test_setup_info = self.filter_direction_fields(test_setup_info)
        """
        if self.direction not in ("Download", "Upload"):
            return fields
        excluded = ("upload", "(ul)", "ul score") if self.direction == "Download" else (
            "download", "(dl)", "dl score")
        excluded_drop = "avg drop % ul" if self.direction == "Download" else "avg drop % dl"
        return {label: value for label, value in fields.items()
                if label.strip().lower() != excluded_drop
                and not any(token in label.strip().lower() for token in excluded)}

    def intended_rates_mbps(self, incremental_capacity):
        """Works out the target (intended) throughput for one iteration. The configured rates are
        multiplied by the number of active clients, except for the wc_intended_load load type.

        Args:
            incremental_capacity (int): number of clients running in this iteration.

        Returns:
            tuple: (download_mbps, upload_mbps); the inactive direction is 0.0, and
            (None, None) is returned if the configured rates cannot be read as numbers.

        Example:
            intended_download, intended_upload = self.intended_rates_mbps(incremental_capacity_list[i])
        """
        try:
            upload_mbps = int(self.cx_profile.side_a_min_bps) / 1000000
            download_mbps = int(self.cx_profile.side_b_min_bps) / 1000000
        except (TypeError, ValueError):
            return None, None
        if self.load_type != "wc_intended_load":
            client_count = max(int(incremental_capacity or 0), 1)
            upload_mbps *= client_count
            download_mbps *= client_count
        if self.direction == "Download":
            upload_mbps = 0.0
        elif self.direction == "Upload":
            download_mbps = 0.0
        return download_mbps, upload_mbps

    def convert_to_table(self, configured_devices_check):
        """
        Returns usernames and their config status ('Pass' or 'Fail') as a dictionary.
        """
        return {
            "Username": list(configured_devices_check.keys()),
            "Configuration Status": ["Pass" if status else "Fail" for status in configured_devices_check.values()]
        }

    RSSI_BUCKET_ORDER = ["Excellent (-30 to -50)", "Good (-50 to -65)", "Fair (-65 to -75)", "Poor (< -75)"]

    @staticmethod
    def _parse_mbps(value):
        """Reads a rate like 9.5 or "9.5Mbps" as a number of Mbps.

        Args:
            value: the rate, as a number or as a string with or without "Mbps".

        Returns:
            float: the rate in Mbps, or 0.0 if it cannot be read.

        Example:
            rate = Throughput._parse_mbps("9.5Mbps")  # 9.5
        """
        try:
            return float(str(value).strip().replace("Mbps", "").replace("mbps", "").strip())
        except (TypeError, ValueError):
            return 0.0

    @classmethod
    def _throughput_ratio_to_score(cls, achieved, offered):
        """Scores the achieved throughput against the intended load on a 0-100 scale.

        Args:
            achieved: achieved rate in Mbps (number or "Mbps" string).
            offered: intended rate in Mbps (number or "Mbps" string).

        Returns:
            float: achieved as a percentage of offered, kept within 0-100 and rounded to 2 decimals.
            When nothing was offered: 100.0 if any traffic was achieved, else 0.0.

        Example:
            score = Throughput._throughput_ratio_to_score(95, 100)  # 95.0
        """
        achieved = cls._parse_mbps(achieved)
        offered = cls._parse_mbps(offered)
        if offered <= 0:
            return 100.0 if achieved > 0 else 0.0
        return max(0.0, min(100.0, round(achieved / offered * 100, 2)))

    def build_client_scores(self, offered_download, achieved_download, offered_upload, achieved_upload):
        """Scores each client's achieved throughput against its intended load and gives it a rating.
        Only the configured direction counts; bidirectional tests average the download and upload scores.

        Args:
            offered_download (list): intended download rate per client.
            achieved_download (list): achieved download rate per client.
            offered_upload (list): intended upload rate per client.
            achieved_upload (list): achieved upload rate per client.

        Returns:
            tuple: (dl_scores, ul_scores, overall_scores, ratings, rating_colors), one entry per client.

        Example:
            dl_scores, ul_scores, overall_scores, ratings, _ = self.build_client_scores(
                download_list, download_data, upload_list, upload_data)
        """
        dl_scores = [self._throughput_ratio_to_score(achieved, offered) for achieved, offered in zip(achieved_download, offered_download)]
        ul_scores = [self._throughput_ratio_to_score(achieved, offered) for achieved, offered in zip(achieved_upload, offered_upload)]
        if self.direction == "Download":
            overall_scores = dl_scores[:]
        elif self.direction == "Upload":
            overall_scores = ul_scores[:]
        else:
            overall_scores = [round((dl + ul) / 2, 2) for dl, ul in zip(dl_scores, ul_scores)]
        ratings, rating_colors = [], []
        for score in overall_scores:
            label, color = lf_report.classify_score_rating(score)
            ratings.append(label)
            rating_colors.append(color)
        return dl_scores, ul_scores, overall_scores, ratings, rating_colors

    # Interoperability test only: each client is rated against its own link rate, not against the offered load.
    # (minimum efficiency %, rating label, rating color), highest band first
    INTEROPERABILITY_RATING_BANDS = [(90, "Excellent", "#1e7e34"), (75, "Good", "#28a745"),
                                     (50, "Average", "#f1c40f"), (0, "Poor", "#e74c3c")]
    # Share of the link rate a client is expected to achieve over Wi-Fi, used for both TCP and UDP traffic
    INTEROPERABILITY_EFFICIENCY_FACTOR = 0.65
    # Points per client rating, averaged to get the overall rating: an average within 0.5 of a rating's points
    # gives that rating, i.e. Excellent (>= 3.5), Good (>= 2.5), Average (>= 1.5) or Poor
    INTEROPERABILITY_RATING_POINTS = {"Excellent": 4, "Good": 3, "Average": 2, "Poor": 1}

    def get_interoperability_efficiency(self, client_df, rate_column_prefix, achieved_throughput):
        """Calculates link rate, expected throughput, and efficiency % for download or upload.
        Returns (link_rate_mbps, expected_throughput_mbps, efficiency_percent).
        """
        rate_columns = [column for column in client_df.columns if column.startswith(rate_column_prefix)]
        rate_texts = [str(rate_value) for rate_value in client_df[rate_columns[0]].values.tolist()] if rate_columns else []
        link_rates_mbps = [round(rate_mbps, 1) for rate_mbps in (self._parse_mbps(rate_text.replace("Gbps", "")) * (1000 if "Gbps" in rate_text else 1)
                                                                 for rate_text in rate_texts) if rate_mbps > 0]
        link_rate = max(set(link_rates_mbps), key=link_rates_mbps.count) if link_rates_mbps else 0.0
        expected_throughput = round(link_rate * self.INTEROPERABILITY_EFFICIENCY_FACTOR, 1)
        efficiency_percent = round(self._parse_mbps(achieved_throughput) / expected_throughput * 100, 1) if expected_throughput else 0.0
        return link_rate, expected_throughput, efficiency_percent

    @staticmethod
    def get_interoperability_achieved_throughput(client_row):
        """Returns a client's achieved throughput (Mbps) from its table row: the one direction that ran,
        or download + upload in a bidirectional test.
        """
        return round(sum(value for column, value in client_row.items() if column.startswith("Achieved Throughput")), 2)

    def build_overall_test_verdict(self, report, download_data, upload_data, download_list, upload_list, devices):
        """Adds the "Overall Test Verdict" card: devices tested, intended vs. achieved load,
        load achievement percentage, and an overall rating. The rating is also kept in
        self.overall_rating for the Key Findings card.

        Args:
            report (lf_report): report to add the card to.
            download_data (list): achieved download rate per client.
            upload_data (list): achieved upload rate per client.
            download_list (list): intended download rate per client.
            upload_list (list): intended upload rate per client.
            devices (list): names of the devices tested.

        Example:
            self.build_overall_test_verdict(report, download_data=download_data, upload_data=upload_data,
                                            download_list=download_list, upload_list=upload_list,
                                            devices=devices_on_running)
        """
        intended_dl = sum(self._parse_mbps(rate) for rate in download_list) if self.direction != "Upload" else 0.0
        intended_ul = sum(self._parse_mbps(rate) for rate in upload_list) if self.direction != "Download" else 0.0
        achieved_dl = sum(self._parse_mbps(rate) for rate in download_data) if self.direction != "Upload" else 0.0
        achieved_ul = sum(self._parse_mbps(rate) for rate in upload_data) if self.direction != "Download" else 0.0
        dl_pct = round((achieved_dl / intended_dl) * 100, 2) if intended_dl else 0
        ul_pct = round((achieved_ul / intended_ul) * 100, 2) if intended_ul else 0
        overall_score = self._throughput_ratio_to_score(achieved_dl + achieved_ul, intended_dl + intended_ul)
        rating, rating_color = lf_report.classify_score_rating(overall_score)
        self.overall_rating = rating if (intended_dl + intended_ul) else None
        rating_html = "<span style='color:{color}; font-weight:800;'>{rating}</span>".format(
            color=rating_color, rating=rating)
        verdict_fields = {
            "Total Devices Tested": len(devices),
            "Intended Load (DL)": "{} Mbps".format(round(intended_dl, 1)),
            "Intended Load (UL)": "{} Mbps".format(round(intended_ul, 1)),
            "Achieved Load (DL)": "{} Mbps".format(round(achieved_dl, 1)),
            "Achieved Load (UL)": "{} Mbps".format(round(achieved_ul, 1)),
            "Load Achievement (DL)": "{}%".format(dl_pct),
            "Load Achievement (UL)": "{}%".format(ul_pct),
            "Overall Rating": rating_html,
        }
        report.build_info_card(
            title="Overall Test Verdict",
            items=[{"label": label, "value": value}
                   for label, value in self.filter_direction_fields(verdict_fields).items()])

    def add_test_summary_to_report(self, report, rssi_values=None):
        """Adds the "Key Findings" card: a few plain-English sentences about connectivity,
        packet loss, signal quality, and an overall verdict. Nothing is added when there is
        nothing to summarize.

        Args:
            report (lf_report): report to add the card to.
            rssi_values (list): client RSSI readings as positive numbers, e.g. 55 means -55 dBm.

        Example:
            self.add_test_summary_to_report(report, rssi_values=rssi_data)
        """
        summary = []
        has_issue = False

        # Connectivity
        wifi_analysis_stats = getattr(self, 'wifi_analysis_stats', None)
        wifi_analysis = getattr(self, 'wifi_analysis', None)
        if wifi_analysis_stats and wifi_analysis:
            try:
                devices, connect_attempt, disconnected, scanning, association_rejection, connected, remarks, cx_time = \
                    ClientAnalysis.stats_to_lists(wifi_analysis_stats)
                total_devices = len(devices)
                total_disconnects = sum(disconnected)
                affected = sum(1 for d in disconnected if d > 0)
                never_connected = sum(1 for phn_name in wifi_analysis_stats
                                      if wifi_analysis.is_last_event_disconnected(phn_name))
                plural = "" if total_devices == 1 else "s"
                if total_devices:
                    if not total_disconnects:
                        summary.append(
                            "All {total} client{s} maintained a stable wireless connection throughout the "
                            "test, with no disconnections observed.".format(total=total_devices, s=plural))
                    elif not never_connected:
                        summary.append(
                            "During the test, {affected} of {total} client{s} experienced {n} connect/disconnect "
                            "event(s) in total; every affected client was able to reconnect successfully by the "
                            "end of the test.".format(affected=affected, total=total_devices, n=total_disconnects, s=plural))
                    else:
                        has_issue = True
                        summary.append(
                            "During the test, {affected} of {total} client{s} experienced {n} connect/disconnect "
                            "event(s) in total; {never} of the affected client(s) did not reconnect by the end "
                            "of the test.".format(affected=affected, total=total_devices, n=total_disconnects,
                                                  never=never_connected, s=plural))
            except Exception as error:
                logger.warning("Test summary connectivity bullet could not be computed: %s", error)

        # Packet loss
        background_ping = getattr(self, 'background_ping', None)
        if background_ping and background_ping.bg_stats:
            rows = list(background_ping.bg_stats.values())
            loss_values = [row['loss_percent'] for row in rows if row['sent']]
            no_data = sum(1 for row in rows if not row['sent'])
            parts = []
            if loss_values:
                avg_loss = sum(loss_values) / len(loss_values)
                pinged = "{n} client{s} that sent pings".format(n=len(loss_values), s="" if len(loss_values) == 1 else "s")
                if avg_loss <= 0:
                    parts.append(
                        "no packet loss was observed on the background ping for the {pinged}, indicating "
                        "fully reliable communication under load".format(pinged=pinged))
                elif avg_loss < 2:
                    parts.append(
                        "packet loss was minimal, averaging {avg:.1f}% across the {pinged}, indicating "
                        "reliable communication under load".format(avg=avg_loss, pinged=pinged))
                elif avg_loss < 10:
                    parts.append(
                        "packet loss was moderate, averaging {avg:.1f}% across the {pinged}".format(avg=avg_loss, pinged=pinged))
                else:
                    has_issue = True
                    parts.append(
                        "packet loss was significant, averaging {avg:.1f}% across the {pinged}, indicating "
                        "unreliable communication under load".format(avg=avg_loss, pinged=pinged))
            if no_data:
                has_issue = True
                parts.append(
                    "{n} client{s} never sent a ping, so {pron} connectivity could not be verified".format(
                        n=no_data, s="" if no_data == 1 else "s", pron="its" if no_data == 1 else "their"))
            if parts:
                bullet = "; ".join(parts) + "."
                summary.append(bullet[0].upper() + bullet[1:])

        # Signal quality
        readings = [abs(rssi) for rssi in (rssi_values or []) if rssi]
        if readings:
            buckets = [self.RSSI_BUCKET_ORDER[0] if rssi <= 50 else self.RSSI_BUCKET_ORDER[1] if rssi <= 65
                       else self.RSSI_BUCKET_ORDER[2] if rssi <= 75 else self.RSSI_BUCKET_ORDER[3] for rssi in readings]
            weak = sum(1 for bucket in buckets if bucket in (self.RSSI_BUCKET_ORDER[2], self.RSSI_BUCKET_ORDER[3]))
            if not weak and getattr(self, 'overall_rating', None) in (lf_report.SCORE_RATING_BANDS[2][1],
                                                                      lf_report.SCORE_RATING_BANDS[3][1]):
                summary.append(
                    "Signal quality remained strong for all connected clients, so weak signal does not explain "
                    "the low throughput.")
            elif not weak:
                summary.append(
                    "Signal quality remained strong for all connected clients, ensuring throughput results "
                    "were not impacted by poor wireless conditions.")
            else:
                has_issue = True
                summary.append(
                    "{weak} of {total} client(s) experienced weak signal (Fair or Poor RSSI) during the "
                    "test, which may have impacted their throughput results.".format(weak=weak, total=len(buckets)))

        # Overall verdict
        overall_rating = getattr(self, 'overall_rating', None)
        if overall_rating in (lf_report.SCORE_RATING_BANDS[2][1], lf_report.SCORE_RATING_BANDS[3][1]):
            has_issue = True
        rating_text = ", with an overall rating of {}".format(overall_rating) if overall_rating else ""
        if summary:
            if has_issue:
                summary.append("Overall, the AP showed some instability or degraded performance during the test{}.".format(rating_text))
            else:
                summary.append("Overall, the AP demonstrated good performance and stable operation{}.".format(rating_text))

        if not summary:
            return
        try:
            items = "".join("<li style='font-size:14px; color:var(--ink); line-height:1.5;'>{}</li>".format(point)
                            for point in summary)
            report.set_custom_html(
                "<div class='info-card'><div class='info-card-header'>Key Findings</div>"
                "<ul style='margin:0; padding-left:20px; display:flex; flex-direction:column; "
                "gap:10px;'>{}</ul></div>".format(items))
            report.build_custom()
        except Exception as error:
            logger.warning("Test summary could not be added to the report: %s", error)

    def add_interoperability_verdict_and_key_findings(self, report, client_rows):
        """Adds the Overall Test Verdict and Key Findings cards for the interoperability report.
        Summarizes per-band throughput, receive drop, RSSI, any low-efficiency outlier, and overall rating.
        """
        get_achieved_throughput = self.get_interoperability_achieved_throughput
        total_clients = len(client_rows)

        def format_mbps(throughput_mbps):
            """Formats a throughput for a key finding: 10 Mbps or more without decimals (361), smaller values with one decimal (7.5)."""
            return "{:.0f}".format(throughput_mbps) if throughput_mbps >= 10 else "{:.1f}".format(throughput_mbps)

        def all_clients_text(client_count):
            """Returns "Both clients" for two clients, otherwise "All <client_count> clients", to start a key finding."""
            return "Both clients" if client_count == 2 else "All {} clients".format(client_count)

        highest_client = max(client_rows, key=get_achieved_throughput)
        lowest_client = min(client_rows, key=get_achieved_throughput)
        average_points = sum(self.INTEROPERABILITY_RATING_POINTS[client["Rating"]] for client in client_rows) / total_clients
        overall_rating = next((label for label, points in self.INTEROPERABILITY_RATING_POINTS.items() if average_points >= points - 0.5), "Poor")
        rating_colors = {label: color for _, label, color in self.INTEROPERABILITY_RATING_BANDS}
        device_count_per_os = Counter(client["Device Type"] for client in client_rows)
        report.build_info_card(title="Overall Test Verdict", items=[
            {"label": "Total Devices Tested",
             "value": "{} ({})".format(total_clients, ", ".join("{}: {}".format(os_name, count) for os_name, count in device_count_per_os.items()))},
            {"label": "Highest Peak Throughput", "value": "{} Mbps ({})".format(get_achieved_throughput(highest_client), highest_client["Device Name"])},
            {"label": "Lowest Peak Throughput", "value": "{} Mbps ({})".format(get_achieved_throughput(lowest_client), lowest_client["Device Name"])},
            {"label": "Overall Rating",
             "value": "<span style='color:{}; font-weight:800;'>{}</span>".format(rating_colors[overall_rating], overall_rating)},
        ])

        # Traffic completion. A band with one client, or whose clients all achieved the same throughput, shows a single value.
        clients_without_traffic = [client["Device Name"] for client in client_rows if get_achieved_throughput(client) <= 0]
        throughput_by_band = {}
        for client in client_rows:
            if get_achieved_throughput(client) > 0:
                throughput_by_band.setdefault(client["Band"] if client["Band"] != "-" else "an unknown band", []).append(get_achieved_throughput(client))
        band_phrases = []
        for band_index, (band, throughputs) in enumerate(sorted(throughput_by_band.items(), key=lambda item: -len(item[1]))):
            lowest_text, highest_text = format_mbps(min(throughputs)), format_mbps(max(throughputs))
            if len(throughputs) == 1:
                band_phrases.append("the client on {} achieved {} Mbps".format(band, highest_text))
            else:
                # The first band reads "clients on 5 GHz", the next ones "the 3 clients on 2.4 GHz"
                band_phrases.append("{} on {} {}".format(
                    "clients" if band_index == 0 else "the {} clients".format(len(throughputs)), band,
                    "each achieved {} Mbps".format(highest_text) if lowest_text == highest_text else "achieved {}–{} Mbps".format(lowest_text, highest_text)))
        band_ranges_text = ", while ".join(band_phrases)
        if total_clients == 1 and clients_without_traffic:
            key_findings = ["The client passed no traffic during its test run."]
        elif total_clients == 1:
            band, throughputs = next(iter(throughput_by_band.items()))
            key_findings = ["The client completed its test run and passed traffic, achieving {} Mbps on {}.".format(format_mbps(throughputs[0]), band)]
        elif not clients_without_traffic:
            key_findings = ["{} completed their test run and passed traffic. {}.".format(
                all_clients_text(total_clients), band_ranges_text[0].upper() + band_ranges_text[1:])]
        elif len(clients_without_traffic) == total_clients:
            key_findings = ["Neither client passed traffic during its test run." if total_clients == 2
                            else "None of the {} clients passed traffic during their test run.".format(total_clients)]
        else:
            key_findings = ["{} of {} clients passed no traffic during {} test run ({}). Of the rest, {}.".format(
                len(clients_without_traffic), total_clients, "its" if len(clients_without_traffic) == 1 else "their",
                ", ".join(clients_without_traffic), band_ranges_text)]

        # Receive drop: at or below 1% is minimal, up to 3% is still reliable, and only above 3% is high (an issue)
        rx_drop_per_client = [max(value for column, value in client.items() if column.startswith("Avg Rx Drop")) for client in client_rows]
        high_drop_clients = [(client["Device Name"], rx_drop) for client, rx_drop in zip(client_rows, rx_drop_per_client) if rx_drop > 3]
        minimal_drop_count = sum(1 for rx_drop in rx_drop_per_client if rx_drop <= 1)
        if total_clients == 1:
            if rx_drop_per_client[0] > 3:
                key_findings.append("Receive drop was {}%, above 3%, indicating less reliable data delivery under load.".format(rx_drop_per_client[0]))
            elif rx_drop_per_client[0] > 1:
                key_findings.append("Receive drop was {}%, at or below 3%, indicating reliable data delivery under load.".format(rx_drop_per_client[0]))
            else:
                key_findings.append("Receive drop was minimal at {}%, indicating reliable data delivery under load.".format(rx_drop_per_client[0]))
        elif minimal_drop_count == total_clients:
            key_findings.append("Receive drop was minimal, with {} at or below 1%, indicating reliable data delivery "
                                "under load.".format(all_clients_text(total_clients).lower()))
        elif not high_drop_clients and minimal_drop_count:
            # e.g. "Receive drop was minimal, with 13 of 17 clients at or below 1% and none above 3%, ..."
            key_findings.append("Receive drop was minimal, with {} of {} clients at or below 1% and none above 3%, indicating reliable "
                                "data delivery under load.".format(minimal_drop_count, total_clients))
        elif not high_drop_clients:
            key_findings.append("Receive drop stayed at or below 3%, with {} between 1% and 3%, indicating reliable data delivery "
                                "under load.".format(all_clients_text(total_clients).lower()))
        elif len(high_drop_clients) == total_clients:
            lowest_drop, highest_drop = min(rx_drop_per_client), max(rx_drop_per_client)
            key_findings.append("{} had receive drop above 3% ({}), indicating less reliable data delivery under load.".format(
                all_clients_text(total_clients),
                "{}%".format(highest_drop) if lowest_drop == highest_drop else "{}–{}%".format(lowest_drop, highest_drop)))
        else:
            other_client_count = total_clients - len(high_drop_clients)
            key_findings.append("{} of {} clients had receive drop above 3% ({}), indicating less reliable data delivery under load; "
                                "the other {} stayed at or below 3%.".format(
                                    len(high_drop_clients), total_clients,
                                    ", ".join("{} {}%".format(device_name, rx_drop) for device_name, rx_drop in high_drop_clients),
                                    "client" if other_client_count == 1 else "{} clients".format(other_client_count)))

        # Signal quality, shown as one RSSI when all clients had the same signal, otherwise strongest to weakest, e.g. "-35 to -46 dBm"
        rssi_values = [client["RSSI (dBm)"] for client in client_rows if client["RSSI (dBm)"] != ""]
        if rssi_values:
            weak_rssi_values = [rssi for rssi in rssi_values if rssi < -65]
            strongest_rssi, weakest_rssi = max(rssi_values), min(rssi_values)
            rssi_range_text = ("{} dBm".format(strongest_rssi) if strongest_rssi == weakest_rssi
                               else "{} to {} dBm".format(strongest_rssi, weakest_rssi))
            if not weak_rssi_values:
                key_findings.append("Signal quality remained strong for {} ({}), ensuring throughput results were not impacted by poor "
                                    "wireless conditions.".format({1: "the client", 2: "both clients"}.get(total_clients, "all clients"), rssi_range_text))
            elif total_clients == 1:
                key_findings.append("The client had a weak signal ({}), which may have impacted its throughput results.".format(rssi_range_text))
            elif len(weak_rssi_values) == len(rssi_values):
                key_findings.append("{} had a weak signal ({}), which may have impacted their throughput results.".format(
                    all_clients_text(len(rssi_values)), rssi_range_text))
            else:
                key_findings.append("{} of {} clients had a weak signal (below -65 dBm), which may have impacted {} throughput results.".format(
                    len(weak_rssi_values), len(rssi_values), "its" if len(weak_rssi_values) == 1 else "their"))

        # Outlier. Clients that passed no traffic are already named in the traffic point, so they are not compared.
        clients_with_traffic = [client for client in client_rows if get_achieved_throughput(client) > 0]
        good_signal_clients = [client for client in clients_with_traffic if client["RSSI (dBm)"] != "" and client["RSSI (dBm)"] >= -65]
        outlier = None
        if len(clients_with_traffic) >= 2:
            outlier = (min(good_signal_clients, key=lambda client: client["Efficiency (%)"]) if good_signal_clients
                       else min(clients_with_traffic, key=get_achieved_throughput))
        if outlier is not None and outlier["Rating"] in ("Average", "Poor") and good_signal_clients:
            # "the strongest Windows signal" when no other client of the same OS had a stronger signal
            same_os_rssi_values = [client["RSSI (dBm)"] for client in client_rows
                                   if client["Device Type"] == outlier["Device Type"] and client["RSSI (dBm)"] != ""]
            key_findings.append("{} was the one outlier, reaching {} Mbps ({}% efficiency) despite {}, and should be rechecked.".format(
                outlier["Device Name"], format_mbps(get_achieved_throughput(outlier)), outlier["Efficiency (%)"],
                "the strongest {} signal".format(outlier["Device Type"])
                if len(same_os_rssi_values) > 1 and outlier["RSSI (dBm)"] == max(same_os_rssi_values)
                else "a strong signal ({} dBm)".format(outlier["RSSI (dBm)"])))
        elif outlier is not None and outlier["Rating"] in ("Average", "Poor"):
            key_findings.append("{} was the one outlier, with the lowest throughput of {} Mbps ({}% efficiency){}, and should be rechecked.".format(
                outlier["Device Name"], format_mbps(get_achieved_throughput(outlier)), outlier["Efficiency (%)"],
                " on a weak signal ({} dBm)".format(outlier["RSSI (dBm)"]) if outlier["RSSI (dBm)"] != "" else ""))

        # Overall result: summarize overall rating and whether clients passed traffic.
        has_issue = bool(clients_without_traffic)
        if total_clients == 1:
            efficiency_text = " ({}% against the client's link rate)".format(client_rows[0]["Efficiency (%)"])
            operation_text = ", but the client did not pass traffic reliably" if has_issue else " and stable operation for the client"
        else:
            efficiency_text = ""
            operation_text = (", but not all clients passed traffic reliably" if has_issue
                              else " and stable operation across {} clients".format("both" if total_clients == 2 else "all"))
        key_findings.append("Overall, the AP demonstrated {} throughput efficiency{}{}.".format(
            overall_rating.lower(), efficiency_text, operation_text))
        # Same card as the throughput report's Key Findings
        try:
            report.set_custom_html(
                "<div class='info-card'><div class='info-card-header'>Key Findings</div>"
                "<ul style='margin:0; padding-left:20px; display:flex; flex-direction:column; gap:10px;'>{}</ul></div>".format(
                    "".join("<li style='font-size:14px; color:var(--ink); line-height:1.5;'>{}</li>".format(key_finding) for key_finding in key_findings)))
            report.build_custom()
        except Exception as error:
            logger.warning("Key Findings could not be added to the report: %s", error)

    def add_bandsteering_summary_to_report(self, report, df):
        """Adds the "Overall Band Steer Events Occurred Per Client" pie chart to the report,
        showing how many band-steer events each client had during the test.

        Args:
            report (lf_report): report to add the chart to.
            df (pd.DataFrame): monitoring dataframe with per-client BSSID columns.

        Example:
            self.add_bandsteering_summary_to_report(report, df)
        """
        event_counts = {}
        for col in (c for c in df.columns if c.startswith("BSSID")):
            device_name = col.split()[-1]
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
        pie = lf_pie_graph(
            _data_set=list(event_counts.values()),
            _label=list(event_counts.keys()),
            _graph_title="Overall Band Steer Events Occurred Per Client",
            _graph_image_name="bandsteer_events_summary",
            _label_formatter="{c}",
        )
        report.set_graph_image(pie.build_pie_graph())
        report.build_graph()

    def get_bandsteering_stats(self, report=None, df=None, data1=None):
        """
        Retrieves and adds bandsteering statistics to the report.

        This function processes the given dataframe to detect BSSID changes
        (transitions) per device, maps them with corresponding channels,
        and correlates them with robot movement (coordinates and timestamps).
        It generates bar graphs for BSSID change counts and tabular reports
        for band steering events.

        Args:
            report: Report object used to build graphs and tables.
            df (pd.DataFrame): Input dataframe containing timestamp, BSSID,
                            channel, and coordinate data.

        Returns:
            None
        """

        # df = pd.DataFrame({
        #     'TIMESTAMP': [
        #         '27/01 11:26:39 PM',
        #         '27/01 11:26:45 PM',
        #         '27/01 11:26:51 PM',
        #         '27/01 11:26:57 PM',
        #         '27/01 11:27:02 PM',
        #         '27/01 11:27:14 PM',
        #         '27/01 11:27:20 PM',
        #         '27/01 11:27:26 PM',
        #     ],

        #     'BSSID 1.15 Lin ubuntu24': [
        #         '94:A6:7E:74:26:22',
        #         '94:A6:7E:74:26:22',
        #         'AA:BB:CC:DD:EE:FF',
        #         'AA:BB:CC:DD:EE:FF',
        #         '94:A6:7E:74:26:22',
        #         '94:A6:7E:74:26:22',
        #         '11:22:33:44:55:66',
        #         '11:22:33:44:55:66',
        #     ],

        #     'BSSID 1.16 Lin lin34': [
        #         '94:A6:7E:74:26:22',
        #         '94:A6:7E:74:26:22',
        #         '94:A6:7E:74:26:22',
        #         '94:A6:7E:74:26:22',
        #         '94:A6:7E:74:26:22',
        #         '94:A6:7E:74:26:22',
        #         '11:22:33:44:55:66',
        #         '11:22:33:44:55:66',
        #     ],

        #     'Channel 1.15 Lin ubuntu24': [1, 1, 6, 6, 1, 1, 11, 11],
        #     'Channel1.16 Lin lin34': [36, 36, 36, 36, 36, 36, 44, 44],

        #     'From Coordinate': ['A'] * 8,
        #     'To Coordinate': ['B'] * 8
        # })

        bssid_cols = [c for c in df.columns if c.startswith("BSSID")]
        channel_cols = [c for c in df.columns if c.startswith("Channel")]

        bssid_to_channel = {
            bssid_col: next(
                ch for ch in channel_cols
                if ch.replace("Channel", "").strip() ==
                bssid_col.replace("BSSID", "").strip()
            )
            for bssid_col in bssid_cols
        }

        for col in bssid_cols:

            channel_col = bssid_to_channel[col]

            # A steer moves between two tracked BSSIDs, so both the previous and current row must be one of them.
            bssid_series = df[col].astype(object)
            previous_bssid = bssid_series.shift()
            previous_channel = df[channel_col].astype(object).shift()
            steered = bssid_series != previous_bssid
            if self.bssids:
                # LANforge reports the AP in whatever case the driver gives it, so compare normalised.
                wanted = {bssid.strip().lower() for bssid in self.bssids}
                normalised = bssid_series.map(lambda bssid: str(bssid).strip().lower())
                steered &= normalised.shift().isin(wanted) & normalised.isin(wanted)
            else:
                steered &= previous_bssid.notna() & (previous_bssid != '-') & (bssid_series != '-')
            filtered_df = df.loc[steered]

            from_bssid_list = previous_bssid[steered].tolist()
            bssid_list = filtered_df[col].tolist()
            from_channel_list = previous_channel[steered].tolist()
            channel_list = filtered_df[channel_col].tolist()
            timestamp_list = filtered_df['TIMESTAMP'].tolist()
            from_coordinate_list = filtered_df['From Coordinate'].tolist()
            to_coordinate_list = filtered_df['To Coordinate'].tolist()
            bssid_counts = Counter(bssid_list)

            x_axis = list(bssid_counts.keys())      # BSSID values
            y_axis = [[float(i)] for i in list(bssid_counts.values())]
            if len(self.bssids) > 0:
                steered_counts = Counter(str(bssid).strip().lower() for bssid in bssid_list)
                x_axis = self.bssids
                y_axis = [[float(steered_counts.get(bssid.strip().lower(), 0))] for bssid in self.bssids]
            device_name = col.replace('BSSID ', '')
            device_name = col.split()[-1]
            report.set_obj_html(
                _obj_title=f"BSSID change count of the {device_name}",
                _obj=" ")
            report.build_objective()
            graph = lf_bar_graph(_data_set=y_axis,
                                 _xaxis_name="BSSID",
                                 _yaxis_name="Number of Changes",
                                 # _xaxis_categories = [", ".join(x_axis)],
                                 _xaxis_categories=[""],
                                 _xaxis_label=x_axis,
                                 _graph_image_name=f"bssid_change_count_{device_name}",
                                 _label=x_axis,
                                 _xaxis_step=1,
                                 _graph_title=f"BSSID change count – {device_name}",
                                 _title_size=16,
                                 _color_edge='black',
                                 _bar_width=0.15,
                                 _figsize=(18, 6),
                                 _legend_loc="best",
                                 _legend_box=(1.0, 1.0),
                                 _dpi=96,
                                 _show_bar_value=True,
                                 _enable_csv=True,
                                 _color=['orange', 'lightcoral', 'steelblue', 'lightgrey'],
                                 _color_name=['orange', 'lightcoral', 'steelblue', 'lightgrey'],

                                 )

            graph_png = graph.build_bar_graph()
            report.set_graph_image(graph_png)
            # need to move the graph image to the results directory
            report.move_graph_image()
            report.set_csv_filename(graph.graph_image_name)
            report.move_csv_file()
            report.build_graph()

            report.set_obj_html(
                _obj_title=f"Band Steering Results for {device_name}",
                _obj=" ")
            report.build_objective()
            table_df = {
                "Timestamp": timestamp_list,
                "From BSSID": from_bssid_list,
                "To BSSID": bssid_list,
                "From Channel": from_channel_list,
                "To Channel": channel_list,
                "From Coordinate": from_coordinate_list,
                "To Coordinate": to_coordinate_list
            }
            table_df = pd.DataFrame(table_df)
            report.set_table_dataframe(table_df)
            report.build_table()

    def get_roaming_stats(self, report=None, df=None, data1=None):
        """
        Builds the roaming events table and the roam-count chart. A BSSID change to a
        different node (self.bssid_to_node) is a roam; a BSSID change within the same
        node (a band change) is a band steer. Both show up in the events table, tagged
        by an "Event Type" column; only roams count toward the roam-count chart.
        """
        bssid_cols = [c for c in df.columns if c.startswith("BSSID")]
        channel_cols = [c for c in df.columns if c.startswith("Channel")]

        bssid_to_channel = {
            bssid_col: next(
                ch for ch in channel_cols
                if ch.replace("Channel", "").strip() ==
                bssid_col.replace("BSSID", "").strip()
            )
            for bssid_col in bssid_cols
        }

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

            channel_col = bssid_to_channel[col]

            bssid_series = df[col].astype(object)
            previous_bssid = bssid_series.shift()
            previous_channel = df[channel_col].astype(object).shift()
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
            from_channel_list = previous_channel[transitioned].tolist()
            channel_list = filtered_df[channel_col].tolist()
            timestamp_list = filtered_df['TIMESTAMP'].tolist()
            from_coordinate_list = filtered_df['From Coordinate'].tolist()
            to_coordinate_list = filtered_df['To Coordinate'].tolist()
            event_type_list = ["Roaming" if is_roam else "Band Steering" for is_roam in roamed[transitioned].tolist()]

            node_counts = Counter(node_series[roamed].tolist())
            device_name = col.split()[-1]
            device_names.append(device_name)
            combined_counts.append([float(node_counts.get(node, 0)) for node in node_names])

            per_device_tables.append((device_name, {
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
                                 _force_series_colors=True,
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
            resolved_ports = set(devices)
            devices = [port_to_name.get(port_name, port_name) for port_name in devices]

            categories = ["Disconnected", "Scans", "Association Attempts", "Association Rejected", "Connected"]
            totals = [sum(disconnected), sum(scanning), sum(connect_attempt), sum(association_rejection), sum(connected)]

            for port_name in self.input_devices_list:
                if port_name in resolved_ports:
                    continue
                devices.append(port_to_name.get(port_name, port_name))
                connect_attempt.append("N/A")
                disconnected.append("N/A")
                scanning.append("N/A")
                association_rejection.append("N/A")
                connected.append("N/A")
            # Colors per connection event
            colors = ['#e74c3c', '#f1c40f', '#e67e22', '#95a5a6', '#27ae60']

            report.set_obj_html(
                _obj_title="Client Connectivity Event Summary",
                _obj="This graph summarizes connection-related events observed during the throughput test. "
                     "These metrics provide insight into client stability and wireless connectivity performance.")
            report.build_objective()
            # One series per event for the legend
            data_set = [[value if index == series_index else 0 for index, value in enumerate(totals)]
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
            report.set_csv_filename(graph.graph_image_name)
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

    def generate_report(self, iterations_before_test_stopped_by_user, incremental_capacity_list, data=None, data1=None, report_path='', result_dir_name='Throughput_Test_report',
                        selected_real_clients_names=None, iot_summary=None):

        if self.do_interoperability:
            result_dir_name = "Interoperability_Test_report"

        self.ssid_list = self.get_ssid_list(self.input_devices_list)
        self.signal_list, self.channel_list, self.mode_list, self.link_speed_list, rx_rate_list, self.bssid_list = self.get_signal_and_channel_data(self.input_devices_list)

        if selected_real_clients_names is not None:
            self.num_stations = selected_real_clients_names

        # Initialize the report object
        if self.do_interoperability is False:
            report = lf_report(_output_pdf="throughput.pdf", _output_html="throughput.html", _path=report_path,
                               _results_dir_name=result_dir_name)
            report_path = report.path
            report_path_date_time = report.path_date_time
            # df.to_csv(os.path.join(report_path_date_time, 'throughput_data.csv'))
            # For groups and profiles configuration through webgui
            if self.dowebgui is True and self.group_name:
                shutil.move('overall_throughput.csv', report_path_date_time)
            elif self.is_continuous_run and self.dowebgui:
                pass
            else:
                shutil.move('throughput_data.csv', report_path_date_time)
            logger.info("path: {}".format(report_path))
            logger.info("path_date_time: {}".format(report_path_date_time))
            report.set_title("LANforge Interop<br>Throughput Test<br>"
                             "<span style='font-size:0.45em; font-weight:400;'>(Real Client Performance Validation)</span>")
            report.build_banner()

            # Test Overview
            if iot_summary:
                report.set_obj_html(
                    _obj_title="Test Overview",
                    _obj=(
                        "The Candela Throughput Test Including IoT Devices is designed to evaluate an Access Point’s performance "
                        "and client handling capability across both Real clients (Android, Windows, Linux, MacBook, iOS) and IoT devices "
                        "(controlled via Home Assistant). This test measures overall network throughput, per-client throughput, and task "
                        "execution performance while the number of connected clients is gradually increasing in user-defined steps. "
                        "For Real clients, the test captures upstream and downstream throughput to ensure fair airtime distribution and validate "
                        "that the AP scales efficiently without significant performance degradation as more stations are added. "
                        "For IoT clients, the test concurrently executes device-specific actions (e.g., camera streaming, switch toggling, lock/unlock) "
                        "and monitors success rate, latency, and failure rate, ensuring the AP can reliably support multiple IoT devices alongside Real clients."
                    )
                )
            elif self.do_roaming:
                report.set_obj_html(
                    _obj_title="Test Overview",
                    _obj=(
                        "The Candela Throughput with Roaming Test evaluates an Access Point's ability to deliver "
                        "consistent throughput and maintain seamless client connectivity during roaming. Real "
                        "client devices generate continuous traffic while moving between the coverage areas of "
                        "multiple APs. "
                        "The test measures key performance indicators including throughput, roaming success, "
                        "RSSI, packet loss, and client connectivity to verify that the APs provide uninterrupted service "
                        "and smooth handoffs throughout the test. "
                        "An optimally performing AP deployment should enable clients to roam seamlessly between "
                        "APs with minimal latency, stable throughput, and negligible packet loss, ensuring consistent "
                        "user experience."
                    )
                )
            else:
                report.set_obj_html(_obj_title="Test Overview",
                                    _obj="The Candela throughput test is designed to measure an Access Point’s client capacity and performance"  # noqa: E501
                                    " when handling different types of real clients, such as Android, Linux, Windows, and iOS. The test allows"  # noqa: E501
                                    " the user to increase the number of clients in user-defined steps for each test iteration and measure the"  # noqa: E501
                                    " per-client and overall throughput for each trial. The expected behavior is for the AP to be able to handle"  # noqa: E501
                                    " several stations (within the limitations of the AP specifications) and ensure that all clients receive a"  # noqa: E501
                                    " fair amount of airtime in both upstream and downstream directions. An AP that scales well should not show"  # noqa: E501
                                    " a significant decrease in overall throughput as more real clients are added.")
            report.build_objective()

            # Initialize counts and lists for device types
            android_devices, windows_devices, linux_devices, mac_devices, ios_devices = 0, 0, 0, 0, 0
            all_devices_names = []
            device_type = []
            packet_size_text = ''
            total_devices = ""
            if self.cx_profile.side_a_min_pdu == -1:
                packet_size_text = 'AUTO'
            else:
                packet_size_text = str(self.cx_profile.side_a_min_pdu) + ' Bytes'
            # Determine load type name based on self.load_type
            if self.load_type == "wc_intended_load":
                load_type_name = "Intended Load"
            else:
                load_type_name = "Per Client Load"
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
                    mac_devices += 1
                elif 'iOS' in split_device_name:
                    all_devices_names.append(split_device_name[2] + ("(iOS)"))
                    device_type.append("iOS")
                    ios_devices += 1

            # Build total_devices string based on counts
            if android_devices > 0:
                total_devices += f" Android({android_devices})"
            if windows_devices > 0:
                total_devices += f" Windows({windows_devices})"
            if linux_devices > 0:
                total_devices += f" Linux({linux_devices})"
            if mac_devices > 0:
                total_devices += f" Mac({mac_devices})"
            if ios_devices > 0:
                total_devices += f" iOS({ios_devices})"

            # Determine incremental_capacity_data based on self.incremental_capacity
            if self.gave_incremental:
                incremental_capacity_data = "No Incremental values provided"
            elif len(self.incremental_capacity) == 1:
                if len(incremental_capacity_list) == 1:
                    incremental_capacity_data = str(self.incremental_capacity[0])
                else:
                    incremental_capacity_data = ','.join(map(str, incremental_capacity_list))
            elif (len(self.incremental_capacity) > 1):
                self.incremental_capacity = self.incremental_capacity.split(',')
                incremental_capacity_data = ', '.join(self.incremental_capacity)
            else:
                incremental_capacity_data = "None"

            # Construct test_setup_info dictionary for test setup table
            if self.group_name:
                group_names = ', '.join(self.configdevices.keys())
                profile_names = ', '.join(self.configdevices.values())
                configmap = "Groups:" + group_names + " -> Profiles:" + profile_names
                test_setup_info = {
                    "Test name": self.test_name,
                    "Configuration": configmap,
                    "Traffic Duration in minutes": round(int(self.test_duration) * len(incremental_capacity_list) / 60, 2),
                    "Traffic Type": (self.traffic_type.strip("lf_")).upper(),
                    "Traffic Direction": self.direction,
                    "Upload Rate(Mbps)": str(round(int(self.cx_profile.side_a_min_bps) / 1000000, 2)) + "Mbps",
                    "Download Rate(Mbps)": str(round(int(self.cx_profile.side_b_min_bps) / 1000000, 2)) + "Mbps",
                    "Load Type": load_type_name,
                    "Packet Size": packet_size_text
                }
            else:
                test_setup_info = {
                    "Test name": self.test_name,
                    "Traffic Duration in minutes": round(int(self.test_duration) * len(incremental_capacity_list) / 60, 2),
                    "Traffic Type": (self.traffic_type.strip("lf_")).upper(),
                    "Traffic Direction": self.direction,
                    "Upload Rate(Mbps)": str(round(int(self.cx_profile.side_a_min_bps) / 1000000, 2)) + "Mbps",
                    "Download Rate(Mbps)": str(round(int(self.cx_profile.side_b_min_bps) / 1000000, 2)) + "Mbps",
                    "Load Type": load_type_name,
                    "Packet Size": packet_size_text
                }
            # continuous robot run: no fixed duration, show the points and cycles
            if self.is_continuous_run:
                del test_setup_info["Traffic Duration in minutes"]
                test_setup_info["Coordinates"] = self.coordinate_list
                test_setup_info["Total Cycles"] = self.total_cycles

            if iot_summary:
                test_setup_info = with_iot_params_in_table(test_setup_info, iot_summary)

            # Increment details last
            if incremental_capacity_data != "None":
                test_setup_info["Increment"] = incremental_capacity_data

            # Loop through iterations and build graphs, tables for each iteration
            for i in range(len(iterations_before_test_stopped_by_user)):
                # rssi_signal_data=[]
                devices_on_running = []
                download_data = []
                upload_data = []
                upload_drop = []
                download_drop = []
                devices_data_to_create_bar_graph = []
                # signal_data=[]
                direction_in_table = []
                packet_size_in_table = []
                upload_list, download_list = [], []
                rssi_data = []
                data_iter = data[data['Iteration'] == i + 1]
                avg_rtt_data = []

                if data_iter.empty:
                    logger.warning("Skipping report section for iteration %s because no monitoring data was collected.", i + 1)
                    continue

                # for sig in self.signal_list[0:int(incremental_capacity_list[i])]:
                #     signal_data.append(int(sig)*(-1))
                # rssi_signal_data.append(signal_data)

                # Fetch devices_on_running from real_client_list
                for j in range(data1[i][-1]):
                    devices_on_running.append(self.real_client_list[j].split(" ")[-1])

                # Fetch download_data and upload_data based on load_type and direction
                for k in devices_on_running:
                    # individual_device_data=[]

                    # Checking individual device download and upload rate by searching device name in dataframe
                    columns_with_substring = [col for col in data_iter.columns if k in col]
                    filtered_df = data_iter[columns_with_substring]
                    download_col = filtered_df[[col for col in filtered_df.columns if "Download" in col][0]].values.tolist()
                    upload_col = filtered_df[[col for col in filtered_df.columns if "Upload" in col][0]].values.tolist()
                    upload_drop_col = filtered_df[[col for col in filtered_df.columns if "Tx % Drop" in col][0]].values.tolist()
                    download_drop_col = filtered_df[[col for col in filtered_df.columns if "Rx % Drop " in col][0]].values.tolist()
                    rssi_col = filtered_df[[col for col in filtered_df.columns if "RSSI" in col][0]].values.tolist()
                    if self.load_type == "wc_intended_load":
                        if self.direction == "Bi-direction":

                            # Append average download and upload data from filtered dataframe
                            download_data.append(round(sum(download_col) / len(download_col), 2))
                            upload_data.append(round(sum(upload_col) / len(upload_col), 2))
                            # Append average upload and download drop from filtered dataframe
                            upload_drop.append(round(sum(upload_drop_col) / len(upload_drop_col), 2))
                            download_drop.append(round(sum(download_drop_col) / len(download_drop_col), 2))
                            rssi_data.append(round(sum(rssi_col) / len(rssi_col)) * -1)
                            avg_rtt_data.append(round(filtered_df[[col for col in filtered_df.columns if "Average RTT " in col][0]].loc[lambda rtt: rtt > 0].mean(), 2)
                                                if (filtered_df[[col for col in filtered_df.columns if "Average RTT " in col][0]] > 0).any() else 0)
                            # Calculate and append upload and download throughput to lists
                            upload_list.append(str(round((int(self.cx_profile.side_a_min_bps) / 1000000) / int(incremental_capacity_list[i]), 2)))
                            download_list.append(str(round((int(self.cx_profile.side_b_min_bps) / 1000000) / int(incremental_capacity_list[i]), 2)))
                            if self.cx_profile.side_a_min_pdu == -1:
                                packet_size_in_table.append('AUTO')
                            else:
                                packet_size_in_table.append(self.cx_profile.side_a_min_pdu)
                            direction_in_table.append(self.direction)

                        elif self.direction == 'Download':

                            # Append average download data from filtered dataframe
                            download_data.append(round(sum(download_col) / len(download_col), 2))

                            # Append 0 for upload data
                            upload_data.append(0)

                            rssi_data.append(round(sum(rssi_col) / len(rssi_col)) * -1)

                            # Calculate and append upload and download throughput to lists
                            upload_list.append(str(round((int(self.cx_profile.side_a_min_bps) / 1000000) / int(incremental_capacity_list[i]), 2)))
                            download_list.append(str(round((int(self.cx_profile.side_b_min_bps) / 1000000) / int(incremental_capacity_list[i]), 2)))
                            avg_rtt_data.append(round(filtered_df[[col for col in filtered_df.columns if "Average RTT " in col][0]].loc[lambda rtt: rtt > 0].mean(), 2)
                                                if (filtered_df[[col for col in filtered_df.columns if "Average RTT " in col][0]] > 0).any() else 0)
                            # Append average download drop data from filtered dataframe

                            download_drop.append(round(sum(download_drop_col) / len(download_drop_col), 2))
                            if self.cx_profile.side_a_min_pdu == -1:
                                packet_size_in_table.append('AUTO')
                            else:
                                packet_size_in_table.append(self.cx_profile.side_a_min_pdu)
                            direction_in_table.append(self.direction)

                        elif self.direction == 'Upload':

                            # Calculate and append upload and download throughput to lists
                            upload_list.append(str(round((int(self.cx_profile.side_a_min_bps) / 1000000) / int(incremental_capacity_list[i]), 2)))
                            download_list.append(str(round((int(self.cx_profile.side_b_min_bps) / 1000000) / int(incremental_capacity_list[i]), 2)))

                            rssi_data.append(round(sum(rssi_col) / len(rssi_col)) * -1)

                            # Append Average upload data from filtered dataframe
                            upload_data.append(round(sum(upload_col) / len(upload_col), 2))
                            # Append 0 for download data
                            download_data.append(0)
                            # Append average upload drop data from filtered dataframe
                            upload_drop.append(round(sum(upload_drop_col) / len(upload_drop_col), 2))
                            avg_rtt_data.append(round(filtered_df[[col for col in filtered_df.columns if "Average RTT " in col][0]].loc[lambda rtt: rtt > 0].mean(), 2)
                                                if (filtered_df[[col for col in filtered_df.columns if "Average RTT " in col][0]] > 0).any() else 0)

                            if self.cx_profile.side_a_min_pdu == -1:
                                packet_size_in_table.append('AUTO')
                            else:
                                packet_size_in_table.append(self.cx_profile.side_a_min_pdu)
                            direction_in_table.append(self.direction)

                    else:

                        if self.direction == "Bi-direction":
                            # Append average download and upload data from filtered dataframe
                            download_data.append(round(sum(download_col) / len(download_col), 2))
                            upload_data.append(round(sum(upload_col) / len(upload_col), 2))
                            # Append average download and upload drop data from filtered dataframe
                            upload_drop.append(round(sum(upload_drop_col) / len(upload_drop_col), 2))
                            download_drop.append(round(sum(download_drop_col) / len(download_drop_col), 2))
                            # upload_data.append(filtered_df[[col for col in  filtered_df.columns if "Upload" in col][0]].values.tolist()[-1])
                            rssi_data.append(round(sum(rssi_col) / len(rssi_col)) * -1)
                            avg_rtt_data.append(round(filtered_df[[col for col in filtered_df.columns if "Average RTT " in col][0]].loc[lambda rtt: rtt > 0].mean(), 2)
                                                if (filtered_df[[col for col in filtered_df.columns if "Average RTT " in col][0]] > 0).any() else 0)

                            # Calculate and append upload and download throughput to lists
                            upload_list.append(str(round(int(self.cx_profile.side_a_min_bps) / 1000000, 2)))
                            download_list.append(str(round(int(self.cx_profile.side_b_min_bps) / 1000000, 2)))

                            if self.cx_profile.side_a_min_pdu == -1:
                                packet_size_in_table.append('AUTO')
                            else:
                                packet_size_in_table.append(self.cx_profile.side_a_min_pdu)
                            direction_in_table.append(self.direction)
                        elif self.direction == 'Download':

                            # Append average download data from filtered dataframe
                            download_data.append(round(sum(download_col) / len(download_col), 2))
                            # Append 0 for upload data
                            upload_data.append(0)
                            rssi_data.append(round(sum(rssi_col) / len(rssi_col)) * -1)
                            avg_rtt_data.append(round(filtered_df[[col for col in filtered_df.columns if "Average RTT " in col][0]].loc[lambda rtt: rtt > 0].mean(), 2)
                                                if (filtered_df[[col for col in filtered_df.columns if "Average RTT " in col][0]] > 0).any() else 0)

                            # Calculate and append upload and download throughput to lists
                            upload_list.append(str(round(int(self.cx_profile.side_a_min_bps) / 1000000, 2)))
                            download_list.append(str(round(int(self.cx_profile.side_b_min_bps) / 1000000, 2)))
                            # Append average download drop data from filtered dataframe
                            download_drop.append(round(sum(download_drop_col) / len(download_drop_col), 2))
                            if self.cx_profile.side_a_min_pdu == -1:
                                packet_size_in_table.append('AUTO')
                            else:
                                packet_size_in_table.append(self.cx_profile.side_a_min_pdu)
                            direction_in_table.append(self.direction)
                        elif self.direction == 'Upload':

                            # Calculate and append upload and download throughput to lists
                            upload_list.append(str(round(int(self.cx_profile.side_a_min_bps) / 1000000, 2)) + "Mbps")
                            download_list.append(str(round(int(self.cx_profile.side_b_min_bps) / 1000000, 2)) + "Mbps")
                            rssi_data.append(round(sum(rssi_col) / len(rssi_col)) * -1)
                            avg_rtt_data.append(round(filtered_df[[col for col in filtered_df.columns if "Average RTT " in col][0]].loc[lambda rtt: rtt > 0].mean(), 2)
                                                if (filtered_df[[col for col in filtered_df.columns if "Average RTT " in col][0]] > 0).any() else 0)

                            # Append average upload data from filtered dataframe
                            upload_data.append(round(sum(upload_col) / len(upload_col), 2))
                            # Append average upload drop data from filtered dataframe
                            upload_drop.append(round(sum(upload_drop_col) / len(upload_drop_col), 2))

                            # Append 0 for download data
                            download_data.append(0)

                            if self.cx_profile.side_a_min_pdu == -1:
                                packet_size_in_table.append('AUTO')
                            else:
                                packet_size_in_table.append(self.cx_profile.side_a_min_pdu)
                            direction_in_table.append(self.direction)

                data_set_in_graph = []

                # Depending on the test direction, retrieve corresponding throughput data,
                # organize it into datasets for graphing, and calculate real-time average throughput values accordingly.
                if self.direction == "Bi-direction":
                    download_values_list = data['Overall Download'][data['Iteration'] == i + 1].values.tolist()
                    upload_values_list = data['Overall Upload'][data['Iteration'] == i + 1].values.tolist()
                    data_set_in_graph.append(download_values_list)
                    data_set_in_graph.append(upload_values_list)
                    devices_data_to_create_bar_graph.append(download_data)
                    devices_data_to_create_bar_graph.append(upload_data)
                    label_data = ['Download', 'Upload']
                    real_time_data = (
                        f"Average Download Rate: {round(sum(download_data[0:int(incremental_capacity_list[i])]), 2)} Mbps | "
                        f"Average Upload Rate: {round(sum(upload_data[0:int(incremental_capacity_list[i])]), 2)} Mbps"
                    )

                elif self.direction == 'Download':
                    download_values_list = data['Overall Download'][data['Iteration'] == i + 1].values.tolist()
                    data_set_in_graph.append(download_values_list)
                    devices_data_to_create_bar_graph.append(download_data)
                    label_data = ['Download']
                    real_time_data = f"Average Download Rate: {round(((sum(download_data[0:int(incremental_capacity_list[i])]))), 2)} Mbps"

                elif self.direction == 'Upload':
                    upload_values_list = data['Overall Upload'][data['Iteration'] == i + 1].values.tolist()
                    data_set_in_graph.append(upload_values_list)
                    devices_data_to_create_bar_graph.append(upload_data)
                    label_data = ['Upload']
                    real_time_data = f"Average Upload Rate: {round((sum(upload_data[0:int(incremental_capacity_list[i])])), 2)} Mbps"

                # Dashed Intended Load line
                line_graph_dashed = [False] * len(data_set_in_graph)
                line_graph_colors = [None] * len(data_set_in_graph)
                intended_download, intended_upload = self.intended_rates_mbps(incremental_capacity_list[i])
                if intended_download is not None and data_set_in_graph:
                    num_points = len(data_set_in_graph[0])
                    if self.direction == "Bi-direction":
                        data_set_in_graph.append([intended_download + intended_upload] * num_points)
                        label_data.append("Intended Load")
                        line_graph_dashed.append(True)
                        line_graph_colors.append(self.INTENDED_LOAD_COLOR)
                    elif self.direction == 'Download':
                        data_set_in_graph.append([intended_download] * num_points)
                        label_data.append("Intended Download")
                        line_graph_dashed.append(True)
                        line_graph_colors.append(None)
                    elif self.direction == 'Upload':
                        data_set_in_graph.append([intended_upload] * num_points)
                        label_data.append("Intended Upload")
                        line_graph_dashed.append(True)
                        line_graph_colors.append(None)

                if len(incremental_capacity_list) > 1:
                    report.set_custom_html(f"<h2><u>Iteration-{i + 1}: Number of Devices Running : {len(devices_on_running)}</u></h2>")
                    report.build_custom()

                if i == 0 and (not self.robo_ip or self.do_roaming or self.do_bandsteering):
                    # Verdict and summary shown once
                    self.build_overall_test_verdict(
                        report,
                        download_data=download_data[0:int(incremental_capacity_list[i])],
                        upload_data=upload_data[0:int(incremental_capacity_list[i])],
                        download_list=download_list,
                        upload_list=upload_list,
                        devices=devices_on_running)
                    self.add_test_summary_to_report(report, rssi_values=rssi_data[0:int(incremental_capacity_list[i])])

                    if (self.do_bandsteering or self.do_roaming) and self.robo_coordinates.has_valid_coordinates():
                        self.add_robo_coordinates_images_to_report(report)

                    if self.do_bandsteering:
                        self.add_bandsteering_summary_to_report(report, data)

                    if self.do_roaming and self.roaming_bssids:
                        report.set_table_title("Roaming APs / BSSIDs")
                        report.build_table_title()
                        nodes, bands, ap_bssids = [], [], []
                        for node, band_map in self.roaming_bssids.items():
                            for band, bssid in band_map.items():
                                nodes.append(node)
                                bands.append(band.upper())
                                ap_bssids.append(bssid)
                        report.set_table_dataframe(pd.DataFrame({
                            'AP / Node': nodes,
                            'Band': bands,
                            'BSSID': ap_bssids,
                        }))
                        report.build_table()

                    if self.do_bandsteering and self.bssids:
                        band_order = ["2.4 GHz", "5 GHz", "6 GHz"]
                        ap_bssids, bands = [], []
                        for index, bssid in enumerate(self.bssids):
                            ap_bssids.append(bssid)
                            bands.append(band_order[index] if index < len(band_order) else "Unknown")
                        report.set_table_title("Band Steering BSSIDs")
                        report.build_table_title()
                        report.set_table_dataframe(pd.DataFrame({
                            'BSSID': ap_bssids,
                            'Band': bands,
                        }))
                        report.build_table()

                report.set_obj_html(
                    _obj_title="Real Time Throughput",
                    _obj="The graph below illustrates the aggregate real-time upload and download throughput "
                         "observed during the test. The X-axis represents time, while the Y-axis indicates "
                         f"throughput measured in Mbps.<br>{real_time_data}")
                report.build_objective()
                graph_png = lf_line_graph(
                    _data_set=data_set_in_graph,
                    _xaxis_name="Time",
                    _yaxis_name="Throughput (Mbps)",
                    _xaxis_categories=data['TIMESTAMP'][data['Iteration'] == i + 1].values.tolist(),
                    _label=label_data,
                    _graph_image_name=f"line_graph{i}",
                    _dashed=line_graph_dashed,
                    _color=line_graph_colors
                ).build_line_graph()
                # logger.info("graph name {}".format(graph_png))
                report.set_graph_image(graph_png)
                report.move_graph_image()

                report.build_graph()
                x_fig_size = 15
                y_fig_size = len(devices_on_running) * .5 + 4
                devices_on_running_trimmed = [device_name[:17] if len(device_name) > 17 else device_name for device_name in devices_on_running]
                report.set_obj_html(
                    _obj_title="RSSI Of The Clients Connected",
                    _obj="The graph below illustrates the received signal strength (RSSI) of each Wi-Fi client "
                         "connected during the test. The X-axis represents the signal strength in dBm, while the "
                         "Y-axis lists the individual wireless client identifiers.")
                report.build_objective()
                graph = lf_bar_graph_horizontal(_data_set=[rssi_data],
                                                _xaxis_name="Signal(-dBm)",
                                                _yaxis_name="Devices",
                                                _graph_image_name=f"signal_image_name{i}",
                                                _label=['RSSI'],
                                                _yaxis_categories=devices_on_running_trimmed,
                                                _legend_loc="best",
                                                _legend_box=(1.0, 1.0),
                                                _show_bar_value=True,
                                                _figsize=(x_fig_size, y_fig_size)
                                                #    _color=['lightcoral']
                                                )
                graph_png = graph.build_bar_graph_horizontal()
                # logger.info("graph name {}".format(graph_png))
                graph.build_bar_graph_horizontal()
                report.set_graph_image(graph_png)
                report.move_graph_image()
                report.build_graph()
                report.set_obj_html(
                    _obj_title="Per Client Average Throughput",
                    _obj="The graph below illustrates the observed average upload and download throughput "
                         "achieved by each Wi-Fi client during the test. The X-axis represents the average "
                         "throughput attained, while the Y-axis lists the individual wireless client identifiers.")
                report.build_objective()
                # Download, Upload and Bidirectional bars
                bidirectional_data = [round(download + upload, 2) for download, upload in zip(download_data, upload_data)]
                per_client_data_set = [download_data, upload_data, bidirectional_data]
                per_client_label_data = ['Download', 'Upload', 'Bidirectional(UL+DL)']
                graph = lf_bar_graph_horizontal(_data_set=per_client_data_set,
                                                _xaxis_name="Avg Throughput(Mbps)",
                                                _yaxis_name="Devices",
                                                _graph_image_name=f"image_name{i}",
                                                _label=per_client_label_data,
                                                _yaxis_categories=devices_on_running_trimmed,
                                                _legend_loc="best",
                                                _legend_box=(1.0, 1.0),
                                                _show_bar_value=True,
                                                _figsize=(x_fig_size, y_fig_size)
                                                )

                graph_png = graph.build_bar_graph_horizontal()
                # logger.info("graph name {}".format(graph_png))
                graph.build_bar_graph_horizontal()
                report.set_graph_image(graph_png)
                report.move_graph_image()
                report.build_graph()

                if (self.do_roaming or self.do_bandsteering) and self.per_client_graphs:
                    client_timestamps = data_iter['TIMESTAMP'].values.tolist()
                    band_categories = ["2.4 GHz", "5 GHz", "6 GHz"]
                    band_key_to_index = {'2': 0, '5': 1, '6': 2}
                    for client in devices_on_running:
                        client_columns = data_iter[[col for col in data_iter.columns if client in col]]
                        client_download = client_columns[[col for col in client_columns.columns if "Download" in col][0]].values.tolist()
                        client_upload = client_columns[[col for col in client_columns.columns if "Upload" in col][0]].values.tolist()
                        client_channel = pd.to_numeric(client_columns[[col for col in client_columns.columns if "Channel" in col][0]], errors="coerce")
                        client_channel = [int(channel) if pd.notna(channel) else None for channel in client_channel]
                        client_bssid = client_columns[[col for col in client_columns.columns if "BSSID" in col][0]].values.tolist()
                        client_rssi = client_columns[[col for col in client_columns.columns if "RSSI" in col][0]].values.tolist()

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

                        if self.direction == "Bi-direction":
                            throughput_data_set = [client_download, client_upload]
                            throughput_labels = ["Download", "Upload"]
                            throughput_desc = "upload and download throughput"
                        elif self.direction == "Download":
                            throughput_data_set = [client_download]
                            throughput_labels = ["Download"]
                            throughput_desc = "download throughput"
                        else:
                            throughput_data_set = [client_upload]
                            throughput_labels = ["Upload"]
                            throughput_desc = "upload throughput"

                        report.set_obj_html(
                            _obj_title=f"Real Time Throughput - {client}",
                            _obj=f"The graph below illustrates the real-time {throughput_desc} observed for "
                            f"{client} during the test. The X-axis represents time, while the Y-axis "
                            f"indicates throughput measured in Mbps.")
                        report.build_objective()
                        graph_png = lf_line_graph(
                            _data_set=throughput_data_set,
                            _xaxis_name="Time",
                            _yaxis_name="Throughput (Mbps)",
                            _xaxis_categories=client_timestamps,
                            _label=throughput_labels,
                            _graph_image_name=f"line_graph_throughput_{client}_{i}",
                        ).build_line_graph()
                        report.set_graph_image(graph_png)
                        report.move_graph_image()
                        report.build_graph()

                        report.set_obj_html(
                            _obj_title=f"Real Time Band - {client}",
                            _obj=f"The graph below illustrates the Wi-Fi band {client} was connected to "
                            f"throughout the test. The X-axis represents time, while the Y-axis "
                            f"indicates the band (2.4 GHz, 5 GHz, or 6 GHz).")
                        report.build_objective()
                        graph_png = lf_line_graph(
                            _data_set=[client_band],
                            _xaxis_name="Time",
                            _yaxis_name="Band",
                            _xaxis_categories=client_timestamps,
                            _yaxis_categories=band_categories,
                            _label=["Band"],
                            _graph_image_name=f"line_graph_band_{client}_{i}",
                        ).build_line_graph()
                        report.set_graph_image(graph_png)
                        report.move_graph_image()
                        report.build_graph()

                        report.set_obj_html(
                            _obj_title=f"Real Time WiFi Channel - {client}",
                            _obj=f"The graph below illustrates the Wi-Fi channel {client} was connected to "
                            f"throughout the test. The X-axis represents time, while the Y-axis "
                            f"indicates the channel number.")
                        report.build_objective()
                        graph_png = lf_line_graph(
                            _data_set=[client_channel],
                            _xaxis_name="Time",
                            _yaxis_name="WiFi Channel",
                            _xaxis_categories=client_timestamps,
                            _label=["Channel"],
                            _graph_image_name=f"line_graph_channel_{client}_{i}",
                        ).build_line_graph()
                        report.set_graph_image(graph_png)
                        report.move_graph_image()
                        report.build_graph()

                        report.set_obj_html(
                            _obj_title=f"Real Time RSSI - {client}",
                            _obj=f"The graph below illustrates the received signal strength (RSSI) of "
                            f"{client} throughout the test. "
                            f"The X-axis represents time, while the Y-axis indicates the signal "
                            f"strength in dBm.")
                        report.build_objective()
                        graph_png = lf_line_graph(
                            _data_set=[client_rssi],
                            _xaxis_name="Time",
                            _yaxis_name="RSSI (dBm)",
                            _xaxis_categories=client_timestamps,
                            _label=["RSSI"],
                            _graph_image_name=f"line_graph_rssi_{client}_{i}",
                        ).build_line_graph()
                        report.set_graph_image(graph_png)
                        report.move_graph_image()
                        report.build_graph()

                # If band steering is enabled, collect and add band steering details to the report
                if self.do_bandsteering:
                    self.get_bandsteering_stats(report, data, devices_on_running_trimmed)
                # If roaming is enabled, collect and add roaming details to the report
                if self.do_roaming:
                    self.get_roaming_stats(report, data, devices_on_running_trimmed)

                if self.dowebgui and self.get_live_view:
                    # To add live view images coming from the Web-GUI in report
                    self.add_live_view_images_to_report(report)

                if (self.do_roaming or self.do_bandsteering) and i == 0 and self.cycle_log:
                    report.set_table_title("{} Cycle Summary".format("Roaming" if self.do_roaming else "Band Steering"))
                    report.build_table_title()
                    report.set_custom_html("<p>Total Cycles Completed: {} of {}</p>".format(len(self.cycle_log), self.total_cycles))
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

                if self.group_name:
                    report.set_obj_html(
                        _obj_title="Overall Tabular Results for all Wi-Fi Clients",
                        _obj="The below tables provide detailed per-group throughput results for all Wi-Fi clients.")
                else:

                    report.set_obj_html(
                        _obj_title="Overall Tabular Results for all Wi-Fi Clients",
                        _obj="The below table provides detailed per-client throughput results -- intended and "
                             "attained throughput, drop percentage, and scoring -- for all Wi-Fi clients.<br>"
                             "Note: Rating (based on Overall Score): Excellent &ge; 90, Good 70&ndash;89.99, "
                             "Average 50&ndash;69.99, Poor &lt; 50")
                report.build_objective()
                self.mac_id_list = [item.split()[-1] if ' ' in item else item for item in self.mac_id_list]
                if self.expected_passfail_value or self.device_csv_name:
                    test_input_list, pass_fail_list = self.get_pass_fail_list(device_type, incremental_capacity_list[i], devices_on_running, download_data, upload_data)
                if self.group_name:
                    for key, val in self.group_device_map.items():
                        if self.expected_passfail_value or self.device_csv_name:
                            # Generating Dataframe when Groups with their profiles and pass_fail case is specified
                            dataframe = self.generate_dataframe(val,
                                                                device_type[0:int(incremental_capacity_list[i])],
                                                                devices_on_running[0:int(incremental_capacity_list[i])],
                                                                self.ssid_list[0:int(incremental_capacity_list[i])],
                                                                self.mac_id_list[0:int(incremental_capacity_list[i])],
                                                                self.channel_list[0:int(incremental_capacity_list[i])],
                                                                self.mode_list[0:int(incremental_capacity_list[i])],
                                                                direction_in_table[0:int(incremental_capacity_list[i])],
                                                                download_list[0:int(incremental_capacity_list[i])],
                                                                [str(n) for n in avg_rtt_data[0:int(incremental_capacity_list[i])]],
                                                                [str(n) + " Mbps" for n in download_data[0:int(incremental_capacity_list[i])]],
                                                                upload_list[0:int(incremental_capacity_list[i])],
                                                                [str(n) + " Mbps" for n in upload_data[0:int(incremental_capacity_list[i])]],
                                                                ['' if n == 0 else '-' + str(n) + " dbm" for n in rssi_data[0:int(incremental_capacity_list[i])]],
                                                                test_input_list,
                                                                self.link_speed_list[0:int(incremental_capacity_list[i])],
                                                                [str(n) for n in packet_size_in_table[0:int(incremental_capacity_list[i])]],
                                                                pass_fail_list,
                                                                upload_drop,
                                                                download_drop)
                        # Generating Dataframe for groups when pass_fail case is not specified
                        else:
                            dataframe = self.generate_dataframe(val,
                                                                device_type[0:int(incremental_capacity_list[i])],
                                                                devices_on_running[0:int(incremental_capacity_list[i])],
                                                                self.ssid_list[0:int(incremental_capacity_list[i])],
                                                                self.mac_id_list[0:int(incremental_capacity_list[i])],
                                                                self.channel_list[0:int(incremental_capacity_list[i])],
                                                                self.mode_list[0:int(incremental_capacity_list[i])],
                                                                direction_in_table[0:int(incremental_capacity_list[i])],
                                                                download_list[0:int(incremental_capacity_list[i])],
                                                                [str(n) for n in avg_rtt_data[0:int(incremental_capacity_list[i])]],
                                                                [str(n) + " Mbps" for n in download_data[0:int(incremental_capacity_list[i])]],
                                                                upload_list[0:int(incremental_capacity_list[i])],
                                                                [str(n) + " Mbps" for n in upload_data[0:int(incremental_capacity_list[i])]],
                                                                ['' if n == 0 else '-' + str(n) + " dbm" for n in rssi_data[0:int(incremental_capacity_list[i])]],
                                                                [],
                                                                self.link_speed_list[0:int(incremental_capacity_list[i])],
                                                                [str(n) for n in packet_size_in_table[0:int(incremental_capacity_list[i])]],
                                                                [],
                                                                upload_drop,
                                                                download_drop)
                        if dataframe:
                            report.set_obj_html("", "Group: {}".format(key))
                            report.build_objective()
                            dataframe1 = pd.DataFrame(dataframe)
                            report.set_table_dataframe(dataframe1)
                            report.build_table()
                else:
                    bk_dataframe = {
                        " Username": devices_on_running[0:int(incremental_capacity_list[i])],
                        " Device Type ": device_type[0:int(incremental_capacity_list[i])],
                        " SSID ": self.ssid_list[0:int(incremental_capacity_list[i])],
                        " MAC ": self.mac_id_list[0:int(incremental_capacity_list[i])],
                        " Channel ": self.channel_list[0:int(incremental_capacity_list[i])],
                        " Mode": self.mode_list[0:int(incremental_capacity_list[i])],
                        # " Direction":direction_in_table[0:int(incremental_capacity_list[i])],
                        " Offered download rate (Mbps) ": download_list[0:int(incremental_capacity_list[i])],
                        " Observed Average download rate (Mbps) ": [str(n) for n in download_data[0:int(incremental_capacity_list[i])]],
                        " Offered upload rate (Mbps) ": upload_list[0:int(incremental_capacity_list[i])],
                        " Observed Average upload rate (Mbps) ": [str(n) for n in upload_data[0:int(incremental_capacity_list[i])]],
                        " RSSI (dBm) ": ['' if n == 0 else '-' + str(n) for n in rssi_data[0:int(incremental_capacity_list[i])]],
                        # " Link Speed ":self.link_speed_list[0:int(incremental_capacity_list[i])],
                        " Average RTT (ms)": avg_rtt_data[0:int(incremental_capacity_list[i])],
                        " Packet Size(Bytes) ": [str(n) for n in packet_size_in_table[0:int(incremental_capacity_list[i])]],
                    }
                    if self.direction == "Bi-direction":
                        bk_dataframe[" Avg Drop % UL "] = upload_drop
                        bk_dataframe[" Avg Drop % DL "] = download_drop
                    elif self.direction == 'Download':
                        bk_dataframe[" Avg Drop % DL "] = download_drop
                        # adding rx drop while uploading as 0
                        bk_dataframe[" Avg Drop % UL "] = [0.0] * len(download_drop)

                    else:
                        bk_dataframe[" Avg Drop % UL "] = upload_drop
                        # adding rx drop while downloading as 0
                        bk_dataframe[" Avg Drop % DL "] = [0.0] * len(upload_drop)
                    if self.expected_passfail_value or self.device_csv_name:
                        bk_dataframe[" Expected " + self.direction + " rate "] = [str(n) + " Mbps" for n in test_input_list]
                        bk_dataframe[" Status "] = pass_fail_list
                    dl_scores, ul_scores, overall_scores, ratings, _ = self.build_client_scores(
                        download_list[0:int(incremental_capacity_list[i])],
                        download_data[0:int(incremental_capacity_list[i])],
                        upload_list[0:int(incremental_capacity_list[i])],
                        upload_data[0:int(incremental_capacity_list[i])])
                    bk_dataframe["DL Score"] = dl_scores
                    bk_dataframe["UL Score"] = ul_scores
                    bk_dataframe["Overall Score"] = overall_scores
                    bk_dataframe["Rating"] = ratings
                    dataframe1 = pd.DataFrame(self.filter_direction_fields(bk_dataframe))
                    report.set_table_dataframe(dataframe1)
                    report.rating_build_table("Rating", {label: color for _, label, color in lf_report.SCORE_RATING_BANDS})

                report.set_custom_html('<hr>')
                report.build_custom()

        elif self.do_interoperability:

            report = lf_report(_output_pdf="interoperability.pdf", _output_html="interoperability.html", _path=report_path,
                               _results_dir_name=result_dir_name)
            report_path = report.path

            # To store throughput_data.csv in report folder
            report_path_date_time = report.path_date_time
            shutil.move('throughput_data.csv', report_path_date_time)

            logger.info("path: {}".format(report_path))
            logger.info("path_date_time: {}".format(report_path_date_time))
            report.set_title("LANforge Interop<br>Interoperability Test<br>"
                             "<span style='font-size:0.45em; font-weight:400;'>(Real Client Performance Validation)</span>")
            report.build_banner()
            report.set_obj_html(_obj_title="Test Overview",
                                _obj="The Candela Interoperability test is designed to measure an Access Point’s performance when handling single real clients"
                                " using different OS, such as Android, Linux, Windows, and iOS. The test evaluates the per-client performance over a given"
                                " duration, measuring the throughput for each client. Additionally, it ensures that all clients receive a fair share of"
                                " airtime for both upstream and downstream traffic based on the client specifications.")
            report.build_objective()
            # Overall Test Verdict and Key Findings need every client's result, so they are inserted at this position after the loop
            verdict_insert_position = len(report.html)
            # One row per client for the overall results table, Key Findings and the Expected vs Achieved graph
            interoperability_rows = []
            traffic_direction_text = {"Download": "download", "Upload": "upload"}.get(self.direction, "upload and download")

            # Initialize counts and lists for device types
            android_devices, windows_devices, linux_devices, mac_devices, ios_devices = 0, 0, 0, 0, 0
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
                    mac_devices += 1
                elif 'iOS' in split_device_name:
                    all_devices_names.append(split_device_name[2] + ("(iOS)"))
                    device_type.append("iOS")
                    ios_devices += 1

            # Build total_devices string based on counts
            if android_devices > 0:
                total_devices += f" Android({android_devices})"
            if windows_devices > 0:
                total_devices += f" Windows({windows_devices})"
            if linux_devices > 0:
                total_devices += f" Linux({linux_devices})"
            if mac_devices > 0:
                total_devices += f" Mac({mac_devices})"
            if ios_devices > 0:
                total_devices += f" iOS({ios_devices})"

            # Construct test_setup_info dictionary for test setup table
            # Device names grouped by OS, e.g. {"Windows": ["DESKTOP-1", "LAPTOP-2"], "Android": ["vivomob"]}
            device_names_by_os = {}
            for device_name, device_os in zip(all_devices_names, device_type):
                device_names_by_os.setdefault(device_os, []).append(device_name.split("(")[0])
            duration_minutes, duration_seconds = divmod(int(self.test_duration) * len(incremental_capacity_list), 60)
            test_setup_info = {
                "Test Name": self.test_name,
                "Device List": "; ".join("{} ({})".format(", ".join(names), os_name) for os_name, names in device_names_by_os.items()),
                "No of Devices": "Total ({}): {}".format(
                    len(device_type), ", ".join("{} ({})".format(os_name, len(names)) for os_name, names in device_names_by_os.items())),
                "SSID": ", ".join(dict.fromkeys(ssid for ssid in self.ssid_list if ssid not in ("", "-"))) or self.ssid or "-",
                "Traffic Type": (self.traffic_type.strip("lf_")).upper(),
                "Traffic Direction": self.direction,
                "Upload Rate(Mbps)": str(round(int(self.cx_profile.side_a_min_bps) / 1000000, 2)) + "Mbps",
                "Download Rate(Mbps)": str(round(int(self.cx_profile.side_b_min_bps) / 1000000, 2)) + "Mbps",
                "Traffic Duration (hh:mm:ss)": "{:02d}:{:02d}:{:02d}".format(duration_minutes // 60, duration_minutes % 60, duration_seconds),
            }

            report.set_custom_html("<h2>Test Results</h2>")
            report.build_custom()
            report.set_obj_html(
                _obj_title="Real Time Throughput per Device",
                _obj="The graphs below illustrate the real-time {} throughput observed for each device during its test run. The X-axis "
                     "represents time, while the Y-axis indicates throughput measured in Mbps.".format(traffic_direction_text))
            report.build_objective()

            # Loop through iterations and build graphs, tables for each device
            for i in range(len(iterations_before_test_stopped_by_user)):
                # rssi_signal_data = []
                devices_on_running = []
                download_data = []
                upload_data = []
                devices_data_to_create_bar_graph = []
                # signal_data = []
                upload_drop = []
                download_drop = []
                direction_in_table = []
                # packet_size_in_table=[]
                upload_list, download_list = [], []
                rssi_data = []
                data_iter = data[data['Iteration'] == i + 1]
                avg_rtt_data = []

                if data_iter.empty:
                    logger.warning("Skipping report section for iteration %s because no monitoring data was collected.", i + 1)
                    continue

                # Fetch devices_on_running from real_client_list
                devices_on_running.append(self.real_client_list[data1[i][-1] - 1].split(" ")[-1])
                # If the device fails to configure, skip its data in the report
                if self.interoperability_config and devices_on_running[0] in self.configured_devices_check and not self.configured_devices_check[devices_on_running[0]]:
                    continue

                for k in devices_on_running:
                    # individual_device_data=[]

                    # Checking individual device download and upload rate by searching device name in dataframe
                    columns_with_substring = [col for col in data_iter.columns if k in col]
                    filtered_df = data_iter[columns_with_substring]
                    download_col = filtered_df[[col for col in filtered_df.columns if "Download" in col][0]].values.tolist()
                    upload_col = filtered_df[[col for col in filtered_df.columns if "Upload" in col][0]].values.tolist()
                    upload_drop_col = filtered_df[[col for col in filtered_df.columns if "Tx % Drop" in col][0]].values.tolist()
                    download_drop_col = filtered_df[[col for col in filtered_df.columns if "Rx % Drop" in col][0]].values.tolist()
                    rssi_col = filtered_df[[col for col in filtered_df.columns if "RSSI" in col][0]].values.tolist()
                    if self.direction == "Bi-direction":

                        # Append download and upload data from filtered dataframe
                        download_data.append(round(sum(download_col) / len(download_col), 2))
                        upload_data.append(round(sum(upload_col) / len(upload_col), 2))
                        upload_drop.append(round(sum(upload_drop_col) / len(upload_drop_col), 2))
                        download_drop.append(round(sum(download_drop_col) / len(download_drop_col), 2))
                        rssi_data.append(round(sum(rssi_col) / len(rssi_col)) * -1)
                        avg_rtt_data.append(round(filtered_df[[col for col in filtered_df.columns if "Average RTT " in col][0]].loc[lambda rtt: rtt > 0].mean(), 2)
                                            if (filtered_df[[col for col in filtered_df.columns if "Average RTT " in col][0]] > 0).any() else 0)
                        # Calculate and append upload and download throughput to lists
                        upload_list.append(str(round(int(self.cx_profile.side_a_min_bps) / 1000000, 2)))
                        download_list.append(str(round(int(self.cx_profile.side_b_min_bps) / 1000000, 2)))

                        direction_in_table.append(self.direction)
                    elif self.direction == 'Download':

                        # Append download data from filtered dataframe
                        download_data.append(round(sum(download_col) / len(download_col), 2))

                        # Append 0 for upload data
                        upload_data.append(0)
                        rssi_data.append(round(sum(rssi_col) / len(rssi_col)) * -1)
                        download_drop.append(round(sum(download_drop_col) / len(download_drop_col), 2))
                        avg_rtt_data.append(round(filtered_df[[col for col in filtered_df.columns if "Average RTT " in col][0]].loc[lambda rtt: rtt > 0].mean(), 2)
                                            if (filtered_df[[col for col in filtered_df.columns if "Average RTT " in col][0]] > 0).any() else 0)

                        # Calculate and append upload and download throughput to lists
                        upload_list.append(str(round(int(self.cx_profile.side_a_min_bps) / 1000000, 2)))
                        download_list.append(str(round(int(self.cx_profile.side_b_min_bps) / 1000000, 2)))

                        direction_in_table.append(self.direction)
                    elif self.direction == 'Upload':

                        # Calculate and append upload and download throughput to lists
                        upload_list.append(str(round(int(self.cx_profile.side_a_min_bps) / 1000000, 2)))
                        download_list.append(str(round(int(self.cx_profile.side_b_min_bps) / 1000000, 2)))
                        rssi_data.append(round(sum(rssi_col) / len(rssi_col)) * -1)
                        upload_drop.append(round(sum(upload_drop_col) / len(upload_drop_col), 2))
                        avg_rtt_data.append(round(filtered_df[[col for col in filtered_df.columns if "Average RTT " in col][0]].loc[lambda rtt: rtt > 0].mean(), 2)
                                            if (filtered_df[[col for col in filtered_df.columns if "Average RTT " in col][0]] > 0).any() else 0)

                        # Append upload data from filtered dataframe
                        upload_data.append(round(sum(upload_col) / len(upload_col), 2))

                        # Append 0 for download data
                        download_data.append(0)

                        direction_in_table.append(self.direction)

                data_set_in_graph = []

                # Depending on the test direction, retrieve corresponding throughput data,
                # organize it into datasets for graphing, and calculate real-time average throughput values accordingly.
                if self.direction == "Bi-direction":
                    download_values_list = data['Overall Download'][data['Iteration'] == i + 1].values.tolist()
                    upload_values_list = data['Overall Upload'][data['Iteration'] == i + 1].values.tolist()
                    data_set_in_graph.append(download_values_list)
                    data_set_in_graph.append(upload_values_list)
                    devices_data_to_create_bar_graph.append(download_data)
                    devices_data_to_create_bar_graph.append(upload_data)
                    label_data = ['Download', 'Upload']
                    real_time_data = (
                        f"Achieved Throughput: Download: "
                        f"{round(sum(download_data[0:int(incremental_capacity_list[i])]) / len(download_data[0:int(incremental_capacity_list[i])]), 2)} Mbps, "
                        f"Upload: {round(sum(upload_data[0:int(incremental_capacity_list[i])]) / len(upload_data[0:int(incremental_capacity_list[i])]), 2)} Mbps"
                    )

                elif self.direction == 'Download':
                    download_values_list = data['Overall Download'][data['Iteration'] == i + 1].values.tolist()
                    data_set_in_graph.append(download_values_list)
                    devices_data_to_create_bar_graph.append(download_data)
                    label_data = ['Download']
                    real_time_data = (
                        f"Achieved Throughput: "
                        f"{round(sum(download_data[0:int(incremental_capacity_list[i])]) / len(download_data[0:int(incremental_capacity_list[i])]), 2)} Mbps"
                    )

                elif self.direction == 'Upload':
                    upload_values_list = data['Overall Upload'][data['Iteration'] == i + 1].values.tolist()
                    data_set_in_graph.append(upload_values_list)
                    devices_data_to_create_bar_graph.append(upload_data)
                    label_data = ['Upload']
                    real_time_data = (
                        f"Achieved Throughput: "
                        f"{round(sum(upload_data[0:int(incremental_capacity_list[i])]) / len(upload_data[0:int(incremental_capacity_list[i])]), 2)} Mbps"
                    )

                # Dashed Intended Load line, as in the Real Time Throughput graph. Only one client runs per
                # iteration here, so the intended rate is for one client, not incremental_capacity_list[i].
                line_graph_dashed = [False] * len(data_set_in_graph)
                line_graph_colors = [None] * len(data_set_in_graph)
                intended_download, intended_upload = self.intended_rates_mbps(1)
                if intended_download is not None and data_set_in_graph:
                    num_points = len(data_set_in_graph[0])
                    if self.direction == "Bi-direction":
                        data_set_in_graph.append([intended_download + intended_upload] * num_points)
                        label_data.append("Intended Load")
                        line_graph_dashed.append(True)
                        line_graph_colors.append(self.INTENDED_LOAD_COLOR)
                    elif self.direction == 'Download':
                        data_set_in_graph.append([intended_download] * num_points)
                        label_data.append("Intended Download")
                        line_graph_dashed.append(True)
                        line_graph_colors.append(None)
                    elif self.direction == 'Upload':
                        data_set_in_graph.append([intended_upload] * num_points)
                        label_data.append("Intended Upload")
                        line_graph_dashed.append(True)
                        line_graph_colors.append(None)

                # One row per client for the overall table, rated against the client's own link rate
                self.mac_id_list = [item.split()[-1] if ' ' in item else item for item in self.mac_id_list]
                device_index = int(incremental_capacity_list[i]) - 1
                # Download is compared with the Rx link rate and upload with the Tx link rate. As in the throughput
                # test score, only the direction that ran counts, and bidirectional averages the DL and UL efficiency.
                rx_link_rate, download_expected_throughput, download_efficiency = self.get_interoperability_efficiency(filtered_df, "Rx-Rate", download_data[-1])
                tx_link_rate, upload_expected_throughput, upload_efficiency = self.get_interoperability_efficiency(filtered_df, "Tx-Rate", upload_data[-1])
                if self.direction == "Download":
                    throughput_columns = {"Link Rate (Mbps)": rx_link_rate, "Expected Throughput (Mbps)": download_expected_throughput,
                                          "Achieved Throughput DL (Mbps)": download_data[-1], "Efficiency (%)": download_efficiency}
                elif self.direction == "Upload":
                    throughput_columns = {"Link Rate (Mbps)": tx_link_rate, "Expected Throughput (Mbps)": upload_expected_throughput,
                                          "Achieved Throughput UL (Mbps)": upload_data[-1], "Efficiency (%)": upload_efficiency}
                else:
                    throughput_columns = {"Link Rate DL (Mbps)": rx_link_rate, "Link Rate UL (Mbps)": tx_link_rate,
                                          "Expected Throughput DL (Mbps)": download_expected_throughput, "Expected Throughput UL (Mbps)": upload_expected_throughput,
                                          "Achieved Throughput DL (Mbps)": download_data[-1], "Achieved Throughput UL (Mbps)": upload_data[-1],
                                          "Efficiency DL (%)": download_efficiency, "Efficiency UL (%)": upload_efficiency,
                                          "Efficiency (%)": round((download_efficiency + upload_efficiency) / 2, 1)}
                # Channel the client used most during its own run; falls back to the channel read before the test
                channel_columns = [column for column in filtered_df.columns if column.startswith("Channel")]
                channel_samples = pd.to_numeric(filtered_df[channel_columns[0]], errors="coerce").dropna() if channel_columns else pd.Series(dtype=float)
                client_channel = int(channel_samples.mode().iloc[0]) if not channel_samples.empty else self.channel_list[device_index]
                client_row = {}

                # Dataframe changes with respect to groups and profiles in case of interoperability
                if self.group_name:
                    adb_devices = self.json_get('/adb/')["devices"]
                    resource_ids = []
                    client_group_names = []
                    if device_type[device_index] != 'Android':
                        resource_ids.append(devices_on_running[-1])
                    else:
                        for adb_device in adb_devices:
                            for device_info in adb_device.values():
                                if device_info['user-name'] == devices_on_running[-1]:
                                    resource_ids.append(device_info['name'].split('.')[2])
                                    break
                    for group, group_devices in self.group_device_map.items():
                        if resource_ids[-1] in group_devices:
                            client_group_names.append(group)
                            break
                    client_row["Group Name"] = client_group_names[-1]

                client_row.update({
                    "Device Type": device_type[device_index],
                    "Device Name": devices_on_running[-1],
                    "MAC Address": self.mac_id_list[device_index],
                    "Channel": client_channel,
                    "Band": ("2.4 GHz" if int(client_channel) <= 14 else "5 GHz") if str(client_channel).isdigit() else "-",
                    "RSSI (dBm)": -rssi_data[-1] if rssi_data[-1] else "",
                    **throughput_columns,
                })
                if self.direction != "Upload":
                    client_row["Avg Rx Drop A (%)"] = download_drop[-1]
                if self.direction != "Download":
                    client_row["Avg Rx Drop B (%)"] = upload_drop[-1]
                # When pass fail criteria is specified
                if self.expected_passfail_value or self.device_csv_name:
                    test_input_list, pass_fail_list = self.get_pass_fail_list(device_type, incremental_capacity_list[i], devices_on_running, download_data, upload_data)
                    client_row["Pass/Fail Threshold (Mbps)"] = test_input_list[0]
                    client_row["Status"] = pass_fail_list[0]
                client_row["Rating"] = next(label for minimum_efficiency, label, _ in self.INTEROPERABILITY_RATING_BANDS
                                            if client_row["Efficiency (%)"] >= minimum_efficiency)
                interoperability_rows.append(client_row)

                report.set_custom_html(f"<h3>{len(interoperability_rows)}. {devices_on_running[-1]} <span style='font-weight:400;'>{real_time_data}</span></h3>")
                report.build_custom()
                graph_png = lf_line_graph(
                    _data_set=data_set_in_graph,
                    _xaxis_name="Time",
                    _yaxis_name="Throughput (Mbps)",
                    _xaxis_categories=data['TIMESTAMP'][data['Iteration'] == i + 1].values.tolist(),
                    _label=label_data,
                    _graph_image_name=f"line_graph{i}",
                    _dashed=line_graph_dashed,
                    _color=line_graph_colors
                ).build_line_graph()
                # logger.info("graph name {}".format(graph_png))
                report.set_graph_image(graph_png)
                report.move_graph_image()

                report.build_graph()

            if interoperability_rows:
                report.set_obj_html(
                    _obj_title="Per Client Achieved vs Expected Throughput",
                    _obj="The graph below illustrates the achieved average {} throughput of each Wi-Fi client against its expected "
                         "throughput, calculated from the client’s link rate. The X-axis represents throughput in Mbps, while the "
                         "Y-axis lists the individual wireless client identifiers.".format(traffic_direction_text))
                report.build_objective()
                # Bars are drawn bottom-up, so reverse the rows to list the first client at the top. Bidirectional
                # rates download and upload separately, so each has its own expected and achieved bars.
                rows_top_to_bottom = interoperability_rows[::-1]
                bar_labels = (["Expected Throughput DL (Mbps)", "Achieved Throughput DL (Mbps)", "Expected Throughput UL (Mbps)",
                               "Achieved Throughput UL (Mbps)"] if self.direction == "Bi-direction"
                              else ["Expected Throughput (Mbps)", "Achieved Throughput (Mbps)"])
                expected_vs_achieved_graph = lf_bar_graph_horizontal(
                    # "Achieved Throughput (Mbps)" is not a table column: it is the one direction that ran
                    _data_set=[[client_row.get(bar_label, self.get_interoperability_achieved_throughput(client_row))
                                for client_row in rows_top_to_bottom] for bar_label in bar_labels],
                    _xaxis_name="Throughput (in Mbps)",
                    _yaxis_name="Wireless Clients",
                    _graph_image_name="interoperability_expected_vs_achieved",
                    _label=bar_labels,
                    _color=["#a6a6a6", "#1f5f7f", "#d0d0d0", "#5ba3c9"][:len(bar_labels)],
                    _yaxis_categories=[client_row["Device Name"][:17] for client_row in rows_top_to_bottom],
                    _legend_loc="best",
                    _legend_box=(1.0, 1.0),
                    _show_bar_value=True,
                    _figsize=(15, len(interoperability_rows) * .25 * len(bar_labels) + 4))
                report.set_graph_image(expected_vs_achieved_graph.build_bar_graph_horizontal())
                report.move_graph_image()
                report.build_graph()

                report.set_obj_html(
                    _obj_title="Overall Tabular Results for all Wi-Fi Clients",
                    _obj="The below table provides detailed per-client results -- link rate, expected and achieved "
                         "throughput, efficiency, receive drop and rating -- for all Wi-Fi clients.")
                report.build_objective()
                report.set_table_dataframe(pd.DataFrame(interoperability_rows))
                report.rating_build_table("Rating", {label: color for _, label, color in self.INTEROPERABILITY_RATING_BANDS})
                # Note below the table: how the ratings are calculated (QA's rating criteria)
                report.set_custom_html(
                    "<div style='margin:6px 0 20px; padding:10px 14px; border-left:3px solid var(--line); font-size:13px;"
                    " color:var(--muted); line-height:1.7; text-align:left;'>"
                    "<b style='color:var(--ink);'>Note: How the rating is calculated</b><br>"
                    "Expected Throughput = Link Rate &times; 0.65<br>"
                    "Efficiency = Achieved Throughput &divide; Expected Throughput &times; 100<br>"
                    "Rating: Excellent &ge; 90%, Good 75&ndash;89%, Average 50&ndash;74%, Poor &lt; 50%<br>"
                    "Overall Rating: average of client scores (Excellent = 4, Good = 3, Average = 2, Poor = 1) &mdash; "
                    "Excellent &ge; 3.5, Good 2.5&ndash;3.49, Average 1.5&ndash;2.49, Poor &lt; 1.5</div>")
                report.build_custom()

                # Insert the Overall Test Verdict and Key Findings right after the Test Overview
                results_section_html = report.html[verdict_insert_position:]
                report.html = report.html[:verdict_insert_position]
                self.add_interoperability_verdict_and_key_findings(report, interoperability_rows)
                report.html += results_section_html

            if self.dowebgui and self.get_live_view and self.do_interoperability:
                self.add_live_view_images_to_report(report)
        if iot_summary:
            self.build_iot_report_section(report, iot_summary)
        # Wi-Fi connectivity stats
        self.add_wifi_analysis_to_report(report)
        if self.background_ping:
            self.background_ping.add_background_ping_to_report(
                report, csv_file=os.path.join(report.path_date_time, "client_connectivity_ping_statistics.csv"), date_axis=True)
        if self.device_issue_log:
            pd.DataFrame(self.device_issue_log).to_csv(os.path.join(report_path_date_time, "clients_issue.csv"), index=False)
        # report.build_custom()
        # Configuration and Devices at the end
        report.build_info_card(
            title="Test Configuration",
            items=[{"label": label, "value": value} for label, value in self.filter_direction_fields(test_setup_info).items()])
        if self.do_interoperability and self.interoperability_config:
            report.set_obj_html(_obj_title="Configuration Status of Devices",
                                _obj="The table below shows the configuration status of each device (except iOS) with respect to the SSID connection.")
            report.build_objective()
            configured_dataframe = self.convert_to_table(self.configured_devices_check)
            dataframe1 = pd.DataFrame(configured_dataframe)
            report.set_table_dataframe(dataframe1)
            report.build_table()
        report.build_device_summary_card(
            [{"name": name.split("(")[0], "platform": platform}
             for name, platform in zip(all_devices_names, device_type)])
        report.build_footer()
        report.write_html()
        report.write_pdf(_orientation="Landscape")
        logger.info("Monitoring Duration: %s", self.format_monitoring_duration())

    def generate_report_robo(self, iterations_before_test_stopped_by_user, incremental_capacity_list, data=None, data1=None, report_path='', result_dir_name='Throughput_Test_report',
                             selected_real_clients_names=None):
        """
        Generate throughput test report for robot-based testing.
        It generates per-coordinate and per-angle line graphs, detailed result
        tables, and embeds live heatmap images when the test is run from Web UI.

        Args:
            iterations_before_test_stopped_by_user (list):
                Iterations completed before the test was stopped.
            incremental_capacity_list (list):
                Number of clients used in each test iteration.
            data (DataFrame, optional):
                Throughput data collected per coordinate and angle.
            data1 (list, optional):
                Runtime metadata containing active device counts per iteration.
            report_path (str, optional):
                Base path where the report will be generated.
            result_dir_name (str, optional):
                Name of the report results directory.
            selected_real_clients_names (list, optional):
                List of selected real client device names.

        Returns:
            None
        """
        if self.do_interoperability:
            result_dir_name = "Interoperability_Test_report"

        self.ssid_list = self.get_ssid_list(self.input_devices_list)
        self.signal_list, self.channel_list, self.mode_list, self.link_speed_list, rx_rate_list, self.bssid_list = self.get_signal_and_channel_data(self.input_devices_list)

        if selected_real_clients_names is not None:
            self.num_stations = selected_real_clients_names

        # Initialize the report object
        if self.do_interoperability is False:
            report = lf_report(_output_pdf="throughput.pdf", _output_html="throughput.html", _path=report_path,
                               _results_dir_name=result_dir_name)
            report_path = report.path
            report_path_date_time = report.path_date_time
            # df.to_csv(os.path.join(report_path_date_time, 'throughput_data.csv'))
            # For groups and profiles configuration through webgui

            logger.info("path: {}".format(report_path))
            logger.info("path_date_time: {}".format(report_path_date_time))
            report.set_title("Throughput Test")
            report.build_banner()

            report.set_obj_html(_obj_title="Objective",
                                _obj="The Candela throughput test is designed to measure an Access Point’s client capacity and performance"  # noqa: E501
                                " when handling different types of real clients, such as Android, Linux, Windows, and iOS. The test allows"  # noqa: E501
                                " the user to increase the number of clients in user-defined steps for each test iteration and measure the"  # noqa: E501
                                " per-client and overall throughput for each trial. The expected behavior is for the AP to be able to handle"  # noqa: E501
                                " several stations (within the limitations of the AP specifications) and ensure that all clients receive a"  # noqa: E501
                                " fair amount of airtime in both upstream and downstream directions. An AP that scales well should not show"  # noqa: E501
                                " a significant decrease in overall throughput as more real clients are added.")
            report.build_objective()

            # Initialize counts and lists for device types
            android_devices, windows_devices, linux_devices, mac_devices, ios_devices = 0, 0, 0, 0, 0
            all_devices_names = []
            device_type = []
            packet_size_text = ''
            total_devices = ""
            if self.cx_profile.side_a_min_pdu == -1:
                packet_size_text = 'AUTO'
            else:
                packet_size_text = str(self.cx_profile.side_a_min_pdu) + ' Bytes'
            # Determine load type name based on self.load_type
            if self.load_type == "wc_intended_load":
                load_type_name = "Intended Load"
            else:
                load_type_name = "Per Client Load"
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
                    mac_devices += 1
                elif 'iOS' in split_device_name:
                    all_devices_names.append(split_device_name[2] + ("(iOS)"))
                    device_type.append("iOS")
                    ios_devices += 1

            # Build total_devices string based on counts
            if android_devices > 0:
                total_devices += f" Android({android_devices})"
            if windows_devices > 0:
                total_devices += f" Windows({windows_devices})"
            if linux_devices > 0:
                total_devices += f" Linux({linux_devices})"
            if mac_devices > 0:
                total_devices += f" Mac({mac_devices})"
            if ios_devices > 0:
                total_devices += f" iOS({ios_devices})"

            # Determine incremental_capacity_data based on self.incremental_capacity
            if self.gave_incremental:
                incremental_capacity_data = "No Incremental values provided"
            elif len(self.incremental_capacity) == 1:
                if len(incremental_capacity_list) == 1:
                    incremental_capacity_data = str(self.incremental_capacity[0])
                else:
                    incremental_capacity_data = ','.join(map(str, incremental_capacity_list))
            elif (len(self.incremental_capacity) > 1):
                self.incremental_capacity = self.incremental_capacity.split(',')
                incremental_capacity_data = ', '.join(self.incremental_capacity)
            else:
                incremental_capacity_data = "None"

            # Construct test_setup_info dictionary for test setup table
            if self.group_name:
                group_names = ', '.join(self.configdevices.keys())
                profile_names = ', '.join(self.configdevices.values())
                configmap = "Groups:" + group_names + " -> Profiles:" + profile_names
                test_setup_info = {
                    "Test name": self.test_name,
                    "Configuration": configmap,
                    "Traffic Duration in minutes": round(int(self.test_duration) * len(incremental_capacity_list) / 60, 2),
                    "Traffic Type": (self.traffic_type.strip("lf_")).upper(),
                    "Traffic Direction": self.direction,
                    "Upload Rate(Mbps)": str(round(int(self.cx_profile.side_a_min_bps) / 1000000, 2)) + "Mbps",
                    "Download Rate(Mbps)": str(round(int(self.cx_profile.side_b_min_bps) / 1000000, 2)) + "Mbps",
                    "Load Type": load_type_name,
                    "Packet Size": packet_size_text
                }
            else:
                test_setup_info = {
                    "Test name": self.test_name,
                    "Traffic Duration in minutes": round(int(self.test_duration) * len(incremental_capacity_list) / 60, 2),
                    "Traffic Type": (self.traffic_type.strip("lf_")).upper(),
                    "Traffic Direction": self.direction,
                    "Upload Rate(Mbps)": str(round(int(self.cx_profile.side_a_min_bps) / 1000000, 2)) + "Mbps",
                    "Download Rate(Mbps)": str(round(int(self.cx_profile.side_b_min_bps) / 1000000, 2)) + "Mbps",
                    "Load Type": load_type_name,
                    "Packet Size": packet_size_text
                }
            # Add robot IP, completed coordinates, and selected angles to the test summary
            test_setup_info["ROBOT IP"] = self.robo_ip
            test_setup_info["Selected Coordinates"] = ",".join(self.coordinates_completed)
            multi_cycle = int(self.total_cycles) > 1 if self.total_cycles else False
            if multi_cycle:
                test_setup_info["Total Cycles"] = self.total_cycles
            if self.rotation_enabled:
                test_setup_info["Selected Angles"] = ",".join(self.angle_list)

            # Increment details last
            if incremental_capacity_data != "None":
                test_setup_info["Increment"] = incremental_capacity_data

            report.build_info_card(
                title="Test Configuration",
                items=[{"label": label, "value": value} for label, value in self.filter_direction_fields(test_setup_info).items()])
            report.build_device_summary_card(
                [{"name": name.split("(")[0], "platform": platform}
                 for name, platform in zip(all_devices_names, device_type)])

            # Add live view heatmaps in case of robot testing from webui.
            if self.dowebgui:
                images_dir = os.path.join(self.result_dir, "live_view_images")
                have_data = bool(self.coordinates_finished)

                def embed_heatmap_or_placeholder(label, image_path, heading_suffix=""):
                    # Always adds a visible section - a missing image used to just be silently skipped,
                    report.set_custom_html('<div style="page-break-before: always;"></div>')
                    report.build_custom()
                    report.set_custom_html(f"<h2>{label} Heatmap{heading_suffix}: </h2>")
                    report.build_custom()
                    if os.path.exists(image_path):
                        with open(image_path, "rb") as image_file:
                            image_base64 = base64.b64encode(image_file.read()).decode("ascii")
                        report.set_custom_html(f"<div class='chart-card'><img src='data:image/png;base64,{image_base64}' alt='' /></div>")
                    elif have_data:
                        report.set_custom_html(
                            f'<p><i>{label} heatmap{heading_suffix} is not available - the capture may '
                            'have failed or the browser was closed before it was uploaded.</i></p>')
                    else:
                        report.set_custom_html(
                            f'<p><i>{label} heatmap{heading_suffix} is not available - the test did not '
                            'complete any coordinate measurements.</i></p>')
                    report.build_custom()

                if multi_cycle:
                    # One averaged heatmap per cycle instead of a single overall one.
                    # the final cycle's images arrive only after the webGUI sees Test_status=Completed
                    last = self.coordinate_visits[-1][1] if self.coordinate_visits else 1
                    last_imgs = [os.path.join(images_dir, f"{self.test_name}_{s}_cycle{last}.png")
                                 for s in ("throughput", "rssi")]
                    # Wait for the last cycle's webGUI screenshots.
                    timeout = 60  # seconds, only hit when no capture happened at all
                    grace = 20     # seconds to wait for the second image once the first lands
                    if have_data:
                        start_time = time.time()
                        while not any(os.path.exists(p) for p in last_imgs):
                            if time.time() - start_time > timeout:
                                print("Timeout: cycle {} heatmap images not found within {}s".format(last, timeout))
                                break
                            time.sleep(1)
                        if any(os.path.exists(p) for p in last_imgs):
                            grace_end = time.time() + grace
                            while not all(os.path.exists(p) for p in last_imgs) and time.time() < grace_end:
                                time.sleep(1)
                            if not all(os.path.exists(p) for p in last_imgs):
                                print("Cycle {} heatmap: only a partial capture arrived, embedding what exists".format(last))
                    else:
                        print("No coordinate finished - skipping heatmap wait, nothing was ever captured")
                    for cycle_num in range(1, last + 1):
                        for label, suffix in (("Throughput", "throughput"), ("RSSI", "rssi")):
                            cycle_img = os.path.join(images_dir, f"{self.test_name}_{suffix}_cycle{cycle_num}.png")
                            embed_heatmap_or_placeholder(label, cycle_img, f" - Cycle {cycle_num}")
                else:
                    throughput_image_path = os.path.join(images_dir, f"{self.test_name}_throughput.png")
                    rssi_image_path = os.path.join(images_dir, f"{self.test_name}_rssi.png")

                    timeout = 60  # seconds
                    grace = 20
                    if have_data:
                        start_time = time.time()
                        while not (os.path.exists(throughput_image_path) or os.path.exists(rssi_image_path)):
                            if time.time() - start_time > timeout:
                                print("Timeout: heatmap images not found within {}s.".format(timeout))
                                break
                            time.sleep(1)
                        if os.path.exists(throughput_image_path) or os.path.exists(rssi_image_path):
                            grace_end = time.time() + grace
                            while not (os.path.exists(throughput_image_path) and os.path.exists(rssi_image_path)) and time.time() < grace_end:
                                time.sleep(1)
                    else:
                        print("No coordinate finished - skipping heatmap wait, nothing was ever captured")

                    embed_heatmap_or_placeholder("Average Throughput", throughput_image_path)
                    embed_heatmap_or_placeholder("Average RSSI", rssi_image_path)
            # Loop through each point actually visited: one entry per coordinate
            # per cycle, so a multi-cycle run reports every visit rather than only
            # the last. A single-cycle run has one (coord, 1) entry per coordinate.
            visits = self.coordinate_visits if self.coordinate_visits else [(c, 1) for c in self.coordinates_completed]
            for i, (coordinate, cycle_num) in enumerate(visits):

                point_title = f"Point {coordinate}"
                if multi_cycle:
                    point_title += f" – Cycle {cycle_num}"
                report.set_obj_html(
                    _obj_title=f"<h3 style='text-decoration: underline;'>Throughput Test Details – Robot Position: {point_title}</h3>",
                    _obj=" ")
                report.build_objective()
                per_cycle_csv = 'coordinate_{}_cycle_{}_throughput_data.csv'.format(coordinate, cycle_num)
                coordinate_csv = per_cycle_csv if (multi_cycle and os.path.exists(per_cycle_csv)) else f"{coordinate}_throughput_data.csv"
                data = pd.read_csv(coordinate_csv)

                if self.dowebgui is True and self.group_name:
                    shutil.move('{}_overall_throughput.csv', report_path_date_time)
                else:
                    shutil.move(coordinate_csv, report_path_date_time)

                for angle in self.angle_list:
                    # Loop through iterations and build graphs, tables for each iteration
                    for i in range(len(iterations_before_test_stopped_by_user)):
                        # rssi_signal_data=[]
                        devices_on_running = []
                        download_data = []
                        upload_data = []
                        upload_drop = []
                        download_drop = []
                        devices_data_to_create_bar_graph = []
                        # signal_data=[]
                        direction_in_table = []
                        packet_size_in_table = []
                        upload_list, download_list = [], []
                        rssi_data = []
                        data_iter = data[data['Iteration'] == i + 1]
                        avg_rtt_data = []

                        if data_iter.empty:
                            logger.warning(
                                "Skipping report section for iteration %s at coordinate %s because no monitoring data was collected.",
                                i + 1, coordinate)
                            continue
                        # Every configured angle is walked here, but a stop (or failed rotation) can end a visit before
                        # some angles run - those have no rows
                        if self.rotation_enabled and data_iter[data_iter["Angle"] == float(angle)].empty:
                            logger.warning(
                                "Skipping report section for angle %s at coordinate %s because it was not measured.",
                                angle, coordinate)
                            continue

                        # for sig in self.signal_list[0:int(incremental_capacity_list[i])]:
                        #     signal_data.append(int(sig)*(-1))
                        # rssi_signal_data.append(signal_data)

                        # Fetch devices_on_running from real_client_list
                        for j in range(data1[i][-1]):
                            devices_on_running.append(self.real_client_list[j].split(" ")[-1])

                        # Fetch download_data and upload_data based on load_type and direction
                        for k in devices_on_running:
                            # individual_device_data=[]

                            # Checking individual device download and upload rate by searching device name in dataframe
                            columns_with_substring = [col for col in data_iter.columns if k in col]
                            if self.rotation_enabled:
                                angle = float(angle)
                                filtered_df = data_iter.loc[data_iter["Angle"] == angle, columns_with_substring]
                            else:
                                filtered_df = data_iter[columns_with_substring]
                            download_col = filtered_df[[col for col in filtered_df.columns if "Download" in col][0]].values.tolist()
                            upload_col = filtered_df[[col for col in filtered_df.columns if "Upload" in col][0]].values.tolist()
                            upload_drop_col = filtered_df[[col for col in filtered_df.columns if "Tx % Drop" in col][0]].values.tolist()
                            download_drop_col = filtered_df[[col for col in filtered_df.columns if "Rx % Drop " in col][0]].values.tolist()
                            rssi_col = filtered_df[[col for col in filtered_df.columns if "RSSI" in col][0]].values.tolist()
                            if self.load_type == "wc_intended_load":
                                if self.direction == "Bi-direction":

                                    # Append average download and upload data from filtered dataframe
                                    download_data.append(round(sum(download_col) / len(download_col), 2))
                                    upload_data.append(round(sum(upload_col) / len(upload_col), 2))
                                    # Append average upload and download drop from filtered dataframe
                                    upload_drop.append(round(sum(upload_drop_col) / len(upload_drop_col), 2))
                                    download_drop.append(round(sum(download_drop_col) / len(download_drop_col), 2))
                                    rssi_data.append(round(sum(rssi_col) / len(rssi_col)) * -1)
                                    avg_rtt_data.append(round(filtered_df[[col for col in filtered_df.columns if "Average RTT " in col][0]].loc[lambda rtt: rtt > 0].mean(), 2) if (
                                        filtered_df[[col for col in filtered_df.columns if "Average RTT " in col][0]] > 0).any() else 0)
                                    # Calculate and append upload and download throughput to lists
                                    upload_list.append(str(round((int(self.cx_profile.side_a_min_bps) / 1000000) / int(incremental_capacity_list[i]), 2)))
                                    download_list.append(str(round((int(self.cx_profile.side_b_min_bps) / 1000000) / int(incremental_capacity_list[i]), 2)))
                                    if self.cx_profile.side_a_min_pdu == -1:
                                        packet_size_in_table.append('AUTO')
                                    else:
                                        packet_size_in_table.append(self.cx_profile.side_a_min_pdu)
                                    direction_in_table.append(self.direction)

                                elif self.direction == 'Download':

                                    # Append average download data from filtered dataframe
                                    download_data.append(round(sum(download_col) / len(download_col), 2))

                                    # Append 0 for upload data
                                    upload_data.append(0)

                                    rssi_data.append(round(sum(rssi_col) / len(rssi_col)) * -1)

                                    # Calculate and append upload and download throughput to lists
                                    upload_list.append(str(round((int(self.cx_profile.side_a_min_bps) / 1000000) / int(incremental_capacity_list[i]), 2)))
                                    download_list.append(str(round((int(self.cx_profile.side_b_min_bps) / 1000000) / int(incremental_capacity_list[i]), 2)))
                                    avg_rtt_data.append(round(filtered_df[[col for col in filtered_df.columns if "Average RTT " in col][0]].loc[lambda rtt: rtt > 0].mean(), 2) if (
                                        filtered_df[[col for col in filtered_df.columns if "Average RTT " in col][0]] > 0).any() else 0)
                                    # Append average download drop data from filtered dataframe

                                    download_drop.append(round(sum(download_drop_col) / len(download_drop_col), 2))
                                    if self.cx_profile.side_a_min_pdu == -1:
                                        packet_size_in_table.append('AUTO')
                                    else:
                                        packet_size_in_table.append(self.cx_profile.side_a_min_pdu)
                                    direction_in_table.append(self.direction)

                                elif self.direction == 'Upload':

                                    # Calculate and append upload and download throughput to lists
                                    upload_list.append(str(round((int(self.cx_profile.side_a_min_bps) / 1000000) / int(incremental_capacity_list[i]), 2)))
                                    download_list.append(str(round((int(self.cx_profile.side_b_min_bps) / 1000000) / int(incremental_capacity_list[i]), 2)))

                                    rssi_data.append(round(sum(rssi_col) / len(rssi_col)) * -1)

                                    # Append Average upload data from filtered dataframe
                                    upload_data.append(round(sum(upload_col) / len(upload_col), 2))
                                    # Append 0 for download data
                                    download_data.append(0)
                                    # Append average upload drop data from filtered dataframe
                                    upload_drop.append(round(sum(upload_drop_col) / len(upload_drop_col), 2))
                                    avg_rtt_data.append(round(filtered_df[[col for col in filtered_df.columns if "Average RTT " in col][0]].loc[lambda rtt: rtt > 0].mean(), 2) if (
                                        filtered_df[[col for col in filtered_df.columns if "Average RTT " in col][0]] > 0).any() else 0)

                                    if self.cx_profile.side_a_min_pdu == -1:
                                        packet_size_in_table.append('AUTO')
                                    else:
                                        packet_size_in_table.append(self.cx_profile.side_a_min_pdu)
                                    direction_in_table.append(self.direction)

                            else:

                                if self.direction == "Bi-direction":
                                    # Append average download and upload data from filtered dataframe
                                    download_data.append(round(sum(download_col) / len(download_col), 2))
                                    upload_data.append(round(sum(upload_col) / len(upload_col), 2))
                                    # Append average download and upload drop data from filtered dataframe
                                    upload_drop.append(round(sum(upload_drop_col) / len(upload_drop_col), 2))
                                    download_drop.append(round(sum(download_drop_col) / len(download_drop_col), 2))
                                    # upload_data.append(filtered_df[[col for col in  filtered_df.columns if "Upload" in col][0]].values.tolist()[-1])
                                    rssi_data.append(round(sum(rssi_col) / len(rssi_col)) * -1)
                                    avg_rtt_data.append(round(filtered_df[[col for col in filtered_df.columns if "Average RTT " in col][0]].loc[lambda rtt: rtt > 0].mean(), 2) if (
                                        filtered_df[[col for col in filtered_df.columns if "Average RTT " in col][0]] > 0).any() else 0)

                                    # Calculate and append upload and download throughput to lists
                                    upload_list.append(str(round(int(self.cx_profile.side_a_min_bps) / 1000000, 2)))
                                    download_list.append(str(round(int(self.cx_profile.side_b_min_bps) / 1000000, 2)))

                                    if self.cx_profile.side_a_min_pdu == -1:
                                        packet_size_in_table.append('AUTO')
                                    else:
                                        packet_size_in_table.append(self.cx_profile.side_a_min_pdu)
                                    direction_in_table.append(self.direction)
                                elif self.direction == 'Download':

                                    # Append average download data from filtered dataframe
                                    download_data.append(round(sum(download_col) / len(download_col), 2))
                                    # Append 0 for upload data
                                    upload_data.append(0)
                                    rssi_data.append(round(sum(rssi_col) / len(rssi_col)) * -1)
                                    avg_rtt_data.append(round(filtered_df[[col for col in filtered_df.columns if "Average RTT " in col][0]].loc[lambda rtt: rtt > 0].mean(), 2) if (
                                        filtered_df[[col for col in filtered_df.columns if "Average RTT " in col][0]] > 0).any() else 0)

                                    # Calculate and append upload and download throughput to lists
                                    upload_list.append(str(round(int(self.cx_profile.side_a_min_bps) / 1000000, 2)))
                                    download_list.append(str(round(int(self.cx_profile.side_b_min_bps) / 1000000, 2)))
                                    # Append average download drop data from filtered dataframe
                                    download_drop.append(round(sum(download_drop_col) / len(download_drop_col), 2))
                                    if self.cx_profile.side_a_min_pdu == -1:
                                        packet_size_in_table.append('AUTO')
                                    else:
                                        packet_size_in_table.append(self.cx_profile.side_a_min_pdu)
                                    direction_in_table.append(self.direction)
                                elif self.direction == 'Upload':

                                    # Calculate and append upload and download throughput to lists
                                    upload_list.append(str(round(int(self.cx_profile.side_a_min_bps) / 1000000, 2)) + "Mbps")
                                    download_list.append(str(round(int(self.cx_profile.side_b_min_bps) / 1000000, 2)) + "Mbps")
                                    rssi_data.append(round(sum(rssi_col) / len(rssi_col)) * -1)
                                    avg_rtt_data.append(round(filtered_df[[col for col in filtered_df.columns if "Average RTT " in col][0]].loc[lambda rtt: rtt > 0].mean(), 2) if (
                                        filtered_df[[col for col in filtered_df.columns if "Average RTT " in col][0]] > 0).any() else 0)

                                    # Append average upload data from filtered dataframe
                                    upload_data.append(round(sum(upload_col) / len(upload_col), 2))
                                    # Append average upload drop data from filtered dataframe
                                    upload_drop.append(round(sum(upload_drop_col) / len(upload_drop_col), 2))

                                    # Append 0 for download data
                                    download_data.append(0)

                                    if self.cx_profile.side_a_min_pdu == -1:
                                        packet_size_in_table.append('AUTO')
                                    else:
                                        packet_size_in_table.append(self.cx_profile.side_a_min_pdu)
                                    direction_in_table.append(self.direction)

                        data_set_in_graph = []
                        data_for_angle = []
                        if self.rotation_enabled:
                            angle = float(angle)
                            data_for_angle = data[data["Angle"] == angle]
                        # Depending on the test direction, retrieve corresponding throughput data,
                        # organize it into datasets for graphing, and calculate real-time average throughput values accordingly.
                        if self.direction == "Bi-direction":
                            if self.rotation_enabled:
                                download_values_list = data_for_angle['Overall Download'][data_for_angle['Iteration'] == i + 1].values.tolist()
                                upload_values_list = data_for_angle['Overall Upload'][data_for_angle['Iteration'] == i + 1].values.tolist()
                            else:
                                download_values_list = data['Overall Download'][data['Iteration'] == i + 1].values.tolist()
                                upload_values_list = data['Overall Upload'][data['Iteration'] == i + 1].values.tolist()
                            data_set_in_graph.append(download_values_list)
                            data_set_in_graph.append(upload_values_list)
                            devices_data_to_create_bar_graph.append(download_data)
                            devices_data_to_create_bar_graph.append(upload_data)
                            label_data = ['Download', 'Upload']
                            if not self.rotation_enabled:
                                real_time_data = (
                                    f"Real Time Throughput: Achieved Throughput: Download:{round(sum(download_data[0:int(incremental_capacity_list[i])]), 2)} Mbps, "
                                    f"Upload: {round(sum(upload_data[0:int(incremental_capacity_list[i])]), 2)} Mbps"
                                )
                            else:
                                real_time_data = (
                                    f"Real Time Throughput: Achieved Throughput At Angle {angle}: Download: {round(sum(download_data[0:int(incremental_capacity_list[i])]), 2)} Mbps, "
                                    f"Upload: {round(sum(upload_data[0:int(incremental_capacity_list[i])]), 2)} Mbps"
                                )

                        elif self.direction == 'Download':
                            if self.rotation_enabled:
                                download_values_list = data_for_angle['Overall Download'][data_for_angle['Iteration'] == i + 1].values.tolist()
                            else:
                                download_values_list = data['Overall Download'][data['Iteration'] == i + 1].values.tolist()
                            data_set_in_graph.append(download_values_list)
                            devices_data_to_create_bar_graph.append(download_data)
                            label_data = ['Download']
                            if not self.rotation_enabled:
                                real_time_data = f"Real Time Throughput: Achieved Throughput: Download : {round(((sum(download_data[0:int(incremental_capacity_list[i])]))), 2)} Mbps"
                            else:
                                real_time_data = f"Real Time Throughput: Achieved Throughput At Angle {angle}: Download : {round(((sum(download_data[0:int(incremental_capacity_list[i])]))), 2)} Mbps"

                        elif self.direction == 'Upload':
                            if self.rotation_enabled:
                                upload_values_list = data_for_angle['Overall Upload'][data_for_angle['Iteration'] == i + 1].values.tolist()
                            else:
                                upload_values_list = data['Overall Upload'][data['Iteration'] == i + 1].values.tolist()
                            data_set_in_graph.append(upload_values_list)
                            devices_data_to_create_bar_graph.append(upload_data)
                            label_data = ['Upload']
                            if not self.rotation_enabled:
                                real_time_data = f"Real Time Throughput: Achieved Throughput: Upload : {round((sum(upload_data[0:int(incremental_capacity_list[i])])), 2)} Mbps"
                            else:
                                real_time_data = f"Real Time Throughput: Achieved Throughput At Angle {angle}: Upload : {round((sum(upload_data[0:int(incremental_capacity_list[i])])), 2)} Mbps"

                        if len(incremental_capacity_list) > 1:
                            report.set_custom_html(f"<h2><u>Iteration-{i + 1}: Number of Devices Running : {len(devices_on_running)}</u></h2>")
                            report.build_custom()

                        report.set_obj_html(
                            _obj_title=f"{real_time_data}",
                            _obj=" ")
                        report.build_objective()
                        # Tag the graph filename with the cycle for a multi-cycle
                        # run, otherwise revisits of the same coordinate collide.
                        cycle_tag = "_cycle{}".format(cycle_num) if multi_cycle else ""
                        if self.rotation_enabled:
                            xaxis_categories = data_for_angle['TIMESTAMP'][data_for_angle['Iteration'] == i + 1].values.tolist()
                            graph_image_name = "line_graph{}_{}_{}{}".format(coordinate, angle, i, cycle_tag)
                        else:
                            xaxis_categories = data['TIMESTAMP'][data['Iteration'] == i + 1].values.tolist()
                            graph_image_name = "line_graph{}_{}{}".format(coordinate, i, cycle_tag)
                        graph_png = lf_line_graph(
                            _data_set=data_set_in_graph,
                            _xaxis_name="Time",
                            _yaxis_name="Throughput (Mbps)",
                            _xaxis_categories=xaxis_categories,
                            _label=label_data,
                            _graph_image_name=graph_image_name
                        ).build_line_graph()
                        # logger.info("graph name {}".format(graph_png))
                        report.set_graph_image(graph_png)
                        report.move_graph_image()

                        report.build_graph()

                        if self.group_name:
                            report.set_obj_html(
                                _obj_title="Overall Tabular Results for all Wi-Fi Clients",
                                _obj="The below tables provide detailed per-group throughput results for all Wi-Fi clients.")
                        else:

                            report.set_obj_html(
                                _obj_title="Overall Tabular Results for all Wi-Fi Clients",
                                _obj="The below table provides detailed per-client throughput results -- intended and "
                                     "attained throughput, drop percentage, and scoring -- for all Wi-Fi clients.")
                        report.build_objective()
                        self.mac_id_list = [item.split()[-1] if ' ' in item else item for item in self.mac_id_list]
                        if self.expected_passfail_value or self.device_csv_name:
                            test_input_list, pass_fail_list = self.get_pass_fail_list(device_type, incremental_capacity_list[i], devices_on_running, download_data, upload_data)
                        if self.group_name:
                            for key, val in self.group_device_map.items():
                                if self.expected_passfail_value or self.device_csv_name:
                                    # Generating Dataframe when Groups with their profiles and pass_fail case is specified
                                    dataframe = self.generate_dataframe(val,
                                                                        device_type[0:int(incremental_capacity_list[i])],
                                                                        devices_on_running[0:int(incremental_capacity_list[i])],
                                                                        self.ssid_list[0:int(incremental_capacity_list[i])],
                                                                        self.mac_id_list[0:int(incremental_capacity_list[i])],
                                                                        self.channel_list[0:int(incremental_capacity_list[i])],
                                                                        self.mode_list[0:int(incremental_capacity_list[i])],
                                                                        direction_in_table[0:int(incremental_capacity_list[i])],
                                                                        download_list[0:int(incremental_capacity_list[i])],
                                                                        [str(n) for n in avg_rtt_data[0:int(incremental_capacity_list[i])]],
                                                                        [str(n) + " Mbps" for n in download_data[0:int(incremental_capacity_list[i])]],
                                                                        upload_list[0:int(incremental_capacity_list[i])],
                                                                        [str(n) + " Mbps" for n in upload_data[0:int(incremental_capacity_list[i])]],
                                                                        ['' if n == 0 else '-' + str(n) + " dbm" for n in rssi_data[0:int(incremental_capacity_list[i])]],
                                                                        test_input_list,
                                                                        self.link_speed_list[0:int(incremental_capacity_list[i])],
                                                                        [str(n) for n in packet_size_in_table[0:int(incremental_capacity_list[i])]],
                                                                        pass_fail_list,
                                                                        upload_drop,
                                                                        download_drop)
                                # Generating Dataframe for groups when pass_fail case is not specified
                                else:
                                    dataframe = self.generate_dataframe(val,
                                                                        device_type[0:int(incremental_capacity_list[i])],
                                                                        devices_on_running[0:int(incremental_capacity_list[i])],
                                                                        self.ssid_list[0:int(incremental_capacity_list[i])],
                                                                        self.mac_id_list[0:int(incremental_capacity_list[i])],
                                                                        self.channel_list[0:int(incremental_capacity_list[i])],
                                                                        self.mode_list[0:int(incremental_capacity_list[i])],
                                                                        direction_in_table[0:int(incremental_capacity_list[i])],
                                                                        download_list[0:int(incremental_capacity_list[i])],
                                                                        [str(n) for n in avg_rtt_data[0:int(incremental_capacity_list[i])]],
                                                                        [str(n) + " Mbps" for n in download_data[0:int(incremental_capacity_list[i])]],
                                                                        upload_list[0:int(incremental_capacity_list[i])],
                                                                        [str(n) + " Mbps" for n in upload_data[0:int(incremental_capacity_list[i])]],
                                                                        ['' if n == 0 else '-' + str(n) + " dbm" for n in rssi_data[0:int(incremental_capacity_list[i])]],
                                                                        [],
                                                                        self.link_speed_list[0:int(incremental_capacity_list[i])],
                                                                        [str(n) for n in packet_size_in_table[0:int(incremental_capacity_list[i])]],
                                                                        [],
                                                                        upload_drop,
                                                                        download_drop)
                                if dataframe:
                                    report.set_obj_html("", "Group: {}".format(key))
                                    report.build_objective()
                                    dataframe1 = pd.DataFrame(dataframe)
                                    report.set_table_dataframe(dataframe1)
                                    report.build_table()
                        else:
                            bk_dataframe = {
                                " Username": devices_on_running[0:int(incremental_capacity_list[i])],
                                " Device Type ": device_type[0:int(incremental_capacity_list[i])],
                                " SSID ": self.ssid_list[0:int(incremental_capacity_list[i])],
                                " MAC ": self.mac_id_list[0:int(incremental_capacity_list[i])],
                                " Channel ": self.channel_list[0:int(incremental_capacity_list[i])],
                                " Mode": self.mode_list[0:int(incremental_capacity_list[i])],
                                # " Direction":direction_in_table[0:int(incremental_capacity_list[i])],
                                " Offered download rate (Mbps) ": download_list[0:int(incremental_capacity_list[i])],
                                " Observed Average download rate (Mbps) ": [str(n) for n in download_data[0:int(incremental_capacity_list[i])]],
                                " Offered upload rate (Mbps) ": upload_list[0:int(incremental_capacity_list[i])],
                                " Observed Average upload rate (Mbps) ": [str(n) for n in upload_data[0:int(incremental_capacity_list[i])]],
                                " RSSI (dBm) ": ['' if n == 0 else '-' + str(n) for n in rssi_data[0:int(incremental_capacity_list[i])]],
                                # " Link Speed ":self.link_speed_list[0:int(incremental_capacity_list[i])],
                                " Average RTT (ms)": avg_rtt_data[0:int(incremental_capacity_list[i])],
                                " Packet Size(Bytes) ": [str(n) for n in packet_size_in_table[0:int(incremental_capacity_list[i])]],
                            }
                            if self.direction == "Bi-direction":
                                bk_dataframe[" Avg Drop % UL "] = upload_drop
                                bk_dataframe[" Avg Drop % DL "] = download_drop
                            elif self.direction == 'Download':
                                bk_dataframe[" Avg Drop % DL "] = download_drop
                                # adding rx drop while uploading as 0
                                bk_dataframe[" Avg Drop % UL "] = [0.0] * len(download_drop)

                            else:
                                bk_dataframe[" Avg Drop % UL "] = upload_drop
                                # adding rx drop while downloading as 0
                                bk_dataframe[" Avg Drop % DL "] = [0.0] * len(upload_drop)
                            if self.expected_passfail_value or self.device_csv_name:
                                bk_dataframe[" Expected " + self.direction + " rate "] = [str(n) + " Mbps" for n in test_input_list]
                                bk_dataframe[" Status "] = pass_fail_list
                            dataframe1 = pd.DataFrame(self.filter_direction_fields(bk_dataframe))
                            report.set_table_dataframe(dataframe1)
                            report.build_table()

                            if coordinate in self.battery_log:
                                if self.rotation_enabled and (angle in self.battery_log[coordinate]):
                                    report.set_custom_html(f"<h2>Robot went to charging Dock at {self.battery_log[coordinate][angle]}</h2>")
                                    report.build_custom()
                                else:
                                    report.set_custom_html(f"<h2>Robot went to charging Dock at {self.battery_log[coordinate]}</h2>")
                                    report.build_custom()

                        report.set_custom_html('<hr>')
                        report.build_custom()

        # Wi-Fi connectivity stats
        self.add_wifi_analysis_to_report(report)
        if self.background_ping:
            self.background_ping.add_background_ping_to_report(
                report, csv_file=os.path.join(report.path_date_time, "client_connectivity_ping_statistics.csv"), date_axis=True)
        if self.device_issue_log:
            pd.DataFrame(self.device_issue_log).to_csv(os.path.join(report_path_date_time, "clients_issue.csv"), index=False)
        # report.build_custom()
        report.build_footer()
        report.write_html()
        report.write_pdf(_orientation="Landscape")
        logger.info("Monitoring Duration: %s", self.format_monitoring_duration())

    # Creates a separate DataFrame for each group of devices.

    def generate_dataframe(self, groupdevlist, typeofdevice, devusername, devssid, devmac, devchannel, devmode, devdirection, devofdownload, devrtt, devobsdownload,
                           devoffupload, devobsupload, devrssi, devExpected, devlinkspeed, devpacketsize, devstatus, upload_drop, download_drop):
        """
        Creates a separate DataFrame for each group of devices.

        Returns:
            DataFrame: A DataFrame for each device group.
            Returns None if neither device in a group is configured.
        """

        device_type = []
        username = []
        ssid = []
        mac = []
        channel = []
        mode = []
        direction = []
        offdownload = []
        obsdownload = []
        offupload = []
        obsupload = []
        rssi = []
        input_list = []
        linkspeed = []
        packetsize = []
        statuslist = []
        avg_updrop = []
        avg_dndrop = []
        avgrtt = []
        interop_tab_data = self.json_get('/adb/')["devices"]
        for i in range(len(typeofdevice)):
            for j in groupdevlist:
                if j == devusername[i] and typeofdevice[i] != 'Android':
                    device_type.append(typeofdevice[i])
                    username.append(devusername[i])
                    ssid.append(devssid[i])
                    mac.append(devmac[i])
                    channel.append(devchannel[i])
                    mode.append(devmode[i])
                    direction.append(devdirection[i])
                    offdownload.append(devofdownload[i])
                    obsdownload.append(devobsdownload[i])
                    offupload.append(devoffupload[i])
                    obsupload.append(devobsupload[i])
                    rssi.append(devrssi[i])
                    linkspeed.append(devlinkspeed[i])
                    avgrtt.append(devrtt[i])
                    if len(upload_drop) != 0:
                        avg_updrop.append(upload_drop[i])
                    if len(download_drop) != 0:
                        avg_dndrop.append(download_drop[i])
                    if devpacketsize != []:
                        packetsize.append(devpacketsize[i])
                    if self.expected_passfail_value or self.device_csv_name:
                        statuslist.append(devstatus[i])
                        input_list.append(devExpected[i])

                else:
                    for dev in interop_tab_data:
                        for item in dev.values():
                            if item['user-name'] == devusername[i] and j == item['name'].split('.')[2]:
                                device_type.append(typeofdevice[i])
                                username.append(devusername[i])
                                ssid.append(devssid[i])
                                mac.append(devmac[i])
                                channel.append(devchannel[i])
                                mode.append(devmode[i])
                                direction.append(devdirection[i])
                                offdownload.append(devofdownload[i])
                                obsdownload.append(devobsdownload[i])
                                offupload.append(devoffupload[i])
                                obsupload.append(devobsupload[i])
                                rssi.append(devrssi[i])
                                avgrtt.append(devrtt[i])
                                linkspeed.append(devlinkspeed[i])
                                if len(upload_drop) != 0:
                                    avg_updrop.append(upload_drop[i])
                                if len(download_drop) != 0:
                                    avg_dndrop.append(download_drop[i])
                                if devpacketsize != []:
                                    packetsize.append(devpacketsize[i])
                                if self.expected_passfail_value or self.device_csv_name:
                                    statuslist.append(devstatus[i])
                                    input_list.append(devExpected[i])
        if devpacketsize != []:
            if len(username) != 0:
                dataframe = {
                    " Username": username,
                    " Device Type ": device_type,
                    " SSID ": ssid,
                    " MAC ": mac,
                    " Channel ": channel,
                    " Mode": mode,
                    " Direction": direction,
                    " Offered download rate ": offdownload,
                    " Observed download rate ": obsdownload,
                    " Offered upload rate ": offupload,
                    " Observed upload rate ": obsupload,
                    " RSSI ": rssi,
                    " Link Speed ": linkspeed,
                    " Packet Size(Bytes) ": packetsize,
                    " RTT ": avgrtt
                }

                if self.direction == "Bi-direction":
                    dataframe[" Avg Drop % UL "] = avg_updrop
                    dataframe[" Avg Drop % DL "] = avg_dndrop
                elif self.direction == 'Download':
                    dataframe[" Avg Drop % DL "] = avg_dndrop
                    # adding rx drop while uploading as 0
                    dataframe[" Avg Drop % UL "] = [0.0] * len(avg_dndrop)

                else:
                    dataframe[" Avg Drop % UL "] = avg_updrop

                    # adding rx drop while downloading as 0
                    dataframe[" Avg Drop % DL "] = [0.0] * len(avg_updrop)
                if self.expected_passfail_value or self.device_csv_name:
                    dataframe[" Expected " + self.direction + " rate "] = input_list
                    dataframe[" Status "] = statuslist
                return self.filter_direction_fields(dataframe)
        else:
            if len(username) != 0:
                dataframe = {
                    " Username": username,
                    " Device Type ": device_type,
                    " SSID ": ssid,
                    " MAC ": mac,
                    " Channel ": channel,
                    " Mode": mode,
                    " Direction": direction,
                    " Offered download rate ": offdownload,
                    " Observed download rate ": obsdownload,
                    " Offered upload rate ": offupload,
                    " Observed upload rate ": obsupload,
                    " RSSI ": rssi,
                    " Link Speed ": linkspeed,
                    " RTT ": avgrtt
                }
                if self.direction == "Bi-direction":
                    dataframe[" Avg Drop % UL "] = avg_updrop
                    dataframe[" Avg Drop % DL "] = avg_dndrop
                elif self.direction == 'Download':
                    dataframe[" Avg Drop % DL "] = avg_dndrop
                    # adding rx drop while uploading as 0
                    dataframe[" Avg Drop % UL "] = [0.0] * len(avg_dndrop)

                else:
                    dataframe[" Avg Drop % UL "] = avg_updrop

                    # adding rx drop while downloading as 0
                    dataframe[" Avg Drop % DL "] = [0.0] * len(avg_updrop)
                if self.expected_passfail_value or self.device_csv_name:
                    dataframe[" Expected " + self.direction + " rate "] = input_list
                    dataframe[" Status "] = statuslist
                return self.filter_direction_fields(dataframe)

        return None

    def get_pass_fail_list(self, device_type, curr_incremental_capacity, devices_on_running, download_data, upload_data):
        test_input_list = []
        pass_fail_list = []
        if not self.do_interoperability:
            # When pass_fail csv specified
            if self.expected_passfail_value == '' or self.expected_passfail_value is None:
                res_list = []
                interop_tab_data = self.json_get('/adb/')["devices"]
                for j in range(len(device_type[0:int(curr_incremental_capacity)])):
                    if device_type[0:int(curr_incremental_capacity)][j] != 'Android':
                        res_list.append(devices_on_running[0:int(curr_incremental_capacity)][j])
                    else:
                        for dev in interop_tab_data:
                            for item in dev.values():
                                if item['user-name'] == devices_on_running[0:int(curr_incremental_capacity)][j]:
                                    res_list.append(item['name'].split('.')[2])

                with open(self.device_csv_name, mode='r') as file:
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
                        logger.info(f'Pass/Fail threshold for device {device} not found in the CSV. Using default threshold of 5 Mbps.')
                        test_input_list.append(5)
            # When expected_pass_fail value specified
            else:
                test_input_list = [self.expected_passfail_value for val in range(len(devices_on_running[0:int(curr_incremental_capacity)]))]

            for k in range(len(test_input_list)):
                if self.csv_direction.split('_')[2] == 'BiDi':
                    if float(test_input_list[k]) <= (float([n for n in upload_data[0:int(curr_incremental_capacity)]][k]) + float([n for n in download_data[0:int(curr_incremental_capacity)]][k])):
                        pass_fail_list.append('PASS')
                    else:
                        pass_fail_list.append('FAIL')
                elif self.csv_direction.split('_')[2] == 'UL':
                    if float(test_input_list[k]) <= float([n for n in upload_data[0:int(curr_incremental_capacity)]][k]):
                        pass_fail_list.append('PASS')
                    else:
                        pass_fail_list.append('FAIL')
                else:

                    if float(test_input_list[k]) <= float([n for n in download_data[0:int(curr_incremental_capacity)]][k]):
                        pass_fail_list.append('PASS')
                    else:
                        pass_fail_list.append('FAIL')
        else:
            if self.expected_passfail_value == '' or self.expected_passfail_value is None:
                res_list = []
                interop_tab_data = self.json_get('/adb/')["devices"]
                if device_type[int(curr_incremental_capacity) - 1] != 'Android':
                    res_list.append(devices_on_running[-1])
                else:
                    for dev in interop_tab_data:
                        for item in dev.values():
                            if item['user-name'] == devices_on_running[-1]:
                                res_list.append(item['name'].split('.')[2])
                                break

                with open(self.device_csv_name, mode='r') as file:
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
                        logger.info(f'Pass/Fail threshold for device {device} not found in the CSV. Using default threshold of 5 Mbps.')
                        test_input_list.append(5)
            # when expected_pass_fail value specified
            else:
                for _ in [devices_on_running[-1]]:
                    test_input_list.append(self.expected_passfail_value)
            for k in range(len(test_input_list)):
                if self.csv_direction.split('_')[2] == 'BiDi':
                    if float(test_input_list[k]) <= (float([n for n in [(upload_data[-1])]][k]) + float([n for n in [(download_data[-1])]][k])):
                        pass_fail_list.append('PASS')
                    else:
                        pass_fail_list.append('FAIL')
                elif self.csv_direction.split('_')[2] == 'UL':
                    if float(test_input_list[k]) <= float([n for n in [(upload_data[-1])]][k]):
                        pass_fail_list.append('PASS')
                    else:
                        pass_fail_list.append('FAIL')
                else:

                    if float(test_input_list[k]) <= float([n for n in [(download_data[-1])]][k]):
                        pass_fail_list.append('PASS')
                    else:
                        pass_fail_list.append('FAIL')

        return test_input_list, pass_fail_list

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

    # Converting the upstream_port to IP address for configuration purposes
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

    def add_live_view_images_to_report(self, report):
        """
        This function looks for live view images for each floor
        in the 'live_view_images' folder within `self.result_dir`.
        It waits up to **60 seconds** for each image. If an image is found,
        it's added to the `report` on a new page; otherwise, it's skipped.
        """
        for floor in range(0, int(self.total_floors)):
            throughput_image_path = os.path.join(self.result_dir, "live_view_images", f"{self.test_name}_throughput_{floor + 1}.png")
            rssi_image_path = os.path.join(self.result_dir, "live_view_images", f"{self.test_name}_rssi_{floor + 1}.png")
            timeout = 60  # seconds
            start_time = time.time()

            while not (os.path.exists(throughput_image_path) and os.path.exists(rssi_image_path)):
                if time.time() - start_time > timeout:
                    print("Timeout: Images not found within 60 seconds.")
                    break
                time.sleep(1)
            for label, image_path in (("Throughput", throughput_image_path), ("RSSI", rssi_image_path)):
                if os.path.exists(image_path):
                    report.set_custom_html('<div style="page-break-before: always;"></div>')
                    report.build_custom()
                    with open(image_path, "rb") as image_file:
                        image_base64 = base64.b64encode(image_file.read()).decode("ascii")
                    report.set_custom_html(f"<div class='chart-card'><img src='data:image/png;base64,{image_base64}' alt='' /></div>")
                else:
                    report.set_custom_html(
                        f'<p><i>{label} heatmap (Floor {floor + 1}) is not available - the capture may '
                        'have failed or the browser was closed before it was uploaded.</i></p>')
                report.build_custom()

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

# To validate the input args


def validate_args(args):
    if args.group_name:
        selected_groups = args.group_name.split(',')
    else:
        selected_groups = []
    if args.profile_name:
        selected_profiles = args.profile_name.split(',')
    else:
        selected_profiles = []
    if args.expected_passfail_value and args.device_csv_name:
        logger.error("Specify either expected_passfail_value or device_csv_name")
        exit(1)
    if len(selected_groups) != len(selected_profiles):
        logger.error("Number of groups should match number of profiles")
        exit(1)
    elif args.group_name and args.profile_name and args.file_name and args.device_list != []:
        logger.error("Either group name or device list should be entered not both")
        exit(1)
    elif args.ssid and args.profile_name:
        logger.error("Either ssid or profile name should be given")
        exit(1)
    elif args.file_name and (args.group_name is None or args.profile_name is None):
        logger.error("Please enter the correct set of groups and profiles")
        exit(1)
    if args.config and args.group_name is None:
        if args.ssid is None:
            logger.error('For configuration need to Specify SSID , Password(Optional for "open" type security) and Security')
            exit(1)
        else:
            if args.passwd == '[BLANK]' and args.security.lower() != 'open' or args.passwd != '[BLANK]' and args.security.lower() == 'open':
                logger.error('Please provide valid passwd and security configuration')
                exit(1)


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
    The Client Capacity test and Interoperability test is designed to measure an Access Point’s client capacity and performance when handling different amounts of Real clients like android, Linux,
    windows, and IOS. The test allows the user to increase the number of clients in user-defined steps for each test iteration and measure the per client and the overall throughput for
    this test, we aim to assess the capacity of network to handle high volumes of traffic while
    each trial. Along with throughput other measurements made are client connection times, Station 4-Way Handshake time, DHCP times, and more. The expected behavior is for the
    AP to be able to handle several stations (within the limitations of the AP specs) and make sure all Clients get a fair amount of airtime both upstream and downstream. An AP that
    scales well will not show a significant overall throughput decrease as more Real clients are added.
    '''
    parser = argparse.ArgumentParser(
        prog="lf_interop_throughputput.py",
        formatter_class=argparse.RawTextHelpFormatter,
        epilog='''\
            Provides the available devices and allows user to run the wifi capacity test
            on particular devices by specifying direction as upload, download and bidirectional including different types of loads and incremental capacity.
            ''',
        description='''\

NAME: lf_interop_throughputput.py

PURPOSE: lf_interop_throughput.py will provide the available devices and allows user to run the wifi capacity test
on particular devices by specifying direction as upload, download and bidirectional including different types of loads and incremental capacity.
Will also run the interoperability test on particular devices by specifying direction as upload, download and bidirectional.

TO PERFORM THROUGHPUT TEST:

EXAMPLE-1:
Command Line Interface to run download scenario with desired resources
python3 lf_interop_throughput.py --mgr 192.168.214.219 --mgr_port 8080 --upstream_port eth1 --test_duration 1m --download 1000000 --traffic_type lf_udp --device_list 1.10,1.12

EXAMPLE-2:
Command Line Interface to run download scenario with incremental capacity
python3 lf_interop_throughput.py --mgr 192.168.214.219 --mgr_port 8080 --security wpa2 --upstream_port eth1 --test_duration 1m --download 1000000
--traffic_type lf_udp --incremental_capacity 1,2

EXAMPLE-3:
Command Line Interface to run upload scenario with packet size
python3 lf_interop_throughput.py --mgr 192.168.214.219 --mgr_port 8080 --security wpa2 --upstream_port eth1 --test_duration 1m --download 0 --upload 1000000 --traffic_type lf_udp --packet_size 17

EXAMPLE-4:
Command Line Interface to run bi-directional scenario with load_type
python3 lf_interop_throughput.py --mgr 192.168.214.219 --mgr_port 8080 --security wpa2 --upstream_port eth1 --test_duration 1m --download 1000000 --upload 1000000
--traffic_type lf_udp --load_type wc_intended_load

EXAMPLE-5:
Command Line Interface to run bi-directional scenario with report_timer
python3 lf_interop_throughput.py --mgr 192.168.214.219 --mgr_port 8080 --security wpa2 --upstream_port eth1 --test_duration 1m --download 1000000 --upload 1000000
--traffic_type lf_udp --report_timer 5s

EXAMPLE-6:
Command Line Interface to run bi-directional scenario in Interop web-GUI
python3 lf_interop_throughput.py --mgr 192.168.214.219 --mgr_port 8080 --security wpa2 --upstream_port eth1 --test_duration 1m --download 1000000 --upload 1000000
--traffic_type lf_udp --report_timer 5s --dowebgui

EXAMPLE-7:
Command Line Interface to run the test with precleanup
python3 lf_interop_throughput.py --mgr 192.168.214.219 --mgr_port 8080  --upstream_port eth1 --test_duration 1m --download 1000000 --traffic_type lf_udp --precleanup

EXAMPLE-8:
Command Line Interface to run the test with postcleanup
python3 lf_interop_throughput.py --mgr 192.168.214.219 --mgr_port 8080  --upstream_port eth1 --test_duration 1m --download 1000000 --traffic_type lf_udp --postcleanup

EXAMPLE-9:
Command Line Interface to run the test with incremental_capacity by raising incremental flag
python3 lf_interop_throughput.py --mgr 192.168.214.219 --mgr_port 8080  --upstream_port eth1 --test_duration 1m --download 1000000 --traffic_type lf_udp --incremental

EXAMPLE-10:
Command Line Interface to run download scenario with a background ping on the real clients
python3 lf_interop_throughput.py --mgr 192.168.207.75 --mgr_port 8080 --upstream_port eth1 --test_duration 1m --download 1000000 --traffic_type lf_tcp
--device_list 1.20,1.59,1.65 --enable_bg_ping --bg_ping_target 1.1.eth1

EXAMPLE-11:
Command Line Interface to run bidirectional scenario with Wi-Fi analysis and background ping on the real clients
python3 lf_interop_throughput.py --mgr 192.168.207.75 --mgr_port 8080 --security wpa2 --upstream_port eth1 --test_duration 2m --download 10000000
--upload 10000000 --traffic_type lf_udp --wifi_analysis --enable_bg_ping --precleanup --postcleanup

TO PERFORM INTEROPERABILITY TEST:

EXAMPLE-1:
Command Line Interface to run download scenario with desired resources
python3 lf_interop_throughput.py --mgr 192.168.214.219 --mgr_port 8080  --upstream_port eth1 --test_duration 1m --download 1000000 --traffic_type lf_udp --do_interoperability --device_list 1.10,1.12

EXAMPLE-2:
Command Line Interface to run bi-directional scenario in Interop web-GUI
python3 lf_interop_throughput.py --mgr 192.168.214.219 --mgr_port 8080 --security wpa2 --upstream_port eth1 --test_duration 1m --download 1000000 --upload 1000000
--traffic_type lf_udp --do_interoperability --dowebgui

EXAMPLE-3:
Command Line Interface to run the test with precleanup
python3 lf_interop_throughput.py --mgr 192.168.214.219 --mgr_port 8080  --upstream_port eth1 --test_duration 1m --download 1000000 --traffic_type lf_udp --do_interoperability --precleanup

EXAMPLE-4:
Command Line Interface to run the test with postcleanup
python3 lf_interop_throughput.py --mgr 192.168.214.219 --mgr_port 8080  --upstream_port eth1 --test_duration 1m --download 1000000 --traffic_type lf_udp --do_interoperability --postcleanup

EXAMPLE-5:
Command Line Interface to run the test with individual device configuration
python3 lf_interop_throughput.py --mgr 192.168.204.74 --mgr_port 8080 --upstream_port eth0 --test_duration 30s --traffic_type lf_udp --ssid NETGEAR_2G_wpa2 --passwd Password@123
--security wpa2 --do_interoperability --device_list 1.15,1.400 --download 10000000 --interoperability_config

EXAMPLE-6:
Command Line Interface to run interoperability test with Wi-Fi analysis and background ping
python3 lf_interop_throughput.py --mgr 192.168.220.125 --mgr_port 8080 --upstream_port eth2 --test_duration 1m --download 2000000000 --traffic_type lf_udp
--do_interoperability --wifi_analysis --enable_bg_ping
SCRIPT_CLASSIFICATION :  Test

SCRIPT_CATEGORIES:   Performance,  Functional, Report Generation

NOTES:
1.Use './lf_interop_qos.py --help' to see command line usage and options
2.Please enter the download or upload rate in bps
3.Inorder to perform intended load please pass 'wc_intended_load' in load_type argument.
4.Please pass incremental values seperated by commas ',' in incremental_capacity argument.
5.Please enter packet_size in bps.
6.After passing cli, a list will be displayed on terminal which contains available resources to run test.
The following sentence will be displayed
Enter the desired resources to run the test:
Please enter the port numbers seperated by commas ','.
Example:
Enter the desired resources to run the test:1.10,1.11,1.12,1.13,1.202,1.203,1.303

STATUS: BETA RELEASE

VERIFIED_ON:
Working date - 26/07/2024
Build version - 5.4.8
kernel version - 6.2.16+

License: Free to distribute and modify. LANforge systems must be licensed.
Copyright (C) 2020-2026 Candela Technologies Inc.

''')

    required = parser.add_argument_group('Required arguments to run throughput.py')
    optional = parser.add_argument_group('Optional arguments to run throughput.py')

    required.add_argument('--device_list', help="Enter the devices on which the test should be run", default=[])
    required.add_argument('--mgr', '--lfmgr', default='localhost', help='hostname for where LANforge GUI is running')
    required.add_argument('--mgr_port', '--port', default=8080, help='port LANforge GUI HTTP service is running on')
    required.add_argument('--upstream_port', '-u', default='eth1', help='non-station port that generates traffic: <resource>.<port>, e.g: 1.eth1')
    required.add_argument('--ssid', help='WiFi SSID for script objects to associate to')
    required.add_argument('--passwd', '--password', '--key', default="[BLANK]", help='WiFi passphrase/password/key')
    required.add_argument('--traffic_type', help='Select the Traffic Type [lf_udp, lf_tcp]', required=False)
    required.add_argument('--upload', help='--upload traffic load per connection (upload rate)', default='2560')
    required.add_argument('--download', help='--download traffic load per connection (download rate)', default='2560')
    required.add_argument('--test_duration', help='--test_duration sets the duration of the test', default="")
    required.add_argument('--report_timer', help='--duration to collect data', default="5s")
    required.add_argument('--ap_name', help="AP Model Name", default="Test-AP")
    required.add_argument('--dowebgui', help="If true will execute script for webgui", action='store_true')
    required.add_argument('--tos', default="Best_Efforts")
    required.add_argument('--packet_size', help='Determine the size of the packet in which Packet Size Should be Greater than 16B or less than 64KB(65507)', default="-1")
    required.add_argument('--incremental_capacity',
                          help='Specify the incremental values for network load testing as a comma-separated list (e.g., 10,20,30). This defines the increments in bandwidth to evaluate performance under varying load conditions.',  # noqa: E501
                          default=[])
    required.add_argument('--load_type', help="Determine the type of load: < wc_intended_load | wc_per_client_load >", default="wc_per_client_load")
    required.add_argument('--do_interoperability', action='store_true', help='Ensures test on devices run sequentially, capturing each device’s data individually for plotting in the final report.')

    # optional.add_argument('--no_postcleanup', help="Cleanup the cross connections after test is stopped", action = 'store_true')
    # optional.add_argument('--no_precleanup', help="Cleanup the cross connections before test is started", action = 'store_true')
    optional.add_argument('--postcleanup', help="Cleanup the cross connections after test is stopped", action='store_true')
    optional.add_argument('--precleanup', help="Cleanup the cross connections before test is started", action='store_true')
    optional.add_argument('--incremental', help='gives an option to the user to enter incremental values', action='store_true')
    optional.add_argument('--security', help='WiFi Security protocol: < open | wep | wpa | wpa2 | wpa3 >', default="open")
    optional.add_argument('--test_name', help='Specify test name to store the runtime csv results', default=None)
    optional.add_argument('--result_dir', help='Specify the result dir to store the runtime logs', default='')
    optional.add_argument('--get_live_view', help="If true will heatmap will be generated from testhouse automation WebGui ", action='store_true')
    optional.add_argument('--total_floors', help="Total floors from testhouse automation WebGui ", default="0")
    optional.add_argument("--expected_passfail_value", help="Specify the expected number of urls", default=None)
    optional.add_argument("--device_csv_name", type=str, help='Specify the csv name to store expected url values', default=None)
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
    optional.add_argument('--file_name', type=str, help='Specify the file name containing group details. Example:file1')
    optional.add_argument('--group_name', type=str, help='Specify the groups name that contains a list of devices. Example: group1,group2')
    optional.add_argument('--profile_name', type=str, help='Specify the profile name to apply configurations to the devices.')
    optional.add_argument("--wait_time", type=int, help='Specify the maximum time to wait for Configuration', default=60)
    optional.add_argument("--config", action="store_true", help="Specify for configuring the devices")
    optional.add_argument("--interoperability_config", action="store_true", help="To do individual configuration for each device in interoperability")
    optional.add_argument("--tput_mbps", action="store_true", help="Interpret rated download and upload values as Mbps instead of bytes")
    optional.add_argument('--do_bandsteering', help='Enable bandsteering (always a continuous robot run)', action='store_true')
    optional.add_argument('--do_roaming', help='Enable roaming (always a continuous robot run). --bssids must then be a JSON string mapping each node '
                                               'to its band BSSIDs, e.g. \'{"root":{"2g":"AA:BB:CC:DD:EE:11","5g":"AA:BB:CC:DD:EE:22"},'
                                               '"node1":{"2g":"AA:BB:CC:DD:EE:33"}}\'', action='store_true')
    optional.add_argument('--per_client_graphs', action='store_true',
                          help='Add per-client Throughput/Band/WiFi Channel/RSSI graphs during bandsteering/roaming runs. '
                               'Off by default.')
    optional.add_argument('--measurement_mode', choices=['per_point', 'continuous'], default='per_point',
                          help="Robot measurement mode: 'per_point' stops and measures at each point (and angle), "
                               "'continuous' keeps traffic running while the robot moves through the points --total_cycles times "
                               "(--test_duration is not used and defaults to 1m)")
    optional.add_argument('--total_cycles', help='No of cycles: how many times a robot test repeats the coordinate list', default="1")
    optional.add_argument('--duration_to_skip', help='Robot wait duration in seconds at obstacle', default="1")
    optional.add_argument('--robo_coordinates_json', default=None,
                          help='Path to a JSON file (or an inline JSON string) with floor/robot-coordinate data, used to draw robot '
                               'markers on the floor-plan image in the report. Only used when --do_bandsteering or --do_roaming is also set.')
    parser.add_argument('--help_summary', help='Show summary of what this script does', action="store_true")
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

    # Arguments related to robo
    optional.add_argument('--robot_ip', help='hostname for where Robot server is running')
    optional.add_argument('--coordinate', help="Points at which the robot pauses")
    optional.add_argument('--rotation', help="The set of angles to rotate at a particular point")
    optional.add_argument('--bssids', type=str, help='Comma separated list of BSSIDs to be used for the test. '
                                                     'With --do_roaming, a JSON string of {node: {band: bssid}} instead - see --do_roaming help', default="")
    optional.add_argument('--wifi_analysis',
                          action='store_true',
                          help='Analyze real-client wifi-msgs (connects/disconnects/scans/association rejections) '
                               'for the duration of the test and include the results in the report')

    background_ping = parser.add_argument_group('Background ping')
    background_ping.add_argument('--enable_bg_ping',
                                 action='store_true',
                                 help='Run a ping on the real clients in the background while the test runs and report its statistics at the end of the report')
    background_ping.add_argument('--bg_ping_target',
                                 type=str,
                                 default=None,
                                 help='IP, domain name or LANforge port the background ping should target. Defaults to the upstream port of the test when not given')
    background_ping.add_argument('--bg_ping_interval',
                                 type=float,
                                 default=1,
                                 help='Packet interval of the background ping in seconds. Defaults to 1')

    args = parser.parse_args()

    if args.help_summary:
        print(help_summary)
        exit(0)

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

    if args.dowebgui:
        if (args.upload == '0'):
            args.upload = '2560'
        if (args.download == '0'):
            args.download = '2560'

    # logger_config = lf_logger_config.lf_logger_config()
    lf_logger_config.lf_logger_config()

    if args.tput_mbps:
        if args.download != '2560' and args.download != '0' and args.upload != '0' and args.upload != '2560':
            args.download = str(int(args.download) * 1000000)
            args.upload = str(int(args.upload) * 1000000)
        elif args.upload != '2560' and args.upload != '0':
            args.upload = str(int(args.upload) * 1000000)
        else:
            args.download = str(int(args.download) * 1000000)
    loads = {}
    iterations_before_test_stopped_by_user = []
    gave_incremental = False
    # Case based on download and upload arguments are provided
    if args.download and args.upload:
        loads = {'upload': str(args.upload).split(","), 'download': str(args.download).split(",")}
        loads_data = loads["download"]
    elif args.download:
        loads = {'upload': [], 'download': str(args.download).split(",")}
        for _ in range(len(args.download)):
            loads['upload'].append(2560)
        loads_data = loads["download"]
    else:
        if args.upload:
            loads = {'upload': str(args.upload).split(","), 'download': []}
            for _ in range(len(args.upload)):
                loads['download'].append(2560)
            loads_data = loads["upload"]

    if args.download != '2560' and args.download != '0' and args.upload != '0' and args.upload != '2560':
        csv_direction = 'L3_' + args.traffic_type.split('_')[1].upper() + '_BiDi'
    elif args.upload != '2560' and args.upload != '0':
        csv_direction = 'L3_' + args.traffic_type.split('_')[1].upper() + '_UL'
    else:
        csv_direction = 'L3_' + args.traffic_type.split('_')[1].upper() + '_DL'

    validate_args(args)
    if args.incremental_capacity == 'no_increment' and args.dowebgui:
        args.incremental_capacity = str(len(args.device_list.split(",")))
        gave_incremental = True

    if args.do_interoperability:
        args.incremental_capacity = "1"

    # Continuous robot run lasts until the robot finishes its laps, so --test_duration is optional there (default 1m)
    if not args.test_duration and (args.do_bandsteering or args.do_roaming or args.measurement_mode == "continuous"):
        args.test_duration = "1m"

    # Parsing test_duration
    if args.test_duration.endswith('s') or args.test_duration.endswith('S'):
        args.test_duration = int(args.test_duration[0:-1])

    elif args.test_duration.endswith('m') or args.test_duration.endswith('M'):
        args.test_duration = int(args.test_duration[0:-1]) * 60

    elif args.test_duration.endswith('h') or args.test_duration.endswith('H'):
        args.test_duration = int(args.test_duration[0:-1]) * 60 * 60

    elif args.test_duration.endswith(''):
        args.test_duration = int(args.test_duration)

    # Parsing report_timer
    if args.report_timer.endswith('s') or args.report_timer.endswith('S'):
        args.report_timer = int(args.report_timer[0:-1])

    elif args.report_timer.endswith('m') or args.report_timer.endswith('M'):
        args.report_timer = int(args.report_timer[0:-1]) * 60

    elif args.report_timer.endswith('h') or args.report_timer.endswith('H'):
        args.report_timer = int(args.report_timer[0:-1]) * 60 * 60

    elif args.test_duration.endswith(''):
        args.report_timer = int(args.report_timer)

    if (int(args.packet_size) < 16 or int(args.packet_size) > 65507) and int(args.packet_size) != -1:
        logger.error("Packet size should be greater than 16 bytes and less than 65507 bytes incorrect")
        return
    if args.iot_test:
        iot_ip = args.iot_ip
        iot_port = args.iot_port
        iot_iterations = args.iot_iterations
        iot_delay = args.iot_delay
        iot_device_list = args.iot_device_list
        iot_testname = args.iot_testname
        iot_increment = args.iot_increment
    for index in range(len(loads_data)):
        throughput = Throughput(host=args.mgr,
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
                                side_a_min_pdu=int(args.packet_size),
                                side_b_min_pdu=int(args.packet_size),
                                traffic_type=args.traffic_type,
                                tos=args.tos,
                                dowebgui=args.dowebgui,
                                test_name=args.test_name,
                                result_dir=args.result_dir,
                                device_list=args.device_list,
                                incremental_capacity=args.incremental_capacity,
                                report_timer=args.report_timer,
                                load_type=args.load_type,
                                do_interoperability=args.do_interoperability,
                                incremental=args.incremental,
                                precleanup=args.precleanup,
                                get_live_view=args.get_live_view,
                                total_floors=args.total_floors,
                                csv_direction=csv_direction,
                                expected_passfail_value=args.expected_passfail_value,
                                device_csv_name=args.device_csv_name,
                                file_name=args.file_name,
                                group_name=args.group_name,
                                profile_name=args.profile_name,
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
                                wait_time=args.wait_time,
                                config=args.config,
                                interoperability_config=args.interoperability_config,
                                robo_ip=args.robot_ip,
                                rotation_enabled=True if args.rotation else False,
                                coordinate_list=args.coordinate.split(",") if args.coordinate else [],
                                angle_list=args.rotation.split(",") if args.rotation else [],
                                do_bandsteering=args.do_bandsteering,
                                do_roaming=args.do_roaming,
                                measurement_mode=args.measurement_mode,
                                total_cycles=args.total_cycles,
                                bssids=args.bssids.split(",") if args.bssids else [],
                                roaming_bssids=roaming_bssids,
                                duration_to_skip=args.duration_to_skip,
                                robo_coordinates_json=robo_coordinates_json,
                                per_client_graphs=args.per_client_graphs
                                )

        if gave_incremental:
            throughput.gave_incremental = True
        throughput.os_type()

        check_condition, clients_to_run = throughput.phantom_check()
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
        if check_condition is False:
            return

        check_increment_condition = throughput.check_incremental_list()

        if check_increment_condition is False:
            logger.error("Incremental values given for selected devices are incorrect")
            return

        elif (len(args.incremental_capacity) > 0 and check_increment_condition is False):
            logger.error("Incremental values given for selected devices are incorrect")
            return

        created_cxs = throughput.build()
        time.sleep(10)
        created_cxs = list(created_cxs.keys())

        if args.robot_ip:
            # Execute Robo test execution when robot IP is provided
            if args.wifi_analysis:
                throughput.start_wifi_analysis(host=args.mgr, port=args.mgr_port,
                                               device_list=throughput.input_devices_list)
            throughput.perform_robo(args, clients_to_run)
            exit(1)

        if not throughput.precheck_all_created_cx_endpoints():
            throughput.stop()
            return

        individual_dataframe_column = []

        to_run_cxs, to_run_cxs_len, created_cx_lists_keys, incremental_capacity_list = throughput.get_incremental_capacity_list()

        for i in range(len(clients_to_run)):

            # Extend individual_dataframe_column with dynamically generated column names
            individual_dataframe_column.extend([f'Download{clients_to_run[i]}', f'Upload{clients_to_run[i]}', f'Rx % Drop  {clients_to_run[i]}',
                                                f'Tx % Drop{clients_to_run[i]}', f'Average RTT {clients_to_run[i]}', f'RSSI {clients_to_run[i]}',
                                                f'Tx-Rate {clients_to_run[i]} ', f'Rx-Rate {clients_to_run[i]}', f'BSSID {clients_to_run[i]}', f'Channel {clients_to_run[i]}'])

        individual_dataframe_column.extend(['Overall Download', 'Overall Upload', 'Overall Rx % Drop ', 'Overall Tx % Drop', 'Iteration',
                                           'TIMESTAMP', 'Start_time', 'End_time', 'Remaining_Time', 'Incremental_list', 'status'])
        individual_df = pd.DataFrame(columns=individual_dataframe_column)

        overall_start_time = datetime.now()
        overall_end_time = overall_start_time + timedelta(seconds=int(args.test_duration) * len(incremental_capacity_list))

        if args.wifi_analysis:
            throughput.start_wifi_analysis(host=args.mgr, port=args.mgr_port,
                                           device_list=throughput.input_devices_list)

        for i in range(len(to_run_cxs)):
            is_device_configured = True
            if args.do_interoperability:
                # To get resource of device under test in interoperability
                device_to_run_resource = throughput.extract_digits_until_alpha(to_run_cxs[i][0])

            # Check the load type specified by the user
            if args.load_type == "wc_intended_load":
                # Perform intended load for the current iteration
                throughput.perform_intended_load(i, incremental_capacity_list)
                if i != 0:

                    # Stop throughput testing if not the first iteration
                    throughput.stop()

                # Start specific connections for the current iteration
                throughput.start_specific(created_cx_lists_keys[:incremental_capacity_list[i]])
            else:
                if args.do_interoperability and i != 0:
                    throughput.stop_specific(to_run_cxs[i - 1])
                    time.sleep(5)
                elif not args.do_interoperability and i != 0:
                    # Reset the previous cumulative CX set before the next capacity.
                    throughput.stop_specific(created_cx_lists_keys[:incremental_capacity_list[i - 1]])
                if args.interoperability_config:
                    if args.do_interoperability and i == 0:
                        # To disconnect all the selected devices at the starting selected
                        throughput.disconnect_all_devices()
                    if args.do_interoperability and "iOS" not in to_run_cxs[i][0]:
                        logger.info("Configuring device of resource{}".format(to_run_cxs[i][0]))
                        # To configure device which is under test
                        is_device_configured = throughput.configure_specific([device_to_run_resource])
                if is_device_configured:
                    # Start cumulative CXs for capacity tests or isolated CXs for interoperability.
                    if args.do_interoperability:
                        throughput.start_specific(to_run_cxs[i])
                    else:
                        throughput.start_specific(created_cx_lists_keys[:incremental_capacity_list[i]])

            # Determine device names based on the current iteration
            if args.do_interoperability and args.load_type != "wc_intended_load":
                device_names = list(to_run_cxs[i])
            else:
                device_names = created_cx_lists_keys[:to_run_cxs_len[i][-1]]

            if args.enable_bg_ping and i == 0:
                throughput.background_ping = lf_interop_ping.Ping(host=args.mgr, port=args.mgr_port, target=args.bg_ping_target or args.upstream_port, interval=args.bg_ping_interval,
                                                                  sta_list=[], real=True, virtual=False, duration=0)
                if not throughput.background_ping.start_background_ping(throughput.input_devices_list):
                    throughput.background_ping = None

            # Monitor throughput and capture all dataframes and test stop status
            all_dataframes, test_stopped_by_user = throughput.monitor(i, individual_df, device_names, incremental_capacity_list, overall_start_time, overall_end_time, is_device_configured)
            if args.do_interoperability and "iOS" not in to_run_cxs[i][0] and args.interoperability_config:
                # Disconnecting device after running the test
                throughput.disconnect_all_devices([device_to_run_resource])
            # Check if the test was stopped by the user
            if test_stopped_by_user is False:

                # Append current iteration index to iterations_before_test_stopped_by_user
                iterations_before_test_stopped_by_user.append(i)
            else:

                # Append current iteration index to iterations_before_test_stopped_by_user
                iterations_before_test_stopped_by_user.append(i)
                break

    #     logger.info("connections download {}".format(connections_download))
    #     logger.info("connections upload {}".format(connections_upload))
    if throughput.background_ping:
        throughput.background_ping.stop_background_ping()
    throughput.remove_missing_cx()
    throughput.stop()
    if args.postcleanup:
        throughput.cleanup()
    throughput.ensure_monitoring_data_collected()
    throughput.stop_wifi_analysis()
    iot_summary = None
    if args.iot_test and args.iot_testname:
        # Load IoT summary data from the specified JSON file
        base = os.path.join("results", args.iot_testname)
        p = os.path.join(base, "iot_summary.json")
        if os.path.exists(p):
            with open(p) as f:
                iot_summary = json.load(f)
    throughput.generate_report(list(set(iterations_before_test_stopped_by_user)), incremental_capacity_list, data=all_dataframes, data1=to_run_cxs_len, report_path=throughput.result_dir,
                               iot_summary=iot_summary)
    if throughput.background_ping:
        throughput.background_ping.cleanup()
    if throughput.dowebgui:
        # copying to home directory i.e home/user_name
        throughput.copy_reports_to_home_dir()


if __name__ == "__main__":
    main()
