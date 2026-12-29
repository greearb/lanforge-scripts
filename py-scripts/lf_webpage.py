#!/usr/bin/env python3
"""
NAME: lf_webpage.py

PURPOSE:
lf_webpage.py will verify that N clients are connected on a specified band and can download
some amount of file data from the HTTP server while measuring the time taken by clients to download the file and number of
times the file is downloaded.

EXAMPLE-1:
Command Line Interface to run download scenario for Real clients
python3 lf_webpage.py --ap_name "Cisco" --mgr 192.168.200.165 --ssid Cisco-5g --security wpa2 --passwd sharedsecret
--upstream_port eth1 --duration 10m --bands 5G --client_type Real --file_size 2MB

EXAMPLE-2:
Command Line Interface to run download scenario on 5GHz band for Virtual clients
python3 lf_webpage.py --ap_name "Cisco" --mgr 192.168.200.165 --fiveg_ssid Cisco-5g --fiveg_security wpa2 --fiveg_passwd sharedsecret
--fiveg_radio wiphy0 --upstream_port eth1 --duration 1h --bands 5G --client_type Virtual --file_size 2MB --num_stations 3

EXAMPLE-3:
Command Line Interface to run download scenario on 2.4GHz band for Virtual clients
python3 lf_webpage.py --ap_name "Cisco" --mgr 192.168.200.165 --twog_ssid Cisco-2g --twog_security wpa2 --twog_passwd sharedsecret
--twog_radio wiphy0 --upstream_port eth1 --duration 1h --bands 2.4G --client_type Virtual --file_size 2MB --num_stations 3

EXAMPLE-4:
Command Line Interface to run download scenario on 6GHz band for Virtual clients
python3 lf_webpage.py --ap_name "Cisco" --mgr 192.168.200.165 --sixg_ssid Cisco-6g --sixg_security wpa3 --sixg_passwd sharedsecret
--sixg_radio wiphy0 --upstream_port eth1 --duration 1h --bands 6G --client_type Virtual --file_size 2MB --num_stations 3

EXAMPLE-5:
Command Line Interface to run download scenario for Real clients with device list
python3 lf_webpage.py --ap_name "Cisco" --mgr 192.168.214.219 --ssid Cisco-5g --security wpa2 --passwd sharedsecret  --upstream_port eth1
--duration 1m --bands 5G --client_type Real --file_size 2MB --device_list 1.12,1.22

EXAMPLE-6:
Command Line Interface to run download scenario for Real clients with device list and Expected Pass/Fail CSV
python3 lf_webpage.py  --file_size 1MB --mgr 192.168.213.218 --duration 1m --client_type Real --bands 5G --upstream_port eth1 --device_list 1.11,1.95 --device_csv_name test.csv

EXAMPLE-7:
Command Line Interface to run download scenario for Real clients with device list and expected passfail value
python3 lf_webpage.py  --file_size 1MB --mgr 192.168.204.74 --duration 1m --client_type Real --bands 5G --upstream_port eth1 --device_list 1.11,1.95 --expected_passfail_value 5

EXAMPLE-8:
Command Line Interface to run download scenario for Real clients with Groups and Profiles
python3 lf_webpage.py  --file_size 1MB --mgr 192.168.213.218 --duration 1m --client_type Real --bands 5G --upstream_port eth1 --file_name grp218 --group_name laptops --profile_name Opensd

EXAMPLE-9:
Command Line Interface to run download scenario for Real clients with device list and config
python3 lf_webpage.py --file_size 1MB --mgr 192.168.244.97 --duration 1m --client_type Real --bands 5G --upstream_port eth1 --ssid
xiab_2G_WPA2 --passwd lanforge --security wpa2 --device_list 1.160,1.146,1.13,1.20 --config

EXAMPLE-10:
Command Line Interface to run the Test along with IOT without device list
python3 lf_webpage.py --ap_name "Cisco" --mgr 192.168.207.78 --ssid Cisco-5g --security wpa2 --passwd sharedsecret --upstream_port eth1
--duration 1m --bands 5G --client_type Real --file_size 2MB --iot_test --iot_testname "httpiot"

EXAMPLE-11:
Command Line Interface to run the Test along with IOT with device list
python3 lf_webpage.py --ap_name "Cisco" --mgr 192.168.207.78 --ssid Cisco-5g --security wpa2 --passwd sharedsecret --upstream_port eth1
--duration 1m --bands 5G --client_type Real --file_size 2MB --iot_test --iot_testname "httpiot" --iot_device_list "switch.smart_plug_1_socket_1"

EXAMPLE-12:
Command Line Interface to run download scenario for Real clients with Robot with only coordinates
python3 lf_webpage.py --ap_name "Netgear" --mgr 192.168.204.78 --ssid NETGEAR_2G_wpa2 --security wpa2 --passwd Password@123
--upstream_port eth1 --duration 10m --bands 5G --client_type Real --file_size 2MB --robot_ip 192.168.204.101 --coordinate 3,4 --robot_test

EXAMPLE-13:
Command Line Interface to run download scenario for Real clients with Robot with coordinates and rotations
python3 lf_webpage.py --ap_name "Netgear" --mgr 192.168.204.78 --ssid NETGEAR_2G_wpa2 --security wpa2 --passwd Password@123
--upstream_port eth1 --duration 10m --bands 5G --client_type Real --file_size 2MB --robot_ip 192.168.204.101 --coordinate 3,4 --rotation 30,45 --robot_test

EXAMPLE-14:
Command Line Interface to run download scenario for Real clients with Robot with coordinates and band steering enabled
python3 lf_webpage.py --ap_name "Netgear" --mgr 192.168.204.75 --ssid NETGEAR_2G_wpa2 --security wpa2 --passwd Password@123 --upstream_port eth1
--duration 1m --bands 5G --client_type Real --file_size 2MB --robot_test --coordinate 3,4 --robot_ip 192.168.204.101 --do_bandsteering --cycles 1 --bssids 7a:1d:35:c8:da:b9

EXAMPLE-15:
Command Line Interface to run download scenario for already connected Real clients while the Robot moves through the coordinates
(continuous measurement, no band steering)
python3 lf_webpage.py --ap_name "Netgear" --mgr 192.168.204.75 --ssid NETGEAR_2G_wpa2 --security wpa2 --upstream_port eth1
--bands 5G --client_type Real --file_size 2MB --device_list 1.12 --robot_test --coordinate 3,4 --robot_ip 192.168.204.101
--measurement_mode continuous --cycles 2

EXAMPLE-16:
Command Line Interface to run download scenario with desired resources at desired points with roaming using robo
python3 lf_webpage.py --mgr 192.168.207.78 --upstream_port eth1 --duration 1m --bands 5G --client_type Real --file_size 2MB
--robot_ip 192.168.204.144 --coordinate root,node1,node2 --robot_test --do_roaming --cycles 2
--bssids '{"root":{"2g":"94:A6:7E:74:26:11","5g":"94:A6:7E:74:26:12"},"node1":{"2g":"94:A6:7E:74:26:21","5g":"94:A6:7E:74:26:22"},"node2":{"2g":"94:A6:7E:74:26:31"}}'

EXAMPLE-17:
Command Line Interface to run download scenario with roaming using robo and per-client graphs
python3 lf_webpage.py --mgr 192.168.207.78 --upstream_port eth1 --duration 1m --bands 5G --client_type Real --file_size 2MB
--robot_ip 192.168.204.144 --coordinate root,node1,node2 --robot_test --do_roaming --cycles 2 --per_client_graphs
--bssids '{"root":{"2g":"94:A6:7E:74:26:11","5g":"94:A6:7E:74:26:12"},"node1":{"2g":"94:A6:7E:74:26:21","5g":"94:A6:7E:74:26:22"},"node2":{"2g":"94:A6:7E:74:26:31"}}'

EXAMPLE-18:
Command Line Interface to run download scenario with roaming using robo, embedding robot markers on a floor-plan image via --robo_coordinates_json from webui
python3 -u lf_webpage.py --fiveg_passwd "sharedsecret" --file_size 5MB --mgr 192.168.207.75 --duration 1M --client_type Real --bands 5G
--upstream_port 1.eth1 --sixg_radio wiphy1 --result_dir /home/lanforge/local/interop-webGUI/results/http_tes23 --dowebgui True
--web_ui_device_list 1.65 --test_name http_tes23 --robot_test --coordinate 1,2,3 --robot_ip 192.168.204.74 --do_roaming --cycles 1
--bssids '{"root":{"2g":"8C:90:2D:26:15:66","5g":"8C:90:2D:26:15:67"},"node1":{"2g":"8C:90:2D:26:16:26","5g":"8C:90:2D:26:16:27"}}'
--duration_to_skip 60 --per_client_graphs
--robo_coordinates_json '{"floors": {"f1": {"real_devices": {}, "robo_coordinates": {
"1": {"x": 1156.73, "y": 277.04, "os_type": null, "device_selected": "true"},
"2": {"x": 1302.60, "y": 490.09, "os_type": null, "device_selected": "true"},
"3": {"x": 813.66, "y": 417.96, "os_type": null, "device_selected": "true"}},
"ap": {}, "lanforge": {}, "image_details": {"bg_img": "floor_plan_small_cs.png", "width": 1720, "height": 1030}}},
"background_image_details": {"bg_img": "floor_plan_small_cs.png", "width": 1720, "height": 1030}}'

SCRIPT_CLASSIFICATION : Test

SCRIPT_CATEGORIES:   Performance,  Functional,  Report Generation

NOTES:
1.Please enter the duration in s,m,h (seconds or minutes or hours).Eg: 30s,5m,48h.
2.After passing cli, a list will be displayed on terminal which contains available resources to run test.
The following sentence will be displayed
Enter the desired resources to run the test:
Please enter the port numbers seperated by commas ','.
Example:
Enter the desired resources to run the test:1.10,1.11,1.12,1.13,1.202,1.203,1.303

STATUS : Functional

VERIFIED_ON:
26-JULY-2024,
GUI Version:  5.4.8
Kernel Version: 6.2.16+

LICENSE :
Copyright (C) 2020-2026 Candela Technologies Inc
Free to distribute and modify. LANforge systems must be licensed.

INCLUDE_IN_README: False
"""

# from lf_interop_qos import ThroughputQOS
import sys
import os
import base64
import importlib
import time
import argparse
import paramiko
from datetime import datetime, timedelta
import pandas as pd
import logging
import requests
import shutil
import json
import traceback
import threading
from collections import OrderedDict, Counter
import asyncio
from typing import List, Optional
import csv
from lf_base_robo import RobotClass
from lf_floor_plan_markers import FloorPlanMarkers
from lf_wifi_msgs import ClientAnalysis
from report_v2.lf_report_v2 import lf_report
from report_v2.lf_graph_v2 import lf_bar_graph, lf_bar_graph_horizontal, lf_line_graph, lf_pie_graph

sys.path.append(os.path.join(os.path.abspath(__file__ + "../../../")))

LFUtils = importlib.import_module("py-json.LANforge.LFUtils")
lfcli_base = importlib.import_module("py-json.LANforge.lfcli_base")
LFCliBase = lfcli_base.LFCliBase
realm = importlib.import_module("py-json.realm")
Realm = realm.Realm
PortUtils = realm.PortUtils
lf_interop_ping = importlib.import_module("py-scripts.lf_interop_ping")
lf_kpi_csv = importlib.import_module("py-scripts.lf_kpi_csv")
lf_logger_config = importlib.import_module("py-scripts.lf_logger_config")
DeviceConfig = importlib.import_module("py-scripts.DeviceConfig")

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


iot_scripts_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../local/interop-webGUI/IoT/scripts/"))
if os.path.exists(iot_scripts_path):
    sys.path.insert(0, iot_scripts_path)
    from test_automation import Automation  # noqa: E402


class HttpDownload(Realm):
    def __init__(self, lfclient_host, lfclient_port, upstream, num_sta, security, ssid, password, ap_name,
                 target_per_ten, file_size, bands, start_id=0, twog_radio=None, fiveg_radio=None, sixg_radio=None, _debug_on=False, _exit_on_error=False,
                 test_name=None, _exit_on_fail=False, client_type="", port_list=None, devices_list=None, macid_list=None, lf_username="lanforge", lf_password="lanforge", result_dir="", dowebgui=False,
                 device_list=None, get_url_from_file=None, file_path=None, device_csv_name='', expected_passfail_value=None, file_name=None, group_name=None, profile_name=None, eap_method=None,
                 eap_identity=None, ieee80211=None, ieee80211u=None, ieee80211w=None, enable_pkc=None, bss_transition=None, power_save=None, disable_ofdma=None, roam_ft_ds=None, key_management=None,
                 pairwise=None, private_key=None, ca_cert=None, client_cert=None, pk_passwd=None, pac_file=None, config=False, wait_time=60, get_live_view=False, total_floors=0, robot_test=False,
                 robot_ip=None, coordinate=None, rotation=None, duration=None, do_bandsteering=False, do_roaming=False, cycles=None, bssids=None, roaming_bssids=None, duration_to_skip=None,
                 measurement_mode="per_point", robo_coordinates_json=None, per_client_graphs=False):
        # super().__init__(lfclient_host=lfclient_host,
        #                  lfclient_port=lfclient_port)
        self.ssid_list = []
        self.devices = []
        self.mode_list = []
        self.channel_list = []
        self.host = lfclient_host
        self.port = lfclient_port
        self.upstream = upstream
        self.num_sta = num_sta
        self.security = security
        self.ssid = ssid
        self.sta_start_id = start_id
        self.password = password
        self.twog_radio = twog_radio
        self.fiveg_radio = fiveg_radio
        self.sixg_radio = sixg_radio
        self.target_per_ten = target_per_ten
        self.file_size = file_size
        self.bands = bands
        self.debug = _debug_on
        self.port_list = port_list
        self.result_dir = result_dir
        self.test_name = test_name
        self.dowebgui = dowebgui
        self.device_list = device_list
        self.eid_list = []
        self.devices_list = devices_list
        self.macid_list = []
        self.client_type = client_type
        self.lf_username = lf_username
        self.lf_password = lf_password
        self.ap_name = ap_name
        self.windows_ports = []
        self.windows_eids = []
        self.local_realm = realm.Realm(lfclient_host=self.host, lfclient_port=self.port)
        self.station_profile = self.local_realm.new_station_profile()
        self.http_profile = self.local_realm.new_http_profile()
        self.http_profile.requests_per_ten = self.target_per_ten
        # self.http_profile.url = self.url
        self.port_util = PortUtils(self.local_realm)
        self.http_profile.debug = _debug_on
        self.created_cx = {}
        self.station_list = []
        self.radio = []
        self.failed_cx = []
        self.tracking_map = {}
        self.get_url_from_file = get_url_from_file
        self.file_path = file_path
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
        self.expected_passfail_value = expected_passfail_value
        self.device_csv_name = device_csv_name
        self.wait_time = wait_time
        self.config = config
        self.api_url = 'http://{}:{}'.format(self.host, self.port)
        self.group_device_map = {}
        self.individual_device_csv_names = []
        self.get_live_view = get_live_view
        self.duration = duration
        self.total_floors = total_floors
        # Robot Automation parameters
        self.robot_test = robot_test
        self.robot_ip = robot_ip
        self.coordinate = coordinate
        self.rotation = rotation
        self.rotation_enabled = False
        if self.robot_test:
            #  To consider coordinates list and rotation list when running with robot
            self.coordinate_list = coordinate.split(',')
            self.rotation_list = rotation.split(',')
        self.current_coordinate = ""
        self.current_angle = 0
        self.robot_data = {}
        self.robot_obj = {}
        self.individual_device_data = {}
        self.background_ping = None
        self.wifi_analysis_stats = {}
        self.wifi_analysis_log = None
        self.rx_rate_val = []
        self.max_bytes_rd = []
        self.do_bandsteering = do_bandsteering
        self.do_roaming = do_roaming
        self.per_client_graphs = per_client_graphs
        self.robo_coordinates = FloorPlanMarkers(robo_coordinates_json, selected_coordinates=self.coordinate_list if self.robot_test else None)
        # measurement mode: 'per_point' runs traffic at each point, 'continuous' keeps it running while the robot moves.
        # Band steering and roaming always move continuously; do_bandsteering/do_roaming only add their own tracking report.
        self.is_continuous_run = do_bandsteering or do_roaming or (robot_test and measurement_mode == "continuous")
        self.cycles = cycles
        self.cycle_log = []
        self.bssids = bssids.split(',') if bssids else []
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
        self.duration_to_skip = duration_to_skip
        self.missing_cx_logged = set()
        self.missing_device_logged = set()
        self.cx_status_log = {}
        self.device_issue_log = []
        self.monitor_start_time = None
        self.actual_monitor_duration = 0
        self.all_devices_stopped = False

