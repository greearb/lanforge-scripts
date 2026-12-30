#!/usr/bin/env python3

'''
    NAME: lf_interop_ping.py

    PURPOSE: lf_interop_ping.py will let the user select real devices, virtual devices or both and then allows them to run
    ping test for user given duration and packet interval on the given target IP or domain name.

    EXAMPLE-1:
    Command Line Interface to run ping test with only virtual clients
    python3 lf_interop_ping.py --mgr 192.168.200.103  --target 192.168.1.3 --virtual --num_sta 1 --radio 1.1.wiphy2 --ssid RDT_wpa2 --security wpa2
    --passwd OpenWifi --ping_interval 1 --ping_duration 1 --server_ip 192.168.1.61 --debug

    EXAMPLE-2:
    Command Line Interface to run ping test with only real clients
    python3 lf_interop_ping.py --mgr 192.168.200.103 --real --target 192.168.1.3 --ping_interval 1 --ping_duration 1 --server_ip 192.168.1.61 --ssid RDT_wpa2 --security wpa2_personal
    --passwd OpenWifi

    EXAMPLE-3:
    Command Line Interface to run ping test with both real and virtual clients
    python3 lf_interop_ping.py --mgr 192.168.200.103 --target 192.168.1.3 --real --virtual --num_sta 1 --radio 1.1.wiphy2 --ssid RDT_wpa2 --security wpa2
    --passwd OpenWifi --ping_interval 1 --ping_duration 1 --server_ip 192.168.1.61

    EXAMPLE-4:
    Command Line Interface to run ping test with existing Wi-Fi configuration on the real devices
    python3 lf_interop_ping.py --mgr 192.168.200.63 --real --target 192.168.1.61 --ping_interval 5 --ping_duration 1 --passwd OpenWifi --use_default_config

    EXAMPLE-5:
    Command Line Interface to run ping test by setting device specific Pass/Fail values in the csv file
    python3 lf_interop_ping.py --mgr 192.168.244.97 --real --target 192.168.1.3 --ping_interval 1 --ping_duration 1 --device_csv_name device.csv
     --use_default_config

    EXAMPLE-6:
    Command Line Interface to run ping test by setting the same expected Pass/Fail value for all devices
    python3 lf_interop_ping.py --mgr 192.168.244.97 --real --target 192.168.1.3 --ping_interval 1 --ping_duration 1 --expected_passfail_value 3
     --use_default_config

    EXAMPLE-7:
    Command Line Interface to run ping test by configuring Real Devices with SSID, Password, and Security
    python3 lf_interop_ping.py --mgr 192.168.244.97 --real --target 192.168.1.3 --ping_interval 1 --ping_duration 1  --ssid RDT_wpa2 --security wpa2
    --passwd OpenWifi --server_ip 192.168.244.97 --wait_time 30

    EXAMPLE-8:
    Command Line Interface to run ping test by Configuring Devices in Groups with Specific Profiles
    python3 lf_interop_ping.py --mgr 192.168.244.97 --real --target 192.168.1.3 --ping_interval 1 --ping_duration 1   --group_name grp3 --file_name g219 --profile_name Open5
     --server_ip 192.168.204.60

    EXAMPLE-9:
    Command Line Interface to run ping test by Configuring Devices in Groups with Specific Profiles with expected Pass/Fail values
    python3 lf_interop_ping.py --mgr 192.168.244.97 --real --target 192.168.1.3 --ping_interval 1 --ping_duration 1   --group_name grp3 --file_name g219 --profile_name Open5
     --expected_passfail_value 3 --server_ip 192.168.204.60

    EXAMPLE-10:
    Command Line Interface for Configuring Devices in Groups with Specific Profiles with device_csv_name
    python3 lf_interop_ping.py --mgr 192.168.244.97 --real --target 192.168.1.3 --ping_interval 1 --ping_duration 1   --group_name grp3 --file_name g219 --profile_name Open5
     --device_csv_name device.csv --server_ip 192.168.204.60

    SCRIPT_CLASSIFICATION : Test

    SCRIPT_CATEGORIES: Performance, Functional, Report Generation

    NOTES:
    1.Use './lf_interop_ping.py --help' to see command line usage and options
    2.Please pass ping_duration in minutes
    3.Please pass ping_interval in seconds
    4.After passing the cli, if --real flag is selected, then a list of available real devices will be displayed on the terminal.
    5.Enter the real device resource numbers seperated by commas (,)

    STATUS: BETA RELEASE

    VERIFIED_ON:
    Working date    - 20/09/2023
    Build version   - 5.4.7
    kernel version  - 6.2.16+

    License: Free to distribute and modify. LANforge systems must be licensed.
    Copyright (C) 2020-2026 Candela Technologies Inc.
'''

import argparse
import time
import sys
import os
import datetime
import json
import pandas as pd
import importlib
import logging
import asyncio
import csv
import re
import shutil
import base64
import statistics
import threading

if 'py-json' not in sys.path:
    sys.path.append(os.path.join(os.path.abspath('..'), 'py-json'))

if 'py-scripts' not in sys.path:
    sys.path.append('/home/lanforge/lanforge-scripts/py-scripts')

from lf_base_interop_profile import RealDevice
from lf_wifi_msgs import ClientAnalysis
from report_v2.lf_report_v2 import lf_report
from report_v2.lf_graph_v2 import lf_bar_graph, lf_bar_graph_horizontal
from station_profile import StationProfile
from typing import List, Optional
from LANforge import LFUtils
# Importing DeviceConfig to apply device configurations for ADB devices and laptops
DeviceConfig = importlib.import_module("py-scripts.DeviceConfig")

logger = logging.getLogger(__name__)
lf_logger_config = importlib.import_module("py-scripts.lf_logger_config")

if sys.version_info[0] != 3:
    print("This script requires Python 3")
    exit(1)

realm = importlib.import_module("py-json.realm")
Realm = realm.Realm


