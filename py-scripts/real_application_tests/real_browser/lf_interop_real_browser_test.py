#!/usr/bin/env python3
"""
Purpose: To be generic script for LANforge-Interop devices(Real clients) which runs layer4-7 traffic
    For now the test script supports Real Browser test for Androids and Laptops.

Pre-requisites: Real clients should be connected to the LANforge MGR and Interop app should be open on the real clients which are connected to Lanforge

            Name: lf_interop_real_browser_test.py

            Example-1 :
            Command Line Interface to run url in the Browser with specified URL and duration:
            python3 lf_interop_real_browser_test.py --mgr 192.168.214.219 --url "https://google.com" --duration 10m --debug --upstream_port 1.1.eth1

                CASE-1:
                If not specified it takes the default url (default url is https://google.com)

            Example-2:
            Command Line Interface to run url in the Browser with specified Resources:
            python3 lf_interop_real_browser_test.py --mgr 192.168.214.219 --url "https://google.com" --duration 10m --device_list 1.10,1.12 --debug --upstream_port 1.1.eth1

            Example-3:
            Command Line Interface to run url in the Browser with specified urls_per_tennm (specify the number of url you want to test in the given duration):
            python3 lf_interop_real_browser_test.py --mgr 192.168.214.219 --url "https://google.com" --duration 10m --device_list 1.10,1.12 --count 10 --debug --upstream_port 1.1.eth1

                CASE-1:
                If not specified it takes the default count value (default count is 1)

            Example-4:
            Command Line Interface to run the Real Browser Test with Device Configuration
            python3 lf_interop_real_browser_test.py --mgr 192.168.204.74 --url "https://google.com" --duration 1m --debug --upstream_port 1.1.eth1
            --ssid NETGEAR_5G_wpa2 --passwd Password@123 --encryp wpa2 --config

            Example-5:
            Command Line Interface to run the Real Browser Test with groups and profiles
            python3 lf_interop_real_browser_test.py --mgr 192.168.204.74 --url "https://google.com" --duration 1m --debug --upstream_port 1.1.eth1
            --file_name grplaptops --group_name group1,group2 --profile_name netgear2g,netgear2g

            Example-6:
            Command Line Interface to run the Test along with IOT without device list
            python3  lf_interop_real_browser_test.py --mgr 192.168.207.78 --duration 1 --url https://google.com --count 10 --upstream_port 192.168.200.191
            --expected_passfail_value 5 --iot_test --iot_testname "Real_Browser_Iot"

            Example-7:
            Command Line Interface to run the Test along with IOT with device list
            python3  lf_interop_real_browser_test.py --mgr 192.168.207.78 --duration 1 --url https://google.com --count 10 --upstream_port 192.168.200.191
            --expected_passfail_value 5 --iot_test --iot_testname "Real_Browser_Iot" --iot_device_list "switch.smart_plug_1_socket_1"

            Example-8:
            Command Line Interface to run the Real Browser Test with Robo and Device list
            python3 lf_interop_real_browser_test.py --mgr 192.168.207.78 --url "https://google.com" --duration 1m --debug --upstream_port 192.168.200.198
            --coordinates 1 --do_robo --robo_ip 192.168.200.140 --rotations 30 --device_list 1.5,1.11

            Example-9:
            Command Line Interface to run the Real Browser Test with Robo bandsteering and Device list
            python3 lf_interop_real_browser_test.py --mgr 192.168.207.78 --duration 1 --url https://google.com --device_list 1.11,1.10 --count 10
            --upstream_port 192.168.204.90 --expected_passfail_value 5 --do_robo --robo_ip 192.168.200.140 --coordinates 3,2,1 --rotations ""
            --duration_to_skip 1 --do_bandsteering --cycles 1 --bssids 94:A6:7E:74:26:31,94:A6:7E:74:26:22

            Example-10:
            Command Line Interface to run the Real Browser Test while the robot moves through the points (continuous robot run, no band steering)
            python3 lf_interop_real_browser_test.py --mgr 192.168.207.78 --url https://google.com --device_list 1.11,1.10 --count 10
            --upstream_port 192.168.204.90 --do_robo --robo_ip 192.168.200.140 --coordinates 3,2,1 --duration_to_skip 1
            --measurement_mode continuous --cycles 2


            SCRIPT CLASSIFICATION: Test

            SCRIPT_CATEGORIES:   Performance,  Functional, Report Generation

            NOTES:
                1. Use './lf_interop_real_browser_test.py --help' to see command line usage and options.
                2. Always specify the duration in minutes (for example: --duration 3 indicates a duration of 3 minutes).
                3. If --device_list are not given after passing the CLI, a list of available devices will be displayed on the terminal.
                4. Enter the resource numbers separated by commas (,) in the resource argument and also enclose in double quotes (e.g. : 1.10,1.12).
                5. For --url, you can specify the URL (e.g., https://google.com).
                6. To run the test by specifying the incremental capacity, enable the --incremental flag.

            STATUS: BETA RELEASE

            VERIFIED_ON:
            Working date - 29/07/2024
            Build version - 5.4.8
            kernel version - 6.2.16+

            License: Free to distribute and modify. LANforge systems must be licensed.
            Copyright 2023 Candela Technologies Inc.



"""

import sys
import os
import importlib
import argparse
import time
import pandas as pd
import logging
import json
import shutil
import asyncio
from datetime import datetime, timedelta
# from lf_graph import lf_bar_graph_horizontal
from flask import Flask, request, jsonify
import threading
import csv
import re
import traceback
import requests
import platform
import subprocess
import signal

WINDOWS_REAL_BROWSER_DIR = r".\local\real_application_test\real_browser"
LINUX_REAL_BROWSER_DIR = "./local/real_application_test/real_browser"
MACOS_REAL_BROWSER_DIR = "./local/real_application_test/real_browser"

sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../..'))
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../../..")))

# Import specific modules from custom paths using importlib
interop_modify = importlib.import_module("py-scripts.lf_interop_modify")
base = importlib.import_module('py-scripts.lf_base_interop_profile')
lf_csv = importlib.import_module("py-scripts.lf_csv")
realm = importlib.import_module("py-json.realm")
Realm = realm.Realm
base_RealDevice = base.RealDevice
lf_report = importlib.import_module("py-scripts.lf_report")
lf_report = lf_report.lf_report


lf_graph = importlib.import_module("py-scripts.lf_graph")
lf_bar_graph = lf_graph.lf_bar_graph
lf_scatter_graph = lf_graph.lf_scatter_graph
lf_bar_graph_horizontal = lf_graph.lf_bar_graph_horizontal
lf_line_graph = lf_graph.lf_line_graph
lf_stacked_graph = lf_graph.lf_stacked_graph
lf_horizontal_stacked_graph = lf_graph.lf_horizontal_stacked_graph

DeviceConfig = importlib.import_module("py-scripts.DeviceConfig")
port_utils = importlib.import_module("py-json.port_utils")
PortUtils = port_utils.PortUtils

# Set up logging configuration for the script
logger = logging.getLogger(__name__)
lf_logger_config = importlib.import_module("py-scripts.lf_logger_config")

logger = logging.getLogger(__name__)
log = logging.getLogger('werkzeug')
log.setLevel(logging.ERROR)

from IOT.iot_helper import start_iot_thread, with_iot_params_in_table, add_iot_report_section  # noqa: E402

# robo_base_class = importlib.import_module("py-scripts.lf_robo_base_class")
robo_base_class = importlib.import_module("py-scripts.lf_base_robo")