# The 'phantom_check' will be handled within the 'get_real_client_list' function
    def get_real_client_list(self):
        user_list = []
        real_client_list1 = []
        real_client_list2 = []
        android_list = []
        mac_list = []
        windows_list = []
        linux_list = []
        working_resources_list = []
        eid_list = []
        devices_available = []
        input_devices_list = []
        mac_id_list1 = []
        mac_id_list2 = []
        port_eid_list = []
        same_eid_list = []
        original_port_list = []
        device_found = False
        obj = DeviceConfig.DeviceConfig(lanforge_ip=self.host, file_name=self.file_name, wait_time=self.wait_time)
        config_devices = {}
        # upstream port IP for configuration
        upstream_port_ip = self.change_port_to_ip(self.upstream)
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
            'server_ip': upstream_port_ip,
        }
        # When groups and profiles specified for configuration
        if self.group_name and self.file_name and self.device_list == [] and self.profile_name:
            selected_groups = self.group_name.split(',')
            selected_profiles = self.profile_name.split(',')
            if len(selected_groups) == len(selected_profiles):
                for i in range(len(selected_groups)):
                    config_devices[selected_groups[i]] = selected_profiles[i]
            obj.initiate_group()
            self.group_device_map = obj.get_groups_devices(data=selected_groups, groupdevmap=True)
            # Configuration of group of devices for the corresponding profiles
            self.device_list = asyncio.run(obj.connectivity(config_devices, upstream=upstream_port_ip))
            if len(self.device_list) == 0:
                devices_list = ""
        elif self.device_list != []:
            obj.get_all_devices()
            self.device_list = self.device_list.split(',')
            # Configuration of devices with SSID,Password and Security when device list is specified
            if self.config:
                self.device_list = asyncio.run(obj.connectivity(device_list=self.device_list, wifi_config=config_dict))

        elif self.device_list == [] and self.config:
            all_devices = obj.get_all_devices()
            device_list = []
            for device in all_devices:
                if device["type"] == 'laptop':
                    device_list.append(device["shelf"] + '.' + device["resource"] + " " + device["hostname"])
                else:
                    device_list.append(device["shelf"] + '.' + device["resource"] + " " + device["serial"])
            logger.info("Available devices: %s", device_list)
            self.device_list = input("Enter the desired resources to run the test:").split(',')
            # Configuration of devices with SSID , Password and Security when the device list is not specified
            if self.config:
                self.device_list = asyncio.run(obj.connectivity(device_list=self.device_list, wifi_config=config_dict))

        response = self.local_realm.json_get("/resource/all")
        for key, value in response.items():
            if key == "resources":
                for element in value:
                    for _, b in element.items():
                        if not b['phantom']:
                            working_resources_list.append(b["hw version"])
                            if "Win" in b['hw version']:
                                eid_list.append(b['eid'])
                                windows_list.append(b['hw version'])
                                # self.hostname_list.append(b['eid']+ " " +b['hostname'])
                                devices_available.append(b['eid'] + " " + 'Win' + " " + b['hostname'])
                            elif "Linux" in b['hw version']:
                                if ('ct' not in b['hostname']):
                                    if ('lf' not in b['hostname']):
                                        eid_list.append(b['eid'])
                                        linux_list.append(b['hw version'])
                                        # self.hostname_list.append(b['eid']+ " " +b['hostname'])
                                        devices_available.append(b['eid'] + " " + 'Lin' + " " + b['hostname'])
                            elif "Apple" in b['hw version']:
                                if b['kernel'] == '':
                                    continue
                                else:
                                    eid_list.append(b['eid'])
                                    mac_list.append(b['hw version'])
                                    # self.hostname_list.append(b['eid']+ " " +b['hostname'])
                                    devices_available.append(b['eid'] + " " + 'Mac' + " " + b['hostname'])
                            else:
                                eid_list.append(b['eid'])
                                android_list.append(b['hw version'])
                                # self.username_list.append(b['eid']+ " " +b['user'])
                                devices_available.append(b['eid'] + " " + 'android' + " " + b['user'])
        # print("hostname list :",self.hostname_list)
        # print("username list :", self.username_list)
        # print("Available resources in resource tab :", devices_available)
        # print("eid_list : ",eid_list)
        # All the available resources are fetched from resource mgr tab ----

        response_port = self.local_realm.json_get("/port/all")
        # print(response_port)
        for interface in response_port['interfaces']:
            for port, port_data in interface.items():
                if (not port_data['phantom'] and not port_data['down'] and port_data['parent dev'] == "wiphy0" and port_data['alias'] != 'p2p0'):
                    for id in eid_list:
                        if (id + '.' in port):
                            original_port_list.append(port)
                            port_eid_list.append(str(self.name_to_eid(port)[0]) + '.' + str(self.name_to_eid(port)[1]))
                            mac_id_list1.append(str(self.name_to_eid(port)[0]) + '.' + str(self.name_to_eid(port)[1]) + ' ' + port_data['mac'])
        # print("port eid list",port_eid_list)
        for i in range(len(eid_list)):
            for j in range(len(port_eid_list)):
                if eid_list[i] == port_eid_list[j]:
                    same_eid_list.append(eid_list[i])
        same_eid_list = [_eid + ' ' for _eid in same_eid_list]
        # print("same eid list",same_eid_list)
        # print("mac_id list",mac_id_list)
        # All the available ports from port manager are fetched from port manager tab ---
        for eid in same_eid_list:
            for device in devices_available:
                if eid in device:
                    logger.info("%s %s", eid, device)
                    user_list.append(device)
        if not self.config and len(self.device_list) == 0 and self.group_name is None:
            logger.info("AVAILABLE DEVICES TO RUN TEST : {}".format(user_list))
            self.device_list = input("Enter the desired resources to run the test:")
            self.device_list = self.filter_iOS_devices(self.device_list).split(',')
        # checking for the availability of slected devices to run test
        if len(self.device_list) != 0:
            devices_list = self.device_list
            available_list = []
            not_available = []
            for input_device in devices_list:
                found = False
                for device in user_list:
                    if input_device + " " in device:
                        available_list.append(input_device)
                        found = True
                        break
                if not found:
                    not_available.append(input_device)
                    logger.warning(input_device + " is not available to run test")
            if len(available_list) > 0:
                logger.info("Test is initiated on devices: {}".format(available_list))
                devices_list = ','.join(available_list)
                device_found = True
            else:
                devices_list = ""
                device_found = False
                logger.warning("Test can not be initiated on any selected devices")

        else:
            devices_list = ""

        if devices_list == "" or devices_list == ",":
            logger.error("Selected Devices are not available in the lanforge")
            exit(1)
        resource_eid_list = devices_list.split(',')
        logger.info("devices list {} {}".format(devices_list, resource_eid_list))
        resource_eid_list2 = [eid + ' ' for eid in resource_eid_list]
        resource_eid_list1 = [resource + '.' for resource in resource_eid_list]
        logger.info("resource eid list {} {}".format(resource_eid_list1, original_port_list))

        # User desired eids are fetched ---

        for eid in resource_eid_list1:
            for ports_m in original_port_list:
                if eid in ports_m:
                    input_devices_list.append(ports_m)
        logger.info("INPUT DEVICES LIST {}".format(input_devices_list))

        # user desired real client list 1.1 wlan0 ---

        for i in resource_eid_list2:
            for j in range(len(user_list)):
                if i in user_list[j]:
                    real_client_list1.append(user_list[j])
                    real_client_list2.append((user_list[j])[:25])
        logger.info("REAL CLIENT LIST: %s", real_client_list1)

        self.num_sta = len(real_client_list1)

        for eid in resource_eid_list2:
            for i in mac_id_list1:
                if eid in i:
                    mac_id_list2.append(i.split(' ', 1)[1])
        logger.info("MAC ID LIST: %s", mac_id_list2)
        self.port_list, self.devices_list, self.macid_list = input_devices_list, real_client_list1, mac_id_list2
        # user desired real client list 1.1 OnePlus, 1.1 Apple for report generation ---
    # Todo- Make use of lf_base_interop_profile.py : Real device class to fetch available devices data

        for port in self.port_list:
            eid = self.name_to_eid(port)
            self.eid_list.append(str(eid[0]) + '.' + str(eid[1]))
        for eid in self.eid_list:
            for device in self.devices_list:
                if ("Win" in device) and (eid + ' ' in device):
                    self.windows_eids.append(eid)

        for eid in self.windows_eids:
            for port in self.port_list:
                if eid + '.' in port:
                    self.windows_ports.append(port)
        if self.dowebgui == "True":
            if not device_found:
                print("No Device is available to run the test hence aborting the testllmlml")
                df1 = pd.DataFrame([{
                    "client": [],
                    "status": "Stopped",
                    "url_data": 0
                }]
                )
                df1.to_csv('{}/http_datavalues.csv'.format(self.result_dir), index=False)
                raise ValueError("Aborting the test....")
        return self.port_list, self.devices_list, self.macid_list, config_devices

    def api_get(self, endp: str):
        """
        Sends a GET request to fetch data

        Args:
            endp (str): API endpoint

        Returns:
            response: response code for the request
            data: data returned in the response
        """
        if endp[0] != '/':
            endp = '/' + endp
        response = requests.get(url=self.api_url + endp)
        data = response.json()
        return response, data

    def filter_iOS_devices(self, device_list):
        modified_device_list = device_list
        if isinstance(device_list, str):
            modified_device_list = device_list.split(',')
        filtered_list = []
        for device in modified_device_list:
            if device.count('.') == 1:
                shelf, resource = device.split('.')
            elif device.count('.') == 2:
                shelf, resource, port = device.split('.')
            elif device.count('.') == 0:
                shelf, resource = 1, device
            response_code, device_data = self.api_get('/resource/{}/{}'.format(shelf, resource))
            if 'status' in device_data and device_data['status'] == 'NOT_FOUND':
                logger.info("Device %s is not found.", device)
                continue
            device_data = device_data['resource']
            # print(device_data)
            if 'Apple' in device_data['hw version'] and (device_data['app-id'] != '') and (device_data['app-id'] != '0' or device_data['kernel'] == ''):
                logger.info("%s is an iOS device. Currently, we do not support iOS devices.", device)
            else:
                filtered_list.append(device)
        if isinstance(device_list, str):
            filtered_list = ','.join(filtered_list)
        self.device_list = filtered_list
        return filtered_list

    def set_values(self):
        # This method will set values according user input
        if self.bands == "5G":
            self.radio = [self.fiveg_radio]
            self.station_list = [LFUtils.portNameSeries(prefix_="http_sta", start_id_=self.sta_start_id,
                                                        end_id_=self.num_sta - 1, padding_number_=10000,
                                                        radio=self.fiveg_radio)]
        elif self.bands == "6G":
            self.radio = [self.sixg_radio]
            self.station_list = [LFUtils.portNameSeries(prefix_="http_sta", start_id_=self.sta_start_id,
                                                        end_id_=self.num_sta - 1, padding_number_=10000,
                                                        radio=self.sixg_radio)]
        elif self.bands == "2.4G":
            self.radio = [self.twog_radio]
            self.station_list = [LFUtils.portNameSeries(prefix_="http_sta", start_id_=self.sta_start_id,
                                                        end_id_=self.num_sta - 1, padding_number_=10000,
                                                        radio=self.twog_radio)]
        elif self.bands == "Both":
            self.radio = [self.twog_radio, self.fiveg_radio]
            # self.num_sta = self.num_sta // 2
            self.station_list = [
                LFUtils.portNameSeries(prefix_="http_sta", start_id_=self.sta_start_id,
                                       end_id_=self.num_sta - 1, padding_number_=10000,
                                       radio=self.twog_radio),
                LFUtils.portNameSeries(prefix_="http_sta", start_id_=self.sta_start_id,
                                       end_id_=self.num_sta - 1, padding_number_=10000,
                                       radio=self.fiveg_radio)
            ]

    def precleanup(self):
        self.count = 0
        for rad in range(len(self.radio)):
            if self.radio[rad] == self.fiveg_radio:
                # select an mode
                self.station_profile.mode = 14
                self.count = self.count + 1
            elif self.radio[rad] == self.sixg_radio:
                # select an mode
                self.station_profile.mode = 15
                self.count = self.count + 1
            elif self.radio[rad] == self.twog_radio:
                # select an mode
                self.station_profile.mode = 13
                self.count = self.count + 1

            if self.count == 2:
                self.sta_start_id = self.num_sta
                self.num_sta = 2 * (self.num_sta)
                self.station_profile.mode = 10
                self.http_profile.cleanup()
                # cleanup station list which started sta_id 20
                self.station_profile.cleanup(self.station_list[rad], debug_=self.local_realm.debug)
                LFUtils.wait_until_ports_disappear(base_url=self.local_realm.lfclient_url,
                                                   port_list=self.station_list[rad],
                                                   debug=self.local_realm.debug)
                return
            # clean dlayer4 ftp traffic
            self.http_profile.cleanup()

            # cleans stations
            self.station_profile.cleanup(self.station_list[rad], delay=1, debug_=self.local_realm.debug)
            LFUtils.wait_until_ports_disappear(base_url=self.local_realm.lfclient_url,
                                               port_list=self.station_list[rad],
                                               debug=self.local_realm.debug)
            time.sleep(1)
        print("precleanup done")

    def get_upstream_ip(self):
        """Gives the upstream ip."""
        data = self.local_realm.json_get("ports/list?fields=IP")
        eid = self.local_realm.name_to_eid(self.upstream)

        port_name = f"{eid[0]}.{eid[1]}.{eid[2]}"

        for interface in data.get("interfaces", []):
            if port_name in interface:
                ip = interface[port_name].get("ip")

                if not ip:
                    logger.error("No IP found for upstream port %s", port_name)
                    return None

                logger.info("Upstream IP: %s", ip)
                return ip

        logger.error("Unable to locate upstream port %s", port_name)
        return None

    def build(self):
        # enable http on ethernet
        self.port_util.set_http(port_name=self.local_realm.name_to_eid(self.upstream)[2],
                                resource=self.local_realm.name_to_eid(self.upstream)[1], on=True)
        if self.client_type == "Virtual":
            if self.bands == "2.4G":
                self.station_profile.mode = 13
            elif self.bands == "5G":
                self.station_profile.mode = 14
            elif self.bands == "6G":
                self.station_profile.mode = 15
            for rad in range(len(self.radio)):
                self.station_profile.use_security(self.security[rad], self.ssid[rad], self.password[rad])
                self.station_profile.set_command_flag("add_sta", "create_admin_down", 1)
                self.station_profile.set_command_param("set_port", "report_timer", 1500)
                self.station_profile.set_command_flag("set_port", "rpt_timer", 1)
                self.station_profile.create(radio=self.radio[rad], sta_names_=self.station_list[rad], debug=self.local_realm.debug)
                self.local_realm.wait_until_ports_appear(sta_list=self.station_list[rad])
                self.station_profile.admin_up()
                if self.local_realm.wait_for_ip(self.station_list[rad], timeout_sec=60):
                    self.local_realm._pass("All stations got IPs")
                else:
                    self.local_realm._fail("Stations failed to get IPs")
                # building layer4
                self.http_profile.direction = 'dl'
                self.http_profile.dest = '/dev/null'
                ip_upstream = self.get_upstream_ip()
                if ip_upstream is None:
                    raise RuntimeError("Failed to determine upstream IP")
                # create http profile
                if self.get_url_from_file:  # enabling the GET-URL-FROM-FILE flag if its ture
                    self.http_profile.create(ports=self.station_profile.station_names, sleep_time=.5,
                                             suppress_related_commands_=None, http=True, user=self.lf_username,
                                             passwd=self.lf_password, http_ip=self.file_path, proxy_auth_type=0x200,
                                             timeout=1000, get_url_from_file=True)
                else:
                    self.http_profile.create(ports=self.station_profile.station_names, sleep_time=.5,
                                             suppress_related_commands_=None, http=True, user=self.lf_username,
                                             passwd=self.lf_password, http_ip=ip_upstream + "/webpage.html",
                                             proxy_auth_type=0x200, timeout=1000)
                if self.count == 2:
                    self.station_profile.mode = 6
        else:
            if self.client_type == "Real":
                self.http_profile.direction = 'dl'
                ip_upstream = self.get_upstream_ip()
                if ip_upstream is None:
                    raise RuntimeError("Failed to determine upstream IP")

                self.http_profile.create(ports=self.port_list, sleep_time=.5,
                                         suppress_related_commands_=None, http=True, interop=True,
                                         user=self.lf_username, passwd=self.lf_password,
                                         http_ip=ip_upstream + "/webpage.html", proxy_auth_type=0x200, timeout=1000, windows_list=self.windows_ports)
        if not self.http_profile.created_cx:
            logger.error("No Layer4 CXs created for ports %s", self.station_profile.station_names)
            raise RuntimeError("CX creation failed")
        logger.info("Created %d CX(s)", len(self.http_profile.created_cx))

        print("Test Build done")

    def start(self):
        self.http_profile.start_cx()
        try:
            for i in self.http_profile.created_cx.keys():
                while self.local_realm.json_get("/cx/" + i).get(i).get('state') != 'Run':
                    continue
        except Exception:
            # TODO: Handle exception
            pass

    def stop(self):
        self.http_profile.stop_cx()
        # To update status of devices and remaining_time in ftp_datavalues.csv file to stopped and 0 respectively.
        if self.client_type == 'Real':
            if not self.robot_test:
                self.data["status"] = ["STOPPED"] * len(self.macid_list)
            self.data["remaining_time"] = ["0"] * len(self.macid_list)
            df1 = pd.DataFrame(self.data)
            df1.to_csv("http_datavalues.csv", index=False)
            if not self.is_continuous_run and self.robot_test:
                # For Robot test, save data for each coordinate and rotation
                if self.rotation_enabled:
                    self.robot_data.setdefault(self.current_coordinate, {})[self.current_angle] = self.data
                else:
                    self.robot_data[self.current_coordinate] = self.data
                if self.dowebgui:
                    df1.to_csv(f"{self.result_dir}/{self.current_coordinate}_http_datavalues.csv", index=False)
                else:
                    df1.to_csv(f"{self.current_coordinate}_http_datavalues.csv", index=False)

    def update_stop_status_robot(self):
        # To update status of devices in csv file to stopped.
        self.data["status"] = ["STOPPED"] * len(self.macid_list)
        df1 = pd.DataFrame(self.data)
        df1.to_csv("http_datavalues.csv", index=False)
        if self.dowebgui:
            df1.to_csv(f"{self.result_dir}/{self.current_coordinate}_http_datavalues.csv", index=False)
        else:
            df1.to_csv(f"{self.current_coordinate}_http_datavalues.csv", index=False)

    def get_layer4_data(self):
        """
        Fetch Layer 4 stats (uc-avg, uc-min, uc-max, urls, rx rate, bytes read, errors)
        for all connections currently created on the http profile.
        Returns:
            dict: mapping of metric names to lists of values, one per CX.
        """
        cx_list = list(self.http_profile.created_cx.keys())
        try:
            url_str = 'layer4/{}/list?fields=uc-avg,uc-max,uc-min,total-urls,rx rate (1m),bytes-rd,total-err,status'.format(','.join(cx_list))
            response = self.local_realm.json_get(url_str)
            endpoint_data = response.get("endpoint") if response else None
            if endpoint_data is None:
                logger.error("Layer4 endpoint data missing")
                endpoint_data = []
        except Exception as e:
            logger.error("l4 DATA not found, {%s}", e)
            exit(1)
        l4_dict = {
            'uc_avg_data': [],
            'uc_max_data': [],
            'uc_min_data': [],
            'url_times': [],
            'rx_rate': [],
            'bytes_rd': [],
            'total_err': [],
            'status': []
        }
        if not isinstance(endpoint_data, list):
            endpoint_data = [{endpoint_data['name']: endpoint_data}]
        idx = 0
        for cx in cx_list:
            cx_found = False
            for i in endpoint_data:
                for cx_name, value in i.items():
                    if cx == cx_name:
                        l4_dict['uc_avg_data'].append(value['uc-avg'])
                        l4_dict['uc_max_data'].append(value['uc-max'])
                        l4_dict['uc_min_data'].append(value['uc-min'])
                        l4_dict['url_times'].append(value['total-urls'])
                        l4_dict['rx_rate'].append(value['rx rate (1m)'])
                        l4_dict['bytes_rd'].append(value['bytes-rd'])
                        l4_dict['total_err'].append(value['total-err'])
                        l4_dict['status'].append(value.get('status', ''))
                        self.track_cx_status(cx, value.get('status', ''), api_response=value)
                        cx_found = True
            if not cx_found:
                if cx not in self.missing_cx_logged:
                    response_keys = [key for endpoint in endpoint_data
                                     if isinstance(endpoint, dict) for key in endpoint]
                    logger.warning(
                        "CX '%s' is missing from the monitoring data, the device may have "
                        "disconnected or its connection was not created. Continuing the test "
                        "with the remaining devices.\n"
                        "URL          : %s\n"
                        "Response keys: %s", cx, url_str, response_keys)
                    self.missing_cx_logged.add(cx)
                    self.failed_cx.append(cx)
                    self.record_device_issue(cx, "CX missing from monitoring data", api_response=response_keys)
                l4_dict['uc_avg_data'].append(0 if not self.tracking_map else self.tracking_map['uc_avg_data'][idx])
                l4_dict['uc_max_data'].append(0 if not self.tracking_map else self.tracking_map['uc_max_data'][idx])
                l4_dict['uc_min_data'].append(0 if not self.tracking_map else self.tracking_map['uc_min_data'][idx])
                l4_dict['url_times'].append(0 if not self.tracking_map else self.tracking_map['url_times'][idx])
                l4_dict['rx_rate'].append(0 if not self.tracking_map else self.tracking_map['rx_rate'][idx])
                l4_dict['bytes_rd'].append(0 if not self.tracking_map else self.tracking_map['bytes_rd'][idx])
                l4_dict['total_err'].append(0 if not self.tracking_map else self.tracking_map['total_err'][idx])
                l4_dict['status'].append('Stopped')
                if self.monitoring_elapsed_seconds() >= 10:
                    self.cx_status_log[cx] = 'Stopped'
            elif cx in self.missing_cx_logged:
                logger.info("CX '%s' data is available again.", cx)
                self.missing_cx_logged.discard(cx)
            idx += 1
        self.tracking_map = l4_dict.copy()

        return l4_dict

    def record_device_issue(self, device, issue, api_response=None):
        self.device_issue_log.append({
            "Time": datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            "Device": device,
            "Issue": issue,
            "API Response": api_response if api_response is not None else '',
        })

    def monitoring_elapsed_seconds(self):
        if not self.monitor_start_time:
            return 0
        return (datetime.now() - self.monitor_start_time).total_seconds()

    def track_cx_status(self, cx, status, api_response=None):
        """Tracks the CXs status and logs any changes."""
        if not status or self.monitoring_elapsed_seconds() < 10:
            return
        previous = self.cx_status_log.get(cx)
        if previous is not None and previous != status:
            if status.lower() != 'run':
                logger.warning("CX '%s' status changed: %s -> %s", cx, previous, status)
                self.record_device_issue(cx, "Status changed: {} -> {}".format(previous, status), api_response=api_response)
            elif previous.lower() != 'run':
                logger.info("CX '%s' recovered: %s -> %s", cx, previous, status)
                self.record_device_issue(cx, "Recovered: {} -> {}".format(previous, status), api_response=api_response)
        self.cx_status_log[cx] = status

    def format_monitoring_duration(self):
        """Formats the actual monitoring duration into a human-readable string."""
        total_seconds = int(self.actual_monitor_duration)
        minutes, seconds = divmod(total_seconds, 60)
        return "{}m {}s".format(minutes, seconds)

    def wait_for_any_cx_recovery(self, timeout=40, poll_interval=5):
        """
        Waits for any of the created CXs to recover (i.e., stop being missing" from the monitoring data) within a specified timeout.
        """
        wait_start = datetime.now()
        created_cx_count = len(self.http_profile.created_cx)
        while (datetime.now() - wait_start).total_seconds() < timeout:
            time.sleep(poll_interval)
            if self.dowebgui == "True":
                # a missing or unreadable running file (test deleted on the WebGUI) is treated as a stop
                try:
                    with open(self.result_dir + "/../../Running_instances/{}_{}_running.json".format(
                            self.host, self.test_name), 'r') as file:
                        stopped_by_webui = json.load(file).get("status") != "Running"
                except (FileNotFoundError, ValueError):
                    stopped_by_webui = True
                if stopped_by_webui:
                    logger.info("Test is stopped by the user during the device-recovery wait.")
                    return 'stopped'
            self.get_layer4_data()
            elapsed = (datetime.now() - wait_start).total_seconds()
            if len(self.missing_cx_logged) < created_cx_count:
                logger.info("Device(s) responded again after %.0fs, resuming.", elapsed)
                return 'recovered'
            logger.warning("Still no devices responding after %.0fs, retrying...", elapsed)
        return 'timeout'

    def aggregate_rx_bytes(self, rx_rate, bytes_rd):
        """
        Compute average RX rate and update max bytes read.

        - Calculate device-wise average RX rate considering the values from start of test (ignore zero values)
        - Store averaged RX rates in self.rx_rate (rounded to 4 decimals)
        - Convert RX rate from bps to Mbps
        - Update self.bytes_rd with maximum values observed so far

        Args:
            rx_rate_val (list of list): RX rate values per device over time
            max_bytes_rd (list): Previously recorded max bytes read

        Returns:
            rx_rate (list): Current averaged RX rates in Mbps
            bytes_rd (list): Current updated max bytes read
        """
        if len(self.max_bytes_rd) == 0:
            self.max_bytes_rd = list(bytes_rd)
        for i in range(len(self.max_bytes_rd)):
            bytes_rd[i] = max(self.max_bytes_rd[i], bytes_rd[i])
        self.max_bytes_rd = list(bytes_rd)
        self.rx_rate_val.append(list(rx_rate))
        # taking average of rx-rate from the previous and current in the first row
        for j in range(len(self.rx_rate_val[0])):
            rx_rate_sum = 0
            non_zero = 0
            for i in range(len(self.rx_rate_val)):
                if self.rx_rate_val[i][j] != 0:
                    rx_rate_sum += self.rx_rate_val[i][j]
                    non_zero += 1
            rx_rate_avg = rx_rate_sum / non_zero if non_zero > 0 else 0  # updating each device's rx rate average in 1st row
            rx_rate[j] = round(rx_rate_avg, 4)
        return list(rx_rate), list(bytes_rd)

    def monitor_for_runtime_csv(self, duration):
        """Monitor the Layer 4 connections for a specified duration, collecting data and handling device issues."""
        if self.all_devices_stopped:
            return True

        call_start_time = datetime.now()
        if self.is_continuous_run:
            # Band steering calls this function once per tick within one continuous session,
            # so only start the CX-status grace period once for the whole session.
            if self.monitor_start_time is None:
                self.monitor_start_time = datetime.now()
        else:
            self.monitor_start_time = datetime.now()
        time_now = datetime.now()
        starttime = time_now.strftime("%d/%m %I:%M:%S %p")
        # duration = self.traffic_duration
        endtime = time_now + timedelta(seconds=duration)
        end_time = endtime
        # endtime = endtime
        current_time = datetime.now()
        self.data = {}
        self.data["client"] = self.devices_list
        # self.data["url_data"] = []
        self.data_for_webui = {}
        self.data_for_webui["client"] = self.devices_list
        self.get_device_port_details()
        # Creating individual Dataframe for each device
        for port in self.port_list:
            # Added this check to handle multiple external monitor calls for band steering.
            # This is common to both cases and does not affect the current execution.
            # It simply ensures safe handling when the monitor is invoked from lf_base_robo.
            if port not in self.individual_device_data:
                columns = ['TIMESTAMP', 'Bytes-rd', 'total urls', 'download_rate', 'rx_rate', 'tx_rate', 'RSSI', 'BSSID', 'Channel']
                if self.is_continuous_run:
                    columns.append('From Coordinate')
                    columns.append('To Coordinate')
                    columns.append('Robot X')
                    columns.append('Robot Y')
                self.individual_device_data[port] = pd.DataFrame(columns=columns)
        test_stopped_by_user = False
        monitor_charge_time = current_time
        while (current_time < endtime):
            # If robot test mode is enabled, periodically check if a battery pause is needed
            if self.robot_test:
                # Check if enough time has passed to trigger a battery check (300 sec)
                if (datetime.now() - monitor_charge_time).total_seconds() >= 300:
                    pause_start = datetime.now()
                    # Wait for the robot to charge. Returns whether we paused and whether user aborted.
                    pause, test_stopped_by_user = self.robot_obj.wait_for_battery(stop=self.stop)
                    if test_stopped_by_user:
                        break
                    if pause:
                        # After charging, return to the last coordinate
                        reached, abort = self.robot_obj.move_to_coordinate(self.current_coordinate)
                        # If user stopped the test during movement
                        if abort:
                            test_stopped_by_user = True
                            break
                        if not reached:
                            # test_stopped_by_user = True
                            break
                        # Restore orientation if rotation is enabled
                        if self.rotation_enabled:
                            rotation_moni = self.robot_obj.rotate_angle(self.current_angle)
                            if not rotation_moni:
                                test_stopped_by_user = True
                                break
                        # restart traffic
                        self.start()
                        # Add pause duration to overall end time
                        pause_end = datetime.now()
                        charge_pause = pause_end - pause_start
                        endtime += charge_pause
                    # Reset battery-monitor timer
                    monitor_charge_time = datetime.now()

                    # IMPORTANT: Update loop time
                    current_time = datetime.now()

            # data in json format
            # data = self.json_get("layer4/list?fields=bytes-rd")
            # uc_avg_data = self.json_get("layer4/list?fields=uc-avg")
            # uc_max_data = self.json_get("layer4/list?fields=uc-max")
            # uc_min_data = self.json_get("layer4/list?fields=uc-min")
            # total_url_data = self.json_get("layer4/list?fields=total-urls")
            # bytes_rd = self.json_get("layer4/list?fields=bytes-rd")
            l4_dict = self.get_layer4_data()
            end_monitor_loop = False
            created_cx_count = len(self.http_profile.created_cx)
            if created_cx_count and len(self.missing_cx_logged) == created_cx_count:
                logger.warning("All devices have stopped responding during monitoring, retrying "
                               "for up to 40 seconds before ending the monitor loop.")
                recovery = self.wait_for_any_cx_recovery(timeout=40, poll_interval=5)
                if recovery == 'stopped':
                    test_stopped_by_user = True
                    end_monitor_loop = True
                elif recovery == 'timeout':
                    logger.error("No devices responded within 40 seconds during monitoring, "
                                 "ending the monitor loop gracefully; the test will continue with "
                                 "the data collected so far.")
                    end_monitor_loop = True
                    self.all_devices_stopped = True
                    if self.robot_test:
                        # Mark the WebUI as completed instead of leaving it at a later planned
                        # navigation state.
                        self.robot_obj.update_nav_data_for_all_cxs_stopped()
                else:
                    l4_dict = self.get_layer4_data()

            uc_avg_data = l4_dict['uc_avg_data']
            uc_max_data = l4_dict['uc_max_data']
            uc_min_data = l4_dict['uc_min_data']
            url_times = l4_dict['url_times']
            rx_rate = l4_dict['rx_rate']
            bytes_rd = l4_dict['bytes_rd']
            total_err = l4_dict['total_err']
            urls_downloaded = []
            for i in range(len(total_err)):
                urls_downloaded.append(url_times[i] - total_err[i])
            url_times = list(urls_downloaded)
            self.data["MAC"] = self.macid_list
            self.data["SSID"] = self.ssid_list
            self.data["Channel"] = self.channel_list
            self.data["Mode"] = self.mode_list
            rssi_list, tx_rate_list, rx_rate_list, bssid_list, channel_list = self.get_signal_and_link_speed_data()  # these data collected from port manager
            individual_rx_data = []
            individual_rx_data.extend([current_time])
            for i, port in enumerate(self.port_list):
                # logger.info(f"row data HTTP",row_data)

                try:
                    row_data = [current_time, bytes_rd[i], url_times[i], rx_rate[i], rx_rate_list[i], tx_rate_list[i], rssi_list[i], bssid_list[i], channel_list[i]]
                    if self.is_continuous_run:
                        robo_x, robo_y, from_coord, to_coord = self.robot_obj.get_robot_pose()
                        row_data.extend([from_coord, to_coord, robo_x, robo_y])
                    self.individual_device_data[port].loc[len(self.individual_device_data[port])] = row_data
                except Exception:
                    # Fail-safe: if any list index/key mismatch occurs while adding row_data,
                    # stop execution to avoid inconsistent results.
                    tb_str = traceback.format_exc()  # capture traceback as string
                    logger.error("An exception occurred:\n%s", tb_str)
                    exit(1)
            rx_rate, bytes_rd = self.aggregate_rx_bytes(rx_rate, bytes_rd)
            # dataset = [round(x / 1000000,4) for x in dataset] #converting bps to mbps

            if len(url_times) == len(self.devices_list):

                self.data["status"] = ["RUNNING"] * len(self.devices_list)
                self.data["url_data"] = url_times
                self.data["uc_min"] = uc_min_data
                self.data["uc_max"] = uc_max_data
                self.data["uc_avg"] = uc_avg_data
                self.data["bytes_rd"] = bytes_rd
                self.data["rx rate (1m)"] = rx_rate
                self.data["total_err"] = total_err
            else:
                logger.error("Runtime data mismatch: Devices=%d URLs=%d RX=%d Bytes=%d", len(self.devices_list), len(url_times), len(rx_rate), len(bytes_rd))
                self.data["status"] = ["RUNNING"] * len(self.devices_list)
                self.data["url_data"] = [0] * len(self.devices_list)
                self.data["uc_avg"] = [0] * len(self.devices_list)
                self.data["uc_max"] = [0] * len(self.devices_list)
                self.data["uc_min"] = [0] * len(self.devices_list)
                self.data["bytes_rd"] = [0] * len(self.devices_list)
                self.data["rx rate (1m)"] = [0] * len(self.devices_list)
                self.data["total_err"] = [0] * len(self.devices_list)
            time_difference = abs(end_time - datetime.now())
            total_hours = time_difference.total_seconds() / 3600
            remaining_minutes = (total_hours % 1) * 60
            self.data["start_time"] = [starttime] * len(self.devices_list)
            if self.robot_test:
                # To update end time at each interval
                end_time = endtime
            self.data["end_time"] = [end_time.strftime("%d/%m %I:%M:%S %p")] * len(self.devices_list)
            self.data["remaining_time"] = [[str(int(total_hours)) + " hr and " + str(
                int(remaining_minutes)) + " min" if int(total_hours) != 0 or int(remaining_minutes) != 0 else '<1 min'][
                0]] * len(self.devices_list)
            if self.robot_test and self.rotation_enabled:
                self.data["current_angle"] = [self.current_angle] * len(self.devices_list)
            try:
                df1 = pd.DataFrame(self.data)
            except Exception:
                tb_str = traceback.format_exc()  # capture traceback as string
                logger.error("An exception occurred:\n%s", tb_str)
                exit(1)
            if self.dowebgui:
                df1.to_csv('{}/http_datavalues.csv'.format(self.result_dir), index=False)
                if not self.is_continuous_run and self.robot_test:
                    df1.to_csv(f"{self.result_dir}/{self.current_coordinate}_http_datavalues.csv", index=False)
            elif self.client_type == 'Real':
                df1.to_csv("http_datavalues.csv", index=False)
                # IF ROBOT TEST PERFORMED
                if not self.is_continuous_run and self.robot_test:
                    # Save FTP data values for the current coordinate when in robot test
                    df1.to_csv(f"{self.current_coordinate}_http_datavalues.csv", index=False)
            if end_monitor_loop:
                break
            # No sleep is added here for band steering, as we need to capture data every second.
            # The per-second sleep interval is already handled in lf_base_robo.
            if not self.is_continuous_run:
                time.sleep(5)
            if self.dowebgui == "True":
                running_file = self.result_dir + "/../../Running_instances/{}_{}_running.json".format(self.host, self.test_name)
                # a missing or unreadable running file (test deleted on the WebGUI) is treated as a stop, so the report is still written
                try:
                    with open(running_file, 'r') as file:
                        stopped_by_webui = json.load(file).get("status") != "Running"
                except (FileNotFoundError, ValueError):
                    stopped_by_webui = True
                if stopped_by_webui:
                    print('Test is stopped by the user')
                    self.data["end_time"] = [datetime.now().strftime("%d/%m %I:%M:%S %p")] * len(self.devices_list)
                    test_stopped_by_user = True
                    break

            current_time = datetime.now()
            # Reusing monitor logic for band steering, but only need one record per call,
            # so break after first iteration instead of running for full duration.
            if self.is_continuous_run:
                break
        individual_device_csv_names = []  # To store individial device csv names
        # Iterate over each port and its corresponding DataFrame in the dictionary Saving the DataFrame to CSV
        for port, df in self.individual_device_data.items():
            df.to_csv(f"{endtime}-http-{port}.csv", index=False)
            individual_device_csv_names.append(f'{endtime}-http-{port}')
        self.individual_device_csv_names = individual_device_csv_names.copy()
        try:
            all_l4_data = self.get_all_l4_data()
            df = pd.DataFrame(all_l4_data)
            df.to_csv("all_l4_data.csv", index=False)
        except Exception:
            logger.error("All l4 data not found")
        if self.is_continuous_run:
            self.actual_monitor_duration = (datetime.now() - self.monitor_start_time).total_seconds()
        else:
            self.actual_monitor_duration += (datetime.now() - call_start_time).total_seconds()
        return test_stopped_by_user

    def get_all_l4_data(self):
        """
        Fetches the complete set of Layer-4 data and writes it to a dictionary
        Returns:
            dict: A dictionary mapping each Layer 4 field to a list of values in the order of CXs.
        """
        fields = [
            "name", "eid", "type", "status", "total-urls", "urls/s", "bytes-rd", "bytes-wr",
            "total-buffers", "total-rebuffers", "total-wait-time", "video-format-bitrate",
            "audio-format-bitrate", "frame-rate", "video-quality", "tx rate", "tx-rate-1m",
            "rx rate", "rx rate (1m)", "fb-min", "fb-avg", "fb-max", "uc-min", "uc-avg",
            "uc-max", "dns-min", "dns-avg", "dns-max", "total-err", "bad-proto", "bad-url",
            "rslv-p", "rslv-h", "!conn", "timeout", "nf (4xx)", "http-r", "http-p", "http-t",
            "acc. denied", "ftp-host", "ftp-stor", "ftp-port", "write", "read", "redir",
            "login-denied", "other-err", "elapsed", "rpt timer", "time-stamp"
        ]

        data = self.local_realm.json_get(f"layer4/list?fields={','.join(fields)}")

        result = {field: [] for field in fields}

        endpoint = data.get("endpoint", {}) if data else {}
        cx_list = self.http_profile.created_cx.keys()
        if isinstance(endpoint, dict):
            for field in fields:
                result[field].append(endpoint.get(field, None))
        else:
            for created_cx in cx_list:
                for cx in endpoint:
                    if created_cx in cx:
                        for field in fields:
                            result[field].append(cx[created_cx].get(field, None))
                        break

        if "bytes-rd" in result:
            result["bytes-rd"] = [
                float(f"{int(x) / 1_000_000:.4f}") if x is not None else None
                for x in result["bytes-rd"]
            ]

        return result

    def get_report_data(self, fields=('uc-avg', 'total-urls', 'bytes-rd', 'rx rate')):
        """Read all report fields for every CX in one layer4 call, in created_cx order (0 if missing)."""
        cx_list = list(self.http_profile.created_cx.keys())
        result = {field: [] for field in fields}
        if not cx_list:
            logger.warning("No CXs created; the report has nothing to read")
            return result

        url = "layer4/%s/list?fields=%s" % (
            ','.join(cx_list), ','.join(field.replace(' ', '+') for field in fields))
        response = self.local_realm.json_get(url)
        endpoint_data = (response or {}).get('endpoint')
        if endpoint_data is None:
            logger.error("No layer4 endpoint data for the report; recording zeros. URL: %s", url)
            endpoint_data = []
        # LANforge returns a bare dict, not a list, when there is one endpoint.
        if not isinstance(endpoint_data, list):
            endpoint_data = [{endpoint_data.get('name', cx_list[0]): endpoint_data}]

        by_cx = {}
        for entry in endpoint_data:
            if isinstance(entry, dict):
                by_cx.update(entry)

        missing = []
        for cx in cx_list:
            values = by_cx.get(cx)
            if values is None:
                missing.append(cx)
            for field in fields:
                result[field].append(0 if values is None else values.get(field, 0))

        if missing:
            logger.warning("%d of %d CX(s) missing from the layer4 report data, recorded as 0: %s%s",
                           len(missing), len(cx_list), missing[:5],
                           " ..." if len(missing) > 5 else "")
        return result

    def my_monitor(self, data_mon):
        # data in json format
        data = self.local_realm.json_get("layer4/%s/list?fields=%s" %
                                         (','.join(self.http_profile.created_cx.keys()), data_mon.replace(' ', '+')))
        # print(data)
        data1 = []
        try:
            data = data['endpoint']
            if self.client_type == "Real":
                self.num_sta = len(self.port_list)
            if self.num_sta == 1:
                data1.append(data[data_mon])
            else:
                # One value per CX in created_cx order (0 if missing) so lists match the client list
                missing = []
                for cx in self.http_profile.created_cx.keys():
                    value = None
                    for info in data:
                        if cx in info:
                            value = info[cx][data_mon]
                            break
                    if value is None:
                        missing.append(cx)
                        value = 0
                    data1.append(value)
                if missing:
                    logger.warning("%s missing for %d of %d CX(s), recorded as 0: %s%s",
                                   data_mon, len(missing), len(self.http_profile.created_cx),
                                   missing[:5], " ..." if len(missing) > 5 else "")
            return data1
        except Exception as e:
            total_data = self.local_realm.json_get("layer4/all")
            logger.error(f"no endpoint found: {e}")
            logger.error(total_data)

    def postcleanup(self):
        self.http_profile.cleanup()
        self.station_profile.cleanup()
        LFUtils.wait_until_ports_disappear(base_url=self.local_realm.lfclient_url, port_list=self.station_profile.station_names,
                                           debug=self.debug)

    def file_create(self, ssh_port):
        ip = self.host
        user = "root"
        pswd = "lanforge"
        port = ssh_port
        ssh = paramiko.SSHClient()  # creating shh client object we use this object to connect to router
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())  # automatically adds the missing host key
        # allow_agent/look_for_keys disabled: some hosts run a desktop SSH agent (e.g. GNOME Keyring)
        # that fails to sign with modern algorithms, crashing the connection before password auth is tried
        ssh.connect(ip, port=port, username=user, password=pswd, banner_timeout=600,
                    allow_agent=False, look_for_keys=False)
        cmd = '[ -f /usr/local/lanforge/nginx/html/webpage.html ] && echo "True" || echo "False"'
        stdin, stdout, stderr = ssh.exec_command(str(cmd))
        output = stdout.readlines()
        if output == ["True\n"]:
            cmd1 = "rm /usr/local/lanforge/nginx/html/webpage.html"
            stdin, stdout, stderr = ssh.exec_command(str(cmd1))
            output = stdout.readlines()
            time.sleep(10)
        cmd2 = "sudo fallocate -l " + self.file_size + " /usr/local/lanforge/nginx/html/webpage.html"
        stdin, stdout, stderr = ssh.exec_command(str(cmd2))
        print("File creation done", self.file_size)
        output = stdout.readlines()
        ssh.close()
        time.sleep(1)
        return output

    def download_time_in_sec(self, result_data):
        self.result_data = result_data
        download_time = dict.fromkeys(result_data.keys())
        for i in download_time:
            try:
                download_time[i] = result_data[i]['dl_time']
            except Exception:
                download_time[i] = []
        print("dl_times: ", download_time)
        lst = []
        lst1 = []
        lst2 = []
        lst3 = []
        dwnld_time = dict.fromkeys(result_data.keys())
        dataset = []
        for i in download_time:
            if i == "6G":
                logger.info("download time[%d]: %s", i, download_time[i])
                for j in download_time[i]:
                    x = (j / 1000)
                    y = round(x, 1)
                    lst3.append(y)
                dwnld_time["6G"] = lst3
                dataset.append(dwnld_time["6G"])
            if i == "5G":
                logger.info("download time[%d]: %s", i, download_time[i])
                for j in download_time[i]:
                    x = (j / 1000)
                    y = round(x, 1)
                    lst.append(y)
                dwnld_time["5G"] = lst
                dataset.append(dwnld_time["5G"])
            if i == "2.4G":
                for j in download_time[i]:
                    x = (j / 1000)
                    y = round(x, 1)
                    lst1.append(y)
                dwnld_time["2.4G"] = lst1
                dataset.append(dwnld_time["2.4G"])
            if i == "Both":
                # print("yes", download_time[i])
                for j in download_time[i]:
                    x = (j / 1000)
                    y = round(x, 1)
                    lst2.append(y)
                # print(lst2)
                dwnld_time["Both"] = lst2
                dataset.append(dwnld_time["Both"])
        return dataset

    def speed_in_Mbps(self, result_data):
        self.result_data = result_data
        speed = dict.fromkeys(result_data.keys())
        for i in speed:
            try:
                speed[i] = result_data[i]['speed']
            except Exception:
                speed[i] = []
        lst = []
        lst1 = []
        lst2 = []
        speed_ = dict.fromkeys(result_data.keys())
        dataset = []
        for i in speed:
            if i == "5G":
                for j in speed[i]:
                    x = (j / 1000000)
                    y = round(x, 1)
                    lst.append(y)
                speed_["5G"] = lst
                dataset.append(speed_["5G"])
            if i == "2.4G":
                for j in speed[i]:
                    x = (j / 1000000)
                    y = round(x, 1)
                    lst1.append(y)
                speed_["2.4G"] = lst1
                dataset.append(speed_["2.4G"])
            if i == "Both":
                # print("yes", speed[i])
                for j in speed[i]:
                    x = (j / 1000000)
                    y = round(x, 1)
                    lst2.append(y)
                speed_["Both"] = lst2
                dataset.append(speed_["Both"])
        return dataset

    def summary_calculation(self, result_data, bands, threshold_5g, threshold_2g, threshold_both):
        self.result_data = result_data

        avg_dl_time = []
        for fcc in list(result_data.keys()):
            fcc_type = result_data[fcc]["avg"]
            for i in fcc_type:
                avg_dl_time.append(i)

        avg_dl_time_per_thou = []
        for i in avg_dl_time:
            i = i / 1000
            avg_dl_time_per_thou.append(i)

        avg_time_rounded = []
        for i in avg_dl_time_per_thou:
            i = str(round(i, 1))
            avg_time_rounded.append(i)

        pass_fail_list = []
        sumry2 = []
        sumry5 = []
        sumryB = []
        data = []

        for band in range(len(bands)):
            if bands[band] == "2.4G":
                # 2.4G
                if float(avg_time_rounded[band]) == 0.0 or float(avg_time_rounded[band]) > float(threshold_2g):
                    var = "FAIL"
                    pass_fail_list.append(var)
                    sumry2.append("FAIL")
                elif float(avg_time_rounded[band]) < float(threshold_2g):
                    pass_fail_list.append("PASS")
                    sumry2.append("PASS")
                data.append(','.join(sumry2))

            elif bands[band] == "5G":
                # 5G
                if float(avg_time_rounded[band]) == 0.0 or float(avg_time_rounded[band]) > float(threshold_5g):
                    print("FAIL")
                    pass_fail_list.append("FAIL")
                    sumry5.append("FAIL")
                elif float(avg_time_rounded[band]) < float(threshold_5g):
                    print("PASS")
                    pass_fail_list.append("PASS")
                    sumry5.append("PASS")
                data.append(','.join(sumry5))

            elif bands[band] == "Both":
                # BOTH
                if float(avg_time_rounded[band]) == 0.0 or float(avg_time_rounded[band]) > float(threshold_both):
                    var = "FAIL"
                    pass_fail_list.append(var)
                    sumryB.append("FAIL")
                elif float(avg_time_rounded[band]) < float(threshold_both):
                    pass_fail_list.append("PASS")
                    sumryB.append("PASS")
                data.append(','.join(sumryB))

        return data

    def check_station_ip(self):
        pass

    @staticmethod
    def align_to_labels(dataset, labels, what):
        """Pad (with 0) or trim a graph dataset to match its label count."""
        dataset = list(dataset or [])
        if len(dataset) == len(labels):
            return dataset
        logger.warning("%s has %d value(s) for %d client(s); reconciling so the report still builds",
                       what, len(dataset), len(labels))
        if len(dataset) < len(labels):
            return dataset + [0] * (len(labels) - len(dataset))
        return dataset[:len(labels)]

    def generate_graph(self, dataset, lis, bands, graph_image_name="ucg-avg_http"):
        bands = ['Download']
        if self.client_type == "Real":
            lis = self.devices_list
        elif self.client_type == "Virtual":
            lis = self.station_list[0]
        logger.info("%s %s", dataset, lis)
        dataset = self.align_to_labels(dataset, lis, "Average download time")
        x_fig_size = 18
        y_fig_size = len(lis) * .5 + 4
        # graph = lf_graph.lf_bar_graph(_data_set=dataset, _xaxis_name="Stations", _yaxis_name="Time in Seconds",
        #                               _xaxis_categories=lis, _label=bands, _xticks_font=8,
        #                               _graph_image_name="webpage download time graph",
        #                               _color=['forestgreen', 'darkorange', 'blueviolet'], _color_edge='black', _figsize=(14, 5),
        #                               _grp_title="Download time taken by each client", _xaxis_step=1, _show_bar_value=True,
        #                               _text_font=6, _text_rotation=60,
        #                               _legend_loc="upper right",
        #                               _legend_box=(1, 1.15),
        #                               _enable_csv=True
        #                               )
        graph = lf_bar_graph_horizontal(_data_set=[dataset], _xaxis_name="Average time taken to Download file in ms",
                                        _yaxis_name="Client names",
                                        _yaxis_categories=[i for i in lis],
                                        _yaxis_label=[i for i in lis],
                                        _yaxis_step=1,
                                        _yticks_font=8,
                                        _yticks_rotation=None,
                                        _graph_title="Average time taken to Download file",
                                        _title_size=16,
                                        _figsize=(x_fig_size, y_fig_size),
                                        _legend_loc="best",
                                        _legend_box=(1.0, 1.0),
                                        _color_name=['steelblue'],
                                        _show_bar_value=True,
                                        _enable_csv=True,
                                        _graph_image_name=graph_image_name, _color_edge=['black'],
                                        _color=['steelblue'],
                                        _label=bands)
        graph_png = graph.build_bar_graph_horizontal()
        print("graph name {}".format(graph_png))
        return graph_png

    def graph_2(self, dataset2, lis, bands, graph_name="Total-url_http"):
        bands = ['Download']
        if self.client_type == "Real":
            lis = self.devices_list
        elif self.client_type == "Virtual":
            lis = self.station_list[0]
        print(dataset2)
        print(lis)
        dataset2 = self.align_to_labels(dataset2, lis, "Total URL count")
        x_fig_size = 18
        y_fig_size = len(lis) * .5 + 4
        graph_2 = lf_bar_graph_horizontal(_data_set=[dataset2], _xaxis_name="No of times file Download",
                                          _yaxis_name="Client names",
                                          _yaxis_categories=[i for i in lis],
                                          _yaxis_label=[i for i in lis],
                                          _yaxis_step=1,
                                          _yticks_font=8,
                                          _yticks_rotation=None,
                                          _graph_title="No of times file Download (Count)",
                                          _title_size=16,
                                          _figsize=(x_fig_size, y_fig_size),
                                          _legend_loc="best",
                                          _legend_box=(1.0, 1.0),
                                          _color_name=['orange'],
                                          _show_bar_value=True,
                                          _enable_csv=True,
                                          _graph_image_name=graph_name, _color_edge=['black'],
                                          _color=['orange'],
                                          _label=bands)
        graph_png = graph_2.build_bar_graph_horizontal()
        return graph_png
    # This function is called to get details of devices during runtime

    def get_device_port_details(self):
        url = "/port/all"
        response_port = self.local_realm.json_get(url)
        if response_port is None:
            logger.error(
                "Failed to fetch port data. Received empty response.\n"
                f"Requested URL: '{url}'\n"
                f"Response: {response_port}")
            response_port = {}
        # Initialize lists to store channel, mode, and SSID information
        self.channel_list, self.mode_list, self.ssid_list = [], [], []
        interfaces_dict = dict()
        for interface in response_port.get('interfaces', []):
            interfaces_dict.update(interface)
        if self.client_type == "Real":
            self.devices = self.devices_list
            for port in self.port_list:
                if port in interfaces_dict:
                    port_data = interfaces_dict[port]
                    channel_value = str(port_data.get('channel', ''))
                    if channel_value in ('', '0', '-1'):
                        self.channel_list.append('NA')
                    else:
                        self.channel_list.append(channel_value)
                    self.mode_list.append(str(port_data['mode']))
                    self.ssid_list.append(str(port_data['ssid']))
                else:
                    self.channel_list.append('NA')
                    self.mode_list.append('-')
                    self.ssid_list.append('-')
        elif self.client_type == "Virtual":
            self.devices = self.station_list[0]
            self.macid_list = []
            for port in self.station_list[0]:
                if port in interfaces_dict:
                    port_data = interfaces_dict[port]
                    channel_value = str(port_data.get('channel', ''))
                    if channel_value in ('', '0', '-1'):
                        self.channel_list.append('NA')
                    else:
                        self.channel_list.append(channel_value)
                    self.mode_list.append(str(port_data['mode']))
                    self.macid_list.append(str(port_data['mac']))
                    self.ssid_list.append(str(port_data['ssid']))
                else:
                    self.channel_list.append('NA')
                    self.mode_list.append('-')
                    self.macid_list.append('-')
                    self.ssid_list.append('-')

    def add_live_view_images_to_report(self, report):
        """Adds the live view heatmap of each floor to the report, with a note in place of any image that is missing."""
        for floor in range(0, int(self.total_floors)):
            http_img_path = os.path.join(self.result_dir, "live_view_images", f"http_{self.test_name}_{floor + 1}.png")
            # the WebGUI uploads the live view screenshot when the test ends; wait up to 60 seconds for it
            deadline = time.time() + 60
            while not os.path.exists(http_img_path) and time.time() < deadline:
                time.sleep(1)
            if not os.path.exists(http_img_path):
                # the report is still generated, with a note in place of the missing image (as in the throughput report)
                logger.warning("Live view image not found within 60 seconds: %s", http_img_path)
                report.set_custom_html(
                    f'<p><i>HTTP heatmap (Floor {floor + 1}) is not available - the capture may '
                    'have failed or the browser was closed before it was uploaded.</i></p>')
                report.build_custom()
                continue
            report.set_custom_html('<div style="page-break-before: always;"></div>')
            report.build_custom()
            with open(http_img_path, "rb") as image_file:
                image_base64 = base64.b64encode(image_file.read()).decode("ascii")
            report.set_custom_html(f"<div class='chart-card'><img src='data:image/png;base64,{image_base64}' alt='' /></div>")
            report.build_custom()

    def add_bandsteering_summary_to_report(self, report):
        """Adds the "Overall Band Steer Events Occurred Per Client" pie chart to the report,
        showing how many band-steer events each client had during the test.

        Args:
            report (lf_report): report to add the chart to.

        Example:
            self.add_bandsteering_summary_to_report(report)
        """
        # Use the client name (username for Android, hostname for laptops) to identify each client in the report instead of the port
        port_to_name = {port: str(entry).split(" ")[-1] for port, entry in zip(self.port_list, self.devices_list)}
        event_counts = {}
        for dev_name, df in self.individual_device_data.items():
            if df.empty or "BSSID" not in df.columns:
                event_counts[dev_name] = 0
                continue
            bssid_series = df["BSSID"].astype(object)
            previous_bssid = bssid_series.shift()
            steered = bssid_series != previous_bssid
            if self.bssids:
                wanted = {bssid.strip().lower() for bssid in self.bssids}
                normalised = bssid_series.map(lambda bssid: str(bssid).strip().lower())
                steered &= normalised.shift().isin(wanted) & normalised.isin(wanted)
            else:
                steered &= previous_bssid.notna() & (previous_bssid != '-') & (bssid_series != '-')
            event_counts[dev_name] = int(steered.sum())

        report.set_obj_html(
            _obj_title="Overall Band Steer Events Occurred Per Client",
            _obj="The chart below shows how many times each client was steered between the tracked "
                 "BSSIDs during the test.")
        report.build_objective()
        pie = lf_pie_graph(
            _data_set=list(event_counts.values()),
            _label=[port_to_name.get(dev_name, dev_name) for dev_name in event_counts],
            _graph_title="Overall Band Steer Events Occurred Per Client",
            _graph_image_name="bandsteer_events_summary",
            _label_formatter="{c}",
        )
        report.set_graph_image(pie.build_pie_graph())
        report.build_graph()

    def get_bandsteering_stats(self, report):
        """
        Generate Band Steering statistics and report for each device.

        This function processes per-device connection data to:
        - Detect BSSID transitions (band steering events) between two tracked BSSIDs
        - Count occurrences of each configured BSSID
        - Generate a bar graph showing BSSID change counts
        - Create a detailed table of band steering events (if any)

        Data Source:
            self.individual_device_data → {
                dev_name: pandas.DataFrame,
                ...
            }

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
            Adds bandstreering statistics to the report for each device, including:
            - Bar graph of BSSID change counts per device
            - Table of band steering transitions (if available)
        """

        data = self.individual_device_data
        # Use the client name (username for Android, hostname for laptops) to identify each client in the report instead of the port
        port_to_name = {port: str(entry).split(" ")[-1] for port, entry in zip(self.port_list, self.devices_list)}

        for dev_name, df in data.items():

            if df.empty:
                continue
            client_name = port_to_name.get(dev_name, dev_name)

            rename_map = {
                "timestamp": "TIMESTAMP",
                "from_coordinate": "From Coordinate",
                "to_coordinate": "To Coordinate",
            }
            df = df.rename(columns=rename_map)

            # A steer moves between two tracked BSSIDs, so both the previous and current row must be one of them.
            bssid_series = df["BSSID"].astype(object)
            previous_bssid = bssid_series.shift()
            previous_channel = df["Channel"].astype(object).shift()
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
                bssid_list = filtered_df["BSSID"].tolist()
                from_channel_list = previous_channel[steered].tolist()
                channel_list = filtered_df["Channel"].tolist()
                timestamp_list = filtered_df["TIMESTAMP"].tolist()

                steered_counts = Counter(str(bssid).strip().lower() for bssid in bssid_list)
                # Ensure all configured BSSIDs are present in final count (default = 0)
                final_bssid_counts = {
                    bssid: steered_counts.get(bssid.strip().lower(), 0)
                    for bssid in self.bssids
                }

            from_coordinate_list = (
                filtered_df["From Coordinate"].tolist()
                if "From Coordinate" in df.columns and not skip_table else []
            )
            to_coordinate_list = (
                filtered_df["To Coordinate"].tolist()
                if "To Coordinate" in df.columns and not skip_table else []
            )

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
                _graph_image_name=f"bssid_change_count_{dev_name}",
                _label=x_axis,
                _xaxis_step=1,
                _graph_title=f"BSSID change count for device : {client_name}",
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

    def get_roaming_stats(self, report):
        """
        Builds the roaming events table and the roam-count chart. A BSSID change to a
        different node (self.bssid_to_node) is a roam; a BSSID change within the same
        node (a band change) is a band steer. Both show up in the events table, tagged
        by an "Event Type" column; only roams count toward the roam-count chart.
        """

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
        # Use the client name (username for Android, hostname for laptops) to identify each client in the report instead of the port
        port_to_name = {port: str(entry).split(" ")[-1] for port, entry in zip(self.port_list, self.devices_list)}

        for dev_name, df in self.individual_device_data.items():
            if df.empty:
                continue
            client_name = port_to_name.get(dev_name, dev_name)

            rename_map = {
                "timestamp": "TIMESTAMP",
                "from_coordinate": "From Coordinate",
                "to_coordinate": "To Coordinate",
            }
            df = df.rename(columns=rename_map)

            bssid_series = df["BSSID"].astype(object)
            previous_bssid = bssid_series.shift()
            previous_channel = df["Channel"].astype(object).shift()
            node_series = bssid_series.map(lambda bssid: self.bssid_to_node.get(str(bssid).strip().lower()))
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
            timestamp_list = filtered_df["TIMESTAMP"].tolist()
            from_coordinate_list = (
                filtered_df["From Coordinate"].tolist() if "From Coordinate" in df.columns else []
            )
            to_coordinate_list = (
                filtered_df["To Coordinate"].tolist() if "To Coordinate" in df.columns else []
            )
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
                                 _force_series_colors=True,
                                 )

            graph_png = graph.build_bar_graph()
            report.set_graph_image(graph_png)
            report.move_graph_image()
            report.set_csv_filename(graph.graph_image_name)
            report.move_csv_file()
            report.build_graph()

        for dev_name, table_df in per_device_tables:
            report.set_obj_html(
                _obj_title=f"Roaming Results for {dev_name}",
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

    # (minimum score %, rating, badge colour), highest first
    SCORE_RATING_BANDS = [
        (90, "Excellent", "#1a7a2e"),
        (80, "Good", "#4caf50"),
        (55, "Average", "#f0c040"),
        (0, "Poor", "#e53935")
    ]

    @classmethod
    def _classify_score_rating(cls, score):
        for threshold, label, color in cls.SCORE_RATING_BANDS:
            if score >= threshold:
                return label, color
        return cls.SCORE_RATING_BANDS[-1][1], cls.SCORE_RATING_BANDS[-1][2]

    # How the overall rating is described in the closing key finding
    RATING_PERFORMANCE_DESCRIPTION = {
        "Excellent": "excellent",
        "Good": "good",
        "Average": "inconsistent",
        "Poor": "poor"
    }

    def add_wifi_analysis_to_report(self, report):
        """Append the wifi connectivity event summary graph and stats table to the report."""
        if self.wifi_analysis_log and os.path.exists(self.wifi_analysis_log):
            try:
                shutil.copy(self.wifi_analysis_log, os.path.join(report.path_date_time, "wifi_analysis_messages.json"))
            except OSError as error:
                logger.warning("Wifi analysis messages could not be copied to the report folder: %s", error)
        if self.wifi_analysis_log and os.path.exists(os.path.splitext(self.wifi_analysis_log)[0] + ".csv"):
            try:
                shutil.copy(os.path.splitext(self.wifi_analysis_log)[0] + ".csv",
                            os.path.join(report.path_date_time, "wifi_analysis_messages.csv"))
            except OSError as error:
                logger.warning("Wifi analysis messages CSV could not be copied to the report folder: %s", error)
        if not self.wifi_analysis_stats:
            return
        try:
            devices, connect_attempt, disconnected, scanning, association_rejection, connected, remarks, cx_time = \
                ClientAnalysis.stats_to_lists(self.wifi_analysis_stats)
            port_to_name = {port: str(entry).split(" ")[-1] for port, entry in zip(self.port_list, self.devices_list)}
            devices = [port_to_name.get(port_name, port_name) for port_name in devices]

            categories = ["Disconnected", "Scans", "Association Attempts", "Association Rejected", "Connected"]
            totals = [sum(disconnected), sum(scanning), sum(connect_attempt), sum(association_rejection), sum(connected)]
            # Red=Disconnected, Yellow=Scans, Orange=Association Attempts, Grey=Rejected, Green=Connected.
            colors = ['#e74c3c', '#f1c40f', '#e67e22', '#95a5a6', '#27ae60']

            report.set_obj_html(
                _obj_title="Client Connectivity Event Summary",
                _obj="This graph summarizes connection-related events observed during the HTTP test. "
                     "These metrics provide insight into client stability and wireless connectivity performance.")
            report.build_objective()
            # One series per event, stacked, so every event has its own colour and legend entry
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
            report.set_graph_image(graph.build_bar_graph())
            report.set_csv_filename(graph.graph_image_name)
            report.move_csv_file()
            report.build_graph()

            report.set_table_title("Wifi Connectivity Analysis")
            report.build_table_title()
            report.set_table_dataframe(pd.DataFrame({
                "Device": devices,
                "Association Attempts": connect_attempt,
                "Disconnected": disconnected,
                "Scanning": scanning,
                "Association Rejection": association_rejection,
                "Connected": connected,
            }))
            report.build_table()
        except Exception as error:
            logger.warning("Wifi connectivity analysis could not be added to the report: %s", error)

    def add_client_graph(self, report, data, labels, xaxis_name, title, image_name, color):
        """Adds an interactive graph with one bar per client."""
        graph = lf_bar_graph_horizontal(_data_set=[[float(v) for v in data]],
                                        _xaxis_name=xaxis_name,
                                        _yaxis_name="Wireless Clients",
                                        _yaxis_categories=[str(i) for i in labels],
                                        _graph_title=title,
                                        _graph_image_name=image_name,
                                        _label=['Download'],
                                        _color=[color],
                                        _show_bar_value=True,
                                        _show_legend=False)
        report.set_graph_image(graph.build_bar_graph_horizontal())
        report.build_graph()

    def prepare_real_report_data(self, avg_times_ms, download_counts):
        """Works out, from the average download time (ms) and the download count of each client, the
        per-client scores and the overall HTTP efficiency and rating, and keeps them in self.http_report_data.
        Called by generate_report(); lf_mixed_traffic.py uses them again for its own report."""
        # the device entry looks like '1.5 Win DESKTOP-JQD13SJ'
        os_labels = {"android": "Android", "Win": "Windows", "Lin": "Linux", "Mac": "Mac"}
        # virtual stations (lf_mixed_traffic.py) have no device entry, they are listed by station name
        client_labels = list(self.devices_list) if self.client_type == "Real" else list(self.devices)
        client_names = [str(entry).split(" ")[-1] for entry in client_labels]
        device_types = [next((label for key, label in os_labels.items() if key in str(entry).split(" ")), "-") for entry in client_labels]
        downloads = [int(count) for count in download_counts]
        avg_time_ms = [float(avg_time) for avg_time in avg_times_ms]
        total_err = list(self.data.get("total_err") or [0] * len(downloads))
        avg_time_sec = [round(avg_time / 1000.0, 2) for avg_time in avg_time_ms]

        # Download Score (0-5), Time Stability Score (0-5), Reliability Score (0-5), Final Score (%) and Rating per client
        max_downloads = max(downloads) if downloads else 0
        # the group average covers every configured client, including the ones with zero downloads (their average time is 0)
        group_avg_time = sum(avg_time_ms) / len(avg_time_ms) if avg_time_ms else 0.0
        download_scores, time_scores, reliability_scores, final_pcts, ratings = [], [], [], [], []
        for count, avg_time, failures in zip(downloads, avg_time_ms, total_err):
            download_score = (count / max_downloads) * 5.0 if max_downloads > 0 else 0.0
            reliability_score = max(0.0, min(5.0, 5.0 - (int(failures) * 0.1)))
            if count > 0 and avg_time > 0:
                time_score = 5.0 * (group_avg_time / avg_time) if group_avg_time < avg_time else 5.0
            else:
                time_score = 0.0
            final_score = (download_score * 0.7) + (time_score * 0.2) + (reliability_score * 0.1)
            final_pct = int(round((final_score / 5.0) * 100))
            download_scores.append(round(download_score, 1))
            time_scores.append(round(time_score, 1))
            reliability_scores.append(round(reliability_score, 1))
            final_pcts.append(final_pct)
            ratings.append(self._classify_score_rating(final_pct)[0])
        efficiency_pct = int(round(sum(final_pcts) / len(final_pcts))) if final_pcts else 0
        overall_rating, overall_color = self._classify_score_rating(efficiency_pct)
        zero_download_count = downloads.count(0)
        rating_colors = {label: color for _, label, color in self.SCORE_RATING_BANDS}
        self.http_report_data = {
            'client_labels': client_labels,
            'client_names': client_names,
            'device_types': device_types,
            'downloads': downloads,
            'avg_time_sec': avg_time_sec,
            'total_err': total_err,
            'max_downloads': max_downloads,
            'download_scores': download_scores,
            'time_scores': time_scores,
            'reliability_scores': reliability_scores,
            'final_pcts': final_pcts,
            'ratings': ratings,
            'efficiency_pct': efficiency_pct,
            'overall_rating': overall_rating,
            'overall_color': overall_color,
            'zero_download_count': zero_download_count,
            'rating_colors': rating_colors,
        }

    def get_verdict_summary(self):
        """The overall result of the test as {'rating', 'score'}, for a report that sums up several tests (lf_mixed_traffic.py).
        Needs prepare_real_report_data()."""
        data = self.http_report_data
        return {'rating': data['overall_rating'], 'score': "{}%".format(data['efficiency_pct'])}

    def add_verdict_to_report(self, report, title="Overall Test Verdict"):
        """Adds the verdict card (devices, clients with zero downloads, HTTP efficiency and rating) and the Key Findings.
        Needs prepare_real_report_data()."""
        data = self.http_report_data
        client_labels = data['client_labels']
        client_names = data['client_names']
        device_types = data['device_types']
        downloads = data['downloads']
        max_downloads = data['max_downloads']
        efficiency_pct = data['efficiency_pct']
        overall_rating = data['overall_rating']
        overall_color = data['overall_color']
        zero_download_count = data['zero_download_count']

        report.build_info_card(
            title=title,
            items=[
                {"label": "Total Devices Tested", "value": str(len(client_labels))},
                {"label": "Clients with Zero Downloads", "value": str(zero_download_count)},
                {"label": "Maximum Downloads (Single Client)", "value": str(max_downloads)},
                {"label": "Overall HTTP Efficiency", "value": "{}%".format(efficiency_pct)},
                {"label": "Overall Rating",
                 "value": "<span style='color:{}; font-weight:800;'>{}</span>".format(overall_color, overall_rating)},
            ])

        # Key findings: a short plain-English summary of the test results
        total = len(client_names)
        platforms = sorted(set(device_types) - {"-"})
        platform_text = "the tested"
        if platforms:
            platform_text = platforms[0] if len(platforms) == 1 else "{} and {}".format(", ".join(platforms[:-1]), platforms[-1])
        summary = ["The test was conducted with {} Wi-Fi client{} across {} platform{}.".format(
            total, "" if total == 1 else "s", platform_text, "" if len(platforms) == 1 else "s")]
        failed = [name for name, count in zip(client_names, downloads) if count == 0]
        active = [count for count in downloads if count > 0]
        if failed:
            summary.append("{} client{} completed HTTP downloads, while {} client{} ({}) recorded no successful downloads.".format(
                total - len(failed), "" if total - len(failed) == 1 else "s", len(failed), "" if len(failed) == 1 else "s",
                ", ".join(failed)))
        else:
            summary.append("All {} client{} completed HTTP downloads successfully.".format(total, "" if total == 1 else "s"))
        if len(active) == 1:
            succeeded = next(name for name, count in zip(client_names, downloads) if count > 0)
            summary.append("{} was the only client with successful downloads, completing {} download{}.".format(
                succeeded, active[0], "" if active[0] == 1 else "s"))
        elif active and min(active) == max(active):
            summary.append("HTTP performance was consistent across clients, with each of the {} clients that downloaded successfully completing {} download{}.".format(
                len(active), active[0], "" if active[0] == 1 else "s"))
        elif active:
            summary.append("HTTP performance {} across clients, with successful downloads ranging from {} to {} per client.".format(
                "varied significantly" if min(active) < 0.5 * max(active) else "was consistent", min(active), max(active)))
        summary.append("Overall, the test demonstrated {} HTTP performance across clients, based on file download count, average "
                       "download time stability and transfer reliability, resulting in an overall {} rating.".format(
                           self.RATING_PERFORMANCE_DESCRIPTION.get(overall_rating, overall_rating.lower()), overall_rating))
        items = "".join("<li style='font-size:14px; line-height:1.5;'>{}</li>".format(point) for point in summary)
        report.set_custom_html("<div class='info-card'><div class='info-card-header'>Key Findings</div>"
                               "<ul style='margin:0; padding-left:20px;'>{}</ul></div>".format(items))
        report.build_custom()

    def add_results_to_report(self, report):
        """Adds the Test Results: File Download Count and Average File Download Time per Wi-Fi Client graphs.
        Needs prepare_real_report_data()."""
        data = self.http_report_data
        client_labels = data['client_labels']
        downloads = data['downloads']
        avg_time_sec = data['avg_time_sec']

        report.set_obj_html(_obj_title="Test Results", _obj="")
        report.build_objective()

        report.set_obj_html(
            _obj_title="File Download Count per Wi-Fi Client",
            _obj="The graph below illustrates the number of successful file downloads recorded for each Wi-Fi client "
                 "during the test. The X-axis represents the total download count, while the Y-axis lists the individual "
                 "client identifiers.")
        report.build_objective()
        self.add_client_graph(
            report, downloads, client_labels, "Number of times file downloaded", "File Download Count per Wi-Fi Client",
            "Total-url_http", '#f2994a')

        report.set_obj_html(
            _obj_title="Average File Download Time per Wi-Fi Client",
            _obj="The graph below shows the average time taken by each Wi-Fi client to complete a file download during "
                 "the test. The X-axis represents the average download time in seconds, while the Y-axis lists the "
                 "individual client identifiers.")
        report.build_objective()
        self.add_client_graph(
            report, avg_time_sec, client_labels, "Average Time Taken to Download file (s)", "Average File Download Time per Wi-Fi Client",
            "ucg-avg_http", '#2f80ed')

    def add_results_table_to_report(self, report):
        """Adds the Overall Tabular Results for all Wi-Fi Clients. Needs prepare_real_report_data()."""
        data = self.http_report_data
        client_names = data['client_names']
        device_types = data['device_types']
        downloads = data['downloads']
        avg_time_sec = data['avg_time_sec']
        download_scores = data['download_scores']
        time_scores = data['time_scores']
        reliability_scores = data['reliability_scores']
        final_pcts = data['final_pcts']
        ratings = data['ratings']
        rating_colors = data['rating_colors']

        report.set_table_title("Overall Tabular Results for all Wi-Fi Clients")
        report.build_table_title()
        # rating note built from the same bands the ratings are classified with, e.g. "Excellent ≥ 90, Good 80–89.99, Average 55–79.99, Poor < 55"
        band_notes, upper_limit = [], None
        for threshold, label, _ in self.SCORE_RATING_BANDS:
            if upper_limit is None:
                band_notes.append("{} ≥ {}".format(label, threshold))
            elif threshold == 0:
                band_notes.append("{} < {}".format(label, upper_limit))
            else:
                band_notes.append("{} {}–{}".format(label, threshold, "{:g}.99".format(upper_limit - 1)))
            upper_limit = threshold
        report.set_custom_html("<p align='left'>The table below lists the connection details and HTTP download results "
                               "recorded for each Wi-Fi client.<br>Note: Rating (based on Final Score): {}</p>".format(", ".join(band_notes)))
        report.build_custom()
        if self.expected_passfail_value or self.device_csv_name:
            test_input_list, pass_fail_list = self.get_pass_fail_list(downloads)
        dataframe = {
            "Device Type": device_types,
            "Device Name": client_names,
            "MAC Address": self.macid_list,
            "Channel": self.channel_list,
            "SSID": self.ssid_list,
            "File Downloads": downloads,
            "Download Completion Ratio": download_scores,
            "Average Download Time (sec)": avg_time_sec,
            "Average Download Time Stability": time_scores,
            "Transfer Reliability (Failures)": reliability_scores,
            "Final Score (%)": final_pcts,
            "Rating": ratings,
        }
        if self.expected_passfail_value or self.device_csv_name:
            dataframe["Expected value of no of times file downloaded"] = test_input_list
            dataframe["Status"] = pass_fail_list
        report.set_table_dataframe(pd.DataFrame(dataframe))
        report.rating_build_table("Rating", rating_colors)

    def generate_report(self, date, num_stations, duration, test_setup_info, dataset, lis, bands, threshold_2g,
                        threshold_5g, threshold_both, dataset2, dataset1,  # summary_table_value,
                        result_data, test_rig, rx_rate,
                        test_tag, dut_hw_version, dut_sw_version, dut_model_num, dut_serial_num, test_id,
                        test_input_infor, csv_outfile, _results_dir_name='webpage_test', report_path='', iot_summary=None):
        if self.dowebgui == "True" and report_path == '':
            report = lf_report(_results_dir_name="webpage_test", _output_html="Webpage.html",
                               _output_pdf="Webpage.pdf", _path=self.result_dir)
        else:
            report = lf_report(_results_dir_name="webpage_test", _output_html="Webpage.html",
                               _output_pdf="Webpage.pdf", _path=report_path)

        # To store http_datavalues.csv in report folder
        report_path_date_time = report.path_date_time
        # It ensures no blocker for virtual clients
        if self.client_type == 'Real':
            shutil.move('http_datavalues.csv', report_path_date_time)
            try:
                shutil.move('all_l4_data.csv', report_path_date_time)
            except Exception:
                logging.info("failed to generate all l4 data csv")
            # Moving indiviudal csv's to report directory
            for csv_name in self.individual_device_csv_names:
                shutil.move(f"{csv_name}.csv", report_path_date_time)
        if bands == "Both":
            num_stations = num_stations * 2
        if self.client_type == "Real":
            report.set_title("LANforge Interop<br>HTTP Test{iot}<br>"
                             "<span style='font-size:0.45em; font-weight:400;'>(Real Client Performance Validation)</span>".format(
                                 iot=" Including IoT Devices" if iot_summary else ""))
        else:
            report.set_title("HTTP TEST Including IoT Devices" if iot_summary else "HTTP DOWNLOAD TEST")
        report.date = date
        report.build_banner()
        if self.robot_test:
            # If robot test, add robot specific info to test setup
            test_setup_info["Robot IP"] = self.robot_ip
            test_setup_info["Coordinates"] = self.coordinate
            if not self.is_continuous_run:
                test_setup_info["Rotation"] = self.rotation
            else:
                del test_setup_info["Traffic Duration "]
                test_setup_info["No of Cycles"] = self.cycles
        if self.test_name:
            test_setup_info["Test Name"] = self.test_name
        if iot_summary:
            test_setup_info = with_iot_params_in_table(test_setup_info, iot_summary)
            report.set_obj_html(
                "Objective",
                "The Candela HTTP Test Including IoT Devices is designed to verify an Access Point’s performance and "
                "stability when handling both Real clients (Android, Windows, Linux, iOS) and IoT devices (controlled via "
                "Home Assistant). For Real clients, the test measures simultaneous file downloads over a specified band "
                "from an HTTP server, capturing metrics such as transfer time and throughput to validate that the AP can "
                "support multiple clients efficiently. For IoT clients, the test concurrently executes device-specific "
                "actions (e.g., camera streaming, switch toggling, lock/unlock) and monitors success rate, latency, and "
                "failure rate. The goal is to ensure that the AP can reliably manage HTTP traffic for multiple Real "
                "clients while maintaining responsive and consistent control of IoT devices."
            )
        elif self.do_roaming:
            report.set_obj_html(
                "Test Overview",
                "The Candela HTTP Test with Roaming evaluates an Access Point's ability to deliver "
                "consistent HTTP download performance and maintain seamless client connectivity during "
                "roaming. Real client devices perform continuous file downloads while moving between the "
                "coverage areas of multiple APs. The test measures download success, download time, RSSI, "
                "and client connectivity to verify that the APs provide uninterrupted service and smooth "
                "handoffs throughout the test. An optimally performing AP deployment should enable clients "
                "to roam seamlessly between APs with minimal latency and negligible impact on HTTP "
                "performance."
            )
        elif self.client_type == "Real":
            report.set_obj_html("Test Overview",
                                "The HTTP test evaluates the Access Point’s ability to support multiple real Wi-Fi clients "
                                "performing concurrent file downloads from an HTTP server. The test measures download success, "
                                "download time, throughput, and client reliability to assess overall HTTP performance under load.")
        else:
            report.set_obj_html("Objective", "The HTTP Download Test is designed to verify that N clients connected on specified band can "
                                "download some amount of file from HTTP server and measures the "
                                "time taken by the client to Download the file.")

        for key in ("AP Name", "SSID", "Security"):
            if not test_setup_info.get(key):
                test_setup_info.pop(key, None)
        if "Test Name" in test_setup_info:
            test_setup_info = {"Test Name": test_setup_info.pop("Test Name"), **test_setup_info}
        # real clients get their test configuration at the end of the report instead - except the per-point
        # (non-continuous) robot flow below, which has no end-of-report card of its own and relies on this one
        if self.client_type != "Real" or (self.robot_test and not self.is_continuous_run):
            report.build_info_card(title="Test Setup Information",
                                   items=[{"label": label, "value": str(value)} for label, value in test_setup_info.items()])

        report.build_objective()
        if not self.is_continuous_run and self.robot_test:
            if self.dowebgui and self.get_live_view:
                # Add live view images to the report
                self.add_live_view_images_to_report(report)
            if self.rotation_enabled:
                for coord, rotation_dict in self.robot_data.items():
                    for rotation, _ in rotation_dict.items():
                        # Build graphs and table for each coordinate and rotation
                        self.build_graphs_and_table(coord, rotation, report, lis, bands)
            else:
                for coord, _ in self.robot_data.items():
                    # Build graphs and table for each coordinate
                    self.build_graphs_and_table(coord, "", report, lis, bands)
            self.add_wifi_analysis_to_report(report)
            if self.background_ping:
                # Add background ping timeline and stats using shared method from lf_interop_ping.py
                self.background_ping.add_background_ping_to_report(
                    report, csv_file=os.path.join(report.path_date_time, "client_connectivity_ping_statistics.csv"), date_axis=True)
            if self.device_issue_log:
                issues_df = pd.DataFrame(self.device_issue_log)
                issues_df.to_csv(os.path.join(report_path_date_time, "clients_issue.csv"), index=False)
            report.build_footer()
            html_file = report.write_html()
            report.write_pdf(_orientation="Landscape")
            logger.info("Monitoring Duration: %s", self.format_monitoring_duration())
            return
        if self.client_type == "Real":
            # Keep channel/mode/ssid/mac index-aligned with self.devices
            self.get_device_port_details()
            kpi_csv = lf_kpi_csv.lf_kpi_csv(
                _kpi_path=report.path_date_time,
                _kpi_test_rig=test_rig,
                _kpi_test_tag=test_tag,
                _kpi_dut_hw_version=dut_hw_version,
                _kpi_dut_sw_version=dut_sw_version,
                _kpi_dut_model_num=dut_model_num,
                _kpi_dut_serial_num=dut_serial_num,
                _kpi_test_id=test_id)
            kpi_csv.kpi_dict['Units'] = "Mbps"
            kpi_scores = {stat: [str(round(value / 1000, 1)) for band_data in result_data.values() for value in band_data[stat]]
                          for stat in ("min", "max", "avg")}
            for index, band in enumerate(bands):
                kpi_csv.kpi_csv_get_dict_update_time()
                kpi_csv.kpi_dict['Graph-Group'] = "Webpage Download {band}".format(band=band)
                for stat, label in (("min", "Minimum"), ("max", "Maximum"), ("avg", "Average")):
                    kpi_csv.kpi_dict['short-description'] = "Webpage download {band} {label}".format(band=band, label=label)
                    kpi_csv.kpi_dict['numeric-score'] = kpi_scores[stat][index]
                    kpi_csv.kpi_csv_write_dict(kpi_csv.kpi_dict)

            background_ping = self.background_ping
            self.prepare_real_report_data(dataset, dataset2)

            # Hide global table search bar in the report
            report.set_custom_html('<style>.table-search-bar { display: none !important; }'
                                   '@media print { .table-wrap { overflow: visible !important; } '
                                   '.chart-card, .table-wrap, .info-card { page-break-inside: avoid; } '
                                   'table.data-table { font-size: 10px; } table.data-table th, table.data-table td { padding: 4px; } }</style>')
            report.build_custom()

            self.add_verdict_to_report(report)

            if (self.do_bandsteering or self.do_roaming) and self.robo_coordinates.has_valid_coordinates():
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

            self.add_results_to_report(report)

            if self.dowebgui and self.get_live_view:
                self.add_live_view_images_to_report(report)

            self.add_results_table_to_report(report)

            if self.do_bandsteering:
                self.add_bandsteering_summary_to_report(report)
                self.get_bandsteering_stats(report)
            if self.do_roaming:
                self.get_roaming_stats(report)
            if (self.do_roaming or self.do_bandsteering) and self.cycle_log:
                report.set_table_title("{} Cycle Summary".format("Roaming" if self.do_roaming else "Band Steering"))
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
            # To add charging timestamps of robot in report for a continuous robot run - only when the robot actually charged
            if self.is_continuous_run and len(self.robot_obj.charging_timestamps) != 0:
                report.set_obj_html(_obj_title="Charging Timestamps", _obj="")
                report.build_objective()
                df = pd.DataFrame(self.robot_obj.charging_timestamps,
                                  columns=["charge_dock_arrival_timestamp", "charging_completion_timestamp"])
                df.insert(0, "S.No", range(1, len(df) + 1))
                report.set_table_dataframe(df)
                report.build_table()
            if (self.do_roaming or self.do_bandsteering) and self.per_client_graphs:
                band_categories = ["2.4 GHz", "5 GHz", "6 GHz"]
                band_key_to_index = {'2': 0, '5': 1, '6': 2}
                # Use the client name (username for Android, hostname for laptops) to identify each client in the report instead of the port
                port_to_name = {port: str(entry).split(" ")[-1] for port, entry in zip(self.port_list, self.devices_list)}
                for dev_name, df in self.individual_device_data.items():
                    if df.empty:
                        continue
                    client_name = port_to_name.get(dev_name, dev_name)
                    client_timestamps = pd.to_datetime(df['TIMESTAMP']).dt.strftime("%d/%m %I:%M:%S %p").tolist()
                    client_channel = [int(channel) if pd.notna(channel) and channel > 0 else None
                                      for channel in pd.to_numeric(df['Channel'], errors='coerce')]
                    client_bssid = df['BSSID'].values.tolist()
                    client_rssi = [rssi if pd.notna(rssi) else None
                                   for rssi in pd.to_numeric(df['RSSI'].astype(str).str.replace("dBm", "").str.strip(), errors='coerce')]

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
                        _obj_title=f"Real Time Band - {client_name}",
                        _obj=f"The graph below illustrates the Wi-Fi band {client_name} was connected to "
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
                        _graph_image_name=f"line_graph_band_{dev_name}",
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
                    graph_png = lf_line_graph(
                        _data_set=[client_channel],
                        _xaxis_name="Time",
                        _yaxis_name="WiFi Channel",
                        _xaxis_categories=client_timestamps,
                        _label=["Channel"],
                        _graph_image_name=f"line_graph_channel_{dev_name}",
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
                    graph_png = lf_line_graph(
                        _data_set=[client_rssi],
                        _xaxis_name="Time",
                        _yaxis_name="RSSI (dBm)",
                        _xaxis_categories=client_timestamps,
                        _label=["RSSI"],
                        _graph_image_name=f"line_graph_rssi_{dev_name}",
                    ).build_line_graph()
                    report.set_graph_image(graph_png)
                    report.move_graph_image()
                    report.build_graph()

            if iot_summary:
                self.build_iot_report_section(report, iot_summary)

            self.add_wifi_analysis_to_report(report)
            if background_ping:
                # Add background ping timeline and stats using shared method from lf_interop_ping.py
                background_ping.add_background_ping_to_report(
                    report, csv_file=os.path.join(report.path_date_time, "client_connectivity_ping_statistics.csv"), date_axis=True)

            try:
                dur_sec = int(duration)
                formatted_duration = "{:02d}:{:02d}:{:02d}".format(dur_sec // 3600, (dur_sec % 3600) // 60, dur_sec % 60)
            except (TypeError, ValueError):
                formatted_duration = str(duration)
            file_info = {key: value for key, value in test_setup_info.items() if key.startswith("File")}
            # Test Name comes first; AP Name and Security are only shown when they were given.
            # Without a given SSID, the SSIDs the clients were connected to are shown.
            connected_ssids = sorted(set(self.ssid_list) - {"", "-"})
            config_items = {
                "Test Name": test_setup_info.get("Test Name"),
                "DUT Model": test_setup_info.get("AP Name"),
                "SSID": test_setup_info.get("SSID") or ", ".join(connected_ssids),
                "Security": test_setup_info.get("Security"),
            }
            if self.robot_test:
                # Robot details used to only show in a top-of-report card that continuous runs no longer build;
                # keep them visible here instead.
                config_items["Robot IP"] = test_setup_info.get("Robot IP")
                config_items["Coordinates"] = test_setup_info.get("Coordinates")
                if self.is_continuous_run:
                    config_items["No of Cycles"] = test_setup_info.get("No of Cycles")
                else:
                    config_items["Rotation"] = test_setup_info.get("Rotation")
            config_items = {label: value for label, value in config_items.items() if value}
            config_items.update(file_info)
            config_items["Traffic Direction"] = "Download"
            # Continuous runs (bandsteering/roaming) don't run for a fixed duration - args.duration there is just a
            # placeholder driving the per-tick monitor loop, not the real test length (see No of Cycles/Cycle Summary).
            if not self.is_continuous_run:
                config_items["Traffic Duration (hh:mm:ss)"] = formatted_duration
            report.build_info_card(
                title="Test Configuration",
                items=[{"label": label, "value": str(value)} for label, value in config_items.items()])

            # Device summary card (device type breakdown plus per device table), same as the other modern reports
            report.build_device_summary_card(
                [{"name": name, "platform": platform}
                 for name, platform in zip(self.http_report_data['client_names'], self.http_report_data['device_types'])])
            if self.device_issue_log:
                issues_df = pd.DataFrame(self.device_issue_log)
                issues_df.to_csv(os.path.join(report_path_date_time, "clients_issue.csv"), index=False)
            report.build_footer()
            html_file = report.write_html()
            print("returned file {}".format(html_file))
            print(html_file)
            report.write_pdf(_orientation="Landscape")
            logger.info("Monitoring Duration: %s", self.format_monitoring_duration())
            return

        report.set_obj_html("No of times file Downloads", "The below graph represents number of times a file downloads for each client"
                            ". X- axis shows “No of times file downloads and Y-axis shows "
                            "Client names.")
        report.build_objective()
        graph2 = self.graph_2(dataset2, lis=lis, bands=bands)
        print("graph name {}".format(graph2))
        report.set_graph_image(graph2)
        report.set_csv_filename("Total-url_http")
        report.move_csv_file()
        report.move_graph_image()
        report.build_graph()
        report.set_obj_html("Average time taken to download file ", "The below graph represents average time taken to download for each client  "
                            ".  X- axis shows “Average time taken to download a file ” and Y-axis shows "
                            "Client names.")
        report.build_objective()
        graph = self.generate_graph(dataset=dataset, lis=lis, bands=bands)
        report.set_graph_image(graph)
        report.set_csv_filename("ucg-avg_http")
        report.move_csv_file()
        report.move_graph_image()
        report.build_graph()
        if (self.dowebgui and self.get_live_view):
            self.add_live_view_images_to_report(report)

        # report.set_obj_html("Summary Table Description", "This Table shows you the summary "
        #                     "result of Webpage Download Test as PASS or FAIL criteria. If the average time taken by " +
        #                     str(num_stations) + " clients to access the webpage is less than " + str( threshold_2g) +
        #                     "s it's a PASS criteria for 2.4 ghz clients, If the average time taken by " + "" +
        #                     str( num_stations) + " clients to access the webpage is less than " + str( threshold_5g) +
        #                     "s it's a PASS criteria for 5 ghz clients and If the average time taken by " + str( num_stations) +
        #                     " clients to access the webpage is less than " + str(threshold_both) +
        #                     "s it's a PASS criteria for 2.4 ghz and 5ghz clients")

        # report.build_objective()
        # test_setup1 = pd.DataFrame(summary_table_value)
        # report.set_table_dataframe(test_setup1)
        # report.build_table()

        report.set_obj_html("Download Time Table Description", "This Table will provide you information of the "
                            "minimum, maximum and the average time taken by clients to download a webpage in seconds")

        report.build_objective()
        # Keep channel/mode/ssid/mac index-aligned with self.devices
        self.get_device_port_details()

        x = []
        for fcc in list(result_data.keys()):
            fcc_type = result_data[fcc]["min"]
            # print(fcc_type)
            for i in fcc_type:
                x.append(i)
            # print(x)
        y = []
        for i in x:
            i = i / 1000
            y.append(i)
        z = []
        for i in y:
            i = str(round(i, 1))
            z.append(i)
        # rint(z)
        x1 = []

        for fcc in list(result_data.keys()):
            fcc_type = result_data[fcc]["max"]
            # print(fcc_type)
            for i in fcc_type:
                x1.append(i)
            # print(x1)
        y1 = []
        for i in x1:
            i = i / 1000
            y1.append(i)
        z1 = []
        for i in y1:
            i = str(round(i, 1))
            z1.append(i)
        # print(z1)
        x2 = []

        for fcc in list(result_data.keys()):
            fcc_type = result_data[fcc]["avg"]
            # print(fcc_type)
            for i in fcc_type:
                x2.append(i)
            # print(x2)
        y2 = []
        for i in x2:
            i = i / 1000
            y2.append(i)
        z2 = []
        for i in y2:
            i = str(round(i, 1))
            z2.append(i)

        download_table_value_dup = {
            # "Band": bands,
            "Minimum": z,
            "Maximum": z1,
            "Average": z2
        }

        download_table_value = {
            "Band": bands,
            "Minimum": z,
            "Maximum": z1,
            "Average": z2
        }

        # Get the report path to create the kpi.csv path
        kpi_path = report.path_date_time
        print("kpi_path :{kpi_path}".format(kpi_path=kpi_path))

        kpi_csv = lf_kpi_csv.lf_kpi_csv(
            _kpi_path=kpi_path,
            _kpi_test_rig=test_rig,
            _kpi_test_tag=test_tag,
            _kpi_dut_hw_version=dut_hw_version,
            _kpi_dut_sw_version=dut_sw_version,
            _kpi_dut_model_num=dut_model_num,
            _kpi_dut_serial_num=dut_serial_num,
            _kpi_test_id=test_id)
        kpi_csv.kpi_dict['Units'] = "Mbps"
        for band in range(len(download_table_value["Band"])):
            kpi_csv.kpi_csv_get_dict_update_time()
            kpi_csv.kpi_dict['Graph-Group'] = "Webpage Download {band}".format(
                band=download_table_value['Band'][band])
            kpi_csv.kpi_dict['short-description'] = "Webpage download {band} Minimum".format(
                band=download_table_value['Band'][band])
            kpi_csv.kpi_dict['numeric-score'] = "{min}".format(min=download_table_value['Minimum'][band])
            kpi_csv.kpi_csv_write_dict(kpi_csv.kpi_dict)
            kpi_csv.kpi_dict['short-description'] = "Webpage download {band} Maximum".format(
                band=download_table_value['Band'][band])
            kpi_csv.kpi_dict['numeric-score'] = "{max}".format(max=download_table_value['Maximum'][band])
            kpi_csv.kpi_csv_write_dict(kpi_csv.kpi_dict)
            kpi_csv.kpi_dict['short-description'] = "Webpage download {band} Average".format(
                band=download_table_value['Band'][band])
            kpi_csv.kpi_dict['numeric-score'] = "{avg}".format(avg=download_table_value['Average'][band])
            kpi_csv.kpi_csv_write_dict(kpi_csv.kpi_dict)

        if csv_outfile is not None:
            current_time = time.strftime("%Y-%m-%d-%H-%M-%S", time.localtime())
            csv_outfile = "{}_{}-test_l3_longevity.csv".format(
                csv_outfile, current_time)
            csv_outfile = os.path.join(report.path_date_time, csv_outfile)
            print("csv output file : {}".format(csv_outfile))

        test_setup = pd.DataFrame(download_table_value_dup)
        report.set_table_dataframe(test_setup)
        report.build_table()
        if self.group_name:
            report.set_table_title("Overall Results for Groups")
        else:
            report.set_table_title("Overall Results")
        report.build_table_title()
        if self.client_type == "Real":
            # When pass_fail criteria specified (expected_passfail_value / device_csv_name)
            if self.expected_passfail_value or self.device_csv_name:
                test_input_list, pass_fail_list = self.get_pass_fail_list(dataset2)
            if self.group_name:
                for key, val in self.group_device_map.items():
                    # Generating Dataframe when Groups with their profiles and pass_fail case is specified
                    if self.expected_passfail_value or self.device_csv_name:
                        dataframe = self.generate_dataframe(
                            val,
                            self.devices,
                            self.macid_list,
                            self.channel_list,
                            self.ssid_list,
                            self.mode_list,
                            dataset2,
                            test_input_list,
                            dataset,
                            dataset1,
                            rx_rate,
                            pass_fail_list,
                            self.data["total_err"])
                    # Generating Dataframe for groups when pass_fail case is not specified
                    else:
                        dataframe = self.generate_dataframe(val, self.devices, self.macid_list, self.channel_list, self.ssid_list,
                                                            self.mode_list, dataset2, [], dataset, dataset1, rx_rate, [], self.data["total_err"])

                    if dataframe:
                        report.set_obj_html("", "Group: {}".format(key))
                        report.build_objective()
                        dataframe1 = pd.DataFrame(dataframe)
                        report.set_table_dataframe(dataframe1)
                        report.build_table()
            else:
                dataframe = {
                    " Clients": self.devices,
                    " MAC ": self.macid_list,
                    " Channel": self.channel_list,
                    " SSID ": self.ssid_list,
                    " Mode": self.mode_list,
                    " No of times File downloaded ": dataset2,
                    " Average time taken to Download file (ms)": dataset,
                    " Bytes-rd (Mega Bytes) ": dataset1,
                    "Rx Rate (Mbps)": rx_rate,
                    "Failed url's": self.data["total_err"]
                }
                if self.expected_passfail_value or self.device_csv_name:
                    dataframe[" Expected value of no of times file downloaded"] = test_input_list
                    dataframe["Status"] = pass_fail_list
                dataframe1 = pd.DataFrame(dataframe)
                report.set_table_dataframe(dataframe1)
                report.build_table()
        else:
            dataframe = {
                " Clients": self.devices,
                " MAC ": self.macid_list,
                " Channel": self.channel_list,
                " SSID ": self.ssid_list,
                " Mode": self.mode_list,
                " No of times File downloaded ": dataset2,
                " Average time taken to Download file (ms)": dataset,
                " Bytes-rd (Mega Bytes) ": dataset1

            }
            dataframe1 = pd.DataFrame(dataframe)
            report.set_table_dataframe(dataframe1)
            report.build_table()
        if iot_summary:
            self.build_iot_report_section(report, iot_summary)
        # To add charging timestamps of robot in report for a continuous robot run - only when the robot actually charged
        if self.is_continuous_run and len(self.robot_obj.charging_timestamps) != 0:
            report.set_obj_html(_obj_title="Charging Timestamps",
                                _obj="")
            report.build_objective()
            df = pd.DataFrame(
                self.robot_obj.charging_timestamps,
                columns=[
                    "charge_dock_arrival_timestamp",
                    "charging_completion_timestamp"
                ]
            )
            # Add S.No column
            df.insert(0, "S.No", range(1, len(df) + 1))
            report.set_table_dataframe(df)
            report.build_table()
        if self.device_issue_log:
            issues_df = pd.DataFrame(self.device_issue_log)
            issues_df.to_csv(os.path.join(report_path_date_time, "clients_issue.csv"), index=False)
        report.build_footer()
        html_file = report.write_html()
        print("returned file {}".format(html_file))
        print(html_file)
        report.write_pdf()
        logger.info("Monitoring Duration: %s", self.format_monitoring_duration())

    def copy_reports_to_home_dir(self):
        curr_path = self.result_dir
        home_dir = os.path.expanduser("~")  # it returns the home directory [ base : home/username]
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

    def generate_dataframe(self, groupdevlist: List[str], clients_list: List[str], mac: List[str], channel: List[str], ssid: List[str], mode: List[str], file_download: List[int],
                           test_input: List[int], averagetime: List[float], bytes_read: List[float], rx_rate: List[float], status: List[str], failedurls: List[int]) -> Optional[pd.DataFrame]:
        """
        Creates a separate DataFrame for each group of devices.

        Returns:
            DataFrame: A DataFrame for each device group.
            Returns None if neither device in a group is configured.
        """
        clients = []
        macids = []
        channels = []
        ssids = []
        modes = []
        downloadtimes = []
        input_list = []
        avgtimes = []
        readbytes = []
        statuslist = []
        rxratelist = []
        urls_failed = []
        interop_tab_data = self.local_realm.json_get('/adb/')["devices"]
        for i in range(len(clients_list)):
            for j in groupdevlist:
                if j == clients_list[i].split(" ")[2] and clients_list[i].split(" ")[1] != 'android':
                    clients.append(clients_list[i])
                    macids.append(mac[i])
                    channels.append(channel[i])
                    ssids.append(ssid[i])
                    modes.append(mode[i])
                    downloadtimes.append(file_download[i])
                    avgtimes.append(averagetime[i])
                    readbytes.append(bytes_read[i])
                    rxratelist.append(rx_rate[i])
                    urls_failed.append(failedurls[i])
                    if self.expected_passfail_value or self.device_csv_name:
                        input_list.append(test_input[i])
                        statuslist.append(status[i])
                else:
                    for dev in interop_tab_data:
                        for item in dev.values():
                            if item['user-name'] == clients_list[i].split(' ')[2] and j == item['name'].split('.')[2]:
                                clients.append(clients_list[i])
                                macids.append(mac[i])
                                channels.append(channel[i])
                                ssids.append(ssid[i])
                                modes.append(mode[i])
                                downloadtimes.append(file_download[i])
                                avgtimes.append(averagetime[i])
                                readbytes.append(bytes_read[i])
                                rxratelist.append(rx_rate[i])
                                urls_failed.append(failedurls[i])
                                if self.expected_passfail_value or self.device_csv_name:
                                    input_list.append(test_input[i])
                                    statuslist.append(status[i])
        # Checks if either device in the group is configured
        if len(clients) != 0:
            dataframe = {
                " Clients": clients,
                " MAC ": macids,
                " Channel": channels,
                " SSID ": ssids,
                " Mode": modes,
                " No of times File downloaded ": downloadtimes,
                " Average time taken to Download file (ms)": avgtimes,
                " Bytes-rd (Mega Bytes) ": readbytes,
                "Rx Rate (Mbps)": rxratelist,
                "Failed url's": urls_failed
            }
            if self.expected_passfail_value or self.device_csv_name:
                dataframe[" Expected value of no of times file downloaded"] = input_list
                dataframe[" Status "] = statuslist
            return dataframe
        # if neither device in the group is configured returns 0
        else:
            return None

    # Updates the status in the running.json file while running a test from the Web UI
    def updating_webui_runningjson(self, obj):
        data = {}
        # the running file is gone when the test was deleted on the WebGUI; don't recreate it
        try:
            with open(self.result_dir + "/../../Running_instances/{}_{}_running.json".format(self.host, self.test_name),
                      'r') as file:
                data = json.load(file)
        except (FileNotFoundError, ValueError):
            logger.warning("Running JSON file is missing or unreadable; skipping this status update.")
            return
        for key in obj:
            data[key] = obj[key]
        with open(self.result_dir + "/../../Running_instances/{}_{}_running.json".format(self.host, self.test_name),
                  'w') as file:
            json.dump(data, file, indent=4)

    # Converting the upstream_port to IP address for configuration purposes
    def change_port_to_ip(self, upstream_port):
        if upstream_port.count('.') != 3:
            target_port_list = self.name_to_eid(upstream_port)
            shelf, resource, port, _ = target_port_list
            try:
                target_port_ip = self.local_realm.json_get(f'/port/{shelf}/{resource}/{port}?fields=ip')['interface']['ip']
                upstream_port = target_port_ip
            except Exception:
                logging.warning(f'The upstream port is not an ethernet port. Proceeding with the given upstream_port {upstream_port}.')
            logging.info(f"Upstream port IP {upstream_port}")
        else:
            logging.info(f"Upstream port IP {upstream_port}")

        return upstream_port

    def get_pass_fail_list(self, dataset2):
        # When device csv specified for pass_fail criteria
        if self.expected_passfail_value == '' or self.expected_passfail_value is None:
            res_list = []
            test_input_list = []
            pass_fail_list = []

            interop_tab_data = self.local_realm.json_get('/adb/')["devices"]
            for client in self.devices:
                # Check if the client type (second word in "1.15 android samsungmob") is 'android'
                if client.split(' ')[1] != 'android':
                    res_list.append(client.split(' ')[2])
                else:
                    for dev in interop_tab_data:
                        for item in dev.values():
                            # Extract the username from the client string (e.g., 'samsungmob' from "1.15 android samsungmob")
                            if item['user-name'] == client.split(' ')[2]:
                                res_list.append(item['name'].split('.')[2])
            with open(self.device_csv_name, mode='r') as file:
                reader = csv.DictReader(file)
                rows = list(reader)
            for device in res_list:
                found = False
                for row in rows:
                    if row['DeviceList'] == device and row['HTTP URLcount'].strip() != '':
                        test_input_list.append(row['HTTP URLcount'])
                        found = True
                        break
                # appending default value when not found in csv
                if not found:
                    logger.info(f'Pass/Fail value for device {device} not found in the CSV. Defaulting to a pass threshold of 5 URL counts.')
                    test_input_list.append(5)
            for i in range(len(test_input_list)):
                if int(test_input_list[i]) <= dataset2[i]:
                    pass_fail_list.append('PASS')
                else:
                    pass_fail_list.append('FAIL')
        # When expected pass_fail value specified for pass_fail criteria
        else:
            test_input_list = [self.expected_passfail_value for val in range(len(self.devices))]
            pass_fail_list = []
            for i in range(len(test_input_list)):
                if int(self.expected_passfail_value) <= dataset2[i]:
                    pass_fail_list.append("PASS")
                else:
                    pass_fail_list.append("FAIL")

        return test_input_list, pass_fail_list

    def get_signal_and_link_speed_data(self):
        """
        Retrieves signal strength, rx rate and link speed data for the specified stations from port.

        """
        station_names = self.port_list
        signal_list = []
        link_speed_list = []
        rx_rate_list = []
        channel_list = []
        bssid_list = []
        interfaces_dict = dict()
        try:
            port_data = self.local_realm.json_get('/ports/all/')['interfaces']
        except KeyError:
            logger.error("Error: 'interfaces' key not found in port data")
            exit(1)

        for port in port_data:
            interfaces_dict.update(port)
        for sta in station_names:
            if sta in interfaces_dict:
                if sta in self.missing_device_logged:
                    logger.info("Signal data for device '%s' is available again.", sta)
                    self.missing_device_logged.discard(sta)
                data = interfaces_dict[sta]
                if "dBm" in data['signal']:
                    signal_list.append(data['signal'].split(" ")[0])
                else:
                    signal_list.append(data['signal'])
                link_speed_list.append(data['tx-rate'])
                rx_rate_list.append(data['rx-rate'])
                bssid_list.append(data['ap'])
                channel_value = str(data.get('channel', ''))
                if channel_value in ('', '0', '-1'):
                    channel_list.append('NA')
                else:
                    channel_list.append(data['channel'])
            else:
                if sta not in self.missing_device_logged:
                    logger.warning(
                        "Signal data for device '%s' is unavailable, it may have disconnected. "
                        "Continuing the test with the remaining devices.", sta)
                    self.missing_device_logged.add(sta)
                    self.record_device_issue(sta, "Signal data unavailable (device may have disconnected)",
                                             api_response=list(interfaces_dict.keys()))
                signal_list.append('-')
                link_speed_list.append('-')
                rx_rate_list.append('-')
                bssid_list.append('-')
                channel_list.append('-')
        return signal_list, link_speed_list, rx_rate_list, bssid_list, channel_list

    def monitor_cx(self):
        """
        This function waits for upto 20 iterations to allow all CXs (connections) to be created.

        If some CXs are still not created after 20 iterations, then the CXs related to that device are removed,
        along with their associated client and MAC entries from all relevant lists.
        """
        max_retry = 20
        current_retry = 0
        failed_cx = []
        flag = 0
        idx_list = []
        del_device_list, del_mac_list, del_port_list, del_device_list1 = [], [], [], []
        while current_retry < max_retry:
            failed_cx.clear()
            idx_list.clear()
            del_device_list.clear()
            del_mac_list.clear()
            del_port_list.clear()
            del_device_list1.clear()
            created_cx_list = list(self.http_profile.created_cx.keys())
            for i, created_cxs in enumerate(created_cx_list):
                try:
                    _ = self.local_realm.json_get("layer4/%s/list?fields=%s" %
                                                  (created_cxs, 'status'))['endpoint']['status']
                except Exception:
                    logger.error(f'cx not created for {self.port_list[i]}')
                    failed_cx.append(created_cxs)
                    del_device_list.append(self.device_list[i])
                    del_mac_list.append(self.macid_list[i])
                    del_port_list.append(self.port_list[i])
                    del_device_list1.append(self.devices_list[i])
            if len(failed_cx) == 0:
                flag = 1
                break
            logger.info(f'Try {current_retry} out of 20: Waiting for the cross-connections to be created.')
            time.sleep(2)
            current_retry += 1

        if flag:
            logger.info('cross connections found for all devices')
            return
        for cx in failed_cx:
            del self.http_profile.created_cx[cx]
        for i in range(len(del_port_list)):
            self.port_list.remove(del_port_list[i])
            self.macid_list.remove(del_mac_list[i])
            self.device_list.remove(del_device_list[i])
            self.devices_list.remove(del_device_list1[i])
        if len(self.port_list) == 0:
            logger.error('No cross connections created, aborting test')
            exit(1)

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

                    desired_cols = ["Iteration", "Device", "Current State", "latency (ms)", "Result"]
                    df = df[[c for c in desired_cols if c in df.columns]]

                    report.set_table_dataframe(df)
                    report.build_table()

                report.set_custom_html('<hr>')
                report.build_custom()

    def perform_robo(self, args):
        """
        Controls robot movement through a list of coordinates.
        At each coordinate, optionally performs rotations and runs the test.
        Handles battery charging and user stop conditions safely.
        """

        if self.rotation_list[0] != "":
            self.rotation_enabled = True

        self.robot_obj = RobotClass()
        self.robot_obj.robo_ip = self.robot_ip
        base_dir = os.path.dirname(os.path.dirname(self.result_dir))
        nav_data = os.path.join(base_dir, 'nav_data.json')  # To generate nav_data.json in webgui folder
        self.robot_obj.nav_data_path = nav_data
        self.robot_obj.create_waypointlist()
        self.robot_obj.ip = self.host
        self.robot_obj.testname = self.test_name
        self.robot_obj.runtime_dir = self.result_dir
        self.robot_obj.coordinate_list = self.coordinate_list
        self.robot_obj.time_to_reach = self.duration_to_skip
        self.robot_obj.total_cycles = self.cycles
        test_stopped_by_user = False
        if self.is_continuous_run:
            cycle_coords = self.robot_obj.get_coordinates_list()
            if (len(cycle_coords) == 0):
                logger.info("Coordinate list is empty test execution is stopped")
                return
            self.robot_obj.do_bandsteering = True
            self.start()
            if args.client_type == 'Real' and self.background_ping is None:
                self.background_ping = lf_interop_ping.Ping(host=args.mgr, port=args.mgr_port, target=args.bg_ping_target or args.upstream_port,
                                                            interval=args.bg_ping_interval, sta_list=[], real=True, virtual=False, duration=0)
                if not self.background_ping.start_background_ping(self.port_list):
                    self.background_ping = None
            curr_cycle = 1
            cycle_start_time = datetime.now()
            cycle_just_closed = False
            logger.info("Starting cycle {} of {}".format(curr_cycle, self.cycles))
            for coordinate in cycle_coords:
                cycle_just_closed = False
                if test_stopped_by_user or self.all_devices_stopped:
                    break
                # Check for battery status before moving to next coordinate
                if_paused, test_stopped_by_user, test_status = self.robot_obj.wait_for_battery(monitor_function=lambda: self.monitor_for_runtime_csv(self.duration))
                # If test is stopped by user during battery wait
                if test_stopped_by_user or self.all_devices_stopped:
                    break
                robo_moved, abort, test_status = self.robot_obj.move_to_coordinate(coordinate, monitor_function=lambda: self.monitor_for_runtime_csv(self.duration))
                # If robot failed to reach the coordinate
                if abort:
                    break
                if self.all_devices_stopped:
                    if self.do_roaming:
                        logger.warning("Roaming test stopped because no devices recovered within 40 seconds.")
                    elif self.do_bandsteering:
                        logger.warning("Band-steering test stopped because no devices recovered within 40 seconds.")
                    else:
                        logger.warning("Robot HTTP test with continuous measurement stopped because no devices recovered within 40 seconds.")
                    break
                if robo_moved:
                    logger.info("Reached the coordinate {}".format(coordinate))
                if coordinate == self.coordinate_list[0]:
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
            if curr_cycle <= int(self.cycles) and not cycle_just_closed:
                self.cycle_log.append((curr_cycle, cycle_start_time, datetime.now()))
            self.stop()
            return
        for coordinate in range(len(self.coordinate_list)):
            # Check for battery status before moving to next coordinate
            if test_stopped_by_user or self.all_devices_stopped:
                if self.all_devices_stopped:
                    logger.warning("Robot test stopped because no devices recovered within 40 seconds.")
                break
            if_paused, test_stopped_by_user = self.robot_obj.wait_for_battery()
            # If test is stopped by user during battery wait
            if test_stopped_by_user:
                break
            robo_moved, abort = self.robot_obj.move_to_coordinate(self.coordinate_list[coordinate])
            # If robot failed to reach the coordinate
            if abort:
                break
            # If robot reached the coordinate
            if robo_moved:
                self.current_coordinate = self.coordinate_list[coordinate]
                if args.client_type == 'Real' and self.background_ping is None:
                    self.background_ping = lf_interop_ping.Ping(host=args.mgr, port=args.mgr_port, target=args.bg_ping_target or args.upstream_port,
                                                                interval=args.bg_ping_interval, sta_list=[], real=True, virtual=False, duration=0)
                    if not self.background_ping.start_background_ping(self.port_list):
                        self.background_ping = None
                # if no rotation mode
                if not self.rotation_enabled:
                    # Start the test
                    self.start()
                    test_stopped_by_user = self.monitor_for_runtime_csv(self.duration)
                    self.stop()
                    self.update_stop_status_robot()

                # if rotation mode
                else:
                    for angle in range(len(self.rotation_list)):
                        # Check for battery status before rotating to next angle
                        is_paused, test_stopped_by_user = self.robot_obj.wait_for_battery()
                        if test_stopped_by_user or self.all_devices_stopped:
                            break
                        robo_rotated = self.robot_obj.rotate_angle(self.rotation_list[angle])
                        if robo_rotated:
                            self.current_angle = self.rotation_list[angle]
                            self.start()
                            test_stopped_by_user = self.monitor_for_runtime_csv(self.duration)
                            self.stop()
                            self.update_stop_status_robot()
                        # If test is stopped by user
                        if test_stopped_by_user or self.all_devices_stopped:
                            break

    def build_graphs_and_table(self, coord="", rotation="", report="", lis=None, bands=None):
        """
        Builds graphs and summary table for a given coordinate and rotation.
        Parameters
        coord : str, optional
            Coordinate name for the current robot position.
        rotation : str or int, optional
            Rotation angle for the current robot orientation.
        report : object
            Report builder instance used to add headings, graphs, CSV files,
            and tables to the report.
        lis : list, optional
            List of client labels or identifiers used for graph axis labeling
            and data alignment.
        bands : list, optional
            List of bands used for graph
            labeling.
        """
        rotation_suffix = f"_{rotation}" if rotation else ""
        coord_label = f"<h2>Coordinate: {coord}</h2>"
        if self.rotation_enabled:
            coord_label = f"<h2>Coordinate: {coord}{', Rotation: ' + str(rotation) if rotation else ''}</h2>"
        report.set_custom_html(coord_label)
        report.build_custom()

        report.set_obj_html("No of times file Downloads", "The below graph represents number of times a file downloads for each client"
                            ". X- axis shows “No of times file downloads and Y-axis shows "
                            "Client names.")
        report.build_objective()

        robot_data = self.robot_data.get(coord, {})
        if self.rotation_enabled:
            robot_data = robot_data.get(rotation, {})

        graph_name = f"Total-url_http_{coord}{rotation_suffix}"
        graph2 = self.graph_2(robot_data['url_data'], lis=lis, bands=bands, graph_name=graph_name)
        report.set_graph_image(graph2)
        report.set_csv_filename(graph_name + ".csv")
        report.move_csv_file()
        report.move_graph_image()
        report.build_graph()

        report.set_obj_html("Average time taken to download file ", "The below graph represents average time taken to download for each client  "
                            ".  X- axis shows “Average time taken to download a file ” and Y-axis shows "
                            "Client names.")
        report.build_objective()
        graph_name = f"ucg-avg_http_{coord}{rotation_suffix}"
        graph = self.generate_graph(dataset=robot_data['uc_avg'], lis=lis, bands=bands, graph_image_name=graph_name)
        report.set_graph_image(graph)
        report.set_csv_filename(graph_name + ".csv")
        report.move_csv_file()
        report.move_graph_image()
        report.build_graph()

        report.set_table_title("Overall Results")
        report.build_table_title()

        dataframe = {
            " Clients": self.devices,
            " MAC ": robot_data['MAC'],
            " Channel": robot_data['Channel'],
            " SSID ": robot_data['SSID'],
            " Mode": robot_data['Mode'],
            " No of times File downloaded ": robot_data['url_data'],
            " Average time taken to Download file (ms)": robot_data['uc_avg'],
            " Bytes-rd (Mega Bytes) ": robot_data['bytes_rd'],
            "Rx Rate (Mbps)": robot_data['rx rate (1m)'],
            "Failed url's": robot_data["total_err"]
        }
        dataframe1 = pd.DataFrame(dataframe)
        report.set_table_dataframe(dataframe1)
        report.build_table()


def validate_args(args):
    if args.expected_passfail_value and args.device_csv_name:
        logger.error("Specify either --expected_passfail_value or --device_csv_name")
        exit(1)
    if args.group_name:
        selected_groups = args.group_name.split(',')
    else:
        selected_groups = []
    if args.profile_name:
        selected_profiles = args.profile_name.split(',')
    else:
        selected_profiles = []

    if len(selected_groups) != len(selected_profiles):
        logger.error("Number of groups should match number of profiles")
        exit(1)
    elif args.group_name and args.profile_name and args.file_name and args.device_list != []:
        logger.error("Either --group_name or --device_list should be entered not both")
        exit(1)
    elif args.ssid and args.profile_name:
        logger.error("Either --ssid or --profile_name should be given")
        exit(1)
    elif args.file_name and (args.group_name is None or args.profile_name is None):
        logger.error("Please enter the correct set of arguments for configuration")
        exit(1)
    if args.client_type == 'Real' and args.config and args.group_name is None:
        if args.ssid and args.security and args.security.lower() == 'open' and (args.passwd is None or args.passwd == ''):
            args.passwd = '[BLANK]'
        if args.ssid is None or args.passwd is None or args.passwd == '':
            logger.error('For configuration need to Specify --ssid , --passwd (Optional for "open" type security) , --security')
            exit(1)
        elif args.ssid and args.passwd == '[BLANK]' and args.security and args.security.lower() != 'open':
            logger.error('Please provide valid --passwd and --security configuration')
            exit(1)
        elif args.ssid and args.passwd:
            if args.security is None:
                logger.error('Security must be provided when --ssid and --password specified')
                exit(1)
            elif args.ssid and args.passwd == '[BLANK]' and args.security and args.security.lower() != 'open':
                logger.error('Please provide valid passwd and security configuration')
                exit(1)
            elif args.security.lower() == 'open' and args.passwd != '[BLANK]':
                logger.error("For a open type security there will be no password or the password should be left blank (i.e., set to '' or [BLANK]).")
                exit(1)


def with_iot_params_in_table(base: dict, iot_summary) -> dict:
    """
    Append IoT params into the existing Throughput Input Parameters table.
    Adds: IoT Test name, IoT Iterations, IoT Delay (s), IoT Increment.
    Accepts dict or JSON string.
    """
    print("function called with iot params-----")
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
        out["IoT Test name"] = ti.get("Testname", "")
        out["IoT Device List"] = ti.get("Device List", "")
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
    # TODO: set up logger
    # logger_config = lf_logger_config.lf_logger_config()
    parser = argparse.ArgumentParser(
        prog="lf_webpage.py",
        formatter_class=argparse.RawTextHelpFormatter,
        description='''
    NAME: lf_webpage.py

    PURPOSE:
    lf_webpage.py will verify that N clients are connected on a specified band and can download
    some amount of file data from the HTTP server while measuring the time taken by clients to download the file and number of
    times the file is downloaded.

    EXAMPLE-1:
    Command Line Interface to run download scenario for Real clients
    python3 lf_webpage.py --ap_name "Cisco" --mgr 192.168.200.165 --ssid Cisco-5g --security wpa2 --passwd sharedsecret
    --upstream_port eth1 --duration 10m --bands 5G --client_type Real --file_size 2MB

    EXAMPLE-2:
    Command Line Interface to run download scenario on 5GHz band for Virtual clients
    python3 lf_webpage.py --ap_name "Cisco" --mgr 192.168.200.165 --fiveg_ssid Cisco-5g --fiveg_security wpa2 --fiveg_passwd sharedsecret
    --fiveg_radio wiphy0 --upstream_port eth1 --duration 1h --bands 5G --client_type Virtual --file_size 2MB --num_stations 3

    EXAMPLE-3:
    Command Line Interface to run download scenario on 2.4GHz band for Virtual clients
    python3 lf_webpage.py --ap_name "Cisco" --mgr 192.168.200.165 --twog_ssid Cisco-2g --twog_security wpa2 --twog_passwd sharedsecret
    --twog_radio wiphy0 --upstream_port eth1 --duration 1h --bands 2.4G --client_type Virtual --file_size 2MB --num_stations 3

    EXAMPLE-4:
    Command Line Interface to run download scenario on 6GHz band for Virtual clients
    python3 lf_webpage.py --ap_name "Cisco" --mgr 192.168.200.165 --sixg_ssid Cisco-6g --sixg_security wpa3 --sixg_passwd sharedsecret
    --sixg_radio wiphy0 --upstream_port eth1 --duration 1h --bands 6G --client_type Virtual --file_size 2MB --num_stations 3

    EXAMPLE-5:
    Command Line Interface to run the download or upload HTTP urls from a file using Virtual clients on 5GHz band
    Note: The file should contain the the URLs in following mentioned formate
            formate : "dl https://google.com /dev/null"

    EXAMPLE-6:
    Command Line Interface to run download scenario for Real clients with device list
    python3 lf_webpage.py --ap_name "Cisco" --mgr 192.168.214.219 --fiveg_ssid Cisco-5g --fiveg_security wpa2 --fiveg_passwd sharedsecret  --upstream_port eth1
    --duration 1m --bands 5G --client_type Real --file_size 2MB --device_list 1.12,1.22

    EXAMPLE-7:
    Command Line Interface to run download scenario for Real clients with Robot with only coordinates
    python3 lf_webpage.py --ap_name "Netgear" --mgr 192.168.204.78 --ssid NETGEAR_2G_wpa2 --security wpa2 --passwd Password@123
    --upstream_port eth1 --duration 10m --bands 5G --client_type Real --file_size 2MB --robot_ip 192.168.204.101 --coordinate 3,4 --robot_test

    EXAMPLE-8:
    Command Line Interface to run download scenario for Real clients with Robot with coordinates and rotations
    python3 lf_webpage.py --ap_name "Netgear" --mgr 192.168.204.78 --ssid NETGEAR_2G_wpa2 --security wpa2 --passwd Password@123
    --upstream_port eth1 --duration 10m --bands 5G --client_type Real --file_size 2MB --robot_ip 192.168.204.101 --coordinate 3,4 --rotation 30,45 --robot_test

    EXAMPLE-9:
    Command Line Interface to run download scenario with desired resources at desired points with roaming using robo
    python3 lf_webpage.py --mgr 192.168.207.78 --upstream_port eth1 --duration 1m --bands 5G --client_type Real --file_size 2MB
    --robot_ip 192.168.204.144 --coordinate root,node1,node2 --robot_test --do_roaming --cycles 2
    --bssids '{"root":{"2g":"94:A6:7E:74:26:11","5g":"94:A6:7E:74:26:12"},"node1":{"2g":"94:A6:7E:74:26:21","5g":"94:A6:7E:74:26:22"},"node2":{"2g":"94:A6:7E:74:26:31"}}'

    EXAMPLE-10:
    Command Line Interface to run download scenario with roaming using robo and per-client graphs
    python3 lf_webpage.py --mgr 192.168.207.78 --upstream_port eth1 --duration 1m --bands 5G --client_type Real --file_size 2MB
    --robot_ip 192.168.204.144 --coordinate root,node1,node2 --robot_test --do_roaming --cycles 2 --per_client_graphs
    --bssids '{"root":{"2g":"94:A6:7E:74:26:11","5g":"94:A6:7E:74:26:12"},"node1":{"2g":"94:A6:7E:74:26:21","5g":"94:A6:7E:74:26:22"},"node2":{"2g":"94:A6:7E:74:26:31"}}'

    EXAMPLE-11:
    Command Line Interface to run download scenario with roaming using robo, embedding robot markers on a floor-plan image via --robo_coordinates_json
    python3 -u lf_webpage.py --fiveg_passwd "sharedsecret" --file_size 5MB --mgr 192.168.207.75 --duration 1M --client_type Real --bands 5G
    --upstream_port 1.eth1 --sixg_radio wiphy1 --result_dir /home/lanforge/local/interop-webGUI/results/http_tes23 --dowebgui True
    --web_ui_device_list 1.65 --test_name http_tes23 --robot_test --coordinate 1,2,3 --robot_ip 192.168.204.74 --do_roaming --cycles 1
    --bssids '{"root":{"2g":"8C:90:2D:26:15:66","5g":"8C:90:2D:26:15:67"},"node1":{"2g":"8C:90:2D:26:16:26","5g":"8C:90:2D:26:16:27"}}'
    --duration_to_skip 60 --per_client_graphs
    --robo_coordinates_json '{"floors": {"f1": {"real_devices": {}, "robo_coordinates": {
    "1": {"x": 1156.73, "y": 277.04, "os_type": null, "device_selected": "true"},
    "2": {"x": 1302.60, "y": 490.09, "os_type": null, "device_selected": "true"},
    "3": {"x": 813.66, "y": 417.96, "os_type": null, "device_selected": "true"}},
    "ap": {}, "lanforge": {}, "image_details": {"bg_img": "floor_plan_small_cs.png", "width": 1720, "height": 1030}}},
    "background_image_details": {"bg_img": "floor_plan_small_cs.png", "width": 1720, "height": 1030}}'

    Verified CLI:
    python3 lf_webpage.py --ap_name "Netgear1234" --mgr 192.168.200.38 --fiveg_ssid NETGEAR_5G --fiveg_security wpa2
    --fiveg_passwd Password@123 --fiveg_radio 1.1.wiphy1 --upstream_port 1.1.eth2 --duration 1m --bands 5G
    --client_type Virtual --num_stations 5 --get_url_from_file --file_path /home/lanforge/Desktop/dummy.txt

    SCRIPT_CLASSIFICATION : Test

    SCRIPT_CATEGORIES:   Performance,  Functional,  Report Generation

    NOTES:
    1.Please enter the duration in s,m,h (seconds or minutes or hours).Eg: 30s,5m,48h.
    2.After passing cli, a list will be displayed on terminal which contains available resources to run test.
    The following sentence will be displayed
    Enter the desired resources to run the test:
    Please enter the port numbers seperated by commas ','.
    Example:
    Enter the desired resources to run the test:1.10,1.11,1.12,1.13,1.202,1.203,1.303

    STATUS : Functional

    VERIFIED_ON:
    26-JULY-2024,
    GUI Version:  5.4.8
    Kernel Version: 6.2.16+

    LICENSE :
    Copyright (C) 2020-2026 Candela Technologies Inc
    Free to distribute and modify. LANforge systems must be licensed.

    INCLUDE_IN_README: False

        ''')
    required = parser.add_argument_group('Required arguments to run lf_webpage.py')
    optional = parser.add_argument_group('Optional arguments to run lf_webpage.py')

    required.add_argument('--mgr', help='hostname for where LANforge GUI is running', default='localhost')
    required.add_argument('--mgr_port', help='port LANforge GUI HTTP service is running on', default=8080)
    required.add_argument('--upstream_port', help='non-station port that generates traffic: eg: eth1', default='eth2')
    optional.add_argument('--num_stations', type=int, help='number of stations to create for virtual clients', default=0)
    optional.add_argument('--twog_radio', help='specify radio for 2.4G clients', default='wiphy3')
    optional.add_argument('--fiveg_radio', help='specify radio for 5 GHz client', default='wiphy0')
    optional.add_argument('--sixg_radio', help='Specify radio for 6GHz client', default='wiphy2')
    optional.add_argument('--twog_security', help='WiFi Security protocol: {open|wep|wpa2|wpa3} for 2.4G clients')
    optional.add_argument('--twog_ssid', help='WiFi SSID for script object to associate for 2.4G clients')
    optional.add_argument('--twog_passwd', help='WiFi passphrase/password/key for 2.4G clients')
    optional.add_argument('--fiveg_security', help='WiFi Security protocol: {open|wep|wpa2|wpa3} for 5G clients')
    optional.add_argument('--fiveg_ssid', help='WiFi SSID for script object to associate for 5G clients')
    optional.add_argument('--fiveg_passwd', help='WiFi passphrase/password/key for 5G clients')
    optional.add_argument('--sixg_security', help='WiFi Security protocol: {open|wep|wpa2|wpa3} for 2.4G clients')
    optional.add_argument('--sixg_ssid', help='WiFi SSID for script object to associate for 2.4G clients')
    optional.add_argument('--sixg_passwd', help='WiFi passphrase/password/key for 2.4G clients')
    optional.add_argument('--target_per_ten', help='number of request per 10 minutes', default=100)
    required.add_argument('--file_size', type=str, help='specify the size of file you want to download', default='5MB')
    required.add_argument('--bands', nargs="+", help='specify which band testing you want to run eg 5G, 2.4G, 6G',
                          default=["5G", "2.4G", "6G"])
    required.add_argument('--duration', help='Please enter the duration in s,m,h (seconds or minutes or hours).Eg: 30s,5m,48h')
    required.add_argument('--client_type', help='Enter the type of client. Example:"Real","Virtual"')
    optional.add_argument('--threshold_5g', help="Enter the threshold value for 5G Pass/Fail criteria", default="60")
    optional.add_argument('--threshold_2g', help="Enter the threshold value for 2.4G Pass/Fail criteria", default="90")
    optional.add_argument('--threshold_both', help="Enter the threshold value for Both Pass/Fail criteria", default="50")
    required.add_argument('--ap_name', help="specify the ap model ", default=None)
    optional.add_argument('--lf_username', help="Enter the lanforge user name. Example : 'lanforge' ", default="lanforge")
    optional.add_argument('--lf_password', help="Enter the lanforge password. Example : 'lanforge' ", default="lanforge")
    optional.add_argument('--ssh_port', type=int, help="specify the ssh port eg 22", default=22)
    optional.add_argument("--test_rig", default="", help="test rig for kpi.csv, testbed that the tests are run on")
    optional.add_argument("--test_tag", default="",
                          help="test tag for kpi.csv,  test specific information to differentiate the test")
    optional.add_argument("--dut_hw_version", default="",
                          help="dut hw version for kpi.csv, hardware version of the device under test")
    optional.add_argument("--dut_sw_version", default="",
                          help="dut sw version for kpi.csv, software version of the device under test")
    optional.add_argument("--dut_model_num", default="",
                          help="dut model for kpi.csv,  model number / name of the device under test")
    optional.add_argument("--dut_serial_num", default="",
                          help="dut serial for kpi.csv, serial number / serial number of the device under test")
    optional.add_argument("--test_priority", default="", help="dut model for kpi.csv,  test-priority is arbitrary number")
    optional.add_argument("--test_id", default="lf_webpage", help="test-id for kpi.csv,  script or test name")
    optional.add_argument('--csv_outfile', help="--csv_outfile <Output file for csv data>", default="")
    # ARGS for webGUI
    required.add_argument('--dowebgui', help="If true will execute script for webgui", default=False)  # FOR WEBGUI
    optional.add_argument('--result_dir',
                          help='Specify the result dir to store the runtime logs <Do not use in CLI, --used by webui>',
                          default='')
    optional.add_argument('--web_ui_device_list', '--device_list',
                          help='Enter the devices on which the test should be run <Do not use in CLI,--used by webui>', dest='device_list',
                          default=[])
    optional.add_argument('--test_name',
                          help='Specify test name to store the runtime csv results <Do not use in CLI, --used by webui>',
                          default=None)
    optional.add_argument('--get_url_from_file', help='Specify to enable the get url from file flag for cx',
                          action='store_true')
    optional.add_argument('--file_path', help='Specify the path of the file, which has the URLs to download'
                                              ' or upload the URLs', default=None)
    optional.add_argument('--help_summary', action="store_true", help='Show summary of what this script does')
    # Arguments for Configurations and pass_fail criteria (Applicable for real cleints)
    optional.add_argument('--ssid', help='WiFi SSID for script object to associate for Real clients')
    optional.add_argument('--passwd', type=str, nargs='?', const='', help="Specify password for ssid provided")
    optional.add_argument('--security', help='Specify the security')
    optional.add_argument('--file_name', type=str, help='Specify the file name containing group details. Example:file1')
    optional.add_argument('--group_name', type=str, help='Specify the groups name that contains a list of devices. Example: group1,group2')
    optional.add_argument('--profile_name', type=str, help='Specify the profile name to apply configurations to the devices.')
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
    optional.add_argument("--expected_passfail_value", help="Specify the expected number of urls", default=None)
    optional.add_argument("--device_csv_name", type=str, help='Specify the csv name to store expected url values', default=None)
    optional.add_argument("--wait_time", type=int, help='Specify the maximum time to wait for Configuration', default=60)
    optional.add_argument("--config", action="store_true", help="Specify for configuring the devices")

    optional.add_argument('--wifi_analysis', '--wifi-analysis',
                          dest='wifi_analysis',
                          action='store_true',
                          help='Analyze real-client wifi-msgs (connects/disconnects/scans/association rejections) for the '
                               'duration of the test and include the results in the report')
    background_ping = parser.add_argument_group('Background ping')
    background_ping.add_argument('--enable_bg_ping', '--bg_ping',
                                 dest='enable_bg_ping',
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

    optional.add_argument('--get_live_view', help="If true will heatmap will be generated from testhouse automation WebGui ", action='store_true')
    optional.add_argument('--total_floors', help="Total floors from testhouse automation WebGui ", default="0")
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
    # Arguments for Robot Automation
    optional.add_argument("--robot_test", help='to trigger robot test', action='store_true')
    optional.add_argument('--robot_ip', type=str, default='', help='hostname for where Robot server is running')
    optional.add_argument('--coordinate', type=str, default='', help="The coordinate contains list of coordinates to be ")
    optional.add_argument('--rotation', type=str, default='', help="The set of angles to rotate at a particular point")
    optional.add_argument('--do_bandsteering', help='Enable bandsteering', action='store_true')
    optional.add_argument('--do_roaming', help='Enable roaming (always a continuous robot run). --bssids must then be a JSON string mapping each node '
                                               'to its band BSSIDs, e.g. \'{"root":{"2g":"AA:BB:CC:DD:EE:11","5g":"AA:BB:CC:DD:EE:22"},'
                                               '"node1":{"2g":"AA:BB:CC:DD:EE:33"}}\'', action='store_true')
    optional.add_argument('--per_client_graphs', action='store_true',
                          help='Add per-client Band/WiFi Channel/RSSI graphs during bandsteering/roaming runs. Off by default.')
    optional.add_argument('--measurement_mode', choices=['per_point', 'continuous'], default='per_point',
                          help="Robot measurement mode: 'per_point' runs the test at each point (and angle), "
                               "'continuous' keeps the test running while the robot moves through the points --cycles times "
                               "(--duration is not used and defaults to 1m)")
    optional.add_argument('--cycles', type=int, default=1, help='No of times the robot goes through the points in a continuous or band steering run')
    optional.add_argument('--bssids', type=str, default='', help='Comma separated list of BSSIDs to be used for the test. '
                                                                 'With --do_roaming, a JSON string of {node: {band: bssid}} instead - see --do_roaming help')
    optional.add_argument("--duration_to_skip", type=int, help='Specify the maximum time in seconds to skip a point if there is an obstacle', default=60)
    optional.add_argument('--robo_coordinates_json', default=None,
                          help='Path to a JSON file (or an inline JSON string) with floor/robot-coordinate data, used to draw robot '
                               'markers on the floor-plan image in the report. Only used when --do_bandsteering or --do_roaming is also set.')

    help_summary = '''\
lf_webpage.py will verify that N clients are connected on a specified band and can download
some amount of file data from the HTTP server while measuring the time taken by clients to download the file and number of
times the file is downloaded.
'''
    args = parser.parse_args()
    if args.help_summary:
        print(help_summary)
        exit(0)

    args.bands.sort()

    # Error checking to prevent case issues
    for band in range(len(args.bands)):
        args.bands[band] = args.bands[band].upper()
        if args.bands[band] == "BOTH":
            args.bands[band] = "Both"

    # Error checking for non-existent bands
    valid_bands = ['2.4G', '5G', '6G', 'Both']
    for band in args.bands:
        if band not in valid_bands:
            raise ValueError("Invalid band '%s' used in bands argument!" % band)

    # Check for Both being used independently
    if len(args.bands) > 1 and "Both" in args.bands:
        raise ValueError("'Both' test type must be used independently!")
    if args.iot_test:
        iot_ip = args.iot_ip
        iot_port = args.iot_port
        iot_iterations = args.iot_iterations
        iot_delay = args.iot_delay
        iot_device_list = args.iot_device_list
        iot_testname = args.iot_testname
        iot_increment = args.iot_increment

    validate_args(args)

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

    # Continuous robot run lasts until the robot finishes its laps, so --duration is optional there (default 1m)
    if not args.duration and (args.do_bandsteering or args.do_roaming or (args.robot_test and args.measurement_mode == "continuous")):
        args.duration = "1m"
    if args.duration.endswith('s') or args.duration.endswith('S'):
        args.duration = int(args.duration[0:-1])
    elif args.duration.endswith('m') or args.duration.endswith('M'):
        args.duration = int(args.duration[0:-1]) * 60
    elif args.duration.endswith('h') or args.duration.endswith('H'):
        args.duration = int(args.duration[0:-1]) * 60 * 60
    elif args.duration.endswith(''):
        args.duration = int(args.duration)

    list6G, list6G_bytes, list6G_speed, list6G_urltimes = [], [], [], []
    list5G, list5G_bytes, list5G_speed, list5G_urltimes = [], [], [], []
    list2G, list2G_bytes, list2G_speed, list2G_urltimes = [], [], [], []
    Both, Both_bytes, Both_speed, Both_urltimes = [], [], [], []
    listReal, listReal_bytes, listReal_speed, listReal_urltimes = [], [], [], []  # For real devices (not band specific)
    dict_keys = []
    dict_keys.extend(args.bands)
    # print(dict_keys)
    final_dict = dict.fromkeys(dict_keys)
    # print(final_dict)
    dict1_keys = ['dl_time', 'min', 'max', 'avg', 'bytes_rd', 'speed', 'url_times']
    for i in final_dict:
        final_dict[i] = dict.fromkeys(dict1_keys)
    print(final_dict)
    min6 = []
    min5 = []
    min2 = []
    min_both = []
    max6 = []
    max5 = []
    max2 = []
    max_both = []
    avg6 = []
    avg2 = []
    avg5 = []
    avg_both = []
    port_list, device_list, macid_list = [], [], []
    background_ping = None
    # the ping and wifi connectivity results are only reported for real clients, when enabled from the cli
    background_ping_requested = args.client_type == 'Real' and args.enable_bg_ping
    wifi_analysis_requested = args.client_type == 'Real' and args.wifi_analysis
    wifi_analysis_obj = None
    for bands in args.bands:
        # For real devices while ensuring no blocker for Virtual devices
        if args.client_type == 'Real':
            ssid = args.ssid
            passwd = args.passwd
            security = args.security
        elif bands == "2.4G":
            security = [args.twog_security]
            ssid = [args.twog_ssid]
            passwd = [args.twog_passwd]
        elif bands == "5G":
            security = [args.fiveg_security]
            ssid = [args.fiveg_ssid]
            passwd = [args.fiveg_passwd]
        elif bands == "6G":
            security = [args.sixg_security]
            ssid = [args.sixg_ssid]
            passwd = [args.sixg_passwd]
        elif bands == "Both":
            security = [args.twog_security, args.fiveg_security]
            ssid = [args.twog_ssid, args.fiveg_ssid]
            passwd = [args.twog_passwd, args.fiveg_passwd]
        http = HttpDownload(lfclient_host=args.mgr, lfclient_port=args.mgr_port,
                            upstream=args.upstream_port, num_sta=args.num_stations,
                            security=security, ap_name=args.ap_name,
                            ssid=ssid, password=passwd,
                            target_per_ten=args.target_per_ten,
                            file_size=args.file_size, bands=bands,
                            twog_radio=args.twog_radio,
                            fiveg_radio=args.fiveg_radio,
                            sixg_radio=args.sixg_radio,
                            client_type=args.client_type,
                            lf_username=args.lf_username, lf_password=args.lf_password,
                            result_dir=args.result_dir,  # FOR WEBGUI
                            dowebgui=args.dowebgui,  # FOR WEBGUI
                            device_list=args.device_list,
                            test_name=args.test_name,  # FOR WEBGUI
                            get_url_from_file=args.get_url_from_file,
                            file_path=args.file_path,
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
                            expected_passfail_value=args.expected_passfail_value,
                            device_csv_name=args.device_csv_name,
                            wait_time=args.wait_time,
                            config=args.config,
                            get_live_view=args.get_live_view,
                            total_floors=args.total_floors,
                            # Robot test parameters
                            robot_test=args.robot_test,
                            robot_ip=args.robot_ip,
                            coordinate=args.coordinate,
                            rotation=args.rotation,
                            duration=args.duration,
                            do_bandsteering=args.do_bandsteering,
                            do_roaming=args.do_roaming,
                            cycles=args.cycles,
                            bssids=args.bssids,
                            roaming_bssids=roaming_bssids,
                            duration_to_skip=args.duration_to_skip,
                            measurement_mode=args.measurement_mode,
                            robo_coordinates_json=robo_coordinates_json,
                            per_client_graphs=args.per_client_graphs
                            )
        if args.client_type == "Real":
            if not isinstance(args.device_list, list):
                http.device_list = http.filter_iOS_devices(args.device_list)
                if len(http.device_list) == 0:
                    logger.info("There are no devices available")
                    exit(1)
            port_list, device_list, macid_list, configuration = http.get_real_client_list()
            if args.dowebgui and args.group_name:
                if len(device_list) == 0:
                    logger.info("No device is available to run the test")
                    obj = {
                        "status": "Stopped",
                        "configuration_status": "configured"
                    }
                    http.updating_webui_runningjson(obj)
                    return
                else:
                    obj = {
                        "configured_devices": device_list,
                        "configuration_status": "configured"
                    }
                    http.updating_webui_runningjson(obj)
            args.num_stations = len(port_list)
        if not args.get_url_from_file:
            http.file_create(ssh_port=args.ssh_port)
        else:
            if args.file_path is None:
                print("WARNING: Please Specify the path of the file, if you select the --get_url_from_file")
                exit(0)
        http.set_values()
        http.precleanup()
        if args.iot_test:
            if args.iot_iterations > 1:
                thread = threading.Thread(target=trigger_iot, args=(iot_ip, iot_port, iot_iterations, iot_delay, iot_device_list, iot_testname, iot_increment))
                thread.start()
            else:
                total_secs = int(args.duration)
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
        http.build()
        if args.client_type == 'Real':
            http.monitor_cx()
            logger.info(f'Test started on the devices : {http.port_list}')
            # the ping and the wifi analysis cover every band of the test, so they are only started once
            if background_ping_requested and not args.robot_test:
                background_ping_requested = False
                background_ping = lf_interop_ping.Ping(host=args.mgr, port=args.mgr_port, target=args.bg_ping_target or args.upstream_port,
                                                       interval=args.bg_ping_interval, sta_list=[], real=True, virtual=False, duration=0)
                if not background_ping.start_background_ping(http.port_list):
                    background_ping = None
            http.background_ping = background_ping
            if wifi_analysis_requested:
                wifi_analysis_requested = False
                try:
                    # ClientAnalysis needs resource IDs like '1.10'
                    resource_ids = list(dict.fromkeys(".".join(name.split(".")[:2]) for name in http.port_list))
                    wifi_analysis_obj = ClientAnalysis(host=args.mgr, port=args.mgr_port, device_list=resource_ids, debug=http.debug)
                    # start_monitoring() exits if no device is found
                    if wifi_analysis_obj.setup_device_entries():
                        wifi_analysis_obj.start_monitoring()
                    else:
                        logger.warning("None of the wifi connectivity analysis devices resolved to a device LANforge knows about")
                        wifi_analysis_obj = None
                except (Exception, SystemExit) as error:
                    logger.warning("Wifi connectivity analysis could not be started: %s", error)
                    wifi_analysis_obj = None
        test_time = datetime.now()
        # Solution For Leap Year conflict changed it to %Y
        test_time = test_time.strftime("%Y %d %H:%M:%S")
        print("Test started at ", test_time)

        if args.robot_test:
            # To perform robot test
            http.perform_robo(args)
            # The robot could not reach any coordinate, so nothing was measured and there is no report to build
            if not hasattr(http, 'data'):
                logger.error("No data was collected because the robot could not reach any coordinate; ending the test.")
                # tell the WebGUI the robot run is over (Test_status Aborted in nav_data.json)
                http.robot_obj.update_nav_data_for_all_cxs_stopped()
                http.postcleanup()
                exit(1)
        else:
            http.start()
            if args.dowebgui:
                # FOR WEBGUI, -This fumction is called to fetch the runtime data from layer-4
                http.monitor_for_runtime_csv(args.duration)
            elif args.client_type == 'Real':
                # To fetch runtime csv during runtime
                http.monitor_for_runtime_csv(args.duration)
            else:
                time.sleep(args.duration)
            http.stop()
        # taking http.data, which got updated in the monitor_for_runtime_csv method
        if args.client_type == 'Real':
            uc_avg_val = http.data['uc_avg']
            url_times = http.data['url_data']
            rx_bytes_val = http.data['bytes_rd']
            rx_rate_val = list(http.data['rx rate (1m)'])
        else:
            # One call for all fields so each holds one value per CX
            report_data = http.get_report_data()
            uc_avg_val = report_data['uc-avg']
            url_times = report_data['total-urls']
            rx_bytes_val = report_data['bytes-rd']
            rx_rate_val = report_data['rx rate']
        if args.dowebgui:
            http.data_for_webui["url_data"] = url_times  # storing the layer-4 url data at the end of test
        if args.client_type == 'Real':  # for real clients
            listReal.extend(uc_avg_val)
            listReal_bytes.extend(rx_bytes_val)
            listReal_speed.extend(rx_rate_val)
            listReal_urltimes.extend(url_times)
            logger.info("%s %s %s", listReal, listReal_bytes, listReal_speed)
            final_dict[bands]['dl_time'] = listReal
            min2.append(min(listReal))
            final_dict[bands]['min'] = min2
            max2.append(max(listReal))
            final_dict[bands]['max'] = max2
            avg2.append((sum(listReal) / args.num_stations))
            final_dict[bands]['avg'] = avg2
            final_dict[bands]['bytes_rd'] = listReal_bytes
            final_dict[bands]['speed'] = listReal_speed
            final_dict[bands]['url_times'] = listReal_urltimes
        else:
            if bands == "5G":
                list5G.extend(uc_avg_val)
                list5G_bytes.extend(rx_bytes_val)
                list5G_speed.extend(rx_rate_val)
                list5G_urltimes.extend(url_times)
                logger.info("%s %s %s %s", list5G, list5G_bytes, list5G_speed, list5G_urltimes)
                final_dict['5G']['dl_time'] = list5G
                min5.append(min(list5G))
                final_dict['5G']['min'] = min5
                max5.append(max(list5G))
                final_dict['5G']['max'] = max5
                avg5.append((sum(list5G) / args.num_stations))
                final_dict['5G']['avg'] = avg5
                final_dict['5G']['bytes_rd'] = list5G_bytes
                final_dict['5G']['speed'] = list5G_speed
                final_dict['5G']['url_times'] = list5G_urltimes
            elif bands == "6G":
                list6G.extend(uc_avg_val)
                list6G_bytes.extend(rx_bytes_val)
                list6G_speed.extend(rx_rate_val)
                list6G_urltimes.extend(url_times)
                final_dict['6G']['dl_time'] = list6G
                min6.append(min(list6G))
                final_dict['6G']['min'] = min6
                max6.append(max(list6G))
                final_dict['6G']['max'] = max6
                avg6.append((sum(list6G) / args.num_stations))
                final_dict['6G']['avg'] = avg6
                final_dict['6G']['bytes_rd'] = list6G_bytes
                final_dict['6G']['speed'] = list6G_speed
                final_dict['6G']['url_times'] = list6G_urltimes
            elif bands == "2.4G":
                list2G.extend(uc_avg_val)
                list2G_bytes.extend(rx_bytes_val)
                list2G_speed.extend(rx_rate_val)
                list2G_urltimes.extend(url_times)
                logger.info("%s %s %s", list2G, list2G_bytes, list2G_speed)
                final_dict['2.4G']['dl_time'] = list2G
                min2.append(min(list2G))
                final_dict['2.4G']['min'] = min2
                max2.append(max(list2G))
                final_dict['2.4G']['max'] = max2
                avg2.append((sum(list2G) / args.num_stations))
                final_dict['2.4G']['avg'] = avg2
                final_dict['2.4G']['bytes_rd'] = list2G_bytes
                final_dict['2.4G']['speed'] = list2G_speed
                final_dict['2.4G']['url_times'] = list2G_urltimes
            elif bands == "Both":
                Both.extend(uc_avg_val)
                Both_bytes.extend(rx_bytes_val)
                Both_speed.extend(rx_rate_val)
                Both_urltimes.extend(url_times)
                final_dict['Both']['dl_time'] = Both
                min_both.append(min(Both))
                final_dict['Both']['min'] = min_both
                max_both.append(max(Both))
                final_dict['Both']['max'] = max_both
                avg_both.append((sum(Both) / args.num_stations))
                final_dict['Both']['avg'] = avg_both
                final_dict['Both']['bytes_rd'] = Both_bytes
                final_dict['Both']['speed'] = Both_speed
                final_dict['Both']['url_times'] = Both_urltimes

    result_data = final_dict
    print("result", result_data)
    print("Test Finished")
    test_end = datetime.now()
    test_end = test_end.strftime("%Y %d %H:%M:%S")
    print("Test ended at ", test_end)
    s1 = test_time
    s2 = test_end  # for example
    FMT = '%Y %d %H:%M:%S'
    test_duration = datetime.strptime(s2, FMT) - datetime.strptime(s1, FMT)

    info_ssid = []
    info_security = []
    # For real clients
    if args.client_type == 'Real':
        info_ssid.append(args.ssid)
        info_security.append(args.security)
    else:
        for band in args.bands:
            if band == "2.4G":
                info_ssid.append(args.twog_ssid)
                info_security.append(args.twog_security)
            elif band == "5G":
                info_ssid.append(args.fiveg_ssid)
                info_security.append(args.fiveg_security)
            elif band == "6G":
                info_ssid.append(args.sixg_ssid)
                info_security.append(args.sixg_security)
            elif band == "Both":
                info_ssid.append(args.fiveg_ssid)
                info_security.append(args.fiveg_security)
                info_ssid.append(args.twog_ssid)
                info_security.append(args.twog_security)

    print("total test duration ", test_duration)
    date = str(datetime.now()).split(",")[0].replace(" ", "-").split(".")[0]
    duration = args.duration
    if int(duration) < 60:
        duration = str(duration) + "s"
    elif int(duration == 60) or (int(duration) > 60 and int(duration) < 3600):
        duration = str(duration / 60) + "m"
    else:
        if int(duration == 3600) or (int(duration) > 3600):
            duration = str(duration / 3600) + "h"

    if args.client_type == "Real":
        android_devices, windows_devices, linux_devices, mac_devices = 0, 0, 0, 0
        all_devices_names = []
        device_type = []
        total_devices = ""
        for i in http.devices_list:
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

        # Build total_devices string based on counts
        if android_devices > 0:
            total_devices += f" Android({android_devices})"
        if windows_devices > 0:
            total_devices += f" Windows({windows_devices})"
        if linux_devices > 0:
            total_devices += f" Linux({linux_devices})"
        if mac_devices > 0:
            total_devices += f" Mac({mac_devices})"
        if args.group_name:
            group_names = ', '.join(configuration.keys())
            profile_names = ', '.join(configuration.values())
            configmap = "Groups:" + group_names + " -> Profiles:" + profile_names
            test_setup_info = {
                "AP Name": args.ap_name,
                "Configuration": configmap,
                "Configured Devices": ", ".join(all_devices_names),
                "No of Devices": "Total" + f"({len(all_devices_names)})" + total_devices,
                "Traffic Direction": "Download",
                "Traffic Duration ": duration
            }
        else:
            test_setup_info = {
                "AP Name": args.ap_name,
                "SSID": ssid,
                "Device List": ", ".join(all_devices_names),
                "Security": security,
                "No of Devices": "Total" + f"({len(all_devices_names)})" + total_devices,
                "Traffic Direction": "Download",
                "Traffic Duration ": duration
            }
    else:
        test_setup_info = {
            "AP Name": args.ap_name,
            "SSID": ssid,
            "Security": security,
            "No of Devices": args.num_stations,
            "Traffic Direction": "Download",
            "Traffic Duration ": duration
        }
    test_input_infor = {
        "LANforge ip": args.mgr,
        "Bands": args.bands,
        "Upstream": args.upstream_port,
        "Stations": args.num_stations,
        "SSID": ','.join(filter(None, info_ssid)) if info_ssid else "",
        "Security": ', '.join(filter(None, info_security)) if info_security else "",
        "Duration": args.duration,
        "Contact": "support@candelatech.com"
    }
    if not args.file_path:
        test_setup_info["File size"] = args.file_size
        test_setup_info["File location"] = "/usr/local/lanforge/nginx/html"
        test_input_infor["File size"] = args.file_size
    else:
        test_setup_info["File location (URLs from the File)"] = args.file_path
    if args.client_type == "Real":
        test_setup_info["failed_cx's"] = http.failed_cx if http.failed_cx else "NONE"
    # dataset = http.download_time_in_sec(result_data=result_data)
    rx_rate = []
    for i in result_data:
        dataset = result_data[i]['dl_time']
        dataset2 = result_data[i]['url_times']
        bytes_rd = result_data[i]['bytes_rd']
        rx_rate = result_data[i]['speed']
    dataset1 = [round(x / 1000000, 4) for x in bytes_rd]
    rx_rate = [round(x / 1000000, 4) for x in rx_rate]  # converting bps to mbps

    lis = []
    if bands == "Both":
        for i in range(1, args.num_stations * 2 + 1):
            lis.append(i)
    else:
        for i in range(1, args.num_stations + 1):
            lis.append(i)

    # dataset2 = http.speed_in_Mbps(result_data=result_data)

    # data = http.summary_calculation(
        # result_data=result_data,
        # bands=args.bands,
        # threshold_5g=args.threshold_5g,
        # threshold_2g=args.threshold_2g,
        # threshold_both=args.threshold_both)
    # summary_table_value = {
        # "": args.bands,
        # "PASS/FAIL": data
    # }
    iot_summary = None
    if args.iot_test and args.iot_testname:
        base = os.path.join("results", args.iot_testname)
        p = os.path.join(base, "iot_summary.json")
        if os.path.exists(p):
            with open(p) as f:
                iot_summary = json.load(f)
    if args.dowebgui:
        http.data_for_webui["status"] = ["STOPPED"] * len(http.devices_list)
        http.data_for_webui['rx rate (1m)'] = http.data['rx rate (1m)']
        http.data_for_webui['total_err'] = http.data['total_err']
        http.data_for_webui["start_time"] = http.data["start_time"]
        http.data_for_webui["end_time"] = http.data["end_time"]
        http.data_for_webui["remaining_time"] = http.data["remaining_time"]
        df1 = pd.DataFrame(http.data_for_webui)
        df1.to_csv('{}/http_datavalues.csv'.format(http.result_dir), index=False)

    if http.background_ping:
        http.background_ping.stop_background_ping()
    if wifi_analysis_obj:
        if wifi_analysis_obj._monitor_file_name:
            http.wifi_analysis_log = os.path.join("Wifi_Messages", wifi_analysis_obj._monitor_file_name)
        try:
            http.wifi_analysis_stats = wifi_analysis_obj.stop_monitoring()
        except (Exception, SystemExit) as error:
            logger.warning("Wifi connectivity analysis results could not be collected: %s", error)

    http.generate_report(date, num_stations=args.num_stations,
                         duration=args.duration, test_setup_info=test_setup_info, dataset=dataset, lis=lis,
                         bands=args.bands, threshold_2g=args.threshold_2g, threshold_5g=args.threshold_5g,
                         threshold_both=args.threshold_both, dataset2=dataset2, dataset1=dataset1,
                         # summary_table_value=summary_table_value,
                         result_data=result_data, rx_rate=rx_rate,
                         test_rig=args.test_rig, test_tag=args.test_tag, dut_hw_version=args.dut_hw_version,
                         dut_sw_version=args.dut_sw_version, dut_model_num=args.dut_model_num,
                         dut_serial_num=args.dut_serial_num, test_id=args.test_id,
                         test_input_infor=test_input_infor, csv_outfile=args.csv_outfile, iot_summary=iot_summary)
    if http.background_ping:
        http.background_ping.cleanup()
    http.postcleanup()
    # FOR WEBGUI, filling csv at the end to get the last terminal logs
    if args.dowebgui:
        http.copy_reports_to_home_dir()


if __name__ == '__main__':
    main()
