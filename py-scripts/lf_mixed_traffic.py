#!/usr/bin/env python3
"""
NAME: lf_mixed_traffic.py

PURPOSE:
        Mixed traffic test is designed to measure the access point performance and stability by running multiple traffic
        on both virtual & real clients like Android, Linux, Windows, and IOS connected to the access point.
        This test allows the user to choose multiple types of traffic like client ping test, qos test, ftp test, http test,
        multicast test multicast test and run tests both serially and simultaneously.

        Use --port_reset to run a Port Reset test in its own process, in parallel with the selected tests
        (regardless of whether those tests run serially or via --parallel). When run via --parallel, Port
        Reset waits until every selected test has signaled that its CXs are up (plus an additional
        duration_min wait) before starting, so it overlaps steady-state traffic rather than connection setup.
        Tune it with --pr_duration/--duration_min/--duration_max/--batch_size and pull the generated report
        with --pull_report.

EXAMPLE:

        # CLI for Mixed Traffic Test: Run with Real Clients without connecting to a specified SSID

            python3 lf_mixed_traffic.py --mgr 192.168.212.100 --tests 1 2 3 4 5 --target 10.0.0.10 --ping_interval 5 --upstream_port 1.1.eth1
            --side_b_min_bps 3000000 --side_a_min 1000000 --side_b_min 1000000 --traffic_type lf_tcp --tos "VI"
            --ftp_file_sizes 10MB --http_file_size 5MB --direction Download --mc_tos "BE" --real --qos_serial --mixed_traffic_loop 1
            --ping_test_duration 1m --qos_test_duration 30s --ftp_test_duration 30s --http_test_duration 30s --multicast_test_duration 30s
            --pre_cleanup --use_default_config

        # CLI for Mixed Traffic Test: Run with Real Clients with parallel execution of tests

            python3 lf_mixed_traffic.py --mgr 192.168.212.100
            --twog_ssid NETGEAR-2G --twog_passwd Password@123 --twog_security wpa2 --twog_radio wiphy0 --twog_num_stations 5
            --fiveg_ssid NETGEAR-5G --fiveg_passwd Password@123 --fiveg_security wpa2 --fiveg_radio wiphy1 --fiveg_num_stations 5
            --band 2.4G,5G --tests 1 2 3 4 5 --target 10.0.0.10 --ping_interval 5 --upstream_port 1.1.eth1
            --side_b_min_bps 3000000 --side_a_min 1000000 --side_b_min 1000000 --traffic_type lf_tcp --tos "VI"
            --ftp_file_sizes 10MB --http_file_size 5MB --direction Download --mc_tos "BE" --real --mixed_traffic_loop 1
            --ping_test_duration 1m --qos_test_duration 30s --ftp_test_duration 30s --http_test_duration 30s --multicast_test_duration 30s
            --pre_cleanup --parallel --test_duration 1m

        # CLI for Mixed Traffic Test: Run with Real Clients on 2.4GHz & 5GHz Bands, Single Iteration per Band.

            python3 lf_mixed_traffic.py --mgr 192.168.212.100
            --twog_ssid NETGEAR-2G --twog_passwd Password@123 --twog_security wpa2 --twog_radio wiphy0 --twog_num_stations 5
            --fiveg_ssid NETGEAR-5G --fiveg_passwd Password@123 --fiveg_security wpa2 --fiveg_radio wiphy1 --fiveg_num_stations 5
            --band 2.4G,5G --tests 1 2 3 4 5 --target 10.0.0.10 --ping_interval 5 --upstream_port 1.1.eth1
            --side_b_min_bps 3000000 --side_a_min 1000000 --side_b_min 1000000 --traffic_type lf_tcp --tos "VI"
            --ftp_file_sizes 10MB --http_file_size 5MB --direction Download --mc_tos "BE" --real --qos_serial --mixed_traffic_loop 1
            --ping_test_duration 1m --qos_test_duration 30s --ftp_test_duration 30s --http_test_duration 30s --multicast_test_duration 30s
            --pre_cleanup

        # CLI for Mixed Traffic Test: Run on 2.4GHz & 5GHz Bands Simultaneously with Real Clients in a Single Iteration.

            python3 lf_mixed_traffic.py --mgr 192.168.212.100
            --twog_ssid NETGEAR-2G --twog_passwd Password@123 --twog_security wpa2 --twog_radio wiphy0 --twog_num_stations 5
            --fiveg_ssid NETGEAR-5G --fiveg_passwd Password@123 --fiveg_security wpa2 --fiveg_radio wiphy1 --fiveg_num_stations 5
            --band 2.4G,5G --tests 1 2 3 4 5 --target 10.0.0.10 --ping_interval 5 --upstream_port 1.1.eth1
            --side_b_min_bps 3000000 --side_a_min 1000000 --side_b_min 1000000 --traffic_type lf_tcp --tos "VI"
            --ftp_file_sizes 10MB --http_file_size 5MB --direction Download --mc_tos "BE" --real --qos_serial --mixed_traffic_loop 1
            --ping_test_duration 1m --qos_test_duration 30s --ftp_test_duration 30s --http_test_duration 30s --multicast_test_duration 30s
            --all_bands --pre_cleanup

        # CLI for Mixed Traffic Test: Run with Virtual Clients on 2.4GHz & 5GHz Bands, Single Iteration per Band.

            python3 lf_mixed_traffic.py --mgr 192.168.212.100
            --twog_ssid NETGEAR-2G --twog_passwd Password@123 --twog_security wpa2 --twog_radio wiphy0 --twog_num_stations 5
            --fiveg_ssid NETGEAR-5G --fiveg_passwd Password@123 --fiveg_security wpa2 --fiveg_radio wiphy1 --fiveg_num_stations 5
            --band 2.4G,5G --tests 1 2 3 4 5 --target 10.0.0.10 --ping_interval 5 --upstream_port 1.1.eth1
            --side_b_min_bps 3000000 --side_a_min 1000000 --side_b_min 1000000 --traffic_type lf_tcp --tos "VI"
            --ftp_file_sizes 10MB --http_file_size 5MB --direction Download --mc_tos "BE" --virtual --qos_serial --mixed_traffic_loop 1
            --ping_test_duration 1m --qos_test_duration 30s --ftp_test_duration 30s --http_test_duration 30s --multicast_test_duration 30s
            --pre_cleanup

        # CLI for Mixed Traffic Test: Run on 2.4GHz & 5GHz Bands Simultaneously with Virtual Clients in a Single Iteration.

            python3 lf_mixed_traffic.py --mgr 192.168.212.100
            --twog_ssid NETGEAR-2G --twog_passwd Password@123 --twog_security wpa2 --twog_radio wiphy0 --twog_num_stations 5
            --fiveg_ssid NETGEAR-5G --fiveg_passwd Password@123 --fiveg_security wpa2 --fiveg_radio wiphy1 --fiveg_num_stations 5
            --band 2.4G,5G --tests 1 2 3 4 5 --target 10.0.0.10 --ping_interval 5 --upstream_port 1.1.eth1
            --side_b_min_bps 3000000 --side_a_min 1000000 --side_b_min 1000000 --traffic_type lf_tcp --tos "VI"
            --ftp_file_sizes 10MB --http_file_size 5MB --direction Download --mc_tos "BE" --virtual --qos_serial --mixed_traffic_loop 1
            --ping_test_duration 1m --qos_test_duration 30s --ftp_test_duration 30s --http_test_duration 30s --multicast_test_duration 30s
            --all_bands --pre_cleanup

        # Command Line Interface to run the Test along with IOT without device list (Series)

             python3 lf_mixed_traffic.py --mgr 192.168.207.78 --upstream_port eth1  --test_name mixedtraffic --mixed_traffic_loop 1
             --real --use_default_config --pre_cleanup --target www.google.com --ping_interval 5 --ping_test_duration 1m --side_a_min 0
             --side_b_min 10000000 --traffic_type lf_tcp --tos VO,VI,BE,BK --qos_test_duration 1m --tests 1 2 --iot_test --iot_ip 127.0.0.1
             --iot_port 8000 --iot_iterations 1 --iot_delay 5 --iot_testname "mixedtraffic_iot"

        # Command Line Interface to run the Test along with IOT with device list (Parallel)

            python3 lf_mixed_traffic.py --mgr 192.168.207.78 --upstream_port eth1 --device_list 1.20 --test_name mixedtraffics --mixed_traffic_loop 1
            --real --use_default_config --pre_cleanup --parallel --test_duration 1m --target www.google.com --ping_interval 5 --side_a_min 0
            --side_b_min 10000000 --traffic_type lf_tcp --tos VO,VI,BE,BK --ftp_file_sizes 5MB --direction Download --tests 1 2 3
            --iot_test --iot_ip 127.0.0.1 --iot_port 8000 --iot_iterations 1 --iot_delay 5 --iot_device_list "switch.smart_plug_1_socket_1"
            --iot_testname "mixedtraffics_iot_parallel"

        # CLI for Mixed Traffic Test: Build the stations from a Chamber View scenario

            python3 lf_mixed_traffic.py --mgr 192.168.212.100 --scenario <scenario_name> --virtual
            --tests 1 2 3 4 5 --target 10.0.0.10 --ping_interval 5 --upstream_port 1.1.eth1
            --side_b_min_bps 3000000 --side_a_min 1000000 --side_b_min 1000000 --traffic_type lf_tcp --tos "VI"
            --ftp_file_sizes 10MB --http_file_size 5MB --direction Download --mc_tos "BE"
            --test_duration 1m --pre_cleanup

        # CLI for Mixed Traffic Test: Chamber View scenario using WPA3 SAE (AES/CCMP) station security

            python3 lf_mixed_traffic.py --mgr 192.168.212.100 --scenario <scenario_name> --security_config wpa3_aes_sae
            --tests 1 2 3 4 5 --target 10.0.0.10 --ping_interval 5 --upstream_port 1.1.eth1 --virtual --test_duration 1m --pre_cleanup

        # CLI for Mixed Traffic Test: Chamber View scenario using WPA3 SAE-EXT-KEY (GCMP-256) station security

            python3 lf_mixed_traffic.py --mgr 192.168.212.100 --scenario <scenario_name> --security_config wpa3_gcmp_sae
            --tests 1 2 3 4 5 --target 10.0.0.10 --ping_interval 5 --upstream_port 1.1.eth1 --virtual --test_duration 1m --pre_cleanup

        # CLI for Mixed Traffic Test: Chamber View scenario using 802.1x / EAP station security

            python3 lf_mixed_traffic.py --mgr 192.168.212.100 --scenario <scenario_name> --security_config 1x
            --eap_method EAP-PEAP --eap_identity user --eap_password pass --key_mgmt WPA-EAP
            --tests 1 2 3 4 5 --target 10.0.0.10 --ping_interval 5 --upstream_port 1.1.eth1 --virtual --test_duration 1m --pre_cleanup

        # CLI for Mixed Traffic Test: Chamber View scenario with Port Reset running in parallel

            python3 lf_mixed_traffic.py --mgr 192.168.204.71 --scenario <scenario_name> --virtual --parallel
            --tests 1 2 3 4 5 --target 127.0.0.1 --ping_interval 1 --upstream_port 1.1.eth2
            --side_b_min_bps 10000000 --side_a_min 0 --side_b_min 100000000 --traffic_type lf_tcp --tos "VO"
            --ftp_file_sizes 5MB --http_file_size 5MB --direction Download --mc_tos "BK" --test_duration 2m
            --port_reset --pr_duration 130s --duration_min 30s --duration_max 30s --pull_report

        # CLI for Mixed Traffic Test: Chamber View scenario with all tests running in parallel

            python3 lf_mixed_traffic.py --mgr 192.168.204.71 --scenario <scenario_name> --virtual --parallel
            --tests 1 2 3 4 5 --target 127.0.0.1 --ping_interval 1 --upstream_port 1.1.eth2
            --side_b_min_bps 10000000 --side_a_min 0 --side_b_min 100000000 --traffic_type lf_tcp --tos "VO"
            --ftp_file_sizes 5MB --http_file_size 5MB --direction Download --mc_tos "BK"
            --test_duration 2m --pre_cleanup


SCRIPT_CLASSIFICATION:  Multiples Tests, Creation, Report Generation (Both individual & Overall)

SCRIPT_CATEGORIES:  Performance, Functional

NOTES:
        The primary goal of the script is to execute a series of tests and group their individual test reports into a unified report.

STATUS: Functional

VERIFIED_ON: 02-May-2024
             GUI Version:  5.4.8
             Build Date :  Sun Apr 21 01:42:42 PM PDT 2024
             Kernel Version: 6.2.16+

LICENSE:
          Free to distribute and modify. LANforge systems must be licensed.
          Copyright (C) 2020-2026 Candela Technologies Inc

INCLUDE_IN_README: False
"""
import argparse
import asyncio
import http.client
import importlib
import json
import logging
import platform
import sys
import os
import requests
import time
import datetime
import pandas as pd
from multiprocessing import Process, Pipe, Event
import shutil
import threading
from collections import OrderedDict


# import traceback

if sys.version_info[0] != 3:
    print("This script requires Python3")
    exit(0)

sys.path.append(os.path.join(os.path.abspath(__file__ + "../../../")))
realm = importlib.import_module("py-json.realm")
LFCliBase = realm.LFCliBase
Realm = realm.Realm
lf_kpi_csv = importlib.import_module("py-scripts.lf_kpi_csv")
lf_graph = importlib.import_module("py-scripts.lf_graph")
lf_report_pdf = importlib.import_module("py-scripts.lf_report")
lf_cleanup = importlib.import_module("py-scripts.lf_cleanup")
LFUtils = importlib.import_module("py-json.LANforge.LFUtils")
lf_logger_config = importlib.import_module("py-scripts.lf_logger_config")
lf_base_interop_profile = importlib.import_module("py-scripts.lf_base_interop_profile")
cv_test_manager = importlib.import_module("py-json.cv_test_manager")
lf_port_reset_test = importlib.import_module("py-scripts.lf_port_reset_test")
add_sta = importlib.import_module("py-json.LANforge.add_sta")

# importing scripts
ping_test = importlib.import_module("py-scripts.lf_interop_ping")
qos_test = importlib.import_module("py-scripts.lf_interop_qos")
qos_test_virtual = importlib.import_module("py-scripts.throughput_qos")
ftp_test = importlib.import_module("py-scripts.lf_ftp")
http_test = importlib.import_module("py-scripts.lf_webpage")
multicast_test = importlib.import_module("py-scripts.test_l3")

logger = logging.getLogger(__name__)

iot_scripts_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../local/interop-webGUI/IoT/scripts/"))
if os.path.exists(iot_scripts_path):
    sys.path.insert(0, iot_scripts_path)
    from test_automation import Automation  # noqa: E402


def convert_duration_to_ms(value):
    """Convert a duration (ms number, or a 10s/5m/1h string) into milliseconds."""
    duration_suffixes = {'s': 1000, 'S': 1000, 'm': 60000, 'M': 60000, 'h': 3600000, 'H': 3600000}
    value = str(value)
    if value.endswith(tuple(duration_suffixes.keys())):
        return int(value[:-1]) * duration_suffixes[value[-1]]
    return int(value)


def add_ports_in_port_reset_args(sta_list, port_reset_args):
    for idx in range(len(sta_list)):
        port_reset_args["sel_port-{}".format(idx + 1)] = sta_list[idx]
    return port_reset_args