class RealBrowserTest(Realm):
    def __init__(self,
                 host,
                 ssid,
                 passwd,
                 encryp,
                 suporrted_release=None,
                 max_speed=None,
                 url=None,
                 count=None,
                 duration=None,
                 resource_ids=None,
                 dowebgui=False,
                 result_dir="",
                 test_name=None,
                 incremental=None,
                 no_postcleanup=False,
                 no_precleanup=False,
                 file_name=None,
                 group_name=None,
                 profile_name=None,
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
                 upstream_port=None,
                 device_csv_name=None,
                 expected_passfail_value=None,
                 wait_time=60,
                 config=None,
                 selected_groups=None,
                 selected_profiles=None,
                 robo_ip="127.0.0.1",
                 do_bandsteering=False,
                 measurement_mode="per_point",
                 cycles=1,
                 bssids=None,
                 coordinates_list=None,
                 angles_list=None,
                 do_robo=False,
                 current_cord="",
                 current_angle=None,
                 rotations_enabled=False,
                 duration_to_skip=None,
                 windows_dir=WINDOWS_REAL_BROWSER_DIR,
                 linux_dir=LINUX_REAL_BROWSER_DIR,
                 mac_dir=MACOS_REAL_BROWSER_DIR
                 ):
        super().__init__(lfclient_host=host, lfclient_port=8080)
        # Initialize attributes with provided parameters
        self.original_dir = os.getcwd()
        self.host = host
        self.ssid = ssid
        self.report_ssid = ssid
        self.passwd = passwd
        self.encryp = encryp
        self.supported_release = suporrted_release
        self.max_speed = max_speed
        self.url = url
        self.count = count
        self.duration = duration
        self.resource_ids = resource_ids
        self.dowebgui = dowebgui
        self.result_dir = result_dir
        self.test_name = test_name
        self.incremental = incremental
        self.no_postcleanup = no_postcleanup
        self.no_precleanup = no_precleanup
        self.direction = "dl"
        self.dest = "/dev/null"
        self.windows_dir = windows_dir
        self.linux_dir = linux_dir
        self.mac_dir = mac_dir

        self.app = Flask(__name__)
        self.app.logger.setLevel(logging.WARNING)
        self.laptop_stats = {}
        self.mobile_stats = {}
        self.missing_cx_logged = set()
        self.user_name = None
        self.hw = None
        self.mac_list = None
        self.csv_file_names = []
        self.log_file_names = []
        self.stop_signal = False
        self.webui_stop_clicked = False
        self.device_targets = {}
        self.mac = 0
        self.windows = 0
        self.linux = 0
        self.android = 0
        self.iteration_value = 0

        self.webui_hostnames = []
        self.webui_ostypes = []
        self.webui_devices = None
        self.hostname_os_combination = None
        self.stop_mobile_cx = True

        # Initialize additional attributes
        self.adb_device_list = None
        self.phn_name = []
        self.device_name = []
        self.android_devices = []
        self.other_os_list = []
        self.android_list = []
        self.other_list = []
        self.real_sta_data_dict = {}
        self.ip_map = {}
        self.health = None
        self.phone_data = None
        self.max_speed = 0  # infinity
        self.quiesce_after = 0  # infinity
        self.generic_endps_profile = self.new_generic_endp_profile()
        self.generic_endps_profile.type = 'real_browser'
        self.generic_endps_profile.name_prefix = "rb"
        self.endpoint_last_status = {}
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
        self.upstream_port = upstream_port
        self.expected_passfail_value = expected_passfail_value
        self.device_csv_name = device_csv_name
        self.wait_time = wait_time
        self.config = config
        self.selected_groups = selected_groups
        self.selected_profiles = selected_profiles
        self.config_obj = None
        # Initialize RealDevice instance
        self.devices = base_RealDevice(manager_ip=self.host, selected_bands=[])
        # Initialize local realm
        self.local_realm = realm.Realm(lfclient_host=self.host, lfclient_port=8080)
        self.port_util = PortUtils(self.local_realm)
        # Initialize HTTP profile for testing
        self.http_profile = self.local_realm.new_http_profile()
        # Initialize interoperability instance for WiFi testing
        self.interop = base.BaseInteropWifi(manager_ip=self.host,
                                            port=8080,
                                            ssid=self.ssid,
                                            passwd=self.passwd,
                                            encryption=self.encryp,
                                            release=self.supported_release,
                                            screen_size_prcnt=0.4,
                                            _debug_on=False,
                                            _exit_on_error=False)
        # Initialize utility
        self.utility = base.UtilityInteropWifi(host_ip=self.host)
        self.serial_list = []
        self.do_robo = do_robo
        self.do_bandsteering = do_bandsteering
        # measurement mode: 'per_point' browses at each point, 'continuous' keeps browsing while the robot moves.
        # Band steering always moves continuously; do_bandsteering only adds the BSSID tracking report.
        self.is_continuous_run = do_bandsteering or (do_robo and measurement_mode == "continuous")
        if self.do_robo:
            self.robo_ip = robo_ip
            self.robo_obj = robo_base_class.RobotClass(robo_ip=self.robo_ip, angle_list=angles_list)
            self.robo_obj.robo_ip = self.robo_ip
            self.coordinates_list = coordinates_list
            self.angles_list = angles_list
            self.current_cord = current_cord
            self.current_angle = current_angle
            self.rotations_enabled = rotations_enabled
            self.band_csv_files = {}
            self.time_to_target = {}
            self.test_start_time = None
            self.cycles = cycles
            self.bandsteering_completed = False
            self.robo_obj.time_to_reach = int(duration_to_skip) * 60
            if bssids:
                self.bssids = [
                    b.strip().strip('"').strip("'").upper()
                    for b in bssids.split(",")
                ]
            else:
                self.bssids = []
            self.robo_csv_files = []
            self.robo_mobile_data = {}

    def get_test_results_data(self, test_results, group):
        groups_devices_map = self.config_obj.get_groups_devices(data=self.selected_groups, groupdevmap=True)
        group_hostnames = groups_devices_map.get(group, [])
        group_test_results = {}

        for key in test_results:
            group_test_results[key] = []

        for idx, hostname in enumerate(test_results["Hostname"]):
            if hostname in group_hostnames or hostname in self.serial_list:
                for key in test_results:
                    group_test_results[key].append(test_results[key][idx])

        return group_test_results

    def build(self):
        """
            If the pre-requisites are satisfied, this function gets the list of real devices connected to LANforge
            and processes them for Layer 4-7 traffic profile creation.
        """

        # # Initialize dictionaries and lists for data storage
        self.data = {}
        self.total_urls_dict = {}
        self.data_for_webui = {}
        self.all_cx_list = []
        self.prev_data = []
        self.present_data = []

        # Initialize lists for required parameters
        self.req_total_urls = []
        self.req_urls_per_sec = []
        self.req_uc_min_val = []
        self.req_uc_avg_val = []
        self.req_uc_max_val = []
        self.req_total_err = []
        self.device_type = []
        self.username = []
        self.ssid = []

        self.mode = []
        self.rssi = []
        self.channel = []
        self.tx_rate = []
        self.time_data = []
        self.temp = []
        self.total_duration = ""
        self.formatted_endtime_str = ""
        self.test_setup_info_incremental_values = None

        # Retrieve resource data for phones
        self.phone_data, self.laptops, self.laptop_os_types, self.user_name, self.mac_list = self.get_resource_data()

        self.direction = 'dl'
        self.dest = '/dev/null'
        self.max_speed = self.max_speed
        self.requests_per_ten = 100
        self.created_cx = self.http_profile.created_cx = self.convert_to_dict(self.phone_data)
        if not self.no_precleanup:
            self.precleanup()
        self.http_profile.created_cx.clear()

        self.new_port_list = [item.split('.')[2] for item in self.laptops]

        for port in self.laptops:
            self.pre_cleanup_stale_endpoint(port)
        for port in self.phone_data:
            self.pre_cleanup_stale_android_endpoint(port)

        if self.generic_endps_profile.create(ports=self.laptops, sleep_time=.5, real_client_os_types=self.laptop_os_types,):

            logging.info('Real client generic endpoint creation completed.')
        else:
            logging.error('Real client generic endpoint creation failed.')
            exit(0)

        for i in range(0, len(self.laptop_os_types)):
            if self.laptop_os_types[i] == 'windows':
                cmd = (
                    fr'"{self.windows_dir}\real_browser.bat" '
                    '--url "%s" --server "%s" --duration %s'
                    % (
                        self.url,
                        self.upstream_port,
                        self.duration,
                    )
                )
                self.generic_endps_profile.set_cmd(self.generic_endps_profile.created_endp[i], cmd)
            elif self.laptop_os_types[i] == 'linux':
                cmd = (
                    f"su -l lanforge {self.linux_dir}/ctrb.bash "
                    "%s %s %s %s"
                ) % (
                    self.new_port_list[i],
                    self.url,
                    self.upstream_port,
                    self.duration,
                )
                self.generic_endps_profile.set_cmd(self.generic_endps_profile.created_endp[i], cmd)
            elif self.laptop_os_types[i] == 'macos':
                cmd = (
                    f"sudo bash {self.mac_dir}/ctrb.bash "
                    "--url %s --server %s --duration %s"
                ) % (
                    self.url,
                    self.upstream_port,
                    self.duration,
                )
                self.generic_endps_profile.set_cmd(self.generic_endps_profile.created_endp[i], cmd)

        if len(self.phone_data) != 0:
            logging.info("Creating Layer-4 endpoints from the user inputs as test parameters")
            upload_name = self.phone_data[-1].split('.')[-1]

            if 'https' in self.url:
                self.url = self.url.replace("http://", "").replace("https://", "")
                self.create_real(ports=self.phone_data, sleep_time=.5,
                                 suppress_related_commands_=None, https=True,
                                 https_ip=self.url, interop=True, timeout=1000, media_source='1', media_quality='0', upload_name=upload_name)
            elif 'http' in self.url:
                self.url = self.url.replace("http://", "").replace("https://", "")
                self.create_real(ports=self.phone_data, sleep_time=.5,
                                 suppress_related_commands_=None, http=True,
                                 http_ip=self.url, interop=True, timeout=1000, media_source='1', media_quality='0', upload_name=upload_name)

            else:
                self.create_real(ports=self.phone_data, sleep_time=.5,
                                 suppress_related_commands_=None, real=True,
                                 http_ip=self.url, interop=True, timeout=1000, media_source='1', media_quality='0', upload_name=upload_name)

    def map_sta_ips_real(self, sta_list=None):
        if sta_list is None:
            sta_list = []
        for sta_eid in sta_list:
            eid = self.name_to_eid(sta_eid)
            sta_list = self.json_get("/port/%s/%s/%s?fields=alias,ip" % (eid[0], eid[1], eid[2]))
            if sta_list['interface'] is not None:
                eid_key = "{eid0}.{eid1}.{eid2}".format(eid0=eid[0], eid1=eid[1], eid2=eid[2])
                self.ip_map[eid_key] = sta_list['interface']['ip']

    def create_real(self, ports=None, sleep_time=.5, debug_=False, suppress_related_commands_=None, http=False, ftp=False, real=False,
                    https=False, user=None, passwd=None, source=None, ftp_ip=None, upload_name=None, http_ip=None,
                    https_ip=None, interop=None, media_source=None, media_quality=None, timeout=10, proxy_auth_type=0x2200, windows_list=None, get_url_from_file=False):
        if windows_list is None:
            windows_list = []
        if ports is None:
            ports = []
        cx_post_data = []
        self.map_sta_ips_real(ports)
        logger.info("Create HTTP CXs..." + __name__)

        for i in range(len(list(self.ip_map))):
            url = None
            if i != len(list(self.ip_map)) - 1:
                port_name = list(self.ip_map)[i]
                ip_addr = self.ip_map[list(self.ip_map)[i + 1]]
            else:
                port_name = list(self.ip_map)[i]
                ip_addr = self.ip_map[list(self.ip_map)[0]]

            if (ip_addr is None) or (ip_addr == ""):
                raise ValueError("HTTPProfile::create encountered blank ip/hostname")
            if interop:
                if list(self.ip_map)[i] in windows_list:
                    self.dest = 'NUL'
                if list(self.ip_map)[i] not in windows_list:
                    self.dest = '/dev/null'

            rv = self.local_realm.name_to_eid(port_name)
            '''
            shelf = self.local_realm.name_to_eid(port_name)[0]
            resource = self.local_realm.name_to_eid(port_name)[1]
            name = self.local_realm.name_to_eid(port_name)[2]
            '''
            shelf = rv[0]
            resource = rv[1]
            name = rv[2]

            if upload_name is not None:
                name = upload_name

            if http:
                if http_ip is not None:
                    if get_url_from_file:
                        self.port_util.set_http(port_name=name, resource=resource, on=True)
                        url = "%s %s %s" % ("", http_ip, "")
                        logger.info("HTTP url:{}".format(url))
                    else:
                        self.port_util.set_http(port_name=name, resource=resource, on=True)
                        url = "%s http://%s %s" % (self.direction, http_ip, self.dest)
                        logger.info("HTTP url:{}".format(url))
                else:
                    self.port_util.set_http(port_name=name, resource=resource, on=True)
                    url = "%s http://%s/ %s" % (self.direction, ip_addr, self.dest)
                    logger.info("HTTP url:{}".format(url))
            if https:
                if https_ip is not None:
                    self.port_util.set_http(port_name=name, resource=resource, on=True)
                    url = "%s https://%s %s" % (self.direction, https_ip, self.dest)
                else:
                    self.port_util.set_http(port_name=name, resource=resource, on=True)
                    url = "%s https://%s/ %s" % (self.direction, ip_addr, self.dest)

            if real:
                if http_ip is not None:
                    if get_url_from_file:
                        self.port_util.set_http(port_name=name, resource=resource, on=True)
                        url = "%s %s %s" % ("", http_ip, "")
                        logger.info("HTTP url:{}".format(url))
                    else:
                        self.port_util.set_http(port_name=name, resource=resource, on=True)
                        url = "%s %s %s" % (self.direction, http_ip, self.dest)
                        logger.info("HTTP url:{}".format(url))
                else:
                    self.port_util.set_http(port_name=name, resource=resource, on=True)
                    url = "%s %s/ %s" % (self.direction, ip_addr, self.dest)
                    logger.info("HTTP url:{}".format(url))

            if ftp:
                self.port_util.set_ftp(port_name=name, resource=resource, on=True)
                if user is not None and passwd is not None and source is not None:
                    if ftp_ip is not None:
                        ip_addr = ftp_ip
                    url = "%s ftp://%s:%s@%s%s %s" % (self.direction, user, passwd, ip_addr, source, self.dest)
                    logger.info("###### url:{}".format(url))
                else:
                    raise ValueError("user: %s, passwd: %s, and source: %s must all be set" % (user, passwd, source))
            if not http and not ftp and not https and not real:
                raise ValueError("Please specify ftp and/or http")

            if (url is None) or (url == ""):
                raise ValueError("HTTPProfile::create: url unset")
            if ftp:
                cx_name = 'rb_' + name + "_ftp"
            else:

                cx_name = 'rb_' + name + "_http"

            if interop is None:
                if upload_name is None:
                    endp_data = {
                        "alias": cx_name + "_l4",
                        "shelf": shelf,
                        "resource": resource,
                        "port": name,
                        "type": "l4_generic",
                        "timeout": timeout,
                        "url_rate": self.requests_per_ten,
                        "url": url,
                        "proxy_auth_type": 0x200,
                        "quiesce_after": self.quiesce_after,
                        "max_speed": self.max_speed
                    }
                else:
                    endp_data = {
                        "alias": cx_name + "_l4",
                        "shelf": shelf,
                        "resource": resource,
                        # "port": ports[0],
                        "port": rv[2],
                        "type": "l4_generic",
                        "timeout": timeout,
                        "url_rate": self.requests_per_ten,
                        "url": url,
                        "ssl_cert_fname": "ca-bundle.crt",
                        "proxy_port": 0,
                        "max_speed": self.max_speed,
                        "proxy_auth_type": 0x200,
                        "quiesce_after": self.quiesce_after
                    }
                set_endp_data = {
                    "alias": cx_name + str(resource) + "_l4",
                    "media_source": media_source,
                    "media_quality": media_quality,
                    # "media_playbacks":'0'
                }
                url = "cli-json/add_l4_endp"
                self.json_post(url, endp_data, debug_=debug_,
                               suppress_related_commands_=suppress_related_commands_)
                time.sleep(sleep_time)
                # If media source and media quality is given then this code will set media source and media quality for CX
                if media_source and media_quality:
                    url1 = "cli-json/set_l4_endp"
                    self.json_post(url1, set_endp_data, debug_=debug_,
                                   suppress_related_commands_=suppress_related_commands_)

                endp_data = {
                    "alias": "CX_" + cx_name + "_l4",
                    "test_mgr": "default_tm",
                    "tx_endp": cx_name + "_l4",
                    "rx_endp": "NA"
                }
                cx_post_data.append(endp_data)
                self.created_cx[cx_name + "_l4"] = "CX_" + cx_name + "_l4"
            else:  # If Interop is enabled then this code will work
                if upload_name is None:
                    endp_data = {
                        "alias": cx_name + str(resource) + "_l4",
                        "shelf": shelf,
                        "resource": resource,
                        "port": name,
                        "type": "l4_generic",
                        "timeout": timeout,
                        "url_rate": self.requests_per_ten,
                        "url": url,
                        "proxy_auth_type": proxy_auth_type,
                        "quiesce_after": self.quiesce_after,
                        "max_speed": self.max_speed
                    }
                else:
                    endp_data = {
                        "alias": cx_name + str(resource) + "_l4",
                        "shelf": shelf,
                        "resource": resource,
                        # "port": ports[0],
                        "port": rv[2],
                        "type": "l4_generic",
                        "timeout": timeout,
                        "url_rate": self.requests_per_ten,
                        "url": url,
                        "ssl_cert_fname": "ca-bundle.crt",
                        "proxy_port": 0,
                        "max_speed": self.max_speed,
                        "proxy_auth_type": proxy_auth_type,
                        "quiesce_after": self.quiesce_after
                    }
                set_endp_data = {
                    "alias": cx_name + str(resource) + "_l4",
                    "media_source": media_source,
                    "media_quality": media_quality,
                    # "media_playbacks":'0'
                }
                url = "cli-json/add_l4_endp"
                self.json_post(url, endp_data, debug_=debug_,
                               suppress_related_commands_=suppress_related_commands_)
                time.sleep(sleep_time)
                # If media source and media quality is given then this code will set media source and media quality for CX
                if media_source and media_quality:
                    url1 = "cli-json/set_l4_endp"
                    self.json_post(url1, set_endp_data, debug_=debug_,
                                   suppress_related_commands_=suppress_related_commands_)

                endp_data = {  # Added resource id to alias and End point name as all real clients have same name(wlan0)
                    "alias": "CX_" + cx_name + str(resource) + "_l4",
                    "test_mgr": "default_tm",
                    "tx_endp": cx_name + str(resource) + "_l4",
                    "rx_endp": "NA"
                }
                cx_post_data.append(endp_data)
                self.created_cx[cx_name + str(resource) + "_l4"] = "CX_" + cx_name + str(resource) + "_l4"
        self.http_profile.created_cx = self.created_cx

        for cx_data in cx_post_data:
            url = "/cli-json/add_cx"
            self.json_post(url, cx_data, debug_=debug_,
                           suppress_related_commands_=suppress_related_commands_)
            time.sleep(sleep_time)

        # enabling geturl from file for each endpoint
        if get_url_from_file:
            for cx in list(self.created_cx.keys()):
                self.json_post("/cli-json/set_endp_flag", {"name": cx,
                                                           "flag": "GetUrlsFromFile",
                                                           "val": 1
                                                           }, suppress_related_commands_=True)

    def convert_to_dict(self, input_list):
        """
            Creating dictionary for devices for pre_cleanup
        """
        output_dict = {}

        for item in input_list:
            parts = item.split('.')
            device = parts[2]
            key = f"{device}_http{parts[1]}_l4"
            value = f"CX_{device}_http{parts[1]}_l4"
            output_dict[key] = value

        return output_dict

    def get_incremental_capacity_list(self):
        keys = list(self.created_cx.keys())
        generic_keys = self.generic_endps_profile.created_cx
        keys = keys + generic_keys
        incremental_temp = []
        created_incremental_values = []
        index = 0
        if len(self.incremental) == 1 and self.incremental[0] == len(keys):
            incremental_temp.append(len(keys[index:]))
        elif len(self.incremental) == 1 and len(keys) > 1:
            incremental_value = self.incremental[0]
            div = len(keys) // incremental_value
            mod = len(keys) % incremental_value

            for _i in range(div):
                if len(incremental_temp):
                    incremental_temp.append(incremental_temp[-1] + incremental_value)
                else:
                    incremental_temp.append(incremental_value)

            if mod:
                incremental_temp.append(incremental_temp[-1] + mod)
            created_incremental_values = incremental_temp

        if not created_incremental_values:
            created_incremental_values = self.incremental
        return created_incremental_values

    def start(self):
        # Starts the layer 4-7 traffic for created CX end points
        """
            Starts the layer 4-7 traffic for created CX endpoints.

            This method performs the following actions:
            1. Sets the CX state to 'Running'.
            2. Waits for each CX endpoint to reach the 'Running' state.
        """
        logging.info("Test started at : {0} ".format(datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
        logging.info("Setting Cx State to Runnning")
        # Start the CX for HTTP profile
        self.http_profile.start_cx()
        self.generic_endps_profile.start_cx()
        # Longest we wait for a single CX to reach 'Run', and how often we poll while waiting.
        cx_start_timeout = 30
        cx_start_poll_interval = 1
        try:
            # Loop through each CX endpoint and wait until it reaches the 'Run' state
            for i in self.created_cx.keys():
                wait_start = time.time()
                while True:
                    cx_response = self.local_realm.json_get("/cx/" + i)
                    cx_data = cx_response.get(i) if cx_response else None
                    cx_state = cx_data.get('state') if cx_data else None
                    if cx_state == 'Run':
                        break
                    if time.time() - wait_start >= cx_start_timeout:
                        logging.error(
                            f"CX {i} did not reach the 'Run' state within {cx_start_timeout} seconds "
                            f"(last reported state: {cx_state}). Aborting test."
                        )
                        exit(1)
                    time.sleep(cx_start_poll_interval)
        except Exception as e:
            logging.info(e)
            pass

    def start_specific(self, cx_start_list):
        """
            Starts the layer 4-7 traffic for specific CX endpoints.

            Parameters:
            - cx_start_list (list): List of CX endpoints to start.

            performs the following actions:
            1. Starts the specified CX endpoints using the provided list.
            2. Sets the CX state to 'Running' for each specified CX endpoint.
        """
        # Start specific CX endpoints using the provided list
        logging.info("Test started at : {0} ".format(datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
        logger.info("Starting CXs...")
        for cx_name in cx_start_list:
            cx_name = cx_name.strip()

            if "http" in cx_name:

                self.json_post("/cli-json/set_cx_state", {
                    "test_mgr": "default_tm",
                    "cx_name": self.http_profile.created_cx[cx_name],
                    "cx_state": "RUNNING"
                }, debug_=self.debug)
            else:
                self.json_post("/cli-json/set_cx_state", {
                    "test_mgr": "default_tm",
                    "cx_name": cx_name,
                    "cx_state": "RUNNING"
                }, debug_=self.debug)

    def stop(self):
        """
            Stops the layer 4-7 traffic for created CX endpoints.
            Stops the generic cross connections
        """
        self.http_profile.stop_cx()
        self.generic_endps_profile.stop_cx()
        self.stop_signal = True
        logging.info("Waiting for Browser Cleanup...")
        time.sleep(10)

    def precleanup(self):
        for port in self.laptops:
            self.pre_cleanup_stale_endpoint(port)
        for port in self.phone_data:
            self.pre_cleanup_stale_android_endpoint(port)

    def postcleanup(self):
        self.cleanup_generic_endpoints()
        self.cleanup_layer4_endpoints()

    def generic_endpoint_exists(self, endp_name):
        """True if LANforge currently has a generic endpoint by this name."""
        response = self.json_get(f"/generic/{endp_name}")
        return bool(response and "empty" not in response)

    def layer4_endpoint_exists(self, endp_name):
        """True if LANforge currently has a layer 4 endpoint by this name."""
        response = self.json_get(f"/layer4/{endp_name}")
        return bool(response and "empty" not in response)

    def predict_endpoint_names(self, port_name):
        """
        Reproduce GenCXProfile.create()'s naming convention without actually
        creating anything, so we can check LANforge for a stale endpoint/CX
        left over from a prior run that crashed before cleanup ran.
        """
        prefix = self.generic_endps_profile.name_prefix
        return f"{prefix}-{port_name}", f"CX_{prefix}-{port_name}"

    def predict_android_endpoint_names(self, port_name):
        """
        Reproduce create_android()'s naming convention.
        """
        gen_name = "rb-%s" % "_".join(port_name.split("."))
        cx_name = "CX_generic-%s" % gen_name
        return gen_name, cx_name

    def pre_cleanup_stale_names(self, gen_name, cx_name):
        """
        Remove any endpoint/CX by these names that's still on LANforge from
        a previous run — e.g. one that crashed before its own cleanup ran.
        """
        if self.generic_endpoint_exists(gen_name):
            logger.info(f"Removing stale CX {cx_name} left over from a previous run.")
            self.json_post("cli-json/rm_cx", {"test_mgr": "default_tm", "cx_name": cx_name})
            logger.info(f"Removing stale generic endpoint {gen_name} left over from a previous run.")
            self.json_post("cli-json/rm_endp", {"endp_name": gen_name})

        if self.layer4_endpoint_exists(cx_name):
            logger.info(f"Removing stale Layer 4 endpoint {cx_name} left over from a previous run.")
            self.json_post("cli-json/rm_endp", {"endp_name": cx_name})
            logger.info(f"Removing stale Layer 4 CX {cx_name} left over from a previous run.")
            self.json_post("cli-json/rm_cx", {"test_mgr": "default_tm", "cx_name": cx_name})

    def pre_cleanup_stale_endpoint(self, port_name):
        """Before creating a real-device generic endpoint for port_name."""
        gen_name, cx_name = self.predict_endpoint_names(port_name)
        self.pre_cleanup_stale_names(gen_name, cx_name)

    def pre_cleanup_stale_android_endpoint(self, port_name):
        """Before creating an Android generic endpoint for port_name."""
        gen_name, cx_name = self.predict_android_endpoint_names(port_name)
        self.pre_cleanup_stale_names(gen_name, cx_name)

    def cleanup_generic_endpoints(self):
        """
        Like generic_endps_profile.cleanup(), but only deletes the endpoint
        if LANforge still actually reports it as present.
        """
        for cx_name in self.generic_endps_profile.created_cx:
            if self.generic_endpoint_exists(cx_name):
                self.json_post("cli-json/rm_cx", {"test_mgr": "default_tm", "cx_name": cx_name})

        for endp_name in self.generic_endps_profile.created_endp:
            if self.generic_endpoint_exists(endp_name):
                self.json_post("cli-json/rm_endp", {"endp_name": endp_name})
            else:
                logger.debug(f"CX endpoint {endp_name} no longer exists on LANforge — skipping delete.")

    def cleanup_layer4_endpoints(self):
        """
        Like http_profile.cleanup(), but only deletes the CX/endpoint
        if LANforge still actually reports it as present.
        """
        for endp_name, cx_name in list(self.http_profile.created_cx.items()):
            if self.layer4_endpoint_exists(endp_name):
                self.json_post("cli-json/rm_cx", {"test_mgr": "default_tm", "cx_name": cx_name})
                self.json_post("cli-json/rm_endp", {"endp_name": endp_name})
            else:
                logger.debug(f"Layer4 endpoint {endp_name} no longer exists on LANforge — skipping delete.")

    def set_available_resources_ids(self, available_list):
        self.resource_ids = available_list

    def get_resource_data(self):
        """
            Retrieves data for Real devices connected to LANforge.

            Returns:
            - station_name (list): List of station names corresponding to the Real devices connected to LANforge.

            This method performs the following actions:
            1. Retrieves information about LANforge ports including alias, MAC address, mode, parent device, RX rate, TX rate,
            SSID, and signal strength.
            2. If self.resource_ids is provided, converts it into a list of integers.
            3. Iterates through the retrieved data to extract relevant information for devices connected to WLAN (alias 'wlan0').
            4. Filters and collects station names based on specific criteria, appending them to 'station_name'.
            5. Returns 'station_name', a list containing station names of Real devices connected to LANforge.
        """
        # Gets the list of Real devices connected to LANforge
        resource_id_list = []
        mac_address = []
        user_name = []
        station_name = []
        laptops = []
        laptop_os_types = []
        ssid = []

        webui_android = 0
        webui_windows = 0
        webui_linux = 0
        webui_mac = 0

        # Retrieve data from LANforge port Manager tab including alias, MAC address, mode, parent device, RX rate, TX rate, SSID, and signal strength
        eid_data = self.json_get_with_retry("ports?fields=alias,mac,mode,Parent Dev,ssid,signal,phantom,down,ip")
        try:
            interfaces = eid_data["interfaces"]
        except KeyError as e:
            logger.error(f"Missing expected key {e} in LANforge /ports response. Aborting test.")
            logger.info("LANforge /ports response received:\n%s", json.dumps(eid_data, indent=2, default=str))
            exit(1)
        resource_ids = []
        if self.resource_ids:

            resource_ids = list(map(int, self.resource_ids.split(',')))

        for item in resource_ids:
            item = str(item)

            for alias in interfaces:
                for i in alias:

                    resource_id = i.split('.')[1]
                    if resource_id == item:

                        resource_id_list.append(i.split(".")[1])
                        resource_hw_data = self.json_get_with_retry("/resource/" + i.split(".")[0] + "/" + i.split(".")[1])
                        hw_version = resource_hw_data['resource']['hw version']
                        # Check if the hardware version does not start with ('Win', 'Linux', 'Apple') and the resource ID is in resource_ids
                        if not hw_version.startswith(('Win', 'Linux', 'Apple')) and alias[i]["parent dev"] == 'wiphy0' and not alias[i]["down"] and alias[i]['ip'] != '0.0.0.0':
                            station_name.append(i)
                            mac_address.append(alias[i].get("mac", "NA"))
                            ssid.append(alias[i].get("ssid", "NA"))
                            user_name.append(resource_hw_data['resource'].get('user', '').strip())
                            self.webui_hostnames.append(resource_hw_data['resource'].get('user', 'NA'))
                            self.webui_ostypes.append("Android")
                            webui_android += 1

                        elif hw_version.startswith('Win') and alias[i]["parent dev"] == 'wiphy0' and not alias[i]["down"] and alias[i]['ip'] != '0.0.0.0':
                            laptops.append(i)
                            laptop_os_types.append("windows")
                            mac_address.append(alias[i].get("mac", "NA"))
                            ssid.append(alias[i].get("ssid", "NA"))
                            user_name.append(resource_hw_data['resource'].get('user', '').strip())
                            self.webui_hostnames.append(resource_hw_data['resource'].get('hostname', 'NA'))
                            self.webui_ostypes.append("windows")
                            webui_windows += 1

                        elif hw_version.startswith('Linux') and alias[i]["parent dev"] == 'wiphy0' and not alias[i]["down"] and alias[i]['ip'] != '0.0.0.0':
                            laptops.append(i)
                            laptop_os_types.append("linux")
                            mac_address.append(alias[i].get("mac", "NA"))
                            ssid.append(alias[i].get("ssid", "NA"))
                            user_name.append(resource_hw_data['resource'].get('user', '').strip())
                            self.webui_hostnames.append(resource_hw_data['resource'].get('hostname', 'NA'))
                            self.webui_ostypes.append("Linux")
                            webui_linux += 1
                        elif hw_version.startswith('Apple') and alias[i]["parent dev"] == 'wiphy0' and not alias[i]["down"] and alias[i]['ip'] != '0.0.0.0':
                            laptops.append(i)
                            laptop_os_types.append("macos")
                            mac_address.append(alias[i].get("mac", "NA"))
                            ssid.append(alias[i].get("ssid", "NA"))
                            user_name.append(resource_hw_data['resource'].get('user', '').strip())
                            self.webui_hostnames.append(resource_hw_data['resource'].get('hostname', 'NA'))
                            self.webui_ostypes.append("Mac")
                            webui_mac += 1
        self.webui_devices = f'Total({len(self.webui_ostypes)}) : A({webui_android}), W({webui_windows}),L({webui_linux}),M({webui_mac})'
        self.hostname_os_combination = [
            f"{hostname} ({os_type})"
            for hostname, os_type in zip(self.webui_hostnames, self.webui_ostypes)
        ]

        for os_type in self.webui_ostypes:
            if os_type == "windows":
                self.windows = self.windows + 1
            elif os_type == "Linux":
                self.linux = self.linux + 1
            elif os_type == "Mac":
                self.mac = self.mac + 1
            elif os_type == "Android":
                self.android = self.android + 1

        interop_data = self.json_get_with_retry('/adb')
        try:
            interop_mobile_data = interop_data.get('devices', {})
        except Exception as e:
            logger.error(f"Error extracting devices from /adb response: {e}. Aborting test.")
            logger.info("LANforge /adb response received:\n%s", json.dumps(interop_data, indent=2, default=str))
            exit(1)

        for user in user_name:
            if user == '':
                self.serial_list.append('')
            else:
                if isinstance(interop_mobile_data, dict):
                    serial_no = interop_mobile_data.get("name").split('.')[2]
                    self.serial_list.append(serial_no)
                else:
                    for mobile_device in interop_mobile_data:
                        for serial, device_data in mobile_device.items():
                            if device_data.get('user-name') == user:
                                serial_no = serial.split('.')[2]
                                self.serial_list.append(serial_no)
                                break
        return station_name, laptops, laptop_os_types, user_name, mac_address,

    def stop_previous_flask_server(self):
        """
        Forcefully kills any process currently listening on port 5003 (Linux/Darwin only).
        """
        port = 5003
        logger.info(
            f"Checking for processes using port {port} to forcefully kill them..."
        )

        current_os = platform.system()

        try:
            if current_os in ["Linux", "Darwin"]:
                # Find PID on Linux/Mac using lsof
                command = f"lsof -t -i:{port}"
                try:
                    output = subprocess.check_output(command, shell=True, text=True)
                    pids = output.strip().split("\n")
                    for pid in pids:
                        if pid.strip():
                            logger.info(
                                f"Killing process {pid} on port {port} ({current_os})..."
                            )
                            os.kill(int(pid.strip()), signal.SIGKILL)
                except subprocess.CalledProcessError:
                    logger.info(f"No process found using port {port} on {current_os}.")
                    logger.info(f"Port {port} is clear, ready to start Flask server.")
                    pass
            else:
                logger.warning(
                    f"Unsupported OS: {current_os}. Expected Linux or Darwin. Cannot automatically clear port {port}."
                )

        except Exception as e:
            logger.warning(f"Error while trying to clear port {port}: {e}")

    def handle_flask_server(self):
        self.stop_previous_flask_server()
        time.sleep(5)  # Ensure the port is released before starting the server
        flask_thread = threading.Thread(target=self.start_flask_server)
        flask_thread.daemon = True
        flask_thread.start()

    def start_flask_server(self):

        @self.app.route('/stop_rb', methods=['GET'])
        def stop_rb():
            logging.info("Stopping the test through WEB GUI")
            self.webui_stop_clicked = True
            response = jsonify({"message": "Stopping Real Browser Test"})
            response.status_code = 200
            self.stop()

            def shutdown():
                try:
                    time.sleep(2)

                    if getattr(self, "report_already_generated", False):
                        return

                    if self.do_robo and not self.is_continuous_run:
                        self.create_robo_report()
                    else:
                        self.create_report()

                except Exception as e:
                    logging.error(f"[WEBUI] Report generation failed: {e}", exc_info=True)

                logging.info("[WEBUI] Report generated, exiting process")

                os._exit(0)
            response.call_on_close(shutdown)
            return response

        @self.app.route('/upload_stats', methods=['POST'])
        def upload_stats():
            temp_data = request.get_json()
            for hostname, stats in temp_data.items():
                self.laptop_stats[hostname] = stats
                if self.do_robo:
                    self.laptop_stats[hostname]['current_angle'] = self.current_angle
                    self.laptop_stats[hostname]['current_cord'] = self.current_cord
                    self.laptop_stats[hostname]['rotations_enabled'] = self.rotations_enabled
            return jsonify({"status": "success"}), 200

        @self.app.route('/upload_test_log', methods=['POST'])
        def upload_test_log():
            """Store a client log for inclusion in the active test report."""
            device_name = request.form.get('device_name', '').strip()
            device_type = request.form.get('device_type', 'client').strip().lower()
            log_kind = request.form.get('log_kind', 'test').strip().lower()
            log_file = request.files.get('log_file')

            if not device_name or log_file is None:
                logger.error("Missing required parameters: device_name or log_file")
                logger.info(f"Device name: {device_name}, Log file: {log_file}")
                return jsonify({"error": "device_name and log_file are required"}), 400

            safe_device_name = re.sub(r'[^A-Za-z0-9_.-]+', '_', device_name)
            safe_device_type = re.sub(r'[^A-Za-z0-9_.-]+', '_', device_type)
            safe_log_kind = re.sub(r'[^A-Za-z0-9_.-]+', '_', log_kind)
            log_directory = (
                self.result_dir
                if self.dowebgui and self.result_dir
                else "."
            )
            os.makedirs(log_directory, exist_ok=True)
            if safe_log_kind == 'debug':
                base_name = f"{safe_device_name}_client_debug.log"
            else:
                base_name = (
                    f"{safe_device_name}_{safe_device_type}_test"
                )
            # If running a Robo test, append the point name (and angle if enabled):
            if self.do_robo and self.current_cord:
                if getattr(self, "rotations_enabled", False) and self.current_angle is not None:
                    log_filename = f"{base_name}_pt{self.current_cord}_{self.current_angle}.log"
                else:
                    log_filename = f"{base_name}_pt{self.current_cord}.log"
            else:
                log_filename = f"{base_name}.log"
            log_path = os.path.join(log_directory, log_filename)

            try:
                log_file.save(log_path)
            except OSError as exc:
                logger.exception("Unable to store log for %s", device_name)
                return jsonify({"error": str(exc)}), 500

            self.log_file_names.append(log_filename)
            logger.info("Received test log for %s: %s", device_name, log_path)
            return jsonify({"message": "Log uploaded successfully"}), 200

        # New route to check the health of the Flask server
        @self.app.route('/check_health', methods=['GET'])
        def check_health():
            return jsonify({"status": "healthy"}), 200

        @self.app.route('/check_stop', methods=['GET'])
        def check_stop():
            return jsonify({"stop": self.stop_signal})

        @self.app.route('/get_rb_data', methods=['GET'])
        def get_rb_data():
            combined = {**self.laptop_stats, **self.robo_mobile_data}
            return jsonify(combined), 200

        try:
            self.app.run(host='0.0.0.0', port=5003, debug=True, threaded=True, use_reloader=False)

        except Exception as e:
            logging.info(f"Error starting Flask server: {e}")
            sys.exit(0)

    def run_flask_server(self):

        flask_thread = threading.Thread(target=self.handle_flask_server)
        flask_thread.daemon = True
        flask_thread.start()
        self.wait_for_flask()

    def check_gen_cx(self, stall_timeout=300):
        """Return True once every generic endpoint is idle (Stopped/WAITING/NO-CX),
        or once a stuck endpoint has been non-idle for longer than stall_timeout
        seconds — in which case we stop waiting on it instead of hanging forever."""
        if not hasattr(self, "_gen_cx_stall_since"):
            self._gen_cx_stall_since = {}

        now = time.time()
        ready = True

        try:
            created_endp = [(e, "generic") for e in set(self.generic_endps_profile.created_endp)] + \
                [(e, "layer4") for e in self.created_cx.keys()]

            for gen_endp, api in created_endp:
                generic_endpoint = self.json_get(f"/{api}/{gen_endp}")

                if not generic_endpoint or "endpoint" not in generic_endpoint or not isinstance(generic_endpoint["endpoint"], dict):
                    logger.info(f"Error fetching endpoint data for {gen_endp}")
                    endp_status = None  # unreachable/deleted endpoint
                else:
                    endp_status = generic_endpoint["endpoint"].get("status", "")

                if endp_status in ["Stopped", "WAITING", "NO-CX", "FTM_WAIT", None]:
                    self._gen_cx_stall_since.pop(gen_endp, None)
                    continue

                # Covers BOTH "stuck at a non-idle status" AND "can't be fetched/deleted"
                stall_start = self._gen_cx_stall_since.setdefault(gen_endp, now)
                stalled_for = now - stall_start
                if stalled_for >= stall_timeout:
                    logger.warning(
                        f"{gen_endp} unresolved (status={endp_status!r}) for "
                        f"{stalled_for:.0f}s (limit {stall_timeout}s) — giving up waiting on it."
                    )
                    continue

                ready = False

            return ready
        except Exception as e:
            logger.error(f"Error in check_gen_cx function {e}", exc_info=True)
            return False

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

    def monitor_endpoint_status_changes(self, wait_time=40, poll_interval=5):
        """
        Checks the current status of every generic endpoint and, only the
        first time an endpoint's status changes, logs a message and appends
        a row (timestamp, endpoint_name, status) to
        endpoint_status_changes.csv. Repeated polls of an unchanged status
        are not logged or written again.
        """
        csv_file = "endpoint_status_changes.csv"
        gen_url = "generic/%s/list?fields=name,status" % (",".join(set(self.generic_endps_profile.created_endp))) if self.generic_endps_profile.created_endp else ""
        layer4_url = "layer4/%s/list?fields=name,status" % (",".join(self.created_cx.keys())) if self.created_cx else ""
        created_endp = [(e, "generic") for e in self.generic_endps_profile.created_endp] + \
            [(e, "layer4") for e in self.created_cx.keys()]

        start_time = time.time()
        endpoint_data = {}
        while True:
            active = 0
            for gen_endp, api in created_endp:
                generic_endpoint = self.json_get(f"/{api}/{gen_endp}")
                if generic_endpoint:
                    endpoint_data[gen_endp] = generic_endpoint
                    if generic_endpoint.get("empty") != "no elements":
                        active += 1

            if active > 0 or (time.time() - start_time) >= wait_time:
                break

            logger.warning(
                f"All {len(created_endp)} generic endpoint(s) are unreachable - retrying... {int(time.time() - start_time)}s/{wait_time}s before giving up and stopping the test."
            )
            time.sleep(poll_interval)

        if not endpoint_data:
            logger.error(
                f"No data received for any of the created endpoints after waiting "
                f"{wait_time} seconds. Aborting test."
            )
            exit(1)

        def get_keys(resp):
            if not resp or resp.get("empty") == "no elements":
                return []
            items = resp.get("endpoints") or resp.get("endpoint") or []
            if isinstance(items, dict):
                items = [items]
            keys = []
            for item in items:
                if isinstance(item, dict):
                    if "name" in item:
                        keys.append(item["name"])
                    else:
                        keys.extend([k for k, v in item.items() if isinstance(v, dict)])
            return keys

        gen_resp = self.json_get(gen_url) if gen_url else None
        layer4_resp = self.json_get(layer4_url) if layer4_url else None
        active_keys_map = {
            "generic": get_keys(gen_resp),
            "layer4": get_keys(layer4_resp)
        }

        for gen_endp, api in created_endp:
            generic_endpoint = endpoint_data.get(gen_endp, {})
            url = layer4_url if api == "layer4" else gen_url
            keys = active_keys_map.get(api, [])
            if generic_endpoint.get("empty") == "no elements":
                current_status = "Not Found / Deleted"
                if gen_endp not in self.missing_cx_logged:
                    logger.warning(
                        f"CX '{gen_endp}' is missing from the monitoring data, the device may have disconnected "
                        f"or its connection was not created. Continuing the test with the remaining devices.\n"
                        f"URL     : {url}\n"
                        f"Response keys: {keys}"
                    )
                    self.missing_cx_logged.add(gen_endp)
            else:
                current_status = generic_endpoint["endpoint"].get("status", "")
                if gen_endp in self.missing_cx_logged:
                    logger.info(f"CX '{gen_endp}' data is available again.")
                    self.missing_cx_logged.discard(gen_endp)

            previous_status = self.endpoint_last_status.get(gen_endp)

            if current_status == previous_status:
                continue

            if current_status != "Not Found / Deleted":
                logger.info(
                    f"Endpoint {gen_endp} status changed to: {current_status}"
                )

            file_exists = os.path.isfile(csv_file) and os.path.getsize(csv_file) > 0
            with open(csv_file, mode="a", newline="") as f:
                writer = csv.writer(f)
                if not file_exists:
                    writer.writerow(["timestamp", "endpoint_name", "status", "url", "response_keys"])
                writer.writerow(
                    [
                        datetime.now().strftime("%d-%m-%Y %H:%M:%S"),
                        gen_endp,
                        current_status,
                        url,
                        keys if current_status == "Not Found / Deleted" else generic_endpoint.get("endpoint", {})
                    ]
                )

            self.endpoint_last_status[gen_endp] = current_status

        if active == 0:
            logger.error(f"No active endpoints after waiting {wait_time}s. Aborting.")
            exit(1)

    def update_webui_json(self):
        """
        Update web GUI status based on available devices.
        Returns True if execution should continue, False if it should exit.
        """
        if self.dowebgui:
            if len(self.webui_hostnames) == 0:
                logging.info("No device is available to run the test")
                data_obj = {
                    "status": "Stopped",
                    "configuration_status": "configured"
                }
                self.updating_webui_runningjson(data_obj)
                return False
            else:
                data_obj = {
                    "configured_devices": self.webui_hostnames,
                    "configuration_status": "configured",
                    "no_of_devices": self.webui_devices,
                    "device_list": self.hostname_os_combination,
                }
                self.updating_webui_runningjson(data_obj)
        return True

    def process_incremental_values(self, available_resources):
        """
        Process resource IDs and incremental values if specified.
        """
        if self.incremental or self.dowebgui:
            incremental_capacity_list_values = self.get_incremental_capacity_list()
            if incremental_capacity_list_values[-1] != len(available_resources):
                logger.error("Incremental capacity doesn't match available devices")
                if not self.no_postcleanup:
                    self.postcleanup()
                exit(1)

        if self.resource_ids:
            if self.incremental:
                self.test_setup_info_incremental_values = ','.join(map(str, incremental_capacity_list_values))
                if len(self.incremental) == len(available_resources):
                    self.total_duration = self.duration
                elif len(self.incremental) == 1 and len(available_resources) > 1:
                    div, mod = divmod(len(available_resources), self.incremental[0])
                    self.total_duration = self.duration * (div + (1 if mod else 0))
                else:
                    self.total_duration = self.duration * len(incremental_capacity_list_values)
            elif self.dowebgui:
                self.test_setup_info_incremental_values = ','.join(map(str, incremental_capacity_list_values))
                self.total_duration = self.duration * len(incremental_capacity_list_values)
            else:
                self.test_setup_info_incremental_values = "No Incremental Value provided"
                self.total_duration = self.duration

    def handle_duration(self):
        """
        Convert duration string to minutes.
        """
        if self.do_robo and self.is_continuous_run:
            # setting some long duration for a continuous robot run (it ends when the robot finishes its laps)
            self.duration = 24 * 60
            logging.info("[BANDSTEERING] Duration overridden to large value (24h)")
            return
        if isinstance(self.duration, str):
            if self.duration.endswith(('s', 'S')):
                self.duration = round(int(self.duration[:-1]) / 60, 2)
            elif self.duration.endswith(('m', 'M')):
                self.duration = int(self.duration[:-1])
            elif self.duration.endswith(('h', 'H')):
                self.duration = int(self.duration[:-1]) * 60
            else:
                self.duration = int(self.duration)

    def get_bssid_map(self):
        """
        Build a mapping of device hostnames to their associated BSSID (AP MAC).

        Returns:
            dict: {hostname: bssid} mapping.
                If data is unavailable, 'NA' is used as default.
        """

        bssid_map = {}

        try:
            port_data = self.json_get("/ports/all")["interfaces"]
            interfaces_dict = {}
            for port in port_data:
                interfaces_dict.update(port)
        except Exception as e:
            logger.error(f"Failed to fetch ports data for BSSID: {e}")
            return bssid_map

        # MOBILES
        for sta in self.phone_data or []:
            try:
                eid = self.name_to_eid(sta)
                resp = self.json_get(f"/resource/{eid[0]}/{eid[1]}/list?fields=user")
                hostname = resp["resource"].get("user", f"mobile_{eid[1]}")
            except Exception:
                hostname = f"mobile_{sta}"

            bssid_map[hostname] = interfaces_dict.get(sta, {}).get("ap", "NA")

        # LAPTOPS
        for sta in self.laptops or []:
            try:
                eid = self.name_to_eid(sta)
                resp = self.json_get(f"/resource/{eid[0]}/{eid[1]}/list?fields=hostname")
                hostname = resp["resource"].get("hostname", sta)
            except Exception:
                hostname = sta

            bssid_map[hostname] = interfaces_dict.get(sta, {}).get("ap", "NA")

        return bssid_map

    def init_bandsteering_csv(self, device_name):
        """
        Initialize a CSV file for a specific device to store bandsteering data.

        - Creates a CSV file per device if it does not already exist.
        - Writes header columns required for analysis.
        Args:
            device_name (str): The name of the device for which to initialize the CSV file.
        """

        if device_name in self.band_csv_files:
            return

        filename = os.path.join(
            self.bandsteering_dir,
            f"{device_name}_bandsteering.csv"
        )

        self.band_csv_files[device_name] = filename
        logger.info("[BANDSTEERING] Creating CSV for device: %s -> %s", device_name, filename)
        headers = [
            "timestamp",
            "device_type",
            "device_name",
            "total_urls",
            "uc_min",
            "uc_avg",
            "uc_max",
            "total_err",
            "time_to_target_urls",
            "cx_name",
            "bssid",
            "channel",
            "from_coordinate",
            "to_coordinate",
            "robot_x",
            "robot_y"
        ]

        with open(filename, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(headers)

    def write_bandsteering_row(self, row):
        """
        Append a single row of bandsteering metrics to the device-specific CSV.

        Args:
            row (dict): Dictionary containing device metrics such as:
                - timestamp
                - device_name
                - total_urls
                - latency stats (uc_min, uc_avg, uc_max)
                - errors
                - coordinates and robot position
        """

        dev = row["device_name"]
        self.init_bandsteering_csv(dev)

        with open(self.band_csv_files[dev], "a", newline="") as f:
            writer = csv.writer(f)
            writer.writerow([
                row["timestamp"],
                row["device_type"],
                row["device_name"],
                row["total_urls"],
                row["uc_min"],
                row["uc_avg"],
                row["uc_max"],
                row["total_err"],
                row["time_to_target_urls"],
                row["cx_name"],
                row["bssid"],
                row.get("channel", "NA"),
                row["from_coordinate"],
                row["to_coordinate"],
                row["robot_x"],
                row["robot_y"]
            ])

    def collect_bandsteering_values(self):
        """
        Collect stats for all devices and RETURN rows.
        """
        rows = []
        ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        # ROBOT POSE
        if self.robo_obj:
            robot_x, robot_y, from_cord, to_cord = self.robo_obj.get_robot_pose()
        else:
            robot_x = robot_y = from_cord = to_cord = None

        bssid_map = self.get_bssid_map()
        port_data = self.local_realm.json_get("port/list?fields=channel")
        channel_map = {}
        for iface in port_data.get("interfaces", []):
            channel_map.update({
                k: v.get("channel", "NA")
                for k, v in iface.items()
            })

        # LAPTOPS
        for sta in self.laptops or []:
            try:
                eid = self.name_to_eid(sta)
                resp = self.local_realm.json_get(
                    f"/resource/{eid[0]}/{eid[1]}/list?fields=hostname"
                )
                hostname = resp["resource"].get("hostname", sta)
            except Exception:
                hostname = sta

            stats = self.laptop_stats.get(hostname, {})

            if hostname not in self.time_to_target and stats.get("total_urls", 0) >= self.count:
                self.time_to_target[hostname] = (
                    datetime.now() - self.test_start_time
                ).total_seconds()

            rows.append({
                "timestamp": ts,
                "device_type": "laptop",
                "device_name": hostname,
                "total_urls": stats.get("total_urls", 0),
                "uc_min": stats.get("uc_min", 0),
                "uc_avg": stats.get("uc_avg", 0),
                "uc_max": stats.get("uc_max", 0),
                "total_err": stats.get("total_err", 0),
                "time_to_target_urls": self.time_to_target.get(hostname, 0),
                "cx_name": "NA",
                "bssid": bssid_map.get(hostname, "NA"),
                "channel": channel_map.get(sta, "NA"),
                "from_coordinate": from_cord,
                "to_coordinate": to_cord,
                "robot_x": robot_x,
                "robot_y": robot_y
            })

        # MOBILES
        data = self.local_realm.json_get(
            "layer4/%s/list?fields=name,total-urls,uc-min,uc-avg,uc-max,total-err" %
            ",".join(self.bandsteering_cx_list)
        )
        # logger.info("[BANDSTEERING] Using CX list: %s", self.bandsteering_cx_list)

        endpoint_data = data.get("endpoint", [])

        # NORMALIZE FOR SINGLE OR MULTIPLE CX
        if isinstance(endpoint_data, dict):
            endpoint_data = [endpoint_data]

        for ep in endpoint_data:
            if not isinstance(ep, dict):
                continue

            # LANforge returns { cx_name : stats }
            # HANDLE SINGLE vs MULTI CX
            if "name" in ep:
                # SINGLE CX case
                cx_name = ep.get("name")
                v = ep
            else:
                # MULTI CX case
                cx_name = list(ep.keys())[0]
                v = ep[cx_name]

            if not isinstance(v, dict):
                continue

            # RESOURCE EXTRACTION
            res_no = None
            m = re.search(r'http(\d+)_l4', cx_name)
            if m:
                res_no = m.group(1)
            else:
                logger.error("[BANDSTEERING] Failed to extract resource from CX: %s", cx_name)
                continue

            sta = f"1.{res_no}.wlan0"

            hostname = f"mobile_{res_no}"
            if res_no:
                if res_no not in self.robo_mobile_hostname_cache:
                    resp = self.local_realm.json_get(
                        f"resource/1/{res_no}/list?fields=user"
                    )
                    user = resp["resource"].get("user", "").strip()

                    if not user:
                        user = f"mobile_{res_no}"

                    self.robo_mobile_hostname_cache[res_no] = user

                hostname = self.robo_mobile_hostname_cache[res_no]

            bssid = bssid_map.get(hostname, "NA")

            if hostname not in self.time_to_target and v.get("total-urls", 0) >= self.count:
                self.time_to_target[hostname] = (
                    datetime.now() - self.test_start_time
                ).total_seconds()

            rows.append({
                "timestamp": ts,
                "device_type": "mobile",
                "device_name": hostname,
                "total_urls": v.get("total-urls", 0),
                "uc_min": float(v.get("uc-min", 0)) / 1000,
                "uc_avg": float(v.get("uc-avg", 0)) / 1000,
                "uc_max": float(v.get("uc-max", 0)) / 1000,
                "total_err": v.get("total-err", 0),
                "time_to_target_urls": self.time_to_target.get(hostname, 0),
                "cx_name": cx_name,

                # ---- ROBOT related
                "from_coordinate": from_cord,
                "to_coordinate": to_cord,
                "robot_x": robot_x,
                "robot_y": robot_y,
                "channel": channel_map.get(sta, "NA"),
                "bssid": bssid
            })
        logger.info("[DEBUG] CX BATCH: %s", self.bandsteering_cx_list)
        return rows

    def bandsteering_monitor(self):
        """
        Called every second while robot is moving.
        Collects per-device stats and writes one CSV row.
        """
        rows = self.collect_bandsteering_values()
        logger.info("[DEBUG] CX BATCH: %s", self.cx_batch)
        time.sleep(1)
        return rows

    def write_live_webui_csv(self, rows):
        """
        REQUIRED for WebUI live graphs.
        WebUI reads ONLY real_time_data.csv.
        """
        headers = [
            "device_type",
            "device_name",
            "total_urls",
            "uc_min",
            "uc_avg",
            "uc_max",
            "total_err",
            "time_to_target_urls",
            "cx_name"
        ]

        with open("real_time_data.csv", "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(headers)

            for r in rows:
                writer.writerow([
                    r.get("device_type"),
                    r.get("device_name"),
                    r.get("total_urls", 0),
                    r.get("uc_min", 0),
                    r.get("uc_avg", 0),
                    r.get("uc_max", 0),
                    r.get("total_err", 0),
                    r.get("time_to_target_urls", 0),
                    r.get("cx_name", "NA"),
                ])

    def run_robo_bandsteering_test(self, cx_batch):
        logging.info("[BANDSTEERING] Starting robo band-steering test")
        # build cyclic coordinate list
        base_coords = list(self.coordinates_list)
        self.bandsteering_base_coords = base_coords
        starting_coord = base_coords[0]
        self.bandsteering_start_coord = base_coords[0]
        self.bandsteering_end_coord = base_coords[-1]

        logging.info(
            "[BANDSTEERING] Ensuring robot reaches starting coordinate %s before starting test",
            starting_coord
        )

        pause, stopped = self.robo_obj.wait_for_battery()
        if stopped:
            return

        # check robo current position
        try:
            curr_x, curr_y, _, _ = self.robo_obj.get_robot_pose()
            current_coord = self.robo_obj.current_coordinate
        except Exception:
            current_coord = None

        logging.info(
            "[BANDSTEERING] Current robot coordinate: %s | CLI start coordinate: %s",
            current_coord, starting_coord
        )

        # move only if needed
        if current_coord != starting_coord:
            logging.info(
                "[BANDSTEERING] Robot not at starting coordinate. Moving to %s",
                starting_coord
            )

            result = self.robo_obj.move_to_coordinate(coord=starting_coord)

            if isinstance(result, tuple):
                _, stopped = result
            else:
                _, stopped = False, True

            if stopped:
                logging.error(
                    "[BANDSTEERING] Failed to reach starting coordinate %s. Aborting test.",
                    starting_coord
                )
                return
            # if not reached:
            #     continue

            self.robo_obj.current_coordinate = starting_coord
        else:
            logging.info(
                "[BANDSTEERING] Robot already at starting coordinate %s. No initial move needed.",
                starting_coord
            )
            self.robo_obj.current_coordinate = starting_coord

        logging.info(
            "[BANDSTEERING] Robot reached starting coordinate %s. Ready to start band-steering.",
            starting_coord
        )

        self.prev_coordinate = starting_coord
        self.current_cord = starting_coord

        logging.info(
            "[BANDSTEERING] Starting CX before first movement from %s",
            starting_coord
        )
        self.start_specific(cx_batch)
        # self.http_profile.start_cx()
        self.test_start_time = datetime.now()
        cx_started = True

        self.robo_obj.total_cycles = self.cycles
        self.robo_obj.coordinate_list = self.coordinates_list
        self.coordinates_list = self.robo_obj.get_coordinates_list()

        logging.info(
            "[BANDSTEERING] Final coordinate list: %s",
            self.coordinates_list
        )

        self.time_to_target = {}
        self.band_csv_files = {}
        self.robo_mobile_hostname_cache = {}
        # self.prev_coordinate = starting_coord

        # Directory to store bandsteering CSVs
        self.bandsteering_dir = f"bandsteering_{datetime.now():%Y%m%d_%H%M%S}"
        os.makedirs(self.bandsteering_dir, exist_ok=True)
        if not hasattr(self, "phone_data") or not self.phone_data:
            self.phone_data, _, _, _, _ = self.get_resource_data()

        self.bandsteering_cx_list = cx_batch.copy()
        # cx_started = False

        curr_cycle = 1
        logger.info("Starting cycle {} of {}".format(curr_cycle, self.cycles))
        try:
            for _idx, coordinate in enumerate(self.coordinates_list):
                logging.info(f"[BANDSTEERING] Moving to coordinate {coordinate}")

                self.current_cord = coordinate
                pause, stopped = self.robo_obj.wait_for_battery()
                if stopped:
                    break

                def monitor_wrapper():
                    # a force delete on the WebGUI removes the results folder but does not stop this script
                    if self.dowebgui and not os.path.isdir(self.result_dir):
                        self.results_dir_removed = True
                    rows = self.collect_bandsteering_values()

                    for row in rows:
                        if not row.get("device_name"):
                            continue
                        # Store the coordinate before robot movement starts.
                        row["from_coordinate"] = self.start_coordinate
                        row["to_coordinate"] = self.current_cord

                        self.write_bandsteering_row(row)

                        name = row["device_name"]

                        if name not in self.laptop_stats:
                            self.laptop_stats[name] = {
                                "name": name,
                                "start_time": self.test_start_time.isoformat()
                            }

                        self.laptop_stats[name].update({
                            "total_urls": row.get("total_urls", 0),
                            "uc_min": row.get("uc_min", 0),
                            "uc_avg": row.get("uc_avg", 0),
                            "uc_max": row.get("uc_max", 0),
                            "total_err": row.get("total_err", 0),
                            "cx_name": row.get("cx_name", "NA"),
                            "current_cord": self.current_cord
                        })

                    # CSV FOR WEBUI GRAPHS
                    self.write_live_webui_csv(rows)
                    self.monitor_endpoint_status_changes()

                    time.sleep(1)
                    return True

                # Save current coordinate before robot movement starts.
                self.start_coordinate = self.prev_coordinate

                # time.sleep(10)
                result = self.robo_obj.move_to_coordinate(
                    coord=coordinate,
                    monitor_function=monitor_wrapper
                )

                # NORMALIZE REAL ROBO RETURN
                if isinstance(result, tuple):
                    moved = result[0]
                    stopped = result[1]
                else:
                    moved = False
                    stopped = True

                # Update previous coordinate after each movement attempt.
                self.prev_coordinate = self.current_cord

                if stopped:
                    break
                if getattr(self, "results_dir_removed", False):
                    logging.warning("[ROBO] Results folder is gone (test deleted on the WebGUI); stopping the robot run")
                    break
                # each lap ends back at the starting point
                if coordinate == starting_coord:
                    logger.info("Completed cycle {} of {}".format(curr_cycle, self.cycles))
                    curr_cycle += 1
                    if curr_cycle > int(self.cycles):
                        logger.info("Completed all {} cycles".format(self.cycles))
                    else:
                        logger.info("Starting cycle {} of {}".format(curr_cycle, self.cycles))
                if not moved:
                    continue

        finally:
            logging.info("[BANDSTEERING] Final coordinate reached, stopping CX")
            if cx_started:
                self.http_profile.stop_cx()
                # self.clear_http_cx_data()
                self.generic_endps_profile.stop_cx()
                self.bandsteering_completed = True
                logger.info("[BANDSTEERING] Bandsteering completed, CXs stopped")

        # CREATE NORMAL real_time_data.csv FOR REPORT
        if self.bandsteering_completed:
            logging.info("[BANDSTEERING] Creating  real_time_data.csv for reporting")

            headers = [
                "device_type",
                "device_name",
                "total_urls",
                "uc_min",
                "uc_avg",
                "uc_max",
                "total_err",
                "time_to_target_urls",
                "cx_name"
            ]

            latest_rows = {}

            # Read last row per device from bandsteering CSVs
            for csv_file in self.band_csv_files.values():
                try:
                    df = pd.read_csv(csv_file)
                    if df.empty:
                        continue
                    last = df.iloc[-1]
                    latest_rows[last["device_name"]] = last
                except Exception as e:
                    logging.warning(f"Failed reading {csv_file}: {e}")

            with open("real_time_data.csv", "w", newline="") as f:
                writer = csv.writer(f)
                writer.writerow(headers)

                for row in latest_rows.values():
                    writer.writerow([
                        row["device_type"],
                        row["device_name"],
                        row["total_urls"],
                        row["uc_min"],
                        row["uc_avg"],
                        row["uc_max"],
                        row["total_err"],
                        row["time_to_target_urls"],
                        row["cx_name"]
                    ])

            self.csv_file_names.append("real_time_data.csv")

        return

    def run_test(self, available_resources):
        """
        Runs the test with calculated parameters.
        """
        logging.info("Initiating Test...")
        available_resources.sort()
        self.set_available_resources_ids(",".join(map(str, available_resources)))
        self.build()
        self.process_incremental_values(available_resources)
        if not self.update_webui_json():
            sys.exit(1)

        cx_order_list = self.calculate_cx_order_list()
        cx_batch = cx_order_list[0]
        if self.do_robo and self.is_continuous_run:
            self.run_robo_bandsteering_test(cx_batch)
            return

        if self.do_robo and self.dowebgui:
            # Generates nav_data.json in the webgui folder (used by base_class.py)
            base_dir = os.path.dirname(os.path.dirname(self.result_dir))
            nav_data = os.path.join(base_dir, 'nav_data.json')
            self.robo_obj.nav_data_path = nav_data
        if self.do_robo and not self.is_continuous_run:
            for coordinate in self.coordinates_list:
                # self.robo_obj.ensure_battery_for_test(duration_min=self.duration, mins_per_percent=self.mins_per_percent)
                self.robo_obj.wait_for_battery()
                matched, abort = self.robo_obj.move_to_coordinate(coord=coordinate)
                if not matched:
                    logging.warning(f"Failed to move to coordinate {coordinate}")
                    continue
                self.current_cord = coordinate
                if self.rotations_enabled:
                    for angle in self.angles_list:
                        # self.robo_obj.ensure_battery_for_test(duration_min=self.duration, mins_per_percent=self.mins_per_percent)
                        self.robo_obj.wait_for_battery()
                        self.robo_obj.rotate_angle(angle_degree=angle)
                        self.current_angle = angle
                        self.start_specific(cx_batch)
                        logging.info(f"Test started on Devices with resource Ids : {cx_batch}")
                        try:
                            self.get_robo_stats(self.duration, f"{coordinate}_{angle}_webBrowser.csv", self.count, angle)
                            self.robo_csv_files.append(f"{coordinate}_{angle}_webBrowser.csv")
                            self.http_profile.stop_cx()
                            self.clear_http_cx_data()
                            time.sleep(5)
                        except Exception as e:
                            logging.error(f"Error while monitoring stats {e}", exc_info=True)
                else:
                    self.start_specific(cx_batch)
                    logging.info(f"Test started on Devices with resource Ids : {cx_batch}")
                    try:
                        self.get_robo_stats(self.duration, f"{coordinate}_webBrowser.csv", self.count, None)
                        self.robo_csv_files.append(f"{coordinate}_webBrowser.csv")
                        self.http_profile.stop_cx()
                        self.clear_http_cx_data()
                        time.sleep(5)
                    except Exception as e:
                        logging.error(f"Error while monitoring stats {e}", exc_info=True)
        else:
            for i, cx_batch in enumerate(cx_order_list):
                self.start_specific(cx_batch)
                logging.info(f"Test started on Devices with resource Ids : {cx_batch}")
                try:
                    self.get_stats(self.duration, "webBrowser.csv", i, available_resources, cx_batch, i, self.count)
                except Exception as e:
                    logging.error(f"Error while monitoring stats {e}", exc_info=True)

    def calculate_cx_order_list(self):
        """
        Calculate and manage cx_order_list (list of cross connections to run) based on incremental values.
        """
        cx_order_list = []
        keys = list(self.created_cx.keys()) + self.generic_endps_profile.created_cx
        index = 0

        if self.resource_ids:
            if not self.incremental:
                self.incremental = [len(keys)]

            if len(self.incremental) == 1 and self.incremental[0] == len(keys):
                cx_order_list.append(keys[index:])
            elif len(self.incremental) == 1 and len(keys) > 1:
                incremental_value = self.incremental[0]
                max_index = len(keys)
                # A non-positive step would never advance index, looping forever.
                if incremental_value <= 0:
                    logging.error(
                        f"Invalid incremental value {incremental_value}; it must be greater than 0. "
                        "Aborting test."
                    )
                    exit(1)
                while index < max_index:
                    next_index = min(index + incremental_value, max_index)
                    cx_order_list.append(keys[index:next_index])
                    index = next_index
            else:
                for num in self.incremental:
                    cx_order_list.append(keys[index:num])
                    index = num
                if index < len(keys):
                    cx_order_list.append(keys[index:])

        return cx_order_list

    def validate_and_process_args(self):
        """
        Processes and validates the provided arguments.
        Returns:
            selected_groups (list): List of groups parsed from args.group_name.
            selected_profiles (list): List of profiles parsed from args.profile_name.
        """
        # Process group_name and profile_name into lists
        if self.group_name:
            self.group_name = self.group_name.strip()
            self.selected_groups = self.group_name.split(',')
        else:
            self.selected_groups = []

        if self.profile_name:
            self.profile_name = self.profile_name.strip()
            self.selected_profiles = self.profile_name.split(',')
        else:
            self.selected_profiles = []

        # Validation checks
        if self.expected_passfail_value and self.device_csv_name:
            logging.error("Specify either expected_passfail_value or device_csv_name")
            os._exit(1)

        if len(self.selected_groups) != len(self.selected_profiles):
            logging.error("Number of groups should match number of profiles")
            os._exit(1)

        if self.group_name and self.profile_name and self.file_name and self.resource_ids:
            logging.error("Either group name or device list should be entered not both")
            os._exit(1)

        if self.ssid and self.profile_name:
            logging.error("Either ssid or profile name should be given")
            exit(1)

        if self.file_name and (self.group_name is None or self.profile_name is None):
            logging.error("Please enter the correct set of arguments")
            os._exit(1)

        if self.config and ((self.ssid is None or
                            (self.passwd is None and self.encryp and self.encryp.lower() != 'open') or
                            (self.passwd is None and self.encryp is None))):
            logging.error("Please provide ssid password and security for configuration of devices")
            os._exit(1)

        if self.file_name:
            self.file_name = self.file_name.removesuffix(".csv")
        else:
            self.file_name = None

    def process_group_profiles(self):
        """
        Process group and profile names and update the device_list in args if provided.
        """
        if self.group_name and self.file_name and self.profile_name:
            config_devices = {}
            for i in range(len(self.selected_groups)):
                config_devices[self.selected_groups[i]] = self.selected_profiles[i]
            self.config_obj.initiate_group()
            config_list = asyncio.run(self.config_obj.connectivity(config_devices, upstream=self.upstream_port))
            resource_ids = sorted(set(int(item.split('.')[1]) for item in config_list if '.' in item))
            return resource_ids

    def process_resources(self, config_dict):
        """
        Processes resource IDs and returns:
            available_resources (list): List of available resource IDs (integers)
            resource_list_sorted (list): Sorted list of resource IDs (as strings)
            resource_ids_generated (str): Resource IDs joined as a comma-separated string
        """
        available_resources = []
        self.devices.get_devices()

        # Web GUI Mode: Extract and sort resources from the given device list
        if self.dowebgui and self.group_name:
            resource_list = sorted(set(self.resource_ids.split(',')))
            resource_ids_generated = ','.join(resource_list)

            # Query additional device info using webgui
            selected_devices, report_labels, selected_macs = self.devices.query_user(
                dowebgui=self.dowebgui, device_list=resource_ids_generated)

            self.resource_ids = ",".join(id.split(".")[1] for id in self.resource_ids.split(","))
            available_resources = sorted(set(int(num) for num in self.resource_ids.split(',')))

        else:
            # Fetch all available devices
            all_devices = self.config_obj.get_all_devices()

            # If device_list is provided, process it
            if self.resource_ids:
                device_list = self.resource_ids.split(',')

                # Establish connectivity if required
                if self.config:
                    _ = asyncio.run(self.config_obj.connectivity(device_list=device_list, wifi_config=config_dict))

                # Extract resource IDs and filter them
                self.devices = self.devices.get_devices()
                resource_ids = sorted(set(int(item.split('.')[1]) for item in device_list if '.' in item))
                available_resources = [res_id for res_id in resource_ids if any(
                    int(device.split('.')[1]) == res_id for device in self.devices if '.' in device
                )]

            else:
                # Display available devices for manual selection
                if self.config:
                    device_info_list = [
                        f"{device['shelf']}.{device['resource']} {device.get('serial', device.get('hostname', 'Unknown'))}"
                        for device in all_devices
                    ]

                    for device in device_info_list:
                        print(device)

                    # Get user input for selecting resources
                    self.resource_ids = input("Enter the desired resources to run the test (comma-separated, e.g., 1.10,1.12): ")
                    device_list = self.resource_ids.split(',')
                else:
                    self.devices.get_devices()
                    self.resource_ids, _, _ = self.devices.query_user()
                    device_list = self.resource_ids

                # Establish connectivity if required
                if self.config:
                    _ = asyncio.run(self.config_obj.connectivity(device_list=device_list, wifi_config=config_dict))

                self.devices = self.devices.get_devices()
                resource_ids = sorted(set(int(item.split('.')[1]) for item in device_list if '.' in item))
                # obj.resource_ids = ','.join(map(str, resource_ids))

                available_resources = [res_id for res_id in resource_ids if any(
                    int(device.split('.')[1]) == res_id for device in self.devices if '.' in device
                )]

        return available_resources

    def update_passfail_value(self, available_resources):
        """
        If no expected_passfail_value and no device_csv_name provided, ask for expected values
        and update the device CSV.
        """
        if len(available_resources) == 0:
            logging.info("There are no devices available which are selected")
            exit()
        device_map = {}
        if not self.expected_passfail_value and self.device_csv_name is None:
            expected_val = input("Enter the expected value for the following devices {} eg 8,6,2: ".format(available_resources)).split(',')
            if len(available_resources) == len(expected_val):
                for i in range(len(available_resources)):
                    # Using the first two parts (shelf.resource) as key from android_list
                    key = self.android_list[i].split('.')[0] + '.' + self.android_list[i].split('.')[1]
                    device_map[key] = expected_val[i]
                self.config_obj.update_device_csv('device.csv', 'RealBrowser URLcount', device_map)
            else:
                logging.error("Enter correct number of values")
                exit(0)

    def handle_incremental(self, args, obj, available_resources, resource_list_sorted):
        """
        Process incremental values from user input or args.
        """
        if args.incremental and not args.webgui_incremental:
            if obj.resource_ids:
                inc_input = input('Specify incremental values as 1,2,3 : ')
                obj.incremental = [int(x) for x in inc_input.split(',')]
            else:
                logging.info("Incremental values are not needed as Android devices are not selected.")
        if args.webgui_incremental:
            if args.webgui_incremental == "no_increment":
                args.webgui_incremental = str(len(available_resources))
            incremental = [int(x) for x in args.webgui_incremental.split(',')]
            # Validate length and assign incremental values
            if len(args.webgui_incremental) == 1 and incremental[0] != len(resource_list_sorted) or len(args.webgui_incremental) > 1:
                obj.incremental = incremental
            elif len(args.webgui_incremental) == 1:
                obj.incremental = incremental
        if (obj.incremental and obj.resource_ids) or args.webgui_incremental:
            # Check if the last incremental value is valid
            if obj.incremental[-1] > len(available_resources):
                logging.info("Exiting the program as incremental values are greater than the resource ids provided")
                exit()
            elif obj.incremental[-1] < len(available_resources) and len(obj.incremental) > 1:
                logging.info("Exiting the program as the last incremental value must be equal to selected devices")
                exit()

    def wait_for_flask(self, url="http://127.0.0.1:5003/check_health", timeout=10):
        """Wait until the Flask server is up, but exit if it takes longer than `timeout` seconds."""
        start_time = time.time()  # Record the start time
        while time.time() - start_time < timeout:
            try:
                response = requests.get(url, timeout=1)
                if response.status_code == 200:
                    logging.info("✅ Flask server is up and running!")
                    return
            except requests.exceptions.ConnectionError:
                time.sleep(1)
        logging.error(f"❌ Flask server did not start within {timeout} seconds. Exiting.")
        sys.exit(1)

    def get_stats(self, duration, file_path, iteration_number, resource_list_sorted, cx_order_list, i, initial_target_urls):

        try:
            test_time = timedelta(minutes=duration)
            end_time = datetime.now() + test_time
            est_end_time = end_time + timedelta(minutes=1)
            logging.info(f"End time of the Test {end_time}")
            logging.info(f"Estimated End time of the Test {est_end_time}")
            headers = ['device_type', 'device_name', 'total_urls', 'uc_min', 'uc_avg', 'uc_max', 'total_err', 'time_to_target_urls', 'cx_name']
            last_data = []
            mobile_data = {}
            time_taken = {}
            self.original_dir = os.getcwd()
            if self.dowebgui:
                os.chdir(self.result_dir)

            start_time = datetime.now()
            while datetime.now() <= end_time or not self.check_gen_cx():
                try:

                    if datetime.now() > est_end_time:
                        break
                    if datetime.now() > end_time and self.stop_mobile_cx:
                        self.http_profile.stop_cx()
                        self.stop_mobile_cx = False
                    last_data = []
                    with open('real_time_data.csv', mode='w', newline='') as file:
                        writer = csv.DictWriter(file, fieldnames=headers)
                        writer.writeheader()
                        if self.laptop_stats is not None:
                            for laptop, stats in self.laptop_stats.items():
                                if laptop not in self.device_targets:
                                    self.device_targets[laptop] = initial_target_urls
                                # Check if the device reaches the current target URL count
                                if stats.get('total_urls', 0) >= self.device_targets[laptop] and laptop not in time_taken:
                                    time_taken[laptop] = (datetime.now() - datetime.fromisoformat(stats.get("start_time", start_time.isoformat()))).total_seconds()
                                row = {
                                    'device_type': 'laptop',
                                    'device_name': stats.get('name', 'NA'),
                                    'total_urls': stats.get('total_urls', 0),
                                    'uc_min': stats.get('uc_min', 0.0),
                                    'uc_avg': stats.get('uc_avg', 0.0),
                                    'uc_max': stats.get('uc_max', 0.0),
                                    'total_err': stats.get('total_err', 0),
                                    'time_to_target_urls': time_taken.get(laptop, 0.0),
                                    'cx_name': "NA",
                                }
                                # Check if the device reaches the current target URL count
                                if stats.get('total_urls', 0) >= self.device_targets[laptop] and laptop not in time_taken:
                                    time_taken[laptop] = (datetime.now() - datetime.fromisoformat(stats.get("start_time", start_time.isoformat()))).total_seconds()
                                    row['time_to_target_urls'] = time_taken[laptop]
                                writer.writerow(row)
                                last_data.append(row)
                        # Collect data for mobile devices
                        if True:
                            mobile_data = self.local_realm.json_get("layer4/%s/list?fields=name,status,total-urls,uc-min,uc-avg,uc-max,total-err,bad-url" %
                                                                    (','.join(self.created_cx.keys())))
                            total_urls = []
                            uc_min = []
                            uc_avg = []
                            uc_max = []
                            total_err = []
                            hostnames = []
                            cx_names = []
                            # Check if multiple CX endpoints are created
                            if len(self.created_cx.keys()) > 1:
                                if mobile_data and mobile_data.get('empty') != 'no elements':
                                    data = mobile_data['endpoint']
                                    if isinstance(data, dict):
                                        data = [{data.get('name', 'endp'): data}]
                                    for endpoint in data:
                                        for _key, value in endpoint.items():
                                            if True:
                                                cx_name = value.get('name', 'NA')
                                                match = re.search(r'http(\d+)', cx_name)
                                                res_no = match.group(1) if match else 'NA'
                                                hostname = self.local_realm.json_get("resource/1/%s/list?fields=user" % (res_no))
                                                hostname = hostname["resource"]["user"]
                                                pass_url = value.get('total-urls', 0)
                                                total_urls.append(pass_url)
                                                uc_min.append(value.get('uc-min', 0.0))
                                                uc_avg.append(value.get('uc-avg', 0.0))
                                                uc_max.append(value.get('uc-max', 0.0))
                                                total_err.append(value.get('total-err', 0))
                                                hostnames.append(hostname)
                                                cx_names.append(cx_name)
                                                if hostname not in self.device_targets:
                                                    self.device_targets[hostname] = initial_target_urls
                                                # Check if the mobile device reaches the current target URL count
                                                if pass_url >= self.device_targets[hostname] and hostname not in time_taken:
                                                    time_taken[hostname] = (datetime.now() - start_time).total_seconds()
                                    # Save each mobile device's data to the Cache
                                    for i in range(len(total_urls)):
                                        row = {
                                            'device_type': 'mobile',
                                            'device_name': hostnames[i],
                                            'total_urls': total_urls[i],
                                            'uc_min': float(uc_min[i]) / 1000,
                                            'uc_avg': float(uc_avg[i]) / 1000,
                                            'uc_max': float(uc_max[i]) / 1000,
                                            'total_err': total_err[i],
                                            'time_to_target_urls': time_taken.get(hostnames[i], 0.0),
                                            'cx_name': cx_names[i],
                                        }
                                        self.mobile_stats[cx_names[i]] = row
                            # Handle the case where only one CX endpoint is created
                            elif len(self.created_cx.keys()) == 1:
                                if mobile_data and mobile_data.get('empty') != 'no elements':
                                    endpoint = mobile_data.get('endpoint', {})
                                    cx_name = endpoint.get('name', 'NA')
                                    match = re.search(r'http(\d+)', cx_name)
                                    res_no = match.group(1) if match else 'NA'
                                    hostname = self.local_realm.json_get("resource/1/%s/list?fields=user" % (res_no))
                                    hostname = hostname["resource"]["user"]
                                    if hostname not in self.device_targets:
                                        self.device_targets[hostname] = initial_target_urls
                                    # Check if the mobile device reaches the current target URL count
                                    pass_url = endpoint.get('total-urls', 0)
                                    if pass_url >= self.device_targets[hostname]:
                                        if hostname not in time_taken:
                                            time_taken[hostname] = (datetime.now() - start_time).total_seconds()
                                    row = {
                                        'device_type': 'mobile',
                                        'device_name': hostname,
                                        'total_urls': pass_url,
                                        'uc_min': float(endpoint.get('uc-min', 0.0)) / 1000,
                                        'uc_avg': float(endpoint.get('uc-avg', 0.0)) / 1000,
                                        'uc_max': float(endpoint.get('uc-max', 0.0)) / 1000,
                                        'total_err': endpoint.get('total-err', 0),
                                        'time_to_target_urls': time_taken.get(hostname, 0.0),
                                        'cx_name': cx_name
                                    }
                                    self.mobile_stats[cx_name] = row
                            for _, row in self.mobile_stats.items():
                                writer.writerow(row)
                                last_data.append(row)
                    self.monitor_endpoint_status_changes()
                    time.sleep(1)
                except Exception as e:
                    logging.exception(f"Error in get_stats function {e}", exc_info=True)
                    logging.info(f"layer4 cx data {mobile_data}")
                    time.sleep(1)
            for device in self.device_targets:

                # Update the target URLs based on the last fetched total_urls value
                for row in last_data:
                    if row['device_name'] == device:
                        self.device_targets[device] = row['total_urls'] + initial_target_urls

            # After the loop ends, write the last collected data to a separate file with iteration number
            last_file_name = f'iteration_{self.iteration_value}_final_data.csv'
            with open(last_file_name, mode='w', newline='') as last_file:
                last_writer = csv.DictWriter(last_file, fieldnames=headers)
                last_writer.writeheader()
                for row in last_data:
                    last_writer.writerow(row)

            # Append the file name to the csv_file_names list
            self.csv_file_names.append(last_file_name)

            self.iteration_value = self.iteration_value + 1
        except Exception as e:
            logging.error(f"Error in get_stats function {e}", exc_info=True)
            logging.info(f"layer4 cx data {mobile_data}")

    def updating_webui_runningjson(self, obj):
        data = {}
        file_path = self.result_dir + "/../../Running_instances/{}_{}_running.json".format(self.host, self.test_name)
        # Wait until the file exists, but don't hang forever if the WebUI never creates it.
        running_json_timeout = 60
        wait_start = time.time()
        while not os.path.exists(file_path):
            if time.time() - wait_start >= running_json_timeout:
                logging.error(
                    f"Running Json file {file_path} was not created within "
                    f"{running_json_timeout} seconds. Aborting test."
                )
                exit(1)
            logging.info("Waiting for the Running Json file to be created")
            time.sleep(1)
        logging.info("Running Json file created")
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

    def change_port_to_ip(self):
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
        if self.upstream_port.count('.') != 3:
            target_port_list = self.name_to_eid(self.upstream_port)
            shelf, resource, port, _ = target_port_list
            response = self.json_get_with_retry(f'/port/{shelf}/{resource}/{port}?fields=ip')
            try:
                target_port_ip = response['interface']['ip']
                self.upstream_port = target_port_ip
            except KeyError as e:
                logger.error(f"Missing expected key {e} in LANforge /port/{shelf}/{resource}/{port} response. Aborting test.")
                logger.info("LANforge response received:\n%s", json.dumps(response, indent=2, default=str))
                exit(1)
            except Exception:
                logging.warning(f'The upstream port is not an ethernet port. Proceeding with the given upstream_port {self.upstream_port}.')
            logging.info(f"Upstream port IP {self.upstream_port}")
        else:
            logging.info(f"Upstream port IP {self.upstream_port}")

        return self.upstream_port

    def filter_ios_devices(self, device_list):
        """
        Filters out iOS devices from the given device list based on hardware and software identifiers.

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
            Union[list[int], str]: A list of valid (non-iOS) device IDs as integers,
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

                device_data_resp = self.json_get_with_retry(f'/resource/{shelf}/{resource}')
                if not device_data_resp or 'resource' not in device_data_resp:
                    logger.warning("Device data not found for %s", device)
                    continue

                device_data = device_data_resp['resource']
                hw_version = device_data.get('hw version', '')
                app_id = device_data.get('app-id', '')
                kernel = device_data.get('kernel', '')

                if 'Apple' in hw_version and app_id != '' and (app_id != '0' or kernel == ''):
                    logger.info("%s is an iOS device. Currently, we do not support iOS devices.", device)
                else:
                    device = int(device)
                    filtered_list.append(device)

            except Exception as e:
                logger.exception(f"Error processing device {device}: {e}")
                continue

        if isinstance(device_list, str):
            filtered_list = ','.join(filtered_list)

        self.device_list = filtered_list
        return filtered_list

    def generate_test_setup_info(self):
        """
        Generate a dictionary containing the test setup information
        based on the configuration mode or selected group/profile mapping.

        Returns:
            dict: Test setup information.
        """
        if self.config:
            test_setup_info = {
                'Configured Devies': self.hostname_os_combination,
                'No of Clients': f'W({self.windows}),L({self.linux}),M({self.mac}), A({self.android})',
                # 'Incremental Values': self.test_setup_info_incremental_values,
                'Required URL Count': self.count,
                'URL': self.url,
                'Test Duration (min)': self.duration,
                'SSID': self.report_ssid,
                "Security": self.encryp
            }
        elif len(self.selected_groups) > 0 and len(self.selected_profiles) > 0:
            # Map each group with a profile
            gp_pairs = zip(self.selected_groups, self.selected_profiles)

            # Create a string by joining the mapped pairs
            gp_map = ", ".join(f"{group} -> {profile}" for group, profile in gp_pairs)

            test_setup_info = {
                'Configuration': gp_map,
                'Configured Devies': self.hostname_os_combination,
                'No of Clients': f'W({self.windows}),L({self.linux}),M({self.mac}), A({self.android})',
                # 'Incremental Values': self.test_setup_info_incremental_values,
                'Required URL Count': self.count,
                'URL': self.url,
                'Test Duration (min)': self.duration,
            }
        else:
            test_setup_info = {
                'Configured Devies': self.hostname_os_combination,
                'No of Clients': f'W({self.windows}),L({self.linux}),M({self.mac}), A({self.android})',
                # 'Incremental Values': self.test_setup_info_incremental_values,
                'Required URL Count': self.count,
                'URL': self.url,
                'Test Duration (min)': self.duration,
            }
        if self.is_continuous_run and 'Test Duration (min)' in test_setup_info:
            del test_setup_info['Test Duration (min)']
        # continuous robot run: no fixed duration, show the points and cycles
        if self.do_robo and self.is_continuous_run:
            test_setup_info['Coordinates'] = getattr(self, 'bandsteering_base_coords', self.coordinates_list)
            test_setup_info['Total Cycles'] = self.cycles
        return test_setup_info

    def generate_pass_fail_list(self, device_type_data, device_names, total_urls):
        """
        Generate the pass/fail list and expected URL count list for the devices.

        Args:
            device_type_data (list): List of device types (e.g., Android, Windows).
            device_names (list): List of device names.
            total_urls (list): List of total URLs accessed by each device.

        Returns:
            tuple: (pass_fail_list, test_input_list)
        """
        pass_fail_list = []
        test_input_list = []

        if not self.expected_passfail_value:
            response = self.json_get_with_retry('/adb/')
            try:
                interop_tab_data = response["devices"]
            except KeyError as e:
                logger.error(f"Missing expected key {e} in LANforge /adb/ response. Aborting test.")
                logger.info("LANforge /adb/ response received:\n%s", json.dumps(response, indent=2, default=str))
                exit(1)
            user_to_serial_map = {}
            for dev in interop_tab_data:
                for item in dev.values():
                    user_to_serial_map[item['user-name']] = item['name'].split('.')[2]

            if self.dowebgui:
                os.chdir(self.original_dir)

            if self.device_csv_name is None:
                self.device_csv_name = "device.csv"

            file_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../", self.device_csv_name))
            with open(file_path, mode='r') as file:
                reader = csv.DictReader(file)
                rows = list(reader)

            for i, device in enumerate(device_names):
                name_to_lookup = device
                if device_type_data[i] == 'Android' and device in user_to_serial_map:
                    name_to_lookup = user_to_serial_map[device]

                found = False
                for row in rows:
                    if row['DeviceList'] == name_to_lookup and row['RealBrowser URLcount'].strip() != '':
                        test_input_list.append(row['RealBrowser URLcount'])
                        found = True
                        break
                if not found:
                    logging.info(f"Pass Fail Value for Device {name_to_lookup} not found in CSV. Using default value 5")
                    test_input_list.append(5)

            if self.dowebgui:
                os.chdir(self.result_dir)

        else:
            test_input_list = [self.expected_passfail_value for _ in range(len(device_type_data))]

        for j in range(len(test_input_list)):
            if float(test_input_list[j]) <= float(total_urls[j]):
                pass_fail_list.append('PASS')
            else:
                pass_fail_list.append('FAIL')

        return pass_fail_list, test_input_list

    def create_report(self, iot_summary=None):
        try:
            if self.dowebgui:
                report = lf_report(_output_pdf='Real_Browser_Report.pdf',
                                   _output_html='Real_Browser_Report.html',
                                   _results_dir_name="Real_Browser_Report",
                                   _path=self.result_dir)
                self.report_path_date_time = report.get_path_date_time()
            else:

                report = lf_report(_output_pdf='Real_Browser_Report.pdf',
                                   _output_html='Real_Browser_Report.html',
                                   _results_dir_name="Real_Browser_Report",
                                   _path='')
                self.report_path_date_time = report.get_path_date_time()

            report.set_title("Web Browser Test Including IoT Devices" if iot_summary else "Web Browser Test")
            report.build_banner()

            report.set_table_title("Objective:")
            report.build_table_title()
            if iot_summary:
                report.set_text(
                    "The Candela Real Browser Test Including IoT Devices is designed to evaluate an Access Point’s performance and "
                    "stability when handling both Real clients (Android, Linux, Windows, iOS) and IoT devices (controlled via Home "
                    "Assistant) simultaneously. "
                    "For Real clients, the test measures browsing performance by repeatedly accessing user-defined websites, "
                    "capturing metrics such as page load time, number of successful loads, and reasons for failed URLs. This "
                    "validates the AP’s ability to support multiple stations browsing concurrently while maintaining stability and "
                    "responsiveness. "
                    "For IoT clients, the test concurrently executes device-specific actions (e.g., camera streaming, switch "
                    "toggling, lock/unlock) in repeated iterations and monitors key metrics such as task execution success rate, "
                    "latency, and failure rate. The goal is to ensure that the AP can reliably support diverse traffic types, "
                    "providing consistent browsing performance for Real clients while maintaining responsive and reliable control "
                    "for IoT devices."
                )
            else:
                report.set_text(
                    "The Candela Web browser test is designed to measure the Access Point performance and stability by browsing "
                    "multiple websites in real clients like Android, Linux, Windows, and iOS which are connected to the access "
                    "point. This test allows the user to choose options such as website link, the number of times the page has to "
                    "be browsed, and the time taken to browse the page. The expected behavior is for the AP to handle several "
                    "stations (within the limitations of the AP specs) while ensuring all clients can browse the page."
                )

            report.build_text_simple()

            report.set_table_title("Test Parameters:")
            report.build_table_title()

            final_eid_data = []
            mac_data = []
            channel_data = []
            signal_data = []
            ssid_data = []
            tx_rate_data = []
            device_type_data = []
            device_names = []
            total_urls = []
            time_to_target_urls = []
            uc_min_data = []
            uc_max_data = []
            uc_avg_data = []
            total_err_data = []

            final_eid_data, mac_data, channel_data, signal_data, ssid_data, tx_rate_data, device_names, device_type_data = self.extract_device_data('real_time_data.csv')

            test_setup_info = self.generate_test_setup_info()
            if iot_summary:
                test_setup_info = with_iot_params_in_table(test_setup_info, iot_summary)
            report.test_setup_table(
                test_setup_data=test_setup_info, value='Test Parameters')
            # Ensure real_time_data.csv is included before graph generation
            if os.path.isfile("real_time_data.csv") and \
                    "real_time_data.csv" not in self.csv_file_names:
                self.csv_file_names.insert(0, "real_time_data.csv")

            # Keep only last iteration for normal full run
            if not self.webui_stop_clicked and not self.is_continuous_run:
                if len(self.csv_file_names) > 1:
                    self.csv_file_names = [self.csv_file_names[-1]]

            for i in range(0, len(self.csv_file_names)):
                if self.csv_file_names[i] == 'endpoint_status_changes.csv':
                    continue

                final_eid_data, mac_data, channel_data, signal_data, ssid_data, tx_rate_data, device_names, device_type_data = self.extract_device_data(self.csv_file_names[i])
                report.set_graph_title("Successful URL's per Device")
                report.build_graph_title()

                data = pd.read_csv(self.csv_file_names[i])
                if data.empty:
                    logging.warning(f"No data found in {self.csv_file_names[i]}. Skipping graph generation.")
                    return

                # Extract device names from CSV
                if 'total_urls' in data.columns:
                    total_urls = data['total_urls'].tolist()
                else:
                    raise ValueError("The 'total_urls' column was not found in the CSV file.")

                if 'total_err' in data.columns:
                    total_err_data = data['total_err'].tolist()
                else:
                    raise ValueError("The 'total_err' column was not found in the CSV file.")

                successful_urls = [max(0, tu - te) for tu, te in zip(total_urls, total_err_data)]

                x_fig_size = 18
                y_fig_size = len(device_type_data) * 1 + 4
                bar_graph_horizontal = lf_bar_graph_horizontal(
                    _data_set=[successful_urls],
                    _xaxis_name="URL",
                    _yaxis_name="Devices",
                    _yaxis_label=device_names,
                    _yaxis_categories=device_names,
                    _yaxis_step=1,
                    _yticks_font=8,
                    _bar_height=.20,
                    _show_bar_value=True,
                    _figsize=(x_fig_size, y_fig_size),
                    _graph_title="URLs",
                    _graph_image_name=f"{self.csv_file_names[i]}_urls_per_device",
                    _label=["URLs"]
                )
                graph_image = bar_graph_horizontal.build_bar_graph_horizontal()
                report.set_graph_image(graph_image)
                report.move_graph_image()
                report.build_graph()

                report.set_graph_title(f"Time Taken Vs Device For Completing {self.count} RealTime URLs")
                report.build_graph_title()

                # Extract device names from CSV
                if 'time_to_target_urls' in data.columns:
                    time_to_target_urls = data['time_to_target_urls'].tolist()
                else:
                    raise ValueError("The 'time_to_target_urls' column was not found in the CSV file.")

                x_fig_size = 18
                y_fig_size = len(device_type_data) * 1 + 4
                bar_graph_horizontal = lf_bar_graph_horizontal(
                    _data_set=[time_to_target_urls],
                    _xaxis_name="Time (in Seconds)",
                    _yaxis_name="Devices",
                    _yaxis_label=device_names,
                    _yaxis_categories=device_names,
                    _yaxis_step=1,
                    _yticks_font=8,
                    _bar_height=.20,
                    _show_bar_value=True,
                    _figsize=(x_fig_size, y_fig_size),
                    _graph_title="Time Taken",
                    _graph_image_name=f"{self.csv_file_names[i]}_time_taken_for_urls",
                    _label=["Time (in sec)"]
                )
                graph_image = bar_graph_horizontal.build_bar_graph_horizontal()
                report.set_graph_image(graph_image)
                report.move_graph_image()
                report.build_graph()

                if 'uc_min' in data.columns:
                    uc_min_data = data['uc_min'].tolist()
                else:
                    raise ValueError("The 'uc_min' column was not found in the CSV file.")

                if 'uc_max' in data.columns:
                    uc_max_data = data['uc_max'].tolist()
                else:
                    raise ValueError("The 'uc_max' column was not found in the CSV file.")

                if 'uc_avg' in data.columns:
                    uc_avg_data = data['uc_avg'].tolist()
                else:
                    raise ValueError("The 'uc_avg' column was not found in the CSV file.")
            # bandsteering bssid section
            if self.do_bandsteering:
                self.add_bandsteering_bssid_section(report)
            # robot charging timestamps section
            if self.is_continuous_run:
                charging_ts = getattr(self.robo_obj, "charging_timestamps", [])

                if charging_ts:
                    report.set_obj_html(
                        _obj_title="Robot Charging Timestamps",
                        _obj=""
                    )
                    report.build_objective()

                    df = pd.DataFrame(
                        charging_ts,
                        columns=[
                            "charge_dock_arrival_timestamp",
                            "charging_completion_timestamp"
                        ]
                    )

                    # Add serial number column
                    df.insert(0, "S.No", range(1, len(df) + 1))

                    report.set_table_dataframe(df)
                    report.build_table()
                else:
                    report.set_obj_html(
                        _obj_title="Robot Charging Timestamps",
                        _obj="Robot did not go to charge during this test"
                    )
                    report.build_objective()

            report.set_table_title("Final Test Results")
            report.build_table_title()
            if self.selected_groups and self.selected_profiles:
                if self.expected_passfail_value or self.device_csv_name:

                    if self.webui_stop_clicked:
                        logging.info("[REPORT] WebUI stop detected. Skipping PASS/FAIL evaluation.")
                        pass_fail_list = ["NA"] * len(device_names)
                        test_input_list = ["NA"] * len(device_names)
                    else:
                        pass_fail_list, test_input_list = self.generate_pass_fail_list(
                            device_type_data, device_names, total_urls)

                    final_test_results = {

                        "Device Type": device_type_data,
                        "Hostname": device_names,
                        "SSID": ssid_data,
                        "MAC": mac_data,
                        "Channel": channel_data,
                        "UC-MIN (ms)": uc_min_data,
                        "UC-MAX (ms)": uc_max_data,
                        "UC-AVG (ms)": uc_avg_data,
                        "Total Successful URLs": successful_urls,
                        "Expected URLS": test_input_list,
                        "Total Erros": total_err_data,
                        "RSSI": signal_data,
                        "Link Speed": tx_rate_data,
                        "Status ": pass_fail_list

                    }
                else:
                    final_test_results = {

                        "Device Type": device_type_data,
                        "Hostname": device_names,
                        "SSID": ssid_data,
                        "MAC": mac_data,
                        "Channel": channel_data,
                        "UC-MIN (ms)": uc_min_data,
                        "UC-MAX (ms)": uc_max_data,
                        "UC-AVG (ms)": uc_avg_data,
                        "Total Successful URLs": successful_urls,
                        "Total Erros": total_err_data,
                        "RSSI": signal_data,
                        "Link Speed": tx_rate_data,

                    }

                for group in self.selected_groups:
                    group_specific_test_results = self.get_test_results_data(final_test_results, group)
                    if not group_specific_test_results['Hostname']:
                        continue
                    report.set_table_title(f"{group} Test Results")
                    report.build_table_title()
                    # Ensure all columns have equal length
                    max_len = max(len(v) for v in final_test_results.values())

                    for key in final_test_results:
                        if len(final_test_results[key]) < max_len:
                            diff = max_len - len(final_test_results[key])
                            final_test_results[key].extend(["NA"] * diff)

                    test_results_df = pd.DataFrame(group_specific_test_results)
                    report.set_table_dataframe(test_results_df)
                    report.build_table()

            else:
                if self.expected_passfail_value or self.device_csv_name:
                    if self.webui_stop_clicked:
                        logging.info("[REPORT] WebUI stop detected. Skipping PASS/FAIL evaluation.")
                        pass_fail_list = ["NA"] * len(device_names)
                        test_input_list = ["NA"] * len(device_names)
                    else:
                        pass_fail_list, test_input_list = self.generate_pass_fail_list(
                            device_type_data, device_names, total_urls)

                    final_test_results = {

                        "Device Type": device_type_data,
                        "Hostname": device_names,
                        "SSID": ssid_data,
                        "MAC": mac_data,
                        "Channel": channel_data,
                        "UC-MIN (ms)": uc_min_data,
                        "UC-MAX (ms)": uc_max_data,
                        "UC-AVG (ms)": uc_avg_data,
                        "Total Successful URLs": successful_urls,
                        "Expected URLS": test_input_list,
                        "Total Erros": total_err_data,
                        "RSSI": signal_data,
                        "Link Speed": tx_rate_data,
                        "Status ": pass_fail_list

                    }
                else:

                    final_test_results = {

                        "Device Type": device_type_data,
                        "Hostname": device_names,
                        "SSID": ssid_data,
                        "MAC": mac_data,
                        "Channel": channel_data,
                        "UC-MIN (ms)": uc_min_data,
                        "UC-MAX (ms)": uc_max_data,
                        "UC-AVG (ms)": uc_avg_data,
                        "Total Successful URLs": successful_urls,
                        "Total Erros": total_err_data,
                        "RSSI": signal_data,
                        "Link Speed": tx_rate_data,

                    }
                # Ensure all columns have equal length
                max_len = max(len(v) for v in final_test_results.values())

                for key in final_test_results:
                    if len(final_test_results[key]) < max_len:
                        diff = max_len - len(final_test_results[key])
                        final_test_results[key].extend(["NA"] * diff)

                test_results_df = pd.DataFrame(final_test_results)
                report.set_table_dataframe(test_results_df)
                report.build_table()

            if self.dowebgui:

                os.chdir(self.original_dir)
            if iot_summary:
                add_iot_report_section(report, iot_summary)
            report.build_custom()
            report.build_footer()
            report.write_html()
            report.write_pdf()
        except Exception as e:
            logging.error(f"Error in create_report function {e}", exc_info=True)
        finally:
            source_dir = os.getcwd()
            destination_dir = self.report_path_date_time

            # Only move if report folder exists
            if os.path.isdir(destination_dir):

                if 'real_time_data.csv' not in self.csv_file_names:
                    self.csv_file_names.append('real_time_data.csv')
                if 'endpoint_status_changes.csv' not in self.csv_file_names:
                    self.csv_file_names.append('endpoint_status_changes.csv')

                for filename in self.csv_file_names:
                    source_path = os.path.join(source_dir, filename)
                    destination_path = os.path.join(destination_dir, filename)

                    if os.path.isfile(source_path):
                        try:
                            shutil.move(source_path, destination_path)
                            logging.info(f"Moved {filename} to {destination_dir}")
                        except Exception as e:
                            logging.warning(f"Could not move {filename}: {e}")

                log_dir = os.path.join(destination_dir, "log")
                os.makedirs(log_dir, exist_ok=True)
                for filename in self.log_file_names:
                    source_path = os.path.join(source_dir, filename)

                    if os.path.isfile(source_path):
                        try:
                            shutil.move(source_path, log_dir)
                            logging.info(f"Moved {filename} to {log_dir}")
                        except Exception as e:
                            logging.warning(f"Could not move {filename}: {e}")

                if self.is_continuous_run and hasattr(self, "bandsteering_dir"):
                    for fname in os.listdir(self.bandsteering_dir):
                        src = os.path.join(self.bandsteering_dir, fname)
                        dst = os.path.join(destination_dir, fname)
                        if os.path.isfile(src):
                            shutil.move(src, dst)

    def extract_device_data(self, file_path):
        # Load the CSV file
        data = pd.read_csv(file_path)

        # Initialize lists to store data
        final_eid_data = []
        mac_data = []
        channel_data = []
        signal_data = []
        ssid_data = []
        tx_rate_data = []
        device_type_data = []

        # Extract device names from CSV
        if 'device_name' in data.columns:
            device_names = data['device_name'].tolist()
        else:
            raise ValueError("The 'device_name' column was not found in the CSV file.")

        if 'device_type' in data.columns:
            device_type_data = data['device_type'].tolist()
        else:
            raise ValueError("The 'device_type' column was not found in the CSV file.")

        # Collect data for mobile devices
        rm_data = self.local_realm.json_get("resource/list/?fields=eid,Hostname,device type,user")

        for i in range(0, len(device_names)):
            for resource in rm_data['resources']:
                for _key, value in resource.items():
                    if value['hostname'] == device_names[i] and device_type_data[i] == "laptop":
                        final_eid_data.append(value['eid'])
                        device_type_data[i] = value["device type"]
                    elif value["user"] == device_names[i] and device_type_data[i] == "mobile":
                        final_eid_data.append(value['eid'])
                        device_type_data[i] = value["device type"]

        # Collect port data for each eid
        # logging.info(f"Checking final eid data {final_eid_data}")
        for eid in final_eid_data:
            port_data = self.local_realm.json_get("port/list?fields=ssid,mac,parent dev,signal,tx-rate,channel,down,ip")
            found = False
            for interface in port_data['interfaces']:
                for key, value in interface.items():
                    temp_eid = key.split(".")
                    comb_eid = temp_eid[0] + "." + temp_eid[1]
                    if (comb_eid == eid) and (value["parent dev"] != "") and (not value["down"]) and (value["ip"] != "0.0.0.0"):
                        # logging.info("checking whether we are able to fetch device data from port manager")
                        mac_data.append(value.get("mac", 'None'))
                        channel_data.append(value.get("channel", 'None'))
                        signal_data.append(value.get("signal", 'None'))
                        ssid_data.append(value.get("ssid", 'None'))
                        tx_rate_data.append(value.get("tx-rate", 'None'))
                        found = True
            if not found:
                # ponytail: device unreachable (down/phantom) this poll; keep columns aligned with device_names
                mac_data.append('NA')
                channel_data.append('NA')
                signal_data.append('NA')
                ssid_data.append('NA')
                tx_rate_data.append('NA')

        # devices with no resource match at all also need placeholders so
        # every returned column stays the same length as device_names
        for _ in range(len(device_names) - len(final_eid_data)):
            final_eid_data.append('NA')
            mac_data.append('NA')
            channel_data.append('NA')
            signal_data.append('NA')
            ssid_data.append('NA')
            tx_rate_data.append('NA')

        return final_eid_data, mac_data, channel_data, signal_data, ssid_data, tx_rate_data, device_names, device_type_data

    def delete_current_csv_files(self):
        """
            Deletes a specific CSV file in the current working directory.
        """
        filename = f"{self.current_cord}_{self.current_angle}_webBrowser.csv" if self.rotations_enabled else f"{self.current_cord}_webBrowser.csv"
        file_path = os.path.join(os.getcwd(), filename)

        if not os.path.exists(file_path):
            logging.info(f"CSV file not found: {file_path}")
            return

        try:
            os.remove(file_path)
            logging.info(f"Deleted CSV file: {file_path}")
        except Exception as e:
            logging.error(f"Error deleting file {file_path}: {e}", exc_info=True)

    def stop_webui_test(self):
        """
        Updates the running status file to mark the WebUI test as 'Completed'.
        Useful to Stop the Test at webui side.
        """
        try:
            file = f"{self.result_dir}/running_status.json"
            with open(file, 'r') as f:
                data = json.load(f)
            data['status'] = "Completed"
            with open(file, 'w') as f:
                json.dump(data, f, indent=4)
            logging.info("WebUI test status updated to Completed.")
        except Exception as e:
            logging.error(f"Error in stop_webui_test function {e}", exc_info=True)

    def add_live_view_images_to_report(self):
        """
        This function looks for live view images for each floor
        in the 'live_view_images' folder within `self.result_dir`.
        It waits up to **60 seconds** for each image. If an image is found,
        it's added to the `report` on a new page; otherwise, it's skipped.
        """
        url_image_path = os.path.join(self.result_dir, "live_view_images", f"rb_{self.test_name}_1.png")
        timeout = 60  # seconds
        start_time = time.time()

        while not os.path.exists(url_image_path):
            if time.time() - start_time > timeout:
                logging.error("Timeout: Images not found within 60 seconds.")
                break
            time.sleep(1)
        if os.path.exists(url_image_path):
            html_content = (
                '<div style="page-break-before: always;"></div>'
                f'<img src="file://{url_image_path}" style="width:1200px; height:800px;"></img>'
            )

            self.report.set_custom_html(html_content)
        else:
            # the report is still generated, with a note in place of the missing image (as in the throughput report)
            self.report.set_custom_html(
                '<p><i>Real Browser heatmap is not available - the capture may '
                'have failed or the browser was closed before it was uploaded.</i></p>')

    def get_robo_stats(self, duration, file_path, initial_target_urls, angle=None):
        """
        Collects and logs statistics (URLs, latency, errors) to a CSV file during a robot test.

        This method monitors the test for the specified `duration`, collecting data from
        both laptop and mobile devices. It handles battery wait times, calculates time
        to reach target URLs, and writes the data to a CSV file.
        """

        try:
            test_time = timedelta(minutes=duration)
            end_time = datetime.now() + test_time
            est_end_time = end_time + timedelta(minutes=1)
            logging.info(f"End time of the Test {end_time}")
            logging.info(f"Estimated End time of the Test {est_end_time}")
            headers = ['device_type', 'device_name', 'total_urls', 'uc_min', 'uc_avg', 'uc_max', 'total_err', 'time_to_target_urls', 'cx_name', 'angle']
            last_data = []
            mobile_data = {}
            time_taken = {}
            self.robo_mobile_data = {}
            self.original_dir = os.getcwd()
            if self.dowebgui:
                os.chdir(self.result_dir)

            start_time = datetime.now()
            self.device_targets = {}
            self.laptop_stats = {}
            self.mobile_stats = {}
            while datetime.now() <= end_time or not self.check_gen_cx():
                pause, _ = self.robo_obj.wait_for_battery()
                if pause:
                    last_data = []
                    mobile_data = {}
                    time_taken = {}
                    self.robo_mobile_data = {}
                    self.delete_current_csv_files()
                    self.http_profile.stop_cx()
                    self.clear_http_cx_data()
                    time.sleep(5)
                    test_time = timedelta(minutes=duration)
                    end_time = datetime.now() + test_time
                    est_end_time = end_time + timedelta(minutes=1)
                    logging.info(f"End time of the Test {end_time}")
                    logging.info(f"Estimated End time of the Test {est_end_time}")

                try:

                    if datetime.now() > est_end_time:
                        break
                    if datetime.now() > end_time and self.stop_mobile_cx:
                        self.http_profile.stop_cx()
                        self.stop_mobile_cx = False
                    last_data = []
                    with open(file_path, mode='w', newline='') as file:
                        writer = csv.DictWriter(file, fieldnames=headers)
                        writer.writeheader()
                        if self.laptop_stats is not None:
                            for laptop, stats in self.laptop_stats.items():
                                if laptop not in self.device_targets:
                                    self.device_targets[laptop] = initial_target_urls
                                # Check if the device reaches the current target URL count
                                if stats.get('total_urls', 0) >= self.device_targets[laptop] and laptop not in time_taken:
                                    time_taken[laptop] = (datetime.now() - datetime.fromisoformat(stats.get("start_time", start_time.isoformat()))).total_seconds()
                                row = {
                                    'device_type': 'laptop',
                                    'device_name': stats.get('name', 'NA'),
                                    'total_urls': stats.get('total_urls', 0),
                                    'uc_min': stats.get('uc_min', 0.0),
                                    'uc_avg': stats.get('uc_avg', 0.0),
                                    'uc_max': stats.get('uc_max', 0.0),
                                    'total_err': stats.get('total_err', 0),
                                    'time_to_target_urls': time_taken.get(laptop, 0.0),
                                    'cx_name': "NA",
                                    'angle': angle
                                }
                                # Check if the device reaches the current target URL count
                                if stats.get('total_urls', 0) >= self.device_targets[laptop] and laptop not in time_taken:
                                    time_taken[laptop] = (datetime.now() - datetime.fromisoformat(stats.get("start_time", start_time.isoformat()))).total_seconds()
                                    row['time_to_target_urls'] = time_taken[laptop]
                                writer.writerow(row)
                                last_data.append(row)
                        # Collect data for mobile devices
                        if True:
                            mobile_data = self.local_realm.json_get("layer4/%s/list?fields=name,status,total-urls,uc-min,uc-avg,uc-max,total-err,bad-url" %
                                                                    (','.join(self.created_cx.keys())))
                            total_urls = []
                            uc_min = []
                            uc_avg = []
                            uc_max = []
                            total_err = []
                            hostnames = []
                            cx_names = []
                            # Check if multiple CX endpoints are created
                            if len(self.created_cx.keys()) > 1:
                                if mobile_data and mobile_data.get('empty') != 'no elements':
                                    data = mobile_data.get('endpoint')
                                    for endpoint in data:
                                        for _key, value in endpoint.items():
                                            if True:
                                                cx_name = value.get('name', 'NA')
                                                match = re.search(r'http(\d+)', cx_name)
                                                res_no = match.group(1) if match else 'NA'
                                                hostname = self.local_realm.json_get("resource/1/%s/list?fields=user" % (res_no))
                                                hostname = hostname["resource"]["user"]
                                                pass_url = value.get('total-urls', 0)
                                                total_urls.append(pass_url)
                                                uc_min.append(value.get('uc-min', 0.0))
                                                uc_avg.append(value.get('uc-avg', 0.0))
                                                uc_max.append(value.get('uc-max', 0.0))
                                                total_err.append(value.get('total-err', 0))
                                                hostnames.append(hostname)
                                                cx_names.append(cx_name)
                                                if hostname not in self.device_targets:
                                                    self.device_targets[hostname] = initial_target_urls
                                                # Check if the mobile device reaches the current target URL count
                                                if pass_url >= self.device_targets[hostname] and hostname not in time_taken:
                                                    time_taken[hostname] = (datetime.now() - start_time).total_seconds()
                                                if self.do_robo:
                                                    self.robo_mobile_data[hostname] = {
                                                        'current_angle': self.current_angle,
                                                        'current_cord': self.current_cord,
                                                        'rotations_enabled': self.rotations_enabled,
                                                        'total_urls': pass_url
                                                    }
                                    # Save each mobile device's data to the Cache
                                    for i in range(len(total_urls)):
                                        row = {
                                            'device_type': 'mobile',
                                            'device_name': hostnames[i],
                                            'total_urls': total_urls[i],
                                            'uc_min': float(uc_min[i]) / 1000,
                                            'uc_avg': float(uc_avg[i]) / 1000,
                                            'uc_max': float(uc_max[i]) / 1000,
                                            'total_err': total_err[i],
                                            'time_to_target_urls': time_taken.get(hostnames[i], 0.0),
                                            'cx_name': cx_names[i],
                                            'angle': angle
                                        }
                                        self.mobile_stats[cx_names[i]] = row
                            # Handle the case where only one CX endpoint is created
                            elif len(self.created_cx.keys()) == 1:
                                if mobile_data and mobile_data.get('empty') != 'no elements':
                                    endpoint = mobile_data.get('endpoint', {})
                                    cx_name = endpoint.get('name', 'NA')
                                    match = re.search(r'http(\d+)', cx_name)
                                    res_no = match.group(1) if match else 'NA'
                                    hostname = self.local_realm.json_get("resource/1/%s/list?fields=user" % (res_no))
                                    hostname = hostname["resource"]["user"]
                                    if hostname not in self.device_targets:
                                        self.device_targets[hostname] = initial_target_urls
                                    # Check if the mobile device reaches the current target URL count
                                    pass_url = endpoint.get('total-urls', 0)
                                    if pass_url >= self.device_targets[hostname]:
                                        if hostname not in time_taken:
                                            time_taken[hostname] = (datetime.now() - start_time).total_seconds()
                                    row = {
                                        'device_type': 'mobile',
                                        'device_name': hostname,
                                        'total_urls': pass_url,
                                        'uc_min': float(endpoint.get('uc-min', 0.0)) / 1000,
                                        'uc_avg': float(endpoint.get('uc-avg', 0.0)) / 1000,
                                        'uc_max': float(endpoint.get('uc-max', 0.0)) / 1000,
                                        'total_err': endpoint.get('total-err', 0),
                                        'time_to_target_urls': time_taken.get(hostname, 0.0),
                                        'cx_name': cx_name,
                                        'angle': angle
                                    }
                                    if self.do_robo:
                                        self.robo_mobile_data[hostname] = {
                                            'current_angle': self.current_angle,
                                            'current_cord': self.current_cord,
                                            'rotations_enabled': self.rotations_enabled,
                                            'total_urls': pass_url
                                        }
                                    self.mobile_stats[cx_name] = row
                            for _, row in self.mobile_stats.items():
                                writer.writerow(row)
                                last_data.append(row)
                    self.monitor_endpoint_status_changes()
                    time.sleep(1)
                except Exception as e:
                    logging.exception(f"Error in get_stats function {e}", exc_info=True)
                    logging.info(f"layer4 cx data {mobile_data}")
                    time.sleep(1)

        except Exception as e:
            logging.error(f"Error in get_stats function {e}", exc_info=True)
            logging.info(f"layer4 cx data {mobile_data}")

    def create_robo_report(self):
        """
        Generates the final PDF and HTML report for the robot-assisted browser test.

        This method initializes the report structure, adds test objectives and setup info,
        iterates through all visited coordinates and angles to generate specific graphs
        (via `create_robo_graphs_test_results`), and embeds live view images. Finally,
        it organizes the output files into the results directory.
        """
        try:
            if self.dowebgui:
                self.report = lf_report(_output_pdf='Real_Browser_Report.pdf',
                                        _output_html='Real_Browser_Report.html',
                                        _results_dir_name="Real_Browser_Report",
                                        _path=self.result_dir)
                self.report_path_date_time = self.report.get_path_date_time()
            else:

                self.report = lf_report(_output_pdf='Real_Browser_Report.pdf',
                                        _output_html='Real_Browser_Report.html',
                                        _results_dir_name="Real_Browser_Report",
                                        _path='')
                self.report_path_date_time = self.report.get_path_date_time()

            self.report.set_title("Web Browser Test")
            self.report.build_banner()

            self.report.set_table_title("Objective:")
            self.report.build_table_title()
            self.report.set_text("The Candela Web browser test is designed to measure the Access Point performance and stability by browsing multiple websites in real clients" +
                                 " like android, Linux, windows" +
                                 "and IOS which are connected to the access point. This test allows the user to choose the options like website link," +
                                 "the number of times the page has to browse, and the Time taken to browse the page." +
                                 "The expected behavior is for the AP to be able to handle several stations(within the limitations of the AP specs) and make sure all clients can browse the page.")
            self.report.build_text_simple()

            self.report.set_table_title("Test Parameters:")
            self.report.build_table_title()

            test_setup_info = self.generate_test_setup_info()
            self.report.test_setup_table(
                test_setup_data=test_setup_info, value='Test Parameters')
            # Ensure real_time_data.csv is included before graph generation
            if os.path.isfile("real_time_data.csv") and \
                    "real_time_data.csv" not in self.csv_file_names:
                self.csv_file_names.insert(0, "real_time_data.csv")

            for coordinate in self.coordinates_list:
                if self.rotations_enabled:
                    for angle in self.angles_list:
                        csv_file = f"{coordinate}_{angle}_webBrowser.csv"
                        if not os.path.isfile(csv_file):
                            logging.warning(f"CSV file {csv_file} does not exist.")
                            continue
                        self.create_robo_graphs_test_results(csv_file, coordinate, angle)

                else:
                    csv_file = f"{coordinate}_webBrowser.csv"
                    if not os.path.isfile(csv_file):
                        logging.warning(f"CSV file {csv_file} does not exist.")
                        continue
                    self.create_robo_graphs_test_results(csv_file, coordinate)
            # bandsteering bssid section
            if self.do_bandsteering:
                self.add_bandsteering_bssid_section(self.report)

            # Capture live view images only if the test is initiated from the WebUI
            if self.dowebgui:
                self.add_live_view_images_to_report()
                os.chdir(self.original_dir)
            self.report.build_custom()
            self.report.build_footer()
            self.report.write_html()
            self.report.write_pdf()
        except Exception as e:
            logging.error(f"Error in create_robo_report function {e}", exc_info=True)
        finally:
            destination_dir = self.report_path_date_time
            if not self.dowebgui:
                source_dir = "."
                for filename in self.robo_csv_files:
                    source_path = os.path.join(source_dir, filename)
                    destination_path = os.path.join(destination_dir, filename)
                    if os.path.isfile(source_path):
                        shutil.move(source_path, destination_path)
                        logging.info(f"Moved {filename} to {destination_dir}")
                    else:
                        logging.info(f"{filename} not found in the current directory")

            log_dir = os.path.join(destination_dir, "log")
            os.makedirs(log_dir, exist_ok=True)
            for filename in set(self.log_file_names + [f for f in os.listdir(".") if f.endswith("_client_test.log") or f.endswith("_test.log")]):
                source_path = os.path.join(".", filename)

                if os.path.isfile(source_path):
                    try:
                        shutil.move(source_path, log_dir)
                        logging.info(f"Moved {filename} to {log_dir}")
                    except Exception as e:
                        logging.warning(f"Could not move {filename}: {e}")

    def create_robo_graphs_test_results(self, csv_file, coordinate, angle=None):
        """
        Generates graphs and data tables for a specific location (coordinate/angle)
        and adds them to the main report.

        This method reads the CSV data for a specific robot position, creates bar charts
        for 'Total URLs' and 'Time Taken', and builds a summary table containing
        latency metrics, error counts, and signal strength for all devices.
        """
        try:

            _, mac_data, channel_data, signal_data, ssid_data, tx_rate_data, device_names, device_type_data = self.extract_device_data(csv_file)
            # no device sent stats at this point (e.g. the devices could not reach the stats server): note it instead of an empty graph
            if not device_names:
                position = f"coordinate {coordinate} and angle {angle}" if self.rotations_enabled else f"coordinate {coordinate}"
                logging.warning("No device data at %s; skipping its graphs", position)
                self.report.set_custom_html(f'<p><i>No device data was collected at {position}.</i></p>')
                self.report.build_custom()
                return
            if self.rotations_enabled:
                self.report.set_graph_title(f"Successful URL's per Device at coordinate {coordinate} and angle {angle}")
            else:
                self.report.set_graph_title(f"Successful URL's per Device at coordinate {coordinate}")
            self.report.build_graph_title()
            data = pd.read_csv(csv_file)
            # Extract device names from CSV
            if 'total_urls' in data.columns:
                total_urls = data['total_urls'].tolist()
            else:
                raise ValueError("The 'total_urls' column was not found in the CSV file.")

            if 'total_err' in data.columns:
                total_err_data = data['total_err'].tolist()
            else:
                raise ValueError("The 'total_err' column was not found in the CSV file.")

            successful_urls = [max(0, tu - te) for tu, te in zip(total_urls, total_err_data)]

            x_fig_size = 18
            y_fig_size = len(device_type_data) * 1 + 4
            bar_graph_horizontal = lf_bar_graph_horizontal(
                _data_set=[successful_urls],
                _xaxis_name="URL",
                _yaxis_name="Devices",
                _yaxis_label=device_names,
                _yaxis_categories=device_names,
                _yaxis_step=1,
                _yticks_font=8,
                _bar_height=.20,
                _show_bar_value=True,
                _figsize=(x_fig_size, y_fig_size),
                _graph_title="URLs",
                _graph_image_name=f"{coordinate}_{angle}_urls_per_device",
                _label=["URLs"]
            )
            graph_image = bar_graph_horizontal.build_bar_graph_horizontal()
            self.report.set_graph_image(graph_image)
            self.report.move_graph_image()
            self.report.build_graph()
            if self.rotations_enabled:
                self.report.set_graph_title(f"Time Taken Vs Device For Completing {self.count} RealTime URLs at coordinate {coordinate} and angle {angle}")
            else:
                self.report.set_graph_title(f"Time Taken Vs Device For Completing {self.count} RealTime URLs at coordinate {coordinate}")
            self.report.build_graph_title()

            # Extract device names from CSV
            if 'time_to_target_urls' in data.columns:
                time_to_target_urls = data['time_to_target_urls'].tolist()
            else:
                raise ValueError("The 'time_to_target_urls' column was not found in the CSV file.")

            x_fig_size = 18
            y_fig_size = len(device_type_data) * 1 + 4
            bar_graph_horizontal = lf_bar_graph_horizontal(
                _data_set=[time_to_target_urls],
                _xaxis_name="Time (in Seconds)",
                _yaxis_name="Devices",
                _yaxis_label=device_names,
                _yaxis_categories=device_names,
                _yaxis_step=1,
                _yticks_font=8,
                _bar_height=.20,
                _show_bar_value=True,
                _figsize=(x_fig_size, y_fig_size),
                _graph_title="Time Taken",
                _graph_image_name=f"{coordinate}_{angle}_time_taken_for_urls",
                _label=["Time (in sec)"]
            )
            graph_image = bar_graph_horizontal.build_bar_graph_horizontal()
            self.report.set_graph_image(graph_image)
            self.report.move_graph_image()
            self.report.build_graph()

            if 'uc_min' in data.columns:
                uc_min_data = data['uc_min'].tolist()
            else:
                raise ValueError("The 'uc_min' column was not found in the CSV file.")

            if 'uc_max' in data.columns:
                uc_max_data = data['uc_max'].tolist()
            else:
                raise ValueError("The 'uc_max' column was not found in the CSV file.")

            if 'uc_avg' in data.columns:
                uc_avg_data = data['uc_avg'].tolist()
            else:
                raise ValueError("The 'uc_avg' column was not found in the CSV file.")

            if self.rotations_enabled:
                self.report.set_table_title(f"Final Test Results at coordinate {coordinate} and angle {angle}:")
            else:
                self.report.set_table_title(f"Final Test Results at coordinate {coordinate}:")
            self.report.build_table_title()
            if self.expected_passfail_value or self.device_csv_name:
                if self.webui_stop_clicked:
                    logging.info("[REPORT] WebUI stop detected. Skipping PASS/FAIL evaluation.")
                    pass_fail_list = ["NA"] * len(device_names)
                    test_input_list = ["NA"] * len(device_names)
                else:
                    pass_fail_list, test_input_list = self.generate_pass_fail_list(
                        device_type_data, device_names, total_urls)

                final_test_results = {

                    "Device Type": device_type_data,
                    "Hostname": device_names,
                    "SSID": ssid_data,
                    "MAC": mac_data,
                    "Channel": channel_data,
                    "UC-MIN (ms)": uc_min_data,
                    "UC-MAX (ms)": uc_max_data,
                    "UC-AVG (ms)": uc_avg_data,
                    "Total Successful URLs": successful_urls,
                    "Expected URLS": test_input_list,
                    "Total Errors": total_err_data,
                    "RSSI": signal_data,
                    "Link Speed": tx_rate_data,
                    "Status ": pass_fail_list

                }
            else:
                final_test_results = {

                    "Device Type": device_type_data,
                    "Hostname": device_names,
                    "SSID": ssid_data,
                    "MAC": mac_data,
                    "Channel": channel_data,
                    "UC-MIN (ms)": uc_min_data,
                    "UC-MAX (ms)": uc_max_data,
                    "UC-AVG (ms)": uc_avg_data,
                    "Total Successful URLs": successful_urls,
                    "Total Errors": total_err_data,
                    "RSSI": signal_data,
                    "Link Speed": tx_rate_data,

                }
            test_results_df = pd.DataFrame(final_test_results)
            self.report.set_table_dataframe(test_results_df)
            self.report.build_table()

        except Exception as e:
            logging.error(f"Error in create_robo_graphs_test_results {e}", exc_info=True)

    def add_bandsteering_bssid_section(self, report):
        # for bssids things in pdf
        report.set_table_title("Band Steering – BSSID Transition Analysis")
        report.build_table_title()

        if not self.bssids:
            return

        # normalize CLI BSSIDs
        cli_bssids = [b.strip().upper() for b in self.bssids]

        for csv_file in self.band_csv_files.values():

            if not os.path.exists(csv_file):
                continue

            df = pd.read_csv(csv_file)

            if df.empty or "bssid" not in df.columns:
                continue

            device_name = df["device_name"].iloc[0]

            # Normalize CSV
            df["bssid"] = df["bssid"].astype(str).str.upper().str.strip()

            # Detect transitions from FULL CSV
            df["prev_bssid"] = df["bssid"].shift()

            transition_mask = (
                (df["bssid"] != df["prev_bssid"]) &
                (df["bssid"] != "NA")
            )

            transition_rows = df[transition_mask]

            # Count only CLI BSSIDs
            bssid_counts = {b: 0 for b in cli_bssids}
            transitions = []

            for _, row in transition_rows.iterrows():
                curr_bssid = row["bssid"]

                if curr_bssid in cli_bssids:
                    bssid_counts[curr_bssid] += 1

                    transitions.append({
                        "BSSID": curr_bssid,
                        "Timestamp": row.get("timestamp", "NA"),
                        "From Coordinate": row.get("from_coordinate", "NA"),
                        "To Coordinate": row.get("to_coordinate", "NA"),
                        "Channel": row.get("channel", "NA")
                    })

            bssid_list = list(bssid_counts.keys())
            count_list = list(bssid_counts.values())

            report.set_graph_title(f"BSSID Change Count – {device_name}")
            report.build_graph_title()

            graph = lf_bar_graph_horizontal(
                _data_set=[count_list],
                _xaxis_name="Transition Count",
                _yaxis_name="BSSID",
                _yaxis_label=bssid_list,
                _yaxis_categories=bssid_list,
                _bar_height=0.25,
                _show_bar_value=True,
                _figsize=(18, max(4, len(bssid_list))),
                _graph_title="BSSID Transitions",
                _graph_image_name=f"{device_name}_bssid_transitions",
                _label=["Transitions"]
            )

            graph_image = graph.build_bar_graph_horizontal()
            report.set_graph_image(graph_image)
            report.move_graph_image()
            report.build_graph()

            report.set_table_title(f"Band Steering Results for {device_name}")
            report.build_table_title()

            if not transitions:
                last_row = df.iloc[-1]

                transitions.append({
                    "BSSID": last_row.get("bssid", "NA"),
                    "Timestamp": last_row.get("timestamp", "NA"),
                    "From Coordinate": last_row.get("from_coordinate", "NA"),
                    "To Coordinate": last_row.get("to_coordinate", "NA"),
                    "Channel": last_row.get("channel", "NA")
                })

            transition_df = pd.DataFrame(transitions)
            report.set_table_dataframe(transition_df)
            report.build_table()

    def clear_http_cx_data(self):
        """Clears endpoint counters for all created HTTP connections."""
        for cx in self.http_profile.created_cx:
            url = "/cli-json/clear_endp_counters"
            payload = {"endp_name": cx}
            self.json_post(url, payload, debug_=self.debug, suppress_related_commands_=True)


def main():
    try:

        help_summary = '''\
        The Candela Web browser test is designed to measure the Access Point performance and stability by browsing multiple websites in real clients like
        android, Linux, windows, and IOS which are connected to the access point. This test allows the user to choose the options like website link, the
        number of times the page has to browse, and the Time taken to browse the page. Along with the performance other measurements made are client
        connection times, Station 4-Way Handshake time, DHCP times, and more. The expected behavior is for the AP to be able to handle several stations
        (within the limitations of the AP specs) and make sure all clients can browse the page.
        '''

        parser = argparse.ArgumentParser(
            prog=__file__,
            formatter_class=argparse.RawTextHelpFormatter,
            description='''\

            Name: lf_interop_real_browser_test.py

            Purpose: To be generic script for LANforge-Interop devices(Real clients) which runs layer4-7 traffic
            For now the test script supports Real Browser test for Androids.

            Pre-requisites: Real devices should be connected to the LANforge MGR and Interop app should be open on the real clients which are connected to Lanforge

            Example: (python3 or ./)lf_interop_real_browser_test.py --mgr 192.168.214.219 --duration 1 --url "https://google.com"

            Example-1 :
            Command Line Interface to run url in the Browser with specified URL and duration:
            python3 lf_interop_real_browser_test.py --mgr 192.168.214.219 --url "https://google.com" --duration 10m --debug --upstream_port 1.1.eth1

                CASE-1:
                If not specified it takes the default url (default url is https://google.com)

            Example-2:
            Command Line Interface to run url in the Browser with specified Resources:
            python3 lf_interop_real_browser_test.py --mgr 192.168.214.219 --url "https://google.com" --duration 10m --device_list 1.10,1.12 --debug --upstream_port 1.1.eth1

            Example-3:
            Command Line Interface to run url in the Browser with specified urls_per_tennm (specify the number of url you want to test in the given duration):
            python3 lf_interop_real_browser_test.py --mgr 192.168.214.219 --url "https://google.com" --duration 10m --device_list 1.10,1.12 --count 10 --debug --upstream_port 1.1.eth1

                CASE-1:
                If not specified it takes the default count value (default count is 1)


            Example-4:
            Command Line Interface to run the Real Browser Test with Device Configuration
            python3 lf_interop_real_browser_test.py --mgr 192.168.204.74 --url "https://google.com" --duration 1m --debug --upstream_port 1.1.eth1
            --ssid NETGEAR_5G_wpa2 --passwd Password@123 --encryp wpa2 --config

            Example-5:
            Command Line Interface to run the Real Browser Test with groups and profiles
            python3 lf_interop_real_browser_test.py --mgr 192.168.204.74 --url "https://google.com" --duration 1m --debug --upstream_port 1.1.eth1
            --file_name grplaptops --group_name group1,group2 --profile_name netgear2g,netgear2g

            Example-6:
            Command Line Interface to run the Real Browser Test with Robo and Device list
            python3 lf_interop_real_browser_test.py --mgr 192.168.207.78 --url "https://google.com" --duration 1m --debug --upstream_port 192.168.200.198
            --coordinates 1 --do_robo --robo_ip 192.168.200.140 --rotations 30 --device_list 1.5,1.11


            SCRIPT CLASSIFICATION: Test

            SCRIPT_CATEGORIES:   Performance,  Functional, Report Generation

            NOTES:
                1. Use './lf_interop_real_browser_test.py --help' to see command line usage and options.
                2. Always specify the duration in minutes (for example: --duration 3 indicates a duration of 3 minutes).
                3. If --device_list are not given after passing the CLI, a list of available devices will be displayed on the terminal.
                4. Enter the resource numbers separated by commas (,) in the resource argument and also enclose in double quotes (e.g. : 1.10,1.12).
                5. For --url, you can specify the URL (e.g., https://google.com).
                6. To run the test by specifying the incremental capacity, enable the --incremental flag.

            STATUS: BETA RELEASE

            VERIFIED_ON:
            Working date - 29/07/2024
            Build version - 5.4.8
            kernel version - 6.2.16+

            License: Free to distribute and modify. LANforge systems must be licensed.
            Copyright 2023 Candela Technologies Inc.

            ''')

        optional = parser.add_argument_group('Optional arguments to run lf_interop_real_browser_test.py')
        # Define robo specific arguments group
        robo = parser.add_argument_group('robo arguments')
        parser.add_argument("--host", "--mgr", required=True, help='specify the GUI to connect to, assumes port '
                            '8080')
        parser.add_argument("--ssid", default=None, help='specify ssid on which the test will be running')
        parser.add_argument("--passwd", default=None, help='specify encryption password  on which the test will '
                            'be running')
        parser.add_argument("--encryp", default=None, help='specify the encryption type  on which the test will be '
                            'running eg :open|psk|psk2|sae|psk2jsae')
        parser.add_argument("--url", default="https://google.com", help='specify the url you want to test on')
        parser.add_argument("--max_speed", type=int, default=0, help='specify the max speed you want in bytes')
        parser.add_argument("--count", type=int, default=1, help='specify the number of url you want to calculate time to reach'
                            )
        parser.add_argument('--duration', type=str, help='time to run traffic')
        optional.add_argument('--test_name', help='Specify test name to store the runtime csv results', default=None)
        optional.add_argument('--windows_dir', default=WINDOWS_REAL_BROWSER_DIR,
                              help='Real Browser application directory on Windows clients')
        optional.add_argument('--linux_dir', default=LINUX_REAL_BROWSER_DIR,
                              help='Real Browser application directory on Linux clients')
        optional.add_argument('--mac_dir', default=MACOS_REAL_BROWSER_DIR,
                              help='Real Browser application directory on macOS clients')
        parser.add_argument('--dowebgui', help="If true will execute script for webgui", default=False, type=bool)
        parser.add_argument('--result_dir', help="Specify the result dir to store the runtime logs <Do not use in CLI, --used by webui>", default='')

        parser.add_argument("--lf_logger_config_json", help="[log configuration] --lf_logger_config_json <json file> , json configuration of logger")
        parser.add_argument("--log_level", help="[log configuration] --log_level  debug info warning error critical")
        parser.add_argument("--debug", help="[log configuration] --debug store_true , used by lanforge client ", action='store_true')

        parser.add_argument('--device_list', type=str, help='provide resource_ids of android devices. for instance: "10,12,14"')
        parser.add_argument('--webgui_incremental', '--incremental_capacity', help="Specify the incremental values <1,2,3..>", dest='webgui_incremental', type=str)
        parser.add_argument('--incremental', help="to add incremental capacity to run the test", action='store_true')
        optional.add_argument('--no_laptops', help="run the test without laptop devices", action='store_false')
        parser.add_argument('--no_postcleanup', help="Do not Cleanup the cross connections after test is stopped", action='store_true')
        parser.add_argument('--no_precleanup', help="Do not Cleanup the cross connections before test is started", action='store_true')
        parser.add_argument('--file_name', type=str, help='specify the file name')
        parser.add_argument('--group_name', type=str, help='specify the group name')
        parser.add_argument('--profile_name', type=str, help='specify the profile name')

        parser.add_argument("--eap_method", type=str, default='DEFAULT', help="Specify the EAP method for authentication.")
        parser.add_argument("--eap_identity", type=str, default='DEFAULT', help="Specify the EAP identity for authentication.")
        parser.add_argument("--ieee80211", action="store_true", help='Enables IEEE 802.11 support.')
        parser.add_argument("--ieee80211u", action="store_true", help='Enables IEEE 802.11u (Hotspot 2.0) support.')
        parser.add_argument("--ieee80211w", type=int, default=1, help='Enables IEEE 802.11w (Management Frame Protection) support.')
        parser.add_argument("--enable_pkc", action="store_true", help='Enables pkc support.')
        parser.add_argument("--bss_transition", action="store_true", help='Enables BSS transition support.')
        parser.add_argument("--power_save", action="store_true", help='Enables power-saving features.')
        parser.add_argument("--disable_ofdma", action="store_true", help='Disables OFDMA support.')
        parser.add_argument("--roam_ft_ds", action="store_true", help='Enables fast BSS transition (FT) support')
        parser.add_argument("--key_management", type=str, default='DEFAULT', help='Specify the key management method (e.g., WPA-PSK, WPA-EAP)')
        parser.add_argument("--pairwise", type=str, default='NA', help="Specify the pairwise cipher")
        parser.add_argument("--private_key", type=str, default='NA', help='Specify EAP private key certificate file.')
        parser.add_argument("--ca_cert", type=str, default='NA', help='Specify the CA certificate file name')
        parser.add_argument("--client_cert", type=str, default='NA', help='Specify the client certificate file name')
        parser.add_argument("--pk_passwd", type=str, default='NA', help='Specify the password for the private key')
        parser.add_argument("--pac_file", type=str, default='NA', help='Specify the pac file name')
        parser.add_argument("--upstream_port", type=str, default='NA', help='Specify the Upstream Port', required=True)
        parser.add_argument('--help_summary', help='Show summary of what this script does', default=None)
        parser.add_argument("--expected_passfail_value", help="Specify the expected urlcount value for pass/fail")
        parser.add_argument("--device_csv_name", type=str, help="Specify the device csv name for pass/fail", default=None)
        parser.add_argument("--wait_time", type=int, help="Specify the time for configuration", default=60)
        parser.add_argument('--config', action='store_true', help='specify this flag whether to config devices or not')
        # IOT ARGS
        parser.add_argument('--iot_test', help="If true will execute script for iot", action='store_true')
        optional.add_argument('--iot_ip', default='127.0.0.1', help='IP of the server')

        optional.add_argument('--iot_port', default='8000', help='Port of the server')
        optional.add_argument('--iot_iterations', type=int, default=1, help='Iterations to run the test')

        optional.add_argument('--iot_delay', type=int, default=5, help='Delay in seconds between iterations (min. 5 seconds)')

        optional.add_argument('--iot_device_list', type=str, default='', help='Entity IDs of the devices to include in testing (comma separated)')

        optional.add_argument('--iot_testname', type=str, default='', help='Testname for reporting')

        optional.add_argument('--iot_increment', type=str, default='', help='Comma-separated list of device counts to incrementally test (e.g., "1,3,5")')

        # ROBO ARGS
        robo.add_argument('--duration_to_skip', help='Robot wait duration in seconds at obstacle', default="1")
        robo.add_argument('--robo_ip', type=str, help='Specify the robo ip')
        robo.add_argument(
            '--coordinates',
            help="Comma-separated list of coordinate point names (e.g. 1,2,3), each mapping to x and y values"
        )

        robo.add_argument(
            '--rotations',
            help="Comma-separated list of rotation angles (in degrees) to apply at respective points"
        )
        robo.add_argument(
            '--do_robo',
            help="Specify this flag to perform the test with robo", action='store_true'
        )
        robo.add_argument(
            "--do_bandsteering",
            action="store_true",
            help="Enable continuous robo band-steering test"
        )
        robo.add_argument(
            '--measurement_mode',
            choices=['per_point', 'continuous'],
            default='per_point',
            help="Robot measurement mode: 'per_point' runs the test at each point (and angle), "
                 "'continuous' keeps the test running while the robot moves through the points --cycles times "
                 "(--duration and --rotations are not used)"
        )
        robo.add_argument(
            "--cycles",
            type=int,
            default=1,
            help="Number of times the robot goes through the points in a continuous or band-steering run"
        )
        robo.add_argument(
            '--bssids',
            type=str,
            default='',
            help='bssid values'
        )

        args = parser.parse_args()
        if args.help_summary:
            print(help_summary)
            exit(0)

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

        iot_summary = None

        # Initialize an instance of RealBrowserTest with various parameters
        obj = RealBrowserTest(host=args.host,
                              ssid=args.ssid,
                              passwd=args.passwd,
                              encryp=args.encryp,
                              suporrted_release=["7.0", "10", "11", "12"],
                              max_speed=args.max_speed,
                              url=args.url, count=args.count,
                              duration=args.duration,
                              resource_ids=args.device_list,
                              dowebgui=args.dowebgui,
                              result_dir=args.result_dir,
                              test_name=args.test_name,
                              incremental=args.incremental,
                              no_postcleanup=args.no_postcleanup,
                              no_precleanup=args.no_precleanup,
                              file_name=args.file_name,
                              group_name=args.group_name,
                              profile_name=args.profile_name,
                              eap_method=args.eap_method,
                              eap_identity=args.eap_identity,
                              ieee80211=args.ieee80211,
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
                              upstream_port=args.upstream_port,
                              expected_passfail_value=args.expected_passfail_value,
                              device_csv_name=args.device_csv_name,
                              wait_time=args.wait_time,
                              config=args.config,
                              selected_groups=args.group_name,
                              selected_profiles=args.profile_name,
                              robo_ip=args.robo_ip,
                              coordinates_list=args.coordinates,
                              angles_list=args.rotations,
                              do_robo=args.do_robo,
                              do_bandsteering=args.do_bandsteering,
                              measurement_mode=args.measurement_mode,
                              cycles=args.cycles,
                              bssids=args.bssids,
                              rotations_enabled=rotations_enabled,
                              duration_to_skip=args.duration_to_skip,
                              windows_dir=args.windows_dir,
                              linux_dir=args.linux_dir,
                              mac_dir=args.mac_dir
                              )
        obj.change_port_to_ip()
        obj.validate_and_process_args()
        obj.config_obj = DeviceConfig.DeviceConfig(lanforge_ip=obj.host, file_name=obj.file_name, wait_time=obj.wait_time)
        if not obj.expected_passfail_value and obj.device_csv_name is None:
            obj.config_obj.device_csv_file(csv_name="device.csv")
        obj.run_flask_server()
        if args.iot_test:
            start_iot_thread(args)
        if obj.group_name and obj.profile_name and obj.file_name:
            available_resources = obj.process_group_profiles()
        else:
            # --- Build configuration dictionary for WiFi parameters ---
            config_dict = {
                'ssid': args.ssid,
                'passwd': args.passwd,
                'enc': args.encryp,
                'eap_method': args.eap_method,
                'eap_identity': args.eap_identity,
                'ieee80211': args.ieee80211,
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
                'server_ip': obj.upstream_port,
            }
            available_resources = obj.process_resources(config_dict)
        if len(available_resources) != 0:
            available_resources = obj.filter_ios_devices(available_resources)
        if len(available_resources) == 0:
            logging.error("No devices available to run the test. Exiting...")
            exit(1)

        # --- Print available resources ---
        logging.info("Devices available: {}".format(available_resources))
        if obj.expected_passfail_value or obj.device_csv_name:
            obj.update_passfail_value(available_resources)
        # --- Handle incremental values ---
        obj.handle_incremental(args, obj, available_resources, available_resources)
        obj.handle_duration()
        obj.run_test(available_resources)
        if args.iot_test and args.iot_testname:
            base = os.path.join("results", args.iot_testname)
            p = os.path.join(base, "iot_summary.json")
            if os.path.exists(p):
                with open(p) as f:
                    iot_summary = json.load(f)

    except Exception as e:
        logging.error("Error occured", e)
        tb_str = traceback.format_exc()  # capture traceback as string
        logger.error("An exception occurred:\n%s", tb_str)
    finally:
        if '--help' not in sys.argv and '-h' not in sys.argv:
            obj.stop()
            # test force-deleted on the WebGUI: there is no results folder to write the report to, but still clean up
            if args.dowebgui and obj.result_dir and not os.path.isdir(obj.result_dir):
                logging.warning("Results folder %s is gone (test deleted on the WebGUI); skipping the report", obj.result_dir)
            elif args.do_robo and obj.is_continuous_run:
                if args.dowebgui:
                    obj.stop_webui_test()
                obj.create_report(iot_summary=iot_summary)
            elif args.do_robo:
                if args.dowebgui:
                    obj.stop_webui_test()
                obj.create_robo_report()
            else:
                obj.create_report(iot_summary=iot_summary)

            if not args.no_postcleanup:
                obj.postcleanup()


if __name__ == '__main__':
    main()
