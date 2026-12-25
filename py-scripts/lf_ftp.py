#!/usr/bin/env python3
"""
NAME: lf_ftp.py

PURPOSE:
lf_ftp.py will verify that N clients are connected on a specified band and can simultaneously download/upload
some amount of file data from the FTP server while measuring the time taken by clients to download/upload the file.

EXAMPLE-1:
Command Line Interface to run download scenario for Real clients
python3 lf_ftp.py --ssid Netgear-5g --passwd sharedsecret --file_sizes 10MB --mgr 192.168.200.165 --traffic_duration 1m
--security wpa2 --directions Download --clients_type Real --ap_name Netgear --bands 5G --upstream_port eth1

EXAMPLE-2:
Command Line Interface to run upload scenario on 6GHz band for Virtual clients
python3 lf_ftp.py --ssid Netgear-6g --passwd sharedsecret --file_sizes 10MB --mgr 192.168.200.165 --traffic_duration 1m
--security wpa3 --fiveg_radio wiphy2 --directions Upload --clients_type Virtual --ap_name Netgear --bands 6G --num_stations 2
--upstream_port eth1

EXAMPLE-3:
Command Line Interface to run download scenario on 5GHz band for Virtual clients
python3 lf_ftp.py --ssid Netgear-5g --passwd sharedsecret --file_sizes 10MB --mgr 192.168.200.165 --traffic_duration 1m
--security wpa2 --fiveg_radio wiphy2 --directions Download --clients_type Virtual --ap_name Netgear --bands 5G --num_stations 2
--upstream_port eth1

EXAMPLE-4:
Command Line Interface to run upload scenario for Real clients
python3 lf_ftp.py --ssid Netgear-2g --passwd sharedsecret --file_sizes 10MB --mgr 192.168.200.165 --traffic_duration 1m
--security wpa2 --directions Download --clients_type Real --ap_name Netgear --bands 2.4G --upstream_port eth1

EXAMPLE-5:
Command Line Interface to run upload scenario on 2.4GHz band for Virtual clients
python3 lf_ftp.py --ssid Netgear-2g --passwd sharedsecret --file_sizes 10MB --mgr 192.168.200.165 --traffic_duration 1m
--security wpa2 --twog_radio wiphy1 --directions Upload --clients_type Virtual --ap_name Netgear --bands 2.4G --num_stations 2
--upstream_port eth1

EXAMPLE-6:
Command Line Interface to run download scenario for Real clients with device list
python3 lf_ftp.py --ssid Netgear-2g --passwd sharedsecret --file_sizes 10MB --mgr 192.168.214.219 --traffic_duration 1m --security wpa2
--directions Download --clients_type Real --ap_name Netgear --bands 2.4G --upstream_port eth1 --device_list 1.12,1.22

EXAMPLE-7:
Command Line Interface to run download scenario by setting the same expected Pass/Fail value for all devices
python3 lf_ftp.py --file_sizes 1MB --mgr 192.168.213.218 --traffic_duration 1m  --directions Download --clients_type Real  --bands 5G
 --upstream_port eth1 --expected_passfail_value 4

EXAMPLE-8:
Command Line Interface to run download scenario by setting device specific Pass/Fail values in the csv file
python3 lf_ftp.py --file_sizes 1MB --mgr 192.168.204.74 --traffic_duration 1m  --directions Download --clients_type Real  --bands 5G
 --upstream_port eth1 --device_csv_name device.csv

EXAMPLE-9:
Command Line Interface to run download scenario by Configuring Real Devices with SSID, Password, and Security
python3 lf_ftp.py --file_sizes 1MB --mgr 192.168.213.218 --traffic_duration 1m  --directions Download --clients_type Real  --bands 5G
 --upstream_port eth1 --ssid NETGEAR_5G --passwd Password@123 --security wpa2 --config

EXAMPLE-10:
Command Line Interface to run download scenario by setting the same expected Pass/Fail value for all devices with configuration
python3 lf_ftp.py --file_sizes 1MB --mgr 192.168.213.218 --traffic_duration 1m  --directions Download --clients_type Real  --bands 5G
 --upstream_port eth1 --ssid NETGEAR_2G --passwd Password@123 --security wpa2 --expected_passfail_value 4 --config

EXAMPLE-11:
Command Line Interface to run download scenario by setting device specific Pass/Fail values in the csv file without configuration
python3 lf_ftp.py --file_sizes 1MB --mgr 192.168.213.218 --traffic_duration 1m  --directions Download --clients_type Real  --bands 5G
 --upstream_port eth1 --ssid NETGEAR_2G --passwd Password@123 --security wpa2 --device_csv_name device.csv

EXAMPLE-12:
Command Line Interface to run download scenario by Configuring Devices in Groups with Specific Profiles
python3 lf_ftp.py --file_sizes 1MB --mgr 192.168.213.218  --traffic_duration 1m  --directions Download --clients_type Real  --bands 5G
 --upstream_port eth1 --file_name g219 --group_name grp1 --profile_name Open3

EXAMPLE-13:
Command Line Interface to run download scenario by Configuring Devices in Groups with Specific Profiles and expected Pass/Fail values
python3 lf_ftp.py --file_sizes 1MB --mgr 192.168.213.218 --traffic_duration 1m  --directions Download --clients_type Real  --bands 5G
 --upstream_port eth1 --file_name g219 --group_name grp1 --profile_name Open3 --expected_passfail_value 3 --wait_time 30

EXAMPLE-14:
Command Line Interface to run the Test along with IOT without device list
python3 lf_ftp.py --ssid Netgear-5g --passwd sharedsecret --file_sizes 10MB --mgr 192.168.207.78 --traffic_duration 1m --security wpa2
 --directions Download --clients_type Real --ap_name Netgear --bands 5G --upstream_port eth1 --iot_test --iot_testname "IotTest"

EXAMPLE-15:
Command Line Interface to run the Test along with IOT with device list
python3 lf_ftp.py --ssid Netgear-5g --passwd sharedsecret --file_sizes 10MB --mgr 192.168.207.78 --traffic_duration 1m --security wpa2
 --directions Download --clients_type Real --ap_name Netgear --bands 5G --upstream_port eth1 --iot_test --iot_testname "IotTest" --iot_device_list "switch.smart_plug_1_socket_1"

EXAMPLE-16:
Command Line Interface to run download scenario for Real clients with only coordinates
python3 lf_ftp.py --ssid Netgear-5g --passwd sharedsecret --file_sizes 10MB --mgr 192.168.207.78 --traffic_duration 1m
--security wpa2 --directions Download --clients_type Real --ap_name Netgear --bands 5G --upstream_port eth1 --robot_test --robot_ip 192.168.204.101 --coordinate 3,4

EXAMPLE-17:
Command Line Interface to run download scenario for Real clients with coordinates and rotations
python3 lf_ftp.py --ssid Netgear-5g --passwd sharedsecret --file_sizes 10MB --mgr 192.168.207.78 --traffic_duration 1m
--security wpa2 --directions Download --clients_type Real --ap_name Netgear --bands 5G --upstream_port eth1 --robot_test --robot_ip 192.168.204.101 --coordinate 3,4 --rotation 30,45

EXAMPLE-18:
Command Line Interface to run bandsteering using robo with coordinates and cycles download scenario for Real clients
python3 lf_ftp.py --ssid Netgear-5g --passwd sharedsecret --file_sizes 10MB --mgr 192.168.207.78 --traffic_duration 1m
--security wpa2 --directions Download --clients_type Real --ap_name Netgear --bands 5G --upstream_port eth1 --robot_test --robot_ip 192.168.204.101
--coordinate 3,4 --do_bandsteering --cycles 1 --bssids 04:f0:21:94:dc:46

EXAMPLE-19:
Command Line Interface to run download scenario for already connected Real clients while the Robot moves through the coordinates
(continuous measurement, no band steering)
python3 lf_ftp.py --ssid Netgear-5g --security wpa2 --file_sizes 10MB --mgr 192.168.207.78 --directions Download --clients_type Real
--ap_name Netgear --bands 5G --upstream_port eth1 --device_list 1.12 --robot_test --robot_ip 192.168.204.101 --coordinate 3,4
--measurement_mode continuous --cycles 2

EXAMPLE-20:
Command Line Interface to run FTP download scenario for Real clients with wifi analysis
python3 lf_ftp.py --mgr 192.168.220.125 --upstream_port eth2 --clients_type Real --directions Download --bands 5G --file_sizes 10MB --traffic_duration 2m --wifi_analysis

EXAMPLE-21:
Command Line Interface to run FTP download scenario for Real clients with background ping and wifi analysis
python3 lf_ftp.py --mgr 192.168.220.125 --upstream_port eth2 --clients_type Real --directions Download --bands 5G --file_sizes 10MB --traffic_duration 2m --enable_bg_ping --wifi_analysis

SCRIPT_CLASSIFICATION : Test

SCRIPT_CATEGORIES:   Performance,  Functional,  Report Generation

NOTES:
After passing cli, a list will be displayed on terminal which contains available resources to run test.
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
import sys
import importlib
import paramiko
import argparse
from datetime import datetime, timedelta
import time
import os
import requests
import json
import base64
import matplotlib.patches as mpatches
import pandas as pd
import logging
import shutil
from report_v2.lf_report_v2 import lf_report
from report_v2.lf_graph_v2 import lf_bar_graph, lf_bar_graph_horizontal
from lf_wifi_msgs import ClientAnalysis
from typing import List, Optional
import asyncio
import csv
import traceback
import threading
from collections import OrderedDict, Counter
from lf_base_robo import RobotClass

if sys.version_info[0] != 3:
    print("This script requires Python 3")
    exit(1)


sys.path.append(os.path.join(os.path.abspath(__file__ + "../../../")))
# lf_interop_ping (background ping) imports its py-json modules by their bare names, which it only resolves when run from py-scripts
sys.path.append(os.path.join(os.path.abspath(__file__ + "../../../"), 'py-json'))

LFUtils = importlib.import_module("py-json.LANforge.LFUtils")
lfcli_base = importlib.import_module("py-json.LANforge.lfcli_base")
LFCliBase = lfcli_base.LFCliBase
realm = importlib.import_module("py-json.realm")
Realm = realm.Realm
# Importing DeviceConfig to apply device configurations for ADB devices and laptops
DeviceConfig = importlib.import_module("py-scripts.DeviceConfig")
lf_kpi_csv = importlib.import_module("py-scripts.lf_kpi_csv")
# Background ping on the real clients (--enable_bg_ping)
lf_interop_ping = importlib.import_module("py-scripts.lf_interop_ping")
logger = logging.getLogger(__name__)
lf_logger_config = importlib.import_module("py-scripts.lf_logger_config")

iot_scripts_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../local/interop-webGUI/IoT/scripts/"))
if os.path.exists(iot_scripts_path):
    sys.path.insert(0, iot_scripts_path)
    from test_automation import Automation  # noqa: E402


class FtpTest(LFCliBase):
    def __init__(self, lfclient_host="localhost", lfclient_port=8080, sta_prefix="sta", start_id=0, num_sta=0, radio="",
                 dut_ssid=None, dut_security=None, dut_passwd=None, file_size=None, band=None, twog_radio=None,
                 file_name=None,
                 profile_name=None, group_name=None,
                 sixg_radio=None, fiveg_radio=None, upstream="eth1", _debug_on=False, _exit_on_error=False, _exit_on_fail=False, ap_name="",
                 direction=None, duration=None, traffic_duration=None, ssh_port=None, kpi_csv=None, kpi_results=None,
                 lf_username="lanforge", lf_password="lanforge", clients_type="Virtual", dowebgui=False, device_list=None, test_name=None, result_dir=None,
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
                 wait_time=60,
                 pk_passwd=None,
                 pac_file=None,
                 expected_passfail_val=None,
                 get_live_view=False,
                 total_floors=0,
                 config=False,
                 csv_name=None,
                 robot_test=False,
                 robot_ip=None,
                 coordinate=None,
                 rotation=None,
                 do_bandsteering=False,
                 cycles=None,
                 bssids=None,
                 duration_to_skip=None,
                 measurement_mode="per_point"
                 ):
        super().__init__(lfclient_host, lfclient_port, _debug=_debug_on, _exit_on_fail=_exit_on_fail)

        if not device_list:
            device_list = []

        logger.info("Test is about to start")
        self.ssid_list = []
        self.host = lfclient_host
        self.port = lfclient_port
        # self.radio = radio
        self.profile_name = profile_name
        self.file_name = file_name
        self.group_name = group_name
        self.ap_name = ap_name
        self.result_dir = result_dir
        self.test_name = test_name
        self.upstream = upstream
        self.sta_prefix = sta_prefix
        self.sta_start_id = start_id
        self.num_sta = num_sta
        self.ssid = dut_ssid
        self.security = dut_security
        self.password = dut_passwd
        self.requests_per_ten = 600
        self.band = band
        self.lf_username = lf_username
        self.lf_password = lf_password
        self.kpi_csv = kpi_csv
        self.kpi_results = kpi_results
        self.file_size = file_size
        self.direction = direction
        self.twog_radio = twog_radio
        self.fiveg_radio = fiveg_radio
        self.sixg_radio = sixg_radio
        self.duration = duration
        self.dowebgui = dowebgui
        self.device_list = device_list
        self.traffic_duration = traffic_duration
        self.ssh_port = ssh_port
        self.local_realm = realm.Realm(lfclient_host=self.host, lfclient_port=self.port)
        self.station_profile = self.local_realm.new_station_profile()
        self.cx_profile = self.local_realm.new_http_profile()
        self.port_util = realm.PortUtils(self.local_realm)
        self.cx_profile.requests_per_ten = self.requests_per_ten
        self.clients_type = clients_type
        self.real_client_list = []
        self.working_resources_list = []
        self.hw_list = []
        self.windows_list = []
        self.windows_eid_list = []
        self.windows_ports = []
        self.mac_list = []
        self.linux_list = []
        self.android_list = []
        self.eid_list = []
        self.devices_available = []
        self.user_list = []
        self.input_devices_list = []
        self.mac_id1_list = []
        self.mac_id_list = []
        self.real_client_list1 = []
        self.uc_avg = []
        self.failed_cx = []
        self.tracking_map = {}
        self.device_issue_log = []
        self.actual_monitoring_duration_seconds = 0
        self.missing_cx_logged = set()
        self.missing_device_logged = set()
        self.cx_status_log = {}
        self.monitoring_start_time = None
        self.all_devices_stopped = False
        self.bandsteering_start_time = None
        self.uc_min = []
        self.uc_max = []
        self.url_data = []
        self.bytes_rd = []
        self.rx_rate = []
        self.total_err = []
        self.status_list = []
        self.channel_list = []
        self.mode_list = []
        self.cx_list = []
        self.rssi_list = []
        self.tx_rate = []
        self.individual_device_data = {}
        self.bssid_list = []
        self.port_rx_rate = []
        self.individual_device_csv_names = []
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
        self.expected_passfail_val = expected_passfail_val
        self.csv_name = csv_name
        self.wait_time = wait_time
        self.config = config
        self.group_device_map = {}
        self.pass_fail_list = []
        self.test_input_list = []
        self.api_url = 'http://{}:{}'.format(self.host, self.port)
        self.get_live_view = get_live_view
        self.total_floors = total_floors
        # Robot related variables
        self.robot_test = robot_test
        self.robot_ip = robot_ip
        self.coordinate = coordinate
        self.rotation = rotation
        self.rotation_enabled = False
        if self.robot_test:
            self.coordinate_list = coordinate.split(',')
            self.rotation_list = rotation.split(',')
        self.current_coordinate = ""
        self.current_angle = ""
        self.robot_data = {}
        self.robot_obj = {}
        self.rx_rate_val = []
        self.max_bytes_rd = []
        self.bssids = bssids.split(",") if bssids else []
        self.duration_to_skip = duration_to_skip
        self.do_bandsteering = do_bandsteering
        # measurement mode: 'per_point' runs traffic at each point, 'continuous' keeps it running while the robot moves.
        # Band steering always moves continuously; do_bandsteering only adds the BSSID tracking report.
        self.is_continuous_run = do_bandsteering or (robot_test and measurement_mode == "continuous")
        self.cycles = cycles
        # Background ping (lf_interop_ping.Ping) and Wi-Fi connectivity analysis (ClientAnalysis), both opt-in and set from main()
        self.background_ping = None
        self.wifi_analysis = None
        self.wifi_analysis_stats = {}
        self.wifi_analysis_log = None
        self.wifi_analysis_monitoring = False
        self.wifi_analysis_start_time = None
        logger.info("Test is Initialized")

    def query_realclients(self):
        config_devices = {}
        obj = DeviceConfig.DeviceConfig(lanforge_ip=self.host, file_name=self.file_name, wait_time=self.wait_time)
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
        # Case 1: Group name, file name, and profile name are provided, but device list is empty
        if self.group_name and self.file_name and self.device_list == [] and self.profile_name:
            selected_groups = self.group_name.split(',')
            selected_profiles = self.profile_name.split(',')
            for i in range(len(selected_groups)):
                config_devices[selected_groups[i]] = selected_profiles[i]
            obj.initiate_group()
            self.group_device_map = obj.get_groups_devices(data=selected_groups, groupdevmap=True)
            # Configure devices in the selected group with the selected profile
            self.device_list = asyncio.run(obj.connectivity(config_devices, upstream=upstream))
        # Case 2: Device list is already provided
        elif self.device_list != []:
            all_devices = obj.get_all_devices()
            # self.device_list can be a string like "dev1,dev2" or a list; convert to list if it's a string
            if isinstance(self.device_list, str):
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
            # If config is false, the test will exclude all inactive devices
            if self.config:
                # If config is True, attempt to bring up all devices in the list and perform tests on those that become active
                # Configure devices entered by the user with the provided SSID, Password and Security
                self.device_list = asyncio.run(obj.connectivity(device_list=self.device_list, wifi_config=config_dict))
        response = self.json_get("/resource/all")
        for key, value in response.items():
            if key == "resources":
                for element in value:
                    for _, b in element.items():
                        self.hw_list.append(b['hw version'])
        for hw_version in self.hw_list:
            if "Win" in hw_version:
                self.windows_list.append(hw_version)
            elif "Linux" in hw_version:
                self.linux_list.append(hw_version)
            elif "Apple" in hw_version:
                self.mac_list.append(hw_version)
            else:
                if hw_version != "":
                    self.android_list.append(hw_version)
        port_eid_list, same_eid_list, original_port_list = [], [], []
        response = self.json_get("/resource/all")
        for key, value in response.items():
            if key == "resources":
                for element in value:
                    for _, b in element.items():
                        if b['phantom'] is False:
                            self.working_resources_list.append(b["hw version"])
                            if "Win" in b['hw version']:
                                self.eid_list.append(b['eid'])
                                self.windows_list.append(b['hw version'])
                                self.windows_eid_list.append(b['eid'])
                                # self.hostname_list.append(b['eid']+ " " +b['hostname'])
                                self.devices_available.append(b['eid'] + " " + 'Win' + " " + b['hostname'])
                            elif "Linux" in b['hw version']:
                                if ('ct' not in b['hostname']):
                                    if ('lf' not in b['hostname']):
                                        self.eid_list.append(b['eid'])
                                        self.linux_list.append(b['hw version'])
                                        # self.hostname_list.append(b['eid']+ " " +b['hostname'])
                                        self.devices_available.append(b['eid'] + " " + 'Lin' + " " + b['hostname'])
                            elif 'Apple' in b['hw version'] and (b['app-id'] != '') and (b['app-id'] != '0' or b['kernel'] == ''):
                                continue
                            elif "Apple" in b['hw version']:
                                self.eid_list.append(b['eid'])
                                self.mac_list.append(b['hw version'])
                                # self.hostname_list.append(b['eid']+ " " +b['hostname'])
                                self.devices_available.append(b['eid'] + " " + 'Mac' + " " + b['hostname'])
                            else:
                                self.eid_list.append(b['eid'])
                                self.android_list.append(b['hw version'])
                                # self.username_list.append(b['eid']+ " " +b['user'])
                                self.devices_available.append(b['eid'] + " " + 'android' + " " + b['user'])
        # print("hostname list :",self.hostname_list)
        # print("username list :", self.username_list)
        # print("Available resources in resource tab :", self.devices_available)
        # print("eid_list : ",self.eid_list)
        # All the available resources are fetched from resource mgr tab ----

        response_port = self.json_get("/port/all")
        # print(response_port)
        for interface in response_port['interfaces']:
            for port, port_data in interface.items():
                if 'p2p0' not in port:
                    if (not port_data['phantom'] and not port_data['down'] and port_data['parent dev'] == "wiphy0"):
                        for id in self.eid_list:
                            if (id + '.' in port):
                                original_port_list.append(port)
                                port_eid_list.append(str(LFUtils.name_to_eid(port)[0]) + '.' + str(LFUtils.name_to_eid(port)[1]))
                                self.mac_id1_list.append(str(LFUtils.name_to_eid(port)[0]) + '.' + str(LFUtils.name_to_eid(port)[1]) + ' ' + port_data['mac'])
        # print("port eid list",port_eid_list)
        for i in range(len(self.eid_list)):
            for j in range(len(port_eid_list)):
                if self.eid_list[i] == port_eid_list[j]:
                    same_eid_list.append(self.eid_list[i])
        same_eid_list = [_eid + ' ' for _eid in same_eid_list]
        # print("same eid list",same_eid_list)
        # print("mac_id list",self.mac_id_list)
        # All the available ports from port manager are fetched from port manager tab ---

        for eid in same_eid_list:
            for device in self.devices_available:
                if eid in device:
                    print(eid + ' ' + device)
                    self.user_list.append(device)
        logger.info("AVAILABLE DEVICES TO RUN TEST: %s", self.user_list)
        logging.info(self.user_list)
        # Case 4: Config is False, no device list is provided, and no group is selected
        if not self.config and len(self.device_list) == 0 and self.group_name is None:
            logger.info("AVAILABLE DEVICES TO RUN TEST : {}".format(self.user_list))
            # Prompt the user to manually input devices for running the test
            self.device_list = input("Enter the desired resources to run the test:").split(',')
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
                    logging.warning(device + " is not available to run test")

            if len(available_list) > 0:

                logging.info("Test is initiated on devices: %s", available_list)
                devices_list = ','.join(available_list)
            else:
                devices_list = ""
                logging.warning("Test can not be initiated on any selected devices hence aborting the test")
                df1 = pd.DataFrame({
                    "client": self.client_list,
                    "url_data": 0,
                    "bytes_rd": 0,
                    "uc_min": 0,
                    "uc_max": 0,
                    "uc_avg": 0,
                    'status': 'Stopped'
                }
                )
                df1.to_csv('{}/ftp_datavalues.csv'.format(self.result_dir), index=False)
                raise ValueError("No Device is available to run the test hence aborting the test")
            logging.info("device got from webui are: %s", devices_list)
        else:
            devices_list = ""
        # print("devices list",devices_list)
        resource_eid_list = devices_list.split(',')
        resource_eid_list2 = [eid + ' ' for eid in resource_eid_list]
        resource_eid_list1 = [resource + '.' for resource in resource_eid_list]
        # print("resource eid list",resource_eid_list)

        if devices_list == "" or devices_list == ",":
            logger.warning(f"Can't run test on the selected devices. devices_list: '{devices_list}'")
            exit(1)
        # User desired eids are fetched ---

        for eid in resource_eid_list1:
            for ports_m in original_port_list:
                if eid in ports_m and 'p2p0' not in ports_m:
                    self.input_devices_list.append(ports_m)
        logging.info("INPUT DEVICES LIST %s", self.input_devices_list)

        # user desired real client list 1.1 wlan0 ---
        for port in self.input_devices_list:
            for eid in self.windows_eid_list:
                if eid + '.' in port:
                    self.windows_ports.append(port)
        for i in resource_eid_list2:
            for j in range(len(self.user_list)):
                if i in self.user_list[j]:
                    self.real_client_list.append(self.user_list[j])
                    self.real_client_list1.append((self.user_list[j]))
        print("REAL CLIENT LIST", self.real_client_list)
        # print("REAL CLIENT LIST1", self.real_client_list1)

        for eid in resource_eid_list2:
            for i in self.mac_id1_list:
                if eid in i:
                    self.mac_id_list.append(i.split(' ', 1)[1])
        logging.info("MAC ID LIST %s", self.mac_id_list)
        return self.real_client_list, config_devices

    def set_values(self):
        '''This method will set values according user input'''
        if self.band == "6G":
            self.radio = [self.sixg_radio]
        elif self.band == "5G":
            self.radio = [self.fiveg_radio]
        elif self.band == "2.4G":
            self.radio = [self.twog_radio]
        elif self.band == "Both":
            self.radio = [self.fiveg_radio, self.twog_radio]

            # if Both then number of stations are half for 2.4G and half for 5G
            self.num_sta = self.num_sta // 2

        # converting minutes into time stamp
        self.pass_fail_duration = self.duration
        # self.duration = self.convert_min_in_time(self.duration)
        # self.traffic_duration = self.convert_min_in_time(self.traffic_duration)

        # file size in Bytes
        self.file_size_bytes = int(self.convert_file_size_in_Bytes(self.file_size))

    # Converts an upstream port name to its corresponding IP address if it's not already in IP format.
    def change_port_to_ip(self, upstream_port):
        if upstream_port.count('.') != 3:
            target_port_list = LFUtils.name_to_eid(upstream_port)
            shelf, resource, port, _ = target_port_list
            try:
                target_port_ip = self.json_get(f'/port/{shelf}/{resource}/{port}?fields=ip')['interface']['ip']
                upstream_port = target_port_ip
            except BaseException:  # noqa: B036
                logging.warning(f'The upstream port is not an ethernet port. Proceeding with the given upstream_port {upstream_port}.')
            logging.info(f"Upstream port IP {upstream_port}")
        else:
            logging.info(f"Upstream port IP {upstream_port}")

        return upstream_port

    def precleanup(self):
        self.count = 0

        # delete everything in the GUI before starting the script
        '''try:
            self.local_realm.load("BLANK")
        except:
            print("Couldn't load 'BLANK' Test configurations")'''

        for rad in self.radio:
            if rad == self.sixg_radio:
                self.station_profile.mode = 15
                self.count = self.count + 1

            elif rad == self.fiveg_radio:

                # select mode(All stations will connects to 5G)
                self.station_profile.mode = 14
                self.count = self.count + 1

            elif rad == self.twog_radio:

                # select mode(All stations will connects to 2.4G)
                self.station_profile.mode = 13
                self.count = self.count + 1

            # check Both band if both band then for 2G station id start with 20
            if self.count == 2:
                self.sta_start_id = self.num_sta
                self.num_sta = 2 * (self.num_sta)

                # if Both band then first 20 stations will connects to 5G
                self.station_profile.mode = 14

                self.cx_profile.cleanup()

                # create station list with sta_id 20
                self.station_list1 = LFUtils.portNameSeries(prefix_=self.sta_prefix, start_id_=self.sta_start_id,
                                                            end_id_=self.num_sta - 1, padding_number_=10000,
                                                            radio=rad)

                # cleanup station list which started sta_id 20
                self.station_profile.cleanup(self.station_list1, debug_=self.debug)
                LFUtils.wait_until_ports_disappear(base_url=self.lfclient_url,
                                                   port_list=self.station_list,
                                                   debug=self.debug)

            # clean layer4 ftp traffic
            self.cx_profile.cleanup()
            self.station_list = LFUtils.portNameSeries(prefix_=self.sta_prefix, start_id_=self.sta_start_id,
                                                       end_id_=self.num_sta - 1, padding_number_=10000,
                                                       radio=rad)

            # cleans stations
            self.station_profile.cleanup(self.station_list, delay=1.5, debug_=self.debug)
            LFUtils.wait_until_ports_disappear(base_url=self.lfclient_url,
                                               port_list=self.station_list,
                                               debug=self.debug)
            time.sleep(1)

        logger.info("precleanup done")

    def build(self):
        # set ftp
        # self.port_util.set_ftp(port_name=self.local_realm.name_to_eid(self.upstream)[2], resource=2, on=True)
        rv = self.local_realm.name_to_eid(self.upstream)
        # rv[0]=shelf, rv[1]=resource, rv[2]=port
        self.port_util.set_ftp(port_name=rv[2], resource=rv[1], on=True)
        # self.port_util.set_ftp(port_name=rv, resource=rv[1], on=True)
        eth_list = []
        # list of upstream port
        eth_list.append(self.upstream)

        if (self.clients_type == "Virtual"):
            if self.band == "2.4G":
                self.station_profile.mode = 13
            elif self.band == "5G":
                self.station_profile.mode = 14
            elif self.band == "6G":
                self.station_profile.mode = 15
            for rad in self.radio:
                # station build
                self.station_profile.use_security(self.security, self.ssid, self.password)
                self.station_profile.set_number_template("00")
                self.station_profile.set_command_flag("add_sta", "create_admin_down", 1)
                self.station_profile.set_command_param("set_port", "report_timer", 1500)
                self.station_profile.set_command_flag("set_port", "rpt_timer", 1)
                self.station_profile.create(radio=rad, sta_names_=self.station_list, debug=self.debug)
                self.local_realm.wait_until_ports_appear(sta_list=self.station_list)
                self.station_profile.admin_up()
                if self.local_realm.wait_for_ip(self.station_list):
                    self._pass("All stations got IPs")
                else:
                    self._fail("Stations failed to get IPs")
                    # exit(1)

            # building layer4
            logger.info("Build Layer4")
            self.cx_profile.direction = "dl"
            self.cx_profile.dest = "/dev/null"
            logger.info('Direction: %s', self.direction)

            if self.direction == "Download":
                # data from GUI for find out ip addr of upstream port
                data = self.json_get("ports/list?fields=IP")
                rv = self.local_realm.name_to_eid(self.upstream)
                # rv[0]=shelf, rv[1]=resource, rv[2]=port
                ip_upstream = None
                for i in data["interfaces"]:
                    for j in i:
                        # if "1.1." + self.upstream == j:
                        # ip_upstream = i["1.1." + self.upstream]['ip']
                        interface = "{shelf}.{resource}.{port}".format(shelf=rv[0], resource=rv[1], port=rv[2])
                        if interface == j:
                            ip_upstream = i[interface]['ip']
                            # print("ip_upstream:{ip_upstream}".format(ip_upstream=ip_upstream))

                        '''
                        elif self.upstream == j:
                            ip_upstream = i[self.upstream]['ip']
                        '''

                if ip_upstream is not None:
                    # print("station:{station_names}".format(station_names=self.station_profile.station_names))
                    # print("ip_upstream:{ip_upstream}".format(ip_upstream=ip_upstream))
                    self.cx_profile.create(ports=self.station_profile.station_names, ftp_ip=ip_upstream +
                                           "/ftp_test.txt",
                                           sleep_time=.5, debug_=self.debug, suppress_related_commands_=True, timeout=1000, ftp=True,
                                           user=self.lf_username,
                                           passwd=self.lf_password, source="", proxy_auth_type=0x200)

            elif self.direction == "Upload":
                dict_sta_and_ip = {}
                # data from GUI for find out ip addr of each station
                data = self.json_get("ports/list?fields=IP")

                # This loop for find out proper ip addr and station name
                for i in self.station_list:
                    for j in data['interfaces']:
                        for k in j:
                            if i == k:
                                dict_sta_and_ip[k] = j[i]['ip']

                # list of ip addr of all stations
                ip = list(dict_sta_and_ip.values())
                # print("build() - ip:{ip}".format(ip=ip))
                client_list = []

                # list of all stations
                for i in range(len(self.station_list)):
                    client_list.append(self.station_list[i][4:])
                # create layer four connection for upload
                for client_num in range(len(self.station_list)):
                    self.cx_profile.create(ports=eth_list, ftp_ip=ip[client_num] + "/ftp_test.txt", sleep_time=.5,
                                           debug_=self.debug, suppress_related_commands_=True, timeout=1000, ftp=True,
                                           user=self.lf_username, passwd=self.lf_password,
                                           source="", upload_name=client_list[client_num], proxy_auth_type=0x200)

        # check Both band present then build stations with another station list
        if self.count == 2:
            self.station_list = self.station_list1

            # if Both band then another 20 stations will connects to 2.4G
            self.station_profile.mode = 6

        if self.clients_type == "Real":
            if self.direction == "Download":
                # data from GUI for find out ip addr of upstream port
                data = self.json_get("ports/list?fields=IP")
                rv = self.local_realm.name_to_eid(self.upstream)
                # rv[0]=shelf, rv[1]=resource, rv[2]=port
                ip_upstream = None
                for i in data["interfaces"]:
                    for j in i:
                        # if "1.1." + self.upstream == j:
                        # ip_upstream = i["1.1." + self.upstream]['ip']
                        interface = "{shelf}.{resource}.{port}".format(shelf=rv[0], resource=rv[1], port=rv[2])
                        if interface == j:
                            ip_upstream = i[interface]['ip']
                            # print("ip_upstream:{ip_upstream}".format(ip_upstream=ip_upstream))

                        '''
                        elif self.upstream == j:
                            ip_upstream = i[self.upstream]['ip']
                        '''

                if ip_upstream is not None:
                    # print("station:{station_names}".format(station_names=self.station_profile.station_names))
                    # print("ip_upstream:{ip_upstream}".format(ip_upstream=ip_upstream))
                    self.cx_profile.create(ports=self.input_devices_list, ftp_ip=ip_upstream +
                                           "/ftp_test.txt",
                                           sleep_time=.5, debug_=self.debug, suppress_related_commands_=True, interop=True, timeout=1000, ftp=True,
                                           user=self.lf_username,
                                           passwd=self.lf_password, source="", proxy_auth_type=0x200, windows_list=self.windows_ports)

            elif self.direction == "Upload":
                # list of upstream port
                # data from GUI for find out ip addr of each station
                data = self.json_get("ports/list?fields=IP")
                dict_sta_and_ip = {}

                # This loop for find out proper ip addr and station name
                for i in self.input_devices_list:
                    for j in data['interfaces']:
                        for k in j:
                            if i == k:
                                dict_sta_and_ip[k] = j[i]['ip']

                # list of ip addr of all stations
                ip = list(dict_sta_and_ip.values())
                # print("build() - ip:{ip}".format(ip=ip))
                # create layer four connection for upload
                for client in range(len(self.input_devices_list)):
                    self.cx_profile.create(ports=eth_list, ftp_ip=ip[client] + "/ftp_test.txt", sleep_time=.5,
                                           debug_=self.debug, suppress_related_commands_=True, timeout=1000, interop=True, ftp=True,
                                           user=self.lf_username, passwd=self.lf_password,
                                           source="", upload_name=self.input_devices_list[client], proxy_auth_type=0x200)

            # check Both band present then build stations with another station list
            # if self.count == 2:
            #     self.station_list = self.station_list1

            #     # if Both band then another 20 stations will connects to 2.4G
            #     self.station_profile.mode = 6
        self.cx_list = list(self.cx_profile.created_cx.keys())
        logger.info("Test Build done")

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

    def start(self, print_pass=False, print_fail=False):
        for _ in self.radio:
            self.cx_profile.start_cx()

        logger.info("Test Started")

    def stop(self):
        self.cx_profile.stop_cx()
        self.station_profile.admin_down()
        # To update status of devices and remaining_time in ftp_datavalues.csv file to stopped and 0 respectively.
        if self.clients_type == 'Real':
            if not self.robot_test:
                self.data["status"] = ["STOPPED"] * len(self.mac_id_list)
            self.data["remaining_time"] = ["0"] * len(self.mac_id_list)
            df1 = pd.DataFrame(self.data)
            df1.to_csv("ftp_datavalues.csv", index=False)
            if self.robot_test:
                # Storing data in robot_data dictionary for each coordinate and angle
                if self.rotation_enabled:
                    self.robot_data.setdefault(self.current_coordinate, {})[self.current_angle] = {
                        "mac_id_list": self.mac_id_list,
                        "channel_list": self.channel_list,
                        "ssid_list": self.ssid_list,
                        "mode_list": self.mode_list,
                        "url_data": self.url_data,
                        "uc_avg": self.uc_avg,
                        "bytes_rd": self.bytes_rd,
                        "rx_rate": self.rx_rate,
                        "total_err": self.total_err,
                        "uc_min": self.uc_min,
                        "uc_max": self.uc_max,
                    }
                else:
                    self.robot_data[self.current_coordinate] = {
                        "mac_id_list": self.mac_id_list,
                        "channel_list": self.channel_list,
                        "ssid_list": self.ssid_list,
                        "mode_list": self.mode_list,
                        "url_data": self.url_data,
                        "uc_avg": self.uc_avg,
                        "bytes_rd": self.bytes_rd,
                        "rx_rate": self.rx_rate,
                        "total_err": self.total_err,
                        "uc_min": self.uc_min,
                        "uc_max": self.uc_max
                    }
                if self.dowebgui:
                    if os.path.isdir(self.result_dir):
                        df1.to_csv(f"{self.result_dir}/{self.current_coordinate}_ftp_datavalues.csv", index=False)
                else:
                    df1.to_csv(f"{self.current_coordinate}_ftp_datavalues.csv", index=False)

    def update_stop_status_robot(self):
        # To update status of devices in csv file to stopped.
        self.data["status"] = ["STOPPED"] * len(self.mac_id_list)
        df1 = pd.DataFrame(self.data)
        df1.to_csv("ftp_datavalues.csv", index=False)
        if self.dowebgui:
            # skipped when the test was force-deleted on the WebGUI (results folder removed), so postcleanup still runs
            if os.path.isdir(self.result_dir):
                df1.to_csv(f"{self.result_dir}/{self.current_coordinate}_ftp_datavalues.csv", index=False)
        else:
            df1.to_csv(f"{self.current_coordinate}_ftp_datavalues.csv", index=False)

    def postcleanup(self):
        self.cx_profile.cleanup()
        # self.local_realm.load("BLANK")
        self.station_profile.cleanup(self.station_profile.station_names, delay=1.5, debug_=self.debug)
        LFUtils.wait_until_ports_disappear(base_url=self.lfclient_url, port_list=self.station_profile.station_names,
                                           debug=self.debug)

    def filter_iOS_devices(self, device_list):
        modified_device_list = device_list
        if type(device_list) is str:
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
        if type(device_list) is str:
            filtered_list = ','.join(filtered_list)
        self.device_list = filtered_list
        return filtered_list

    def file_create(self):
        '''This method will Create file for given file size'''

        ip = self.host
        entity_id = self.local_realm.name_to_eid(self.upstream)
        # entity_id[0]=shelf, entity_id[1]=resource, entity_id[2]=port

        user = "root"
        pswd = "lanforge"
        port = self.ssh_port
        ssh = paramiko.SSHClient()  # creating shh client object we use this object to connect to router
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())  # automatically adds the missing host key

        # get upstream port ip-address from test ftp server
        if entity_id[1] > 1:
            resource_val = str(entity_id[1])
            ftp_resource_url = self.json_get("ports/1/" + resource_val + "/0/list?fields=IP")
            ftp_server_ip = ftp_resource_url["interface"]["ip"]
            ip = ftp_server_ip

        # allow_agent/look_for_keys disabled: some hosts run a desktop SSH agent (e.g. GNOME Keyring)
        # that fails to sign with modern algorithms, crashing the connection before password auth is tried
        ssh.connect(ip, port=port, username=user, password=pswd, banner_timeout=600,
                    allow_agent=False, look_for_keys=False)
        cmd = '[ -f /home/lanforge/ftp_test.txt ] && echo "True" || echo "False"'
        stdin, stdout, stderr = ssh.exec_command(str(cmd))
        output = stdout.readlines()
        logger.info(output)
        if output == ["True\n"]:
            cmd1 = "rm /home/lanforge/ftp_test.txt"
            stdin, stdout, stderr = ssh.exec_command(str(cmd1))
            output = stdout.readlines()
            time.sleep(10)
            cmd2 = "sudo fallocate -l " + self.file_size + " /home/lanforge/ftp_test.txt"
            stdin, stdout, stderr = ssh.exec_command(str(cmd2))
            logger.info("File creation done %s", self.file_size)
            output = stdout.readlines()
        else:
            cmd2 = "sudo fallocate -l " + self.file_size + " /home/lanforge/ftp_test.txt"
            stdin, stdout, stderr = ssh.exec_command(str(cmd2))
            logger.info("File creation done %s", self.file_size)
            output = stdout.readlines()
        ssh.close()
        time.sleep(1)
        return output

    def convert_file_size_in_Bytes(self, size):
        '''convert file size MB or GB into Bytes'''

        '''
        if (size.endswith("MB")) or (size.endswith("Mb")) or (size.endswith("GB")) or (size.endswith("Gb")):
            if (size.endswith("MB")) or (size.endswith("Mb")):
                return float(size[:-2]) * 10 ** 6
            elif (size.endswith("GB")) or (size.endswith("Gb")):
                return float(size[:-2]) * 10 ** 9
        '''

        upper = size.upper()
        if upper.endswith("MB"):
            return float(upper[:-2]) * 10 ** 6
        elif upper.endswith("GB"):
            return float(upper[:-2]) * 10 ** 9
        # assume data is MB if no designator is on end of str
        else:
            return float(upper[:-2]) * 10 ** 6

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

        data = self.json_get(f"layer4/list?fields={','.join(fields)}")

        result = {field: [] for field in fields}

        endpoint = data.get("endpoint", {})

        if isinstance(endpoint, dict):
            for field in fields:
                result[field].append(endpoint.get(field, None))
        else:
            for created_cx in self.cx_list:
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

    def aggregate_rx_bytes(self):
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
                - dataset (list): Current average RX rates converted to Mbps
        """

        for j in range(len(self.rx_rate_val[0])):
            rx_rate_sum = 0
            non_zero = 0
            for i in range(len(self.rx_rate_val)):
                if self.rx_rate_val[i][j] != 0:
                    rx_rate_sum += self.rx_rate_val[i][j]
                    non_zero += 1
            rx_rate_average = rx_rate_sum / non_zero if non_zero > 0 else 0
            self.rx_rate[j] = round(rx_rate_average, 4)
        dataset = self.rx_rate
        dataset = [round(x / 1000000, 4) for x in dataset]  # converting bps to mbps
        # calculating max in bytes rd
        if len(self.max_bytes_rd) == 0:
            self.max_bytes_rd = list(self.bytes_rd)
        for i in range(len(self.max_bytes_rd)):
            self.bytes_rd[i] = max(self.max_bytes_rd[i], self.bytes_rd[i])
        return list(dataset)

    def record_device_issue(self, device, issue, api_response=None):
        self.device_issue_log.append({
            "Time": datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            "Device": device,
            "Issue": issue,
            "API Response": api_response if api_response is not None else '',
        })

    def monitoring_elapsed_seconds(self):
        if not self.monitoring_start_time:
            return 0
        return (datetime.now() - self.monitoring_start_time).total_seconds()

    def track_cx_status(self, cx, status, api_response=None):
        # Ignore CX status for the first 10s of monitoring: CXs are still settling into "Run"
        # right after the test starts (e.g. Login/Wait), and treating that startup ramp-up as a
        # real status change/recovery would be a false positive. Nothing is recorded - not even
        # a baseline - during this window, so the first status seen once it ends becomes the
        # reference point rather than being compared against transient startup states.
        if self.monitoring_elapsed_seconds() < 10:
            return
        previous = self.cx_status_log.get(cx)
        if previous is not None and previous != status:
            if status.lower() != 'run':
                logger.warning("CX '{}' status changed: {} -> {}".format(cx, previous, status))
                self.record_device_issue(cx, "Status changed: {} -> {}".format(previous, status), api_response=api_response)
            elif previous.lower() != 'run':
                logger.info("CX '{}' recovered: {} -> {}".format(cx, previous, status))
                self.record_device_issue(cx, "Recovered: {} -> {}".format(previous, status), api_response=api_response)
        self.cx_status_log[cx] = status

    def format_monitoring_duration(self):
        total_seconds = int(self.actual_monitoring_duration_seconds)
        minutes, seconds = divmod(total_seconds, 60)
        return "{}m {}s".format(minutes, seconds)

    def wait_for_any_cx_recovery(self, timeout=40, poll_interval=5):
        """
        Polls device data (via get_device_details) while every created CX is missing, giving
        devices a chance to reappear before the caller gives up on this monitoring iteration.
        Also honors a user-initiated stop from the webgui during the wait, so a stop request
        isn't delayed by the full retry window.

        Returns 'recovered' as soon as at least one CX responds again, 'stopped' if the user
        stops the test during the wait, or 'timeout' if `timeout` seconds elapse with every CX
        still missing.
        """
        wait_start = datetime.now()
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
            self.get_device_details()
            elapsed = (datetime.now() - wait_start).total_seconds()
            if len(self.missing_cx_logged) < len(self.cx_list):
                logger.info("Device(s) responded again after {:.0f}s, resuming.".format(elapsed))
                return 'recovered'
            logger.warning("Still no devices responding after {:.0f}s, retrying...".format(elapsed))
        return 'timeout'

    # FOR WEB-UI // function usd to fetch runtime values and fill the csv.

    def monitor_for_runtime_csv(self):
        if self.is_continuous_run and self.all_devices_stopped:
            # Exit early to preserve the last valid results.
            return False
        if self.is_continuous_run:
            # Band steering invokes this function repeatedly as a per-tick callback within one
            # continuous session, so only set this once for the whole session.
            if self.monitoring_start_time is None:
                self.monitoring_start_time = datetime.now()
        else:
            # Non-bandsteering flows restart the grace period on every call.
            self.monitoring_start_time = datetime.now()
        time_now = datetime.now()
        if self.is_continuous_run:
            # Report the session's start, not this tick's timestamp.
            if self.bandsteering_start_time is None:
                self.bandsteering_start_time = time_now
            start_time = self.bandsteering_start_time.strftime("%d/%m %I:%M:%S %p")
        else:
            start_time = time_now.strftime("%d/%m %I:%M:%S %p")
        duration = self.traffic_duration
        endtime = time_now + timedelta(seconds=duration)
        end_time = endtime
        endtime = endtime
        current_time = datetime.now()
        self.data = {}
        self.data["url_data"] = []
        # Seeded so these keys exist even if traffic_duration <= 0 and the loop below never runs.
        self.data["start_time"] = [start_time] * len(self.cx_list)
        self.data["end_time"] = [end_time.strftime("%d/%m %I:%M:%S %p")] * len(self.cx_list)
        client_id_list = []
        test_stopped_by_user = False
        for port in self.input_devices_list:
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
            r_id = port.split('.')
            client_id_list.append('.'.join(r_id[:2]))
        monitor_charge_time = current_time
        while (current_time < endtime):
            if self.all_devices_stopped:
                # An earlier call already gave up waiting for devices to recover. Band steering
                # invokes this function repeatedly as its own monitor_function tick, so return
                # immediately instead of re-running the 40s recovery wait on every tick.
                if self.is_continuous_run:
                    return test_stopped_by_user
                break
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
                            break
                        # Restore orientation if rotation is enabled
                        if self.rotation_enabled:
                            rotation_moni = self.robot_obj.rotate_angle(self.current_angle)
                            if not rotation_moni:
                                break
                        # Resume test
                        self.start()
                        # Add pause duration to overall end time
                        pause_end = datetime.now()
                        charge_pause = pause_end - pause_start
                        endtime += charge_pause
                    # Reset battery-monitor timer
                    monitor_charge_time = datetime.now()

                    # IMPORTANT: update loop time after potential pause
                    current_time = datetime.now()

            # data in json format
            # data = self.json_get("layer4/list?fields=bytes-rd")
            # uc_avg_data = self.json_get("layer4/list?fields=uc-avg")
            # uc_max_data = self.json_get("layer4/list?fields=uc-max")
            # uc_min_data = self.json_get("layer4/list?fields=uc-min")
            # total_url_data = self.json_get("layer4/list?fields=total-urls")
            # bytes_rd = self.json_get("layer4/list?fields=bytes-rd")
            # Calling function to get devices data to append in ftp_datavalues.csv during runtime
            self.get_device_details()

            # If every CX has stopped responding, retry for up to 40 seconds before giving up
            # on this monitor loop. This does not fail the test: the loop just ends gracefully
            # and execution continues with whatever data was already collected.
            no_devices_data_found = False
            if self.cx_list and len(self.missing_cx_logged) == len(self.cx_list):
                logger.warning("All devices have stopped responding during monitoring, retrying "
                               "for up to 40 seconds before ending the monitor loop.")
                recovery = self.wait_for_any_cx_recovery(timeout=40, poll_interval=5)
                if recovery == 'stopped':
                    test_stopped_by_user = True
                    no_devices_data_found = True
                elif recovery == 'timeout':
                    logger.error("No devices responded within 40 seconds during monitoring, "
                                 "ending the monitor loop gracefully; the test will continue with "
                                 "the data collected so far.")
                    self.all_devices_stopped = True
                    # Mark the WebUI as completed instead of leaving it at a later planned
                    # navigation state.
                    if self.robot_test:
                        self.robot_obj.update_nav_data_for_all_cxs_stopped()
                    no_devices_data_found = True

            self.data["client"] = self.cx_list
            self.data["MAC"] = self.mac_id_list
            self.data["Channel"] = self.channel_list
            self.data["SSID"] = self.ssid_list
            self.data["Mode"] = self.mode_list
            self.data['UC-MIN'] = self.uc_min
            self.data['UC-AVG'] = self.uc_avg
            self.data['UC-MAX'] = self.uc_max
            self.data['client_id'] = client_id_list
            self.data['total_err'] = self.total_err

            for i, port in enumerate(self.input_devices_list):
                try:
                    row_data = [current_time, self.bytes_rd[i], self.url_data[i], self.rx_rate[i], self.port_rx_rate[i], self.tx_rate[i], self.rssi_list[i], self.bssid_list[i], self.channel_list[i]]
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
            # calculating average for rx_rate
            self.rx_rate_val.append(list(self.rx_rate))
            dataset = self.aggregate_rx_bytes()
            self.data['Rx Rate(1m)'] = self.rx_rate
            self.rx_rate = dataset

            self.data['Bytes RD'] = self.bytes_rd

            # list of layer 4 connections name
            # temp_data can be used to check data as well as check whether the endpoint has data
            # if type(total_url_data['endpoint']) is dict:
            #     temp_data[self.cx_list[0]] = total_url_data['endpoint']['total-urls']
            # else:
            #     for cx in total_url_data['endpoint']:
            #         for CX in cx:
            #             for created_cx in self.cx_list:
            #                 if CX == created_cx:
            #                     temp_data[created_cx] = cx[CX]['total-urls']

            if self.url_data != []:

                self.data["status"] = ["RUNNING"] * len(self.url_data)
                # self.data["url_data"] = list(temp_data.values())
                self.data["url_data"] = self.url_data
            else:
                self.data["status"] = ["RUNNING"] * len(self.cx_list)
                self.data["url_data"] = [0] * len(self.cx_list)
            time_difference = abs(end_time - datetime.now())
            total_hours = time_difference.total_seconds() / 3600
            remaining_minutes = (total_hours % 1) * 60
            self.data["start_time"] = [start_time] * len(self.cx_list)
            if not self.is_continuous_run and self.robot_test:
                # To update end time at each interval
                end_time = endtime
            self.data["end_time"] = [end_time.strftime("%d/%m %I:%M:%S %p")] * len(self.cx_list)
            if no_devices_data_found:
                # Record the actual give-up time instead of the never-reached planned end_time.
                self.data["end_time"] = [datetime.now().strftime("%d/%m %I:%M:%S %p")] * len(self.cx_list)
            self.data["remaining_time"] = [[str(int(total_hours)) + " hr and " + str(
                int(remaining_minutes)) + " min" if int(total_hours) != 0 or int(
                remaining_minutes) != 0 else '<1 min'][0]] * len(self.cx_list)
            if self.robot_test and self.rotation_enabled:
                self.data["current_angle"] = [self.current_angle] * len(self.cx_list)
            try:
                df1 = pd.DataFrame(self.data)
            except Exception:
                # Print the problematic data and error before exiting
                logger.info("Failed to create DataFrame from self.data")
                logger.info("self.data: %s", self.data)
                tb_str = traceback.format_exc()  # capture traceback as string
                logger.error("An exception occurred:\n%s", tb_str)
                exit(1)
            if self.dowebgui:
                # a force delete on the WebGUI removes the results folder (and the running file) while the script runs;
                # stop the test instead of crashing here
                if not os.path.isdir(self.result_dir):
                    logger.info("Results folder is gone (test deleted on the WebGUI); stopping the test")
                    test_stopped_by_user = True
                    break
                df1.to_csv('{}/ftp_datavalues.csv'.format(self.result_dir), index=False)
                if not self.is_continuous_run and self.robot_test:
                    # Save FTP data values for the current coordinate when in robot test
                    df1.to_csv(f"{self.result_dir}/{self.current_coordinate}_ftp_datavalues.csv", index=False)
            if self.clients_type == 'Real':
                df1.to_csv("ftp_datavalues.csv", index=False)
                if not self.is_continuous_run and self.robot_test:
                    df1.to_csv(f"{self.current_coordinate}_ftp_datavalues.csv", index=False)
            # No sleep is added here for band steering, as we need to capture data every second.
            # The per-second sleep interval is already handled in lf_base_robo.
            if not self.is_continuous_run:
                time.sleep(5)
            if self.dowebgui == "True":
                running_file = self.result_dir + "/../../Running_instances/{}_{}_running.json".format(self.host, self.test_name)
                # a missing running file (test deleted on the WebGUI) is treated as a stop, so the report is still written;
                # a half-written file (the WebGUI may be rewriting it) is checked again on the next call
                try:
                    with open(running_file, 'r') as file:
                        stopped_by_webui = json.load(file).get("status") != "Running"
                except FileNotFoundError:
                    stopped_by_webui = True
                except ValueError:
                    stopped_by_webui = False
                if stopped_by_webui:
                    # User has requested to stop the test
                    test_stopped_by_user = True
                    logging.info('Test is stopped by the user')
                    self.data["end_time"] = [datetime.now().strftime("%d/%m %I:%M:%S %p")] * len(self.cx_list)
                    break
            # Reusing monitor logic for band steering, but only need one record per call,
            # so break after first iteration instead of running for full duration.
            if self.is_continuous_run:
                break
            if no_devices_data_found:
                break
            current_time = datetime.now()
        individual_device_csv_names = []
        for port, df in self.individual_device_data.items():
            df.to_csv(f"{endtime}-ftp-{port}.csv", index=False)
            individual_device_csv_names.append(f'{endtime}-ftp-{port}')
        self.individual_device_csv_names = individual_device_csv_names
        try:
            all_l4_data = self.get_all_l4_data()
            df = pd.DataFrame(all_l4_data)
            df.to_csv("all_l4_data.csv", index=False)
        except Exception:
            logger.error("All l4 data not found")

        if self.is_continuous_run:
            self.actual_monitoring_duration_seconds = (datetime.now() - self.monitoring_start_time).total_seconds()
        else:
            self.actual_monitoring_duration_seconds += (datetime.now() - self.monitoring_start_time).total_seconds()
        return test_stopped_by_user

    def get_layer4_data(self):
        """
        Fetch Layer 4 stats (uc-avg, uc-min, uc-max, urls, rx rate, bytes read, errors)
        for all connections in self.cx_list.

        Returns:
            dict: mapping of metric names to lists of values, one per CX.
        """
        try:
            url_str = 'layer4/{}/list?fields=uc-avg,uc-max,uc-min,total-urls,rx rate (1m),bytes-rd,total-err,status'.format(','.join(self.cx_list))
            l4_data = self.local_realm.json_get(url_str)['endpoint']
        except Exception:
            logger.error("NO  L4 endpoint found")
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
        cx_list = self.cx_list
        idx = 0
        if not isinstance(l4_data, list):
            l4_data = [{l4_data['name']: l4_data}]
        for cx in cx_list:
            cx_found = False
            for i in l4_data:
                for cx_name, value in i.items():
                    if cx == cx_name:
                        l4_dict['uc_avg_data'].append(value['uc-avg'])
                        l4_dict['uc_max_data'].append(value['uc-max'])
                        l4_dict['uc_min_data'].append(value['uc-min'])
                        l4_dict['url_times'].append(value['total-urls'])
                        l4_dict['rx_rate'].append(value['rx rate (1m)'])
                        l4_dict['bytes_rd'].append(value['bytes-rd'])
                        l4_dict['total_err'].append(value['total-err'])
                        l4_dict['status'].append(value['status'])
                        self.track_cx_status(cx, value['status'], api_response=value)
                        cx_found = True
            if not cx_found:
                if cx not in self.missing_cx_logged:
                    response_cx_names = [cx_name for i in l4_data for cx_name in i.keys()]
                    logger.warning(
                        "CX '{}' is missing from the monitoring data, the device may have "
                        "disconnected or its connection was not created. Continuing the test "
                        "with the remaining devices.\n"
                        "URL          : {}\n"
                        "Response CXs : {}".format(cx, url_str, response_cx_names))
                    self.missing_cx_logged.add(cx)
                    self.failed_cx.append(cx)
                    self.record_device_issue(cx, "CX missing from monitoring data", api_response=response_cx_names)
                l4_dict['uc_avg_data'].append(0 if not self.tracking_map else self.tracking_map['uc_avg_data'][idx])
                l4_dict['uc_max_data'].append(0 if not self.tracking_map else self.tracking_map['uc_max_data'][idx])
                l4_dict['uc_min_data'].append(0 if not self.tracking_map else self.tracking_map['uc_min_data'][idx])
                l4_dict['url_times'].append(0 if not self.tracking_map else self.tracking_map['url_times'][idx])
                l4_dict['rx_rate'].append(0 if not self.tracking_map else self.tracking_map['rx_rate'][idx])
                l4_dict['bytes_rd'].append(0 if not self.tracking_map else self.tracking_map['bytes_rd'][idx])
                l4_dict['total_err'].append(0 if not self.tracking_map else self.tracking_map['total_err'][idx])
                l4_dict['status'].append('Stopped')
                # Don't route through track_cx_status here: the "CX missing" warning/issue
                # above already records this event, so this just keeps cx_status_log's baseline
                # in sync (as 'Stopped') without writing a second, redundant issue-log entry.
                # Still respects the 10s grace period so a CX that's merely slow to come up
                # doesn't seed a false "Stopped -> Run" recovery the moment it starts.
                if self.monitoring_elapsed_seconds() >= 10:
                    self.cx_status_log[cx] = 'Stopped'
            elif cx in self.missing_cx_logged:
                logger.info("CX '{}' data is available again.".format(cx))
                self.missing_cx_logged.discard(cx)
            idx += 1
        self.tracking_map = l4_dict.copy()

        return l4_dict

    def get_device_details(self):
        dataset = []
        self.channel_list, self.mode_list, self.ssid_list, self.uc_avg, self.uc_max, self.url_data, self.uc_min, self.bytes_rd, self.rx_rate, self.bssid_list = [], [], [], [], [], [], [], [], [], []
        self.rssi_list, self.tx_rate, self.port_rx_rate = [], [], []
        self.total_err = []
        if self.clients_type == "Real":
            self.get_port_data()
        # data in json format
        # data = self.json_get("layer4/list?fields=bytes-rd")
        l4_data = self.get_layer4_data()
        self.uc_avg = l4_data["uc_avg_data"]
        self.uc_max = l4_data["uc_max_data"]
        self.uc_min = l4_data["uc_min_data"]
        self.rx_rate = l4_data["rx_rate"]
        self.total_err = l4_data["total_err"]
        self.url_data = l4_data["url_times"]
        self.status_list = l4_data["status"]
        dataset = l4_data["bytes_rd"]
        self.bytes_rd = [float(f"{(i / 1000000): .4f}") for i in dataset]
        urls_downloaded = []
        for i in range(len(self.total_err)):
            urls_downloaded.append(self.url_data[i] - self.total_err[i])
        self.url_data = list(urls_downloaded)

    def get_signal_and_channel_data(self, station_names):
        """Retrieves signal strength, channel, mode, and link speed data for the specified stations
        (identical to lf_interop_throughput.py)."""
        signal_list, channel_list, mode_list, link_speed_list, rx_rate_list, bssid_list = [], [], [], [], [], []
        interfaces_dict = dict()
        try:
            port_data = self.local_realm.json_get('/ports/all/')['interfaces']
        except Exception:
            port_data = []

        for port in port_data:
            interfaces_dict.update(port)

        for sta in station_names:
            if sta in interfaces_dict:
                data = interfaces_dict[sta]
                sig = data.get('signal', '-')
                if "dBm" in str(sig):
                    signal_list.append(str(sig).split(" ")[0])
                else:
                    signal_list.append(str(sig))
                channel_value = str(data.get('channel', ''))
                if channel_value in ('', '0', '-1'):
                    channel_list.append('NA')
                else:
                    channel_list.append(str(data.get('channel', '-')))
                mode_list.append(str(data.get('mode', '-')))
                link_speed_list.append(str(data.get('tx-rate', '-')))
                rx_rate_list.append(str(data.get('rx-rate', '-')))
                bssid_list.append(str(data.get('ap', '-')))
            else:
                signal_list.append('-')
                channel_list.append('-')
                mode_list.append('-')
                link_speed_list.append('-')
                rx_rate_list.append('-')
                bssid_list.append('-')

        return signal_list, channel_list, mode_list, link_speed_list, rx_rate_list, bssid_list

    def get_port_data(self):
        """
        Retrieves signal strength, rx rate, link speed(tx-rate), mode, ssid data for the specified devices from port.

        """
        station_names = self.input_devices_list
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
                    logger.info("Signal data for device '{}' is available again.".format(sta))
                    self.missing_device_logged.discard(sta)
                data = interfaces_dict[sta]
                if "dBm" in data['signal']:
                    self.rssi_list.append(data['signal'].split(" ")[0])
                else:
                    self.rssi_list.append(data['signal'])
                self.tx_rate.append(data['tx-rate'])
                self.port_rx_rate.append(data['rx-rate'])
                channel_value = str(data.get('channel', ''))
                if channel_value in ('', '0', '-1'):
                    self.channel_list.append('NA')
                else:
                    self.channel_list.append(data['channel'])
                self.mode_list.append(data['mode'])
                self.ssid_list.append(data['ssid'])
                self.bssid_list.append(data['ap'])
            else:
                if sta not in self.missing_device_logged:
                    logger.warning(
                        "Signal data for device '{}' is unavailable, it may have disconnected. "
                        "Continuing the test with the remaining devices.".format(sta))
                    self.missing_device_logged.add(sta)
                    self.record_device_issue(sta, "Signal data unavailable (device may have disconnected)",
                                             api_response=list(interfaces_dict.keys()))
                self.rssi_list.append('-')
                self.tx_rate.append('-')
                self.port_rx_rate.append('-')
                self.channel_list.append('-')
                self.mode_list.append('-')
                self.ssid_list.append('-')
                self.bssid_list.append('-')

    def get_rssi_data(self, client_list):
        """Calculates average RSSI for each client from monitored samples (identical to lf_interop_throughput),
        falling back to live port signal data."""
        rssi_result = []
        live_signals = []
        if hasattr(self, 'input_devices_list') and self.input_devices_list:
            try:
                live_signals, _, _, _, _, _ = self.get_signal_and_channel_data(self.input_devices_list)
            except Exception as e:
                logger.warning("Could not get live signal data: %s", e)

        for idx, _client in enumerate(client_list):
            port = self.input_devices_list[idx] if hasattr(self, 'input_devices_list') and idx < len(self.input_devices_list) else None
            rssi_val = None

            # 1. Calculate average RSSI from monitored samples during the test duration (same as throughput test)
            if port and hasattr(self, 'individual_device_data') and port in self.individual_device_data:
                df = self.individual_device_data[port]
                if isinstance(df, pd.DataFrame) and not df.empty and 'RSSI' in df.columns:
                    valid_nums = []
                    for v in df['RSSI'].dropna().tolist():
                        v_str = str(v).strip().replace('dBm', '').replace('dbm', '').strip()
                        if v_str and v_str not in ('-', 'NA', 'None'):
                            try:
                                num = float(v_str)
                                if num != 0:
                                    valid_nums.append(num)
                            except ValueError:
                                pass
                    if valid_nums:
                        avg_num = round(sum(valid_nums) / len(valid_nums))
                        rssi_val = f"-{abs(int(avg_num))}"

            # 2. If no valid samples in historical monitor data, check live port signal
            if not rssi_val and live_signals and idx < len(live_signals):
                live_sig = str(live_signals[idx]).strip().replace('dBm', '').replace('dbm', '').strip()
                if live_sig and live_sig not in ('-', 'NA', 'None'):
                    try:
                        num = float(live_sig)
                        if num != 0:
                            rssi_val = f"-{abs(int(num))}"
                    except ValueError:
                        pass

            # 3. If still not available, check self.rssi_list
            if not rssi_val and hasattr(self, 'rssi_list') and idx < len(self.rssi_list):
                raw_sig = str(self.rssi_list[idx]).strip().replace('dBm', '').replace('dbm', '').strip()
                if raw_sig and raw_sig not in ('-', 'NA', 'None'):
                    try:
                        num = float(raw_sig)
                        if num != 0:
                            rssi_val = f"-{abs(int(num))}"
                    except ValueError:
                        pass

            if not rssi_val:
                rssi_val = "-"
            rssi_result.append(rssi_val)

        return rssi_result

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

    def get_layer4_report_data(self, fields=('uc-avg', 'uc-max', 'uc-min', 'total-urls',
                                             'bytes-rd', 'rx rate (1m)', 'total-err')):
        """Read all report fields for every CX in one layer4 call, in cx_list order (0 if missing)."""
        result = {field: [] for field in fields}
        if not self.cx_list:
            logger.warning("No CXs created; the report has nothing to read")
            return result

        data = self.json_get("layer4/%s/list?fields=%s" % (
            ','.join(self.cx_list), ','.join(f.replace(' ', '+') for f in fields)))
        endpoint = (data or {}).get('endpoint')
        if endpoint is None:
            logger.error("No layer4 endpoint data for the report; recording zeros")
            endpoint = []
        # LANforge returns a bare dict, not a list, when there is one endpoint.
        if not isinstance(endpoint, list):
            endpoint = [{self.cx_list[0]: endpoint}]

        by_cx = {}
        for entry in endpoint:
            if isinstance(entry, dict):
                by_cx.update(entry)

        missing = []
        for cx in self.cx_list:
            values = by_cx.get(cx)
            if values is None:
                missing.append(cx)
            for field in fields:
                result[field].append(0 if values is None else values.get(field, 0))

        if missing:
            logger.warning("%d of %d CX(s) missing from the layer4 report data, recorded as 0: %s%s",
                           len(missing), len(self.cx_list), missing[:5],
                           " ..." if len(missing) > 5 else "")
        return result

    def my_monitor(self):
        dataset = []
        self.channel_list, self.mode_list, self.ssid_list, self.uc_avg, self.uc_max, self.url_data, self.uc_min, self.bytes_rd, self.rx_rate = [], [], [], [], [], [], [], [], []
        # Iterate station_list/input_devices_list in order so channel/mode/ssid/mac
        # stay index-aligned with them, instead of following /port/all's own order.
        url = "/port/all"
        response_port = self.json_get(url)
        if response_port is None:
            logger.error(
                "Failed to fetch port data. Received empty response.\n"
                f"Requested URL: '{url}'\n"
                f"Response: {response_port}")
            response_port = {}
        interfaces_dict = dict()
        for interface in response_port.get('interfaces', []):
            interfaces_dict.update(interface)
        if self.clients_type == "Virtual":
            self.mac_id_list = []
            for port in self.station_list:
                port_data = interfaces_dict.get(port, {})
                channel_value = str(port_data.get('channel', ''))
                if channel_value in ('', '0', '-1'):
                    self.channel_list.append('NA')
                else:
                    self.channel_list.append(channel_value)
                self.mode_list.append(str(port_data.get('mode', '-')))
                self.mac_id_list.append(str(port_data.get('mac', '-')))
                self.ssid_list.append(str(port_data.get('ssid', '-')))
        elif self.clients_type == "Real":
            for port in self.input_devices_list:
                port_data = interfaces_dict.get(port, {})
                channel_value = str(port_data.get('channel', ''))
                if channel_value in ('', '0', '-1'):
                    self.channel_list.append('NA')
                else:
                    self.channel_list.append(channel_value)
                self.mode_list.append(str(port_data.get('mode', '-')))
                self.ssid_list.append(str(port_data.get('ssid', '-')))

        # One call for all fields so they stay aligned with self.cx_list
        report_data = self.get_layer4_report_data()
        self.data_for_webui = {}

        if self.cx_list:
            # list of layer 4 connections name
            self.data_for_webui["client"] = self.cx_list
            self.uc_avg = report_data['uc-avg']
            self.uc_max = report_data['uc-max']
            self.uc_min = report_data['uc-min']
            self.url_data = report_data['total-urls']
            self.rx_rate = report_data['rx rate (1m)']
            self.total_err = report_data['total-err']
            dataset = report_data['bytes-rd']
            self.bytes_rd = [float(f"{(i / 1000000): .4f}") for i in dataset]
            if self.dowebgui == "True":
                # FOR WEB-UI // storing values in self which is used to update the csv at the end.
                self.data_for_webui["url_data"] = self.url_data
                self.data_for_webui["bytes_rd"] = self.bytes_rd
                self.data_for_webui["uc_min"] = self.uc_min
                self.data_for_webui["uc_max"] = self.uc_max
                self.data_for_webui["uc_avg"] = self.uc_avg
                self.data_for_webui["start_time"] = self.data["start_time"]
                self.data_for_webui["end_time"] = self.data["end_time"]
                self.data_for_webui["remaining_time"] = [0] * len(self.cx_list)
                self.data_for_webui["status"] = ["STOPPED"] * len(self.url_data)
            logger.info(f"uc_min,uc_max,uc_avg {self.uc_min},{self.uc_max},{self.uc_avg}")
            logger.info("total urls: %s", self.url_data)
        else:
            if self.dowebgui == "True":
                self.data["status"] = ["STOPPED"] * len(self.cx_list)
                if len(self.data["url_data"]) == 0:
                    self.data["url_data"] = [0] * len(self.cx_list)
                df1 = pd.DataFrame(self.data)
                df1.to_csv('{}/ftp_datavalues.csv'.format(self.result_dir), index=False)
            logger.info("No layer 4-7 endpoints")
            exit()

    def my_monitor_for_real_devices(self):
        if self.dowebgui:
            client_id_list = []
            for port in self.input_devices_list:
                r_id = port.split('.')
                client_id_list.append('.'.join(r_id[:2]))
            self.data_for_webui = {
                "client": self.cx_list,
                "client_id": client_id_list,
                "Rx Rate(1m)": self.rx_rate,
                "url_data": self.url_data,
                "bytes rd": self.bytes_rd,
                "uc_min": self.uc_min,
                "uc_max": self.uc_max,
                "uc_avg": self.uc_avg,
                "start_time": self.data["start_time"],
                "end_time": self.data["end_time"],
                "remaining_time": [0] * len(self.cx_list),
                "total_err": self.total_err
            }

        logger.info("Monitoring complete")
        # exit()

    # The below method is useful when traffic is to be run for one url and stop - virtual clients and when pass/fail criteria is required
    # def my_monitor(self, time1):
    #     # data in json format
    #     data = self.json_get("layer4/list?fields=bytes-rd")

    #     if 'endpoint' in data.keys():
    #         # list of layer 4 connections name
    #         self.data1 = []
    #         if type(data['endpoint']) is dict:
    #             for i in range(self.num_sta):
    #                 self.data1.append((str(data['endpoint']['name'])))
    #         else:
    #             for i in range(self.num_sta):
    #                 self.data1.append((str(list(data['endpoint'][i].keys())))[2:-2])
    #         data2 = self.data1
    #         list_of_time = []
    #         list1 = []
    #         list2 = []
    #         counter = 0

    #         for i in range(self.num_sta):
    #             list_of_time.append(0)
    #         # running layer 4 traffic upto user given time
    #         while str(datetime.now() - time1) <= self.traffic_duration:
    #             if list_of_time.count(0) == 0:
    #                 break

    #             while list_of_time.count(0) != 0:

    #                 # run script upto given time
    #                 if counter == 0:
    #                     if str(datetime.now() - time1) >= self.duration:
    #                         counter = counter + 1
    #                         break
    #                 else:
    #                     if str(datetime.now() - time1) >= self.traffic_duration:
    #                         break

    #                 for i in range(self.num_sta):
    #                     data = self.json_get("layer4/list?fields=bytes-rd")
    #                     #print("data1",data)
    #                     # reading uc-avg data in json format
    #                     uc_avg = self.json_get("layer4/list?fields=uc-avg")
    #                     #print("uc_avg",uc_avg)
    #                     if type(data['endpoint']) is dict:
    #                         if int(data['endpoint']['bytes-rd']) <= self.file_size_bytes:
    #                             data = self.json_get("layer4/list?fields=bytes-rd")
    #                         if int(data['endpoint']['bytes-rd']) >= self.file_size_bytes:
    #                             list1.append(i)
    #                             if list1.count(i) == 1:
    #                                 list2.append(i)
    #                                 list1 = list2

    #                                 # stop station after download or upload file with particular size
    #                                 self.json_post("/cli-json/set_cx_state", {
    #                                     "test_mgr": "default_tm",
    #                                     "cx_name": "CX_" + data2[i],
    #                                     "cx_state": "STOPPED"
    #                                 }, debug_=self.debug)

    #                                 list_of_time[i] = round(int(uc_avg['endpoint']['uc-avg']) / 1000, 1)
    #                     else:
    #                         if int(data['endpoint'][i][data2[i]]['bytes-rd']) <= self.file_size_bytes:
    #                             data = self.json_get("layer4/list?fields=bytes-rd")
    #                         if int(data['endpoint'][i][data2[i]]['bytes-rd']) >= self.file_size_bytes:
    #                             list1.append(i)
    #                             if list1.count(i) == 1:
    #                                 list2.append(i)
    #                                 list1 = list2

    #                                 # stop station after download or upload file with particular size
    #                                 self.json_post("/cli-json/set_cx_state", {
    #                                     "test_mgr": "default_tm",
    #                                     "cx_name": "CX_" + data2[i],
    #                                     "cx_state": "STOPPED"
    #                                 }, debug_=self.debug)

    #                                 list_of_time[i] = round(int(uc_avg['endpoint'][i][data2[i]]['uc-avg']) / 1000, 1)
    #                 time.sleep(0.5)

    #         # method calling for throughput calculation
    #         self.throughput_calculation()

    #         # return list of download/upload time in seconds
    #         return list_of_time
    #     else:
    #         logger.info("No layer 4-7 endpoints")
    #         exit()

    def throughput_calculation(self):
        '''Method for calculate throughput of each station'''

        self.list_of_throughput = []
        data = self.json_get("layer4/list?fields=bytes-rd")
        for i in range(self.num_sta):
            if type(data['endpoint']) is dict:
                throughput = data['endpoint']['bytes-rd'] / 10 ** 6
            else:
                throughput = data['endpoint'][i][self.data1[i]]['bytes-rd'] / 10 ** 6
            if isinstance(throughput, float):
                self.list_of_throughput.append(round(throughput, 2))
            else:
                self.list_of_throughput.append(throughput)

    def ftp_test_data(self, list_time, pass_fail, bands, file_sizes, directions, num_stations):
        '''Method for arrange ftp download/upload time data in dictionary'''

        # creating dictionary for single iteration
        create_dict = {}

        create_dict["band"] = self.band
        create_dict["direction"] = self.direction
        create_dict["file_size"] = self.file_size
        create_dict["time"] = list_time
        create_dict["duration"] = self.pass_fail_duration
        create_dict["result"] = pass_fail
        create_dict["bands"] = bands
        create_dict["file_sizes"] = file_sizes
        create_dict["directions"] = directions
        create_dict["num_stations"] = num_stations
        create_dict["throughput"] = self.list_of_throughput

        return create_dict

    def convert_min_in_time(self, total_minutes):
        '''
        # Get hours with floor division
        hours = total_minutes // 60
        # Get additional minutes with modulus
        minutes = total_minutes % 60
        '''

        # Create time as a string
        time_string = str("%d:%02d" % (divmod(total_minutes, 60))) + ":00" + ":000000"

        return time_string

    def pass_fail_check(self, time_list):
        if max(time_list) < (self.pass_fail_duration * 60):
            return "Pass"
        else:
            return "Fail"

    def add_pass_fail_table(self, result_data):
        '''Method for create dict for pass/fail table for report'''

        self.column_head = []
        self.rows_head = []
        self.bands = result_data[1]["bands"]
        self.file_sizes = result_data[1]["file_sizes"]
        self.directions = result_data[1]["directions"]
        self.num_stations = result_data[1]["num_stations"]

        for size in self.file_sizes:
            for direction in self.directions:
                self.column_head.append(size + " " + direction)
        for band in self.bands:
            if band != "Both":
                self.rows_head.append(str(self.num_stations) + " Clients-" + band)
            else:
                self.rows_head.append(str(self.num_stations // 2) + "+" + str(self.num_stations // 2) + " Clients-2.4G+5G")

        # creating dict for a table
        table_dict_pass_fail = {}
        i = 0
        table_dict_pass_fail[""] = self.rows_head
        for size in self.file_sizes:
            for d in self.directions:
                list_data = []
                for b in self.bands:
                    for data in result_data.values():
                        if data["band"] == b and data["direction"] == d and data["file_size"] == size:
                            list_data.append(data["result"])

                table_dict_pass_fail[self.column_head[i]] = list_data
                i = i + 1

        return table_dict_pass_fail

    def download_upload_time_table(self, result_data):
        '''Method for create dict for download/upload table for report'''
        # print("download_upload_time_table - result_data:{result_data}".format(result_data=result_data))
        table_dict_time = {}
        string_data = ""
        i = 0
        table_dict_time[""] = self.rows_head
        self.kpi_results = []

        for size in self.file_sizes:
            for d in self.directions:
                list_data = []
                for b in self.bands:
                    for data in result_data.values():
                        data_time = data['time']
                        if data_time.count(0) == 0:
                            Min = min(data_time)
                            Max = max(data_time)
                            Sum = int(sum(data_time))
                            Len = len(data_time)
                            Avg = round(Sum / Len, 2)
                        elif data_time.count(0) == len(data_time):
                            Min = "-"
                            Max = "-"
                            Avg = "-"
                        else:
                            data_time = [i for i in data_time if i != 0]
                            Min = min(data_time)
                            Max = max(data_time)
                            Sum = int(sum(data_time))
                            Len = len(data_time)
                            Avg = round(Sum / Len, 2)

                        string_data = "Min=" + str(Min) + ",Max=" + str(Max) + ",Avg=" + str(Avg) + " (sec)"

                        if data["band"] == b and data["direction"] == d and data["file_size"] == size:
                            # print("download_upload_time_table - data:{data}".format(data=data))
                            list_data.append(string_data)

                table_dict_time[self.column_head[i]] = list_data
                i = i + 1
                self.kpi_results.append(list_data)

        return table_dict_time

    def generate_graph_time(self, result_data, x_axis, band, size):
        '''Method for generating graph for time'''

        num_stations = result_data[1]["num_stations"]
        dataset = []
        labels = []
        color = []
        graph_name = ""
        graph_description = ""
        count = 0
        handles = []
        for data in result_data.values():
            if data["band"] == band and data["file_size"] == size and data["direction"] == "Download":
                dataset.append(data["time"])
                labels.append("Download")

                # Adding red bar if client unable to download/upload file
                color_list = []
                # converting minutes in seconds
                duration = data["duration"] * 60
                for i in data["time"]:
                    if i < duration:
                        color_list.append("orange")
                    else:
                        color_list.append("red")
                if color_list.count("red") == 0:
                    handles.append(mpatches.Patch(color='orange', label='Download <= threshold time'))
                    num_col = 1
                    box = (1, 1.15)
                else:
                    handles.append(mpatches.Patch(color='orange', label='Download <= threshold time'))
                    handles.append(mpatches.Patch(color='red', label='Download > threshold time'))
                    num_col = 2
                    box = (1, 1.15)
                color.append(color_list)
                graph_name = "File size " + size + " " + str(
                    num_stations) + " Clients " + band + "-File Download Times(secs)"
                fail_count = len([i for i in data["time"] if i > (data["duration"] * 60)])
                graph_description = "Out of " + str(data["num_stations"]) + " clients, " + str(
                    data["num_stations"] - fail_count) + " are able to download " + "within " + str(
                    data["duration"]) + " min."
                count = count + 1
            if data["band"] == band and data["file_size"] == size and data["direction"] == "Upload":
                dataset.append(data["time"])
                labels.append("Upload")

                # Adding red bar if client unable to download/upload file
                color_list = []
                duration = data["duration"] * 60
                for i in data["time"]:
                    if i < duration:
                        color_list.append("blue")
                    else:
                        color_list.append("red")
                if color_list.count("red") == 0:
                    handles.append(mpatches.Patch(color='blue', label='Upload <= threshold time'))
                    num_col = 1
                    box = (1, 1.15)
                else:
                    handles.append(mpatches.Patch(color='blue', label='Upload <= threshold time'))
                    handles.append(mpatches.Patch(color='red', label='Upload < threshold time'))
                    num_col = 2
                    box = (1, 1.15)
                color.append(color_list)

                graph_name = "File size " + size + " " + str(
                    num_stations) + " Clients " + band + "-File Upload Times(secs)"
                fail_count = len([i for i in data["time"] if i > (data["duration"] * 60)])
                graph_description = graph_description + "Out of " + str(data["num_stations"]) + " clients, " + str(
                    data["num_stations"] - fail_count) + " are able to upload " + "within " + str(
                    data["duration"]) + " min."
                count = count + 1
        if count == 2:
            graph_name = "File size " + size + " " + str(
                num_stations) + " Clients " + band + "-File Download and Upload Times(secs)"
            handles = []
            for i in labels:
                if i == "Upload":
                    c = "blue"
                else:
                    c = "orange"
                handles.append(mpatches.Patch(color=c, label=i + " <= threshold time"))
            num_col = 2
            box = (1, 1.15)
            if (color[0].count("red") >= 1) or (color[1].count("red") >= 1):
                num_col = 3
                box = (1, 1.15)
                if labels[0] == "Download":
                    handles.append(mpatches.Patch(color='red', label='Download/Upload > threshold time'))
                else:
                    handles.append(mpatches.Patch(color='red', label='Upload/Download > threshold time'))

        self.report.set_obj_html(graph_name, graph_description)
        self.report.build_objective()
        image_name = "image" + band + size
        x_axis_name = "Stations"
        y_axis_name = "Time in seconds"
        self.bar_graph(x_axis, image_name, dataset, color, labels, x_axis_name, y_axis_name, handles, ncol=num_col, box=box, fontsize=12)

    def generate_graph_throughput(self, result_data, x_axis, band, size):
        '''Method for generating graph for time'''

        num_stations = result_data[1]["num_stations"]
        dataset = []
        labels = []
        color = []
        graph_name = ""
        graph_description = ""
        count = 0
        for data in result_data.values():
            if data["band"] == band and data["file_size"] == size and data["direction"] == "Download":
                dataset.append(data["throughput"])
                labels.append("Download")
                color.append("Orange")
                graph_name = "File size " + size + " " + str(
                    num_stations) + " Clients " + band + "-File Download Throughput(MB)"
                graph_description = str(data["num_stations"] - data["time"].count(0)) + \
                    " clients are able to download " + data["file_size"] + " file."
                count = count + 1
            if data["band"] == band and data["file_size"] == size and data["direction"] == "Upload":
                dataset.append(data["throughput"])
                labels.append("Upload")
                color.append("Blue")
                graph_name = "File size " + size + " " + str(
                    num_stations) + " Clients " + band + "-File Upload Throughput(MB)"
                graph_description = graph_description + str(data["num_stations"] - data["time"].count(0)) + \
                    " clients are able to upload " + data["file_size"] + " file."
                count = count + 1
        if count == 2:
            graph_name = "File size " + size + " " + str(
                num_stations) + " Clients " + band + "-File Download and Upload Throughput(MB)"

        self.report.set_obj_html(graph_name, graph_description)
        self.report.build_objective()
        image_name = "image" + band + size + "throughput"
        x_axis_name = "Stations"
        y_axis_name = "Throughput in MB"
        box = (1.1, 1.05)
        self.bar_graph(x_axis, image_name, dataset, color, labels, x_axis_name, y_axis_name, handles=None, ncol=1, box=box, fontsize=None)

    def bar_graph(self, x_axis, image_name, dataset, color, labels, x_axis_name, y_axis_name, handles, ncol, box, fontsize):
        '''This Method will plot bar graph'''

        graph = lf_bar_graph(_data_set=dataset,
                             _xaxis_name=x_axis_name,
                             _yaxis_name=y_axis_name,
                             _xaxis_categories=x_axis,
                             _label=labels,
                             _graph_image_name=image_name,
                             _figsize=(18, 6),
                             _color=color,
                             _show_bar_value=False,
                             _xaxis_step=None,
                             _legend_handles=handles,
                             _color_edge=None,
                             _text_rotation=40,
                             _legend_loc="upper right",
                             _legend_box=box,
                             _legend_ncol=ncol,
                             _legend_fontsize=fontsize,
                             _enable_csv=True)

        graph_png = graph.build_bar_graph()

        logger.info("graph name {}".format(graph.graph_image_name))

        self.report.set_graph_image(graph_png)
        # need to move the graph image to the results
        self.report.move_graph_image()
        # the graph is an interactive chart (markup), so the csv is named after the graph
        self.report.set_csv_filename(graph.graph_image_name + ".csv")
        self.report.move_csv_file()

        self.report.build_graph()

    def generate_graph(self, result_data):
        '''This method will generate bar graph of time and throughput'''

        x_axis = []
        for i in range(1, self.num_stations + 1, 1):
            x_axis.append(i)

        for b in self.bands:
            for size in self.file_sizes:
                self.generate_graph_time(result_data, x_axis, b, size)
                # self.generate_graph_throughput(result_data, x_axis, b, size)

    def add_live_view_images_to_report(self):
        """
        This function looks for throughput and RSSI images for each floor
        in the 'live_view_images' folder within `self.result_dir`.
        It waits up to **60 seconds** for each image. If an image is found,
        it's added to the `report` on a new page; otherwise, it's skipped.
        """
        for floor in range(0, int(self.total_floors)):
            ftp_img_path = os.path.join(self.result_dir, "live_view_images", f"ftp_{self.test_name}_{floor + 1}.png")
            # the WebGUI uploads the live view screenshot when the test ends; wait up to 60 seconds for it
            deadline = time.time() + 60
            while not os.path.exists(ftp_img_path) and time.time() < deadline:
                time.sleep(1)
            if not os.path.exists(ftp_img_path):
                # the report is still generated, with a note in place of the missing image
                logger.warning("Live view image not found within 60 seconds: %s", ftp_img_path)
                self.report.set_custom_html(
                    f'<p><i>FTP heatmap (Floor {floor + 1}) is not available - the capture may '
                    'have failed or the browser was closed before it was uploaded.</i></p>')
                self.report.build_custom()
                continue
            self.report.set_custom_html('<div style="page-break-before: always;"></div>')
            self.report.build_custom()
            # embedded in the page, as the report is a self-contained file
            with open(ftp_img_path, "rb") as image_file:
                image_base64 = base64.b64encode(image_file.read()).decode("ascii")
            self.report.set_custom_html(f"<div class='chart-card'><img src='data:image/png;base64,{image_base64}' alt='' /></div>")
            self.report.build_custom()

    def build_single_graph(self, client_list, data, graph_name, title, x_label, color, direction):
        """Helper: Build a horizontal bar graph and attach to report.
        Parameters
        client_list : list
            List of client names to be displayed on the y-axis.
        data : list
            Numerical data values corresponding to each client in `client_list`.
        graph_name : str
            Filename for saving the generated graph image.
        title : str
            Title of the graph to be displayed at the top.
        x_label : str
            Label for the x-axis (typically representing the metric being measured).
        color : str or tuple
            Color specification for the bars (e.g., hex code, named color, or RGB tuple).
        direction : str
            Direction of the FTP operation, e.g., "Download" or "Upload".
"""
        x_fig_size = 18
        num_clients = len(self.real_client_list1) if self.real_client_list1 else len(client_list)
        y_fig_size = num_clients * .5 + 4
        client_display_names = [str(entry).split(" ")[-1] for entry in client_list]
        graph = lf_bar_graph_horizontal(
            _data_set=[data],
            _xaxis_name=x_label,
            _yaxis_name="Client names",
            _yaxis_categories=client_display_names,
            _yaxis_label=client_display_names,
            _yaxis_step=1,
            _yticks_font=8,
            _yticks_rotation=None,
            _graph_title=title,
            _title_size=16,
            _figsize=(x_fig_size, y_fig_size),
            _legend_loc="best",
            _legend_box=(1.0, 1.0),
            _color_name=[color],
            _show_bar_value=True,
            _enable_csv=True,
            _graph_image_name=graph_name,
            _color_edge=['black'],
            _color=[color],
            _label=[direction]
        )

        graph_png = graph.build_bar_graph_horizontal()
        logger.info(f"Graph generated: {graph.graph_image_name}")

        self.report.set_graph_image(graph_png)
        self.report.move_graph_image()
        self.report.set_csv_filename(graph.graph_image_name + ".csv")
        self.report.move_csv_file()
        self.report.build_graph()

    def build_graphs_and_table(self, coord, rotation, robot_info, client_list):
        """Build graphs (URL + Avg Time) and table for one coordinate/rotation.
        Parameters
        coord : str
            Coordinate identifier for the test location .
            Displayed as a section header in the report.
        rotation : str or None
            Rotation value associated with the coordinate. If provided and rotations are enabled,
            it is included in the section header.
        robot_info : dict
            Dictionary containing per-client test data collected by the robot.
        client_list : list
            Ordered list of client names corresponding to the values in `robot_info`.
        """
        url_data_robo = robot_info['url_data']
        uc_avg_robo = robot_info['uc_avg']
        uc_min_robo = robot_info['uc_min']
        uc_max_robo = robot_info['uc_max']
        mode_list_robo = robot_info['mode_list']
        ssid_list_robo = robot_info['ssid_list']
        channel_list_robo = robot_info['channel_list']
        mac_id_list_robo = robot_info['mac_id_list']
        bytes_rd_robo = robot_info['bytes_rd']
        rx_rate_robo = robot_info['rx_rate']
        total_err_robo = robot_info['total_err']

        rotation_suffix = f"_{rotation}" if rotation else ""
        coord_label = f"<h2>Coordinate: {coord}</h2>"
        if self.rotation_enabled:
            coord_label = f"<h2>Coordinate: {coord}{', Rotation: ' + str(rotation) if rotation else ''}</h2>"
        self.report.set_custom_html(coord_label)
        self.report.build_custom()

        # Graph 1: URL Count
        self.report.set_obj_html(
            _obj_title=f"No of times file {self.direction}",
            _obj=(f"The below graph represents number of times a file {self.direction} for each client "
                  f"(WiFi) traffic. X-axis shows 'No of times file {self.direction}' and Y-axis shows Client names.")
        )
        self.report.build_objective()
        self.build_single_graph(
            client_list=client_list,
            data=url_data_robo,
            graph_name=f"Total-url_ftp_{coord}{rotation_suffix}",
            title=f"No of times file {self.direction} (Count)",
            x_label=f"No of times file {self.direction}",
            color="orange",
            direction=self.direction
        )

        # Graph 2: Average Time
        self.report.set_obj_html(
            _obj_title=f"Average time taken to {self.direction} file",
            _obj=(f"The below graph represents average time taken to {self.direction} for each client "
                  f"(WiFi) traffic. X-axis shows 'Average time taken to {self.direction}' and Y-axis shows Client names.")
        )
        self.report.build_objective()
        self.build_single_graph(
            client_list=client_list,
            data=uc_avg_robo,
            graph_name=f"Avg-time_ftp_{coord}{rotation_suffix}",
            title=f"Average time taken to {self.direction} file",
            x_label=f"Average time taken to {self.direction} file in ms",
            color="steelblue",
            direction=self.direction
        )

        self.report.set_obj_html(
            "File Download Time (sec)",
            "The below table provides minimum, maximum and average time taken by clients to download a file (seconds)"
        )
        self.report.build_objective()

        table_data = {
            "Minimum": [str(round(min(uc_min_robo) / 1000, 1))],
            "Maximum": [str(round(max(uc_max_robo) / 1000, 1))],
            "Average": [str(round((sum(uc_avg_robo) / len(client_list)) / 1000, 1))]
        }

        df = pd.DataFrame(table_data)
        self.report.set_table_dataframe(df)
        self.report.build_table()

        self.report.set_table_title("Overall Results")
        self.report.build_table_title()

        dataframe = {
            " Clients": client_list,
            " MAC ": mac_id_list_robo,
            " Channel": channel_list_robo,
            " SSID ": ssid_list_robo,
            " Mode": mode_list_robo,
            " No of times File downloaded ": url_data_robo,
            " Time Taken to Download file (ms)": uc_avg_robo,
            " Bytes-rd (Mega Bytes)": bytes_rd_robo,
            " RX RATE (Mbps) ": rx_rate_robo,
            "Failed Urls": total_err_robo
        }
        dataframe1 = pd.DataFrame(dataframe)
        self.report.set_table_dataframe(dataframe1)
        self.report.build_table()

    def build_test_configuration_card(self, test_setup_info, duration, no_of_stations, total_devices="", all_devices_names=None, device_type=None):
        """Builds Test Configuration info card and Device Summary card at the end of the report."""

        formatted_duration = duration
        try:
            dur_sec = int(self.traffic_duration)
            formatted_duration = f"{dur_sec // 3600:02d}:{(dur_sec % 3600) // 60:02d}:{dur_sec % 60:02d}"
        except Exception:
            pass

        config_items = {}
        if self.test_name:
            config_items["Test Name"] = self.test_name
        if "AP Name" in test_setup_info and test_setup_info["AP Name"]:
            config_items["AP Name"] = test_setup_info["AP Name"]
        elif self.ap_name and self.ap_name != "None":
            config_items["AP Name"] = self.ap_name
        # DUT SSID: the SSID(s) the clients were actually connected to, as reported by the port manager
        # (self.ssid_list, filled from /ports/all/); falls back to the configured SSID if none was reported.
        # Values may themselves be comma-separated (e.g. "Testing_wpa2," or ",Testing_wpa2"), so every value is
        # split on commas and empty/placeholder parts are dropped: one SSID is shown without any comma.
        # Placeholders include "<unknown ssid>" (reported for a port with no SSID, e.g. a wired or disconnected
        # client); left in, the browser treats it as an HTML tag and only ", Testing_wpa2" is visible.

        def extract_unique_ssids(values):
            """Split comma-separated SSID values, strip whitespace, drop empty/placeholder entries, and return unique SSIDs."""
            ssids = []
            for value in values:
                for part in str(value).split(","):
                    part = part.strip()
                    is_placeholder = part.lower() in ("-", "na", "none", "[blank]") or (part.startswith("<") and part.endswith(">"))
                    if part and not is_placeholder and part not in ssids:
                        ssids.append(part)
            return ssids

        dut_ssids = extract_unique_ssids(self.ssid_list or [])
        if not dut_ssids:
            dut_ssids = extract_unique_ssids([test_setup_info.get("SSID") or ""])
        if not dut_ssids:
            dut_ssids = extract_unique_ssids([self.ssid or ""])
        if dut_ssids:
            config_items["DUT SSID"] = ", ".join(dut_ssids)
        if "Security" in test_setup_info and test_setup_info["Security"]:
            config_items["Security"] = test_setup_info["Security"]
        elif self.security and self.security != "None":
            config_items["Security"] = self.security
        if "Configuration" in test_setup_info:
            config_items["Configuration"] = test_setup_info["Configuration"]
        if total_devices:
            config_items["No of Devices"] = f"Total ({no_of_stations})" + total_devices
        elif "No of Devices" in test_setup_info:
            config_items["No of Devices"] = str(test_setup_info["No of Devices"])
        else:
            config_items["No of Devices"] = str(no_of_stations)
        config_items["File size"] = self.file_size
        config_items["File location"] = "/home/lanforge"
        config_items["Traffic Direction"] = self.direction
        # a continuous robot run is measured per cycle, not for a fixed traffic duration
        if not self.is_continuous_run:
            config_items["Traffic Duration (hh:mm:ss)"] = formatted_duration
        for key in ("Robot IP", "Coordinates", "Rotations", "Total Cycles",
                    "IoT Test name", "Iot Device List", "IoT Iterations", "IoT Delay (s)", "IoT Increment"):
            if key in test_setup_info:
                config_items[key] = test_setup_info[key]
        self.report.build_info_card(
            title="Test Configuration",
            items=[{"label": label, "value": value} for label, value in config_items.items()])

        # Device Summary Card (pie chart with device type breakdown)
        if self.clients_type == "Real" and all_devices_names:
            self.report.build_device_summary_card(
                [{"name": name.split("(")[0], "platform": platform}
                 for name, platform in zip(all_devices_names, device_type)])

    def get_bandsteering_stats(self):
        """
        Generate Band Steering statistics and report for each device.

        This function processes per-device connection data to:
        - Detect BSSID transitions (band steering events)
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
            - from_coordinate (optional)
            - to_coordinate (optional)

        Behavior:
            - Only considers BSSID changes within the configured BSSID list (self.bssids)
            - Ignores consecutive duplicate BSSID entries
            - Skips table generation if no valid band steering events are found
            - Always generates a graph (even if counts are zero)

        Output:
            Adds bandstreering statistics to the report for each device, including:
            - Bar graph of BSSID change counts per device
            - Table of band steering transitions (if available)
        """

        data = self.individual_device_data
        for dev_name, df in data.items():

            if df.empty:
                continue

            rename_map = {
                "timestamp": "TIMESTAMP",
                "from_coordinate": "From Coordinate",
                "to_coordinate": "To Coordinate",
            }
            df = df.rename(columns=rename_map)

            allowed_bssids = set(self.bssids)
            # Create a mask to detect valid BSSID transitions:
            # - BSSID changes compared to previous row
            # - BSSID belongs to configured list
            mask = (
                (df["BSSID"] != df["BSSID"].shift()) &
                (df["BSSID"].isin(allowed_bssids))
            )

            skip_table = not mask.any()

            if skip_table:
                # Initialize all BSSID counts to zero if no events found
                bssid_counts = {bssid: 0 for bssid in self.bssids}
            else:
                # Extract filtered data where BSSID transitions occurred
                bssid_list = df.loc[mask, "BSSID"].tolist()
                channel_list = df.loc[mask, "Channel"].tolist()
                timestamp_list = df.loc[mask, "TIMESTAMP"].tolist()

                bssid_counts = Counter(bssid_list)

            from_coordinate_list = (
                df.loc[mask, "From Coordinate"].tolist()
                if "From Coordinate" in df.columns and not skip_table else []
            )
            to_coordinate_list = (
                df.loc[mask, "To Coordinate"].tolist()
                if "To Coordinate" in df.columns and not skip_table else []
            )
            # Ensure all configured BSSIDs are present in final count (default = 0)
            final_bssid_counts = {
                bssid: bssid_counts.get(bssid, 0)
                for bssid in self.bssids
            }

            x_axis = list(final_bssid_counts.keys())
            y_axis = [[float(v)] for v in final_bssid_counts.values()]
            self.report.set_obj_html(
                _obj_title=f"BSSID Change Count Of The Client {dev_name}",
                _obj=" "
            )
            self.report.build_objective()

            graph = lf_bar_graph(
                _data_set=y_axis,
                _xaxis_name="BSSID",
                _yaxis_name="Number of Changes",
                _xaxis_categories=[""],
                _xaxis_label=x_axis,
                _graph_image_name=f"bssid_change_count_{dev_name}",
                _label=x_axis,
                _xaxis_step=1,
                _graph_title=f"BSSID change count for device : {dev_name}",
                _title_size=16,
                _bar_width=0.15,
                _figsize=(18, 6),
                _dpi=96,
                _show_bar_value=True,
                _enable_csv=True,
            )

            graph_png = graph.build_bar_graph()
            self.report.set_graph_image(graph_png)
            self.report.move_graph_image()
            self.report.set_csv_filename(graph.graph_image_name + ".csv")
            self.report.move_csv_file()
            self.report.build_graph()

            # If no band steering events, show informational message
            if skip_table:
                self.report.set_obj_html(
                    _obj_title=f"Band Steering Results for {dev_name}",
                    _obj="No band steering events observed for the configured BSSID list."
                )
                self.report.build_objective()
                continue

            self.report.set_obj_html(
                _obj_title=f"Band Steering Results for {dev_name}",
                _obj=" "
            )
            self.report.build_objective()

            table_df = pd.DataFrame({
                "Timestamp": timestamp_list,
                "BSSID": bssid_list,
                "Channel": channel_list,
                "From Coordinate": from_coordinate_list,
                "To Coordinate": to_coordinate_list
            })

            self.report.set_table_dataframe(table_df)
            self.report.build_table()

    def resolve_wifi_analysis_device_names(self, devices):
        """Map each wifi-analysis device (a LANforge port name) to its display name."""
        port_to_name = {}
        if hasattr(self, 'input_devices_list') and hasattr(self, 'real_client_list'):
            # real_client_list is empty when run from lf_mixed_traffic, which only fills real_client_list1
            for port_name, entry in zip(self.input_devices_list, (self.real_client_list or self.real_client_list1)):
                parts = entry.split(" ")
                if parts and parts[-1]:
                    port_to_name[port_name] = parts[-1]

        return [port_to_name.get(port_name, port_name) for port_name in devices]

    def start_wifi_analysis(self, host, port, device_list, ssid=None):
        """Starts live Wi-Fi message monitoring (ClientAnalysis) for the devices under test.
        If no device can be resolved, it logs a warning and skips the analysis instead of
        stopping the test.

        Args:
            host (str): LANforge manager IP.
            port (int): LANforge GUI REST port.
            device_list (list): port names of the devices under test, e.g. ["1.10.wlan0"].
            ssid (str): not used (ClientAnalysis does not take an SSID); accepted for compatibility.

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
            self.wifi_analysis_start_time = int(time.time() * 1000)
            logger.info("Wi-Fi connectivity analysis started for devices: %s", device_list)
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
            logger.info("Wi-Fi connectivity analysis completed: %s", self.wifi_analysis_stats)
        except (Exception, SystemExit) as error:
            logger.warning("Wifi connectivity analysis results could not be collected: %s", error)

    def add_wifi_analysis_to_report(self, report):
        """Append the wifi connectivity event summary graph and stats table to the report."""
        wifi_analysis_log = getattr(self, 'wifi_analysis_log', None)
        if wifi_analysis_log and os.path.exists(wifi_analysis_log):
            try:
                shutil.copy(wifi_analysis_log, os.path.join(report.path_date_time, "wifi_analysis_messages.json"))
            except OSError as error:
                logger.warning("Wifi analysis messages could not be copied to the report folder: %s", error)
        if not getattr(self, 'wifi_analysis_stats', None) or not getattr(self, 'wifi_analysis', None):
            return
        try:
            devices, connect_attempt, disconnected, scanning, association_rejection, connected, remarks, cx_time = \
                ClientAnalysis.stats_to_lists(self.wifi_analysis_stats)
            devices = self.resolve_wifi_analysis_device_names(devices)

            categories = ["Disconnected", "Scans", "Association Attempts", "Association Rejected", "Connected"]
            totals = [sum(disconnected), sum(scanning), sum(connect_attempt), sum(association_rejection), sum(connected)]
            colors = ['#e67e22', '#1e824c', '#2980b9', '#8e44ad', '#27ae60']

            report.set_obj_html(
                _obj_title="Client Connectivity Event Summary",
                _obj="This graph summarizes connection-related events observed during the FTP test. "
                     "These metrics provide insight into client stability and wireless connectivity performance.")
            report.build_objective()

            graph = lf_bar_graph(_data_set=[totals],
                                 _xaxis_name="",
                                 _yaxis_name="Count",
                                 _xaxis_categories=categories,
                                 _graph_image_name="wifi_connectivity_status",
                                 _label=["Client Connectivity Status"],
                                 _graph_title="Client Connectivity Status",
                                 _title_size=16,
                                 _color_edge='black',
                                 _bar_width=0.5,
                                 _figsize=(10, 6),
                                 _legend_loc="best",
                                 _dpi=96,
                                 _show_bar_value=True,
                                 _enable_csv=True,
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
        except Exception as e:
            logger.warning("Wifi connectivity analysis could not be added to the report: %s", e)

    # Score band -> (label, color): Excellent 90-100, Good 80-89, Average 70-79, Poor <70.
    SCORE_RATING_BANDS = [(90, "Excellent", "#1e7e34"), (80, "Good", "#28a745"),
                          (70, "Average", "#f1c40f"), (0, "Poor", "#e74c3c")]

    @classmethod
    def classify_score_rating(cls, score):
        """Maps a numeric score (0-100) to a (label, color) rating using SCORE_RATING_BANDS."""
        for threshold, label, color in cls.SCORE_RATING_BANDS:
            if score >= threshold:
                return label, color
        return cls.SCORE_RATING_BANDS[-1][1], cls.SCORE_RATING_BANDS[-1][2]

    def build_ftp_client_scores(self, url_data, uc_avg, total_err):
        """Computes Download Score (0-5), Time Stability Score (0-5), Reliability Score (0-5),
        Final Score (%) and Rating according to QA specification."""
        max_dl = max([int(x) for x in url_data]) if url_data else 0
        # Group average download time over all clients, including clients with zero downloads.
        all_times = [float(t) for t in uc_avg]
        group_avg = sum(all_times) / len(all_times) if all_times else 0.0

        dl_scores, time_scores, rel_scores, final_pcts, ratings = [], [], [], [], []
        for dl, t, err in zip(url_data, uc_avg, total_err):
            dl_val = int(dl)
            t_val = float(t)
            err_val = int(err)

            # Download Score (0-5, 70% weight)
            dl_s = round((dl_val / max_dl * 5.0), 2) if max_dl > 0 and dl_val > 0 else 0.0
            # Reliability Score (0-5, 10% weight)
            rel_s = max(0.0, min(5.0, round(5.0 - (err_val * 0.1), 1))) if dl_val > 0 else 5.0
            # Average Download Time Stability (0-5, 20% weight), for every client:
            # if group average < client average, (group average / client average) * 5; otherwise 5.
            if group_avg < t_val:
                time_s = round((group_avg / t_val) * 5.0, 2)
            else:
                time_s = 5.0

            final_s = (dl_s * 0.70) + (time_s * 0.20) + (rel_s * 0.10)
            final_pct = int(round((final_s / 5.0) * 100))
            label, _ = self.classify_score_rating(final_pct)

            dl_scores.append(dl_s)
            time_scores.append(time_s)
            rel_scores.append(rel_s)
            final_pcts.append(final_pct)
            ratings.append(label)

        return dl_scores, time_scores, rel_scores, final_pcts, ratings

    def build_test_summary(self, platforms, url_data, direction="Download", overall_rating=None):
        """Builds the QA-format "Test Summary" bullets for the FTP report. The wording follows the
        template agreed with the QA team; every number/phrase is derived from this test's own results.

        Args:
            platforms: platform name ("Android"/"Windows"/"Linux"/"Mac") per client, aligned with url_data.
            url_data: successful transfer count per client.
            direction: "Download" or "Upload".

        Returns:
            A list of plain strings, in the order they should be displayed.
        """
        summary = []
        counts = [int(x) for x in url_data]
        total = len(counts)
        if not total:
            return summary

        action = (direction or "Download").lower()
        action_plural = action + "s"

        def plural(n, word):
            return "{} {}{}".format(n, word, "" if n == 1 else "s")

        # 1. Number of clients and the platforms involved.
        platform_order = ["Android", "Windows", "Linux", "Mac"]
        present = [p for p in platform_order if p in platforms]
        if len(present) > 1:
            plat_text = "{}, and {}".format(", ".join(present[:-1]), present[-1]) if len(present) > 2 \
                else " and ".join(present)
            summary.append("The test was conducted with {} across {} platforms.".format(
                plural(total, "Wi-Fi client"), plat_text))
        elif present:
            summary.append("The test was conducted with {} on the {} platform.".format(
                plural(total, "Wi-Fi client"), present[0]))
        else:
            summary.append("The test was conducted with {}.".format(plural(total, "Wi-Fi client")))

        # 2. How many clients completed transfers vs. recorded none.
        completed = sum(1 for c in counts if c > 0)
        failed = total - completed
        if completed == total:
            client_label = "The client" if total == 1 else "Both clients" if total == 2 else "All {} clients".format(total)
            summary.append("{} completed FTP {}.".format(client_label, action_plural))
        elif completed == 0:
            if total == 1:
                summary.append("The client did not record any successful FTP {}.".format(action_plural))
            else:
                client_label = "Neither client" if total == 2 else "None of the {} clients".format(total)
                summary.append("{} recorded any successful FTP {}.".format(client_label, action_plural))
        else:
            summary.append("{} completed FTP {}, while {} recorded no successful {}.".format(
                plural(completed, "client"), action_plural, plural(failed, "client"), action_plural))

        # 3. Spread of results across clients (range is over clients that had successful transfers).
        #    A "from X to Y" range is only shown when X and Y differ; a single successful client or
        #    clients with identical counts are described in words instead of a range like "5 to 5".
        successful = [c for c in counts if c > 0]
        if successful and total == 1:
            summary.append("The single client recorded {}.".format(plural(successful[0], "successful " + action)))
        elif len(successful) == 1:
            summary.append("Successful FTP {} came from a single client, which recorded {}.".format(
                action_plural, plural(successful[0], "successful " + action)))
        elif successful:
            low, high = min(successful), max(successful)
            mean = sum(counts) / float(total)
            cv = (sum((c - mean) ** 2 for c in counts) / total) ** 0.5 / mean if mean else 0.0
            if low == high and failed == 0:
                summary.append("FTP performance was uniform across clients, with each of the {} recording {}.".format(
                    plural(total, "client"), plural(low, "successful " + action)))
            elif low == high:
                summary.append("{} out of {} completed FTP {}, each recording {}.".format(
                    len(successful), plural(total, "client"), action_plural, plural(low, "successful " + action)))
            else:
                if cv >= 0.5:
                    variation = "varied significantly"
                elif cv >= 0.2:
                    variation = "varied moderately"
                else:
                    variation = "was fairly consistent"
                summary.append("FTP performance {} across clients, with successful {} ranging from {} to {} per client.".format(
                    variation, action_plural, low, high))

        # 4. OS-wise comparison, using each OS's best individual client (not the OS's combined total).
        #    Several OSes -> the OS whose best client has the most successful transfers, and the next OS.
        #    One OS       -> only that OS, with the highest count recorded by a single client.
        #    Single client -> that client's OS and count (or that it recorded none).
        os_best = {}
        os_clients = {}
        for i, c in enumerate(counts):
            os_type = platforms[i] if i < len(platforms) and platforms[i] else "Unknown"
            os_best[os_type] = max(os_best.get(os_type, 0), c)
            os_clients[os_type] = os_clients.get(os_type, 0) + 1
        # How many clients of each OS share that OS's best count (e.g. Windows 8, 8 -> 2).
        os_best_n = {p: sum(1 for i, c in enumerate(counts)
                            if c == os_best[p] and (platforms[i] if i < len(platforms) and platforms[i] else "Unknown") == p)
                     for p in os_best}
        number_words = {2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight", 9: "nine", 10: "ten"}

        def format_os_name(os_type):
            """Return a human-readable OS name, mapping 'Unknown' to 'unknown-OS'."""
            return "unknown-OS" if os_type == "Unknown" else os_type

        def format_os_client_label(os_type, capital=False):
            """Format the client-count phrase for an OS (e.g. 'a Windows client', 'both Windows clients')."""
            name, n_best, n_all = format_os_name(os_type), os_best_n[os_type], os_clients[os_type]
            if n_all == 1:
                label = "the {} client".format(name)
            elif n_best == 1:
                label = "{} {} client".format("an" if name[0].lower() in "aeiou" else "a", name)
            elif n_best == n_all:
                label = "both {} clients".format(name) if n_all == 2 else "all {} {} clients".format(n_all, name)
            else:
                label = "{} {} clients".format(number_words.get(n_best, n_best), name)
            return label[0].upper() + label[1:] if capital else label

        def format_os_transfer_detail(os_type):
            """Format the best transfer count for an OS, appending 'each' when multiple clients tied."""
            return plural(os_best[os_type], action) + (" each" if os_best_n[os_type] > 1 else "")

        if total == 1:
            os_type = next(iter(os_best))
            client_label = "the client" if os_type == "Unknown" else "the {} client".format(os_type)
            if successful:
                summary.append("As the only client in the test, {} recorded the highest number of successful {} "
                               "({}).".format(client_label, action_plural, plural(os_best[os_type], action)))
            else:
                summary.append("No OS-wise comparison is available, as {} was the only client in the test and recorded "
                               "no successful {}.".format(client_label, action_plural))
        elif successful and len(os_best) == 1:
            os_type = next(iter(os_best))
            if os_type == "Unknown":
                summary.append("The highest number of successful {} recorded by a single client was {}.".format(
                    action_plural, os_best[os_type]))
            else:
                summary.append("All clients ran on {}, and the highest number of successful {} recorded by "
                               "a single {} client was {}.".format(os_type, action_plural, os_type, os_best[os_type]))
        elif successful and len(os_best) > 1:
            ranked_os = sorted(os_best, key=lambda p: os_best[p], reverse=True)
            ranked_os = [p for p in ranked_os if os_best[p] > 0]
            first = ranked_os[0]
            if len(ranked_os) == 1 and os_clients[first] == 1:
                summary.append("Only {} recorded successful FTP {} ({}).".format(
                    format_os_client_label(first), action_plural, format_os_transfer_detail(first)))
            elif len(ranked_os) == 1:
                summary.append("Only {} clients recorded successful FTP {}, and the highest number recorded by "
                               "a single {} client was {}.".format(
                                   format_os_name(first), action_plural, format_os_name(first), os_best[first]))
            else:
                second = ranked_os[1]
                if os_best[first] == os_best[second]:
                    summary.append("{} and {} recorded the same, highest number of successful {}: {} each.".format(
                        format_os_client_label(first, capital=True), format_os_client_label(second), action_plural,
                        plural(os_best[first], action)))
                else:
                    summary.append("{} recorded the highest number of successful {} ({}), followed by {} ({}).".format(
                        format_os_client_label(first, capital=True), action_plural, format_os_transfer_detail(first),
                        format_os_client_label(second), format_os_transfer_detail(second)))

        # 5. Connectivity stability (wifi analysis) and packet loss (background ping).
        conn_text = None
        wifi_analysis_stats = getattr(self, 'wifi_analysis_stats', None)
        if wifi_analysis_stats:
            try:
                devices, connect_attempt, disconnected, scanning, association_rejection, connected, remarks, cx_time = \
                    ClientAnalysis.stats_to_lists(wifi_analysis_stats)
                if devices:
                    total_disconnects = sum(disconnected)
                    if total_disconnects == 0:
                        conn_text = "All clients maintained stable wireless connectivity during the test"
                    else:
                        stable_clients = sum(1 for d in disconnected if d == 0)
                        if stable_clients >= len(devices) / 2.0:
                            conn_text = "Most clients maintained stable wireless connectivity during the test"
                        else:
                            conn_text = "Only some clients maintained stable wireless connectivity during the test"
            except Exception as e:
                logger.warning("Key findings connectivity bullet could not be computed: %s", e)

        loss_text = None
        background_ping = getattr(self, 'background_ping', None)
        if background_ping and background_ping.bg_stats:
            loss_values = [row['loss_percent'] for row in background_ping.bg_stats.values() if row.get('sent')]
            if loss_values:
                avg_loss = sum(loss_values) / len(loss_values)
                if avg_loss <= 0:
                    loss_text = "no packet loss"
                elif avg_loss < 2:
                    loss_text = "generally low packet loss"
                elif avg_loss < 10:
                    loss_text = "moderate packet loss"
                else:
                    loss_text = "significant packet loss"

        if conn_text and loss_text:
            summary.append("{}, with {}.".format(conn_text, loss_text))
        elif conn_text:
            summary.append("{}.".format(conn_text))
        elif loss_text:
            summary.append("Clients experienced {} during the test.".format(loss_text))

        # 6. Last line: depends on the same Overall Rating shown in the Overall Test Verdict card.
        overall_lines = {
            "Excellent": "Overall, the AP demonstrated excellent performance.",
            "Good": "Overall, the AP demonstrated good performance with minor {} deviations.".format(action),
            "Average": "Overall, the AP demonstrated average performance with multiple {} deviations.".format(action),
            "Poor": "Overall, the AP demonstrated poor performance, as the expected {} performance was not "
                    "maintained.".format(action),
        }
        if overall_rating in overall_lines:
            summary.append(overall_lines[overall_rating])

        return summary

    def add_test_summary_to_report(self, report, platforms, url_data, direction="Download", overall_rating=None):
        """Appends the "Key Findings" card (see build_test_summary()) to the report as a bulleted list.
        Safe to call unconditionally.
        """
        try:
            summary = self.build_test_summary(platforms, url_data, direction, overall_rating)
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

    # OS shown in the report for the OS of a "<eid> <OS> <name>" client entry
    REPORT_OS_NAMES = {"android": "Android", "Win": "Windows", "Lin": "Linux", "Mac": "Mac"}

    def get_report_clients(self):
        """(client_list, client_names, device_type) of the report: the "<eid> <OS> <name>" entries (station names for
        virtual clients), the names shown for them, and the OS of each real device."""
        if self.clients_type != "Real":
            stations = list(self.station_list)
            return stations, stations, ["Virtual"] * len(stations)
        client_list = self.real_client_list1
        client_names = [entry.split(" ")[-1] for entry in client_list]
        device_type = []
        # real_client_list can be empty when another script runs this test; real_client_list1 has the same entries
        for entry in (self.real_client_list or self.real_client_list1):
            os_name = next((name for key, name in self.REPORT_OS_NAMES.items() if key in entry.split(" ")), None)
            if os_name:
                device_type.append(os_name)
        return client_list, client_names, device_type

    def get_ftp_scores(self):
        """Per-client scores and the overall FTP efficiency and rating of the test."""
        zero_dl_count = sum(1 for count in self.url_data if int(count) == 0)
        dl_scores, time_scores, rel_scores, final_pcts, ratings = self.build_ftp_client_scores(
            self.url_data, self.uc_avg, self.total_err)
        avg_score_pct = int(round(sum(final_pcts) / len(final_pcts))) if final_pcts else 0
        overall_rating_label, overall_rating_color = self.classify_score_rating(avg_score_pct)
        if zero_dl_count > 0 and overall_rating_label == "Excellent":
            overall_rating_label, overall_rating_color = "Good", "#28a745"
        return {'zero_dl_count': zero_dl_count, 'dl_scores': dl_scores, 'time_scores': time_scores, 'rel_scores': rel_scores,
                'final_pcts': final_pcts, 'ratings': ratings, 'avg_score_pct': avg_score_pct,
                'rating': overall_rating_label, 'color': overall_rating_color}

    def get_verdict_summary(self):
        """The overall result of the test as {'rating', 'score'}, for a report that sums up several tests (lf_mixed_traffic.py)."""
        scores = self.get_ftp_scores()
        return {'rating': scores['rating'], 'score': "{}%".format(scores['avg_score_pct'])}

    def add_verdict_to_report(self, report, title="Overall Test Verdict", platforms=None):
        """Adds the verdict card (devices, clients with zero downloads, FTP efficiency and rating) and the Key Findings.
        platforms: the OS of each device, for the Key Findings (default: from the client list)."""
        _, client_names, device_type = self.get_report_clients()
        if platforms is None:
            platforms = device_type
        scores = self.get_ftp_scores()
        zero_dl_count, avg_score_pct = scores['zero_dl_count'], scores['avg_score_pct']
        overall_rating_label, overall_rating_color = scores['rating'], scores['color']

        max_dl_single = max([int(count) for count in self.url_data]) if self.url_data else 0

        # Color-code only the rating text in the Overall Test Verdict card (matching QoS style).
        _rating_colors = {
            "Excellent": "#1a7a2e",   # Dark Green
            "Good": "#4caf50",   # Light Green
            "Average": "#f0c040",   # Yellow
            "Acceptable": "#f0c040",  # Yellow
            "Poor": "#e53935",  # Red
        }
        _rating_color = _rating_colors.get(overall_rating_label, overall_rating_color)
        overall_rating_html = (
            f"<span style='color:{_rating_color}; font-weight:800;'>{overall_rating_label}</span>"
        )

        verdict_items = [
            {"label": "Total Devices Tested", "value": str(len(client_names))},
            {"label": "Clients with Zero Downloads", "value": str(zero_dl_count)},
            {"label": "Maximum Downloads (Single Client)", "value": str(max_dl_single)},
            {"label": "Overall FTP Efficiency", "value": f"{avg_score_pct}%"},
            {"label": "Overall Rating", "value": overall_rating_html},
        ]
        report.build_info_card(
            title=title,
            items=verdict_items
        )

        # Key Findings (QA-format narrative bullets, generated from this test's results)
        self.add_test_summary_to_report(
            report,
            platforms=platforms,
            url_data=self.url_data,
            direction="Download",
            overall_rating=overall_rating_label)

    def add_results_to_report(self, report):
        """Adds the Test Results: File Download Count and Average File Download Time per Wi-Fi Client graphs."""
        _, client_names, _ = self.get_report_clients()
        x_fig_size = 18
        y_fig_size = len(client_names) * .5 + 4

        # Test Results: File Download Count per Wi-Fi Client
        report.set_obj_html(
            _obj_title="Test Results",
            _obj="")
        report.build_objective()

        report.set_obj_html(
            _obj_title="File Download Count per Wi-Fi Client",
            _obj="The graph below illustrates the number of successful file downloads recorded for each Wi-Fi client "
                 "during the test. The X-axis represents the total download count, while the Y-axis lists the individual "
                 "client identifiers.")
        report.build_objective()

        graph = lf_bar_graph_horizontal(_data_set=[self.url_data],
                                        _xaxis_name="Number of times file downloaded",
                                        _yaxis_name="Wireless Clients",
                                        _yaxis_categories=[str(name) for name in client_names],
                                        _yaxis_label=[str(name) for name in client_names],
                                        _yaxis_step=1,
                                        _yticks_font=8,
                                        _yticks_rotation=None,
                                        _graph_title="File Download Count per Wi-Fi Client",
                                        _title_size=16,
                                        _figsize=(x_fig_size, y_fig_size),
                                        _legend_loc="best",
                                        _legend_box=(1.0, 1.0),
                                        _color_name=['orange'],
                                        _show_bar_value=True,
                                        _enable_csv=False,
                                        _graph_image_name="Total-url_ftp",
                                        _color=['#f2994a'],
                                        _label=['Download'])
        graph_png = graph.build_bar_graph_horizontal()
        report.set_graph_image(graph_png)
        report.move_graph_image()
        report.build_graph()

        uc_avg_sec = [round(float(avg_time) / 1000.0, 2) for avg_time in self.uc_avg]
        report.set_obj_html(
            _obj_title="Average File Download Time per Wi-Fi Client",
            _obj="The graph below shows the average time taken by each Wi-Fi client to complete a file download "
                 "during the test. The X-axis represents the average download time, while the Y-axis lists the individual "
                 "client identifiers.")
        report.build_objective()

        graph = lf_bar_graph_horizontal(_data_set=[uc_avg_sec],
                                        _xaxis_name="Average Time Taken to Download file (s)",
                                        _yaxis_name="Wireless Clients",
                                        _yaxis_categories=[str(name) for name in client_names],
                                        _yaxis_label=[str(name) for name in client_names],
                                        _yaxis_step=1,
                                        _yticks_font=8,
                                        _yticks_rotation=None,
                                        _graph_title="Average File Download Time per Wi-Fi Client",
                                        _title_size=16,
                                        _figsize=(x_fig_size, y_fig_size),
                                        _legend_loc="best",
                                        _legend_box=(1.0, 1.0),
                                        _color_name=['steelblue'],
                                        _show_bar_value=True,
                                        _enable_csv=False,
                                        _graph_image_name="ucg-avg_ftp",
                                        _color=['#2f80ed'],
                                        _label=['Download'])
        graph_png = graph.build_bar_graph_horizontal()
        report.set_graph_image(graph_png)
        report.move_graph_image()
        report.build_graph()

    def add_results_table_to_report(self, report, rssi_vals=None):
        """Adds the Overall Tabular Results for all Wi-Fi Clients (one table per group when groups are given).
        rssi_vals: RSSI of each client (default: the one generate_report() used, or read again)."""
        client_list, client_names, _ = self.get_report_clients()
        if rssi_vals is None:
            rssi_vals = getattr(self, 'report_rssi_vals', None) or self.get_rssi_data(client_names)
        scores = self.get_ftp_scores()
        dl_scores, time_scores, rel_scores = scores['dl_scores'], scores['time_scores'], scores['rel_scores']
        final_pcts, ratings = scores['final_pcts'], scores['ratings']

        report.set_table_title("Overall Tabular Results for all Wi-Fi Clients")
        report.build_table_title()

        if self.group_name:
            for key, val in self.group_device_map.items():
                if self.expected_passfail_val or self.csv_name:
                    dataframe = self.generate_dataframe(val, client_list, self.mac_id_list, self.channel_list, self.ssid_list, self.mode_list,
                                                        self.url_data, self.test_input_list, self.uc_avg, self.bytes_rd, self.rx_rate, self.pass_fail_list, self.total_err)
                else:
                    dataframe = self.generate_dataframe(val, client_list, self.mac_id_list, self.channel_list, self.ssid_list,
                                                        self.mode_list, self.url_data, [], self.uc_avg, self.bytes_rd, self.rx_rate, [], self.total_err)

                if dataframe:
                    report.set_obj_html("", "Group: {}".format(key))
                    report.build_objective()
                    dataframe1 = pd.DataFrame(dataframe)
                    report.set_table_dataframe(dataframe1)
                    report.build_table()
        else:
            # OS of each row, taken from the same "<eid> <OS> <name>" entries as the Clients column
            row_device_types = [next((name for key, name in self.REPORT_OS_NAMES.items() if key in entry.split(" ")), "-")
                                for entry in client_list]
            # uc_avg is in milliseconds; the report shows seconds
            avg_download_sec = [round(float(avg_time) / 1000, 2) for avg_time in self.uc_avg]
            dataframe = {
                "Clients": client_names,
                "Device Type": row_device_types,
                "MAC": self.mac_id_list,
                "RSSI": rssi_vals,
                "Channel": self.channel_list,
                "File Downloads": self.url_data,
                "Average Download Time (sec)": avg_download_sec,
                "Bytes-rd (Mega Bytes)": self.bytes_rd,
                "RX RATE (Mbps)": self.rx_rate,
                "Failed Urls": self.total_err,
                "Download Completion Ratio": dl_scores,
                "Average Download Time Stability": time_scores,
                "Transfer Reliability (Failures)": rel_scores,
                "Final Score (%)": final_pcts,
                "Rating": ratings
            }
            if self.expected_passfail_val or self.csv_name:
                dataframe["Expected output"] = self.test_input_list
                dataframe["Status"] = self.pass_fail_list

            dataframe1 = pd.DataFrame(dataframe)
            report.set_table_dataframe(dataframe1)
            if hasattr(report, 'rating_build_table'):
                report.rating_build_table("Rating", {label: color for _, label, color in self.SCORE_RATING_BANDS})
            else:
                report.build_table()

    def generate_report(self, ftp_data, date, input_setup_info, test_rig, test_tag, dut_hw_version,
                        dut_sw_version, dut_model_num, dut_serial_num, test_id, bands,
                        csv_outfile, local_lf_report_dir, _results_dir_name='ftp_test', report_path='', config_devices="", iot_summary=None):
        no_of_stations = ""
        duration = ""
        x_fig_size = 18
        y_fig_size = len(self.real_client_list1) * .5 + 4
        if int(self.traffic_duration) < 60:
            duration = str(self.traffic_duration) + "s"
        elif int(self.traffic_duration == 60) or (int(self.traffic_duration) > 60 and int(self.traffic_duration) < 3600):
            duration = str(self.traffic_duration / 60) + "m"
        else:
            if int(self.traffic_duration == 3600) or (int(self.traffic_duration) > 3600):
                duration = str(self.traffic_duration / 3600) + "h"

        '''Method for generate the report'''
        # print(self.real_client_list,self.station_list,self.url_data,self.uc_avg,self.mac_id_list,self.channel_list,self.mode_list)
        client_list = []
        client_names = []
        all_devices_names = []
        device_type = []
        total_devices = ""
        if self.clients_type == "Real":
            client_list = self.real_client_list1
            # client_list keeps the full "1.15 android samsungmob" entries (used by get_pass_fail_list and
            # generate_dataframe); the modern report displays only the device name (last word of each entry)
            client_names = [entry.split(" ")[-1] for entry in client_list]
            android_devices, windows_devices, linux_devices, mac_devices = 0, 0, 0, 0
            # lf_mixed_traffic only fills real_client_list1 (same "<eid> <OS> <name>" entries), so fall back to
            # it when real_client_list is empty; otherwise the device summary/OS counts are missing in that report
            for i in (self.real_client_list or self.real_client_list1):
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
        else:
            if self.clients_type == "Virtual":
                client_list = self.station_list
        if self.dowebgui == "True" and report_path == '':
            self.report = lf_report(_results_dir_name="ftp_test", _output_html="ftp_test.html",
                                    _output_pdf="ftp_test.pdf", _path=self.result_dir)
        else:
            self.report = lf_report(_results_dir_name="ftp_test", _output_html="ftp_test.html",
                                    _output_pdf="ftp_test.pdf", _path=report_path)

        # To move ftp_datavalues.csv in report folder
        report_path_date_time = self.report.path_date_time
        if self.clients_type == "Real":
            shutil.move('ftp_datavalues.csv', report_path_date_time)
            try:
                shutil.move('all_l4_data.csv', report_path_date_time)
            except Exception:
                logger.error("failed to create all layer 4 csv")
            for csv_name in self.individual_device_csv_names:
                shutil.move(f"{csv_name}.csv", report_path_date_time)
        if self.clients_type == "Real":
            if iot_summary:
                self.report.set_title("LANforge Interop<br>FTP Test Including IoT Devices<br>"
                                      "<span style='font-size:0.45em; font-weight:400;'>(Real Client Performance Validation)</span>")
            else:
                self.report.set_title("LANforge Interop<br>FTP Test<br>"
                                      "<span style='font-size:0.45em; font-weight:400;'>(Real Client Performance Validation)</span>")
        else:
            self.report.set_title("FTP Test Including IoT Devices" if iot_summary else "FTP Test")
        self.report.date = date
        self.report.build_banner()

        if self.clients_type == "Virtual":
            no_of_stations = str(len(self.station_list))
        else:
            no_of_stations = str(len(self.input_devices_list))

        if self.clients_type == "Real":
            # Test setup information table for devices in device list
            if config_devices == "":
                test_setup_info = {
                    "AP Name": self.ap_name,
                    "SSID": self.ssid,
                    "Security": self.security,
                    "Device List": ", ".join(all_devices_names),
                    "No of Devices": "Total" + f"({no_of_stations})" + total_devices,
                    "Failed CXs": self.failed_cx if self.failed_cx else "NONE",
                    "File size": self.file_size,
                    "File location": "/home/lanforge",
                    "Traffic Direction": self.direction,
                    "Traffic Duration ": duration
                }
            # Test setup information table for devices in groups
            else:
                group_names = ', '.join(config_devices.keys())
                profile_names = ', '.join(config_devices.values())
                configmap = "Groups:" + group_names + " -> Profiles:" + profile_names
                test_setup_info = {
                    "AP Name": self.ap_name,
                    'Configuration': configmap,
                    "No of Devices": "Total" + f"({no_of_stations})" + total_devices,
                    "File size": self.file_size,
                    "File location": "/home/lanforge",
                    "Traffic Direction": self.direction,
                    "Traffic Duration ": duration
                }
        else:
            test_setup_info = {
                "AP Name": self.ap_name,
                "SSID": self.ssid,
                "Security": self.security,
                "No of Devices": no_of_stations,
                "File size": self.file_size,
                "File location": "/home/lanforge",
                "Traffic Direction": self.direction,
                "Traffic Duration ": duration
            }
        if self.robot_test:
            # Added Robot details in Test setup information table
            test_setup_info["Robot IP"] = self.robot_ip
            test_setup_info["Coordinates"] = self.coordinate
            if not self.is_continuous_run:
                if self.rotation_enabled:
                    test_setup_info["Rotations"] = self.rotation
            else:
                del test_setup_info["Traffic Duration "]
                test_setup_info["Total Cycles"] = self.cycles

        if self.test_name:
            test_setup_info["Test Name"] = self.test_name

        if iot_summary:
            test_setup_info = with_iot_params_in_table(test_setup_info, iot_summary)
            self.report.set_obj_html(
                "Objective",
                "The Candela FTP Test Including IoT Devices is designed to verify an Access Point’s performance and stability "
                "when handling both Real clients (Android, Windows, Linux, iOS) and IoT devices (controlled via Home Assistant). "
                "For Real clients, the test measures simultaneous file download and upload operations over a specified band from "
                "an FTP server, capturing metrics such as transfer time and throughput to validate that the AP can support "
                "multiple clients efficiently. "
                "For IoT clients, the test concurrently executes device-specific actions (e.g., camera streaming, switch toggling, "
                "lock/unlock) and monitors success rate, latency, and failure rate. "
                "The goal is to ensure that the AP can reliably manage FTP traffic for multiple Real clients while maintaining "
                "responsive and consistent control of IoT devices."
            )
        elif self.clients_type == "Real":
            self.report.set_obj_html(
                "Test Overview",
                "The FTP test evaluates the Access Point’s ability to support multiple real Wi-Fi clients "
                "performing concurrent file downloads. The test measures download success, download performance, "
                "and client reliability to assess overall FTP performance under load."
            )
        else:
            self.report.set_obj_html(
                "Objective",
                "This FTP Test is used to Verify that N clients connected on Specified band and can "
                "simultaneously download some amount of file from FTP server and measuring the "
                "time taken by client to Download the file."
            )
        for key in ("AP Name", "SSID", "Security"):
            if not test_setup_info.get(key):
                test_setup_info.pop(key, None)
        if "Test Name" in test_setup_info:
            test_setup_info = {"Test Name": test_setup_info.pop("Test Name"), **test_setup_info}
        self.report.build_objective()
        if not self.is_continuous_run and self.robot_test:
            if self.dowebgui:
                # To store heatmap images in report
                self.add_live_view_images_to_report()

            # Unified iteration for rotation and non-rotation
            if self.rotation_enabled:
                for coord, rotation_dict in self.robot_data.items():
                    for rotation, robot_info in rotation_dict.items():
                        self.build_graphs_and_table(coord, rotation, robot_info, client_list)
            else:
                for coord, robot_info in self.robot_data.items():
                    self.build_graphs_and_table(coord, None, robot_info, client_list)
            # Finalizing the report after robot test graphs and tables
            if self.device_issue_log:
                issues_df = pd.DataFrame(self.device_issue_log)
                issues_df.to_csv(os.path.join(report_path_date_time, "clients_issue.csv"), index=False)
            self.add_wifi_analysis_to_report(self.report)
            if self.background_ping:
                self.background_ping.add_background_ping_to_report(self.report)
            self.build_test_configuration_card(test_setup_info, duration, no_of_stations, total_devices, all_devices_names, device_type)
            self.report.build_footer()
            html_file = self.report.write_html()
            logger.info(f"Returned file {html_file}")
            self.report.write_pdf(_orientation="Landscape")
            logger.info("Monitoring Duration: {}".format(self.format_monitoring_duration()))
            return
        # self.report.set_obj_html("PASS/FAIL Results",
        #                          "This Table will give Pass/Fail results.")
        # self.report.build_objective()
        # dataframe1 = pd.DataFrame(self.add_pass_fail_table(ftp_data))
        # self.report.set_table_dataframe(dataframe1)
        # self.report.build_table()
        # self.report.set_obj_html("File Download/Upload Time (sec)",
        #                          "This Table will  give FTP Download/Upload Time of Clients.")
        # self.report.build_objective()
        # dataframe2 = pd.DataFrame(self.download_upload_time_table(ftp_data))
        # self.report.set_table_dataframe(dataframe2)
        # self.report.build_table()
        # self.generate_graph(ftp_data)
        if self.do_bandsteering:
            self.get_bandsteering_stats()
        if self.clients_type == "Real":
            # =========================================================================
            # MODERN REPORT FOR REAL CLIENTS
            # =========================================================================
            # Hide global table search bar in FTP report (and keep the wide tables inside the page when printing)
            self.report.set_custom_html('<style>.table-search-bar { display: none !important; }'
                                        '@media print { .table-wrap { overflow: visible !important; } '
                                        '.chart-card, .table-wrap, .info-card { page-break-inside: avoid; } '
                                        'table.data-table { font-size: 10px; } table.data-table th, table.data-table td { padding: 4px; } }</style>')
            self.report.build_custom()

            # --- Overall Test Verdict Card and Key Findings ---
            if not self.robot_test and not self.do_bandsteering:
                self.add_verdict_to_report(self.report, platforms=device_type)

            # --- Test Results: File Download Count and Average File Download Time per Wi-Fi Client ---
            self.add_results_to_report(self.report)

            if (self.dowebgui and self.get_live_view):
                self.add_live_view_images_to_report()

            rssi_vals = self.get_rssi_data(client_names)
            # kept for lf_mixed_traffic.py, which adds this table to its own report after the test
            self.report_rssi_vals = rssi_vals
            if self.expected_passfail_val or self.csv_name:
                self.get_pass_fail_list(client_list)

            if self.do_bandsteering:
                self.report.set_obj_html("File Download Time (sec)", "The below table will provide information of "
                                         "minimum, maximum and the average time taken by clients to download a file in seconds")
                self.report.build_objective()
                dataframe2 = {
                    "Minimum": [str(round(min(self.uc_min) / 1000, 1))] if self.uc_min else ["0.0"],
                    "Maximum": [str(round(max(self.uc_max) / 1000, 1))] if self.uc_max else ["0.0"],
                    "Average": [str(round((sum(self.uc_avg) / len(client_list)) / 1000, 1))] if (self.uc_avg and len(client_list) > 0) else ["0.0"]
                }
                dataframe3 = pd.DataFrame(dataframe2)
                self.report.set_table_dataframe(dataframe3)
                self.report.build_table()

                self.report.set_table_title("Overall Results")
                self.report.build_table_title()

                if self.group_name:
                    for key, val in self.group_device_map.items():
                        if self.expected_passfail_val or self.csv_name:
                            dataframe = self.generate_dataframe(val, client_list, self.mac_id_list, self.channel_list, self.ssid_list, self.mode_list,
                                                                self.url_data, self.test_input_list, self.uc_avg, self.bytes_rd, self.rx_rate, self.pass_fail_list, self.total_err)
                        else:
                            dataframe = self.generate_dataframe(val, client_list, self.mac_id_list, self.channel_list, self.ssid_list,
                                                                self.mode_list, self.url_data, [], self.uc_avg, self.bytes_rd, self.rx_rate, [], self.total_err)

                        if dataframe:
                            self.report.set_obj_html("", "Group: {}".format(key))
                            self.report.build_objective()
                            dataframe1 = pd.DataFrame(dataframe)
                            self.report.set_table_dataframe(dataframe1)
                            self.report.build_table()
                else:
                    dataframe = {
                        " Clients": client_list,
                        " MAC ": self.mac_id_list,
                        " Channel": self.channel_list,
                        " SSID ": self.ssid_list,
                        " Mode": self.mode_list,
                        " No of times File downloaded ": self.url_data,
                        " Time Taken to Download file (ms)": self.uc_avg,
                        " Bytes-rd (Mega Bytes)": self.bytes_rd,
                        " RX RATE (Mbps) ": self.rx_rate,
                        "Failed Urls": self.total_err
                    }
                    if self.expected_passfail_val or self.csv_name:
                        dataframe[" Expected output "] = self.test_input_list
                        dataframe[" Status "] = self.pass_fail_list

                    dataframe1 = pd.DataFrame(dataframe)
                    self.report.set_table_dataframe(dataframe1)
                    self.report.build_table()
            else:
                self.add_results_table_to_report(self.report, rssi_vals=rssi_vals)

            # To add charging timestamps of robot in report for a continuous robot run
            if self.is_continuous_run:
                if len(self.robot_obj.charging_timestamps) != 0:
                    self.report.set_obj_html(_obj_title="Charging Timestamps",
                                             _obj="")
                    self.report.build_objective()
                    df = pd.DataFrame(
                        self.robot_obj.charging_timestamps,
                        columns=[
                            "charge_dock_arrival_timestamp",
                            "charging_completion_timestamp"
                        ]
                    )
                    df.insert(0, "S.No", range(1, len(df) + 1))
                    self.report.set_table_dataframe(df)
                    self.report.build_table()
                else:
                    self.report.set_obj_html(_obj_title="Charging Timestamps",
                                             _obj="Robot did not went to charge during this test")
                    self.report.build_objective()
            if iot_summary:
                self.build_iot_report_section(self.report, iot_summary)

            # --- Page 3: Wi-Fi Client Connectivity Analysis & Continuous Ping ---
            # Wi-Fi connectivity analysis (connects/disconnects/scans/rejections) collected during test
            # Placed immediately before ping
            self.add_wifi_analysis_to_report(self.report)

            if self.background_ping and self.background_ping.bg_stats:
                self.background_ping.add_background_ping_to_report(self.report)

            # --- Page 4: Test Configuration ---
            self.build_test_configuration_card(test_setup_info, duration, no_of_stations, total_devices, all_devices_names, device_type)

            if self.device_issue_log:
                issues_df = pd.DataFrame(self.device_issue_log)
                issues_df.to_csv(os.path.join(report_path_date_time, "clients_issue.csv"), index=False)
            self.report.build_footer()
            html_file = self.report.write_html()
            logger.info("returned file {}".format(html_file))
            logger.info(html_file)
            self.report.write_pdf(_orientation="Landscape")
            logger.info("Monitoring Duration: {}".format(self.format_monitoring_duration()))
            if csv_outfile is not None:
                current_time = time.strftime("%Y-%m-%d-%H-%M-%S", time.localtime())
                csv_outfile = "{}_{}-test_l4_ftp.csv".format(
                    csv_outfile, current_time)
                csv_outfile = os.path.join(self.report.path_date_time, csv_outfile)
                logger.info("csv output file : {}".format(csv_outfile))
            return
        self.report.set_obj_html(
            _obj_title=f"No of times file {self.direction}",
            _obj=f"The below graph represents number of times a file {self.direction} for each client"
            f"(WiFi) traffic.  X- axis shows “No of times file {self.direction}” and Y-axis shows "
            f"Client names.")

        self.report.build_objective()
        graph = lf_bar_graph_horizontal(_data_set=[self.url_data], _xaxis_name=f"No of times file {self.direction}",
                                        _yaxis_name="Client names",
                                        _yaxis_categories=[str(i).split(" ")[-1] for i in client_list],
                                        _yaxis_label=[str(i).split(" ")[-1] for i in client_list],
                                        _yaxis_step=1,
                                        _yticks_font=8,
                                        _yticks_rotation=None,
                                        _graph_title=f"No of times file {self.direction} (Count)",
                                        _title_size=16,
                                        _figsize=(x_fig_size, y_fig_size),
                                        _legend_loc="best",
                                        _legend_box=(1.0, 1.0),
                                        _color_name=['orange'],
                                        _show_bar_value=True,
                                        _enable_csv=True,
                                        _graph_image_name="Total-url_ftp", _color_edge=['black'],
                                        _color=['orange'],
                                        _label=[self.direction])
        graph_png = graph.build_bar_graph_horizontal()
        print("graph name {}".format(graph.graph_image_name))
        self.report.set_graph_image(graph_png)
        # need to move the graph image to the results
        self.report.move_graph_image()
        self.report.set_csv_filename(graph.graph_image_name + ".csv")
        self.report.move_csv_file()
        self.report.build_graph()
        self.report.set_obj_html(
            _obj_title=f"Average time taken to {self.direction} file ",
            _obj=f"The below graph represents average time taken to {self.direction} for each client  "
            f"(WiFi) traffic.  X- axis shows “Average time taken to {self.direction} a file ” and Y-axis shows "
            f"Client names.")

        self.report.build_objective()
        graph = lf_bar_graph_horizontal(_data_set=[self.uc_avg], _xaxis_name=f"Average time taken to {self.direction} file in ms",
                                        _yaxis_name="Client names",
                                        _yaxis_categories=[str(i).split(" ")[-1] for i in client_list],
                                        _yaxis_label=[str(i).split(" ")[-1] for i in client_list],
                                        _yaxis_step=1,
                                        _yticks_font=8,
                                        _yticks_rotation=None,
                                        _graph_title=f"Average time taken to {self.direction} file",
                                        _title_size=16,
                                        _figsize=(x_fig_size, y_fig_size),
                                        _legend_loc="best",
                                        _legend_box=(1.0, 1.0),
                                        _color_name=['steelblue'],
                                        _show_bar_value=True,
                                        _enable_csv=True,
                                        _graph_image_name="ucg-avg_ftp", _color_edge=['black'],
                                        _color=['steelblue'],
                                        _label=[self.direction])
        graph_png = graph.build_bar_graph_horizontal()
        print("graph name {}".format(graph.graph_image_name))
        self.report.set_graph_image(graph_png)
        self.report.move_graph_image()
        # need to move the graph image to the results
        self.report.set_csv_filename(graph.graph_image_name + ".csv")
        self.report.move_csv_file()
        self.report.build_graph()
        if (self.dowebgui and self.get_live_view):
            self.add_live_view_images_to_report()
        self.report.set_obj_html("File Download Time (sec)", "The below table will provide information of "
                                 "minimum, maximum and the average time taken by clients to download a file in seconds")
        self.report.build_objective()
        dataframe2 = {
            "Minimum": [str(round(min(self.uc_min) / 1000, 1))],
            "Maximum": [str(round(max(self.uc_max) / 1000, 1))],
            "Average": [str(round((sum(self.uc_avg) / len(client_list)) / 1000, 1))]
        }
        dataframe3 = pd.DataFrame(dataframe2)
        self.report.set_table_dataframe(dataframe3)
        self.report.build_table()
        self.report.set_table_title("Overall Results")
        self.report.build_table_title()
        # self.report.test_setup_table(value="Information", test_setup_data=input_setup_info)
        if self.clients_type == 'Real':
            # Calculating the pass/fail criteria when either expected_passfail_val or csv_name is provided
            if self.expected_passfail_val or self.csv_name:
                self.get_pass_fail_list(client_list)
            # When groups are provided a seperate table will be generated for each group using generate_dataframe
            if self.group_name:
                for key, val in self.group_device_map.items():
                    if self.expected_passfail_val or self.csv_name:
                        dataframe = self.generate_dataframe(val, client_list, self.mac_id_list, self.channel_list, self.ssid_list, self.mode_list,
                                                            self.url_data, self.test_input_list, self.uc_avg, self.bytes_rd, self.rx_rate, self.pass_fail_list, self.total_err)
                    else:
                        dataframe = self.generate_dataframe(val, client_list, self.mac_id_list, self.channel_list, self.ssid_list,
                                                            self.mode_list, self.url_data, [], self.uc_avg, self.bytes_rd, self.rx_rate, [], self.total_err)

                    if dataframe:
                        self.report.set_obj_html("", "Group: {}".format(key))
                        self.report.build_objective()
                        dataframe1 = pd.DataFrame(dataframe)
                        self.report.set_table_dataframe(dataframe1)
                        self.report.build_table()
            else:
                dataframe = {
                    " Clients": client_list,
                    " MAC ": self.mac_id_list,
                    " Channel": self.channel_list,
                    " SSID ": self.ssid_list,
                    " Mode": self.mode_list,
                    " No of times File downloaded ": self.url_data,
                    " Time Taken to Download file (ms)": self.uc_avg,
                    " Bytes-rd (Mega Bytes)": self.bytes_rd,
                    " RX RATE (Mbps) ": self.rx_rate,
                    "Failed Urls": self.total_err
                }
                if self.expected_passfail_val or self.csv_name:
                    dataframe[" Expected output "] = self.test_input_list
                    dataframe[" Status "] = self.pass_fail_list

                dataframe1 = pd.DataFrame(dataframe)
                self.report.set_table_dataframe(dataframe1)
                self.report.build_table()

        else:
            dataframe = {
                " Clients": client_list,
                " MAC ": self.mac_id_list,
                " Channel": self.channel_list,
                " SSID ": self.ssid_list,
                " Mode": self.mode_list,
                " No of times File downloaded ": self.url_data,
                " Time Taken to Download file (ms)": self.uc_avg,
                " Bytes-rd (Mega Bytes)": self.bytes_rd,
            }
            dataframe1 = pd.DataFrame(dataframe)
            self.report.set_table_dataframe(dataframe1)
            self.report.build_table()
        # To add charging timestamps of robot in report for a continuous robot run
        if self.is_continuous_run:
            if len(self.robot_obj.charging_timestamps) != 0:
                self.report.set_obj_html(_obj_title="Charging Timestamps",
                                         _obj="")
                self.report.build_objective()
                df = pd.DataFrame(
                    self.robot_obj.charging_timestamps,
                    columns=[
                        "charge_dock_arrival_timestamp",
                        "charging_completion_timestamp"
                    ]
                )
                df.insert(0, "S.No", range(1, len(df) + 1))
                self.report.set_table_dataframe(df)
                self.report.build_table()
            else:
                self.report.set_obj_html(_obj_title="Charging Timestamps",
                                         _obj="Robot did not went to charge during this test")
                self.report.build_objective()
        if iot_summary:
            self.build_iot_report_section(self.report, iot_summary)
        self.add_wifi_analysis_to_report(self.report)
        # --- Test Configuration ---
        self.report.build_info_card(
            title="Test Configuration",
            items=[{"label": label, "value": str(value)} for label, value in test_setup_info.items()]
        )
        if self.device_issue_log:
            issues_df = pd.DataFrame(self.device_issue_log)
            issues_df.to_csv(os.path.join(report_path_date_time, "clients_issue.csv"), index=False)
        self.report.build_footer()
        html_file = self.report.write_html()
        logger.info("returned file {}".format(html_file))
        logger.info(html_file)
        self.report.write_pdf()
        logger.info("Monitoring Duration: {}".format(self.format_monitoring_duration()))

        # The following lines can be used when the kpi results are needed
        # self.kpi_results
        # print("generate_report - self.kpi_results:{kpi_results}".format(kpi_results=self.kpi_results))

        # # Begin kpi.csv
        # # start splicing data from self.kpi_results to feed table dicts
        # for dwnld_rts in self.kpi_results[0]:
        #     split_download_rates = dwnld_rts.split(',')

        #     # split download data rates for download_table_values dict
        #     x_fin = []
        #     y_fin = []
        #     z_fin = []

        #     x = split_download_rates[0]
        #     y = split_download_rates[1]
        #     z = split_download_rates[2]

        #     split_min = x.split('=')
        #     split_max = y.split('=')
        #     split_avg = z.split('=')

        #     x1 = split_min[1]
        #     y1 = split_max[1]
        #     z1 = split_avg[1]
        #     z2 = z1.split()
        #     z3 = z2[0]

        #     x_fin.append(x1)
        #     y_fin.append(y1)
        #     z_fin.append(z3)

        #     download_table_value = {
        #         "Band": bands,
        #         "Minimum": x_fin,
        #         "Maximum": y_fin,
        #         "Average": z_fin
        #     }
        #     # print("download_table_value:{download_table_value}".format(download_table_value=download_table_value))

        # # if upload tests are being ran as well:
        # if len(self.kpi_results) > 0:
        #     for upload_rts in self.kpi_results[0]:
        #         split_upload_rates = upload_rts.split(',')
        #         # print("split_upload_rates:{split_upload_rates}".format(split_upload_rates=split_upload_rates))
        #         # split upload data rates for upload_table_values dict

        #         up_x_fin = []
        #         up_y_fin = []
        #         up_z_fin = []

        #         up_x = split_upload_rates[0]
        #         up_y = split_upload_rates[1]
        #         up_z = split_upload_rates[2]

        #         up_split_min = up_x.split('=')
        #         up_split_max = up_y.split('=')
        #         up_split_avg = up_z.split('=')

        #         up_x1 = up_split_min[1]
        #         up_y1 = up_split_max[1]
        #         up_z1 = up_split_avg[1]
        #         up_z2 = up_z1.split()
        #         up_z3 = up_z2[0]

        #         up_x_fin.append(up_x1)
        #         up_y_fin.append(up_y1)
        #         up_z_fin.append(up_z3)

        #         upload_table_value = {
        #             "Band": bands,
        #             "Minimum": up_x_fin,
        #             "Maximum": up_y_fin,
        #             "Average": up_z_fin
        #         }
        #         print("upload_table_value:{upload_table_value}".format(upload_table_value=upload_table_value))

        # if local_lf_report_dir != "":
        #     report = lf_report.lf_report(
        #         _path=local_lf_report_dir,
        #         _results_dir_name="lf_ftp",
        #         _output_html="lf_ftp.html",
        #         _output_pdf="lf_ftp.pdf")
        # else:
        #     report = lf_report.lf_report(
        #         _results_dir_name="lf_ftp",
        #         _output_html="lf_ftp.html",
        #         _output_pdf="lf_ftp.pdf")

        # Get the report path to create the kpi.csv path
        # kpi_path = report.get_report_path()
        # print("kpi_path :{kpi_path}".format(kpi_path=kpi_path))

        # self.kpi_csv = lf_kpi_csv.lf_kpi_csv(
        #     _kpi_path=kpi_path,
        #     _kpi_test_rig=test_rig,
        #     _kpi_test_tag=test_tag,
        #     _kpi_dut_hw_version=dut_hw_version,
        #     _kpi_dut_sw_version=dut_sw_version,
        #     _kpi_dut_model_num=dut_model_num,
        #     _kpi_dut_serial_num=dut_serial_num,
        #     _kpi_test_id=test_id)

        # self.kpi_csv.kpi_dict['Units'] = "Mbps"
        # for band in range(len(download_table_value["Band"])):
        #     self.kpi_csv.kpi_csv_get_dict_update_time()

        #     # ftp download data for kpi.csv
        #     self.kpi_csv.kpi_dict['Graph-Group'] = "FTP Download {band}".format(
        #         band=download_table_value['Band'][band])
        #     self.kpi_csv.kpi_dict['short-description'] = "FTP Download {band} Minimum".format(
        #         band=download_table_value['Band'][band])
        #     self.kpi_csv.kpi_dict['numeric-score'] = "{min}".format(min=download_table_value['Minimum'][band])
        #     self.kpi_csv.kpi_csv_write_dict(self.kpi_csv.kpi_dict)
        #     self.kpi_csv.kpi_dict['short-description'] = "FTP Download {band} Maximum".format(
        #         band=download_table_value['Band'][band])
        #     self.kpi_csv.kpi_dict['numeric-score'] = "{max}".format(max=download_table_value['Maximum'][band])
        #     self.kpi_csv.kpi_csv_write_dict(self.kpi_csv.kpi_dict)
        #     self.kpi_csv.kpi_dict['short-description'] = "FTP Download {band} Average".format(
        #         band=download_table_value['Band'][band])
        #     self.kpi_csv.kpi_dict['numeric-score'] = "{avg}".format(avg=download_table_value['Average'][band])
        #     self.kpi_csv.kpi_csv_write_dict(self.kpi_csv.kpi_dict)

        #     if 'Upload' in self.directions:
        #         for band in range(len(upload_table_value["Band"])):
        #     # ftp upload data for kpi.csv
        #             self.kpi_csv.kpi_dict['Graph-Group'] = "FTP Upload {band}".format(
        #                 band=upload_table_value['Band'][band])
        #             self.kpi_csv.kpi_dict['short-description'] = "FTP Upload {band} Minimum".format(
        #                 band=upload_table_value['Band'][band])
        #             print("self.kpi_csv.kpi_dict['numeric-score']",self.kpi_csv.kpi_dict['numeric-score'])
        #             self.kpi_csv.kpi_dict['numeric-score'] = "{min}".format(min=upload_table_value['Minimum'][band])
        #             self.kpi_csv.kpi_csv_write_dict(self.kpi_csv.kpi_dict)
        #             self.kpi_csv.kpi_dict['short-description'] = "FTP Upload {band} Maximum".format(
        #                 band=upload_table_value['Band'][band])
        #             print(self.kpi_csv.kpi_dict['numeric-score'])
        #             self.kpi_csv.kpi_dict['numeric-score'] = "{max}".format(max=upload_table_value['Maximum'][band])
        #             self.kpi_csv.kpi_csv_write_dict(self.kpi_csv.kpi_dict)
        #             self.kpi_csv.kpi_dict['short-description'] = "FTP Upload {band} Average".format(
        #                 band=upload_table_value['Band'][band])
        #             self.kpi_csv.kpi_dict['numeric-score'] = "{avg}".format(avg=upload_table_value['Average'][band])
        #             self.kpi_csv.kpi_csv_write_dict(self.kpi_csv.kpi_dict)

        #     '''
        #     # ftp download data for kpi.csv
        #     if self.direction == "Download":
        #         self.kpi_csv.kpi_dict['Graph-Group'] = "FTP Download {band}".format(
        #             band=download_table_value['Band'][band])
        #         self.kpi_csv.kpi_dict['short-description'] = "FTP Download {band} Minimum".format(
        #             band=download_table_value['Band'][band])
        #         self.kpi_csv.kpi_dict['numeric-score'] = "{min}".format(min=download_table_value['Minimum'][band])
        #         self.kpi_csv.kpi_csv_write_dict(self.kpi_csv.kpi_dict)
        #         self.kpi_csv.kpi_dict['short-description'] = "FTP Download {band} Maximum".format(
        #             band=download_table_value['Band'][band])
        #         self.kpi_csv.kpi_dict['numeric-score'] = "{max}".format(max=download_table_value['Maximum'][band])
        #         self.kpi_csv.kpi_csv_write_dict(self.kpi_csv.kpi_dict)
        #         self.kpi_csv.kpi_dict['short-description'] = "FTP Download {band} Average".format(
        #             band=download_table_value['Band'][band])
        #         self.kpi_csv.kpi_dict['numeric-score'] = "{avg}".format(avg=download_table_value['Average'][band])
        #         self.kpi_csv.kpi_csv_write_dict(self.kpi_csv.kpi_dict)

        #     # ftp upload data for kpi.csv
        #     if self.direction == "Upload":
        #         self.kpi_csv.kpi_dict['Graph-Group'] = "FTP Upload {band}".format(
        #             band=upload_table_value['Band'][band])
        #         self.kpi_csv.kpi_dict['short-description'] = "FTP Upload {band} Minimum".format(
        #             band=upload_table_value['Band'][band])
        #         self.kpi_csv.kpi_dict['numeric-score'] = "{min}".format(min=upload_table_value['Minimum'][band])
        #         self.kpi_csv.kpi_csv_write_dict(self.kpi_csv.kpi_dict)
        #         self.kpi_csv.kpi_dict['short-description'] = "FTP Upload {band} Maximum".format(
        #             band=upload_table_value['Band'][band])
        #         self.kpi_csv.kpi_dict['numeric-score'] = "{max}".format(max=upload_table_value['Maximum'][band])
        #         self.kpi_csv.kpi_csv_write_dict(self.kpi_csv.kpi_dict)
        #         self.kpi_csv.kpi_dict['short-description'] = "FTP Upload {band} Average".format(
        #             band=upload_table_value['Band'][band])
        #         self.kpi_csv.kpi_dict['numeric-score'] = "{avg}".format(avg=upload_table_value['Average'][band])
        #         self.kpi_csv.kpi_csv_write_dict(self.kpi_csv.kpi_dict)
        #     '''

        if csv_outfile is not None:
            current_time = time.strftime("%Y-%m-%d-%H-%M-%S", time.localtime())
            csv_outfile = "{}_{}-test_l4_ftp.csv".format(
                csv_outfile, current_time)
            csv_outfile = os.path.join(self.report.path_date_time, csv_outfile)
            logger.info("csv output file : {}".format(csv_outfile))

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
        # in webgui-reports DIR creating a directory with test_name
        if not os.path.exists(test_name_dir):
            os.makedirs(test_name_dir)
        shutil.copytree(curr_path, test_name_dir, dirs_exist_ok=True)

    # Calculates pass/fail status for each client based on their result compared to the expected value.
    def get_pass_fail_list(self, client_list):
        # When csv_name is provided, for pass/fail criteria, respective values for each client will be used
        if self.expected_passfail_val == '' or self.expected_passfail_val is None:
            res_list = []
            test_input_list = []
            pass_fail_list = []
            for client in client_list:
                # Check if the client type (second word in "1.15 android samsungmob") is 'android'
                if client.split(' ')[1] != 'android':
                    res_list.append(client.split(' ')[2])
                else:
                    interop_tab_data = self.json_get('/adb/')["devices"]
                    for dev in interop_tab_data:
                        for item in dev.values():
                            # Extract the username from the client string (e.g., 'samsungmob' from "1.15 android samsungmob")
                            if item['user-name'] == client.split(' ')[2]:
                                res_list.append(item['name'].split('.')[2])

            with open(self.csv_name, mode='r') as file:
                reader = csv.DictReader(file)
                rows = list(reader)
            for device in res_list:
                found = False
                for row in rows:
                    if row['DeviceList'] == device and row['FTP URLcount'].strip() != '':
                        test_input_list.append(row['FTP URLcount'])
                        found = True
                        break
                # appending default value when not found in csv
                if not found:
                    logging.info(f"Pass/fail status for device {device} not found in CSV. Using default FTP URL count = 5")
                    test_input_list.append(5)
            for i in range(len(test_input_list)):
                if float(test_input_list[i]) <= self.url_data[i]:
                    pass_fail_list.append('PASS')
                else:
                    pass_fail_list.append('FAIL')
            self.pass_fail_list = pass_fail_list
            self.test_input_list = test_input_list
        # When expected_passfail_val is provided, for pass/fail criteria, the same value will be used for all clients
        else:
            self.test_input_list = [self.expected_passfail_val for val in range(len(client_list))]
            pass_fail_list = []
            for i in range(len(self.test_input_list)):
                if int(self.expected_passfail_val) <= self.url_data[i]:
                    pass_fail_list.append("PASS")
                else:
                    pass_fail_list.append("FAIL")
            self.pass_fail_list = pass_fail_list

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
        rate_rx = []
        urls_failed = []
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
                    channels.append(channel[i])
                    ssids.append(ssid[i])
                    modes.append(mode[i])
                    downloadtimes.append(file_download[i])
                    avgtimes.append(averagetime[i])
                    readbytes.append(bytes_read[i])
                    rate_rx.append(rx_rate[i])
                    urls_failed.append(failedurls[i])
                    if self.expected_passfail_val or self.csv_name:
                        input_list.append(test_input[i])
                        statuslist.append(status[i])

                else:
                    for dev in interop_tab_data:
                        for item in dev.values():
                            # For a string like 1.15 android samsungmob:
                            # - clients_list[i].split(' ')[2] (e.g., 'samsungmob') matches item['user-name']
                            # - The group name (e.g., 'RZCTA09CTXF') matches with item['name'].split('.')[2]
                            if item['user-name'] == clients_list[i].split(' ')[2] and j == item['name'].split('.')[2]:
                                clients.append(clients_list[i])
                                macids.append(mac[i])
                                channels.append(channel[i])
                                ssids.append(ssid[i])
                                modes.append(mode[i])
                                downloadtimes.append(file_download[i])
                                avgtimes.append(averagetime[i])
                                readbytes.append(bytes_read[i])
                                rate_rx.append(rx_rate[i])
                                urls_failed.append(failedurls[i])
                                if self.expected_passfail_val or self.csv_name:
                                    input_list.append(test_input[i])
                                    statuslist.append(status[i])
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
                " RX RATE (Mbps) ": rate_rx,
                "Failed Urls": urls_failed
            }
            if self.expected_passfail_val or self.csv_name:
                dataframe[" Expected value of no of times file downloaded"] = input_list
                dataframe[' Status '] = statuslist

            return dataframe
        else:
            return None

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
        del_device_list = []
        del_mac_list = []
        del_input_devices_list = []
        del_device_list1 = []
        del_real_client_list = []
        while current_retry < max_retry:
            failed_cx.clear()
            idx_list.clear()
            del_device_list.clear()
            del_mac_list.clear()
            del_input_devices_list.clear()
            del_device_list1.clear()
            del_real_client_list.clear()
            created_cx_list = list(self.cx_list)
            for i, created_cxs in enumerate(created_cx_list):
                try:
                    _ = self.local_realm.json_get("layer4/%s/list?fields=%s" %
                                                  (created_cxs, 'status'))['endpoint']['status']
                except BaseException:  # noqa: B036
                    logger.error(f'cx not created for {self.input_devices_list[i]}')
                    failed_cx.append(created_cxs)
                    del_device_list.append(self.device_list[i])
                    del_mac_list.append(self.mac_id_list[i])
                    del_input_devices_list.append(self.input_devices_list[i])
                    del_device_list1.append(self.real_client_list1[i])
                    del_real_client_list.append(self.real_client_list[i])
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
            self.cx_list.remove(cx)
        for i in range(len(del_input_devices_list)):
            logger.info(f'Cross connection not created for {del_input_devices_list[i]}')
            self.input_devices_list.remove(del_input_devices_list[i])
            self.mac_id_list.remove(del_mac_list[i])
            self.device_list.remove(del_device_list[i])
            self.real_client_list1.remove(del_device_list1[i])
            self.real_client_list.remove(del_real_client_list[i])
        if len(self.input_devices_list) == 0:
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

    def perform_robo(self):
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
        test_stopped_by_user = False
        self.robot_obj.ip = self.host
        self.robot_obj.testname = self.test_name
        self.robot_obj.runtime_dir = self.result_dir
        self.robot_obj.time_to_reach = self.duration_to_skip
        self.robot_obj.total_cycles = self.cycles
        self.robot_obj.coordinate_list = self.coordinate_list
        if self.is_continuous_run:
            cycle_coords = self.robot_obj.get_coordinates_list()
            if (len(cycle_coords) == 0):
                logger.info("Test aborted")
                return
            self.robot_obj.do_bandsteering = True
            self.start(False, False)
            curr_cycle = 1
            logger.info("Starting cycle {} of {}".format(curr_cycle, self.cycles))
            for coordinate in cycle_coords:
                if test_stopped_by_user or self.all_devices_stopped:
                    break
                # Check for battery status before moving to next coordinate
                if_paused, test_stopped_by_user, test_status = self.robot_obj.wait_for_battery(monitor_function=lambda: self.monitor_for_runtime_csv())
                # If test is stopped by user during battery wait
                if test_stopped_by_user or test_status is True or self.all_devices_stopped:
                    break
                robo_moved, abort, test_status = self.robot_obj.move_to_coordinate(coordinate, monitor_function=lambda: self.monitor_for_runtime_csv())
                # If robot failed to reach the coordinate, or the test was stopped/deleted while it moved
                if abort or test_status is True:
                    break
                if self.all_devices_stopped:
                    if self.do_bandsteering:
                        logger.warning("Band-steering test stopped because no devices recovered within 40 seconds.")
                    else:
                        logger.warning("Robot FTP test with continuous measurement stopped because no devices recovered within 40 seconds.")
                    break
                if robo_moved:
                    logger.info("Reached the coordinate {}".format(coordinate))
                if coordinate == self.coordinate_list[0]:
                    logger.info("Completed cycle {} of {}".format(curr_cycle, self.cycles))
                    curr_cycle += 1
                    if curr_cycle > int(self.cycles):
                        logger.info("Completed all {} cycles".format(self.cycles))
                    else:
                        logger.info("Starting cycle {} of {}".format(curr_cycle, self.cycles))
            self.my_monitor_for_real_devices()
            self.stop()
            return

        for coordinate in range(len(self.coordinate_list)):
            if test_stopped_by_user or self.all_devices_stopped:
                if self.all_devices_stopped:
                    logger.warning("Robot test stopped because no devices recovered within 40 seconds.")
                break
            # Check for battery status before moving to next coordinate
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
                # if no rotation mode
                if not self.rotation_enabled:
                    # Start the test
                    self.start(False, False)
                    test_stopped_by_user = self.monitor_for_runtime_csv()
                    self.my_monitor_for_real_devices()
                    self.stop()
                    self.update_stop_status_robot()

                # if rotation mode
                else:
                    for angle in range(len(self.rotation_list)):
                        if self.all_devices_stopped:
                            break
                        # Check for battery status before rotating to next angle
                        is_paused, test_stopped_by_user = self.robot_obj.wait_for_battery()
                        # If test is stopped by user during battery wait
                        if test_stopped_by_user:
                            break
                        robo_rotated = self.robot_obj.rotate_angle(self.rotation_list[angle])
                        if robo_rotated:
                            # Start the test if robot rotated to the angle
                            self.current_angle = self.rotation_list[angle]
                            self.start(False, False)
                            test_stopped_by_user = self.monitor_for_runtime_csv()
                            self.my_monitor_for_real_devices()
                            self.stop()
                            self.update_stop_status_robot()
                        # If test is stopped by user
                        if test_stopped_by_user:
                            break


def validate_args(args):
    """Validate CLI arguments."""
    # Get group and profile values from arguments and convert comma-separated strings into lists
    if args.group_name:
        selected_groups = args.group_name.split(',')
    else:
        selected_groups = []  # Default to empty list if group name is not provided
    if args.profile_name:
        selected_profiles = args.profile_name.split(',')
    else:
        selected_profiles = []  # Default to empty list if profile name is not provided

    if args.device_csv_name and args.expected_passfail_value:
        logger.error("Enter either --device_csv_name or --expected_passfail_value")
        exit(1)
    if args.clients_type == 'Real' and args.config and args.group_name is None:
        if args.ssid and args.security and args.security.lower() == 'open' and (args.passwd is None or args.passwd == ''):
            args.passwd = '[BLANK]'
        if args.ssid is None:
            logger.error('Specify SSID for confiuration, Password(Optional for "open" type security) , Security')
            exit(1)
        elif args.ssid and args.passwd:
            if args.security is None:
                logger.error('Security must be provided when SSID and Password specified')
                exit(1)
            elif args.security.lower() == 'open' and args.passwd != '[BLANK]':
                logger.error("For a open type security there will be no password or the password should be left blank (i.e., set to '' or [BLANK]).")
                exit(1)
        elif args.ssid and args.passwd == '[BLANK]' and args.security and args.security.lower() != 'open':
            logger.error('Please provide valid passwd and security configuration')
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
        exit(1)
    elif args.group_name and args.profile_name and args.file_name and args.device_list != []:
        logger.error("Either group name or device list should be entered, not both")
        exit(1)
    elif args.ssid and args.profile_name:
        logger.error("Either SSID or profile name should be given")
        exit(1)
    elif args.config and args.group_name is None and ((args.ssid is None or (args.passwd is None and args.security != 'open') or (args.passwd is None and args.security is None))):
        logger.error("Please provide SSID, password, and security for configuration of devices")
        exit(1)
    elif args.config and args.device_list != [] and (args.ssid is None or args.passwd is None or args.security is None):
        logger.error("Please provide SSID, password, and security when device list is given")
        exit(1)


def duration_to_seconds(duration: str) -> int:
    duration = duration.strip().lower()
    if duration.endswith("s"):
        return int(duration[:-1])
    elif duration.endswith("m"):
        return int(duration[:-1]) * 60
    elif duration.endswith("h"):
        return int(duration[:-1]) * 3600
    else:
        return int(duration)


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
    parser = argparse.ArgumentParser(
        prog='lf_ftp.py',
        formatter_class=argparse.RawTextHelpFormatter,
        description='''\
---------------------------

NAME: lf_ftp.py

PURPOSE:
lf_ftp.py will verify that N clients are connected on a specified band and can simultaneously download/upload
some amount of file data from the FTP server while measuring the time taken by clients to download/upload the file.

EXAMPLE-1:
Command Line Interface to run download scenario for Real clients
python3 lf_ftp.py --ssid Netgear-5g --passwd sharedsecret --file_sizes 10MB --mgr 192.168.200.165 --traffic_duration 1m
--security wpa2 --directions Download --clients_type Real --ap_name Netgear --bands 5G --upstream_port eth1

EXAMPLE-2:
Command Line Interface to run upload scenario on 6GHz band for Virtual clients
python3 lf_ftp.py --ssid Netgear-6g --passwd sharedsecret --file_sizes 10MB --mgr 192.168.200.165 --traffic_duration 1m
--security wpa3 --fiveg_radio wiphy2 --directions Upload --clients_type Virtual --ap_name Netgear --bands 6G --num_stations 2
--upstream_port eth1

EXAMPLE-3:
Command Line Interface to run download scenario on 5GHz band for Virtual clients
python3 lf_ftp.py --ssid Netgear-5g --passwd sharedsecret --file_sizes 10MB --mgr 192.168.200.165 --traffic_duration 1m
--security wpa2 --fiveg_radio wiphy2 --directions Download --clients_type Virtual --ap_name Netgear --bands 5G --num_stations 2
--upstream_port eth1

EXAMPLE-4:
Command Line Interface to run upload scenario for Real clients
python3 lf_ftp.py --ssid Netgear-2g --passwd sharedsecret --file_sizes 10MB --mgr 192.168.200.165 --traffic_duration 1m
--security wpa2 --directions Download --clients_type Real --ap_name Netgear --bands 2.4G --upstream_port eth1

EXAMPLE-5:
Command Line Interface to run upload scenario on 2.4GHz band for Virtual clients
python3 lf_ftp.py --ssid Netgear-2g --passwd sharedsecret --file_sizes 10MB --mgr 192.168.200.165 --traffic_duration 1m
--security wpa2 --twog_radio wiphy1 --directions Upload --clients_type Virtual --ap_name Netgear --bands 2.4G --num_stations 2
--upstream_port eth1

EXAMPLE-6:
Command Line Interface to run download scenario for Real clients with device list
python3 lf_ftp.py --ssid Netgear-2g --passwd sharedsecret --file_sizes 10MB --mgr 192.168.214.219 --traffic_duration 1m --security wpa2
--directions Download --clients_type Real --ap_name Netgear --bands 2.4G --upstream_port eth1 --device_list 1.12,1.22

EXAMPLE-7:
Command Line Interface to run download scenario by setting the same expected Pass/Fail value for all devices
python3 lf_ftp.py --file_sizes 1MB --mgr 192.168.213.218 --traffic_duration 1m  --directions Download --clients_type Real  --bands 5G
 --upstream_port eth1 --expected_passfail_value 4

EXAMPLE-8:
Command Line Interface to run download scenario by setting device specific Pass/Fail values in the csv file
python3 lf_ftp.py --file_sizes 1MB --mgr 192.168.204.74 --traffic_duration 1m  --directions Download --clients_type Real  --bands 5G
 --upstream_port eth1 --device_csv_name device.csv

EXAMPLE-9:
Command Line Interface to run download scenario by Configuring Real Devices with SSID, Password, and Security
python3 lf_ftp.py --file_sizes 1MB --mgr 192.168.213.218 --traffic_duration 1m  --directions Download --clients_type Real  --bands 5G
 --upstream_port eth1 --ssid NETGEAR_5G --passwd Password@123 --security wpa2 --config

EXAMPLE-10:
Command Line Interface to run download scenario by setting the same expected Pass/Fail value for all devices with configuration
python3 lf_ftp.py --file_sizes 1MB --mgr 192.168.213.218 --traffic_duration 1m  --directions Download --clients_type Real  --bands 5G
 --upstream_port eth1 --ssid NETGEAR_2G --passwd Password@123 --security wpa2 --expected_passfail_value 4 --config

EXAMPLE-11:
Command Line Interface to run download scenario by setting device specific Pass/Fail values in the csv file without configuration
python3 lf_ftp.py --file_sizes 1MB --mgr 192.168.213.218 --traffic_duration 1m  --directions Download --clients_type Real  --bands 5G
 --upstream_port eth1 --ssid NETGEAR_2G --passwd Password@123 --security wpa2 --device_csv_name device.csv

EXAMPLE-12:
Command Line Interface to run download scenario by Configuring Devices in Groups with Specific Profiles
python3 lf_ftp.py --file_sizes 1MB --mgr 192.168.213.218  --traffic_duration 1m  --directions Download --clients_type Real  --bands 5G
 --upstream_port eth1 --file_name g219 --group_name grp1 --profile_name Open3

EXAMPLE-13:
Command Line Interface to run download scenario by Configuring Devices in Groups with Specific Profiles and expected Pass/Fail values
python3 lf_ftp.py --file_sizes 1MB --mgr 192.168.213.218 --traffic_duration 1m  --directions Download --clients_type Real  --bands 5G
 --upstream_port eth1 --file_name g219 --group_name grp1 --profile_name Open3 --expected_passfail_value 3 --wait_time 30

 EXAMPLE-14:
Command Line Interface to run download scenario for Real clients with only coordinates
python3 lf_ftp.py --ssid Netgear-5g --passwd sharedsecret --file_sizes 10MB --mgr 192.168.207.78 --traffic_duration 1m
--security wpa2 --directions Download --clients_type Real --ap_name Netgear --bands 5G --upstream_port eth1 --robot_test --robot_ip 192.168.204.101 --coordinate 3,4

EXAMPLE-15:
Command Line Interface to run download scenario for Real clients with coordinates and rotations
python3 lf_ftp.py --ssid Netgear-5g --passwd sharedsecret --file_sizes 10MB --mgr 192.168.207.78 --traffic_duration 1m
--security wpa2 --directions Download --clients_type Real --ap_name Netgear --bands 5G --upstream_port eth1 --robot_test --robot_ip 192.168.204.101 --coordinate 3,4 --rotation 30,45

SCRIPT_CLASSIFICATION : Test

SCRIPT_CATEGORIES:   Performance,  Functional,  Report Generation

NOTES:
After passing cli, a list will be displayed on terminal which contains available resources to run test.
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
    required = parser.add_argument_group('Required arguments to run lf_ftp.py')
    optional = parser.add_argument_group('Optional arguments to run lf_ftp.py')

    required.add_argument('--mgr', help='hostname for where LANforge GUI is running [default = localhost]', default='localhost')
    required.add_argument('--mgr_port', help='port LANforge GUI HTTP service is running on [default = 8080]', default=8080)
    optional.add_argument('--local_lf_report_dir', help='--local_lf_report_dir override the report path, primary use when running test in test suite', default="")
    required.add_argument('--upstream_port', help='non-station port that generates traffic: eg: eth1 [default = eth1]', default='eth1')
    required.add_argument('--ssid', type=str, help='Enter ssid')
    required.add_argument('--passwd', type=str, help='Enter password for ssid provided')
    required.add_argument('--security', type=str, help='Enter the security')
    required.add_argument('--group_name', type=str, help='Specify the groups name that contains a list of devices. Example: group1,group2')
    required.add_argument('--profile_name', type=str, help='Specify the profile name to apply configurations to the devices.')
    required.add_argument('--file_name', type=str, help='Specify the file name containing group details. Example:file1')
    required.add_argument('--ap_name', type=str, help='Enter the Access point or router name')
    optional.add_argument('--ap_ip', type=str, help='Enter ip of accesspoint or router')
    optional.add_argument('--twog_radio', type=str, help='specify radio for 2.4G clients [default = wiphy1]', default='wiphy1')
    optional.add_argument('--fiveg_radio', type=str, help='specify radio for 5G client [default = wiphy0]', default='wiphy0')
    optional.add_argument('--sixg_radio', type=str, help='specify radio for 6G clients [default = wiphy2]', default='wiphy2')
    optional.add_argument('--lf_username', help="Enter the lanforge user name. Example : 'lanforge' ", default="lanforge")
    optional.add_argument('--lf_password', help="Enter the lanforge password. Example : 'lanforge' ", default="lanforge")
    # parser.add_argument('--twog_duration', nargs="+", help='Pass and Fail duration for 2.4G band in minutes')
    # parser.add_argument('--fiveg_duration', nargs="+", help='Pass and Fail duration for 5G band in minutes')
    # parser.add_argument('--both_duration', nargs="+", help='Pass and Fail duration for Both band in minutes')
    required.add_argument('--traffic_duration', help='duration for layer 4 traffic running in minutes or seconds or hours. Example : 30s,3m,48h')
    required.add_argument('--clients_type', help='Enter the type of clients on which the test is to be run. Example: "Virtual","Real"')
    # webGUI ARGS
    required.add_argument('--dowebgui', help="If true will execute script for webgui", default=False)
    # allow for test run as seconds, minutes, etc
    # TODO: add --debug support
    optional.add_argument('--ssh_port', type=int, help="specify the shh port: eg 22 [default = 22]", default=22)

    # Test variables
    optional.add_argument('--bands', nargs="+", help='select bands for virtul clients Example : "5G","2.4G","6G" ',
                          default=["5G", "2.4G", "6G" "Both"])
    required.add_argument('--directions', nargs="+", help='Enter the traffic direction. Example : "Download","Upload"',
                          default=["Download", "Upload"])
    required.add_argument('--file_sizes', nargs="+", help='File Size Example : "1000MB"',
                          default=["2MB", "500MB", "1000MB"])
    optional.add_argument('--num_stations', type=int, help='number of virtual stations', default=0)
    # parser.add_argument('--num_stations_real', type=int, help='--num_stations_real is number of stations', default=0)
    optional.add_argument('--result_dir', help='Specify the result dir to store the runtime logs', default='')
    optional.add_argument('--device_list', help='Enter the devices on which the test should be run', default=[])
    optional.add_argument('--test_name', help='Specify test name to store the runtime csv results', default=None)
    optional.add_argument('--expected_passfail_value', help='Enter the expected number of urls ', default=None)
    optional.add_argument('--device_csv_name', type=str, help='Enter the csv name to store expected url values', default=None)
    optional.add_argument('--wait_time', type=int, help='Enter the maximum wait time for configurations to apply', default=60)
    optional.add_argument('--config', action="store_true", help='Specify for configuring the devices')
    # kpi_csv arguments
    optional.add_argument(
        "--test_rig",
        default="",
        help="test rig for kpi.csv, testbed that the tests are run on")
    optional.add_argument(
        "--test_tag",
        default="",
        help="test tag for kpi.csv,  test specific information to differenciate the test")
    optional.add_argument(
        "--dut_hw_version",
        default="",
        help="dut hw version for kpi.csv, hardware version of the device under test")
    optional.add_argument(
        "--dut_sw_version",
        default="",
        help="dut sw version for kpi.csv, software version of the device under test")
    optional.add_argument(
        "--dut_model_num",
        default="",
        help="dut model for kpi.csv,  model number / name of the device under test")
    optional.add_argument(
        "--dut_serial_num",
        default="",
        help="dut serial for kpi.csv, serial number / serial number of the device under test")
    optional.add_argument(
        "--test_priority",
        default="",
        help="dut model for kpi.csv,  test-priority is arbitrary number")
    optional.add_argument(
        "--test_id",
        default="FTP Data",
        help="test-id for kpi.csv,  script or test name")
    optional.add_argument(
        '--csv_outfile',
        help="--csv_outfile <Output file for csv data>",
        default="")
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

    optional.add_argument('--get_live_view', help="If true will heatmap will be generated from testhouse automation WebGui ", action='store_true')
    optional.add_argument('--total_floors', help="Total floors from testhouse automation WebGui ", default="0")
    # robot test arguments
    optional.add_argument("--robot_test", help='to trigger robot test', action='store_true')
    optional.add_argument('--robot_ip', type=str, default='', help='hostname for where Robot server is running')
    optional.add_argument('--coordinate', type=str, default='', help="The coordinate contains list of coordinates to be ")
    optional.add_argument('--rotation', type=str, default='', help="The set of angles to rotate at a particular point")
    optional.add_argument('--do_bandsteering', help='Enable bandsteering', action='store_true')
    optional.add_argument('--measurement_mode', choices=['per_point', 'continuous'], default='per_point',
                          help="Robot measurement mode: 'per_point' runs the test at each point (and angle), "
                               "'continuous' keeps the test running while the robot moves through the points --cycles times "
                               "(--traffic_duration is not used and defaults to 1m)")
    optional.add_argument('--cycles', type=int, default=1, help='No of times the robot goes through the points in a continuous or band steering run')
    optional.add_argument('--bssids', type=str, default='', help='hostname for where Robot server is running')
    optional.add_argument("--duration_to_skip", type=int, help='Specify the maximum time in seconds to skip a point if there is an obstacle', default=60)

    # logging configuration
    optional.add_argument(
        "--lf_logger_config_json",
        help="--lf_logger_config_json <json file> , json configuration of logger")

    # help summary
    optional.add_argument('--help_summary', action="store_true", help='Show summary of what this script does')
    # IoT test arguments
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
    optional.add_argument('--wifi_analysis', '--wifi-analysis',
                          dest='wifi_analysis',
                          action='store_true',
                          help='Analyze real-client wifi-msgs (connects/disconnects/scans/association rejections) '
                               'for the duration of the test and include the results in the report')

    bg_ping_args = parser.add_argument_group('Background ping')
    bg_ping_args.add_argument('--enable_bg_ping', '--bg_ping',
                              dest='enable_bg_ping',
                              action='store_true',
                              help='Run a ping on the real clients in the background while the test runs and report its statistics at the end of the report')
    bg_ping_args.add_argument('--bg_ping_target',
                              type=str,
                              default=None,
                              help='IP, domain name or LANforge port the background ping should target. Defaults to the upstream port of the test when not given')
    bg_ping_args.add_argument('--bg_ping_interval',
                              type=float,
                              default=1,
                              help='Packet interval of the background ping in seconds. Defaults to 1')

    args = parser.parse_args()

    help_summary = '''\
lf_ftp.py will verify that N clients are connected on a specified band and can simultaneously download/upload
some amount of file data from the FTP server while measuring the time taken by clients to download/upload the file.
'''
    if args.help_summary:
        print(help_summary)
        exit(0)

    # set up logger
    logger_config = lf_logger_config.lf_logger_config()
    if args.lf_logger_config_json:
        # logger_config.lf_logger_config_json = "lf_logger_config.json"
        logger_config.lf_logger_config_json = args.lf_logger_config_json
        logger_config.load_lf_logger_config()

    # 1st time stamp for test duration
    # time_stamp1 = datetime.now()

    # use for creating ftp_test dictionary
    interation_num = 0

    # empty dictionary for whole test data
    ftp_data = {}
    if args.iot_test:
        iot_ip = args.iot_ip
        iot_port = args.iot_port
        iot_iterations = args.iot_iterations
        iot_delay = args.iot_delay
        iot_device_list = args.iot_device_list
        iot_testname = args.iot_testname
        iot_increment = args.iot_increment
        if args.iot_iterations > 1:
            thread = threading.Thread(target=trigger_iot, args=(iot_ip, iot_port, iot_iterations, iot_delay, iot_device_list, iot_testname, iot_increment))
            thread.start()
        else:
            total_secs = duration_to_seconds(args.traffic_duration)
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

    def pass_fail_duration(band, file_size):
        '''Method for set duration according file size and band which are given by user'''

        if band == "2.4G":
            if len(args.file_sizes) is not len(args.twog_duration):
                raise Exception("Give proper Pass or Fail duration for 2.4G band")

            for size in args.file_sizes:
                if size == file_size:
                    index = list(args.file_sizes).index(size)
                    duration = args.twog_duration[index]
        elif band == "5G":
            if len(args.file_sizes) is not len(args.fiveg_duration):
                raise Exception("Give proper Pass or Fail duration for 5G band")
            for size in args.file_sizes:
                if size == file_size:
                    index = list(args.file_sizes).index(size)
                    duration = args.fiveg_duration[index]
        else:
            if len(args.file_sizes) is not len(args.both_duration):
                raise Exception("Give proper Pass or Fail duration for 5G band")
            for size in args.file_sizes:
                if size == file_size:
                    index = list(args.file_sizes).index(size)
                    duration = args.both_duration[index]
        if duration.isdigit():
            duration = int(duration)
        else:
            duration = float(duration)

        return duration

    validate_args(args)
    # Continuous robot run lasts until the robot finishes its laps, so --traffic_duration is optional there (default 1m)
    if not args.traffic_duration and (args.do_bandsteering or (args.robot_test and args.measurement_mode == "continuous")):
        args.traffic_duration = "1m"
    if args.traffic_duration.endswith('s') or args.traffic_duration.endswith('S'):
        args.traffic_duration = int(args.traffic_duration[0:-1])
    elif args.traffic_duration.endswith('m') or args.traffic_duration.endswith('M'):
        args.traffic_duration = int(args.traffic_duration[0:-1]) * 60
    elif args.traffic_duration.endswith('h') or args.traffic_duration.endswith('H'):
        args.traffic_duration = int(args.traffic_duration[0:-1]) * 60 * 60
    elif args.traffic_duration.endswith(''):
        args.traffic_duration = int(args.traffic_duration)

    # Wi-Fi connectivity analysis (--wifi_analysis): started once on the first Real iteration and handed to every
    # FtpTest created after it, so it covers all the bands, directions and file sizes
    wifi_analysis_obj = None
    wifi_analysis_start_time = None
    wifi_analysis_requested = getattr(args, 'wifi_analysis', False)

    def stop_wifi_analysis_on(test_obj):
        '''Hands the running Wi-Fi connectivity analysis to test_obj and stops it there
        (after all the iterations, or before the test ends early). Does nothing if it is not running.'''
        nonlocal wifi_analysis_obj
        if wifi_analysis_obj:
            test_obj.wifi_analysis = wifi_analysis_obj
            test_obj.wifi_analysis_start_time = wifi_analysis_start_time
            test_obj.wifi_analysis_monitoring = True
            test_obj.stop_wifi_analysis()
            wifi_analysis_obj = None

    # Background ping (--enable_bg_ping): started once on the first Real iteration and handed to every FtpTest created
    # after it, so it covers all the bands, directions and file sizes. It is stopped after all the iterations (before the
    # report is built) and cleaned up after the report, or before the test ends early
    background_ping = None
    background_ping_requested = getattr(args, 'enable_bg_ping', False)
    background_ping_stopped = False

    def stop_background_ping_on(test_obj, cleanup=False):
        '''Hands the running background ping to test_obj and stops it there (only once, which fills its statistics).
        With cleanup=True its endpoints are also removed and it is dropped. Does nothing if it is not running.'''
        nonlocal background_ping, background_ping_stopped
        if background_ping:
            test_obj.background_ping = background_ping
            if not background_ping_stopped:
                background_ping_stopped = True
                try:
                    background_ping.stop_background_ping()
                except (Exception, SystemExit) as error:
                    logger.warning("Background ping results could not be collected: %s", error)
            if cleanup:
                try:
                    background_ping.cleanup()
                except (Exception, SystemExit) as error:
                    logger.warning("Background ping could not be cleaned up: %s", error)
                background_ping = None

    # For all combinations ftp_data of directions, file size and client counts, run the test
    for band in args.bands:
        for direction in args.directions:
            for file_size in args.file_sizes:
                # Start Test
                obj = FtpTest(lfclient_host=args.mgr,
                              lfclient_port=args.mgr_port,
                              result_dir=args.result_dir,
                              upstream=args.upstream_port,
                              dut_ssid=args.ssid,
                              group_name=args.group_name,
                              profile_name=args.profile_name,
                              file_name=args.file_name,
                              dut_passwd=args.passwd,
                              dut_security=args.security,
                              num_sta=args.num_stations,
                              band=band,
                              ap_name=args.ap_name,
                              file_size=file_size,
                              direction=direction,
                              twog_radio=args.twog_radio,
                              fiveg_radio=args.fiveg_radio,
                              sixg_radio=args.sixg_radio,
                              lf_username=args.lf_username,
                              lf_password=args.lf_password,
                              # duration=pass_fail_duration(band, file_size),
                              traffic_duration=args.traffic_duration,
                              ssh_port=args.ssh_port,
                              clients_type=args.clients_type,
                              dowebgui=args.dowebgui,
                              device_list=args.device_list,
                              test_name=args.test_name,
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
                              do_bandsteering=args.do_bandsteering,
                              cycles=args.cycles,
                              bssids=args.bssids,
                              duration_to_skip=args.duration_to_skip,
                              measurement_mode=args.measurement_mode
                              )

                interation_num = interation_num + 1
                obj.file_create()
                if args.clients_type == "Real":
                    if not isinstance(args.device_list, list):
                        obj.device_list = obj.filter_iOS_devices(args.device_list)
                        if len(obj.device_list) == 0:
                            logger.info("There are no devices available")
                            stop_wifi_analysis_on(obj)
                            stop_background_ping_on(obj, cleanup=True)
                            exit(1)
                    configured_device, configuration = obj.query_realclients()

                if args.dowebgui and args.group_name:
                    # If no devices are configured,update the Web UI with "Stopped" status
                    if len(configured_device) == 0:
                        logger.warning("No device is available to run the test")
                        obj1 = {
                            "status": "Stopped",
                            "configuration_status": "configured"
                        }
                        obj.updating_webui_runningjson(obj1)
                        stop_wifi_analysis_on(obj)
                        stop_background_ping_on(obj, cleanup=True)
                        return
                    # If devices are configured, update the Web UI with the list of configured devices
                    else:
                        obj1 = {
                            "configured_devices": configured_device,
                            "configuration_status": "configured"
                        }
                        obj.updating_webui_runningjson(obj1)
                obj.set_values()
                obj.precleanup()
                obj.build()
                if not obj.passes():
                    logger.info(obj.get_fail_message())
                    stop_wifi_analysis_on(obj)
                    stop_background_ping_on(obj, cleanup=True)
                    exit(1)

                if obj.clients_type == 'Real':
                    obj.monitor_cx()
                    logger.info(f'Test started on the devices : {obj.input_devices_list}')
                    if background_ping_requested:
                        # Start the background ping once; it keeps running until all the iterations are done
                        background_ping_requested = False
                        try:
                            background_ping = lf_interop_ping.Ping(host=args.mgr, port=args.mgr_port,
                                                                   target=args.bg_ping_target or args.upstream_port,
                                                                   interval=args.bg_ping_interval, sta_list=[], real=True,
                                                                   virtual=False, duration=0)
                            started = background_ping.start_background_ping(obj.input_devices_list)
                        except (Exception, SystemExit) as error:
                            logger.warning("Background ping could not be started: %s", error)
                            started = False
                        if not started:
                            if background_ping:
                                # remove whatever the failed start may have left on the LANforge
                                try:
                                    background_ping.cleanup()
                                except (Exception, SystemExit) as error:
                                    logger.warning("Background ping could not be cleaned up: %s", error)
                            background_ping = None
                    if background_ping:
                        # Hand the running background ping to this iteration's FtpTest
                        obj.background_ping = background_ping
                    if wifi_analysis_requested:
                        # Start the Wi-Fi connectivity analysis once; it keeps running until all the iterations are done
                        wifi_analysis_requested = False
                        obj.start_wifi_analysis(host=args.mgr, port=args.mgr_port,
                                                device_list=obj.input_devices_list)
                        if obj.wifi_analysis_monitoring:
                            wifi_analysis_obj = obj.wifi_analysis
                            wifi_analysis_start_time = obj.wifi_analysis_start_time
                    elif wifi_analysis_obj:
                        # Hand the running Wi-Fi connectivity analysis to this iteration's FtpTest
                        obj.wifi_analysis = wifi_analysis_obj
                        obj.wifi_analysis_start_time = wifi_analysis_start_time
                        obj.wifi_analysis_monitoring = True
                # First time stamp
                time1 = datetime.now()
                logger.info("Traffic started running at %s", time1)
                if args.robot_test:
                    # Perform robot-specific operations
                    obj.perform_robo()
                    # The robot could not reach any coordinate, so nothing was measured and there is no report to build
                    if not hasattr(obj, 'data'):
                        logger.error("No data was collected because the robot could not reach any coordinate; ending the test.")
                        # tell the WebGUI the robot run is over (Test_status Aborted in nav_data.json)
                        obj.robot_obj.update_nav_data_for_all_cxs_stopped()
                        obj.postcleanup()
                        stop_wifi_analysis_on(obj)
                        stop_background_ping_on(obj, cleanup=True)
                        exit(1)
                else:
                    obj.start(False, False)
                    # to fetch runtime values during the execution and fill the csv.
                    if args.dowebgui or args.clients_type == "Real":
                        obj.monitor_for_runtime_csv()
                        obj.my_monitor_for_real_devices()
                    else:
                        time.sleep(args.traffic_duration)
                        obj.my_monitor()

                # # return list of download/upload completed time stamp
                # time_list = obj.my_monitor(time1)
                # # print("pass_fail_duration - time_list:{time_list}".format(time_list=time_list))
                # # check pass or fail
                # pass_fail = obj.pass_fail_check(time_list)

                # # dictionary of whole data
                # ftp_data[interation_num] = obj.ftp_test_data(time_list, pass_fail, args.bands, args.file_sizes,
                #                                              args.directions, args.num_stations)
                # # print("pass_fail_duration - ftp_data:{ftp_data}".format(ftp_data=ftp_data))
                    obj.stop()
                    print("Traffic stopped running")

                obj.postcleanup()
                time2 = datetime.now()
                logger.info("Test ended at %s", time2)

    # Stop the background ping after all the iterations (before the WebGUI check below, which can end the test),
    # on the last FtpTest, which builds the report
    stop_background_ping_on(obj)

    # Stop the Wi-Fi connectivity analysis after all the iterations (before the WebGUI check below, which can end the test),
    # on the last FtpTest, which builds the report
    stop_wifi_analysis_on(obj)

    if args.dowebgui and not os.path.isdir(obj.result_dir):
        logger.warning("Results folder %s is gone (test deleted on the WebGUI); skipping the report", obj.result_dir)
        stop_background_ping_on(obj, cleanup=True)
        exit(0)

    # 2nd time stamp for test duration
    # time_stamp2 = datetime.now()

    # total time for test duration
    # test_duration = str(time_stamp2 - time_stamp1)[:-7]

    date = str(datetime.now()).split(",")[0].replace(" ", "-").split(".")[0]

    # print(ftp_data)

    input_setup_info = {
        "AP IP": args.ap_ip,
        "File Size": args.file_sizes,
        "Bands": args.bands,
        "Direction": args.directions,
        "Stations": args.num_stations,
        "Upstream": args.upstream_port,
        "SSID": args.ssid,
        "Security": args.security,
        "Contact": "support@candelatech.com"
    }
    if args.robot_test:
        # If robot test is enabled, add robot specific info to the report
        input_setup_info["Robot IP"] = args.robot_ip
        input_setup_info["Coordinate"] = args.coordinate
        if not obj.is_continuous_run:
            input_setup_info["Rotation"] = args.rotation
        elif obj.do_bandsteering:
            input_setup_info["Band Steering Cycles"] = args.cycles
        else:
            input_setup_info["Cycles"] = args.cycles

    # FOR WEB-UI // to fetch the last logs of the execution.
    if args.dowebgui and (not args.robot_test or obj.is_continuous_run):
        obj.data_for_webui["status"] = ["STOPPED"] * len(obj.url_data)

        df1 = pd.DataFrame(obj.data_for_webui)
        df1.to_csv('{}/ftp_datavalues.csv'.format(obj.result_dir), index=False)
    iot_summary = None
    if args.iot_test and args.iot_testname:
        base = os.path.join("results", args.iot_testname)
        p = os.path.join(base, "iot_summary.json")
        if os.path.exists(p):
            with open(p) as f:
                iot_summary = json.load(f)
    # Report generation when groups are specified
    if args.group_name:
        obj.generate_report(ftp_data, date, input_setup_info, test_rig=args.test_rig,
                            test_tag=args.test_tag, dut_hw_version=args.dut_hw_version,
                            dut_sw_version=args.dut_sw_version, dut_model_num=args.dut_model_num,
                            dut_serial_num=args.dut_serial_num, test_id=args.test_id,
                            bands=args.bands, csv_outfile=args.csv_outfile, local_lf_report_dir=args.local_lf_report_dir, config_devices=configuration, iot_summary=iot_summary)
    # Generating report without group-specific device configuration
    else:
        obj.generate_report(ftp_data, date, input_setup_info, test_rig=args.test_rig,
                            test_tag=args.test_tag, dut_hw_version=args.dut_hw_version,
                            dut_sw_version=args.dut_sw_version, dut_model_num=args.dut_model_num,
                            dut_serial_num=args.dut_serial_num, test_id=args.test_id,
                            bands=args.bands, csv_outfile=args.csv_outfile, local_lf_report_dir=args.local_lf_report_dir, iot_summary=iot_summary)

    # The report is built, remove the background ping endpoints from the LANforge
    stop_background_ping_on(obj, cleanup=True)

    if args.dowebgui:
        obj.copy_reports_to_home_dir()


if __name__ == '__main__':
    main()