class Ping(Realm):
    BG_NAME_PREFIX = 'bgping'
    # Average RTT (ms) up to which the latency score is 100, and from which it is 0
    LATENCY_FULL_SCORE_MS = 100
    LATENCY_ZERO_SCORE_MS = 300
    # Share of the ping score given to the delivery score and to the latency score
    DELIVERY_WEIGHT = 0.7
    LATENCY_WEIGHT = 0.3
    # Average packet loss (%) up to which the loss is described as minimal, and as moderate
    MINIMAL_PACKET_LOSS_PERCENT = 1.0
    MODERATE_PACKET_LOSS_PERCENT = 5.0
    # How the overall rating is described in the closing key finding
    RATING_PERFORMANCE_DESCRIPTION = {
        'Excellent': 'excellent',
        'Good': 'good',
        'Average': 'inconsistent',
        'Poor': 'poor'
    }

    def __init__(self,
                 host=None,
                 port=None,
                 ssid=None,
                 security=None,
                 password=None,
                 radio=None,
                 target=None,
                 interval=None,
                 lanforge_password='lanforge',
                 sta_list=None,
                 virtual=None,
                 duration=1,
                 real=None,
                 debug=False, file_name=None,
                 profile_name=None,
                 group_name=None,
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
                 server_ip=None,
                 expected_passfail_val=None,
                 csv_name=None,
                 wait_time=60,
                 total_floors: int = None,
                 get_live_view: bool = None,
                 result_dir: str = None,
                 dowebgui: bool = False,
                 test_name: str = None):
        super().__init__(lfclient_host=host,
                         lfclient_port=port)
        self.ssid_list = []
        self.host = host
        self.lanforge_password = lanforge_password
        self.port = port
        self.lfclient_host = host
        self.lfclient_port = port
        self.ssid = ssid
        self.security = security
        self.password = password
        self.radio = radio
        self.target = target
        self.interval = interval
        self.debug = debug
        self.sta_list = sta_list
        self.real_sta_list = []
        self.real_sta_data_dict = {}
        self.enable_virtual = virtual
        self.enable_real = real
        self.duration = duration
        self.android = 0
        self.virtual = 0
        self.linux = 0
        self.windows = 0
        self.mac = 0
        self.result_json = {}
        self.generic_endps_profile = self.new_generic_endp_profile()
        self.generic_endps_profile.type = 'lfping'
        self.generic_endps_profile.dest = self.target
        self.generic_endps_profile.interval = self.interval
        self.Devices = None
        self.total_floors = total_floors
        self.get_live_view = get_live_view
        self.result_dir = result_dir
        self.dowebgui = dowebgui
        self.test_name = test_name
        self.missing_endp_logged = set()
        self.not_running_endp_logged = set()
        self.client_issue_csv_name = "client_issue.csv"
        self.client_issue_data = []
        self.latest_results = {}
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
        self.profile_name = profile_name
        self.file_name = file_name
        self.group_name = group_name
        self.server_ip = server_ip
        self.real = real
        self.expected_passfail_val = expected_passfail_val
        self.csv_name = csv_name
        self.pass_fail_list = []
        self.test_input_list = []
        self.percent_pac_loss = []
        self.wait_time = wait_time
        self.bg_stats = {}
        self.bg_packet_results = {}
        self.bg_start_time = None
        self.bg_stop_time = None
        self.bg_poll_interval = 20
        self.bg_poll_stop = None
        self.bg_poll_thread = None
        self.test_packet_results = {}
        self.test_start_time = None
        self.test_stop_time = None
        self.wifi_analysis = None
        self.wifi_analysis_stats = {}
        self.wifi_analysis_log = None
        self.wifi_analysis_monitoring = False

    def change_target_to_ip(self):

        # checking if target is an IP or a port
        target_parts = self.target.split('.')
        if (self.target.count('.') != 3 and (len(target_parts) == 1 or target_parts[-2].isnumeric())):
            # checking if target is eth1 or 1.1.eth1
            target_port_list = self.name_to_eid(self.target)
            shelf, resource, port, _ = target_port_list
            port_url = '/port/{}/{}/{}?fields=ip'.format(shelf, resource, port)
            response = self.json_get(port_url)
            if not response:
                logger.error("Failed to fetch port info. Received empty response.\nRequested URL: '{}'\nResponse: {}".format(port_url, response))
                raise RuntimeError('The target port {} not found on the LANforge. Please change the target.'.format(self.target))
            if 'interface' not in response:
                logger.error("'interface' key not found in response.\nRequested URL: '{}'\nResponse: {}".format(port_url, response))
                raise RuntimeError('The target port {} not found on the LANforge. Please change the target.'.format(self.target))
            if 'ip' not in response['interface']:
                logger.error("'ip' key not found in response.\nRequested URL: '{}'\nResponse: {}".format(port_url, response))
                raise RuntimeError('The target port {} not found on the LANforge. Please change the target.'.format(self.target))
            self.target = response['interface']['ip']
            logger.info(self.target)
        else:
            logger.info(self.target)

    def cleanup(self, clean_stations=True):
        expected_endp_names = []
        # setting the created_cx and created_endp to empty list and adding the existing endpoints to the list for cleanup
        self.generic_endps_profile.created_cx = []
        self.generic_endps_profile.created_endp = []
        if (self.enable_virtual):
            for station in self.sta_list:
                expected_endp_names.append('{}-{}'.format(self.generic_endps_profile.name_prefix, station.split('.')[2]))
        if (self.enable_real):
            for station in self.real_sta_list:
                expected_endp_names.append('{}-{}'.format(self.generic_endps_profile.name_prefix, station))

        if expected_endp_names:
            endp_url = "/generic/{}".format(','.join(expected_endp_names))
            response = self.json_get(endp_url)
            if not response:
                logger.error("Failed to fetch endpoints for cleanup.\nRequested URL: '{}'\nResponse: {}".format(endp_url, response))
                endpoint = []
            else:
                endpoint = response.get('endpoints', response.get('endpoint', []))
                if isinstance(endpoint, dict):
                    endpoint = [{endpoint['name']: endpoint}]

            present_endp_names = set()
            for endp_entry in endpoint:
                present_endp_names.update(endp_entry.keys())

            for endp_name in expected_endp_names:
                if endp_name in present_endp_names:
                    self.generic_endps_profile.created_endp.append(endp_name)
                    self.generic_endps_profile.created_cx.append('CX_{}'.format(endp_name))

        if (self.enable_virtual and clean_stations):
            # removing virtual stations if existing
            for station in self.sta_list:
                logger.info('Removing the station {} if exists'.format(station))
                self.rm_port(station, check_exists=True)

            if (not LFUtils.wait_until_ports_disappear(base_url=self.host, port_list=self.sta_list, debug=self.debug)):
                logger.info('All stations are not removed or a timeout occured.')
                logger.error('Aborting the test.')
                exit(0)

        logger.info("Cleaning up generic endpoints if exists: cx={}, endp={}".format(self.generic_endps_profile.created_cx, self.generic_endps_profile.created_endp))
        self.generic_endps_profile.cleanup()
        self.generic_endps_profile.created_cx = []
        self.generic_endps_profile.created_endp = []
        logger.info('Cleanup Successful')

    # Args:
    #   devices: Connected RealDevice object which has already populated tracked real device
    #            resources through call to get_devices()
    def select_real_devices(self, real_devices, real_sta_list=None, base_interop_obj=None, device_list=None):
        if real_sta_list is None:
            self.real_sta_list, _, _ = real_devices.query_user(device_list=device_list)
        else:
            self.real_sta_list = real_sta_list
        if base_interop_obj is not None:
            self.Devices = base_interop_obj

        # Need real stations to run interop test
        if (len(self.real_sta_list) == 0):
            raise RuntimeError('There are no real devices in this testbed. Aborting test')

        logger.info(self.real_sta_list)

        for sta_name in self.real_sta_list:
            if sta_name not in real_devices.devices_data:
                logger.error('Real station {} not in devices data, ignoring it from testing'.format(sta_name))
                continue
                # raise ValueError('Real station not in devices data')

            self.real_sta_data_dict[sta_name] = real_devices.devices_data[sta_name]

        # Track number of selected devices
        self.android = self.Devices.android
        self.windows = self.Devices.windows
        self.mac = self.Devices.mac
        self.linux = self.Devices.linux
        d_list = []
        for i in self.real_sta_list:
            device = i.split('.')
            d_list.append(device[0] + '.' + device[1])
        return d_list

    def buildstation(self):
        logger.info('Creating Stations {}'.format(self.sta_list))
        for station_index in range(len(self.sta_list)):
            shelf, resource, port = self.sta_list[station_index].split('.')
            logger.info('{} {} {}'.format(shelf, resource, port))
            station_object = StationProfile(lfclient_url='http://{}:{}'.format(self.host, self.port), local_realm=self, ssid=self.ssid,
                                            ssid_pass=self.password, security=self.security, number_template_='00', up=True, resource=resource, shelf=shelf)
            station_object.use_security(
                security_type=self.security, ssid=self.ssid, passwd=self.password)

            station_object.create(radio=self.radio, sta_names_=[
                self.sta_list[station_index]])
        station_object.admin_up()
        if self.wait_for_ip([self.sta_list[station_index]]):
            self._pass("All stations got IPs", print_=True)
        else:
            self._fail(
                "Stations failed to get IPs", print_=True)

    def check_tab_exists(self):
        generic_url = "generic"
        response = self.json_get(generic_url)
        if not response:
            logger.error("Failed to fetch generic tab data.\nRequested URL: '{}'\nResponse: {}".format(generic_url, response))
            return False
        return True

    def create_generic_endp(self):
        # Virtual stations are tracked in same list as real stations, so need to separate them
        # in order to create generic endpoints for just the virtual stations
        virtual_stations = list(set(self.sta_list).difference(set(self.real_sta_list)))

        if (self.enable_virtual):
            if (self.generic_endps_profile.create(ports=virtual_stations, sleep_time=.5)):
                logger.info('Virtual client generic endpoint creation completed.')
            else:
                raise RuntimeError('Virtual client generic endpoint creation failed.')

        if (self.enable_real):
            real_sta_os_types = [self.real_sta_data_dict[real_sta_name]['ostype'] for real_sta_name in self.real_sta_data_dict]

            if (self.generic_endps_profile.create(ports=self.real_sta_list, sleep_time=.5, real_client_os_types=real_sta_os_types)):
                logger.info('Real client generic endpoint creation completed.')
            else:
                raise RuntimeError('Real client generic endpoint creation failed.')

    def start_generic(self):
        self.generic_endps_profile.start_cx()
        self.test_start_time = time.time()
        # one entry per endpoint, named after the endpoint's client, to record the result of every ping for the connectivity timeline
        self.test_packet_results = {}
        if self.enable_virtual:
            for station in set(self.sta_list).difference(set(self.real_sta_list)):
                self.test_packet_results[station.split('.')[2]] = {}
        if self.enable_real:
            for station in self.real_sta_list:
                self.test_packet_results[station] = {}

    def stop_generic(self):
        self.test_stop_time = time.time()
        if self.missing_endp_logged:
            missing_cx_names = {'CX_{}'.format(endp) for endp in self.missing_endp_logged}
            self.generic_endps_profile.created_endp = [
                endp for endp in self.generic_endps_profile.created_endp
                if endp not in self.missing_endp_logged
            ]
            self.generic_endps_profile.created_cx = [
                cx for cx in self.generic_endps_profile.created_cx
                if cx not in missing_cx_names
            ]
        self.generic_endps_profile.stop_cx()

    def get_results(self):
        logger.debug(self.generic_endps_profile.created_endp)
        endp_url = "/generic/{}".format(','.join(self.generic_endps_profile.created_endp))
        response = self.json_get(endp_url)
        if not response:
            logger.error("Failed to fetch endpoint results.\nRequested URL: '{}'\nResponse: {}".format(endp_url, response))
        else:
            endpoint = response.get('endpoints', response.get('endpoint', []))
            if isinstance(endpoint, dict):
                endpoint = [{endpoint['name']: endpoint}]
            present_endps = {}
            for endp_entry in endpoint:
                for endp_name, endp_response in endp_entry.items():
                    # Use the second-last result when more than one is available.
                    last_results = endp_response.get('last results')
                    if last_results:
                        self.record_packet_results(endp_name, last_results)
                        result_lines = last_results.split('\n')
                        if len(result_lines) > 1:
                            endp_response['last results'] = result_lines[-2]
                    present_endps[endp_name] = endp_response
            self.latest_results.update(present_endps)

        if not self.latest_results:
            logger.error('No ping results were collected for any endpoint during the entire test.')
            return []

        return [{name: data} for name, data in self.latest_results.items()]

    def append_endp_data(self, name, state, response):
        """Save an endpoint state change for the report."""
        self.client_issue_data.append([
            datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            name,
            state,
            response
        ])

    def write_client_issue_csv(self, report_path):
        """Create the endpoint issue CSV in the report folder."""
        if not self.client_issue_data:
            return

        csv_path = os.path.join(report_path, self.client_issue_csv_name)
        with open(csv_path, "w", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(["TIMESTAMP", "ENDP_NAME", "STATE", "API RESPONSE"])
            writer.writerows(self.client_issue_data)

    def check_endpoint_availability(self, expected_endps, present_endps):
        """Log endpoint missing/not-running/recovered transitions and update the tracking sets."""
        endp_url = "/generic/{}".format(','.join(expected_endps))
        for endp_name in expected_endps:
            if endp_name not in present_endps.keys():
                if endp_name not in self.missing_endp_logged:
                    present_endp_names = list(present_endps)
                    logger.warning(
                        "Endpoint '{}' is missing from the monitoring data.\n"
                        "Requested URL: '{}'\n"
                        "Response: {}".format(endp_name, endp_url, present_endp_names))
                    self.append_endp_data(name=endp_name, state="MISSING", response=present_endp_names)
                    self.missing_endp_logged.add(endp_name)
                self.not_running_endp_logged.discard(endp_name)
            elif present_endps[endp_name].get('status').lower() != "run":
                if endp_name not in self.not_running_endp_logged:
                    logger.warning(
                        "Endpoint '{}' is not running in the monitoring data.\n"
                        "Requested URL: '{}'\n"
                        "Response: {}".format(endp_name, endp_url, present_endps[endp_name]))
                    self.append_endp_data(name=endp_name, state=present_endps[endp_name].get('status'), response=present_endps[endp_name])
                    self.not_running_endp_logged.add(endp_name)
                self.missing_endp_logged.discard(endp_name)
            else:
                if endp_name in self.missing_endp_logged or endp_name in self.not_running_endp_logged:
                    logger.info(
                        "Endpoint '{}' is running in the monitoring data\n"
                        "Requested URL: '{}'\n"
                        "Response: {}".format(endp_name, endp_url, present_endps[endp_name]))
                    self.append_endp_data(name=endp_name, state=present_endps[endp_name].get('status'), response=present_endps[endp_name])
                self.missing_endp_logged.discard(endp_name)
                self.not_running_endp_logged.discard(endp_name)

    def is_test_stopped_by_webgui(self):
        """Check the webgui running-instance file to see if the user stopped the test."""
        if not self.dowebgui:
            return False
        running_file = f"{self.result_dir}/../../Running_instances/{self.host}_{self.test_name}_running.json"
        try:
            with open(running_file, "r") as file:
                data = json.load(file)
            if data.get("status") != "Running":
                logger.warning("Test is stopped by the user")
                return True
        except FileNotFoundError:
            logger.warning(f"Running instance file not found: {running_file}")
            return True
        except json.JSONDecodeError:
            logger.warning(f"Running instance file corrupted or empty: {running_file}")
            return True
        except Exception as e:
            logger.error(f"Unexpected error reading running.json: {e}")
            return True
        return False

    def monitor_endp_availability(self, expected_endps, duration=40, interval=5):
        """Retry for up to duration seconds until at least one expected endpoint is present and running."""
        start_time = time.time()
        end_time = start_time + duration
        no_of_attempts = duration // interval
        count = 0
        while (start_time <= end_time):
            count += 1
            if self.is_test_stopped_by_webgui():
                logger.info("Test stopped by user via WebGUI. Exiting monitoring.")
                return False
            if count > 1:
                logger.info("Attempt {} of {} to check endpoints availability".format(count, no_of_attempts))
            endp_url = "/generic/{}".format(','.join(expected_endps))
            response = self.json_get(endp_url)
            if not response:
                logger.error(
                    "Failed to fetch endpoints. Received empty response.\n"
                    f"Requested URL: '{endp_url}'\n"
                    f"Response: {response}")
                response = {}
            endpoint = response.get('endpoints', response.get('endpoint', []))
            if isinstance(endpoint, dict):
                endpoint = [{endpoint['name']: endpoint}]
            present_endps = {}
            for endp_entry in endpoint:
                for endp_name, endp_response in endp_entry.items():
                    # Use the second-last result when more than one is available.
                    last_results = endp_response.get('last results')
                    if last_results:
                        self.record_packet_results(endp_name, last_results)
                        result_lines = last_results.split('\n')
                        if len(result_lines) > 1:
                            endp_response['last results'] = result_lines[-2]
                    present_endps[endp_name] = endp_response
            self.latest_results.update(present_endps)
            self.check_endpoint_availability(expected_endps, present_endps)
            missed = len(self.missing_endp_logged)
            not_run = len(self.not_running_endp_logged)
            if missed == len(expected_endps):
                logger.error("All expected endpoints ({}) are missing from the monitoring data. Retrying... Before giving up and stopping test".format(
                    ", ".join(self.missing_endp_logged)))
            elif not_run == len(expected_endps):
                logger.error("All expected endpoints ({}) are present but not running. Retrying... Before giving up and stopping test".format(
                    ", ".join(self.not_running_endp_logged)))
            elif missed + not_run == len(expected_endps):
                logger.error("Some expected endpoints ({}) are missing and some endpoints ({}) are not running. Retrying... Before giving up and stopping test".format(
                    ", ".join(self.missing_endp_logged), ", ".join(self.not_running_endp_logged)))
            else:
                return True
            time.sleep(interval)
            start_time = time.time()
        return False

    @staticmethod
    def validate_count(value):
        """Return a packet counter as int, 0 when empty, so lists stay aligned with device_names."""
        try:
            return int(float(str(value).replace(',', '').strip()))
        except (TypeError, ValueError):
            return 0

    @staticmethod
    def validate_rtt(min_rtt, avg_rtt, max_rtt):
        """Check whether min/avg/max RTT values represent a real ping result.

        A ping that never got a reply shows up differently per OS: Linux/Mac
        report a negative min and/or max (e.g. min=1000000, max=-1000000,
        avg=0), while Windows reports a flat 0.000/0.000/0.000. Either
        signature means the ping did not succeed, so all three values are
        normalized to 'NA'.
        """
        try:
            min_val = float(str(min_rtt).replace(',', ''))
            avg_val = float(str(avg_rtt).replace(',', ''))
            max_val = float(str(max_rtt).replace(',', ''))
        except (TypeError, ValueError):
            return 'NA', 'NA', 'NA'
        if min_val < 0 or avg_val < 0 or max_val < 0 or (min_val == 0 and avg_val == 0 and max_val == 0):
            return 'NA', 'NA', 'NA'
        return min_rtt, avg_rtt, max_rtt

    def generate_remarks(self, station_ping_data):
        remarks = []

        # NOTE if there are any more ping failure cases that are missed, add them here.

        # checking if ping output is not empty
        if (station_ping_data['last_result'] == ""):
            remarks.append('No output for ping')

        # illegal division by zero error. Issue with arguments.
        if ('Illegal division by zero' in station_ping_data['last_result']):
            remarks.append('Illegal division by zero error. Please re-check the arguments passed.')

        # unknown host
        if ('Totals:  *** dropped: 0  received: 0  failed: 0  bytes: 0' in station_ping_data['last_result'] or 'unknown host' in station_ping_data['last_result']):
            remarks.append('Unknown host. Please re-check the target')

        # checking if IP is existing in the ping command or not for Windows device
        if (station_ping_data['os'] == 'Windows'):
            if ('None' in station_ping_data['command'] or station_ping_data['command'].split('-n')[0].split('-S')[-1] == "  "):
                remarks.append('Station has no IP')

        # network buffer overflow
        if ('ping: sendmsg: No buffer space available' in station_ping_data['last_result']):
            remarks.append('Network buffer overlow')

        # checking for no ping states (min/avg/max were normalized to 'NA' by validate_rtt)
        if (station_ping_data['min_rtt'] == 'NA'):

            # Destination Host Unreachable state
            if ('Destination Host Unreachable' in station_ping_data['last_result']):
                remarks.append('Destination Host Unrechable')

            # Destination Net Unreachable state
            if ('Destination Net Unreachable' in station_ping_data['last_result']):
                remarks.append('Destination Net Unreachable')

            # Name or service not known state
            if ('Name or service not known' in station_ping_data['last_result']):
                remarks.append('Name or service not known')

            # Temporary failure in name resolution (e.g. no network/DNS reachable)
            if ('Temporary failure in name resolution' in station_ping_data['last_result']):
                remarks.append('Temporary failure in name resolution')

            # fall back so an invalid/NA ping result is never left unexplained
            if (not remarks):
                remarks.append('Ping failed - invalid RTT statistics (min/avg/max: NA)')

        return (remarks)

    # Converts an upstream port name to its corresponding IP address if it's not already in IP format.
    def change_port_to_ip(self, upstream_port):
        if upstream_port.count('.') != 3:
            target_port_list = self.name_to_eid(upstream_port)
            shelf, resource, port, _ = target_port_list
            try:
                target_port_ip = self.json_get(f'/port/{shelf}/{resource}/{port}?fields=ip')['interface']['ip']
                upstream_port = target_port_ip
            except Exception:
                logger.warning(f'The upstream port is not an ethernet port. Proceeding with the given upstream_port {upstream_port}.')
            logger.info(f"Upstream port IP {upstream_port}")
        else:
            logger.info(f"Upstream port IP {upstream_port}")
        return upstream_port

    # Calculates pass/fail status for each client based on their result compared to the expected value.
    def get_pass_fail_list(self, os_type):
        # When csv_name is provided, for pass/fail criteria, respective values for each client will be used
        if not self.expected_passfail_val:
            res_list = []
            test_input_list = []
            pass_fail_list = []
            adb_url = '/adb/'
            response = self.json_get(adb_url)
            if not response:
                logger.error("Failed to fetch adb data.\nRequested URL: '{}'\nResponse: {}".format(adb_url, response))
                interop_tab_data = None
            else:
                interop_tab_data = response['devices']
                if isinstance(interop_tab_data, dict):
                    interop_tab_data = [{interop_tab_data['name']: interop_tab_data}]
            for client in range(len(os_type)):
                device_name = self.device_names[client].split(' ')[0:-1][0]
                if os_type[client] != 'Android':
                    res_list.append(device_name)
                else:
                    matched_name = None
                    if interop_tab_data is not None:
                        for dev in interop_tab_data:
                            for item in dev.values():
                                if item['user-name'] == device_name:
                                    matched_name = item['name'].split('.')[2]
                                    break
                            if matched_name is not None:
                                break
                    # Always append one entry so res_list stays aligned with os_type/packets_sent.
                    res_list.append(matched_name if matched_name is not None else device_name)
            with open(self.csv_name, mode='r') as file:
                reader = csv.DictReader(file)
                rows = list(reader)
                # fieldnames = reader.fieldnames
            for device in res_list:
                found = False
                for row in rows:
                    if row['DeviceList'] == device and row['PingPacketLoss %'].strip() != '':
                        test_input_list.append(row['PingPacketLoss %'])
                        found = True
                        break
                if not found:
                    logger.info(f"Ping result for device {device} not found in CSV. Using default packet loss = 10%")
                    test_input_list.append(10)
            self.percent_pac_loss = []
            for i in range(len(self.packets_sent)):
                if self.packets_sent[i] != 0:
                    self.percent_pac_loss.append(((self.packets_sent[i] - self.packets_received[i]) / self.packets_sent[i]) * 100)
                else:
                    self.percent_pac_loss.append(0)
            for i in range(len(test_input_list)):
                if self.packets_sent[i] == 0:
                    pass_fail_list.append('FAIL')
                elif float(test_input_list[i]) >= self.percent_pac_loss[i]:
                    pass_fail_list.append('PASS')
                else:
                    pass_fail_list.append('FAIL')
            self.pass_fail_list = pass_fail_list
            self.test_input_list = test_input_list
        # When expected_passfail_val is provided, for pass/fail criteria, the same value will be used for all clients
        else:
            self.test_input_list = [self.expected_passfail_val for val in range(len(self.device_names))]
            self.percent_pac_loss = []
            for i in range(len(self.packets_sent)):
                if self.packets_sent[i] != 0:
                    self.percent_pac_loss.append(((self.packets_sent[i] - self.packets_received[i]) / self.packets_sent[i]) * 100)
                else:
                    self.percent_pac_loss.append(0)
            pass_fail_list = []
            for i in range(len(self.test_input_list)):
                if self.packets_sent[i] == 0:
                    pass_fail_list.append('FAIL')
                elif float(self.expected_passfail_val) >= self.percent_pac_loss[i]:
                    pass_fail_list.append("PASS")
                else:
                    pass_fail_list.append("FAIL")
            self.pass_fail_list = pass_fail_list

    def add_live_view_images_to_report(self, report: lf_report, report_path: str):
        """
        This function looks for throughput and RSSI images for each floor
        in the 'live_view_images' folder within `self.result_dir`.
        It waits up to **60 seconds** for each image. If an image is found,
        it's added to the `report` on a new page; otherwise, it's skipped.
        """
        test_name = os.path.basename(report_path)
        for floor in range(int(self.total_floors)):
            # Construct expected image paths
            packet_sent_image = os.path.join(self.result_dir, "heatmap_images", f"{test_name}_ping_packet_sent_{floor + 1}.png")
            packet_recv_image = os.path.join(self.result_dir, "heatmap_images", f"{test_name}_ping_packet_recv_{floor + 1}.png")
            packet_loss_image = os.path.join(self.result_dir, "heatmap_images", f"{test_name}_ping_packet_loss_{floor + 1}.png")

            # Wait for all required images to be generated (up to timeout)
            timeout = 60  # seconds
            start_time = time.time()

            while not (os.path.exists(packet_sent_image) and os.path.exists(packet_recv_image) and os.path.exists(packet_loss_image)):
                if time.time() - start_time > timeout:
                    print(f"Timeout: Heatmap images for floor {floor + 1} not found within {timeout} seconds.")
                    break
                time.sleep(1)

            report.set_custom_html('<div style="page-break-before: always;"></div>')
            report.build_custom()
            report.set_obj_html(_obj_title="Ping Packets Sent vs Received vs Lost",
                                _obj="Heatmaps of the packets sent, received and lost by the Wi-Fi clients on floor {}.".format(floor + 1))
            report.build_objective()

            # Generate report sections for each image if it exists, embedding it so the report stays a single file
            for image_path in [packet_sent_image, packet_recv_image, packet_loss_image]:
                if os.path.exists(image_path):
                    with open(image_path, "rb") as image_file:
                        image_base64 = base64.b64encode(image_file.read()).decode("ascii")
                    report.set_custom_html("<div class='chart-card'><img src='data:image/png;base64,{}' alt='' /></div>".format(image_base64))
                    report.build_custom()
                else:
                    logger.warning("Heatmap image {} was not found, skipping it in the report".format(image_path))

    def start_wifi_analysis(self, host, port, device_list):
        """Starts live Wi-Fi message monitoring (ClientAnalysis) for the real clients under test.
        If no device can be resolved, it logs a warning and skips the analysis instead of
        stopping the test.

        Args:
            host (str): LANforge manager IP.
            port (int): LANforge GUI REST port.
            device_list (list): port names of the devices under test, e.g. ["1.10.wlan0"].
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
            self.wifi_analysis = ClientAnalysis(host=host, port=port, device_list=resource_ids, debug=self.debug)
            # start_monitoring() exits if no device is found
            if not self.wifi_analysis.setup_device_entries():
                logger.warning("None of the wifi connectivity analysis devices resolved to a device LANforge knows about")
                self.wifi_analysis = None
                return
            self.wifi_analysis.start_monitoring()
            self.wifi_analysis_monitoring = True
            logger.info("Wi-Fi connectivity analysis started for devices: {}".format(device_list))
        except (Exception, SystemExit) as error:
            logger.warning("Wifi connectivity analysis could not be started: {}".format(error))
            self.wifi_analysis = None

    def stop_wifi_analysis(self):
        """Stops the live Wi-Fi monitoring and stores the per-device stats in
        self.wifi_analysis_stats. Does nothing if monitoring was not started."""
        if not self.wifi_analysis_monitoring:
            return
        self.wifi_analysis_monitoring = False
        if self.wifi_analysis._monitor_file_name:
            self.wifi_analysis_log = os.path.join("Wifi_Messages", self.wifi_analysis._monitor_file_name)
        try:
            self.wifi_analysis_stats = self.wifi_analysis.stop_monitoring()
        except (Exception, SystemExit) as error:
            logger.warning("Wifi connectivity analysis results could not be collected: {}".format(error))

    @staticmethod
    def add_client_graph(report, data_set, series_labels, categories, xaxis_name, title, image_name, colors, tidy=False):
        """Adds an interactive graph with one group of bars per client, and saves its data as a csv in the report folder.
        tidy keeps the y-axis name clear of the client names in the PDF and drops the legend of a graph with a single series."""
        graph = lf_bar_graph_horizontal(_data_set=data_set,
                                        _xaxis_name=xaxis_name,
                                        _yaxis_name="Wireless Clients",
                                        _yaxis_categories=categories,
                                        _graph_title=title,
                                        _graph_image_name=image_name,
                                        _label=series_labels,
                                        _color=colors,
                                        _show_bar_value=True,
                                        _show_legend=not tidy or len(series_labels) > 1,
                                        _fit_axis_name=tidy,
                                        _enable_csv=True)
        report.set_graph_image(graph.build_bar_graph_horizontal())
        report.set_csv_filename(image_name)
        report.move_csv_file()
        report.build_graph()

    def add_wifi_analysis_to_report(self, report):
        """Adds the Wi-Fi connectivity event summary graph and stats table to the report. Does nothing if there are no Wi-Fi analysis stats."""
        self.build_wifi_analysis_section(report, self.wifi_analysis_stats, self.wifi_analysis_log,
                                         {port: data['name'] for port, data in self.result_json.items()})

    @staticmethod
    def build_wifi_analysis_section(report, wifi_analysis_stats, wifi_analysis_log, port_to_name, suffix='', test_label='the ping test'):
        """Adds the Wi-Fi connectivity event summary graph and stats table to the report, port_to_name maps a port to the name shown for it.
        Also copies the Wi-Fi messages the analysis was based on, as JSON and CSV, to the report folder. Does nothing if there are no Wi-Fi analysis stats.
        suffix is added to the graph id and file names, so that a report with several of these sections (lf_mixed_traffic.py)
        does not share them. test_label names the test in the section text."""
        if wifi_analysis_log:
            for extension in ('json', 'csv'):
                messages_file = os.path.splitext(wifi_analysis_log)[0] + '.' + extension
                if os.path.exists(messages_file):
                    try:
                        shutil.copy(messages_file, os.path.join(report.path_date_time, "wifi_analysis_messages{}.{}".format(suffix, extension)))
                    except OSError as error:
                        logger.warning("Wifi analysis messages ({}) could not be copied to the report folder: {}".format(extension, error))
        if not wifi_analysis_stats:
            return
        try:
            devices, connect_attempt, disconnected, scanning, association_rejection, connected, remarks, cx_time = \
                ClientAnalysis.stats_to_lists(wifi_analysis_stats)
            devices = [port_to_name.get(port_name, port_name) for port_name in devices]

            categories = ["Disconnected", "Scans", "Association Attempts", "Association Rejected", "Connected"]
            totals = [sum(disconnected), sum(scanning), sum(connect_attempt), sum(association_rejection), sum(connected)]
            # Red=Disconnected, Yellow=Scans, Orange=Association Attempts, Grey=Rejected, Green=Connected.
            colors = ['#e74c3c', '#f1c40f', '#e67e22', '#95a5a6', '#27ae60']

            report.set_obj_html(
                _obj_title="Client Connectivity Event Summary",
                _obj="This graph summarizes connection-related events observed during {}. "
                     "These metrics provide insight into client stability and wireless connectivity performance.".format(test_label))
            report.build_objective()
            # One series per event, stacked, so every event has its own colour and legend entry
            data_set = [[value if index == series_index else 0 for index, value in enumerate(totals)]
                        for series_index in range(len(categories))]
            graph = lf_bar_graph(_data_set=data_set,
                                 _xaxis_name="",
                                 _yaxis_name="Count",
                                 _xaxis_categories=categories,
                                 _graph_image_name="wifi_connectivity_status" + suffix,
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
            logger.warning("Wifi connectivity analysis could not be added to the report: {}".format(error))

    @staticmethod
    def save_connectivity_statistics_csv(report, names, ports, macs, ssids, bssids, channels, packets_sent, packets_received, packets_dropped,
                                         loss, min_rtt, avg_rtt, max_rtt, total_seconds, uptimes, downtimes, remarks, suffix=''):
        """Saves the ICMP ping statistics of every client behind the connectivity timeline as a CSV in the report folder, one row per client.
        uptimes and downtimes are the seconds of each client, NA for a client without timeline data.
        suffix is added to the file name, so that the sections of one report do not share it."""
        try:
            pd.DataFrame({
                'Wireless Client': names,
                'Port': ports,
                'MAC': macs,
                'SSID': ssids,
                'BSSID': bssids,
                'Channel': channels,
                'Packets Sent': packets_sent,
                'Packets Received': packets_received,
                'Packets Dropped': packets_dropped,
                'Packet Loss %': loss,
                'Min RTT (ms)': min_rtt,
                'AVG RTT (ms)': avg_rtt,
                'Max RTT (ms)': max_rtt,
                'Total Duration (s)': round(total_seconds, 3),
                'Uptime (s)': [uptime if uptime == 'NA' else round(uptime, 3) for uptime in uptimes],
                'Downtime (s)': [downtime if downtime == 'NA' else round(downtime, 3) for downtime in downtimes],
                'Downtime (%)': [round(downtime / total_seconds * 100, 2) if downtime != 'NA' and total_seconds > 0 else 'NA' for downtime in downtimes],
                'Remarks': remarks,
            }).to_csv(os.path.join(report.path_date_time, "client_connectivity_ping_statistics{}.csv".format(suffix)), index=False)
        except OSError as error:
            logger.warning("Ping statistics csv could not be saved: {}".format(error))

    def add_connectivity_timeline_to_report(self, report):
        """Adds the "Wireless Client Connectivity Status vs Time" graph built from the result of every ping of the test:
        green for replies, red for lost pings, and saves the ICMP ping statistics of every client behind it as a CSV in the report folder.
        Does nothing if no ping result was recorded. Needs prepare_report_data()."""
        if not self.test_packet_results or self.test_start_time is None or self.test_stop_time is None:
            return
        try:
            test_seconds = self.test_stop_time - self.test_start_time
            interval = float(self.interval)
            clients, stations, segments = [], [], []
            for port, device_data in self.result_json.items():
                sequences = self.test_packet_results.get(port.split('.')[2] if device_data['os'] == 'Virtual' else port)
                if sequences is None:
                    continue
                spans = []
                if int(device_data['recv']) == 0:
                    # no reply was ever received (for example, the client has no IP), so it never had connectivity
                    spans.append(['drop', 0.0, test_seconds])
                else:
                    covered_until = 0.0
                    for sequence in sorted(sequences):
                        start, end = (sequence - 1) * interval, min(test_seconds, sequence * interval)
                        if end <= start:
                            continue
                        if start > covered_until:
                            spans.append(['up', covered_until, start])
                        spans.append(['drop' if sequences[sequence] == 0 else 'up', start, end])
                        covered_until = max(covered_until, end)
                merged = []
                for span in spans:
                    if merged and merged[-1][0] == span[0]:
                        merged[-1][2] = span[2]
                    else:
                        merged.append(span)
                segments.extend({'clientIndex': len(clients), 'start': round(start, 3), 'end': round(end, 3), 'status': status} for status, start, end in merged)
                clients.append(device_data['name'])
                stations.append(port)
            if not segments:
                return
            payload = {'clients': clients, 'stations': stations, 'segments': segments, 'duration': round(test_seconds, 3),
                       'startEpoch': self.test_start_time, 'emptyMessage': "No time-series ping samples were collected"}
            durations = {}
            for segment in segments:
                client_durations = durations.setdefault(stations[segment['clientIndex']], {'up': 0.0, 'drop': 0.0})
                client_durations[segment['status']] += segment['end'] - segment['start']
            self.save_connectivity_statistics_csv(
                report, [device_data['name'] for device_data in self.result_json.values()], list(self.result_json), self.device_mac, self.device_ssid,
                self.device_bssid, self.device_channels, self.packets_sent, self.packets_received, self.packets_dropped, self.report_scores['loss'],
                self.device_min, self.device_avg, self.device_max, test_seconds,
                [durations[port]['up'] if port in durations else 'NA' for port in self.result_json],
                [durations[port]['drop'] if port in durations else 'NA' for port in self.result_json],
                [','.join(device_data['remarks']) for device_data in self.result_json.values()])
            report.set_obj_html(
                _obj_title="Client Connectivity Results Throughout the Test Duration",
                _obj=("The graph illustrates the connectivity status of all wireless clients during the test based on connectivity monitoring during the test execution. "
                      "Green segments represent successful responses, while red segments indicate packet loss or connectivity drops observed during the test."))
            report.build_objective()
            report.set_custom_html("""
                <div class='chart-card'>
                  <h3>Wireless Client Connectivity Status vs Time</h3>
                  <div id='ping-connectivity-timeline' class='chart'></div>
                  <script>
                    window.__lfModernReport.renderConnectivityTimeline('ping-connectivity-timeline', {payload});
                  </script>
                </div>
                """.format(payload=json.dumps(payload)))
            report.build_custom()
        except Exception as error:
            logger.warning("Connectivity timeline could not be added to the report: {}".format(error))

    @classmethod
    def build_client_scores(cls, packets_sent, packets_received, device_avg):
        """Packet loss, delivery, latency and ping score and the rating of every client."""
        scores = {'loss': [], 'delivery': [], 'latency': [], 'ping': [], 'rating': []}
        for sent, received, avg_rtt in zip(packets_sent, packets_received, device_avg):
            delivery = min(100.0, received / sent * 100) if sent > 0 else 0.0
            if received <= 0 or avg_rtt == 'NA':
                latency = 0.0
            else:
                latency_span = cls.LATENCY_ZERO_SCORE_MS - cls.LATENCY_FULL_SCORE_MS
                latency = max(0.0, min(100.0, (cls.LATENCY_ZERO_SCORE_MS - avg_rtt) / latency_span * 100))
            ping_score = round(cls.DELIVERY_WEIGHT * delivery + cls.LATENCY_WEIGHT * latency, 2)
            scores['loss'].append(round(100.0 - delivery, 2))
            scores['delivery'].append(round(delivery, 2))
            scores['latency'].append(round(latency, 2))
            scores['ping'].append(ping_score)
            scores['rating'].append(lf_report.classify_score_rating(ping_score)[0])
        return scores

    @classmethod
    def add_key_findings_to_report(cls, report, packets_sent, packets_received, device_avg, scores):
        """Adds a short plain-English summary of the test results to the report, closing with the overall performance and rating."""
        total = len(packets_sent)
        responding = [i for i in range(total) if packets_received[i] > 0]
        no_reply = total - len(responding)
        if total == 0:
            findings = ['No ping results were collected for any client during the test.']
        else:
            if no_reply == 0:
                findings = ['All {} client(s) received ping replies from the target during the test.'.format(total)]
            elif not responding:
                findings = ['None of the {} client(s) received ping replies from the target; all recorded 100% packet loss.'.format(total)]
            else:
                findings = ['{} of {} clients ({:.1f}%) received ping replies from the target during the test; {} client(s) received no replies and recorded 100% packet loss.'.format(
                    len(responding), total, len(responding) / total * 100, no_reply)]
            if responding:
                avg_loss = sum(scores['loss'][i] for i in responding) / len(responding)
                if avg_loss <= cls.MINIMAL_PACKET_LOSS_PERCENT:
                    findings.append('Packet loss was minimal for responding clients, averaging {:.2f}% across the {} client(s), indicating reliable communication for connected clients.'.format(
                        avg_loss, len(responding)))
                elif avg_loss <= cls.MODERATE_PACKET_LOSS_PERCENT:
                    findings.append('Packet loss was moderate for responding clients, averaging {:.2f}% across the {} client(s).'.format(
                        avg_loss, len(responding)))
                else:
                    findings.append('Packet loss was high for responding clients, averaging {:.2f}% across the {} client(s), indicating unstable communication.'.format(
                        avg_loss, len(responding)))
            rtts = [device_avg[i] for i in responding if device_avg[i] != 'NA']
            if rtts:
                slow = sum(1 for rtt in rtts if rtt > cls.LATENCY_FULL_SCORE_MS)
                if slow == 0:
                    findings.append('Latency was low for all responding clients, with an average RTT of {:.1f} ms.'.format(sum(rtts) / len(rtts)))
                else:
                    findings.append('Latency {} for most clients, with an average RTT of {:.1f} ms across responding clients; {} client(s) exceeded {} ms.'.format(
                        'remained stable' if slow * 2 <= len(rtts) else 'was high', sum(rtts) / len(rtts), slow, cls.LATENCY_FULL_SCORE_MS))
            overall_rating = lf_report.classify_score_rating(round(sum(scores['ping']) / len(scores['ping']), 2))[0]
            findings.append('Overall, the test demonstrated {} ping performance across clients, based on packet delivery and average RTT latency, '
                            'resulting in an overall {} rating.'.format(cls.RATING_PERFORMANCE_DESCRIPTION.get(overall_rating, overall_rating.lower()), overall_rating))
        items = ''.join("<li style='font-size:14px; line-height:1.5;'>{}</li>".format(point) for point in findings)
        report.set_custom_html("<div class='info-card'><div class='info-card-header'>Key Findings</div>"
                               "<ul style='margin:0; padding-left:20px;'>{}</ul></div>".format(items))
        report.build_custom()

    @classmethod
    def add_client_graphs_to_report(cls, report, names, packets_sent, packets_received, device_avg, scores, suffix='', tidy=False):
        """Adds the per client average RTT, packet loss and packets sent vs received graphs.
        suffix is added to the graph ids, so that the graphs of several sections of one report do not share an id.
        tidy rounds the RTT bars to 2 decimals and tidies the graphs, see add_client_graph()."""
        responding = sorted((device_avg[i], names[i]) for i in range(len(names))
                            if device_avg[i] != 'NA' and packets_received[i] > 0)
        if responding:
            rtts = [rtt for rtt, _ in responding]
            no_reply = len(names) - len(responding)
            report.set_obj_html(
                _obj_title="Per Client Average RTT",
                _obj='The graph below illustrates the average round-trip time observed by each Wi-Fi client during the test. The X-axis represents '
                     'the average RTT in milliseconds, while the Y-axis lists the individual wireless client identifiers.{}<br>'
                     'Average RTT: {:.2f} ms | Median RTT: {:.2f} ms | RTT Range: {:.2f} – {:.2f} ms'.format(
                         ' The {} client(s) that received no replies are not plotted.'.format(no_reply) if no_reply else '',
                         sum(rtts) / len(rtts), statistics.median(rtts), min(rtts), max(rtts)))
            report.build_objective()
            cls.add_client_graph(report, [[round(rtt, 2) for rtt in rtts] if tidy else rtts], ['Average RTT (ms)'], [name for _, name in responding], 'Average RTT (ms)',
                                 'Per Client Average RTT', 'per_client_rtt' + suffix, ['#2f80ed'], tidy)

        lossy = sorted((scores['loss'][i], names[i]) for i in range(len(names)) if scores['loss'][i] > 0)
        if lossy:
            report.set_obj_html(
                _obj_title="Per Client Packet Loss",
                _obj='The graph below illustrates the packet loss percentage observed by each Wi-Fi client during the test. The X-axis represents '
                     'the percentage of sent packets that were not received, while the Y-axis lists the wireless clients that experienced packet loss. '
                     'All other clients recorded 0% packet loss.')
            report.build_objective()
            cls.add_client_graph(report, [[loss for loss, _ in lossy]], ['Packet Loss %'], [name for _, name in lossy], 'Packet Loss (%)',
                                 'Per Client Packet Loss', 'per_client_loss' + suffix, ['#8e44ad'], tidy)
        elif names:
            report.set_obj_html(_obj_title="Per Client Packet Loss", _obj='All clients recorded 0% packet loss.')
            report.build_objective()

        if names:
            report.set_obj_html(
                _obj_title="Per Client Packets Sent vs Received",
                _obj='The graph below compares the number of ICMP packets sent and received by each Wi-Fi client during the test. The X-axis represents '
                     'the packet count, while the Y-axis lists the individual wireless client identifiers. A gap between the two bars indicates lost packets.')
            report.build_objective()
            cls.add_client_graph(report, [packets_sent, packets_received], ['Packets Sent', 'Packets Received'], names, 'Packets',
                                 'Per Client Packets Sent vs Received', 'per_client_packets' + suffix, ['#2f80ed', '#1d9a8a'], tidy)

    def get_group_indices(self, groupdevlist: List[str]) -> List[int]:
        """Positions, in the report's device lists, of the devices that belong to a group."""
        indices = []
        adb_url = '/adb/'
        response = self.json_get(adb_url)
        if not response:
            logger.error("Failed to fetch adb data.\nRequested URL: '{}'\nResponse: {}".format(adb_url, response))
            interop_tab_data = None
        else:
            interop_tab_data = response['devices']
            if isinstance(interop_tab_data, dict):
                interop_tab_data = [{interop_tab_data['name']: interop_tab_data}]
        for i in range(len(self.device_names)):
            for j in groupdevlist:
                # For a string like "test3 Linux":
                # - device_names[i].split(" ")[0:-1][0] gives 'test3' (device name)
                # - device_names[i].split(" ")[-1] gives 'Linux' (OS type)
                # This condition filters out Android clients and matches device name with j
                if j == self.device_names[i].split(" ")[0:-1][0] and self.device_names[i].split(" ")[-1] != 'Android':
                    indices.append(i)
                elif interop_tab_data is not None:
                    for dev in interop_tab_data:
                        for item in dev.values():
                            # For a string like "samsungmob Android":
                            # - device_names[i].split(' ')[0:-1][0] (e.g., 'samsungmob') matches item['user-name']
                            # - The group name (e.g., 'RZCTA09CTXF') matches with item['name'].split('.')[-1]
                            if item['user-name'] == self.device_names[i].split(' ')[0:-1][0] and j == item['name'].split('.')[-1]:
                                indices.append(i)
        return sorted(set(indices))

    def prepare_report_data(self):
        """Fills, from self.result_json, the per-client lists (packets, RTT, MAC, ...) and scores the report is built from.
        Called by generate_report(); lf_mixed_traffic.py then uses the same values for its own report."""
        self.packets_sent = []
        self.packets_received = []
        self.packets_dropped = []
        self.device_names = []
        self.device_modes = []
        self.device_channels = []
        self.device_min = []
        self.device_max = []
        self.device_avg = []
        self.device_mac = []
        self.device_ip = []
        self.device_bssid = []
        self.device_names_with_errors = []
        self.devices_with_errors = []
        self.report_names = []
        self.remarks = []
        self.device_ssid = []
        os_type = []
        for device, device_data in self.result_json.items():
            if device_data['sent'] == '' or device_data['recv'] == '' or device_data['dropped'] == '':
                logger.info('Device data: {} {}'.format(device, device_data))
            os_type.append(device_data['os'])
            self.packets_sent.append(self.validate_count(device_data['sent']))
            self.packets_received.append(self.validate_count(device_data['recv']))
            self.packets_dropped.append(self.validate_count(device_data['dropped']))
            self.device_names.append(device_data['name'] + ' ' + device_data['os'])
            self.device_modes.append(device_data['mode'])
            self.device_channels.append(device_data['channel'])
            self.device_mac.append(device_data['mac'])
            self.device_ip.append(device_data.get('ip') or 'N/A')
            self.device_bssid.append(device_data.get('bssid') or 'N/A')
            self.device_ssid.append(device_data['ssid'])
            # NA (failed ping) is kept as text for the tables and skipped by the graphs
            self.device_min.append(device_data['min_rtt'] if device_data['min_rtt'] == 'NA' else float(device_data['min_rtt'].replace(',', '')))
            self.device_max.append(device_data['max_rtt'] if device_data['max_rtt'] == 'NA' else float(device_data['max_rtt'].replace(',', '')))
            self.device_avg.append(device_data['avg_rtt'] if device_data['avg_rtt'] == 'NA' else float(device_data['avg_rtt'].replace(',', '')))
            if (device_data['os'] == 'Virtual'):
                self.report_names.append('{} {}'.format(device, device_data['os'])[0:25])
            else:
                self.report_names.append('{} {} {}'.format(device, device_data['os'], device_data['name']))
            if (device_data['remarks'] != []):
                self.device_names_with_errors.append(device_data['name'])
                self.devices_with_errors.append(device)
                self.remarks.append(','.join(device_data['remarks']))

        self.report_ports = list(self.result_json)
        self.report_os_type = os_type
        self.report_client_names = [device_data['name'] for device_data in self.result_json.values()]
        self.report_scores = self.build_client_scores(self.packets_sent, self.packets_received, self.device_avg)
        self.report_overall_score = round(sum(self.report_scores['ping']) / len(self.report_scores['ping']), 2) if self.report_scores['ping'] else 0.0

    def get_verdict_summary(self):
        """The overall result of the test as {'rating', 'score'}, for a report that sums up several tests (lf_mixed_traffic.py).
        Needs prepare_report_data() (called by generate_report())."""
        rating, _ = lf_report.classify_score_rating(self.report_overall_score)
        return {'rating': rating, 'score': '{:.2f}%'.format(self.report_overall_score)}

    def add_verdict_to_report(self, report, title='Overall Test Verdict'):
        """Adds the verdict card (devices, target, overall ping score and rating) and the Key Findings. Needs prepare_report_data()."""
        overall_rating, overall_color = lf_report.classify_score_rating(self.report_overall_score)
        report.build_info_card(
            title=title,
            items=[
                {'label': 'Total Devices Tested', 'value': str(len(self.report_ports))},
                {'label': 'Ping Target', 'value': str(self.target)},
                {'label': 'Overall Ping Score', 'value': '{:.2f}%'.format(self.report_overall_score)},
                {'label': 'Overall Rating', 'value': "<span style='color:{}; font-weight:800;'>{}</span>".format(overall_color, overall_rating)},
            ])
        self.add_key_findings_to_report(report, self.packets_sent, self.packets_received, self.device_avg, self.report_scores)

    def add_results_to_report(self, report):
        """Adds the per client RTT, packet loss and packets sent vs received graphs. Needs prepare_report_data()."""
        self.add_client_graphs_to_report(report, self.report_names, self.packets_sent, self.packets_received, self.device_avg,
                                         self.report_scores, tidy=True)

    def add_results_table_to_report(self, report, group_device_map=None, report_path=''):
        """Adds the Overall Tabular Results for all Wi-Fi Clients (one table per group when groups are given), the live view
        images, and the notes on unreachable clients and client remarks. Needs prepare_report_data()."""
        ports = self.report_ports
        os_type = self.report_os_type
        client_names = self.report_client_names
        scores = self.report_scores
        rating_colors = {label: color for _, label, color in lf_report.SCORE_RATING_BANDS}
        # rating note built from the same bands the ratings are classified with, e.g. "Excellent ≥ 90, Good 70–89.99, Average 50–69.99, Poor < 50"
        band_notes, upper_limit = [], None
        for threshold, label, _ in lf_report.SCORE_RATING_BANDS:
            if upper_limit is None:
                band_notes.append("{} ≥ {}".format(label, threshold))
            elif threshold == 0:
                band_notes.append("{} < {}".format(label, upper_limit))
            else:
                band_notes.append("{} {}–{}".format(label, threshold, "{:g}.99".format(upper_limit - 1)))
            upper_limit = threshold

        report.set_obj_html(
            _obj_title='Overall Tabular Results for all Wi-Fi Clients',
            _obj='The below table provides detailed per-client ping results -- IP and MAC address, BSSID, channel, packets sent and received, '
                 'packet loss, average RTT, delivery and latency scores, ping score, and rating -- for all Wi-Fi clients. '
                 'Channel is shown as N/A when the client does not report it.<br>'
                 'Note: Rating (based on Ping Score): {}'.format(", ".join(band_notes)))
        report.build_objective()
        dataframe = pd.DataFrame({
            'Port': ports,
            'Device Type': os_type,
            'Wireless Client': client_names,
            'IP Address': self.device_ip,
            'MAC': self.device_mac,
            'BSSID': self.device_bssid,
            'SSID': self.device_ssid,
            'Channel': self.device_channels,
            'Mode': self.device_modes,
            'Packets Sent': self.packets_sent,
            'Packets Received': self.packets_received,
            'Packets Dropped': self.packets_dropped,
            'Packet Loss %': ['{:.2f}'.format(loss) for loss in scores['loss']],
            'Min RTT (ms)': self.device_min,
            'Average RTT (ms)': [avg if avg == 'NA' else '{:.2f}'.format(avg) for avg in self.device_avg],
            'Max RTT (ms)': self.device_max,
            'Delivery Score': ['{:.2f}'.format(delivery) for delivery in scores['delivery']],
            'Latency Score': ['{:.2f}'.format(latency) for latency in scores['latency']],
            'Ping Score': ['{:.2f}'.format(ping_score) for ping_score in scores['ping']],
            'Rating': scores['rating'],
        })
        if self.real:
            # Calculating the pass/fail criteria when either expected_passfail_val or csv_name is provided
            if self.expected_passfail_val or self.csv_name:
                self.get_pass_fail_list(os_type)
                dataframe['Expected Packet Loss %'] = self.test_input_list
                dataframe['Status'] = ["<span style='color:{}; font-weight:700;'>{}</span>".format('#1a7a2e' if status == 'PASS' else '#e53935', status)
                                       for status in self.pass_fail_list]
            # When groups are provided a seperate table will be generated for each group
            if self.group_name and group_device_map:
                grouped_indices = set()
                for key, val in group_device_map.items():
                    indices = self.get_group_indices(val)
                    grouped_indices.update(indices)
                    if indices:
                        report.set_obj_html("", "Group: {}".format(key))
                        report.build_objective()
                        report.set_table_dataframe(dataframe.iloc[indices].reset_index(drop=True))
                        report.rating_build_table('Rating', rating_colors)
                # clients that are in none of the groups (for example, virtual stations) still get their results shown
                other_indices = [index for index in range(len(dataframe)) if index not in grouped_indices]
                if other_indices:
                    report.set_obj_html("", "Clients not in a group")
                    report.build_objective()
                    report.set_table_dataframe(dataframe.iloc[other_indices].reset_index(drop=True))
                    report.rating_build_table('Rating', rating_colors)
            else:
                report.set_table_dataframe(dataframe)
                report.rating_build_table('Rating', rating_colors)
            if self.get_live_view:
                self.add_live_view_images_to_report(report=report, report_path=report_path or report.path)
        else:
            report.set_table_dataframe(dataframe)
            report.rating_build_table('Rating', rating_colors)

        # only show the NA caveat when at least one device actually has NA latency
        if ('NA' in self.device_min):
            report.set_custom_html("<p style='font-size:13px;'>Note: Stations which are not reachable to the internet, and the ping failed to receive any packets, "
                                   "resulting in 100% packet loss. Hence, the latency is reported as NA.</p>")
            report.build_custom()

        # check if there are remarks for any device. If there are remarks, build table else don't
        if (self.remarks != []):
            report.set_table_title('Notes')
            report.build_table_title()
            dataframe3 = pd.DataFrame({
                'Wireless Client': self.device_names_with_errors,
                'Port': self.devices_with_errors,
                'Remarks': self.remarks
            })
            report.set_table_dataframe(dataframe3)
            report.build_table()

    def generate_report(self, result_json=None, result_dir='Ping_Test_Report', report_path='', config_devices='', group_device_map=None):
        if result_json is not None:
            self.result_json = result_json
        logger.info('Generating Report')

        report = lf_report(_output_pdf='interop_ping.pdf',
                           _output_html='interop_ping.html',
                           _results_dir_name=result_dir,
                           _path=report_path)
        report_path = report.path
        report_path_date_time = report.path_date_time

        self.write_client_issue_csv(report_path_date_time)

        logger.info('path: {}'.format(report_path))
        logger.info('path_date_time: {}'.format(report_path_date_time))

        # setting report title
        client_kind = 'Real' if self.real and not self.enable_virtual else 'Virtual' if self.enable_virtual and not self.real else 'Real and Virtual'
        report.set_title("LANforge Interop<br>Ping Test<br>"
                         "<span style='font-size:0.45em; font-weight:400;'>({} Client Connectivity Validation)</span>".format(client_kind))
        report.build_banner()
        report.set_custom_html('<style>.table-search-bar { display: none !important; }'
                               '@media print { .table-wrap { overflow: visible !important; } '
                               '.chart-card, .table-wrap, .info-card { page-break-inside: avoid; } '
                               'table.data-table { font-size: 9px; } table.data-table th, table.data-table td { padding: 3px 4px; } }</style>')
        report.build_custom()

        self.prepare_report_data()
        os_type = self.report_os_type
        client_names = self.report_client_names

        # objective and description
        report.set_obj_html(_obj_title='Test Overview',
                            _obj='''The ping test assesses network connectivity for wireless clients, such as Android, Linux, Windows, and macOS
                            devices and virtual stations, by sending ICMP echo requests from each client to a target host and measuring the round-trip
                            time (RTT) of every reply. The test detects packet loss, delays, and response-time variations across clients, ensuring
                            effective device communication and helping identify connectivity problems. The expected behavior is for every associated
                            client to receive replies consistently, with low packet loss and stable RTT for the duration of the test.
                            ''')
        report.build_objective()

        self.add_verdict_to_report(report)
        self.add_results_to_report(report)
        self.add_results_table_to_report(report, group_device_map=group_device_map, report_path=report_path)

        self.add_wifi_analysis_to_report(report)
        self.add_connectivity_timeline_to_report(report)

        # Test configuration for devices in device list
        try:
            duration_sec = int(round(float(self.duration) * 60))
            formatted_duration = '{:02d}:{:02d}:{:02d}'.format(duration_sec // 3600, (duration_sec % 3600) // 60, duration_sec % 60)
        except (TypeError, ValueError):
            formatted_duration = str(self.duration)
        config_items = []
        if config_devices == '':
            config_items.append({'label': 'SSID', 'value': self.ssid or ', '.join(sorted(set(str(ssid) for ssid in self.device_ssid)))})
            # the security is only known when an SSID was given to the test
            if self.ssid:
                config_items.append({'label': 'Security', 'value': self.security})
        # Test configuration for devices in groups
        else:
            config_items.append({'label': 'Configuration', 'value': 'Groups:{} -> Profiles:{}'.format(', '.join(config_devices.keys()), ', '.join(config_devices.values()))})
        config_items += [
            {'label': 'Website / IP', 'value': str(self.target)},
            {'label': 'Ping Interval (s)', 'value': str(self.interval)},
            {'label': 'Test Duration (hh:mm:ss)', 'value': formatted_duration},
        ]
        report.build_info_card(title='Test Configuration', items=config_items)

        # Device summary card (device type breakdown plus per device table), same as the other modern reports
        report.build_device_summary_card([{'name': name, 'platform': platform} for name, platform in zip(client_names, os_type)])

        # closing
        report.build_footer()
        report.write_html()
        report.write_pdf(_orientation='Landscape')

    def generate_dataframe(self, groupdevlist: List[str], device_names: List[str], device_mac: List[str], device_channels: List[str], device_ssid: List[str], device_modes: List[str],
                           packets_sent: List[int], packets_received: List[int], packets_dropped: List[int], percent_pac_loss: List[float], test_input_list: List[str],
                           pass_fail_list: List[str]) -> Optional[pd.DataFrame]:
        """
        Creates a separate DataFrame for each group of devices.

        Returns:
            DataFrame: A DataFrame for each device group.
            Returns None if neither device in a group is configured.
        """
        dev_names = []
        dev_mac = []
        dev_channels = []
        dev_ssid = []
        dev_modes = []
        pack_sent = []
        pack_received = []
        pac_dropped = []
        pac_loss = []
        input_list = []
        pass_fail = []
        adb_url = '/adb/'
        response = self.json_get(adb_url)
        if not response:
            logger.error("Failed to fetch adb data.\nRequested URL: '{}'\nResponse: {}".format(adb_url, response))
            interop_tab_data = None
        else:
            interop_tab_data = response['devices']
            if isinstance(interop_tab_data, dict):
                interop_tab_data = [{interop_tab_data['name']: interop_tab_data}]
        for i in range(len(device_names)):
            for j in groupdevlist:
                # For a string like "1.360 Lin test3":
                # - device_names[i].split(" ")[0:-1][0] gives 'test3' (device name)
                # - device_names[i].split(" ")[-1] gives 'Lin' (OS type)
                # This condition filters out Android clients and matches device name with j
                if j == device_names[i].split(" ")[0:-1][0] and device_names[i].split(" ")[-1] != 'Android':
                    dev_names.append(device_names[i])
                    dev_mac.append(device_mac[i])
                    dev_channels.append(device_channels[i])
                    dev_ssid.append(device_ssid[i])
                    dev_modes.append(device_modes[i])
                    pack_sent.append(packets_sent[i])
                    pack_received.append(packets_received[i])
                    pac_dropped.append(packets_dropped[i])
                    if self.expected_passfail_val or self.csv_name:
                        pac_loss.append(percent_pac_loss[i])
                        input_list.append(test_input_list[i])
                        pass_fail.append(pass_fail_list[i])
                elif interop_tab_data is not None:
                    for dev in interop_tab_data:
                        for item in dev.values():
                            # For a string like 1.15 android samsungmob:
                            # - device_names[i].split(' ')[0:-1][0] (e.g., 'samsungmob') matches item['user-name']
                            # - The group name (e.g., 'RZCTA09CTXF') matches with item['name'].split('.')[-1]
                            if item['user-name'] == device_names[i].split(' ')[0:-1][0] and j == item['name'].split('.')[-1]:
                                dev_names.append(device_names[i])
                                dev_mac.append(device_mac[i])
                                dev_channels.append(device_channels[i])
                                dev_ssid.append(device_ssid[i])
                                dev_modes.append(device_modes[i])
                                pack_sent.append(packets_sent[i])
                                pack_received.append(packets_received[i])
                                pac_dropped.append(packets_dropped[i])
                                if self.expected_passfail_val or self.csv_name:
                                    pac_loss.append(percent_pac_loss[i])
                                    input_list.append(test_input_list[i])
                                    pass_fail.append(pass_fail_list[i])
        if len(dev_names) != 0:
            dataframe = {
                'Wireless Client': dev_names,
                'MAC': dev_mac,
                'Channel': dev_channels,
                'SSID ': dev_ssid,
                'Mode': dev_modes,
                'Packets Sent': pack_sent,
                'Packets Received': pack_received,
                'Packets Loss': pac_dropped,
            }
            if self.expected_passfail_val or self.csv_name:
                dataframe[' Percentage of Packet loss %'] = pac_loss
                dataframe['Expected Packet loss %'] = input_list
                dataframe['Status '] = pass_fail
            return dataframe
        else:
            return None

    def start_background_ping(self, device_list):
        """Starts a ping on the real clients of the calling test. Returns True when it is running."""
        self.generic_endps_profile.name_prefix = self.BG_NAME_PREFIX

        if not self.target:
            logger.error("No background ping target was given, the background ping is disabled")
            return False

        if not self.check_tab_exists():
            logger.error("The Generic tab is not available, skipping the background ping")
            return False

        try:
            self.change_target_to_ip()
        except RuntimeError as e:
            logger.warning("Could not resolve the background ping target {}, using it as given: {}".format(self.target, e))
        self.generic_endps_profile.dest = self.target
        self.generic_endps_profile.interval = self.interval

        try:
            devices = RealDevice(manager_ip=self.host, selected_bands=[])
            devices.get_devices()
        except Exception as e:
            logger.error("Background ping could not read the devices from the LANforge, skipping it: {}".format(e))
            return False

        pingable = []
        for port in device_list or []:
            hw_version = devices.devices_data.get(port, {}).get('hw version', '')
            if port not in devices.devices_data or (hw_version.startswith('Apple') and 'Apple/x86' not in hw_version):
                logger.warning("Skipping {} for the background ping, it is not a real client that can run a ping".format(port))
            else:
                pingable.append(port)
        if not pingable:
            logger.error("No real devices were found for the background ping, skipping it")
            return False

        self.select_real_devices(real_devices=devices, real_sta_list=pingable, base_interop_obj=devices)
        self.sta_list = list(self.real_sta_list)
        self.bg_packet_results = {device: {} for device in self.real_sta_list}

        try:
            self.cleanup()
            self.create_generic_endp()
            for endpoint in self.generic_endps_profile.created_endp:
                self.generic_endps_profile.set_report_timer(endp_name=endpoint, timer=250)
            self.start_generic()
        except Exception as e:
            logger.error("Background ping could not be started: {}".format(e))
            return False

        self.bg_start_time = time.time()
        self.bg_poll_interval = min(20, max(1, 50 * float(self.interval)))
        if self.bg_poll_stop is None:
            self.bg_poll_stop = threading.Event()
        self.bg_poll_stop.clear()
        self.bg_poll_thread = threading.Thread(target=self.poll_background_ping, daemon=True)
        self.bg_poll_thread.start()
        logger.info("Background ping started on {} towards {}".format(self.real_sta_list, self.target))
        return True

    def poll_background_ping(self):
        """Polls the background ping endpoints until the ping is stopped, warning when one is not running."""
        reported_status = {}
        while not self.bg_poll_stop.wait(self.bg_poll_interval):
            try:
                for entry in self.get_results():
                    for endpoint, data in entry.items():
                        status = str(data.get('status'))
                        if time.time() - self.bg_start_time > 15:
                            if status.lower() != 'run' and reported_status.get(endpoint) != status:
                                logger.warning("Background ping endpoint {} is {} while the test is running".format(endpoint, status))
                            reported_status[endpoint] = status
            except Exception as e:
                logger.warning("Background ping polling failed: {}".format(e))

    def record_packet_results(self, endpoint, last_results):
        """Records the RTT of each ping reply in an endpoint's output, and marks a sequence lost where the running drop count rises across a gap."""
        client = endpoint[len(self.generic_endps_profile.name_prefix) + 1:]
        sequences = self.bg_packet_results.get(client)
        if sequences is None:
            sequences = self.test_packet_results.get(client)
        if sequences is None:
            return
        previous = None
        for line in last_results.split('\n'):
            seq_match = re.search(r'icmp_seq=(\d+)', line)
            rtt_match = re.search(r'time[=<]\s*([0-9.]+)\s*ms', line, re.IGNORECASE)
            drop_match = re.search(r'drop:\s*(\d+)', line)
            if not seq_match or not rtt_match:
                continue
            sequence = int(seq_match.group(1))
            sequences[sequence] = float(rtt_match.group(1))
            if not drop_match:
                continue
            drops = int(drop_match.group(1))
            if previous is not None and sequence > previous[0]:
                new_drops = min(sequence - previous[0] - 1, drops - previous[1])
                for lost in range(previous[0] + 1, previous[0] + 1 + new_drops):
                    sequences.setdefault(lost, 0.0)
            if previous is None or sequence > previous[0]:
                previous = (sequence, drops)

    @staticmethod
    def get_packet_counts(data):
        """Returns (sent, received, dropped) for an endpoint reading."""
        sent = int(data.get('tx pkts') or 0)
        received = int(data.get('rx pkts') or 0)
        dropped = int(data.get('dropped') or 0)
        rx_match = re.search(r'rx:\s*(\d+)', data.get('last results') or '')
        drop_match = re.search(r'drop:\s*(\d+)', data.get('last results') or '')
        if rx_match and drop_match and int(rx_match.group(1)) + int(drop_match.group(1)) > sent:
            received, dropped = int(rx_match.group(1)), int(drop_match.group(1))
            sent = received + dropped
        return sent, received, dropped

    def stop_background_ping(self):
        """Stops the background ping and collects the per-client results. Warns for any client with no ping data."""
        if self.bg_poll_stop is not None:
            self.bg_poll_stop.set()
        if self.bg_poll_thread:
            self.bg_poll_thread.join(timeout=10)
        during_test = dict(self.latest_results)

        before_stop = {}
        for entry in self.get_results():
            for endpoint, data in entry.items():
                before_stop[endpoint] = dict(data)

        self.bg_stop_time = time.time()
        self.stop_generic()
        time.sleep(3)

        after_stop = {}
        for entry in self.get_results():
            for endpoint, data in entry.items():
                after_stop[endpoint] = data

        self.bg_stats = {}
        for device in self.real_sta_list:
            endpoint = self.BG_NAME_PREFIX + '-' + device
            readings = [snapshot[endpoint] for snapshot in (during_test, before_stop, after_stop) if snapshot.get(endpoint)]
            readings.sort(key=lambda reading: self.get_packet_counts(reading)[0], reverse=True)
            data = readings[0] if readings else {}
            sent, received, dropped = self.get_packet_counts(data) if data else (0, 0, 0)
            final_sent = self.get_packet_counts(after_stop[endpoint])[0] if after_stop.get(endpoint) else 0
            if sent > final_sent:
                logger.info("Background ping endpoint for {} showed {} sent after the stop but {} sent earlier, using the fuller earlier reading".format(
                    device, final_sent, sent))
            last_result = data.get('last results') or ''
            rtt_line = next((reading['last results'] for reading in readings if 'min/avg/max' in (reading.get('last results') or '')), '')
            min_rtt, avg_rtt, max_rtt = 'NA', 'NA', 'NA'
            if rtt_line:
                rtt_values = rtt_line.split('min/avg/max:', 1)[1].strip().split()[0].split('/')
                if len(rtt_values) == 3:
                    min_rtt, avg_rtt, max_rtt = self.validate_rtt(rtt_values[0], rtt_values[1], rtt_values[2])
            collected = self.bg_packet_results.get(device) or {}
            collected_rtts = [rtt for rtt in collected.values() if rtt > 0]
            if len(collected) > sent:
                logger.info("Background ping endpoint for {} showed {} sent at the end of the test, using the {} pings recorded during the test".format(
                    device, sent, len(collected)))
                sent, received = len(collected), len(collected_rtts)
                dropped = sent - received
                if collected_rtts and min_rtt == 'NA':
                    min_rtt = round(min(collected_rtts), 3)
                    avg_rtt = round(sum(collected_rtts) / len(collected_rtts), 3)
                    max_rtt = round(max(collected_rtts), 3)

            eid = self.name_to_eid(device)
            response = self.json_get('/port/{}/{}/{}?fields=mac,channel,signal,phantom,down,ip'.format(eid[0], eid[1], eid[2]))
            port_data = response.get('interface', {}) if response else {}
            device_info = self.real_sta_data_dict[device]
            entry = {
                'device': device,
                'name': device_info['user'] or device_info['hostname'],
                'mac': port_data.get('mac', ''),
                'channel': port_data.get('channel', ''),
                'rssi': str(port_data.get('signal', '')).split(' ')[0],
                'os': {'windows': 'Windows', 'macos': 'Mac', 'linux': 'Linux', 'android': 'Android'}[device_info['ostype']],
                'command': data.get('command', ''),
                'sent': sent,
                'recv': received,
                'dropped': dropped,
                'loss_percent': round(((sent - received) / sent) * 100, 2) if sent else 'NA',
                'min_rtt': min_rtt if min_rtt == 'NA' else float(str(min_rtt).replace(',', '')),
                'avg_rtt': avg_rtt if avg_rtt == 'NA' else float(str(avg_rtt).replace(',', '')),
                'max_rtt': max_rtt if max_rtt == 'NA' else float(str(max_rtt).replace(',', '')),
                'last_result': last_result,
            }
            entry['remarks'] = self.generate_remarks(entry)
            self.bg_stats[device] = entry
            logger.info("Background ping result for {} ({}): sent={}, received={}, dropped={}, min/avg/max={}/{}/{}".format(
                device, entry['name'], sent, received, dropped, min_rtt, avg_rtt, max_rtt))

            if not last_result:
                logger.warning("No background ping data for {} ({}): endpoint {} returned no output. Port manager shows phantom={}, down={}, ip={}. "
                               "Remarks: {}".format(device, entry['name'], self.BG_NAME_PREFIX + '-' + device, port_data.get('phantom', 'unknown'),
                                                    port_data.get('down', 'unknown'), port_data.get('ip', 'unknown'), entry['remarks']))
            elif entry['remarks']:
                logger.warning("Background ping on {} ({}) reported: {}".format(device, entry['name'], entry['remarks']))

        return self.bg_stats

    def add_background_ping_to_report(self, report, suffix='', csv_file=None, date_axis=False):
        """Adds the background ping timeline and duration summary when results are available.
        suffix is added to the graph id, so that a report with several of these sections (lf_mixed_traffic.py)
        does not share it.

        csv_file: optional path; when given, the per client ping statistics behind the timeline (packets sent, received and
        dropped, loss, RTT, uptime and downtime) are also saved there as a CSV.
        date_axis: label the timeline's time axis with the date and clock time of the test instead of elapsed seconds."""
        if not self.bg_stats:
            return False

        test_seconds = self.bg_stop_time - self.bg_start_time
        timeline_seconds = round(test_seconds, 3)
        interval = float(self.interval)
        duration = str(datetime.timedelta(seconds=int(test_seconds)))
        rows, csv_rows = [], []
        clients, stations, segments = [], [], []
        for device, stats in self.bg_stats.items():
            sequences = self.bg_packet_results.get(device, {})
            spans = []
            covered_until = 0.0
            for sequence in sorted(sequences):
                start = max(0.0, (sequence - 1) * interval)
                end = min(test_seconds, sequence * interval)
                if end <= start:
                    continue
                if start > covered_until:
                    spans.append(['up', covered_until, start])
                spans.append(['drop' if sequences[sequence] == 0 else 'up', start, end])
                covered_until = max(covered_until, end)
            if covered_until < test_seconds:
                spans.append(['drop', covered_until, test_seconds])
            merged = []
            for span in spans:
                if merged and merged[-1][0] == span[0]:
                    merged[-1][2] = span[2]
                else:
                    merged.append(span)
            durations = {'up': 0.0, 'drop': 0.0}
            for status, start, end in merged:
                start, end = round(start, 3), round(end, 3)
                segments.append({'clientIndex': len(clients), 'start': start, 'end': end, 'status': status})
                durations[status] += end - start
            rows.append({
                'Wireless Client': stats['name'],
                'MAC': stats['mac'],
                'RSSI (dBm)': stats['rssi'],
                'Channel': stats['channel'],
                'Total Duration (s)': timeline_seconds,
                'Uptime (s)': round(durations['up'], 3),
                'Downtime (%)': round(durations['drop'] / timeline_seconds * 100, 2) if timeline_seconds > 0 else 'NA',
                'AVG RTT (ms)': stats['avg_rtt'],
            })
            csv_rows.append({
                'Wireless Client': stats['name'],
                'Port': device,
                'MAC': stats['mac'],
                'RSSI (dBm)': stats['rssi'],
                'Channel': stats['channel'],
                'Packets Sent': stats['sent'],
                'Packets Received': stats['recv'],
                'Packets Dropped': stats['dropped'],
                'Packet Loss %': stats['loss_percent'],
                'Min RTT (ms)': stats['min_rtt'],
                'AVG RTT (ms)': stats['avg_rtt'],
                'Max RTT (ms)': stats['max_rtt'],
                'Total Duration (s)': timeline_seconds,
                'Uptime (s)': round(durations['up'], 3),
                'Downtime (s)': round(durations['drop'], 3),
                'Downtime (%)': round(durations['drop'] / timeline_seconds * 100, 2) if timeline_seconds > 0 else 'NA',
                'Remarks': stats['remarks'],
            })
            clients.append(stats['name'])
            stations.append(device)
        if csv_file:
            try:
                pd.DataFrame(csv_rows).to_csv(csv_file, index=False)
            except OSError as e:
                logger.warning("Background ping statistics csv could not be saved: {}".format(e))
        try:
            report.set_obj_html(
                _obj_title="Client Connectivity Results Throughout the Test Duration",
                _obj=("The ping timeline estimates reachability to the test target. Green time counts as uptime and includes gaps before a recorded sample. "
                      "Red time counts as downtime and includes lost pings and time after the last recorded sample. Clients with no samples show as down for the full test."))
            report.build_objective()
            payload = {'clients': clients, 'stations': stations, 'segments': segments, 'duration': timeline_seconds,
                       'emptyMessage': "No time-series ping samples were collected"}
            if date_axis:
                payload['startEpoch'] = self.bg_start_time
            report.set_custom_html("""
                <div class='chart-card'>
                  <h3>Wireless Client Connectivity Status vs Time</h3>
                  <div id='background-ping-connectivity-timeline{suffix}' class='chart'></div>
                  <script>
                    window.__lfModernReport.renderConnectivityTimeline('background-ping-connectivity-timeline{suffix}', {payload});
                  </script>
                </div>
                """.format(payload=json.dumps(payload), suffix=suffix))
            report.build_custom()
            report.set_table_title("Ping statistics collected for all wireless clients during the test (target {}, duration {}, {}s interval)".format(
                self.target, duration, self.interval))
            report.build_table_title()
            report.set_table_dataframe(pd.DataFrame(rows))
            report.build_table()
        except Exception as e:
            logger.warning("Background ping statistics could not be added to the report: {}".format(e))
            return False

        return True


def validate_args(args):
    # input sanity
    if args.virtual is False and args.real is False:
        logger.error('Atleast one of --real or --virtual is required')
        exit(1)
    if args.virtual is True and args.radio is None:
        logger.error('--radio required')
        exit(1)
    if args.virtual is True and args.ssid is None:
        logger.error('--ssid required for virtual stations')
        exit(1)
    if args.ssid and args.passwd and args.group_name and args.profile_name:
        logger.error('either --ssid,--password,--security or --profile_name,--group_name should be given')
        exit(1)
    if args.use_default_config is False and args.group_name is None and args.file_name is None and args.profile_name is None:
        if args.ssid is None:
            logger.error('--ssid required for Wi-Fi configuration')
            exit(1)

        if args.security.lower() != 'open' and args.passwd == '[BLANK]':
            logger.error('--passwd required for Wi-Fi configuration')
            exit(1)

        if args.server_ip is None:
            logger.error('--server_ip or upstream ip required for Wi-fi configuration')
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
    # Get group and profile values from arguments and convert comma-separated strings into lists
    if args.group_name:
        selected_groups = args.group_name.split(',')
    else:
        selected_groups = []  # Default to empty list if group name is not provided
    if args.profile_name:
        selected_profiles = args.profile_name.split(',')
    else:
        selected_profiles = []  # Default to empty list if profile name is not provided
    if len(selected_groups) != len(selected_profiles):
        logger.error("Number of groups should match number of profiles")
        exit(1)
    if args.device_csv_name and args.expected_passfail_value:
        logger.error("Enter either --device_csv_name or --expected_passfail_value")
        exit(1)


def main():

    help_summary = '''\
The Candela Tech ping test is to evaluate network connectivity and measure the round-trip time taken for
data packets to travel from the source to the destination and back. It helps assess the reliability and latency of the network,
identifying any packet loss, delays, or variations in response times. The test aims to ensure that devices can communicate
effectively over the network and pinpoint potential issues affecting connectivity.
    '''

    parser = argparse.ArgumentParser(
        prog='interop_ping.py',
        formatter_class=argparse.RawTextHelpFormatter,
        epilog='''
            Allows user to run the ping test on a target IP or port for the given duration and packet interval
            with either selected number of virtual stations or provides the list of available real devices
            and allows the user to select the real devices and run ping test on them.
        ''',
        description='''
        NAME: lf_interop_ping.py

        PURPOSE: lf_interop_ping.py will let the user select real devices, virtual devices or both and then allows them to run
        ping test for user given duration and packet interval on the given target IP or domain name.

        EXAMPLE-1:
        Command Line Interface to run ping test with only virtual clients
        python3 lf_interop_ping.py --mgr 192.168.200.103  --target 192.168.1.3 --virtual --num_sta 1 --radio 1.1.wiphy2 --ssid RDT_wpa2 --security wpa2
        --passwd OpenWifi --ping_interval 1 --ping_duration 1 --server_ip 192.168.1.61 --debug

        EXAMPLE-2:
        Command Line Interface to run ping test with only real clients
        python3 lf_interop_ping.py --mgr 192.168.200.103 --real --target 192.168.1.3 --ping_interval 1 --ping_duration 1 --server_ip 192.168.1.61 --ssid RDT_wpa2
        --security wpa2_personal --passwd OpenWifi

        EXAMPLE-3:
        Command Line Interface to run ping test with both real and virtual clients
        python3 lf_interop_ping.py --mgr 192.168.200.103 --target 192.168.1.3 --real --virtual --num_sta 1 --radio 1.1.wiphy2 --ssid RDT_wpa2 --security wpa2
        --passwd OpenWifi --ping_interval 1 --ping_duration 1 --server_ip 192.168.1.61

        EXAMPLE-4:
        Command Line Interface to run ping test with existing Wi-Fi configuration on the real devices
        python3 lf_interop_ping.py --mgr 192.168.200.63 --real --target 192.168.1.61 --ping_interval 5 --ping_duration 1 --passwd OpenWifi --use_default_config

        EXAMPLE-5:
        Command Line Interface to run ping test by setting device specific Pass/Fail values in the csv file
        python3 lf_interop_ping.py --mgr 192.168.244.97 --real --target 192.168.1.3 --ping_interval 1 --ping_duration 1 --device_csv_name device.csv
        --use_default_config

        EXAMPLE-6:
        Command Line Interface to run ping test by setting the same expected Pass/Fail value for all devices
        python3 lf_interop_ping.py --mgr 192.168.244.97 --real --target 192.168.1.3 --ping_interval 1 --ping_duration 1 --expected_passfail_value 3
        --use_default_config

        EXAMPLE-7:
        Command Line Interface to run ping test by configuring Real Devices with SSID, Password, and Security
        python3 lf_interop_ping.py --mgr 192.168.244.97 --real --target 192.168.1.3 --ping_interval 1 --ping_duration 1  --ssid RDT_wpa2 --security wpa2
        --passwd OpenWifi --server_ip 192.168.244.97 --wait_time 30

        EXAMPLE-8:
        Command Line Interface to run ping test by Configuring Devices in Groups with Specific Profiles
        python3 lf_interop_ping.py --mgr 192.168.244.97 --real --target 192.168.1.3 --ping_interval 1 --ping_duration 1   --group_name grp3 --file_name g219 --profile_name Open5
        --server_ip 192.168.204.60

        EXAMPLE-9:
        Command Line Interface to run ping test by Configuring Devices in Groups with Specific Profiles with expected Pass/Fail values
        python3 lf_interop_ping.py --mgr 192.168.244.97 --real --target 192.168.1.3 --ping_interval 1 --ping_duration 1   --group_name grp3 --file_name g219 --profile_name Open5
        --expected_passfail_value 3 --server_ip 192.168.204.60

        EXAMPLE-10:
        Command Line Interface for Configuring Devices in Groups with Specific Profiles with device_csv_name
        python3 lf_interop_ping.py --mgr 192.168.244.97 --real --target 192.168.1.3 --ping_interval 1 --ping_duration 1   --group_name grp3 --file_name g219 --profile_name Open5
        --device_csv_name device.csv --server_ip 192.168.204.60

        SCRIPT_CLASSIFICATION : Test

        SCRIPT_CATEGORIES: Performance, Functional, Report Generation

        NOTES:
        1.Use './lf_interop_ping.py --help' to see command line usage and options
        2.Please pass ping_duration in minutes
        3.Please pass ping_interval in seconds
        4.After passing the cli, if --real flag is selected, then a list of available real devices will be displayed on the terminal.
        5.Enter the real device resource numbers seperated by commas (,)

        STATUS: BETA RELEASE

        VERIFIED_ON:
        Working date    - 20/09/2023
        Build version   - 5.4.7
        kernel version  - 6.2.16+

        License: Free to distribute and modify. LANforge systems must be licensed.
        Copyright (C) 2020-2026 Candela Technologies Inc.
        '''
    )
    # required = parser.add_argument_group('Required arguments')
    optional = parser.add_argument_group('Optional arguments')

    # optional arguments
    optional.add_argument('--mgr',
                          type=str,
                          help='hostname where LANforge GUI is running',
                          default='localhost')

    optional.add_argument('--target',
                          type=str,
                          help='Target URL or port for ping test',
                          default='1.1.eth1')

    optional.add_argument('--ping_interval',
                          type=str,
                          help='Interval (in seconds) between the echo requests',
                          default='1')

    optional.add_argument('--ping_duration',
                          type=float,
                          help='Duration (in minutes) to run the ping test',
                          default=1)

    optional.add_argument('--ssid',
                          type=str,
                          help='SSID for connecting the stations')

    optional.add_argument('--mgr_port',
                          type=str,
                          default=8080,
                          help='port on which LANforge HTTP service is running'
                          )

    optional.add_argument('--mgr_passwd',
                          type=str,
                          default='lanforge',
                          help='Password to connect to LANforge GUI')

    optional.add_argument('--server_ip',
                          type=str,
                          help='Upstream for configuring the Interop App')

    optional.add_argument('--security',
                          type=str,
                          default='open',
                          help='Security protocol for the specified SSID: <open | wep | wpa | wpa2 | wpa3>')

    optional.add_argument('--passwd',
                          type=str,
                          default='[BLANK]',
                          help='passphrase for the specified SSID')

    optional.add_argument('--virtual',
                          action="store_true",
                          help='specify this flag if the test should run on virtual clients')

    optional.add_argument('--num_sta',
                          type=int,
                          default=1,
                          help='specify the number of virtual stations to be created.')

    optional.add_argument('--radio',
                          type=str,
                          help='specify the radio to create the virtual stations')

    optional.add_argument('--real',
                          action="store_true",
                          help='specify this flag if the test should run on real clients')

    optional.add_argument('--use_default_config',
                          action='store_true',
                          help='specify this flag if wanted to proceed with existing Wi-Fi configuration of the devices')

    optional.add_argument('--debug',
                          action="store_true",
                          help='Enable debugging')

    # local report directory used by lf_report
    parser.add_argument('--local_lf_report_dir',
                        help='--local_lf_report_dir override the report path (lanforge/html-reports), primary used when making another directory lanforge/html-report/<test_rig>',
                        default="")

    # logging configuration:
    parser.add_argument('--log_level', default=None,
                        help='Set logging level: debug | info | warning | error | critical')

    parser.add_argument("--lf_logger_config_json",
                        help="--lf_logger_config_json <json file> , json configuration of logger")
    parser.add_argument('--help_summary', default=None, action="store_true", help='Show summary of what this script does')
    parser.add_argument('--group_name', type=str, help='Specify the groups name that contains a list of devices. Example: group1,group2')
    parser.add_argument('--profile_name', type=str, help='Specify the profile name to apply configurations to the devices.')
    parser.add_argument('--file_name', type=str, help='Specify the file name containing group details. Example:file1')
    parser.add_argument("--eap_method", type=str, default='DEFAULT', help="Specify the EAP method for authentication.")
    parser.add_argument("--eap_identity", type=str, default='', help="Specify the EAP identity for authentication.")
    parser.add_argument("--ieee8021x", action="store_true", help='Enables 802.1X enterprise authentication for test stations.')
    parser.add_argument("--ieee80211u", action="store_true", help='Enables IEEE 802.11u (Hotspot 2.0) support.')
    parser.add_argument("--ieee80211w", type=int, default=1, help='Enables IEEE 802.11w (Management Frame Protection) support.')
    parser.add_argument("--enable_pkc", action="store_true", help='Enables pkc support.')
    parser.add_argument("--bss_transition", action="store_true", help='Enables BSS transition support.')
    parser.add_argument("--power_save", action="store_true", help='Enables power-saving features.')
    parser.add_argument("--disable_ofdma", action="store_true", help='Disables OFDMA support.')
    parser.add_argument("--roam_ft_ds", action="store_true", help='Enables fast BSS transition (FT) support')
    parser.add_argument("--key_management", type=str, default='DEFAULT', help='Specify the key management method (e.g., WPA-PSK, WPA-EAP')
    parser.add_argument("--pairwise", type=str, default='[BLANK]')
    parser.add_argument("--private_key", type=str, default='[BLANK]', help='Specify EAP private key certificate file.')
    parser.add_argument("--ca_cert", type=str, default='[BLANK]', help='Specifiy the CA certificate file name')
    parser.add_argument("--client_cert", type=str, default='[BLANK]', help='Specify the client certificate file name')
    parser.add_argument("--pk_passwd", type=str, default='[BLANK]', help='Specify the password for the private key')
    parser.add_argument("--pac_file", type=str, default='[BLANK]', help='Specify the pac file name')
    parser.add_argument('--expected_passfail_value', help='Enter the expected packet loss', default=None)
    parser.add_argument('--device_csv_name', type=str, help='Enter the csv name to store expected values', default=None)
    parser.add_argument('--wait_time', type=int, help="Enter the maximum wait time for configurations to apply", default=60)
    parser.add_argument('--wifi_analysis', '--wifi-analysis',
                        dest='wifi_analysis',
                        action='store_true',
                        help='Analyze real-client wifi-msgs (connects/disconnects/scans/association rejections) for the '
                             'duration of the test and include the results in the report')

    args = parser.parse_args()

    if args.help_summary:
        print(help_summary)
        exit(0)

    # set the logger level to debug
    logger_config = lf_logger_config.lf_logger_config()

    if args.log_level:
        logger_config.set_level(level=args.log_level)

    if args.lf_logger_config_json:
        # logger_config.lf_logger_config_json = "lf_logger_config.json"
        logger_config.lf_logger_config_json = args.lf_logger_config_json
        logger_config.load_lf_logger_config()
    validate_args(args)

    mgr_ip = args.mgr
    mgr_password = args.mgr_passwd
    mgr_port = args.mgr_port
    server_ip = args.server_ip
    ssid = args.ssid
    security = args.security
    password = args.passwd
    num_sta = args.num_sta
    radio = args.radio
    target = args.target
    interval = args.ping_interval
    duration = args.ping_duration
    configure = not args.use_default_config
    debug = args.debug
    group_name = args.group_name
    file_name = args.file_name
    profile_name = args.profile_name
    eap_method = args.eap_method
    eap_identity = args.eap_identity
    ieee80211 = args.ieee8021x
    ieee80211u = args.ieee80211u
    ieee80211w = args.ieee80211w
    enable_pkc = args.enable_pkc
    bss_transition = args.bss_transition
    power_save = args.power_save
    disable_ofdma = args.disable_ofdma
    roam_ft_ds = args.roam_ft_ds
    key_management = args.key_management
    pairwise = args.pairwise
    private_key = args.private_key
    ca_cert = args.ca_cert
    client_cert = args.client_cert
    pk_passwd = args.pk_passwd
    pac_file = args.pac_file

    if (debug):
        print('''Specified configuration:
              ip:                       {}
              port:                     {}
              ssid:                     {}
              security:                 {}
              password:                 {}
              target:                   {}
              Ping interval:            {}
              Packet Duration (in min): {}
              virtual:                  {}
              num of virtual stations:  {}
              radio:                    {}
              real:                     {}
              debug:                    {}
              '''.format(mgr_ip, mgr_port, ssid, security, password, target, interval, duration, args.virtual, num_sta, radio, args.real, debug))

    # ping object creation
    ping = Ping(host=mgr_ip, port=mgr_port, ssid=ssid, security=security, password=password, radio=radio,
                lanforge_password=mgr_password, target=target, interval=interval, sta_list=[], virtual=args.virtual, real=args.real, duration=duration, debug=debug, csv_name=args.device_csv_name,
                expected_passfail_val=args.expected_passfail_value, wait_time=args.wait_time, group_name=group_name)

    # changing the target from port to IP
    ping.change_target_to_ip()

    # creating virtual stations if --virtual flag is specified
    if (args.virtual):

        logger.info('Proceeding to create {} virtual stations on {}'.format(num_sta, radio))
        station_list = LFUtils.portNameSeries(
            prefix_='sta', start_id_=0, end_id_=num_sta - 1, padding_number_=100000, radio=radio)
        ping.sta_list = station_list
        if (debug):
            logger.info('Virtual Stations: {}'.format(station_list).replace(
                '[', '').replace(']', '').replace('\'', ''))

    # selecting real clients if --real flag is specified
    if (args.real):
        Devices = RealDevice(manager_ip=mgr_ip, selected_bands=[])
        Devices.get_devices()
        ping.Devices = Devices
        # ping.select_real_devices(real_devices=Devices)
        # If config is True, attempt to bring up all devices in the list and perform tests on those that become active
        if (configure):
            config_devices = {}
            obj = DeviceConfig.DeviceConfig(lanforge_ip=mgr_ip, file_name=file_name, wait_time=args.wait_time)
            # Case 1: Group name, file name, and profile name are provided
            if group_name and file_name and profile_name:
                selected_groups = group_name.split(',')
                selected_profiles = profile_name.split(',')
                for i in range(len(selected_groups)):
                    config_devices[selected_groups[i]] = selected_profiles[i]
                obj.initiate_group()
                group_device_map = obj.get_groups_devices(data=selected_groups, groupdevmap=True)
                # Configure devices in the selected group with the selected profile
                eid_list = asyncio.run(obj.connectivity(config=config_devices, upstream=server_ip))
                Devices.get_devices()
                ping.select_real_devices(real_devices=Devices, device_list=eid_list)
            # Case 2: Device list is empty but config flag is True — prompt the user to input device details for configuration
            else:
                all_devices = obj.get_all_devices()
                device_list = []
                config_dict = {
                    'ssid': ssid,
                    'passwd': password,
                    'enc': security,
                    'eap_method': eap_method,
                    'eap_identity': eap_identity,
                    'ieee80211': ieee80211,
                    'ieee80211u': ieee80211u,
                    'ieee80211w': ieee80211w,
                    'enable_pkc': enable_pkc,
                    'bss_transition': bss_transition,
                    'power_save': power_save,
                    'disable_ofdma': disable_ofdma,
                    'roam_ft_ds': roam_ft_ds,
                    'key_management': key_management,
                    'pairwise': pairwise,
                    'private_key': private_key,
                    'ca_cert': ca_cert,
                    'client_cert': client_cert,
                    'pk_passwd': pk_passwd,
                    'pac_file': pac_file,
                    'server_ip': server_ip,
                }
                for device in all_devices:
                    if device["type"] == 'laptop':
                        device_list.append(device["shelf"] + '.' + device["resource"] + " " + device["hostname"])
                    else:
                        device_list.append(device["eid"] + " " + device["serial"])
                logger.info(f"Available devices: {device_list}")
                dev_list = input("Enter the desired resources to run the test:").split(',')
                dev_list = asyncio.run(obj.connectivity(device_list=dev_list, wifi_config=config_dict))
                Devices.get_devices()
                ping.select_real_devices(real_devices=Devices, device_list=dev_list)
        # Case 3: Config is False, no device list is provided, and no group is selected
        # Prompt the user to manually input devices for running the test
        else:
            device_list = ping.Devices.get_devices()
            logger.info(f"Available devices: {device_list}")
            dev_list = input("Enter the desired resources to run the test:").split(',')
            ping.select_real_devices(real_devices=Devices, device_list=dev_list)

    # station precleanup
    ping.cleanup()

    # building station if virtual
    if (args.virtual):
        ping.buildstation()

    # check if generic tab is enabled or not
    if (not ping.check_tab_exists()):
        raise RuntimeError('Generic Tab is not available.\nAborting the test.')

    ping.sta_list += ping.real_sta_list

    # creating generic endpoints
    ping.create_generic_endp()

    # run the test for the given duration
    logger.info('Running the ping test for {} minutes'.format(duration))

    # start generate endpoint
    ping.start_generic()
    if args.real and args.wifi_analysis:
        ping.start_wifi_analysis(host=mgr_ip, port=mgr_port, device_list=ping.real_sta_list)
    start_time = time.time()
    end_time = start_time + (duration * 60)
    while time.time() < end_time:
        success = ping.monitor_endp_availability(ping.generic_endps_profile.created_endp)
        if not success:
            logger.error('All endpoints are not available. So exiting the monitor early.')
            break
        time.sleep(3)
    logger.info('Stopping the test')
    ping.stop_generic()
    ping.stop_wifi_analysis()

    result_data = ping.get_results()
    logger.info("Endpoint results after stopping the test: {}".format(result_data))
    if (args.virtual):
        ports_url = '/ports/all/'
        response = ping.json_get(ports_url)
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
        for station in ping.sta_list:
            if (station not in ping.real_sta_list):
                current_device_data = ports_data[station]
                for ping_device in result_data:
                    ping_endp, ping_data = list(ping_device.keys())[
                        0], list(ping_device.values())[0]
                    if (station.split('.')[2] in ping_endp):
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
                                min_rtt, avg_rtt, max_rtt = ping.validate_rtt(rtt_values[0], rtt_values[1], rtt_values[2])
                            else:
                                min_rtt, avg_rtt, max_rtt = 'NA', 'NA', 'NA'

                            ping.result_json[station] = {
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
                                'ip': current_device_data.get('ip'),
                                'bssid': current_device_data.get('ap'),
                                'remarks': [],
                                'last_result': last_result
                            }
                            ping.result_json[station]['remarks'] = ping.generate_remarks(ping.result_json[station])
                        except Exception as error:
                            logger.error(
                                "Failed parsing the result for station %s. Error: %s\nLast result lines: %s",
                                station, error, last_result_lines)

    if (args.real):
        for station in ping.real_sta_list:
            current_device_data = Devices.devices_data[station]
            for ping_device in result_data:
                ping_endp, ping_data = list(ping_device.keys())[
                    0], list(ping_device.values())[0]
                if (station in ping_endp):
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
                            min_rtt, avg_rtt, max_rtt = ping.validate_rtt(rtt_values[0], rtt_values[1], rtt_values[2])
                        else:
                            min_rtt, avg_rtt, max_rtt = 'NA', 'NA', 'NA'

                        ping.result_json[station] = {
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
                            'os': ['Windows' if 'Win' in current_device_data['hw version'] else 'Linux' if 'Linux' in current_device_data['hw version'] else 'Mac' if 'Apple' in current_device_data['hw version'] else 'Android'][0],  # noqa E501
                            'ip': current_device_data.get('ip'),
                            'bssid': current_device_data.get('ap'),
                            'remarks': [],
                            'last_result': last_result
                        }
                        ping.result_json[station]['remarks'] = ping.generate_remarks(ping.result_json[station])
                    except Exception as error:
                        logger.error(
                            "Failed parsing the result for station %s. Error: %s\nLast result lines: %s",
                            station, error, last_result_lines)

    logger.info("Final parsed per-station results: {}".format(ping.result_json))

    # station post cleanup
    ping.cleanup()

    if args.local_lf_report_dir == "":
        # Report generation when groups are specified but no custom report path is provided
        if args.group_name:
            ping.generate_report(config_devices=config_devices, group_device_map=group_device_map)
        # Report generation when no group is specified and no custom report path is provided
        else:
            ping.generate_report()
    else:
        # Report generation when groups are specified and a custom report path is provided
        if args.group_name:
            ping.generate_report(config_devices=config_devices, group_device_map=group_device_map, report_path=args.local_lf_report_dir)
        # Report generation when no group is specified but a custom report path is provided
        else:
            ping.generate_report(report_path=args.local_lf_report_dir)


if __name__ == "__main__":
    main()
