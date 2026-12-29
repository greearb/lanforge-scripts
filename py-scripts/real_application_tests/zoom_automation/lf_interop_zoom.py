#!/usr/bin/env python3
"""
NAME: lf_interop_zoom.py

PURPOSE: lf_interop_zoom.py provides the available devices and allows the user to start Zoom call conference meeting for the user-specified duration

EXAMPLE-1:
Command Line Interface to run Zoom with specified duration:
python3 lf_interop_zoom.py --duration 1  --lanforge_ip "192.168.214.219" --signin_email "demo@gmail.com" --signin_passwd "Demo@123"
--participants 3 --audio --video --upstream_port 192.168.214.123 --api_stats_collection --env_file .env

EXAMPLE-2:
Command Line Interface to run Zoom on multiple devices:
python3 lf_interop_zoom.py --duration 1  --lanforge_ip "192.168.214.219" --signin_email "demo@gmail.com" --signin_passwd "Demo@123"
--participants 3 --audio --video --api_stats_collection --env_file .env --resources 1.400,1.375 --zoom_host 1.95 --upstream_port 192.168.214.123

Example-3:
Command Line Interface to run Zoom on multiple devices with Device Configuration
python3 lf_interop_zoom.py --duration 1 --lanforge_ip "192.168.204.74" --signin_email "Demo@gmail.com" --signin_passwd "Demo@10203000" --participants 2 --audio --video
--upstream_port 1.1.eth1 --zoom_host 1.95 --resources 1.400,1.360 --ssid NETGEAR_2G_wpa2 --passwd Password@123 --encryp wpa2 --config --api_stats_collection --env_file .env

Example-4:
Command Line Interface to run Zoom on multiple devices with Groups and Profiles
python3 lf_interop_zoom.py --duration 1  --lanforge_ip "192.168.204.74" --signin_email "Demo@gmail.com" --signin_passwd "Demo@10203000" --participants 2 --audio --video
--wait_time 30  --group_name group1,group2 --profile_name netgear5g,netgear2g --file_name grplaptops.csv --zoom_host 1.95 --upstream_port 1.1.eth1 --api_stats_collection --env_file .env

Example-5:
Command Line Interface to run Zoom test with robo feature
python3 lf_interop_zoom.py --duration 1  --lanforge_ip "192.168.214.219" --signin_email "demo@gmail.com" --signin_passwd "Demo@123"
--participants 3 --audio --video --upstream_port 192.168.214.123 --robo_ip 192.168.200.131 --coordinates 1,2 --rotations 30,40 --do_robo --api_stats_collection --env_file .env --download_csv

Example-6:
Command Line Interface to get Mos Score in the report:
python3 lf_interop_zoom.py --duration 1  --lanforge_ip "192.168.214.219" --signin_email "demo@gmail.com" --signin_passwd "Demo@123"
--participants 3 --audio --video --resources 1.400,1.375 --zoom_host 1.95 --upstream_port 1.1.eth1 --api_stats_collection --env_file .env --download_csv

Example-7:
Command Line Interface to run Zoom test with robo feature and BS:
python3 lf_interop_zoom.py --lanforge_ip "10.17.1.208" --signin_email "demo@gmail.com" --signin_passwd "demo123"
--participants 2 --audio --video --upstream_port 10.17.1.68 --robo_ip 127.0.0.1:6000 --coordinates 1,2 --cycles 2
--do_bs --api_stats_collection --env_file .env --bssids 00:11:22:33:44:55,66:77:88:99:AA:BB


NOTES:
1. Use './lf_interop_zoom.py --help' to see command line usage and options.
2. Always specify the duration in minutes (for example: --duration 3 indicates a duration of 3 minutes).
3. If --resources are not given after passing the CLI, a list of available devices (laptops) will be displayed on the terminal.
4. Enter the resource numbers separated by commas (,) in the resource argument.

"""

import argparse
import asyncio
import base64
import csv
import glob
import importlib
import json
import logging
import math
import os
import platform
import re
import shutil
import signal
import subprocess
import sys
import textwrap
import threading
import time
import traceback
from collections import Counter
from datetime import datetime, timedelta
from html import escape

import pandas as pd
import pytz
import requests
from dotenv import load_dotenv
from flask import Flask, jsonify, request
from requests.auth import HTTPBasicAuth

sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../.."))
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../../..")))
# lf_interop_ping imports py-json modules (e.g. station_profile) directly.
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../py-json")))


lfcli_base = importlib.import_module("py-json.LANforge.lfcli_base")
LFCliBase = lfcli_base.LFCliBase
LFUtils = importlib.import_module("py-json.LANforge.LFUtils")
realm = importlib.import_module("py-json.realm")
Realm = realm.Realm
from report_v2.lf_report_v2 import lf_report  # noqa: E402
from report_v2.lf_graph_v2 import lf_bar_graph  # noqa: E402
lf_bar_graph_v1 = importlib.import_module("py-scripts.lf_graph").lf_bar_graph
DeviceConfig = importlib.import_module("py-scripts.DeviceConfig")
lf_base_interop_profile = importlib.import_module("py-scripts.lf_base_interop_profile")
RealDevice = lf_base_interop_profile.RealDevice

flask_server_logger = logging.getLogger(__name__)
flask_server_log = logging.getLogger("werkzeug")
flask_server_log.setLevel(logging.ERROR)

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))  # everything is anchored here, not the cwd

LOG_FILE = os.path.join(SCRIPT_DIR, "lf_interop_zoom.log")

LOG_FORMAT = "%(asctime)s - %(levelname)-8s - %(message)s (%(filename)s:%(lineno)s)"  # filename/lineno tell apart the modules logging through root

logging.basicConfig(
    level=logging.INFO,
    format=LOG_FORMAT,
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler(LOG_FILE, mode="a"),  # append: a re-run must not destroy the failed run's log
    ],
    force=True,  # DeviceConfig ran basicConfig() on import; without this ours is a no-op
)

logger = logging.getLogger(__name__)

robo_base_class = importlib.import_module("py-scripts.lf_base_robo")
lf_interop_ping = importlib.import_module("py-scripts.lf_interop_ping")
ClientAnalysis = importlib.import_module("py-scripts.lf_wifi_msgs").ClientAnalysis

WINDOWS_ZOOM_DIR = r".\local\real_application_test\zoom_automation"  # zoom.bat/ctzoom.bash live on the client Laptops
LINUX_ZOOM_DIR = "./local/real_application_test/zoom_automation"
MACOS_ZOOM_DIR = "./local/real_application_test/zoom_automation"