class Mixed_Traffic(Realm):
    def __init__(self,
                 host="",
                 port=8080,
                 lf_username="",
                 lf_password="",
                 real_client=False,
                 virtual_client=True,
                 selected_test_list="",
                 server_ip="",
                 ssid="",
                 passwd="",
                 security="",

                 twog_ssid="",
                 fiveg_ssid="",
                 sixg_ssid="",
                 twog_password="",
                 fiveg_password="",
                 sixg_password="",
                 twog_security="",
                 fiveg_security="",
                 sixg_security="",

                 twog_radio='',
                 fiveg_radio='',
                 sixg_radio='',

                 twog_mode='',
                 fiveg_mode='',
                 sixg_mode='',

                 twog_num_stations='',
                 fiveg_num_stations='',
                 sixg_num_stations='',

                 twog_start_id='',
                 fiveg_start_id='',
                 sixg_start_id='',

                 selected_bands="",

                 band="",
                 mode="",
                 # radio="",
                 number_template="0000",
                 # sta_list="",
                 num_stations=0,
                 upstream_port="",
                 qos_tos_list="",
                 dut_model="",
                 dut_firmware="",
                 test_duration="",
                 ping_test_duration="",
                 qos_test_duration="",
                 ftp_test_duration="",
                 http_test_duration="",
                 multicast_test_duration="",
                 qos_serial=False,
                 path='',
                 configure=True,
                 parallel=False,
                 pull_report=False,
                 port_reset=False,
                 target='192.168.1.3',
                 multicast_endp_types=None,
                 multicast_tos=None,


                 #  for webui
                 dowebgui=False,
                 result_dir=None,
                 test_name=None,
                 device_list=None,
                 get_live_view: bool = False,
                 total_floors: int = 0,
                 cv_scenario=None,
                 debug=False):
        super().__init__(lfclient_host=host,
                         lfclient_port=port)

        self.report_path = None
        self.lf_report_mt = None
        self.test_duration1 = None
        self.station_lists = []
        self.wifi_mode_list = []
        self.ssid_security_list = []
        self.ssid_password_list = []
        self.ssid_list = []
        self.num_sta_per_radio_list = []
        self.radio_name_list = []
        self.mc_tos = None
        self.endp_types = None
        self.dataset2 = None
        self.dataset = None
        self.lis = []
        self.data = {}
        self.ping_test_obj = None
        self.ftp_test_obj = None
        self.http_obj = None
        self.multicast_test_obj = None
        self.port_reset_test_obj = None
        self.port_reset_test_status = None
        self.interval = ""
        self.target = ""
        self.eid_list = []
        self.windows_eids = []
        self.windows_ports = []
        self.hw_list = []
        self.windows_list = []
        self.linux_list = []
        self.mac_list = []
        self.android_list = []
        self.user_query = []
        # self.available_device_list = []
        self.res = None
        self.load = None
        self.data_set = None
        self.debug = debug
        self.host = host
        self.port = port
        self.lf_username = lf_username
        self.lf_password = lf_password
        self.real = real_client
        self.virtual = virtual_client
        self.tests = selected_test_list
        self.ssid = ssid
        self.passwd = passwd
        self.security = security

        self.configure = configure

        self.server_ip = server_ip
        self.ssid_2g = twog_ssid
        self.ssid_5g = fiveg_ssid
        self.ssid_6g = sixg_ssid

        self.passwd_2g = twog_password
        self.passwd_5g = fiveg_password
        self.passwd_6g = sixg_password

        self.security_2g = twog_security
        self.security_5g = fiveg_security
        self.security_6g = sixg_security

        self.radio_2g = twog_radio
        self.radio_5g = fiveg_radio
        self.radio_6g = sixg_radio

        self.mode_2g = twog_mode
        self.mode_5g = fiveg_mode
        self.mode_6g = sixg_mode

        self.num_stations_2g = twog_num_stations
        self.num_stations_5g = fiveg_num_stations
        self.num_stations_6g = sixg_num_stations

        self.start_id_2g = twog_start_id
        self.start_id_5g = fiveg_start_id
        self.start_id_6g = sixg_start_id

        self.selected_bands = selected_bands

        self.band = ''
        # Chamber View scenario name; None means normal CLI station creation
        self.cv_scenario = cv_scenario
        # Filled by station_info() once a scenario is built
        self.sta_info = {
            'station_list': [],
            'radio_list': [],
            'ssid_list': [],
            'key_list': [],
            'security_list': [],
            'band_list': '-',
        }
        self.mode = mode
        # self.radio = radio
        self.number_template = number_template
        self.station_list = []
        self.num_staions = num_stations
        self.upstream_port = upstream_port
        self.dut_model = dut_model
        self.dut_firmware = dut_firmware
        self.test_duration = test_duration
        self.ping_test_duration = ping_test_duration
        self.qos_test_duration = qos_test_duration
        self.ftp_test_duration = ftp_test_duration
        self.http_test_duration = http_test_duration
        self.multicast_test_duration = multicast_test_duration
        self.path = path
        self.station_profile = self.new_station_profile()
        self.generic_endps_profile = self.new_generic_endp_profile()
        self.station_profile.lfclient_url = self.lfclient_url
        self.station_profile.ssid = self.ssid
        self.station_profile.ssid_pass = self.passwd,
        self.station_profile.security = self.security
        self.station_profile.number_template_ = self.number_template
        self.station_profile.mode = self.mode

        # parallel test script status
        self.ping_test_status = False
        self.qos_test_status = False
        self.ftp_test_status = False
        self.http_test_status = False
        self.multicast_test_status = False

        self.qos_tos_list = qos_tos_list.split(',')
        self.qos_serial_run = qos_serial

        self.parallel = parallel
        self.pull_report = pull_report
        self.port_reset = port_reset
        self.port_reset_args = None

        self.target = target
        self.multicast_endp_types = multicast_endp_types
        self.multicast_tos = multicast_tos
        # for webui
        self.dowebgui = dowebgui
        self.device_list = device_list
        self.result_dir = result_dir
        self.test_name = test_name
        self.api_url = 'http://{}:{}'.format(self.host, self.port)
        self.ftp_device = []
        self.http_dev = []
        self.http_mac = []
        self.rx_rate = []
        self.get_live_view = get_live_view
        self.total_floors = total_floors
        if self.dowebgui:
            self.stopped = False
            self.ping_execution = False
            self.qos_execution = False
            self.ftp_execution = False
            self.http_execution = False
            self.mc_execution = False
        # Base Profile obj
        self.base_interop_profile = lf_base_interop_profile.RealDevice(manager_ip=self.host,
                                                                       server_ip=self.server_ip,
                                                                       ssid_2g=self.ssid_2g,
                                                                       passwd_2g=self.passwd_2g,
                                                                       encryption_2g=self.security_2g,
                                                                       ssid_5g=self.ssid_5g,
                                                                       passwd_5g=self.passwd_5g,
                                                                       encryption_5g=self.security_5g,
                                                                       ssid_6g=self.ssid_6g,
                                                                       passwd_6g=self.passwd_6g,
                                                                       encryption_6g=self.security_6g,
                                                                       selected_bands=self.selected_bands)
        # LF Cleanup obj
        self.cleanup = lf_cleanup.lf_clean(host=self.host, port=self.port, resource='all')
        # sorting out the test duration for each test
        duration_suffixes = {'s': 1, 'S': 1, 'm': 60, 'M': 60, 'h': 3600, 'H': 3600}
        if self.parallel:
            if self.test_duration.endswith(tuple(duration_suffixes.keys())):
                self.test_duration_suffix = self.test_duration[-1]
                multiplier = duration_suffixes[self.test_duration_suffix]
                self.test_duration = int(self.test_duration[:-1]) * multiplier
            else:
                self.test_duration = int(self.test_duration)

            self.total_all_test_duration = self.test_duration
            self.time_formate = self.format_duration_hms(self.total_all_test_duration)
        else:
            if self.test_duration:
                if self.test_duration.endswith(tuple(duration_suffixes.keys())):
                    self.test_duration_suffix = self.test_duration[-1]
                    multiplier = duration_suffixes[self.test_duration_suffix]
                    self.test_duration = int(self.test_duration[:-1]) * multiplier
                else:
                    self.test_duration = int(self.test_duration)
                # Setting overall time formatting for report
                if self.qos_serial_run:
                    self.total_all_test_duration = int(self.test_duration * (len(self.tests) - 1 + len(self.qos_tos_list)))
                else:
                    self.total_all_test_duration = int(self.test_duration * len(self.tests))
                self.time_formate = self.format_duration_hms(self.total_all_test_duration)
            elif self.ping_test_duration or self.qos_test_duration or self.ftp_test_duration or self.http_test_duration or self.multicast_test_duration:
                if self.ping_test_duration.endswith(tuple(duration_suffixes.keys())) or self.qos_test_duration.endswith(
                        tuple(duration_suffixes.keys())) or self.ftp_test_duration.endswith(
                        tuple(duration_suffixes.keys())) or self.http_test_duration.endswith(
                        tuple(duration_suffixes.keys())) or self.multicast_test_duration.endswith(
                        tuple(duration_suffixes.keys())):
                    # ping test duration
                    self.ping_test_duration_suffix = self.ping_test_duration[-1]
                    multiplier = duration_suffixes[self.ping_test_duration_suffix]
                    self.ping_test_duration = int(self.ping_test_duration[:-1]) * multiplier
                    # qos test duration
                    self.qos_test_duration_suffix = self.qos_test_duration[-1]
                    multiplier = duration_suffixes[self.qos_test_duration_suffix]
                    self.qos_test_duration = int(self.qos_test_duration[:-1]) * multiplier
                    # ftp test duration
                    self.ftp_test_duration_suffix = self.ftp_test_duration[-1]
                    multiplier = duration_suffixes[self.ftp_test_duration_suffix]
                    self.ftp_test_duration = int(self.ftp_test_duration[:-1]) * multiplier
                    # http test duration
                    self.http_test_duration_suffix = self.http_test_duration[-1]
                    multiplier = duration_suffixes[self.http_test_duration_suffix]
                    self.http_test_duration = int(self.http_test_duration[:-1]) * multiplier
                    # multicast test duration
                    self.multicast_test_duration_suffix = self.multicast_test_duration[-1]
                    multiplier = duration_suffixes[self.multicast_test_duration_suffix]
                    self.multicast_test_duration = int(self.multicast_test_duration[:-1]) * multiplier
                else:
                    logger.error("Mixed traffic run requires a duration for at least one test scenario")
                duration_by_test = {
                    '1': self.ping_test_duration,
                    '2': self.qos_test_duration * len(self.qos_tos_list) if self.qos_serial_run else self.qos_test_duration,
                    '3': self.ftp_test_duration,
                    '4': self.http_test_duration,
                    '5': self.multicast_test_duration,
                }
                self.total_all_test_duration = int(sum(duration_by_test[test_option] for test_option in self.tests))
                self.time_formate = self.format_duration_hms(self.total_all_test_duration)

    def report_obj(self, band, path):
        if band is None:
            band = 'all'
        self.lf_report_mt = lf_report_pdf.lf_report(_output_pdf=f"mixed_traffic_test_{band}.pdf",
                                                    _output_html=f"mixed_traffic_test_{band}.html",
                                                    _path=path,
                                                    _results_dir_name=f"Mixed_Traffic_Test_Report_{band}")
        self.report_path = self.lf_report_mt.get_path_date_time()

    def pre_cleanup(self):  # cleaning pre-existing stations and cross connections
        if not self.real:
            self.cleanup.sta_clean()
        generic_url = '/generic?fields=name'
        resp = self.json_get(generic_url)
        if not resp:
            logger.error("Failed to fetch generic endpoints for cleanup.\nRequested URL: '{}'\nResponse: {}".format(generic_url, resp))
            endpoints = []
        else:
            endpoints = resp.get('endpoints', resp.get('endpoint', []))
            if isinstance(endpoints, dict):
                endpoints = [{endpoints['name']: endpoints}]
        for i in endpoints:
            if list(i.values())[0]['name']:
                self.generic_endps_profile.created_cx.append('CX_' + list(i.values())[0]['name'])
                self.generic_endps_profile.created_endp.append(list(i.values())[0]['name'])
        self.generic_endps_profile.cleanup()
        self.cleanup.cxs_clean()
        self.cleanup.layer3_endp_clean()
        self.cleanup.layer4_endp_clean()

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
    # function to exclude iOS devices

    def filter_iOS_devices(self, device_list, rc_list, mac_list):
        modified_device_list = device_list
        if isinstance(device_list, str):
            modified_device_list = device_list.split(',')
        filtered_list = []
        real_list = []
        selected_macs = dict(zip(modified_device_list, mac_list))
        for device in modified_device_list:
            if device.count('.') == 1:
                shelf, resource = device.split('.')
            elif device.count('.') == 2:
                shelf, resource, port = device.split('.')
            elif device.count('.') == 0:
                shelf, resource = 1, device
            response_code, device_data = self.api_get('/resource/{}/{}'.format(shelf, resource))
            if 'status' in device_data and device_data['status'] == 'NOT_FOUND':
                logger.info("Device {} is not found".format(device))
                continue
            device_data = device_data['resource']
            if 'Apple' in device_data['hw version'] and (device_data['app-id'] != '') and (device_data['app-id'] != '0' or device_data['kernel'] == ''):
                logger.info("{} is an iOS device and currently we do not support iOS devices".format(device))
            else:
                filtered_list.append(device)
        for j in rc_list:
            for one_Dev in filtered_list:
                if (j.split(' ')[0] == one_Dev.split('.')[0] + '.' + one_Dev.split('.')[1]):
                    real_list.append(j)
        url = "/port/all"
        response_port = self.json_get(url)
        if response_port is None:
            logger.error(
                "Failed to fetch port data. Received empty response.\n"
                f"Requested URL: '{url}'\n"
                f"Response: {response_port}")
            response_port = {}
        mac_by_port = {}
        for interface in response_port.get('interfaces', []):
            for port, port_data in interface.items():
                if port in filtered_list:
                    mac_by_port[port] = port_data['mac']
        # Keep MACs in the selected device order, independent of API response order.
        # Retain the selected MAC if a port disappears while the test is running.
        mac_lists = [mac_by_port.get(device, selected_macs.get(device, 'NA'))
                     for device in filtered_list]
        if isinstance(device_list, str):
            filtered_list = ','.join(filtered_list)
        self.device_list = filtered_list
        return filtered_list, real_list, mac_lists

    def virtual_client_creation(self, ssid, password, security, band, radio, num_stations, start_id, all_sta=False):
        start_id = start_id
        station_list = []
        if start_id != 0:
            start_id = int(start_id)

        if (num_stations is not None) and (int(num_stations) > 0):
            num_stations_converted = int(num_stations)
            num_sta = num_stations_converted
            station_list = LFUtils.port_name_series(prefix="sta",
                                                    start_id=start_id,
                                                    end_id=start_id + num_sta - 1,
                                                    padding_number=10000,
                                                    radio=radio)
        # updating num stations and station list
        if not all_sta:
            self.station_list = station_list
            self.num_staions = num_stations
            self.radio = radio
        logger.info("List of virtual stations for {band} : {station_list}".format(band=band, station_list=station_list))
        if "2.4G" in band:
            self.station_profile.mode = 13
        elif "5G" in band:
            self.station_profile.mode = 14
        elif "6G" in band:
            self.station_profile.mode = 15
        # station build
        self.station_profile.use_security(security, ssid, password)
        self.station_profile.set_number_template("00")
        logger.info("Creating virtual stations")
        self.station_profile.set_command_flag("add_sta", "create_admin_down", 1)
        self.station_profile.set_command_param("set_port", "report_timer", 1500)
        self.station_profile.set_command_flag("set_port", "rpt_timer", 1)
        if self.station_profile.create(radio=radio, sta_names_=station_list, debug=self.debug):
            self._pass("Stations created successfully")
        else:
            self._fail("Stations not properly created")
        self.station_profile.admin_up()
        logger.info("Waiting for all station ports to come up (timeout: 300 seconds)")
        if not LFUtils.wait_until_ports_admin_up(base_url=self.lfclient_url,
                                                 port_list=station_list,
                                                 debug_=self.debug):
            self._fail("Unable to bring all stations up")
            return
        logger.info("Waiting for all stations to obtain IP addresses")
        if Realm.wait_for_ip(self=self, station_list=station_list, timeout_sec=-1):
            self._pass("All stations got IPs", print_=True)
            self._pass("Station build finished", print_=True)
        else:
            self._fail("Stations failed to get IPs", print_=True)
            self._fail("Station build failed", print_=True)
            logger.error("Please re-check the configuration applied")
        return station_list

    def format_duration_hms(self, total_seconds):
        hours, remainder = divmod(int(total_seconds), 3600)
        minutes, seconds = divmod(remainder, 60)
        return f"{hours:02d}:{minutes:02d}:{seconds:02d}"

    def convert_seconds(self, seconds):
        if seconds < 60:
            return f"{seconds} sec"
        elif 60 <= seconds < 3600:
            minutes = seconds / 60
            if minutes == 1.0:
                return f"{str(round(abs(minutes), 1))} minute"
            else:
                return f"{str(round(abs(minutes), 1))} minutes"
        else:
            hours = seconds / 3600
            if hours == 1.0:
                return f"{str(round(abs(hours), 1))} hour"
            else:
                return f"{str(round(abs(hours), 1))} hours"

    def selecting_devices_from_available(self):
        selected_serial_list = self.base_interop_profile.query_all_devices_to_configure_wifi()
        logger.info("Selected device list: {}".format(selected_serial_list))
        return selected_serial_list

    def select_real_devices(self, real_devices, real_sta_list=None, base_interop_obj=None):
        self.real_sta_data_dict = {}
        if real_sta_list is None:
            if self.dowebgui:
                self.user_query = real_devices.query_user(dowebgui=self.dowebgui, device_list=self.device_list)
                self.real_sta_list = self.user_query[0]
            else:
                # Set flag=1 to include iOS devices in the DataFrame when capturing user input
                self.user_query = real_devices.query_user(flag=1)
                self.real_sta_list = self.user_query[0]

            # fetching window's list
            for port in self.user_query[0]:
                if 'wlan0' not in port:
                    port = port + '.wlan0'
                eid = self.name_to_eid(port)
                self.eid_list.append(str(eid[0]) + '.' + str(eid[1]))
            for eid in self.eid_list:
                for device in self.user_query[1]:
                    if ("Win" in device) and (eid + ' ' in device):
                        self.windows_eids.append(eid)
            for eid in self.windows_eids:
                for port in self.user_query[0]:
                    if eid + '.' in port:
                        self.windows_ports.append(port)
        else:
            self.real_sta_list = real_sta_list
        if base_interop_obj is not None:
            self.base_interop_profile = base_interop_obj

        # Need real stations to run interop test
        if (len(self.real_sta_list) == 0):
            logger.error("The test cannot proceed because the testbed contains no real devices")
            exit(0)

        logging.info("Real Station List: {}".format(*self.real_sta_list))

        for sta_name in self.real_sta_list:
            if sta_name not in real_devices.devices_data:
                logger.error("Real station not in devices data")
                raise ValueError('Real station not in devices data')

            self.real_sta_data_dict[sta_name] = real_devices.devices_data[sta_name]

        # Track number of selected devices
        self.android = self.base_interop_profile.android
        self.windows = self.base_interop_profile.windows
        self.mac = self.base_interop_profile.mac
        self.linux = self.base_interop_profile.linux

    def real_client_wifi_config(self, selected_serial_list, all_devices=False):
        self.user_query = []
        logging.info(f"Ready for Connectivity: {selected_serial_list}")
        if not all_devices:
            self.base_interop_profile.selected_devices = []
            self.base_interop_profile.report_labels = []
            self.base_interop_profile.selected_macs = []
        user_query_list = asyncio.run(self.base_interop_profile.configure_wifi(select_serials=selected_serial_list))

        logger.info("Query Result: {}".format(user_query_list))
        # removing the postfix name for the
        for index, sublist in enumerate(user_query_list):
            new_sublist = []
            for item in sublist:
                if index == 0:
                    if '.wlan0' not in item and '.wlan1' not in item and '.en0' not in item and '.sta0' not in item:
                        item += '.wlan0'
                elif index == 1:
                    item = item.replace('.wlan0', '').replace('.en0', '').replace('.sta0', '').replace('wlan1', '')
                new_sublist.append(item)
            self.user_query.append(new_sublist)

        logger.info("UPDATE: Query Result: {}".format(self.user_query))
        # fetching window's list
        for port in self.user_query[0]:
            if 'wlan0' not in port:
                port = port + '.wlan0'
            eid = self.name_to_eid(port)
            self.eid_list.append(str(eid[0]) + '.' + str(eid[1]))
        for eid in self.eid_list:
            for device in self.user_query[1]:
                if ("Win" in device) and (eid + ' ' in device):
                    self.windows_eids.append(eid)
        for eid in self.windows_eids:
            for port in self.user_query[0]:
                if eid + '.' in port:
                    self.windows_ports.append(port)
        return self.user_query

    def ping_test(self, ssid='', password='', security='', target='', interval='', _ping_test=ping_test,
                  all_bands=False, conn=None, checkpoint_event=None, resume_event=None):
        try:
            # setting ping test duration & converting sec into minutes passing it float values for ping test
            if self.test_duration:
                minutes, seconds = divmod(self.test_duration, 60)
                ping_test_duration = float(minutes)
            else:
                minutes, seconds = divmod(self.ping_test_duration, 60)
                ping_test_duration = float(minutes)
            self.target = target
            self.interval = interval
            # starting part of the ping test
            self.ping_test_obj = ping_test.Ping(host=self.host, port=self.port, ssid=ssid, security=security,
                                                password=password, lanforge_password="lanforge", target=self.target,
                                                interval=self.interval, sta_list=[], virtual=self.virtual, real=self.real,
                                                duration=ping_test_duration, result_dir=self.result_dir,
                                                dowebgui=self.dowebgui, test_name=self.test_name)
            if not self.ping_test_obj.check_tab_exists():
                logger.error('Generic Tab is not available for Ping Test. Skipping the Ping Test.')
                if (conn):
                    conn.send(['', False])
                return
            if self.real:
                self.ping_test_obj.select_real_devices(real_devices=self.base_interop_profile,
                                                       real_sta_list=self.user_query[0],
                                                       base_interop_obj=self.base_interop_profile)
                # removing the iOS devices from station list
                self.ping_test_obj.real_sta_list, _, _ = self.filter_iOS_devices(self.user_query[0], self.user_query[1], self.user_query[2])
                # removing the existing generic endpoints & cxs
                if (len(self.ping_test_obj.real_sta_list) == 0):
                    logger.error("No device available to run the Ping Test. Skipping the Ping Test.")
                    if (conn):
                        conn.send(['', False])
                    return
                self.ping_test_obj.cleanup()
                self.ping_test_obj.sta_list = self.ping_test_obj.real_sta_list
            elif self.virtual:
                self.ping_test_obj.sta_list = self.station_list
                print('Virtual Stations: {}'.format(self.station_list).replace('[', '').replace(']', '').replace('\'', ''))
                # Stations are shared with the other parallel tests, so only clear stale endpoints
                self.ping_test_obj.cleanup(clean_stations=False)
            # creating generic endpoints
            self.ping_test_obj.create_generic_endp()
            logger.info("Generic Cross-Connection List: {}".format(self.ping_test_obj.generic_endps_profile.created_cx))
            logger.info("Starting running the Ping Test for {} minutes".format(ping_test_duration))
            # start generate endpoint
            self.ping_test_obj.start_generic()
            self.reached_checkpoint("ping", checkpoint_event, resume_event)
            time.sleep(10)
            if self.dowebgui:
                start_time = datetime.datetime.now()
                end_time = start_time + datetime.timedelta(seconds=ping_test_duration * 60)
                while (datetime.datetime.now() < end_time):
                    success = self.ping_test_obj.monitor_endp_availability(self.ping_test_obj.generic_endps_profile.created_endp)
                    if not success:
                        logger.error('All endpoints are not available. So exiting the monitor early.')
                        break
                    temp_json = []
                    for station in self.ping_test_obj.real_sta_list:
                        for ping_endp, ping_data in self.ping_test_obj.latest_results.items():
                            if ping_endp == 'generic-{}'.format(station):
                                temp_json.append({
                                    'device': station,
                                    'sent': ping_data['tx pkts'],
                                    'recv': ping_data['rx pkts'],
                                    'dropped': ping_data['dropped'],
                                    'status': "Running",
                                    'start_time': start_time.strftime("%d/%m %I:%M:%S %p"),
                                    'end_time': end_time.strftime("%d/%m %I:%M:%S %p"),
                                    "remaining_time": ""
                                })
                    df1 = pd.DataFrame(temp_json)
                    df1.to_csv('{}/ping_datavalues.csv'.format(self.result_dir), index=False)
                    try:
                        with open(self.result_dir + "/../../Running_instances/{}_{}_running.json".format(self.host, self.test_name), 'r') as file:
                            data = json.load(file)
                            if data["status"] != "Running":
                                logger.info('Test is stopped by the user')
                                break
                    except Exception as e:
                        logger.info("Error while checking running status during ping execution: {}".format(e))
                    time.sleep(3)
            else:
                start_time = time.time()
                end_time = start_time + (ping_test_duration * 60)
                while time.time() < end_time:
                    success = self.ping_test_obj.monitor_endp_availability(self.ping_test_obj.generic_endps_profile.created_endp)
                    if not success:
                        logger.error('All endpoints are not available. So exiting the monitor early.')
                        break
                    time.sleep(3)
            logger.info("Stopping the Ping Test")
            self.ping_test_obj.stop_generic()
            # getting result dict
            result_data = self.ping_test_obj.get_results()
            result_json = {}
            if self.virtual:
                ports_url = '/ports/all/'
                response = self.ping_test_obj.json_get(ports_url)
                if not response:
                    logger.error("Failed to fetch ports. Received empty response.\nRequested URL: '{}'\nResponse: {}".format(ports_url, response))
                    raise RuntimeError('Failed to fetch port data from the LANforge.')
                if 'interfaces' not in response:
                    logger.error("'interfaces' key not found in response.\nRequested URL: '{}'\nResponse: {}".format(ports_url, response))
                    raise RuntimeError('Failed to fetch port data from the LANforge.')
                ports_data_dict = response['interfaces']
                ports_data = {}
                for ports in ports_data_dict:
                    port, port_data = list(ports.keys())[0], list(ports.values())[0]
                    ports_data[port] = port_data
                for station in self.ping_test_obj.sta_list:
                    if station not in self.ping_test_obj.real_sta_list:
                        current_device_data = ports_data[station]
                        for ping_device in result_data:
                            ping_endp, ping_data = list(ping_device.keys())[0], list(ping_device.values())[0]
                            if station.split('.')[2] in ping_endp:
                                last_result_lines = []
                                try:
                                    last_result_lines = ping_data['last results'].split('\n') if ping_data['last results'] else []
                                    if len(last_result_lines) > 1:
                                        last_result = last_result_lines[-2]
                                    elif last_result_lines:
                                        last_result = last_result_lines[-1]
                                    else:
                                        last_result = ""

                                    if 'min/avg/max' in last_result:
                                        rtt_values = last_result.split('min/avg/max:', 1)[1].strip().split()[0].split('/')
                                        min_rtt, avg_rtt, max_rtt = self.ping_test_obj.validate_rtt(rtt_values[0], rtt_values[1], rtt_values[2])
                                    else:
                                        min_rtt, avg_rtt, max_rtt = 'NA', 'NA', 'NA'

                                    result_json[station] = {
                                        'command': ping_data['command'],
                                        'sent': ping_data['tx pkts'],
                                        'recv': ping_data['rx pkts'],
                                        'dropped': ping_data['dropped'],
                                        'min_rtt': min_rtt,
                                        'avg_rtt': avg_rtt,
                                        'max_rtt': max_rtt,
                                        'mac': current_device_data['mac'],
                                        'ssid': current_device_data['ssid'],
                                        'channel': current_device_data['channel'],
                                        'mode': current_device_data['mode'],
                                        'name': station,
                                        'os': 'Virtual',
                                        'remarks': [],
                                        'last_result': last_result}
                                    result_json[station]['remarks'] = self.ping_test_obj.generate_remarks(result_json[station])
                                except Exception as error:
                                    logger.error(
                                        "Failed parsing the result for station %s. Error: %s\nLast result lines: %s",
                                        station, error, last_result_lines)

            if self.real:
                for station in self.ping_test_obj.real_sta_list:
                    current_device_data = self.base_interop_profile.devices_data[station]
                    for ping_device in result_data:
                        ping_endp, ping_data = list(ping_device.keys())[0], list(ping_device.values())[0]
                        if station in ping_endp:
                            last_result_lines = []
                            try:
                                last_result_lines = ping_data['last results'].split('\n') if ping_data['last results'] else []
                                if len(last_result_lines) > 1:
                                    last_result = last_result_lines[-2]
                                elif last_result_lines:
                                    last_result = last_result_lines[-1]
                                else:
                                    last_result = ""

                                if 'min/avg/max' in last_result:
                                    rtt_values = last_result.split('min/avg/max:', 1)[1].strip().split()[0].split('/')
                                    min_rtt, avg_rtt, max_rtt = self.ping_test_obj.validate_rtt(rtt_values[0], rtt_values[1], rtt_values[2])
                                else:
                                    min_rtt, avg_rtt, max_rtt = 'NA', 'NA', 'NA'

                                result_json[station] = {
                                    'command': ping_data['command'],
                                    'sent': ping_data['tx pkts'],
                                    'recv': ping_data['rx pkts'],
                                    'dropped': ping_data['dropped'],
                                    'min_rtt': min_rtt,
                                    'avg_rtt': avg_rtt,
                                    'max_rtt': max_rtt,
                                    'mac': current_device_data['mac'],
                                    'ssid': current_device_data['ssid'],
                                    'channel': current_device_data['channel'],
                                    'mode': current_device_data['mode'],
                                    'name': [current_device_data['user'] if current_device_data['user'] != '' else current_device_data['hostname']][0],
                                    'os': ['Windows' if 'Win' in current_device_data['hw version'] else 'Linux' if 'Linux' in current_device_data['hw version'] else 'Mac' if 'Apple' in current_device_data['hw version'] else 'Android'][0],  # noqa: E501
                                    'remarks': [],
                                    'last_result': last_result}
                                result_json[station]['remarks'] = self.ping_test_obj.generate_remarks(result_json[station])
                            except Exception as error:
                                logger.error(
                                    "Failed parsing the result for station %s. Error: %s\nLast result lines: %s",
                                    station, error, last_result_lines)
            if self.dowebgui:
                temp_json = []
                for station in result_json:
                    logging.debug('{} {}'.format(station, result_json[station]))
                    temp_json.append({'device': station,
                                      'sent': result_json[station]['sent'],
                                      'recv': result_json[station]['recv'],
                                      'dropped': result_json[station]['dropped'],
                                      'status': "Stopped",
                                      'start_time': start_time.strftime("%d/%m %I:%M:%S %p"),
                                      'end_time': end_time.strftime("%d/%m %I:%M:%S %p"),
                                      "remaining_time": ""})
                df1 = pd.DataFrame(temp_json)
                df1.to_csv('{}/ping_datavalues.csv'.format(self.result_dir), index=False)
            else:
                logger.info("Final Result Json For Ping Test: {}".format(result_json))
            if all_bands:
                band = ''
            else:
                band = '_' + self.band
            self.ping_test_obj.generate_report(result_json=result_json, result_dir=f'Ping_Test_Report{band}',
                                               report_path=self.report_path)
            # post cleanup this test's own generic endpoints only
            self.ping_test_obj.generic_endps_profile.cleanup()
            self.ping_test_status = True
            if (conn):
                conn.send([self.ping_test_obj, True])
        except Exception as e:
            # traceback.print_exc()
            logging.exception(e)
            if (conn):
                conn.send(['', False])

    def qos_test(self, ssid, password, security, ap_name, upstream, tos, traffic_type, side_a_min=0, side_b_min=0,
                 side_a_max=0, side_b_max=0, _qos_test=qos_test, _qos_test_virtual=qos_test_virtual, all_bands=False, conn=None,
                 checkpoint_event=None, resume_event=None):
        try:
            if self.test_duration:
                self.qos_test_duration = self.test_duration
            test_results = {'test_results': []}

            # qos test for real clients
            def qos_test_overall_real(qos_tos_real=None):
                self.qos_test_obj = qos_test.ThroughputQOS(host=self.host,
                                                           port=self.port,
                                                           number_template="0000",
                                                           ap_name=ap_name,
                                                           name_prefix="TOS-",
                                                           tos=qos_tos_real if self.qos_serial_run else tos,
                                                           ssid=ssid,
                                                           password=password,
                                                           security=security,
                                                           upstream=upstream,
                                                           test_duration=self.qos_test_duration,
                                                           use_ht160=False,
                                                           side_a_min_rate=int(side_a_min),
                                                           side_b_min_rate=int(side_b_min),
                                                           side_a_max_rate=int(side_a_max),
                                                           side_b_max_rate=int(side_b_max),
                                                           traffic_type=traffic_type,
                                                           dowebgui="True" if self.dowebgui else "False",
                                                           test_name=self.test_name,
                                                           result_dir=self.result_dir,
                                                           ip=self.host,
                                                           _debug_on=False)

                self.qos_test_obj.input_devices_list = self.user_query[0]
                self.qos_test_obj.real_client_list = self.user_query[1]
                self.qos_test_obj.real_client_list1 = self.user_query[1]
                self.qos_test_obj.mac_id_list = self.user_query[2]
                self.qos_test_obj.build()
                if self.real:
                    self.qos_test_obj.monitor_cx()
                self.qos_test_obj.start()
                self.qos_test_obj.connections_download_avg = []
                self.qos_test_obj.connections_upload_avg = []
                self.qos_test_obj.avg_drop_a = []
                self.qos_test_obj.avg_drop_b = []
                time.sleep(10)
                self.reached_checkpoint("qos", checkpoint_event, resume_event)
                connections_download, connections_upload, drop_a_per, drop_b_per = {}, {}, [], []
                try:
                    connections_download, connections_upload, drop_a_per, drop_b_per, self.qos_test_obj.connections_download_avg, self.qos_test_obj.connections_upload_avg, self.qos_test_obj.avg_drop_a, self.qos_test_obj.avg_drop_b = self.qos_test_obj.monitor()  # noqa: E501
                except Exception:
                    logger.exception("Failed at Monitoring the CX")
                self.qos_test_obj.stop()
                time.sleep(5)
                test_results['test_results'].append(
                    self.qos_test_obj.evaluate_qos(connections_download, connections_upload, drop_a_per, drop_b_per))
                self.data.update(test_results)
                test_end_time = datetime.datetime.now().strftime("%b %d %H:%M:%S")
                logger.info("QOS Test ended at: {}".format(test_end_time))

                self.qos_test_obj.cleanup()
                logging.debug('data:{}'.format(self.data))

                if self.qos_serial_run:
                    self.result1, self.result2, self.result3, self.result4 = {}, {}, {}, {}
                    # separating dictionaries for each value in the list
                    result_dicts = []
                    for item in self.data['test_results']:
                        result_dict = {'test_results': [item]}
                        result_dicts.append(result_dict)

                    if len(result_dicts) == 1:
                        print("yes - 1")
                        self.result1 = result_dicts[0]
                        self.data1 = self.result1
                    if len(result_dicts) == 2:
                        print("yes - 2")
                        self.result1, self.result2 = result_dicts[0], result_dicts[1]
                        self.data1 = self.result2
                    if len(result_dicts) == 3:
                        print("yes - 3")
                        self.result1, self.result2, self.result3 = result_dicts[0], result_dicts[1], result_dicts[2]
                        self.data1 = self.result3
                    if len(result_dicts) == 4:
                        print("yes - 4")
                        self.result1, self.result2, self.result3, self.result4 = result_dicts[0], result_dicts[1], result_dicts[2], result_dicts[3]
                        self.data1 = self.result4
                    self.data = self.data1
                if all_bands:
                    band = ''
                else:
                    band = '_' + self.band
                # included average download and upload values in the report
                self.qos_test_obj.generate_report(data=self.data,
                                                  input_setup_info={"contact": "support@candelatech.com"},
                                                  report_path=self.report_path,
                                                  result_dir_name=f"Qos_Test_Report_{qos_tos_real}{band}", connections_upload_avg=self.qos_test_obj.connections_upload_avg, connections_download_avg=self.qos_test_obj.connections_download_avg, avg_drop_a=self.qos_test_obj.avg_drop_a, avg_drop_b=self.qos_test_obj.avg_drop_b)  # noqa: E501

                self.data_set, self.load, self.res = self.qos_test_obj.generate_graph_data_set(self.data)

            # Qos Test for Virtual station
            def qos_test_overall_virtual(qos_tos_virtual=None):
                self.throughput_qos_obj = qos_test_virtual.ThroughputQOS(host=self.host,
                                                                         port=self.port,
                                                                         number_template="0000",
                                                                         ap_name=ap_name,
                                                                         num_stations_2g=self.stations_on_band("2.4G"),
                                                                         num_stations_5g=self.stations_on_band("5G"),
                                                                         num_stations_6g=self.stations_on_band("6G"),
                                                                         sta_list=self.station_list,
                                                                         create_sta=False,
                                                                         name_prefix="TOS-",
                                                                         upstream=self.upstream_port,
                                                                         ssid=ssid,
                                                                         password=password,
                                                                         security=security,
                                                                         ssid_2g=self.ssid_2g,
                                                                         password_2g=self.passwd_2g,
                                                                         security_2g=self.security_2g,
                                                                         ssid_5g=self.ssid_5g,
                                                                         password_5g=self.passwd_5g,
                                                                         security_5g=self.security_5g,
                                                                         ssid_6g=self.ssid_6g,
                                                                         password_6g=self.passwd_6g,
                                                                         security_6g=self.security_6g,
                                                                         radio_2g=self.radio_2g,
                                                                         radio_5g=self.radio_5g,
                                                                         radio_6g=self.radio_6g,
                                                                         test_duration=self.qos_test_duration,
                                                                         use_ht160=False,
                                                                         side_a_min_rate=int(side_a_min),
                                                                         side_b_min_rate=int(side_b_min),
                                                                         side_a_max_rate=int(side_a_max),
                                                                         side_b_max_rate=int(side_b_max),
                                                                         mode=self.mode,
                                                                         bands=self.band,
                                                                         traffic_type=traffic_type,
                                                                         tos=qos_tos_virtual if self.qos_serial_run else tos,
                                                                         test_case=[self.band])
                # throughput_qos.pre_cleanup()
                self.throughput_qos_obj.build()

                self.throughput_qos_obj.start(False, False)
                time.sleep(10)
                self.reached_checkpoint("qos", checkpoint_event, resume_event)
                try:
                    connections_download, connections_upload, drop_a_per, drop_b_per = self.throughput_qos_obj.monitor()
                except Exception as e:
                    print(f"Failed at Monitoring the CX... {e}")
                print("connections download", connections_download)
                print("connections upload", connections_upload)
                self.throughput_qos_obj.stop()
                time.sleep(5)
                test_results['test_results'].append(self.throughput_qos_obj.evaluate_qos(connections_download, connections_upload, drop_a_per, drop_b_per))
                self.data.update({self.band: test_results})  # right now it will only work for single band
                self.throughput_qos_obj.cx_profile.cleanup()
                logging.debug('data:{}'.format(self.data))
                if self.qos_serial_run:
                    self.result1, self.result2, self.result3, self.result4 = {}, {}, {}, {}
                    # separating dictionaries for each value in the list
                    result_dicts = []
                    for item in self.data[self.band]['test_results']:
                        result_dict = {self.band: {'test_results': [item]}}
                        result_dicts.append(result_dict)
                    print("RES", result_dicts)

                    if len(result_dicts) == 1:
                        print("yes - 1")
                        self.result1 = result_dicts[0]
                        self.data1 = self.result1
                    if len(result_dicts) == 2:
                        print("yes - 2")
                        self.result1, self.result2 = result_dicts[0], result_dicts[1]
                        self.data1 = self.result2
                    if len(result_dicts) == 3:
                        print("yes - 3")
                        self.result1, self.result2, self.result3 = result_dicts[0], result_dicts[1], result_dicts[2]
                        self.data1 = self.result3
                    if len(result_dicts) == 4:
                        print("yes - 4")
                        self.result1, self.result2, self.result3, self.result4 = result_dicts[0], result_dicts[1], result_dicts[2], result_dicts[3]
                        self.data1 = self.result4
                    self.data = self.data1

                test_end_time = datetime.datetime.now().strftime("%b %d %H:%M:%S")
                print("Test ended at: ", test_end_time)

                # Iterate self.station_list in order so mac/channel stay index-aligned
                # with it, instead of following /port/all's own order.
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
                self.virtual_mac_list, self.virtual_channel_list = [], []
                for station in self.station_list:
                    port_data = interfaces_dict.get(station, {})
                    self.virtual_mac_list.append(port_data.get('mac', '-'))
                    self.virtual_channel_list.append(port_data.get('channel', '-'))
                self.throughput_qos_obj.mac_list = self.virtual_mac_list
                self.throughput_qos_obj.channel_list = self.virtual_channel_list
                if all_bands:
                    band = ''
                else:
                    band = '_' + self.band
                self.throughput_qos_obj.generate_report(data=self.data,
                                                        input_setup_info={"contact": "support@candelatech.com"},
                                                        report_path=self.report_path,
                                                        result_dir_name=f"Qos_Test_Report_{qos_tos_virtual}{band}"
                                                        )
                self.data_set, self.load, self.res = self.throughput_qos_obj.generate_graph_data_set(self.data)

            if self.real:
                if self.qos_serial_run:
                    for qos_tos in self.qos_tos_list:
                        qos_test_overall_real(qos_tos)
                else:
                    qos_test_overall_real()
                if (conn):
                    conn.send([self.qos_test_obj, self.data_set, self.load, self.res, True])
            if self.virtual:
                if self.qos_serial_run:
                    for qos_tos in self.qos_tos_list:
                        qos_test_overall_virtual(qos_tos)
                else:
                    qos_test_overall_virtual()
                if (conn):
                    conn.send([self.throughput_qos_obj, self.data_set, self.load, self.res, True])
            self.qos_test_status = True
        except Exception as e:
            # traceback.print_exc()
            logging.exception(e)
            if (conn):
                conn.send(['', '', '', '', False])

    def ftp_test(self, ssid, password, security, bands, directions, file_sizes, ftp_test=ftp_test, all_bands=False, conn=None,
                 checkpoint_event=None, resume_event=None):
        try:
            if self.test_duration:
                self.ftp_test_duration = self.test_duration
            interation_num = 0
            ftp_data = {}
            client_type = ""
            if self.real:
                client_type = "Real"
            if self.virtual:
                client_type = "Virtual"
            # For all combinations ftp_data of directions, file size and client counts, run the test
            for direction in directions:
                for file_size in file_sizes:
                    self.ftp_test_obj = ftp_test.FtpTest(lfclient_host=self.host,
                                                         lfclient_port=self.port,
                                                         upstream=self.upstream_port,
                                                         dut_ssid=ssid,
                                                         dut_passwd=password,
                                                         dut_security=security,
                                                         ap_name=self.dut_model,
                                                         band=self.band,
                                                         file_size=file_size,
                                                         direction=direction,
                                                         twog_radio=self.radio_2g,
                                                         fiveg_radio=self.radio_5g,
                                                         sixg_radio=self.radio_6g,
                                                         lf_username=self.lf_username,
                                                         lf_password=self.lf_password,
                                                         traffic_duration=self.ftp_test_duration,
                                                         ssh_port=22,
                                                         clients_type=client_type,
                                                         dowebgui="True" if self.dowebgui else False,
                                                         result_dir=self.result_dir,
                                                         test_name=self.test_name)
                    interation_num = interation_num + 1
                    self.ftp_test_obj.data = {}
                    self.ftp_test_obj.file_create()
                    if self.real:
                        self.ftp_test_obj.input_devices_list = self.user_query[0]
                        self.ftp_test_obj.real_client_list1 = self.user_query[1]
                        self.ftp_test_obj.mac_id_list = self.user_query[2]
                        # removing the iOS devices from station list
                        self.ftp_test_obj.input_devices_list, self.ftp_test_obj.real_client_list1, self.ftp_test_obj.mac_id_list = self.filter_iOS_devices(
                            self.ftp_test_obj.input_devices_list, self.ftp_test_obj.real_client_list1, self.ftp_test_obj.mac_id_list)
                        # monitor_cx() also reads these two lists when a CX is not ready
                        self.ftp_test_obj.device_list = ['.'.join(port.split('.')[:2]) for port in self.ftp_test_obj.input_devices_list]
                        self.ftp_test_obj.real_client_list = list(self.ftp_test_obj.real_client_list1)
                        self.ftp_device = self.ftp_test_obj.real_client_list1
                        if (len(self.ftp_test_obj.input_devices_list) == 0):
                            logger.error("No device available to run the FTP Test. Skipping the FTP Test.")
                            if (conn):
                                conn.send(['', False])
                            return
                        self.ftp_test_obj.windows_ports = self.windows_ports
                        self.ftp_test_obj.set_values()
                        self.ftp_test_obj.precleanup()
                        self.ftp_test_obj.build()
                    if self.virtual:
                        self.ftp_test_obj.station_profile.station_names = self.station_list
                        self.ftp_test_obj.station_list = self.station_list
                        self.ftp_test_obj.band = self.band  # since we will have only single band
                        self.ftp_test_obj.radio = []
                        self.ftp_test_obj.num_sta = self.num_staions
                        self.ftp_test_obj.count = 0
                        self.ftp_test_obj.set_values()
                        if self.cv_scenario:
                            # Scenario stations already exist and are up; skip build()'s station re-create
                            self.ftp_test_obj.radio = []
                        # no L4 pre cleanup: global sweep breaks parallel HTTP test
                        self.ftp_test_obj.build()
                    if not self.ftp_test_obj.passes():
                        logger.info(self.ftp_test_obj.get_fail_message())

                    time1 = datetime.datetime.now()
                    time.sleep(20)
                    logger.info("FTP traffic started running at {}".format(time1))
                    if self.real:
                        self.ftp_test_obj.monitor_cx()
                    if not self.cv_scenario:
                        self.ftp_test_obj.start(False, False)
                    else:
                        # self.radio is empty here, so start all CXs directly
                        self.ftp_test_obj.cx_profile.start_cx()
                    self.reached_checkpoint("ftp", checkpoint_event, resume_event)
                    if self.dowebgui or self.real:
                        self.ftp_test_obj.monitor_for_runtime_csv()
                        self.ftp_test_obj.my_monitor_for_real_devices()
                    else:
                        time.sleep(self.ftp_test_duration)
                        self.ftp_test_obj.my_monitor()

                    # Stations are shared with other running tests; empty the list so stop() doesn't down them
                    self.ftp_test_obj.station_profile.station_names = []
                    self.ftp_test_obj.stop()
                    logger.info("FTP traffic stopped running")
                    self.ftp_test_obj.cx_profile.cleanup()
                    time2 = datetime.datetime.now()
                    logger.info("FTP test ended at {}".format(time2))
            if all_bands:
                band = ''
            else:
                band = '_' + self.band
            date = str(datetime.datetime.now()).split(",")[0].replace(" ", "-").split(".")[0]
            self.ftp_test_obj.generate_report(ftp_data, date, input_setup_info="", test_rig="", test_tag="",
                                              dut_hw_version="", dut_sw_version="", dut_model_num="", dut_serial_num="",
                                              test_id="", bands=bands, csv_outfile=f"ftp_test{band}",
                                              local_lf_report_dir="", _results_dir_name=f'Ftp_Test_Report{band}',
                                              report_path=self.report_path)
            self.ftp_test_status = True
            if (conn):
                conn.send([self.ftp_test_obj, True])
        except Exception as e:
            # traceback.print_exc()
            logging.exception(e)
            if (conn):
                conn.send(['', False])

    def http_test(self, ssid, password, security, http_file_size, target_per_ten, http_test=http_test, all_bands=False, conn=None,
                  checkpoint_event=None, resume_event=None):
        try:
            if self.test_duration:
                self.http_test_duration = self.test_duration
            # Error checking to prevent case issues
            Bands = [self.band]
            for bands in range(len(Bands)):
                Bands[bands] = Bands[bands].upper()
                if Bands[bands] == "BOTH":
                    Bands[bands] = "Both"

            # Error checking for non-existent bands
            valid_bands = ['2.4G', '5G', '6G', 'Both']
            for bands in Bands:
                if bands not in valid_bands:
                    raise ValueError("Invalid band '%s' used in bands argument!" % bands)

            # Check for Both being used independently
            if len(Bands) > 1 and "Both" in Bands:
                raise ValueError("'Both' test type must be used independently!")

            list2G, list2G_bytes, list2G_speed, list2G_urltimes = [], [], [], []
            list5G, list5G_bytes, list5G_speed, list5G_urltimes = [], [], [], []
            list6G, list6G_bytes, list6G_speed, list6G_urltimes = [], [], [], []
            Both, Both_bytes, Both_speed, Both_urltimes = [], [], [], []
            dict_keys = []
            dict_keys.extend(Bands)
            final_dict = dict.fromkeys(dict_keys)
            dict1_keys = ['dl_time', 'min', 'max', 'avg', 'bytes_rd', 'speed', 'url_times']
            for i in final_dict:
                final_dict[i] = dict.fromkeys(dict1_keys)
            min2, min5, min6 = [], [], []
            min_both = []
            max2, max5, max6 = [], [], []
            max_both = []
            avg2, avg5, avg6 = [], [], []
            avg_both = []
            test_time = ""
            client_type = ""
            http_sta_list = []
            num_stations = 0
            if self.real:
                client_type = "Real"
                http_sta_list = self.user_query[0]
                num_stations = len(self.user_query[0])
            if self.virtual:
                client_type = "Virtual"
                http_sta_list = self.station_list
                num_stations = len(self.station_list)
            self.http_obj = http_test.HttpDownload(lfclient_host=self.host, lfclient_port=self.port,
                                                   upstream=self.upstream_port,
                                                   num_sta=len(self.user_query[0]) if self.real else len(self.station_list),
                                                   ap_name=self.dut_model, ssid=ssid, password=password, security=security,
                                                   target_per_ten=target_per_ten, file_size=http_file_size, bands=self.band,
                                                   client_type=client_type, lf_username=self.lf_username,
                                                   lf_password=self.lf_password, dowebgui="True" if self.dowebgui else False,
                                                   result_dir=self.result_dir,
                                                   test_name=self.test_name)
            self.http_obj.data = {}
            if self.real:
                self.http_obj.port_list = self.user_query[0]
                self.http_obj.devices_list = self.user_query[1]
                self.http_obj.macid_list = self.user_query[2]
                # removing the iOS devices from station list
                self.http_obj.port_list, self.http_obj.devices_list, self.http_obj.macid_list = self.filter_iOS_devices(self.user_query[0], self.user_query[1], self.user_query[2])  # noqa: E501
                # monitor_cx() also reads this list when a CX is not ready
                self.http_obj.device_list = ['.'.join(port.split('.')[:2]) for port in self.http_obj.port_list]
                self.http_dev = self.http_obj.devices_list
                self.http_mac = self.http_obj.macid_list
                if (len(self.http_obj.port_list) == 0):
                    logger.error("No device available to run the HTTP Test. Skipping the HTTP Test.")
                    if (conn):
                        conn.send([[], [], {}, {}, '', '', '', False])
                    return
                self.http_obj.user_query = self.user_query
                self.http_obj.windows_ports = self.windows_ports
                num_stations = len(self.user_query[0])
                self.http_obj.file_create(ssh_port=22)
                self.http_obj.set_values()
                self.http_obj.precleanup()
                self.http_obj.build()
            if self.virtual:
                # self.http_obj.station_profile.station_names = self.station_list
                self.http_obj.bands = self.band  # since we will have only single band
                self.http_obj.radio = []
                self.http_obj.num_sta = self.num_staions
                self.http_obj.file_create(ssh_port=22)
                # self.http_obj.set_values()
                # print(self.station_list)
                # self.http_obj.station_list = [[self.station_list]]
                # no L4 pre cleanup: global sweep breaks parallel FTP test

                # Stations are already up with IPs before any test starts; no admin up / wait_for_ip here

                # building layer4   #Todo: Since the lf_webpage script itself only support "download", so need to add upload functionality in future
                self.http_obj.http_profile.direction = 'dl'
                self.http_obj.http_profile.dest = '/dev/null'
                data = self.http_obj.local_realm.json_get("ports/list?fields=IP")

                # getting eth ip
                ip_upstream = None
                eid = self.http_obj.local_realm.name_to_eid(self.upstream_port)
                for i in data["interfaces"]:
                    for j in i:
                        interface = "{shelf}.{resource}.{port}".format(shelf=eid[0], resource=eid[1], port=eid[2])
                        if interface == j:
                            ip_upstream = i[interface]['ip']
                if ip_upstream is not None:
                    self.http_obj.http_profile.create(ports=self.station_list, sleep_time=.5,
                                                      suppress_related_commands_=None, http=True, user=self.lf_username,
                                                      passwd=self.lf_password,
                                                      http_ip=ip_upstream + "/webpage.html", proxy_auth_type=0x200, timeout=1000)
            test_time = datetime.datetime.now().strftime("%b %d %H:%M:%S")
            time.sleep(20)
            logger.info("HTTP Test started at {}".format(test_time))
            if self.real:
                self.http_obj.monitor_cx()
            self.http_obj.start()
            self.reached_checkpoint("http", checkpoint_event, resume_event)
            if self.dowebgui or self.real:
                self.http_obj.monitor_for_runtime_csv(self.http_test_duration)
            else:
                time.sleep(self.http_test_duration)
            self.http_obj.stop()
            if self.real:
                uc_avg_val = self.http_obj.data['uc_avg']
                url_times = self.http_obj.data['url_data']
                rx_bytes_val = self.http_obj.data['bytes_rd']
                rx_rate_val = self.http_obj.data['rx rate (1m)']
            else:
                # One call for all fields so every list has one value per CX
                report_data = self.http_obj.get_report_data()
                uc_avg_val = report_data['uc-avg']
                url_times = report_data['total-urls']
                rx_bytes_val = report_data['bytes-rd']
                rx_rate_val = report_data['rx rate']
            if self.dowebgui:
                self.http_obj.data_for_webui["url_data"] = url_times
            if bands == "2.4G":
                list2G.extend(uc_avg_val)
                list2G_bytes.extend(rx_bytes_val)
                list2G_speed.extend(rx_rate_val)
                list2G_urltimes.extend(url_times)
                final_dict['2.4G']['dl_time'] = list2G
                min2.append(min(list2G))
                final_dict['2.4G']['min'] = min2
                max2.append(max(list2G))
                final_dict['2.4G']['max'] = max2
                avg2.append((sum(list2G) / num_stations))
                final_dict['2.4G']['avg'] = avg2
                final_dict['2.4G']['bytes_rd'] = list2G_bytes
                final_dict['2.4G']['speed'] = list2G_speed
                final_dict['2.4G']['url_times'] = list2G_urltimes
            elif bands == "5G":
                list5G.extend(uc_avg_val)
                list5G_bytes.extend(rx_bytes_val)
                list5G_speed.extend(rx_rate_val)
                list5G_urltimes.extend(url_times)
                print(list5G, list5G_bytes, list5G_speed, list5G_urltimes)
                final_dict['5G']['dl_time'] = list5G
                min5.append(min(list5G))
                final_dict['5G']['min'] = min5
                max5.append(max(list5G))
                final_dict['5G']['max'] = max5
                avg5.append((sum(list5G) / num_stations))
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
                avg6.append((sum(list6G) / num_stations))
                final_dict['6G']['avg'] = avg6
                final_dict['6G']['bytes_rd'] = list6G_bytes
                final_dict['6G']['speed'] = list6G_speed
                final_dict['6G']['url_times'] = list6G_urltimes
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
                avg_both.append((sum(Both) / num_stations))
                final_dict['Both']['avg'] = avg_both
                final_dict['Both']['bytes_rd'] = Both_bytes
                final_dict['Both']['speed'] = Both_speed
                final_dict['Both']['url_times'] = Both_urltimes

            result_data = final_dict
            logger.info("HTTP Test Result {}".format(result_data))
            test_end = datetime.datetime.now().strftime("%b %d %H:%M:%S")
            logger.info("HTTP Test Finished at {}".format(test_end))
            s1 = test_time
            s2 = test_end  # for example
            FMT = '%b %d %H:%M:%S'
            test_duration = datetime.datetime.strptime(s2, FMT) - datetime.datetime.strptime(s1, FMT)
            logger.info("Total HTTP test duration: {}".format(test_duration))
            date = str(datetime.datetime.now()).split(",")[0].replace(" ", "-").split(".")[0]

            test_setup_info = {
                "AP Name": self.dut_model,
                "SSID": ssid,
                "Security": security,
                "No of Devices": len(http_sta_list),
                "File size": http_file_size,
                "File location": "/usr/local/lanforge/nginx/html",
                "Traffic Direction": "Download",
                "Traffic Duration ": self.http_test_duration
            }

            for i in result_data:
                self.dataset = result_data[i]['dl_time']
                self.dataset2 = result_data[i]['url_times']
                self.bytes_rd = result_data[i]['bytes_rd']
                self.rx_rate = result_data[i]['speed']

            self.dataset1 = [round(i / 1000000, 4) for i in self.bytes_rd]
            self.rx_rate = [round(x / 1000000, 4) for x in self.rx_rate]  # converting bps to mbps
            logger.debug("Data sets {} {}".format(self.dataset, self.dataset2))
            if self.band == "Both":
                for i in range(1, len(http_sta_list) * 2 + 1):
                    self.lis.append(i)
            else:
                for i in range(1, len(http_sta_list) + 1):
                    self.lis.append(i)

            if self.virtual:
                self.http_obj.station_list = [self.station_list]
                self.http_obj.devices = self.station_list
            if all_bands:
                band = ''
            else:
                band = '_' + self.band
            self.http_obj.generate_report(date, num_stations=len(http_sta_list), duration=self.http_test_duration,
                                          test_setup_info=test_setup_info, dataset=self.dataset, lis=self.lis,
                                          bands=Bands, threshold_2g="", threshold_5g="", threshold_both="",
                                          dataset1=self.dataset1,
                                          dataset2=self.dataset2, result_data=result_data, rx_rate=self.rx_rate, test_rig="", test_tag="",
                                          dut_hw_version="", dut_sw_version="", dut_model_num="", dut_serial_num="",
                                          test_id="", test_input_infor="", csv_outfile="",
                                          _results_dir_name=f'Webpage_Test_Report{band}',
                                          report_path=self.report_path)
            # post cleanup this test's own layer-4 endpoints only
            self.http_obj.http_profile.cleanup()
            self.http_test_status = True
            if (conn):
                conn.send([self.http_obj, self.dataset, self.dataset1, self.dataset2, self.bytes_rd, self.rx_rate, self.lis, True])
        except Exception as e:
            # traceback.print_exc()
            logging.exception(e)
            if (conn):
                conn.send(
                    [[], [], {}, {}, '', '', '', False]
                )

    def multicast_test(self, endp_types=None, mc_tos=None, side_a_min=0, side_b_min=0, side_a_pdu=0, side_b_pdu=0,
                       _multicast_test=multicast_test, all_bands=False, conn=None, checkpoint_event=None, resume_event=None):
        try:
            # use for creating multicast dictionary
            if self.test_duration:
                self.multicast_test_duration = self.test_duration
            else:
                self.multicast_test_duration = self.multicast_test_duration
            self.endp_types = endp_types
            self.mc_tos = mc_tos

            if self.virtual:
                self.radio_name_list = [self.radio]
                self.num_sta_per_radio_list = [self.num_staions]
                self.ssid_list = [self.ssid]
                self.ssid_password_list = [self.passwd]
                self.ssid_security_list = [self.security]
                self.wifi_mode_list = [self.mode]
                self.station_lists = self.station_list

            test_rig = "CT-ID-004"
            test_tag = "test_l3"
            dut_hw_version = "AXE11000"
            dut_sw_version = "3.0.0.4.386_44266"
            dut_model_num = "1.0"
            dut_serial_num = "123456"
            test_id = "test l3"
            if all_bands:
                band = ''
            else:
                band = '_' + self.band
            report = lf_report_pdf.lf_report(_path=self.report_path, _results_dir_name=f"Multicast_Test{band}",
                                             _output_html=f"multicast_test{band}.html",
                                             _output_pdf=f"multicast_test{band}.pdf")
            kpi_path = self.report_path
            logger.info("Report and kpi_path :{kpi_path}".format(kpi_path=kpi_path))
            kpi_csv = lf_kpi_csv.lf_kpi_csv(_kpi_path=kpi_path,
                                            _kpi_test_rig=test_rig,
                                            _kpi_test_tag=test_tag,
                                            _kpi_dut_hw_version=dut_hw_version,
                                            _kpi_dut_sw_version=dut_sw_version,
                                            _kpi_dut_model_num=dut_model_num,
                                            _kpi_dut_serial_num=dut_serial_num,
                                            _kpi_test_id=test_id)

            current_time = time.strftime("%Y-%m-%d-%H-%M-%S", time.localtime())
            csv_outfile = "_{}-test_l3.csv".format(current_time)
            csv_outfile = report.file_add_path(csv_outfile)
            logger.info("csv output file : {}".format(csv_outfile))

            # TODO: Add try/except if fails
            self.multicast_test_obj = multicast_test.L3VariableTime(endp_types=self.endp_types,
                                                                    args="",
                                                                    tos=self.mc_tos,
                                                                    side_b=self.upstream_port,
                                                                    side_a=None,
                                                                    radio_name_list=[],
                                                                    number_of_stations_per_radio_list=self.num_sta_per_radio_list,
                                                                    ssid_list=self.ssid_list,
                                                                    ssid_password_list=self.ssid_password_list,
                                                                    ssid_security_list=self.ssid_security_list,
                                                                    wifi_mode_list=self.wifi_mode_list,
                                                                    enable_flags_list=[],
                                                                    station_lists=self.station_lists,
                                                                    name_prefix="LT-",
                                                                    outfile=csv_outfile,
                                                                    reset_port_enable_list=[],
                                                                    reset_port_time_min_list=[],
                                                                    reset_port_time_max_list=[],
                                                                    side_a_min_rate=[side_a_min],
                                                                    side_b_min_rate=[side_b_min],
                                                                    side_a_min_pdu=[side_a_pdu],
                                                                    side_b_min_pdu=[side_b_pdu],
                                                                    rates_are_totals=True,
                                                                    mconn=1,
                                                                    attenuators=[],
                                                                    atten_vals=[-1],
                                                                    number_template="00",
                                                                    test_duration=str(self.multicast_test_duration) + "s",
                                                                    polling_interval="5s",
                                                                    lfclient_host=self.host,
                                                                    lfclient_port=self.port,
                                                                    debug=True,
                                                                    kpi_csv=kpi_csv,
                                                                    no_cleanup=True,
                                                                    use_existing_station_lists=True,
                                                                    existing_station_lists=self.user_query[0] if self.real else self.station_lists,
                                                                    wait_for_ip_sec="120s",
                                                                    ap_read=False,
                                                                    ap_module=None,
                                                                    ap_test_mode=True,
                                                                    ap_ip="",
                                                                    ap_user="lanforge",
                                                                    ap_passwd="lanforge",
                                                                    ap_scheme="serial",
                                                                    ap_serial_port='/dev/ttyUSB0',
                                                                    ap_ssh_port='1025',
                                                                    ap_telnet_port='23',
                                                                    ap_serial_baud="115200",
                                                                    ap_if_2g="wl0",
                                                                    ap_if_5g="wl1",
                                                                    ap_if_6g="wl2",
                                                                    ap_report_dir="",
                                                                    ap_file=None,
                                                                    ap_band_list=['2g', '5g', '6g'],
                                                                    key_mgmt_list=[],
                                                                    pairwise_list=[],
                                                                    group_list=[],
                                                                    psk_list=[],
                                                                    wep_key_list=[],
                                                                    ca_cert_list=[],
                                                                    eap_list=[],
                                                                    identity_list=[],
                                                                    anonymous_identity_list=[],
                                                                    phase1_list=[],
                                                                    phase2_list=[],
                                                                    passwd_list=[],
                                                                    pin_list=[],
                                                                    pac_file_list=[],
                                                                    private_key_list=[],
                                                                    pk_password_list=[],
                                                                    hessid_list=[],
                                                                    realm_list=[],
                                                                    client_cert_list=[],
                                                                    imsi_list=[],
                                                                    milenage_list=[],
                                                                    domain_list=[],
                                                                    roaming_consortium_list=[],
                                                                    venue_group_list=[],
                                                                    network_type_list=[],
                                                                    ipaddr_type_avail_list=[],
                                                                    network_auth_type_list=[],
                                                                    anqp_3gpp_cell_net_list=[],
                                                                    ieee80211w_list=[],
                                                                    interopt_mode=True,
                                                                    test_name=self.test_name,
                                                                    dowebgui=self.dowebgui,
                                                                    ip=self.host,
                                                                    result_dir=self.result_dir)
            # no L3 pre cleanup: global sweep breaks parallel QoS test

            logger.info("Create stations or use the provided station list to build the multicast cross connections")
            # building the endpoints
            self.multicast_test_obj.build()
            time.sleep(20)
            if not self.multicast_test_obj.passes():
                logger.critical("build step failed")
                logger.critical(self.multicast_test_obj.get_fail_message())
                if (conn):
                    conn.send([[], [], False])
                return
            logger.info("Start the Multicast test")
            # TODO: Check return value of start()
            self.multicast_test_obj.start(False, checkpoint_event=checkpoint_event, resume_event=resume_event)
            # csv_results_file = self.multicast_test_obj.get_results_csv()
            self.multicast_test_obj.get_results_csv()
            report.set_title("Multicast Test")
            report.build_banner_cover()
            report.start_content_div2()
            # set dut information for reporting
            self.multicast_test_obj.set_dut_info(dut_model_num=dut_model_num, dut_hw_version=dut_hw_version,
                                                 dut_sw_version=dut_sw_version, dut_serial_num=dut_serial_num)
            self.multicast_test_obj.set_report_obj(report=report)
            # generate report
            self.multicast_test_obj.generate_report()
            # generate html and pdf
            report.write_report_location()
            report.write_html_with_timestamp()
            report.write_index_html()
            if platform.system() == 'Linux':
                report.write_pdf_with_timestamp(_page_size='A3', _orientation='Landscape')

            if not self.multicast_test_obj.passes():
                logger.warning("Multicast test completed with failures")
                logger.warning(self.multicast_test_obj.get_fail_message())
            # post cleanup this test's own multicast endpoints only
            self.multicast_test_obj.multicast_profile.cleanup()
            if self.multicast_test_obj.passes():
                logger.info("Multicast Test passed. All connections showed an increase in received bytes")
            tos_list = ['VI', 'VO', 'BK', 'BE']
            for tos in tos_list:
                if (tos != mc_tos):
                    self.multicast_test_obj.client_dict_A[tos]['ul_A'] = None
                    self.multicast_test_obj.client_dict_A[tos]['dl_A'] = None

                    self.multicast_test_obj.client_dict_B[tos]['ul_B'] = None
                    self.multicast_test_obj.client_dict_B[tos]['dl_B'] = None

            self.multicast_test_status = True
            if (conn):
                conn.send(
                    [
                        self.multicast_test_obj.client_dict_A,
                        self.multicast_test_obj.client_dict_B,
                        True
                    ]
                )
        except Exception as e:
            # traceback.print_exc()
            logging.exception(e)
            if (conn):
                conn.send(
                    [
                        [],
                        [],
                        False
                    ]
                )

    def build_http_graph(self, dataset, xaxis_name, graph_title, graph_image_name, color, what):
        """Build a legacy PNG bar graph of per-client HTTP results for the combined mixed traffic report."""
        if self.http_obj.client_type == "Real":
            clients = self.http_obj.devices_list
        else:
            clients = self.http_obj.station_list[0]
        dataset = self.http_obj.align_to_labels(dataset, clients, what)
        graph = lf_graph.lf_bar_graph_horizontal(_data_set=[dataset],
                                                 _xaxis_name=xaxis_name,
                                                 _yaxis_name="Client names",
                                                 _yaxis_categories=[i for i in clients],
                                                 _yaxis_label=[i for i in clients],
                                                 _yaxis_step=1,
                                                 _yticks_font=8,
                                                 _yticks_rotation=None,
                                                 _graph_title=graph_title,
                                                 _title_size=16,
                                                 _figsize=(18, len(clients) * .5 + 4),
                                                 _legend_loc="best",
                                                 _legend_box=(1.0, 1.0),
                                                 _color_name=[color],
                                                 _show_bar_value=True,
                                                 _enable_csv=True,
                                                 _graph_image_name=graph_image_name, _color_edge=['black'],
                                                 _color=[color],
                                                 _label=['Download'])
        return graph.build_bar_graph_horizontal()

    def reached_checkpoint(self, test_label, checkpoint_event=None, resume_event=None):
        """Signal CXs started, then wait to continue. No-op unless --port_reset runs with --parallel."""
        if checkpoint_event is not None:
            logger.info("{} checkpoint reached at {}".format(test_label, datetime.datetime.now()))
            checkpoint_event.set()
        if resume_event is not None:
            resume_event.wait()

    def post_checkpoint_function(self):
        clr_enp_data = {"endp_name": "all"}
        clr_cx_data = {"cx_name": "all"}
        logger.info("clearing CXs data")
        self.json_post("cli-json/clear_cx_counters", clr_cx_data)
        self.json_post("cli-json/clear_endp_counters", clr_enp_data)

    def port_reset_test(self, port_reset_args=None, conn=None):
        try:
            self.port_reset_test_obj = lf_port_reset_test.PortResetTest(lf_host=self.host,
                                                                        lf_port=self.port,
                                                                        lf_user=self.lf_username,
                                                                        lf_password=self.lf_password,
                                                                        instance_name="mt_port_reset_inst",
                                                                        config_name="mt_port_reset_cfg",
                                                                        upstream="",
                                                                        duration="",
                                                                        upload_speed="",
                                                                        download_speed="",
                                                                        dut=self.dut_model,
                                                                        pull_report=self.pull_report,
                                                                        local_lf_report_dir=self.report_path,
                                                                        port_reset_args=port_reset_args)
            self.port_reset_test_obj.setup()
            logger.info("Port Reset test started at {}".format(datetime.datetime.now()))
            self.port_reset_test_obj.run()
            logger.info("Port Reset test finished at {}, LANforge report location: {}".format(
                datetime.datetime.now(), self.port_reset_test_obj.lf_report_dir))
            self.port_reset_test_status = True
            if conn:
                conn.send([self.port_reset_test_obj, True])
        except BaseException as e:
            # BaseException: cv_test_manager may call exit(1); log why Port Reset is missing
            logger.error("Port Reset test failed at {}: {!r}".format(datetime.datetime.now(), e))
            logging.exception(e)
            self.port_reset_test_status = False
            if conn:
                conn.send(['', False])

    def station_info(self):
        """Read back the scenario's virtual stations from /port/list, excluding real devices."""
        self.sta_info = {
            'station_list': list(),
            'radio_list': list(),
            'ssid_list': list(),
            'key_list': list(),
            'security_list': list(),
            'band_list': list()
        }
        real_device_ports = set(self.base_interop_profile.get_devices())
        real_device_resources = self._real_device_resources()

        response = super().json_get(
            "/port/list?fields=_links,parent+dev,ssid,alias,device,port+type,key/phrase,security,channel")
        if response and 'interfaces' in response:
            for x in range(len(response['interfaces'])):
                for interface_name, interface_details in response['interfaces'][x].items():
                    if not isinstance(interface_details, dict):
                        logger.debug("Non-dictionary entry: {}".format(interface_name))
                        continue
                    if interface_name in real_device_ports or self._port_resource(interface_name) in real_device_resources:
                        logger.debug("Skipping real device port: {}".format(interface_name))
                        continue
                    alias = interface_details.get('alias')
                    if interface_details.get('port type') != "WIFI-STA" or not alias:
                        continue
                    # Append every field unconditionally so the lists stay index-aligned
                    ssid = interface_details.get('ssid') or ''
                    self.sta_info['station_list'].append(interface_name)
                    self.sta_info['ssid_list'].append(ssid)
                    self.sta_info['key_list'].append(interface_details.get('key/phrase') or '')
                    self.sta_info['security_list'].append(interface_details.get('security') or '')
                    self.sta_info['radio_list'].append(interface_details.get('parent dev') or '')
                    self.sta_info['band_list'].append(self.band_for_port(interface_details))

        # Keep per-band station counts for the QoS test (a scenario can span bands)
        band_counts = {}
        for station_band in self.sta_info['band_list']:
            band_counts[station_band] = band_counts.get(station_band, 0) + 1
        self.sta_info['band_counts'] = band_counts
        self.sta_info['bands'] = [b for b in ('2.4G', '5G', '6G') if b in band_counts]

        # Downstream code expects a single band; use the most common one, ignoring '-'
        real_bands = {b: n for b, n in band_counts.items() if b != '-'}
        self.sta_info['band_list'] = max(real_bands, key=real_bands.get) if real_bands else '-'

        if real_device_ports:
            logger.info("Excluded {} real device port(s) from scenario station discovery: {}".format(len(real_device_ports), sorted(real_device_ports)))
        logger.info("Scenario stations: {}".format(self.sta_info['station_list']))
        logger.info("Scenario radios: {}".format(self.sta_info['radio_list']))
        logger.info("Scenario ssids: {}".format(self.sta_info['ssid_list']))
        logger.info("Scenario securities: {}".format(self.sta_info['security_list']))
        logger.info("Scenario band: {} (stations per band: {})".format(
            self.sta_info['band_list'],
            ", ".join("{} x{}".format(b, n) for b, n in sorted(self.sta_info['band_counts'].items()))))

        return self.sta_info

    @staticmethod
    def parse_wait_time(value):
        """'90', '90s', '5m', '1h' -> seconds. Raises ValueError on invalid or non-positive values."""
        suffixes = {'s': 1, 'S': 1, 'm': 60, 'M': 60, 'h': 3600, 'H': 3600}
        text = str(value).strip()
        try:
            seconds = int(text[:-1]) * suffixes[text[-1]] if text[-1:] in suffixes else int(text)
        except ValueError:
            raise ValueError("'{}' is not a valid time, use e.g. 90, 90s, 5m or 1h".format(value))
        if seconds <= 0:
            raise ValueError("'{}' must be greater than zero".format(value))
        return seconds

    def wait_for_scenario_built(self, cv_test_obj, timeout_sec):
        """Poll "cv is_built" until the scenario is built; returns False on timeout."""
        logger.info("Waiting up to {}s for the Chamber View scenario to be built".format(timeout_sec))
        start = time.time()
        while True:
            cv_test_obj.get_popup_info_and_close()
            if cv_test_obj.get_cv_is_built():
                logger.info("Chamber View scenario built after {:.0f}s".format(time.time() - start))
                return True
            if time.time() - start >= timeout_sec:
                return False
            time.sleep(1)

    def stations_on_band(self, band):
        """Number of stations on this band (from the scenario, else all stations)."""
        counts = self.sta_info.get('band_counts') if isinstance(self.sta_info, dict) else None
        if counts:
            return counts.get(band, 0)
        return self.num_staions if band in (self.band or '') else 0

    def _sta_port_fields(self):
        """{port: {'down', 'ssid'}} for every WIFI-STA port, from a single /port/list read."""
        ports = {}
        response = super().json_get("/port/list?fields=alias,port+type,down,ssid")
        for entry in (response or {}).get('interfaces', []):
            for name, details in entry.items():
                if isinstance(details, dict) and details.get('port type') == "WIFI-STA":
                    ports[name] = {
                        'down': bool(details.get('down', True)),
                        'ssid': (details.get('ssid') or '').strip(),
                    }
        return ports

    def _real_device_resources(self):
        """Resource ids ('shelf.resource') of real devices, i.e. not running ct-kernel."""
        resources = set()
        response = super().json_get("/resource/all")
        for entry in self.base_interop_profile._resource_list(response):
            for resource_id, details in entry.items():
                if isinstance(details, dict) and not details.get('ct-kernel', True):
                    resources.add(resource_id)
        return resources

    @staticmethod
    def _port_resource(port_name):
        """'1.2.wlan0' -> '1.2'."""
        return '.'.join(port_name.split('.')[:2])

    def _sta_port_states(self):
        """{port name: is it admin down?} for every WIFI-STA port."""
        return {name: fields['down'] for name, fields in self._sta_port_fields().items()}

    def admin_up_stations(self, station_list, attempts=25, settle_sec=5):
        """Admin up scenario stations with retries; returns the ones that never came up."""
        pending = list(station_list)
        for attempt in range(1, attempts + 1):
            states = self._sta_port_states()

            missing = [sta for sta in pending if sta not in states]
            if missing:
                logger.warning("{} station(s) are not on the system, not admin upping: {}{}".format(
                    len(missing), missing[:5], " ..." if len(missing) > 5 else ""))

            for sta in pending:
                if sta in states:
                    self.admin_up(sta)

            time.sleep(settle_sec)

            # A missing station counts as pending; the scenario may still be rebuilding
            states = self._sta_port_states()
            pending = [sta for sta in pending if states.get(sta, True)]

            if not pending:
                # Return early once all stations are up
                logger.info("All {} scenario station(s) admin up".format(len(station_list)))
                return []
            if attempt < attempts:
                logger.info("{} station(s) still down after attempt {}/{}; retrying admin up".format(
                    len(pending), attempt, attempts))

        # Not fatal: wait_for_ip() runs next and gives slow stations longer.
        logger.warning("{} of {} station(s) still down after {} attempts, continuing: {}{}".format(
            len(pending), len(station_list), attempts, pending[:10],
            " ..." if len(pending) > 10 else ""))
        return pending

    def wait_for_scenario_stations(self, timeout_sec=120, settle_polls=2, poll_sec=2):
        """Wait for the scenario's station list to settle with SSIDs; returns False on timeout."""
        deadline = time.time() + timeout_sec
        previous = None
        previous_blank = None
        stable = 0
        # Skip real devices; an unassociated one never gets an SSID
        real_device_resources = self._real_device_resources()
        if real_device_resources:
            logger.info("Not waiting on real device resource(s): {}".format(sorted(real_device_resources)))
        while True:
            ports = {name: fields for name, fields in self._sta_port_fields().items()
                     if self._port_resource(name) not in real_device_resources}
            current = sorted(ports)
            blank = [name for name in current if not ports[name]['ssid']]

            if current and current == previous and not blank:
                stable += 1
                if stable >= settle_polls:
                    logger.info("Scenario stations settled: {} station port(s)".format(len(current)))
                    return True
            else:
                if previous is not None and current != previous:
                    logger.info("Scenario stations still changing ({} -> {} port(s))".format(
                        len(previous), len(current)))
                elif blank and len(blank) != previous_blank:
                    # Only on change, so a slow build does not fill the log.
                    logger.info("Waiting for SSID on {} of {} station(s): {}".format(
                        len(blank), len(current), blank))
                stable = 0

            previous = current
            previous_blank = len(blank)
            if time.time() >= deadline:
                if blank:
                    logger.warning("{} of {} station(s) still had no SSID after {}s; continuing "
                                   "(band may read '-'): {}".format(len(blank), len(current), timeout_sec, blank))
                else:
                    logger.warning("Scenario stations had not settled after {}s; continuing with "
                                   "{} station port(s)".format(timeout_sec, len(current)))
                return False
            time.sleep(poll_sec)

    def wait_for_station_ips(self, station_list, timeout_sec=300, poll_sec=2):
        """Wait until every station has an IPv4, one /port/list read per poll; False on timeout."""
        waiting_states = ("0.0.0.0", "NA", "", "DELETED", "AUTO")
        deadline = time.time() + timeout_sec
        previous_pending = None
        while True:
            pending = list(station_list)
            read_ok = False
            try:
                response = super().json_get("/port/list?fields=alias,ip,port+type")
                ips = {}
                for entry in (response or {}).get('interfaces', []):
                    for name, details in entry.items():
                        if isinstance(details, dict):
                            ips[name] = str(details.get('ip') or '')
                pending = [sta for sta in station_list if ips.get(sta, '') in waiting_states]
                read_ok = True
            except (OSError, http.client.HTTPException) as e:
                # URLError, ConnectionError and RemoteDisconnected all land here.
                logger.warning("Could not read station IPs from LANforge ({}); retrying".format(e))

            if not pending:
                return True
            if read_ok:
                if len(pending) != previous_pending:
                    # Only on change, so a slow DHCP server does not fill the log.
                    logger.info("Waiting for IP on {} of {} station(s): {}".format(
                        len(pending), len(station_list), pending))
                previous_pending = len(pending)
            if time.time() >= deadline:
                logger.warning("{} of {} station(s) still had no IP after {}s: {}".format(
                    len(pending), len(station_list), timeout_sec, pending))
                return False
            time.sleep(poll_sec)

    @staticmethod
    def band_for_port(interface_details):
        """Work out a station's band from its channel, falling back to the SSID."""
        channel = str(interface_details.get('channel') or '').strip()
        # 6E channels may carry an 'e' suffix (e.g. "1e"), which decides the band
        if channel[-1:] in ('e', 'E'):
            return '6G'
        try:
            channel = int(channel)
        except (TypeError, ValueError):
            channel = None

        if channel is not None and channel > 0:
            if channel <= 14:
                return '2.4G'
            # realm.py maps 6E channels from 191 (5955 MHz) upwards.
            return '5G' if channel < 191 else '6G'

        ssid = interface_details.get('ssid') or ''
        if '2G' in ssid or '2g' in ssid:
            return '2.4G'
        if '5G' in ssid or '5g' in ssid:
            return '5G'
        if '6G' in ssid or '6g' in ssid:
            return '6G'
        return '-'

    @staticmethod
    def security_flag_for(security_str):
        """Map a /port/list security string to the add_sta flag name currently set."""
        if not security_str:
            return None
        security_str = security_str.lower()
        if 'wpa3' in security_str:
            return 'use-wpa3'
        if 'wpa2' in security_str:
            return 'wpa2_enable'
        if 'wep' in security_str:
            return 'wep_enable'
        if 'owe' in security_str:
            return 'use-owe'
        if 'wpa' in security_str:
            return 'wpa_enable'
        return None

    def generate_all_report(self, iot_summary=None):
        logger.info("Generate the Mixed Traffic report with all tests")
        mode = "Parallel" if self.parallel else "Serial"
        title = "Mixed Traffic Test Including IoT Devices" if iot_summary else "Mixed Traffic Test"
        self.lf_report_mt.set_title(f"{title} ({mode})")
        self.lf_report_mt.build_banner()
        virtual_sta_count = len(self.station_list)
        windows_count = self.base_interop_profile.windows
        linux_count = self.base_interop_profile.linux
        mac_count = self.base_interop_profile.mac
        android_count = self.base_interop_profile.android
        ios_count = self.base_interop_profile.ios
        test_setup_info = {
            "DUT Model": self.dut_model,
            "DUT Firmware": self.dut_firmware,
            "SSID": self.ssid,
            "Security": self.security,
            "No of Devices": f"{len(self.user_query[0]) if self.real else len(self.station_list)} (Virtual Clients: {virtual_sta_count}, Windows: {windows_count}, Linux: {linux_count}, Mac: {mac_count}, Android: {android_count} ,iOS: {ios_count})",  # noqa: E501
            "Test Duration (HH:MM:SS)": self.time_formate}
        if self.port_reset and self.port_reset_args:
            test_setup_info["Port Reset Duration (ms)"] = self.port_reset_args.get("duration")
            test_setup_info["Port Reset Duration Min (ms)"] = self.port_reset_args.get("duration_min")
            test_setup_info["Port Reset Duration Max (ms)"] = self.port_reset_args.get("duration_max")
            test_setup_info["Port Reset Batch Size"] = self.port_reset_args.get("batch_size")
        self.lf_report_mt.set_table_title("Test Setup Information")
        self.lf_report_mt.build_table_title()
        if iot_summary:
            test_setup_info = with_iot_params_in_table(test_setup_info, iot_summary)
        self.lf_report_mt.test_setup_table(test_setup_data=test_setup_info, value="Overall Setup Info For all Tests")
        # setting object for the mixed traffic
        if iot_summary:
            self.lf_report_mt.set_obj_html(
                _obj_title="Objective",
                _obj=(
                    "The Candela Mixed Traffic Test Including IoT Devices is designed to evaluate an Access Point’s "
                    "performance and stability when handling diverse traffic types across both Real clients "
                    "(Android, Windows, Linux, iOS) and IoT devices (controlled via Home Assistant). "

                    "For Real clients, the test runs multiple traffic types such as QoS, FTP, HTTP, Multicast, "
                    "and Ping in series or parallel, measuring the AP’s ability to sustain performance and stability "
                    "while ensuring all clients can run the selected traffic without degradation. "

                    "For IoT clients, the test concurrently executes device-specific actions (e.g., camera streaming, "
                    "switch toggling, lock/unlock) during mixed traffic operation and monitors success rate, latency, "
                    "and failure rate. The goal is to validate that the AP can reliably manage heterogeneous traffic "
                    "conditions for Real clients while maintaining consistent responsiveness and control of IoT devices."
                )
            )
        else:
            self.lf_report_mt.set_obj_html(
                _obj_title="Objective",
                _obj=(
                    "The Candela mixed traffic test is designed to measure the access point performance and stability by "
                    "running multiple traffic on real clients like Android, Linux, Windows, and IOS connected to the access "
                    "point. This test allows the user to choose multiple types of traffic like client capacity test, web "
                    "browser test, video streaming test, ping test. Along with the performance measurements are client "
                    "connection times, Station 4-Way Handshake time, DHCP times, and more. The expected behavior is for the "
                    "AP to be able to handle all types of traffic on the several stations (within the limitations of the AP "
                    "specs) and make sure all clients can run all types of traffic."
                )
            )
        self.lf_report_mt.build_objective()
        self.lf_report_mt.set_table_title("Traffic Details")
        self.lf_report_mt.build_table_title()
        test_duration = {'1': "", '2': "", '3': "", '4': "", '5': ""}
        ping_test_status = ''
        qos_test_status = ''
        ftp_test_status = ''
        http_test_status = ''
        multicast_test_status = ''
        if self.tests:
            for test_option in self.tests:
                if test_option == '1':
                    if self.test_duration:
                        self.test_duration1 = self.convert_seconds(self.test_duration)
                    else:
                        self.test_duration1 = self.convert_seconds(self.ping_test_duration)

                    if (self.ping_test_status):
                        ping_test_status = 'Executed'
                    else:
                        ping_test_status = 'Not Executed'

                if test_option == '2':
                    if self.test_duration:
                        if self.qos_serial_run:
                            self.test_duration1 = self.convert_seconds(self.test_duration * len(self.qos_tos_list))
                        else:
                            self.test_duration1 = self.convert_seconds(self.test_duration)
                    else:
                        if self.qos_serial_run:
                            self.test_duration1 = self.convert_seconds(self.qos_test_duration * len(self.qos_tos_list))
                        else:
                            self.test_duration1 = self.convert_seconds(self.qos_test_duration)

                    if (self.qos_test_status):
                        qos_test_status = 'Executed'
                    else:
                        qos_test_status = 'Not Executed'

                if test_option == '3':
                    if self.test_duration:
                        self.test_duration1 = self.convert_seconds(self.test_duration)
                    else:
                        self.test_duration1 = self.convert_seconds(self.ftp_test_duration)

                    if (self.ftp_test_status):
                        ftp_test_status = 'Executed'
                    else:
                        ftp_test_status = 'Not Executed'

                if test_option == '4':
                    if self.test_duration:
                        self.test_duration1 = self.convert_seconds(self.test_duration)
                    else:
                        self.test_duration1 = self.convert_seconds(self.http_test_duration)

                    if (self.http_test_status):
                        http_test_status = 'Executed'
                    else:
                        http_test_status = 'Not Executed'

                if test_option == '5':
                    if self.test_duration:
                        self.test_duration1 = self.convert_seconds(self.test_duration)
                    else:
                        self.test_duration1 = self.convert_seconds(self.multicast_test_duration)

                    if (self.multicast_test_status):
                        multicast_test_status = 'Executed'
                    else:
                        multicast_test_status = 'Not Executed'
                test_duration[test_option] = self.test_duration1

            df = pd.DataFrame({
                "Sno": [1, 2, 3, 4, 5],
                "Test Cases": ['Ping Test', 'Quality Of Service(QOS) Test {}'.format(self.qos_tos_list),
                               'FTP Test', 'HTTP Test', 'Multicast Test'],
                "Test Duration ": [test_duration['1'], test_duration['2'], test_duration['3'],
                                   test_duration['4'], test_duration['5']],
                "Test Status": [ping_test_status, qos_test_status, ftp_test_status, http_test_status, multicast_test_status]
            })
            self.lf_report_mt.set_table_dataframe(df)
            self.lf_report_mt.build_table()

            port_reset_lf_report_dir = getattr(self.port_reset_test_obj, 'lf_report_dir', None)
            port_reset_missing_reason = None
            if self.port_reset and self.port_reset_args and not self.port_reset_test_status:
                port_reset_missing_reason = "The Port Reset test did not complete; see the console log for the error."
            elif self.port_reset and self.port_reset_args and not port_reset_lf_report_dir:
                port_reset_missing_reason = "The Port Reset test ended without LANforge reporting a report location."
            elif self.port_reset and self.port_reset_args and not self.pull_report:
                port_reset_missing_reason = ("The Port Reset report was left on LANforge at {}; run with --pull_report "
                                             "to include its stats here.".format(port_reset_lf_report_dir))
            if port_reset_missing_reason:
                logger.error("Port Reset stats are not in the report: {}".format(port_reset_missing_reason))
                self.lf_report_mt.set_obj_html(_obj_title="Port Reset Test", _obj=port_reset_missing_reason)
                self.lf_report_mt.build_objective()
            elif self.port_reset and self.port_reset_test_status and port_reset_lf_report_dir:
                # Port Reset stats image reporting in mixed traffic, shown before the individual test reports
                port_reset_report_dir = os.path.join(self.report_path, os.path.basename(port_reset_lf_report_dir))
                port_reset_kpi_image = None
                if os.path.isdir(port_reset_report_dir):
                    for fname in sorted(os.listdir(port_reset_report_dir)):
                        if fname.lower().endswith(".png") and "kpi" in fname.lower() and "print" not in fname.lower():
                            port_reset_kpi_image = os.path.join(port_reset_report_dir, fname)
                            break
                if port_reset_kpi_image:
                    self.lf_report_mt.set_obj_html(_obj_title="Port Reset Test", _obj="")
                    self.lf_report_mt.build_objective()
                    self.lf_report_mt.set_table_title("Port Reset Stats")
                    self.lf_report_mt.build_table_title()
                    port_reset_image_name = os.path.basename(port_reset_kpi_image)
                    shutil.copy(port_reset_kpi_image, os.path.join(self.report_path, port_reset_image_name))
                    self.lf_report_mt.set_graph_image(port_reset_image_name)
                    self.lf_report_mt.build_graph()
                else:
                    logger.warning("Port Reset KPI image not found in {}".format(port_reset_report_dir))
                    self.lf_report_mt.set_obj_html(
                        _obj_title="Port Reset Test",
                        _obj="The Port Reset report was pulled, but no KPI chart was found in {}.".format(port_reset_report_dir))
                    self.lf_report_mt.build_objective()

            if "1" in self.tests and self.ping_test_status:
                # 1.Ping test reporting in mixed traffic
                self.lf_report_mt.set_obj_html(_obj_title="1. Ping Test", _obj="")
                self.lf_report_mt.build_objective()
                self.lf_report_mt.set_table_title("Test Configuration")
                self.lf_report_mt.build_table_title()
                ping_test_config_df = {"IP / Website": self.target}
                self.lf_report_mt.test_setup_table(test_setup_data=ping_test_config_df, value="Test Setup Information")
                self.lf_report_mt.set_table_title('Packets sent vs packets received vs packets dropped')
                self.lf_report_mt.build_table_title()
                x_fig_size = 15
                y_fig_size = len(self.ping_test_obj.device_names) * .5 + 4
                graph = lf_graph.lf_bar_graph_horizontal(
                    _data_set=[self.ping_test_obj.packets_dropped, self.ping_test_obj.packets_received, self.ping_test_obj.packets_sent],
                    _xaxis_name='Packets Count',
                    _yaxis_name='Wireless Clients',
                    _label=['Packets Loss', 'Packets Received', 'Packets Sent'],
                    _graph_image_name='Packets sent vs received vs dropped',
                    _yaxis_label=self.ping_test_obj.report_names,
                    _yaxis_categories=self.ping_test_obj.report_names,
                    _yaxis_step=1,
                    _yticks_font=8,
                    _graph_title='Packets sent vs received vs dropped',
                    _title_size=16,
                    _color=['lightgrey', 'orange', 'steelblue'],
                    _color_edge=['black'],
                    _bar_height=0.15,
                    _figsize=(x_fig_size, y_fig_size),
                    _legend_loc="best",
                    _legend_box=(1.0, 1.0),
                    _dpi=96,
                    _show_bar_value=False,
                    _enable_csv=True,
                    _color_name=['lightgrey', 'orange', 'steelblue'])
                graph_png = graph.build_bar_graph_horizontal()
                logger.debug("Ping Test Graph-1: {}".format(graph_png))
                self.lf_report_mt.set_graph_image(graph_png)
                self.lf_report_mt.move_graph_image()
                self.lf_report_mt.set_csv_filename(graph_png)
                self.lf_report_mt.move_csv_file()
                self.lf_report_mt.build_graph()
                if self.dowebgui and self.get_live_view:

                    for floor in range(int(self.total_floors)):
                        # Construct expected image paths
                        packet_sent_image = os.path.join(self.result_dir, "live_view_images", f"{self.test_name}_ping_packet_sent_{floor + 1}.png")
                        packet_recv_image = os.path.join(self.result_dir, "live_view_images", f"{self.test_name}_ping_packet_recv_{floor + 1}.png")
                        packet_loss_image = os.path.join(self.result_dir, "live_view_images", f"{self.test_name}_ping_packet_loss_{floor + 1}.png")

                        # Wait for all required images to be generated (up to timeout)
                        timeout = 120  # seconds
                        start_time = time.time()

                        while not (os.path.exists(packet_sent_image) and os.path.exists(packet_recv_image) and os.path.exists(packet_loss_image)):
                            if time.time() - start_time > timeout:
                                print(f"Timeout: Heatmap images for floor {floor + 1} not found within {timeout} seconds.")
                                break
                            time.sleep(1)

                        self.lf_report_mt.set_custom_html("<h2>Ping Packet Sent vs Recevied vs Lost: </h2>")
                        self.lf_report_mt.build_custom()

                        # Generate report sections for each image if it exists
                        for image_path in [packet_sent_image, packet_recv_image, packet_loss_image]:
                            if os.path.exists(image_path):
                                self.lf_report_mt.set_custom_html(f'<img src="file://{image_path}"  style="width:1200px; height:800px;"></img>')
                                self.lf_report_mt.build_custom()
                dataframe1 = pd.DataFrame({
                    'Wireless Client': self.ping_test_obj.device_names,
                    'MAC': self.ping_test_obj.device_mac,
                    'Channel': self.ping_test_obj.device_channels,
                    'SSID': self.ping_test_obj.device_ssid,
                    'Mode': self.ping_test_obj.device_modes,
                    'Packets Sent': self.ping_test_obj.packets_sent,
                    'Packets Received': self.ping_test_obj.packets_received,
                    'Packets Loss': self.ping_test_obj.packets_dropped})
                self.lf_report_mt.set_table_dataframe(dataframe1)
                self.lf_report_mt.build_table()
                self.lf_report_mt.set_table_title('Ping Latency Graph')
                self.lf_report_mt.build_table_title()
                # the graph can't plot the text 'NA', so failed-ping devices show as 0 here;
                # the Latency table below keeps 'NA' for those devices
                plot_min = [0.0 if min_val == 'NA' else min_val for min_val in self.ping_test_obj.device_min]
                plot_avg = [0.0 if avg_val == 'NA' else avg_val for avg_val in self.ping_test_obj.device_avg]
                plot_max = [0.0 if max_val == 'NA' else max_val for max_val in self.ping_test_obj.device_max]
                graph = lf_graph.lf_bar_graph_horizontal(
                    _data_set=[plot_min, plot_avg, plot_max],
                    _xaxis_name='Time (ms)',
                    _yaxis_name='Wireless Clients',
                    _label=['Min Latency (ms)', 'Average Latency (ms)', 'Max Latency (ms)'],
                    _graph_image_name='Ping Latency per client',
                    _yaxis_label=self.ping_test_obj.report_names,
                    _yaxis_categories=self.ping_test_obj.report_names,
                    _yaxis_step=1,
                    _yticks_font=8,
                    _graph_title='Ping Latency per client',
                    _title_size=16,
                    _color=['lightgrey', 'orange', 'steelblue'],
                    _color_edge='black',
                    _bar_height=0.15,
                    _figsize=(x_fig_size, y_fig_size),
                    _legend_loc="best",
                    _legend_box=(1.0, 1.0),
                    _dpi=96,
                    _show_bar_value=False,
                    _enable_csv=True,
                    _color_name=['lightgrey', 'orange', 'steelblue'])
                graph_png = graph.build_bar_graph_horizontal()
                logger.debug("Ping Test Graph-2: {}".format(graph_png))
                self.lf_report_mt.set_graph_image(graph_png)
                self.lf_report_mt.move_graph_image()
                self.lf_report_mt.set_csv_filename(graph_png)
                self.lf_report_mt.move_csv_file()
                self.lf_report_mt.build_graph()
                dataframe2 = pd.DataFrame({
                    'Wireless Client': self.ping_test_obj.device_names,
                    'MAC': self.ping_test_obj.device_mac,
                    'Channel': self.ping_test_obj.device_channels,
                    'SSID': self.ping_test_obj.device_ssid,
                    'Mode': self.ping_test_obj.device_modes,
                    'Min Latency (ms)': self.ping_test_obj.device_min,
                    'Average Latency (ms)': self.ping_test_obj.device_avg,
                    'Max Latency (ms)': self.ping_test_obj.device_max})
                self.lf_report_mt.set_table_dataframe(dataframe2)
                self.lf_report_mt.build_table()

                # only show the NA caveat when at least one device actually has NA latency
                if ('NA' in self.ping_test_obj.device_min):
                    self.lf_report_mt.set_text(
                        "Note: Stations which are not reachable to the internet, and the ping failed to receive any packets, "
                        "resulting in 100% packet loss. Hence, the latency is reported as NA.")
                    self.lf_report_mt.build_text_simple()
            if "2" in self.tests and self.qos_test_status:
                # 2.QOS test reporting in mixed traffic
                self.lf_report_mt.set_obj_html(_obj_title="2. Quality Of Service(QOS) Test", _obj="")
                self.lf_report_mt.build_objective()
                self.lf_report_mt.set_table_title("Test Configuration")
                self.lf_report_mt.build_table_title()
                qos_obj = None
                if self.real:
                    qos_obj = self.qos_test_obj
                if self.virtual:
                    qos_obj = self.throughput_qos_obj
                qos_test_config_df = {
                    "Protocol": (qos_obj.traffic_type.strip("lf_")).upper(),
                    "Traffic Direction": qos_obj.direction,
                    "Security": self.security,
                    "TOS": self.qos_tos_list,
                    "Per TOS Load": self.load}
                self.lf_report_mt.test_setup_table(test_setup_data=qos_test_config_df, value="Test Setup Information")
                if self.qos_serial_run:
                    result_list = [self.result1, self.result2, self.result3, self.result4]
                    for res, tos in zip(result_list, self.qos_tos_list):
                        if res:
                            self.data_set, self.load, res1 = qos_obj.generate_graph_data_set(res)
                            qos_obj.tos = tos
                            if self.virtual:
                                qos_obj.generate_individual_graph(res1, self.lf_report_mt)
                            else:
                                qos_obj.generate_individual_graph(res1, self.lf_report_mt, qos_obj.connections_download_avg, qos_obj.connections_upload_avg, qos_obj.avg_drop_a, qos_obj.avg_drop_b)
                else:
                    df_throughput = pd.DataFrame(self.res["throughput_table_df"])
                    self.lf_report_mt.set_table_dataframe(df_throughput)
                    self.lf_report_mt.set_table_title(
                        f"Overall observed average {qos_obj.direction.lower()} throughput for all TOS i.e BK | BE | Video (VI) | Voice (VO)")
                    self.lf_report_mt.build_table_title()
                    graph = lf_graph.lf_bar_graph(_data_set=self.data_set,
                                                  _xaxis_name="Load per Type of Service",
                                                  _yaxis_name="Throughput (Mbps)",
                                                  _xaxis_categories=["BK,BE,VI,VO"],
                                                  _xaxis_label=['1 Mbps', '2 Mbps', '3 Mbps', '4 Mbps', '5 Mbps'],
                                                  _graph_image_name="tos_",
                                                  _label=["BK", "BE", "VI", "VO"],
                                                  _xaxis_step=1,
                                                  _graph_title=f"Overall observed average {qos_obj.direction.lower()} throughput – BK,BE,VO,VI traffic streams",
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
                    logger.debug("QOS test name of the overall graph : {}".format(graph_png))
                    self.lf_report_mt.set_graph_image(graph_png)
                    self.lf_report_mt.move_graph_image()
                    self.lf_report_mt.set_csv_filename(graph_png)
                    self.lf_report_mt.move_csv_file()
                    self.lf_report_mt.build_graph()
                    # Helpful for testhouse when both QoS and multicast are checked, to avoid generating redundant RSSI heatmaps.
                    multicast_exists = "5" in self.tests and self.get_live_view
                    if self.virtual:
                        qos_obj.generate_individual_graph(self.res, self.lf_report_mt)
                    else:
                        qos_obj.generate_individual_graph(self.res, self.lf_report_mt, qos_obj.connections_download_avg, qos_obj.connections_upload_avg, qos_obj.avg_drop_a,
                                                          qos_obj.avg_drop_b, self.total_floors, multicast_exists)
            if "3" in self.tests and self.ftp_test_status:
                # 3.FTP test reporting in mixed traffic
                self.lf_report_mt.set_obj_html(_obj_title="3. File Transfer Protocol (FTP) Test", _obj="")
                self.lf_report_mt.build_objective()
                self.lf_report_mt.set_table_title("Test Configuration")
                self.lf_report_mt.build_table_title()
                ftp_test_config_df = {
                    "Traffic Direction": self.ftp_test_obj.direction,
                    "File Size": self.ftp_test_obj.file_size,
                    "File Location": "/home/lanforge"}
                self.lf_report_mt.test_setup_table(test_setup_data=ftp_test_config_df, value="Test Setup Information")
                self.lf_report_mt.set_obj_html(_obj_title=f"No.of times file {self.ftp_test_obj.direction}",
                                               _obj=f"The below graph represents number of times a file {self.ftp_test_obj.direction} for each client"
                                               f" (WiFi) traffic.  X-axis shows “No of times file {self.ftp_test_obj.direction}” and Y-axis shows "
                                               f"“Client names“.")
                self.lf_report_mt.build_objective()
                sta_list = ""
                if self.real:
                    sta_list = self.ftp_test_obj.real_client_list1
                elif self.virtual:
                    sta_list = self.station_list
                x_fig_size = 15
                y_fig_size = len(sta_list) * .5 + 4
                graph = lf_graph.lf_bar_graph_horizontal(_data_set=[self.ftp_test_obj.url_data],
                                                         _xaxis_name=f"No of times file {self.ftp_test_obj.direction}",
                                                         _yaxis_name="Client names",
                                                         _yaxis_categories=[i for i in sta_list],
                                                         _yaxis_label=[i for i in sta_list],
                                                         _yaxis_step=1,
                                                         _yticks_font=8,
                                                         _yticks_rotation=None,
                                                         _graph_title=f"No of times file {self.ftp_test_obj.direction} (Count)",
                                                         _title_size=16,
                                                         _figsize=(x_fig_size, y_fig_size),
                                                         _legend_loc="best",
                                                         _legend_box=(1.0, 1.0),
                                                         _color_name=['orange'],
                                                         _show_bar_value=True,
                                                         _enable_csv=True,
                                                         _graph_image_name="ftp_total-url", _color_edge=['black'],
                                                         _color=['orange'],
                                                         _label=[self.ftp_test_obj.direction])
                ftp_graph1 = graph.build_bar_graph_horizontal()
                logger.debug("FTP Graph-1: {}".format(ftp_graph1))
                self.lf_report_mt.set_graph_image(ftp_graph1)
                self.lf_report_mt.move_graph_image()
                self.lf_report_mt.set_csv_filename(ftp_graph1)
                self.lf_report_mt.move_csv_file()
                self.lf_report_mt.build_graph()
                self.lf_report_mt.set_obj_html(_obj_title=f"Average time taken to {self.ftp_test_obj.direction} file ",
                                               _obj=f"The below graph represents average time taken to {self.ftp_test_obj.direction} for each client  "
                                               f"(WiFi) traffic.  X-axis shows “Average time taken to {self.ftp_test_obj.direction} a file ” and Y-axis shows “Client names“.")
                self.lf_report_mt.build_objective()
                graph = lf_graph.lf_bar_graph_horizontal(_data_set=[self.ftp_test_obj.uc_avg],
                                                         _xaxis_name=f"Average time taken to {self.ftp_test_obj.direction} file in ms",
                                                         _yaxis_name="Client names",
                                                         _yaxis_categories=[i for i in sta_list],
                                                         _yaxis_label=[i for i in sta_list],
                                                         _yaxis_step=1,
                                                         _yticks_font=8,
                                                         _yticks_rotation=None,
                                                         _graph_title=f"Average time taken to {self.ftp_test_obj.direction} file",
                                                         _title_size=16,
                                                         _figsize=(x_fig_size, y_fig_size),
                                                         _legend_loc="best",
                                                         _legend_box=(1.0, 1.0),
                                                         _color_name=['steelblue'],
                                                         _show_bar_value=True,
                                                         _enable_csv=True,
                                                         _graph_image_name="ftp_ucg-avg", _color_edge=['black'],
                                                         _color=['steelblue'],
                                                         _label=[self.ftp_test_obj.direction])
                ftp_graph2 = graph.build_bar_graph_horizontal()
                logger.debug("FTP Graph-2: {}".format(ftp_graph2))
                self.lf_report_mt.set_graph_image(ftp_graph2)
                self.lf_report_mt.move_graph_image()
                self.lf_report_mt.set_csv_filename(ftp_graph2)
                self.lf_report_mt.move_csv_file()
                self.lf_report_mt.build_graph()
                if self.dowebgui and self.get_live_view:
                    for floor in range(0, int(self.total_floors)):
                        throughput_image_path = os.path.join(self.result_dir, "live_view_images", f"ftp_{self.test_name}_{floor + 1}.png")
                        timeout = 60  # seconds
                        start_time = time.time()

                        while not (os.path.exists(throughput_image_path)):
                            if time.time() - start_time > timeout:
                                print("Timeout: Images not found within 60 seconds.")
                                break
                            time.sleep(1)
                        while not os.path.exists(throughput_image_path):
                            if os.path.exists(throughput_image_path):
                                break
                        if os.path.exists(throughput_image_path):
                            self.lf_report_mt.set_custom_html('<div style="page-break-before: always;"></div>')
                            self.lf_report_mt.build_custom()
                            self.lf_report_mt.set_custom_html(f'<img src="file://{throughput_image_path}"></img>')
                            self.lf_report_mt.build_custom()
                self.lf_report_mt.set_table_title("Overall Results")
                self.lf_report_mt.build_table_title()
                dataframe = {
                    " Clients": sta_list,
                    " MAC ": self.ftp_test_obj.mac_id_list,
                    " Channel": self.ftp_test_obj.channel_list,
                    " SSID ": self.ftp_test_obj.ssid_list,
                    " Mode": self.ftp_test_obj.mode_list,
                    " No of times File downloaded ": self.ftp_test_obj.url_data,
                    " Time Taken to Download file (ms)": self.ftp_test_obj.uc_avg,
                    " Bytes-rd (Mega Bytes)": self.ftp_test_obj.bytes_rd,
                    " RX RATE (Mbps) ": self.ftp_test_obj.rx_rate
                }
                dataframe1 = pd.DataFrame(dataframe)
                self.lf_report_mt.set_table_dataframe(dataframe1)
                self.lf_report_mt.build_table()
            if "4" in self.tests and self.http_test_status:
                # 4.Http test reporting in mixed traffic
                self.lf_report_mt.set_obj_html(_obj_title="4. Hyper Text Transfer Protocol (HTTP) Test", _obj="")
                self.lf_report_mt.build_objective()
                self.lf_report_mt.set_table_title("Test Configuration")
                self.lf_report_mt.build_table_title()
                http_test_config_df = {"Traffic Direction": "Download",
                                       "File Size": self.http_obj.file_size,
                                       "File location": "/usr/local/lanforge/nginx/html", }
                self.lf_report_mt.test_setup_table(test_setup_data=http_test_config_df, value="Test Setup Information")
                self.lf_report_mt.set_obj_html("No of times file Downloads",
                                               "The below graph represents number of times a file downloads for each client"
                                               ". X- axis shows “No of times file downloads and Y-axis shows "
                                               "Client names.")
                self.lf_report_mt.build_objective()
                http_count_graph = self.build_http_graph(dataset=self.dataset2,
                                                         xaxis_name="No of times file Download",
                                                         graph_title="No of times file Download (Count)",
                                                         graph_image_name="Total-url_http",
                                                         color="orange",
                                                         what="Total URL count")
                logger.debug("Http count graph: {}".format(http_count_graph))
                self.lf_report_mt.set_graph_image(http_count_graph)
                self.lf_report_mt.set_csv_filename(http_count_graph)
                self.lf_report_mt.move_csv_file()
                self.lf_report_mt.move_graph_image()
                self.lf_report_mt.build_graph()
                self.lf_report_mt.set_obj_html("Average time taken to download file ",
                                               "The below graph represents average time taken to download for each client  "
                                               ".  X- axis shows “Average time taken to download a file ” and Y-axis shows "
                                               "Client names.")
                self.lf_report_mt.build_objective()
                http_time_graph = self.build_http_graph(dataset=self.dataset,
                                                        xaxis_name="Average time taken to Download file in ms",
                                                        graph_title="Average time taken to Download file",
                                                        graph_image_name="ucg-avg_http",
                                                        color="steelblue",
                                                        what="Average download time")
                logger.debug("Http time graph: {}".format(http_time_graph))
                self.lf_report_mt.set_graph_image(http_time_graph)
                self.lf_report_mt.set_csv_filename(http_time_graph)
                self.lf_report_mt.move_csv_file()
                self.lf_report_mt.move_graph_image()
                self.lf_report_mt.build_graph()
                if self.dowebgui and self.get_live_view:
                    for floor in range(0, int(self.total_floors)):
                        throughput_image_path = os.path.join(self.result_dir, "live_view_images", f"http_{self.test_name}_{floor + 1}.png")
                        timeout = 60  # seconds
                        start_time = time.time()

                        while not (os.path.exists(throughput_image_path)):
                            if time.time() - start_time > timeout:
                                print("Timeout: Images not found within 60 seconds.")
                                break
                            time.sleep(1)
                        while not os.path.exists(throughput_image_path):
                            if os.path.exists(throughput_image_path):
                                break
                        if os.path.exists(throughput_image_path):
                            self.lf_report_mt.set_custom_html('<div style="page-break-before: always;"></div>')
                            self.lf_report_mt.build_custom()
                            self.lf_report_mt.set_custom_html(f'<img src="file://{throughput_image_path}"></img>')
                            self.lf_report_mt.build_custom()
                self.lf_report_mt.set_table_title("Overall Results")
                self.lf_report_mt.build_table_title()
                dataframe = {
                    " Clients": self.http_obj.devices_list if self.real else self.station_list,
                    " MAC ": self.http_obj.macid_list if self.real else self.http_obj.macid_list,
                    " Channel": self.http_obj.channel_list,
                    " SSID ": self.http_obj.ssid_list,
                    " Mode": self.http_obj.mode_list,
                    " No of times File downloaded ": self.dataset2,
                    " Average time taken to Download file (ms)": self.dataset,
                    " Bytes-rd (Mega Bytes) ": self.dataset1,
                    " Rx Rate (Mbps) ": self.rx_rate
                }
                dataframe1 = pd.DataFrame(dataframe)
                self.lf_report_mt.set_table_dataframe(dataframe1)
                self.lf_report_mt.build_table()
            if "5" in self.tests and self.multicast_test_status:
                # 5.Multicast test reporting in mixed traffic
                self.lf_report_mt.set_obj_html(_obj_title="5. Multicast Test", _obj="")
                self.lf_report_mt.build_objective()
                self.lf_report_mt.set_table_title("Test Configuration")
                self.lf_report_mt.build_table_title()
                if self.multicast_endp_types == "mc_udp":
                    protocol = "UDP"
                elif self.multicast_endp_types == "mc_tcp":
                    protocol = "TCP"
                else:
                    protocol = ""
                tos_list = ['BK', 'BE', 'VI', 'VO']
                self.client_dict_A = self.multicast_test_obj.client_dict_A
                self.client_dict_B = self.multicast_test_obj.client_dict_B
                multicast_test_config_df = {"Protocol": protocol,
                                            "Type of Service (TOS)": self.multicast_tos,
                                            "Upstream Port": self.upstream_port,
                                            "Offered Load (Mbps)": round(int(self.client_dict_A['min_bps_b']) / 1000000, 2)}
                self.lf_report_mt.test_setup_table(test_setup_data=multicast_test_config_df, value="Test Setup Information")
                for tos in tos_list:
                    if self.client_dict_A[tos]["ul_A"] and self.client_dict_A[tos]["dl_A"]:
                        # min_bps_a = self.client_dict_A["min_bps_a"]
                        min_bps_b = self.client_dict_A["min_bps_b"]

                        client_ul_A_data = []
                        client_dl_A_data = []
                        clients_list = []
                        client_names = []
                        endp_names = []
                        hw_versions = []
                        port_names = []
                        modes = []
                        mac_list = []
                        ssid_list = []
                        channel_list = []
                        per_client_download_rate = []
                        traffic_types = []
                        traffic_protocols = []
                        download_rx_drop_percentages = []
                        total_clients = 0
                        print(self.client_dict_A[tos]["clients_A"], len(self.client_dict_A[tos]["clients_A"]))
                        print(self.client_dict_A[tos]['labels'], len(self.client_dict_A[tos]['labels']))
                        for client_index in range(len(self.client_dict_A[tos]["clients_A"])):
                            if (self.client_dict_A[tos]["clients_A"][client_index].startswith('MLT')):
                                total_clients += 1
                                clients_list.append(self.client_dict_A[tos]["clients_A"][client_index])
                                client_names.append(self.client_dict_A[tos]['resource_alias_A'][client_index])
                                client_ul_A_data.append(self.client_dict_A[tos]["ul_A"][client_index])
                                client_dl_A_data.append(self.client_dict_A[tos]["dl_A"][client_index])
                                hw_versions.append(self.client_dict_A[tos]['resource_hw_ver_A'][client_index])
                                endp_names.append(self.client_dict_A[tos]["clients_A"][client_index])
                                port_names.append(self.client_dict_A[tos]['port_A'][client_index])
                                modes.append(self.client_dict_A[tos]['mode_A'][client_index])
                                mac_list.append(self.client_dict_A[tos]['mac_A'][client_index])
                                ssid_list.append(self.client_dict_A[tos]['ssid_A'][client_index])
                                channel_list.append(self.client_dict_A[tos]['channel_A'][client_index])
                                traffic_types.append(self.client_dict_A[tos]['traffic_type_A'][client_index])
                                traffic_protocols.append(self.client_dict_A[tos]['traffic_protocol_A'][client_index])
                                per_client_download_rate.append(self.client_dict_A[tos]['dl_A'][client_index])
                                download_rx_drop_percentages.append(self.client_dict_A[tos]['download_rx_drop_percent_A'][client_index])

                        dataset_list = [client_ul_A_data, client_dl_A_data]
                        bps_to_mbps_converter = 1000000
                        dataset_list = [[round(value / bps_to_mbps_converter, 2) for value in sublist] for sublist in dataset_list]
                        print("Report Dataset", dataset_list)
                        dataset_length = total_clients
                        x_fig_size = 15
                        y_fig_size = total_clients * .5 + 4

                        self.lf_report_mt.set_obj_html(
                            _obj_title=f"Individual throughput with intended load {round(int(min_bps_b) / 1000000, 2)} Mbps station for traffic {tos} (WiFi).",
                            _obj=f"The below graph represents individual throughput for {dataset_length} clients running {tos} "
                            f"(WiFi) traffic.  Y- axis shows “Client names“ and X-axis shows “Throughput in Mbps”.")
                        self.lf_report_mt.build_objective()
                        graph = lf_graph.lf_bar_graph_horizontal(_data_set=dataset_list,
                                                                 _xaxis_name="Throughput in Mbps",
                                                                 _yaxis_name="Client names",
                                                                 _yaxis_categories=clients_list,
                                                                 _graph_image_name=f"{tos}_A",
                                                                 _label=self.client_dict_A[tos]['labels'],
                                                                 _color_name=self.client_dict_A[tos]['colors'],
                                                                 _color_edge=['black'],
                                                                 _graph_title=f"Individual {tos} client side traffic measurement - side a (downstream)",
                                                                 _title_size=10,
                                                                 _figsize=(x_fig_size, y_fig_size),
                                                                 _show_bar_value=True,
                                                                 _enable_csv=True,
                                                                 _text_font=8,
                                                                 _legend_loc="best",
                                                                 _legend_box=(1.0, 1.0))
                        graph_png = graph.build_bar_graph_horizontal()
                        logger.debug("Multicast Test Graph: {}".format(graph_png))
                        self.lf_report_mt.set_graph_image(graph_png)
                        self.lf_report_mt.move_graph_image()
                        self.lf_report_mt.build_graph()
                        if self.dowebgui and self.get_live_view:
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
                                while not os.path.exists(throughput_image_path) and not os.path.exists(rssi_image_path):
                                    if os.path.exists(throughput_image_path) and os.path.exists(rssi_image_path):
                                        break
                                if os.path.exists(throughput_image_path):
                                    self.lf_report_mt.set_custom_html('<div style="page-break-before: always;"></div>')
                                    self.lf_report_mt.build_custom()
                                    self.lf_report_mt.set_custom_html(f'<img src="file://{throughput_image_path}"></img>')
                                    self.lf_report_mt.build_custom()

                                if os.path.exists(rssi_image_path):
                                    self.lf_report_mt.set_custom_html('<div style="page-break-before: always;"></div>')
                                    self.lf_report_mt.build_custom()
                                    self.lf_report_mt.set_custom_html(f'<img src="file://{rssi_image_path}"></img>')
                                    self.lf_report_mt.build_custom()
                        tos_dataframe_A = {
                            " Client Name ": client_names,
                            " Endp Name": endp_names,
                            " HW Version ": hw_versions,
                            " Port Name ": port_names,
                            " Mode ": modes,
                            " Mac ": mac_list,
                            " SSID ": ssid_list,
                            " Channel ": channel_list,
                            " Type of traffic ": traffic_types,
                            " Traffic Protocol ": traffic_protocols,
                            # " Offered Upload Rate Per Client": self.client_dict_A['min_bps_a'],
                            " Offered Download Rate Per Client (Mbps)": round(int(self.client_dict_A['min_bps_b']) / 1000000, 2),
                            # " Upload Rate Per Client": self.client_dict_A[tos]['ul_A'],
                            " Download Rate Per Client (Mbps)": [round(value / 1000000, 2) for value in per_client_download_rate],
                            " Download Drop Percentage (%)": download_rx_drop_percentages
                        }
                        print(tos_dataframe_A)
                        dataframe3 = pd.DataFrame(tos_dataframe_A)
                        self.lf_report_mt.set_table_dataframe(dataframe3)
                        self.lf_report_mt.build_table()
            if iot_summary:
                self.build_iot_report_section(self.lf_report_mt, iot_summary)
            overall_setup_info = {"contact": "support@candelatech.com"}
            self.lf_report_mt.test_setup_table(test_setup_data=overall_setup_info, value="Overall Info")
            if not self.get_live_view:
                self.lf_report_mt.build_custom()
            self.lf_report_mt.build_footer()
            self.lf_report_mt.write_html()
            self.lf_report_mt.write_pdf_with_timestamp(_page_size='A4', _orientation='Portrait')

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
            logger.error("The minimum delay should be 5 seconds")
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
                    logger.error("Increment values must be positive integers")
                    exit(1)
            except ValueError:
                logger.error('Invalid increment format. Please provide comma-separated integers (e.g., "1,3,5")')
                exit(1)

        testname = testname

        # Ensure test name is unique (avoid overwriting previous results)
        if testname in os.listdir('../../local/interop-webGUI/IoT/scripts/results/'):
            logger.error("Test with same name already existing. Please use a different test name")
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

    logger.info("Iot Test Completed")


def recv_or_default(pipe, proc, default, label):
    """Read a parallel test's result from its pipe, falling back to a default if the
    worker process ended without sending (so the overall report is still generated).

    Read before join(): a worker sending a result larger than the pipe buffer stays
    blocked in send() until the parent reads, so join()-first could deadlock.
    """
    while proc.is_alive() and not pipe.poll(1):  # wait for a result, but stop if the worker dies
        pass
    if pipe.poll():                              # result available -> read it (drains the pipe)
        result = pipe.recv()
    else:                                        # worker ended without sending anything
        logger.error("%s process ended without returning results; marking it as Not Executed.", label)
        result = default
    proc.join()
    return result


def setup_port_reset(mixed_obj, args, port_reset_args):
    """Prepare the Port Reset process to run alongside the selected tests.

    Returns (process, parent_conn, checkpoint_events, resume_event); process is None if skipped.
    """
    checkpoint_events = {}
    if not args.port_reset:
        return None, None, checkpoint_events, None
    if not mixed_obj.station_list:
        logger.warning("--port_reset needs LANforge stations to reset, but none were created; skipping Port Reset")
        return None, None, checkpoint_events, None
    # Copy so per-band entries don't carry over to the next band
    port_reset_args = dict(port_reset_args)
    if port_reset_args.get("batch_size") is None:
        port_reset_args["batch_size"] = len(mixed_obj.station_list)
    elif port_reset_args["batch_size"] > len(mixed_obj.station_list):
        logger.info("Port Reset batch_size ({}) is greater than the number of stations ({}); "
                    "capping batch_size to the number of stations".format(
                        port_reset_args["batch_size"], len(mixed_obj.station_list)))
        port_reset_args["batch_size"] = len(mixed_obj.station_list)
    port_reset_args = add_ports_in_port_reset_args(mixed_obj.station_list, port_reset_args)
    mixed_obj.port_reset_args = port_reset_args
    port_reset_parent, port_reset_child = Pipe()
    port_reset_process = Process(target=mixed_obj.port_reset_test,
                                 kwargs={
                                     'port_reset_args': port_reset_args,
                                     'conn': port_reset_child
                                 }
                                 )
    resume_event = None
    if args.parallel:
        for test_id in ("1", "2", "3", "4", "5"):
            if test_id in args.tests:
                checkpoint_events[test_id] = Event()
        resume_event = Event()
    else:
        # Not parallel: start Port Reset right away
        port_reset_process.start()
    return port_reset_process, port_reset_parent, checkpoint_events, resume_event


def start_port_reset_after_checkpoints(mixed_obj, port_reset_process, checkpoint_events, resume_event, test_processes):
    """Wait for every parallel test to start its CXs, release them together, then start Port Reset."""
    if port_reset_process is None or resume_event is None:
        return
    logger.info("Waiting for all parallel tests to start their CXs before starting Port Reset")
    pending_checkpoints = dict(checkpoint_events)
    while pending_checkpoints:
        for test_id in list(pending_checkpoints):
            event = pending_checkpoints[test_id]
            if event.is_set():
                logger.info(f"Test {test_id} reached its checkpoint")
                del pending_checkpoints[test_id]
            elif not test_processes[test_id].is_alive():
                logger.warning(f"Test {test_id} exited before reaching its checkpoint; "
                               "skipping it while waiting for the remaining checkpoints")
                del pending_checkpoints[test_id]
        if pending_checkpoints:
            time.sleep(0.5)
    logger.info("All parallel tests reached their checkpoint (or exited). Running post-checkpoint function.")
    mixed_obj.post_checkpoint_function()
    resume_event.set()
    duration_min = mixed_obj.port_reset_args["duration_min"]
    logger.info("Waiting duration_min ({} ms) before starting Port Reset".format(duration_min))
    time.sleep(duration_min / 1000.0)
    port_reset_process.start()


def collect_port_reset(mixed_obj, port_reset_process, port_reset_parent):
    """Wait for Port Reset to finish and keep its result for the overall report."""
    if port_reset_process is None:
        return
    mixed_obj.port_reset_test_obj, mixed_obj.port_reset_test_status = recv_or_default(
        port_reset_parent, port_reset_process, ('', False), "Port Reset test")


def main():
    help_summary = '''\
    Mixed traffic test is designed to measure the access point performance and stability by running multiple traffic
    on both virtual & real clients like Android, Linux, Windows, and IOS connected to the access point.
    This test allows the user to choose multiple types of traffic like client PING test, QOS test, FTP test, HTTP test,
    and multicast test.

    The test will create virtual stations, create CX based on the selected test, run traffic and generate a report.
    '''
    parser = argparse.ArgumentParser(
        prog='lf_mixed_traffic.py',
        formatter_class=argparse.RawTextHelpFormatter,
        epilog='''\
                The Mixed Traffic Test is Used for running the different test in single test
                ''',
        description='''
NAME: lf_mixed_traffic.py

PURPOSE:
        Mixed traffic test is designed to measure the access point performance and stability by running multiple traffic
        on both virtual & real clients like Android, Linux, Windows, and IOS connected to the access point.
        This test allows the user to choose multiple types of traffic like client ping test, qos test, ftp test, http test,
        multicast test and run tests both serially and simultaneously.

EXAMPLE:

        # CLI for Mixed Traffic Test: Run with Real Clients without connecting to a specified SSID

            python3 lf_mixed_traffic.py --mgr 192.168.212.100 --tests 1 2 3 4 5 --target 10.0.0.10 --ping_interval 5 --upstream_port 1.1.eth1
            --side_b_min_bps 3000000 --side_a_min 1000000 --side_b_min 1000000 --traffic_type lf_tcp --tos "VI"
            --ftp_file_sizes 10MB --http_file_size 5MB --direction Download --mc_tos "BE" --real --qos_serial --mixed_traffic_loop 1
            --ping_test_duration 1m --qos_test_duration 30s --ftp_test_duration 30s --http_test_duration 30s --multicast_test_duration 30s
            --pre_cleanup

        # CLI for Mixed Traffic Test: Run with Real Clients with parallel execution of tests

            python3 lf_mixed_traffic.py --mgr 192.168.212.100
            --twog_ssid NETGEAR-2G --twog_passwd Password@123 --twog_security wpa2 --twog_radio wiphy0 --twog_num_stations 5
            --fiveg_ssid NETGEAR-5G --fiveg_passwd Password@123 --fiveg_security wpa2 --fiveg_radio wiphy1 --fiveg_num_stations 5
            --band 2.4G,5G --tests 1 2 3 4 5 --target 10.0.0.10 --ping_interval 5 --upstream_port 1.1.eth1
            --side_b_min_bps 3000000 --side_a_min 1000000 --side_b_min 1000000 --traffic_type lf_tcp --tos "VI"
            --ftp_file_sizes 10MB --http_file_size 5MB --direction Download --mc_tos "BE" --real --mixed_traffic_loop 1
            --ping_test_duration 1m --qos_test_duration 30s --ftp_test_duration 30s --http_test_duration 30s --multicast_test_duration 30s
            --pre_cleanup --parallel

        # CLI for Mixed Traffic Test: Run with Real Clients on 2.4GHz & 5GHz Bands, Single Iteration per Band.

            python3 lf_mixed_traffic.py --mgr 192.168.212.100
            --twog_ssid NETGEAR-2G --twog_passwd Password@123 --twog_security wpa2 --twog_radio wiphy0 --twog_num_stations 5
            --fiveg_ssid NETGEAR-5G --fiveg_passwd Password@123 --fiveg_security wpa2 --fiveg_radio wiphy1 --fiveg_num_stations 5
            --band 2.4G,5G --tests 1 2 3 4 5 --target 10.0.0.10 --ping_interval 5 --upstream_port 1.1.eth1
            --side_b_min_bps 3000000 --side_a_min 1000000 --side_b_min 1000000 --traffic_type lf_tcp --tos "VI"
            --ftp_file_sizes 10MB --http_file_size 5MB --direction Download --mc_tos "BE" --real --qos_serial --mixed_traffic_loop 1
            --ping_test_duration 1m --qos_test_duration 30s --ftp_test_duration 30s --http_test_duration 30s --multicast_test_duration 30s
            --pre_cleanup

        # CLI for Mixed Traffic Test: Run on 2.4GHz & 5GHz Bands Simultaneously with Real Clients in a Single Iteration.

            python3 lf_mixed_traffic.py --mgr 192.168.212.100
            --twog_ssid NETGEAR-2G --twog_passwd Password@123 --twog_security wpa2 --twog_radio wiphy0 --twog_num_stations 5
            --fiveg_ssid NETGEAR-5G --fiveg_passwd Password@123 --fiveg_security wpa2 --fiveg_radio wiphy1 --fiveg_num_stations 5
            --band 2.4G,5G --tests 1 2 3 4 5 --target 10.0.0.10 --ping_interval 5 --upstream_port 1.1.eth1
            --side_b_min_bps 3000000 --side_a_min 1000000 --side_b_min 1000000 --traffic_type lf_tcp --tos "VI"
            --ftp_file_sizes 10MB --http_file_size 5MB --direction Download --mc_tos "BE" --real --qos_serial --mixed_traffic_loop 1
            --ping_test_duration 1m --qos_test_duration 30s --ftp_test_duration 30s --http_test_duration 30s --multicast_test_duration 30s
            --all_bands --pre_cleanup

        # CLI for Mixed Traffic Test: Run with Virtual Clients on 2.4GHz & 5GHz Bands, Single Iteration per Band.

            python3 lf_mixed_traffic.py --mgr 192.168.212.100
            --twog_ssid NETGEAR-2G --twog_passwd Password@123 --twog_security wpa2 --twog_radio wiphy0 --twog_num_stations 5
            --fiveg_ssid NETGEAR-5G --fiveg_passwd Password@123 --fiveg_security wpa2 --fiveg_radio wiphy1 --fiveg_num_stations 5
            --band 2.4G,5G --tests 1 2 3 4 5 --target 10.0.0.10 --ping_interval 5 --upstream_port 1.1.eth1
            --side_b_min_bps 3000000 --side_a_min 1000000 --side_b_min 1000000 --traffic_type lf_tcp --tos "VI"
            --ftp_file_sizes 10MB --http_file_size 5MB --direction Download --mc_tos "BE" --virtual --qos_serial --mixed_traffic_loop 1
            --ping_test_duration 1m --qos_test_duration 30s --ftp_test_duration 30s --http_test_duration 30s --multicast_test_duration 30s
            --pre_cleanup

        # CLI for Mixed Traffic Test: Run on 2.4GHz & 5GHz Bands Simultaneously with Virtual Clients in a Single Iteration.

            python3 lf_mixed_traffic.py --mgr 192.168.212.100
            --twog_ssid NETGEAR-2G --twog_passwd Password@123 --twog_security wpa2 --twog_radio wiphy0 --twog_num_stations 5
            --fiveg_ssid NETGEAR-5G --fiveg_passwd Password@123 --fiveg_security wpa2 --fiveg_radio wiphy1 --fiveg_num_stations 5
            --band 2.4G,5G --tests 1 2 3 4 5 --target 10.0.0.10 --ping_interval 5 --upstream_port 1.1.eth1
            --side_b_min_bps 3000000 --side_a_min 1000000 --side_b_min 1000000 --traffic_type lf_tcp --tos "VI"
            --ftp_file_sizes 10MB --http_file_size 5MB --direction Download --mc_tos "BE" --virtual --qos_serial --mixed_traffic_loop 1
            --ping_test_duration 1m --qos_test_duration 30s --ftp_test_duration 30s --http_test_duration 30s --multicast_test_duration 30s
            --all_bands --pre_cleanup

        # CLI for Mixed Traffic Test: Build the stations from a Chamber View scenario

            python3 lf_mixed_traffic.py --mgr 192.168.212.100 --scenario <scenario_name> --virtual
            --tests 1 2 3 4 5 --target 10.0.0.10 --ping_interval 5 --upstream_port 1.1.eth1
            --side_b_min_bps 3000000 --side_a_min 1000000 --side_b_min 1000000 --traffic_type lf_tcp --tos "VI"
            --ftp_file_sizes 10MB --http_file_size 5MB --direction Download --mc_tos "BE"
            --test_duration 1m --pre_cleanup

        # CLI for Mixed Traffic Test: Chamber View scenario using WPA3 SAE (AES/CCMP) station security

            python3 lf_mixed_traffic.py --mgr 192.168.212.100 --scenario <scenario_name> --security_config wpa3_aes_sae
            --tests 1 2 3 4 5 --target 10.0.0.10 --ping_interval 5 --upstream_port 1.1.eth1 --virtual --test_duration 1m --pre_cleanup

        # CLI for Mixed Traffic Test: Chamber View scenario using WPA3 SAE-EXT-KEY (GCMP-256) station security

            python3 lf_mixed_traffic.py --mgr 192.168.212.100 --scenario <scenario_name> --security_config wpa3_gcmp_sae
            --tests 1 2 3 4 5 --target 10.0.0.10 --ping_interval 5 --upstream_port 1.1.eth1 --virtual --test_duration 1m --pre_cleanup

        # CLI for Mixed Traffic Test: Chamber View scenario using 802.1x / EAP station security

            python3 lf_mixed_traffic.py --mgr 192.168.212.100 --scenario <scenario_name> --security_config 1x
            --eap_method EAP-PEAP --eap_identity user --eap_password pass --key_mgmt WPA-EAP
            --tests 1 2 3 4 5 --target 10.0.0.10 --ping_interval 5 --upstream_port 1.1.eth1 --virtual --test_duration 1m --pre_cleanup

        # CLI for Mixed Traffic Test: Chamber View scenario with Port Reset running in parallel

            python3 lf_mixed_traffic.py --mgr 192.168.204.71 --scenario <scenario_name> --virtual --parallel
            --tests 1 2 3 4 5 --target 127.0.0.1 --ping_interval 1 --upstream_port 1.1.eth2
            --side_b_min_bps 10000000 --side_a_min 0 --side_b_min 100000000 --traffic_type lf_tcp --tos "VO"
            --ftp_file_sizes 5MB --http_file_size 5MB --direction Download --mc_tos "BK" --test_duration 2m
            --port_reset --pr_duration 130s --duration_min 30s --duration_max 30s --pull_report

        # CLI for Mixed Traffic Test: Chamber View scenario with all tests running in parallel

            python3 lf_mixed_traffic.py --mgr 192.168.204.71 --scenario <scenario_name> --virtual --parallel
            --tests 1 2 3 4 5 --target 127.0.0.1 --ping_interval 1 --upstream_port 1.1.eth2
            --side_b_min_bps 10000000 --side_a_min 0 --side_b_min 100000000 --traffic_type lf_tcp --tos "VO"
            --ftp_file_sizes 5MB --http_file_size 5MB --direction Download --mc_tos "BK"
            --test_duration 2m --pre_cleanup


SCRIPT_CLASSIFICATION:  Multiples Tests, Creation, Report Generation (Both individual & Overall)

SCRIPT_CATEGORIES:  Performance, Functional

NOTES:
        The primary goal of the script is to execute a series of tests and group their individual test reports into a unified report.

STATUS: Functional

VERIFIED_ON: 02-May-2024
             GUI Version:  5.4.8
             Build Date :  Sun Apr 21 01:42:42 PM PDT 2024
             Kernel Version: 6.2.16+

LICENSE:
          Free to distribute and modify. LANforge systems must be licensed.
          Copyright (C) 2020-2026 Candela Technologies Inc

INCLUDE_IN_README: False
''')

    required = parser.add_argument_group('Required arguments to run lf_mixed_traffic.py')
    optional = parser.add_argument_group('Optional arguments to run lf_mixed_traffic.py')
    required.add_argument('--mgr', help='hostname for where LANforge GUI is running',
                          default='localhost')
    required.add_argument('--mgr_port', help='port LANforge GUI HTTP service is running on',
                          default=8080)
    # required.add_argument('--clients_type',
    #                       help='Enter the type of clients on which the test is to be run. Example: "Virtual","Real"')
    required.add_argument('--real', help='Enable this flag to run the tests on real clients', action='store_true')
    required.add_argument('--virtual', help='Enable this flag to run the tests on virtual clients', action='store_true')
    required.add_argument('--tests', help='To enable Tests \n'
                                          '1 --> Ping Test \n'
                                          '2 --> Qos Test \n'
                                          '3 --> FTP Test \n'
                                          '4 --> HTTP Test \n'
                                          '5 --> Multicast Test \n'
                                          'eg: --tests 1 2 3 4 5', nargs="+", default=["1 2 3 4 5"])
    optional.add_argument('--parallel', action='store_true',
                          help='Use --parallel to run the all the traffics (ftp,http,qos,ping,multicast..) simultaeneously')
    optional.add_argument('--port_reset', action='store_true',
                          help='Use --port_reset to run a Port Reset test in parallel with the selected tests, '
                               'regardless of whether those tests run serially or via --parallel. See Port Reset '
                               'Test arguments to tune batch_size, duration, duration_min, duration_max, etc.')
    optional.add_argument('-pull_report', '--pull_report', default=False, action='store_true',
                          help='pull the Port Reset report from lanforge (by default: False)')
    # virtual stations
    # optional.add_argument('--start_id',
    #                       help='Specify the station starting id \n e.g: --start_id <value> default 0',
    #                       default=0)
    optional.add_argument('--upstream_port',
                          help='non-station port that generates traffic: <resource>.<port>, e.g: 1.eth1',
                          default='eth1')
    optional.add_argument('--server_ip', help='specify the server ip to login to the app',
                          default='10.0.0.10')
    # optional.add_argument('--num_stations', type=int, help='number of virtual stations', default=0)
    # optional.add_argument('--mode', help='Mode for your station (as a number)', default=0)
    optional.add_argument('--lf_username', help='Specify the lanforge ssh user name', default="lanforge")
    optional.add_argument('--lf_password', help='Specify the lanforge ssh password', default="lanforge")
    optional.add_argument('--twog_radio', type=str, help='specify radio for 2.4G clients [default = wiphy1]',
                          default='wiphy1')
    optional.add_argument('--fiveg_radio', type=str, help='specify radio for 5G client [default = wiphy0]',
                          default='wiphy0')
    optional.add_argument('--sixg_radio', type=str, help='specify radio for 6G clients [default = wiphy2]',
                          default='wiphy2')
    optional.add_argument('--twog_security', help='WiFi Security protocol: {open|wep|wpa2|wpa3} for 2.4G clients',
                          default='')
    optional.add_argument('--twog_ssid', help='WiFi SSID for script object to associate for 2.4G clients', default='')
    optional.add_argument('--twog_passwd', help='WiFi passphrase/password/key for 2.4G clients', default='')
    optional.add_argument('--twog_mode', help='Mode for your twog station (as a number)', default=0)
    optional.add_argument('--twog_num_stations', type=int, help='number of virtual stations for twog band', default=0)
    optional.add_argument('--twog_start_id', help='Specify the station starting id for twog stations.\n e.g: '
                                                  '--twog_start_id <value> default 2000', default=2000)

    optional.add_argument('--fiveg_security', help='WiFi Security protocol: {open|wep|wpa2|wpa3} for 5G clients',
                          default='')
    optional.add_argument('--fiveg_ssid', help='WiFi SSID for script object to associate for 5G clients', default='')
    optional.add_argument('--fiveg_passwd', help='WiFi passphrase/password/key for 5G clients', default='')
    optional.add_argument('--fiveg_mode', help='Mode for your fiveg station (as a number)', default=0)
    optional.add_argument('--fiveg_num_stations', type=int, help='number of virtual stations for fiveg band', default=0)
    optional.add_argument('--fiveg_start_id', help='Specify the station starting id for fiveg stations.\n e.g: '
                                                   '--fiveg_start_id <value> default 5000', default=5000)

    optional.add_argument('--sixg_security', help='WiFi Security protocol: {open|wep|wpa2|wpa3} for 6G clients',
                          default='')
    optional.add_argument('--sixg_ssid', help='WiFi SSID for script object to associate for 6G clients', default='')
    optional.add_argument('--sixg_passwd', help='WiFi passphrase/password/key for 6G clients', default='')
    optional.add_argument('--sixg_mode', help='Mode for your sixg station (as a number)', default=0)
    optional.add_argument('--sixg_num_stations', type=int, help='number of virtual stations for sixg band', default=0)
    optional.add_argument('--sixg_start_id', help='Specify the station starting id for sixg stations.\n e.g: '
                                                  '--sixg_start_id <value> default 6000', default=6000)

    optional.add_argument('--dut_model', help='Specify the Dut Name. eg: --dut_model EAP101', default="Test_DUT")
    optional.add_argument('--dut_firmware', help='Specify the dut firmware. eg: --dut_firmware V1.0.0.10',
                          default="NA")
    optional.add_argument('--mixed_traffic_loop', type=int, help='Specify the number of times mixed traffic test should run', default=1)

    # Chamber View scenario based station creation
    optional.add_argument('--scenario', type=str,
                          help='Provide the Scenario name of the Chamber view for building the station '
                               'creation scenario. When given, stations come from the scenario instead of '
                               'the --twog_*/--fiveg_*/--sixg_* arguments.')
    optional.add_argument('--scenario_wait_time', type=str, default='5m',
                          help='Longest to wait for a --scenario to finish building before giving up, '
                               'e.g. 90s, 5m, 1h (default 5m). The run continues as soon as the '
                               'scenario reports built, so this is a limit, not a fixed delay.')
    optional.add_argument('--admin_up_retries', type=int, default=25,
                          help='How many passes to make bringing --scenario stations admin up '
                               '(default 25). Each pass re-reads the port list, admin ups whatever '
                               'is still down and waits 5s. The run moves on as soon as every '
                               'station is up, so this is a limit, not a fixed cost.')
    optional.add_argument('--station_ip_wait_time', type=str, default='300s',
                          help='Longest to wait for --scenario stations to get an IPv4 address, '
                               'e.g. 90s, 5m, 1h (default 300s). The run continues as soon as every '
                               'station has an address, so this is a limit, not a fixed delay.')
    optional.add_argument('--security_config',
                          type=str,
                          choices=['1x', 'wpa3_aes_sae', 'wpa3_gcmp_sae'],
                          default=None,
                          help='Station security setup to apply when building stations from a --scenario.\n'
                               'If omitted, the scenario\'s own station security is left untouched:\n'
                               '1x            --> 802.1x / EAP based station security\n'
                               'wpa3_aes_sae  --> WPA3 SAE with AES/CCMP ciphers\n'
                               'wpa3_gcmp_sae --> WPA3 SAE-EXT-KEY with GCMP-256 ciphers')
    optional.add_argument('--security', type=str,
                          help='Enter the security only when using --scenario to set the ieee80211w flag '
                               'in additional config')
    optional.add_argument('--key_mgmt', type=str, help='Enter the key management, e.g: WPA-EAP')
    optional.add_argument('--pairwise_cipher', type=str, default='[BLANK]',
                          help='Pairwise cipher, e.g: CCMP, GCMP-256, CCMP/GCMP-256 (wpa3)')
    optional.add_argument('--groupwise_cipher', type=str, default='[BLANK]',
                          help='Groupwise cipher, e.g: CCMP, GCMP-256 (wpa3), All')
    optional.add_argument('--custom_wifi_cmd', type=str,
                          help='Enter the custom wifi command to be used for station creation.')
    optional.add_argument('--eap_method', type=str, help='Enter EAP method e.g: TLS')
    optional.add_argument('--eap_identity', dest='eap_identity', type=str,
                          help='This is synonymous with the RADIUS username.')
    optional.add_argument('--eap_anonymous_identity', type=str, default='[BLANK]', help='')
    optional.add_argument('--eap_password', '--radius_passwd', dest='eap_password', type=str,
                          help='This is synonymous with the RADIUS password.')
    optional.add_argument('--eap_phase1', type=str, default='[BLANK]', help='Enter the phase1 value')
    optional.add_argument('--eap_phase2', type=str, default='[BLANK]', help='Enter the phase2 value')
    optional.add_argument('--private_key', type=str, default='[BLANK]', help='Enter the private key path')
    optional.add_argument('--ca_cert', type=str, default='[BLANK]', help='Enter the CA certificate path')
    optional.add_argument('--pk_passwd', type=str, default='[BLANK]', help='Enter the private key password')

    # ping test args
    required.add_argument('--target', type=str, help='Target URL for ping test', default='192.168.1.3')
    required.add_argument('--ping_interval', type=str, help='Interval (in seconds) between the echo requests',
                          default='1')

    optional.add_argument('--traffic_type', help='Select the Traffic Type [lf_udp, lf_tcp]', default='lf_udp')
    optional.add_argument('--qos_serial', help='Use --qos_serial to run the qos test one after another.', action='store_true')
    optional.add_argument('--test_duration', help='--test_duration sets the duration for all the tests', default="")
    optional.add_argument('--ping_test_duration', help='--test_duration sets the duration for ping tests', default="1m")
    optional.add_argument('--qos_test_duration', help='--test_duration sets the duration for qos tests', default="3m")
    optional.add_argument('--ftp_test_duration', help='--test_duration sets the duration for ftp tests', default="3m")
    optional.add_argument('--http_test_duration', help='--test_duration sets the duration for http tests', default="3m")
    optional.add_argument('--multicast_test_duration', help='--test_duration sets the duration for multicast tests', default="5m")
    # qos args
    optional.add_argument('--tos', help='Enter the tos. Example1 : "BK,BE,VI,VO" , Example2 : "BK,VO", Example3 : "VI" ', default="VO")
    optional.add_argument('--side_a_min', help='Endpoint-a Min Cx Rate', default=6200000)
    optional.add_argument('--side_a_max', help='Endpoint-a Max CX Rate', default=0)
    optional.add_argument('--side_b_min', help='Endpoint-b Min CX Rate', default=6200000)
    optional.add_argument('--side_b_max', help='Endpoint-b Max CX Rate', default=0)
    # ftp test args
    optional.add_argument('--band', nargs="+", help='select bands for virtual clients Example : "5G","2.4G" ',
                          default=["5G"])
    optional.add_argument('--use_default_config',
                          action='store_true',
                          help='specify this flag if wanted to proceed with existing Wi-Fi configuration of the devices')
    required.add_argument('--direction', nargs="+", help='Enter the traffic direction. Example : "Download","Upload"',
                          default=["Download", "Upload"])
    required.add_argument('--ftp_file_sizes', nargs="+", help='File Size Example : "1000MB"',
                          default=["2MB", "500MB", "1000MB"])
    # http test args
    parser.add_argument('--target_per_ten', help='number of request per 10 minutes', default=100)
    parser.add_argument('--http_file_size', type=str, help='specify the size of file you want to download',
                        default='5MB')
    # multicast test args
    parser.add_argument('--mc_traffic_type', help='multicast tos', type=str, default="mc_udp")
    parser.add_argument('--mc_tos', help='multicast tos', type=str, default="BE")
    parser.add_argument('--side_a_min_bps',
                        help='--side_a_min_bps, requested downstream min tx rate, comma separated list for multiple iterations.  Default 256k',
                        default="0")
    parser.add_argument('--side_a_min_pdu',
                        help='--side_a_min_pdu, downstream pdu size, comma separated list for multiple iterations.  Default MTU',
                        default="MTU")
    parser.add_argument('--side_b_min_bps',
                        help='--side_b_min_bps, requested upstream min tx rate, comma separated list for multiple iterations.  Default 256000',
                        default="256000")
    parser.add_argument('--side_b_min_pdu',
                        help='--side_b_min_pdu, upstream pdu size, comma separated list for multiple iterations. Default MTU',
                        default="MTU")
    parser.add_argument('--polling_interval', help="--polling_interval <seconds>", default='60s')

    parser.add_argument('--pre_cleanup', help='Use this if you want to clean Generic, Layer-3, L3 Endps &'
                                              ' Layer 4-7 tabs data', default=None, action="store_true")

    parser.add_argument('--all_bands', help='to run the tests with respective bands', default=None,
                        action="store_true")

    # For webgui execution
    parser.add_argument('--dowebgui', help='to run the tests with webgui', default=None,
                        action="store_true")
    parser.add_argument('--device_list', help='device list recieved from webgui tos', type=str, default="")
    parser.add_argument('--result_dir', help='result_dir for real time data for webui', type=str, default="")
    parser.add_argument('--test_name', help='test name for webui', type=str, default="")

    # logging configuration
    optional.add_argument("--lf_logger_config_json",
                          help="--lf_logger_config_json <json file> , json configuration of logger")

    parser.add_argument('--help_summary', help='Show summary of what this script does', default=None,
                        action="store_true")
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

    # Port Reset test arguments (used with --port_reset)
    port_reset_args = {}
    # allow_abbrev=False so --real isn't treated as an ambiguous abbreviation
    port_reset_parser = argparse.ArgumentParser(add_help=False, allow_abbrev=False)
    port_reset_parser.add_argument("--saved_at_ms", type=int, dest="__saved_at_ms", default=1783420011611)
    port_reset_parser.add_argument("--pre_post_anon", type=int, default=0)
    port_reset_parser.add_argument("--pre_post_inline", type=int, default=0)
    port_reset_parser.add_argument("--do_pre_post", type=int, default=1)
    port_reset_parser.add_argument("--anonymize_ap", type=int, default=0)
    port_reset_parser.add_argument("--show_events", type=int, default=1)
    port_reset_parser.add_argument("--show_log", type=int, default=0)
    port_reset_parser.add_argument("--log_stdout", type=int, default=0)
    port_reset_parser.add_argument("--port_sorting", type=int, default=2)
    port_reset_parser.add_argument("--kpi_id", default="Port Reset")
    port_reset_parser.add_argument("--get_csv_cb", type=int, default=0)
    port_reset_parser.add_argument("--auto_save", type=int, default=0)
    port_reset_parser.add_argument("--rpt_path", default="")
    port_reset_parser.add_argument("--rpt_path_make_subdir", type=int, default=1)
    port_reset_parser.add_argument("--show_inline_logs", type=int, default=1)
    port_reset_parser.add_argument("--rpt_name", default="")
    port_reset_parser.add_argument("--rpt_dir_prefix_textfield", default="")
    port_reset_parser.add_argument("--bg", default="0xE0ECF8")
    port_reset_parser.add_argument("--dut_info_override", default="")
    port_reset_parser.add_argument("--dut_info_cmd", default="")
    port_reset_parser.add_argument("--test_rig", default="")
    port_reset_parser.add_argument("--test_tag", default="")
    port_reset_parser.add_argument("--show_scan", type=int, default=1)
    port_reset_parser.add_argument("--show_link_graphs", type=int, default=1)
    port_reset_parser.add_argument("--auto_helper", type=int, default=1)
    port_reset_parser.add_argument("--pause_on_failure", type=int, default=0)
    port_reset_parser.add_argument("--allow_11w", type=int, default=0)
    port_reset_parser.add_argument("--use_mcs_histograms", type=int, default=1)
    port_reset_parser.add_argument("--use_mlo_histograms", type=int, default=1)
    port_reset_parser.add_argument("--disable_mlo", type=int, default=0)
    port_reset_parser.add_argument("--extra_tx_status", type=int, default=0)
    port_reset_parser.add_argument("--extra_rx_status", type=int, default=0)
    port_reset_parser.add_argument("--txs_all_status", type=int, default=0)
    port_reset_parser.add_argument("--sae_pwe", type=int, default=2)
    port_reset_parser.add_argument("--multi_cx", type=int, default=1)
    port_reset_parser.add_argument("--skip_ac", type=int, default=0)
    port_reset_parser.add_argument("--skip_be", type=int, default=0)
    port_reset_parser.add_argument("--skip_ax", type=int, default=0)
    port_reset_parser.add_argument("--skip_2", type=int, default=0)
    port_reset_parser.add_argument("--skip_5", type=int, default=0)
    port_reset_parser.add_argument("--skip_5b", type=int, default=1)
    port_reset_parser.add_argument("--skip_6", type=int, default=0)
    port_reset_parser.add_argument("--skip_mlo", type=int, default=0)
    port_reset_parser.add_argument("--skip_dual", type=int, default=0)
    port_reset_parser.add_argument("--skip_tri", type=int, default=1)
    port_reset_parser.add_argument("--skip_tri_5b", type=int, default=1)
    port_reset_parser.add_argument("--skip_rebuild", type=int, default=0)
    port_reset_parser.add_argument("--udp_gro", type=int, default=0)
    port_reset_parser.add_argument("--udp_burst", type=int, default=0)
    port_reset_parser.add_argument("--show_mcs_unidirectional", type=int, default=0)
    port_reset_parser.add_argument("--default_verbosity_cb", type=int, default=-1)
    port_reset_parser.add_argument("--report_limit_cb", type=int, default=20)
    port_reset_parser.add_argument("--payload_pattern", default="0")
    port_reset_parser.add_argument("--sndbuf_tcp", default="0")
    port_reset_parser.add_argument("--sndbuf_udp", default="0")
    port_reset_parser.add_argument("--rcvbuf_tcp", default="0")
    port_reset_parser.add_argument("--rcvbuf_udp", default="0")
    port_reset_parser.add_argument("--show_per_loop_totals", type=int, default=1)
    port_reset_parser.add_argument("--clear_ports_too", type=int, default=0)
    port_reset_parser.add_argument("--show_lat_distrib", type=int, default=1)
    port_reset_parser.add_argument("--show_log_scale", type=int, default=0)
    port_reset_parser.add_argument("--show_adv_lat_graph", type=int, default=0)
    port_reset_parser.add_argument("--realtime_per_port", type=int, default=0)
    port_reset_parser.add_argument("--realtime_per_cx", type=int, default=0)
    port_reset_parser.add_argument("--batch_size", type=int, default=None,
                                   help='Number of ports to reset per batch. Defaults to the number of stations '
                                        'created for the test when not specified.')
    # --pr_duration avoids clashing with --port_reset; dest "duration" is the Port Reset key
    port_reset_parser.add_argument("--duration", "--pr_duration", dest="duration", default="600000",
                                   help='Port Reset traffic duration in ms, or with a unit suffix like 10m, 30s, 1h')
    port_reset_parser.add_argument("--duration_min", default="180000",
                                   help='Port Reset minimum duration in ms, or with a unit suffix like 10m, 30s, 1h')
    port_reset_parser.add_argument("--duration_max", default="180000",
                                   help='Port Reset maximum duration in ms, or with a unit suffix like 10m, 30s, 1h')
    port_reset_parser.add_argument("--downtime", type=int, default=0)
    port_reset_parser.add_argument("--random_sel", type=int, default=0)
    port_reset_parser.add_argument("--change_mac", type=int, default=0)
    port_reset_parser.add_argument("--no_deauth", type=int, default=0)
    port_reset_parser.add_argument("--run_traffic", type=int, default=0)
    # --traffic_type is used by QoS, so expose --pr_traffic_type stored as "traffic_type"
    port_reset_parser.add_argument("--pr_traffic_type", dest="traffic_type", default="UDP")
    port_reset_parser.add_argument("--dl_rate", type=int, default=10000000)
    port_reset_parser.add_argument("--ul_rate", type=int, default=0)

    port_reset_arguments, remaining = port_reset_parser.parse_known_args()
    port_reset_args.update(vars(port_reset_arguments))
    # Durations are in ms, or with an s/m/h suffix
    for duration_key in ("duration", "duration_min", "duration_max"):
        port_reset_args[duration_key] = convert_duration_to_ms(port_reset_args[duration_key])

    args = parser.parse_args(remaining)
    # Port Reset shares the same upstream port as the rest of the mixed traffic test.
    port_reset_args["upstream_port"] = args.upstream_port

    # help summary
    if args.help_summary:
        print(help_summary)
        exit(0)
    if args.iot_test:
        iot_ip = args.iot_ip
        iot_port = args.iot_port
        iot_iterations = args.iot_iterations
        iot_delay = args.iot_delay
        iot_device_list = args.iot_device_list
        iot_testname = args.iot_testname
        iot_increment = args.iot_increment

    # set up logger
    logger_config = lf_logger_config.lf_logger_config()
    if args.lf_logger_config_json:
        logger_config.lf_logger_config_json = args.lf_logger_config_json
        logger_config.load_lf_logger_config()

    try:
        scenario_wait_secs = Mixed_Traffic.parse_wait_time(args.scenario_wait_time)
    except ValueError as err:
        print("--scenario_wait_time: {}".format(err))
        exit(1)

    try:
        station_ip_wait_secs = Mixed_Traffic.parse_wait_time(args.station_ip_wait_time)
    except ValueError as err:
        print("--station_ip_wait_time: {}".format(err))
        exit(1)

    if args.admin_up_retries < 1:
        print("--admin_up_retries: must be at least 1")
        exit(1)

    # checking multicast test tos separation
    if ',' in args.mc_tos:
        print(argparse.ArgumentTypeError(
            "--mc_tos <input> should not contain single value not multiple values. eg : --mc_tos \"BE"))
        exit(0)

    # LANforge GUI security labels -> CLI values; unknown values pass through
    EAP_METHOD_MAP = {
        "DEFAULT": "DEFAULT", "EAP-MD5": "MD5", "MSCHAPV2": "MSCHAPV2", "EAP-OTP": "OTP",
        "EAP-GTC": "GTC", "EAP-TLS": "TLS", "EAP-PEAP": "PEAP", "EAP-TTLS": "TTLS",
        "EAP-SIM": "SIM", "EAP-AKA": "AKA", "EAP-PSK": "PSK", "EAP-IKEV2": "IKEV2",
        "EAP-FAST": "FAST", "WFA-UNAUTH-TLS": "WFA-UNAUTH-TLS", "TTLS PEAP TLS": "TTLS PEAP TLS",
    }
    KEY_MGMT_MAP = {
        "DEFAULT": "DEFAULT", "NONE": "NONE", "WPA-PSK": "WPA-PSK", "FT-PSK (11r)": "FT-PSK",
        "FT-EAP (11r)": "FT-EAP", "FT-SAE (11r)": "FT-SAE", "FT-SAE-EXT-KEY (11r)": "FT-SAE-EXT-KEY",
        "FT-EAP-SHA384 (11r)": "FT-EAP-SHA-384", "WPA-EAP": "WPA-EAP", "OSEN": "OSEN",
        "IEEE8021X": "IEEE8021X", "WPA-PSK-SHA256": "WPA-PSK-SHA256", "WPA-EAP-SHA256": "WPA-EAP-SHA256",
        "PSK & EAP 128": "WPA-PSK WPA-EAP", "PSK & EAP 256": "WPA-PSK-256 WPA-EAP-256",
        "PSK & EAP 128/256": "WPA-PSK WPA-EAP WPA-PSK-256 WPA-EAP-256", "SAE": "SAE",
        "SAE-EXT-KEY": "SAE-EXT-KEY", "WPA-EAP-SUITE-B": "WPA-EAP-SUITE-B",
        "WPA-EAP-SUITE-B-192": "WPA-EAP-SUITE-B-192", "FILS-SHA256": "FILS-SHA256",
        "FILS-SHA384": "FILS-SHA384", "OWE": "OWE",
    }
    PAIRWISE_CIPHER_MAP = {
        "DEFAULT": "DEFAULT", "CCMP": "CCMP", "TKIP": "TKIP", "NONE": "NONE",
        "CCMP TKIP": "CCMP TKIP", "CCMP-256": "CCMP-256", "GCMP (wpa3)": "GCMP",
        "GCMP-256 (wpa3)": "GCMP-256", "CCMP/GCMP-256 (wpa3)": "GCMP-256 CCMP-256",
    }
    GROUPWISE_CIPHER_MAP = {
        "DEFAULT": "DEFAULT", "CCMP": "CCMP", "WEP104": "WEP104", "WEP40": "WEP40",
        "GTK_NOT_USED": "GTK_NOT_USED", "GCMP-256 (wpa3)": "GCMP-256", "CCMP-256 (wpa3)": "CCMP-256",
        "GCMP/CCMP-256 (wpa3)": "GCMP-256 CCMP-256",
        "All": "CCMP TKIP WEP104 WEP40 CCMP-256 GCMP-256",
    }
    eap_method = EAP_METHOD_MAP.get(args.eap_method, args.eap_method)
    key_mgmt = KEY_MGMT_MAP.get(args.key_mgmt, args.key_mgmt)
    pairwise_cipher = PAIRWISE_CIPHER_MAP.get(args.pairwise_cipher, args.pairwise_cipher)
    groupwise_cipher = GROUPWISE_CIPHER_MAP.get(args.groupwise_cipher, args.groupwise_cipher)

    radio, ssid, security, password = [], [], [], []
    Bands = args.band[0].split(',')

    # checking all required arguments for wifi config
    # --scenario supplies ssid/passwd/security, so per-band args aren't required
    if (args.use_default_config is False) and (not args.scenario):
        if ('2.4G' in Bands):
            if (args.twog_ssid is None):
                print('--twog_ssid is required')
                exit(1)
            if (args.twog_passwd is None):
                print('--twog_passwd is required')
                exit(1)
            if (args.twog_security is None):
                print('--twog_security is required')
                exit(1)
            # if(args.virtual):
            #     if(args.twog_radio is None):
            #         print('--twog_radio is required')
            #         exit(1)
            #     if(args.twog_num_stations is None):
            #         print('--twog_num_stations is required')
            #         exit(1)
        if ('5G' in Bands):
            if (args.fiveg_ssid is None):
                print('--fiveg_ssid is required')
                exit(1)
            if (args.fiveg_passwd is None):
                print('--fiveg_passwd is required')
                exit(1)
            if (args.fiveg_security is None):
                print('--fiveg_security is required')
                exit(1)
            # if(args.virtual):
            #     if(args.fiveg_radio is None):
            #         print('--fiveg_radio is required')
            #         exit(1)
            #     if(args.fiveg_num_stations is None):
            #         print('--fiveg_num_stations is required')
            #         exit(1)
        if ('6G' in Bands):
            if (args.sixg_ssid is None):
                print('--sixg_ssid is required')
                exit(1)
            if (args.sixg_passwd is None):
                print('--sixg_passwd is required')
                exit(1)
            if (args.sixg_security is None):
                print('--sixg_security is required')
                exit(1)
            # if(args.virtual):
            #     if(args.sixg_radio is None):
            #         print('--sixg_radio is required')
            #         exit(1)
            #     if(args.sixg_num_stations is None):
            #         print('--sixg_num_stations is required')
            #         exit(1)
    configure = not args.use_default_config
    # Virtual stations setting up the start_id, num_sta, sta_list
    # num_sta = args.num_stations
    # station_list = []

    # for creating directory and placing reports
    parent_dir = os.getcwd()
    directory = datetime.datetime.now().strftime("%b %d %H:%M:%S") + str(' mixed_traffic_test')
    overall_csv = []
    overall_status = {}
    if args.dowebgui:
        overall_path = os.path.join(args.result_dir, directory)
        overall_status = {"ping": "notstarted", "qos": "notstarted", "ftp": "notstarted", "http": "notstarted",
                          "mc": "notstarted", "time": datetime.datetime.now().strftime("%Y %d %H:%M:%S"), "status": "running"}
        overall_csv.append(overall_status.copy())
        df1 = pd.DataFrame(overall_csv)
        df1.to_csv('{}/overall_status.csv'.format(args.result_dir), index=False)
    else:
        overall_path = os.path.join(parent_dir, directory)
    os.mkdir(overall_path)
    mixed_obj = Mixed_Traffic(host=args.mgr,
                              port=args.mgr_port,
                              lf_username=args.lf_username,
                              lf_password=args.lf_password,
                              real_client=args.real,
                              virtual_client=args.virtual,
                              selected_test_list=args.tests,
                              server_ip=args.server_ip,

                              twog_ssid=args.twog_ssid,
                              fiveg_ssid=args.fiveg_ssid,
                              sixg_ssid=args.sixg_ssid,
                              twog_password=args.twog_passwd,
                              fiveg_password=args.fiveg_passwd,
                              sixg_password=args.sixg_passwd,
                              twog_security=args.twog_security,
                              fiveg_security=args.fiveg_security,
                              sixg_security=args.sixg_security,

                              twog_radio=args.twog_radio,
                              fiveg_radio=args.fiveg_radio,
                              sixg_radio=args.sixg_radio,

                              twog_num_stations=args.twog_num_stations,
                              fiveg_num_stations=args.fiveg_num_stations,
                              sixg_num_stations=args.sixg_num_stations,

                              twog_start_id=args.twog_start_id,
                              fiveg_start_id=args.fiveg_start_id,
                              sixg_start_id=args.sixg_start_id,

                              twog_mode=args.twog_mode,
                              fiveg_mode=args.fiveg_mode,
                              sixg_mode=args.sixg_mode,

                              selected_bands=Bands,
                              number_template="",
                              upstream_port=args.upstream_port,
                              qos_tos_list=args.tos,
                              dut_model=args.dut_model,
                              dut_firmware=args.dut_firmware,
                              qos_serial=args.qos_serial,
                              test_duration=args.test_duration,
                              ping_test_duration=args.ping_test_duration,
                              qos_test_duration=args.qos_test_duration,
                              ftp_test_duration=args.ftp_test_duration,
                              http_test_duration=args.http_test_duration,
                              multicast_test_duration=args.multicast_test_duration,
                              configure=configure,
                              parallel=args.parallel,
                              pull_report=args.pull_report,
                              port_reset=args.port_reset,

                              target=args.target,
                              multicast_endp_types=args.mc_traffic_type,
                              multicast_tos=args.mc_tos,

                              #  for Webgui
                              dowebgui=args.dowebgui,
                              device_list=args.device_list,
                              test_name=args.test_name,
                              result_dir=args.result_dir,
                              get_live_view=args.get_live_view,
                              total_floors=args.total_floors,
                              cv_scenario=args.scenario,
                              # path=path
                              )
    # pre-cleaning & creating / selecting clients for both real and virtual
    twog_selected_devices, fiveg_selected_devices, sixg_selected_devices = None, None, None
    if args.pre_cleanup:
        mixed_obj.pre_cleanup()
    if args.scenario:
        # Build the stations from a Chamber View scenario instead of the per-band args
        cv_test_obj = cv_test_manager.cv_test(lfclient_host=args.mgr)
        cv_test_obj.apply_cv_scenario(args.scenario)
        cv_test_obj.build_cv_scenario()
        # Retry while Chamber View reports BUSY tearing down the previous scenario
        create_deadline = time.time() + scenario_wait_secs
        while True:
            create_response = cv_test_obj.create_test(test_name='Scenario Test', instance=args.scenario,
                                                      load_old_cfg=False)
            try:
                response_text = str(create_response[0]["LAST"]["response"])
            except (IndexError, KeyError, TypeError):
                response_text = str(create_response)
            if response_text == "OK":
                break
            if "BUSY" not in response_text.upper():
                logger.warning("Chamber View did not report the test as created: {}".format(create_response))
                break
            if time.time() >= create_deadline:
                logger.error("Chamber View stayed busy for {}s; scenario '{}' was never created. "
                             "Exiting rather than testing whatever ports are left over.".format(
                                 scenario_wait_secs, args.scenario))
                exit(1)
            logger.info("Chamber View is busy clearing ports; retrying scenario create")
            time.sleep(2)
        logger.info("Stations Initiated and waits until adminup and gets IP")
        if not mixed_obj.wait_for_scenario_built(cv_test_obj, scenario_wait_secs):
            logger.error("Scenario '{}' was not built within --scenario_wait_time {}. Exiting.".format(
                args.scenario, args.scenario_wait_time))
            exit(1)
        # Wait for the station list to settle; "cv is_built" may be stale
        mixed_obj.wait_for_scenario_stations(timeout_sec=scenario_wait_secs)
        mixed_obj.station_info()
        mixed_obj.station_list = mixed_obj.sta_info['station_list']
        mixed_obj.station_profile.station_names = mixed_obj.sta_info['station_list']
        mixed_obj.num_staions = len(mixed_obj.sta_info['station_list'])

        # --security_config re-applies station security on top of the scenario
        if args.security_config in ('wpa3_aes_sae', 'wpa3_gcmp_sae'):
            for (stat, rad, ssids, pass_key) in zip(mixed_obj.sta_info['station_list'],
                                                    mixed_obj.sta_info['radio_list'],
                                                    mixed_obj.sta_info['ssid_list'],
                                                    mixed_obj.sta_info['key_list']):
                # flags 1099511627776 clears the station's "Disable MLO" bit.
                add_sta_data = {
                    'radio': rad,
                    'sta_name': stat.split('.')[2],
                    'ssid': ssids,
                    'key': pass_key,
                    'mode': 0,
                    'flags': 1099511627776,
                    'ieee80211w': 1,
                    'shelf': stat.split('.')[0],
                    'resource': stat.split('.')[1],
                }
                response = mixed_obj.json_post("cli-json/add_sta", add_sta_data, debug_=mixed_obj.debug)
                time.sleep(3)
                logger.info(response)

                if args.security_config == 'wpa3_gcmp_sae':
                    set_wifi_extra_data = {
                        'shelf': stat.split('.')[0],
                        'resource': stat.split('.')[1],
                        'port': stat.split('.')[2],
                        'key_mgmt': "SAE-EXT-KEY",
                        'pairwise': "GCMP-256",
                        'group': "GCMP-256",
                    }
                    response = mixed_obj.json_post("cli-json/set_wifi_extra", set_wifi_extra_data,
                                                   debug_=mixed_obj.debug)
                    time.sleep(3)
                    logger.info(response)
                elif args.security_config == 'wpa3_aes_sae':
                    # Only send user-specified fields; skip set_wifi_extra if none
                    set_wifi_extra_data = {
                        'shelf': stat.split('.')[0],
                        'resource': stat.split('.')[1],
                        'port': stat.split('.')[2],
                    }
                    if key_mgmt:
                        set_wifi_extra_data['key_mgmt'] = key_mgmt
                    if pairwise_cipher and pairwise_cipher != '[BLANK]':
                        set_wifi_extra_data['pairwise'] = pairwise_cipher
                    if groupwise_cipher and groupwise_cipher != '[BLANK]':
                        set_wifi_extra_data['group'] = groupwise_cipher
                    if eap_method:
                        set_wifi_extra_data['eap'] = eap_method
                        if args.eap_identity:
                            set_wifi_extra_data['identity'] = args.eap_identity
                        if args.eap_anonymous_identity and args.eap_anonymous_identity != '[BLANK]':
                            set_wifi_extra_data['anonymous_identity'] = args.eap_anonymous_identity
                        if args.eap_password:
                            set_wifi_extra_data['password'] = args.eap_password
                        if args.eap_phase1 and args.eap_phase1 != '[BLANK]':
                            set_wifi_extra_data['phase1'] = args.eap_phase1
                        if args.eap_phase2 and args.eap_phase2 != '[BLANK]':
                            set_wifi_extra_data['phase2'] = args.eap_phase2
                        if eap_method == 'TLS':
                            if args.private_key:
                                set_wifi_extra_data['private_key'] = args.private_key
                            if args.ca_cert:
                                set_wifi_extra_data['ca_cert'] = args.ca_cert
                            if args.pk_passwd:
                                set_wifi_extra_data['pk_passwd'] = args.pk_passwd

                    if len(set_wifi_extra_data) > 3:  # more than just shelf/resource/port
                        response = mixed_obj.json_post("cli-json/set_wifi_extra", set_wifi_extra_data,
                                                       debug_=mixed_obj.debug)
                        time.sleep(3)
                        logger.info(response)

        elif args.security_config == '1x':  # 802.1x / EAP based station security
            for (stat, rad, ssids, sta_security) in zip(mixed_obj.sta_info['station_list'],
                                                        mixed_obj.sta_info['radio_list'],
                                                        mixed_obj.sta_info['ssid_list'],
                                                        mixed_obj.sta_info['security_list']):
                # Clear the scenario's security bit and enable 8021x_radius
                current_flag = mixed_obj.security_flag_for(sta_security)
                # 8021x_radius also needs a WPA flag, or the station never reports WPA2/WPA3
                security_target = (args.security or sta_security or 'wpa2').lower()
                wpa_tier_flag = 'use-wpa3' if 'wpa3' in security_target else 'wpa2_enable'
                desired_flags = ["8021x_radius", wpa_tier_flag]
                desired_flags_mask = {"8021x_radius", wpa_tier_flag} | ({current_flag} if current_flag else set())
                flags_value = sum(add_sta.add_sta_flags[name] for name in desired_flags)
                flags_mask_value = sum(add_sta.add_sta_flags[name] for name in desired_flags_mask)
                logger.info("Station {}: current security='{}' -> enabling 8021x_radius + {} "
                            "(flags={}, flags_mask={})".format(stat, sta_security, wpa_tier_flag,
                                                               flags_value, flags_mask_value))
                iee80211w_flag = 2 if args.security == 'wpa3' or (args.scenario and sta_security.lower() == 'wpa3') else 1

                add_sta_data = {
                    'shelf': stat.split('.')[0],
                    'resource': stat.split('.')[1],
                    'sta_name': stat.split('.')[2],
                    'radio': rad,
                    'ssid': ssids,
                    # 'NA' leaves a field unchanged; omitted fields get blanked by add_sta
                    'key': 'NA',
                    'mode': 0,
                    'ap': 'NA',
                    'mac': 'NA',
                    'flags': flags_value,
                    'flags_mask': flags_mask_value,
                    'ieee80211w': iee80211w_flag,
                }
                response = mixed_obj.json_post("cli-json/add_sta", add_sta_data, debug_=mixed_obj.debug)
                logger.info(response)

                set_wifi_extra_data = None
                if not eap_method:
                    if args.key_mgmt:
                        set_wifi_extra_data = {
                            'shelf': stat.split('.')[0],
                            'resource': stat.split('.')[1],
                            'port': stat.split('.')[2],
                            'key_mgmt': args.key_mgmt,
                            'pairwise': pairwise_cipher,
                            'group': groupwise_cipher,
                            'password': "[BLANK]",
                        }
                else:
                    if eap_method == 'TLS':
                        set_wifi_extra_data = {
                            'shelf': stat.split('.')[0],
                            'resource': stat.split('.')[1],
                            'port': stat.split('.')[2],
                            'key_mgmt': key_mgmt,
                            'pairwise': pairwise_cipher,
                            'group': groupwise_cipher,
                            'eap': eap_method,
                            'identity': args.eap_identity,
                            'password': args.eap_password,
                            'private_key': args.private_key,
                            'ca_cert': args.ca_cert,
                            'pk_passwd': args.pk_passwd,
                            'phase1': args.eap_phase1,
                            'phase2': args.eap_phase2,
                        }
                    elif eap_method == 'TTLS' or eap_method == 'PEAP':
                        set_wifi_extra_data = {
                            'shelf': stat.split('.')[0],
                            'resource': stat.split('.')[1],
                            'port': stat.split('.')[2],
                            'key_mgmt': key_mgmt,
                            'pairwise': pairwise_cipher,
                            'group': groupwise_cipher,
                            'eap': eap_method,
                            'identity': args.eap_identity,
                            'anonymous_identity': args.eap_anonymous_identity,
                            'password': args.eap_password,
                            'phase1': args.eap_phase1,
                            'phase2': args.eap_phase2,
                        }

                # Custom wifi setting
                if args.custom_wifi_cmd:
                    mixed_obj.set_custom_wifi(resource=int(stat.split('.')[1]),
                                              station=str(stat.split('.')[2]),
                                              cmd=args.custom_wifi_cmd)
                # Skip when there's nothing to send; an empty payload would blank the station
                if set_wifi_extra_data:
                    response = mixed_obj.json_post("cli-json/set_wifi_extra", set_wifi_extra_data,
                                                   debug_=mixed_obj.debug)
                    logger.info(response)
                time.sleep(3)

        # Admin up scenario stations and wait for IPs before any test uses them
        logger.info("Admin up on {} scenario station(s)".format(len(mixed_obj.station_list)))
        mixed_obj.admin_up_stations(mixed_obj.station_list, attempts=args.admin_up_retries)

        logger.info("Waiting for scenario stations to get an IP (up to {})".format(
            args.station_ip_wait_time))
        if mixed_obj.wait_for_station_ips(mixed_obj.station_list, timeout_sec=station_ip_wait_secs):
            mixed_obj._pass("All stations got IPs", print_=True)
            mixed_obj._pass("Station build finished", print_=True)
        else:
            mixed_obj._fail("Stations failed to get IPs", print_=True)
            mixed_obj._fail("FAIL: Station build failed", print_=True)
            logger.info("Please re-check the configuration applied")

        # Re-read stations now that they're up, so channel/SSID/band are filled in
        previous_stations = list(mixed_obj.station_list)
        mixed_obj.station_info()
        if mixed_obj.sta_info['station_list'] != previous_stations:
            logger.warning("Station list changed while coming up: {} -> {} station(s)".format(
                len(previous_stations), len(mixed_obj.sta_info['station_list'])))
        mixed_obj.station_list = mixed_obj.sta_info['station_list']
        mixed_obj.station_profile.station_names = mixed_obj.sta_info['station_list']
        mixed_obj.num_staions = len(mixed_obj.sta_info['station_list'])
    if args.real:
        if (configure):
            selected_serial_list = mixed_obj.selecting_devices_from_available()
            if selected_serial_list:
                twog_selected_devices = selected_serial_list[0] if len(selected_serial_list) > 0 else None
                fiveg_selected_devices = selected_serial_list[1] if len(selected_serial_list) > 1 else None
                sixg_selected_devices = selected_serial_list[2] if len(selected_serial_list) > 2 else None
            if args.all_bands:
                set_2g = set(twog_selected_devices)
                set_5g = set(fiveg_selected_devices)
                set_6g = set(sixg_selected_devices)
                if set_2g & set_5g or set_2g & set_6g or set_5g & set_6g:
                    print("Please Check your selected clients...! Dont select the same clients, if your using --all_bands argument")
                    exit(0)
                else:
                    print("No Duplicates Devices Present.")
    if args.iot_test:
        if args.iot_iterations > 1:
            thread = threading.Thread(target=trigger_iot, args=(iot_ip, iot_port, iot_iterations, iot_delay, iot_device_list, iot_testname, iot_increment))
            thread.start()
        else:
            if args.parallel:
                total_secs = int(LFCliBase.parse_time(args.test_duration).total_seconds())
            else:
                selected_tests = [int(t) for t in args.tests]
                duration_map = {
                    1: int(LFCliBase.parse_time(getattr(args, "ping_test_duration", "0s")).total_seconds()),
                    2: int(LFCliBase.parse_time(getattr(args, "qos_test_duration", "0s")).total_seconds()),
                    3: int(LFCliBase.parse_time(getattr(args, "ftp_test_duration", "0s")).total_seconds()),
                    4: int(LFCliBase.parse_time(getattr(args, "http_test_duration", "0s")).total_seconds()),
                    5: int(LFCliBase.parse_time(getattr(args, "multicast_test_duration", "0s")).total_seconds()),
                }
                total_secs = sum(duration_map.get(t, 0) for t in selected_tests)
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

    # iteration-based logic
    for times in range(1, args.mixed_traffic_loop + 1):
        multiple_directory = datetime.datetime.now().strftime("%b %d %H:%M:%S") + str('Mixed_Traffic_Test_Iteration_') + str(times)
        multiple_directory_path = os.path.join(overall_path, multiple_directory)
        os.mkdir(multiple_directory_path)
        if (not configure):
            args.all_bands = True
        if not args.all_bands:
            # Scenario mode: one pass with band None, skipping per-band station creation
            for band in ([None] if args.scenario else Bands):  # band-based logic
                if args.scenario:
                    mixed_obj.band = mixed_obj.sta_info['band_list']
                    mixed_obj.radio = mixed_obj.sta_info['radio_list'][0] if mixed_obj.sta_info['radio_list'] else ''
                    directory = str(' Scenario')
                else:
                    mixed_obj.band = band
                path = os.path.join(parent_dir, directory)
                if band == "2.4G":
                    security = args.twog_security
                    ssid = args.twog_ssid
                    password = args.twog_passwd
                    radio = args.twog_radio
                    directory = str(' 2.4GHz')
                    if args.real:
                        mixed_obj.real_client_wifi_config(selected_serial_list=twog_selected_devices)
                    elif args.virtual:
                        mixed_obj.virtual_client_creation(ssid=ssid, password=password, security=security, band=band,
                                                          radio=radio, num_stations=args.twog_num_stations,
                                                          start_id=args.twog_start_id)
                elif band == "5G":
                    security = args.fiveg_security
                    ssid = args.fiveg_ssid
                    password = args.fiveg_passwd
                    radio = args.fiveg_radio
                    directory = str(' 5GHz')
                    if args.real:
                        mixed_obj.real_client_wifi_config(selected_serial_list=fiveg_selected_devices)
                    elif args.virtual:
                        mixed_obj.virtual_client_creation(ssid=ssid, password=password, security=security, band=band,
                                                          radio=radio, num_stations=args.fiveg_num_stations,
                                                          start_id=args.fiveg_start_id)
                elif band == "6G":
                    security = args.sixg_security
                    ssid = args.sixg_ssid
                    password = args.sixg_passwd
                    radio = args.sixg_radio
                    directory = str(' 6GHz')
                    if args.real:
                        mixed_obj.real_client_wifi_config(selected_serial_list=sixg_selected_devices)
                    elif args.virtual:
                        mixed_obj.virtual_client_creation(ssid=ssid, password=password, security=security, band=band,
                                                          radio=radio, num_stations=args.sixg_num_stations,
                                                          start_id=args.sixg_start_id)
                path = os.path.join(multiple_directory_path, directory)
                os.mkdir(path)
                mixed_obj.report_obj(band=band, path=path)  # setting a report object
                if args.scenario:
                    # Scenario mode: take these from the scenario's stations
                    ssid = ','.join(sorted({v for v in mixed_obj.sta_info['ssid_list'] if v}))
                    security = ','.join(sorted({v for v in mixed_obj.sta_info['security_list'] if v}))
                # updating ssid, security's for report
                mixed_obj.ssid = ssid
                mixed_obj.security = security

                logger.info(f"List of selected Tests: {args.tests}")
                if args.tests:
                    test_processes = {}
                    port_reset_process, port_reset_parent, checkpoint_events, resume_event = setup_port_reset(
                        mixed_obj, args, port_reset_args)
                    if args.parallel:
                        if "1" in args.tests:
                            t1_parent, t1_child = Pipe()
                            t1 = Process(target=mixed_obj.ping_test,
                                         kwargs={
                                             'ssid': ssid,
                                             'password': password,
                                             'security': security,
                                             'target': args.target,
                                             'interval': args.ping_interval,
                                             'conn': t1_child,
                                             'checkpoint_event': checkpoint_events.get("1"),
                                             'resume_event': resume_event
                                         }
                                         )
                            t1.start()
                            test_processes["1"] = t1
                            # mixed_obj.ping_test(ssid=ssid, password=password, security=security, target=args.target,
                            #                     interval=args.ping_interval)
                        if "2" in args.tests:
                            t2_parent, t2_child = Pipe()
                            t2 = Process(target=mixed_obj.qos_test,
                                         kwargs={
                                             'ssid': ssid,
                                             'password': password,
                                             'security': security,
                                             'ap_name': args.dut_model,
                                             'upstream': args.upstream_port,
                                             'tos': args.tos,
                                             'traffic_type': args.traffic_type,
                                             'side_a_min': args.side_a_min,
                                             'side_b_min': args.side_b_min,
                                             'side_a_max': args.side_a_max,
                                             'side_b_max': args.side_b_min,
                                             'conn': t2_child,
                                             'checkpoint_event': checkpoint_events.get("2"),
                                             'resume_event': resume_event
                                         }
                                         )
                            t2.start()
                            test_processes["2"] = t2
                            # mixed_obj.qos_test(ssid=ssid, password=password, security=security, ap_name=args.dut_model,
                            #                 upstream=args.upstream_port, tos=args.tos, traffic_type=args.traffic_type,
                            #                 side_a_min=args.side_a_min, side_b_min=args.side_b_min,
                            #                 side_a_max=args.side_a_max, side_b_max=args.side_b_min)
                        if "3" in args.tests:
                            t3_parent, t3_child = Pipe()
                            t3 = Process(target=mixed_obj.ftp_test,
                                         kwargs={
                                             'ssid': ssid,
                                             'password': password,
                                             'security': security,
                                             'bands': mixed_obj.band,
                                             'directions': args.direction,
                                             'file_sizes': args.ftp_file_sizes,
                                             'conn': t3_child,
                                             'checkpoint_event': checkpoint_events.get("3"),
                                             'resume_event': resume_event
                                         }
                                         )
                            t3.start()
                            test_processes["3"] = t3
                            # mixed_obj.ftp_test(ssid=ssid, password=password, security=security, bands=band,
                            #                 directions=args.direction, file_sizes=args.ftp_file_sizes)
                        if "4" in args.tests:
                            t4_parent, t4_child = Pipe()
                            t4 = Process(target=mixed_obj.http_test,
                                         kwargs={
                                             'ssid': ssid,
                                             'password': password,
                                             'security': security,
                                             'http_file_size': args.http_file_size,
                                             'target_per_ten': args.target_per_ten,
                                             'conn': t4_child,
                                             'checkpoint_event': checkpoint_events.get("4"),
                                             'resume_event': resume_event
                                         }
                                         )
                            t4.start()
                            test_processes["4"] = t4
                            # mixed_obj.http_test(ssid=ssid, password=password, security=security,
                            #                     http_file_size=args.http_file_size, target_per_ten=args.target_per_ten)
                        if "5" in args.tests:
                            t5_parent, t5_child = Pipe()
                            t5 = Process(target=mixed_obj.multicast_test,
                                         kwargs={
                                             'endp_types': args.mc_traffic_type,
                                             'mc_tos': args.mc_tos,
                                             'side_a_min': args.side_a_min_bps,
                                             'side_b_min': args.side_b_min_bps,
                                             'side_a_pdu': args.side_a_min_pdu,
                                             'side_b_pdu': args.side_b_min_pdu,
                                             'conn': t5_child,
                                             'checkpoint_event': checkpoint_events.get("5"),
                                             'resume_event': resume_event
                                         }
                                         )
                            t5.start()
                            test_processes["5"] = t5
                            # mixed_obj.multicast_test(endp_types=args.mc_traffic_type, mc_tos=args.mc_tos,
                            #                         side_a_min=args.side_a_min_bps, side_b_min=args.side_b_min_bps,
                            #                         side_a_pdu=args.side_a_min_pdu, side_b_pdu=args.side_b_min_pdu)

                        start_port_reset_after_checkpoints(mixed_obj, port_reset_process, checkpoint_events,
                                                           resume_event, test_processes)

                        if "1" in args.tests:
                            mixed_obj.ping_test_obj, mixed_obj.ping_test_status = recv_or_default(
                                t1_parent, t1, ('', False), "Ping test")
                        if "2" in args.tests:
                            qos_result = recv_or_default(t2_parent, t2, ('', '', '', '', False), "QoS test")
                            if mixed_obj.virtual:
                                mixed_obj.throughput_qos_obj, mixed_obj.data_set, mixed_obj.load, mixed_obj.res, mixed_obj.qos_test_status = qos_result
                            else:
                                mixed_obj.qos_test_obj, mixed_obj.data_set, mixed_obj.load, mixed_obj.res, mixed_obj.qos_test_status = qos_result
                        if "3" in args.tests:
                            mixed_obj.ftp_test_obj, mixed_obj.ftp_test_status = recv_or_default(
                                t3_parent, t3, ('', False), "FTP test")
                        if "4" in args.tests:
                            (mixed_obj.http_obj, mixed_obj.dataset, mixed_obj.dataset1, mixed_obj.dataset2,
                             mixed_obj.bytes_rd, mixed_obj.rx_rate, mixed_obj.lis, mixed_obj.http_test_status) = recv_or_default(
                                t4_parent, t4, ([], [], {}, {}, '', '', '', False), "HTTP test")
                        if "5" in args.tests:
                            class temp_multi_cast_obj():
                                def __init__(self, client_dict_A, client_dict_B):
                                    self.client_dict_A = client_dict_A
                                    self.client_dict_B = client_dict_B

                            client_dict_A, client_dict_B, mixed_obj.multicast_test_status = recv_or_default(
                                t5_parent, t5, ([], [], False), "Multicast test")
                            mixed_obj.multicast_test_obj = temp_multi_cast_obj(client_dict_A, client_dict_B)
                    else:
                        if "1" in args.tests:
                            mixed_obj.ping_test(ssid=ssid, password=password, security=security, target=args.target,
                                                interval=args.ping_interval)
                        if "2" in args.tests:
                            mixed_obj.qos_test(ssid=ssid, password=password, security=security, ap_name=args.dut_model,
                                               upstream=args.upstream_port, tos=args.tos, traffic_type=args.traffic_type,
                                               side_a_min=args.side_a_min, side_b_min=args.side_b_min,
                                               side_a_max=args.side_a_max, side_b_max=args.side_b_min)
                        if "3" in args.tests:
                            mixed_obj.ftp_test(ssid=ssid, password=password, security=security,
                                               bands=mixed_obj.band,
                                               directions=args.direction, file_sizes=args.ftp_file_sizes)
                        if "4" in args.tests:
                            mixed_obj.http_test(ssid=ssid, password=password, security=security,
                                                http_file_size=args.http_file_size, target_per_ten=args.target_per_ten)
                        if "5" in args.tests:
                            mixed_obj.multicast_test(endp_types=args.mc_traffic_type, mc_tos=args.mc_tos,
                                                     side_a_min=args.side_a_min_bps, side_b_min=args.side_b_min_bps,
                                                     side_a_pdu=args.side_a_min_pdu, side_b_pdu=args.side_b_min_pdu)
                    collect_port_reset(mixed_obj, port_reset_process, port_reset_parent)
                    # generating overall report
                    mixed_obj.generate_all_report()
                else:
                    print("No Test Selected. Please select the Tests.")
                    exit(0)
        else:
            # the tests will run irrespective to bands
            if args.scenario:
                mixed_obj.band = mixed_obj.sta_info['band_list']
                mixed_obj.radio = mixed_obj.sta_info['radio_list'][0] if mixed_obj.sta_info['radio_list'] else ''
            else:
                mixed_obj.band = Bands[0]   # since all the test are band specific, passing band first item in the list #Todo: need to modify this , for now hardcoded
                mixed_obj.radio = args.twog_radio   # taking a first twog-radio in a list as a default radio #Todo: need to modify this , for now hardcoded
            path = os.path.join(multiple_directory_path)
            mixed_obj.report_obj(band=None, path=path)  # setting a report object
            if args.real:
                if (configure):
                    selected_serial_list = [twog_selected_devices, fiveg_selected_devices, sixg_selected_devices]
                    logger.info(f"All Selected Clients: {selected_serial_list}")
                    for client_list in selected_serial_list:
                        if client_list:
                            mixed_obj.real_client_wifi_config(selected_serial_list=client_list, all_devices=True)
                else:
                    mixed_obj.base_interop_profile.get_devices()
                    mixed_obj.select_real_devices(real_devices=mixed_obj.base_interop_profile)

            elif args.virtual and not args.scenario:
                sta_list_2g, sta_list_5g, sta_list_6g = [], [], []
                if args.twog_num_stations:
                    sta_list_2g = mixed_obj.virtual_client_creation(ssid=args.twog_ssid, password=args.twog_passwd,
                                                                    security=args.twog_security, band='2.4G',
                                                                    radio=args.twog_radio, num_stations=args.twog_num_stations,
                                                                    start_id=args.twog_start_id, all_sta=True)
                if args.fiveg_num_stations:
                    sta_list_5g = mixed_obj.virtual_client_creation(ssid=args.fiveg_ssid, password=args.fiveg_passwd,
                                                                    security=args.fiveg_security, band='5G',
                                                                    radio=args.fiveg_radio, num_stations=args.fiveg_num_stations,
                                                                    start_id=args.fiveg_start_id, all_sta=True)
                if args.sixg_num_stations:
                    sta_list_6g = mixed_obj.virtual_client_creation(ssid=args.sixg_ssid, password=args.sixg_passwd,
                                                                    security=args.sixg_security, band='6G',
                                                                    radio=args.sixg_radio, num_stations=args.sixg_num_stations,
                                                                    start_id=args.sixg_start_id, all_sta=True)
                # updating num stations and station list
                virtual_station_list = sta_list_2g + sta_list_5g + sta_list_6g
                logger.info("List of selected virtual stations: {}".format(virtual_station_list))
                mixed_obj.station_list = virtual_station_list
                mixed_obj.num_staions = args.twog_num_stations + args.fiveg_num_stations + args.sixg_num_stations
            if args.scenario:
                # Scenario mode: take these from the scenario's stations
                ssid = ','.join(sorted({s for s in mixed_obj.sta_info['ssid_list'] if s}))
                security = ','.join(sorted({s for s in mixed_obj.sta_info['security_list'] if s}))
            elif (args.use_default_config):
                ssid = 'Test Configured'
                security = 'Test Configured'
            else:
                ssid = str(args.twog_ssid + ',' + args.fiveg_ssid + ',' + args.sixg_ssid)
                security = str(args.twog_security + ',' + args.fiveg_security + ',' + args.sixg_security)
            mixed_obj.ssid = ssid
            mixed_obj.security = security
            # tests will run with respect to bands
            logger.info(f"List of selected tests: {args.tests}")
            if args.tests:
                test_processes = {}
                port_reset_process, port_reset_parent, checkpoint_events, resume_event = setup_port_reset(
                    mixed_obj, args, port_reset_args)
                if args.parallel:
                    if "1" in args.tests:
                        t1_parent, t1_child = Pipe()
                        t1 = Process(target=mixed_obj.ping_test,
                                     kwargs={
                                         'ssid': ssid,
                                         'password': password,
                                         'security': security,
                                         'target': args.target,
                                         'interval': args.ping_interval,
                                         'conn': t1_child,
                                         'all_bands': True,
                                         'checkpoint_event': checkpoint_events.get("1"),
                                         'resume_event': resume_event
                                     }
                                     )
                        t1.start()
                        test_processes["1"] = t1
                        # mixed_obj.ping_test(ssid=ssid, password=password, security=security, target=args.target,
                        #                     interval=args.ping_interval)
                    if "2" in args.tests:
                        t2_parent, t2_child = Pipe()
                        t2 = Process(target=mixed_obj.qos_test,
                                     kwargs={
                                         'ssid': ssid,
                                         'password': password,
                                         'security': security,
                                         'ap_name': args.dut_model,
                                         'upstream': args.upstream_port,
                                         'tos': args.tos,
                                         'traffic_type': args.traffic_type,
                                         'side_a_min': args.side_a_min,
                                         'side_b_min': args.side_b_min,
                                         'side_a_max': args.side_a_max,
                                         'side_b_max': args.side_b_max,
                                         'conn': t2_child,
                                         'all_bands': True,
                                         'checkpoint_event': checkpoint_events.get("2"),
                                         'resume_event': resume_event
                                     }
                                     )
                        t2.start()
                        test_processes["2"] = t2
                        # mixed_obj.qos_test(ssid=ssid, password=password, security=security, ap_name=args.dut_model,
                        #                 upstream=args.upstream_port, tos=args.tos, traffic_type=args.traffic_type,
                        #                 side_a_min=args.side_a_min, side_b_min=args.side_b_min,
                        #                 side_a_max=args.side_a_max, side_b_max=args.side_b_min)
                    if "3" in args.tests:
                        t3_parent, t3_child = Pipe()
                        t3 = Process(target=mixed_obj.ftp_test,
                                     kwargs={
                                         'ssid': ssid,
                                         'password': password,
                                         'security': security,
                                         'bands': Bands,
                                         'directions': args.direction,
                                         'file_sizes': args.ftp_file_sizes,
                                         'conn': t3_child,
                                         'all_bands': True,
                                         'checkpoint_event': checkpoint_events.get("3"),
                                         'resume_event': resume_event
                                     }
                                     )
                        t3.start()
                        test_processes["3"] = t3
                        # mixed_obj.ftp_test(ssid=ssid, password=password, security=security, bands=band,
                        #                 directions=args.direction, file_sizes=args.ftp_file_sizes)
                    if "4" in args.tests:
                        t4_parent, t4_child = Pipe()
                        t4 = Process(target=mixed_obj.http_test,
                                     kwargs={
                                         'ssid': ssid,
                                         'password': password,
                                         'security': security,
                                         'http_file_size': args.http_file_size,
                                         'target_per_ten': args.target_per_ten,
                                         'conn': t4_child,
                                         'all_bands': True,
                                         'checkpoint_event': checkpoint_events.get("4"),
                                         'resume_event': resume_event
                                     }
                                     )
                        t4.start()
                        test_processes["4"] = t4
                        # mixed_obj.http_test(ssid=ssid, password=password, security=security,
                        #                     http_file_size=args.http_file_size, target_per_ten=args.target_per_ten)
                    if "5" in args.tests:
                        t5_parent, t5_child = Pipe()
                        t5 = Process(target=mixed_obj.multicast_test,
                                     kwargs={
                                         'endp_types': args.mc_traffic_type,
                                         'mc_tos': args.mc_tos,
                                         'side_a_min': args.side_a_min_bps,
                                         'side_b_min': args.side_b_min_bps,
                                         'side_a_pdu': args.side_a_min_pdu,
                                         'side_b_pdu': args.side_b_min_pdu,
                                         'conn': t5_child,
                                         'all_bands': True,
                                         'checkpoint_event': checkpoint_events.get("5"),
                                         'resume_event': resume_event
                                     }
                                     )
                        t5.start()
                        test_processes["5"] = t5
                        # mixed_obj.multicast_test(endp_types=args.mc_traffic_type, mc_tos=args.mc_tos,
                        #                         side_a_min=args.side_a_min_bps, side_b_min=args.side_b_min_bps,
                        #                         side_a_pdu=args.side_a_min_pdu, side_b_pdu=args.side_b_min_pdu)

                    # if "5" in args.tests:
                    #     t5.start()
                    # if "4" in args.tests:
                    #     t4.start()
                    # if "3" in args.tests:
                    #     t3.start()
                    # if "2" in args.tests:
                    #     t2.start()
                    # if "1" in args.tests:
                    #     t1.start()

                    start_port_reset_after_checkpoints(mixed_obj, port_reset_process, checkpoint_events,
                                                       resume_event, test_processes)

                    if "1" in args.tests:
                        mixed_obj.ping_test_obj, mixed_obj.ping_test_status = recv_or_default(
                            t1_parent, t1, ('', False), "Ping test")
                    if "2" in args.tests:
                        qos_result = recv_or_default(t2_parent, t2, ('', '', '', '', False), "QoS test")
                        if mixed_obj.virtual:
                            mixed_obj.throughput_qos_obj, mixed_obj.data_set, mixed_obj.load, mixed_obj.res, mixed_obj.qos_test_status = qos_result
                        else:
                            mixed_obj.qos_test_obj, mixed_obj.data_set, mixed_obj.load, mixed_obj.res, mixed_obj.qos_test_status = qos_result
                    if "3" in args.tests:
                        mixed_obj.ftp_test_obj, mixed_obj.ftp_test_status = recv_or_default(
                            t3_parent, t3, ('', False), "FTP test")
                    if "4" in args.tests:
                        (mixed_obj.http_obj, mixed_obj.dataset, mixed_obj.dataset1, mixed_obj.dataset2,
                         mixed_obj.bytes_rd, mixed_obj.rx_rate, mixed_obj.lis, mixed_obj.http_test_status) = recv_or_default(
                            t4_parent, t4, ([], [], {}, {}, '', '', '', False), "HTTP test")
                    if "5" in args.tests:
                        class temp_multi_cast_obj():
                            def __init__(self, client_dict_A, client_dict_B):
                                self.client_dict_A = client_dict_A
                                self.client_dict_B = client_dict_B

                        client_dict_A, client_dict_B, mixed_obj.multicast_test_status = recv_or_default(
                            t5_parent, t5, ([], [], False), "Multicast test")
                        mixed_obj.multicast_test_obj = temp_multi_cast_obj(client_dict_A, client_dict_B)
                else:
                    if "1" in args.tests:
                        if mixed_obj.dowebgui:
                            try:
                                with open(mixed_obj.result_dir + "/../../Running_instances/{}_{}_running.json".format(mixed_obj.host, mixed_obj.test_name), 'r') as file:
                                    data = json.load(file)
                                    if data["status"] != "Running":
                                        logging.info('Test is stopped by the user')
                                        mixed_obj.stopped = True
                                if not mixed_obj.stopped:
                                    overall_status['ping'] = "started"
                                    overall_status["time"] = datetime.datetime.now().strftime("%Y %d %H:%M:%S")
                                    overall_csv.append(overall_status.copy())
                                    df1 = pd.DataFrame(overall_csv)
                                    df1.to_csv('{}/overall_status.csv'.format(mixed_obj.result_dir), index=False)
                                    mixed_obj.ping_execution = True
                                    mixed_obj.ping_test(ssid=ssid, password=password, security=security, target=args.target,
                                                        interval=args.ping_interval, all_bands=True)
                            except Exception as e:
                                logger.info("Error while running for webui during ping execution: {}".format(e))
                            try:
                                overall_status['ping'] = "stopped"
                                overall_status["time"] = datetime.datetime.now().strftime("%Y %d %H:%M:%S")
                                overall_csv.append(overall_status.copy())
                                df1 = pd.DataFrame(overall_csv)
                                df1.to_csv('{}/overall_status.csv'.format(mixed_obj.result_dir), index=False)
                            except Exception as e:
                                logger.info(e)
                        else:
                            mixed_obj.ping_test(ssid=ssid, password=password, security=security, target=args.target,
                                                interval=args.ping_interval, all_bands=True)
                    if "2" in args.tests:
                        if mixed_obj.dowebgui:
                            try:
                                with open(mixed_obj.result_dir + "/../../Running_instances/{}_{}_running.json".format(mixed_obj.host, mixed_obj.test_name), 'r') as file:
                                    data = json.load(file)
                                    if data["status"] != "Running":
                                        logging.info('Test is stopped by the user')
                                        mixed_obj.stopped = True
                                if not mixed_obj.stopped:
                                    overall_status['qos'] = "started"
                                    overall_status["time"] = datetime.datetime.now().strftime("%Y %d %H:%M:%S")
                                    overall_csv.append(overall_status.copy())
                                    df1 = pd.DataFrame(overall_csv)
                                    df1.to_csv('{}/overall_status.csv'.format(mixed_obj.result_dir), index=False)
                                    mixed_obj.qos_execution = True
                                    mixed_obj.qos_test(ssid=ssid, password=password, security=security, ap_name=args.dut_model,
                                                       upstream=args.upstream_port, tos=args.tos, traffic_type=args.traffic_type,
                                                       side_a_min=args.side_a_min, side_b_min=args.side_b_min,
                                                       side_a_max=args.side_a_max, side_b_max=args.side_b_min, all_bands=True)
                            except Exception as e:
                                logger.info("Error while running for webui during qos execution: {}".format(e))
                            try:
                                overall_status['qos'] = "stopped"
                                overall_status["time"] = datetime.datetime.now().strftime("%Y %d %H:%M:%S")
                                overall_csv.append(overall_status.copy())
                                df1 = pd.DataFrame(overall_csv)
                                df1.to_csv('{}/overall_status.csv'.format(mixed_obj.result_dir), index=False)
                            except Exception as e:
                                logger.info(e)
                        else:
                            mixed_obj.qos_test(ssid=ssid, password=password, security=security, ap_name=args.dut_model,
                                               upstream=args.upstream_port, tos=args.tos, traffic_type=args.traffic_type,
                                               side_a_min=args.side_a_min, side_b_min=args.side_b_min,
                                               side_a_max=args.side_a_max, side_b_max=args.side_b_min, all_bands=True)
                    if "3" in args.tests:
                        if mixed_obj.dowebgui:
                            try:
                                with open(mixed_obj.result_dir + "/../../Running_instances/{}_{}_running.json".format(mixed_obj.host, mixed_obj.test_name), 'r') as file:
                                    data = json.load(file)
                                    if data["status"] != "Running":
                                        logging.info('Test is stopped by the user')
                                        mixed_obj.stopped = True
                                if not mixed_obj.stopped:
                                    overall_status['ftp'] = "started"
                                    overall_status["time"] = datetime.datetime.now().strftime("%Y %d %H:%M:%S")
                                    overall_csv.append(overall_status.copy())
                                    df1 = pd.DataFrame(overall_csv)
                                    df1.to_csv('{}/overall_status.csv'.format(mixed_obj.result_dir), index=False)
                                    mixed_obj.ftp_execution = True
                                    mixed_obj.ftp_test(ssid=ssid, password=password, security=security, bands=Bands,
                                                       directions=args.direction, file_sizes=args.ftp_file_sizes, all_bands=True)
                            except Exception as e:
                                logger.info("Error while running for webui during ftp execution: {}".format(e))
                            try:
                                overall_status['ftp'] = "stopped"
                                overall_status["time"] = datetime.datetime.now().strftime("%Y %d %H:%M:%S")
                                overall_csv.append(overall_status.copy())
                                df1 = pd.DataFrame(overall_csv)
                                df1.to_csv('{}/overall_status.csv'.format(mixed_obj.result_dir), index=False)
                            except Exception as e:
                                logger.info(e)
                        else:
                            mixed_obj.ftp_test(ssid=ssid, password=password, security=security, bands=Bands,
                                               directions=args.direction, file_sizes=args.ftp_file_sizes, all_bands=True)
                    if "4" in args.tests:
                        if mixed_obj.dowebgui:
                            try:
                                with open(mixed_obj.result_dir + "/../../Running_instances/{}_{}_running.json".format(mixed_obj.host, mixed_obj.test_name), 'r') as file:
                                    data = json.load(file)
                                    if data["status"] != "Running":
                                        logging.info('Test is stopped by the user')
                                        mixed_obj.stopped = True
                                if not mixed_obj.stopped:
                                    overall_status['http'] = "started"
                                    overall_status["time"] = datetime.datetime.now().strftime("%Y %d %H:%M:%S")
                                    overall_csv.append(overall_status.copy())
                                    df1 = pd.DataFrame(overall_csv)
                                    df1.to_csv('{}/overall_status.csv'.format(mixed_obj.result_dir), index=False)
                                    mixed_obj.http_execution = True
                                    mixed_obj.http_test(ssid=ssid, password=password, security=security,
                                                        http_file_size=args.http_file_size, target_per_ten=args.target_per_ten,
                                                        all_bands=True)
                            except Exception as e:
                                logger.info("Error while running for webui during http execution: {}".format(e))
                            try:
                                overall_status['http'] = "stopped"
                                overall_status["time"] = datetime.datetime.now().strftime("%Y %d %H:%M:%S")
                                overall_csv.append(overall_status.copy())
                                df1 = pd.DataFrame(overall_csv)
                                df1.to_csv('{}/overall_status.csv'.format(mixed_obj.result_dir), index=False)
                            except Exception as e:
                                logger.info(e)
                        else:
                            mixed_obj.http_test(ssid=ssid, password=password, security=security,
                                                http_file_size=args.http_file_size, target_per_ten=args.target_per_ten,
                                                all_bands=True)
                    if "5" in args.tests:
                        if mixed_obj.dowebgui:
                            try:
                                with open(mixed_obj.result_dir + "/../../Running_instances/{}_{}_running.json".format(mixed_obj.host, mixed_obj.test_name), 'r') as file:
                                    data = json.load(file)
                                    if data["status"] != "Running":
                                        logging.info('Test is stopped by the user')
                                        mixed_obj.stopped = True
                                if not mixed_obj.stopped:
                                    overall_status['mc'] = "started"
                                    overall_status["time"] = datetime.datetime.now().strftime("%Y %d %H:%M:%S")
                                    overall_csv.append(overall_status.copy())
                                    df1 = pd.DataFrame(overall_csv)
                                    df1.to_csv('{}/overall_status.csv'.format(mixed_obj.result_dir), index=False)
                                    mixed_obj.mc_execution = True
                                    mixed_obj.multicast_test(endp_types=args.mc_traffic_type, mc_tos=args.mc_tos,
                                                             side_a_min=args.side_a_min_bps, side_b_min=args.side_b_min_bps,
                                                             side_a_pdu=args.side_a_min_pdu, side_b_pdu=args.side_b_min_pdu,
                                                             all_bands=True)
                            except Exception as e:
                                logger.info(e)
                            try:
                                overall_status['mc'] = "stopped"
                                overall_status["time"] = datetime.datetime.now().strftime("%Y %d %H:%M:%S")
                                overall_csv.append(overall_status)
                                df1 = pd.DataFrame(overall_csv)
                                df1.to_csv('{}/overall_status.csv'.format(mixed_obj.result_dir), index=False)
                            except Exception as e:
                                logger.info(e)
                        else:
                            mixed_obj.multicast_test(endp_types=args.mc_traffic_type, mc_tos=args.mc_tos,
                                                     side_a_min=args.side_a_min_bps, side_b_min=args.side_b_min_bps,
                                                     side_a_pdu=args.side_a_min_pdu, side_b_pdu=args.side_b_min_pdu,
                                                     all_bands=True)
                collect_port_reset(mixed_obj, port_reset_process, port_reset_parent)
                iot_summary = None
                if args.iot_test and args.iot_testname:
                    base = os.path.join("results", args.iot_testname)
                    p = os.path.join(base, "iot_summary.json")
                    if os.path.exists(p):
                        with open(p) as f:
                            iot_summary = json.load(f)
                # generating overall report
                if mixed_obj.dowebgui:
                    try:
                        overall_status["status"] = "completed"
                        overall_status["time"] = datetime.datetime.now().strftime("%Y %d %H:%M:%S")
                        overall_csv.append(overall_status.copy())
                        df1 = pd.DataFrame(overall_csv)
                        df1.to_csv('{}/overall_status.csv'.format(mixed_obj.result_dir), index=False)
                    except Exception as e:
                        logging.info("Error while wrinting status file for webui", e)

                mixed_obj.generate_all_report(iot_summary=iot_summary)
                if mixed_obj.dowebgui:
                    # copying to home directory i.e home/user_name
                    mixed_obj.copy_reports_to_home_dir()
            else:
                print("No Test Selected. Please select the Tests.")
                exit(0)


if __name__ == "__main__":
    main()