class ZoomAutomation(Realm):
    def __init__(
        self,
        ssid="SSID",
        band="5G",
        security="wpa2",
        apname="AP Name",
        audio=True,
        video=True,
        lanforge_ip=None,
        upstream_port="0.0.0.0",
        wait_time=30,
        devices=None,
        testname=None,
        config=None,
        selected_groups=None,
        selected_profiles=None,
        robo_ip="127.0.0.1",
        coordinates_list=None,
        angles_list=None,
        do_robo=False,
        current_cord="",
        current_angle="",
        rotations_enabled=False,
        signin_email="",
        signin_passwd="",
        duration=None,
        participants_req=None,
        env_file=None,
        do_bs=False,
        api_stats_collection=False,
        do_webui=False,
        cycles=1,
        bssids=None,
        wait_at_point=30,
        resource_ip=None,
        do_roam=False,
        window_dir=WINDOWS_ZOOM_DIR,
        linux_dir=LINUX_ZOOM_DIR,
        mac_dir=MACOS_ZOOM_DIR,
        bs_graph=False,
        measurement_mode="per_point",
        wifi_analysis=False,
        enable_bg_ping=False,
        bg_ping_target=None,
        bg_ping_interval=1,
        dut_model="",
        dut_firmware="",
    ):

        super().__init__(lfclient_host=lanforge_ip)
        self.upstream_port = upstream_port
        # Optional connectivity collectors, started once the call is running.
        self.wifi_analysis_enabled = wifi_analysis
        self.enable_bg_ping = enable_bg_ping
        self.bg_ping_target = bg_ping_target
        self.bg_ping_interval = bg_ping_interval
        self.dut_model = dut_model
        self.dut_firmware = dut_firmware
        self.connectivity_started = False
        self.background_ping = None
        self.wifi_analysis_stats = {}
        self.window_dir = window_dir
        self.linux_dir = linux_dir
        self.mac_dir = mac_dir
        self.mgr_ip = lanforge_ip
        self.app = Flask(__name__)
        self.devices = devices
        self.windows = 0
        self.linux = 0
        self.mac = 0
        self.android = 0
        self.real_sta_os_type = []
        self.real_sta_hostname = []
        self.real_sta_list = []
        self.real_sta_data = {}
        self.password_status = False  # Initially set to False
        self.login_completed = False  # Initially set to False
        # Why the host's run failed before the meeting was ready, from /login_failed.
        self.login_failed_reason = None
        self.host_error = None  # last wait_for_host_ready() failure, kept for the abort reason
        self.abort_reason = None  # why the test stopped early; first Key Finding
        self.not_joined_devices = set()  # devices that missed a meeting, for the Key Findings
        self.remote_login_url = ""  # Initialize remote login URL
        self.remote_login_passwd = ""  # Initialize remote login password
        self.signin_email = signin_email
        self.signin_passwd = signin_passwd
        self.start_time = None
        self.end_time = None
        # Each device (host and clients) reports once it is in the meeting, and
        # each client again once it is out of it.
        self.participants_joined = 0
        self.joined_device_names = set()
        self.left_device_names = set()
        # No longer used: the test starts once every selected device has joined.
        # Kept so that callers passing it keep working.
        self.participants_req = participants_req
        self.ap_name = apname
        self.ssid = ssid
        self.band = band
        self.security = security
        self.tz = pytz.timezone("Asia/Kolkata")
        self.meet_link = None
        self.zoom_host = None
        self.testname = testname
        self.stop_signal = False
        self.download_csv = False
        self.csv_file_name = "csvdata.csv"
        self.path = os.path.join(SCRIPT_DIR, "zoom_test_results")  # not the cwd; --report_dir overrides
        os.makedirs(self.path, exist_ok=True)

        self.device_names = []
        self.hostname_os_combination = None

        self.clients_disconnected = False
        self.audio = audio
        self.video = video
        self.wait_time = wait_time
        self.generic_endps_profile = self.new_generic_endp_profile()
        self.generic_endps_profile.name_prefix = "zoom"
        self.generic_endps_profile.type = "zoom"
        self.endpoint_last_status = {}
        self.data_store = {}
        self.header = [
            "timestamp",
            "Sent Audio Frequency (khz)",
            "Sent Audio Latency (ms)",
            "Sent Audio Jitter (ms)",
            "Sent Audio Packet loss (%)",
            "Receive Audio Frequency (khz)",
            "Receive Audio Latency (ms)",
            "Receive Audio Jitter (ms)",
            "Receive Audio Packet loss (%)",
            "Sent Video Latency (ms)",
            "Sent Video Jitter (ms)",
            "Sent Video Packet loss (%)",
            "Sent Video Resolution (khz)",
            "Sent Video Frames ps (khz)",
            "Receive Video Latency (ms)",
            "Receive Video Jitter (ms)",
            "Receive Video Packet loss (%)",
            "Receive Video Resolution (khz)",
            "Receive Video Frames ps (khz)",
        ]
        self.config = config
        self.selected_groups = list(selected_groups or [])
        self.selected_profiles = list(selected_profiles or [])
        self.group_resources = {}  # group name -> resource ids, for the per-group tables
        self.duration = duration
        self.zoom_stats_data = {"raw_qos": [], "summary": {}}
        self.env_file = env_file

        self.do_robo = do_robo
        self.do_bs = do_bs
        self.measurement_mode = "continuous" if do_bs else measurement_mode
        self.continuous_robo = do_bs or (do_robo and self.measurement_mode == "continuous")
        self.per_point_robo = do_robo and not self.continuous_robo
        self.bs_graph = bs_graph
        if self.do_robo or self.do_bs:
            self.robo_ip = robo_ip
            self.robo_obj = robo_base_class.RobotClass(
                robo_ip=self.robo_ip, angle_list=angles_list
            )
            self.coordinates_list = coordinates_list
            self.angles_list = angles_list
            self.current_cord = current_cord
            self.current_angle = current_angle
            self.rotations_enabled = rotations_enabled and not self.continuous_robo
            self.robo_csv_files = []

        self.account_id = None
        self.client_id = None
        self.client_secret = None
        self.api_stats_collection = api_stats_collection
        self.do_webui = do_webui
        self.cycles = cycles
        self.from_cord = None
        self.to_cord = None
        self.bssids = bssids or []
        logger.info("Zoom Automation Initialized with the following parameters:")
        if self.continuous_robo:
            self.robo_obj.coordinate_list = self.coordinates_list
            self.robo_obj.total_cycles = self.cycles
            logger.info(
                f"User mentioned coordinates list: {self.robo_obj.coordinate_list}"
            )
        self.successful_coords = []  # robot reached the coordinate
        self.failed_coords = []  # robot never got there
        self.failed_angles = {}  # {coordinate: [angles]} it could not rotate to
        self.host_failure_coords = []  # host device failed or never signalled start
        self.endpoint_loss_coords = []  # no endpoint answered: deleted or unreachable
        self.host_ever_ready = False
        self.is_csv_available = False
        self.wait_at_point = int(wait_at_point)
        self.resource_ip = resource_ip

    def stop_previous_flask_server(self):
        """Kill any process listening on port 5000 (Linux/Darwin only)."""
        port = 5000
        logger.info(
            f"Checking for processes using port {port} to forcefully kill them..."
        )

        current_os = platform.system()

        try:
            if current_os in ["Linux", "Darwin"]:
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

    def move_ping_logs(self):
        source_dir = os.path.join(self.path, "ping_logs")
        if not os.path.isdir(source_dir):
            logger.info(f"No ping_logs directory found at {source_dir}")
            return

        report_dir = getattr(self, "report_path_date_time", None)
        if not report_dir:
            logger.warning(f"No report folder for this run; ping logs stay at {source_dir}")
            return

        destination_dir = os.path.join(report_dir, "ping_logs")
        os.makedirs(report_dir, exist_ok=True)

        if os.path.exists(destination_dir):
            for file_name in os.listdir(source_dir):
                src_file = os.path.join(source_dir, file_name)
                dst_file = os.path.join(destination_dir, file_name)
                if os.path.isfile(src_file):
                    shutil.move(src_file, dst_file)
            shutil.rmtree(source_dir, ignore_errors=True)
            logger.info(f"Merged ping logs into {destination_dir}")
        else:
            shutil.move(source_dir, destination_dir)
            logger.info(f"Moved ping logs folder to {destination_dir}")

    def move_log_folder(self):
        source_dir = os.path.join(self.path, "zoom_client_logs")
        if not os.path.isdir(source_dir):
            logger.info(f"No zoom_client_logs directory found at {source_dir}")
            return

        report_dir = getattr(self, "report_path_date_time", None)  # see move_ping_logs()
        if not report_dir:
            logger.warning(f"No report folder for this run; client logs stay at {source_dir}")
            return

        destination_dir = os.path.join(report_dir, "zoom_client_logs")
        os.makedirs(report_dir, exist_ok=True)

        if os.path.exists(destination_dir):
            for file_name in os.listdir(source_dir):
                src_file = os.path.join(source_dir, file_name)
                dst_file = os.path.join(destination_dir, file_name)
                if os.path.isfile(src_file):
                    shutil.move(src_file, dst_file)
            shutil.rmtree(source_dir, ignore_errors=True)
            logger.info(f"Merged client logs into {destination_dir}")
        else:
            shutil.move(source_dir, destination_dir)
            logger.info(f"Moved client logs folder to {destination_dir}")

    def move_run_log_to_report(self):
        """Move this run's log file into the report folder. CLI runs only.

        Skipped under --do_webUI, where the report directory belongs to the web
        UI. The logging handler is re-attached at the new path.
        """
        if self.do_webui:
            return

        report_dir = getattr(self, "report_path_date_time", None)
        if not report_dir or not os.path.isdir(report_dir):
            logger.info(f"No report folder for this run; run log stays at {LOG_FILE}")  # the only record of what went wrong
            return

        source = os.path.abspath(LOG_FILE)
        if not os.path.isfile(source):
            return

        destination = os.path.join(report_dir, os.path.basename(source))

        root = logging.getLogger()  # release the file first: a cross-fs move leaves the handler on a deleted inode
        for handler in root.handlers[:]:
            if getattr(handler, "baseFilename", None) == source:
                root.removeHandler(handler)
                handler.close()

        try:
            shutil.move(source, destination)
        except Exception as e:
            logger.error(f"Could not move run log to {destination}: {e}", exc_info=True)
            destination = source  # re-attach where the log actually still is

        handler = logging.FileHandler(destination, mode="a")
        handler.setFormatter(logging.Formatter(LOG_FORMAT))
        root.addHandler(handler)
        logger.info(f"Run log: {destination}")

    def handle_flask_server(self):
        self.stop_previous_flask_server()
        time.sleep(5)  # Ensure the port is released before starting the server
        flask_thread = threading.Thread(target=self.start_flask_server)
        flask_thread.daemon = True
        flask_thread.start()
        self.wait_for_flask()

    def start_flask_server(self):
        @self.app.route("/login_url", methods=["GET", "POST"])
        def login_url():
            if request.method == "GET":
                return jsonify({"login_url": self.remote_login_url})
            elif request.method == "POST":
                data = request.json
                self.remote_login_url = data.get("login_url", "")
                return jsonify(
                    {"message": f"Updated login_url to {self.remote_login_url}"}
                )

        @self.app.route("/login_passwd", methods=["GET", "POST"])
        def login_passwd():
            if request.method == "GET":
                return jsonify({"login_passwd": self.remote_login_passwd})
            elif request.method == "POST":
                data = request.json
                self.remote_login_passwd = data.get("login_passwd", "")
                return jsonify({"message": "Password updated successfully."})

        @self.app.route("/meeting_link", methods=["GET", "POST"])
        def meeting_link():
            if request.method == "GET":
                return jsonify({"meet_link": self.meet_link})
            elif request.method == "POST":
                data = request.json
                self.meet_link = data.get("meet_link", "")
                self.meet_link = self.meet_link.rsplit(".", 1)[0] + ".1"

                logger.info(f"Zoom host Updated Meet link: {self.meet_link}")
                return jsonify({"message": "Meeting Link Updated sucessfully"})

        @self.app.route("/login_completed", methods=["GET"])
        def login_completed():
            if request.method == "GET":
                self.login_completed = True
                return jsonify({"status": "login_completed"}), 200

        @self.app.route("/login_failed", methods=["POST"])
        def login_failed():
            # The host posts this when its run fails before the meeting is
            # ready, so wait_for_host_ready() stops at once, not at its timeout.
            data = request.get_json(silent=True) or {}
            self.login_failed_reason = str(data.get("reason") or "no reason given")
            logger.error(f"/login_failed POST -> the host run failed: {self.login_failed_reason}")
            return jsonify({"status": "login_failed"}), 200

        @self.app.route("/get_host_email", methods=["GET"])
        def get_host_email():
            return jsonify({"host_email": self.signin_email})

        @self.app.route("/get_host_passwd", methods=["GET"])
        def get_host_passwd():
            return jsonify({"host_passwd": self.signin_passwd})

        @self.app.route("/get_participants_joined", methods=["GET"])
        def get_participants_joined():
            logger.info(f"/get_participants_joined GET -> participants joined: {self.participants_joined}")
            return jsonify({"participants": self.participants_joined})

        @self.app.route("/set_participants_joined", methods=["GET"])
        def set_participants_joined():
            # The host and every client call this once they are in the meeting,
            # with their hostname so the devices that never joined can be named.
            device = request.args.get("device", "").strip()
            if device:
                self.joined_device_names.add(device)
            self.participants_joined += 1
            logger.info(
                f"/set_participants_joined GET -> {device or 'unnamed device'} joined; "
                f"participants joined: {self.participants_joined}"
            )
            return jsonify(
                {
                    "message": f"Updated participants joined status to {self.participants_joined}"
                }
            )

        @self.app.route("/set_participants_left", methods=["GET"])
        def set_participants_left():
            # Every client calls this once it has left the meeting, and again
            # when its run ends if that report did not get through; a set keeps
            # each device once.
            device = request.args.get("device", "").strip()
            if device:
                self.left_device_names.add(device)
            logger.info(
                f"/set_participants_left GET -> {device or 'unnamed device'} left the meeting"
            )
            return jsonify({"message": f"Recorded that {device or 'a device'} left"})

        @self.app.route("/get_participants_left", methods=["GET"])
        def get_participants_left():
            # The host polls this before ending the meeting for everyone.
            remaining = self.clients_still_in_meeting()
            logger.info(f"/get_participants_left GET -> still in the meeting: {remaining}")
            return jsonify({"remaining": remaining})

        @self.app.route("/clients_disconnected", methods=["POST"])
        def client_disconnected():
            data = request.json
            self.clients_disconnected = data.get("clients_disconnected", False)
            return jsonify(
                {
                    "message": f"Updated clients_disconnected status to {self.clients_disconnected}"
                }
            )

        @self.app.route("/get_start_end_time", methods=["GET"])
        def get_start_end_time():
            return jsonify(
                {
                    "start_time": (
                        self.start_time.isoformat()
                        if self.start_time is not None
                        else None
                    ),
                    "end_time": (
                        self.end_time.isoformat() if self.end_time is not None else None
                    ),
                }
            )

        @self.app.route("/stats_opt", methods=["GET"])
        def stats_to_be_collected():
            return jsonify({"audio_stats": self.audio, "video_stats": self.video})

        @self.app.route("/check_stop", methods=["GET"])
        def check_stop():
            return jsonify({"stop": self.stop_signal})

        @self.app.route("/upload_stats", methods=["POST", "GET"])
        def upload_stats():
            if self.do_robo or self.do_bs or self.api_stats_collection:
                self.get_live_data()
                summary_data = self._get_summary_zoom_stats()
                if summary_data:
                    if self.continuous_robo:
                        lf_wifi_data = self.get_signal_and_channel_data_dict()
                    for hostname, stats in summary_data.items():
                        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                        stats["timestamp"] = timestamp

                        if self.continuous_robo:
                            x, y, _, _ = self.robo_obj.get_robot_pose()
                            stats["X"] = x
                            stats["Y"] = y
                            stats["From_Coord"] = self.from_cord
                            stats["To_Coord"] = self.to_cord
                            sta_id = self.hostname_to_station_map.get(
                                hostname, None
                            )

                            if sta_id in lf_wifi_data:
                                stats.update(lf_wifi_data[sta_id])
                            else:
                                stats.update(
                                    {
                                        "signal": "-",
                                        "channel": "-",
                                        "mode": "-",
                                        "tx_rate": "-",
                                        "rx_rate": "-",
                                        "bssid": "-",
                                    }
                                )

                        if self.do_robo or self.do_bs:
                            stats["current_cord"] = self.current_cord
                            if self.rotations_enabled:
                                stats["rotations_enabled"] = self.rotations_enabled
                                stats["current_angle"] = self.current_angle
                            else:
                                stats["rotations_enabled"] = False

                        if self.per_point_robo:
                            if self.rotations_enabled:
                                csv_name = f"{hostname}_{self.current_cord}_{self.current_angle}.csv"
                            else:
                                csv_name = f"{hostname}_{self.current_cord}.csv"
                        else:
                            csv_name = f"{hostname}.csv"

                        csv_file = os.path.join(self.path, csv_name)

                        file_exists = (
                            os.path.isfile(csv_file) and os.path.getsize(csv_file) > 0
                        )

                        with open(csv_file, mode="a", newline="") as file:
                            headers = list(stats.keys())
                            writer = csv.DictWriter(file, fieldnames=headers)

                            if not file_exists:
                                writer.writeheader()

                            writer.writerow(stats)

                return "Live Data Processed", 200
            else:
                data = request.json
                for hostname, stats in data.items():
                    self.data_store[hostname] = stats
                for hostname, stats in data.items():
                    if self.per_point_robo:
                        if self.rotations_enabled:
                            csv_file = os.path.join(
                                self.path,
                                f"{hostname}_{self.current_cord}_{self.current_angle}.csv",
                            )
                        else:
                            csv_file = os.path.join(
                                self.path, f"{hostname}_{self.current_cord}.csv"
                            )
                    else:
                        csv_file = os.path.join(self.path, f"{hostname}.csv")
                    with open(csv_file, mode="a", newline="") as file:
                        writer = csv.writer(file)

                        if os.path.getsize(csv_file) == 0:
                            writer.writerow(self.header)

                        timestamp = stats.get("timestamp", "")
                        audio = stats.get("audio_stats", {})
                        video = stats.get("video_stats", {})

                        row = [
                            timestamp,
                            audio.get("frequency_sent", "0"),
                            audio.get("latency_sent", "0"),
                            audio.get("jitter_sent", "0"),
                            audio.get("packet_loss_sent", "0"),
                            audio.get("frequency_received", "0"),
                            audio.get("latency_received", "0"),
                            audio.get("jitter_received", "0"),
                            audio.get("packet_loss_received", "0"),
                            video.get("latency_sent", "0"),
                            video.get("jitter_sent", "0"),
                            video.get("packet_loss_sent", "0"),
                            video.get("resolution_sent", "0"),
                            video.get("frames_per_second_sent", "0"),
                            video.get("latency_received", "0"),
                            video.get("jitter_received", "0"),
                            video.get("packet_loss_received", "0"),
                            video.get("resolution_received", "0"),
                            video.get("frames_per_second_received", "0"),
                        ]
                        writer.writerow(row)

                return jsonify({"status": "success"}), 200

        @self.app.route("/get_latest_stats", methods=["GET"])
        def get_latest_stats():
            return jsonify(self._get_summary_zoom_stats()), 200

        @self.app.route("/stop_zoom", methods=["GET"])
        def stop_zoom():
            """Stop the Zoom test and shut the application down."""
            logger.info("Stopping the test through web UI")
            self.stop_signal = True  # Signal to stop the application
            response = jsonify({"message": "Stopping Zoom Test"})
            response.status_code = 200
            # Trigger shutdown in a separate thread to avoid blocking
            shutdown_thread = threading.Thread(target=self.shutdown)
            shutdown_thread.start()
            return response

        @self.app.route("/download_csv", methods=["GET"])
        def download_csv_flag():
            return jsonify({"download_csv": self.download_csv})

        @self.app.route("/upload_csv", methods=["POST"])
        def upload_csv_data():
            try:
                data = request.json

                if not data:
                    return (
                        jsonify({"status": "error", "message": "No JSON received"}),
                        400,
                    )

                filename = os.path.basename((data.get("filename") or "").strip())  # basename blocks "../../x.csv" traversal; name comes off the network
                if not filename:
                    logger.error("/upload_csv POST: missing or invalid filename")
                    return (
                        jsonify(
                            {"status": "error", "message": "Missing or invalid filename"}
                        ),
                        400,
                    )
                self.csv_file_name = f"received_{filename}"
                rows = data.get("rows", [])
                logger.info(f"/upload_csv POST: received filename={filename}")
                logger.debug(f"/upload_csv POST: received rows={rows}")
                if not rows:
                    return (
                        jsonify({"status": "error", "message": "No rows received"}),
                        400,
                    )

                filepath = os.path.join(self.path, self.csv_file_name)
                logger.info(
                    f"Data Received from Zoom dashboard is stored at: {filepath}"
                )
                with open(filepath, "w", newline="") as f:
                    writer = csv.writer(f)
                    if rows:
                        writer.writerows(rows)
                self.is_csv_available = True

                return (
                    jsonify(
                        {
                            "status": "success",
                            "message": f"Received {len(rows)} rows from {filename}",
                            "saved_as": filepath,
                        }
                    ),
                    200,
                )

            except Exception as e:
                logger.error(
                    f"/upload_csv POST failed: {e}. The Zoom dashboard CSV for this "
                    "round was not saved.",
                    exc_info=True,
                )
                return jsonify({"status": "error", "message": str(e)}), 500

        @self.app.route("/upload_ping_log", methods=["POST"])
        def upload_ping_log():
            try:
                if "file" not in request.files:
                    return jsonify({"status": "error", "message": "Missing file"}), 400

                f = request.files["file"]
                participant_name = request.form.get(
                    "participant_name", "unknown_participant"
                )

                if not f.filename:
                    return (
                        jsonify({"status": "error", "message": "Empty filename"}),
                        400,
                    )

                ping_dir = os.path.join(self.path, "ping_logs")
                os.makedirs(ping_dir, exist_ok=True)

                # Force controlled filename format to avoid unsafe names from client
                save_name = f"{participant_name}_ping.log"
                save_path = os.path.join(ping_dir, save_name)
                f.save(save_path)

                return (
                    jsonify(
                        {
                            "status": "success",
                            "message": "Ping log uploaded",
                            "saved_as": save_path,
                        }
                    ),
                    200,
                )
            except Exception as e:
                logger.error(f"/upload_ping_log POST failed: {e}", exc_info=True)
                return jsonify({"status": "error", "message": str(e)}), 500

        @self.app.route("/upload_log", methods=["POST"])
        def upload_log():
            try:
                data = request.json
                hostname = data.get("hostname")
                log_content = data.get("log")

                if not hostname or log_content is None:
                    return jsonify({"status": "error", "message": "Missing hostname or log"}), 400

                log_dir = os.path.join(self.path, "zoom_client_logs")
                os.makedirs(log_dir, exist_ok=True)

                # Force a safe filename to avoid path traversal from client-supplied hostname
                hostname = os.path.basename(hostname.strip())
                if self.per_point_robo:
                    if self.rotations_enabled:
                        log_name = f"{hostname}_{self.current_cord}_{self.current_angle}.log"
                    else:
                        log_name = f"{hostname}_{self.current_cord}.log"
                else:
                    log_name = f"{hostname}.log"
                save_path = os.path.join(log_dir, log_name)
                with open(save_path, "w", errors="replace") as f:
                    f.write(log_content)

                logger.info(f"Log file uploaded from {hostname}")
                return jsonify({"status": "success", "message": "Log file uploaded"}), 200
            except Exception as e:
                logger.error(f"Error uploading log file: {e}")
                return jsonify({"status": "error", "message": str(e)}), 500

        try:
            self.app.run(
                host="0.0.0.0", port=5000, debug=True, threaded=True, use_reloader=False
            )
        except Exception as e:
            logger.info(f"Error starting Flask server: {e}")
            sys.exit(0)

    def shutdown(self):
        """Shut the application down gracefully."""
        if self.per_point_robo and self.api_stats_collection:
            self.generate_report_from_data()
        elif self.api_stats_collection:
            self.generate_report_from_api()
        self.cleanup_generic_endpoints()
        logger.info("Initiating graceful shutdown...")
        os._exit(0)

    def set_start_time(self):
        self.start_time = datetime.now(self.tz) + timedelta(seconds=60)
        if self.continuous_robo:
            self.end_time = self.start_time + timedelta(minutes=300000)
        else:
            self.end_time = self.start_time + timedelta(minutes=self.duration)
        return [self.start_time, self.end_time]

    def generic_endpoint_exists(self, endp_name):
        """Return True if LANforge has a generic endpoint by this name."""
        response = self.json_get(f"/generic/{endp_name}")
        return bool(response and "endpoint" in response)

    def predict_endpoint_names(self, port_name):
        """Return the generic endpoint and CX names for a port.

        Both are built from the configured name prefix: port "1.400.wlan0" with
        prefix "zoom" gives ("zoom-1.400.wlan0", "CX_zoom-1.400.wlan0").
        """
        prefix = self.generic_endps_profile.name_prefix
        return f"{prefix}-{port_name}", f"CX_{prefix}-{port_name}"

    def predict_android_endpoint_names(self, port_name):
        """Return the generic endpoint and CX names for an Android port.

        The port EID is underscore-joined: "1.13.wlan0" gives
        ("zoom-1_13_wlan0", "CX_generic-zoom-1_13_wlan0").
        """
        gen_name = "zoom-%s" % "_".join(port_name.split("."))
        cx_name = "CX_generic-%s" % gen_name
        return gen_name, cx_name

    def pre_cleanup_stale_names(self, gen_name, cx_name):
        """Delete the named CX and generic endpoint from LANforge.

        Does nothing if the endpoint is not present. The CX goes first, since
        LANforge refuses to delete an endpoint its CX still owns.
        """
        if self.generic_endpoint_exists(gen_name):
            logger.info(f"Removing stale CX {cx_name} left over from a previous run.")
            self.json_post("cli-json/rm_cx", {"test_mgr": "default_tm", "cx_name": cx_name})
            logger.info(f"Removing stale generic endpoint {gen_name} left over from a previous run.")
            self.json_post("cli-json/rm_endp", {"endp_name": gen_name})

    def pre_cleanup_stale_endpoint(self, port_name):
        """Before creating a real-device generic endpoint for port_name."""
        gen_name, cx_name = self.predict_endpoint_names(port_name)
        self.pre_cleanup_stale_names(gen_name, cx_name)

    def pre_cleanup_stale_android_endpoint(self, port_name):
        """Before creating an Android generic endpoint for port_name."""
        gen_name, cx_name = self.predict_android_endpoint_names(port_name)
        self.pre_cleanup_stale_names(gen_name, cx_name)

    def cleanup_generic_endpoints(self):
        """Delete every CX and generic endpoint this run created.

        Each CX is removed first, then the endpoints LANforge still reports;
        endpoints already gone are skipped.
        """
        for cx_name in self.generic_endps_profile.created_cx:
            self.json_post("cli-json/rm_cx", {"test_mgr": "default_tm", "cx_name": cx_name})

        for endp_name in self.generic_endps_profile.created_endp:
            if self.generic_endpoint_exists(endp_name):
                self.json_post("cli-json/rm_endp", {"endp_name": endp_name})
            else:
                logger.debug(f"Generic endpoint {endp_name} no longer exists on LANforge — skipping delete.")

    def check_gen_cx(self, stall_timeout=600):
        """Return True once every generic endpoint is idle.

        Idle means Stopped, WAITING or NO-CX — or non-idle for longer than
        stall_timeout seconds, so a stuck endpoint stops being waited on.
        """
        if not hasattr(self, "_gen_cx_stall_since"):
            self._gen_cx_stall_since = {}

        now = time.time()
        ready = True
        generic_endpoint = None

        try:

            for gen_endp in set(self.generic_endps_profile.created_endp):
                generic_endpoint = self.json_get(f"/generic/{gen_endp}")

                if not generic_endpoint or "endpoint" not in generic_endpoint:
                    logger.info(f"Error fetching endpoint data for {gen_endp}")
                    endp_status = None  # unreachable/deleted endpoint
                else:
                    endp_status = generic_endpoint["endpoint"].get("status", "")

                if endp_status in ["Stopped", "WAITING", "NO-CX", "FTM_WAIT"]:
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
            logger.info(f"generic endpoint data {generic_endpoint}")
            return False

    def monitor_endpoint_status_changes(self, wait_time=40, poll_interval=5):
        """Log and record each generic endpoint's first status change.

        Rows are appended to endpoint_status_changes.csv; unchanged statuses are
        ignored. Returns True while any endpoint still responds, False once none
        have answered for wait_time seconds.
        """
        csv_file = os.path.join(self.path, "endpoint_status_changes.csv")
        created_endp = self.generic_endps_profile.created_endp

        start_time = time.time()
        endpoint_data = {}
        while True:
            for gen_endp in created_endp:
                try:
                    generic_endpoint = self.json_get(f"/generic/{gen_endp}")
                    if generic_endpoint and "endpoint" in generic_endpoint:
                        endpoint_data[gen_endp] = generic_endpoint
                except Exception as e:
                    logger.error(f"Error fetching endpoint {gen_endp} status: {e}")

            if endpoint_data or (time.time() - start_time) >= wait_time:
                break

            logger.warning(
                "No data received for any of the created endpoints; retrying..."
            )
            time.sleep(poll_interval)

        if not endpoint_data:
            logger.error(
                f"No data received for any of the created endpoints after waiting "
                f"{wait_time} seconds."
            )
            return False

        for gen_endp, generic_endpoint in endpoint_data.items():
            current_status = generic_endpoint["endpoint"].get("status", "")
            previous_status = self.endpoint_last_status.get(gen_endp)

            if current_status == previous_status:
                continue

            logger.info(
                f"Endpoint {gen_endp} status changed to:{current_status}"
            )

            file_exists = os.path.isfile(csv_file) and os.path.getsize(csv_file) > 0
            with open(csv_file, mode="a", newline="") as f:
                writer = csv.writer(f)
                if not file_exists:
                    writer.writerow(["timestamp", "endpoint_name", "status"])
                writer.writerow(
                    [
                        datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                        gen_endp,
                        current_status,
                    ]
                )

            self.endpoint_last_status[gen_endp] = current_status

        return True

    def wait_for_flask(self, url="http://127.0.0.1:5000/get_latest_stats", timeout=10):
        """Wait until the Flask server is up, but exit if it takes longer than `timeout` seconds."""
        start_time = time.time()  # Record the start time
        while time.time() - start_time < timeout:
            try:
                response = requests.get(url, timeout=1)
                if response.status_code == 200:
                    logging.info("Flask server is up and running!")
                    return
            except requests.exceptions.ConnectionError:
                time.sleep(1)
        logging.error("Flask server did not start within 10 seconds. Exiting.")
        sys.exit(1)

    def create_android(
        self,
        lanforge_res,
        ports=None,
        sleep_time=0.5,
        debug_=False,
        suppress_related_commands_=None,
        real_client_os_types=None,
    ):
        if ports and real_client_os_types and len(real_client_os_types) == 0:
            logger.error("Real client operating systems types is empty list")
            raise ValueError("Real client operating systems types is empty list")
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

            gen_name_a = "%s-%s" % ("zoom", "_".join(port_name.split(".")))
            endp_tpls.append((shelf, resource, name, gen_name_a))

        logger.debug(f"create_android: endp_tpls={endp_tpls}")
        for endp_tpl in endp_tpls:
            shelf = endp_tpl[0]
            resource = endp_tpl[1]
            if real_client_os_types:
                name = endp_tpl[2].split(".")[2]
            else:
                name = endp_tpl[2]
            gen_name_a = endp_tpl[3]

            data = {
                "alias": gen_name_a,
                "shelf": shelf,
                "resource": lanforge_res.split(".")[1],
                "port": "eth0",
                "type": "gen_generic",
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
            data = {"alias": cx_name, "test_mgr": "default_tm", "tx_endp": gen_name_a}
            post_data.append(data)
            created_cx.append(cx_name)
            created_endp.append(gen_name_a)

        for data in post_data:
            url = "/cli-json/add_cx"
            self.json_post(
                url,
                data,
                debug_=debug_,
                suppress_related_commands_=suppress_related_commands_,
            )
        if sleep_time:
            time.sleep(sleep_time)

        for data in post_data:
            self.json_post(
                "/cli-json/show_cx",
                {"test_mgr": "default_tm", "cross_connect": data["alias"]},
            )
        return True, created_cx, created_endp

    def json_get_with_retry(self, url, wait_time=40, poll_interval=5):
        """Call self.json_get(url), retrying until LANforge responds.

        Retries every poll_interval seconds for up to wait_time seconds, then
        aborts the test.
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

    def json_get_with_retry_no_exit(self, url, wait_time=40, poll_interval=5):
        """GET `url` from LANforge, retrying until it responds.

        Retries every poll_interval seconds for up to wait_time seconds.
        Returns the decoded response, or None if there was still none.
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
                f"{wait_time} seconds. Continuing without this data."
            )

        return response

    def get_resource_data(self):
        self.ports_list = []
        self.user_list = []
        self.serial_list = []
        self.lanforge_port_list = []
        self.device_names = []
        self.user_resources = [
            ".".join(item.split(".")[:2]) for item in self.real_sta_list
        ]

        response = self.json_get_with_retry("/resource/all")

        if self.user_resources:
            try:
                resources = response["resources"]
                lf_resources_dict = {}
                for element in resources:
                    lf_resources_dict.update(element)

                logger.debug(
                    "LANforge resources fetched from /resource/all:\n%s",
                    json.dumps(lf_resources_dict, indent=2, default=str),
                )

                for user_resource in self.user_resources:
                    if user_resource in lf_resources_dict:
                        resource_values = lf_resources_dict[user_resource]
                        eid = resource_values["eid"]
                        resource_ip = resource_values["ctrl-ip"]
                        hostname = resource_values["hostname"]
                        user = resource_values["user"]

                        self.device_names.append(hostname)
                        self.ports_list.append({"eid": eid, "ctrl-ip": resource_ip})
                        self.user_list.append(user)
                    else:
                        logger.error(
                            f"Resource {user_resource} not found in LANforge response. Aborting test."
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

    def get_ports_data(self):
        self.gen_ports_list = []
        self.mac_list = []
        self.rssi_list = []
        self.link_rate_list = []
        self.ssid_list = []

        response_port = self.json_get_with_retry("/port/all")

        try:
            for port_entry in self.ports_list:
                expected_eid = port_entry["eid"]

                for interface in response_port["interfaces"]:
                    for port, _port_data in interface.items():
                        result = ".".join(port.split(".")[:2])

                        if result == expected_eid:
                            self.gen_ports_list.append(port.split(".")[-1])
                            break
                    else:
                        continue
                    break

            for port_entry in self.ports_list:
                expected_eid = port_entry["eid"]

                for interface in response_port["interfaces"]:
                    for port, port_data in interface.items():
                        result = ".".join(port.split(".")[:2])

                        if result == expected_eid and port_data["parent dev"] == "wiphy0":
                            self.mac_list.append(port_data["mac"])
                            self.rssi_list.append(port_data["signal"])
                            self.link_rate_list.append(port_data["rx-rate"])
                            self.ssid_list.append(port_data["ssid"])

                            break
                    else:
                        continue
                    break
        except KeyError as e:
            logger.error(
                "/port/all response is not in the expected format, missing key %s. "
                "Data received:\n%s",
                e,
                json.dumps(response_port, indent=2, default=str),
            )
            exit(1)
        except Exception as e:
            logger.error(
                f"Unexpected error while parsing /port/all response: {e}",
                exc_info=True,
            )
            exit(1)
        self.wifi_interface_list = [item.split(".")[2] for item in self.real_sta_list]

    def get_interop_data(self):
        interop_data = self.json_get_with_retry("/adb")
        self.serial_list = []
        self.lanforge_port_list = []
        try:
            interop_mobile_data = interop_data["devices"]
            for user in self.user_list:
                if user == "":
                    self.serial_list.append("")
                    self.lanforge_port_list.append("")
                else:
                    user_found = False
                    if isinstance(interop_mobile_data, dict):
                        if interop_mobile_data["user-name"] == user:
                            # Extract details from 'name' (e.g., '1.1.3200f8664a91a5e9')
                            full_name = interop_mobile_data["name"]
                            if full_name and full_name.count(".") >= 2:
                                resource = full_name.split(".")[1]
                                serial_no = full_name.split(".")[2]
                                self.serial_list.append(serial_no)
                                self.lanforge_port_list.append(f"1.{resource}.eth0")
                                user_found = True
                    else:
                        for mobile_device in interop_mobile_data:
                            for serial, device_data in mobile_device.items():
                                if device_data["user-name"] == user:
                                    resource = serial.split(".")[1]
                                    serial_no = serial.split(".")[2]
                                    self.serial_list.append(serial_no)
                                    lanforge_port = f"1.{resource}.eth0"
                                    self.lanforge_port_list.append(lanforge_port)
                                    user_found = True
                                    break
                            if user_found:
                                break

                    if not user_found:
                        self.serial_list.append("")
                        self.lanforge_port_list.append("")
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

        logger.debug(f"Checking serial list {self.serial_list}")

    def delete_current_csv_files(self):
        filename_pattern = (
            f"*_{self.current_cord}_{self.current_angle}.csv"
            if self.rotations_enabled
            else f"*_{self.current_cord}.csv"
        )
        csv_files_pattern = os.path.join(self.path, filename_pattern)
        csv_files = glob.glob(csv_files_pattern)

        for file_path in csv_files:
            try:
                os.remove(file_path)
                logger.info(f"Deleted CSV file: {file_path}")
            except Exception as e:
                logger.error(f"Error deleting file {file_path}: {e}")

    def create_host(self):
        """Create the host device's generic endpoint and set its Zoom command.

        The command sent depends on the host's OS. Returns True once the
        endpoint is created and started, False if creation failed.
        """
        self.generic_endps_profile.created_cx = []  # reset per round so cleanup() only touches this coordinate's CXs
        self.generic_endps_profile.created_endp = []

        self.pre_cleanup_stale_endpoint(self.real_sta_list[0])
        if self.generic_endps_profile.create(
            ports=[self.real_sta_list[0]],
            real_client_os_types=[self.real_sta_os_type[0]],
        ):
            logger.info("Real client generic endpoint creation completed.")
        else:
            logger.error(
                f"Generic endpoint creation failed for the host device "
                f"{self.real_sta_list[0]} (os={self.real_sta_os_type[0]})."
            )
            return False

        if self.real_sta_os_type[0] == "windows":
            cmd = fr'"{self.window_dir}\zoom.bat" --ip {self.upstream_port} host'
            self.generic_endps_profile.set_cmd(
                self.generic_endps_profile.created_endp[0], cmd
            )
        elif self.real_sta_os_type[0] == "linux":
            cmd = "su -l lanforge %s/ctzoom.bash %s %s %s" % (
                self.linux_dir,
                self.wifi_interface_list[0],
                self.upstream_port,
                "host",
            )
            self.generic_endps_profile.set_cmd(
                self.generic_endps_profile.created_endp[0], cmd
            )
        elif self.real_sta_os_type[0] == "macos":
            # Run as lanforge, with its HOME, so Playwright finds lanforge's Chromium.
            cmd = "sudo -u lanforge -H bash %s/ctzoom.bash %s %s" % (self.mac_dir, self.upstream_port, "host")
            self.generic_endps_profile.set_cmd(
                self.generic_endps_profile.created_endp[0], cmd
            )
        self.generic_endps_profile.start_cx()
        time.sleep(5)

        logger.debug(f"checking real sta list {self.real_sta_list}")
        logger.debug(f"checking real sta os type {self.real_sta_os_type}")
        return True

    def _record_round_issue(self, bucket):
        """Append the current coordinate to `bucket` if it is not already there."""
        if self.current_cord not in bucket:
            bucket.append(self.current_cord)

    def _handle_round_failure(self, reason, record_in=None):
        """Log a round failure and report whether the run should continue.

        Records the current coordinate in `record_in`, defaulting to
        host_failure_coords. Returns False if the host was never ready, True to
        carry on. A non-robo run exits with status 1 instead of returning.
        """
        if self.per_point_robo:
            if self.rotations_enabled:  # coordinate alone would not identify the round
                where = (
                    f"coordinate {self.current_cord} at angle {self.current_angle}"
                )
            else:
                where = f"coordinate {self.current_cord}"

            self._record_round_issue(
                self.host_failure_coords if record_in is None else record_in
            )
            if not self.host_ever_ready:
                self.abort_reason = f"{reason} at {where}" + (f": {self.host_error}" if self.host_error else "")
                logger.error(
                    f"{reason} on the very first round ({where}) — this points to "
                    "a host device problem rather than a location issue. Aborting "
                    "the robo test instead of trying the remaining coordinates."
                )
                return False
            logger.error(
                f"{reason} for {where} — skipping this round and continuing with "
                "the next one."
            )
            return True

        self.abort_reason = reason + (f": {self.host_error}" if self.host_error else "")
        logger.error(f"{reason}. Aborting test.")
        sys.exit(1)

    def wait_for_host_ready(self, timeout=600):
        """Wait for the host device to confirm login.

        The host reports both outcomes: /login_completed once the meeting is
        ready, /login_failed when its run fails before that. Returns True once
        it is ready, False if it failed or `timeout` seconds pass without word
        (a host that dies without reporting, for example on a forced kill).
        """
        deadline = time.time() + timeout
        host_endp = self.generic_endps_profile.created_endp[0]
        self.host_error = None
        while not self.login_completed:
            if self.login_failed_reason:
                self.host_error = self.login_failed_reason
                logger.error(
                    f"The host device ({host_endp}) could not get the meeting ready: "
                    f"{self.login_failed_reason}"
                )
                self.login_failed_reason = None
                self.cleanup_generic_endpoints()
                return False
            if time.time() >= deadline:
                self.host_error = f"no reply from the host device within {timeout} seconds"
                logger.error(
                    f"Timed out after {timeout}s waiting for host device ({host_endp}) to log in."
                )
                self.cleanup_generic_endpoints()
                return False
            time.sleep(2)

        self.meet_link = f"https://us04web.zoom.us/j/{self.remote_login_url}?pwd={self.remote_login_passwd}"
        logger.info(f"Meet link for android devices: {self.meet_link}")

        try:
            meet_link_file = os.path.join(self.path, "meet_link.txt")
            with open(meet_link_file, "w") as f:
                f.write(self.meet_link + "\n")
            logger.info(f"Meet link saved to: {meet_link_file}")
        except Exception as e:
            logger.error(f"Failed to save meet link file: {e}")

        self.login_completed = False
        return True

    def create_participants(self):
        logger.info(
            f"Creating participants — ports={self.lanforge_port_list}, "
            f"hostnames={self.real_sta_hostname}, serials={self.serial_list}"
        )
        for i in range(1, len(self.real_sta_os_type)):
            if self.real_sta_os_type[i] == "android":
                self.pre_cleanup_stale_android_endpoint(self.real_sta_list[i])
                status, created_cx, created_endp = self.create_android(
                    lanforge_res=self.lanforge_port_list[i],
                    ports=[self.real_sta_list[i]],
                    real_client_os_types=["Linux"],
                )
                self.generic_endps_profile.created_endp.extend(created_endp)
                self.generic_endps_profile.created_cx.extend(created_cx)
                logger.debug(f"create_participants: created_cx now={self.generic_endps_profile.created_cx}")
                android_zoom_path = os.path.join(SCRIPT_DIR, "android_zoom.py")
                cmd = (
                    f"su - lanforge -c "
                    f"\"cd /home/lanforge && "
                    f"python3 {android_zoom_path} "
                    f"--serial {self.serial_list[i]} "
                    f"--meeting_url '{self.meet_link}' "
                    f"--participant_name '{self.real_sta_hostname[i]}' "
                    f"--server_host {self.mgr_ip} "
                    f"--server_port 5000\""
                )
                self.generic_endps_profile.set_cmd(
                    self.generic_endps_profile.created_endp[i], cmd
                )

            else:
                self.pre_cleanup_stale_endpoint(self.real_sta_list[i])
                self.generic_endps_profile.create(
                    ports=[self.real_sta_list[i]],
                    real_client_os_types=[self.real_sta_os_type[i]],
                )

        for i in range(1, len(self.real_sta_os_type)):
            if self.real_sta_os_type[i] == "windows":
                cmd = fr'"{self.window_dir}\zoom.bat" --ip {self.upstream_port} client'
                self.generic_endps_profile.set_cmd(
                    self.generic_endps_profile.created_endp[i], cmd
                )
            elif self.real_sta_os_type[i] == "linux":
                cmd = "su -l lanforge %s/ctzoom.bash %s %s %s" % (
                    self.linux_dir,
                    self.wifi_interface_list[i],
                    self.upstream_port,
                    "client",
                )
                self.generic_endps_profile.set_cmd(
                    self.generic_endps_profile.created_endp[i], cmd
                )
            elif self.real_sta_os_type[i] == "macos":
                # Run as lanforge, with its HOME, so Playwright finds lanforge's Chromium.
                cmd = "sudo -u lanforge -H bash %s/ctzoom.bash %s %s" % (self.mac_dir, self.upstream_port, "client")
                self.generic_endps_profile.set_cmd(
                    self.generic_endps_profile.created_endp[i], cmd
                )

            cx_name = self.generic_endps_profile.created_cx[i]
            self.json_post(
                "/cli-json/set_cx_state",
                {"test_mgr": "default_tm", "cx_name": cx_name, "cx_state": "RUNNING"},
                debug_=True,
            )
            logger.info(f"Sending running state to.. {cx_name}")

    @staticmethod
    def short_hostname(name):
        """Return a hostname without its domain, in lower case, for comparing."""
        # A device may report its name with a domain or in another case.
        return str(name).lower().split(".")[0]

    def devices_not_joined(self):
        """Return the hostnames of the selected devices that have not reported joining."""
        joined = {self.short_hostname(name) for name in self.joined_device_names}
        return [
            name for name in self.real_sta_hostname
            if self.short_hostname(name) not in joined
        ]

    def clients_still_in_meeting(self):
        """Return the clients that reported joining but not yet leaving, sorted."""
        host = self.short_hostname(self.real_sta_hostname[0]) if self.real_sta_hostname else None
        left = {self.short_hostname(name) for name in self.left_device_names}
        return sorted(
            name for name in self.joined_device_names
            if self.short_hostname(name) not in left and self.short_hostname(name) != host
        )

    def wait_for_test_start(self, timeout=120):
        """Wait for the host and the participants to join the meeting.

        Every device reports to /set_participants_joined once it is in the
        meeting. Returns True once all selected devices have joined, or once
        `timeout` seconds pass with the host joined; the test then starts with
        the devices that did join. Returns False, after cleaning up this round's
        CXs, when the host itself has not joined by then.
        """
        expected = len(self.real_sta_list)
        deadline = time.time() + timeout
        while self.participants_joined < expected:
            if time.time() >= deadline:
                missing = self.devices_not_joined()
                if self.real_sta_hostname and self.real_sta_hostname[0] in missing:
                    logger.error(
                        f"The host device {self.real_sta_hostname[0]} did not join the meeting "
                        f"within {timeout}s. Giving up and cleaning up this round's CXs."
                    )
                    self.cleanup_generic_endpoints()
                    return False
                logger.warning(
                    "Proceeding with the test with the participants that have joined. "
                    f"Joined: {self.participants_joined}, Expected: {expected}"
                )
                if missing:
                    self.not_joined_devices.update(missing)
                    logger.warning(f"Devices that did not join the meeting: {missing}")
                break
            logger.info(
                "Waiting for all participants to join the meeting. "
                f"Joined: {self.participants_joined}, Expected: {expected}"
            )
            time.sleep(5)
        else:
            logger.info("All participants have joined the meeting. Starting the test.")
        if self.continuous_robo:
            self.bs_coord_result = self.robo_obj.get_coordinates_list()
            logger.info(f"Total Coordinates to be Visited: {self.bs_coord_result}")
            if self.bs_coord_result:
                self.from_cord = self.coordinates_list[0]
                self.successful_coords.append(self.from_cord)
                self.current_cord = self.from_cord
        self.set_start_time()
        logger.info("TEST WILL BE STARTING")
        return True

    def run(self):
        if not self.create_host():
            return self._handle_round_failure(
                "Host device generic endpoint creation failed"
            )
        if not self.wait_for_host_ready():
            return self._handle_round_failure("Host device failed to become ready")
        self.host_ever_ready = True
        self.create_participants()
        if not self.wait_for_test_start():
            if self.per_point_robo:
                logger.error(
                    f"Unable to get the start signal from the host device for coordinate {self.current_cord} — "
                    "skipping this coordinate and continuing with the next one."
                )
                self._record_round_issue(self.host_failure_coords)
                return True
            else:
                self.abort_reason = "The host device did not send the start signal"
                logger.error(
                    "Unable to get the start signal from the host device — aborting test."
                )
                sys.exit(1)

        self.start_connectivity_monitoring()
        if self.continuous_robo:
            time.sleep(60)

            try:
                logger.info(
                    f"Continuous Zoom test coordinates to be visited ({len(self.bs_coord_result)} total): {self.bs_coord_result}"
                )

                if not self.bs_coord_result:
                    logger.error(
                        "No coordinates available (bs_coord_result is empty). Skipping continuous Zoom test."
                    )
                    self.stop_signal = True
                    return

                for _idx, coordinate in enumerate(self.bs_coord_result):
                    logger.info(f"Moving robot to coordinate: {coordinate}")
                    if self.stop_signal:
                        break
                    self.from_cord = self.current_cord
                    self.to_cord = coordinate

                    # Battery safety
                    self.robo_obj.wait_for_battery()

                    matched, aborted = self.robo_obj.move_to_coordinate(
                        coord=coordinate
                    )
                    if matched:
                        self.current_cord = coordinate
                        self.successful_coords.append(coordinate)
                    else:
                        self.failed_coords.append(coordinate)
                    if aborted:
                        logger.error(
                            f"Failed to reach coordinate {coordinate} — skipping it and trying the next coordinate."
                        )
                        continue

                logger.info(
                    "All coordinates completed — stopping continuous Zoom test"
                )
                self.stop_signal = True
                time.sleep(5)
            except Exception as e:
                logger.error(f"Error during continuous Zoom operation: {e}", exc_info=True)

            finally:
                self.stop_signal = True
                count = 0
                if self.download_csv:
                    while not self.is_csv_available:
                        count += 1
                        if count > 60:
                            logger.warning(
                                "CSV data from Zoom dashboard is not available after waiting for 5 minutes. Proceeding with report generation without CSV data."
                            )
                            break
                        logger.info(
                            "Waiting for CSV data from Zoom dashboard to be available before proceeding with the Report generation and cleanup"
                        )
                        time.sleep(5)

        else:
            while datetime.now(self.tz) < self.end_time or not self.check_gen_cx():
                if self.per_point_robo:
                    pause, _ = self.robo_obj.wait_for_battery()
                    if pause:
                        self.stop_signal = True
                        self.generic_endps_profile.stop_cx()
                        self.cleanup_generic_endpoints()
                        self.delete_current_csv_files()
                        self.start_time = None
                        self.end_time = None
                        time.sleep(20)
                        self.stop_signal = False
                        self.participants_joined = 0
                        self.joined_device_names = set()
                        self.left_device_names = set()
                        self.login_failed_reason = None
                        if not self.create_host():
                            return self._handle_round_failure(
                                "Host device generic endpoint creation failed after "
                                "battery pause"
                            )
                        if not self.wait_for_host_ready():
                            return self._handle_round_failure(
                                "Host device failed to restart after battery pause"
                            )
                        self.create_participants()
                        if not self.wait_for_test_start():
                            logger.error(
                                f"Unable to get the start signal from the host device after the battery pause "
                                f"for coordinate {self.current_cord} — skipping this round."
                            )
                            self._record_round_issue(self.host_failure_coords)
                            return True
                if not self.monitor_endpoint_status_changes():
                    if self.per_point_robo:  # no endpoint answered (deleted, or manager unreachable); early return skips the normal teardown
                        self.generic_endps_profile.stop_cx()
                        self.cleanup_generic_endpoints()
                        self.start_time = None
                        self.end_time = None
                    return self._handle_round_failure(
                        "None of the generic endpoints could be read",
                        record_in=self.endpoint_loss_coords,
                    )
                logger.info("Monitoring the Test")
                time.sleep(5)
            # the host uploads the dashboard CSV after ending the meeting, then its own log
            if self.download_csv and not self.per_point_robo:
                host_log = os.path.join(self.path, "zoom_client_logs", f"{self.real_sta_hostname[0]}.log")
                for _ in range(60):
                    if self.is_csv_available or os.path.exists(host_log):
                        break
                    logger.info("Waiting for the Zoom dashboard CSV from the host")
                    time.sleep(5)
                if not self.is_csv_available:
                    logger.warning("The host did not send the Zoom dashboard CSV; the report will have no MOS")
        if self.per_point_robo:
            self.generic_endps_profile.stop_cx()
            self.cleanup_generic_endpoints()
            self.start_time = None
            self.end_time = None
            return True

    def select_real_devices(self, real_device_obj, real_sta_list=None):
        final_device_list = []
        """
        Selects real devices for testing.

        Args:
        - real_devices (RealDevice): Instance of RealDevice containing devices information.
        - real_sta_list (list, optional): List of specific real station names to select for testing.
        - base_interop_obj (object, optional): Base interop object to set for Devices.

        Returns:
        - list: Sorted list of selected real station names for testing.

        Steps:
        1. If `real_sta_list` is not provided, queries and retrieves all user-defined real stations from `real_devices`.
        2. Otherwise, assigns the provided `real_sta_list` to `self.real_sta_list`.
        3. If `base_interop_obj` is provided, assigns it to `self.Devices`.
        4. Sorts `self.real_sta_list` based on the second part of each station name.
        5. Logs an error and exits if no real stations are selected for testing.
        6. Logs the selected real station names.
        7. Adds real station data to `self.real_sta_data_dict`.
        8. Tracks the number of selected devices (`android`, `windows`, `mac`, `linux`).
        9. Returns the sorted list of selected real station names.

        """
        if real_sta_list is None:
            self.real_sta_list, _, _ = real_device_obj.query_user()
        else:
            interface_data = self.json_get_with_retry("/port/all")
            interfaces = interface_data["interfaces"]
            final_device_list = []  # Initialize the list

            for (
                device
            ) in (
                real_sta_list
            ):  # Iterate over devices in `real_sta_list` to preserve order
                device_found = False
                for interface_dict in interfaces:  # Iterate through `interfaces`
                    for (
                        key,
                        value,
                    ) in (
                        interface_dict.items()
                    ):  # Iterate through items of each interface dictionary
                        key_parts = key.split(".")
                        extracted_key = ".".join(key_parts[:2])
                        if (
                            extracted_key == device
                            and not value["phantom"]
                            and not value["down"]
                            and value["parent dev"] != ""
                        ):
                            final_device_list.append(
                                key
                            )  # Add to final_device_list in order
                            device_found = True
                            break  # Stop after finding the first match for the current device to maintain order
                    if device_found:
                        break

            self.real_sta_list = final_device_list

        if len(self.real_sta_list) == 0:
            logger.error("There are no real devices in this testbed. Aborting test")
            exit(0)
        self.real_sta_list = self.filter_ios_devices(self.real_sta_list)

        # Rebuild a clean, ordered and unique station list (avoid mutating while iterating)
        self.real_sta_data = {}
        cleaned_sta_list = []
        seen_sta = set()

        for sta_name in self.real_sta_list:
            if sta_name in seen_sta:
                continue
            if sta_name not in real_device_obj.devices_data:
                logger.error(
                    "Real station not in devices data, ignoring it from testing"
                )
                continue

            seen_sta.add(sta_name)
            cleaned_sta_list.append(sta_name)
            self.real_sta_data[sta_name] = real_device_obj.devices_data[sta_name]

        self.real_sta_list = cleaned_sta_list
        self.real_sta_os_type = [
            self.real_sta_data[real_sta_name]["ostype"]
            for real_sta_name in self.real_sta_data
        ]
        self.real_sta_hostname = [
            (
                self.real_sta_data[real_sta_name]["hostname"]
                if self.real_sta_data[real_sta_name]["ostype"] != "android"
                else self.real_sta_data[real_sta_name]["user"]
            )
            for real_sta_name in self.real_sta_data
        ]

        self.zoom_host = self.real_sta_list[0]
        self.hostname_os_combination = [
            f"{hostname} ({os_type})"
            for hostname, os_type in zip(self.real_sta_hostname, self.real_sta_os_type)
        ]

        for _key, value in self.real_sta_data.items():
            if value["ostype"] == "windows":
                self.windows = self.windows + 1
            elif value["ostype"] == "macos":
                self.mac = self.mac + 1
            elif value["ostype"] == "linux":
                self.linux = self.linux + 1
            elif value["ostype"] == "android":
                self.android = self.android + 1

        self.hostname_to_station_map = dict(
            zip(self.real_sta_hostname, self.real_sta_list)
        )

        return self.real_sta_list

    def get_signal_and_channel_data_dict(self):
        """Return LANforge stats keyed by station name.

        Example: {'sta001': {'lf_signal': -55, 'lf_channel': 36, ...}}
        """
        lf_stats_map = {}
        interfaces_dict = dict()

        try:
            response = self.json_get_with_retry_no_exit("/ports/all/")
            if response:
                port_data = response["interfaces"]
                for port in port_data:
                    interfaces_dict.update(port)
            else:
                return {}
        except KeyError as e:
            logger.error(
                f"/ports/all/ response is not in the expected format, missing key {e}. "
                "Data received:\n%s",
                json.dumps(response, indent=2, default=str),
            )
            return {}
        except Exception as e:
            logger.error(f"Error fetching port data: {e}", exc_info=True)
            return {}

        for sta in self.real_sta_list:
            # Default values if station is missing
            lf_stats_map[sta] = {
                "signal": "-",
                "channel": "-",
                "mode": "-",
                "tx_rate": "-",
                "rx_rate": "-",
                "bssid": "-",
            }

            if sta in interfaces_dict:
                data = interfaces_dict[sta]

                sig = data.get("signal", "-")
                if "dBm" in str(sig):
                    lf_stats_map[sta]["signal"] = sig.split(" ")[0]
                else:
                    lf_stats_map[sta]["signal"] = sig

                lf_stats_map[sta]["channel"] = data.get("channel", "-")
                lf_stats_map[sta]["mode"] = data.get("mode", "-")
                lf_stats_map[sta]["tx_rate"] = data.get("tx-rate", "-")
                lf_stats_map[sta]["rx_rate"] = data.get("rx-rate", "-")
                lf_stats_map[sta]["bssid"] = data.get(
                    "ap", "-"
                )  # 'ap' is usually BSSID

        logger.debug(f"get_signal_and_channel_data_dict: lf_stats_map={lf_stats_map}")

        return lf_stats_map

    def get_access_token(self, account_id, client_id, client_secret):
        token_url = f"https://zoom.us/oauth/token?grant_type=account_credentials&account_id={account_id}"
        try:
            response = requests.post(
                token_url, auth=HTTPBasicAuth(client_id, client_secret)
            )
        except requests.exceptions.RequestException as e:
            logger.error(
                f"Request failed while getting access token for account_id={account_id}: {e}"
            )
            return None

        if response.status_code == 200:
            access_token = response.json().get("access_token")
            return access_token
        else:
            logger.error(
                f"Failed to get access token for account_id={account_id}: "
                f"{response.status_code} {response.text}"
            )
            return None

    def get_participants_qos(
        self,
        meeting_id,
        access_token,
        test_type="past",
        timeout=300,
        request_timeout=30,
    ):
        """Fetch every page of participant QoS for a meeting.

        `request_timeout` caps each HTTP call and `timeout` the whole pagination
        walk; on expiry the pages already collected are kept. Returns the
        participant records, or [] if none could be fetched.
        """
        url = f"https://api.zoom.us/v2/metrics/meetings/{meeting_id}/participants/qos"
        headers = {"Authorization": f"Bearer {access_token}"}
        params = {"type": test_type}
        all_participants = []
        next_page_token = None
        deadline = time.time() + timeout

        try:
            while True:
                if next_page_token:
                    params["next_page_token"] = next_page_token

                response = requests.get(
                    url, headers=headers, params=params, timeout=request_timeout
                )
                if response.status_code == 200:
                    data = response.json()
                    participants = data.get("participants", [])
                    all_participants.extend(participants)
                    next_page_token = data.get("next_page_token")
                    if not next_page_token:
                        break
                    if time.time() >= deadline:
                        logger.warning(
                            f"Stopped paging {test_type} participant QoS after "
                            f"{timeout}s with {len(all_participants)} participants "
                            "collected; keeping what was fetched so far."
                        )
                        break
                else:
                    raise Exception(
                        f"Failed to get participants QoS: {response.status_code} {response.text}"
                    )
        except Exception as e:
            cached_qos = self._get_raw_zoom_stats()
            if cached_qos:
                logger.warning(
                    f"Failed to get participants QoS for {test_type}. Using last cached participant QoS data: {e}"
                )
                return cached_qos
            raise

        if all_participants:
            return self._set_raw_zoom_stats(all_participants)

        cached_qos = self._get_raw_zoom_stats()
        if cached_qos:
            logger.warning(
                f"Zoom API returned no participant QoS data for {test_type}. Using last cached participant QoS data."
            )
            return cached_qos

        logger.warning(
            f"Zoom API returned no participant QoS data for {test_type} and no cached data is available."
        )
        return []

    def save_json(self, data, filename):
        api_dir = os.path.join(self.path, "zoom_api_responses")
        os.makedirs(api_dir, exist_ok=True)
        path = os.path.join(api_dir, filename)
        with open(path, "w") as f:
            json.dump(data, f, indent=2)

    def get_live_data(self):
        try:
            token = self.get_access_token(
                self.account_id, self.client_id, self.client_secret
            )
            if token is None:
                logger.warning(
                    "Unable to obtain Zoom access token; skipping this live data fetch"
                )
                return
            self._set_raw_zoom_stats(
                self.get_participants_qos(self.remote_login_url, token, "live")
            )
            self.summarize_audio_video(self._get_raw_zoom_stats())

        except Exception as e:
            logger.info(
                f"Unable to fetch live meeting data...retrying in 5 seconds {e}"
            )

    def get_final_qos_data(self):
        if not all([self.account_id, self.client_id, self.client_secret]):
            logger.error("Exiting test due to missing credentials.")
            raise ValueError(
                "Missing Zoom credentials (self.account_id, self.client_id, self.client_secret)"
            )

        meeting_id = self.remote_login_url
        logger.info(f"Meeting ID: {meeting_id}")

        token = self.get_access_token(
            self.account_id, self.client_id, self.client_secret
        )
        if token is None:
            logger.error("Unable to obtain Zoom access token. Aborting QoS data fetch.")
            return

        wait_time = 150  # QoS data appears ~20s after meeting end; 150 is the safe margin
        logger.info(
            f"Waiting {wait_time} seconds for Zoom servers to index past meeting QoS data..."
        )
        time.sleep(wait_time)

        try:
            logger.info("Attempting to fetch 'past' meeting data...")
            past_qos_data = self.get_participants_qos(meeting_id, token, "past")

            # If past data is empty, raise error to trigger fallback
            if not past_qos_data:
                raise ValueError("Zoom API returned empty data for past meeting.")

        except Exception as e:
            logger.warning(
                f"Could not fetch 'past' data ({e}). Falling back to 'live' meeting data..."
            )
            try:
                self.get_participants_qos(meeting_id, token, "live")
            except Exception as e_live:
                logger.error(f"Failed to fetch both past and live data: {e_live}")

        raw_qos_data = self._get_raw_zoom_stats()
        summary_data = self.summarize_audio_video(raw_qos_data)

        if self.per_point_robo:
            json_name = (
                f"{meeting_id}_{self.current_cord}_{self.current_angle}_qos.json"
            )
        else:
            json_name = f"{meeting_id}_qos.json"

        self.save_json(raw_qos_data, json_name)

        if self.do_robo or self.do_bs or self.api_stats_collection:
            if summary_data:
                logger.info("Writing final QoS data to CSV...")

                lf_wifi_data = {}
                if self.continuous_robo:
                    try:
                        lf_wifi_data = self.get_signal_and_channel_data_dict()
                    except Exception as e:
                        logger.warning(f"Could not fetch WiFi data for CSV: {e}")

                for hostname, stats in summary_data.items():
                    final_filename = hostname
                    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    stats["timestamp"] = timestamp

                    if self.continuous_robo:
                        x, y, _, _ = self.robo_obj.get_robot_pose()
                        stats["X"] = x
                        stats["Y"] = y
                        stats["From_Coord"] = self.from_cord
                        stats["To_Coord"] = self.to_cord

                        sta_id = self.hostname_to_station_map.get(final_filename, None)
                        if sta_id in lf_wifi_data:
                            stats.update(lf_wifi_data[sta_id])
                        else:
                            stats.update(
                                {
                                    "signal": "-",
                                    "channel": "-",
                                    "mode": "-",
                                    "tx_rate": "-",
                                    "rx_rate": "-",
                                    "bssid": "-",
                                }
                            )

                    if self.do_robo or self.do_bs:
                        stats["current_cord"] = self.current_cord
                        if self.rotations_enabled:
                            stats["rotations_enabled"] = self.rotations_enabled
                            stats["current_angle"] = self.current_angle
                        else:
                            stats["rotations_enabled"] = False

                    if self.per_point_robo:
                        if self.rotations_enabled:
                            csv_name = f"{final_filename}_{self.current_cord}_{self.current_angle}.csv"
                        else:
                            csv_name = f"{final_filename}_{self.current_cord}.csv"
                    else:
                        csv_name = f"{final_filename}.csv"

                    csv_file = os.path.join(self.path, csv_name)

                    try:
                        file_exists = (
                            os.path.isfile(csv_file) and os.path.getsize(csv_file) > 0
                        )

                        with open(csv_file, mode="a", newline="") as file:
                            headers = list(stats.keys())
                            writer = csv.DictWriter(file, fieldnames=headers)

                            if not file_exists:
                                writer.writeheader()

                            writer.writerow(stats)
                    except Exception as e:
                        logger.error(f"Failed to write CSV for {hostname}: {e}")

    def parse_value(self, value):
        """Convert Zoom string values to float. Handles kbps, ms, and %."""
        if not value or value in ["-", ""]:
            return None
        try:
            return float(value.split()[0].replace("%", ""))
        except Exception as e:
            logger.error(f"Error parsing value '{value}': {e}")
            return None

    def parse_zoom_value(self, value):
        """Convert a Zoom string metric to a float.

        Handles "123 kbps", "21 ms/40 ms", "Good(4.41)", "-" and empty values.
        Returns None when the value cannot be parsed.
        """
        if not value or str(value).strip() in ["-", ""]:
            return None

        value = str(value).strip()

        # Handle formats like "Good(4.41)"
        if re.match(r"^[A-Za-z]+\([\d.]+\)$", value):
            return value

        # Handle "21 ms/40 ms" (avg/max -> take avg only)
        if "/" in value:
            avg_part = value.split("/", 1)[0].strip()

            # Missing avg like "-/3.9 %" should not use max
            if avg_part in ["", "-"]:
                return None

            nums = re.findall(r"[\d.]+", avg_part)
            return float(nums[0]) if nums else None

        # General case: "123 kbps", "45 ms", "6.7 %"
        try:
            return float(value.split()[0].replace("%", ""))
        except Exception as e:
            logger.debug(f"Could not parse stat value {value!r} as a number: {e}")  # every known form is handled above; log the raw value so the blank cell is traceable
            return None

    def _clean_zoom_participant_name(self, participant_name):
        if participant_name is None:
            return None

        return str(participant_name).replace("(Guest)", "").strip()

    def _get_raw_zoom_stats(self):
        raw_qos = self.zoom_stats_data.get("raw_qos", [])
        return raw_qos if isinstance(raw_qos, list) else []

    def _set_raw_zoom_stats(self, raw_qos):
        self.zoom_stats_data["raw_qos"] = list(raw_qos) if raw_qos else []
        return self.zoom_stats_data["raw_qos"]

    def _get_summary_zoom_stats(self):
        summary = self.zoom_stats_data.get("summary", {})
        return summary if isinstance(summary, dict) else {}

    def _set_summary_zoom_stats(self, summary):
        self.zoom_stats_data["summary"] = summary if isinstance(summary, dict) else {}
        return self.zoom_stats_data["summary"]

    def _get_report_device_data(self, source_data=None):
        if source_data is not None:
            if isinstance(source_data, dict):
                return source_data
            if isinstance(source_data, list):
                return self.summarize_audio_video(source_data) if source_data else {}
            return {}

        summary_data = self._get_summary_zoom_stats()
        if summary_data:
            return summary_data

        raw_qos_data = self._get_raw_zoom_stats()
        if raw_qos_data:
            return self.summarize_audio_video(raw_qos_data)

        return {}

    def _match_summary_data_to_hostnames(self, summary, host_key=None):
        if not summary or not self.real_sta_hostname:
            return summary

        normalized_summary = {}
        used_source_keys = set()
        target_host_key = self.real_sta_hostname[0]

        if host_key in summary:
            host_stats = dict(summary[host_key])
            host_stats["is_host"] = True
            normalized_summary[target_host_key] = host_stats
            used_source_keys.add(host_key)

        remaining_source_keys = [
            key for key in summary.keys() if key not in used_source_keys
        ]
        remaining_target_keys = [
            hostname
            for hostname in self.real_sta_hostname
            if hostname not in normalized_summary
        ]

        for hostname in list(remaining_target_keys):
            cleaned_hostname = self._clean_zoom_participant_name(hostname)
            matched_source_key = next(
                (
                    source_key
                    for source_key in remaining_source_keys
                    if self._clean_zoom_participant_name(source_key)
                    and cleaned_hostname
                    and self._clean_zoom_participant_name(source_key)
                    == cleaned_hostname
                ),
                None,
            )
            if matched_source_key is None:
                continue

            normalized_summary[hostname] = dict(summary[matched_source_key])
            used_source_keys.add(matched_source_key)
            remaining_source_keys.remove(matched_source_key)

        for source_key, stats in summary.items():
            if source_key not in used_source_keys:
                normalized_summary[source_key] = dict(stats)
        self._set_summary_zoom_stats(normalized_summary)
        if self.per_point_robo:
            self.save_json(
                self._get_summary_zoom_stats(),
                f"{self.remote_login_url}_{self.current_cord}_{self.current_angle}_qos.json",
            )
            self.save_json(
                self._get_raw_zoom_stats(),
                f"{self.remote_login_url}_{self.current_cord}_{self.current_angle}_raw_qos.json",
            )
        else:
            self.save_json(
                self._get_summary_zoom_stats(), f"{self.remote_login_url}_qos.json"
            )
            self.save_json(
                self._get_raw_zoom_stats(), f"{self.remote_login_url}_raw_qos.json"
            )
        return normalized_summary

    def summarize_csv_audio_video(self, csv_path):
        with open(csv_path, "r", encoding="utf-8-sig") as f:
            lines = f.readlines()

        meeting_summary = pd.read_csv(csv_path, nrows=1, encoding="utf-8-sig")
        csv_host_name = None
        if not meeting_summary.empty and "Host" in meeting_summary.columns:
            host_value = meeting_summary.iloc[0].get("Host")
            if pd.notna(host_value):
                csv_host_name = self._clean_zoom_participant_name(host_value)

        header_line_idx = None
        for i, line in enumerate(lines):
            if line.strip().startswith("Participant,"):
                header_line_idx = i
                break

        if header_line_idx is None:
            raise ValueError(
                "Could not find the participant metrics section in the CSV."
            )

        df = pd.read_csv(csv_path, skiprows=header_line_idx, encoding="utf-8-sig")
        df.columns = df.columns.str.strip()

        # Mapping from JSON-style keys to CSV columns
        metric_map = {
            # Audio
            "audio_output_bitrate_avg": "Audio (Sending) Bitrate",
            "audio_input_bitrate_avg": "Audio (Receiving) Bitrate",
            "audio_output_latency_avg": "Audio (Sending) Latency-Avg/Max",
            "audio_input_latency_avg": "Audio (Receiving) Latency-Avg/Max",
            "audio_output_jitter_avg": "Audio (Sending) Jitter-Avg/Max",
            "audio_input_jitter_avg": "Audio (Receiving) Jitter-Avg/Max",
            "audio_output_avg_loss_avg": "Audio (Sending) Packet Loss-Avg/Max",
            "audio_input_avg_loss_avg": "Audio (Receiving) Packet Loss-Avg/Max",
            "audio_mos_avg": "Audio Quality",
            # Video
            "video_output_bitrate_avg": "Video (Sending) Bitrate",
            "video_input_bitrate_avg": "Video (Receiving) Bitrate",
            "video_output_latency_avg": "Video (Sending) Latency-Avg/Max",
            "video_input_latency_avg": "Video (Receiving) Latency-Avg/Max",
            "video_output_jitter_avg": "Video (Sending) Jitter-Avg/Max",
            "video_input_jitter_avg": "Video (Receiving) Jitter-Avg/Max",
            "video_output_avg_loss_avg": "Video (Sending) Packet Loss-Avg/Max",
            "video_input_avg_loss_avg": "Video (Receiving) Packet Loss-Avg/Max",
            "video_output_frame_rate_avg": "Video (Sending) Frame Rate",
            "video_input_frame_rate_avg": "Video (Receiving) Frame Rate",
            "video_mos_avg": "Video Quality",
        }

        summary = {}
        host_device_key = None

        for index, row in df.iterrows():
            participant_value = row.get("Participant")
            if pd.isna(participant_value):
                continue

            device = self._clean_zoom_participant_name(participant_value)
            if not device:
                continue

            summary[device] = {key: None for key in metric_map}
            summary[device]["is_host"] = False

            for metric_key, csv_column in metric_map.items():
                raw_value = row.get(csv_column)
                parsed_value = self.parse_zoom_value(raw_value)
                if isinstance(parsed_value, float):
                    summary[device][metric_key] = round(parsed_value, 2)
                else:
                    summary[device][metric_key] = parsed_value

            resolution = row.get("Video (Receiving) Resolution")
            # always set, so every row of the per-client CSV has the same columns
            summary[device]["video_input_resolution"] = (
                str(resolution).strip() if self.get_resolution_height(resolution) else "")

            if (
                csv_host_name
                and self._clean_zoom_participant_name(device)
                and self._clean_zoom_participant_name(device) == csv_host_name
            ):
                summary[device]["is_host"] = True
                host_device_key = device
            elif index == 0 and host_device_key is None:
                host_device_key = device

        if not summary:
            return summary

        if host_device_key not in summary:
            host_device_key = next(iter(summary))

        summary[host_device_key]["is_host"] = True
        return self._match_summary_data_to_hostnames(summary, host_device_key)

    def summarize_audio_video(self, json_data):
        """Summarize per-device audio and video stats from Zoom participant JSON.

        Returns {device_name: {metric_avg/max: value}} covering bitrate, jitter,
        latency and packet loss.
        """
        if not json_data:
            summary_data = self._get_summary_zoom_stats()
            return summary_data if summary_data else {}

        metrics = ["audio_input", "audio_output", "video_input", "video_output"]
        fields = ["bitrate", "latency", "jitter", "avg_loss", "frame_rate"]

        summary = {}
        count = 0
        host_device_key = None
        for _index, participant in enumerate(json_data):
            participant_name = participant.get(
                "user_name"
            ) or "Unknown Device {count}".format(count=count + 1)
            device = self._clean_zoom_participant_name(participant_name)
            if device not in summary:
                summary[device] = {
                    f"{m}_{f}_avg": None for m in metrics for f in fields
                }
                summary[device].update(
                    {"is_host": participant.get("is_original_host", False)}
                )
                if participant.get("is_original_host", False):
                    host_device_key = device

            temp_values = {m: {f: [] for f in fields} for m in metrics}
            resolutions = []

            for sample in participant.get("user_qos", []):
                resolution = (sample.get("video_input") or {}).get("resolution")
                if self.get_resolution_height(resolution):
                    resolutions.append(str(resolution).strip())
                for m in metrics:
                    data = sample.get(m, {})
                    for f in fields:
                        val = self.parse_value(data.get(f))
                        if val is not None:
                            temp_values[m][f].append(val)

            for m in metrics:
                for f in fields:
                    vals = temp_values[m][f]
                    if vals:
                        summary[device][f"{m}_{f}_avg"] = round(
                            sum(vals) / len(vals), 2
                        )
            # always set, so every row of the per-client CSV has the same columns
            summary[device]["video_input_resolution"] = (
                Counter(resolutions).most_common(1)[0][0] if resolutions else "")

        if summary and host_device_key not in summary:
            host_device_key = next(iter(summary))
            summary[host_device_key]["is_host"] = True

        return self._match_summary_data_to_hostnames(summary, host_device_key)

    def check_tab_exists(self):
        """Check whether the 'generic' tab exists.

        Returns True if it does, False otherwise.
        """
        response = self.json_get("generic")
        # Check if the response is None (indicating the tab does not exist)
        if response is None:
            return False
        else:
            return True

    def move_files(self, source_file, dest_dir):
        if not os.path.isfile(source_file):
            logging.error(f"Source file '{source_file}' does not exist or is not a regular file.")
            return

        if not os.path.exists(dest_dir):
            logging.error(f"Destination directory '{dest_dir}' does not exist.")
            return

        try:
            filename = os.path.basename(source_file)

            dest_file = os.path.join(dest_dir, filename)

            shutil.move(source_file, dest_file)

            logging.info(f"Successfully moved '{source_file}' to '{dest_file}'.")
        except Exception as e:
            logging.error(f"Failed to move '{source_file}' to '{dest_dir}': {e}")

    def updating_webui_runningjson(self, obj, timeout=60):
        """Merge `obj` into the web UI's running json for this test.

        Returns True when written, False when the file exists but could not be
        read or written. A file still missing after `timeout` seconds ends the
        run — usually --testname was left unset, so the name can never match.
        """
        file_path = os.path.join(
            self.path,
            "..",
            "..",
            "Running_instances",
            f"{self.mgr_ip}_{self.testname}_running.json",
        )

        deadline = time.time() + timeout
        while not os.path.exists(file_path):
            if time.time() >= deadline:
                logger.error(
                    f"Aborting the test: the web UI running json never appeared "
                    f"at {file_path} after {timeout}s. Check that --testname "
                    f"(got {self.testname!r}) and --report_dir match what the "
                    f"web UI created."
                )
                sys.exit(1)  # config problem, not a test failure: no traceback, and finally still cleans up
            logger.info(f"Waiting for the running json file to be created: {file_path}")
            time.sleep(1)

        try:
            with open(file_path, "r") as file:
                data = json.load(file)

            for key in obj:
                data[key] = obj[key]

            with open(file_path, "w") as file:
                json.dump(data, file, indent=4)
        except (OSError, ValueError) as e:
            logger.error(f"Could not update the web UI running json {file_path}: {e}")  # ValueError covers JSONDecodeError; a truncated file must not kill the test
            return False

        return True

    # --- Report: one layout for client-CSV, API/dashboard and robot per-point runs ---
    ZOOM_RATING_COLORS = {
        "Excellent": "#1e7e34", "Good": "#28a745", "Fair": "#f1c40f", "Poor": "#e74c3c",
    }
    ZOOM_AUDIO_LATENCY_TARGET_MS = 150
    ZOOM_VIDEO_LATENCY_TARGET_MS = 200
    ZOOM_JITTER_TARGET_MS = 30
    ZOOM_PACKET_LOSS_TARGET_PERCENT = 1
    ZOOM_GOOD_RSSI_DBM = -67
    ZOOM_LOW_FPS = 5  # at or below this, received video looks choppy

    @staticmethod
    def report_mos_rating(value):
        """Rating band for a MOS value (Excellent >= 4.00, Good >= 3.50, Fair >= 3.00, Poor below)."""
        try:
            score = float(value)
        except (TypeError, ValueError):
            return "N/A"
        if not math.isfinite(score):
            return "N/A"
        for threshold, rating in [(4.0, "Excellent"), (3.5, "Good"), (3.0, "Fair")]:
            if score >= threshold:
                return rating
        return "Poor"

    @staticmethod
    def parse_number(value):
        """Return a stat as a float, or None; handles 41, "41 ms", "0.5 %" and "Good(4.41)"."""
        if value is None or isinstance(value, bool):
            return None
        if isinstance(value, (int, float)):
            return float(value) if math.isfinite(value) else None
        match = re.search(r"-?\d+(?:\.\d+)?", str(value))
        return float(match.group()) if match else None

    @staticmethod
    def get_resolution_height(value):
        """Video height in lines from "640*360", "1280x720" or "360p"; None if unknown."""
        numbers = [int(number) for number in re.findall(r"\d+", str(value or "")) if int(number) > 0]
        if not numbers:
            return None
        return min(numbers[:2]) if len(numbers) >= 2 else numbers[0]

    @staticmethod
    def get_average(values):
        values = [value for value in values if value is not None and math.isfinite(value)]
        return sum(values) / len(values) if values else None

    def read_client_csv_stats(self):
        """Average each client's <hostname>.csv stats; a non-numeric value drops the client."""
        columns = {
            "audio_input_latency_avg": "Receive Audio Latency (ms)",
            "audio_input_jitter_avg": "Receive Audio Jitter (ms)",
            "audio_input_avg_loss_avg": "Receive Audio Packet loss (%)",
            "video_input_latency_avg": "Receive Video Latency (ms)",
            "video_input_jitter_avg": "Receive Video Jitter (ms)",
            "video_input_avg_loss_avg": "Receive Video Packet loss (%)",
            "audio_output_latency_avg": "Sent Audio Latency (ms)",
            "audio_output_jitter_avg": "Sent Audio Jitter (ms)",
            "audio_output_avg_loss_avg": "Sent Audio Packet loss (%)",
            "video_output_latency_avg": "Sent Video Latency (ms)",
            "video_output_jitter_avg": "Sent Video Jitter (ms)",
            "video_output_avg_loss_avg": "Sent Video Packet loss (%)",
        }
        device_data = {}
        for name in self.device_names:
            csv_path = os.path.join(self.path, f"{name}.csv")
            if not os.path.exists(csv_path):
                logger.warning(f"File not found: {csv_path}, skipping...")
                continue
            values = {key: [] for key in columns}
            frame_rates, resolutions = [], []
            try:
                with open(csv_path, mode="r", encoding="utf-8", errors="ignore") as file:
                    reader = csv.DictReader(file)
                    missing = [column for column in columns.values() if column not in (reader.fieldnames or [])]
                    if missing:
                        raise ValueError("missing column(s) {}".format(", ".join(f"'{column}'" for column in missing)))
                    for line, row in enumerate(reader, start=2):  # line 1 is the header
                        for key, column in columns.items():
                            value = row[column]
                            try:
                                values[key].append(float(value.split(" ")[0].replace("%", "")) if "loss" in key
                                                   else float(value))
                            except (AttributeError, TypeError, ValueError):
                                raise ValueError(f"line {line}, column '{column}' is not a number: {value!r}") from None
                        # fps/resolution only feed Recv Video: skip bad values
                        frame_rates.append(self.parse_number(row.get("Receive Video Frames ps (khz)")))
                        if self.get_resolution_height(row.get("Receive Video Resolution (khz)")):
                            resolutions.append(row["Receive Video Resolution (khz)"])
            except Exception as error:
                logger.error(f"Leaving client {name} out of the results: {csv_path}: {error}")
                continue
            if not any(values.values()):
                logger.warning(f"Leaving client {name} out of the results: {csv_path} has no data rows")
                continue
            stats = {key: round(sum(samples) / len(samples), 2) for key, samples in values.items()}
            average_fps = self.get_average(frame_rates)
            stats["video_input_frame_rate_avg"] = round(average_fps, 2) if average_fps is not None else None
            if resolutions:
                stats["video_input_resolution"] = Counter(resolutions).most_common(1)[0][0]
            device_data[name] = stats
        return device_data

    def format_recv_video(self, stats):
        """Recv Video cell, e.g. "360p 8fps" or "2 fps"."""
        resolution = self.get_resolution_height(stats.get("video_input_resolution"))
        frame_rate = self.parse_number(stats.get("video_input_frame_rate_avg"))
        parts = []
        if resolution:
            parts.append(f"{resolution}p")
        if frame_rate is not None:
            parts.append(f"{frame_rate:.0f}fps" if resolution else f"{frame_rate:.0f} fps")
        return " ".join(parts) if parts else "–"

    def report_mos_rows(self, device_data):
        """One row per configured client with its received audio/video stats, MOS and rating."""
        rows = []
        for index, name in enumerate(self.real_sta_hostname):
            stats = device_data.get(name) or {}
            audio_mos = self.parse_number(stats.get("audio_mos_avg")) if self.audio else None
            video_mos = self.parse_number(stats.get("video_mos_avg")) if self.video else None
            if self.audio and self.video:
                overall = 0.6 * audio_mos + 0.4 * video_mos if audio_mos is not None and video_mos is not None else None
            else:
                overall = audio_mos if self.audio else video_mos
            row = {
                "name": name,
                "resource": ".".join(self.real_sta_list[index].split(".")[:2]) if index < len(self.real_sta_list) else "",
                "label": f"{name} (Host)" if index == 0 else name,
                "os": self.real_sta_os_type[index] if index < len(self.real_sta_os_type) else "",
                "mac": self.mac_list[index] if index < len(getattr(self, "mac_list", [])) else "",
                "rssi": self.parse_number(self.rssi_list[index]) if index < len(getattr(self, "rssi_list", [])) else None,
                "link_rate": (str(self.link_rate_list[index] or "").strip() or None)
                if index < len(getattr(self, "link_rate_list", [])) else None,
                "video_fps": self.parse_number(stats.get("video_input_frame_rate_avg")) if self.video else None,
                "recv_video": self.format_recv_video(stats) if self.video else "–",
                "audio_mos": audio_mos,
                "video_mos": video_mos,
                "overall_mos": round(overall, 2) if overall is not None else None,
            }
            for media in ("audio", "video"):
                for metric, key in (("bitrate", "bitrate"), ("latency", "latency"), ("jitter", "jitter"),
                                    ("loss", "avg_loss")):
                    enabled = getattr(self, media)
                    row[f"{media}_{metric}"] = self.parse_number(stats.get(f"{media}_input_{key}_avg")) if enabled else None
                    row[f"{media}_sent_{metric}"] = (self.parse_number(stats.get(f"{media}_output_{key}_avg"))
                                                     if enabled else None)
            # only values the report shows count: a client Zoom merely listed has none
            row["has_data"] = any(value is not None for key, value in row.items()
                                  if key.startswith(("audio_", "video_")))
            row["rating"] = self.report_mos_rating(row["overall_mos"]) if row["overall_mos"] is not None else "–"
            rows.append(row)
        return rows

    def get_device_average(self, locations, key):
        """Average per client across locations first, so every client weighs the same."""
        per_device = {}
        for _label, rows in locations:
            for row in rows:
                if row[key] is not None:
                    per_device.setdefault(row["name"], []).append(row[key])
        return self.get_average(self.get_average(values) for values in per_device.values())

    def get_client_counts(self):
        return f"Windows: {self.windows}, macOS: {self.mac}, Linux: {self.linux}, Android: {self.android}"

    def add_test_overview(self):
        """Add the title banner and the Test Overview text."""
        self.report.set_title(
            "LANforge Interop<br>Zoom Call Test<br>"
            "<span style='font-size:0.55em;'>(Real Client Performance Validation)</span>")
        self.report.build_banner()
        self.report.set_obj_html(_obj_title="Test Overview", _obj=(
            "The objective is to conduct automated Zoom call tests across multiple laptops, desktops and Android "
            "devices to gather statistics on sent and received audio and video performance. The test collects these "
            "statistics, stores them in CSV files and generates automated graphs from the collected data."
            + (" Per-client quality scores (MOS) are taken from the Zoom dashboard QoS export for the meeting and "
               "combined into an overall score for each client." if self.has_dashboard_mos else "")))
        self.report.build_objective()

    def add_verdict_and_findings(self, locations):
        """Add the Overall Test Verdict card and the Key Findings card."""
        average_audio = self.get_device_average(locations, "audio_mos")
        average_video = self.get_device_average(locations, "video_mos")
        average_overall = self.get_device_average(locations, "overall_mos")
        rating = self.report_mos_rating(average_overall)
        rating_color = self.ZOOM_RATING_COLORS.get(rating, "#6c757d")
        items = [{"label": "Total Clients Tested",
                  "value": f"{len(self.real_sta_hostname)} ({self.get_client_counts()})"}]
        if not self.has_dashboard_mos:
            # MOS is expected only with --download_csv (admin account); per-point reports don't read it
            if self.download_csv and not self.per_point_robo:
                items.append({"label": "MOS", "value": "Not available"})
        else:
            if self.audio:
                items.append({"label": "Average Audio MOS",
                              "value": f"{average_audio:.2f} / 5" if average_audio is not None else "N/A"})
            if self.video:
                items.append({"label": "Average Video MOS",
                              "value": f"{average_video:.2f} / 5" if average_video is not None else "N/A"})
            items.append({"label": "Average Overall MOS",
                          "value": f"{average_overall:.2f} / 5" if average_overall is not None else "N/A"})
            items.append({"label": "Overall Rating",
                          "value": f"<span style='color:{rating_color}; font-weight:800;'>{rating}</span>"})
        self.report.build_info_card(title="Overall Test Verdict", items=items)
        self.report.build_findings_card("Key Findings", self.collect_key_findings(locations, average_overall))

    def collect_key_findings(self, locations, average_overall):
        """Plain-English findings backed by the collected data, most important first."""
        findings = []
        rows = [row for _label, location_rows in locations for row in location_rows]
        configured = len(self.real_sta_hostname)
        reporting = {row["name"] for row in rows if row["has_data"]}
        rated = [row for row in rows if row["overall_mos"] is not None]

        def span(values, fmt, sep="–"):
            low, high = fmt.format(min(values)), fmt.format(max(values))
            return low if low == high else f"{low}{sep}{high}"

        if self.abort_reason:
            findings.append({"type": "critical", "text": "The test was aborted. {}.".format(
                escape(self.abort_reason.rstrip(".")))})

        if rated:
            low = sorted({row["name"] for row in rated if row["overall_mos"] < 3.5})
            if not low:
                rated_names = {row["name"] for row in rated}
                findings.append({"type": "positive", "text": (
                    "{} rated Good or Excellent, with an average Overall MOS of {:.2f} ({}).".format(
                        f"All {len(rated_names)} clients with an Overall MOS" if len(rated_names) > 1
                        else f"The only client with an Overall MOS ({escape(next(iter(rated_names)))})",
                        average_overall, self.report_mos_rating(average_overall)))})
            else:
                findings.append({"type": "warning", "text": (
                    "{} rated Fair or Poor; the average Overall MOS was {:.2f} ({}).".format(
                        ", ".join(escape(name) for name in low), average_overall,
                        self.report_mos_rating(average_overall)))})
        elif self.download_csv and not self.per_point_robo:
            findings.append({"type": "warning", "text": (
                "No MOS rating was calculated: the Zoom dashboard CSV {}.".format(
                    "had no MOS for any client" if self.is_csv_available else "was not received"))})

        missing = [name for name in self.real_sta_hostname if name not in reporting]
        if missing:
            not_joined = [name for name in missing if name in self.not_joined_devices]
            no_stats = [name for name in missing if name not in self.not_joined_devices]
            reasons = []
            if not_joined:
                reasons.append("{} did not join the meeting".format(", ".join(escape(name) for name in not_joined)))
            if no_stats:
                reasons.append("{} did not report call statistics".format(", ".join(escape(name) for name in no_stats)))
            findings.append({"type": "warning", "text": (
                "Call statistics were collected for {} of {} clients; {}.".format(
                    len(reporting), configured, "; ".join(reasons)))})

        audio_mos = [row["audio_mos"] for row in rows if row["audio_mos"] is not None]
        if audio_mos:
            if min(audio_mos) >= 3.5:
                findings.append({"type": "positive", "text": (
                    "Audio was clear on every client, with Audio MOS of {}.".format(span(audio_mos, "{:.2f}")))})
            else:
                findings.append({"type": "warning", "text": (
                    "Audio MOS ranged from {}; some clients rated below Good.".format(
                        span(audio_mos, "{:.2f}", " to ")))})

        enabled = [media for media in ("audio", "video") if getattr(self, media)]
        measured = [row for row in rows if any(row[f"{media}_{metric}"] is not None
                                               for media in enabled for metric in ("latency", "jitter", "loss"))]
        if reporting and not measured:
            findings.append({"type": "warning", "text": (
                "No client reported received audio or video stats, so latency, jitter and packet loss could not "
                "be checked.")})
        problems = []
        for row in measured:
            issues = []
            for media, target in (("audio", self.ZOOM_AUDIO_LATENCY_TARGET_MS),
                                  ("video", self.ZOOM_VIDEO_LATENCY_TARGET_MS)):
                if row[f"{media}_latency"] is not None and row[f"{media}_latency"] > target:
                    issues.append("{:.0f} ms {} delay".format(row[f"{media}_latency"], media))
                if row[f"{media}_jitter"] is not None and row[f"{media}_jitter"] > self.ZOOM_JITTER_TARGET_MS:
                    issues.append("{:.0f} ms {} jitter".format(row[f"{media}_jitter"], media))
                if row[f"{media}_loss"] is not None and row[f"{media}_loss"] > self.ZOOM_PACKET_LOSS_TARGET_PERCENT:
                    issues.append("{:.2f}% {} packet loss".format(row[f"{media}_loss"], media))
            if issues:
                problems.append((row["name"], issues))
        if measured:
            problem_names = {name for name, _issues in problems}
            good = [row for row in measured if row["name"] not in problem_names]
            media_key = "audio" if self.audio else "video"
            delays = [row[f"{media_key}_latency"] for row in good if row[f"{media_key}_latency"] is not None]
            losses = [row[f"{media}_loss"] for row in good for media in ("audio", "video")
                      if row[f"{media}_loss"] is not None]
            details = []
            if delays:
                details.append("{} delay {} ms".format(media_key, span(delays, "{:.0f}")))
            if losses:
                details.append("packet loss up to {:.2f}%".format(max(losses)) if max(losses) else "no packet loss")
            if good:  # otherwise the problem-client findings say it all
                findings.append({"type": "positive" if not problems else "neutral", "text": (
                    "Latency, jitter and packet loss stayed within target for {} of {} clients{}.".format(
                        len({row['name'] for row in good}), len({row['name'] for row in measured}),
                        " ({})".format(", ".join(details)) if details else ""))})
            for name, issues in problems:
                findings.append({"type": "critical", "text": "{} was a problem client, with {}.".format(
                    escape(name), ", ".join(issues))})

        video_by_os = {}
        for row in rows:
            if row["video_mos"] is not None:
                group = "Android" if str(row["os"]).lower() == "android" else "laptops and desktops"
                video_by_os.setdefault(group, []).append(row["video_mos"])
        if len(video_by_os) == 2:
            android, computers = video_by_os["Android"], video_by_os["laptops and desktops"]
            if self.get_average(computers) - self.get_average(android) >= 0.3:
                findings.append({"type": "neutral", "text": (
                    "Video quality was lower on Android (Video MOS {}) than on laptops and desktops "
                    "({}).".format(span(android, "{:.2f}"), span(computers, "{:.2f}")))})

        low_fps = sorted({row["name"] for row in rows
                          if row["video_fps"] is not None and row["video_fps"] <= self.ZOOM_LOW_FPS})
        if low_fps:
            reporting_video = {row["name"] for row in rows if row["video_fps"] is not None}
            findings.append({"type": "warning", "text": (
                "Video was received at {} fps or less on {} ({} of {} clients), so motion would look choppy "
                "there{}.".format(
                    self.ZOOM_LOW_FPS, ", ".join(escape(name) for name in low_fps), len(low_fps),
                    len(reporting_video), " even when its Video MOS is high" if self.has_dashboard_mos else ""))})

        rssi = [row["rssi"] for row in rows if row["rssi"] not in (None, 0)]
        if rssi:
            weak = sorted({row["name"] for row in rows
                           if row["rssi"] not in (None, 0) and row["rssi"] < self.ZOOM_GOOD_RSSI_DBM})
            if not weak:
                with_rssi = {row["name"] for row in rows if row["rssi"] not in (None, 0)}
                findings.append({"type": "positive", "text": (
                    "Signal strength was good on {} ({} dBm), so Wi-Fi signal was not a limiting factor.".format(
                        "all clients" if len(with_rssi) == configured
                        else f"all {len(with_rssi)} clients with an RSSI reading" if len(with_rssi) > 1
                        else f"the only client with an RSSI reading, {escape(next(iter(with_rssi)))}",
                        span([-value for value in rssi], "-{:.0f}", " to ")))})
            else:
                findings.append({"type": "warning", "text": (
                    "{} had signal weaker than {} dBm, which may have affected call quality.".format(
                        ", ".join(escape(name) for name in weak), self.ZOOM_GOOD_RSSI_DBM))})

        wifi_stats = getattr(self, "wifi_analysis_stats", None)
        if wifi_stats:
            try:
                _devices, _attempts, disconnected, _scans, rejected, _connected, _remarks, _cx_time = \
                    ClientAnalysis.stats_to_lists(wifi_stats)
                if sum(disconnected) == 0 and sum(rejected) == 0:
                    findings.append({"type": "positive", "text": (
                        "No disconnections or association rejections were observed during the call.")})
                else:
                    findings.append({"type": "warning", "text": (
                        "Wireless monitoring recorded {} disconnection{} and {} association rejection{} during "
                        "the call.".format(sum(disconnected), "" if sum(disconnected) == 1 else "s",
                                           sum(rejected), "" if sum(rejected) == 1 else "s"))})
            except Exception as error:
                logger.warning("Zoom connectivity finding could not be computed: %s", error)
        return findings

    def add_bar_chart(self, chart_id, title, categories, series, x_name, value_max=None):
        series = [item for item in series if any(value is not None for value in item["data"])]
        if not categories or not series:
            return
        # ECharts draws category axes bottom-up; reverse so the host is the top bar.
        payload = {"categories": categories[::-1],
                   "series": [dict(item, data=item["data"][::-1]) for item in series]}
        if value_max:
            payload["valueMax"] = value_max
        self.report.set_custom_html("""
            <div class='chart-card'>
              <h3>{title}</h3>
              <div id='{chart_id}' class='chart'></div>
              <script>window.__lfModernReport.renderHorizontalBarChart(
                {chart_id_json}, {payload}, {x_name}, "Wireless Clients");</script>
            </div>
            """.format(title=title, chart_id=chart_id, chart_id_json=json.dumps(chart_id),
                       payload=json.dumps(payload).replace("</", "<\\/"), x_name=json.dumps(x_name)))
        self.report.build_custom()
        self.report.set_custom_html("")

    def add_location_results(self, index, context, rows):
        """MOS, latency, jitter and packet-loss graphs plus the per-client table for one location."""
        suffix = f" — {context}" if context else ""
        plotted = [row for row in rows if row["has_data"]]
        categories = [row["label"] for row in plotted]
        media = [(label, color) for enabled, label, color in
                 [(self.audio, "Audio", "#1b6585"), (self.video, "Video", "#e8743b")] if enabled]
        media_text = " and ".join(label.lower() for label, _color in media)

        if not plotted:
            self.report.set_obj_html(_obj_title="Test Results" + suffix,
                                     _obj=f"No data found for {escape(context) if context else 'this run'}.")
            self.report.build_objective()
            return
        self.report.set_obj_html(_obj_title="Test Results" + suffix, _obj=" ")
        self.report.build_objective()
        if any(row["overall_mos"] is not None for row in rows):
            self.report.set_obj_html(_obj_title="MOS Score per Device", _obj=(
                "The graph below illustrates the {} MOS observed for each wireless device during the test. The X-axis "
                "represents the MOS value on a scale of 1 to 5, while the Y-axis lists the individual wireless client "
                "devices.".format(", ".join(label for label, _c in media) + " and Overall"
                                  if len(media) > 1 else media[0][0] + " and Overall")))
            self.report.build_objective()
            self.add_bar_chart(
                f"zoom-mos-{index}", "Per Client MOS Score (1–5)", categories,
                [{"name": f"{label} MOS", "color": color,
                  "data": [row[f"{label.lower()}_mos"] for row in plotted]} for label, color in media] +
                [{"name": "Overall MOS", "color": "#4caf50", "data": [row["overall_mos"] for row in plotted]}],
                "MOS", value_max=5)

        for metric, title, unit in (("latency", "Latency", "ms"), ("jitter", "Jitter", "ms"),
                                    ("loss", "Packet Loss", "%")):
            if all(row[f"{label.lower()}_{metric}"] is None for row in plotted for label, _color in media):
                continue
            self.report.set_obj_html(_obj_title=f"{title} per Device ({unit})", _obj=(
                "The graph below illustrates the average received {} {} observed for each wireless device during the "
                "test. The X-axis represents the {} {}, while the Y-axis lists the individual wireless client "
                "devices.".format(media_text, title.lower(), title.lower(),
                                  "in milliseconds" if unit == "ms" else "percentage")))
            self.report.build_objective()
            self.add_bar_chart(
                f"zoom-{metric}-{index}", f"Per Client Avg Received {title} ({unit})", categories,
                [{"name": f"{label} {title} ({unit})", "color": color,
                  "data": [row[f"{label.lower()}_{metric}"] for row in plotted]} for label, color in media],
                f"{title} ({unit})")

        self.report.set_obj_html(_obj_title="Per Client Results" + suffix, _obj=(
            "The table below combines device details, received {} performance{} for each client "
            "that joined the call.{}".format(
                media_text, ", and the MOS rating" if self.has_dashboard_mos else "",
                " Values shown as “A / V” are audio / video." if len(media) > 1 else "")))
        self.report.build_objective()

        def pair(row, metric, decimals):
            values = [row[f"{label.lower()}_{metric}"] for label, _color in media]
            return " / ".join("–" if value is None else f"{value:.{decimals}f}" for value in values)

        def number(value):
            return "–" if value is None else f"{value:.2f}"

        av = " A / V" if len(media) > 1 else ""
        table = pd.DataFrame([{
            "Device Name": row["label"],
            "OS Type": row["os"],
            "MAC": row["mac"] or "–",
            "RSSI": "–" if row["rssi"] is None else f"{row['rssi']:.0f}",
            "Link Rate": row["link_rate"] or "–",
            f"Latency{av} (ms)": pair(row, "latency", 1),
            f"Jitter{av} (ms)": pair(row, "jitter", 1),
            f"Pkt Loss{av} (%)": pair(row, "loss", 2),
            **({"Recv Video": row["recv_video"]} if self.video else {}),
            **({"Audio MOS": number(row["audio_mos"])} if self.audio and self.has_dashboard_mos else {}),
            **({"Video MOS": number(row["video_mos"])} if self.video and self.has_dashboard_mos else {}),
            **({"Overall MOS": number(row["overall_mos"]),
                "Rating": row["rating"] if row["has_data"] else "No data"} if self.has_dashboard_mos else {}),
        } for row in rows])
        csv_name = "zoom_per_client_results{}.csv".format(f"_{index + 1}" if context else "")
        table.to_csv(os.path.join(self.report_path_date_time, csv_name), index=False)
        for column in ("OS Type", "Link Rate"):
            table[column] = table[column].map(
                lambda value: f"<span style='white-space:nowrap;'>{escape(str(value))}</span>")
        # rating_build_table keeps the nowrap spans; without MOS there is nothing to color
        rating_column = "Rating" if self.has_dashboard_mos else "Device Name"
        rating_colors = self.ZOOM_RATING_COLORS if self.has_dashboard_mos else {}
        self.report.set_table_dataframe(table)
        self.report.rating_build_table(rating_column, rating_colors)
        if self.selected_groups and self.selected_profiles:
            for group in self.selected_groups:
                group_table = table[[row["resource"] in self.group_resources.get(group, []) for row in rows]]
                if group_table.empty:
                    continue
                self.report.set_obj_html(_obj_title=f"{group} Per Client Results" + suffix, _obj=" ")
                self.report.build_objective()
                self.report.set_table_dataframe(group_table)
                self.report.rating_build_table(rating_column, rating_colors)

    def add_detailed_stats_report(self, location_rows):
        """Sent / received bitrate, latency, jitter and packet loss per client."""
        media = [label for enabled, label in [(self.audio, "Audio"), (self.video, "Video")] if enabled]
        metrics = (("bitrate", "Bitrate (kbps)", 1), ("latency", "Latency (ms)", 1), ("jitter", "Jitter (ms)", 1),
                   ("loss", "Pkt Loss (%)", 2))
        if not media or not any(row["has_data"] for _context, rows in location_rows for row in rows):
            return

        def sent_recv(row, prefix, metric, decimals):
            values = (row[f"{prefix}_sent_{metric}"], row[f"{prefix}_{metric}"])
            if all(value is None for value in values):
                return "–"
            return " / ".join("–" if value is None else f"{value:.{decimals}f}" for value in values)

        self.report.set_obj_html(_obj_title="Detailed {} Stats (Sent / Received)".format(" / ".join(media)), _obj=(
            "The table{} below list{} the average sent and received {} statistics reported for each client. "
            "Values are shown as “Sent / Received”.".format(
                "s" if len(location_rows) > 1 else "", "" if len(location_rows) > 1 else "s",
                " and ".join(label.lower() for label in media))))
        self.report.build_objective()
        for index, (context, rows) in enumerate(location_rows):
            if not any(row["has_data"] for row in rows):
                continue  # already shown as "No data found"
            table = pd.DataFrame([{
                "Device Name": row["label"],
                **{f"{label} {title}": sent_recv(row, label.lower(), metric, decimals)
                   for label in media for metric, title, decimals in metrics},
            } for row in rows])
            # drop all-"–" columns (client CSVs have no bitrate)
            table = table[[column for column in table.columns
                           if column == "Device Name" or (table[column] != "–").any()]]
            if context:
                self.report.set_custom_html(f"<p style='font-size:14px;'><b>{escape(context)}</b></p>")
                self.report.build_custom()
                self.report.set_custom_html("")
            csv_name = "zoom_detailed_stats{}.csv".format(f"_{index + 1}" if context else "")
            table.to_csv(os.path.join(self.report_path_date_time, csv_name), index=False)
            self.report.set_table_dataframe(table)
            self.report.build_table()

    def add_scoring_table(self):
        self.report.set_obj_html(_obj_title="Scoring Parameters and Range", _obj=" ")
        self.report.build_objective()
        self.report.set_table_dataframe(pd.DataFrame([
            {"Metric": "Latency (ms)", "Audio Target": f"≤ {self.ZOOM_AUDIO_LATENCY_TARGET_MS} ms",
             "Video Target": f"≤ {self.ZOOM_VIDEO_LATENCY_TARGET_MS} ms", "Score Mapping": "Lower latency → Higher MOS"},
            {"Metric": "Jitter (ms)", "Audio Target": f"≤ {self.ZOOM_JITTER_TARGET_MS} ms",
             "Video Target": f"≤ {self.ZOOM_JITTER_TARGET_MS} ms", "Score Mapping": "Lower jitter → Higher MOS"},
            {"Metric": "Packet Loss (%)", "Audio Target": f"0 – {self.ZOOM_PACKET_LOSS_TARGET_PERCENT}%",
             "Video Target": f"0 – {self.ZOOM_PACKET_LOSS_TARGET_PERCENT}%", "Score Mapping": "0% = Best"},
            {"Metric": "Received Resolution", "Audio Target": "–", "Video Target": "≥ 360p",
             "Score Mapping": "Higher resolution → Higher MOS"},
            {"Metric": "MOS", "Audio Target": "1 – 5", "Video Target": "1 – 5",
             "Score Mapping": "Reported by the Zoom dashboard"},
        ]))
        self.report.build_table()
        self.report.set_custom_html(
            "<p style='font-size:14px;'><b>Overall MOS = Audio MOS × 60% + Video MOS × 40%</b><br>"
            "Rating: Excellent ≥ 4.00 &nbsp;|&nbsp; Good 3.50 – 3.99 &nbsp;|&nbsp; Fair 3.00 – 3.49 "
            "&nbsp;|&nbsp; Poor &lt; 3.00</p>")
        self.report.build_custom()
        self.report.set_custom_html("")

    def get_test_configuration(self):
        to_hms = (
            lambda mins: f"{int(mins * 60 // 3600):02}:{int((mins * 60 % 3600) // 60):02}:{int(mins * 60 % 60):02}"
        )
        config = {}
        if self.dut_model:
            config["DUT Model"] = self.dut_model
        if self.dut_firmware:
            config["DUT Firmware"] = self.dut_firmware
        config.update({
            "Number of Clients": f"Total: {len(self.real_sta_hostname)} configured ({self.get_client_counts()})",
            "Zoom Account": self.signin_email,
            "Host Interface": self.real_sta_list[0] if self.real_sta_list else "N/A",
            "Test Duration(hh:mm:ss)": "Until route completes" if self.continuous_robo
            else (to_hms(self.duration) if self.duration else None),
            "Call Type": " & ".join(label for enabled, label in [(self.audio, "Audio"), (self.video, "Video")] if enabled),
        })
        if self.remote_login_url and not self.per_point_robo:
            config["Zoom Meeting ID"] = self.remote_login_url
        if self.config:
            config["SSID"] = self.ssid
            config["Security"] = self.security
        elif self.selected_groups and self.selected_profiles:
            config["Configuration"] = ", ".join(
                f"{group} -> {profile}" for group, profile in zip(self.selected_groups, self.selected_profiles))
        if self.do_robo or self.do_bs:
            config["Coordinates"] = ", ".join(str(coord) for coord in (self.coordinates_list or []))
            if self.rotations_enabled and self.angles_list:
                config["Rotations"] = ", ".join(str(angle) for angle in self.angles_list)
            config["Measurement Mode"] = "Continuous" if self.continuous_robo else "Per point"
            if self.continuous_robo:
                config["Cycles"] = self.cycles
        return config

    def build_report(self, locations, extra_sections=None):
        """Build the full report for [(location label, device_data)]; label is "" for a static run."""
        location_rows = [(label, self.report_mos_rows(device_data)) for label, device_data in locations]
        self.has_dashboard_mos = any(row["overall_mos"] is not None for _label, rows in location_rows for row in rows)
        self.stop_connectivity_monitoring()
        self.report = lf_report(
            _output_pdf="zoom_call_report.pdf",
            _output_html="zoom_call_report.html",
            _results_dir_name="zoom_call_report",
            _path=self.path,
        )
        self.report_path_date_time = self.report.path_date_time
        self.add_test_overview()
        self.add_verdict_and_findings(location_rows)
        for index, (label, rows) in enumerate(location_rows):
            self.add_location_results(index, label, rows)
        self.add_scoring_table()
        self.add_detailed_stats_report(location_rows)
        if extra_sections:
            extra_sections()
        self.add_wifi_analysis_to_report()
        self.add_zoom_ping_report()
        self.report.build_info_card(title="Test Configuration", items=[
            {"label": label, "value": value} for label, value in self.get_test_configuration().items()])
        self.report.build_footer()
        self.report.write_html()
        self.report.write_pdf()

    # --- Wi-Fi connectivity analysis and background ping ---
    def start_wifi_analysis(self, host, port=8080):
        """Start the shared live Wi-Fi event monitor for the Zoom clients."""
        self.wifi_analysis = None
        self.wifi_analysis_stats = {}
        self.wifi_analysis_log = None
        self.wifi_analysis_monitoring = False
        if not self.real_sta_list:
            return
        try:
            resource_ids = list(dict.fromkeys(".".join(device.split(".")[:2]) for device in self.real_sta_list))
            self.wifi_analysis = ClientAnalysis(host=host, port=port, device_list=resource_ids,
                                                debug=logger.isEnabledFor(logging.DEBUG))
            self.wifi_analysis.start_monitoring()
            self.wifi_analysis_monitoring = True
        except (Exception, SystemExit) as error:
            logger.warning("Wifi connectivity analysis could not be started: %s", error)
            self.wifi_analysis = None

    def start_connectivity_monitoring(self):
        """Start the requested connectivity monitoring once the call is running."""
        if self.connectivity_started or self.stop_signal:
            return
        if not (self.enable_bg_ping or self.wifi_analysis_enabled):
            return
        self.connectivity_started = True
        logger.info("Starting requested Zoom connectivity monitoring")
        if self.enable_bg_ping:
            try:
                self.background_ping = lf_interop_ping.Ping(
                    host=self.mgr_ip, port=8080, target=self.bg_ping_target or self.upstream_port,
                    interval=self.bg_ping_interval, sta_list=[], duration=0, real=True, virtual=False,
                    debug=logger.isEnabledFor(logging.DEBUG))
                if not self.background_ping.start_background_ping(self.real_sta_list):
                    self.background_ping = None
            except (Exception, SystemExit) as error:
                logger.warning("Background ping could not be started: %s", error)
                self.background_ping = None
        if self.wifi_analysis_enabled:
            self.start_wifi_analysis(host=self.mgr_ip, port=8080)

    def stop_wifi_analysis(self):
        """Stop live Wi-Fi monitoring and keep its per-client statistics."""
        if not getattr(self, "wifi_analysis_monitoring", False):
            return
        self.wifi_analysis_monitoring = False
        if self.wifi_analysis._monitor_file_name:
            self.wifi_analysis_log = os.path.join("Wifi_Messages", self.wifi_analysis._monitor_file_name)
        try:
            self.wifi_analysis_stats = self.wifi_analysis.stop_monitoring()
        except (Exception, SystemExit) as error:
            logger.warning("Wifi connectivity analysis results could not be collected: %s", error)

    def stop_connectivity_monitoring(self):
        """Stop the Wi-Fi and ping collectors before the report is built."""
        self.stop_wifi_analysis()
        ping = getattr(self, "background_ping", None)
        if ping and ping.bg_stop_time is None:
            try:
                ping.stop_background_ping()
            except (Exception, SystemExit) as error:
                logger.warning("Background ping could not be stopped cleanly: %s", error)

    def add_wifi_analysis_to_report(self):
        """Add the connection-event graph and per-client table."""
        wifi_analysis_log = getattr(self, "wifi_analysis_log", None)
        if wifi_analysis_log and os.path.exists(wifi_analysis_log):
            try:
                shutil.copy(wifi_analysis_log, os.path.join(self.report_path_date_time, "wifi_analysis_messages.json"))
            except OSError as error:
                logger.warning("Wifi analysis messages could not be copied: %s", error)
        if not getattr(self, "wifi_analysis_stats", None):
            return
        try:
            devices, attempts, disconnected, scans, rejected, connected, _remarks, _cx_time = \
                ClientAnalysis.stats_to_lists(self.wifi_analysis_stats)
            display_names = {".".join(station.split(".")[:2]): hostname
                             for station, hostname in zip(self.real_sta_list, self.real_sta_hostname)}
            categories = ["Disconnected", "Scans", "Association Attempts", "Association Rejected", "Connected"]
            totals = [sum(disconnected), sum(scans), sum(attempts), sum(rejected), sum(connected)]
            colors = ["#e74c3c", "#f1c40f", "#e67e22", "#95a5a6", "#27ae60"]
            self.report.set_obj_html(
                _obj_title="Client Connectivity Event Summary",
                _obj="This graph summarizes connection-related events observed during the Zoom call test. "
                     "These metrics provide insight into client stability and wireless connectivity performance.")
            self.report.build_objective()
            graph = lf_bar_graph(
                _data_set=[totals], _xaxis_name="Event", _yaxis_name="Count",
                _xaxis_categories=categories, _graph_image_name="zoom-wifi-connectivity-status",
                _label=["Events"], _color=colors, _graph_title="Client Connectivity Status",
                _show_bar_value=True)
            self.report.set_graph_image(graph.build_bar_graph())
            self.report.build_graph()
            frame = pd.DataFrame({
                "Device": [display_names.get(".".join(device.split(".")[:2]), device) for device in devices],
                "Association Attempts": attempts, "Disconnected": disconnected,
                "Scanning": scans, "Association Rejection": rejected, "Connected": connected,
            })
            frame.to_csv(os.path.join(self.report_path_date_time, "wifi_connectivity_status.csv"), index=False)
            self.report.set_obj_html(_obj_title="Wifi Connectivity Analysis", _obj=" ")
            self.report.build_objective()
            self.report.set_table_dataframe(frame)
            self.report.build_table()
        except Exception as error:
            logger.warning("Wifi connectivity analysis could not be added to the report: %s", error)

    def add_zoom_ping_report(self):
        """Add the background ping timeline and table when --enable_bg_ping was given."""
        if not self.enable_bg_ping:
            return
        ping = getattr(self, "background_ping", None)
        if not ping or not ping.bg_stats:
            self.report.set_obj_html(_obj_title="Ping Test Results Throughout the Test Duration", _obj=(
                "No background ping results are available for this run. Missing ping data does not indicate "
                "successful connectivity."))
            self.report.build_objective()
            return
        ping.add_background_ping_to_report(self.report)

    def generate_report(self):
        """Build the report from the stats each Zoom client posted during the call."""
        device_data = {}
        try:
            device_data = self.read_client_csv_stats()
            self.build_report([("", device_data)])
        finally:
            if getattr(self, "report_path_date_time", None):
                for client in device_data:
                    self.move_files(os.path.join(self.path, f"{client}.csv"), self.report_path_date_time)
                self.move_files(
                    os.path.join(self.path, "endpoint_status_changes.csv"), self.report_path_date_time
                )

    def change_port_to_ip(self, upstream_port):
        """Resolve a LANforge port name such as "1.1.eth1" to its IP address.

        Returns the resolved IP, or the input unchanged if it was already an IP
        or could not be resolved.
        """
        if upstream_port.count('.') != 3:
            target_port_list = self.name_to_eid(upstream_port)
            shelf, resource, port, _ = target_port_list
            response = self.json_get_with_retry(f'/port/{shelf}/{resource}/{port}?fields=ip')
            try:
                target_port_ip = response['interface']['ip']
                upstream_port = target_port_ip
            except KeyError as e:
                logging.error(
                    f"/port/{shelf}/{resource}/{port} response is not in the expected format, missing key {e}. "
                    "Data received:\n%s",
                    json.dumps(response, indent=2, default=str),
                )
                exit(1)
            except Exception as e:
                logging.error(
                    f"Unexpected error while parsing /port/{shelf}/{resource}/{port} response: {e}",
                    exc_info=True,
                )
                exit(1)
            logging.info(f"Upstream port IP {upstream_port}")
        else:
            logging.info(f"Upstream port IP {upstream_port}")

        return upstream_port

    def filter_ios_devices(self, device_list):
        """Drop iOS devices from a list or comma-separated string of device ids.

        Accepts "shelf.resource", "shelf.resource.port" or "resource". Returns
        the non-iOS ids in the form the input used: a list of ints, or a
        comma-separated string if a string was passed.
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
                    logger.info("%s is an iOS device. Currently, we do not support iOS devices.", device)
                else:
                    filtered_list.append(device)

            except Exception as e:
                logger.exception(f"Error processing device {device}: {e}")
                continue

        if isinstance(device_list, str):
            filtered_list = ','.join(filtered_list)

        self.device_list = filtered_list
        return filtered_list

    def add_bandsteering_report_section(self, report=None):
        try:

            """
            Bandsteering reporting (Robo-style):
            Reads all zoom stats CSVs from report directory (self.path) and builds:
            - BSSID change count graph per device
            - Table of BSSID change events
            """
            if report is None:
                logger.error("Bandsteering report: report object is None")
                return

            report_dir = self.path

            if not report_dir or not os.path.isdir(report_dir):
                logger.error(f"Bandsteering report: invalid report dir: {report_dir}")
                return

            logger.info(f"Bandsteering report dir: {report_dir}")

            csv_files = glob.glob(os.path.join(report_dir, "*.csv"))
            logger.info(f"Bandsteering CSV files found: {csv_files}")

            if not csv_files:
                logger.warning("No CSVs found in report dir for bandsteering")
                return

            report.set_obj_html(
                _obj_title="Band Steering Statistics",
                _obj="This section summarizes BSSID changes observed while the robot moved between coordinates.",
            )
            report.build_objective()

            allowed_bssids = set(self.bssids) if self.bssids else set()

            for csv_file_path in csv_files:
                try:
                    df = pd.read_csv(csv_file_path)
                except Exception as e:
                    logger.error(
                        f"Unable to read CSV {csv_file_path}: {e}", exc_info=True
                    )
                    continue

                # Rename columns to match the specific capitalization expected by this logic
                df.rename(
                    columns={
                        "timestamp": "TimeStamp",
                        "bssid": "BSSID",
                        "channel": "Channel",
                    },
                    inplace=True,
                )

                required_cols = {
                    "TimeStamp",
                    "BSSID",
                    "From_Coord",
                    "To_Coord",
                    "Channel",
                }

                # Check if this CSV actually contains bandsteering data (skip summary/other CSVs)
                if not required_cols.issubset(df.columns):
                    continue

                device_name = os.path.basename(csv_file_path).replace(".csv", "")

                df["BSSID"] = df["BSSID"].fillna("NA").astype(str)
                df["TimeStamp"] = df["TimeStamp"].fillna("NA").astype(str)
                df["From_Coord"] = df["From_Coord"].fillna("NA").astype(str)
                df["To_Coord"] = df["To_Coord"].fillna("NA").astype(str)
                df["Channel"] = df["Channel"].fillna("NA").astype(str)

                if allowed_bssids:
                    df = df[df["BSSID"].isin(allowed_bssids)]

                if df.empty:
                    logging.info(f"No matching BSSID rows for {device_name}")

                # Detect change points
                df["prev_bssid"] = df["BSSID"].shift()

                mask = (
                    (df["BSSID"] != df["prev_bssid"])
                    & (df["BSSID"] != "NA")
                    & (df["prev_bssid"] != "NA")
                    & (df["prev_bssid"].notnull())
                )

                bssid_list = df.loc[mask, "BSSID"].tolist()
                timestamp_list = df.loc[mask, "TimeStamp"].tolist()
                from_coordinate_list = df.loc[mask, "From_Coord"].tolist()
                to_coordinate_list = df.loc[mask, "To_Coord"].tolist()
                channel_list = df.loc[mask, "Channel"].tolist()

                skip_table = not mask.any()

                if skip_table:
                    # Ensure all expected BSSIDs show zero
                    bssid_counts = {bssid: 0 for bssid in self.bssids}
                else:
                    bssid_counts = Counter(bssid_list)

                # Ensure consistent graph ordering
                if self.bssids:
                    final_bssid_counts = {
                        bssid: bssid_counts.get(bssid, 0) for bssid in self.bssids
                    }
                else:
                    final_bssid_counts = bssid_counts

                x_axis = list(final_bssid_counts.keys())
                y_axis = [[float(v)] for v in final_bssid_counts.values()]

                report.set_obj_html(
                    _obj_title=f"BSSID Change Count Of The Client {device_name}",
                    _obj=" ",
                )
                report.build_objective()

                # a caller may pass its own v1 report (lf_multi_traffic); it needs the v1 PNG graph
                graph_class = lf_bar_graph if isinstance(report, lf_report) else lf_bar_graph_v1
                graph = graph_class(
                    _data_set=y_axis,
                    _xaxis_name="BSSID",
                    _yaxis_name="Number of Changes",
                    _xaxis_categories=[""],
                    _xaxis_label=x_axis,
                    _graph_image_name=f"zoom_bssid_change_count_{device_name}",
                    _label=x_axis,
                    _xaxis_step=1,
                    _graph_title=f"Zoom Bandsteering: BSSID change count for device : {device_name}",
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
                        _obj_title=f"Band Steering Results for {device_name}",
                        _obj="No band steering events observed for the configured BSSID list.",
                    )
                    report.build_objective()
                    continue

                report.set_obj_html(
                    _obj_title=f"Band Steering Results for {device_name}", _obj=" "
                )
                report.build_objective()

                table_df = pd.DataFrame(
                    {
                        "TimeStamp": timestamp_list,
                        "BSSID": bssid_list,
                        "Channel": channel_list,
                        "From Coordinate": from_coordinate_list,
                        "To Coordinate": to_coordinate_list,
                    }
                )

                report.set_table_dataframe(table_df)
                report.build_table()

            if (
                hasattr(self, "robo_obj")
                and hasattr(self.robo_obj, "charging_timestamps")
                and len(self.robo_obj.charging_timestamps) != 0
            ):
                report.set_obj_html(_obj_title="Charging Timestamps", _obj="")
                report.build_objective()
                df = pd.DataFrame(
                    self.robo_obj.charging_timestamps,
                    columns=[
                        "charge_dock_arrival_timestamp",
                        "charging_completion_timestamp",
                    ],
                )
                df.insert(0, "S.No", range(1, len(df) + 1))
                report.set_table_dataframe(df)
                report.build_table()
            else:
                report.set_obj_html(
                    _obj_title="Charging Timestamps",
                    _obj="Robot did not go to charge during this test",
                )
                report.build_objective()
        except Exception as e:  # wraps the whole function; exc_info is what narrows the failure down
            logger.error(
                f"Failed to build the band-steering report section: {e}",
                exc_info=True,
            )

    def add_live_view_images_to_report(self):
        """Wait for the Floor 1 video and audio heatmaps, then add them."""
        live_view_dir = os.path.join(self.path, "live_view_images")

        video_img_name = f"zoom_video_{self.testname}_floor1.png"
        audio_img_name = f"zoom_audio_{self.testname}_floor1.png"

        video_path = os.path.join(live_view_dir, video_img_name)
        audio_path = os.path.join(live_view_dir, audio_img_name)

        timeout = 90  # seconds
        start_time = time.time()

        while not (os.path.exists(video_path) and os.path.exists(audio_path)):
            if time.time() - start_time > timeout:
                logger.error(f"Timeout: {video_img_name} not found within 60 seconds.")
                break
            time.sleep(1)

        if os.path.exists(video_path):
            logger.info(f"Found video heatmap image: {video_path}")
        else:
            logger.warning(f"Video heatmap image not found: {video_path}")

        if os.path.exists(audio_path):
            logger.info(f"Found audio heatmap image: {audio_path}")
        else:
            logger.warning(f"Audio heatmap image not found: {audio_path}")

        html_content = ""

        # embedded, so the HTML report shows them when opened over HTTP (file:// images are blocked there)
        for title, image_path in (("Video Heatmap", video_path), ("Audio Heatmap", audio_path)):
            if not os.path.exists(image_path):
                html_content += (f"<p><i>{title} is not available - the capture may have failed or the browser was "
                                 "closed before it was uploaded.</i></p>")
                continue
            with open(image_path, "rb") as image_file:
                image_base64 = base64.b64encode(image_file.read()).decode("ascii")
            html_content += (
                '<div style="page-break-before: always;"></div>'
                f'<h3 style="text-align:center;">{title}</h3>'
                f'<div style="text-align:center;"><img src="data:image/png;base64,{image_base64}" '
                'style="width:100%; height:auto;"></img></div>'
            )

        if html_content:
            self.report.set_custom_html(html_content)
            self.report.build_custom()
            self.report.set_custom_html("")

    def generate_report_from_api(self):
        """Build the report from the Zoom API QoS stats, or the dashboard CSV (with MOS) when downloaded."""
        device_data = self._get_report_device_data()
        if self.download_csv:
            csv_path = os.path.join(self.path, self.csv_file_name)
            if not os.path.exists(csv_path):
                logger.error(f"File not found: {csv_path}")
            else:
                try:
                    api_data, device_data = device_data, self.summarize_csv_audio_video(csv_path)
                    # the CSV often has only a max ("-/19 ms"); use the API average where it has no value
                    for name, api_stats in api_data.items():
                        stats = device_data.setdefault(name, {})
                        for key, value in api_stats.items():
                            if stats.get(key) is None:
                                stats[key] = value
                except Exception as e:
                    logger.error(f"Error while getting/reading: {self.csv_file_name}: {e}")

        def bandsteering_sections():
            if self.do_bs and self.bs_graph:
                self.add_bandsteering_report_section(report=self.report)

        try:
            self.build_report([("", device_data)], bandsteering_sections)
        finally:
            if getattr(self, "report_path_date_time", None):
                for client in self.real_sta_hostname:
                    self.move_files(os.path.join(self.path, f"{client}.csv"), self.report_path_date_time)
                if self.download_csv:
                    self.move_files(os.path.join(self.path, self.csv_file_name), self.report_path_date_time)
                for suffix in ("_qos.json", "_raw_qos.json"):
                    self.move_files(
                        os.path.join(self.path, "zoom_api_responses", f"{self.remote_login_url}{suffix}"),
                        self.report_path_date_time,
                    )
                self.move_files(
                    os.path.join(self.path, "endpoint_status_changes.csv"), self.report_path_date_time
                )

    def generate_report_from_data(self):
        """Build the report for robot per-point runs: one results section per coordinate (and angle)."""
        locations = []
        for coord in self.coordinates_list or ["0,0,0"]:
            angles = self.angles_list if (self.rotations_enabled and self.angles_list) else [self.current_angle]
            for angle in angles:
                label = (f"Coordinate {coord}, Rotation {angle}" if self.rotations_enabled
                         else f"Coordinate {coord}")
                found_files = glob.glob(
                    os.path.join(self.path, "zoom_api_responses", f"*_{coord}_{angle}_qos.json"))
                device_data = {}
                if not found_files:
                    logger.warning(f"No data found for {coord}/{angle}")
                else:
                    try:
                        with open(found_files[0], "r") as f:
                            device_data = self._get_report_device_data(json.load(f))
                    except Exception as e:
                        logger.error(f"Error reading {found_files[0]}: {e}")
                locations.append((label, device_data))

        try:
            self.build_report(
                locations, self.add_live_view_images_to_report if self.do_webui else None)
        finally:
            if getattr(self, "report_path_date_time", None):
                self._move_report_files(self.report_path_date_time)

    def _move_report_files(self, report_path_date_time):
        """Move CSVs and robo JSONs into the report folder."""
        if self.per_point_robo:
            for coord in self.coordinates_list:
                if self.rotations_enabled:
                    for angle in self.angles_list:
                        for client in self.real_sta_hostname:
                            csv_path = os.path.join(
                                self.path,
                                f"{client}_{coord}_{angle}.csv",
                            )
                            if os.path.exists(csv_path):
                                self.move_files(csv_path, report_path_date_time)
                else:
                    for client in self.real_sta_hostname:
                        csv_path = os.path.join(self.path, f"{client}_{coord}.csv")
                        if os.path.exists(csv_path):
                            self.move_files(csv_path, report_path_date_time)

        if self.per_point_robo:
            pattern = os.path.join(self.path, "zoom_api_responses", "*_qos.json")
            for f in glob.glob(pattern):
                self.move_files(f, report_path_date_time)

        self.move_files(
            os.path.join(self.path, "endpoint_status_changes.csv"), report_path_date_time
        )

    def stop_webui(self):
        """Mark the test Completed in running_status.json."""
        try:
            json_path = os.path.join(self.path, "running_status.json")

            data = {}
            if os.path.exists(json_path):
                with open(json_path, "r") as f:
                    try:
                        data = json.load(f)
                    except json.JSONDecodeError as e:  # warn loudly: the keys already in this file are about to vanish
                        logger.warning(
                            f"{json_path} is not valid JSON ({e}); its existing "
                            "contents are being discarded and the file rewritten."
                        )
                        data = {}

            data["status"] = "Completed"

            with open(json_path, "w") as f:
                json.dump(data, f, indent=4)

            logger.info(f"Updated running_status.json at {json_path}")

        except Exception as e:
            logger.error(f"Error updating running_status.json: {e}")

    def run_robo_test(self):
        if self.continuous_robo:
            return self.run()
        logger.info(
            f"Robo test coordinates to be visited ({len(self.coordinates_list)} total): {self.coordinates_list}"
        )
        for coordinate in self.coordinates_list:
            self.robo_obj.wait_for_battery()
            matched, aborted = self.robo_obj.move_to_coordinate(coord=coordinate)
            if matched:
                self.current_cord = coordinate
                self.successful_coords.append(coordinate)
            else:
                self.failed_coords.append(coordinate)
            if aborted:
                logger.error(
                    f"Failed to reach coordinate {coordinate} — skipping it and trying the next coordinate."
                )
                continue
            if self.rotations_enabled:
                for angle in self.angles_list:
                    self.robo_obj.wait_for_battery()
                    rotated = self.robo_obj.rotate_angle(angle_degree=angle)
                    if not rotated:  # per-angle skip, same shape as an unreachable coordinate
                        logger.error(
                            f"Failed to rotate to angle {angle} at coordinate "
                            f"{coordinate} — skipping this angle and trying the next one."
                        )
                        self.failed_angles.setdefault(coordinate, []).append(angle)
                        continue
                    self.current_angle = angle
                    if not self.run():
                        logger.error(
                            "Stopping robo test early — host device issue detected on the first coordinate."
                        )
                        return
                    self.participants_joined = 0
                    self.joined_device_names = set()
                    self.left_device_names = set()
                    self.login_failed_reason = None

            else:
                if not self.run():
                    logger.error(
                        "Stopping robo test early — host device issue detected on the first coordinate."
                    )
                    return
                self.participants_joined = 0
                self.joined_device_names = set()
                self.left_device_names = set()
                self.login_failed_reason = None


def main():
    zoom_automation = None  # bound up front so the finally block below can always test it

    try:
        parser = argparse.ArgumentParser(
            prog=__file__,
            formatter_class=argparse.RawTextHelpFormatter,
            description=textwrap.dedent("""
                Zoom Automation Script
                PURPOSE: lf_interop_zoom.py provides the available devices and allows the user to start Zoom call conference meeting for the user-specified duration

                EXAMPLE-1:
                Command Line Interface to run Zoom with specified duration:
                python3 lf_interop_zoom.py --duration 1  --lanforge_ip "192.168.214.219" --signin_email "demo@gmail.com" --signin_passwd "Demo@123"
                --participants 3 --audio --video --upstream_port 192.168.214.123 --api_stats_collection --env_file .env

                EXAMPLE-2:
                Command Line Interface to run Zoom on multiple devices:
                python3 lf_interop_zoom.py --duration 1  --lanforge_ip "192.168.214.219" --signin_email "demo@gmail.com" --signin_passwd "Demo@123"
                --participants 3 --audio --video --api_stats_collection --env_file .env --resources 1.400,1.375 --zoom_host 1.95 --upstream_port 192.168.214.123

                Example-3:
                Command Line Interface to run Zoom on multiple devices with Device Configuration
                python3 lf_interop_zoom.py --duration 1 --lanforge_ip "192.168.204.74" --signin_email "Demo@gmail.com" --signin_passwd "Demo@10203000"
                --participants 2 --audio --video --upstream_port 1.1.eth1 --zoom_host 1.95 --resources 1.400,1.360 --ssid NETGEAR_2G_wpa2 --passwd Password@123 --encryp wpa2 --config

                Example-4:
                Command Line Interface to run Zoom on multiple devices with Groups and Profiles
                python3 lf_interop_zoom.py --duration 1  --lanforge_ip "192.168.204.74" --signin_email "Demo@gmail.com" --signin_passwd "Demo@10203000" --participants 2 --audio --video
                --wait_time 30  --group_name group1,group2 --profile_name netgear5g,netgear2g --file_name grplaptops.csv --zoom_host 1.95 --upstream_port 1.1.eth1

                Example-5:
                Command Line Interface to run Zoom test with robo feature
                python3 lf_interop_zoom.py --duration 1  --lanforge_ip "192.168.214.219" --signin_email "demo@gmail.com" --signin_passwd "Demo@123"
                --participants 3 --audio --video --upstream_port 192.168.214.123 --robo_ip 192.168.200.131 --coordinates 1,2 --rotations 30,40 --do_robo
                --api_stats_collection --env_file .env --download_csv

                Example-6:
                Command Line Interface to get Mos Score in the report:
                python3 lf_interop_zoom.py --duration 1  --lanforge_ip "192.168.214.219" --signin_email "demo@gmail.com" --signin_passwd "Demo@123" --participants 3 --audio --video
                --resources 1.400,1.375 --zoom_host 1.95 --upstream_port 1.1.eth1 --api_stats_collection --env_file .env --download_csv

                Example-7:
                Command Line Interface to run Zoom test with robo feature and BS:
                python3 lf_interop_zoom.py --lanforge_ip "10.17.1.208" --signin_email "demo@gmail.com" --signin_passwd "demo123"
                --participants 2 --audio --video --upstream_port 10.17.1.68 --robo_ip 127.0.0.1:6000 --coordinates 1,2 --cycles 2 --do_bs --api_stats_collection
                --env_file .env --bssids 00:11:22:33:44:55,66:77:88:99:AA:BB
            """),
        )
        parser.add_argument(
            "--duration",
            type=int,
            help="Duration of the Zoom meeting in minutes",
        )
        parser.add_argument(
            "--lanforge_ip", type=str, required=True, help="LANforge IP address"
        )
        parser.add_argument(
            "--signin_email", type=str, required=True, help="Sign-in email"
        )
        parser.add_argument(
            "--signin_passwd", type=str, required=True, help="Sign-in password"
        )
        parser.add_argument(
            "--participants", type=int, required=False,
            help="No longer used: the test starts once every selected device has joined "
                 "the meeting. Still accepted so that existing commands keep working.",
        )
        parser.add_argument("--audio", action="store_true")
        parser.add_argument("--video", action="store_true")
        parser.add_argument(
            "--wait_time",
            type=int,
            default=30,
            help="Time set to wait for the CSV files",
        )
        parser.add_argument("--log_level", help="Level of the logs to be dispalyed")
        parser.add_argument(
            "--lf_logger_config_json",
            help="Accepted for backwards compatibility but ignored; this test "
            "logs to stdout and to lf_interop_zoom.log next to the script",
        )
        parser.add_argument("--resources", help="resources participated in the test")
        parser.add_argument(
            "--do_webUI",
            action="store_true",
            help="useful to specify whether we are running through webui or cli",
        )
        parser.add_argument(
            "--report_dir", help="report directory while running test through web ui"
        )
        parser.add_argument(
            "--testname", help="report directory while running test through web ui"
        )
        parser.add_argument("--zoom_host", help="Host of the test")

        # Arguments Related to Device Configurations
        parser.add_argument("--file_name", help="File name for DeviceConfig")

        parser.add_argument("--group_name", type=str, help="specify the group name")
        parser.add_argument("--profile_name", type=str, help="specify the profile name")

        parser.add_argument(
            "--ssid",
            default=None,
            help="specify ssid on which the test will be running",
        )
        parser.add_argument(
            "--passwd",
            default=None,
            help="specify encryption password  on which the test will " "be running",
        )
        parser.add_argument(
            "--encryp",
            default=None,
            help="specify the encryption type  on which the test will be "
            "running eg :open|psk|psk2|sae|psk2jsae",
        )

        parser.add_argument(
            "--eap_method",
            type=str,
            default="DEFAULT",
            help="Specify the EAP method for authentication.",
        )
        parser.add_argument(
            "--eap_identity",
            type=str,
            default="DEFAULT",
            help="Specify the EAP identity for authentication.",
        )
        parser.add_argument(
            "--ieee8021x", action="store_true", help="Enables IEEE 802.1x support."
        )
        parser.add_argument(
            "--ieee80211u",
            action="store_true",
            help="Enables IEEE 802.11u (Hotspot 2.0) support.",
        )
        parser.add_argument(
            "--ieee80211w",
            type=int,
            default=1,
            help="Enables IEEE 802.11w (Management Frame Protection) support.",
        )
        parser.add_argument(
            "--enable_pkc", action="store_true", help="Enables pkc support."
        )
        parser.add_argument(
            "--bss_transition",
            action="store_true",
            help="Enables BSS transition support.",
        )
        parser.add_argument(
            "--power_save", action="store_true", help="Enables power-saving features."
        )
        parser.add_argument(
            "--disable_ofdma", action="store_true", help="Disables OFDMA support."
        )
        parser.add_argument(
            "--roam_ft_ds",
            action="store_true",
            help="Enables fast BSS transition (FT) support",
        )
        parser.add_argument(
            "--key_management",
            type=str,
            default="DEFAULT",
            help="Specify the key management method (e.g., WPA-PSK, WPA-EAP)",
        )
        parser.add_argument(
            "--pairwise", type=str, default="NA", help="Specify the pairwise cipher"
        )
        parser.add_argument(
            "--private_key",
            type=str,
            default="NA",
            help="Specify EAP private key certificate file.",
        )
        parser.add_argument(
            "--ca_cert",
            type=str,
            default="NA",
            help="Specify the CA certificate file name",
        )
        parser.add_argument(
            "--client_cert",
            type=str,
            default="NA",
            help="Specify the client certificate file name",
        )
        parser.add_argument(
            "--pk_passwd",
            type=str,
            default="NA",
            help="Specify the password for the private key",
        )
        parser.add_argument(
            "--pac_file", type=str, default="NA", help="Specify the pac file name"
        )
        parser.add_argument(
            "--upstream_port",
            type=str,
            default="NA",
            help="Specify the upstream port",
            required=True,
        )
        parser.add_argument(
            "--help_summary", help="Show summary of what this script does", default=None
        )
        parser.add_argument(
            "--expected_passfail_value",
            help="Specify the expected urlcount value for pass/fail",
        )
        parser.add_argument(
            "--device_csv_name",
            type=str,
            help="Specify the device csv name for pass/fail",
            default=None,
        )
        parser.add_argument(
            "--config",
            action="store_true",
            help="specify this flag whether to config devices or not",
        )

        # argument related to api stats collection
        parser.add_argument(
            "--api_stats_collection",
            action="store_true",
            help="Specify if using business account to get the stats using api",
        )
        parser.add_argument("--account_id", help="Zoom Account ID")
        parser.add_argument("--client_id", help="Zoom Client ID")
        parser.add_argument("--client_secret", help="Zoom Client Secret")
        parser.add_argument(
            "--env_file", default=".env", help="Path to .env file for credentials"
        )
        parser.add_argument(
            "--wifi_analysis", action="store_true",
            help="Monitor client Wi-Fi connection events during the call and add them to the report",
        )
        parser.add_argument(
            "--enable_bg_ping", action="store_true",
            help="Ping from every client during the call and add the results to the report",
        )
        parser.add_argument(
            "--bg_ping_target", default=None,
            help="Background ping target (IP or LANforge port); defaults to --upstream_port",
        )
        parser.add_argument(
            "--bg_ping_interval", type=float, default=1,
            help="Background ping interval in seconds (default 1)",
        )
        parser.add_argument("--dut_model", default="", help="DUT model shown in the report only")
        parser.add_argument("--dut_firmware", default="", help="DUT firmware shown in the report only")
        parser.add_argument(
            "--download_csv",
            action="store_true",
            help="Specify if wanted to collect csv from dashboard. Only works with business account",
        )

        # arguments related to the paths of the zoom automation scripts on real client stations
        parser.add_argument(
            "--window_dir",
            type=str,
            default=WINDOWS_ZOOM_DIR,
            help="Directory on Windows real client stations where zoom.bat is deployed",
        )
        parser.add_argument(
            "--linux_dir",
            type=str,
            default=LINUX_ZOOM_DIR,
            help="Directory on Linux real client stations where ctzoom.bash is deployed",
        )
        parser.add_argument(
            "--mac_dir",
            type=str,
            default=MACOS_ZOOM_DIR,
            help="Directory on macOS real client stations where ctzoom.bash is deployed",
        )

        # Arguments related to robo feature
        robo_group = parser.add_argument_group(
            "Robo Arguments", "Arguments related to robot movement and coordinates"
        )
        robo_group.add_argument("--robo_ip", type=str, help="Specify the robo ip")
        robo_group.add_argument(
            "--coordinates",
            help="Comma-separated list of coordinate point names (e.g. 1,2,3), each mapping to x and y values",
        )
        robo_group.add_argument(
            "--rotations",
            help="Comma-separated list of rotation angles (in degrees) to apply at respective points",
        )
        robo_group.add_argument(
            "--do_robo",
            help="Specify this flag to perform the test with robo",
            action="store_true",
        )

        robo_group.add_argument(
            "--measurement_mode",
            choices=["per_point", "continuous"],
            default="per_point",
            help="Robot Zoom mode: a timed call at each point, or one call throughout the route",
        )

        # Arguments related to band steering
        bandsteering_group = parser.add_argument_group(
            "Band Steering Arguments", "Arguments related to band steering tests"
        )
        bandsteering_group.add_argument(
            "--bssids",
            type=str,
            help="Comma-separated list of BSSIDs for bandsteering test",
        )
        bandsteering_group.add_argument(
            "--do_bs",
            help="Specify this flag to perform the test with robo for band steering",
            action="store_true",
        )
        bandsteering_group.add_argument(
            "--bs_graph",
            help="Include bandsteering graphs and tables in the report for --do_bs tests (hidden by default)",
            action="store_true",
        )

        # Arguments related to roaming
        roaming_group = parser.add_argument_group(
            "Roaming Arguments",
            "Arguments related to roaming, sniffing, and cycle configuration",
        )
        roaming_group.add_argument(
            "--do_roam",
            help="Specify this flag to perform the test with robo for Roaming",
            action="store_true",
        )
        roaming_group.add_argument(
            "--cycles", type=int, default=1, help="Number of cycles to run the test"
        )
        roaming_group.add_argument(
            "--wait_at_point",
            type=int,
            help="Robot wait duration in seconds before sniffing starts and stops",
            default=30,
        )
        roaming_group.add_argument(
            "--res_lf_ip", help="Resource manager IP address", default="10.17.1.208"
        )
        roaming_group.add_argument(
            "--sniff_radio_2g", help="Sniffer Radio", default="1.2.wiphy0"
        )
        roaming_group.add_argument(
            "--sniff_radio_5g", help="Sniffer Radio", default="1.2.wiphy1"
        )
        roaming_group.add_argument(
            "--sniff_radio_6g", help="Sniffer Radio", default="1.2.wiphy2"
        )
        roaming_group.add_argument(
            "--sniff_channel_2g", help="Channel", type=str, default="11"
        )
        roaming_group.add_argument(
            "--sniff_channel_5g", help="Channel", type=str, default="44"
        )
        roaming_group.add_argument(
            "--sniff_channel_6g", help="Channel", type=str, default="239"
        )
        roaming_group.add_argument(
            "--ap_coordinates",
            help="Comma-separated list of AP coordinates for start/stop sniffing",
            default="",
        )

        args = parser.parse_args()

        if args.log_level:
            logging.getLogger().setLevel(args.log_level.upper())

        logger.info("=" * 70)
        logger.info("Zoom test run starting — log file: %s", LOG_FILE)
        logger.info("Command: %s", " ".join(sys.argv))
        logger.info("=" * 70)

        if (
            args.expected_passfail_value is not None
            and args.device_csv_name is not None
        ):
            logger.error("Specify either expected_passfail_value or device_csv_name")
            exit(1)

        if args.group_name is not None:
            args.group_name = args.group_name.strip()
            selected_groups = args.group_name.split(",")
        else:
            selected_groups = []

        if args.profile_name is not None:
            args.profile_name = args.profile_name.strip()
            selected_profiles = args.profile_name.split(",")
        else:
            selected_profiles = []

        if len(selected_groups) != len(selected_profiles):
            logger.error("Number of groups should match number of profiles")
            exit(0)
        elif (
            args.group_name is not None
            and args.profile_name is not None
            and args.file_name is not None
            and args.resources is not None
        ):
            logger.error("Either group name or device list should be entered not both")
            exit(0)
        elif args.ssid is not None and args.profile_name is not None:
            logger.error("Either ssid or profile name should be given")
            exit(0)
        elif args.file_name is not None and (
            args.group_name is None or args.profile_name is None
        ):
            logger.error("Please enter the correct set of arguments")
            exit(0)
        elif args.config and (
            (
                args.ssid is None
                or args.encryp is None
                or (args.passwd is None and args.encryp.lower() != "open")
            )
        ):
            logger.error(
                "Please provide ssid password and security for configuration of devices"
            )
            exit(0)

        account_id = client_id = client_secret = None  # resolved first: no point reaching LANforge without them
        if args.do_webUI:
            args.api_stats_collection = True
        if args.api_stats_collection:
            if args.env_file:
                if not os.path.exists(args.env_file):
                    logger.error(f".env file '{args.env_file}' not found")
                    sys.exit(1)
                load_dotenv(args.env_file)
                logger.info(f"Loaded environment variables from {args.env_file}")

            account_id = args.account_id or os.environ.get("ACCOUNT_ID")
            client_id = args.client_id or os.environ.get("CLIENT_ID")
            client_secret = args.client_secret or os.environ.get("CLIENT_SECRET")

            if not all([account_id, client_id, client_secret]):
                logger.error(
                    "Missing Zoom credentials: pass --account_id/--client_id/"
                    "--client_secret or set ACCOUNT_ID/CLIENT_ID/CLIENT_SECRET"
                )
                sys.exit(1)

        rotations_enabled = False
        bssids = []
        if args.do_robo or args.do_bs or args.do_roam:
            args.coordinates = args.coordinates.split(",") if args.coordinates else []
            args.rotations = (
                [float(angle) for angle in args.rotations.split(",")]
                if args.rotations
                else []
            )
            if args.rotations:
                rotations_enabled = True

            if args.bssids:
                bssids = args.bssids.split(",") if args.bssids else []

        zoom_automation = ZoomAutomation(
            audio=args.audio,
            video=args.video,
            lanforge_ip=args.lanforge_ip,
            wait_time=args.wait_time,
            testname=args.testname,
            upstream_port=args.upstream_port,
            config=args.config,
            selected_groups=selected_groups,
            selected_profiles=selected_profiles,
            robo_ip=args.robo_ip,
            coordinates_list=args.coordinates,
            angles_list=args.rotations,
            do_robo=args.do_robo,
            rotations_enabled=rotations_enabled,
            signin_email=args.signin_email,
            signin_passwd=args.signin_passwd,
            duration=args.duration,
            participants_req=args.participants,
            env_file=args.env_file,
            do_bs=args.do_bs,
            bs_graph=args.bs_graph,
            measurement_mode=args.measurement_mode,
            api_stats_collection=args.api_stats_collection,
            do_webui=args.do_webUI,
            cycles=args.cycles,
            bssids=bssids,
            do_roam=args.do_roam,
            window_dir=args.window_dir,
            linux_dir=args.linux_dir,
            mac_dir=args.mac_dir,
            wifi_analysis=args.wifi_analysis,
            enable_bg_ping=args.enable_bg_ping,
            bg_ping_target=args.bg_ping_target,
            bg_ping_interval=args.bg_ping_interval,
            dut_model=args.dut_model,
            dut_firmware=args.dut_firmware,
        )
        zoom_automation.account_id = account_id  # None unless this is an --api_stats_collection run
        zoom_automation.client_id = client_id
        zoom_automation.client_secret = client_secret

        if args.download_csv:
            zoom_automation.download_csv = True
        args.upstream_port = zoom_automation.change_port_to_ip(args.upstream_port)
        zoom_automation.upstream_port = args.upstream_port
        realdevice = RealDevice(
            manager_ip=args.lanforge_ip,
            server_ip="192.168.1.61",
            ssid_2g="Test Configured",
            passwd_2g="",
            encryption_2g="",
            ssid_5g="Test Configured",
            passwd_5g="",
            encryption_5g="",
            ssid_6g="Test Configured",
            passwd_6g="",
            encryption_6g="",
            selected_bands=["5G"],
        )
        laptops = realdevice.get_devices()

        if args.file_name:
            new_filename = args.file_name.removesuffix(".csv")
        else:
            new_filename = args.file_name
        config_obj = DeviceConfig.DeviceConfig(
            lanforge_ip=args.lanforge_ip, file_name=new_filename
        )

        if not args.expected_passfail_value and args.device_csv_name is None:
            config_obj.device_csv_file(csv_name="device.csv")
        if (
            args.group_name is not None
            and args.file_name is not None
            and args.profile_name is not None
        ):
            selected_groups = args.group_name.split(",")
            selected_profiles = args.profile_name.split(",")
            config_devices = {}
            for i in range(len(selected_groups)):
                config_devices[selected_groups[i]] = selected_profiles[i]

            config_obj.initiate_group()
            asyncio.run(config_obj.connectivity(config_devices))

            adbresponse = config_obj.adb_obj.get_devices()
            resource_manager = config_obj.laptop_obj.get_devices()
            all_res = {}
            df1 = config_obj.display_groups(config_obj.groups)
            groups_list = df1.to_dict(orient="list")
            group_devices = {}

            for adb in adbresponse:
                group_devices[adb["serial"]] = adb["eid"]
            for res in resource_manager:
                all_res[res["hostname"]] = res["shelf"] + "." + res["resource"]
            eid_list = []
            for grp_name in groups_list.keys():
                for g_name in selected_groups:
                    if grp_name == g_name:
                        for j in groups_list[grp_name]:
                            if j in group_devices.keys():
                                eid_list.append(group_devices[j])
                            elif j in all_res.keys():
                                eid_list.append(all_res[j])
                            else:
                                continue
                            zoom_automation.group_resources.setdefault(grp_name, []).append(eid_list[-1])
            if args.zoom_host in eid_list:
                eid_list.remove(args.zoom_host)
                eid_list.insert(0, args.zoom_host)

            args.resources = ",".join(id for id in eid_list)
        else:
            config_dict = {
                "ssid": args.ssid,
                "passwd": args.passwd,
                "enc": args.encryp,
                "eap_method": args.eap_method,
                "eap_identity": args.eap_identity,
                "ieee80211": args.ieee8021x,
                "ieee80211u": args.ieee80211u,
                "ieee80211w": args.ieee80211w,
                "enable_pkc": args.enable_pkc,
                "bss_transition": args.bss_transition,
                "power_save": args.power_save,
                "disable_ofdma": args.disable_ofdma,
                "roam_ft_ds": args.roam_ft_ds,
                "key_management": args.key_management,
                "pairwise": args.pairwise,
                "private_key": args.private_key,
                "ca_cert": args.ca_cert,
                "client_cert": args.client_cert,
                "pk_passwd": args.pk_passwd,
                "pac_file": args.pac_file,
                "server_ip": args.upstream_port,
            }
            if args.resources:
                all_devices = config_obj.get_all_devices()
                if (
                    args.group_name is None
                    and args.file_name is None
                    and args.profile_name is None
                ):
                    dev_list = args.resources.split(",")
                    if not args.do_webUI:
                        args.zoom_host = args.zoom_host.strip()
                        if args.zoom_host in dev_list:
                            dev_list.remove(args.zoom_host)
                        dev_list.insert(0, args.zoom_host)
                    if args.config:
                        asyncio.run(
                            config_obj.connectivity(
                                device_list=dev_list, wifi_config=config_dict
                            )
                        )
                    args.resources = ",".join(id for id in dev_list)
            else:
                if args.config:
                    all_devices = config_obj.get_all_devices()
                    device_list = []
                    for device in all_devices:
                        if device["type"] != "laptop":
                            device_list.append(
                                device["shelf"]
                                + "."
                                + device["resource"]
                                + " "
                                + device["serial"]
                            )
                        elif device["type"] == "laptop":
                            device_list.append(
                                device["shelf"]
                                + "."
                                + device["resource"]
                                + " "
                                + device["hostname"]
                            )
                    logger.info("Available Devices For Testing")
                    for device in device_list:
                        logger.info(device)
                    zm_host = input("Enter Host Resource for the Test : ")
                    zm_host = zm_host.strip()
                    args.resources = input("Enter client Resources to run the test :")
                    args.resources = zm_host + "," + args.resources
                    dev1_list = args.resources.split(",")
                    asyncio.run(
                        config_obj.connectivity(
                            device_list=dev1_list, wifi_config=config_dict
                        )
                    )

        result_list = []
        if not args.do_webUI:
            if args.resources:
                resources = args.resources.split(",")
                resources = [r for r in resources if len(r.split(".")) > 1]
                # resources = sorted(resources, key=lambda x: int(x.split('.')[1]))
                get_data = zoom_automation.select_real_devices(
                    real_device_obj=realdevice, real_sta_list=resources
                )
                for item in get_data:
                    item = item.strip()
                    matching_laps = [lap for lap in laptops if lap.startswith(item)]
                    result_list.extend(matching_laps)
                if not result_list:
                    logger.info("Resources donot exist hence Terminating the test.")
                    return
                if len(result_list) != len(get_data):
                    logger.info("Few Resources donot exist")
            else:
                resources = zoom_automation.select_real_devices(
                    real_device_obj=realdevice
                )
        else:
            if args.do_webUI:
                zoom_automation.path = args.report_dir
            resources = args.resources.split(",")
            extracted_parts = [res.split(".")[:2] for res in resources]
            formatted_parts = [".".join(parts) for parts in extracted_parts]

            zoom_automation.select_real_devices(
                real_device_obj=realdevice, real_sta_list=formatted_parts
            )
            if args.do_webUI:

                if len(zoom_automation.real_sta_hostname) == 0:
                    logger.info("No device is available to run the test")
                    obj = {
                        "status": "Stopped",
                        "configuration_status": "configured",
                    }
                    zoom_automation.updating_webui_runningjson(obj)
                    return
                else:
                    obj = {
                        "configured_devices": zoom_automation.real_sta_hostname,
                        "configuration_status": "configured",
                        "no_of_devices": f" Total({len(zoom_automation.real_sta_os_type)}) : W({zoom_automation.windows}),L({zoom_automation.linux}),M({zoom_automation.mac})",
                        "device_list": zoom_automation.hostname_os_combination,
                    }
                    zoom_automation.updating_webui_runningjson(obj)

        if not zoom_automation.check_tab_exists():
            logger.error("Generic Tab is not available.\nAborting the test.")
            exit(0)

        zoom_automation.handle_flask_server()
        zoom_automation.get_resource_data()
        zoom_automation.get_ports_data()
        zoom_automation.get_interop_data()

        if args.do_robo:
            zoom_automation.run_robo_test()
        else:
            zoom_automation.run()
        zoom_automation.data_store.clear()
        if not args.api_stats_collection:
            zoom_automation.generate_report()
        logger.info("Test Completed Sucessfully")
    except Exception as e:
        logger.error(f"AN ERROR OCCURED WHILE RUNNING TEST {e}")
        traceback.print_exc()
    finally:  # covers --help; an if not a return, which would swallow SystemExit
        if zoom_automation is not None:
            zoom_automation.stop_signal = True
            logger.info("Waiting for Browser Cleanup in Laptops")
            time.sleep(10)

            if zoom_automation.do_webui:
                zoom_automation.stop_webui()

            if zoom_automation.per_point_robo and args.api_stats_collection:
                zoom_automation.generate_report_from_data()
            elif args.api_stats_collection:
                zoom_automation.generate_report_from_api()
            time.sleep(5)
            zoom_automation.cleanup_generic_endpoints()
            zoom_automation.stop_connectivity_monitoring()  # no-op once the report has stopped them
            if zoom_automation.background_ping:
                zoom_automation.background_ping.cleanup()
            # zoom_automation.move_ping_logs()
            zoom_automation.move_log_folder()
            logger.info("Done.")
            zoom_automation.move_run_log_to_report()  # last: everything above is now in the log that travels with the report


if __name__ == "__main__":
    main()
