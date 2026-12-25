#!/usr/bin/env python3
# flake8: noqa: E501
# long lines in this are ignored
"""
NAME: test_l3.py

PURPOSE: The Layer 3 Traffic Generation Test is designed to test the performance of the Access Point by running layer-3
         Cross-Connect Traffic.  Layer-3 Cross-Connects represent a stream of data flowing through the system under test.
         A Cross-Connect (CX) is composed of two Endpoints, each of which is associated with a particular Port (physical or virtual interface).

         The test will create stations, create cx traffic between upstream port and stations,  run traffic. Verify
         the traffic is being transmitted and received

         * Supports creating user-specified amount stations on multiple radios
         * Supports configuring upload and download requested rates and PDU sizes.
         * Supports generating connections with different ToS values.
         * Supports generating KPI data
         * Supports generating tcp and/or UDP traffic types.
         * Supports iterating over different PDU sizes
         * Supports iterating over different requested tx rates (configurable as total or per-connection value)
         * Supports iterating over attenuation values.
         * Supports testing connection between two ethernet connection - L3 dataplane

         Generic command layout:
         -----------------------
         ./test_l3.py --mgr <ip_address> --test_duration <duration> --endp_type <traffic types> --upstream_port <port>
         --radio "radio==<radio> stations==<number stations> ssid==<ssid> ssid_pw==<ssid password>
         security==<security type: wpa2, open, wpa3>" --debug

EXAMPLE:

#########################################
# Examples
#########################################
Example running traffic with two radios
1. Test duration 30 minutes
2. Traffic IPv4 TCP, UDP
3. Upstream-port eth2
4. Radio #0 wiphy0 has 1 station, ssid = ssid_2g, ssid password = ssid_pw_2g  security = wpa2
5. Radio #1 wiphy1 has 2 stations, ssid = ssid_5g, ssid password = BLANK security = open
6. Create connections with TOS of BK and VI

         # The script now supports multiple radios, each specified with an individual --radio switch.

        # Interopt example Creating stations
            Interopt testing creating stations
            ./test_l3.py --lfmgr 192.168.50.104
             --test_duration 60s
            --polling_interval 5s
            --upstream_port 1.1.eth2
            --radio radio==wiphy1,stations==2,ssid==axe11000_5g,ssid_pw==lf_axe11000_5g,security==wpa2,wifi_mode==0,wifi_settings==wifi_settings,enable_flags==ht160_enable&&wpa2_enable
            --endp_type lf_udp,lf_tcp,mc_udp
            --rates_are_totals
            --side_a_min_bps=2000000
            --side_b_min_bps=3000000
            --test_rig CT-ID-004
            --test_tag test_l3
            --dut_model_num AXE11000
            --dut_sw_version 3.0.0.4.386_44266
            --dut_hw_version 1.0
            --dut_serial_num 123456
            --tos BX,BE,VI,VO
            --log_level info
            --no_cleanup
            --cleanup_cx


        # Interopt using existing stations
            Interopt testing creating stations
            ./test_l3.py --lfmgr 192.168.91.50
             --test_duration 60s
            --polling_interval 5s
            --upstream_port 1.50.eth2
            --endp_type lf_udp,lf_tcp,mc_udp
            --rates_are_totals
            --side_a_min_bps=2000000
            --side_b_min_bps=3000000
            --test_rig CT-ID-004
            --test_tag test_l3
            --dut_model_num AXE11000
            --dut_sw_version 3.0.0.4.386_44266
            --dut_hw_version 1.0
            --dut_serial_num 123456
            --tos BX,BE,VI,VO
            --use_existing_station_list
            --existing_station_list 1.83.en1,1.84.en1
            --log_level info
            --no_cleanup
            --cleanup_cx

           * UDP and TCP bi-directional test, no use of controller.
             ./test_l3.py --mgr 192.168.200.83 --endp_type 'lf_udp,lf_tcp' --upstream_port 1.1.eth1
             --radio "radio==1.1.wiphy0 stations==5 ssid==Netgear2g ssid_pw==lanforge security==wpa2"
             --radio "radio==1.1.wiphy1 stations==1 ssid==Netgear5g ssid_pw==lanforge security==wpa2"
             --test_duration 60s

           * Port resets, chooses random value between min and max
             ./test_l3.py --lfmgr 192.168.200.83 --test_duration 90s --polling_interval 10s --upstream_port eth1
             --radio 'radio==wiphy0,stations==4,ssid==Netgear2g,ssid_pw==lanforge,security==wpa2,reset_port_enable==TRUE,
             reset_port_time_min==10s,reset_port_time_max==20s' --endp_type lf_udp --rates_are_totals --side_a_min_bps=20000
             --side_b_min_bps=300000000

         # Command: (remove carriage returns)
             ./test_l3.py --lfmgr 192.168.200.83 --test_duration 30s --endp_type "lf_tcp,lf_udp" --tos "BK VI" --upstream_port 1.1.eth1
             --radio "radio==1.1.wiphy0 stations==1 ssid==Netgear2g ssid_pw==lanforge security==wpa2"

         # Have the stations continue to run after the completion of the script
             ./test_l3.py --lfmgr 192.168.200.83 --endp_type 'lf_udp,lf_tcp' --tos BK --upstream_port 1.1.eth1
             --radio 'radio==wiphy0 stations==2 ssid==Netgear2g ssid_pw==lanforge security==wpa2' --test_duration 30s
             --polling_interval 5s --side_a_min_bps 256000 --side_b_min_bps 102400000 --no_stop_traffic

         #  Have script use existing stations from previous run where traffic was not stopped and also create new stations and leave traffic running [ NOT WORKING AS EXPECTED ]
             ./test_l3.py --lfmgr 192.168.200.83 --endp_type 'lf_udp,lf_tcp' --tos BK --upstream_port 1.1.eth1
             --radio 'radio==wiphy0 stations==2 ssid==Netgear2g ssid_pw==lanforge security==wpa2' --sta_start_offset 1000
             --test_duration 30s --polling_interval 5s --side_a_min_bps 256000 --side_b_min_bps 102400000 --use_existing_station_list
             --existing_station_list '1.1.sta0000,1.1.sta0001,1.1.sta0002' --no_stop_traffic

         # Have script use wifi_settings enable flages  ::  wifi_settings==wifi_settings,enable_flags==(ht160_enable&&wpa2_enable&&80211u_enable&&create_admin_down)
             ./test_l3.py --lfmgr 192.168.200.83 --test_duration 20s --polling_interval 5s --upstream_port 1.1.eth1
             --radio 'radio==1.1.wiphy0,stations==1,ssid==Netgear2g,ssid_pw==lanforge,security==wpa2,\
wifi_mode==0,wifi_settings==wifi_settings,enable_flags==(ht160_enable&&wpa2_enable&&80211u_enable&&create_admin_down)'
             --radio 'radio==1.1.wiphy1,stations==1,ssid==Netgear5g,ssid_pw==lanforge,security==wpa2,\
wifi_mode==0,wifi_settings==wifi_settings,enable_flags==(ht160_enable&&wpa2_enable&&80211u_enable&&create_admin_down)'
             --radio 'radio==1.1.wiphy2,stations==1,ssid==Netgear2g,ssid_pw==lanforge,security==wpa2,\
wifi_mode==0,wifi_settings==wifi_settings,enable_flags==(ht160_enable&&wpa2_enable&&80211u_enable&&create_admin_down)'
             --endp_type lf_udp --rates_are_totals --side_a_min_bps=20000 --side_b_min_bps=300000000\
             --test_rig ID_003 --test_tag 'l3_longevity' --dut_model_num GT-AXE11000 --dut_sw_version 3.0.0.4.386_44266
             --dut_hw_version 1.0 --dut_serial_num 12345678 --log_level debug

         # Setting wifi_settings per radio
            ./test_l3.py
            --lfmgr 192.168.100.116
            --local_lf_report_dir /home/lanforge/html-reports/
            --test_duration 15s
            --polling_interval 5s
            --upstream_port eth2
            --radio "radio==wiphy1,stations==4,ssid==asus11ax-5,ssid_pw==hello123,security==wpa2,\
wifi_mode==0,wifi_settings==wifi_settings,enable_flags==(ht160_enable&&wpa2_enable&&80211u_enable&&create_admin_down&&ht160_enable)"
            --endp_type lf_udp
            --rates_are_totals
            --side_a_min_bps=20000
            --side_b_min_bps=300000000
            --test_rig CT-US-001
            --test_tag 'test_l3'

         # Example : LAN-1927  WPA2-TLS-Configuration
            ./test_l3.py
             --lfmgr 192.168.50.104
             --test_duration 20s
             --polling_interval 5s
             --upstream_port 1.1.eth2
             --radio 'radio==wiphy1,stations==1,ssid==ax88u_5g,ssid_pw==lf_ax88u_5g,security==wpa2
,wifi_settings==wifi_settings,wifi_mode==0,enable_flags==8021x_radius&&80211r_pmska_cache,
wifi_extra==key_mgmt&&WPA-EAP!!eap&&TLS!!identity&&testuser!!passwd&&testpasswd!!private_key&&/home/lanforge/client.p12!!
ca_cert&&/home/lanforge/ca.pem!!pk_password&&lanforge!!ieee80211w&&Disabled'
             --endp_type lf_udp
             --rates_are_totals
             --side_a_min_bps=256000
             --side_b_min_bps=300000000
             --test_rig ID_003
             --test_tag 'test_l3'
             --dut_model_num GT-AXE11000
             --dut_sw_version 3.0.0.4.386_44266
             --dut_hw_version 1.0
             --dut_serial_num 12345678
             --log_level debug

        # Example : LAN-1927  WPA2-TTLS-Configuration
            ./test_l3.py
             --lfmgr 192.168.0.103
             --test_duration 20s
             --polling_interval 5s
             --upstream_port 1.1.eth2
             --radio 'radio==wiphy1,stations==1,ssid==ax88u_5g,ssid_pw==[BLANK],security==wpa2,\
wifi_settings==wifi_settings,wifi_mode==0,enable_flags==8021x_radius,wifi_extra==key_mgmt&&WPA-EAP!!eap&&TTLS!!identity&&testuser!!passwd&&testpasswd!!ieee80211w&&Disabled'
             --endp_type lf_udp
             --rates_are_totals
             --side_a_min_bps=256000
             --side_b_min_bps=300000000
             --test_rig ID_003
             --test_tag 'test_l3'
             --dut_model_num GT-AXE11000
             --dut_sw_version 3.0.0.4.386_44266
             --dut_hw_version 1.0
             --dut_serial_num 12345678
             --log_level debug


        # Example : LAN-1927  WPA3-TTLS-Configuration
            ./test_l3.py
             --lfmgr 192.168.0.103
             --test_duration 20s
             --polling_interval 5s
             --upstream_port 1.1.eth2
             --radio 'radio==wiphy1,stations==1,ssid==ax88u_5g,ssid_pw==[BLANK],security==wpa3,\
wifi_settings==wifi_settings,wifi_mode==0,enable_flags==8021x_radius,wifi_extra==key_mgmt&&WPA-EAP!!pairwise&&GCMP-256!!group&&GCMP-256!!eap&&TTLS!!identity&&testuser!!passwd&&testpasswd!!ieee80211w&&Required'
             --endp_type lf_ud
             --rates_are_totals
             --side_a_min_bps=256000
             --side_b_min_bps=300000000
             --test_rig ID_003
             --test_tag 'test_l3'
             --dut_model_num GT-AXE11000
             --dut_sw_version 3.0.0.4.386_44266
             --dut_hw_version 1.0
             --dut_serial_num 12345678
             --log_level debug

        # Example : LAN-1927  WPA3-TLS-Configuration
./test_l3.py\
 --lfmgr 192.168.50.104\
 --test_duration 20s\
 --polling_interval 5s\
 --upstream_port 1.1.eth2\
 --radio 'radio==wiphy1,stations==1,ssid==ax88u_5g,ssid_pw==[BLANK],security==wpa3,wifi_settings==wifi_settings,wifi_mode==0,enable_flags==8021x_radius&&80211r_pmska_cache,wifi_extra==key_mgmt&&WPA-EAP!!pairwise&&GCMP-256!!group&&GCMP-256!!eap&&TLS!!identity&&testuser!!passwd&&testpasswd!!private_key&&/home/lanforge/client.p12!!ca_cert&&/home/lanforge/ca.pem!!pk_password&&lanforge!!ieee80211w&&Required'\
 --endp_type lf_udp\
 --rates_are_totals\
 --side_a_min_bps=256000\
 --side_b_min_bps=300000000\
 --test_rig ID_003\
 --test_tag 'test_l3'\
 --dut_model_num GT-AXE11000\
 --dut_sw_version 3.0.0.4.386_44266\
 --dut_hw_version 1.0\
 --dut_serial_num 12345678\
 --log_level debug

./test_l3.py
             --lfmgr 192.168.101.137
             --test_duration 2m
             --polling_interval 5s
             --upstream_port 1.1.eth2
             --radio 'radio==1.2.wiphy0,stations==1,ssid==TP-Link_C672,ssid_pw==19719207,security==wpa2,wifi_settings==wifi_settings,wifi_mode==17,enable_flags==(wpa2_enable&&80211u_enable)'
             --endp_type lf_udp
             --rates_are_totals
             --side_a_min_bps=200000000
             --side_b_min_bps=300000000
             --test_rig CT-US-008
             --test_tag test_l3_a7
             --dut_model_num TP-link
             --dut_sw_version 3.0.0.4.386_44266
             --dut_hw_version 1.0
             --dut_serial_num 12345678
             --log_level debug
             --debug
             --no_cleanup


        # Example : Wifi 7 2G 802.11bgn-ETH
            ./test_l3.py
             --lfmgr 192.168.101.137
             --test_duration 2m
             --polling_interval 5s
             --upstream_port 1.1.eth2
             --tos BX,BE,VI,VO
             --radio 'radio==1.2.wiphy0,stations==19,ssid==TPink_C672,ssid_pw==19719207,security==wpa2,wifi_settings==wifi_settings,wifi_mode==17,enable_flags==(wpa2_enable&&80211u_enable)'
             --endp_type lf_udp
             --rates_are_totals
             --side_a_min_bps=200000000
             --side_b_min_bps=300000000
             --test_rig CT-US-008
             --test_tag 'test_l3_a7'
             --dut_model_num TP-link
             --dut_sw_version 3.0.0.4.386_44266
             --dut_hw_version 1.0
             --dut_serial_num 12345678
             --log_level debug
             --debug
             --no_cleanup

        # Example : Wifi 7 5G 802.11bgn-ETH
            ./test_l3.py
             --lfmgr 192.168.101.137
             --test_duration 2m
             --polling_interval 5s
             --upstream_port 1.1.eth2
             --tos BX,BE,VI,VO
             --radio 'radio==1.2.wiphy1,stations==19,ssid==TPink_C672_5G,ssid_pw==19719207,security==wpa2,wifi_settings==wifi_settings,wifi_mode==18,enable_flags==(wpa2_enable&&80211u_enable)'
             --endp_type lf_udp
             --rates_are_totals
             --side_a_min_bps=200000000
             --side_b_min_bps=300000000
             --test_rig CT-US-008
             --test_tag 'test_l3_a7'
             --dut_model_num TP-link
             --dut_sw_version 3.0.0.4.386_44266
             --dut_hw_version 1.0
             --dut_serial_num 12345678
             --log_level debug
             --debug
             --no_cleanup

        # Example : Wifi 7 6G 802.11bgn-ETH
            ./test_l3.py
             --lfmgr 192.168.101.137
             --test_duration 2m
             --polling_interval 5s
             --upstream_port 1.1.eth2
             --tos BX,BE,VI,VO
             --radio 'radio==1.2.wiphy2,stations==19,ssid==TPink_C672_6G,ssid_pw==19719207,security==wpa3,wifi_settings==wifi_settings,wifi_mode==19,enable_flags==(use-wpa3&&80211u_enable)'
             --endp_type lf_udp
             --rates_are_totals
             --side_a_min_bps=200000000
             --side_b_min_bps=300000000
             --test_rig CT-US-008
             --test_tag 'test_l3_a7'
             --dut_model_num TP-link
             --dut_sw_version 3.0.0.4.386_44266
             --dut_hw_version 1.0
             --dut_serial_num 12345678
             --log_level debug
             --debug
             --no_cleanup

        # Example : Command Line Interface to run the Test along with IOT without device list
            ./test_l3.py
             --lfmgr 192.168.207.78
             --test_duration 1m
             --polling_interval 5s
             --upstream_port eth1
             --endp_type mc_udp
             --rates_are_totals
             --side_b_min_bps=10000000
             --test_tag test_l3
             --use_existing_station_list
             --existing_station_list 1.20.en0
             --cleanup_cx
             --tos VO
             --test_name Multcast
             --iot_test
             --iot_testname "Multicast_IoT_Test"

        # Example : Command Line Interface to run the Test along with IOT with device list
            ./test_l3.py
             --lfmgr 192.168.207.78
             --test_duration 1m
             --polling_interval 5s
             --upstream_port eth1
             --endp_type mc_udp
             --rates_are_totals
             --side_b_min_bps=10000000
             --test_tag test_l3
             --use_existing_station_list
             --existing_station_list 1.20.en0
             --cleanup_cx
             --tos VO
             --test_name Multcast
             --iot_test
             --iot_testname "Multicast_IoT_Test"
             --iot_device_list "switch.smart_plug_1_socket_1"

        # Robot run modes (multicast only, --robot_test):
        #   Per point     (--measurement_mode per_point, default): stop and measure at each point (and rotation) for --test_duration.
        #   Continuous    (--measurement_mode continuous --cycles N): the multicast traffic keeps running the whole time
        #                 the robot drives the route (repeated --cycles times) instead of stopping to measure at each point.
        #   Band steering (--do_bandsteering --cycles N): same as continuous with BSSID tracking and the BSSID-change graph.
        #   --rotation is ignored in the continuous and band steering modes.

        # Example : Command Line Interface to run Multicast robo test with Rotations
             ./test_l3.py
             --lfmgr 192.168.207.78
             --test_duration 1m
             --polling_interval 1s
             --upstream_port eth1
             --endp_type mc_udp
             --rates_are_totals
             --side_b_min_bps=10000000
             --test_tag test_l3
             --use_existing_station_list
             --existing_station_list 1.12.wlan0
             --cleanup_cx
             --tos BE
             --test_name Sample_test
             --dowebgui True
             --local_lf_report_dir /home/lanforge/local/interop-webGUI/results/Sample_test
             --robot_test
             --coordinate 21,29
             --rotation "10"
             --robot_ip 192.168.200.179

        # Example : Command Line Interface to run Multicast robo test without Rotations
             ./test_l3.py
             --lfmgr 192.168.207.78
             --test_duration 1m
             --polling_interval 1s
             --upstream_port eth1
             --endp_type mc_udp
             --rates_are_totals
             --side_b_min_bps=10000000
             --test_tag test_l3
             --use_existing_station_list
             --existing_station_list 1.12.wlan0
             --cleanup_cx
             --tos BE
             --test_name Sample_test
             --dowebgui True
             --local_lf_report_dir /home/lanforge/local/interop-webGUI/results/Sample_test
             --robot_test
             --coordinate 21,29
             --robot_ip 192.168.200.179

        # Example : Command Line Interface to run Multicast test on real devices with Wi-Fi analysis and background ping
             ./test_l3.py
             --lfmgr 192.168.207.78
             --test_duration 1m
             --polling_interval 5s
             --upstream_port eth1
             --endp_type mc_udp
             --side_b_min_bps=3000000
             --test_tag test_l3
             --cleanup_cx
             --tos BE
             --real
             --device_list 1.10,1.12
             --wifi_analysis
             --enable_bg_ping
             --bg_ping_target 192.168.1.1
             --bg_ping_interval 1

SCRIPT_CLASSIFICATION:  Creation & Runs Traffic

SCRIPT_CATEGORIES:  Performance, Functional,  KPI Generation,  Report Generation

NOTES:

#################################
# Command switches
#################################

--mgr <hostname for where LANforge GUI is running>',default='localhost'
-d  / --test_duration <how long to run>  example --time 5d (5 days) default: 3m options: number followed by d, h, m or s',default='3m'
--tos:  Support different ToS settings: BK | BE | VI | VO | numeric',default="BE"
--debug:  Enable debugging',default=False
-t  / --endp_type <types of traffic> example --endp_type \"lf_udp lf_tcp mc_udp\"  Default: lf_udp , options: lf_udp, lf_udp6, lf_tcp, lf_tcp6, mc_udp, mc_udp6',
                        default='lf_udp', type=valid_endp_types
-u / --upstream_port <cross connect upstream_port> example: --upstream_port eth1',default='eth1')
-o / --outfile <Output file for csv data>", default='longevity_results'

<duration>: number followed by one of the following
d - days
h - hours
m - minutes
s - seconds

<traffic type>:
lf_udp  : IPv4 UDP traffic
lf_tcp  : IPv4 TCP traffic
lf_udp6 : IPv6 UDP traffic
lf_tcp6 : IPv6 TCP traffic
mc_udp  : IPv4 multi cast UDP traffic
mc_udp6 : IPv6 multi cast UDP traffic

<tos>:
BK, BE, VI, VO:  Optional wifi related Tos Settings.  Or, use your preferred numeric values. Cross connects type of service

    * Data 0 (Best Effort, BE): Medium priority queue, medium throughput and delay.
             Most traditional IP data is sent to this queue.
    * Data 1 (Background, BK): Lowest priority queue, high throughput. Bulk data that requires maximum throughput and
             is not time-sensitive is sent to this queue (FTP data, for example).
    * Data 2 (Video, VI): High priority queue, minimum delay. Time-sensitive data such as Video and other streaming
             media are automatically sent to this queue.
    * Data 3 (Voice, VO): Highest priority queue, minimum delay. Time-sensitive data such as Voice over IP (VoIP)
             is automatically sent to this Queue.

<wifi_mode>:
    Input       : Enum Val  : for list ,  telnet <mgr> 4001  , help add_profile

    Wifi_Mode
    <pre options='wifi_mode'>
    AUTO        |  0        #  Best Available
    802.11a     |  1        #  802.11a
    b           |  2        #  802.11b
    g           |  3        #  802.11g
    abg         |  4        #  802.11abg
    abgn        |  5        #  802.11abgn
    bgn         |  6        #  802.11bgn
    bg          |  7        #  802.11bg
    abgnAC      |  8        #  802.11abgn-AC
    anAC        |  9        #  802.11an-AC
    an          | 10        #  802.11an
    bgnAC       | 11        #  802.11bgn-AC
    abgnAX      | 12        #  802.11abgn-AX
                            #     a/b/g/n/AC/AX (dual-band AX) support
    bgnAX       | 13        #  802.11bgn-AX
    anAX        | 14        #  802.11an-AX
    aAX         | 15        #  802.11a-AX (6E disables /n and /ac)
    abgn7       | 16        #  802.11abgn-EHT
                            #     a/b/g/n/AC/AX/EHT (dual-band AX) support
    bgn7        | 17        #  802.11bgn-EHT
    an7         | 18        #  802.11an-EHT
    a7          | 19        #  802.11a-EHT (6E disables /n and /ac)


wifi_settings flags are currently defined as: for list ,  telnet <mgr> 4001  , help add_sta
    wpa_enable           | 0x10         # Enable WPA
    custom_conf          | 0x20         # Use Custom wpa_supplicant config file.
    wep_enable           | 0x200        # Use wpa_supplicant configured for WEP encryption.
    wpa2_enable          | 0x400        # Use wpa_supplicant configured for WPA2 encryption.
    ht40_disable         | 0x800        # Disable HT-40 even if hardware and AP support it.
    scan_ssid            | 0x1000       # Enable SCAN-SSID flag in wpa_supplicant.
    passive_scan         | 0x2000       # Use passive scanning (don't send probe requests).
    disable_sgi          | 0x4000       # Disable SGI (Short Guard Interval).
    lf_sta_migrate       | 0x8000       # OK-To-Migrate (Allow station migration between LANforge radios)
    verbose              | 0x10000      # Verbose-Debug:  Increase debug info in wpa-supplicant and hostapd logs.
    80211u_enable        | 0x20000      # Enable 802.11u (Interworking) feature.
    80211u_auto          | 0x40000      # Enable 802.11u (Interworking) Auto-internetworking feature.  Always enabled currently.
    80211u_gw            | 0x80000      # AP Provides access to internet (802.11u Interworking)
    80211u_additional    | 0x100000     # AP requires additional step for access (802.11u Interworking)
    80211u_e911          | 0x200000     # AP claims emergency services reachable (802.11u Interworking)
    80211u_e911_unauth   | 0x400000     # AP provides Unauthenticated emergency services (802.11u Interworking)
    hs20_enable          | 0x800000     # Enable Hotspot 2.0 (HS20) feature.  Requires WPA-2.
    disable_gdaf         | 0x1000000    # AP:  Disable DGAF (used by HotSpot 2.0).
    8021x_radius         | 0x2000000    # Use 802.1x (RADIUS for AP).
    80211r_pmska_cache   | 0x4000000    # Enable oportunistic PMSKA caching for WPA2 (Related to 802.11r).
    disable_ht80         | 0x8000000    # Disable HT80 (for AC chipset NICs only)
    ibss_mode            | 0x20000000   # Station should be in IBSS mode.
    osen_enable          | 0x40000000   # Enable OSEN protocol (OSU Server-only Authentication)
    disable_roam         | 0x80000000   # Disable automatic station roaming based on scan results.
    ht160_enable         | 0x100000000  # Enable HT160 mode.
    disable_fast_reauth  | 0x200000000  # Disable fast_reauth option for virtual stations.
    mesh_mode            | 0x400000000  # Station should be in MESH mode.
    power_save_enable    | 0x800000000  # Station should enable power-save.  May not work in all drivers/configurations.
    create_admin_down    | 0x1000000000 # Station should be created admin-down.
    wds-mode             | 0x2000000000 # WDS station (sort of like a lame mesh), not supported on ath10k
    no-supp-op-class-ie  | 0x4000000000 # Do not include supported-oper-class-IE in assoc requests.  May work around AP bugs.
    txo-enable           | 0x8000000000 # Enable/disable tx-offloads, typically managed by set_wifi_txo command
    use-wpa3             | 0x10000000000 # Enable WPA-3 (SAE Personal) mode.
    use-bss-transition   | 0x80000000000 # Enable BSS transition.
    disable-twt          | 0x100000000000 # Disable TWT mode
    disable-ofdma        | 0x200000000000 # Disable OFDMA mode
    disable-obss-scan    | 0x400000000000 # Disable OBSS SCAN feature in supplicant.
    ft-roam-over-ds      | 0x800000000000 # Roam over DS when AP supports it.
    rrm-ignore-beacon-req | 0x1000000000000 # Ignore (reject) RRM Beacon measurement request.
    use-owe               | 0x2000000000000 # Enable OWE
    be320-enable          | 0x4000000000000 # Enable 320Mhz mode.
    disable-mlo           | 0x8000000000000 # Disable OFDMA
    ignore-edca           | 0x20000000000000 # Request station to ignore EDCA settings


For wifi_extra_keys syntax :
    telnet <lanforge ip> 4001
    type: help set_wifi_extra
wifi_extra keys:
                key_mgmt  (Key Mangement)
                pairwise  (Pairwise Ciphers)
                group   (Group Ciphers)
                psk     (WPA PSK)
                wep_key
                ca_cert (CA Cert File)
                eap     (EAP Methods) EAP method: MD5, MSCHAPV2, OTP, GTC, TLS, PEAP, TTLS. (note different the GUI no appended EAP-)
                identity    (EAP Identity)
                anonymous_identity  (EAP Anon Identity)
                phase1  (Phase-1)
                phase2  (Phase-2)
                passwd  (EAP Password)
                pin (EAP Pin)
                pac_file    (PAC file)
                private_key (Private Key)
                pk_password (PK Password)
                hessid="00:00:00:00:00:00"
                realm   (Realm)
                client_cert (Client Cert)
                imsi    (IMSI)
                milenage    (Milenage)
                domain  (Domain)
                roaming_consortium  (Consortium)
                venue_group ()
                network_type    (Network Auth)
                ipaddr_type_avail   ()
                network_auth_type ()
                anqp_3gpp_cell_net ()

                ieee80211w :   0,1,2

Multicast traffic :
        Multicast traffic default IGMP Address in the range of 224.0.0.0 to 239.255.255.255,
        so I have provided 224.9.9.9 as IGMP address and IGMP Dest port as 9999 and MIN-IP PORT as 9999.
        these values must be same on the eth1(server side) and client side, then the traffic will run.

===============================================================================
 ** FURTHER INFORMATION **
    Using the layer3_cols flag:

    Currently the output function does not support inputting the columns in layer3_cols the way they are displayed in the GUI. This quirk is under construction. To output
    certain columns in the GUI in your final report, please match the according GUI column display to it's counterpart to have the columns correctly displayed in
    your report.

    GUI Column Display       Layer3_cols argument to type in (to print in report)

    Name                |  'name'
    EID                 |  'eid'
    Run                 |  'run'
    Mng                 |  'mng'
    Script              |  'script'
    Tx Rate             |  'tx rate'
    Tx Rate (1 min)     |  'tx rate (1&nbsp;min)'
    Tx Rate (last)      |  'tx rate (last)'
    Tx Rate LL          |  'tx rate ll'
    Rx Rate             |  'rx rate'
    Rx Rate (1 min)     |  'rx rate (1&nbsp;min)'
    Rx Rate (last)      |  'rx rate (last)'
    Rx Rate LL          |  'rx rate ll'
    Rx Drop %           |  'rx drop %'
    Tx PDUs             |  'tx pdus'
    Tx Pkts LL          |  'tx pkts ll'
    PDU/s TX            |  'pdu/s tx'
    Pps TX LL           |  'pps tx ll'
    Rx PDUs             |  'rx pdus'
    Rx Pkts LL          |  'pps rx ll'
    PDU/s RX            |  'pdu/s tx'
    Pps RX LL           |  'pps rx ll'
    Delay               |  'delay'
    Dropped             |  'dropped'
    Jitter              |  'jitter'
    Tx Bytes            |  'tx bytes'
    Rx Bytes            |  'rx bytes'
    Replays             |  'replays'
    TCP Rtx             |  'tcp rtx'
    Dup Pkts            |  'dup pkts'
    Rx Dup %            |  'rx dup %'
    OOO Pkts            |  'ooo pkts'
    Rx OOO %            |  'rx ooo %'
    RX Wrong Dev        |  'rx wrong dev'
    CRC Fail            |  'crc fail'
    RX BER              |  'rx ber'
    CX Active           |  'cx active'
    CX Estab/s          |  'cx estab/s'
    1st RX              |  '1st rx'
    CX TO               |  'cx to'
    Pattern             |  'pattern'
    Min PDU             |  'min pdu'
    Max PDU             |  'max pdu'
    Min Rate            |  'min rate'
    Max Rate            |  'max rate'
    Send Buf            |  'send buf'
    Rcv Buf             |  'rcv buf'
    CWND                |  'cwnd'
    TCP MSS             |  'tcp mss'
    Bursty              |  'bursty'
    A/B                 |  'a/b'
    Elapsed             |  'elapsed'
    Destination Addr    |  'destination addr'
    Source Addr         |  'source addr'

    Using the port_mgr_cols flag:
         '4way time (us)'
         'activity'
         'alias'
         'anqp time (us)'
         'ap'
         'beacon'
         'bps rx'
         'bps rx ll'
         'bps tx'
         'bps tx ll'
         'bytes rx ll'
         'bytes tx ll'
         'channel'
         'collisions'
         'connections'
         'crypt'
         'cx ago'
         'cx time (us)'
         'device'
         'dhcp (ms)'
         'down'
         'entity id'
         'gateway ip'
         'ip'
         'ipv6 address'
         'ipv6 gateway'
         'key/phrase'
         'login-fail'
         'login-ok'
         'logout-fail'
         'logout-ok'
         'mac'
         'mask'
         'misc'
         'mode'
         'mtu'
         'no cx (us)'
         'noise'
         'parent dev'
         'phantom'
         'port'
         'port type'
         'pps rx'
         'pps tx'
         'qlen'
         'reset'
         'retry failed'
         'rx bytes'
         'rx crc'
         'rx drop'
         'rx errors'
         'rx fifo'
         'rx frame'
         'rx length'
         'rx miss'
         'rx over'
         'rx pkts'
         'rx-rate'
         'sec'
         'signal'
         'ssid'
         'status'
         'time-stamp'
         'tx abort'
         'tx bytes'
         'tx crr'
         'tx errors'
         'tx fifo'
         'tx hb'
         'tx pkts'
         'tx wind'
         'tx-failed %'
         'tx-rate'
         'wifi retries'

    Can't decide what columns to use? You can just use 'all' to select all available columns from both tables.

STATUS: Functional

VERIFIED_ON: MAY 2025,
             GUI Version:  5.5.1
             Kernel Version: 6.11.12+

LICENSE:
          Free to distribute and modify. LANforge systems must be licensed.
          Copyright (C) 2020-2026 Candela Technologies Inc

INCLUDE_IN_README: False

"""
import argparse
import base64
import csv
import datetime
import importlib
import os
import random
import sys
import time
from pprint import pformat
import logging
import platform
import itertools
import pandas as pd
# import traceback # TODO incorporate traceback if using try except
import json
import shutil
import threading
from collections import OrderedDict
from collections import Counter
import asyncio
import copy
from lf_base_robo import RobotClass
if sys.version_info[0] != 3:
    print("This script requires Python 3")
    exit(1)

sys.path.append(os.path.join(os.path.abspath(__file__ + "../../../")))

# LANforge automation-specific imports
lf_report = importlib.import_module("py-scripts.lf_report")
lf_graph = importlib.import_module("py-scripts.lf_graph")
lf_kpi_csv = importlib.import_module("py-scripts.lf_kpi_csv")
lf_logger_config = importlib.import_module("py-scripts.lf_logger_config")
# Modern (v2) report framework, used for the multicast report
lf_report_v2 = importlib.import_module("py-scripts.report_v2.lf_report_v2")
lf_graph_v2 = importlib.import_module("py-scripts.report_v2.lf_graph_v2")
lf_wifi_msgs = importlib.import_module("py-scripts.lf_wifi_msgs")
# Background ping on the real clients (--enable_bg_ping)
lf_interop_ping = importlib.import_module("py-scripts.lf_interop_ping")
LFUtils = importlib.import_module("py-json.LANforge.LFUtils")
realm = importlib.import_module("py-json.realm")
LFCliBase = realm.LFCliBase
DeviceConfig = importlib.import_module("py-scripts.DeviceConfig")
lf_attenuator = importlib.import_module("py-scripts.lf_atten_mod_test")
lf_modify_radio = importlib.import_module("py-scripts.lf_modify_radio")
lf_cleanup = importlib.import_module("py-scripts.lf_cleanup")
lf_base_robo = importlib.import_module("py-scripts.lf_base_robo")
Realm = realm.Realm

logger = logging.getLogger(__name__)

iot_scripts_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../local/interop-webGUI/IoT/scripts/"))
if os.path.exists(iot_scripts_path):
    sys.path.insert(0, iot_scripts_path)
    from test_automation import Automation  # noqa: E402


class L3VariableTime(Realm):
    """Test class for variable-time Layer-3 traffic tests.

    This test class provides methods to run the configured test,
    query data for relevant LANforge ports and traffic pairs during
    the test, and generate reports upon completion.
    """

    # Shared score thresholds, rating labels, and colors for multicast reports.
    SCORE_RATING_BANDS = lf_report_v2.lf_report.SCORE_RATING_BANDS

    def __init__(self,
                 endp_types,
                 args,
                 tos,
                 side_b,
                 side_a,
                 radio_name_list,
                 number_of_stations_per_radio_list,
                 ssid_list,
                 ssid_password_list,
                 ssid_security_list,
                 wifi_mode_list,
                 enable_flags_list,
                 station_lists,
                 name_prefix,
                 outfile,
                 reset_port_enable_list,
                 reset_port_time_min_list,
                 reset_port_time_max_list,
                 side_a_min_rate=None,
                 side_a_max_rate=None,
                 side_b_min_rate=None,
                 side_b_max_rate=None,
                 side_a_min_pdu=None,
                 side_a_max_pdu=None,
                 side_b_min_pdu=None,
                 side_b_max_pdu=None,
                 user_tags=None,
                 rates_are_totals=False,
                 mconn=1,
                 attenuators=None,
                 atten_vals=None,
                 number_template="00",
                 test_duration="256s",
                 polling_interval="60s",
                 lfclient_host="localhost",
                 lfclient_port=8080,
                 debug=False,
                 db=None,
                 kpi_csv=None,
                 _exit_on_error=False,
                 _exit_on_fail=False,
                 _proxy_str=None,
                 _capture_signal_list=None,
                 no_cleanup=False,
                 use_existing_station_lists=False,
                 existing_station_lists=None,
                 wait_for_ip_sec="120s",
                 exit_on_ip_acquired=False,
                 csv_data_to_report=False,

                 # ap module
                 ap_read=False,
                 ap_module=None,
                 ap_test_mode=False,
                 ap_ip=None,
                 ap_user=None,
                 ap_passwd=None,
                 ap_scheme='ssh',
                 ap_serial_port='/dev/ttyUSB0',
                 ap_ssh_port="22",
                 ap_telnet_port="23",
                 ap_serial_baud='115200',
                 ap_if_2g="eth6",
                 ap_if_5g="eth7",
                 ap_if_6g="eth8",
                 ap_report_dir="",
                 ap_file="",
                 ap_band_list=None,

                 #  for webgui
                 dowebgui=False,
                 test_name="",
                 ip="",
                 get_live_view=False,
                 total_floors=0,
                 # for uniformity from webGUI result_dir as variable is used insead of local_lf_report_dir
                 result_dir="",
                 # wifi extra configuration
                 key_mgmt_list=None,
                 pairwise_list=None,
                 group_list=None,
                 psk_list=None,
                 wep_key_list=None,
                 ca_cert_list=None,
                 eap_list=None,
                 identity_list=None,
                 anonymous_identity_list=None,
                 phase1_list=None,
                 phase2_list=None,
                 passwd_list=None,
                 pin_list=None,
                 pac_file_list=None,
                 private_key_list=None,
                 pk_password_list=None,
                 hessid_list=None,
                 realm_list=None,
                 client_cert_list=None,
                 imsi_list=None,
                 milenage_list=None,
                 domain_list=None,
                 roaming_consortium_list=None,
                 venue_group_list=None,
                 network_type_list=None,
                 ipaddr_type_avail_list=None,
                 network_auth_type_list=None,
                 anqp_3gpp_cell_net_list=None,
                 ieee80211w_list=None,
                 interopt_mode=False,
                 endp_input_list=None,
                 graph_input_list=None,
                 real=False,
                 expected_passfail_value=None,
                 device_csv_name=None,
                 group_name=None,
                 robot_test=False,
                 robot_ip=None,
                 coordinate=None,
                 rotation=None,
                 do_bandsteering=False,
                 cycles=None,
                 bssids=None,
                 duration_to_skip=60,
                 measurement_mode="per_point"):

        self.eth_endps = []
        self.cx_names = []
        self.total_stas = 0
        if side_a_min_rate is None:
            side_a_min_rate = [56000]
        if side_a_max_rate is None:
            side_a_max_rate = [0]
        if side_b_min_rate is None:
            side_b_min_rate = [56000]
        if side_b_max_rate is None:
            side_b_max_rate = [0]
        if side_a_min_pdu is None:
            side_a_min_pdu = ["MTU"]
        if side_a_max_pdu is None:
            side_a_max_pdu = [0]
        if side_b_min_pdu is None:
            side_b_min_pdu = ["MTU"]
        if side_b_max_pdu is None:
            side_b_max_pdu = [0]
        if user_tags is None:
            user_tags = []
        if attenuators is None:
            attenuators = []
        if atten_vals is None:
            atten_vals = []
        if _capture_signal_list is None:
            _capture_signal_list = []
        super().__init__(lfclient_host=lfclient_host,
                         lfclient_port=lfclient_port,
                         debug_=debug,
                         _exit_on_error=_exit_on_error,
                         _exit_on_fail=_exit_on_fail,
                         _proxy_str=_proxy_str,
                         _capture_signal_list=_capture_signal_list)
        self.interopt_mode = interopt_mode
        self.csv_data_to_report = csv_data_to_report
        self.kpi_csv = kpi_csv
        self.tos = tos.split(",")
        self.endp_types = endp_types.split(",")
        self.side_b = side_b
        self.side_a = side_a
        self.dowebgui = dowebgui
        self.test_name = test_name
        self.ip = ip
        self.result_dir = result_dir
        self.device_csv_name = device_csv_name
        self.expected_passfail_value = expected_passfail_value
        self.group_name = group_name
        # if it is a dataplane test the side_a is not none and an ethernet port
        if self.side_a is not None:
            self.dataplane = True
        else:
            self.dataplane = False
        self.ssid_list = ssid_list
        self.get_live_view = get_live_view
        self.total_floors = total_floors
        self.ssid_password_list = ssid_password_list
        self.wifi_mode_list = wifi_mode_list
        self.enable_flags_list = enable_flags_list
        self.station_lists = station_lists
        self.ssid_security_list = ssid_security_list
        self.reset_port_enable_list = reset_port_enable_list
        self.reset_port_time_min_list = reset_port_time_min_list
        self.reset_port_time_max_list = reset_port_time_max_list
        self.number_template = number_template
        self.name_prefix = name_prefix
        self.test_duration = test_duration
        self.radio_name_list = radio_name_list
        self.number_of_stations_per_radio_list = number_of_stations_per_radio_list
        # self.local_realm = realm.Realm(lfclient_host=self.host, lfclient_port=self.port, debug_=debug_on)
        self.polling_interval_seconds = self.duration_time_to_seconds(
            polling_interval)
        self.polling_interval = polling_interval
        self.cx_profile = self.new_l3_cx_profile()
        self.multicast_profile = self.new_multicast_profile()
        self.missing_endp_logged = set()
        self.not_running_endp_logged = set()
        self.missing_cx_logged = set()
        self.not_running_cx_logged = set()
        self.mtx_endps = set()
        self.mrx_endps = set()
        self.multicast_profile.name_prefix = "MLT-"
        self.station_profiles = []
        self.args = args
        self.background_ping = None
        self.background_ping_start_attempted = False
        self.background_ping_stopped = False
        self.outfile = outfile
        self.client_issue_csv_name = os.path.join(os.path.dirname(self.outfile),
                                                  "client_issue.csv")
        self.need_endps_stopped = False
        self.actual_test_duration_display = None
        self.bandsteering_start_time = None
        self.csv_started = False
        self.epoch_time = int(time.time())
        self.debug = debug
        self.mconn = mconn
        self.user_tags = user_tags

        self.side_a_min_rate = side_a_min_rate
        self.side_a_max_rate = side_a_max_rate
        self.side_b_min_rate = side_b_min_rate
        self.side_b_max_rate = side_b_max_rate

        self.side_a_min_pdu = side_a_min_pdu
        self.side_a_max_pdu = side_a_max_pdu
        self.side_b_min_pdu = side_b_min_pdu
        self.side_b_max_pdu = side_b_max_pdu

        self.rates_are_totals = rates_are_totals
        self.cx_count = 0
        self.station_count = 0

        self.no_cleanup = no_cleanup
        self.use_existing_station_lists = use_existing_station_lists
        self.existing_station_lists = existing_station_lists

        # This is set after the 'build()' function is called, as the station
        # names in newly-created station profiles (i.e. not existing) are only
        # set *after creation*
        self.station_names_list = []

        self.wait_for_ip_sec = self.duration_time_to_seconds(wait_for_ip_sec)
        self.exit_on_ip_acquired = exit_on_ip_acquired

        self.attenuators = attenuators
        self.atten_vals = atten_vals
        if ((len(self.atten_vals) > 0) and (
                self.atten_vals[0] != -1) and (len(self.attenuators) == 0)):
            logger.error(
                "ERROR:  Attenuation values configured, but no Attenuator EIDs specified.\n")
            raise ValueError("Attenuation values configured, but no Attenuator EIDs specified.")

        self.cx_profile.mconn = mconn
        self.cx_profile.side_a_min_bps = side_a_min_rate[0]
        self.cx_profile.side_a_max_bps = side_a_max_rate[0]
        self.cx_profile.side_b_min_bps = side_b_min_rate[0]
        self.cx_profile.side_b_max_bps = side_b_max_rate[0]

        # Lookup key is port-eid name
        self.dl_port_csv_files = {}
        self.dl_port_csv_writers = {}

        self.dl_port_total_csv_files = {}
        self.dl_port_total_csv_writers = {}

        self.ul_port_csv_files = {}
        self.ul_port_csv_writers = {}

        # Interopt graphs
        # Data used for graphing the TOS bar graphs
        # currently place all types of traffic together.
        # TODO separate out Multi cast and Uni cast
        self.side_b_min_bps = 0
        self.ride_a_min_bps = 0

        self.endp_data = {}
        self.port_response = {}
        self.endpoint_data = {}

        self.port_data = {}
        self.resource_data = {}

        # endp data BK -A
        self.bk_clients_A = []
        self.bk_tos_ul_A = []
        self.bk_tos_dl_A = []
        self.bk_endp_eid_A = []

        # port data BK -A
        self.bk_port_eid_A = []
        self.bk_port_mac_A = []
        self.bk_port_ssid_A = []
        self.bk_port_channel_A = []
        self.bk_port_mode_A = []
        self.bk_port_observed_rx_rate_A = []
        self.bk_port_observed_tx_rate_A = []
        self.bk_port_traffic_type_A = []
        self.bk_port_protocol_A = []
        self.bk_port_offered_rx_rate_A = []
        self.bk_port_offered_tx_rate_A = []
        self.bk_rx_drop_percent_A = []

        # resource data BK -A
        self.bk_resource_host_A = []
        self.bk_resource_hw_ver_A = []
        self.bk_resource_eid_A = []
        self.bk_resource_kernel_A = []
        self.bk_resource_kernel_A = []
        self.bk_resource_alias_A = []

        self.bk_request_dl_A = []
        self.bk_request_ul_A = []

        # dataframe BK -A
        self.bk_dataframe_A = pd.DataFrame()

        # endp data BK -B
        self.bk_clients_B = []
        self.bk_tos_ul_B = []
        self.bk_tos_dl_B = []
        self.bk_endp_eid_B = []

        # port data BK -B
        self.bk_port_eid_B = []
        self.bk_port_mac_B = []
        self.bk_port_ssid_B = []
        self.bk_port_channel_B = []
        self.bk_port_mode_B = []
        self.bk_port_observed_rx_rate_B = []
        self.bk_port_observed_tx_rate_B = []
        self.bk_port_traffic_type_B = []
        self.bk_port_protocol_B = []
        self.bk_port_offered_rx_rate_B = []
        self.bk_port_offered_tx_rate_B = []
        self.bk_rx_drop_percent_B = []

        # resource data BK -B
        self.bk_resource_host_B = []
        self.bk_resource_hw_ver_B = []
        self.bk_resource_eid_B = []
        self.bk_resource_kernel_B = []
        self.bk_resource_kernel_B = []
        self.bk_resource_alias_B = []

        self.bk_request_dl_B = []
        self.bk_request_ul_B = []

        # dataframe BK -B
        self.bk_dataframe_B = pd.DataFrame()

        # endp data BE -A
        self.be_clients_A = []
        self.be_tos_ul_A = []
        self.be_tos_dl_A = []
        self.be_endp_eid_dl_A = []

        # port data BE -A
        self.be_port_eid_A = []
        self.be_port_mac_A = []
        self.be_port_ssid_A = []
        self.be_port_channel_A = []
        self.be_port_mode_A = []
        self.be_port_observed_rx_rate_A = []
        self.be_port_observed_tx_rate_A = []
        self.be_port_traffic_type_A = []
        self.be_port_protocol_A = []
        self.be_port_offered_rx_rate_A = []
        self.be_port_offered_tx_rate_A = []
        self.be_rx_drop_percent_A = []

        # resource data BE -A
        self.be_resource_host_A = []
        self.be_resource_hw_ver_A = []
        self.be_resource_eid_A = []
        self.be_resource_kernel_A = []
        self.be_resource_kernel_A = []
        self.be_resource_alias_A = []

        self.be_request_dl_A = []
        self.be_request_ul_A = []

        # dataframe BE -A
        self.be_dataframe_A = pd.DataFrame()

        # endp data BE -B
        self.be_clients_B = []
        self.be_tos_ul_B = []
        self.be_tos_dl_B = []
        self.be_endp_eid_dl_B = []

        # port data BE -B
        self.be_port_eid_B = []
        self.be_port_mac_B = []
        self.be_port_channel_B = []
        self.be_port_ssid_B = []
        self.be_port_mode_B = []
        self.be_port_observed_rx_rate_B = []
        self.be_port_observed_tx_rate_B = []
        self.be_port_traffic_type_B = []
        self.be_port_protocol_B = []
        self.be_port_offered_rx_rate_B = []
        self.be_port_offered_tx_rate_B = []
        self.be_rx_drop_percent_B = []

        # resource data BE -B
        self.be_resource_host_B = []
        self.be_resource_hw_ver_B = []
        self.be_resource_eid_B = []
        self.be_resource_kernel_B = []
        self.be_resource_kernel_B = []
        self.be_resource_alias_B = []

        self.be_request_dl_B = []
        self.be_request_ul_B = []

        # dataframe BE -B
        self.be_dataframe_B = pd.DataFrame()

        # endp data VI -A
        self.vi_clients_A = []
        self.vi_tos_ul_A = []
        self.vi_tos_dl_A = []
        self.vi_endp_eid_dl_A = []

        # port data VI -A
        self.vi_port_eid_A = []
        self.vi_port_mac_A = []
        self.vi_port_ssid_A = []
        self.vi_port_channel_A = []
        self.vi_port_mode_A = []
        self.vi_port_observed_rx_rate_A = []
        self.vi_port_observed_tx_rate_A = []
        self.vi_port_traffic_type_A = []
        self.vi_port_protocol_A = []
        self.vi_port_offered_rx_rate_A = []
        self.vi_port_offered_tx_rate_A = []
        self.vi_rx_drop_percent_A = []

        # resource data VI -A
        self.vi_resource_host_A = []
        self.vi_resource_hw_ver_A = []
        self.vi_resource_eid_A = []
        self.vi_resource_kernel_A = []
        self.vi_resource_kernel_A = []
        self.vi_resource_alias_A = []

        self.vi_request_dl_A = []
        self.vi_request_ul_A = []

        # dataframe resource data VI -A
        self.vi_dataframe_A = pd.DataFrame()

        # endp data VI -B
        self.vi_clients_B = []
        self.vi_tos_ul_B = []
        self.vi_tos_dl_B = []
        self.vi_endp_eid_dl_B = []

        # port data  VI -B
        self.vi_port_eid_B = []
        self.vi_port_mac_B = []
        self.vi_port_channel_B = []
        self.vi_port_ssid_B = []
        self.vi_port_mode_B = []
        self.vi_port_observed_rx_rate_B = []
        self.vi_port_observed_tx_rate_B = []
        self.vi_port_traffic_type_B = []
        self.vi_port_protocol_B = []
        self.vi_port_offered_rx_rate_B = []
        self.vi_port_offered_tx_rate_B = []
        self.vi_rx_drop_percent_B = []

        # resource data VI -B
        self.vi_resource_host_B = []
        self.vi_resource_hw_ver_B = []
        self.vi_resource_eid_B = []
        self.vi_resource_kernel_B = []
        self.vi_resource_kernel_B = []
        self.vi_resource_alias_B = []

        self.vi_request_dl_B = []
        self.vi_request_ul_B = []

        # dataframe  VI -B
        self.vi_dataframe_B = pd.DataFrame()

        # endp data VO -A
        self.vo_clients_A = []
        self.vo_tos_ul_A = []
        self.vo_tos_dl_A = []
        self.vo_endp_eid_A = []
        self.vo_port_mode_A = []
        self.vo_port_observed_rx_rate_A = []
        self.vo_port_observed_tx_rate_A = []
        self.vo_port_traffic_type_A = []
        self.vo_port_protocol_A = []
        self.vo_port_offered_rx_rate_A = []
        self.vo_port_offered_tx_rate_A = []

        # port data VO -A
        self.vo_port_eid_A = []
        self.vo_port_mac_A = []
        self.vo_port_channel_A = []
        self.vo_port_ssid_A = []
        self.vo_port_mode_A = []
        self.vo_port_observed_rx_rate_A = []
        self.vo_port_observed_tx_rate_A = []
        self.vo_port_traffic_type_A = []
        self.vo_port_protocol_A = []
        self.vo_port_offered_rx_rate_A = []
        self.vo_port_offered_tx_rate_A = []
        self.vo_rx_drop_percent_A = []

        # resource data VO -A
        self.vo_resource_host_A = []
        self.vo_resource_hw_ver_A = []
        self.vo_resource_eid_A = []
        self.vo_resource_kernel_A = []
        self.vo_resource_kernel_A = []
        self.vo_resource_alias_A = []

        self.vo_request_dl_A = []
        self.vo_request_ul_A = []

        # dataframe VO -A
        self.vo_dataframe_A = pd.DataFrame()

        # endp data VO -B
        self.vo_clients_B = []
        self.vo_tos_ul_B = []
        self.vo_tos_dl_B = []
        self.vo_endp_eid_dl_B = []

        # port data VO -B
        self.vo_port_eid_B = []
        self.vo_port_mac_B = []
        self.vo_port_channel_B = []
        self.vo_port_ssid_B = []
        self.vo_port_mode_B = []
        self.vo_port_observed_rx_rate_B = []
        self.vo_port_observed_tx_rate_B = []
        self.vo_port_traffic_type_B = []
        self.vo_port_protocol_B = []
        self.vo_port_offered_rx_rate_B = []
        self.vo_port_offered_tx_rate_B = []
        self.vo_rx_drop_percent_B = []

        # resource data VO -B
        self.vo_resource_host_B = []
        self.vo_resource_hw_ver_B = []
        self.vo_resource_eid_B = []
        self.vo_resource_kernel_B = []
        self.vo_resource_kernel_B = []
        self.vo_resource_alias_B = []

        self.vo_request_dl_B = []
        self.vo_request_ul_B = []

        # dataframe VO -B
        self.vo_dataframe_B = pd.DataFrame()

        self.client_dict_A = {}
        self.client_dict_B = {}

        # report object
        self.report = ''

        # dut information
        self.dut_model_num = 'Not Set'
        self.dut_hw_version = 'Not Set'
        self.dut_sw_version = 'Not Set'
        self.dut_serial_num = 'Not Set'

        # LANforge information
        self.lfmgr = self.lfclient_host
        self.lfmgr_port = self.lfclient_port
        self.upstream_port = self.side_b

        # AP information
        self.ap = None
        self.ap_obj = None
        self.ap_read = ap_read
        self.ap_module = ap_module
        self.ap_test_mode = ap_test_mode
        self.ap_ip = ap_ip
        self.ap_user = ap_user
        self.ap_passwd = ap_passwd
        self.ap_scheme = ap_scheme
        self.ap_serial_port = ap_serial_port
        self.ap_ssh_port = ap_ssh_port
        self.ap_telnet_port = ap_telnet_port
        self.ap_serial_baud = ap_serial_baud
        self.ap_if_2g = ap_if_2g
        self.ap_if_5g = ap_if_5g
        self.ap_if_6g = ap_if_6g
        self.ap_report_dir = ap_report_dir
        self.ap_file = ap_file
        self.ap_band_list = ap_band_list if ap_band_list else ['2g', '5g', '6g']

        # wifi extra configuration
        self.key_mgmt_list = key_mgmt_list if key_mgmt_list else []
        self.pairwise_list = pairwise_list if pairwise_list else []
        self.group_list = group_list if group_list else []
        self.psk_list = psk_list if psk_list else []
        self.wep_key_list = wep_key_list if wep_key_list else []
        self.ca_cert_list = ca_cert_list if ca_cert_list else []
        self.eap_list = eap_list if eap_list else []
        self.identity_list = identity_list if identity_list else []
        self.anonymous_identity_list = anonymous_identity_list if anonymous_identity_list else []
        self.phase1_list = phase1_list if phase1_list else []
        self.phase2_list = phase2_list if phase2_list else []
        self.passwd_list = passwd_list if passwd_list else []
        self.pin_list = pin_list if pin_list else []
        self.pac_file_list = pac_file_list if pac_file_list else []
        self.private_key_list = private_key_list if private_key_list else []
        self.pk_password_list = pk_password_list if pk_password_list else []
        self.hessid_list = hessid_list if hessid_list else []
        self.realm_list = realm_list if realm_list else []
        self.client_cert_list = client_cert_list if client_cert_list else []
        self.imsi_list = imsi_list if imsi_list else []
        self.milenage_list = milenage_list if milenage_list else []
        self.domain_list = domain_list if domain_list else []
        self.roaming_consortium_list = roaming_consortium_list if roaming_consortium_list else []
        self.venue_group_list = venue_group_list if venue_group_list else []
        self.network_type_list = network_type_list if network_type_list else []
        self.ipaddr_type_avail_list = ipaddr_type_avail_list if ipaddr_type_avail_list else []
        self.network_auth_type_list = network_auth_type_list if network_auth_type_list else []
        self.anqp_3gpp_cell_net_list = anqp_3gpp_cell_net_list if anqp_3gpp_cell_net_list else []
        self.ieee80211w_list = ieee80211w_list if ieee80211w_list else []
        self.endp_input_list = endp_input_list
        self.graph_input_list = graph_input_list
        self.real = real
        # Virtual stations, shown as "Virtual Station" in the multicast report. Existing stations count only in a
        # CLI run without --real (the webGUI and --real pass real devices as existing stations); build() adds the
        # stations it creates.
        self.virtual_station_names = set()
        if self.use_existing_station_lists and not self.real and not self.dowebgui:
            self.virtual_station_names.update(self.existing_station_lists or [])
        # Initialize variables to store aggregated throughput metrics
        self.total_dl_bps = None
        self.total_ul_bps = None
        self.total_dl_ll_bps = None
        self.total_ul_ll_bps = None
        self.individual_device_data = {}
        # per-client rx rate history collected over the run, for averaging
        self.client_dl_rates_A = {}
        self.client_dl_rates_B = {}
        # per-client RSSI readings (positive magnitude, e.g. 55 means -55 dBm), for averaging:
        # Reset alongside throughput samples for each traffic configuration / robot position.
        self.client_rssi_A = {}
        # per-client last seen rx drop % (LANforge reports it cumulatively, so the last value is kept);
        # reset with the samples above, used for devices whose endpoint is gone at report time.
        self.client_drop_A = {}
        # endpoint name -> {'port': '1.65.wlan0', 'tos': 'VO'}, filled while monitoring and never reset,
        # so the multicast report can still place a device's samples after its endpoint is gone.
        self.mc_endp_port_map = {}

        # AP information import the module
        if self.ap_read and self.ap_module is not None:
            ap_module = importlib.import_module(self.ap_module)
            self.ap = ap_module.create_ap_obj(
                ap_test_mode=self.ap_test_mode,
                ap_ip=self.ap_ip,
                ap_user=self.ap_user,
                ap_passwd=self.ap_passwd,
                ap_scheme=self.ap_scheme,
                ap_serial_port=self.ap_serial_port,
                ap_ssh_port=self.ap_ssh_port,
                ap_telnet_port=self.ap_telnet_port,
                ap_serial_baud=self.ap_serial_baud,
                ap_if_2g=self.ap_if_2g,
                ap_if_5g=self.ap_if_5g,
                ap_if_6g=self.ap_if_6g,
                ap_report_dir=self.ap_report_dir,
                ap_file=self.ap_file,
                ap_band_list=self.ap_band_list)

            # this is needed to access the methods of the imported object
            self.ap.say_hi()

        else:
            logger.debug("self.ap_read set to True and self.module is None, will set self.ap_read to False")
            self.ap_read = False

        dur = self.duration_time_to_seconds(self.test_duration)

        if self.polling_interval_seconds > dur + 1:
            logger.info(f"Polling interval {self.polling_interval_seconds} is greater than test duration {dur}. Setting polling interval to {dur - 1} seconds.")
            self.polling_interval_seconds = dur - 1

        # Full spread-sheet data
        if self.outfile is not None:
            results = self.outfile[:-4]
            results = results + "-results.csv"
            self.csv_results_file = open(results, "w")
            self.csv_results_writer = csv.writer(
                self.csv_results_file, delimiter=",")

        # Add robot test parameters
        if rotation:
            self.rotation_list = rotation.split(',')
        else:
            self.rotation_list = None
        self.robo_test = robot_test
        # Band steering parameters
        self.do_bandsteering = do_bandsteering
        # A robot run has 3 options:
        #   Per point (measurement_mode 'per_point'): stop and measure at each point.
        #   Continuous (measurement_mode 'continuous'): keep the multicast traffic running the whole time the robot
        #     drives the route (repeated cycles times) instead of stopping to measure at each point.
        #   Band steering (do_bandsteering): continuous plus BSSID tracking and the BSSID-change graph.
        self.measurement_mode = measurement_mode
        self.is_continuous_run = do_bandsteering or (robot_test and measurement_mode == "continuous")
        self.cycles = cycles
        self.bssids = bssids.split(",") if bssids else []
        if self.robo_test:
            self.coordinate_list = coordinate.split(',')
            self.robo_ip = robot_ip
            self.robot_obj = RobotClass(robo_ip=self.robo_ip, angle_list=self.rotation_list)

            # self.robot_obj = RobotClass() # Fake Server Testing
            base_dir = os.path.dirname(os.path.dirname(self.result_dir))
            nav_data = os.path.join(base_dir, 'nav_data.json')
            with open(nav_data, "w") as file:
                json.dump({}, file)

            # self.robot_obj.robo_ip = f"{self.robo_ip}" # Fake Server Testing
            self.robot_obj.ip = self.ip
            self.robot_obj.nav_data_path = nav_data
            self.robot_obj.result_directory = os.path.dirname(nav_data)
            self.robot_obj.runtime_dir = self.result_dir
            self.robot_obj.testname = self.test_name
            self.robot_obj.coordinate_list = self.coordinate_list
            self.robot_obj.time_to_reach = duration_to_skip
            self.robot_obj.total_cycles = self.cycles
            self.robot_test_data = {}
            self.multicast_robot_results = {}
        self.test_stopped_user = False

        # if it is a dataplane test the side_a is not None and an ethernet port
        # if side_a is None then side_a is radios
        if not self.dataplane:
            # Use existing station list is similiar to no rebuild
            if self.use_existing_station_lists:
                station_profile = self.new_station_profile()
                for existing_station_list in self.existing_station_lists:
                    station_profile.station_names.append(existing_station_list)

                self.station_profiles.append(station_profile)
            for (
                    _radio_,
                    ssid_,
                    ssid_password_,
                    ssid_security_,
                    mode_,
                    enable_flags_,
                    reset_port_enable_,
                    reset_port_time_min_,
                    reset_port_time_max_,
                    key_mgmt_,
                    pairwise_,
                    group_,
                    psk_,
                    wep_key_,
                    ca_cert_,
                    eap_,
                    identity_,
                    anonymous_identity_,
                    phase1_,
                    phase2_,
                    passwd_,
                    pin_,
                    pac_file_,
                    private_key_,
                    pk_password_,
                    hessid_,
                    realm_,
                    client_cert_,
                    imsi_,
                    milenage_,
                    domain_,
                    roaming_consortium_,
                    venue_group_,
                    network_type_,
                    ipaddr_type_avail_,
                    network_auth_type_,
                    anqp_3gpp_cell_net_,
                    ieee80211w_) in zip(
                    self.radio_name_list,
                    self.ssid_list,
                    self.ssid_password_list,
                    self.ssid_security_list,
                    self.wifi_mode_list,
                    self.enable_flags_list,
                    self.reset_port_enable_list,
                    self.reset_port_time_min_list,
                    self.reset_port_time_max_list,
                    self.key_mgmt_list,
                    self.pairwise_list,
                    self.group_list,
                    self.psk_list,
                    self.wep_key_list,
                    self.ca_cert_list,
                    self.eap_list,
                    self.identity_list,
                    self.anonymous_identity_list,
                    self.phase1_list,
                    self.phase2_list,
                    self.passwd_list,
                    self.pin_list,
                    self.pac_file_list,
                    self.private_key_list,
                    self.pk_password_list,
                    self.hessid_list,
                    self.realm_list,
                    self.client_cert_list,
                    self.imsi_list,
                    self.milenage_list,
                    self.domain_list,
                    self.roaming_consortium_list,
                    self.venue_group_list,
                    self.network_type_list,
                    self.ipaddr_type_avail_list,
                    self.network_auth_type_list,
                    self.anqp_3gpp_cell_net_list,
                    self.ieee80211w_list
            ):
                station_profile = self.new_station_profile()
                station_profile.lfclient_url = self.lfclient_url
                station_profile.ssid = ssid_
                station_profile.ssid_pass = ssid_password_
                station_profile.security = ssid_security_
                station_profile.number_template = self.number_template
                station_profile.mode = mode_
                station_profile.desired_add_sta_flags = enable_flags_.copy()
                station_profile.desired_add_sta_flags_mask = enable_flags_.copy()

                # set_wifi_extra
                if key_mgmt_ != '[BLANK]':
                    station_profile.set_wifi_extra(key_mgmt=key_mgmt_,
                                                   pairwise=pairwise_,
                                                   group=group_,
                                                   psk=psk_,
                                                   wep_key=wep_key_,
                                                   ca_cert=ca_cert_,
                                                   eap=eap_,
                                                   identity=identity_,
                                                   anonymous_identity=anonymous_identity_,
                                                   phase1=phase1_,
                                                   phase2=phase2_,
                                                   passwd=passwd_,
                                                   pin=pin_,
                                                   pac_file=pac_file_,
                                                   private_key=private_key_,
                                                   pk_password=pk_password_,
                                                   hessid=hessid_,
                                                   realm=realm_,
                                                   client_cert=client_cert_,
                                                   imsi=imsi_,
                                                   milenage=milenage_,
                                                   domain=domain_,
                                                   roaming_consortium=roaming_consortium_,
                                                   venue_group=venue_group_,
                                                   network_type=network_type_,
                                                   ipaddr_type_avail=ipaddr_type_avail_,
                                                   network_auth_type=network_auth_type_,
                                                   anqp_3gpp_cell_net=anqp_3gpp_cell_net_)

                    # Configure protected management frames (PMF)
                    if ieee80211w_.lower() == 'disabled':
                        station_profile.set_command_param("add_sta", "ieee80211w", 0)
                    elif ieee80211w_.lower() == 'required':
                        station_profile.set_command_param("add_sta", "ieee80211w", 2)
                    else:
                        # may want to set an error if not optional yet for now default to optional
                        station_profile.set_command_param("add_sta", "ieee80211w", 1)

                # place the enable and disable flags
                # station_profile.desired_add_sta_flags = self.enable_flags
                # station_profile.desired_add_sta_flags_mask = self.enable_flags
                test_duration_sec = self.duration_time_to_seconds(self.test_duration)
                reset_port_min_time_sec = self.duration_time_to_seconds(reset_port_time_min_)
                reset_port_max_time_sec = self.duration_time_to_seconds(reset_port_time_max_)

                station_profile.set_reset_extra(reset_port_enable=reset_port_enable_,
                                                test_duration=test_duration_sec,
                                                reset_port_min_time=reset_port_min_time_sec,
                                                reset_port_max_time=reset_port_max_time_sec)
                self.station_profiles.append(station_profile)

        else:
            # Dataplane style test
            #
            # No need to create anything, as this assumes both test ports created,
            # rather than just 'side_b'
            self.station_names_list = [self.side_a]

        self.multicast_profile.host = self.lfclient_host
        self.cx_profile.host = self.lfclient_host
        self.cx_profile.port = self.lfclient_port
        self.cx_profile.name_prefix = self.name_prefix

        self.lf_endps = None
        self.udp_endps = None
        self.tcp_endps = None

    def _set_ports_up(self):
        """Set all test ports up.

        NOTE: This assumes the 'build()' function has successfully completed.
              Gathering station names requires the stations to have already been
              created, given the design of the StationProfile logic.
        """
        logger.info(f"Admin up upstream port and station port(s): {self.gather_port_eids()}")

        # Admin up upstream port
        self.admin_up(self.side_b)

        # Admin up created station port(s)
        #
        # NOTE: Could use common 'self.station_names_list' here,
        #       but there's benefit to up'ing and logging
        #       created vs. existing stations separately
        for station_profile in self.station_profiles:
            for sta in station_profile.station_names:
                logger.debug(f"Admin up station {sta}")
                self.admin_up(sta)

        # Admin up existing station port(s)
        if self.use_existing_station_lists:
            for existing_station in self.existing_station_lists:
                logger.debug(f"Bringing up existing stations {existing_station}")
                self.admin_up(existing_station)

    def _wait_ports_connected(self) -> int:
        """Check that all test ports connect to the DUT.

        Check includes phantom state, admin state, and IPv4 configured.

        NOTE: This assumes the 'build()' function has successfully completed.
              Gathering station names requires the stations to have already been
              created, given the design of the StationProfile logic.

        Returns:
            int: 0 on success, non-zero on failure
        """
        success = self.wait_for_ip([self.side_b] + self.station_names_list,
                                   timeout_sec=self.wait_for_ip_sec)
        if success:
            logger.info("All ports connected successfully")
            if self.exit_on_ip_acquired:
                logger.info("Configured to exit on successful IPv4 configuration")
                exit(1)
        elif self.interopt_mode:
            logger.warning("Running in InterOp mode, ignoring IPv4 configuration failure and continuing")
        else:
            logger.critical("One or more test ports did not receive an IPv4 address "
                            f"in {self.wait_for_ip_sec} seconds")

        return 0 if success else -1

    def get_results_csv(self):
        # print("self.csv_results_file {}".format(self.csv_results_file.name))
        return self.csv_results_file.name

    # Find avg latency, jitter for connections using specified port.
    @staticmethod
    def to_number(value, default=0, ndigits=None):
        """Return a LANforge endpoint stat as a number, or `default` if empty/non-numeric."""
        try:
            number = float(str(value).strip())
        except (TypeError, ValueError):
            logger.debug("Expected a number for an endpoint stat, got {!r}; using {}".format(
                value, default))
            return default
        return round(number, ndigits) if ndigits is not None else int(number)

    def get_endp_stats_for_port(self, port_eid, endps):
        lat = 0
        jit = 0
        total_dl_rate = 0
        total_dl_rate_ll = 0
        total_dl_pkts_ll = 0
        dl_rx_drop_percent = 0
        total_ul_rate = 0
        total_ul_rate_ll = 0
        total_ul_pkts_ll = 0
        ul_rx_drop_percent = 0
        count = 0
        sta_name = 'no_station'

        eid = port_eid
        eid = self.name_to_eid(port_eid)
        if not self.dowebgui:
            # logger.info("endp-stats-for-port, port-eid: {}".format(port_eid))
            logger.debug(
                "eid: {eid}".format(eid=eid))

        # Convert all eid elements to strings
        eid[0] = str(eid[0])
        eid[1] = str(eid[1])
        eid[2] = str(eid[2])

        for endp in endps:
            # pprint(endp)
            if not self.dowebgui:
                pass
            eid_endp = endp["eid"].split(".")
            logger.debug(
                "Comparing eid:{eid} to endp-id {eid_endp}".format(eid=eid, eid_endp=eid_endp))
            # Look through all the endpoints (endps), to find the port the port_eid is using.
            # The port_eid that has the same Shelf, Resource, and Port as the eid_endp (looking at all the endps)
            # Then read the eid_endp to get the delay, jitter and rx rate
            # Note: the endp eid is shelf.resource.port.endp-id, the eid can be treated somewhat as
            # child class of port-eid , and look up the port the eid is using.
            if eid[0] == eid_endp[0] and eid[1] == eid_endp[1] and eid[2] == eid_endp[2]:
                lat += self.to_number(endp['delay'])
                jit += self.to_number(endp['jitter'])
                # lat += int(endp["delay"])
                # jit += int(endp["jitter"])
                name = endp["name"]
                logger.debug("endp name {name}".format(name=name))
                sta_name = name.replace('-A', '')
                # only the -A endpoint will be found

                count += 1
                logger.debug(
                    "Matched: name: {name} eid:{eid} to endp-id {eid_endp}".format(
                        name=name, eid=eid, eid_endp=eid_endp))
            else:
                name = endp["name"]
                logger.debug(
                    "No Match: name: {name} eid:{eid} to endp-id {eid_endp}".format(
                        name=name, eid=eid, eid_endp=eid_endp))

        if count > 1:
            lat = int(lat / count)
            jit = int(jit / count)

        # need to loop though again to find the upload and download per station
        # if the name matched
        for endp in endps:
            if sta_name in endp["name"]:
                name = endp["name"]
                if name.endswith("-A"):
                    logger.info("name has -A")

                    total_dl_rate += self.to_number(endp["rx rate"])

                    total_dl_rate_ll += self.to_number(endp["rx rate ll"])

                    total_dl_pkts_ll += self.to_number(endp["rx pkts ll"])

                    dl_rx_drop_percent = self.to_number(endp["rx drop %"], ndigits=2)

                # -B upload side
                else:
                    total_ul_rate += self.to_number(endp["rx rate"])

                    total_ul_rate_ll += self.to_number(endp["rx rate ll"])

                    total_ul_pkts_ll += self.to_number(endp["rx pkts ll"])

                    ul_rx_drop_percent = self.to_number(endp["rx drop %"], ndigits=2)

                    # total_ul_rate += int(endp["rx rate"])
                    # total_ul_rate_ll += int(endp["rx rate ll"])
                    # total_ul_pkts_ll += int(endp["rx pkts ll"])
                    # ul_rx_drop_percent = round(endp["rx drop %"], 2)

        return lat, jit, total_dl_rate, total_dl_rate_ll, total_dl_pkts_ll, dl_rx_drop_percent, total_ul_rate, total_ul_rate_ll, total_ul_pkts_ll, ul_rx_drop_percent

    # Query all endpoints to generate rx and other stats, returned
    # as an array of objects.
    def __get_rx_values(self):

        our_endps = {}
        endps = []

        total_ul = 0
        total_ul_ll = 0
        total_dl = 0
        total_dl_ll = 0
        # For multicast checking the alteast one tx and alteast one rx endpoint is there if not exiting
        if self.mtx_endps:
            available = self.monitor_endp_availability(self.mtx_endps)
            if not available:
                return False, endps, total_dl, total_ul, total_dl_ll, total_ul_ll
            endpoint = self.monitor_endp_availability(self.mrx_endps, return_endpoint_data=True)
            if not endpoint:
                return False, endps, total_dl, total_ul, total_dl_ll, total_ul_ll
        # Checking atleast one cx is there if not exiting
        else:
            available = self.monitor_cx_availability(self.cx_profile.get_cx_names())
            if not available:
                return False, endps, total_dl, total_ul, total_dl_ll, total_ul_ll
            endp_url = "endp?fields=name,eid,delay,jitter,rx+rate,rx+rate+ll,rx+bytes,rx+drop+%25,rx+pkts+ll,run"
            endp_list = self.json_get(endp_url, debug_=True)
            if not endp_list:
                logger.error(
                    "Failed to fetch endpoints. Received empty response.\n"
                    f"Requested URL: '{endp_url}'\n"
                    f"Response: {endp_list}")
                return False, endps, total_dl, total_ul, total_dl_ll, total_ul_ll
            endpoint = endp_list.get('endpoint', [])
            if isinstance(endpoint, dict):
                endpoint = [{endpoint['name']: endpoint}]

        # Multicast endpoints
        for e in self.multicast_profile.get_mc_names():
            our_endps[e] = e

        for endp_name in endpoint:
            logger.debug("endpoint: {}".format(endp_name))
            for item, endp_value in endp_name.items():
                if item in our_endps:
                    logger.debug(
                        "multicast endpoint: {item} value:\n".format(item=item))
                    logger.debug(endp_value)
                    for value_name, value in endp_value.items():
                        if value_name == 'rx rate':
                            if "-mrx-" in item:
                                total_dl += self.to_number(value)
                            else:
                                total_ul += self.to_number(value)
                        if value_name == 'rx rate ll':
                            if "-mrx-" in item:
                                total_dl_ll += self.to_number(value)
                            else:
                                total_ul_ll += self.to_number(value)

        # Unicast endpoints
        for e in self.cx_profile.created_endp.keys():
            our_endps[e] = e
        for endp_name in endpoint:
            for item, endp_value in endp_name.items():
                if item in our_endps:
                    endps.append(endp_value)
                    logger.debug(
                        "endpoint: {item} value:\n".format(item=item))
                    logger.debug(endp_value)

                    for value_name, value in endp_value.items():
                        if value_name == 'rx rate':
                            if item.endswith("-A"):
                                total_dl += self.to_number(value)
                            elif item.endswith("-B"):
                                total_ul += self.to_number(value)
                        if value_name == 'rx rate ll':
                            if item.endswith("-A"):
                                total_dl_ll += self.to_number(value)
                            elif item.endswith("-B"):
                                total_ul_ll += self.to_number(value)
        # logger.debug("total-dl: ", total_dl, " total-ul: ", total_ul, "\n")
        return True, endps, total_dl, total_ul, total_dl_ll, total_ul_ll
    # This script supports resetting ports, allowing one to test AP/controller under data load
    # while bouncing wifi stations.  Check here to see if we should reset
    # ports.

    def reset_port_check(self):
        for station_profile in self.station_profiles:
            if station_profile.reset_port_extra_data['reset_port_enable']:
                if not station_profile.reset_port_extra_data['reset_port_timer_started']:
                    logger.debug(
                        "reset_port_timer_started {}".format(
                            station_profile.reset_port_extra_data['reset_port_timer_started']))
                    logger.debug(
                        "reset_port_time_min: {}".format(
                            station_profile.reset_port_extra_data['reset_port_time_min']))
                    logger.debug(
                        "reset_port_time_max: {}".format(
                            station_profile.reset_port_extra_data['reset_port_time_max']))
                    station_profile.reset_port_extra_data['seconds_till_reset'] = random.randint(
                        station_profile.reset_port_extra_data['reset_port_time_min'],
                        station_profile.reset_port_extra_data['reset_port_time_max'])
                    station_profile.reset_port_extra_data['reset_port_timer_started'] = True
                    logger.debug(
                        "on radio {} seconds_till_reset {}".format(
                            station_profile.add_sta_data['radio'],
                            station_profile.reset_port_extra_data['seconds_till_reset']))
                else:
                    station_profile.reset_port_extra_data[
                        'seconds_till_reset'] = station_profile.reset_port_extra_data['seconds_till_reset'] - 1
                    logger.debug(
                        "radio: {} countdown seconds_till_reset {}".format(
                            station_profile.add_sta_data['radio'],
                            station_profile.reset_port_extra_data['seconds_till_reset']))
                    if ((
                            station_profile.reset_port_extra_data['seconds_till_reset'] <= 0)):
                        station_profile.reset_port_extra_data['reset_port_timer_started'] = False
                        port_to_reset = random.randint(
                            0, len(station_profile.station_names) - 1)
                        logger.debug(
                            "reset on radio {} station: {}".format(
                                station_profile.add_sta_data['radio'],
                                station_profile.station_names[port_to_reset]))
                        self.reset_port(
                            station_profile.station_names[port_to_reset])

    # Common code to generate timestamp for CSV files.
    def time_stamp(self):
        return time.strftime('%m_%d_%Y_%H_%M_%S',
                             time.localtime(self.epoch_time))
    # Time Constrains use for webGUI compatibility

    def get_time_stamp_local(self):
        return time.strftime('%Y-%m-%d-%H-%M-%S',
                             time.localtime(self.epoch_time))

    # Cleanup any older config that a previous run of this test may have
    # created.
    def pre_cleanup(self):
        '''
        self.cx_profile.cleanup_prefix()
        self.multicast_profile.cleanup_prefix()
        self.total_stas = 0
        for station_list in self.station_lists:
            for sta in station_list:
                self.rm_port(sta, check_exists=True)
                self.total_stas += 1
        '''
        cleanup = lf_cleanup.lf_clean(
            host=self.lfclient_host, port=self.lfclient_port, resource='all')
        cleanup.sanitize_all()
        # Make sure they are gone
        count = 0
        while count < 10:
            more = False
            for station_list in self.station_lists:
                for sta in station_list:
                    rv = self.rm_port(sta, check_exists=True)
                    if rv:
                        more = True
            if not more:
                break
            count += 1
            time.sleep(5)

    def gather_port_eids(self) -> list:
        """Query test object for list of ports used in test.

        This includes the both the station(s) and the upstream.

        NOTE: This assumes the 'build()' function has successfully completed.
              Gathering station names requires the stations to have already been
              created, given the design of the StationProfile logic.
        """
        rv = [self.side_b]

        for station_profile in self.station_profiles:
            rv = rv + station_profile.station_names

        return rv

    # Create stations and connections/endpoints.  If rebuild is true, then
    # only update connections/endpoints.
    def build(self, rebuild=False):
        index = 0
        self.station_count = 0
        self.udp_endps = []
        self.tcp_endps = []
        self.eth_endps = []

        if rebuild:
            # if we are just re-applying new cx values, then no need to rebuild
            # stations, so allow skipping it.
            # Do clean cx lists so that when we re-apply them we get same endp name
            # as we had previously
            # logger.info("rebuild: Clearing cx profile lists.\n")
            self.cx_profile.clean_cx_lists()
            self.multicast_profile.clean_mc_lists()

        if self.dataplane:
            for etype in self.endp_types:
                for _tos in self.tos:
                    logger.info(
                        "Creating connections for endpoint type: %s TOS: %s  cx-count: %s" %
                        (etype, _tos, self.cx_profile.get_cx_count()))
                    # use brackes on [self.side_a] to make it a list
                    these_cx, these_endp = self.cx_profile.create(
                        endp_type=etype, side_a=[
                            self.side_a], side_b=self.side_b, sleep_time=0, tos=_tos)
                    if etype == "lf_udp" or etype == "lf_udp6":
                        self.udp_endps = self.udp_endps + these_endp
                    elif etype == "lf":
                        self.lf_endps = self.eth_endps + these_endp
                    else:
                        self.tcp_endps = self.tcp_endps + these_endp
                    # after we create cxs, append to global variable
                    self.cx_names.append(these_cx)

        else:
            # TODO for multicast when using single station there needs to be an interop mode
            # with a single transmitter for all of the multi-cast
            for etype in self.endp_types:
                # TODO multi cast build each type only once
                if etype == "mc_udp" or etype == "mc_udp6":
                    # TODO add multicast to name be passed in
                    for _tos in self.tos:
                        logger.info("Creating Multicast upstream connections for endpoint type:  {etype} TOS: {tos}".format(
                            etype=etype, tos=_tos))
                        self.multicast_profile.create_mc_tx(
                            etype, self.side_b, tos=_tos, add_tos_to_name=True)
            self.mtx_endps = set(self.multicast_profile.get_mc_names())
            logger.info("Creating test station port(s)")
            # For real + virtual or existing + virtual combinations, the first
            # station profile represents the real/existing stations. Only the
            # remaining profiles are used to create virtual stations, so skip
            # station creation for i == 0 when using existing station lists.
            for i, station_profile in enumerate(self.station_profiles):
                if not rebuild and (not self.use_existing_station_lists or self.use_existing_station_lists and i != 0):
                    station_profile.use_security(
                        station_profile.security,
                        station_profile.ssid,
                        station_profile.ssid_pass)
                    station_profile.set_number_template(
                        station_profile.number_template)
                    logger.debug(f"Creating station port(s) on radio {self.radio_name_list[index]}")

                    station_profile.create(
                        radio=self.radio_name_list[index],
                        sta_names_=self.station_lists[index],
                        debug=self.debug,
                        sleep_time=0)
                    self.virtual_station_names.update(station_profile.station_names)
                    index += 1

                self.station_count += len(station_profile.station_names)

                # Build/update connection types
                # TODO build multicast once for each endp type
                for etype in self.endp_types:
                    # TODO multi cast build each type only once
                    if etype == "mc_udp" or etype == "mc_udp6":
                        # TODO add multicast to name be passed in
                        for _tos in self.tos:
                            logger.info("Creating Multicast connections for endpoint type:  {etype} TOS: {tos}".format(
                                etype=etype, tos=_tos))
                            self.multicast_profile.create_mc_rx(
                                etype, side_rx=station_profile.station_names, tos=_tos, add_tos_to_name=True)

                # Multicast needs to have only one tx endpt, if only one profile needed
                for etype in self.endp_types:
                    if etype == "lf_udp" or etype == "lf_udp6" or etype == "lf_tcp" or etype == "lf_tcp6":
                        for _tos in self.tos:
                            logger.info("Creating connections for endpoint type: {etype} TOS: {tos}  cx-count: {cx_count}".format(
                                etype=etype, tos=_tos, cx_count=self.cx_profile.get_cx_count()))
                            these_cx, these_endp = self.cx_profile.create(
                                endp_type=etype, side_a=station_profile.station_names, side_b=self.side_b, sleep_time=0, tos=_tos, add_tos_to_name=True)
                            if etype == "lf_udp" or etype == "lf_udp6":
                                self.udp_endps = self.udp_endps + these_endp
                            else:
                                self.tcp_endps = self.tcp_endps + these_endp
                            # after we create the cxs, append to global
                            self.cx_names.append(these_cx)
            # for getting only the rx endpoints in the case of multicast
            if self.mtx_endps:
                for endp in self.multicast_profile.get_mc_names():
                    if endp not in self.mtx_endps:
                        self.mrx_endps.add(endp)

        self.cx_count = self.cx_profile.get_cx_count()

        # Generate list of all stations, both created and existing
        #
        # Both are stored in 'self.station_profiles', but only
        # the 'station_names' field is really valid for the existing
        # stations profile
        for station_profile in self.station_profiles:
            self.station_names_list.extend(station_profile.station_names)

        # with changes that came in around 3/2025 the station_names_list was moved
        # from start to build, since test l3 can do a rebuild due to being able to run
        # multiple iterations thus the station list would grow there is a need
        # on build to remove duplicates
        self.station_names_list = list(set(self.station_names_list))

        if self.dataplane:
            self._pass(
                "PASS: CX build finished: created/updated:  %s connections." %
                self.cx_count)
        else:
            self._pass(
                "PASS: Stations & CX build finished: created/updated: %s stations and %s connections." %
                (self.station_count, self.cx_count))

    def perform_robo_multicast(self, coordinate, rotation):
        """Run multicast test at specific coordinate and rotation, storing results with position data."""

        # Store current position information before starting test
        position_key = f"coord_{coordinate}_rot_{rotation if rotation is not None else ''}"

        logger.info(f"Starting multicast test at coordinate: {coordinate}, rotation: {rotation}")
        self.start(False, coordinate, rotation)

        logger.info("Test complete, stopping traffic")
        self.stop()

        self.webgui_finalize(coordinate, rotation)

        # Collect and store test results for this position
        self._collect_position_results(position_key, coordinate, rotation)

    def _collect_position_results(self, position_key, coordinate, rotation):
        if position_key not in self.multicast_robot_results:
            self.multicast_robot_results[position_key] = {
                "coordinate": coordinate,
                "rotation": rotation,
                "upstream": {},
                "stations": [],
                "summary": {},
            }

        url = "/endp/all?fields=name,tx+rate,rx+rate,rx+bytes,a/b,tos,eid,type,rx+drop+%25"
        endp_data = self.json_get(url, debug_=True)
        endpoints = {}

        if endp_data is None:
            logger.error(
                "Failed to fetch endpoint data. Received empty response.\n"
                f"Requested URL: '{url}'\n"
                f"Response: {endp_data}")
        elif "endpoint" not in endp_data:
            logger.error(
                "'endpoint' key not found in response.\n"
                f"Requested URL: '{url}'\n"
                f"Response: {endp_data}")
        else:
            endpoint_list = endp_data["endpoint"]
            if isinstance(endpoint_list, dict):
                endpoint_list = [{endpoint_list['name']: endpoint_list}]
            current_run_endp_names = self.mtx_endps | self.mrx_endps
            for endp_item in endpoint_list:
                for name, info in endp_item.items():
                    # Only this run's endpoints; leftovers from earlier runs would be counted as extra stations
                    if name in current_run_endp_names:
                        endpoints[name] = info

        eth_tx_total = 0
        sta_rx_total = 0
        stations_data = []

        for name, info in endpoints.items():
            if "MLT-mrx-" in name:
                last_reported_rate = info.get("rx rate", 0)
                rx_rate = self._average_client_value(self.client_dl_rates_A, name, last_reported_rate)
                rx_bytes = info.get("rx bytes", 0)
                drop_percent = info.get("rx drop %", 0.0)
                sta_rx_total += rx_rate if isinstance(rx_rate, (int, float)) else 0
                stations_data.append({
                    "station": name,
                    "port": self._mc_endp_port(name, info.get("eid")),
                    "tos": info.get("tos") or name.split('-')[2],      # MLT-mrx-<tos>-<port>-<n>
                    "rx_rate_mbps": self._bps_to_mbps(rx_rate),
                    "rx_bytes": rx_bytes,
                    "drop_percent": drop_percent,
                    "coordinate": coordinate,
                    "rotation": rotation,
                })
            elif "MLT-mtx-" in name:
                last_reported_rate = info.get("tx rate", 0)
                tx_rate = self._average_client_value(self.client_dl_rates_B, name, last_reported_rate)
                tx_bytes = info.get("tx bytes", 0)
                drop_percent = info.get("tx drop %", 0.0)
                eth_tx_total += tx_rate if isinstance(tx_rate, (int, float)) else 0
                upstream_data = {
                    "endpoint": name,
                    "tx_rate_mbps": self._bps_to_mbps(tx_rate),
                    "tx_bytes": tx_bytes,
                    "drop_percent": drop_percent,
                    "coordinate": coordinate,
                    "rotation": rotation,
                }
                self.multicast_robot_results[position_key]["upstream"] = upstream_data

        total_tx_rate_mbps = self._bps_to_mbps(eth_tx_total)
        total_rx_rate_mbps = self._bps_to_mbps(sta_rx_total)
        avg_drop = (
            sum([s["drop_percent"] for s in stations_data]) / len(stations_data)
            if stations_data else 0.0
        )

        summary = {
            "coordinate": coordinate,
            "rotation": rotation,
            "total_tx_rate_mbps": total_tx_rate_mbps,
            "total_rx_rate_mbps": total_rx_rate_mbps,
            "average_drop_percent": round(avg_drop, 2),
            "endpoint_count": len(stations_data),
            "timestamp": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        }

        # Average RSSI over this position (collected by the monitor loop), for the robot multicast report
        for station in stations_data:
            rssi = self._average_client_value(self.client_rssi_A, station["station"], None)
            station["rssi"] = round(rssi, 2) if rssi is not None else None

        # Devices the test started with but whose endpoint is not in this position's data still get a
        # report row, from this position's samples or zeros. They are left out of the summary totals
        # and robot_station_data.csv so those stay as before. Checked per device and TOS, like the
        # normal multicast report.
        reported = {(station["port"], station["tos"]) for station in stations_data}
        missing_stations = []
        for port_eid in self.station_names_list:
            for tos in self.tos:
                if (port_eid, tos) in reported:
                    continue
                endp_names, avg_dl_bps, avg_rssi, last_drop = self._multicast_samples(port_eid, tos)
                missing_stations.append({
                    "station": endp_names[0] if endp_names else port_eid,
                    "port": port_eid,
                    "tos": tos,
                    "rx_rate_mbps": self._bps_to_mbps(avg_dl_bps) if avg_dl_bps is not None else 0.0,
                    "rx_bytes": 0,
                    "drop_percent": last_drop if last_drop is not None else "NA",
                    "coordinate": coordinate,
                    "rotation": rotation,
                    "rssi": avg_rssi,
                })

        self.multicast_robot_results[position_key]["stations"] = stations_data + missing_stations
        self.multicast_robot_results[position_key]["summary"] = summary

        json_filename = os.path.join(self.result_dir, "test_l3_robot_multicast_detailed.json")
        with open(json_filename, "w") as jsonfile:
            json.dump(self.multicast_robot_results, jsonfile, indent=2, default=str)
        logger.info(f"[RobotTest] Updated detailed JSON: {json_filename}")

        coord_csv = os.path.join(
            self.result_dir, f"overall_multicast_throughput_{coordinate}.csv"
        )

        write_header = not os.path.exists(coord_csv)
        with open(coord_csv, "a") as f:
            if write_header:
                f.write(
                    "coordinate,rotation,total_tx_rate_mbps,total_rx_rate_mbps,average_drop_percent,endpoint_count,timestamp\n"
                )
            f.write(
                f"{coordinate},{rotation},{total_tx_rate_mbps},{total_rx_rate_mbps},{avg_drop:.2f},{len(stations_data)},{summary['timestamp']}\n"
            )

        self._write_robot_station_csv(stations_data, summary["timestamp"])

        logger.info(
            f"[RobotTest] Coord={coordinate}, Rot={rotation}, Stations={len(stations_data)}, Avg Throughput={total_rx_rate_mbps} Mbps"
        )

    def _write_robot_station_csv(self, stations_data, timestamp):
        """
        Write per-station multicast RX results (Wi-Fi side) into a separate CSV file.
        """
        if not stations_data:
            return

        station_csv = os.path.join(self.result_dir, "robot_station_data.csv")
        write_header = not os.path.exists(station_csv)
        # Append station data to CSV
        with open(station_csv, "a") as f:
            if write_header:
                f.write("coordinate,rotation,station,rx_rate_mbps,rx_bytes,drop_percent,timestamp\n")
            for st in stations_data:
                f.write(
                    f"{st['coordinate']},{st['rotation']},{st['station']},"
                    f"{st['rx_rate_mbps']},{st['rx_bytes']},{st['drop_percent']},{timestamp}\n"
                )

    def perform_robo(self):
        """Main robot test execution with coordinate and rotation iteration."""

        self.robot_rotation_enabled = (hasattr(self, 'rotation_list') and self.rotation_list)

        # Iterate through all coordinates
        for coord_index, coordinate in enumerate(self.coordinate_list):
            logger.info(f"Moving to coordinate {coord_index}: {coordinate}")

            pause_coord, test_stopped_by_user = self.robot_obj.wait_for_battery(self.stop)
            if test_stopped_by_user:
                logger.info("Test stopped by user, exiting...")
                break

            # Move robot to coordinate
            robo_moved, abort = self.robot_obj.move_to_coordinate(coordinate)
            # stopped by the user (or the robot stopped responding) while driving
            if abort:
                logger.info("Robot move aborted, exiting without moving to the other coordinates ...")
                # tell the WebGUI the robot run is over (Test_status Aborted in nav_data.json)
                self.robot_obj.update_nav_data_for_all_cxs_stopped()
                break

            if robo_moved:
                logger.info(f"Successfully moved to coordinate {coordinate}")
                if not self.robot_rotation_enabled:
                    # No rotation mode - run test once at this coordinate
                    self.perform_robo_multicast(coordinate=coordinate, rotation=None)
                else:
                    # Rotation mode - run test at each rotation angle
                    for angle_index, rotation_angle in enumerate(self.rotation_list):
                        pause_coord, test_stopped_by_user = self.robot_obj.wait_for_battery(self.stop)
                        if test_stopped_by_user:
                            logger.info("Test stopped by user, exiting...")
                            break
                        logger.info(f"Rotating to angle {angle_index}: {rotation_angle} degrees")

                        robo_rotated = self.robot_obj.rotate_angle(rotation_angle)

                        if robo_rotated:
                            logger.info(f"Successfully rotated to {rotation_angle} degrees")
                            self.perform_robo_multicast(coordinate=coordinate, rotation=rotation_angle)
                            if self.need_endps_stopped:
                                logger.info("Required endpoints stopped, exiting without performing other rotations ...")
                                self.robot_obj.update_nav_data_for_all_cxs_stopped()
                                break
                        else:
                            logger.error(f"Failed to rotate to angle {rotation_angle} at coordinate {coordinate}")
                if self.need_endps_stopped:
                    logger.info("Required endpoints stopped, exiting without moving to the other coordinates ...")
                    self.robot_obj.update_nav_data_for_all_cxs_stopped()
                    break
            else:
                logger.error(f"Failed to move to coordinate {coordinate}")

        # Generate final report after all tests
        self._generate_robot_test_report()

    def _generate_robot_test_report(self):
        """Generate comprehensive report of all robot test results."""

        if not self.multicast_robot_results:
            logger.warning("No robot test results to report")
            return

        # Create CSV report
        csv_filename = f"{self.outfile[:-4]}_robot_multicast_results.csv"
        with open(csv_filename, 'w', newline='') as csvfile:
            fieldnames = [
                'position_key', 'coordinate', 'rotation',
                'total_tx_rate_mbps', 'total_rx_rate_mbps',
                'average_drop_percent', 'endpoint_count'
            ]
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            # write each position's summary
            for position_key, result_data in self.multicast_robot_results.items():
                test_data = result_data.get('summary', {})
                writer.writerow({
                    'position_key': position_key,
                    'coordinate': test_data.get('coordinate', ''),
                    'rotation': test_data.get('rotation', ''),
                    'total_tx_rate_mbps': test_data.get('total_tx_rate_mbps', 0),
                    'total_rx_rate_mbps': test_data.get('total_rx_rate_mbps', 0),
                    'average_drop_percent': test_data.get('average_drop_percent', 0),
                    'endpoint_count': test_data.get('endpoint_count', 0),
                })

        logger.info(f"Robot test report generated: {csv_filename}")

    def perform_bandsteering(self):
        """
        Execute the band steering test workflow.

        This method is invoked for a continuous robot run (band steering or measurement mode 'continuous').
        It retrieves a list of predefined coordinates and iteratively moves the robot
        through each coordinate while continuously monitoring network performance
        metrics (uplink/downlink throughput, PDU stats, attenuation, etc.).

        Returns:
            int: Returns 0 upon completion of the band steering workflow.

        Notes:
            - The test can be interrupted by the user at any stage.
            - Monitoring is continuously performed during battery wait and movement.
            - If the robot fails to move to a coordinate, it skips to the next one.
        """
        test_stopped_by_user = False

        cycle_coords = self.robot_obj.get_coordinates_list()
        if (len(cycle_coords) == 0):
            logger.info("Exiting test")
            # tell the WebGUI the robot run is over (Test_status Aborted in nav_data.json)
            self.robot_obj.update_nav_data_for_all_cxs_stopped()
            exit(1)
        self.robot_obj.do_bandsteering = True
        available, ul, dl, ul_pdu_str, dl_pdu_str, atten_val, ul_pdu, dl_pdu, passes, expected_passes, coordinate, rotation = self.start()
        if not available:
            logger.warning("Endpoint data not available, so not going to monitor and skipping band steering test.")
            return 0
        # the bandsteering_start_time is used to calculate the actual test duration as we call the monitor multiple times unlike others
        self.bandsteering_start_time = datetime.datetime.now()
        for coordinate in cycle_coords:
            if test_stopped_by_user:
                break
            # Check for battery status before moving to next coordinate
            if_paused, test_stopped_by_user, test_data = self.robot_obj.wait_for_battery(monitor_function=lambda: self.monitor(ul, dl, ul_pdu_str, dl_pdu_str, atten_val, coordinate, rotation))
            # If test is stopped by user during battery wait
            if test_stopped_by_user:
                break
            if self.need_endps_stopped:
                logger.info("Required endpoints stopped, exiting band steering test ...")
                self.actual_test_duration_display = self.format_duration(datetime.datetime.now() - self.bandsteering_start_time)
                break
            robo_moved, abort, test_data = self.robot_obj.move_to_coordinate(coordinate, monitor_function=lambda: self.monitor(ul, dl, ul_pdu_str, dl_pdu_str, atten_val, coordinate, rotation))
            if robo_moved:
                logger.info("Reached the coordinate {}".format(coordinate))
            # If robot failed to reach the coordinate
            if abort:
                break
            if self.need_endps_stopped:
                logger.info("Required endpoints stopped, exiting band steering test ...")
                self.actual_test_duration_display = self.format_duration(datetime.datetime.now() - self.bandsteering_start_time)
                break
            if not robo_moved:
                continue
        self.process_port_interval_statistics(self.total_dl_bps, self.total_ul_bps, self.total_dl_ll_bps, self.total_ul_ll_bps,
                                              ul, dl, ul_pdu_str, dl_pdu_str, ul_pdu, dl_pdu, atten_val, passes, expected_passes)
        # total_dl_bps,total_ul_bps,total_dl_ll
        return 0

    def l3_endp_port_data(self, tos):
        """
        Args:
            tos (str): Type of Service (TOS) value to filter endpoints.

        Returns:
            dict: Collected client data for the given TOS, including clients,
                uplink/downlink rates, resource aliases, and port signals.
        """
        port_url = 'port/all?fields=signal,signal'
        port_data = self.json_get(port_url, debug_=True)
        if not port_data:
            logger.error(
                "Failed to fetch port data. Received empty response.\n"
                f"Requested URL: '{port_url}'\n"
                f"Response: {port_data}")
            port_data = {}
        port_data.pop("handler", None)
        port_data.pop("uri", None)
        port_data.pop("warnings", None)

        # Gather resource data (only need hostname for alias)
        resource_url = 'resource/all?fields=eid,hostname'
        resource_data = self.json_get(resource_url, debug_=True)
        if not resource_data:
            logger.error(
                "Failed to fetch resource data. Received empty response.\n"
                f"Requested URL: '{resource_url}'\n"
                f"Response: {resource_data}")
            resource_data = {}
        resource_data.pop("handler", None)
        resource_data.pop("uri", None)
        if not self.dowebgui:
            logger.info("resource_data type: {dtype}".format(dtype=type(port_data)))

        # Handle single resource case
        if "resource" in resource_data.keys():
            resource_data["resources"] = [{'1.1': resource_data['resource']}]
            resource_data.pop("resource")

        # Gather endpoint data (name, tx/rx rate, a/b, tos, eid, type)
        endp_type_present = False
        endp_url = 'endp/all?fields=name,tx+rate,rx+rate,a/b,tos,eid,type,rx+drop+%25'
        endp_data = self.json_get(endp_url, debug_=True)
        if endp_data is not None:
            endp_type_present = True
        else:
            logger.info(
                "Consider upgrading to 5.4.7 + endp field type not supported in LANforge GUI version results for Multicast reversed in graphs and tables")
            endp_url = 'endp/all?fields=name,tx+rate,rx+rate,a/b,eid,rx+drop+%25'
            endp_data = self.json_get(endp_url, debug_=True)
            endp_type_present = False
        if not endp_data:
            logger.error(
                "Failed to fetch endpoint data. Received empty response.\n"
                f"Requested URL: '{endp_url}'\n"
                f"Response: {endp_data}")
            endp_data = {}
        endp_data.pop("handler", None)
        endp_data.pop("uri", None)

        # Initialize lists for the single TOS
        clients_A = []
        tos_ul_A = []
        tos_dl_A = []
        resource_alias_A = []
        port_signal_A = []
        port_A = []
        drop_A = []

        clients_B = []
        tos_ul_B = []
        tos_dl_B = []
        resource_alias_B = []
        port_signal_B = []

        endpoint = endp_data.get('endpoint', [])
        if isinstance(endpoint, dict):
            endp_data['endpoint'] = [{endpoint['name']: endpoint}]

        # Only take endpoints created by this test, so we skip other tests' endpoints (e.g. QoS).
        current_run_endp_names = set(self.tcp_endps) | set(self.udp_endps) | self.mtx_endps | self.mrx_endps

        for endp in endp_data.get('endpoint', []):
            endp_key = list(endp.keys())[0]
            endp_info = endp[endp_key]

            if endp_info.get('name') not in current_run_endp_names:
                continue

            # Process only if TOS matches or name contains TOS for non-Mcast types
            if (endp_type_present and endp_info['type'] == 'Mcast' and endp_info['tos'] == tos) or \
                (endp_type_present and endp_info['type'] in ['LF/TCP', 'LF/UDP'] and endp_info['tos'] == tos) or \
                    (not endp_type_present and tos in endp_info['name']):

                eid_value = endp_info.get('eid')
                if not eid_value:
                    logger.warning(
                        "Endpoint '%s' has eid=%r in the API response (port likely down/reconnecting); skipping this endpoint.",
                        endp_info.get('name', endp_key), eid_value)
                    continue

                # Resource lookup (for alias)
                eid_shelf, eid_resource = self.name_to_eid(eid_value)[:2]
                eid_tmp_resource = f"{eid_shelf}.{eid_resource}"
                alias = 'NA'
                for res in resource_data.get('resources', []):
                    res_key = list(res.keys())[0]
                    if res_key == eid_tmp_resource:
                        # resource_found = True
                        alias = self.create_resource_alias(
                            eid=res[res_key]['eid'],
                            host=res[res_key]['hostname'],
                            hw_version='',
                            kernel='')
                        break

                # Port lookup (for signal)
                eid_info = endp_info['name'].split('-')
                eid_tmp_port = f"{eid_tmp_resource}.{eid_info[3 if endp_type_present and endp_info['type'] == 'Mcast' else 1]}"
                signal = 'NA'
                for port in port_data.get('interfaces', []):
                    port_key = list(port.keys())[0]
                    if port_key == eid_tmp_port:
                        # LANforge reports signal either as "-37 dBm" or as "-25"; keep only the number
                        signal, _ = self.normalize_signal_channel(port[port_key])
                        break

                if endp_type_present and endp_info['type'] == 'Mcast':
                    if endp_info['a/b'] == "B":
                        clients_A.append(endp_info['name'])
                        tos_ul_A.append(endp_info["tx rate"])
                        tos_dl_A.append(endp_info["rx rate"])
                        resource_alias_A.append(alias)
                        port_signal_A.append(signal)
                        port_A.append(eid_tmp_port)
                        drop_A.append(endp_info.get("rx drop %"))
                    elif endp_info['a/b'] == "A":
                        clients_B.append(endp_info['name'])
                        tos_dl_B.append(endp_info["tx rate"])
                        tos_ul_B.append(endp_info["rx rate"])
                        resource_alias_B.append(alias)
                        port_signal_B.append(signal)
                else:  # Covers LF/TCP, LF/UDP, or no type field
                    if endp_info['a/b'] == "A":
                        clients_A.append(endp_info['name'])
                        tos_ul_A.append(endp_info["tx rate"])
                        tos_dl_A.append(endp_info["rx rate"])
                        resource_alias_A.append(alias)
                        port_signal_A.append(signal)
                        port_A.append(eid_tmp_port)
                        drop_A.append(endp_info.get("rx drop %"))
                    elif endp_info['a/b'] == "B":
                        clients_B.append(endp_info['name'])
                        tos_dl_B.append(endp_info["tx rate"])
                        tos_ul_B.append(endp_info["rx rate"])
                        resource_alias_B.append(alias)
                        port_signal_B.append(signal)

        # Construct the client dictionary for the single TOS
        client_dict_A = {
            tos: {
                "clients_A": clients_A,
                "ul_A": tos_ul_A,
                "dl_A": tos_dl_A,
                "resource_alias_A": resource_alias_A,
                "port_signal_A": port_signal_A,
                "port_A": port_A,
                "drop_A": drop_A,
                "clients_B": clients_B,
                "ul_B": tos_ul_B,
                "dl_B": tos_dl_B,
                "resource_alias_B": resource_alias_B,
                "port_signal_B": port_signal_B,
            }
        }

        return client_dict_A

    def process_port_interval_statistics(self, total_dl_bps, total_ul_bps, total_dl_ll_bps, total_ul_ll_bps, ul, dl, ul_pdu_str,
                                         dl_pdu_str, ul_pdu, dl_pdu, atten_val, passes, expected_passes, print_pass=False):
        """
        Aggregate, process, and store per-interval port statistics for download and upload traffic.

        This method consolidates CSV data collected from multiple ports (EIDs), computes
        aggregated metrics per time interval, derives delta values between intervals,
        and generates summary CSV reports. It also records KPI and result summaries,
        and determines pass/fail status of the test.

        Args:
            total_dl_bps (float): Total download throughput (bps).
            total_ul_bps (float): Total upload throughput (bps).
            total_dl_ll_bps (float): Total download low-latency throughput.
            total_ul_ll_bps (float): Total upload low-latency throughput.
            ul (str/int): Configured uplink rate.
            dl (str/int): Configured downlink rate.
            ul_pdu_str (str): Uplink PDU size (string format).
            dl_pdu_str (str): Downlink PDU size (string format).
            ul_pdu (int): Uplink PDU size.
            dl_pdu (int): Downlink PDU size.
            atten_val (float): Attenuation value used during testing.
            passes (int): Number of successful test passes.
            expected_passes (int): Expected number of passes.
            print_pass (bool, optional): Whether to print pass message.

        Returns:
            None

        """
        # Write out download totals for each station
        # port_eids= self.gather_port_eids()
        # for port_eid in port_eids
        # Collecting Totals of all stations for all intervals for each collection period
        # TODO make all port csv files into one concatinated csv files
        # Create empty dataframe
        all_dl_ports_df = pd.DataFrame()
        port_eids = self.gather_port_eids()
        warnings = 0
        # if self.use_existing_station_lists:
        #    port_eids.extend(self.existing_station_lists.copy())

        for port_eid in port_eids:
            logger.debug("port files: {port_file}".format(
                port_file=self.dl_port_csv_files[port_eid]))
            name = self.dl_port_csv_files[port_eid].name
            logger.debug("name : {name}".format(name=name))
            df_dl_tmp = pd.read_csv(name)
            all_dl_ports_df = pd.concat(
                [all_dl_ports_df, df_dl_tmp], axis=0)

        all_dl_ports_file_name = self.outfile[:-4]
        all_dl_port_file_name = all_dl_ports_file_name + "-dl-all-eids.csv"
        all_dl_ports_df.to_csv(all_dl_port_file_name)

        # process "-dl-all-eids.csv to have per iteration loops deltas"
        all_dl_ports_df.to_csv(all_dl_port_file_name)

        # copy the above pandas dataframe (all_dl_ports_df)
        all_dl_ports_stations_df = all_dl_ports_df.copy(deep=True)
        # drop rows that have eth
        all_dl_ports_stations_df = all_dl_ports_stations_df[~all_dl_ports_stations_df['Name'].str.contains(
            'eth')]
        # logger.info(pformat(all_dl_ports_stations_df))

        # save to csv file
        all_dl_ports_stations_file_name = self.outfile[:-4]
        all_dl_port_stations_file_name = all_dl_ports_stations_file_name + \
            "-dl-all-eids-stations.csv"
        all_dl_ports_stations_df.to_csv(
            all_dl_port_stations_file_name)

        # we should be able to add the values for each eid
        # FutureWarning: Indexing with multiple keys need to make single [] to double [[]]
        # https://stackoverflow.com/questions/60999753/pandas-future-warning-indexing-with-multiple-keys
        all_dl_ports_stations_sum_df = all_dl_ports_stations_df.groupby(['Time epoch'])[['Rx-Mbps', 'Tx-Mbps', 'Rx-Latency', 'Rx-Jitter',
                                                                                         'Ul-Rx-Goodput-Mbps', 'Ul-Rx-Rate-ll-Mbps', 'Ul-Rx-Pkts-ll',
                                                                                         'Dl-Rx-Goodput-Mbps', 'Dl-Rx-Rate-ll-Mbps', 'Dl-Rx-Pkts-ll']].sum()
        all_dl_ports_stations_sum_file_name = self.outfile[:-4]
        all_dl_port_stations_sum_file_name = all_dl_ports_stations_sum_file_name + \
            "-dl-all-eids-sum-per-interval.csv"

        # add some calculations, will need some selectable graphs
        if not self.dowebgui:
            logger.info("all_dl_ports_stations_sum_df : {df}".format(
                df=all_dl_ports_stations_sum_df))

        if all_dl_ports_stations_sum_df.empty:
            logger.warning(
                "The dl (download) has no data check the AP connection or configuration")
            warnings += 1

        else:
            all_dl_ports_stations_sum_df['Rx-Mbps-Diff'] = all_dl_ports_stations_sum_df['Rx-Mbps'].diff()
            all_dl_ports_stations_sum_df['Tx-Mbps-Diff'] = all_dl_ports_stations_sum_df['Tx-Mbps'].diff()
            all_dl_ports_stations_sum_df['Rx-Latency-Diff'] = all_dl_ports_stations_sum_df['Rx-Latency'].diff()
            all_dl_ports_stations_sum_df['Rx-Jitter-Diff'] = all_dl_ports_stations_sum_df['Rx-Jitter'].diff()
            all_dl_ports_stations_sum_df['Ul-Rx-Goodput-Mbps-Diff'] = all_dl_ports_stations_sum_df['Ul-Rx-Goodput-Mbps'].diff()
            all_dl_ports_stations_sum_df['Ul-Rx-Rate-ll-Diff'] = all_dl_ports_stations_sum_df['Ul-Rx-Rate-ll-Mbps'].diff()
            all_dl_ports_stations_sum_df['Ul-Rx-Pkts-ll-Diff'] = all_dl_ports_stations_sum_df['Ul-Rx-Pkts-ll'].diff()
            all_dl_ports_stations_sum_df['Dl-Rx-Goodput-Mbps-Diff'] = all_dl_ports_stations_sum_df['Dl-Rx-Goodput-Mbps'].diff()
            all_dl_ports_stations_sum_df['Dl-Rx-Rate-ll-Diff'] = all_dl_ports_stations_sum_df['Dl-Rx-Rate-ll-Mbps'].diff()
            all_dl_ports_stations_sum_df['Dl-Rx-Pkts-ll-Diff'] = all_dl_ports_stations_sum_df['Dl-Rx-Pkts-ll'].diff()

        # write out the data
        all_dl_ports_stations_sum_df.to_csv(
            all_dl_port_stations_sum_file_name)

        # if there are multiple loops then delete the df
        del all_dl_ports_df

        if self.ap_read:
            # Consolidate all the ul ports into one file
            # Create empty dataframe
            all_ul_ports_df = pd.DataFrame()
            port_eids = self.gather_port_eids()

            for port_eid in port_eids:
                logger.debug("ul port files: {port_file}".format(
                    port_file=self.ul_port_csv_files[port_eid]))
                name = self.ul_port_csv_files[port_eid].name
                logger.debug("name : {name}".format(name=name))
                df_ul_tmp = pd.read_csv(name)
                all_ul_ports_df = pd.concat(
                    [all_ul_ports_df, df_ul_tmp], axis=0)

            all_ul_ports_file_name = self.outfile[:-4]
            all_ul_port_file_name = all_ul_ports_file_name + "-ul-all-eids.csv"
            all_ul_ports_df.to_csv(all_ul_port_file_name)

            # copy over all_ul_ports_df so as create a dataframe summ of the data for each iteration
            all_ul_ports_stations_df = all_ul_ports_df.copy(
                deep=True)
            # drop rows that have eth
            all_ul_ports_stations_df = all_ul_ports_stations_df[~all_ul_ports_stations_df['Name'].str.contains(
                'eth')]
            logger.info(pformat(all_ul_ports_stations_df))

            # save to csv
            all_ul_ports_stations_file_name = self.outfile[:-4]
            all_ul_ports_stations_file_name = all_ul_ports_stations_file_name + \
                "-ul-all-eids-stations.csv"
            all_ul_ports_stations_df.to_csv(
                all_ul_ports_stations_file_name)

            # we add all the values based on the epoch time
            # FutureWarning: Indexing with multiple keys need to make single [] to double [[]]
            # https://stackoverflow.com/questions/60999753/pandas-future-warning-indexing-with-multiple-keys
            all_ul_ports_stations_sum_df = all_dl_ports_stations_df.groupby(['Time epoch'])[['Rx-Mbps', 'Tx-Mbps', 'Rx-Latency', 'Rx-Jitter',
                                                                                             'Ul-Rx-Goodput-Mbps', 'Ul-Rx-Rate-ll-Mbps', 'Ul-Rx-Pkts-ll',
                                                                                             'Dl-Rx-Goodput-Mbps', 'Dl-Rx-Rate-ll-Mbps', 'Dl-Rx-Pkts-ll']].sum()
            all_ul_ports_stations_sum_file_name = self.outfile[:-4]
            all_ul_port_stations_sum_file_name = all_ul_ports_stations_sum_file_name + \
                "-ul-all-eids-sum-per-interval.csv"

            # add some calculations, will need some selectable graphs
            if all_ul_ports_stations_sum_df.empty:
                logger.warning(
                    "The ul (upload) has no data check the AP connection or configuration")
                warnings += 1
            else:
                all_ul_ports_stations_sum_df['Rx-Mbps-Diff'] = all_ul_ports_stations_sum_df['Rx-Mbps'].diff(
                )
                all_ul_ports_stations_sum_df['Tx-Mbps-Diff'] = all_ul_ports_stations_sum_df['Tx-Mbps'].diff(
                )
                all_ul_ports_stations_sum_df['Rx-Latency-Diff'] = all_ul_ports_stations_sum_df['Rx-Latency'].diff(
                )
                all_ul_ports_stations_sum_df['Rx-Jitter-Diff'] = all_ul_ports_stations_sum_df['Rx-Jitter'].diff(
                )
                all_ul_ports_stations_sum_df['Ul-Rx-Goodput-Mbps-Diff'] = all_ul_ports_stations_sum_df['Ul-Rx-Goodput-Mbps'].diff(
                )
                all_ul_ports_stations_sum_df['Ul-Rx-Rate-ll-Diff'] = all_ul_ports_stations_sum_df['Ul-Rx-Rate-ll-Mbps'].diff(
                )
                all_ul_ports_stations_sum_df['Ul-Rx-Pkts-ll-Diff'] = all_ul_ports_stations_sum_df['Ul-Rx-Pkts-ll'].diff(
                )
                all_ul_ports_stations_sum_df['Dl-Rx-Goodput-Mbps-Diff'] = all_ul_ports_stations_sum_df['Dl-Rx-Goodput-Mbps'].diff(
                )
                all_ul_ports_stations_sum_df['Dl-Rx-Rate-ll-Diff'] = all_ul_ports_stations_sum_df['Dl-Rx-Rate-ll-Mbps'].diff(
                )
                all_ul_ports_stations_sum_df['Dl-Rx-Pkts-ll-Diff'] = all_ul_ports_stations_sum_df['Dl-Rx-Pkts-ll'].diff(
                )

            # write out the data
            all_ul_ports_stations_sum_df.to_csv(
                all_ul_port_stations_sum_file_name)

            # if there are multiple loops then delete the df
            del all_ul_ports_df

        # At end of test step, record KPI into kpi.csv
        self.record_kpi_csv(
            len(self.station_names_list),
            ul,
            dl,
            ul_pdu_str,
            dl_pdu_str,
            atten_val,
            total_dl_bps,
            total_ul_bps,
            total_dl_ll_bps,
            total_ul_ll_bps)

        # At end of test step, record results information. This is
        self.record_results_total(
            len(self.station_names_list),
            ul,
            dl,
            ul_pdu_str,
            dl_pdu_str,
            atten_val,
            total_dl_bps,
            total_ul_bps,
            total_dl_ll_bps,
            total_ul_ll_bps)

        # At end of test if requested store upload and download
        # stats  TODO add for AP
        # there is a specifi stop() method
        # Stop connections.
        # There is a specific stop
        # self.cx_profile.stop_cx()
        # self.multicast_profile.stop_mc()
        # TODO the passes and expected_passes are not checking anything
        if warnings > 0:
            self._fail(" Total warnings:  {warnings}.   Check logs for warnings,  check AP connection ".format(
                warnings=str(warnings)))

        if passes == expected_passes:
            # Sets the pass indication
            self._pass(
                "PASS: Requested-Rate: %s <-> %s  PDU: %s <-> %s   All tests passed" %
                (ul, dl, ul_pdu, dl_pdu), print_pass)

    def start(self, print_pass=False, coordinate=None, rotation=None, checkpoint_event=None, resume_event=None) -> int:
        """Run configured Layer-3 variable time test.

        Args:
            print_pass (bool, optional): Enable printing test pass upon completion.
                                         Defaults to False.
            checkpoint_event (multiprocessing.Event, optional): if provided, set once CXs are
                                         started, so callers (e.g. Port Reset orchestration) can
                                         wait until traffic is up before proceeding.
            resume_event (multiprocessing.Event, optional): if provided, waited on right after
                                         signaling checkpoint_event, so callers can hold this test
                                         at the checkpoint until they are ready for it to continue.

        Returns:
            int: 0 on success, non-zero on failure.
        """
        self._set_ports_up()
        self._wait_ports_connected()

        self.csv_add_column_headers()

        # dl - ports
        port_eids = self.gather_port_eids()
        # if self.use_existing_station_lists:
        #    port_eids.extend(self.existing_station_lists.copy())
        for port_eid in port_eids:
            self.csv_add_port_column_headers(
                port_eid, self.csv_generate_dl_port_column_headers())

        # ul -ports the csv will only be filled out if the
        # ap is read
        if self.ap_read:
            port_eids = self.gather_port_eids()
            # if self.use_existing_station_lists:
            #    port_eids.extend(self.existing_station_lists.copy())

            for port_eid in port_eids:
                self.csv_add_ul_port_column_headers(
                    port_eid, self.csv_generate_ul_port_column_headers())

        # looping though both A and B together,  upload direction will select A, download direction will select B
        # For each rate
        traffic_started = False
        for ul, dl in itertools.zip_longest(
                self.side_a_min_rate,
                self.side_b_min_rate, fillvalue=256000):

            # Scale each rate pair once; every PDU size uses the same rate.
            if self.cx_count > 1 and self.rates_are_totals:
                ul = str(int(ul) // self.cx_count)
                dl = str(int(dl) // self.cx_count)

            # For each pdu size
            for ul_pdu, dl_pdu in itertools.zip_longest(
                self.side_a_min_pdu,
                self.side_b_min_pdu, fillvalue='AUTO'
            ):

                dl_pdu_str = dl_pdu
                ul_pdu_str = ul_pdu

                if ul_pdu == "AUTO" or ul_pdu == "MTU":
                    ul_pdu = "-1"

                if dl_pdu == "AUTO" or dl_pdu == "MTU":
                    dl_pdu = "-1"

                logger.debug(
                    "ul: %s  dl: %s  cx-count: %s  rates-are-totals: %s\n" %
                    (ul, dl, self.cx_count, self.rates_are_totals))

                # Set rate and pdu size config
                self.cx_profile.side_a_min_bps = ul
                self.cx_profile.side_a_max_bps = ul
                self.cx_profile.side_b_min_bps = dl
                self.cx_profile.side_b_max_bps = dl

                self.cx_profile.side_a_min_pdu = ul_pdu
                self.cx_profile.side_a_max_pdu = ul_pdu
                self.cx_profile.side_b_min_pdu = dl_pdu
                self.cx_profile.side_b_max_pdu = dl_pdu

                # Multicast need to flow the same rates and pdu settings
                # the Min Tx Rate for the station needs to be zero
                self.multicast_profile.side_a_min_bps = 0
                self.multicast_profile.side_a_max_bps = 0

                self.multicast_profile.side_b_min_bps = dl
                self.multicast_profile.side_b_max_bps = dl

                self.multicast_profile.side_a_min_pdu = ul_pdu
                self.multicast_profile.side_a_max_pdu = ul_pdu
                self.multicast_profile.side_b_min_pdu = dl_pdu
                self.multicast_profile.side_b_max_pdu = dl_pdu

                # Stop the previous configuration before updating its endpoints.
                # Leave the final configuration running for --no_stop_traffic.
                if traffic_started:
                    self.cx_profile.stop_cx()
                    self.multicast_profile.stop_mc()
                    traffic_started = False

                # Update connections with the new rate and pdu size config.
                self.build(rebuild=True)

                if self.ap_read:
                    for band in self.ap_band_list:
                        self.ap.clear_stats(band)

                for atten_val in self.atten_vals:
                    if atten_val != -1:
                        for _ in self.attenuators:
                            atten_mod_test = lf_attenuator.CreateAttenuator(
                                host=self.lfclient_host, port=self.lfclient_port, serno='all', idx='all', val=atten_val, _debug_on=self.debug)
                            atten_mod_test.build()

                    # Ports have been brought up and checked for IPs; connection setup is complete.
                    self.start_background_ping()
                    logger.info(
                        "Starting multicast traffic (if any configured)")
                    self.multicast_profile.start_mc(debug_=self.debug)
                    self.multicast_profile.refresh_mc(debug_=self.debug)
                    logger.info("Starting layer-3 traffic (if any configured)")
                    self.cx_profile.start_cx()
                    self.cx_profile.refresh_cx()
                    traffic_started = True
                    if checkpoint_event is not None:
                        checkpoint_event.set()
                    if resume_event is not None:
                        resume_event.wait()
                    passes = 0
                    expected_passes = 0
                    logger.info("Getting initial values.")
                    available = self.__get_rx_values()[0]
                    self.overall = []
                    self.client_dl_rates_A = {}
                    self.client_dl_rates_B = {}
                    self.client_rssi_A = {}
                    self.client_drop_A = {}
                    # monitor stats
                    if self.is_continuous_run:
                        return available, ul, dl, ul_pdu_str, dl_pdu_str, atten_val, ul_pdu, dl_pdu, passes, expected_passes, coordinate, rotation
                    if not available:
                        logger.warning("Endpoint data not available, skipping monitoring.")
                        continue
                    total_dl_bps, total_ul_bps, total_dl_ll_bps, total_ul_ll_bps = self.monitor(ul, dl, ul_pdu_str, dl_pdu_str, atten_val, coordinate, rotation)
                    self.process_port_interval_statistics(total_dl_bps, total_ul_bps, total_dl_ll_bps, total_ul_ll_bps, ul, dl,
                                                          ul_pdu_str, dl_pdu_str, ul_pdu, dl_pdu, atten_val, passes, expected_passes)

        return 0

    def monitor(self, ul, dl, ul_pdu_str, dl_pdu_str, atten_val, coordinate, rotation):
        """
        Monitor network performance metrics during test execution.

        This method continuously collects throughput, latency, jitter, and device-level
        statistics over a specified test duration. It operates in a polling loop,
        periodically gathering data from endpoints and optionally from the Access Point (AP),
        while also supporting real-time reporting for a web GUI.

        Args:
            ul (str/int): Configured uplink rate.
            dl (str/int): Configured downlink rate.
            ul_pdu_str (str): Uplink PDU size (string format).
            dl_pdu_str (str): Downlink PDU size (string format).
            atten_val (float): Attenuation value applied during the test.
            coordinate (tuple/list): Current robot coordinate (if applicable).
            rotation (float/int): Current robot rotation (if applicable).

        Returns:
            dict or tuple:
                - If it is a continuous robot run (`self.is_continuous_run`):
                    Returns a dictionary containing total DL/UL and low-latency throughput.
                - Otherwise:
                    Returns a tuple:
                    (total_dl_bps, total_ul_bps, total_dl_ll_bps, total_ul_ll_bps)

        """
        cur_time = datetime.datetime.now()

        end_time = self.parse_time(self.test_duration) + cur_time
        start_time = cur_time
        logger.info(
            "Monitoring throughput for duration: %s" %
            self.test_duration)

        # passes = 0
        # expected_passes = 0
        # warnings = 0

        total_dl_bps = self.total_dl_bps if self.total_dl_bps is not None else 0
        total_ul_bps = self.total_ul_bps if self.total_ul_bps is not None else 0
        total_dl_ll_bps = self.total_dl_ll_bps if self.total_dl_ll_bps is not None else 0
        total_ul_ll_bps = self.total_ul_ll_bps if self.total_ul_ll_bps is not None else 0
        reset_timer = 0
        # individual_device_data = {}
        # Monitor loop
        bandsteering_data = None
        if self.need_endps_stopped and self.is_continuous_run:
            logger.info("Required endpoints stopped, moving to the respective coordinate..")
            data = {
                "total_dl_bps": total_dl_bps,
                "total_ul_bps": total_ul_bps,
                "total_dl_ll_bps": total_dl_ll_bps,
                "total_ul_ll_bps": total_ul_ll_bps
            }
            return data
        while cur_time < end_time:
            # interval_time = cur_time + datetime.timedelta(seconds=5)
            interval_time = cur_time + \
                datetime.timedelta(
                    seconds=self.polling_interval_seconds)
            # logger.info("polling_interval_seconds {}".format(self.polling_interval_seconds))

            # Gather interop data

            # Holds off for the interval and allows for port reset
            while cur_time < interval_time:
                cur_time = datetime.datetime.now()
                time.sleep(.2)
                reset_timer += 1
                if reset_timer % 5 == 0:
                    self.reset_port_check()

            self.epoch_time = int(time.time())
            available, endps, total_dl_bps, total_ul_bps, total_dl_ll_bps, total_ul_ll_bps = self.__get_rx_values()
            if not available:
                logger.warning("Endpoint data not available, exiting monitoring loop early.")
                self.actual_test_duration_display = self.format_duration(cur_time - start_time)
                self.need_endps_stopped = True
                if self.is_continuous_run:
                    self.total_dl_bps = total_dl_bps
                    self.total_ul_bps = total_ul_bps
                    self.total_dl_ll_bps = total_dl_ll_bps
                    self.total_ul_ll_bps = total_ul_ll_bps
                    data = {
                        "total_dl_bps": total_dl_bps,
                        "total_ul_bps": total_ul_bps,
                        "total_dl_ll_bps": total_dl_ll_bps,
                        "total_ul_ll_bps": total_ul_ll_bps
                    }
                    return data
                return total_dl_bps, total_ul_bps, total_dl_ll_bps, total_ul_ll_bps

            log_msg = "main loop, total-dl: {total_dl_bps} total-ul: {total_ul_bps} total-dl-ll: {total_dl_ll_bps}".format(
                total_dl_bps=total_dl_bps, total_ul_bps=total_ul_bps, total_dl_ll_bps=total_dl_ll_bps)
            # Fetch L3 endpoint and port data for the given ToS
            real_client_endpoint_data = self.l3_endp_port_data(self.tos[0])
            l3_port_data = real_client_endpoint_data[self.tos[0]]

            for name, dl_rate, signal, port_eid, drop in zip(l3_port_data['clients_A'], l3_port_data['dl_A'],
                                                             l3_port_data['port_signal_A'], l3_port_data['port_A'],
                                                             l3_port_data['drop_A']):
                # Remember the endpoint's device port first (before any 'continue'), so the report
                # can still use its samples if the endpoint disappears
                self.mc_endp_port_map[name] = {'port': port_eid, 'tos': self.tos[0]}
                if isinstance(dl_rate, (int, float)):
                    self.client_dl_rates_A.setdefault(name, []).append(dl_rate)
                if isinstance(drop, (int, float)):
                    self.client_drop_A[name] = drop      # cumulative in LANforge, so keep the last value
                try:
                    rssi = abs(float(signal))
                except (TypeError, ValueError):
                    continue
                self.client_rssi_A.setdefault(name, []).append(rssi)
            for name, dl_rate in zip(l3_port_data['clients_B'], l3_port_data['dl_B']):
                if isinstance(dl_rate, (int, float)):
                    self.client_dl_rates_B.setdefault(name, []).append(dl_rate)

            # Added logic creating a csv file for webGUI to get runtime data
            if self.dowebgui:
                # Initialize empty DataFrames for each device (based on resource alias)
                for name in l3_port_data['resource_alias_A']:
                    # Extract device/resource ID from alias
                    r_id = name.split('_')[0]
                    if r_id not in self.individual_device_data:
                        # Create a DataFrame with columns for download rate, upload rate, and RSSI
                        columns = ['download_rate_A', 'upload_rate_A', 'RSSI']
                        self.individual_device_data[r_id] = pd.DataFrame(columns=columns)

                # Calculate average RSSI
                rssi_values = []

                for i in range(len(l3_port_data['resource_alias_A'])):
                    port_signal = l3_port_data['port_signal_A'][i]

                    row_data = [l3_port_data['dl_A'][i], l3_port_data['ul_A'][i], port_signal]
                    r_id = l3_port_data['resource_alias_A'][i].split('_')[0]
                    # Append new row to the device-specific DataFrame
                    self.individual_device_data[r_id].loc[len(self.individual_device_data[r_id])] = row_data
                    # for each resource individual csv will be created here
                    self.individual_device_data[r_id].to_csv(f'{self.result_dir}/individual_device_data_{r_id}.csv', index=False)
                    # Collect RSSI for average calculation
                    try:
                        rssi_val = float(port_signal)
                        rssi_values.append(rssi_val)
                    except (ValueError, TypeError):
                        continue

                time_difference = abs(end_time - datetime.datetime.now())
                total_hours = time_difference.total_seconds() / 3600
                remaining_minutes = (total_hours % 1) * 60
                remaining_time = [
                    str(int(total_hours)) + " hr and " + str(int(remaining_minutes)) + " min" if int(
                        total_hours) != 0 or int(remaining_minutes) != 0 else '<1 min'][0]
                # total_dl_ll_bps contains the combined 'rx rate ll' from all '-mrx-' endpoints.
                total = self._bps_to_mbps(total_dl_ll_bps)

                if rssi_values:
                    avg_rssi = round(sum(rssi_values) / len(rssi_values), 2)
                else:
                    avg_rssi = 0

                self.overall.append(
                    {
                        self.tos[0]: total,
                        "timestamp": self.get_time_stamp_local(),
                        "status": "Running",
                        "start_time": start_time.strftime('%Y-%m-%d-%H-%M-%S'),
                        "end_time": end_time.strftime('%Y-%m-%d-%H-%M-%S'),
                        "remaining_time": remaining_time,
                        "RSSI": avg_rssi
                    })

                df1 = pd.DataFrame(self.overall)
                if coordinate is not None and not self.is_continuous_run:
                    df1['coordinate'] = coordinate
                    if rotation is not None:
                        df1['rotation'] = rotation
                    else:
                        rotation = None
                    df1.to_csv('{}/overall_multicast_throughput_coord_{}_rot_{}.csv'.format(
                        self.result_dir, coordinate, rotation), index=False)
                else:
                    df1.to_csv('{}/overall_multicast_throughput.csv'.format(self.result_dir), index=False)
                running_file = f"{self.result_dir}/../../Running_instances/{self.ip}_{self.test_name}_running.json"
                try:
                    with open(running_file, "r") as file:
                        data = json.load(file)
                        # If file exists but test is stopped
                        if data.get("status") != "Running":
                            logging.warning("Test is stopped by the user")
                            self.test_stopped_user = True
                            self.overall[-1]["end_time"] = self.get_time_stamp_local()
                            break

                except FileNotFoundError:
                    logging.warning(f"Running instance file not found: {running_file}")
                    self.overall[-1]["end_time"] = self.get_time_stamp_local()
                    break

                except json.JSONDecodeError:
                    logging.warning(f"Running instance file corrupted or empty: {running_file}")
                    self.overall[-1]["end_time"] = self.get_time_stamp_local()
                    break

                except Exception as e:
                    logging.error(f"Unexpected error reading running.json: {e}")
                    self.overall[-1]["end_time"] = self.get_time_stamp_local()
                    break

            if not self.dowebgui:
                logger.debug(log_msg)

            # AP OUTPUT
            # call to AP to return values
            # Query all of our ports
            # Note: the endp eid is the
            # shelf.resource.port.endp-id
            if self.ap_read:
                for band in self.ap_band_list:
                    # request the data to be read
                    self.ap.read_tx_dl_stats(band)
                    self.ap.read_rx_ul_stats(band)
                    self.ap.read_chanim_stats(band)

                # Query all of ports
                # Note: the endp eid is : shelf.resource.port.endp-id
                port_eids = self.gather_port_eids()

                for port_eid in port_eids:
                    eid = self.name_to_eid(port_eid)
                    url = "/port/%s/%s/%s" % (eid[0],
                                              eid[1], eid[2])

                    # read LANforge to get the mac
                    response = self.json_get(url, debug_=True)
                    if response is None:
                        logger.error(
                            "Failed to fetch port data. Received empty response.\n"
                            f"Requested URL: '{url}'\n"
                            f"Response: {response}")
                        continue
                    elif "interface" not in response:
                        logger.error(
                            "'interface' key not found in response.\n"
                            f"Requested URL: '{url}'\n"
                            f"Response: {response}")
                        continue
                    else:
                        port_data = response['interface']
                        mac = port_data['mac']
                        logger.debug("mac : {mac}".format(mac=mac))

                        # search for data fro the port mac
                        tx_dl_mac_found, ap_row_tx_dl = self.ap.tx_dl_stats(
                            mac)
                        rx_ul_mac_found, ap_row_rx_ul = self.ap.rx_ul_stats(
                            mac)
                        xtop_reported, ap_row_chanim = self.ap.chanim_stats(
                            mac)

                        self.get_endp_stats_for_port(
                            port_data["port"], endps)

                        if tx_dl_mac_found:
                            if not self.dowebgui:
                                logger.info("mac {mac} ap_row_tx_dl {ap_row_tx_dl}".format(
                                    mac=mac, ap_row_tx_dl=ap_row_tx_dl))
                            # Find latency, jitter for connections
                            # using this port.
                            (latency, jitter, total_dl_rate, total_dl_rate_ll, total_dl_pkts_ll,
                                dl_rx_drop_percent, total_ul_rate, total_ul_rate_ll,
                                total_ul_pkts_ll, ul_rx_drop_percent) = self.get_endp_stats_for_port(
                                port_data["port"], endps)

                            ap_row_tx_dl.append(ap_row_chanim)

                            if self.is_continuous_run:
                                robot_x, robot_y, from_coordinate, to_coordinate = self.robot_obj.get_robot_pose()
                                bandsteering_data = [robot_x, robot_y, from_coordinate, to_coordinate]

                            self.write_dl_port_csv(
                                len(self.station_names_list),
                                ul,
                                dl,
                                ul_pdu_str,
                                dl_pdu_str,
                                atten_val,
                                port_eid,
                                port_data,
                                latency,
                                jitter,
                                total_ul_rate,
                                total_ul_rate_ll,
                                total_ul_pkts_ll,
                                ul_rx_drop_percent,
                                total_dl_rate,
                                total_dl_rate_ll,
                                total_dl_pkts_ll,
                                dl_rx_drop_percent,
                                ap_row_tx_dl,
                                bandsteering_data=bandsteering_data)  # this is where the AP data is added

                            # now report the ap_chanim_stats

                            if rx_ul_mac_found:
                                # Find latency, jitter for connections
                                # using this port.
                                # latency, jitter, total_dl_rate, total_dl_rate_ll, total_dl_pkts_ll, dl_rx_drop_percent, total_ul_rate,
                                # total_ul_rate_ll, total_ul_pkts_ll, ul_tx_drop_percent = self.get_endp_stats_for_port(
                                #    port_data["port"], endps)
                                self.write_ul_port_csv(
                                    len(self.station_names_list),
                                    ul,
                                    dl,
                                    ul_pdu_str,
                                    dl_pdu_str,
                                    atten_val,
                                    port_eid,
                                    port_data,
                                    latency,
                                    jitter,
                                    total_ul_rate,
                                    total_ul_rate_ll,
                                    total_ul_pkts_ll,
                                    ul_rx_drop_percent,
                                    total_dl_rate,
                                    total_dl_rate_ll,
                                    total_dl_pkts_ll,
                                    dl_rx_drop_percent,
                                    ap_row_rx_ul)  # ap_ul_row added
                                if not self.dowebgui:
                                    logger.info("ap_row_rx_ul {ap_row_rx_ul}".format(
                                        ap_row_rx_ul=ap_row_rx_ul))

            ####################################
            else:
                # NOT Reading the AP
                port_eids = self.gather_port_eids()
                if self.use_existing_station_lists:
                    port_eids.extend(
                        self.existing_station_lists.copy())
                    # for existing_station in self.existing_station_lists:
                    #    port_eids.append(self.existing_station)
                for port_eid in port_eids:
                    eid = self.name_to_eid(port_eid)
                    url = "/port/%s/%s/%s" % (eid[0],
                                              eid[1], eid[2])
                    response = self.json_get(url, debug_=True)
                    if response is None:
                        logger.error(
                            "Failed to fetch port information. Received empty response.\n"
                            f"Requested URL: '{url}'\n"
                            f"Response: {response}")
                    elif "interface" not in response:
                        logger.error(
                            "'interface' key not found in response.\n"
                            f"Requested URL: '{url}'\n"
                            f"Response: {pformat(response)}")
                    else:
                        port_data = response['interface']
                        (latency, jitter, total_dl_rate, total_dl_rate_ll,
                            total_dl_pkts_ll, dl_rx_drop_percent, total_ul_rate,
                            total_ul_rate_ll, total_ul_pkts_ll, ul_rx_drop_percent) = self.get_endp_stats_for_port(
                            port_data["port"], endps)

                        if self.is_continuous_run:
                            robot_x, robot_y, from_coordinate, to_coordinate = self.robot_obj.get_robot_pose()
                            bandsteering_data = [robot_x, robot_y, from_coordinate, to_coordinate]

                        self.write_dl_port_csv(
                            len(self.station_names_list),
                            ul,
                            dl,
                            ul_pdu_str,
                            dl_pdu_str,
                            atten_val,
                            port_eid,
                            port_data,
                            latency,
                            jitter,
                            total_ul_rate,
                            total_ul_rate_ll,
                            total_ul_pkts_ll,
                            ul_rx_drop_percent,
                            total_dl_rate,
                            total_dl_rate_ll,
                            total_dl_pkts_ll,
                            dl_rx_drop_percent,
                            bandsteering_data=bandsteering_data)
            if self.is_continuous_run:
                self.total_dl_bps = total_dl_bps
                self.total_ul_bps = total_ul_bps
                self.total_dl_ll_bps = total_dl_ll_bps
                self.total_ul_ll_bps = total_ul_ll_bps
                data = {
                    "total_dl_bps": total_dl_bps,
                    "total_ul_bps": total_ul_bps,
                    "total_dl_ll_bps": total_dl_ll_bps,
                    "total_ul_ll_bps": total_ul_ll_bps
                }
                return data
        return total_dl_bps, total_ul_bps, total_dl_ll_bps, total_ul_ll_bps

    @staticmethod
    def normalize_signal_channel(port_data):
        # Normalize RSSI / Channel so the port CSV columns keep a single dtype.
        sig_str = str(port_data.get('signal', '')).strip()
        signal_val = sig_str.split(" ")[0] if "dBm" in sig_str else sig_str

        chan_str = str(port_data.get('channel', '')).strip()
        if chan_str in ('', '0', '-1'):
            channel_val = 'NA'
        elif '[channel:' in chan_str:
            channel_val = chan_str.split(':')[1].replace(']', '').strip()
        else:
            channel_val = chan_str

        return signal_val, channel_val

    def write_dl_port_csv(
            self,
            sta_count,
            ul,
            dl,
            ul_pdu,
            dl_pdu,
            atten,
            port_eid,
            port_data,
            latency,
            jitter,
            total_ul_rate,
            total_ul_rate_ll,
            total_ul_pkts_ll,
            ul_rx_drop_percent,
            total_dl_rate,
            total_dl_rate_ll,
            total_dl_pkts_ll,
            dl_rx_drop_percent,
            ap_row_tx_dl='',
            bandsteering_data=None):
        ul = self._bps_to_mbps(ul)
        dl = self._bps_to_mbps(dl)
        row = [self.epoch_time, self.time_stamp(), sta_count,
               ul, ul, dl, dl, dl_pdu, dl_pdu, ul_pdu, ul_pdu,
               atten, port_eid
               ]

        signal_val, channel_val = self.normalize_signal_channel(port_data)

        row = row + [self._bps_to_mbps(port_data['bps rx']),
                     self._bps_to_mbps(port_data['bps tx']),
                     port_data['rx-rate'],
                     port_data['tx-rate'],
                     signal_val,
                     port_data['ap'],
                     port_data['mode'],
                     port_data['mac'],
                     channel_val,
                     latency,
                     jitter,
                     self._bps_to_mbps(total_ul_rate),
                     self._bps_to_mbps(total_ul_rate_ll),
                     total_ul_pkts_ll,
                     ul_rx_drop_percent,
                     self._bps_to_mbps(total_dl_rate),
                     self._bps_to_mbps(total_dl_rate_ll),
                     total_dl_pkts_ll,
                     dl_rx_drop_percent]

        # Append robot movement/position data in a continuous robot run (band steering or measurement mode 'continuous')
        if self.is_continuous_run:
            row.extend(bandsteering_data)

        # Add in info queried from AP.
        if self.ap_read:
            if len(ap_row_tx_dl) == len(self.ap_stats_dl_col_titles):
                # print("ap_row {}".format(ap_row))
                for col in ap_row_tx_dl:
                    # print("col {}".format(col))
                    row.append(col)

        writer = self.dl_port_csv_writers[port_eid]
        writer.writerow(row)
        self.dl_port_csv_files[port_eid].flush()

    def write_ul_port_csv(
            self,
            sta_count,
            ul,
            dl,
            ul_pdu,
            dl_pdu,
            atten,
            port_eid,
            port_data,
            latency,
            jitter,
            total_ul_rate,
            total_ul_rate_ll,
            total_ul_pkts_ll,
            ul_rx_drop_percent,
            total_dl_rate,
            total_dl_rate_ll,
            total_dl_pkts_ll,
            dl_tx_drop_percent,
            ap_row_rx_ul):
        ul = self._bps_to_mbps(ul)
        dl = self._bps_to_mbps(dl)
        row = [self.epoch_time, self.time_stamp(), sta_count,
               ul, ul, dl, dl, dl_pdu, dl_pdu, ul_pdu, ul_pdu,
               atten, port_eid
               ]

        signal_val, channel_val = self.normalize_signal_channel(port_data)

        row = row + [self._bps_to_mbps(port_data['bps rx']),
                     self._bps_to_mbps(port_data['bps tx']),
                     port_data['rx-rate'],
                     port_data['tx-rate'],
                     signal_val,
                     port_data['ap'],
                     port_data['mode'],
                     port_data['mac'],
                     channel_val,
                     latency,
                     jitter,
                     self._bps_to_mbps(total_ul_rate),
                     self._bps_to_mbps(total_ul_rate_ll),
                     total_ul_pkts_ll,
                     ul_rx_drop_percent,
                     self._bps_to_mbps(total_dl_rate),
                     self._bps_to_mbps(total_dl_rate_ll),
                     total_dl_pkts_ll,
                     dl_tx_drop_percent]

        # print("ap_row length {} col_titles length {}".format(len(ap_row),len(self.ap_stats_col_titles)))
        # print("self.ap_stats_col_titles {} ap_stats_col_titles {}".format(self.ap_stats_col_titles,ap_stats_col_titles))
        # Add in info queried from AP.
        if self.ap_read:
            logger.debug("ap_row_rx_ul len {ap_row_rx_ul_len} ap_stats_ul_col_titles len {rx_col_len} ap_ul_row {ap_ul_row}".format(
                ap_row_rx_ul_len=len(ap_row_rx_ul), rx_col_len=len(self.ap_stats_ul_col_titles), ap_ul_row=ap_row_rx_ul))
            if len(ap_row_rx_ul) == len(self.ap_stats_ul_col_titles):
                logger.debug("ap_row_rx_ul {}".format(ap_row_rx_ul))
                for col in ap_row_rx_ul:
                    logger.debug("col {}".format(col))
                    row.append(col)

        writer = self.ul_port_csv_writers[port_eid]
        writer.writerow(row)
        self.ul_port_csv_files[port_eid].flush()

    def record_kpi_csv(
            self,
            sta_count,
            ul,
            dl,
            ul_pdu,
            dl_pdu,
            atten,
            total_dl_bps,
            total_ul_bps,
            total_dl_ll_bps,
            total_ul_ll_bps):

        logger.debug("NOTE:  Adding kpi to kpi.csv, sta_count {sta_count}  total-download-bps:{total_dl_bps}  upload: {total_ul_bps}  bi-directional: {total}\n".format(
            sta_count=sta_count, total_dl_bps=total_dl_bps, total_ul_bps=total_ul_bps, total=(total_ul_bps + total_dl_bps)))

        logger.debug("NOTE:  Adding kpi to kpi.csv, sta_count {sta_count}  total-download-bps:{total_dl_ll_bps}  upload: {total_ul_ll_bps}  bi-directional: {total_ll}\n".format(
            sta_count=sta_count, total_dl_ll_bps=total_dl_ll_bps, total_ul_ll_bps=total_ul_ll_bps, total_ll=(total_ul_ll_bps + total_dl_ll_bps)))

        # the short description will all for more data to show up in one
        # test-tag graph

        results_dict = self.kpi_csv.kpi_csv_get_dict_update_time()
        results_dict['Graph-Group'] = "Per Stations Rate DL"
        results_dict['short-description'] = "DL {dl} bps  pdu {dl_pdu}  {sta_count} STA".format(
            dl=dl, dl_pdu=dl_pdu, sta_count=sta_count)
        results_dict['numeric-score'] = "{}".format(total_dl_bps)
        results_dict['Units'] = "bps"
        self.kpi_csv.kpi_csv_write_dict(results_dict)

        results_dict['Graph-Group'] = "Per Stations Rate UL"
        results_dict['short-description'] = "UL {ul} bps pdu {ul_pdu} {sta_count} STA".format(
            ul=ul, ul_pdu=ul_pdu, sta_count=sta_count)
        results_dict['numeric-score'] = "{}".format(total_ul_bps)
        results_dict['Units'] = "bps"
        self.kpi_csv.kpi_csv_write_dict(results_dict)

        results_dict['Graph-Group'] = "Per Stations Rate UL+DL"
        results_dict['short-description'] = "UL {ul} bps pdu {ul_pdu} + DL {dl} bps pud {dl_pdu}- {sta_count} STA".format(
            ul=ul, ul_pdu=ul_pdu, dl=dl, dl_pdu=dl_pdu, sta_count=sta_count)
        results_dict['numeric-score'] = "{}".format(
            (total_ul_bps + total_dl_bps))
        results_dict['Units'] = "bps"
        self.kpi_csv.kpi_csv_write_dict(results_dict)

        results_dict['Graph-Group'] = "Per Stations Rate DL"
        results_dict['short-description'] = "DL LL {dl} bps  pdu {dl_pdu}  {sta_count} STA".format(
            dl=dl, dl_pdu=dl_pdu, sta_count=sta_count)
        results_dict['numeric-score'] = "{}".format(total_dl_ll_bps)
        results_dict['Units'] = "bps"
        self.kpi_csv.kpi_csv_write_dict(results_dict)

        results_dict['Graph-Group'] = "Per Stations Rate UL"
        results_dict['short-description'] = "UL LL {ul} bps pdu {ul_pdu} {sta_count} STA".format(
            ul=ul, ul_pdu=ul_pdu, sta_count=sta_count)
        results_dict['numeric-score'] = "{}".format(total_ul_ll_bps)
        results_dict['Units'] = "bps"
        self.kpi_csv.kpi_csv_write_dict(results_dict)

        results_dict['Graph-Group'] = "Per Stations Rate UL+DL"
        results_dict['short-description'] = "UL LL {ul} bps pdu {ul_pdu} + DL LL {dl} bps pud {dl_pdu}- {sta_count} STA".format(
            ul=ul, ul_pdu=ul_pdu, dl=dl, dl_pdu=dl_pdu, sta_count=sta_count)
        results_dict['numeric-score'] = "{}".format(
            (total_ul_ll_bps + total_dl_ll_bps))
        results_dict['Units'] = "bps"
        self.kpi_csv.kpi_csv_write_dict(results_dict)

    # Results csv
    def record_results_total(
            self,
            sta_count,
            ul,
            dl,
            ul_pdu,
            dl_pdu,
            atten,
            total_dl_bps,
            total_ul_bps,
            total_dl_ll_bps,
            total_ul_ll_bps):

        tags = dict()
        tags['requested-ul-bps'] = ul
        tags['requested-dl-bps'] = dl
        tags['ul-pdu-size'] = ul_pdu
        tags['dl-pdu-size'] = dl_pdu
        tags['station-count'] = sta_count
        tags['attenuation'] = atten
        tags["script"] = 'test_l3'

        # Add user specified tags
        for k in self.user_tags:
            tags[k[0]] = k[1]

        if self.csv_results_file:
            ul = self._bps_to_mbps(ul)
            dl = self._bps_to_mbps(dl)
            row = [self.epoch_time, self.time_stamp(), sta_count,
                   ul, ul, dl, dl, dl_pdu, dl_pdu, ul_pdu, ul_pdu,
                   atten,
                   self._bps_to_mbps(total_dl_bps), self._bps_to_mbps(total_ul_bps),
                   self._bps_to_mbps(total_ul_bps + total_dl_bps),
                   self._bps_to_mbps(total_dl_ll_bps), self._bps_to_mbps(total_ul_ll_bps),
                   self._bps_to_mbps(total_ul_ll_bps + total_dl_ll_bps)
                   ]
            # Add values for any user specified tags
            for k in self.user_tags:
                row.append(k[1])

            self.csv_results_writer.writerow(row)
            self.csv_results_file.flush()

    @staticmethod
    def get_os_type(hw_version, kernel=''):
        """OS type of a resource from its hw version (and kernel for iOS), as used in resource
        aliases: 'Win', 'Linux', 'Apple', 'iOS' or 'Android'."""
        hw_version, kernel = str(hw_version or ''), str(kernel or '')
        if "Win" in hw_version:
            return "Win"
        if "Linux" in hw_version:
            return "Linux"
        if "Apple" in hw_version:
            return "iOS" if "iOS" in kernel else "Apple"
        return "Android"

    def create_resource_alias(self, eid='NA', host='NA', hw_version='NA', kernel='NA'):
        os_type = self.get_os_type(hw_version, kernel)
        alias = eid + "_" + host + "_" + os_type

        return alias

    def _bps_values_to_mbps(self, values):
        return [self._bps_to_mbps(value) for value in values]

    @staticmethod
    def _bps_to_mbps(value):
        """Convert a raw bps value to Mbps, rounded to 2 decimals."""
        try:
            return round(float(value) / 1000000, 2)
        except (TypeError, ValueError):
            return value

    @staticmethod
    def _average_client_value(client_data, client_name, last_known_value):
        """Return the client's average, or last_known_value if no values exist."""
        client_values = client_data.get(client_name)
        if client_values:
            return sum(client_values) / len(client_values)
        return last_known_value

    def evaluate_qos(self):
        # for port:
        # curl --user "lanforge:lanforge" -H 'Accept: application/json' http://192.168.0.104:8080/port/all | json_pp
        # curl --user "lanforge:lanforge" -H 'Accept: application/json'
        # http://192.168.0.103:8080/port/all?fields=alias,mac,channel,bps+rx,rx-rate,bps+tx,tx-rate
        # | json_pp

        # for endp
        # curl --user "lanforge:lanforge" -H 'Accept: application/json' http://192.168.0.104:8080/endp/all | json_pp
        # curl --user "lanforge:lanforge" -H 'Accept: application/json'
        # http://192.168.0.104:8080/endp/all?fields=name,tx+rate+ll,tx+rate,rx+rate+ll,rx+rate,a/b,tos
        # | json_pp

        # gather port data
        # TODO
        url = 'port/all?fields=alias,port,mac,channel,ssid,mode,bps+rx,rx-rate,bps+tx,tx-rate,signal'
        self.port_data = self.json_get(url, debug_=True)
        if self.port_data is None:
            logger.error(
                "Failed to fetch port data. Received empty response.\n"
                f"Requested URL: '{url}'\n"
                f"Response: {self.port_data}")
            self.port_data = {}
        else:
            self.port_data.pop("handler", None)
            self.port_data.pop("uri", None)
            self.port_data.pop("warnings", None)

        # Same port data keyed by port ('1.65.wlan0' -> {mac, channel, signal, ...}) for direct lookups
        self.port_data_by_eid = {port_eid: port_info
                                 for port in self.port_data.get('interfaces', [])
                                 for port_eid, port_info in port.items()}

        if not self.dowebgui:
            logger.info("self.port_data type: {dtype} data: {data}".format(dtype=type(self.port_data), data=self.port_data))

        url = "/resource/all?fields=eid,hostname,hw+version,kernel,user"
        self.resource_data = self.json_get(url, debug_=True)

        if self.resource_data is None:
            logger.error(
                "Failed to fetch resource data. Received empty response.\n"
                f"Requested URL: '{url}'\n"
                f"Response: {self.resource_data}")
            self.resource_data = {}
        else:
            self.resource_data.pop("handler", None)
            self.resource_data.pop("uri", None)
            # self.resource_data.pop("warnings")
            # This is to handle the case where there is only one resourse
            if "resource" in self.resource_data.keys():
                self.resource_data["resources"] = [{'1.1': self.resource_data['resource']}]
                self.resource_data.pop("resource")

        # self.resource_data = self.json_get('resource/all')

        if not self.dowebgui:
            logger.info("self.resource_data type: {dtype}".format(dtype=type(self.port_data)))
        # logger.info("self.resource_data : {data}".format(data=self.port_data))

        # Note will type will only work for 5.4.7
        # gather endp data
        endp_type_present = False

        # TODO check for 400 bad request instead of try except
        url = "/endp/all?fields=name,tx+rate+ll,tx+rate,rx+rate+ll,rx+rate,a/b,tos,eid,type,rx Drop %25"
        self.endp_data = self.json_get(url, debug_=True)
        if self.endp_data is not None:
            endp_type_present = True
        else:
            logger.info(
                "Consider upgrading to 5.4.7 + endp field type not supported in LANforge GUI version results for Multicast reversed in graphs and tables")
            url = "/endp/all?fields=name,tx+rate+ll,tx+rate,rx+rate+ll,rx+rate,a/b,eid,rx Drop %25"
            self.endp_data = self.json_get(url, debug_=True)
        if not self.endp_data:
            logger.error(
                "Failed to fetch endpoint data. Received empty response.\n"
                f"Requested URL: '{url}'\n"
                f"Response: {self.endp_data}")
            self.endp_data = {}
        else:
            self.endp_data.pop("handler", None)
            self.endp_data.pop("uri", None)

        if not self.dowebgui:
            logger.info("self.endpoint_data type: {dtype} data: {data}".format(
                dtype=type(self.endp_data), data=self.endp_data))
        # self.side_b_min_bps= str(str(int(self.cx_profile.side_b_min_bps) / 1000000) +' '+'Mbps')
        # self.side_a_min_bps= str(str(int(self.cx_profile.side_a_min_bps) / 1000000) +' '+'Mbps')

        self.side_b_min_bps = self.cx_profile.side_b_min_bps
        self.side_a_min_bps = self.cx_profile.side_a_min_bps
        endpoint = self.endp_data.get('endpoint', [])
        if isinstance(endpoint, dict):
            logger.info("endpoint is a dict, converting to list")
            self.endp_data['endpoint'] = [{endpoint['name']: endpoint}]

        # Multicast: report only the endpoints this run created, not ones left on the LANforge by earlier runs.
        current_run_endp_names = set(self.tcp_endps) | set(self.udp_endps) | self.mtx_endps | self.mrx_endps
        if self.mtx_endps:
            self.endp_data['endpoint'] = [endp for endp in self.endp_data.get('endpoint', [])
                                          if list(endp.keys())[0] in current_run_endp_names]

        for endp_data in self.endp_data.get('endpoint', []):
            # The dictionary only has one key
            endp_data_key = list(endp_data.keys())[0]
            if not self.dowebgui:
                pass

            # Gather data for upload , download for the four data types BK, BE, VI, VO, place the
            # the data_set will be the upload and download rates for each client
            # the y_axis values are the clients
            # TODO how many data sets
            # for multicast upstream is A
            # for unicast the upstream is B

            # multi cast A side is upstream  Being explicite with code coudl have been done with arrays, yet wanted the code to be
            # maintainable
            if endp_type_present:
                # note for multicast there is no a side traffic
                if endp_data[endp_data_key]['type'] == 'Mcast':
                    if endp_data[endp_data_key]['tos'] == 'BK':
                        # for multicast the logic is reversed. A is upstream for multicast, B is
                        # downstream for multicast
                        if endp_data[endp_data_key]['a/b'] == "B":
                            self.bk_clients_A.append(endp_data[endp_data_key]['name'])
                            self.bk_tos_ul_A.append(endp_data[endp_data_key]["tx rate"])
                            self.bk_tos_dl_A.append(self._average_client_value(
                                self.client_dl_rates_A, endp_data[endp_data_key]['name'], endp_data[endp_data_key]["rx rate"]))
                            self.bk_port_protocol_A.append(endp_data[endp_data_key]['type'])
                            self.bk_rx_drop_percent_A.append(endp_data[endp_data_key]["rx drop %"])

                            # Report Table information
                            # use the eid to get the hostname and channel
                            eid_tmp_resource = str(self.name_to_eid(endp_data[endp_data_key]['eid'])[
                                                   0]) + '.' + str(self.name_to_eid(endp_data[endp_data_key]['eid'])[1])
                            # look up the resource
                            resource_found = False
                            for resource_data in self.resource_data.get('resources', []):
                                resource_data_key = list(resource_data.keys())[0]
                                if resource_data_key == eid_tmp_resource:
                                    resource_found = True
                                    self.bk_resource_host_A.append(resource_data[resource_data_key]['hostname'])
                                    self.bk_resource_hw_ver_A.append(resource_data[resource_data_key]['hw version'])
                                    self.bk_resource_eid_A.append(resource_data[resource_data_key]['eid'])
                                    self.bk_resource_kernel_A.append(resource_data[resource_data_key]['kernel'])
                                    client_alias = self.create_resource_alias(
                                        eid=resource_data[resource_data_key]['eid'],
                                        host=resource_data[resource_data_key]['hostname'],
                                        hw_version=resource_data[resource_data_key]['hw version'],
                                        kernel=resource_data[resource_data_key]['kernel'])
                                    self.bk_resource_alias_A.append(client_alias)
                                    break

                            if resource_found is False:
                                self.bk_resource_host_A.append('NA')
                                self.bk_resource_hw_ver_A.append('NA')
                                self.bk_resource_eid_A.append('NA')
                                self.bk_resource_kernel_A.append('NA')
                                self.bk_resource_alias_A.append('NA')

                            # look up port information
                            eid_info = endp_data[endp_data_key]['name'].split('-')
                            eid_tmp_port = eid_tmp_resource + '.' + eid_info[3]

                            port_found = False
                            self.bk_port_eid_A.append(eid_tmp_port)
                            for port_data in self.port_data.get('interfaces', []):
                                port_data_key = list(port_data.keys())[0]
                                if port_data_key == eid_tmp_port:
                                    self.bk_port_mac_A.append(port_data[port_data_key]['mac'])
                                    self.bk_port_ssid_A.append(port_data[port_data_key]['ssid'])
                                    self.bk_port_mode_A.append(port_data[port_data_key]['mode'])
                                    self.bk_port_traffic_type_A.append(endp_data[endp_data_key]['tos'])
                                    self.bk_port_offered_rx_rate_A.append(self.cx_profile.side_b_min_bps)  # b side tx
                                    self.bk_port_offered_tx_rate_A.append('0')  # a side tx side_a_min_bps
                                    self.bk_port_channel_A.append(port_data[port_data_key]["channel"])
                                    port_found = True
                                    break

                            if port_found is False:
                                self.bk_port_mac_A.append('NA')
                                self.bk_port_ssid_A.append('NA')
                                self.bk_port_mode_A.append('NA')
                                self.bk_port_traffic_type_A.append("NA")
                                self.bk_port_offered_rx_rate_A.append("NA")
                                self.bk_port_offered_tx_rate_A.append("NA")
                                self.bk_port_channel_A.append("NA")

                        # for multicast the logic is reversed. A is upstream for multicast, B is
                        # downstream for multicast
                        if endp_data[endp_data_key]['a/b'] == "A":
                            self.bk_clients_B.append(endp_data[endp_data_key]['name'])
                            self.bk_tos_dl_B.append(self._average_client_value(
                                self.client_dl_rates_B, endp_data[endp_data_key]['name'], endp_data[endp_data_key]["tx rate"]))
                            self.bk_tos_ul_B.append(endp_data[endp_data_key]["rx rate"])
                            self.bk_port_protocol_B.append(endp_data[endp_data_key]['type'])
                            self.bk_rx_drop_percent_B.append(endp_data[endp_data_key]["rx drop %"])

                            # Report Table information
                            # use the eid to get the hostname and channel
                            eid_tmp_resource = str(self.name_to_eid(endp_data[endp_data_key]['eid'])[
                                                   0]) + '.' + str(self.name_to_eid(endp_data[endp_data_key]['eid'])[1])
                            # look up the resource
                            resource_found = False
                            for resource_data in self.resource_data.get('resources', []):
                                resource_data_key = list(resource_data.keys())[0]
                                if resource_data_key == eid_tmp_resource:
                                    resource_found = True
                                    self.bk_resource_host_B.append(resource_data[resource_data_key]['hostname'])
                                    self.bk_resource_hw_ver_B.append(resource_data[resource_data_key]['hw version'])
                                    self.bk_resource_eid_B.append(resource_data[resource_data_key]['eid'])
                                    self.bk_resource_kernel_B.append(resource_data[resource_data_key]['kernel'])
                                    client_alias = self.create_resource_alias(
                                        eid=resource_data[resource_data_key]['eid'],
                                        host=resource_data[resource_data_key]['hostname'],
                                        hw_version=resource_data[resource_data_key]['hw version'],
                                        kernel=resource_data[resource_data_key]['kernel'])
                                    self.bk_resource_alias_B.append(client_alias)

                                    break

                            if resource_found is False:
                                self.bk_resource_host_B.append('NA')
                                self.bk_resource_hw_ver_B.append('NA')
                                self.bk_resource_eid_B.append('NA')
                                self.bk_resource_kernel_B.append('NA')
                                self.bk_resource_alias_B.append('NA')

                            # look up port information
                            eid_info = endp_data[endp_data_key]['name'].split('-')
                            eid_tmp_port = eid_tmp_resource + '.' + eid_info[3]

                            port_found = False
                            self.bk_port_eid_B.append(eid_tmp_port)
                            for port_data in self.port_data.get('interfaces', []):
                                port_data_key = list(port_data.keys())[0]
                                if port_data_key == eid_tmp_port:
                                    self.bk_port_mac_B.append(port_data[port_data_key]['mac'])
                                    self.bk_port_ssid_B.append(port_data[port_data_key]['ssid'])
                                    self.bk_port_mode_B.append(port_data[port_data_key]['mode'])
                                    self.bk_port_traffic_type_B.append(endp_data[endp_data_key]['tos'])
                                    # (self.cx_profile.side_a_min_bps) # a side tx
                                    self.bk_port_offered_rx_rate_B.append('0')
                                    self.bk_port_offered_tx_rate_B.append(self.cx_profile.side_b_min_bps)  # b side tx
                                    self.bk_port_channel_B.append(port_data[port_data_key]["channel"])
                                    port_found = True
                                    break

                            if port_found is False:
                                self.bk_port_mac_B.append('NA')
                                self.bk_port_ssid_B.append('NA')
                                self.bk_port_mode_B.append('NA')
                                self.bk_port_traffic_type_B.append("NA")
                                self.bk_port_offered_rx_rate_B.append("NA")
                                self.bk_port_offered_tx_rate_B.append("NA")
                                self.bk_port_channel_B.append("NA")

                    elif endp_data[endp_data_key]['tos'] == 'BE':
                        # for multicast the logic is reversed. A is upstream for multicast, B is
                        # downstream for multicast
                        if endp_data[endp_data_key]['a/b'] == "B":
                            self.be_clients_A.append(endp_data[endp_data_key]['name'])
                            self.be_tos_ul_A.append(endp_data[endp_data_key]["tx rate"])
                            self.be_tos_dl_A.append(self._average_client_value(
                                self.client_dl_rates_A, endp_data[endp_data_key]['name'], endp_data[endp_data_key]["rx rate"]))
                            self.be_port_protocol_A.append(endp_data[endp_data_key]['type'])
                            self.be_rx_drop_percent_A.append(endp_data[endp_data_key]["rx drop %"])

                            # Report Table information
                            # use the eid to get the hostname and channel
                            eid_tmp_resource = str(self.name_to_eid(endp_data[endp_data_key]['eid'])[
                                                   0]) + '.' + str(self.name_to_eid(endp_data[endp_data_key]['eid'])[1])
                            # look up the resource
                            resource_found = False
                            for resource_data in self.resource_data.get('resources', []):
                                resource_data_key = list(resource_data.keys())[0]
                                if resource_data_key == eid_tmp_resource:
                                    resource_found = True
                                    self.be_resource_host_A.append(resource_data[resource_data_key]['hostname'])
                                    self.be_resource_hw_ver_A.append(resource_data[resource_data_key]['hw version'])
                                    self.be_resource_eid_A.append(resource_data[resource_data_key]['eid'])
                                    self.be_resource_kernel_A.append(resource_data[resource_data_key]['kernel'])
                                    client_alias = self.create_resource_alias(
                                        eid=resource_data[resource_data_key]['eid'],
                                        host=resource_data[resource_data_key]['hostname'],
                                        hw_version=resource_data[resource_data_key]['hw version'],
                                        kernel=resource_data[resource_data_key]['kernel'])
                                    self.be_resource_alias_A.append(client_alias)

                                    break

                            if resource_found is False:
                                self.be_resource_host_A.append('NA')
                                self.be_resource_hw_ver_A.append('NA')
                                self.be_resource_eid_A.append('NA')
                                self.be_resource_kernel_A.append('NA')
                                self.be_resource_alias_A.append('NA')

                            # look up port information
                            eid_info = endp_data[endp_data_key]['name'].split('-')
                            eid_tmp_port = eid_tmp_resource + '.' + eid_info[3]

                            port_found = False
                            self.be_port_eid_A.append(eid_tmp_port)
                            for port_data in self.port_data.get('interfaces', []):
                                port_data_key = list(port_data.keys())[0]
                                if port_data_key == eid_tmp_port:
                                    self.be_port_mac_A.append(port_data[port_data_key]['mac'])
                                    self.be_port_ssid_A.append(port_data[port_data_key]['ssid'])
                                    self.be_port_mode_A.append(port_data[port_data_key]['mode'])
                                    self.be_port_traffic_type_A.append(endp_data[endp_data_key]['tos'])
                                    self.be_port_offered_rx_rate_A.append(self.cx_profile.side_b_min_bps)  # b side tx
                                    self.be_port_offered_tx_rate_A.append('0')  # a side tx  side_a_min_bps
                                    self.be_port_channel_A.append(port_data[port_data_key]["channel"])
                                    port_found = True
                                    break

                            if port_found is False:
                                self.be_port_mac_A.append('NA')
                                self.be_port_ssid_A.append('NA')
                                self.be_port_mode_A.append('NA')
                                self.be_port_traffic_type_A.append("NA")
                                self.be_port_offered_rx_rate_A.append("NA")
                                self.be_port_offered_tx_rate_A.append("NA")
                                self.be_port_channel_A.append("NA")

                        # for multicast the logic is reversed. A is upstream for multicast, B is
                        # downstream for multicast
                        if endp_data[endp_data_key]['a/b'] == "A":
                            self.be_clients_B.append(endp_data[endp_data_key]['name'])
                            self.be_tos_dl_B.append(self._average_client_value(
                                self.client_dl_rates_B, endp_data[endp_data_key]['name'], endp_data[endp_data_key]["tx rate"]))
                            self.be_tos_ul_B.append(endp_data[endp_data_key]["rx rate"])
                            self.be_port_protocol_B.append(endp_data[endp_data_key]['type'])
                            self.be_rx_drop_percent_B.append(endp_data[endp_data_key]["rx drop %"])

                            # Report Table information
                            # use the eid to get the hostname and channel
                            eid_tmp_resource = str(self.name_to_eid(endp_data[endp_data_key]['eid'])[
                                                   0]) + '.' + str(self.name_to_eid(endp_data[endp_data_key]['eid'])[1])
                            # look up the resource
                            resource_found = False
                            for resource_data in self.resource_data.get('resources', []):
                                resource_data_key = list(resource_data.keys())[0]
                                if resource_data_key == eid_tmp_resource:
                                    resource_found = True
                                    self.be_resource_host_B.append(resource_data[resource_data_key]['hostname'])
                                    self.be_resource_hw_ver_B.append(resource_data[resource_data_key]['hw version'])
                                    self.be_resource_eid_B.append(resource_data[resource_data_key]['eid'])
                                    self.be_resource_kernel_B.append(resource_data[resource_data_key]['kernel'])
                                    client_alias = self.create_resource_alias(
                                        eid=resource_data[resource_data_key]['eid'],
                                        host=resource_data[resource_data_key]['hostname'],
                                        hw_version=resource_data[resource_data_key]['hw version'],
                                        kernel=resource_data[resource_data_key]['kernel'])
                                    self.be_resource_alias_B.append(client_alias)

                                    break

                            if resource_found is False:
                                self.be_resource_host_B.append('NA')
                                self.be_resource_hw_ver_B.append('NA')
                                self.be_resource_eid_B.append('NA')
                                self.be_resource_kernel_B.append('NA')
                                self.be_resource_alias_B.append('NA')

                            # look up port information
                            eid_info = endp_data[endp_data_key]['name'].split('-')
                            eid_tmp_port = eid_tmp_resource + '.' + eid_info[3]

                            port_found = False
                            self.be_port_eid_B.append(eid_tmp_port)
                            for port_data in self.port_data.get('interfaces', []):
                                port_data_key = list(port_data.keys())[0]
                                if port_data_key == eid_tmp_port:
                                    self.be_port_mac_B.append(port_data[port_data_key]['mac'])
                                    self.be_port_ssid_B.append(port_data[port_data_key]['ssid'])
                                    self.be_port_mode_B.append(port_data[port_data_key]['mode'])
                                    self.be_port_traffic_type_B.append(endp_data[endp_data_key]['tos'])
                                    # (self.cx_profile.side_a_min_bps) # a side tx
                                    self.be_port_offered_rx_rate_B.append('0')
                                    self.be_port_offered_tx_rate_B.append(self.cx_profile.side_b_min_bps)  # b side tx
                                    self.be_port_channel_B.append(port_data[port_data_key]["channel"])
                                    port_found = True
                                    break

                            if port_found is False:
                                self.be_port_mac_B.append('NA')
                                self.be_port_ssid_B.append('NA')
                                self.be_port_mode_B.append('NA')
                                self.be_port_traffic_type_B.append("NA")
                                self.be_port_offered_rx_rate_B.append("NA")
                                self.be_port_offered_tx_rate_B.append("NA")
                                self.be_port_channel_B.append("NA")

                    elif endp_data[endp_data_key]['tos'] == 'VI':
                        # for multicast the logic is reversed. A is upstream for multicast, B is
                        # downstream for multicast
                        if endp_data[endp_data_key]['a/b'] == "B":
                            self.vi_clients_A.append(endp_data[endp_data_key]['name'])
                            self.vi_tos_ul_A.append(endp_data[endp_data_key]["tx rate"])
                            self.vi_tos_dl_A.append(self._average_client_value(
                                self.client_dl_rates_A, endp_data[endp_data_key]['name'], endp_data[endp_data_key]["rx rate"]))
                            self.vi_port_protocol_A.append(endp_data[endp_data_key]['type'])
                            self.vi_rx_drop_percent_A.append(endp_data[endp_data_key]["rx drop %"])

                            # Report Table information
                            # use the eid to get the hostname and channel
                            eid_tmp_resource = str(self.name_to_eid(endp_data[endp_data_key]['eid'])[
                                                   0]) + '.' + str(self.name_to_eid(endp_data[endp_data_key]['eid'])[1])
                            # look up the resource
                            resource_found = False
                            for resource_data in self.resource_data.get('resources', []):
                                resource_data_key = list(resource_data.keys())[0]
                                if resource_data_key == eid_tmp_resource:
                                    resource_found = True
                                    self.vi_resource_host_A.append(resource_data[resource_data_key]['hostname'])
                                    self.vi_resource_hw_ver_A.append(resource_data[resource_data_key]['hw version'])
                                    self.vi_resource_eid_A.append(resource_data[resource_data_key]['eid'])
                                    self.vi_resource_kernel_A.append(resource_data[resource_data_key]['kernel'])
                                    client_alias = self.create_resource_alias(
                                        eid=resource_data[resource_data_key]['eid'],
                                        host=resource_data[resource_data_key]['hostname'],
                                        hw_version=resource_data[resource_data_key]['hw version'],
                                        kernel=resource_data[resource_data_key]['kernel'])
                                    self.vi_resource_alias_A.append(client_alias)

                                    break

                            if resource_found is False:
                                self.vi_resource_host_A.append('NA')
                                self.vi_resource_hw_ver_A.append('NA')
                                self.vi_resource_eid_A.append('NA')
                                self.vi_resource_kernel_A.append('NA')
                                self.vi_resource_alias_A.append('NA')

                            # look up port information
                            eid_info = endp_data[endp_data_key]['name'].split('-')
                            eid_tmp_port = eid_tmp_resource + '.' + eid_info[3]

                            port_found = False
                            self.vi_port_eid_A.append(eid_tmp_port)
                            for port_data in self.port_data.get('interfaces', []):
                                port_data_key = list(port_data.keys())[0]
                                if port_data_key == eid_tmp_port:
                                    self.vi_port_mac_A.append(port_data[port_data_key]['mac'])
                                    self.vi_port_ssid_A.append(port_data[port_data_key]['ssid'])
                                    self.vi_port_mode_A.append(port_data[port_data_key]['mode'])
                                    self.vi_port_traffic_type_A.append(endp_data[endp_data_key]['tos'])
                                    self.vi_port_offered_rx_rate_A.append(self.cx_profile.side_b_min_bps)  # b side tx
                                    self.vi_port_offered_tx_rate_A.append('0')  # a side tx, side_a_min_bps
                                    self.vi_port_channel_A.append(port_data[port_data_key]["channel"])
                                    port_found = True
                                    break

                            if port_found is False:
                                self.vi_port_mac_A.append('NA')
                                self.vi_port_ssid_A.append('NA')
                                self.vi_port_mode_A.append('NA')
                                self.vi_port_traffic_type_A.append("NA")
                                self.vi_port_offered_rx_rate_A.append("NA")
                                self.vi_port_offered_tx_rate_A.append("NA")
                                self.vi_port_channel_A.append("NA")

                        # for multicast the logic is reversed. A is upstream for multicast, B is
                        # downstream for multicast
                        if endp_data[endp_data_key]['a/b'] == "A":
                            self.vi_clients_B.append(endp_data[endp_data_key]['name'])
                            self.vi_tos_dl_B.append(self._average_client_value(
                                self.client_dl_rates_B, endp_data[endp_data_key]['name'], endp_data[endp_data_key]["tx rate"]))
                            self.vi_tos_ul_B.append(endp_data[endp_data_key]["rx rate"])
                            self.vi_port_protocol_B.append(endp_data[endp_data_key]['type'])
                            self.vi_rx_drop_percent_B.append(endp_data[endp_data_key]["rx drop %"])

                            # Report Table information
                            # use the eid to get the hostname and channel
                            eid_tmp_resource = str(self.name_to_eid(endp_data[endp_data_key]['eid'])[
                                                   0]) + '.' + str(self.name_to_eid(endp_data[endp_data_key]['eid'])[1])
                            # look up the resource
                            resource_found = False
                            for resource_data in self.resource_data.get('resources', []):
                                resource_data_key = list(resource_data.keys())[0]
                                if resource_data_key == eid_tmp_resource:
                                    resource_found = True
                                    self.vi_resource_host_B.append(resource_data[resource_data_key]['hostname'])
                                    self.vi_resource_hw_ver_B.append(resource_data[resource_data_key]['hw version'])
                                    self.vi_resource_eid_B.append(resource_data[resource_data_key]['eid'])
                                    self.vi_resource_kernel_B.append(resource_data[resource_data_key]['kernel'])
                                    client_alias = self.create_resource_alias(
                                        eid=resource_data[resource_data_key]['eid'],
                                        host=resource_data[resource_data_key]['hostname'],
                                        hw_version=resource_data[resource_data_key]['hw version'],
                                        kernel=resource_data[resource_data_key]['kernel'])
                                    self.vi_resource_alias_B.append(client_alias)

                                    break

                            if resource_found is False:
                                self.vi_resource_host_B.append('NA')
                                self.vi_resource_hw_ver_B.append('NA')
                                self.vi_resource_eid_B.append('NA')
                                self.vi_resource_kernel_B.append('NA')
                                self.vi_resource_alias_B.append('NA')

                            # look up port information
                            eid_info = endp_data[endp_data_key]['name'].split('-')
                            eid_tmp_port = eid_tmp_resource + '.' + eid_info[3]

                            port_found = False
                            self.vi_port_eid_B.append(eid_tmp_port)
                            for port_data in self.port_data.get('interfaces', []):
                                port_data_key = list(port_data.keys())[0]
                                if port_data_key == eid_tmp_port:
                                    self.vi_port_mac_B.append(port_data[port_data_key]['mac'])
                                    self.vi_port_ssid_B.append(port_data[port_data_key]['ssid'])
                                    self.vi_port_mode_B.append(port_data[port_data_key]['mode'])
                                    self.vi_port_traffic_type_B.append(endp_data[endp_data_key]['tos'])
                                    self.vi_port_offered_rx_rate_B.append(self.cx_profile.side_a_min_bps)  # a side tx
                                    # (self.cx_profile.side_b_min_bps) # b side tx
                                    self.vi_port_offered_tx_rate_B.append('0')
                                    self.vi_port_channel_B.append(port_data[port_data_key]["channel"])
                                    port_found = True
                                    break

                            if port_found is False:
                                self.vi_port_mac_B.append('NA')
                                self.vi_port_ssid_B.append('NA')
                                self.vi_port_mode_B.append('NA')
                                self.vi_port_traffic_type_B.append("NA")
                                self.vi_port_offered_rx_rate_B.append("NA")
                                self.vi_port_offered_tx_rate_B.append("NA")
                                self.vi_port_channel_B.append("NA")

                    elif endp_data[endp_data_key]['tos'] == 'VO':
                        # for multicast the logic is reversed. A is upstream for multicast, B is
                        # downstream for multicast
                        if endp_data[endp_data_key]['a/b'] == "B":
                            self.vo_clients_A.append(endp_data[endp_data_key]['name'])
                            self.vo_tos_ul_A.append(endp_data[endp_data_key]["tx rate"])
                            self.vo_tos_dl_A.append(self._average_client_value(
                                self.client_dl_rates_A, endp_data[endp_data_key]['name'], endp_data[endp_data_key]["rx rate"]))
                            self.vo_port_protocol_A.append(endp_data[endp_data_key]['type'])
                            self.vo_rx_drop_percent_A.append(endp_data[endp_data_key]["rx drop %"])

                            # Report Table information
                            # use the eid to get the hostname and channel
                            eid_tmp_resource = str(self.name_to_eid(endp_data[endp_data_key]['eid'])[
                                                   0]) + '.' + str(self.name_to_eid(endp_data[endp_data_key]['eid'])[1])
                            # look up the resource
                            resource_found = False
                            for resource_data in self.resource_data.get('resources', []):
                                resource_data_key = list(resource_data.keys())[0]
                                if resource_data_key == eid_tmp_resource:
                                    resource_found = True
                                    self.vo_resource_host_A.append(resource_data[resource_data_key]['hostname'])
                                    self.vo_resource_hw_ver_A.append(resource_data[resource_data_key]['hw version'])
                                    self.vo_resource_eid_A.append(resource_data[resource_data_key]['eid'])
                                    self.vo_resource_kernel_A.append(resource_data[resource_data_key]['kernel'])
                                    client_alias = self.create_resource_alias(
                                        eid=resource_data[resource_data_key]['eid'],
                                        host=resource_data[resource_data_key]['hostname'],
                                        hw_version=resource_data[resource_data_key]['hw version'],
                                        kernel=resource_data[resource_data_key]['kernel'])
                                    self.vo_resource_alias_A.append(client_alias)

                                    break

                            if resource_found is False:
                                self.vo_resource_host_A.append('NA')
                                self.vo_resource_hw_ver_A.append('NA')
                                self.vo_resource_eid_A.append('NA')
                                self.vo_resource_kernel_A.append('NA')
                                self.vo_resource_alias_A.append('NA')

                            # look up port information
                            eid_info = endp_data[endp_data_key]['name'].split('-')
                            eid_tmp_port = eid_tmp_resource + '.' + eid_info[3]

                            port_found = False
                            self.vo_port_eid_A.append(eid_tmp_port)
                            for port_data in self.port_data.get('interfaces', []):
                                port_data_key = list(port_data.keys())[0]
                                if port_data_key == eid_tmp_port:
                                    self.vo_port_mac_A.append(port_data[port_data_key]['mac'])
                                    self.vo_port_ssid_A.append(port_data[port_data_key]['ssid'])
                                    self.vo_port_mode_A.append(port_data[port_data_key]['mode'])
                                    self.vo_port_traffic_type_A.append(endp_data[endp_data_key]['tos'])
                                    self.vo_port_offered_rx_rate_A.append(self.cx_profile.side_b_min_bps)  # b side tx
                                    self.vo_port_offered_tx_rate_A.append('0')  # a side tx  side_a_min_bps
                                    self.vo_port_channel_A.append(port_data[port_data_key]["channel"])
                                    port_found = True
                                    break

                            if port_found is False:
                                self.vo_port_mac_A.append('NA')
                                self.vo_port_ssid_A.append('NA')
                                self.vo_port_mode_A.append('NA')
                                self.vo_port_traffic_type_A.append("NA")
                                self.vo_port_offered_rx_rate_A.append("NA")
                                self.vo_port_offered_tx_rate_A.append("NA")
                                self.vo_port_channel_A.append("NA")

                        # for multicast the logic is reversed. A is upstream for multicast, B is
                        # downstream for multicast
                        if endp_data[endp_data_key]['a/b'] == "A":
                            self.vo_clients_B.append(endp_data[endp_data_key]['name'])
                            self.vo_tos_dl_B.append(self._average_client_value(
                                self.client_dl_rates_B, endp_data[endp_data_key]['name'], endp_data[endp_data_key]["tx rate"]))
                            self.vo_tos_ul_B.append(endp_data[endp_data_key]["rx rate"])
                            self.vo_port_protocol_B.append(endp_data[endp_data_key]['type'])
                            self.vo_rx_drop_percent_B.append(endp_data[endp_data_key]["rx drop %"])

                            # Report Table information
                            # use the eid to get the hostname and channel
                            eid_tmp_resource = str(self.name_to_eid(endp_data[endp_data_key]['eid'])[
                                                   0]) + '.' + str(self.name_to_eid(endp_data[endp_data_key]['eid'])[1])
                            # look up the resource
                            resource_found = False
                            for resource_data in self.resource_data.get('resources', []):
                                resource_data_key = list(resource_data.keys())[0]
                                if resource_data_key == eid_tmp_resource:
                                    resource_found = True
                                    self.vo_resource_host_B.append(resource_data[resource_data_key]['hostname'])
                                    self.vo_resource_hw_ver_B.append(resource_data[resource_data_key]['hw version'])
                                    self.vo_resource_eid_B.append(resource_data[resource_data_key]['eid'])
                                    self.vo_resource_kernel_B.append(resource_data[resource_data_key]['kernel'])
                                    client_alias = self.create_resource_alias(
                                        eid=resource_data[resource_data_key]['eid'],
                                        host=resource_data[resource_data_key]['hostname'],
                                        hw_version=resource_data[resource_data_key]['hw version'],
                                        kernel=resource_data[resource_data_key]['kernel'])
                                    self.vo_resource_alias_B.append(client_alias)

                                    break

                            if resource_found is False:
                                self.vo_resource_host_B.append('NA')
                                self.vo_resource_hw_ver_B.append('NA')
                                self.vo_resource_eid_B.append('NA')
                                self.vo_resource_kernel_B.append('NA')
                                self.vo_resource_alias_B.append('NA')

                            # look up port information
                            eid_info = endp_data[endp_data_key]['name'].split('-')
                            eid_tmp_port = eid_tmp_resource + '.' + eid_info[3]

                            port_found = False
                            self.vo_port_eid_B.append(eid_tmp_port)
                            for port_data in self.port_data.get('interfaces', []):
                                port_data_key = list(port_data.keys())[0]
                                if port_data_key == eid_tmp_port:
                                    self.vo_port_mac_B.append(port_data[port_data_key]['mac'])
                                    self.vo_port_ssid_B.append(port_data[port_data_key]['ssid'])
                                    self.vo_port_mode_B.append(port_data[port_data_key]['mode'])
                                    self.vo_port_traffic_type_B.append(endp_data[endp_data_key]['tos'])
                                    # (self.cx_profile.side_a_min_bps) # a side tx
                                    self.vo_port_offered_rx_rate_B.append('0')
                                    self.vo_port_offered_tx_rate_B.append(self.cx_profile.side_b_min_bps)  # b side tx
                                    self.vo_port_channel_B.append(port_data[port_data_key]["channel"])
                                    port_found = True
                                    break

                            if port_found is False:
                                self.vo_port_mac_B.append('NA')
                                self.vo_port_ssid_B.append('NA')
                                self.vo_port_mode_B.append('NA')
                                self.vo_port_traffic_type_B.append("NA")
                                self.vo_port_offered_rx_rate_B.append("NA")
                                self.vo_port_offered_tx_rate_B.append("NA")
                                self.vo_port_channel_B.append("NA")

                # for unicast the upstream is B and downstream is A
                # note for B tx is download and rx is uploat
                # TODO support  'LF'
                elif endp_data[endp_data_key]['type'] == 'LF/TCP' or endp_data[endp_data_key]['type'] == 'LF/UDP':
                    if endp_data[endp_data_key]['tos'] == 'BK':
                        if endp_data[endp_data_key]['a/b'] == "A":
                            self.bk_clients_A.append(endp_data[endp_data_key]['name'])
                            self.bk_tos_ul_A.append(endp_data[endp_data_key]["tx rate"])
                            self.bk_tos_dl_A.append(endp_data[endp_data_key]["rx rate"])
                            self.bk_port_protocol_A.append(endp_data[endp_data_key]['type'])
                            self.bk_rx_drop_percent_A.append(endp_data[endp_data_key]["rx drop %"])

                            # Report Table information
                            # use the eid to get the hostname and channel
                            eid_tmp_resource = str(self.name_to_eid(endp_data[endp_data_key]['eid'])[
                                                   0]) + '.' + str(self.name_to_eid(endp_data[endp_data_key]['eid'])[1])
                            # look up the resource may need to have try except to handle cases where
                            # there is an issue getting data
                            resource_found = False
                            for resource_data in self.resource_data.get('resources', []):
                                resource_data_key = list(resource_data.keys())[0]
                                if resource_data_key == eid_tmp_resource:
                                    resource_found = True
                                    self.bk_resource_host_A.append(resource_data[resource_data_key]['hostname'])
                                    self.bk_resource_hw_ver_A.append(resource_data[resource_data_key]['hw version'])
                                    self.bk_resource_eid_A.append(resource_data[resource_data_key]['eid'])
                                    self.bk_resource_kernel_A.append(resource_data[resource_data_key]['kernel'])
                                    client_alias = self.create_resource_alias(
                                        eid=resource_data[resource_data_key]['eid'],
                                        host=resource_data[resource_data_key]['hostname'],
                                        hw_version=resource_data[resource_data_key]['hw version'],
                                        kernel=resource_data[resource_data_key]['kernel'])
                                    self.bk_resource_alias_A.append(client_alias)

                            if resource_found is False:
                                self.bk_resource_host_A.append('NA')
                                self.bk_resource_hw_ver_A.append('NA')
                                self.bk_resource_eid_A.append('NA')
                                self.bk_resource_kernel_A.append('NA')
                                self.bk_resource_alias_A.append('NA')
                                break

                            # look up port information
                            eid_info = endp_data[endp_data_key]['name'].split('-')
                            eid_tmp_port = eid_tmp_resource + '.' + eid_info[1]

                            port_found = False
                            self.bk_port_eid_A.append(eid_tmp_port)
                            for port_data in self.port_data.get('interfaces', []):
                                port_data_key = list(port_data.keys())[0]
                                if port_data_key == eid_tmp_port:
                                    self.bk_port_mac_A.append(port_data[port_data_key]['mac'])
                                    self.bk_port_ssid_A.append(port_data[port_data_key]['ssid'])
                                    self.bk_port_mode_A.append(port_data[port_data_key]['mode'])
                                    self.bk_port_traffic_type_A.append(endp_data[endp_data_key]['tos'])
                                    self.bk_port_offered_rx_rate_A.append(self.cx_profile.side_b_min_bps)  # b side tx
                                    self.bk_port_offered_tx_rate_A.append(self.cx_profile.side_a_min_bps)  # a side tx
                                    self.bk_port_channel_A.append(port_data[port_data_key]["channel"])
                                    port_found = True
                                    break

                            if port_found is False:
                                self.bk_port_mac_A.append('NA')
                                self.bk_port_ssid_A.append('NA')
                                self.bk_port_mode_A.append('NA')
                                self.bk_port_traffic_type_A.append("NA")
                                self.bk_port_offered_rx_rate_A.append("NA")
                                self.bk_port_offered_tx_rate_A.append("NA")
                                self.bk_port_channel_A.append("NA")

                        # for unicast the upstream is B and downstream is A
                        if endp_data[endp_data_key]['a/b'] == "B":
                            self.bk_clients_B.append(endp_data[endp_data_key]['name'])
                            self.bk_tos_dl_B.append(endp_data[endp_data_key]["tx rate"])
                            self.bk_tos_ul_B.append(endp_data[endp_data_key]["rx rate"])
                            self.bk_port_protocol_B.append(endp_data[endp_data_key]['type'])
                            self.bk_rx_drop_percent_B.append(endp_data[endp_data_key]["rx drop %"])

                            # Report Table information
                            # use the eid to get the hostname and channel
                            eid_tmp_resource = str(self.name_to_eid(endp_data[endp_data_key]['eid'])[
                                                   0]) + '.' + str(self.name_to_eid(endp_data[endp_data_key]['eid'])[1])
                            # look up the resource may need to have try except to handle cases where
                            # there is an issue getting data
                            resource_found = False
                            for resource_data in self.resource_data.get('resources', []):
                                resource_data_key = list(resource_data.keys())[0]
                                if resource_data_key == eid_tmp_resource:
                                    resource_found = True
                                    self.bk_resource_host_B.append(resource_data[resource_data_key]['hostname'])
                                    self.bk_resource_hw_ver_B.append(resource_data[resource_data_key]['hw version'])
                                    self.bk_resource_eid_B.append(resource_data[resource_data_key]['eid'])
                                    self.bk_resource_kernel_B.append(resource_data[resource_data_key]['kernel'])
                                    client_alias = self.create_resource_alias(
                                        eid=resource_data[resource_data_key]['eid'],
                                        host=resource_data[resource_data_key]['hostname'],
                                        hw_version=resource_data[resource_data_key]['hw version'],
                                        kernel=resource_data[resource_data_key]['kernel'])
                                    self.bk_resource_alias_B.append(client_alias)

                                    break

                            if resource_found is False:
                                self.bk_resource_host_B.append('NA')
                                self.bk_resource_hw_ver_B.append('NA')
                                self.bk_resource_eid_B.append('NA')
                                self.bk_resource_kernel_B.append('NA')
                                self.bk_resource_alias_B.append('NA')

                            # look up port information
                            eid_info = endp_data[endp_data_key]['name'].split('-')
                            eid_tmp_port = eid_tmp_resource + '.' + eid_info[1]

                            port_found = False
                            self.bk_port_eid_B.append(eid_tmp_port)
                            for port_data in self.port_data.get('interfaces', []):
                                port_data_key = list(port_data.keys())[0]
                                if port_data_key == eid_tmp_port:
                                    self.bk_port_mac_B.append(port_data[port_data_key]['mac'])
                                    self.bk_port_ssid_B.append(port_data[port_data_key]['ssid'])
                                    self.bk_port_mode_B.append(port_data[port_data_key]['mode'])
                                    self.bk_port_traffic_type_B.append(endp_data[endp_data_key]['tos'])
                                    self.bk_port_offered_rx_rate_B.append(self.cx_profile.side_b_min_bps)  # b side tx
                                    self.bk_port_offered_tx_rate_B.append(self.cx_profile.side_a_min_bps)  # a side tx
                                    self.bk_port_channel_B.append(port_data[port_data_key]["channel"])
                                    port_found = True
                                    break

                            if port_found is False:
                                self.bk_port_mac_B.append('NA')
                                self.bk_port_ssid_B.append('NA')
                                self.bk_port_mode_B.append('NA')
                                self.bk_port_traffic_type_B.append("NA")
                                self.bk_port_offered_rx_rate_B.append("NA")
                                self.bk_port_offered_tx_rate_B.append("NA")
                                self.bk_port_channel_B.append("NA")

                    # for unicast the upstream is B and downstream is A
                    elif endp_data[endp_data_key]['tos'] == 'BE':

                        # for unicast the upstream is B and downstream is A
                        if endp_data[endp_data_key]['a/b'] == "A":
                            self.be_clients_A.append(endp_data[endp_data_key]['name'])
                            self.be_tos_ul_A.append(endp_data[endp_data_key]["tx rate"])
                            self.be_tos_dl_A.append(endp_data[endp_data_key]["rx rate"])
                            self.be_port_protocol_A.append(endp_data[endp_data_key]['type'])
                            self.be_rx_drop_percent_A.append(endp_data[endp_data_key]["rx drop %"])

                            # Report Table information
                            # use the eid to get the hostname and channel
                            eid_tmp_resource = str(self.name_to_eid(endp_data[endp_data_key]['eid'])[
                                                   0]) + '.' + str(self.name_to_eid(endp_data[endp_data_key]['eid'])[1])
                            # look up the resource may need to have try except to handle cases where
                            # there is an issue getting data
                            resource_found = False
                            for resource_data in self.resource_data.get('resources', []):
                                resource_data_key = list(resource_data.keys())[0]
                                if resource_data_key == eid_tmp_resource:
                                    resource_found = True
                                    self.be_resource_host_A.append(resource_data[resource_data_key]['hostname'])
                                    self.be_resource_hw_ver_A.append(resource_data[resource_data_key]['hw version'])
                                    self.be_resource_eid_A.append(resource_data[resource_data_key]['eid'])
                                    self.be_resource_kernel_A.append(resource_data[resource_data_key]['kernel'])
                                    client_alias = self.create_resource_alias(
                                        eid=resource_data[resource_data_key]['eid'],
                                        host=resource_data[resource_data_key]['hostname'],
                                        hw_version=resource_data[resource_data_key]['hw version'],
                                        kernel=resource_data[resource_data_key]['kernel'])
                                    self.be_resource_alias_A.append(client_alias)

                                    break

                            if resource_found is False:
                                self.be_resource_host_A.append('NA')
                                self.be_resource_hw_ver_A.append('NA')
                                self.be_resource_eid_A.append('NA')
                                self.be_resource_kernel_A.append('NA')
                                self.be_resource_alias_A.append('NA')

                            # look up port information
                            eid_info = endp_data[endp_data_key]['name'].split('-')
                            eid_tmp_port = eid_tmp_resource + '.' + eid_info[1]

                            port_found = False
                            self.be_port_eid_A.append(eid_tmp_port)
                            for port_data in self.port_data.get('interfaces', []):
                                port_data_key = list(port_data.keys())[0]
                                if port_data_key == eid_tmp_port:
                                    self.be_port_mac_A.append(port_data[port_data_key]['mac'])
                                    self.be_port_ssid_A.append(port_data[port_data_key]['ssid'])
                                    self.be_port_mode_A.append(port_data[port_data_key]['mode'])
                                    self.be_port_traffic_type_A.append(endp_data[endp_data_key]['tos'])
                                    self.be_port_offered_rx_rate_A.append(self.cx_profile.side_b_min_bps)  # b side tx
                                    self.be_port_offered_tx_rate_A.append(self.cx_profile.side_a_min_bps)  # a side tx
                                    self.be_port_channel_A.append(port_data[port_data_key]["channel"])
                                    port_found = True
                                    break

                            if port_found is False:
                                self.be_port_mac_A.append('NA')
                                self.be_port_ssid_A.append('NA')
                                self.be_port_mode_A.append('NA')
                                self.be_port_traffic_type_A.append("NA")
                                self.be_port_offered_rx_rate_A.append("NA")
                                self.be_port_offered_tx_rate_A.append("NA")
                                self.be_port_channel_A.append("NA")

                        # for unicast the upstream is B and downstream is A
                        if endp_data[endp_data_key]['a/b'] == "B":
                            self.be_clients_B.append(endp_data[endp_data_key]['name'])
                            self.be_tos_dl_B.append(endp_data[endp_data_key]["tx rate"])
                            self.be_tos_ul_B.append(endp_data[endp_data_key]["rx rate"])
                            self.be_port_protocol_B.append(endp_data[endp_data_key]['type'])
                            self.be_rx_drop_percent_B.append(endp_data[endp_data_key]["rx drop %"])

                            # Report Table information
                            # use the eid to get the hostname and channel
                            eid_tmp_resource = str(self.name_to_eid(endp_data[endp_data_key]['eid'])[
                                                   0]) + '.' + str(self.name_to_eid(endp_data[endp_data_key]['eid'])[1])
                            # look up the resource may need to have try except to handle cases where
                            # there is an issue getting data
                            resource_found = False
                            for resource_data in self.resource_data.get('resources', []):
                                resource_data_key = list(resource_data.keys())[0]
                                if resource_data_key == eid_tmp_resource:
                                    resource_found = True
                                    self.be_resource_host_B.append(resource_data[resource_data_key]['hostname'])
                                    self.be_resource_hw_ver_B.append(resource_data[resource_data_key]['hw version'])
                                    self.be_resource_eid_B.append(resource_data[resource_data_key]['eid'])
                                    self.be_resource_kernel_B.append(resource_data[resource_data_key]['kernel'])
                                    client_alias = self.create_resource_alias(
                                        eid=resource_data[resource_data_key]['eid'],
                                        host=resource_data[resource_data_key]['hostname'],
                                        hw_version=resource_data[resource_data_key]['hw version'],
                                        kernel=resource_data[resource_data_key]['kernel'])
                                    self.be_resource_alias_B.append(client_alias)

                                    break

                            if resource_found is False:
                                self.be_resource_host_B.append('NA')
                                self.be_resource_hw_ver_B.append('NA')
                                self.be_resource_eid_B.append('NA')
                                self.be_resource_kernel_B.append('NA')
                                self.be_resource_alias_B.append('NA')

                            # look up port information
                            eid_info = endp_data[endp_data_key]['name'].split('-')
                            eid_tmp_port = eid_tmp_resource + '.' + eid_info[1]

                            port_found = False
                            self.be_port_eid_B.append(eid_tmp_port)

                            for port_data in self.port_data.get('interfaces', []):
                                port_data_key = list(port_data.keys())[0]
                                if port_data_key == eid_tmp_port:
                                    self.be_port_mac_B.append(port_data[port_data_key]['mac'])
                                    self.be_port_ssid_B.append(port_data[port_data_key]['ssid'])
                                    self.be_port_mode_B.append(port_data[port_data_key]['mode'])
                                    self.be_port_traffic_type_B.append(endp_data[endp_data_key]['tos'])
                                    self.be_port_offered_rx_rate_B.append(self.cx_profile.side_b_min_bps)  # b side tx
                                    self.be_port_offered_tx_rate_B.append(self.cx_profile.side_a_min_bps)  # a side tx
                                    self.be_port_channel_B.append(port_data[port_data_key]["channel"])
                                    port_found = True
                                    break

                            if port_found is False:
                                self.be_port_mac_B.append('NA')
                                self.be_port_ssid_B.append('NA')
                                self.be_port_mode_B.append('NA')
                                self.be_port_traffic_type_B.append("NA")
                                self.be_port_offered_rx_rate_B.append("NA")
                                self.be_port_offered_tx_rate_B.append("NA")
                                self.be_port_channel_B.append("NA")

                    elif endp_data[endp_data_key]['tos'] == 'VI':
                        # for unicast the upstream is B and downstream is A
                        if endp_data[endp_data_key]['a/b'] == "A":
                            self.vi_clients_A.append(endp_data[endp_data_key]['name'])
                            self.vi_tos_ul_A.append(endp_data[endp_data_key]["tx rate"])
                            self.vi_tos_dl_A.append(endp_data[endp_data_key]["rx rate"])
                            self.vi_port_protocol_A.append(endp_data[endp_data_key]['type'])
                            self.vi_rx_drop_percent_A.append(endp_data[endp_data_key]["rx drop %"])

                            # Report Table information
                            # use the eid to get the hostname and channel
                            eid_tmp_resource = str(self.name_to_eid(endp_data[endp_data_key]['eid'])[
                                                   0]) + '.' + str(self.name_to_eid(endp_data[endp_data_key]['eid'])[1])
                            # look up the resource may need to have try except to handle cases where
                            # there is an issue getting data
                            resource_found = False
                            for resource_data in self.resource_data.get('resources', []):
                                resource_data_key = list(resource_data.keys())[0]
                                if resource_data_key == eid_tmp_resource:
                                    resource_found = True
                                    self.vi_resource_host_A.append(resource_data[resource_data_key]['hostname'])
                                    self.vi_resource_hw_ver_A.append(resource_data[resource_data_key]['hw version'])
                                    self.vi_resource_eid_A.append(resource_data[resource_data_key]['eid'])
                                    self.vi_resource_kernel_A.append(resource_data[resource_data_key]['kernel'])
                                    client_alias = self.create_resource_alias(
                                        eid=resource_data[resource_data_key]['eid'],
                                        host=resource_data[resource_data_key]['hostname'],
                                        hw_version=resource_data[resource_data_key]['hw version'],
                                        kernel=resource_data[resource_data_key]['kernel'])
                                    self.vi_resource_alias_A.append(client_alias)

                                    break

                            if resource_found is False:
                                self.vi_resource_host_A.append('NA')
                                self.vi_resource_hw_ver_A.append('NA')
                                self.vi_resource_eid_A.append('NA')
                                self.vi_resource_kernel_A.append('NA')
                                self.vi_resource_alias_A.append(client_alias)

                            # look up port information
                            eid_info = endp_data[endp_data_key]['name'].split('-')
                            eid_tmp_port = eid_tmp_resource + '.' + eid_info[1]

                            port_found = False
                            self.vi_port_eid_A.append(eid_tmp_port)
                            for port_data in self.port_data.get('interfaces', []):
                                port_data_key = list(port_data.keys())[0]
                                if port_data_key == eid_tmp_port:
                                    self.vi_port_mac_A.append(port_data[port_data_key]['mac'])
                                    self.vi_port_ssid_A.append(port_data[port_data_key]['ssid'])
                                    self.vi_port_mode_A.append(port_data[port_data_key]['mode'])
                                    self.vi_port_traffic_type_A.append(endp_data[endp_data_key]['tos'])
                                    self.vi_port_offered_rx_rate_A.append(self.cx_profile.side_b_min_bps)  # b side tx
                                    self.vi_port_offered_tx_rate_A.append(self.cx_profile.side_a_min_bps)  # a side tx
                                    self.vi_port_channel_A.append(port_data[port_data_key]["channel"])
                                    port_found = True
                                    break

                            if port_found is False:
                                self.vi_port_mac_A.append('NA')
                                self.vi_port_ssid_A.append('NA')
                                self.vi_port_mode_A.append('NA')
                                self.vi_port_traffic_type_A.append("NA")
                                self.vi_port_offered_rx_rate_A.append("NA")
                                self.vi_port_offered_tx_rate_A.append("NA")
                                self.vi_port_channel_A.append("NA")

                        # for unicast the upstream is B and downstream is A
                        if endp_data[endp_data_key]['a/b'] == "B":
                            self.vi_clients_B.append(endp_data[endp_data_key]['name'])
                            self.vi_tos_dl_B.append(endp_data[endp_data_key]["tx rate"])
                            self.vi_tos_ul_B.append(endp_data[endp_data_key]["rx rate"])
                            self.vi_port_protocol_B.append(endp_data[endp_data_key]['type'])
                            self.vi_rx_drop_percent_B.append(endp_data[endp_data_key]["rx drop %"])

                            # Report Table information
                            # use the eid to get the hostname and channel
                            eid_tmp_resource = str(self.name_to_eid(endp_data[endp_data_key]['eid'])[
                                                   0]) + '.' + str(self.name_to_eid(endp_data[endp_data_key]['eid'])[1])
                            # look up the resource may need to have try except to handle cases where
                            # there is an issue getting data
                            resource_found = False
                            for resource_data in self.resource_data.get('resources', []):
                                resource_data_key = list(resource_data.keys())[0]
                                if resource_data_key == eid_tmp_resource:
                                    resource_found = True
                                    self.vi_resource_host_B.append(resource_data[resource_data_key]['hostname'])
                                    self.vi_resource_hw_ver_B.append(resource_data[resource_data_key]['hw version'])
                                    self.vi_resource_eid_B.append(resource_data[resource_data_key]['eid'])
                                    self.vi_resource_kernel_B.append(resource_data[resource_data_key]['kernel'])
                                    client_alias = self.create_resource_alias(
                                        eid=resource_data[resource_data_key]['eid'],
                                        host=resource_data[resource_data_key]['hostname'],
                                        hw_version=resource_data[resource_data_key]['hw version'],
                                        kernel=resource_data[resource_data_key]['kernel'])
                                    self.vi_resource_alias_B.append(client_alias)
                                    break

                            if resource_found is False:
                                self.vi_resource_host_B.append('NA')
                                self.vi_resource_hw_ver_B.append('NA')
                                self.vi_resource_eid_B.append('NA')
                                self.vi_resource_kernel_B.append('NA')
                                self.vi_resource_alias_B.append('NA')

                            # look up port information
                            eid_info = endp_data[endp_data_key]['name'].split('-')
                            eid_tmp_port = eid_tmp_resource + '.' + eid_info[1]

                            port_found = False
                            self.vi_port_eid_B.append(eid_tmp_port)
                            for port_data in self.port_data.get('interfaces', []):
                                port_data_key = list(port_data.keys())[0]
                                if port_data_key == eid_tmp_port:
                                    self.vi_port_mac_B.append(port_data[port_data_key]['mac'])
                                    self.vi_port_ssid_B.append(port_data[port_data_key]['ssid'])
                                    self.vi_port_mode_B.append(port_data[port_data_key]['mode'])
                                    self.vi_port_traffic_type_B.append(endp_data[endp_data_key]['tos'])
                                    self.vi_port_offered_rx_rate_B.append(self.cx_profile.side_b_min_bps)  # b side tx
                                    self.vi_port_offered_tx_rate_B.append(self.cx_profile.side_a_min_bps)  # a side tx
                                    self.vi_port_channel_B.append(port_data[port_data_key]["channel"])

                                    port_found = True
                                    break

                            if port_found is False:
                                self.vi_port_mac_B.append('NA')
                                self.vi_port_ssid_B.append('NA')
                                self.vi_port_mode_B.append('NA')
                                self.vi_port_traffic_type_B.append("NA")
                                self.vi_port_offered_rx_rate_B.append("NA")
                                self.vi_port_offered_tx_rate_B.append("NA")
                                self.vi_port_channel_B.append("NA")

                    elif endp_data[endp_data_key]['tos'] == 'VO':
                        # for unicast the upstream is B and downstream is A
                        if endp_data[endp_data_key]['a/b'] == "A":
                            self.vo_clients_A.append(endp_data[endp_data_key]['name'])
                            self.vo_tos_ul_A.append(endp_data[endp_data_key]["tx rate"])
                            self.vo_tos_dl_A.append(endp_data[endp_data_key]["rx rate"])
                            self.vo_port_protocol_A.append(endp_data[endp_data_key]['type'])
                            self.vo_rx_drop_percent_A.append(endp_data[endp_data_key]["rx drop %"])

                            # Report Table information
                            # use the eid to get the hostname and channel
                            eid_tmp_resource = str(self.name_to_eid(endp_data[endp_data_key]['eid'])[
                                                   0]) + '.' + str(self.name_to_eid(endp_data[endp_data_key]['eid'])[1])
                            # look up the resource may need to have try except to handle cases where
                            # there is an issue getting data
                            resource_found = False
                            for resource_data in self.resource_data.get('resources', []):
                                resource_data_key = list(resource_data.keys())[0]
                                if resource_data_key == eid_tmp_resource:
                                    resource_found = True
                                    self.vo_resource_host_A.append(resource_data[resource_data_key]['hostname'])
                                    self.vo_resource_hw_ver_A.append(resource_data[resource_data_key]['hw version'])
                                    self.vo_resource_eid_A.append(resource_data[resource_data_key]['eid'])
                                    self.vo_resource_kernel_A.append(resource_data[resource_data_key]['kernel'])
                                    client_alias = self.create_resource_alias(
                                        eid=resource_data[resource_data_key]['eid'],
                                        host=resource_data[resource_data_key]['hostname'],
                                        hw_version=resource_data[resource_data_key]['hw version'],
                                        kernel=resource_data[resource_data_key]['kernel'])
                                    self.vo_resource_alias_A.append(client_alias)
                                    break

                            if resource_found is False:
                                self.vo_resource_host_A.append('NA')
                                self.vo_resource_hw_ver_A.append('NA')
                                self.vo_resource_eid_A.append('NA')
                                self.vo_resource_kernel_A.append('NA')
                                self.vo_resource_alias_A.append('NA')

                            # look up port information
                            eid_info = endp_data[endp_data_key]['name'].split('-')
                            eid_tmp_port = eid_tmp_resource + '.' + eid_info[1]

                            port_found = False
                            self.vo_port_eid_A.append(eid_tmp_port)
                            for port_data in self.port_data.get('interfaces', []):
                                port_data_key = list(port_data.keys())[0]
                                if port_data_key == eid_tmp_port:
                                    self.vo_port_mac_A.append(port_data[port_data_key]['mac'])
                                    self.vo_port_ssid_A.append(port_data[port_data_key]['ssid'])
                                    self.vo_port_mode_A.append(port_data[port_data_key]['mode'])
                                    self.vo_port_traffic_type_A.append(endp_data[endp_data_key]['tos'])
                                    self.vo_port_offered_rx_rate_A.append(self.cx_profile.side_b_min_bps)  # b side tx
                                    self.vo_port_offered_tx_rate_A.append(self.cx_profile.side_a_min_bps)  # a side tx
                                    self.vo_port_channel_A.append(port_data[port_data_key]["channel"])
                                    port_found = True
                                    break

                            if port_found is False:
                                self.vo_port_mac_A.append('NA')
                                self.vo_port_ssid_A.append('NA')
                                self.vo_port_mode_A.append('NA')
                                self.vo_port_traffic_type_A.append("NA")
                                self.vo_port_offered_rx_rate_A.append("NA")
                                self.vo_port_offered_tx_rate_A.append("NA")
                                self.vo_port_channel_A.append("NA")

                        # for unicast the upstream is B and downstream is A
                        if endp_data[endp_data_key]['a/b'] == "B":
                            self.vo_clients_B.append(endp_data[endp_data_key]['name'])
                            self.vo_tos_dl_B.append(endp_data[endp_data_key]["tx rate"])
                            self.vo_tos_ul_B.append(endp_data[endp_data_key]["rx rate"])
                            self.vo_port_protocol_B.append(endp_data[endp_data_key]['type'])
                            self.vo_rx_drop_percent_B.append(endp_data[endp_data_key]["rx drop %"])

                            # Report Table information
                            # use the eid to get the hostname and channel
                            eid_tmp_resource = str(self.name_to_eid(endp_data[endp_data_key]['eid'])[
                                                   0]) + '.' + str(self.name_to_eid(endp_data[endp_data_key]['eid'])[1])
                            # look up the resource may need to have try except to handle cases where
                            # there is an issue getting data
                            resource_found = False
                            for resource_data in self.resource_data.get('resources', []):
                                resource_data_key = list(resource_data.keys())[0]
                                if resource_data_key == eid_tmp_resource:
                                    resource_found = True
                                    self.vo_resource_host_B.append(resource_data[resource_data_key]['hostname'])
                                    self.vo_resource_hw_ver_B.append(resource_data[resource_data_key]['hw version'])
                                    self.vo_resource_eid_B.append(resource_data[resource_data_key]['eid'])
                                    self.vo_resource_kernel_B.append(resource_data[resource_data_key]['kernel'])
                                    client_alias = self.create_resource_alias(
                                        eid=resource_data[resource_data_key]['eid'],
                                        host=resource_data[resource_data_key]['hostname'],
                                        hw_version=resource_data[resource_data_key]['hw version'],
                                        kernel=resource_data[resource_data_key]['kernel'])
                                    self.vo_resource_alias_B.append(client_alias)

                                    break

                            if resource_found is False:
                                self.vo_resource_host_B.append('NA')
                                self.vo_resource_hw_ver_B.append('NA')
                                self.vo_resource_eid_B.append('NA')
                                self.vo_resource_kernel_B.append('NA')
                                self.vo_resource_alias_B.append('NA')

                            # look up port information
                            eid_info = endp_data[endp_data_key]['name'].split('-')
                            eid_tmp_port = eid_tmp_resource + '.' + eid_info[1]

                            port_found = False
                            self.vo_port_eid_B.append(eid_tmp_port)
                            for port_data in self.port_data.get('interfaces', []):
                                port_data_key = list(port_data.keys())[0]
                                if port_data_key == eid_tmp_port:
                                    self.vo_port_mac_B.append(port_data[port_data_key]['mac'])
                                    self.vo_port_ssid_B.append(port_data[port_data_key]['ssid'])
                                    self.vo_port_mode_B.append(port_data[port_data_key]['mode'])
                                    self.vo_port_traffic_type_B.append(endp_data[endp_data_key]['tos'])
                                    self.vo_port_offered_rx_rate_B.append(self.cx_profile.side_b_min_bps)  # b side tx
                                    self.vo_port_offered_tx_rate_B.append(self.cx_profile.side_a_min_bps)  # a side tx
                                    self.vo_port_channel_B.append(port_data[port_data_key]["channel"])
                                    port_found = True
                                    break

                            if port_found is False:
                                self.vo_port_mac_B.append('NA')
                                self.vo_port_ssid_B.append('NA')
                                self.vo_port_mode_B.append('NA')
                                self.vo_port_traffic_type_B.append("NA")
                                self.vo_port_offered_rx_rate_B.append("NA")
                                self.vo_port_offered_tx_rate_B.append("NA")
                                self.vo_port_channel_B.append("NA")

            # type field and tos not supported in 5.4.6 so this is for backward compatibility
            # Use the END name  for type and TOS
            else:
                if 'MLT' in endp_data[endp_data_key]['name']:    # type
                    if 'BK' in endp_data[endp_data_key]['name']:  # tos
                        # for multicast the logic is reversed. A is upstream for multicast, B is
                        # downstream for multicast
                        if endp_data[endp_data_key]['a/b'] == "B":
                            self.bk_clients_A.append(endp_data[endp_data_key]['name'])
                            self.bk_tos_ul_A.append(endp_data[endp_data_key]["tx rate"])
                            self.bk_tos_dl_A.append(endp_data[endp_data_key]["rx rate"])
                            self.bk_rx_drop_percent_A.append(endp_data[endp_data_key]["rx drop %"])
                            self.bk_port_protocol_A.append('Mcast')

                            # Report Table information
                            # use the eid to get the hostname and channel
                            eid_tmp_resource = str(self.name_to_eid(endp_data[endp_data_key]['eid'])[
                                                   0]) + '.' + str(self.name_to_eid(endp_data[endp_data_key]['eid'])[1])
                            # look up the resource
                            resource_found = False
                            for resource_data in self.resource_data.get('resources', []):
                                resource_data_key = list(resource_data.keys())[0]
                                if resource_data_key == eid_tmp_resource:
                                    resource_found = True
                                    self.bk_resource_host_A.append(resource_data[resource_data_key]['hostname'])
                                    self.bk_resource_hw_ver_A.append(resource_data[resource_data_key]['hw version'])
                                    self.bk_resource_eid_A.append(resource_data[resource_data_key]['eid'])
                                    self.bk_resource_kernel_A.append(resource_data[resource_data_key]['kernel'])
                                    client_alias = self.create_resource_alias(
                                        eid=resource_data[resource_data_key]['eid'],
                                        host=resource_data[resource_data_key]['hostname'],
                                        hw_version=resource_data[resource_data_key]['hw version'],
                                        kernel=resource_data[resource_data_key]['kernel'])
                                    self.bk_resource_alias_A.append(client_alias)

                                    break

                            if resource_found is False:
                                self.bk_resource_host_A.append('NA')
                                self.bk_resource_hw_ver_A.append('NA')
                                self.bk_resource_eid_A.append('NA')
                                self.bk_resource_kernel_A.append('NA')
                                self.bk_resource_alias_A.append('NA')

                            # look up port information
                            eid_info = endp_data[endp_data_key]['name'].split('-')
                            eid_tmp_port = eid_tmp_resource + '.' + eid_info[3]

                            port_found = False
                            self.bk_port_eid_A.append(eid_tmp_port)
                            for port_data in self.port_data.get('interfaces', []):
                                port_data_key = list(port_data.keys())[0]
                                if port_data_key == eid_tmp_port:
                                    self.bk_port_mac_A.append(port_data[port_data_key]['mac'])
                                    self.bk_port_ssid_A.append(port_data[port_data_key]['ssid'])
                                    self.bk_port_mode_A.append(port_data[port_data_key]['mode'])
                                    self.bk_port_traffic_type_A.append('BK')
                                    self.bk_port_offered_rx_rate_A.append(self.cx_profile.side_b_min_bps)  # b side tx
                                    # (self.cx_profile.side_a_min_bps) # a side tx
                                    self.bk_port_offered_tx_rate_A.append('0')
                                    self.bk_port_channel_A.append(port_data[port_data_key]["channel"])
                                    port_found = True
                                    break

                            if port_found is False:
                                self.bk_port_mac_A.append('NA')
                                self.bk_port_ssid_A.append('NA')
                                self.bk_port_mode_A.append('NA')
                                self.bk_port_traffic_type_A.append("NA")
                                self.bk_port_offered_rx_rate_A.append("NA")
                                self.bk_port_offered_tx_rate_A.append("NA")
                                self.bk_port_channel_A.append("NA")

                        # for multicast the logic is reversed. A is upstream for multicast, B is
                        # downstream for multicast
                        if endp_data[endp_data_key]['a/b'] == "A":
                            self.bk_clients_B.append(endp_data[endp_data_key]['name'])
                            self.bk_tos_dl_B.append(endp_data[endp_data_key]["tx rate"])
                            self.bk_tos_ul_B.append(endp_data[endp_data_key]["rx rate"])
                            self.bk_rx_drop_percent_B.append(endp_data[endp_data_key]["rx drop %"])
                            self.bk_port_protocol_B.append('Mcast')

                            # Report Table information
                            # use the eid to get the hostname and channel
                            eid_tmp_resource = str(self.name_to_eid(endp_data[endp_data_key]['eid'])[
                                                   0]) + '.' + str(self.name_to_eid(endp_data[endp_data_key]['eid'])[1])
                            # look up the resource
                            resource_found = False
                            for resource_data in self.resource_data.get('resources', []):
                                resource_data_key = list(resource_data.keys())[0]
                                if resource_data_key == eid_tmp_resource:
                                    resource_found = True
                                    self.bk_resource_host_B.append(resource_data[resource_data_key]['hostname'])
                                    self.bk_resource_hw_ver_B.append(resource_data[resource_data_key]['hw version'])
                                    self.bk_resource_eid_B.append(resource_data[resource_data_key]['eid'])
                                    self.bk_resource_kernel_B.append(resource_data[resource_data_key]['kernel'])
                                    client_alias = self.create_resource_alias(
                                        eid=resource_data[resource_data_key]['eid'],
                                        host=resource_data[resource_data_key]['hostname'],
                                        hw_version=resource_data[resource_data_key]['hw version'],
                                        kernel=resource_data[resource_data_key]['kernel'])
                                    self.bk_resource_alias_B.append(client_alias)
                                    break

                            if resource_found is False:
                                self.bk_resource_host_B.append('NA')
                                self.bk_resource_hw_ver_B.append('NA')
                                self.bk_resource_eid_B.append('NA')
                                self.bk_resource_kernel_B.append('NA')
                                self.bk_resource_alias_B.append('NA')

                            # look up port information
                            eid_info = endp_data[endp_data_key]['name'].split('-')
                            eid_tmp_port = eid_tmp_resource + '.' + eid_info[3]

                            port_found = False
                            self.bk_port_eid_B.append(eid_tmp_port)
                            for port_data in self.port_data.get('interfaces', []):
                                port_data_key = list(port_data.keys())[0]
                                if port_data_key == eid_tmp_port:
                                    self.bk_port_mac_B.append(port_data[port_data_key]['mac'])
                                    self.bk_port_ssid_B.append(port_data[port_data_key]['ssid'])
                                    self.bk_port_mode_B.append(port_data[port_data_key]['mode'])
                                    self.bk_port_traffic_type_B.append('BK')
                                    self.bk_port_offered_rx_rate_B.append(self.cx_profile.side_a_min_bps)  # a side tx
                                    self.bk_port_offered_tx_rate_B.append(self.cx_profile.side_b_min_bps)  # b side tx
                                    self.bk_port_channel_B.append(port_data[port_data_key]["channel"])
                                    port_found = True
                                    break

                            if port_found is False:
                                self.bk_port_mac_B.append('NA')
                                self.bk_port_ssid_B.append('NA')
                                self.bk_port_mode_B.append('NA')
                                self.bk_port_traffic_type_B.append("NA")
                                self.bk_port_offered_rx_rate_B.append("NA")
                                self.bk_port_offered_tx_rate_B.append("NA")
                                self.bk_port_channel_B.append("NA")

                    elif 'BE' in endp_data[endp_data_key]['name']:  # tos
                        # for multicast the logic is reversed. A is upstream for multicast, B is
                        # downstream for multicast
                        if endp_data[endp_data_key]['a/b'] == "B":
                            self.be_clients_A.append(endp_data[endp_data_key]['name'])
                            self.be_tos_ul_A.append(endp_data[endp_data_key]["tx rate"])
                            self.be_tos_dl_A.append(endp_data[endp_data_key]["rx rate"])
                            self.be_rx_drop_percent_A.append(endp_data[endp_data_key]["rx drop %"])
                            self.be_port_protocol_A.append('Mcast')

                            # Report Table information
                            # use the eid to get the hostname and channel
                            eid_tmp_resource = str(self.name_to_eid(endp_data[endp_data_key]['eid'])[
                                                   0]) + '.' + str(self.name_to_eid(endp_data[endp_data_key]['eid'])[1])
                            # look up the resource
                            resource_found = False
                            for resource_data in self.resource_data.get('resources', []):
                                resource_data_key = list(resource_data.keys())[0]
                                if resource_data_key == eid_tmp_resource:
                                    resource_found = True
                                    self.be_resource_host_A.append(resource_data[resource_data_key]['hostname'])
                                    self.be_resource_hw_ver_A.append(resource_data[resource_data_key]['hw version'])
                                    self.be_resource_eid_A.append(resource_data[resource_data_key]['eid'])
                                    self.be_resource_kernel_A.append(resource_data[resource_data_key]['kernel'])
                                    client_alias = self.create_resource_alias(
                                        eid=resource_data[resource_data_key]['eid'],
                                        host=resource_data[resource_data_key]['hostname'],
                                        hw_version=resource_data[resource_data_key]['hw version'],
                                        kernel=resource_data[resource_data_key]['kernel'])
                                    self.be_resource_alias_A.append(client_alias)
                                    break

                            if resource_found is False:
                                self.be_resource_host_A.append('NA')
                                self.be_resource_hw_ver_A.append('NA')
                                self.be_resource_eid_A.append('NA')
                                self.be_resource_kernel_A.append('NA')
                                self.be_resource_alias_A.append('NA')

                            # look up port information
                            eid_info = endp_data[endp_data_key]['name'].split('-')
                            eid_tmp_port = eid_tmp_resource + '.' + eid_info[3]

                            port_found = False
                            self.be_port_eid_A.append(eid_tmp_port)
                            for port_data in self.port_data.get('interfaces', []):
                                port_data_key = list(port_data.keys())[0]
                                if port_data_key == eid_tmp_port:
                                    self.be_port_mac_A.append(port_data[port_data_key]['mac'])
                                    self.be_port_ssid_A.append(port_data[port_data_key]['ssid'])
                                    self.be_port_mode_A.append(port_data[port_data_key]['mode'])
                                    self.be_port_traffic_type_A.append('BE')
                                    self.be_port_offered_rx_rate_A.append(self.cx_profile.side_b_min_bps)  # b side tx
                                    self.be_port_offered_tx_rate_A.append(self.cx_profile.side_a_min_bps)  # a side tx
                                    self.be_port_channel_A.append(port_data[port_data_key]["channel"])
                                    port_found = True
                                    break

                            if port_found is False:
                                self.be_port_mac_A.append('NA')
                                self.be_port_ssid_A.append('NA')
                                self.be_port_mode_A.append('NA')
                                self.be_port_traffic_type_A.append("NA")
                                self.be_port_offered_rx_rate_A.append("NA")
                                self.be_port_offered_tx_rate_A.append("NA")
                                self.be_port_channel_A.append("NA")

                        # for multicast the logic is reversed. A is upstream for multicast, B is
                        # downstream for multicast
                        if endp_data[endp_data_key]['a/b'] == "A":
                            self.be_clients_B.append(endp_data[endp_data_key]['name'])
                            self.be_tos_dl_B.append(endp_data[endp_data_key]["tx rate"])
                            self.be_tos_ul_B.append(endp_data[endp_data_key]["rx rate"])
                            self.be_rx_drop_percent_B.append(endp_data[endp_data_key]["rx drop %"])
                            self.be_port_protocol_B.append('Mcast')

                            # Report Table information
                            # use the eid to get the hostname and channel
                            eid_tmp_resource = str(self.name_to_eid(endp_data[endp_data_key]['eid'])[
                                                   0]) + '.' + str(self.name_to_eid(endp_data[endp_data_key]['eid'])[1])
                            # look up the resource
                            resource_found = False
                            for resource_data in self.resource_data.get('resources', []):
                                resource_data_key = list(resource_data.keys())[0]
                                if resource_data_key == eid_tmp_resource:
                                    resource_found = True
                                    self.be_resource_host_B.append(resource_data[resource_data_key]['hostname'])
                                    self.be_resource_hw_ver_B.append(resource_data[resource_data_key]['hw version'])
                                    self.be_resource_eid_B.append(resource_data[resource_data_key]['eid'])
                                    self.be_resource_kernel_B.append(resource_data[resource_data_key]['kernel'])
                                    client_alias = self.create_resource_alias(
                                        eid=resource_data[resource_data_key]['eid'],
                                        host=resource_data[resource_data_key]['hostname'],
                                        hw_version=resource_data[resource_data_key]['hw version'],
                                        kernel=resource_data[resource_data_key]['kernel'])
                                    self.be_resource_alias_B.append(client_alias)

                                    break

                            if resource_found is False:
                                self.be_resource_host_B.append('NA')
                                self.be_resource_hw_ver_B.append('NA')
                                self.be_resource_eid_B.append('NA')
                                self.be_resource_kernel_B.append('NA')
                                self.be_resource_alias_B.append('NA')

                            # look up port information
                            eid_info = endp_data[endp_data_key]['name'].split('-')
                            eid_tmp_port = eid_tmp_resource + '.' + eid_info[3]

                            port_found = False
                            self.be_port_eid_B.append(eid_tmp_port)
                            for port_data in self.port_data.get('interfaces', []):
                                port_data_key = list(port_data.keys())[0]
                                if port_data_key == eid_tmp_port:
                                    self.be_port_mac_B.append(port_data[port_data_key]['mac'])
                                    self.be_port_ssid_B.append(port_data[port_data_key]['ssid'])
                                    self.be_port_mode_B.append(port_data[port_data_key]['mode'])
                                    self.be_port_traffic_type_B.append('BE')
                                    # (self.cx_profile.side_a_min_bps) # a side tx
                                    self.be_port_offered_rx_rate_B.append('0')
                                    self.be_port_offered_tx_rate_B.append(self.cx_profile.side_b_min_bps)  # b side tx
                                    self.be_port_channel_B.append(port_data[port_data_key]["channel"])
                                    port_found = True
                                    break

                            if port_found is False:
                                self.be_port_mac_B.append('NA')
                                self.be_port_ssid_B.append('NA')
                                self.be_port_mode_B.append('NA')
                                self.be_port_traffic_type_B.append("NA")
                                self.be_port_offered_rx_rate_B.append("NA")
                                self.be_port_offered_tx_rate_B.append("NA")
                                self.be_port_channel_B.append("NA")

                    elif 'VI' in endp_data[endp_data_key]['name']:  # tos
                        # for multicast the logic is reversed. A is upstream for multicast, B is
                        # downstream for multicast
                        if endp_data[endp_data_key]['a/b'] == "B":
                            self.vi_clients_A.append(endp_data[endp_data_key]['name'])
                            self.vi_tos_ul_A.append(endp_data[endp_data_key]["tx rate"])
                            self.vi_tos_dl_A.append(endp_data[endp_data_key]["rx rate"])
                            self.vi_rx_drop_percent_A.append(endp_data[endp_data_key]["rx drop %"])
                            self.vi_port_protocol_A.append('Mcast')

                            # Report Table information
                            # use the eid to get the hostname and channel
                            eid_tmp_resource = str(self.name_to_eid(endp_data[endp_data_key]['eid'])[
                                                   0]) + '.' + str(self.name_to_eid(endp_data[endp_data_key]['eid'])[1])
                            # look up the resource
                            resource_found = False
                            for resource_data in self.resource_data.get('resources', []):
                                resource_data_key = list(resource_data.keys())[0]
                                if resource_data_key == eid_tmp_resource:
                                    resource_found = True
                                    self.vi_resource_host_A.append(resource_data[resource_data_key]['hostname'])
                                    self.vi_resource_hw_ver_A.append(resource_data[resource_data_key]['hw version'])
                                    self.vi_resource_eid_A.append(resource_data[resource_data_key]['eid'])
                                    self.vi_resource_kernel_A.append(resource_data[resource_data_key]['kernel'])
                                    client_alias = self.create_resource_alias(
                                        eid=resource_data[resource_data_key]['eid'],
                                        host=resource_data[resource_data_key]['hostname'],
                                        hw_version=resource_data[resource_data_key]['hw version'],
                                        kernel=resource_data[resource_data_key]['kernel'])
                                    self.vi_resource_alias_A.append(client_alias)

                                    break

                            if resource_found is False:
                                self.vi_resource_host_A.append('NA')
                                self.vi_resource_hw_ver_A.append('NA')
                                self.vi_resource_eid_A.append('NA')
                                self.vi_resource_kernel_A.append('NA')
                                self.vi_resource_alias_A.append('NA')

                            # look up port information
                            eid_info = endp_data[endp_data_key]['name'].split('-')
                            eid_tmp_port = eid_tmp_resource + '.' + eid_info[3]

                            port_found = False
                            self.vi_port_eid_A.append(eid_tmp_port)
                            for port_data in self.port_data.get('interfaces', []):
                                port_data_key = list(port_data.keys())[0]
                                if port_data_key == eid_tmp_port:
                                    self.vi_port_mac_A.append(port_data[port_data_key]['mac'])
                                    self.vi_port_ssid_A.append(port_data[port_data_key]['ssid'])
                                    self.vi_port_mode_A.append(port_data[port_data_key]['mode'])
                                    self.vi_port_traffic_type_A.append('VI')
                                    self.vi_port_offered_rx_rate_A.append(self.cx_profile.side_b_min_bps)  # b side tx
                                    # (self.cx_profile.side_a_min_bps) # a side tx
                                    self.vi_port_offered_tx_rate_A.append('0')
                                    self.vi_port_channel_A.append(port_data[port_data_key]["channel"])
                                    port_found = True
                                    break

                            if port_found is False:
                                self.vi_port_mac_A.append('NA')
                                self.vi_port_ssid_A.append('NA')
                                self.vi_port_mode_A.append('NA')
                                self.vi_port_traffic_type_A.append("NA")
                                self.vi_port_offered_rx_rate_A.append("NA")
                                self.vi_port_offered_tx_rate_A.append("NA")
                                self.vi_port_channel_A.append("NA")

                        # for multicast the logic is reversed. A is upstream for multicast, B is
                        # downstream for multicast
                        if endp_data[endp_data_key]['a/b'] == "A":
                            self.vi_clients_B.append(endp_data[endp_data_key]['name'])
                            self.vi_tos_dl_B.append(endp_data[endp_data_key]["tx rate"])
                            self.vi_tos_ul_B.append(endp_data[endp_data_key]["rx rate"])
                            self.vi_rx_drop_percent_B.append(endp_data[endp_data_key]["rx drop %"])
                            self.vi_port_protocol_B.append('Mcast')

                            # Report Table information
                            # use the eid to get the hostname and channel
                            eid_tmp_resource = str(self.name_to_eid(endp_data[endp_data_key]['eid'])[
                                                   0]) + '.' + str(self.name_to_eid(endp_data[endp_data_key]['eid'])[1])
                            # look up the resource
                            resource_found = False
                            for resource_data in self.resource_data.get('resources', []):
                                resource_data_key = list(resource_data.keys())[0]
                                if resource_data_key == eid_tmp_resource:
                                    resource_found = True
                                    self.vi_resource_host_B.append(resource_data[resource_data_key]['hostname'])
                                    self.vi_resource_hw_ver_B.append(resource_data[resource_data_key]['hw version'])
                                    self.vi_resource_eid_B.append(resource_data[resource_data_key]['eid'])
                                    self.vi_resource_kernel_B.append(resource_data[resource_data_key]['kernel'])
                                    client_alias = self.create_resource_alias(
                                        eid=resource_data[resource_data_key]['eid'],
                                        host=resource_data[resource_data_key]['hostname'],
                                        hw_version=resource_data[resource_data_key]['hw version'],
                                        kernel=resource_data[resource_data_key]['kernel'])
                                    self.vi_resource_alias_B.append(client_alias)

                                    break

                            if resource_found is False:
                                self.vi_resource_host_B.append('NA')
                                self.vi_resource_hw_ver_B.append('NA')
                                self.vi_resource_eid_B.append('NA')
                                self.vi_resource_kernel_B.append('NA')
                                self.vi_resource_alias_B.append('NA')

                            # look up port information
                            eid_info = endp_data[endp_data_key]['name'].split('-')
                            eid_tmp_port = eid_tmp_resource + '.' + eid_info[3]

                            port_found = False
                            self.vi_port_eid_B.append(eid_tmp_port)
                            for port_data in self.port_data.get('interfaces', []):
                                port_data_key = list(port_data.keys())[0]
                                if port_data_key == eid_tmp_port:
                                    self.vi_port_mac_B.append(port_data[port_data_key]['mac'])
                                    self.vi_port_ssid_B.append(port_data[port_data_key]['ssid'])
                                    self.vi_port_mode_B.append(port_data[port_data_key]['mode'])
                                    self.vi_port_traffic_type_B.append('VI')
                                    # (self.cx_profile.side_a_min_bps) # a side tx
                                    self.vi_port_offered_rx_rate_B.append('0')
                                    self.vi_port_offered_tx_rate_B.append(self.cx_profile.side_b_min_bps)  # b side tx
                                    self.vi_port_channel_B.append(port_data[port_data_key]["channel"])
                                    port_found = True
                                    break

                            if port_found is False:
                                self.vi_port_mac_B.append('NA')
                                self.vi_port_ssid_B.append('NA')
                                self.vi_port_mode_B.append('NA')
                                self.vi_port_traffic_type_B.append("NA")
                                self.vi_port_offered_rx_rate_B.append("NA")
                                self.vi_port_offered_tx_rate_B.append("NA")
                                self.vi_port_channel_B.append("NA")

                    elif 'VO' in endp_data[endp_data_key]['name']:
                        # for multicast the logic is reversed. A is upstream for multicast, B is
                        # downstream for multicast
                        if endp_data[endp_data_key]['a/b'] == "B":
                            self.vo_clients_A.append(endp_data[endp_data_key]['name'])
                            self.vo_tos_ul_A.append(endp_data[endp_data_key]["tx rate"])
                            self.vo_tos_dl_A.append(endp_data[endp_data_key]["rx rate"])
                            self.vo_rx_drop_percent_A.append(endp_data[endp_data_key]["rx drop %"])
                            self.vo_port_protocol_A.append('Mcast')

                            # Report Table information
                            # use the eid to get the hostname and channel
                            eid_tmp_resource = str(self.name_to_eid(endp_data[endp_data_key]['eid'])[
                                                   0]) + '.' + str(self.name_to_eid(endp_data[endp_data_key]['eid'])[1])
                            # look up the resource
                            resource_found = False
                            for resource_data in self.resource_data.get('resources', []):
                                resource_data_key = list(resource_data.keys())[0]
                                if resource_data_key == eid_tmp_resource:
                                    resource_found = True
                                    self.vo_resource_host_A.append(resource_data[resource_data_key]['hostname'])
                                    self.vo_resource_hw_ver_A.append(resource_data[resource_data_key]['hw version'])
                                    self.vo_resource_eid_A.append(resource_data[resource_data_key]['eid'])
                                    self.vo_resource_kernel_A.append(resource_data[resource_data_key]['kernel'])
                                    client_alias = self.create_resource_alias(
                                        eid=resource_data[resource_data_key]['eid'],
                                        host=resource_data[resource_data_key]['hostname'],
                                        hw_version=resource_data[resource_data_key]['hw version'],
                                        kernel=resource_data[resource_data_key]['kernel'])
                                    self.vo_resource_alias_A.append(client_alias)
                                    break

                            if resource_found is False:
                                self.vo_resource_host_A.append('NA')
                                self.vo_resource_hw_ver_A.append('NA')
                                self.vo_resource_eid_A.append('NA')
                                self.vo_resource_kernel_A.append('NA')
                                self.vo_resource_alias_A.append('NA')

                            # look up port information
                            eid_info = endp_data[endp_data_key]['name'].split('-')
                            eid_tmp_port = eid_tmp_resource + '.' + eid_info[3]

                            port_found = False
                            self.vo_port_eid_A.append(eid_tmp_port)
                            for port_data in self.port_data.get('interfaces', []):
                                port_data_key = list(port_data.keys())[0]
                                if port_data_key == eid_tmp_port:
                                    self.vo_port_mac_A.append(port_data[port_data_key]['mac'])
                                    self.vo_port_ssid_A.append(port_data[port_data_key]['ssid'])
                                    self.vo_port_mode_A.append(port_data[port_data_key]['mode'])
                                    self.vo_port_traffic_type_A.append('VO')
                                    self.vo_port_offered_rx_rate_A.append(self.cx_profile.side_b_min_bps)  # b side tx
                                    self.vo_port_offered_tx_rate_A.append(self.cx_profile.side_a_min_bps)  # a side tx
                                    self.vo_port_channel_A.append(port_data[port_data_key]["channel"])
                                    port_found = True
                                    break

                            if port_found is False:
                                self.vo_port_mac_A.append('NA')
                                self.vo_port_ssid_A.append('NA')
                                self.vo_port_mode_A.append('NA')
                                self.vo_port_traffic_type_A.append("NA")
                                self.vo_port_offered_rx_rate_A.append("NA")
                                self.vo_port_offered_tx_rate_A.append("NA")
                                self.vo_port_channel_A.append("NA")

                        # for multicast the logic is reversed. A is upstream for multicast, B is
                        # downstream for multicast
                        if endp_data[endp_data_key]['a/b'] == "A":
                            self.vo_clients_B.append(endp_data[endp_data_key]['name'])
                            self.vo_tos_dl_B.append(endp_data[endp_data_key]["tx rate"])
                            self.vo_tos_ul_B.append(endp_data[endp_data_key]["rx rate"])
                            self.vo_rx_drop_percent_B.append(endp_data[endp_data_key]["rx drop %"])
                            self.vo_port_protocol_B.append('Mcast')

                            # Report Table information
                            # use the eid to get the hostname and channel
                            eid_tmp_resource = str(self.name_to_eid(endp_data[endp_data_key]['eid'])[
                                                   0]) + '.' + str(self.name_to_eid(endp_data[endp_data_key]['eid'])[1])
                            # look up the resource
                            resource_found = False
                            for resource_data in self.resource_data.get('resources', []):
                                resource_data_key = list(resource_data.keys())[0]
                                if resource_data_key == eid_tmp_resource:
                                    resource_found = True
                                    self.vo_resource_host_B.append(resource_data[resource_data_key]['hostname'])
                                    self.vo_resource_hw_ver_B.append(resource_data[resource_data_key]['hw version'])
                                    self.vo_resource_eid_B.append(resource_data[resource_data_key]['eid'])
                                    self.vo_resource_kernel_B.append(resource_data[resource_data_key]['kernel'])
                                    client_alias = self.create_resource_alias(
                                        eid=resource_data[resource_data_key]['eid'],
                                        host=resource_data[resource_data_key]['hostname'],
                                        hw_version=resource_data[resource_data_key]['hw version'],
                                        kernel=resource_data[resource_data_key]['kernel'])
                                    self.vo_resource_alias_B.append(client_alias)

                                    break

                            if resource_found is False:
                                self.vo_resource_host_B.append('NA')
                                self.vo_resource_hw_ver_B.append('NA')
                                self.vo_resource_eid_B.append('NA')
                                self.vo_resource_kernel_B.append('NA')
                                self.vo_resource_alias_B.append('NA')

                            # look up port information
                            eid_info = endp_data[endp_data_key]['name'].split('-')
                            eid_tmp_port = eid_tmp_resource + '.' + eid_info[3]

                            port_found = False
                            self.vo_port_eid_B.append(eid_tmp_port)
                            for port_data in self.port_data.get('interfaces', []):
                                port_data_key = list(port_data.keys())[0]
                                if port_data_key == eid_tmp_port:
                                    self.vo_port_mac_B.append(port_data[port_data_key]['mac'])
                                    self.vo_port_ssid_B.append(port_data[port_data_key]['ssid'])
                                    self.vo_port_mode_B.append(port_data[port_data_key]['mode'])
                                    self.vo_port_traffic_type_B.append('VO')
                                    # (self.cx_profile.side_a_min_bps) # a side tx
                                    self.vo_port_offered_rx_rate_B.append('0')
                                    self.vo_port_offered_tx_rate_B.append(self.cx_profile.side_b_min_bps)  # b side tx
                                    self.vo_port_channel_B.append(port_data[port_data_key]["channel"])
                                    port_found = True
                                    break

                            if port_found is False:
                                self.vo_port_mac_B.append('NA')
                                self.vo_port_ssid_B.append('NA')
                                self.vo_port_mode_B.append('NA')
                                self.vo_port_traffic_type_B.append("NA")
                                self.vo_port_offered_rx_rate_B.append("NA")
                                self.vo_port_offered_tx_rate_B.append("NA")
                                self.vo_port_channel_B.append("NA")

                # for unicast the upstream is B and downstream is A
                # note for B tx is download and rx is uploat
                else:
                    if 'BK' in endp_data[endp_data_key]['name']:
                        if endp_data[endp_data_key]['a/b'] == "A":
                            self.bk_clients_A.append(endp_data[endp_data_key]['name'])
                            self.bk_tos_ul_A.append(endp_data[endp_data_key]["tx rate"])
                            self.bk_tos_dl_A.append(endp_data[endp_data_key]["rx rate"])
                            self.bk_rx_drop_percent_A.append(endp_data[endp_data_key]["rx drop %"])
                            self.bk_port_protocol_A.append('Uni-Cast')

                            # Report Table information
                            # use the eid to get the hostname and channel
                            eid_tmp_resource = str(self.name_to_eid(endp_data[endp_data_key]['eid'])[
                                                   0]) + '.' + str(self.name_to_eid(endp_data[endp_data_key]['eid'])[1])
                            # look up the resource
                            resource_found = False
                            for resource_data in self.resource_data.get('resources', []):
                                resource_data_key = list(resource_data.keys())[0]
                                if resource_data_key == eid_tmp_resource:
                                    resource_found = True
                                    self.bk_resource_host_A.append(resource_data[resource_data_key]['hostname'])
                                    self.bk_resource_hw_ver_A.append(resource_data[resource_data_key]['hw version'])
                                    self.bk_resource_eid_A.append(resource_data[resource_data_key]['eid'])
                                    self.bk_resource_kernel_A.append(resource_data[resource_data_key]['kernel'])
                                    client_alias = self.create_resource_alias(
                                        eid=resource_data[resource_data_key]['eid'],
                                        host=resource_data[resource_data_key]['hostname'],
                                        hw_version=resource_data[resource_data_key]['hw version'],
                                        kernel=resource_data[resource_data_key]['kernel'])
                                    self.bk_resource_alias_A.append(client_alias)

                                    break

                            if resource_found is False:
                                self.bk_resource_host_A.append('NA')
                                self.bk_resource_hw_ver_A.append('NA')
                                self.bk_resource_eid_A.append('NA')
                                self.bk_resource_kernel_A.append('NA')
                                self.bk_resource_alias_A.append('NA')

                            # look up port information
                            eid_info = endp_data[endp_data_key]['name'].split('-')
                            eid_tmp_port = eid_tmp_resource + '.' + eid_info[1]

                            port_found = False
                            self.bk_port_eid_A.append(eid_tmp_port)
                            for port_data in self.port_data.get('interfaces', []):
                                port_data_key = list(port_data.keys())[0]
                                if port_data_key == eid_tmp_port:
                                    self.bk_port_mac_A.append(port_data[port_data_key]['mac'])
                                    self.bk_port_ssid_A.append(port_data[port_data_key]['ssid'])
                                    self.bk_port_mode_A.append(port_data[port_data_key]['mode'])
                                    self.bk_port_traffic_type_A.append('BK')
                                    self.bk_port_offered_rx_rate_A.append(self.cx_profile.side_b_min_bps)  # b side tx
                                    self.bk_port_offered_tx_rate_A.append(self.cx_profile.side_a_min_bps)  # a side tx
                                    self.bk_port_channel_A.append(port_data[port_data_key]["channel"])
                                    port_found = True
                                    break

                            if port_found is False:
                                self.bk_port_mac_A.append('NA')
                                self.bk_port_ssid_A.append('NA')
                                self.bk_port_mode_A.append('NA')
                                self.bk_port_traffic_type_A.append("NA")
                                self.bk_port_offered_rx_rate_A.append("NA")
                                self.bk_port_offered_tx_rate_A.append("NA")
                                self.bk_port_channel_A.append("NA")

                        # for unicast the upstream is B and downstream is A
                        if endp_data[endp_data_key]['a/b'] == "B":
                            self.bk_clients_B.append(endp_data[endp_data_key]['name'])
                            self.bk_tos_dl_B.append(endp_data[endp_data_key]["tx rate"])
                            self.bk_tos_ul_B.append(endp_data[endp_data_key]["rx rate"])
                            self.bk_rx_drop_percent_B.append(endp_data[endp_data_key]["rx drop %"])
                            self.bk_port_protocol_B.append('Uni-cast')

                            # Report Table information
                            # use the eid to get the hostname and channel
                            eid_tmp_resource = str(self.name_to_eid(endp_data[endp_data_key]['eid'])[
                                                   0]) + '.' + str(self.name_to_eid(endp_data[endp_data_key]['eid'])[1])
                            # look up the resource
                            resource_found = False
                            for resource_data in self.resource_data.get('resources', []):
                                resource_data_key = list(resource_data.keys())[0]
                                if resource_data_key == eid_tmp_resource:
                                    resource_found = True
                                    self.bk_resource_host_B.append(resource_data[resource_data_key]['hostname'])
                                    self.bk_resource_hw_ver_B.append(resource_data[resource_data_key]['hw version'])
                                    self.bk_resource_eid_B.append(resource_data[resource_data_key]['eid'])
                                    self.bk_resource_kernel_B.append(resource_data[resource_data_key]['kernel'])
                                    client_alias = self.create_resource_alias(
                                        eid=resource_data[resource_data_key]['eid'],
                                        host=resource_data[resource_data_key]['hostname'],
                                        hw_version=resource_data[resource_data_key]['hw version'],
                                        kernel=resource_data[resource_data_key]['kernel'])
                                    self.bk_resource_alias_B.append(client_alias)
                                    break

                            if resource_found is False:
                                self.bk_resource_host_B.append('NA')
                                self.bk_resource_hw_ver_B.append('NA')
                                self.bk_resource_eid_B.append('NA')
                                self.bk_resource_kernel_B.append('NA')
                                self.bk_resource_alias_B.append('NA')

                            # look up port information
                            eid_info = endp_data[endp_data_key]['name'].split('-')
                            eid_tmp_port = eid_tmp_resource + '.' + eid_info[1]

                            port_found = False
                            self.bk_port_eid_B.append(eid_tmp_port)
                            for port_data in self.port_data.get('interfaces', []):
                                port_data_key = list(port_data.keys())[0]
                                if port_data_key == eid_tmp_port:
                                    self.bk_port_mac_B.append(port_data[port_data_key]['mac'])
                                    self.bk_port_ssid_B.append(port_data[port_data_key]['ssid'])
                                    self.bk_port_mode_B.append(port_data[port_data_key]['mode'])
                                    self.bk_port_traffic_type_B.append('BK')
                                    self.bk_port_offered_rx_rate_B.append(self.cx_profile.side_b_min_bps)  # b side tx
                                    self.bk_port_offered_tx_rate_B.append(self.cx_profile.side_a_min_bps)  # a side tx
                                    self.bk_port_channel_B.append(port_data[port_data_key]["channel"])
                                    port_found = True
                                    break

                            if port_found is False:
                                self.bk_port_mac_B.append('NA')
                                self.bk_port_ssid_B.append('NA')
                                self.bk_port_mode_B.append('NA')
                                self.bk_port_traffic_type_B.append("NA")
                                self.bk_port_offered_rx_rate_B.append("NA")
                                self.bk_port_offered_tx_rate_B.append("NA")
                                self.bk_port_channel_B.append("NA")

                    # for unicast the upstream is B and downstream is A
                    elif 'BE' in endp_data[endp_data_key]['name']:

                        # for unicast the upstream is B and downstream is A
                        if endp_data[endp_data_key]['a/b'] == "A":
                            self.be_clients_A.append(endp_data[endp_data_key]['name'])
                            self.be_tos_ul_A.append(endp_data[endp_data_key]["tx rate"])
                            self.be_tos_dl_A.append(endp_data[endp_data_key]["rx rate"])
                            self.be_rx_drop_percent_A.append(endp_data[endp_data_key]["rx drop %"])
                            self.be_port_protocol_A.append('Uni-cast')

                            # Report Table information
                            # use the eid to get the hostname and channel
                            eid_tmp_resource = str(self.name_to_eid(endp_data[endp_data_key]['eid'])[
                                                   0]) + '.' + str(self.name_to_eid(endp_data[endp_data_key]['eid'])[1])
                            # look up the resource
                            resource_found = False
                            for resource_data in self.resource_data.get('resources', []):
                                resource_data_key = list(resource_data.keys())[0]
                                if resource_data_key == eid_tmp_resource:
                                    resource_found = True
                                    self.be_resource_host_A.append(resource_data[resource_data_key]['hostname'])
                                    self.be_resource_hw_ver_A.append(resource_data[resource_data_key]['hw version'])
                                    self.be_resource_eid_A.append(resource_data[resource_data_key]['eid'])
                                    self.be_resource_kernel_A.append(resource_data[resource_data_key]['kernel'])
                                    client_alias = self.create_resource_alias(
                                        eid=resource_data[resource_data_key]['eid'],
                                        host=resource_data[resource_data_key]['hostname'],
                                        hw_version=resource_data[resource_data_key]['hw version'],
                                        kernel=resource_data[resource_data_key]['kernel'])
                                    self.be_resource_alias_A.append(client_alias)
                                    break

                            if resource_found is False:
                                self.be_resource_host_A.append('NA')
                                self.be_resource_hw_ver_A.append('NA')
                                self.be_resource_eid_A.append('NA')
                                self.be_resource_kernel_A.append('NA')
                                self.be_resource_alias_A.append('NA')

                            # look up port information
                            eid_info = endp_data[endp_data_key]['name'].split('-')
                            eid_tmp_port = eid_tmp_resource + '.' + eid_info[1]

                            port_found = False
                            self.be_port_eid_A.append(eid_tmp_port)
                            for port_data in self.port_data.get('interfaces', []):
                                port_data_key = list(port_data.keys())[0]
                                if port_data_key == eid_tmp_port:
                                    self.be_port_mac_A.append(port_data[port_data_key]['mac'])
                                    self.be_port_ssid_A.append(port_data[port_data_key]['ssid'])
                                    self.be_port_mode_A.append(port_data[port_data_key]['mode'])
                                    self.be_port_traffic_type_A.append('BE')
                                    self.be_port_offered_rx_rate_A.append(self.cx_profile.side_b_min_bps)  # b side tx
                                    self.be_port_offered_tx_rate_A.append(self.cx_profile.side_a_min_bps)  # a side tx
                                    self.be_port_channel_A.append(port_data[port_data_key]["channel"])
                                    port_found = True
                                    break

                            if port_found is False:
                                self.be_port_mac_A.append('NA')
                                self.be_port_ssid_A.append('NA')
                                self.be_port_mode_A.append('NA')
                                self.be_port_traffic_type_A.append("NA")
                                self.be_port_offered_rx_rate_A.append("NA")
                                self.be_port_offered_tx_rate_A.append("NA")
                                self.be_port_channel_A.append("NA")

                        # for unicast the upstream is B and downstream is A
                        if endp_data[endp_data_key]['a/b'] == "B":
                            self.be_clients_B.append(endp_data[endp_data_key]['name'])
                            self.be_tos_dl_B.append(endp_data[endp_data_key]["tx rate"])
                            self.be_tos_ul_B.append(endp_data[endp_data_key]["rx rate"])
                            self.be_rx_drop_percent_B.append(endp_data[endp_data_key]["rx drop %"])
                            self.be_port_protocol_B.append('Uni-cast')

                            # Report Table information
                            # use the eid to get the hostname and channel
                            eid_tmp_resource = str(self.name_to_eid(endp_data[endp_data_key]['eid'])[
                                                   0]) + '.' + str(self.name_to_eid(endp_data[endp_data_key]['eid'])[1])
                            # look up the resource
                            resource_found = False
                            for resource_data in self.resource_data.get('resources', []):
                                resource_data_key = list(resource_data.keys())[0]
                                if resource_data_key == eid_tmp_resource:
                                    resource_found = True
                                    self.be_resource_host_B.append(resource_data[resource_data_key]['hostname'])
                                    self.be_resource_hw_ver_B.append(resource_data[resource_data_key]['hw version'])
                                    self.be_resource_eid_B.append(resource_data[resource_data_key]['eid'])
                                    self.be_resource_kernel_B.append(resource_data[resource_data_key]['kernel'])
                                    client_alias = self.create_resource_alias(
                                        eid=resource_data[resource_data_key]['eid'],
                                        host=resource_data[resource_data_key]['hostname'],
                                        hw_version=resource_data[resource_data_key]['hw version'],
                                        kernel=resource_data[resource_data_key]['kernel'])
                                    self.be_resource_alias_B.append(client_alias)

                                    break

                            if resource_found is False:
                                self.be_resource_host_B.append('NA')
                                self.be_resource_hw_ver_B.append('NA')
                                self.be_resource_eid_B.append('NA')
                                self.be_resource_kernel_B.append('NA')
                                self.be_resource_alias_B.append('NA')

                            # look up port information
                            eid_info = endp_data[endp_data_key]['name'].split('-')
                            eid_tmp_port = eid_tmp_resource + '.' + eid_info[1]

                            port_found = False
                            self.be_port_eid_B.append(eid_tmp_port)
                            for port_data in self.port_data.get('interfaces', []):
                                port_data_key = list(port_data.keys())[0]
                                if port_data_key == eid_tmp_port:
                                    self.be_port_mac_B.append(port_data[port_data_key]['mac'])
                                    self.be_port_ssid_B.append(port_data[port_data_key]['ssid'])
                                    self.be_port_mode_B.append(port_data[port_data_key]['mode'])
                                    self.be_port_traffic_type_B.append('BE')
                                    self.be_port_offered_rx_rate_B.append(self.cx_profile.side_b_min_bps)  # b side tx
                                    self.be_port_offered_tx_rate_B.append(self.cx_profile.side_a_min_bps)  # a side tx
                                    self.be_port_channel_B.append(port_data[port_data_key]["channel"])
                                    port_found = True
                                    break

                            if port_found is False:
                                self.be_port_mac_B.append('NA')
                                self.be_port_ssid_B.append('NA')
                                self.be_port_mode_B.append('NA')
                                self.be_port_traffic_type_B.append("NA")
                                self.be_port_offered_rx_rate_B.append("NA")
                                self.be_port_offered_tx_rate_B.append("NA")
                                self.be_port_channel_B.append("NA")

                    elif 'VI' in endp_data[endp_data_key]['name']:
                        # for unicast the upstream is B and downstream is A
                        if endp_data[endp_data_key]['a/b'] == "A":
                            self.vi_clients_A.append(endp_data[endp_data_key]['name'])
                            self.vi_tos_ul_A.append(endp_data[endp_data_key]["tx rate"])
                            self.vi_tos_dl_A.append(endp_data[endp_data_key]["rx rate"])
                            self.vi_rx_drop_percent_A.append(endp_data[endp_data_key]["rx drop %"])
                            self.vi_port_protocol_A.append('Uni-cast')

                            # Report Table information
                            # use the eid to get the hostname and channel
                            eid_tmp_resource = str(self.name_to_eid(endp_data[endp_data_key]['eid'])[
                                                   0]) + '.' + str(self.name_to_eid(endp_data[endp_data_key]['eid'])[1])
                            # look up the resource
                            resource_found = False
                            for resource_data in self.resource_data.get('resources', []):
                                resource_data_key = list(resource_data.keys())[0]
                                if resource_data_key == eid_tmp_resource:
                                    resource_found = True
                                    self.vi_resource_host_A.append(resource_data[resource_data_key]['hostname'])
                                    self.vi_resource_hw_ver_A.append(resource_data[resource_data_key]['hw version'])
                                    self.vi_resource_eid_A.append(resource_data[resource_data_key]['eid'])
                                    self.vi_resource_kernel_A.append(resource_data[resource_data_key]['kernel'])
                                    client_alias = self.create_resource_alias(
                                        eid=resource_data[resource_data_key]['eid'],
                                        host=resource_data[resource_data_key]['hostname'],
                                        hw_version=resource_data[resource_data_key]['hw version'],
                                        kernel=resource_data[resource_data_key]['kernel'])
                                    self.vi_resource_alias_A.append(client_alias)

                                    break

                            if resource_found is False:
                                self.vi_resource_host_A.append('NA')
                                self.vi_resource_hw_ver_A.append('NA')
                                self.vi_resource_eid_A.append('NA')
                                self.vi_resource_kernel_A.append('NA')
                                self.vi_resource_alias_A.append('NA')

                            # look up port information
                            eid_info = endp_data[endp_data_key]['name'].split('-')
                            eid_tmp_port = eid_tmp_resource + '.' + eid_info[1]

                            port_found = False
                            self.vi_port_eid_A.append(eid_tmp_port)
                            for port_data in self.port_data.get('interfaces', []):
                                port_data_key = list(port_data.keys())[0]
                                if port_data_key == eid_tmp_port:
                                    self.vi_port_mac_A.append(port_data[port_data_key]['mac'])
                                    self.vi_port_ssid_A.append(port_data[port_data_key]['ssid'])
                                    self.vi_port_mode_A.append(port_data[port_data_key]['mode'])
                                    self.vi_port_traffic_type_A.append('VI')
                                    self.vi_port_offered_rx_rate_A.append(self.cx_profile.side_b_min_bps)  # b side tx
                                    self.vi_port_offered_tx_rate_A.append(self.cx_profile.side_a_min_bps)  # a side tx
                                    self.vi_port_channel_A.append(port_data[port_data_key]["channel"])
                                    port_found = True
                                    break

                            if port_found is False:
                                self.vi_port_mac_A.append('NA')
                                self.vi_port_ssid_A.append('NA')
                                self.vi_port_mode_A.append('NA')
                                self.vi_port_traffic_type_A.append("NA")
                                self.vi_port_offered_rx_rate_A.append("NA")
                                self.vi_port_offered_tx_rate_A.append("NA")
                                self.vi_port_channel_A.append("NA")

                        # for unicast the upstream is B and downstream is A
                        if endp_data[endp_data_key]['a/b'] == "B":
                            self.vi_clients_B.append(endp_data[endp_data_key]['name'])
                            self.vi_tos_dl_B.append(endp_data[endp_data_key]["tx rate"])
                            self.vi_tos_ul_B.append(endp_data[endp_data_key]["rx rate"])
                            self.vi_rx_drop_percent_B.append(endp_data[endp_data_key]["rx drop %"])
                            self.vi_port_protocol_B.append('Uni-cast')

                            # Report Table information
                            # use the eid to get the hostname and channel
                            eid_tmp_resource = str(self.name_to_eid(endp_data[endp_data_key]['eid'])[
                                                   0]) + '.' + str(self.name_to_eid(endp_data[endp_data_key]['eid'])[1])
                            # look up the resource
                            resource_found = False
                            for resource_data in self.resource_data.get('resources', []):
                                resource_data_key = list(resource_data.keys())[0]
                                if resource_data_key == eid_tmp_resource:
                                    resource_found = True
                                    self.vi_resource_host_B.append(resource_data[resource_data_key]['hostname'])
                                    self.vi_resource_hw_ver_B.append(resource_data[resource_data_key]['hw version'])
                                    self.vi_resource_eid_B.append(resource_data[resource_data_key]['eid'])
                                    self.vi_resource_kernel_B.append(resource_data[resource_data_key]['kernel'])
                                    client_alias = self.create_resource_alias(
                                        eid=resource_data[resource_data_key]['eid'],
                                        host=resource_data[resource_data_key]['hostname'],
                                        hw_version=resource_data[resource_data_key]['hw version'],
                                        kernel=resource_data[resource_data_key]['kernel'])
                                    self.vi_resource_alias_B.append(client_alias)

                                    break

                            if resource_found is False:
                                self.vi_resource_host_B.append('NA')
                                self.vi_resource_hw_ver_B.append('NA')
                                self.vi_resource_eid_B.append('NA')
                                self.vi_resource_kernel_B.append('NA')
                                self.vi_resource_alias_B.append('NA')

                            # look up port information
                            eid_info = endp_data[endp_data_key]['name'].split('-')
                            eid_tmp_port = eid_tmp_resource + '.' + eid_info[1]

                            port_found = False
                            self.vi_port_eid_B.append(eid_tmp_port)
                            for port_data in self.port_data.get('interfaces', []):
                                port_data_key = list(port_data.keys())[0]
                                if port_data_key == eid_tmp_port:
                                    self.vi_port_mac_B.append(port_data[port_data_key]['mac'])
                                    self.vi_port_ssid_B.append(port_data[port_data_key]['ssid'])
                                    self.vi_port_mode_B.append(port_data[port_data_key]['mode'])
                                    self.vi_port_traffic_type_B.append('VI')
                                    self.vi_port_offered_rx_rate_B.append(self.cx_profile.side_b_min_bps)  # b side tx
                                    self.vi_port_offered_tx_rate_B.append(self.cx_profile.side_a_min_bps)  # a side tx
                                    self.vi_port_channel_B.append(port_data[port_data_key]["channel"])
                                    port_found = True
                                    break

                            if port_found is False:
                                self.vi_port_mac_B.append('NA')
                                self.vi_port_ssid_B.append('NA')
                                self.vi_port_mode_B.append('NA')
                                self.vi_port_traffic_type_B.append("NA")
                                self.vi_port_offered_rx_rate_B.append("NA")
                                self.vi_port_offered_tx_rate_B.append("NA")
                                self.vi_port_channel_B.append("NA")

                    elif 'VO' in endp_data[endp_data_key]['name']:
                        # for unicast the upstream is B and downstream is A
                        if endp_data[endp_data_key]['a/b'] == "A":
                            self.vo_clients_A.append(endp_data[endp_data_key]['name'])
                            self.vo_tos_ul_A.append(endp_data[endp_data_key]["tx rate"])
                            self.vo_tos_dl_A.append(endp_data[endp_data_key]["rx rate"])
                            self.vo_rx_drop_percent_A.append(endp_data[endp_data_key]["rx drop %"])
                            self.vo_port_protocol_A.append('Uni-cast')

                            # Report Table information
                            # use the eid to get the hostname and channel
                            eid_tmp_resource = str(self.name_to_eid(endp_data[endp_data_key]['eid'])[
                                                   0]) + '.' + str(self.name_to_eid(endp_data[endp_data_key]['eid'])[1])
                            # look up the resource
                            resource_found = False
                            for resource_data in self.resource_data.get('resources', []):
                                resource_data_key = list(resource_data.keys())[0]
                                if resource_data_key == eid_tmp_resource:
                                    resource_found = True
                                    self.vo_resource_host_A.append(resource_data[resource_data_key]['hostname'])
                                    self.vo_resource_hw_ver_A.append(resource_data[resource_data_key]['hw version'])
                                    self.vo_resource_eid_A.append(resource_data[resource_data_key]['eid'])
                                    self.vo_resource_kernel_A.append(resource_data[resource_data_key]['kernel'])
                                    client_alias = self.create_resource_alias(
                                        eid=resource_data[resource_data_key]['eid'],
                                        host=resource_data[resource_data_key]['hostname'],
                                        hw_version=resource_data[resource_data_key]['hw version'],
                                        kernel=resource_data[resource_data_key]['kernel'])
                                    self.vo_resource_alias_A.append(client_alias)
                                    break

                            if resource_found is False:
                                self.vo_resource_host_A.append('NA')
                                self.vo_resource_hw_ver_A.append('NA')
                                self.vo_resource_eid_A.append('NA')
                                self.vo_resource_kernel_A.append('NA')
                                self.vo_resource_alias_A.append('NA')

                            # look up port information
                            eid_info = endp_data[endp_data_key]['name'].split('-')
                            eid_tmp_port = eid_tmp_resource + '.' + eid_info[1]

                            port_found = False
                            self.vo_port_eid_A.append(eid_tmp_port)
                            for port_data in self.port_data.get('interfaces', []):
                                port_data_key = list(port_data.keys())[0]
                                if port_data_key == eid_tmp_port:
                                    self.vo_port_mac_A.append(port_data[port_data_key]['mac'])
                                    self.vo_port_ssid_A.append(port_data[port_data_key]['ssid'])
                                    self.vo_port_mode_A.append(port_data[port_data_key]['mode'])
                                    self.vo_port_traffic_type_A.append('VO')
                                    self.vo_port_offered_rx_rate_A.append(self.cx_profile.side_b_min_bps)  # b side tx
                                    self.vo_port_offered_tx_rate_A.append(self.cx_profile.side_a_min_bps)  # a side tx
                                    self.vo_port_channel_A.append(port_data[port_data_key]["channel"])
                                    port_found = True
                                    break

                            if port_found is False:
                                self.vo_port_mac_A.append('NA')
                                self.vo_port_ssid_A.append('NA')
                                self.vo_port_mode_A.append('NA')
                                self.vo_port_traffic_type_A.append("NA")
                                self.vo_port_offered_rx_rate_A.append("NA")
                                self.vo_port_offered_tx_rate_A.append("NA")
                                self.vo_port_channel_A.append("NA")

                        # for unicast the upstream is B and downstream is A
                        if endp_data[endp_data_key]['a/b'] == "B":
                            self.vo_clients_B.append(endp_data[endp_data_key]['name'])
                            self.vo_tos_dl_B.append(endp_data[endp_data_key]["tx rate"])
                            self.vo_tos_ul_B.append(endp_data[endp_data_key]["rx rate"])
                            self.vo_rx_drop_percent_B.append(endp_data[endp_data_key]["rx drop %"])
                            self.vo_port_protocol_B.append('Uni-cast')

                            # look up the resource
                            resource_found = False
                            for resource_data in self.resource_data.get('resources', []):
                                resource_data_key = list(resource_data.keys())[0]
                                if resource_data_key == eid_tmp_resource:
                                    resource_found = True
                                    self.vo_resource_host_B.append(resource_data[resource_data_key]['hostname'])
                                    self.vo_resource_hw_ver_B.append(resource_data[resource_data_key]['hw version'])
                                    self.vo_resource_eid_B.append(resource_data[resource_data_key]['eid'])
                                    self.vo_resource_kernel_B.append(resource_data[resource_data_key]['kernel'])
                                    client_alias = self.create_resource_alias(
                                        eid=resource_data[resource_data_key]['eid'],
                                        host=resource_data[resource_data_key]['hostname'],
                                        hw_version=resource_data[resource_data_key]['hw version'],
                                        kernel=resource_data[resource_data_key]['kernel'])
                                    self.vo_resource_alias_B.append(client_alias)

                                    break

                            if resource_found is False:
                                self.vo_resource_host_B.append('NA')
                                self.vo_resource_hw_ver_B.append('NA')
                                self.vo_resource_eid_B.append('NA')
                                self.vo_resource_kernel_B.append('NA')
                                self.vo_resource_alias_B.append('NA')

                            # look up port information
                            eid_info = endp_data[endp_data_key]['name'].split('-')
                            eid_tmp_port = eid_tmp_resource + '.' + eid_info[1]

                            port_found = False
                            self.vo_port_eid_B.append(eid_tmp_port)
                            for port_data in self.port_data.get('interfaces', []):
                                port_data_key = list(port_data.keys())[0]
                                if port_data_key == eid_tmp_port:
                                    self.vo_port_mac_B.append(port_data[port_data_key]['mac'])
                                    self.vo_port_ssid_B.append(port_data[port_data_key]['ssid'])
                                    self.vo_port_mode_B.append(port_data[port_data_key]['mode'])
                                    self.vo_port_traffic_type_B.append('VO')
                                    self.vo_port_offered_rx_rate_B.append(self.cx_profile.side_b_min_bps)  # b side tx
                                    self.vo_port_offered_tx_rate_B.append(self.cx_profile.side_a_min_bps)  # a side tx
                                    self.vo_port_channel_B.append(port_data[port_data_key]["channel"])
                                    port_found = True
                                    break

                            if port_found is False:
                                self.vo_port_mac_B.append('NA')
                                self.vo_port_ssid_B.append('NA')
                                self.vo_port_mode_B.append('NA')
                                self.vo_port_traffic_type_B.append("NA")
                                self.vo_port_offered_rx_rate_B.append("NA")
                                self.vo_port_offered_tx_rate_B.append("NA")
                                self.vo_port_channel_B.append("NA")

        self.client_dict_A = {
            "y_axis_name": "Client names",
            "x_axis_name": "Throughput in Mbps",
            "min_bps_a": self.side_a_min_bps,
            "min_bps_b": self.side_b_min_bps,
            "BK": {
                "colors": ['orange', 'wheat'],
                "labels": ['Upload', 'Download'],

                # A side
                "clients_A": self.bk_clients_A,
                "ul_A": self.bk_tos_ul_A,
                "dl_A": self.bk_tos_dl_A,
                "resource_alias_A": self.bk_resource_alias_A,
                "resource_host_A": self.bk_resource_host_A,
                "resource_hw_ver_A": self.bk_resource_hw_ver_A,
                "resource_eid_A": self.bk_resource_eid_A,
                "resource_kernel_A": self.bk_resource_kernel_A,
                "port_A": self.bk_port_eid_A,
                "mac_A": self.bk_port_mac_A,
                "ssid_A": self.bk_port_ssid_A,
                "channel_A": self.bk_port_channel_A,
                "mode_A": self.bk_port_mode_A,
                "traffic_type_A": self.bk_port_traffic_type_A,
                "traffic_protocol_A": self.bk_port_protocol_A,
                "offered_download_rate_A": self.bk_port_offered_rx_rate_A,
                "offered_upload_rate_A": self.bk_port_offered_tx_rate_A,
                "download_rx_drop_percent_A": self.bk_rx_drop_percent_A,

                # B side
                "clients_B": self.bk_clients_B,
                "ul_B": self.bk_tos_ul_B,
                "dl_B": self.bk_tos_dl_B,
                "resource_alias_B": self.bk_resource_alias_B,
                "resource_host_B": self.bk_resource_host_B,
                "resource_hw_ver_B": self.bk_resource_hw_ver_B,
                "resource_eid_B": self.bk_resource_eid_B,
                "resource_kernel_B": self.bk_resource_kernel_B,
                "port_B": self.bk_port_eid_B,
                "mac_B": self.bk_port_mac_B,
                "ssid_B": self.bk_port_ssid_B,
                "channel_B": self.bk_port_channel_B,
                "mode_B": self.bk_port_mode_B,
                "traffic_type_B": self.bk_port_traffic_type_B,
                "traffic_protocol_B": self.bk_port_protocol_B,
                "offered_download_rate_B": self.bk_port_offered_tx_rate_B,
                "offered_upload_rate_B": self.bk_port_offered_rx_rate_B,
                "download_rx_drop_percent_B": self.bk_rx_drop_percent_B,

            },
            "BE": {
                "colors": ['lightcoral', 'mistyrose'],
                "labels": ['Upload', 'Download'],

                # A side
                "clients_A": self.be_clients_A,
                "ul_A": self.be_tos_ul_A,
                "dl_A": self.be_tos_dl_A,
                "resource_alias_A": self.be_resource_alias_A,
                "resource_host_A": self.be_resource_host_A,
                "resource_hw_ver_A": self.be_resource_hw_ver_A,
                "resource_eid_A": self.be_resource_eid_A,
                "resource_kernel_A": self.be_resource_kernel_A,
                "port_A": self.be_port_eid_A,
                "mac_A": self.be_port_mac_A,
                "ssid_A": self.be_port_ssid_A,
                "channel_A": self.be_port_channel_A,
                "mode_A": self.be_port_mode_A,
                "traffic_type_A": self.be_port_traffic_type_A,
                "traffic_protocol_A": self.be_port_protocol_A,
                "offered_download_rate_A": self.be_port_offered_rx_rate_A,
                "offered_upload_rate_A": self.be_port_offered_tx_rate_A,
                "download_rx_drop_percent_A": self.be_rx_drop_percent_A,

                # B side
                "clients_B": self.be_clients_B,
                "ul_B": self.be_tos_ul_B,
                "dl_B": self.be_tos_dl_B,
                "resource_alias_B": self.be_resource_alias_B,
                "resource_host_B": self.be_resource_host_B,
                "resource_hw_ver_B": self.be_resource_hw_ver_B,
                "resource_eid_B": self.be_resource_eid_B,
                "resource_kernel_B": self.be_resource_kernel_B,
                "port_B": self.be_port_eid_B,
                "mac_B": self.be_port_mac_B,
                "ssid_B": self.be_port_ssid_B,
                "channel_B": self.be_port_channel_B,
                "mode_B": self.be_port_mode_B,
                "traffic_type_B": self.be_port_traffic_type_B,
                "traffic_protocol_B": self.be_port_protocol_B,
                "offered_download_rate_B": self.be_port_offered_tx_rate_B,
                "offered_upload_rate_B": self.be_port_offered_rx_rate_B,
                "download_rx_drop_percent_B": self.be_rx_drop_percent_B,

            },
            "VI": {
                "colors": ['steelblue', 'lightskyblue'],
                "labels": ['Upload', 'Download'],

                # A side
                "clients_A": self.vi_clients_A,
                "ul_A": self.vi_tos_ul_A,
                "dl_A": self.vi_tos_dl_A,
                "resource_alias_A": self.vi_resource_alias_A,
                "resource_host_A": self.vi_resource_host_A,
                "resource_hw_ver_A": self.vi_resource_hw_ver_A,
                "resource_eid_A": self.vi_resource_eid_A,
                "resource_kernel_A": self.vi_resource_kernel_A,
                "port_A": self.vi_port_eid_A,
                "mac_A": self.vi_port_mac_A,
                "ssid_A": self.vi_port_ssid_A,
                "channel_A": self.vi_port_channel_A,
                "mode_A": self.vi_port_mode_A,
                "traffic_type_A": self.vi_port_traffic_type_A,
                "traffic_protocol_A": self.vi_port_protocol_A,
                "offered_download_rate_A": self.vi_port_offered_rx_rate_A,
                "offered_upload_rate_A": self.vi_port_offered_tx_rate_A,
                "download_rx_drop_percent_A": self.vi_rx_drop_percent_A,

                # B side
                "clients_B": self.vi_clients_B,
                "ul_B": self.vi_tos_ul_B,
                "dl_B": self.vi_tos_dl_B,
                "resource_alias_B": self.vi_resource_alias_B,
                "resource_host_B": self.vi_resource_host_B,
                "resource_hw_ver_B": self.vi_resource_hw_ver_B,
                "resource_eid_B": self.vi_resource_eid_B,
                "resource_kernel_B": self.vi_resource_kernel_B,
                "port_B": self.vi_port_eid_B,
                "mac_B": self.vi_port_mac_B,
                "ssid_B": self.vi_port_ssid_B,
                "channel_B": self.vi_port_channel_B,
                "mode_B": self.vi_port_mode_B,
                "traffic_type_B": self.vi_port_traffic_type_B,
                "traffic_protocol_B": self.vi_port_protocol_B,
                "offered_download_rate_B": self.vi_port_offered_tx_rate_B,
                "offered_upload_rate_B": self.vi_port_offered_rx_rate_B,
                "download_rx_drop_percent_B": self.vi_rx_drop_percent_B,

            },
            "VO": {
                "colors": ['green', 'lightgreen'],
                "labels": ['Upload', 'Download'],

                # A side
                "clients_A": self.vo_clients_A,
                "ul_A": self.vo_tos_ul_A,
                "dl_A": self.vo_tos_dl_A,
                "resource_alias_A": self.vo_resource_alias_A,
                "resource_host_A": self.vo_resource_host_A,
                "resource_hw_ver_A": self.vo_resource_hw_ver_A,
                "resource_eid_A": self.vo_resource_eid_A,
                "resource_kernel_A": self.vo_resource_kernel_A,
                "port_A": self.vo_port_eid_A,
                "mac_A": self.vo_port_mac_A,
                "ssid_A": self.vo_port_ssid_A,
                "channel_A": self.vo_port_channel_A,
                "mode_A": self.vo_port_mode_A,
                "traffic_type_A": self.vo_port_traffic_type_A,
                "traffic_protocol_A": self.vo_port_protocol_A,
                "offered_download_rate_A": self.vo_port_offered_rx_rate_A,
                "offered_upload_rate_A": self.vo_port_offered_tx_rate_A,
                "download_rx_drop_percent_A": self.vo_rx_drop_percent_A,

                # B side
                "clients_B": self.vo_clients_B,
                "ul_B": self.vo_tos_ul_B,
                "dl_B": self.vo_tos_dl_B,
                "resource_alias_B": self.vo_resource_host_B,
                "resource_host_B": self.vo_resource_host_B,
                "resource_hw_ver_B": self.vo_resource_hw_ver_B,
                "resource_eid_B": self.vo_resource_eid_B,
                "resource_kernel_B": self.vo_resource_kernel_B,
                "port_B": self.vo_port_eid_B,
                "mac_B": self.vo_port_mac_B,
                "ssid_B": self.vo_port_ssid_B,
                "channel_B": self.vo_port_channel_B,
                "mode_B": self.vo_port_mode_B,
                "traffic_type_B": self.vo_port_traffic_type_B,
                "traffic_protocol_B": self.vo_port_protocol_B,
                "offered_download_rate_B": self.vo_port_offered_tx_rate_B,
                "offered_upload_rate_B": self.vo_port_offered_rx_rate_B,
                "download_rx_drop_percent_B": self.vo_rx_drop_percent_B,

            }
        }

        self.client_dict_B = {
            "y_axis_name": "Client names",
            "x_axis_name": "Throughput in Mbps",
            "min_bps_a": self.side_a_min_bps,
            "min_bps_b": self.side_b_min_bps,
            "BK": {
                "colors": ['orange', 'wheat'],
                "labels": ['Upload', 'Download'],

                # A side
                "clients_A": self.bk_clients_A,
                "ul_A": self.bk_tos_ul_A,
                "dl_A": self.bk_tos_dl_A,
                "resource_alias_A": self.bk_resource_alias_A,
                "resource_host_A": self.bk_resource_host_A,
                "resource_hw_ver_A": self.bk_resource_hw_ver_A,
                "resource_eid_A": self.bk_resource_eid_A,
                "resource_kernel_A": self.bk_resource_kernel_A,
                "port_A": self.bk_port_eid_A,
                "mac_A": self.bk_port_mac_A,
                "ssid_A": self.bk_port_ssid_A,
                "channel_A": self.bk_port_channel_A,
                "mode_A": self.bk_port_mode_A,
                "traffic_type_A": self.bk_port_traffic_type_A,
                "traffic_protocol_A": self.bk_port_protocol_A,
                "offered_download_rate_A": self.bk_port_offered_rx_rate_A,
                "offered_upload_rate_A": self.bk_port_offered_tx_rate_A,
                "download_rx_drop_percent_A": self.bk_rx_drop_percent_A,

                # B side
                "clients_B": self.bk_clients_B,
                "ul_B": self.bk_tos_ul_B,
                "dl_B": self.bk_tos_dl_B,
                "resource_alias_B": self.bk_resource_alias_B,
                "resource_host_B": self.bk_resource_host_B,
                "resource_hw_ver_B": self.bk_resource_hw_ver_B,
                "resource_eid_B": self.bk_resource_eid_B,
                "resource_kernel_B": self.bk_resource_kernel_B,
                "port_B": self.bk_port_eid_B,
                "mac_B": self.bk_port_mac_B,
                "ssid_B": self.bk_port_ssid_B,
                "channel_B": self.bk_port_channel_B,
                "mode_B": self.bk_port_mode_B,
                "traffic_type_B": self.bk_port_traffic_type_B,
                "traffic_protocol_B": self.bk_port_protocol_B,
                "offered_download_rate_B": self.bk_port_offered_tx_rate_B,
                "offered_upload_rate_B": self.bk_port_offered_rx_rate_B,
                "download_rx_drop_percent_B": self.bk_rx_drop_percent_B,

            },
            "BE": {
                "colors": ['lightcoral', 'mistyrose'],
                "labels": ['Upload', 'Download'],

                # A side
                "clients_A": self.be_clients_A,
                "ul_A": self.be_tos_ul_A,
                "dl_A": self.be_tos_dl_A,
                "resource_alias_A": self.be_resource_alias_A,
                "resource_host_A": self.be_resource_host_A,
                "resource_hw_ver_A": self.be_resource_hw_ver_A,
                "resource_eid_A": self.be_resource_eid_A,
                "resource_kernel_A": self.be_resource_kernel_A,
                "port_A": self.be_port_eid_A,
                "mac_A": self.be_port_mac_A,
                "ssid_A": self.be_port_ssid_A,
                "channel_A": self.be_port_channel_A,
                "mode_A": self.be_port_mode_A,
                "traffic_type_A": self.be_port_traffic_type_A,
                "traffic_protocol_A": self.be_port_protocol_A,
                "offered_download_rate_A": self.be_port_offered_rx_rate_A,
                "offered_upload_rate_A": self.be_port_offered_tx_rate_A,
                "download_rx_drop_percent_A": self.be_rx_drop_percent_A,

                # B side
                "clients_B": self.be_clients_B,
                "ul_B": self.be_tos_ul_B,
                "dl_B": self.be_tos_dl_B,
                "resource_alias_B": self.be_resource_alias_B,
                "resource_host_B": self.be_resource_host_B,
                "resource_hw_ver_B": self.be_resource_hw_ver_B,
                "resource_eid_B": self.be_resource_eid_B,
                "resource_kernel_B": self.be_resource_kernel_B,
                "port_B": self.be_port_eid_B,
                "mac_B": self.be_port_mac_B,
                "ssid_B": self.be_port_ssid_B,
                "channel_B": self.be_port_channel_B,
                "mode_B": self.be_port_mode_B,
                "traffic_type_B": self.be_port_traffic_type_B,
                "traffic_protocol_B": self.be_port_protocol_B,
                "offered_download_rate_B": self.be_port_offered_tx_rate_B,
                "offered_upload_rate_B": self.be_port_offered_rx_rate_B,
                "download_rx_drop_percent_B": self.be_rx_drop_percent_B,

            },
            "VI": {
                "colors": ['steelblue', 'lightskyblue'],
                "labels": ['Upload', 'Download'],

                # A side
                "clients_A": self.vi_clients_A,
                "ul_A": self.vi_tos_ul_A,
                "dl_A": self.vi_tos_dl_A,
                "resource_alias_A": self.vi_resource_alias_A,
                "resource_host_A": self.vi_resource_host_A,
                "resource_hw_ver_A": self.vi_resource_hw_ver_A,
                "resource_eid_A": self.vi_resource_eid_A,
                "resource_kernel_A": self.vi_resource_kernel_A,
                "port_A": self.vi_port_eid_A,
                "mac_A": self.vi_port_mac_A,
                "ssid_A": self.vi_port_ssid_A,
                "channel_A": self.vi_port_channel_A,
                "mode_A": self.vi_port_mode_A,
                "traffic_type_A": self.vi_port_traffic_type_A,
                "traffic_protocol_A": self.vi_port_protocol_A,
                "offered_download_rate_A": self.vi_port_offered_rx_rate_A,
                "offered_upload_rate_A": self.vi_port_offered_tx_rate_A,
                "download_rx_drop_percent_A": self.vi_rx_drop_percent_A,

                # B side
                "clients_B": self.vi_clients_B,
                "ul_B": self.vi_tos_ul_B,
                "dl_B": self.vi_tos_dl_B,
                "resource_alias_B": self.vi_resource_alias_B,
                "resource_host_B": self.vi_resource_host_B,
                "resource_hw_ver_B": self.vi_resource_hw_ver_B,
                "resource_eid_B": self.vi_resource_eid_B,
                "resource_kernel_B": self.vi_resource_kernel_B,
                "port_B": self.vi_port_eid_B,
                "mac_B": self.vi_port_mac_B,
                "ssid_B": self.vi_port_ssid_B,
                "channel_B": self.vi_port_channel_B,
                "mode_B": self.vi_port_mode_B,
                "traffic_type_B": self.vi_port_traffic_type_B,
                "traffic_protocol_B": self.vi_port_protocol_B,
                "offered_download_rate_B": self.vi_port_offered_tx_rate_B,
                "offered_upload_rate_B": self.vi_port_offered_rx_rate_B,
                "download_rx_drop_percent_B": self.vi_rx_drop_percent_B,

            },
            "VO": {
                "colors": ['green', 'lightgreen'],
                "labels": ['Upload', 'Download'],

                # A side
                "clients_A": self.vo_clients_A,
                "ul_A": self.vo_tos_ul_A,
                "dl_A": self.vo_tos_dl_A,
                "resource_alias_A": self.vo_resource_alias_A,
                "resource_host_A": self.vo_resource_host_A,
                "resource_hw_ver_A": self.vo_resource_hw_ver_A,
                "resource_eid_A": self.vo_resource_eid_A,
                "resource_kernel_A": self.vo_resource_kernel_A,
                "port_A": self.vo_port_eid_A,
                "mac_A": self.vo_port_mac_A,
                "ssid_A": self.vo_port_ssid_A,
                "channel_A": self.vo_port_channel_A,
                "mode_A": self.vo_port_mode_A,
                "traffic_type_A": self.vo_port_traffic_type_A,
                "traffic_protocol_A": self.vo_port_protocol_A,
                "offered_download_rate_A": self.vo_port_offered_rx_rate_A,
                "offered_upload_rate_A": self.vo_port_offered_tx_rate_A,
                "download_rx_drop_percent_A": self.vo_rx_drop_percent_A,

                # B side
                "clients_B": self.vo_clients_B,
                "ul_B": self.vo_tos_ul_B,
                "dl_B": self.vo_tos_dl_B,
                "resource_alias_B": self.vo_resource_alias_B,
                "resource_host_B": self.vo_resource_host_B,
                "resource_hw_ver_B": self.vo_resource_hw_ver_B,
                "resource_eid_B": self.vo_resource_eid_B,
                "resource_kernel_B": self.vo_resource_kernel_B,
                "port_B": self.vo_port_eid_B,
                "mac_B": self.vo_port_mac_B,
                "ssid_B": self.vo_port_ssid_B,
                "channel_B": self.vo_port_channel_B,
                "mode_B": self.vo_port_mode_B,
                "traffic_type_B": self.vo_port_traffic_type_B,
                "traffic_protocol_B": self.vo_port_protocol_B,
                "offered_download_rate_B": self.vo_port_offered_tx_rate_B,
                "offered_upload_rate_B": self.vo_port_offered_rx_rate_B,
                "download_rx_drop_percent_B": self.vo_rx_drop_percent_B,

            }
        }

        logger.info("printed the collected data")

    # quiesce the cx : quiesce a test at the end, which means stop transmitter
    # but leave received going to drain packets from the network and get better drop% calculations.
    # Stopping a test would record packets in flight at the moment it is stopped as dropped.

    def quiesce_cx(self):
        self.cx_profile.quiesce_cx()

    # Stop traffic and admin down stations.
    def stop(self):
        # Drop endpoints/cxs confirmed missing from the LANforge side so stop only
        # targets what's actually present, irrespective of monitoring errors.
        for endp_name in self.missing_endp_logged:
            self.multicast_profile.created_mc.pop(endp_name, None)
        for cx_name in self.missing_cx_logged:
            self.cx_profile.created_cx.pop(cx_name, None)
        self.cx_profile.stop_cx()
        self.multicast_profile.stop_mc()
        for station_list in self.station_lists:
            for station_name in station_list:
                self.admin_down(station_name)

    # clean up cx
    def cleanup_cx(self):
        cleanup = lf_cleanup.lf_clean(
            host=self.lfclient_host, port=self.lfclient_port, resource='all')
        cleanup.cxs_clean()

    # Remove traffic connections and stations.

    def cleanup(self):
        cleanup = lf_cleanup.lf_clean(
            host=self.lfclient_host, port=self.lfclient_port, resource='all')
        cleanup.sanitize_all()

        # Make sure they are gone
        count = 0
        while count < 10:
            more = False
            for station_list in self.station_lists:
                for sta in station_list:
                    rv = self.rm_port(sta, check_exists=True)
                    if rv:
                        more = True
            if not more:
                break
            count += 1
            time.sleep(5)
        '''
        self.cx_profile.cleanup()
        self.multicast_profile.cleanup()
        for station_profile in self.station_profiles:
            station_profile.cleanup()
        '''

    @staticmethod
    def csv_generate_column_headers():
        csv_rx_headers = ['Time epoch', 'Time', 'Monitor', 'UL-Min-Requested', 'UL-Max-Requested', 'DL-Min-Requested',
                          'DL-Max-Requested', 'UL-Min-PDU', 'UL-Max-PDU', 'DL-Min-PDU', 'DL-Max-PDU',
                          "average_rx_data_bytes"]
        return csv_rx_headers

    def csv_generate_dl_port_column_headers(self):
        csv_rx_headers = [
            'Time epoch',
            'Time',
            'Total-Station-Count',
            'UL-Min-Requested (Mbps)',
            'UL-Max-Requested (Mbps)',
            'DL-Min-Requested (Mbps)',
            'DL-Max-Requested (Mbps)',
            'UL-Min-PDU',
            'UL-Max-PDU',
            'DL-Min-PDU',
            'DL-Max-PDU',
            'Attenuation',
            'Name',
            'Rx-Mbps',
            'Tx-Mbps',
            'Rx-Link-Rate',
            'Tx-Link-Rate',
            'RSSI',
            'AP',
            'Mode',
            'MAC',
            'Channel',
            'Rx-Latency',
            'Rx-Jitter',
            'Ul-Rx-Goodput-Mbps',
            'Ul-Rx-Rate-ll-Mbps',
            'Ul-Rx-Pkts-ll',
            'Ul-Rx-Drop_Percent',
            'Dl-Rx-Goodput-Mbps',
            'Dl-Rx-Rate-ll-Mbps',
            'Dl-Rx-Pkts-ll',
            'DL-Rx-Drop-Percent']

        # In a continuous robot run (band steering or measurement mode 'continuous'), include additional fields
        # related to robot positioning and movement in the CSV headers
        if self.is_continuous_run:
            csv_rx_headers.extend([
                'Robot X',
                'Robot Y',
                'From Coordinate',
                'To Coordinate'
            ])

        # Add in columns we are going to query from the AP
        if self.ap_read:
            self.ap_stats_dl_col_titles = self.ap.get_dl_col_titles()
            logger.debug("ap_stats_dl_col_titles : {col}".format(
                col=self.ap_stats_dl_col_titles))
            for col in self.ap_stats_dl_col_titles:
                csv_rx_headers.append(col)

        return csv_rx_headers

    def csv_generate_ul_port_column_headers(self):
        csv_ul_rx_headers = [
            'Time epoch',
            'Time',
            'Total-Station-Count',
            'UL-Min-Requested (Mbps)',
            'UL-Max-Requested (Mbps)',
            'DL-Min-Requested (Mbps)',
            'DL-Max-Requested (Mbps)',
            'UL-Min-PDU',
            'UL-Max-PDU',
            'DL-Min-PDU',
            'DL-Max-PDU',
            'Attenuation',
            'Name',
            'Rx-Mbps',
            'Tx-Mbps',
            'Rx-Link-Rate',
            'Tx-Link-Rate',
            'RSSI',
            'AP',
            'Mode',
            'Mac',
            'Channel',
            'Rx-Latency',
            'Rx-Jitter',
            'Ul-Rx-Goodput-Mbps',
            'Ul-Rx-Rate-ll-Mbps',
            'Ul-Rx-Pkts-ll',
            'Ul-Rx-Drop_Percent',
            'Dl-Rx-Goodput-Mbps',
            'Dl-Rx-Rate-ll-Mbps',
            'Dl-Rx-Pkts-ll',
            'Dl-Rx-Drop-Percent']
        # Add in columns we are going to query from the AP
        if self.ap_read:
            self.ap_stats_ul_col_titles = self.ap.get_ul_col_titles()
            logger.debug("ap_stats_ul_col_titles : {col}".format(
                col=self.ap_stats_ul_col_titles))
            for col in self.ap_stats_ul_col_titles:
                csv_ul_rx_headers.append(col)

        return csv_ul_rx_headers

    def csv_generate_results_column_headers(self):
        csv_rx_headers = [
            'Time epoch',
            'Time',
            'Station-Count',
            'UL-Min-Requested (Mbps)',
            'UL-Max-Requested (Mbps)',
            'DL-Min-Requested (Mbps)',
            'DL-Max-Requested (Mbps)',
            'UL-Min-PDU',
            'UL-Max-PDU',
            'DL-Min-PDU',
            'DL-Max-PDU',
            'Attenuation',
            'Total-Download-Mbps',
            'Total-Upload-Mbps',
            'Total-UL/DL-Mbps',
            'Total-Download-LL-Mbps',
            'Total-Upload-LL-Mbps',
            'Total-UL/DL-LL-Mbps']
        for k in self.user_tags:
            csv_rx_headers.append(k[0])

        return csv_rx_headers

    # Write initial headers to csv file.
    def csv_add_column_headers(self):
        if self.csv_results_file is not None:
            self.csv_results_writer.writerow(
                self.csv_generate_results_column_headers())
            self.csv_results_file.flush()

    # Write initial headers to port csv file.
    def csv_add_port_column_headers(self, port_eid, headers):
        # if self.csv_file is not None:
        fname = self.outfile[:-4]  # Strip '.csv' from file name
        fname = fname + "-dl-" + port_eid + ".csv"
        pfile = open(fname, "w")
        port_csv_writer = csv.writer(pfile, delimiter=",")
        self.dl_port_csv_files[port_eid] = pfile
        self.dl_port_csv_writers[port_eid] = port_csv_writer

        port_csv_writer.writerow(headers)
        pfile.flush()

    def csv_add_ul_port_column_headers(self, port_eid, headers):
        # if self.csv_file is not None:
        fname = self.outfile[:-4]  # Strip '.csv' from file name
        fname = fname + "-ul-" + port_eid + ".csv"
        pfile = open(fname, "w")
        ul_port_csv_writer = csv.writer(pfile, delimiter=",")
        self.ul_port_csv_files[port_eid] = pfile
        self.ul_port_csv_writers[port_eid] = ul_port_csv_writer

        ul_port_csv_writer.writerow(headers)
        pfile.flush()

    @staticmethod
    def csv_validate_list(csv_list, length):
        if len(csv_list) < length:
            csv_list = csv_list + [('no data', 'no data')] * \
                (length - len(csv_list))
        return csv_list

    @staticmethod
    def csv_add_row(row, writer, csv_file):
        if csv_file is not None:
            writer.writerow(row)
            csv_file.flush()

    def set_report_obj(self, report):
        self.report = report

    def set_dut_info(self,
                     dut_model_num: str = 'Not Set',
                     dut_hw_version: str = 'Not Set',
                     dut_sw_version: str = 'Not Set',
                     dut_serial_num: str = 'Not Set'):
        self.dut_model_num = dut_model_num
        self.dut_hw_version = dut_hw_version
        self.dut_sw_version = dut_sw_version
        self.dut_serial_num = dut_serial_num

    def filter_mlt_data(self):
        """
            This function filters client_dict_A to include only CXs with "MLT", excluding other CXs (throughput, QoS). This way, we can exclude 'NA' entries from the dict.
        """
        tos_list = ['BK', 'BE', 'VI', 'VO']
        for tos in tos_list:
            if tos in self.client_dict_A and self.client_dict_A[tos]["ul_A"] and self.client_dict_A[tos]["dl_A"]:
                clients_list = []
                client_names = []
                client_ul_A_data = []
                client_dl_A_data = []
                hw_versions = []
                endp_names = []
                port_names = []
                modes = []
                mac_list = []
                ssid_list = []
                channel_list = []
                traffic_types = []
                traffic_protocols = []
                per_client_download_rate = []
                download_rx_drop_percentages = []
                resource_hosts = []
                resource_eids = []
                resource_kernels = []
                offered_dl_rates = []
                offered_ul_rates = []

                # Process A side
                for client_index in range(len(self.client_dict_A[tos]["clients_A"])):
                    if self.client_dict_A[tos]["clients_A"][client_index].startswith('MLT'):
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
                        resource_hosts.append(self.client_dict_A[tos]['resource_host_A'][client_index])
                        resource_eids.append(self.client_dict_A[tos]['resource_eid_A'][client_index])
                        resource_kernels.append(self.client_dict_A[tos]['resource_kernel_A'][client_index])
                        offered_dl_rates.append(self.client_dict_A[tos]['offered_download_rate_A'][client_index])
                        offered_ul_rates.append(self.client_dict_A[tos]['offered_upload_rate_A'][client_index])

                # Process B side
                clients_list_B = []
                client_names_B = []
                client_ul_B_data = []
                client_dl_B_data = []
                hw_versions_B = []
                endp_names_B = []
                port_names_B = []
                modes_B = []
                mac_list_B = []
                ssid_list_B = []
                channel_list_B = []
                traffic_types_B = []
                traffic_protocols_B = []
                per_client_download_rate_B = []
                download_rx_drop_percentages_B = []
                resource_hosts_B = []
                resource_eids_B = []
                resource_kernels_B = []
                offered_dl_rates_B = []
                offered_ul_rates_B = []

                for client_index in range(len(self.client_dict_A[tos]["clients_B"])):
                    if self.client_dict_A[tos]["clients_B"][client_index].startswith('MLT'):
                        clients_list_B.append(self.client_dict_A[tos]["clients_B"][client_index])
                        client_names_B.append(self.client_dict_A[tos]['resource_alias_B'][client_index])
                        client_ul_B_data.append(self.client_dict_A[tos]["ul_B"][client_index])
                        client_dl_B_data.append(self.client_dict_A[tos]["dl_B"][client_index])
                        hw_versions_B.append(self.client_dict_A[tos]['resource_hw_ver_B'][client_index])
                        endp_names_B.append(self.client_dict_A[tos]["clients_B"][client_index])
                        port_names_B.append(self.client_dict_A[tos]['port_B'][client_index])
                        modes_B.append(self.client_dict_A[tos]['mode_B'][client_index])
                        mac_list_B.append(self.client_dict_A[tos]['mac_B'][client_index])
                        ssid_list_B.append(self.client_dict_A[tos]['ssid_B'][client_index])
                        channel_list_B.append(self.client_dict_A[tos]['channel_B'][client_index])
                        traffic_types_B.append(self.client_dict_A[tos]['traffic_type_B'][client_index])
                        traffic_protocols_B.append(self.client_dict_A[tos]['traffic_protocol_B'][client_index])
                        per_client_download_rate_B.append(self.client_dict_A[tos]['dl_B'][client_index])
                        download_rx_drop_percentages_B.append(self.client_dict_A[tos]['download_rx_drop_percent_B'][client_index])
                        resource_hosts_B.append(self.client_dict_A[tos]['resource_host_B'][client_index])
                        resource_eids_B.append(self.client_dict_A[tos]['resource_eid_B'][client_index])
                        resource_kernels_B.append(self.client_dict_A[tos]['resource_kernel_B'][client_index])
                        offered_dl_rates_B.append(self.client_dict_A[tos]['offered_download_rate_B'][client_index])
                        offered_ul_rates_B.append(self.client_dict_A[tos]['offered_upload_rate_B'][client_index])

                # Update the dict with filtered A-side data
                self.client_dict_A[tos]["clients_A"] = clients_list
                self.client_dict_A[tos]["resource_alias_A"] = client_names
                self.client_dict_A[tos]["ul_A"] = client_ul_A_data
                self.client_dict_A[tos]["dl_A"] = client_dl_A_data
                self.client_dict_A[tos]["resource_hw_ver_A"] = hw_versions
                self.client_dict_A[tos]["port_A"] = port_names
                self.client_dict_A[tos]["mode_A"] = modes
                self.client_dict_A[tos]["mac_A"] = mac_list
                self.client_dict_A[tos]["ssid_A"] = ssid_list
                self.client_dict_A[tos]["channel_A"] = channel_list
                self.client_dict_A[tos]["traffic_type_A"] = traffic_types
                self.client_dict_A[tos]["traffic_protocol_A"] = traffic_protocols
                self.client_dict_A[tos]["download_rx_drop_percent_A"] = download_rx_drop_percentages
                self.client_dict_A[tos]["resource_host_A"] = resource_hosts
                self.client_dict_A[tos]["resource_eid_A"] = resource_eids
                self.client_dict_A[tos]["resource_kernel_A"] = resource_kernels
                self.client_dict_A[tos]["offered_download_rate_A"] = offered_dl_rates
                self.client_dict_A[tos]["offered_upload_rate_A"] = offered_ul_rates

                # Update the dict with filtered B-side data
                self.client_dict_A[tos]["clients_B"] = clients_list_B
                self.client_dict_A[tos]["resource_alias_B"] = client_names_B
                self.client_dict_A[tos]["ul_B"] = client_ul_B_data
                self.client_dict_A[tos]["dl_B"] = client_dl_B_data
                self.client_dict_A[tos]["resource_hw_ver_B"] = hw_versions_B
                self.client_dict_A[tos]["port_B"] = port_names_B
                self.client_dict_A[tos]["mode_B"] = modes_B
                self.client_dict_A[tos]["mac_B"] = mac_list_B
                self.client_dict_A[tos]["ssid_B"] = ssid_list_B
                self.client_dict_A[tos]["channel_B"] = channel_list_B
                self.client_dict_A[tos]["traffic_type_B"] = traffic_types_B
                self.client_dict_A[tos]["traffic_protocol_B"] = traffic_protocols_B
                self.client_dict_A[tos]["download_rx_drop_percent_B"] = download_rx_drop_percentages_B
                self.client_dict_A[tos]["resource_host_B"] = resource_hosts_B
                self.client_dict_A[tos]["resource_eid_B"] = resource_eids_B
                self.client_dict_A[tos]["resource_kernel_B"] = resource_kernels_B
                self.client_dict_A[tos]["offered_download_rate_B"] = offered_dl_rates_B
                self.client_dict_A[tos]["offered_upload_rate_B"] = offered_ul_rates_B

    def add_live_view_images_to_report(self, report):
        """
        This function looks for throughput and RSSI images for each floor
        in the 'live_view_images' folder within `self.result_dir`.
        It waits up to 60 seconds per floor for both images. Each available image
        is added to the modern multicast report; otherwise,
        a note indicates that the image is unavailable.
        """
        if self.robo_test:
            self.total_floors = 1
        for floor in range(0, int(self.total_floors)):
            throughput_image_path = os.path.join(self.result_dir, "live_view_images", f"{self.test_name}_throughput_{floor + 1}.png")
            rssi_image_path = os.path.join(self.result_dir, "live_view_images", f"{self.test_name}_rssi_{floor + 1}.png")
            timeout = 60  # seconds
            start_time = time.time()

            while not (os.path.exists(throughput_image_path) and os.path.exists(rssi_image_path)):
                if time.time() - start_time > timeout:
                    logger.warning("Timeout: live view images not found within 60 seconds.")
                    break
                time.sleep(1)
            for label, image_path in (("Throughput", throughput_image_path), ("RSSI", rssi_image_path)):
                report.set_custom_html('<div style="page-break-before: always;"></div>')
                report.build_custom()
                if os.path.exists(image_path):
                    with open(image_path, "rb") as image_file:
                        image_base64 = base64.b64encode(image_file.read()).decode("ascii")
                    report.set_custom_html(f"<div class='chart-card'><img src='data:image/png;base64,{image_base64}' alt='' /></div>")
                else:
                    report.set_custom_html(
                        f'<p><i>{label} heatmap (Floor {floor + 1}) is not available - the capture may '
                        'have failed or the browser was closed before it was uploaded.</i></p>')
                report.build_custom()

    def get_bandsteering_stats(self, report):
        """Add per-device BSSID change graphs and tables to the modern multicast report."""
        merged_df = None
        df = None
        if bool(self.dl_port_csv_files):
            for key, value in self.dl_port_csv_files.items():
                if key in self.existing_station_lists:
                    device_name = key
                    file_path = value.name
                    df = pd.read_csv(file_path)
                    df = df[['Time', 'AP', 'Channel', 'Robot X', 'Robot Y', 'From Coordinate', 'To Coordinate']]
                    df = df.rename(columns={
                        'Time': 'TIMESTAMP',
                        'AP': f'BSSID {device_name}',
                        'Channel': f'Channel {device_name}'
                    })

                    if merged_df is None:
                        merged_df = df
                    else:
                        # merged_df["From Coordinate"] = df["From Coordinate"]
                        # merged_df["To Coordinate"] = df["To Coordinate"]
                        # merged_df["Robot X"] = df["Robot X"]
                        # merged_df["Robot Y"] = df["Robot Y"]
                        merged_df = pd.merge(
                            merged_df,
                            df,
                            on=['TIMESTAMP', 'Robot X', 'Robot Y', 'From Coordinate', 'To Coordinate'],
                            how='outer'
                        )

        if merged_df is None:
            logger.warning("No band steering data was collected, skipping the band steering section")
            return

        bssid_cols = [c for c in merged_df.columns if c.startswith("BSSID")]
        channel_cols = [c for c in merged_df.columns if c.startswith("Channel")]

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

            # Detect BSSID changes
            mask = merged_df[col] != merged_df[col].shift()
            filtered_df = merged_df.loc[mask]
            if self.bssids:
                filtered_df = merged_df.loc[mask & merged_df[col].isin(self.bssids)]

            bssid_list = filtered_df[col].tolist()
            channel_list = filtered_df[channel_col].tolist()
            timestamp_list = filtered_df['TIMESTAMP'].tolist()
            from_coordinate_list = filtered_df['From Coordinate'].tolist()
            to_coordinate_list = filtered_df['To Coordinate'].tolist()
            bssid_counts = Counter(bssid_list)

            x_axis = list(bssid_counts.keys())      # BSSID values
            y_axis = [[float(i)] for i in list(bssid_counts.values())]
            if len(self.bssids) > 0:
                x_axis = self.bssids
                y_axis = [[float(bssid_counts.get(bssid, 0))] for bssid in self.bssids]
            device_name = col.replace('BSSID ', '')
            device_name = col.split()[-1]
            report.set_obj_html(
                _obj_title=f"BSSID change count of the {device_name}",
                _obj=" ")
            report.build_objective()
            graph = lf_graph_v2.lf_bar_graph(_data_set=y_axis,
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
                                             _color_name=['orange', 'lightcoral', 'steelblue', 'lightgrey'])

            graph_png = graph.build_bar_graph()
            report.set_graph_image(graph_png)
            # need to move the graph image to the results directory
            report.move_graph_image()
            # Built from the graph name, not graph_png: the v2 graph returns chart markup, not a file
            # name. ".csv" is added so the dots in a device name (1.10.wlan0) are not cut off.
            report.set_csv_filename(graph.graph_image_name + ".csv")
            report.move_csv_file()
            report.build_graph()

            report.set_obj_html(
                _obj_title=f"Band Steering Results for {device_name}",
                _obj=" ")
            report.build_objective()
            table_df = {
                "Timestamp": timestamp_list,
                "BSSID": bssid_list,
                "Channel": channel_list,
                "From Coordinate": from_coordinate_list,
                "To Coordinate": to_coordinate_list
            }
            table_df = pd.DataFrame(table_df)
            report.set_table_dataframe(table_df)
            report.build_table()

    def start_background_ping(self):
        """Start optional multicast background ping once, after clients have IP addresses."""
        args = self.args
        if args is None or self.background_ping_start_attempted or not getattr(args, 'enable_bg_ping', False):
            return
        if not self.endp_types or not all(etype in ('mc_udp', 'mc_udp6') for etype in self.endp_types):
            return
        self.background_ping_start_attempted = True
        try:
            self.background_ping = lf_interop_ping.Ping(host=self.lfmgr, port=self.lfmgr_port,
                                                        target=args.bg_ping_target or self.upstream_port,
                                                        interval=args.bg_ping_interval,
                                                        sta_list=[], real=True, virtual=False, duration=0)
            if not self.background_ping.start_background_ping(self.station_names_list):
                self.cleanup_background_ping()
        except (Exception, SystemExit) as error:
            logger.warning("Background ping could not be started: %s", error)
            self.cleanup_background_ping()

    def stop_background_ping(self):
        """Stop background ping once and collect its report statistics."""
        if not self.background_ping or self.background_ping_stopped:
            return
        self.background_ping_stopped = True
        try:
            self.background_ping.stop_background_ping()
        except (Exception, SystemExit) as error:
            logger.warning("Background ping results could not be collected: %s", error)

    def cleanup_background_ping(self):
        """Remove background ping endpoints and clear the ping object."""
        if not self.background_ping:
            return
        try:
            self.background_ping.cleanup()
        except (Exception, SystemExit) as error:
            logger.warning("Background ping could not be cleaned up: %s", error)
        self.background_ping = None

    def start_wifi_analysis(self, host, port, device_list):
        """Starts live Wi-Fi message monitoring (ClientAnalysis) for the devices under test.
        If no device can be resolved, it logs a warning and skips the analysis instead of
        stopping the test.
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
            self.wifi_analysis = lf_wifi_msgs.ClientAnalysis(host=host, port=port, device_list=resource_ids,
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

    def add_wifi_analysis_to_report(self, report, port_to_name=None):
        """Adds the "Client Connectivity Event Summary" bar graph and the Wi-Fi connectivity
        analysis table to the report. Does nothing if there are no Wi-Fi analysis stats.
        """
        wifi_analysis_log = getattr(self, 'wifi_analysis_log', None)
        if wifi_analysis_log and os.path.exists(wifi_analysis_log):
            try:
                shutil.copy(wifi_analysis_log, os.path.join(report.path_date_time, "wifi_analysis_messages.json"))
            except OSError as error:
                logger.warning("Wifi analysis messages could not be copied to the report folder: %s", error)
        if not getattr(self, 'wifi_analysis_stats', None):
            return
        try:
            devices, connect_attempt, disconnected, scanning, association_rejection, connected, remarks, cx_time = \
                lf_wifi_msgs.ClientAnalysis.stats_to_lists(self.wifi_analysis_stats)
            port_to_name = port_to_name or {}
            devices = [port_to_name.get(device, device) for device in devices]

            categories = ["Disconnected", "Scans", "Association Attempts", "Association Rejected", "Connected"]
            totals = [sum(disconnected), sum(scanning), sum(connect_attempt), sum(association_rejection), sum(connected)]
            # Colors per connection event
            colors = ['#e74c3c', '#f1c40f', '#e67e22', '#95a5a6', '#27ae60']

            report.set_obj_html(
                _obj_title="Client Connectivity Event Summary",
                _obj="This graph summarizes connection-related events observed during the multicast test. "
                     "These metrics provide insight into client stability and wireless connectivity performance.")
            report.build_objective()
            # One series per event for the legend
            data_set = [[value if index == series_index else 0 for index, value in enumerate(totals)]
                        for series_index in range(len(categories))]
            graph = lf_graph_v2.lf_bar_graph(_data_set=data_set,
                                             _xaxis_name="",
                                             _yaxis_name="Count",
                                             _xaxis_categories=categories,
                                             _graph_image_name="multicast_wifi_connectivity_status",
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

    @staticmethod
    def _parse_mbps(value):
        """Return the numeric Mbps value, or zero if invalid."""
        try:
            return float(value)
        except (TypeError, ValueError):
            return 0.0

    @staticmethod
    def _throughput_ratio_to_score(achieved_mbps, offered_mbps):
        """Score out of 100: how much of the offered/intended load was achieved."""
        if offered_mbps <= 0:
            return 100.0 if achieved_mbps > 0 else 0.0
        return max(0.0, min(100.0, round(achieved_mbps / offered_mbps * 100, 2)))

    @classmethod
    def _classify_score_rating(cls, score):
        """Turns a 0-100 score into a (label, color) rating using SCORE_RATING_BANDS."""
        for threshold, label, color in cls.SCORE_RATING_BANDS:
            if score >= threshold:
                return label, color
        return cls.SCORE_RATING_BANDS[-1][1], cls.SCORE_RATING_BANDS[-1][2]

    def build_multicast_client_scores(self, intended_dl_list, achieved_dl_list):
        """Per-client DL score and rating (no upload side for multicast traffic)."""
        dl_scores = [self._throughput_ratio_to_score(achieved, intended)
                     for achieved, intended in zip(achieved_dl_list, intended_dl_list)]
        ratings, rating_colors = [], []
        for score in dl_scores:
            label, color = self._classify_score_rating(score)
            ratings.append(label)
            rating_colors.append(color)
        return dl_scores, ratings, rating_colors

    def get_verdict_summary(self, client_rows):
        """The overall result of the multicast test as {'rating', 'score'} (score: the overall load achievement),
        for a report that sums up several tests (lf_mixed_traffic.py). client_rows: the rows of the report."""
        dl_scores, _, _ = self.build_multicast_client_scores([row['intended_dl_mbps'] for row in client_rows],
                                                             [row['achieved_dl_mbps'] for row in client_rows])
        average_dl_score = round(sum(dl_scores) / len(dl_scores), 2) if dl_scores else 0.0
        rating, _ = self._classify_score_rating(average_dl_score)
        return {'rating': rating, 'score': "{}%".format(average_dl_score)}

    def _mc_endp_port(self, endp_name, eid):
        """Device port ('1.65.wlan0') of a multicast endpoint: from the map filled while monitoring,
        else resource from its eid and port from its name (MLT-mrx-<tos>-<port>-<n>), as
        l3_endp_port_data() does."""
        port_eid = self.mc_endp_port_map.get(endp_name, {}).get('port')
        if port_eid or not eid:
            return port_eid
        try:
            shelf, resource = self.name_to_eid(eid)[:2]
            return "{}.{}.{}".format(shelf, resource, endp_name.split('-')[3])
        except (ValueError, IndexError):
            return None

    def _multicast_samples(self, port_eid, tos):
        """Averages of the samples collected during the run for a device's endpoint(s) of one
        traffic class, plus its last seen drop %.
        Returns (endpoint names, avg rx bps or None, avg RSSI or None, last drop % or None)."""
        endp_names = [name for name, info in self.mc_endp_port_map.items()
                      if info['port'] == port_eid and info['tos'] == tos]
        dl_samples = [value for name in endp_names for value in self.client_dl_rates_A.get(name, [])]
        rssi_samples = [value for name in endp_names for value in self.client_rssi_A.get(name, [])]
        drops = [self.client_drop_A[name] for name in endp_names if name in self.client_drop_A]
        avg_dl_bps = sum(dl_samples) / len(dl_samples) if dl_samples else None
        avg_rssi = round(sum(rssi_samples) / len(rssi_samples), 2) if rssi_samples else None
        last_drop = drops[-1] if drops else None
        return endp_names, avg_dl_bps, avg_rssi, last_drop

    def _multicast_os_display_name(self, hw_version, kernel=''):
        """OS name shown in the multicast report ('Windows', 'Mac', 'Linux', 'iOS', 'Android'),
        from get_os_type(). 'Unknown' when the resource's hw version is not available."""
        if str(hw_version or '') in ('', 'NA'):
            return 'Unknown'
        os_type = self.get_os_type(hw_version, kernel)
        os_display_names = {'Win': 'Windows', 'Apple': 'Mac'}
        return os_display_names.get(os_type, os_type)

    def _multicast_device_info(self, port_eid):
        """Device name, type, MAC, channel and current signal for a port such as '1.65.wlan0',
        from the port and resource data evaluate_qos() already fetched. Does not depend on the
        port's endpoints."""
        eid = self.name_to_eid(port_eid)
        resource_key = "{}.{}".format(eid[0], eid[1])
        device_name, device_type = port_eid, 'Unknown'
        for resource in (getattr(self, 'resource_data', None) or {}).get('resources', []):
            key = list(resource.keys())[0]
            if key == resource_key:
                resource_info = resource[key]
                # User name when set (Android), like the throughput and ping reports; otherwise the hostname
                device_name = resource_info.get('user') or resource_info.get('hostname') or port_eid
                device_type = self._multicast_os_display_name(resource_info.get('hw version'),
                                                              resource_info.get('kernel'))
                break
        # Virtual stations share the LANforge's resource and hostname, so show each one by its port
        if port_eid in getattr(self, 'virtual_station_names', set()):
            device_name, device_type = port_eid, 'Virtual Station'
        port_entry = getattr(self, 'port_data_by_eid', {}).get(port_eid, {})
        mac = port_entry.get('mac', 'NA')
        signal, channel = self.normalize_signal_channel(port_entry)
        return device_name, device_type, mac, channel, signal

    def _multicast_missing_client_row(self, port_eid, tos):
        """Report row for a device whose endpoint for this traffic class is gone at report time,
        filled from the samples collected during the run, or zeros. RSSI falls back to the port's
        current signal when no samples exist (device may still be connected)."""
        device_name, device_type, mac, channel, signal = self._multicast_device_info(port_eid)
        endp_names, avg_dl_bps, avg_rssi, last_drop = self._multicast_samples(port_eid, tos)
        if avg_rssi is None:
            try:
                avg_rssi = round(abs(float(signal)), 2)
            except (TypeError, ValueError):
                avg_rssi = None
        return {
            'endpoint': endp_names[0] if endp_names else port_eid,
            'port_name': port_eid,
            'tos': tos,
            'device_type': device_type,
            'device_name': device_name,
            'mac': mac,
            'channel': channel,
            'rssi': avg_rssi,
            'intended_dl_mbps': self._parse_mbps(self._bps_to_mbps(self.cx_profile.side_b_min_bps)),
            'achieved_dl_mbps': self._parse_mbps(self._bps_to_mbps(avg_dl_bps)) if avg_dl_bps is not None else 0.0,
            'drop_percent': last_drop if last_drop is not None else 'NA',
        }

    @staticmethod
    def _unique_multicast_clients(client_rows):
        """Return one client per port EID, regardless of its traffic classes."""
        clients = {}
        for row in client_rows:
            clients.setdefault(row['port_name'], row)
        return list(clients.values())

    def build_multicast_test_verdict(self, report, intended_dl_list, achieved_dl_list, device_count, average_dl_score, title="Overall Test Verdict"):
        """Adds the "Overall Test Verdict" card (DL-only). title is changed for the per-position robot sections."""
        intended_dl = sum(intended_dl_list)
        achieved_dl = sum(achieved_dl_list)
        rating, rating_color = self._classify_score_rating(average_dl_score)
        rating_html = "<span style='color:{}; font-weight:800;'>{}</span>".format(rating_color, rating)
        report.build_info_card(
            title=title,
            items=[
                {"label": "Total Devices Tested", "value": device_count},
                {"label": "Intended Load (DL)", "value": "{} Mbps".format(round(intended_dl, 2))},
                {"label": "Achieved Load (DL)", "value": "{} Mbps".format(round(achieved_dl, 2))},
                {"label": "Overall Load Achievement", "value": "{}%".format(average_dl_score)},
                {"label": "Overall Rating", "value": rating_html},
            ])
        # Name the per-client intended load when every client has the same one (e.g. "its 10 Mbps intended load")
        per_client_loads = {round(load, 2) for load in intended_dl_list}
        load_text = "its {:g} Mbps intended load".format(per_client_loads.pop()) if len(per_client_loads) == 1 \
            else "its intended load"
        report.set_custom_html(
            "<p style='font-size:12px; color:#5f6f82;'>Note: Overall Load Achievement is the average of "
            "each client's attained throughput as a percentage of {}.</p>".format(load_text))
        report.build_custom()

    def build_multicast_test_summary(self, client_rows, unique_clients, dl_scores, average_dl_score):
        """Builds a plain-English test summary as a list of strings, in the same style as the
        reference multicast report: client platforms, how many hit the load target, the
        attained-throughput range, packet loss, and an overall verdict."""
        summary = []
        if not client_rows:
            return summary
        num_clients = len(unique_clients)
        num_streams = len(client_rows)

        # 1. Which platforms were under test. Virtual stations are not a platform, so they are counted on their own.
        virtual_count = sum(1 for row in unique_clients if row['device_type'] == 'Virtual Station')
        real_count = num_clients - virtual_count
        platforms = []
        for row in unique_clients:
            if row['device_type'] != 'Virtual Station' and row['device_type'] not in platforms:
                platforms.append(row['device_type'])
        if not platforms:
            platform_text = ""
        elif len(platforms) == 1:
            platform_text = platforms[0]
        elif len(platforms) == 2:
            platform_text = " and ".join(platforms)
        else:
            platform_text = ", ".join(platforms[:-1]) + ", and " + platforms[-1]
        virtual_text = "{n} virtual station{s}".format(n=virtual_count, s="" if virtual_count == 1 else "s")
        if real_count and virtual_count:
            summary.append("The test was conducted with {n} real client{s} across {platforms} platform{ps} "
                           "and {virtual}.".format(n=real_count, s="" if real_count == 1 else "s",
                                                   platforms=platform_text, ps="" if len(platforms) == 1 else "s",
                                                   virtual=virtual_text))
        elif virtual_count:
            summary.append("The test was conducted with {virtual}.".format(virtual=virtual_text))
        else:
            summary.append("The test was conducted with {n} Wi-Fi client{s} across {platforms} "
                           "platform{ps}.".format(n=num_clients, s="" if num_clients == 1 else "s",
                                                  platforms=platform_text, ps="" if len(platforms) == 1 else "s"))

        # 2. Evaluate each stream separately so a weak traffic class stays visible.
        on_target = sum(1 for score in dl_scores if score > 95)
        below_target = num_streams - on_target
        if below_target:
            summary.append("{on} client stream{os} achieved more than 95% of the intended multicast load, while {below} "
                           "client stream{bs} recorded significantly reduced throughput.".format(
                               on=on_target, os="" if on_target == 1 else "s",
                               below=below_target, bs="" if below_target == 1 else "s"))
        else:
            summary.append("All {n} client stream{s} achieved more than 95% of the intended multicast "
                           "load.".format(n=num_streams, s="" if num_streams == 1 else "s"))

        # 3. Spread of attained throughput across client streams / traffic classes.
        achieved_values = [row['achieved_dl_mbps'] for row in client_rows]
        low, high = min(achieved_values), max(achieved_values)
        avg = sum(achieved_values) / num_streams
        if avg and (high - low) > avg * 0.5:
            summary.append("Multicast performance varied significantly across client streams, with attained throughput "
                           "ranging from {low} Mbps to {high} Mbps per stream.".format(
                               low=low, high=high))
        else:
            summary.append("Multicast performance was consistent across client streams, with attained throughput "
                           "ranging from {low} Mbps to {high} Mbps per stream.".format(
                               low=low, high=high))

        # 4. Connectivity / packet loss, from the background ping.
        background_ping = getattr(self, 'background_ping', None)
        if background_ping and background_ping.bg_stats:
            loss_values = [row['loss_percent'] for row in background_ping.bg_stats.values() if row['sent']]
            if loss_values:
                threshold = 2
                clients_over = sum(1 for value in loss_values if value >= threshold)
                if not clients_over:
                    summary.append("Most clients maintained stable wireless connectivity during the test, with "
                                   "packet loss below {t}% for all clients.".format(t=threshold))
                else:
                    summary.append("{n} of {total} clients experienced packet loss of {t}% or higher during the "
                                   "test.".format(n=clients_over, total=len(loss_values), t=threshold))

        # 5. Overall verdict, using the same stream average as the Overall Test Verdict card.
        rating, _ = self._classify_score_rating(average_dl_score)
        summary.append("Overall, the AP demonstrated {rating} multicast performance.".format(rating=rating.lower()))

        return summary

    def add_multicast_test_summary_to_report(self, report, client_rows, unique_clients, dl_scores, average_dl_score):
        """Adds the Test Summary card to the report, as a bulleted list."""
        summary = self.build_multicast_test_summary(client_rows, unique_clients, dl_scores, average_dl_score)
        if not summary:
            return
        try:
            items = "".join("<li style='font-size:14px;'>{}</li>".format(point) for point in summary)
            report.set_custom_html(
                "<div class='info-card'><div class='info-card-header'>Key Findings</div>"
                "<ul style='margin:0; padding-left:20px;'>{}</ul></div>".format(items))
            report.build_custom()
        except Exception as e:
            logger.warning("Multicast test summary could not be added to the report: %s", e)

    def _multicast_client_rows(self):
        """Build per-client report rows with throughput, averaged RSSI, and device details.

        Every device the test started with gets a row for each traffic class under test. A device
        whose endpoint is gone at report time is filled from the samples collected during the run
        (or zeros).
        """
        rows = []
        tos_list = ['BK', 'BE', 'VI', 'VO']
        for tos in tos_list:
            if (self.real or self.dowebgui) and tos not in self.tos:
                continue
            tos_data = self.client_dict_A.get(tos, {})
            client_names = tos_data.get('clients_A') or []

            macs = tos_data.get('mac_A', [])
            channels = tos_data.get('channel_A', [])
            port_names = tos_data.get('port_A', [])
            offered_download_rates = tos_data.get('offered_download_rate_A', [])
            achieved_download_rates = tos_data.get('dl_A', [])
            drop_percents = tos_data.get('download_rx_drop_percent_A', [])

            for client_index, client_name in enumerate(client_names):
                port_eid = port_names[client_index] if client_index < len(port_names) else client_name
                device_name, device_type = self._multicast_device_info(port_eid)[:2]

                # Current signal straight from the port manager data (keyed by port, not endpoint)
                raw_signal = getattr(self, 'port_data_by_eid', {}).get(port_eid, {}).get('signal', 'NA')
                raw_channel = channels[client_index] if client_index < len(channels) else 'NA'
                signal_val, channel_val = self.normalize_signal_channel({'signal': raw_signal, 'channel': raw_channel})
                # CLI multi-TOS runs sample only the first TOS; others use the current signal.
                rssi = self._average_client_value(self.client_rssi_A, client_name, signal_val)
                try:
                    # Store RSSI magnitude; reports add the minus sign.
                    rssi = round(abs(float(rssi)), 2)
                except (TypeError, ValueError):
                    rssi = None

                rows.append({
                    'endpoint': client_name,
                    'port_name': port_eid,
                    'tos': tos,
                    'device_type': device_type,
                    'device_name': device_name,
                    'mac': macs[client_index] if client_index < len(macs) else 'NA',
                    'channel': channel_val,
                    'rssi': rssi,
                    'intended_dl_mbps': self._parse_mbps(self._bps_to_mbps(offered_download_rates[client_index]))
                    if client_index < len(offered_download_rates) else 0.0,
                    'achieved_dl_mbps': self._parse_mbps(self._bps_to_mbps(achieved_download_rates[client_index]))
                    if client_index < len(achieved_download_rates) else 0.0,
                    'drop_percent': drop_percents[client_index] if client_index < len(drop_percents) else 0.0,
                })

            # Devices the test started with that have no endpoint for this traffic class at report time
            if tos in self.tos:
                reported_ports = {row['port_name'] for row in rows if row['tos'] == tos}
                rows.extend(self._multicast_missing_client_row(port_eid, tos)
                            for port_eid in self.station_names_list
                            if port_eid not in reported_ports)
        return rows

    def _prepare_multicast_report(self, title):
        """Add the banner and test overview to the configured modern multicast report."""
        report = self.report
        report.set_title(title)
        report.build_banner()
        # Describe the clients this run used: real devices, virtual stations, or both
        has_virtual = any(port in self.virtual_station_names for port in self.station_names_list)
        has_real = any(port not in self.virtual_station_names for port in self.station_names_list)
        if has_virtual and has_real:
            clients_text = ("a mix of real clients (Android, Linux, Windows, iOS) and virtual stations "
                            "created on LANforge radios")
        elif has_virtual:
            clients_text = "multiple virtual stations created on LANforge radios"
        else:
            clients_text = "multiple real clients like Android, Linux, Windows, and iOS"
        report.set_obj_html(
            _obj_title="Test Overview",
            _obj="The Candela multicast test is designed to measure an Access Point's ability to deliver "
                 "Layer-3 multicast traffic to {} at the same time. ".format(clients_text) +
                 "A single multicast stream is sourced from the upstream port and "
                 "delivered to every connected client, and the test measures the per-client and overall "
                 "multicast throughput achieved against the intended load. The expected behavior is for "
                 "the AP to deliver the full multicast stream to every client regardless of client type or "
                 "band. An AP that handles multicast well will show consistent throughput across all "
                 "clients with minimal packet loss.")
        report.build_objective()
        return report

    def _add_multicast_results_section(self, report, client_rows, unique_clients, verdict_title="Overall Test Verdict", suffix=""):
        """Add the verdict, key findings, throughput and RSSI graphs, and client results table.

        Used once for normal and band-steering reports, and once per coordinate/angle
        for robot reports. The suffix gives each position's graphs unique names.
        """
        device_names = ["{} ({})".format(row['device_name'], row['device_type']) for row in unique_clients]
        intended_dl_list = [row['intended_dl_mbps'] for row in client_rows]
        achieved_dl_list = [row['achieved_dl_mbps'] for row in client_rows]

        dl_scores, ratings, _ = self.build_multicast_client_scores(intended_dl_list, achieved_dl_list)
        average_dl_score = round(sum(dl_scores) / len(dl_scores), 2) if dl_scores else 0.0

        # Test Verdict
        self.build_multicast_test_verdict(report, intended_dl_list, achieved_dl_list,
                                          device_count=len(unique_clients), average_dl_score=average_dl_score,
                                          title=verdict_title)

        # Key Findings
        self.add_multicast_test_summary_to_report(report, client_rows, unique_clients, dl_scores, average_dl_score)

        if not client_rows:
            report.set_custom_html("<p><i>No multicast client data was available to report.</i></p>")
            report.build_custom()
            return

        # Keep the class suffix visible even when a device name is shortened.
        stream_labels = ["{} [{}]".format(row['device_name'][:17], row['tos']) for row in client_rows]
        devices_trimmed = [name[:17] if len(name) > 17 else name for name in device_names]
        x_fig_size = 15
        y_fig_size = len(client_rows) * .5 + 4

        # Per Client Average Throughput
        report.set_obj_html(
            _obj_title="Per Client Average Throughput",
            _obj="The graph below illustrates the intended load and the observed average download "
                 "throughput achieved by each Wi-Fi client and traffic class during the test. The X-axis represents the "
                 "average throughput attained, while the Y-axis lists the individual wireless client "
                 "identifiers.")
        report.build_objective()
        graph = lf_graph_v2.lf_bar_graph_horizontal(_data_set=[intended_dl_list, achieved_dl_list],
                                                    _xaxis_name="Avg Throughput(Mbps)",
                                                    _yaxis_name="Devices",
                                                    _graph_image_name="multicast_per_client_throughput" + suffix,
                                                    _label=['Intended Load (DL)', 'Attained Throughput (DL)'],
                                                    _yaxis_categories=stream_labels,
                                                    _legend_loc="best",
                                                    _legend_box=(1.0, 1.0),
                                                    _show_bar_value=True,
                                                    _figsize=(x_fig_size, y_fig_size))
        graph_png = graph.build_bar_graph_horizontal()
        report.set_graph_image(graph_png)
        report.move_graph_image()
        report.build_graph()

        # RSSI Of The Clients Connected
        report.set_obj_html(
            _obj_title="RSSI Of The Clients Connected",
            _obj="The graph below shows the signal strength (RSSI) reported by each connected Wi-Fi "
                 "client during the test. The X-axis represents the signal level in -dBm (lower values "
                 "indicate a stronger signal), while the Y-axis lists the individual client identifiers.")
        report.build_objective()
        rssi_for_graph = [row['rssi'] for row in unique_clients]
        rssi_labels = list(devices_trimmed)
        if any(value is not None for value in rssi_for_graph):
            graph = lf_graph_v2.lf_bar_graph_horizontal(_data_set=[rssi_for_graph],
                                                        _xaxis_name="Signal(-dBm)",
                                                        _yaxis_name="Devices",
                                                        _graph_image_name="multicast_signal_strength" + suffix,
                                                        _label=['RSSI'],
                                                        _yaxis_categories=rssi_labels,
                                                        _legend_loc="best",
                                                        _legend_box=(1.0, 1.0),
                                                        _show_bar_value=True,
                                                        _figsize=(x_fig_size, len(unique_clients) * .5 + 4))
            graph_png = graph.build_bar_graph_horizontal()
            report.set_graph_image(graph_png)
            report.move_graph_image()
            report.build_graph()
        else:
            report.set_custom_html("<p>RSSI data unavailable for this position.</p>")
            report.build_custom()

        # Overall Tabular Results for all Wi-Fi Clients
        report.set_obj_html(
            _obj_title="Overall Tabular Results for all Wi-Fi Clients", _obj="")
        report.build_objective()
        table_data = {
            "Device Type": [row['device_type'] for row in client_rows],
            "Device Name": [row['device_name'] for row in client_rows],
            "Traffic Class": [row['tos'] for row in client_rows],
            "MAC": [row['mac'] for row in client_rows],
            "Channel": [row['channel'] for row in client_rows],
            "RSSI": ["N/A" if row['rssi'] is None else '-' + str(row['rssi']) for row in client_rows],
            "Intended Load DL (Mbps)": [str(rate) for rate in intended_dl_list],
            "Attained Throughput DL (Mbps)": [str(rate) for rate in achieved_dl_list],
            "Drop % (DL)": [row['drop_percent'] for row in client_rows],
            "DL Score": dl_scores,
            "Rating": ratings,
        }
        dataframe = pd.DataFrame(table_data)
        report.set_table_dataframe(dataframe)
        report.rating_build_table("Rating", {label: color for _, label, color in self.SCORE_RATING_BANDS})

    def _finish_multicast_report(self, report, client_rows, unique_clients):
        """Add Wi-Fi analysis, background ping results, test configuration, and
        the device summary, then write the multicast HTML and PDF reports.
        """
        intended_dl_list = [row['intended_dl_mbps'] for row in client_rows]

        # Client Connectivity Event Summary
        self.add_wifi_analysis_to_report(report, port_to_name={row['port_name']: row['device_name'] for row in client_rows})

        # Connectivity-vs-time graph + ping stats table
        if self.background_ping:
            self.background_ping.add_background_ping_to_report(report)

        # Test Configuration
        report_test_duration = self.actual_test_duration_display if self.need_endps_stopped else self.test_duration
        configuration_items = [
            {"label": "Upstream", "value": self.upstream_port},
            {"label": "Type of Service", "value": ", ".join(self.tos)},
            {"label": "Download Rate (Mbps)", "value": "{} Mbps".format(intended_dl_list[0])
             if intended_dl_list else "NA"},
        ]
        # A continuous robot run (band steering or measurement mode 'continuous') ends on its cycles, so it has no fixed test duration
        if not self.is_continuous_run:
            configuration_items.append({"label": "Test Duration", "value": report_test_duration})
        configuration_items += [
            {"label": "Polling Interval", "value": self.polling_interval},
            {"label": "Total No. of Devices", "value": self.station_count},
        ]
        if self.robo_test:
            configuration_items.append({"label": "Robot IP", "value": self.robo_ip})
            configuration_items.append({"label": "Coordinates", "value": ", ".join(self.coordinate_list)})
            if not self.do_bandsteering:
                configuration_items.append({"label": "Measurement Mode",
                                            "value": "Continuous" if self.is_continuous_run else "Per point"})
            if self.is_continuous_run:
                configuration_items.append({"label": "Total Cycles", "value": self.cycles})
                if self.do_bandsteering and self.bssids:
                    configuration_items.append({"label": "BSSIDs", "value": ", ".join(self.bssids)})
            elif self.rotation_list:
                configuration_items.append({"label": "Rotations", "value": ", ".join(self.rotation_list)})
        for label, value in [
                ("SSID", getattr(self.args, "ssid", None)),
                ("DUT Name", self.dut_model_num),
                ("DUT Hardware Version", self.dut_hw_version),
                ("DUT Software Version", self.dut_sw_version),
                ("DUT Serial Number", self.dut_serial_num)]:
            if value is not None and str(value).strip() not in ("", "Not Set"):
                configuration_items.append({"label": label, "value": value})
        report.build_info_card(title="Test Configuration", items=configuration_items)
        report.build_device_summary_card(
            [{"name": row['device_name'], "platform": row['device_type']} for row in unique_clients])

        report.build_footer()
        html_file = report.write_html()
        if html_file:
            try:
                shutil.copy(html_file, os.path.join(report.path_date_time, "readme.html"))
            except OSError as error:
                logger.warning("readme.html could not be written to the report folder: %s", error)
        # lf_check.py looks for this line to find the report folder
        logger.info("Report Location:::%s", report.path_date_time)
        report.write_pdf(_orientation="Landscape")
        logger.info("Multicast report generated at: %s", report.path_date_time)

    def generate_multicast_report(self, iot_summary=None):
        """Generate the modern multicast HTML and PDF report for normal and band-steering runs.

        Collect endpoint results and add throughput, RSSI, scores, and client tables.
        Band-steering runs also include BSSID change graphs and tables.
        Robot coordinate/angle runs use generate_multicast_report_robo().
        """
        self.evaluate_qos()
        if self.dowebgui or self.real:
            self.filter_mlt_data()

        title = "LANforge Interop<br>Multicast Test" + ("<br>with Band Steering" if self.robo_test and self.do_bandsteering else "")
        report = self._prepare_multicast_report(title)
        client_rows = self._multicast_client_rows()
        unique_clients = self._unique_multicast_clients(client_rows)
        # kept for lf_mixed_traffic.py, which adds the results to its own report after the test
        self.report_client_rows, self.report_unique_clients = client_rows, unique_clients

        # Heatmaps from the WebGUI (Testhouse scenario run)
        if self.dowebgui and self.get_live_view:
            self.add_live_view_images_to_report(report)

        self._add_multicast_results_section(report, client_rows, unique_clients)

        # Band steering (BSSID changes while the robot moves)
        if self.robo_test and self.do_bandsteering:
            self.get_bandsteering_stats(report)

        # IoT results (--iot_test), like the old report
        if iot_summary:
            self.build_iot_report_section(report, iot_summary)

        self._finish_multicast_report(report, client_rows, unique_clients)

    def _robot_position_rows(self, result, client_rows):
        """Build client rows for one robot coordinate and angle.

        Use the client rows for device details and intended load.
        Read achieved throughput, packet loss, and RSSI from the position's results.
        """
        # client_rows has every device the test started with, so match each station by device + TOS,
        # like the normal multicast report
        template_by_port_tos = {(row['port_name'], row['tos']): row for row in client_rows}
        upstream_rate = self._parse_mbps(result.get("upstream", {}).get("tx_rate_mbps", 0.0))
        rows = []
        for station in result.get("stations", []):
            endpoint = station.get("station")
            template = template_by_port_tos.get((station.get("port"), station.get("tos")))
            row = dict(template or {
                'endpoint': endpoint, 'port_name': endpoint, 'tos': 'NA', 'device_type': 'Unknown',
                'device_name': endpoint, 'mac': 'NA', 'channel': 'NA', 'rssi': None,
                'intended_dl_mbps': upstream_rate})
            row['achieved_dl_mbps'] = self._parse_mbps(station.get("rx_rate_mbps", 0.0))
            row['drop_percent'] = station.get("drop_percent", 0.0)
            # Never inherit another position's RSSI from the template.
            row['rssi'] = station.get("rssi")
            rows.append(row)
        return rows

    def generate_multicast_report_robo(self, iot_summary=None):
        """Generate the modern multicast HTML and PDF report for robot coordinate/angle runs.

        Include available WebGUI heatmaps and separate results for each coordinate
        and angle: verdict, key findings, throughput and RSSI graphs, and client tables.
        Finish with shared Wi-Fi analysis, background ping results, test configuration,
        and the device summary.
        """
        self.evaluate_qos()
        if self.dowebgui or self.real:
            self.filter_mlt_data()

        report = self._prepare_multicast_report("LANforge Interop<br>Multicast Test with Robot")
        client_rows = self._multicast_client_rows()
        unique_clients = self._unique_multicast_clients(client_rows)

        # Heatmaps from the WebGUI
        if self.dowebgui:
            self.add_live_view_images_to_report(report)

        robot_results = getattr(self, "multicast_robot_results", None) or {}
        if not robot_results:
            report.set_custom_html("<p><i>No robot test results found.</i></p>")
            report.build_custom()
        for result in robot_results.values():
            coordinate = result.get("coordinate", "NA")
            rotation = result.get("rotation")
            if rotation is not None:
                position_title = "Coordinate {} : Rotation {}".format(coordinate, rotation)
                suffix = "_coord_{}_rot_{}".format(coordinate, rotation)
            else:
                position_title = "Coordinate {}".format(coordinate)
                suffix = "_coord_{}".format(coordinate)
            report.set_custom_html('<div style="page-break-before: always;"></div>')
            report.build_custom()
            report.set_obj_html(_obj_title="Multicast Test Results - Robot Position: {}".format(position_title), _obj="")
            report.build_objective()
            position_rows = self._robot_position_rows(result, client_rows)
            position_clients = self._unique_multicast_clients(position_rows)
            self._add_multicast_results_section(report, position_rows, position_clients,
                                                verdict_title="Test Verdict - {}".format(position_title), suffix=suffix)

        # IoT results (--iot_test), like the old report
        if iot_summary:
            self.build_iot_report_section(report, iot_summary)

        self._finish_multicast_report(report, client_rows, unique_clients)

    def generate_report(self, config_devices=None, group_device_map=None, iot_summary=None):
        if iot_summary:
            self.report.set_obj_html(
                "Objective",
                "The Candela Multicast Test Including IoT Devices is designed to evaluate an Access "
                "Point’s efficiency, reliability, and scalability in handling multicast communication "
                "across both Real clients (Android, Windows, Linux, iOS) and IoT devices (controlled "
                "via Home Assistant). "
                "For Real clients, the test simulates multicast traffic and measures key metrics such "
                "as performance, latency, and packet delivery to assess how well the AP sustains "
                "multicast communication under real-world conditions. "
                "For IoT clients, the test concurrently executes device-specific actions (e.g., camera "
                "streaming, switch toggling, lock/unlock) while multicast traffic is active, monitoring "
                "success rate, latency, and failure rate. The goal is to validate that the AP can "
                "reliably manage multicast traffic for Real clients while ensuring consistent "
                "responsiveness and control of IoT devices."
            )
        else:
            self.report.set_obj_html(
                "Objective",
                "The Layer 3 Traffic Generation Test is designed to test the performance of the "
                "Access Point by running layer 3 Cross-Connect Traffic. Layer-3 Cross-Connects represent a stream "
                "of data flowing through the system under test. A Cross-Connect (CX) is composed of two Endpoints, "
                "each of which is associated with a particular Port (physical or virtual interface)."
            )

        self.report.build_objective()
        test_setup_info = {
            "DUT Name": self.dut_model_num,
            "DUT Hardware Version": self.dut_hw_version,
            "DUT Software Version": self.dut_sw_version,
            "DUT Serial Number": self.dut_serial_num,
        }

        self.report.set_table_title("Device Under Test Information")
        self.report.build_table_title()
        if iot_summary:
            test_setup_info = with_iot_params_in_table(test_setup_info, iot_summary)
        self.report.test_setup_table(value="Device Under Test",
                                     test_setup_data=test_setup_info)
        # For real devices when groups specified for configuration
        if self.real and self.group_name:
            group_names = ', '.join(config_devices.keys())
            profile_names = ', '.join(config_devices.values())
            configmap = "Groups:" + group_names + " -> Profiles:" + profile_names
            report_test_duration = self.actual_test_duration_display if self.need_endps_stopped else self.test_duration
            test_input_info = {
                "LANforge ip": self.lfmgr,
                "LANforge port": self.lfmgr_port,
                "Upstream": self.upstream_port,
                "Test Duration": report_test_duration,
                "Test Configuration": configmap,
                "Polling Interval": self.polling_interval,
                "Total No. of Devices": self.station_count,
            }
        else:
            report_test_duration = self.actual_test_duration_display if self.need_endps_stopped else self.test_duration
            test_input_info = {
                "LANforge ip": self.lfmgr,
                "LANforge port": self.lfmgr_port,
                "Upstream": self.upstream_port,
                "Test Duration": report_test_duration,
                "Polling Interval": self.polling_interval,
                "Total No. of Devices": self.station_count,
            }

        self.report.set_table_title("Test Configuration")
        self.report.build_table_title()
        self.report.test_setup_table(value="Test Configuration",
                                     test_setup_data=test_input_info)

        self.report.set_table_title("Radio Configuration")
        self.report.build_table_title()

        wifi_mode_dict = {
            0: 'AUTO',  # 802.11g
            1: '802.11a',  # 802.11a
            2: '802.11b',  # 802.11b
            3: '802.11g',  # 802.11g
            4: '802.11abg',  # 802.11abg
            5: '802.11abgn',  # 802.11abgn
            6: '802.11bgn',  # 802.11bgn
            7: '802.11bg',  # 802.11bg
            8: '802.11abgnAC',  # 802.11abgn-AC
            9: '802.11anAC',  # 802.11an-AC
            10: '802.11an',  # 802.11an
            11: '802.11bgnAC',  # 802.11bgn-AC
            12: '802.11abgnAX',  # 802.11abgn-A+
            #     a/b/g/n/AC/AX (dual-band AX) support
            13: '802.11bgnAX',  # 802.11bgn-AX
            14: '802.11anAX',  # 802.11an-AX
            15: '802.11aAX',  # 802.11a-AX (6E disables /n and /ac)
            16: '802.11abgnEHT',  # 802.11abgn-EHT  a/b/g/n/AC/AX/EHT (dual-band AX) support
            17: '802.11bgnEHT',  # 802.11bgn-EHT
            18: '802.11anEHT',  # 802.11an-ETH
            19: '802.11aBE',  # 802.11a-EHT (6E disables /n and /ac)
        }

        for (
                radio_,
                ssid_,
                _ssid_password_,  # do not print password
                ssid_security_,
                mode_,
                wifi_enable_flags_list_,
                _reset_port_enable_,
                _reset_port_time_min_,
                _reset_port_time_max_) in zip(
                self.radio_name_list,
                self.ssid_list,
                self.ssid_password_list,
                self.ssid_security_list,
                self.wifi_mode_list,
                self.enable_flags_list,
                self.reset_port_enable_list,
                self.reset_port_time_min_list,
                self.reset_port_time_max_list):

            mode_value = wifi_mode_dict[int(mode_)]

            radio_info = {
                "SSID": ssid_,
                "Security": ssid_security_,
                "Wifi mode set": mode_value,
                'Wifi Enable Flags': wifi_enable_flags_list_
            }
            self.report.test_setup_table(value=radio_, test_setup_data=radio_info)

        # TODO move the graphing to the class so it may be called as a service

        # Graph TOS data
        # Once the data is stopped can collect the data for the cx's both multi cast and uni cast
        # if the traffic is still running will gather the running traffic
        self.evaluate_qos()

        if self.dowebgui or self.real:
            self.filter_mlt_data()
            # currently reporting uses both client dict A and client dict B, but they consists same data.
            #  As of now for real devices added filter_mlt_data() filters the data considering MLT in cx and avoiding other cx's in l3 endps tab(QOS,THROUGHPUT) and get updated in self.client_dict_A.
            # so the same will be copied to self.client_dict_B for report purposes
            self.client_dict_B = copy.deepcopy(self.client_dict_A)

        # graph BK A
        # try to do as a loop
        tos_list = ['BK', 'BE', 'VI', 'VO']

        for tos in tos_list:
            # processing tos's which are included in test for real_clients ensuring no blocker for virtual
            if (self.real or self.dowebgui) and tos not in self.tos:
                continue
            if (self.client_dict_A[tos]["ul_A"] and self.client_dict_A[tos]["dl_A"]):
                dataset_list = [self._bps_values_to_mbps(self.client_dict_A[tos]["ul_A"]),
                                self._bps_values_to_mbps(self.client_dict_A[tos]["dl_A"])]
                # TODO possibly explain the wording for upload and download
                dataset_length = len(self.client_dict_A[tos]["ul_A"])
                x_fig_size = 20
                y_fig_size = len(self.client_dict_A[tos]["clients_A"]) * .4 + 5
                logger.debug("length of clients_A {clients} resource_alias_A {alias_A}".format(
                    clients=len(self.client_dict_A[tos]["clients_A"]), alias_A=len(self.client_dict_A[tos]["resource_alias_A"])))
                logger.debug("clients_A {clients}".format(clients=self.client_dict_A[tos]["clients_A"]))
                logger.debug("resource_alias_A {alias_A}".format(alias_A=self.client_dict_A[tos]["resource_alias_A"]))

                min_mbps_a = self._bps_to_mbps(self.client_dict_A["min_bps_a"])
                min_mbps_b = self._bps_to_mbps(self.client_dict_A["min_bps_b"])
                if min_mbps_a != 0:
                    self.report.set_obj_html(
                        _obj_title=f"Individual throughput measured  upload tcp or udp Mbps: {min_mbps_a},  download tcp, udp, or mcast  Mbps: {min_mbps_b} station for traffic {tos} (WiFi).",
                        _obj=f"The below graph represents individual throughput for {dataset_length} clients running {tos} "
                        f"(WiFi) traffic.  Y- axis shows “Client names“ and X-axis shows “"
                        f"Throughput in Mbps”.")
                else:
                    self.report.set_obj_html(
                        _obj_title=f"Individual throughput mcast download Mbps: {min_mbps_b} traffic {tos} (WiFi).",
                        _obj=f"The below graph represents individual throughput for {dataset_length} clients running {tos} "
                        f"(WiFi) traffic.  Y- axis shows “Client names“ and X-axis shows “"
                        f"Throughput in Mbps”.")

                self.report.build_objective()

                graph = lf_graph.lf_bar_graph_horizontal(_data_set=dataset_list,
                                                         _xaxis_name="Throughput in Mbps",
                                                         _yaxis_name="Client names",
                                                         # _yaxis_categories=self.client_dict_A[tos]["clients_A"],
                                                         _yaxis_categories=self.client_dict_A[tos]["resource_alias_A"],
                                                         _graph_image_name=f"{tos}_A",
                                                         _label=self.client_dict_A[tos]['labels'],
                                                         _color_name=self.client_dict_A[tos]['colors'],
                                                         _color_edge=['black'],
                                                         # traditional station side -A
                                                         _graph_title=f"Individual {tos} client side traffic measurement - side a (downstream)",
                                                         _title_size=10,
                                                         _figsize=(x_fig_size, y_fig_size),
                                                         _show_bar_value=True,
                                                         _enable_csv=True,
                                                         _text_font=8,
                                                         _legend_loc="best",
                                                         _legend_box=(1.0, 1.0)
                                                         )
                graph_png = graph.build_bar_graph_horizontal()
                self.report.set_graph_image(graph_png)
                self.report.move_graph_image()
                self.report.build_graph()
                self.report.set_csv_filename(graph_png)
                self.report.move_csv_file()
                # For real devices appending the required data for pass fail criteria
                if self.real:
                    up, down, off_up, off_down = [], [], [], []
                    for i in self.client_dict_A[tos]['ul_A']:
                        up.append(int(i) / 1000000)
                    for i in self.client_dict_A[tos]['dl_A']:
                        down.append(int(i) / 1000000)
                    for i in self.client_dict_A[tos]['offered_upload_rate_A']:
                        off_up.append(int(i) / 1000000)
                    for i in self.client_dict_A[tos]['offered_download_rate_A']:
                        off_down.append(int(i) / 1000000)
                    # if either 'expected_passfail_value' or 'device_csv_name' is provided for pass/fail evaluation
                    if self.expected_passfail_value or self.device_csv_name:
                        test_input_list, pass_fail_list = self.get_pass_fail_list(tos, up, down)

                if self.real:
                    # When groups and profiles specifed for configuration
                    if self.group_name:
                        for key, val in group_device_map.items():
                            # Generating Dataframe when Groups with their profiles and pass_fail case is specified
                            if self.expected_passfail_value or self.device_csv_name:
                                dataframe = self.generate_dataframe(
                                    val,
                                    self.client_dict_A[tos]['resource_alias_A'],
                                    self.client_dict_A[tos]['resource_eid_A'],
                                    self.client_dict_A[tos]['resource_host_A'],
                                    self.client_dict_A[tos]['resource_hw_ver_A'],
                                    self.client_dict_A[tos]["clients_A"],
                                    self.client_dict_A[tos]['port_A'],
                                    self.client_dict_A[tos]['mode_A'],
                                    self.client_dict_A[tos]['mac_A'],
                                    self.client_dict_A[tos]['ssid_A'],
                                    self.client_dict_A[tos]['channel_A'],
                                    self.client_dict_A[tos]['traffic_type_A'],
                                    self.client_dict_A[tos]['traffic_protocol_A'],
                                    off_up,
                                    off_down,
                                    up,
                                    down,
                                    test_input_list,
                                    self.client_dict_A[tos]['download_rx_drop_percent_A'],
                                    pass_fail_list)
                            # Generating Dataframe for groups when pass_fail case is not specified
                            else:
                                dataframe = self.generate_dataframe(
                                    val,
                                    self.client_dict_A[tos]['resource_alias_A'],
                                    self.client_dict_A[tos]['resource_eid_A'],
                                    self.client_dict_A[tos]['resource_host_A'],
                                    self.client_dict_A[tos]['resource_hw_ver_A'],
                                    self.client_dict_A[tos]["clients_A"],
                                    self.client_dict_A[tos]['port_A'],
                                    self.client_dict_A[tos]['mode_A'],
                                    self.client_dict_A[tos]['mac_A'],
                                    self.client_dict_A[tos]['ssid_A'],
                                    self.client_dict_A[tos]['channel_A'],
                                    self.client_dict_A[tos]['traffic_type_A'],
                                    self.client_dict_A[tos]['traffic_protocol_A'],
                                    off_up,
                                    off_down,
                                    up,
                                    down,
                                    [],
                                    self.client_dict_A[tos]['download_rx_drop_percent_A'],
                                    [],)
                            # When the client exists in either group.
                            if dataframe:
                                self.report.set_obj_html("", "Group: {}".format(key))
                                self.report.build_objective()
                                dataframe1 = pd.DataFrame(dataframe)
                                self.report.set_table_dataframe(dataframe1)
                                self.report.build_table()
                    else:
                        tos_dataframe_A = {
                            " Client Alias ": self.client_dict_A[tos]['resource_alias_A'],
                            " Host eid ": self.client_dict_A[tos]['resource_eid_A'],
                            " Host Name ": self.client_dict_A[tos]['resource_host_A'],
                            " Device Type / Hw Ver ": self.client_dict_A[tos]['resource_hw_ver_A'],
                            " Endp Name": self.client_dict_A[tos]["clients_A"],
                            # TODO : port A being set to many times
                            " Port Name ": self.client_dict_A[tos]['port_A'],
                            " Mode ": self.client_dict_A[tos]['mode_A'],
                            " Mac ": self.client_dict_A[tos]['mac_A'],
                            " SSID ": self.client_dict_A[tos]['ssid_A'],
                            " Channel ": self.client_dict_A[tos]['channel_A'],
                            " Type of traffic ": self.client_dict_A[tos]['traffic_type_A'],
                            " Traffic Protocol ": self.client_dict_A[tos]['traffic_protocol_A'],
                            " Offered Upload Rate Per Client (Mbps)": self._bps_values_to_mbps(self.client_dict_A[tos]['offered_upload_rate_A']),
                            " Offered Download Rate Per Client (Mbps)": self._bps_values_to_mbps(self.client_dict_A[tos]['offered_download_rate_A']),
                            " Upload Rate Per Client (Mbps)": self._bps_values_to_mbps(self.client_dict_A[tos]['ul_A']),
                            " Download Rate Per Client (Mbps)": self._bps_values_to_mbps(self.client_dict_A[tos]['dl_A']),
                            " Drop Percentage (%)": self.client_dict_A[tos]['download_rx_drop_percent_A'],
                        }
                        # When pass_Fail criteria specified
                        if self.expected_passfail_value or self.device_csv_name:
                            tos_dataframe_A[" Expected Download Rate (Mbps)"] = [round(float(x), 2) for x in test_input_list]
                            tos_dataframe_A[" Status "] = pass_fail_list

                        dataframe3 = pd.DataFrame(tos_dataframe_A)
                        self.report.set_table_dataframe(dataframe3)
                        self.report.build_table()

                # For virtual clients
                else:
                    tos_dataframe_A = {
                        " Client Alias ": self.client_dict_A[tos]['resource_alias_A'],
                        " Host eid ": self.client_dict_A[tos]['resource_eid_A'],
                        " Host Name ": self.client_dict_A[tos]['resource_host_A'],
                        " Device Type / Hw Ver ": self.client_dict_A[tos]['resource_hw_ver_A'],
                        " Endp Name": self.client_dict_A[tos]["clients_A"],
                        " Port Name ": self.client_dict_A[tos]['port_A'],
                        " Mode ": self.client_dict_A[tos]['mode_A'],
                        " Mac ": self.client_dict_A[tos]['mac_A'],
                        " SSID ": self.client_dict_A[tos]['ssid_A'],
                        " Channel ": self.client_dict_A[tos]['channel_A'],
                        " Type of traffic ": self.client_dict_A[tos]['traffic_type_A'],
                        " Traffic Protocol ": self.client_dict_A[tos]['traffic_protocol_A'],
                        " Offered Upload Rate Per Client (Mbps)": self._bps_values_to_mbps(self.client_dict_A[tos]['offered_upload_rate_A']),
                        " Offered Download Rate Per Client (Mbps)": self._bps_values_to_mbps(self.client_dict_A[tos]['offered_download_rate_A']),
                        " Upload Rate Per Client (Mbps)": self._bps_values_to_mbps(self.client_dict_A[tos]['ul_A']),
                        " Download Rate Per Client (Mbps)": self._bps_values_to_mbps(self.client_dict_A[tos]['dl_A']),
                        " Drop Percentage (%)": self.client_dict_A[tos]['download_rx_drop_percent_A'],
                    }
                    dataframe3 = pd.DataFrame(tos_dataframe_A)
                    self.report.set_table_dataframe(dataframe3)
                    self.report.build_table()

        # TODO both client_dict_A and client_dict_B contains the same information
        for tos in tos_list:
            if (self.client_dict_B[tos]["ul_B"] and self.client_dict_B[tos]["dl_B"]):
                min_mbps_a = self._bps_to_mbps(self.client_dict_B["min_bps_a"])
                min_mbps_b = self._bps_to_mbps(self.client_dict_B["min_bps_b"])

                dataset_list = [self._bps_values_to_mbps(self.client_dict_B[tos]["ul_B"]),
                                self._bps_values_to_mbps(self.client_dict_B[tos]["dl_B"])]
                dataset_length = len(self.client_dict_B[tos]["ul_B"])

                x_fig_size = 20
                y_fig_size = len(self.client_dict_B[tos]["clients_B"]) * .4 + 5

                self.report.set_obj_html(
                    _obj_title=f"Individual throughput upstream endp,  offered upload Mbps: {min_mbps_a} offered download Mbps: {min_mbps_b} /station for traffic {tos} (WiFi).",
                    _obj=f"The below graph represents individual throughput for {dataset_length} clients running {tos} "
                    f"(WiFi) traffic.  Y- axis shows “Client names“ and X-axis shows “"
                    f"Throughput in Mbps”.")
                self.report.build_objective()

                graph = lf_graph.lf_bar_graph_horizontal(_data_set=dataset_list,
                                                         _xaxis_name="Throughput in Mbps",
                                                         _yaxis_name="Client names",
                                                         # _yaxis_categories=self.client_dict_B[tos]["clients_B"],
                                                         _yaxis_categories=self.client_dict_B[tos]["resource_alias_B"],
                                                         _graph_image_name=f"{tos}_B",
                                                         _label=self.client_dict_B[tos]['labels'],
                                                         _color_name=self.client_dict_B[tos]['colors'],
                                                         _color_edge=['black'],
                                                         _graph_title=f"Individual {tos} upstream side traffic measurement - side b (WIFI) traffic",
                                                         _title_size=10,
                                                         _figsize=(x_fig_size, y_fig_size),
                                                         _show_bar_value=True,
                                                         _enable_csv=True,
                                                         _text_font=8,
                                                         _legend_loc="best",
                                                         _legend_box=(1.0, 1.0)
                                                         )
                graph_png = graph.build_bar_graph_horizontal()
                self.report.set_graph_image(graph_png)
                self.report.move_graph_image()
                self.report.build_graph()
                self.report.set_csv_filename(graph_png)
                self.report.move_csv_file()

                tos_dataframe_B = {
                    " Client Alias ": self.client_dict_B[tos]['resource_alias_B'],
                    " Host eid ": self.client_dict_B[tos]['resource_eid_B'],
                    " Host Name ": self.client_dict_B[tos]['resource_host_B'],
                    " Device Type / HW Ver ": self.client_dict_B[tos]['resource_hw_ver_B'],
                    " Endp Name": self.client_dict_B[tos]["clients_B"],
                    # TODO get correct size
                    " Port Name ": self.client_dict_B[tos]['port_B'],
                    " Mode ": self.client_dict_B[tos]['mode_B'],
                    " Mac ": self.client_dict_B[tos]['mac_B'],
                    " SSID ": self.client_dict_B[tos]['ssid_B'],
                    " Channel ": self.client_dict_B[tos]['channel_B'],
                    " Type of traffic ": self.client_dict_B[tos]['traffic_type_B'],
                    " Traffic Protocol ": self.client_dict_B[tos]['traffic_protocol_B'],
                    " Offered Upload Rate Per Client (Mbps)": self._bps_values_to_mbps(self.client_dict_B[tos]['offered_upload_rate_B']),
                    " Offered Download Rate Per Client (Mbps)": self._bps_values_to_mbps(self.client_dict_B[tos]['offered_download_rate_B']),
                    " Upload Rate Per Client (Mbps)": self._bps_values_to_mbps(self.client_dict_B[tos]['ul_B']),
                    " Download Rate Per Client (Mbps)": self._bps_values_to_mbps(self.client_dict_B[tos]['dl_B']),
                    " Drop Percentage (%)": self.client_dict_B[tos]['download_rx_drop_percent_B']
                }

                dataframe3 = pd.DataFrame(tos_dataframe_B)
                self.report.set_table_dataframe(dataframe3)
                self.report.build_table()

        # L3 total traffic # TODO csv_results_file present yet not readable
        # self.report.set_table_title("Total Layer 3 Cross-Connect Traffic across all Stations")
        # self.report.build_table_title()
        # self.report.set_table_dataframe_from_csv(self.csv_results_file)
        # self.report.build_table()

        # empty dictionarys evaluate to false , placing tables in output
        if bool(self.dl_port_csv_files):
            for key, value in self.dl_port_csv_files.items():
                df = pd.read_csv(value.name)
                if self.csv_data_to_report:
                    # read the csv file
                    self.report.set_table_title("Layer 3 Cx Traffic  {key}".format(key=key))
                    self.report.build_table_title()
                    self.report.set_table_dataframe(df)
                    self.report.build_table()

                # read in column heading and last line
                last_row = df.tail(1)
                self.report.set_table_title(
                    "Layer 3 Cx Traffic Last Reporting Interval {key}".format(key=key))
                self.report.build_table_title()
                self.report.set_table_dataframe(last_row)
                self.report.build_table()
        if iot_summary:
            self.build_iot_report_section(self.report, iot_summary)

    def write_report(self):
        """Write out HTML and PDF report as configured."""
        self.report.write_report_location()
        self.report.write_html_with_timestamp()
        self.report.write_index_html()
        # report.write_pdf(_page_size = 'A3', _orientation='Landscape')
        # report.write_pdf_with_timestamp(_page_size='A4', _orientation='Portrait')
        if platform.system() == 'Linux':
            self.report.write_pdf_with_timestamp(_page_size='A3', _orientation='Landscape')

    def generate_dataframe(self, groupdevlist, devclient, devhosteid, devhostname, devdevicetype, devendpname, devportname, devmode, devmac, devssid, devchannel,
                           devtypeoftraffic, devprotocol, devoffupload, devoffdownload, devobsupload, devobsdownload, devExpected, devdrop, devstatus):
        """
        Creates a separate DataFrame for each group of devices.

        Returns:
            DataFrame: A DataFrame for each device group.
            Returns None if neither device in a group is configured.
        """
        device_type = []
        client = []
        hosteid = []
        hostname = []
        endpname = []
        portname = []
        ssid = []
        mac = []
        channel = []
        mode = []
        typeoftraffic = []
        protocol = []
        offdownload = []
        obsdownload = []
        offupload = []
        obsupload = []
        input_list = []
        drop = []
        statuslist = []
        adb_url = '/adb/'
        adb_response = self.json_get(adb_url, debug_=True)
        if adb_response is None:
            logger.error(
                "Failed to fetch adb device data. Received empty response.\n"
                f"Requested URL: '{adb_url}'\n"
                f"Response: {adb_response}")
            interop_tab_data = []
        elif "devices" not in adb_response:
            logger.error(
                "'devices' key not found in response.\n"
                f"Requested URL: '{adb_url}'\n"
                f"Response: {adb_response}")
            interop_tab_data = []
        else:
            interop_tab_data = adb_response["devices"]
            if isinstance(interop_tab_data, dict):
                interop_tab_data = [{interop_tab_data['name']: interop_tab_data}]
        for i in range(len(devclient)):
            for j in groupdevlist:
                if j == devhostname[i] and devclient[i].split('_')[-1] != 'Android':
                    client.append(devclient[i])
                    hosteid.append(devhosteid[i])
                    hostname.append(devhostname[i])
                    device_type.append(devdevicetype[i])
                    endpname.append(devendpname[i])
                    portname.append(devportname[i])
                    ssid.append(devssid[i])
                    mac.append(devmac[i])
                    channel.append(devchannel[i])
                    mode.append(devmode[i])
                    typeoftraffic.append(devtypeoftraffic[i])
                    offdownload.append(devoffdownload[i])
                    obsdownload.append(devobsdownload[i])
                    offupload.append(devoffupload[i])
                    obsupload.append(devobsupload[i])
                    protocol.append(devprotocol[i])
                    drop.append(devdrop[i])
                    if self.expected_passfail_value or self.device_csv_name:
                        statuslist.append(devstatus[i])
                        input_list.append(devExpected[i])

                else:
                    for dev in interop_tab_data:
                        for item in dev.values():
                            if item['resource-id'] == devclient[i].split('_')[0] and j == item['name'].split('.')[2]:
                                client.append(devclient[i])
                                hosteid.append(devhosteid[i])
                                hostname.append(devhostname[i])
                                device_type.append(devdevicetype[i])
                                endpname.append(devendpname[i])
                                portname.append(devportname[i])
                                ssid.append(devssid[i])
                                mac.append(devmac[i])
                                channel.append(devchannel[i])
                                mode.append(devmode[i])
                                typeoftraffic.append(devtypeoftraffic[i])
                                offdownload.append(devoffdownload[i])
                                obsdownload.append(devobsdownload[i])
                                offupload.append(devoffupload[i])
                                obsupload.append(devobsupload[i])
                                protocol.append(devprotocol[i])
                                drop.append(devdrop[i])
                                if self.expected_passfail_value or self.device_csv_name:
                                    statuslist.append(devstatus[i])
                                    input_list.append(devExpected[i])
        # Checks if either device in the group is configured
        if len(client) != 0:
            dataframe = {
                " Client Alias ": client,
                " Host eid ": hosteid,
                " Host Name ": hostname,
                " Device Type / Hw Ver ": device_type,
                " Endp Name": endpname,
                " Port Name ": portname,
                " Mode ": mode,
                " Mac ": mac,
                " SSID ": ssid,
                " Channel ": channel,
                " Type of traffic ": typeoftraffic,
                " Traffic Protocol ": protocol,
                " Offered Upload Rate (Mbps) Per Client": [round(float(x), 2) for x in offupload],
                " Offered Download Rate (Mbps) Per Client": [round(float(x), 2) for x in offdownload],
                " Upload Rate (Mbps) Per Client": [round(float(x), 2) for x in obsupload],
                " Download Rate (Mbps) Per Client": [round(float(x), 2) for x in obsdownload],
                " Drop Percentage (%)": drop
            }
            if self.expected_passfail_value or self.device_csv_name:
                dataframe[" Expected Download Rate (Mbps)"] = [round(float(x), 2) for x in input_list]
                dataframe[" Status "] = statuslist
            return dataframe
        # if neither device in the group is configured returns 0
        else:
            return None

    def copy_reports_to_home_dir(self):
        """Copy generated reports to home directory when run in WebGUI mode."""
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

    def webgui_finalize(self, coord=None, rot=None):
        """Test report finalization run when in WebGUI mode."""
        logger.debug("Result directory: %s", self.result_dir)
        logger.debug("Coordinate: %s, rotation: %s", coord, rot)

        # no monitoring ran yet (e.g. robot run stopped while driving to the first point)
        if not getattr(self, "overall", None):
            self.overall = []
            logger.warning("webgui_finalize() called but self.overall is empty. Creating default entry.")
            last_entry = {
                "status": "Stopped",
                "timestamp": self.get_time_stamp_local(),
                "end_time": self.get_time_stamp_local()
            }
            self.overall.append(last_entry)
        else:
            # Get the last entry and preserve RSSI data
            last_entry = self.overall[-1].copy()
            last_entry["status"] = "Stopped"
            last_entry["timestamp"] = self.get_time_stamp_local()
            last_entry["end_time"] = self.get_time_stamp_local()

            rssi_keys = [k for k in last_entry.keys() if k.startswith('rssi_')]

            self.overall.append(last_entry)

        df1 = pd.DataFrame(self.overall)
        if not hasattr(self, 'result_dir') or not self.result_dir:
            # Create a default results directory
            script_dir = os.path.dirname(os.path.abspath(__file__))
            self.result_dir = os.path.join(script_dir, "results", getattr(self, 'test_name', 'default_test'))

        os.makedirs(self.result_dir, exist_ok=True)

        # Handle rotation parameter consistently with perform_robo_multicast()
        if coord is not None:
            filename = f"overall_multicast_throughput_coord_{coord}_rot_{rot}.csv"
        else:
            filename = 'overall_multicast_throughput.csv'

        filepath = os.path.join(self.result_dir, filename)
        logger.debug("Saving WebGUI results to %s", filepath)

        try:
            df1.to_csv(filepath, index=False)
            logger.info("Successfully saved WebGUI results to %s", filepath)
        except PermissionError as e:
            # Try alternative location if permission denied
            logger.warning("Permission denied for %s: %s. Trying an alternative location.", filepath, e)
            alt_dir = os.path.join(os.path.expanduser("~"), "test_results")
            os.makedirs(alt_dir, exist_ok=True)
            alt_path = os.path.join(alt_dir, filename)
            df1.to_csv(alt_path, index=False)
            logger.info("Saved WebGUI results to alternative location: %s", alt_path)
        except Exception as e:
            logger.error("Failed to save WebGUI results to %s: %s", filepath, e)
            # Save to current directory as last resort
            df1.to_csv(filename, index=False)
            logger.info("Saved WebGUI results to current directory: %s", filename)

    def get_pass_fail_list(self, tos, up, down):
        res_list = []
        test_input_list = []
        pass_fail_list = []
        # When device_csv_name specified
        adb_url = '/adb/'
        adb_response = self.json_get(adb_url, debug_=True)
        if adb_response is None:
            logger.error(
                "Failed to fetch adb device data. Received empty response.\n"
                f"Requested URL: '{adb_url}'\n"
                f"Response: {adb_response}")
            interop_tab_data = []
        elif "devices" not in adb_response:
            logger.error(
                "'devices' key not found in response.\n"
                f"Requested URL: '{adb_url}'\n"
                f"Response: {adb_response}")
            interop_tab_data = []
        else:
            interop_tab_data = adb_response["devices"]
            if isinstance(interop_tab_data, dict):
                interop_tab_data = [{interop_tab_data['name']: interop_tab_data}]
        if self.expected_passfail_value == '' or self.expected_passfail_value is None:
            for client in self.client_dict_A[tos]['resource_alias_A']:
                # Check if the client type (second word in "1.15 android samsungmob") is 'android'
                if client.split('_')[-1] != 'Android':
                    res_list.append('_'.join(client.split('_')[1:-1]))
                else:
                    for dev in interop_tab_data:
                        for item in dev.values():
                            # Extract the username from the client string (e.g., 'samsungmob' from "1.15 android samsungmob")
                            if item['resource-id'] == client.split('_')[0]:
                                res_list.append(item['name'].split('.')[2])
                                break
            if self.device_csv_name is None:
                self.device_csv_name = 'device.csv'

            with open(self.device_csv_name, mode='r') as file:
                reader = csv.DictReader(file)
                rows = list(reader)
            # Append pass fail value for specific device from csv
            for device in res_list:
                found = False
                for row in rows:
                    for endp in self.endp_input_list:
                        if row['DeviceList'] == device and row[endp + ' Mbps'].strip() != '':
                            test_input_list.append(row[endp + ' Mbps'])
                            found = True
                            break
                # Append default value only if it does not exist in the CSV
                if not found:
                    logger.info(f'Pass/Fail threshold for device {device} not found in the CSV. Using default threshold of 5 Mbps.')
                    test_input_list.append(5)

        # When expected_passfail_value argument specified , common value appended for all devices
        else:
            test_input_list = [self.expected_passfail_value for val in range(len(self.client_dict_A[tos]['resource_alias_A']))]
        # Comparing the received rate against the pass/fail threshold rate
        for k in range(len(test_input_list)):
            if float(test_input_list[k]) <= float(down[k]):
                pass_fail_list.append('PASS')
            else:
                pass_fail_list.append('FAIL')
        return test_input_list, pass_fail_list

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

    def append_cx_data(self, is_cx, name, state, response):
        """Append an endpoint/CX state change to client_issue_csv_name."""
        file_exists = os.path.isfile(self.client_issue_csv_name)

        with open(self.client_issue_csv_name, "a", newline="") as file:
            writer = csv.writer(file)

            if not file_exists:
                if is_cx:
                    writer.writerow(["TIMESTAMP", "CX_NAME", "STATE", "API RESPONSE"])
                else:
                    writer.writerow(["TIMESTAMP", "ENDP_NAME", "STATE", "API RESPONSE"])

            writer.writerow([
                datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                name,
                state,
                response
            ])

    def check_endpoint_availability(self, expected_endps, present_endps):
        """Log endpoint missing/not-running/recovered transitions and update the tracking sets."""
        for endp_name in expected_endps:
            if endp_name not in present_endps.keys():
                if endp_name not in self.missing_endp_logged:
                    present_endp_names = list(present_endps)
                    logger.warning(
                        "Endpoint '{}' is missing from the monitoring data.\n"
                        "Requested URL: 'endp?fields=name,eid,delay,jitter,rx+rate,rx+rate+ll,rx+bytes,rx+drop+%25,rx+pkts+ll,run'\n"
                        "Response: {}".format(endp_name, present_endp_names))
                    self.append_cx_data(is_cx=False, name=endp_name, state="MISSING", response=present_endp_names)
                    self.missing_endp_logged.add(endp_name)
                self.not_running_endp_logged.discard(endp_name)
            elif not present_endps[endp_name].get('run'):
                if endp_name not in self.not_running_endp_logged:
                    logger.warning(
                        "Endpoint '{}' is not running in the monitoring data.\n"
                        "Requested URL: 'endp?fields=name,eid,delay,jitter,rx+rate,rx+rate+ll,rx+bytes,rx+drop+%25,rx+pkts+ll,run'\n"
                        "Response: {}".format(endp_name, present_endps[endp_name]))
                    self.append_cx_data(is_cx=False, name=endp_name, state="NOT RUNNING", response=present_endps[endp_name])
                    self.not_running_endp_logged.add(endp_name)
                self.missing_endp_logged.discard(endp_name)
            else:
                if endp_name in self.missing_endp_logged or endp_name in self.not_running_endp_logged:
                    logger.info(
                        "Endpoint '{}' is running in the monitoring data\n"
                        "Requested URL: 'endp?fields=name,eid,delay,jitter,rx+rate,rx+rate+ll,rx+bytes,rx+drop+%25,rx+pkts+ll,run'\n"
                        "Response: {}".format(endp_name, present_endps[endp_name]))
                    self.append_cx_data(is_cx=False, name=endp_name, state="RUNNING", response=present_endps[endp_name])
                self.missing_endp_logged.discard(endp_name)
                self.not_running_endp_logged.discard(endp_name)

    def is_test_stopped_by_webgui(self):
        """Check the webgui running-instance file to see if the user stopped the test."""
        if not self.dowebgui:
            return False
        running_file = f"{self.result_dir}/../../Running_instances/{self.ip}_{self.test_name}_running.json"
        try:
            with open(running_file, "r") as file:
                data = json.load(file)
            if data.get("status") != "Running":
                logging.warning("Test is stopped by the user")
                self.test_stopped_user = True
                return True
        except FileNotFoundError:
            logging.warning(f"Running instance file not found: {running_file}")
            return True
        except json.JSONDecodeError:
            logging.warning(f"Running instance file corrupted or empty: {running_file}")
            return True
        except Exception as e:
            logging.error(f"Unexpected error reading running.json: {e}")
            return True
        return False

    def monitor_endp_availability(self, expected_endps, return_endpoint_data=False, duration=40, interval=5):
        """Retry for up to duration seconds until at least one expected endpoint is present and running."""
        start_time = time.time()
        end_time = start_time + duration
        no_of_attempts = duration // interval
        count = 0
        endpoint = []
        while (start_time <= end_time):
            count += 1
            if self.is_test_stopped_by_webgui():
                logger.info("Test stopped by user via WebGUI. Exiting monitoring.")
                return [] if return_endpoint_data else False
            if count > 1:
                logger.info("Attempt {} of {} to check endpoints availability".format(count, no_of_attempts))
            endp_url = "endp?fields=name,eid,delay,jitter,rx+rate,rx+rate+ll,rx+bytes,rx+drop+%25,rx+pkts+ll,run"
            endp_list = self.json_get(endp_url, debug_=True)
            if not endp_list:
                logger.error(
                    "Failed to fetch endpoints. Received empty response.\n"
                    f"Requested URL: '{endp_url}'\n"
                    f"Response: {endp_list}")
                endp_list = {}
            endpoint = endp_list.get('endpoint', [])
            if isinstance(endpoint, dict):
                endpoint = [{endpoint['name']: endpoint}]
            present_endps = {}
            for endp_entry in endpoint:
                for endp_name, endp_response in endp_entry.items():
                    present_endps[endp_name] = endp_response
            self.check_endpoint_availability(expected_endps, present_endps)
            expected_endps_set = set(expected_endps)
            missing_endps = self.missing_endp_logged & expected_endps_set
            not_running_endps = self.not_running_endp_logged & expected_endps_set
            missed = len(missing_endps)
            not_run = len(not_running_endps)
            if missed == len(expected_endps):
                if not return_endpoint_data:
                    logger.error("All expected tx endpoints ({}) are missing from the monitoring data. Retrying... Before giving up and stopping test".format(
                        ", ".join(missing_endps)))
                else:
                    logger.error("All expected rx endpoints ({}) are missing from the monitoring data. Retrying... Before giving up and stopping test".format(
                        ", ".join(missing_endps)))
            elif not_run == len(expected_endps):
                if not return_endpoint_data:
                    logger.error("All expected endpoints ({}) are present but not running. Retrying... Before giving up and stopping test".format(
                        ", ".join(not_running_endps)))
                else:
                    logger.error("All expected endpoints ({}) are present but not running. Retrying... Before giving up and stopping test".format(
                        ", ".join(not_running_endps)))
            elif missed + not_run == len(expected_endps):
                if not return_endpoint_data:
                    logger.error("Some expected endpoints ({}) are missing and some endpoints ({}) are not running. Retrying... Before giving up and stopping test".format(
                        ", ".join(missing_endps), ", ".join(not_running_endps)))
                else:
                    logger.error("Some expected endpoints ({}) are missing and some endpoints ({}) are not running. Retrying... Before giving up and stopping test".format(
                        ", ".join(missing_endps), ", ".join(not_running_endps)))
            else:
                return endpoint if return_endpoint_data else True
            time.sleep(interval)
            start_time = time.time()
        return [] if return_endpoint_data else False

    def check_cx_availability(self, expected_cxs, present_cxs):
        """Log CX missing/not-running/recovered transitions and update the tracking sets."""
        for cx_name in expected_cxs:
            if cx_name not in present_cxs.keys():
                if cx_name not in self.missing_cx_logged:
                    present_cx_names = list(present_cxs)
                    logger.warning(
                        "Cross-connect '{}' is missing from the monitoring data.\n"
                        "Requested URL: 'cx/all'\n"
                        "Response: {}".format(cx_name, present_cx_names))
                    self.append_cx_data(is_cx=True, name=cx_name, state="MISSING", response=present_cx_names)
                    self.missing_cx_logged.add(cx_name)
                self.not_running_cx_logged.discard(cx_name)
            elif present_cxs[cx_name].get('state', 'Stopped').lower() != "run":
                if cx_name not in self.not_running_cx_logged:
                    logger.warning(
                        "Cross-connect '{}' is not running in the monitoring data.\n"
                        "Requested URL: 'cx/all'\n"
                        "Response: {}".format(cx_name, present_cxs[cx_name]))
                    self.append_cx_data(is_cx=True, name=cx_name,
                                        state=present_cxs[cx_name].get('state', 'Stopped'),
                                        response=present_cxs[cx_name])
                    self.not_running_cx_logged.add(cx_name)
                self.missing_cx_logged.discard(cx_name)
            else:
                if cx_name in self.missing_cx_logged or cx_name in self.not_running_cx_logged:
                    logger.info(
                        "Cross-connect '{}' is running in the monitoring data\n"
                        "Requested URL: 'cx/all'\n"
                        "Response: {}".format(cx_name, present_cxs[cx_name]))
                    self.append_cx_data(is_cx=True, name=cx_name, state="RUNNING", response=present_cxs[cx_name])
                self.missing_cx_logged.discard(cx_name)
                self.not_running_cx_logged.discard(cx_name)

    def monitor_cx_availability(self, expected_cxs, duration=40, interval=5):
        """Retry for up to duration seconds until at least one expected cross-connect is present and running."""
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
                logger.info("Attempt {} of {} to check cross-connections availability".format(count, no_of_attempts))
            cx_list = self.json_get("cx/all", debug_=True)
            if not cx_list:
                logger.error(
                    "Failed to fetch cross-connects. Received empty response.\n"
                    "Requested URL: 'cx/all'\n"
                    f"Response: {cx_list}")
                time.sleep(interval)
                start_time = time.time()
                continue
            present_cxs = {}
            for cx_name, cx_info in cx_list.items():
                if cx_name and isinstance(cx_info, dict):
                    present_cxs[cx_name] = cx_info
            self.check_cx_availability(expected_cxs, present_cxs)
            missed = len(self.missing_cx_logged)
            not_run = len(self.not_running_cx_logged)
            if missed == len(expected_cxs):
                logger.error("All expected cross-connects ({}) are missing from the monitoring data. Retrying... Before giving up and stopping test".format(
                    ", ".join(self.missing_cx_logged)))
            elif not_run == len(expected_cxs):
                logger.error("All expected cross-connects ({}) are present but not running. Retrying... Before giving up and stopping test".format(
                    ", ".join(self.not_running_cx_logged)))
            elif missed + not_run == len(expected_cxs):
                logger.error("Some expected cross-connects ({}) are missing and some cross-connects ({}) are not running. Retrying... Before giving up and stopping test".format(
                    ", ".join(self.missing_cx_logged), ", ".join(self.not_running_cx_logged)))
            else:
                return True
            time.sleep(interval)
            start_time = time.time()
        return False

    def format_duration(self, td):
        """Convert a timedelta into a readable duration string, e.g. "1 hour 5 minutes"."""
        total_seconds = int(td.total_seconds())

        days, remainder = divmod(total_seconds, 86400)
        hours, remainder = divmod(remainder, 3600)
        minutes, seconds = divmod(remainder, 60)

        parts = []

        if days:
            parts.append(f"{days} day{'s' if days != 1 else ''}")
        if hours:
            parts.append(f"{hours} hour{'s' if hours != 1 else ''}")
        if minutes:
            parts.append(f"{minutes} minute{'s' if minutes != 1 else ''}")
        if seconds or not parts:
            parts.append(f"{seconds} second{'s' if seconds != 1 else ''}")

        return " ".join(parts)
# Converting the upstream_port to IP address for configuration purposes


def change_port_to_ip(upstream_port, lfclient_host, lfclient_port):
    if upstream_port.count('.') != 3:
        target_port_list = LFUtils.name_to_eid(upstream_port)
        shelf, resource, port, _ = target_port_list
        realm_obj = Realm(lfclient_host=lfclient_host, lfclient_port=lfclient_port)
        port_url = f'/port/{shelf}/{resource}/{port}?fields=ip'
        response = realm_obj.json_get(port_url, debug_=True)
        if not response:
            logging.error(
                "Failed to fetch port info. Received empty response.\n"
                f"Requested URL: '{port_url}'\n"
                f"Response: {response}")
            exit(1)
        if 'interface' not in response:
            logging.error(
                "'interface' key not found in response.\n"
                f"Requested URL: '{port_url}'\n"
                f"Response: {response}")
            exit(1)
        if 'ip' not in response['interface']:
            logging.error(
                "'ip' key not found in response.\n"
                f"Requested URL: '{port_url}'\n"
                f"Response: {response}")
            exit(1)
        upstream_port = response['interface']['ip']
        logging.info(f"Upstream port IP {upstream_port}")
    else:
        logging.info(f"Upstream port IP {upstream_port}")

    return upstream_port


# Only used by argparser, so safe to exit in this function
def valid_endp_types(_endp_type):
    etypes = _endp_type.split(',')
    for endp_type in etypes:
        valid_endp_type = [
            'lf',
            'lf_udp',
            'lf_udp6',
            'lf_tcp',
            'lf_tcp6',
            'mc_udp',
            'mc_udp6']
        if not (str(endp_type) in valid_endp_type):
            logger.error(
                'invalid endp_type: %s. Valid types lf, lf_udp, lf_udp6, lf_tcp, lf_tcp6, mc_udp, mc_udp6' %
                endp_type)
            exit(1)
    return _endp_type


def configure_reporting(local_lf_report_dir: str,
                        results_dir_name: str,
                        csv_outfile: str,
                        test_rig: str,
                        test_tag: str,
                        dut_hw_version: str,
                        dut_sw_version: str,
                        dut_model_num: str,
                        dut_serial_num: str,
                        test_id: str,
                        is_multicast_mode: bool = False,
                        **kwargs):
    """Configure reporting, including report object and KPI CSV."""
    report_class = lf_report_v2.lf_report if is_multicast_mode else lf_report.lf_report
    report_options = {
        "_results_dir_name": results_dir_name,
        "_output_html": f"{results_dir_name}.html",
        "_output_pdf": f"{results_dir_name}.pdf",
    }
    if local_lf_report_dir != "":
        report_options["_path"] = local_lf_report_dir
    report = report_class(**report_options)

    if not is_multicast_mode:
        report.set_title("Test Layer 3 Cross-Connect Traffic: test_l3.py ")
        report.build_banner_left()
        report.start_content_div2()

    # Configure KPI CSV. Output located in same directory as report
    kpi_path = report.path_date_time
    logger.info("Report and kpi_path :{kpi_path}".format(kpi_path=kpi_path))

    kpi_csv = lf_kpi_csv.lf_kpi_csv(
        _kpi_path=kpi_path,
        _kpi_test_rig=test_rig,
        _kpi_test_tag=test_tag,
        _kpi_dut_hw_version=dut_hw_version,
        _kpi_dut_sw_version=dut_sw_version,
        _kpi_dut_model_num=dut_model_num,
        _kpi_dut_serial_num=dut_serial_num,
        _kpi_test_id=test_id)

    if csv_outfile is not None:
        current_time = time.strftime("%Y-%m-%d-%H-%M-%S", time.localtime())
        csv_outfile = "{}_{}-test_l3.csv".format(
            csv_outfile, current_time)
        csv_outfile = os.path.join(report.path_date_time, csv_outfile)
        logger.info("csv output file : {}".format(csv_outfile))

    return report, kpi_csv, csv_outfile


def query_real_clients(args):
    endp_input_list = []
    graph_input_list = []
    group_device_map = {}
    traffic_type = args.endp_type.split(',')
    if args.lfmgr_port:
        json_port = args.lfmgr_port
    else:
        json_port = 8080
    upstream_port_ip = change_port_to_ip(args.upstream_port, args.lfmgr, json_port)
    config_obj = DeviceConfig.DeviceConfig(lanforge_ip=args.lfmgr, file_name=args.file_name, wait_time=args.wait_time)
    config_devices = {}
    # group_device_map = {}
    config_dict = {
        'ssid': args.ssid,
        'passwd': args.passwd,
        'enc': args.security,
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
        'server_ip': upstream_port_ip,
    }
    # Configuration of devices with groups and profiles
    if args.group_name and args.file_name and args.profile_name:
        selected_groups = args.group_name.split(',')
        selected_profiles = args.profile_name.split(',')
        for i in range(len(selected_groups)):
            config_devices[selected_groups[i]] = selected_profiles[i]
        config_obj.initiate_group()
        group_device_map = config_obj.get_groups_devices(data=selected_groups, groupdevmap=True)
        # Configuration of group of devices for the corresponding profiles
        args.device_list = [','.join(i for i in asyncio.run(config_obj.connectivity(config_devices, upstream=upstream_port_ip)))]
    elif args.device_list:
        all_devices = config_obj.get_all_devices()
        if args.group_name is None and args.file_name is None and args.profile_name is None:
            dev_list = args.device_list[0].split(',')
            # Configuration of devices with SSID,Password and Security when device list is specified
            if args.config:
                args.device_list = [','.join(i for i in asyncio.run(config_obj.connectivity(device_list=dev_list, wifi_config=config_dict)))]

    elif args.device_list is None and args.config:
        all_devices = config_obj.get_all_devices()
        device_list = []
        for device in all_devices:
            if device["type"] != 'laptop':
                device_list.append(device["shelf"] + '.' + device["resource"] + " " + device["serial"])
            else:
                device_list.append(device["shelf"] + '.' + device["resource"] + " " + device["hostname"])
        logger.info("Available devices: %s", device_list)
        args.device_list = [input("Enter the desired resources to run the test:")]
        dev1_list = args.device_list[0].split(',')
        # Configuration of devices with SSID , Password and Security when the device list is not specified
        if args.config:
            args.device_list = [','.join(i for i in asyncio.run(config_obj.connectivity(device_list=dev1_list, wifi_config=config_dict)))]
    all = config_obj.get_all_devices()
    logger.info("All devices %s Device List %s", all, args.device_list)
    configdev_list = []
    configure_list = []
    if args.dowebgui and args.group_name:
        configdev_list = args.device_list[0].split(',')
        for device in all:
            for config in configdev_list:
                if device['os'] == 'Android' and device['eid'] == config:
                    configure_list.append(config + " " + device['os'] + " " + device['user-name'])
                elif device['shelf'] + '.' + device['resource'] == config:
                    configure_list.append(config + " " + device['os'] + " " + device['hostname'])

    logger.info("configure list %s", configure_list)
    # Fetching real devices list
    port_eid_list = []
    same_eid_list = []
    original_port_list = []
    working_resources_list = []
    eid_list = []
    windows_list = []
    devices_available = []
    linux_list = []
    mac_list = []
    android_list = []
    mac_id1_list = []
    user_list = []
    resource_url = "/resource/all"
    response = config_obj.json_get(resource_url, debug_=True)

    if not response:
        logger.error(
            "Failed to fetch resources. Received empty response.\n"
            f"Requested URL: '{resource_url}'\n"
            f"Response: {response}")
        exit(1)

    if "resources" not in response:
        logger.error(
            "There are no real devices. 'resources' key not found in response.\n"
            f"Requested URL: '{resource_url}'\n"
            f"Response: {response}")
        exit(1)

    for key, value in response.items():
        if key == "resources":
            for element in value:
                for (_, b) in element.items():

                    # Check if the resource is not phantom
                    if not b['phantom']:
                        working_resources_list.append(b["hw version"])

                        # Categorize based on hw version (type of device)
                        if "Win" in b['hw version']:
                            eid_list.append(b['eid'])
                            windows_list.append(b['hw version'])
                            devices_available.append(b['eid'] + " " + 'Win' + " " + b['hostname'])
                        elif "Linux" in b['hw version']:
                            if 'ct' not in b['hostname']:
                                if 'lf' not in b['hostname']:
                                    eid_list.append(b['eid'])
                                    linux_list.append(b['hw version'])
                                    devices_available.append(b['eid'] + " " + 'Lin' + " " + b['hostname'])
                        elif "Apple" in b['hw version']:
                            eid_list.append(b['eid'])
                            mac_list.append(b['hw version'])
                            devices_available.append(b['eid'] + " " + 'Mac' + " " + b['hostname'])
                        else:
                            eid_list.append(b['eid'])
                            android_list.append(b['hw version'])
                            devices_available.append(b['eid'] + " " + 'android' + " " + b['user'])

    port_url = "/port/all"
    response_port = config_obj.json_get(port_url, debug_=True)
    if not response_port:
        logger.error(
            "Failed to fetch ports. Received empty response.\n"
            f"Requested URL: '{port_url}'\n"
            f"Response: {response_port}")
        exit(1)
    if "interfaces" not in response_port:
        logger.error(
            "'interfaces' key not found in response.\n"
            f"Requested URL: '{port_url}'\n"
            f"Response: {response_port}")
        exit(1)
    for interface in response_port['interfaces']:
        for port, port_data in interface.items():

            # Check conditions for non-phantom ports
            if not port_data['phantom'] and not port_data['down'] and port_data['parent dev'] == "wiphy0" and port_data['alias'] != 'p2p0':
                # Check if the port's parent device matches with an eid in the eid_list
                for id in eid_list:
                    if id + '.' in port:
                        original_port_list.append(port)
                        port_eid_list.append(str(LFUtils.name_to_eid(port)[0]) + '.' + str(LFUtils.name_to_eid(port)[1]))
                        mac_id1_list.append(str(LFUtils.name_to_eid(port)[0]) + '.' + str(LFUtils.name_to_eid(port)[1]) + ' ' + port_data['mac'])

    for i in range(len(eid_list)):
        for j in range(len(port_eid_list)):
            if eid_list[i] == port_eid_list[j]:
                same_eid_list.append(eid_list[i])

    same_eid_list = [_eid + ' ' for _eid in same_eid_list]
    for eid in same_eid_list:
        for device in devices_available:
            if eid in device:
                user_list.append(device)
    if args.device_list is None and not args.config and args.group_name is None:
        logger.info("AVAILABLE DEVICES TO RUN TEST : {}".format(user_list))
        args.device_list = [input("Enter the desired resources to run the test:")]

    if args.device_list[0] == '' or args.device_list[0] == ',':
        logger.info("Device list is empty")
        exit(1)
    if args.device_list:
        csv_device_list = args.device_list[0].split(',')
        for endp in traffic_type:
            endp_input_list.append('L3_' + endp.split('_')[1].upper() + '_DL')
        for _ in range(len(csv_device_list)):
            for endp in traffic_type:
                graph_input_list.append('L3_' + endp.split('_')[1].upper() + '_DL')
    sample_list = []
    matched_devices = []
    if args.device_list:
        for interface in response_port['interfaces']:
            for port, port_data in interface.items():
                if not port_data['phantom'] and not port_data['down'] and port_data['parent dev'] == "wiphy0" and port_data['alias'] != 'p2p0':
                    port_list = port.split('.')
                    device_id = port_list[0] + '.' + port_list[1]
                    for device in args.device_list[0].split(','):
                        if device_id == device:
                            sample_list.append([port])
                            matched_devices.append(device_id)
        if len(sample_list) != len(args.device_list[0].split(',')):
            not_available_devices = [device for device in args.device_list[0].split(',') if device not in matched_devices]
            logger.info(f"{', '.join(not_available_devices)} devices are not available")
            exit(1)
        args.existing_station_list = sample_list
        args.use_existing_station_list = True
    return endp_input_list, graph_input_list, config_devices, group_device_map


def validate_args(args):
    if args.real and args.expected_passfail_value and args.device_csv_name:
        logger.error("Specify either --expected_passfail_value or --device_csv_name")
        exit(1)
    if args.real and (args.use_existing_station_list or args.use_existing_station_list):
        logger.error("For real devices --use_existing_station_list and --use_existing_station_list are not needed")
        exit(1)
    elif args.real and args.group_name and args.profile_name and args.file_name and args.device_list:
        logger.error("Either --group_name or --device_list should be entered not both")
        exit(1)
    elif args.real and args.ssid and args.profile_name:
        logger.error("Either --ssid or --profile_name should be given")
        exit(1)
    elif args.real and args.file_name and (args.group_name is None or args.profile_name is None):
        logger.error("Please enter the correct set of arguments")
        exit(1)
    # When configuration specified for real devices using --config
    if args.real and args.config:
        if args.ssid and args.security and args.security.lower() == 'open' and (args.passwd is None or args.passwd == ''):
            args.passwd = '[BLANK]'
        if args.ssid is None or args.passwd is None or args.passwd == '':
            logger.error('For configuration need to Specify --ssid , --passwd(Optional for "open" type security) , --security')
            exit(1)
        elif args.ssid and args.passwd:
            if args.security is None:
                logger.error('--security must be provided when --ssid and --passwd specified')
                exit(1)
            elif args.security.lower() == 'open' and args.passwd != '[BLANK]':
                logger.error("For a open type security there will be no password or the password should be left blank (i.e., set to '' or [BLANK]).")
                exit(1)

        elif args.ssid and args.passwd == '[BLANK]' and args.security and args.security.lower() != 'open':
            logger.error('Please provide valid --passwd and --security configuration')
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

    endp_types = [etype.strip() for etype in (args.endp_type or "").split(',') if etype.strip()]
    if (args.robot_test or args.do_bandsteering) and \
            (not endp_types or not all(etype in ["mc_udp", "mc_udp6"] for etype in endp_types)):
        logger.error("--robot_test / --do_bandsteering are supported only for multicast traffic "
                     "(--endp_type mc_udp or mc_udp6)")
        exit(1)


def parse_args():
    parser = argparse.ArgumentParser(
        prog='test_l3.py',
        # formatter_class=argparse.RawDescriptionHelpFormatter,
        formatter_class=argparse.RawTextHelpFormatter,
        epilog='''\
        Useful Information:
            1. Polling interval for checking traffic is fixed at 1 minute
            2. The test will generate csv file
            3. The tx/rx rates are fixed at 256000 bits per second
            4. Maximum stations per radio based on radio
            ''',

        description='''\

NAME: test_l3.py

PURPOSE: The Layer 3 Traffic Generation Test is designed to test the performance of the Access Point by running layer-3
         Cross-Connect Traffic.  Layer-3 Cross-Connects represent a stream of data flowing through the system under test.
         A Cross-Connect (CX) is composed of two Endpoints, each of which is associated with a particular Port (physical or virtual interface).

         The test will create stations, create cx traffic between upstream port and stations,  run traffic. Verify
         the traffic is being transmitted and received

         * Supports creating user-specified amount stations on multiple radios
         * Supports configuring upload and download requested rates and PDU sizes.
         * Supports generating connections with different ToS values.
         * Supports generating KPI data
         * Supports generating tcp and/or UDP traffic types.
         * Supports iterating over different PDU sizes
         * Supports iterating over different requested tx rates (configurable as total or per-connection value)
         * Supports iterating over attenuation values.
         * Supports testing connection between two ethernet connection - L3 dataplane

         Generic command layout:
         -----------------------
         ./test_l3.py --mgr <ip_address> --test_duration <duration> --endp_type <traffic types> --upstream_port <port>
         --radio "radio==<radio> stations==<number stations> ssid==<ssid> ssid_pw==<ssid password>
         security==<security type: wpa2, open, wpa3>" --debug

EXAMPLE:

#########################################
# Examples
#########################################
Example looping through multiple upload/download speeds and PDU sizes
Creates four stations on 1.1.wiphy2 using WPA3 security. Adjust security if needed.
Normal test mode creates the four stations from --radio stations==4, then runs
the traffic loop. No toolbox or existing-station options are needed.
Rates are in bits per second; PDU sizes are in bytes.
Upload/download rates are paired by position, as are upload/download PDU sizes.
Each rate pair runs with every PDU-size pair, giving four 30-second iterations:
  1. UL 1 Mbps / DL 10 Mbps, UL/DL PDU 256 bytes
  2. UL 1 Mbps / DL 10 Mbps, UL/DL PDU 1400 bytes
  3. UL 5 Mbps / DL 50 Mbps, UL/DL PDU 256 bytes
  4. UL 5 Mbps / DL 50 Mbps, UL/DL PDU 1400 bytes
With --no_stop_traffic, only the last iteration is left running; earlier
iterations stop before the next rate/PDU configuration is applied.

python3 test_l3.py \\
  --lfmgr 192.168.50.103 \\
  --upstream_port 1.1.eth2 \\
  --radio "radio==1.1.wiphy2,stations==4,ssid==TP-Link_8258_6G,ssid_pw==96487891,security==wpa3" \\
  --endp_type lf_udp \\
  --side_a_min_bps "1000000,5000000" \\
  --side_b_min_bps "10000000,50000000" \\
  --side_a_min_pdu "256,1400" \\
  --side_b_min_pdu "256,1400" \\
  --test_duration 30s \\
  --polling_interval 5s

Example running traffic with two radios
1. Test duration 30 minutes
2. Traffic IPv4 TCP, UDP
3. Upstream-port eth2
4. Radio #0 wiphy0 has 1 station, ssid = ssid_2g, ssid password = ssid_pw_2g  security = wpa2
5. Radio #1 wiphy1 has 2 stations, ssid = ssid_5g, ssid password = BLANK security = open
6. Create connections with TOS of BK and VI

         # The script now supports multiple radios, each specified with an individual --radio switch.

        # Interopt example Creating stations
            Interopt testing creating stations
            ./test_l3.py --lfmgr 192.168.0.103\
             --test_duration 60s\
            --polling_interval 5s\
            --upstream_port 1.1.eth2\
            --radio 'radio==wiphy4,stations==1,ssid==axe11000_5g,ssid_pw==lf_axe11000_5g,security==wpa2,\
wifi_mode==0,wifi_settings==wifi_settings,enable_flags==ht160_enable&&wpa2_enable&&80211u_enable&&create_admin_down'\
            --radio 'radio==wiphy5,stations==1,ssid==axe11000_5g,ssid_pw==lf_axe11000_5g,security==wpa2,\
wifi_mode==0,wifi_settings==wifi_settings,enable_flags==ht160_enable&&wpa2_enable&&80211u_enable&&create_admin_down'\
            --radio 'radio==wiphy6,stations==1,ssid==axe11000_5g,ssid_pw==lf_axe11000_5g,security==wpa2,\
wifi_mode==0,wifi_settings==wifi_settings,enable_flags==ht160_enable&&wpa2_enable&&80211u_enable&&create_admin_down'\
            --radio 'radio==wiphy7,stations==1,ssid==axe11000_5g,ssid_pw==lf_axe11000_5g,security==wpa2,\
wifi_mode==0,wifi_settings==wifi_settings,enable_flags==ht160_enable&&wpa2_enable&&80211u_enable&&create_admin_down'\
            --endp_type lf_udp,lf_tcp,mc_udp\
            --rates_are_totals\
            --side_a_min_bps=2000000\
            --side_b_min_bps=3000000\
            --test_rig CT-ID-004\
            --test_tag test_l3\
            --dut_model_num AXE11000\
            --dut_sw_version 3.0.0.4.386_44266\
            --dut_hw_version 1.0\
            --dut_serial_num 123456\
            --tos BX,BE,VI,VO\
            --log_level info\
            --no_cleanup\
            --cleanup_cx


            ./test_l3.py --lfmgr 192.168.0.103\
            --local_lf_report_dir /home/lanforge/html-reports/ct_id_004\
            --test_duration 30s\
            --polling_interval 5s\
            --upstream_port 1.1.eth2\
            --radio 'radio==wiphy4,stations==1,ssid==axe11000_5g,ssid_pw==lf_axe11000_5g,security==wpa2,\
wifi_mode==0,wifi_settings==wifi_settings,enable_flags==ht160_enable&&wpa2_enable&&80211u_enable&&create_admin_down'\
            --radio 'radio==wiphy5,stations==1,ssid==axe11000_5g,ssid_pw==lf_axe11000_5g,security==wpa2,\
wifi_mode==0,wifi_settings==wifi_settings,enable_flags==ht160_enable&&wpa2_enable&&80211u_enable&&create_admin_down'\
            --radio 'radio==wiphy6,stations==1,ssid==axe11000_5g,ssid_pw==lf_axe11000_5g,security==wpa2,\
wifi_mode==0,wifi_settings==wifi_settings,enable_flags==ht160_enable&&wpa2_enable&&80211u_enable&&create_admin_down'\
            --radio 'radio==wiphy7,stations==1,ssid==axe11000_5g,ssid_pw==lf_axe11000_5g,security==wpa2,\
wifi_mode==0,wifi_settings==wifi_settings,enable_flags==ht160_enable&&wpa2_enable&&80211u_enable&&create_admin_down'\
            --endp_type lf_udp,lf_tcp,mc_udp\
            --side_a_min_bps=1000000\
            --side_b_min_bps=0\
            --side_a_min_pdu MTU\
            --side_b_min_pdu MTU\
            --test_rig CT-US-001\
            --test_tag 'TEST_L3_LONGEVITY_ENABLE_FLAGS_2G_W4_W5_W6_W7'\
            --dut_model_num ASUSRT-AX88U\
            --dut_sw_version 3.0.0.4.386_44266\
            --dut_hw_version 1.0\
            --dut_serial_num 12345678


        # Interopt using existing stations
            Interopt testing creating stations
            ./test_l3.py --lfmgr 192.168.91.50\
             --test_duration 60s\
            --polling_interval 5s\
            --upstream_port 1.50.eth2\
            --radio radio==wiphy1,stations==2,ssid==axe11000_5g,ssid_pw==lf_axe11000_5g,security==wpa2,wifi_mode==0,wifi_settings==wifi_settings,enable_flags==ht160_enable&&wpa2_enable\
            --radio radio==wiphy4,stations==1,ssid==axe11000_5g,ssid_pw==lf_axe11000_5g,security==wpa2,wifi_mode==0,wifi_settings==wifi_settings,enable_flags==ht160_enable&&wpa2_enable\
            --radio radio==wiphy5,stations==1,ssid==axe11000_5g,ssid_pw==lf_axe11000_5g,security==wpa2,wifi_mode==0,wifi_settings==wifi_settings,enable_flags==ht160_enable&&wpa2_enable\
            --radio radio==wiphy6,stations==1,ssid==axe11000_5g,ssid_pw==lf_axe11000_5g,security==wpa2,wifi_mode==0,wifi_settings==wifi_settings,enable_flags==ht160_enable&&wpa2_enable\
            --radio radio==wiphy7,stations==1,ssid==axe11000_5g,ssid_pw==lf_axe11000_5g,security==wpa2,wifi_mode==0,wifi_settings==wifi_settings,enable_flags==ht160_enable&&wpa2_enable\
            --endp_type lf_udp,lf_tcp,mc_udp\
            --rates_are_totals\
            --side_a_min_bps=2000000\
            --side_b_min_bps=3000000\
            --test_rig CT-ID-004\
            --test_tag test_l3\
            --dut_model_num AXE11000\
            --dut_sw_version 3.0.0.4.386_44266\
            --dut_hw_version 1.0\
            --dut_serial_num 123456\
            --tos BX,BE,VI,VO\
            --log_level info\
            --no_cleanup\
            --cleanup_cx


           * UDP and TCP bi-directional test, no use of controller.
             ./test_l3.py --mgr 192.168.200.83 --endp_type 'lf_udp,lf_tcp' --upstream_port 1.1.eth1
             --radio "radio==1.1.wiphy0 stations==5 ssid==Netgear2g ssid_pw==lanforge security==wpa2"
             --radio "radio==1.1.wiphy1 stations==1 ssid==Netgear5g ssid_pw==lanforge security==wpa2"
             --test_duration 60s

           * Port resets, chooses random value between min and max
             ./test_l3.py --lfmgr 192.168.200.83 --test_duration 90s --polling_interval 10s --upstream_port eth1
             --radio 'radio==wiphy0,stations==4,ssid==Netgear2g,ssid_pw==lanforge,security==wpa2,reset_port_enable==TRUE,
             reset_port_time_min==10s,reset_port_time_max==20s' --endp_type lf_udp --rates_are_totals --side_a_min_bps=20000
             --side_b_min_bps=300000000

         # Command: (remove carriage returns)
             ./test_l3.py --lfmgr 192.168.200.83 --test_duration 30s --endp_type "lf_tcp,lf_udp" --tos "BK VI" --upstream_port 1.1.eth1
             --radio "radio==1.1.wiphy0 stations==1 ssid==Netgear2g ssid_pw==lanforge security==wpa2"

         # Have the stations continue to run after the completion of the script
             ./test_l3.py --lfmgr 192.168.200.83 --endp_type 'lf_udp,lf_tcp' --tos BK --upstream_port 1.1.eth1
             --radio 'radio==wiphy0 stations==2 ssid==Netgear2g ssid_pw==lanforge security==wpa2' --test_duration 30s
             --polling_interval 5s --side_a_min_bps 256000 --side_b_min_bps 102400000 --no_stop_traffic

         #  Have script use existing stations from previous run where traffic was not stopped and also create new stations and leave traffic running
             ./test_l3.py --lfmgr 192.168.200.83 --endp_type 'lf_udp,lf_tcp' --tos BK --upstream_port 1.1.eth1
             --radio 'radio==wiphy0 stations==2 ssid==Netgear2g ssid_pw==lanforge security==wpa2' --sta_start_offset 1000
             --test_duration 30s --polling_interval 5s --side_a_min_bps 256000 --side_b_min_bps 102400000 --use_existing_station_list
             --existing_station_list '1.1.sta0000,1.1.sta0001,1.1.sta0002' --no_stop_traffic

         # Have script use wifi_settings enable flages  ::  wifi_settings==wifi_settings,enable_flags==(ht160_enable&&wpa2_enable&&80211u_enable&&create_admin_down)
             ./test_l3.py --lfmgr 192.168.200.83 --test_duration 20s --polling_interval 5s --upstream_port 1.1.eth1
             --radio 'radio==1.1.wiphy0,stations==1,ssid==Netgear2g,ssid_pw==lanforge,security==wpa2,\
wifi_mode==0,wifi_settings==wifi_settings,enable_flags==(ht160_enable&&wpa2_enable&&80211u_enable&&create_admin_down)'
             --radio 'radio==1.1.wiphy1,stations==1,ssid==Netgear5g,ssid_pw==lanforge,security==wpa2,\
wifi_mode==0,wifi_settings==wifi_settings,enable_flags==(ht160_enable&&wpa2_enable&&80211u_enable&&create_admin_down)'
             --radio 'radio==1.1.wiphy2,stations==1,ssid==Netgear2g,ssid_pw==lanforge,security==wpa2,\
wifi_mode==0,wifi_settings==wifi_settings,enable_flags==(ht160_enable&&wpa2_enable&&80211u_enable&&create_admin_down)'
             --endp_type lf_udp --rates_are_totals --side_a_min_bps=20000 --side_b_min_bps=300000000
             --test_rig ID_003 --test_tag 'l3_longevity' --dut_model_num GT-AXE11000 --dut_sw_version 3.0.0.4.386_44266
             --dut_hw_version 1.0 --dut_serial_num 12345678 --log_level debug

         # Setting wifi_settings per radio
            ./test_l3.py
            --lfmgr 192.168.100.116
            --local_lf_report_dir /home/lanforge/html-reports/
            --test_duration 15s
            --polling_interval 5s
            --upstream_port eth2
            --radio "radio==wiphy1,stations==4,ssid==asus11ax-5,ssid_pw==hello123,security==wpa2,
wifi_mode==0,wifi_settings==wifi_settings,enable_flags==(ht160_enable&&wpa2_enable&&80211u_enable&&create_admin_down&&ht160_enable)"
            --endp_type lf_udp
            --rates_are_totals
            --side_a_min_bps=20000
            --side_b_min_bps=300000000
            --test_rig CT-US-001
            --test_tag 'test_l3'

         # Example : LAN-1927  WPA2-TLS-Configuration
            ./test_l3.py
             --lfmgr 192.168.0.103
             --test_duration 20s
             --polling_interval 5s
             --upstream_port 1.1.eth2
             --radio 'radio==wiphy1,stations==1,ssid==ax88u_5g,ssid_pw==[BLANK],security==wpa2,\
wifi_settings==wifi_settings,wifi_mode==0,enable_flags==8021x_radius&&80211r_pmska_cache,wifi_extra==key_mgmt&&WPA-EAP!!eap&&TLS!!identity&&testuser!!passwd&&testpasswd!!private_key&&/home/lanforge/client.p12!!ca_cert&&/home/lanforge/ca.pem!!pk_password&&lanforge!!ieee80211w&&Disabled'
             --endp_type lf_udp
             --rates_are_totals
             --side_a_min_bps=256000
             --side_b_min_bps=300000000
             --test_rig ID_003
             --test_tag 'test_l3'
             --dut_model_num GT-AXE11000
             --dut_sw_version 3.0.0.4.386_44266
             --dut_hw_version 1.0
             --dut_serial_num 12345678
             --log_level debug

        # Example : LAN-1927  WPA2-TTLS-Configuration
            ./test_l3.py
             --lfmgr 192.168.0.103
             --test_duration 20s
             --polling_interval 5s
             --upstream_port 1.1.eth2
             --radio 'radio==wiphy1,stations==1,ssid==ax88u_5g,ssid_pw==[BLANK],security==wpa2,\
wifi_settings==wifi_settings,wifi_mode==0,enable_flags==8021x_radius,wifi_extra==key_mgmt&&WPA-EAP!!eap&&TTLS!!identity&&testuser!!passwd&&testpasswd!!ieee80211w&&Disabled'
             --endp_type lf_udp
             --rates_are_totals
             --side_a_min_bps=256000
             --side_b_min_bps=300000000
             --test_rig ID_003
             --test_tag 'test_l3'
             --dut_model_num GT-AXE11000
             --dut_sw_version 3.0.0.4.386_44266
             --dut_hw_version 1.0
             --dut_serial_num 12345678
             --log_level debug


        # Example : LAN-1927  WPA3-TTLS-Configuration
            ./test_l3.py
             --lfmgr 192.168.0.103
             --test_duration 20s
             --polling_interval 5s
             --upstream_port 1.1.eth2
             --radio 'radio==wiphy1,stations==1,ssid==ax88u_5g,ssid_pw==[BLANK],security==wpa3,\
wifi_settings==wifi_settings,wifi_mode==0,enable_flags==8021x_radius,wifi_extra==key_mgmt&&WPA-EAP!!pairwise&&GCMP-256!!group&&GCMP-256!!eap&&TTLS!!identity&&testuser!!passwd&&testpasswd!!ieee80211w&&Required'
             --endp_type lf_ud
             --rates_are_totals
             --side_a_min_bps=256000
             --side_b_min_bps=300000000
             --test_rig ID_003
             --test_tag 'test_l3'
             --dut_model_num GT-AXE11000
             --dut_sw_version 3.0.0.4.386_44266
             --dut_hw_version 1.0
             --dut_serial_num 12345678
             --log_level debug

        # Example : LAN-1927  WPA3-TLS-Configuration
            ./test_l3.py
             --lfmgr 192.168.0.103
             --test_duration 20s
             --polling_interval 5s
             --upstream_port 1.1.eth2
             --radio 'radio==wiphy1,stations==1,ssid==ax88u_5g,ssid_pw==[BLANK],security==wpa3,\
wifi_settings==wifi_settings,wifi_mode==0,enable_flags==8021x_radius&&80211r_pmska_cache,wifi_extra==key_mgmt&&WPA-EAP!!pairwise&&GCMP-256!!group&&GCMP-256!!eap&&TLS!!identity&&testuser!!passwd&&testpasswd!!private_key&&/home/lanforge/client.p12!!ca_cert&&/home/lanforge/ca.pem!!pk_password&&lanforge!!ieee80211w&&Required'
             --endp_type lf_udp
             --rates_are_totals
             --side_a_min_bps=256000
             --side_b_min_bps=300000000
             --test_rig ID_003
             --test_tag 'test_l3'
             --dut_model_num GT-AXE11000
             --dut_sw_version 3.0.0.4.386_44266
             --dut_hw_version 1.0
             --dut_serial_num 12345678
             --log_level debug

        # Example : Wifi 7 2G 802.11bgn-ETH
            ./test_l3.py
             --lfmgr 192.168.101.137
             --test_duration 2m
             --polling_interval 5s
             --upstream_port 1.1.eth2
             --tos BX,BE,VI,VO
             --radio 'radio==1.2.wiphy0,stations==19,ssid==TPink_C672,ssid_pw==19719207,security==wpa2,wifi_settings==wifi_settings,wifi_mode==17,enable_flags==(wpa2_enable&&80211u_enable)'
             --endp_type lf_udp
             --rates_are_totals
             --side_a_min_bps=200000000
             --side_b_min_bps=300000000
             --test_rig CT-US-008
             --test_tag 'test_l3_a7'
             --dut_model_num TP-link
             --dut_sw_version 3.0.0.4.386_44266
             --dut_hw_version 1.0
             --dut_serial_num 12345678
             --log_level debug
             --debug
             --no_cleanup

        # Example : Wifi 7 5G 802.11bgn-ETH
            ./test_l3.py
             --lfmgr 192.168.101.137
             --test_duration 2m
             --polling_interval 5s
             --upstream_port 1.1.eth2
             --tos BX,BE,VI,VO
             --radio 'radio==1.2.wiphy1,stations==19,ssid==TPink_C672_5G,ssid_pw==19719207,security==wpa2,wifi_settings==wifi_settings,wifi_mode==18,enable_flags==(wpa2_enable&&80211u_enable)'
             --endp_type lf_udp
             --rates_are_totals
             --side_a_min_bps=200000000
             --side_b_min_bps=300000000
             --test_rig CT-US-008
             --test_tag 'test_l3_a7'
             --dut_model_num TP-link
             --dut_sw_version 3.0.0.4.386_44266
             --dut_hw_version 1.0
             --dut_serial_num 12345678
             --log_level debug
             --debug
             --no_cleanup

        # Example : Wifi 7 6G 802.11bgn-ETH
            ./test_l3.py
             --lfmgr 192.168.101.137
             --test_duration 2m
             --polling_interval 5s
             --upstream_port 1.1.eth2
             --tos BX,BE,VI,VO
             --radio 'radio==1.2.wiphy2,stations==19,ssid==TPink_C672_6G,ssid_pw==19719207,security==wpa3,wifi_settings==wifi_settings,wifi_mode==19,enable_flags==(use-wpa3&&80211u_enable)'
             --endp_type lf_udp
             --rates_are_totals
             --side_a_min_bps=200000000
             --side_b_min_bps=300000000
             --test_rig CT-US-008
             --test_tag 'test_l3_a7'
             --dut_model_num TP-link
             --dut_sw_version 3.0.0.4.386_44266
             --dut_hw_version 1.0
             --dut_serial_num 12345678
             --log_level debug
             --debug
             --no_cleanup

        # Robot run modes (multicast only, --robot_test):
        #   Per point     (--measurement_mode per_point, default): stop and measure at each point (and rotation) for --test_duration.
        #   Continuous    (--measurement_mode continuous --cycles N): the multicast traffic keeps running the whole time
        #                 the robot drives the route (repeated --cycles times) instead of stopping to measure at each point.
        #   Band steering (--do_bandsteering --cycles N): continuous plus BSSID tracking and the BSSID-change graph.
        #   --rotation is ignored in the continuous and band steering modes.

        # Example : Command Line Interface to run Multicast robo test with Rotations
             ./test_l3.py
             --lfmgr 192.168.207.78
             --test_duration 1m
             --polling_interval 1s
             --upstream_port eth1
             --endp_type mc_udp
             --rates_are_totals
             --side_b_min_bps=10000000
             --test_tag test_l3
             --use_existing_station_list
             --existing_station_list 1.12.wlan0
             --cleanup_cx
             --tos BE
             --test_name Sample_test
             --dowebgui True
             --local_lf_report_dir /home/lanforge/local/interop-webGUI/results/Sample_test
             --robot_test
             --coordinate 21,29
             --rotation "10"
             --robot_ip 192.168.200.179

        # Example : Command Line Interface to run Multicast robo test without Rotations
             ./test_l3.py
             --lfmgr 192.168.207.78
             --test_duration 1m
             --polling_interval 1s
             --upstream_port eth1
             --endp_type mc_udp
             --rates_are_totals
             --side_b_min_bps=10000000
             --test_tag test_l3
             --use_existing_station_list
             --existing_station_list 1.12.wlan0
             --cleanup_cx
             --tos BE
             --test_name Sample_test
             --dowebgui True
             --local_lf_report_dir /home/lanforge/local/interop-webGUI/results/Sample_test
             --robot_test
             --coordinate 21,29
             --robot_ip 192.168.200.179

        # Example : Command Line Interface to run Multicast robo test for bandsteering
        python3 test_l3.py  --lfmgr 192.168.207.78 --test_duration 1m --polling_interval 1s --upstream_port eth1 --endp_type mc_udp --rates_are_totals --side_b_min_bps=10000000 --test_tag test_l3 --cleanup_cx --tos BE --real
        --robot_test --coordinate 10,29 --robot_ip 192.168.200.179 --do_bandsteering --cycles 3 --bssids 94:A6:7E:74:26:33,94:A6:7E:74:26:22

        # Example : Command Line Interface to run Multicast test on real devices with Wi-Fi analysis and background ping
             ./test_l3.py
             --lfmgr 192.168.207.78
             --test_duration 1m
             --polling_interval 5s
             --upstream_port eth1
             --endp_type mc_udp
             --side_b_min_bps=3000000
             --test_tag test_l3
             --cleanup_cx
             --tos BE
             --real
             --device_list 1.10,1.12
             --wifi_analysis
             --enable_bg_ping
             --bg_ping_target 192.168.1.1
             --bg_ping_interval 1

        # Example : Command Line Interface to run Multicast robo test while the robot moves through the points (continuous, no band steering)
        python3 test_l3.py  --lfmgr 192.168.207.78 --polling_interval 1s --upstream_port eth1 --endp_type mc_udp --rates_are_totals --side_b_min_bps=10000000 --test_tag test_l3 --cleanup_cx --tos BE --real
        --robot_test --coordinate 10,29 --robot_ip 192.168.200.179 --measurement_mode continuous --cycles 2

SCRIPT_CLASSIFICATION:  Creation & Runs Traffic

SCRIPT_CATEGORIES:  Performance, Functional,  KPI Generation,  Report Generation

NOTES:

#################################
# Command switches
#################################

--mgr <hostname for where LANforge GUI is running>',default='localhost'
-d  / --test_duration <how long to run>  example --time 5d (5 days) default: 3m options: number followed by d, h, m or s',default='3m'
--tos:  Support different ToS settings: BK | BE | VI | VO | numeric',default="BE"
--debug:  Enable debugging',default=False
-t  / --endp_type <types of traffic> example --endp_type \"lf_udp lf_tcp mc_udp\"  Default: lf_udp , options: lf_udp, lf_udp6, lf_tcp, lf_tcp6, mc_udp, mc_udp6',
                        default='lf_udp', type=valid_endp_types
-u / --upstream_port <cross connect upstream_port> example: --upstream_port eth1',default='eth1')
-o / --outfile <Output file for csv data>", default='longevity_results'

<duration>: number followed by one of the following
d - days
h - hours
m - minutes
s - seconds

<traffic type>:
lf_udp  : IPv4 UDP traffic
lf_tcp  : IPv4 TCP traffic
lf_udp6 : IPv6 UDP traffic
lf_tcp6 : IPv6 TCP traffic
mc_udp  : IPv4 multi cast UDP traffic
mc_udp6 : IPv6 multi cast UDP traffic

<tos>:
BK, BE, VI, VO:  Optional wifi related Tos Settings.  Or, use your preferred numeric values. Cross connects type of service

    * Data 0 (Best Effort, BE): Medium priority queue, medium throughput and delay.
             Most traditional IP data is sent to this queue.
    * Data 1 (Background, BK): Lowest priority queue, high throughput. Bulk data that requires maximum throughput and
             is not time-sensitive is sent to this queue (FTP data, for example).
    * Data 2 (Video, VI): High priority queue, minimum delay. Time-sensitive data such as Video and other streaming
             media are automatically sent to this queue.
    * Data 3 (Voice, VO): Highest priority queue, minimum delay. Time-sensitive data such as Voice over IP (VoIP)
             is automatically sent to this Queue.

<wifi_mode>:
    Input       : Enum Val  : for list ,  telnet <mgr> 4001  , help add_profile

    Wifi_Mode
    Input       : Enum Val  : Shown by nc_show_ports
    <pre options='wifi_mode'>
    AUTO        |  0        #  Best Available
    802.11a     |  1        #  802.11a
    b           |  2        #  802.11b
    g           |  3        #  802.11g
    abg         |  4        #  802.11abg
    abgn        |  5        #  802.11abgn
    bgn         |  6        #  802.11bgn
    bg          |  7        #  802.11bg
    abgnAC      |  8        #  802.11abgn-AC
    anAC        |  9        #  802.11an-AC
    an          | 10        #  802.11an
    bgnAC       | 11        #  802.11bgn-AC
    abgnAX      | 12        #  802.11abgn-AX
                            #     a/b/g/n/AC/AX (dual-band AX) support
    bgnAX       | 13        #  802.11bgn-AX
    anAX        | 14        #  802.11an-AX
    aAX         | 15        #  802.11a-AX (6E disables /n and /ac)
    abgn7       | 16        #  802.11abgn-EHT
                            #     a/b/g/n/AC/AX/EHT (dual-band AX) support
    bgn7        | 17        #  802.11bgn-EHT
    an7         | 18        #  802.11an-EHT
    a7          | 19        #  802.11a-EHT (6E disables /n and /ac)



wifi_settings flags are currently defined as: for list ,  telnet <mgr> 4001  , help add_sta
    wpa_enable           | 0x10         # Enable WPA
    custom_conf          | 0x20         # Use Custom wpa_supplicant config file.
    wep_enable           | 0x200        # Use wpa_supplicant configured for WEP encryption.
    wpa2_enable          | 0x400        # Use wpa_supplicant configured for WPA2 encryption.
    ht40_disable         | 0x800        # Disable HT-40 even if hardware and AP support it.
    scan_ssid            | 0x1000       # Enable SCAN-SSID flag in wpa_supplicant.
    passive_scan         | 0x2000       # Use passive scanning (don't send probe requests).
    disable_sgi          | 0x4000       # Disable SGI (Short Guard Interval).
    lf_sta_migrate       | 0x8000       # OK-To-Migrate (Allow station migration between LANforge radios)
    verbose              | 0x10000      # Verbose-Debug:  Increase debug info in wpa-supplicant and hostapd logs.
    80211u_enable        | 0x20000      # Enable 802.11u (Interworking) feature.
    80211u_auto          | 0x40000      # Enable 802.11u (Interworking) Auto-internetworking feature.  Always enabled currently.
    80211u_gw            | 0x80000      # AP Provides access to internet (802.11u Interworking)
    80211u_additional    | 0x100000     # AP requires additional step for access (802.11u Interworking)
    80211u_e911          | 0x200000     # AP claims emergency services reachable (802.11u Interworking)
    80211u_e911_unauth   | 0x400000     # AP provides Unauthenticated emergency services (802.11u Interworking)
    hs20_enable          | 0x800000     # Enable Hotspot 2.0 (HS20) feature.  Requires WPA-2.
    disable_gdaf         | 0x1000000    # AP:  Disable DGAF (used by HotSpot 2.0).
    8021x_radius         | 0x2000000    # Use 802.1x (RADIUS for AP).
    80211r_pmska_cache   | 0x4000000    # Enable oportunistic PMSKA caching for WPA2 (Related to 802.11r).
    disable_ht80         | 0x8000000    # Disable HT80 (for AC chipset NICs only)
    ibss_mode            | 0x20000000   # Station should be in IBSS mode.
    osen_enable          | 0x40000000   # Enable OSEN protocol (OSU Server-only Authentication)
    disable_roam         | 0x80000000   # Disable automatic station roaming based on scan results.
    ht160_enable         | 0x100000000  # Enable HT160 mode.
    disable_fast_reauth  | 0x200000000  # Disable fast_reauth option for virtual stations.
    mesh_mode            | 0x400000000  # Station should be in MESH mode.
    power_save_enable    | 0x800000000  # Station should enable power-save.  May not work in all drivers/configurations.
    create_admin_down    | 0x1000000000 # Station should be created admin-down.
    wds-mode             | 0x2000000000 # WDS station (sort of like a lame mesh), not supported on ath10k
    no-supp-op-class-ie  | 0x4000000000 # Do not include supported-oper-class-IE in assoc requests.  May work around AP bugs.
    txo-enable           | 0x8000000000 # Enable/disable tx-offloads, typically managed by set_wifi_txo command
    use-wpa3             | 0x10000000000 # Enable WPA-3 (SAE Personal) mode.
    use-bss-transition   | 0x80000000000 # Enable BSS transition.
    disable-twt          | 0x100000000000 # Disable TWT mode
    disable-ofdma        | 0x200000000000 # Disable OFDMA mode
    disable-obss-scan    | 0x400000000000 # Disable OBSS SCAN feature in supplicant.
    ft-roam-over-ds      | 0x800000000000 # Roam over DS when AP supports it.
    rrm-ignore-beacon-req | 0x1000000000000 # Ignore (reject) RRM Beacon measurement request.
    use-owe               | 0x2000000000000 # Enable OWE
    be320-enable          | 0x4000000000000 # Enable 320Mhz mode.
    disable-mlo           | 0x8000000000000 # Disable OFDMA
    ignore-edca           | 0x20000000000000 # Request station to ignore EDCA settings

For wifi_extra_keys syntax :
    telnet <lanforge ip> 4001
    type: help set_wifi_extra
wifi_extra keys:
                key_mgmt  (Key Mangement)
                pairwise  (Pairwise Ciphers)
                group   (Group Ciphers)
                psk     (WPA PSK)
                wep_key
                ca_cert (CA Cert File)
                eap     (EAP Methods) EAP method: MD5, MSCHAPV2, OTP, GTC, TLS, PEAP, TTLS. (note different the GUI no appended EAP-)
                identity    (EAP Identity)
                anonymous_identity  (EAP Anon Identity)
                phase1  (Phase-1)
                phase2  (Phase-2)
                passwd  (EAP Password)
                pin (EAP Pin)
                pac_file    (PAC file)
                private_key (Private Key)
                pk_password (PK Password)
                hessid="00:00:00:00:00:00"
                realm   (Realm)
                client_cert (Client Cert)
                imsi    (IMSI)
                milenage    (Milenage)
                domain  (Domain)
                roaming_consortium  (Consortium)
                venue_group ()
                network_type    (Network Auth)
                ipaddr_type_avail   ()
                network_auth_type ()
                anqp_3gpp_cell_net ()

                ieee80211w :   0,1,2

Multicast traffic :
        Multicast traffic default IGMP Address in the range of 224.0.0.0 to 239.255.255.255,
        so I have provided 224.9.9.9 as IGMP address and IGMP Dest port as 9999 and MIN-IP PORT as 9999.
        these values must be same on the eth1(server side) and client side, then the traffic will run.

===============================================================================
 ** FURTHER INFORMATION **
    Using the layer3_cols flag:

    Currently the output function does not support inputting the columns in layer3_cols the way they are displayed in the GUI. This quirk is under construction. To output
    certain columns in the GUI in your final report, please match the according GUI column display to it's counterpart to have the columns correctly displayed in
    your report.

    GUI Column Display       Layer3_cols argument to type in (to print in report)

    Name                |  'name'
    EID                 |  'eid'
    Run                 |  'run'
    Mng                 |  'mng'
    Script              |  'script'
    Tx Rate             |  'tx rate'
    Tx Rate (1 min)     |  'tx rate (1&nbsp;min)'
    Tx Rate (last)      |  'tx rate (last)'
    Tx Rate LL          |  'tx rate ll'
    Rx Rate             |  'rx rate'
    Rx Rate (1 min)     |  'rx rate (1&nbsp;min)'
    Rx Rate (last)      |  'rx rate (last)'
    Rx Rate LL          |  'rx rate ll'
    Rx Drop %           |  'rx drop %'
    Tx PDUs             |  'tx pdus'
    Tx Pkts LL          |  'tx pkts ll'
    PDU/s TX            |  'pdu/s tx'
    Pps TX LL           |  'pps tx ll'
    Rx PDUs             |  'rx pdus'
    Rx Pkts LL          |  'pps rx ll'
    PDU/s RX            |  'pdu/s tx'
    Pps RX LL           |  'pps rx ll'
    Delay               |  'delay'
    Dropped             |  'dropped'
    Jitter              |  'jitter'
    Tx Bytes            |  'tx bytes'
    Rx Bytes            |  'rx bytes'
    Replays             |  'replays'
    TCP Rtx             |  'tcp rtx'
    Dup Pkts            |  'dup pkts'
    Rx Dup %            |  'rx dup %'
    OOO Pkts            |  'ooo pkts'
    Rx OOO %            |  'rx ooo %'
    RX Wrong Dev        |  'rx wrong dev'
    CRC Fail            |  'crc fail'
    RX BER              |  'rx ber'
    CX Active           |  'cx active'
    CX Estab/s          |  'cx estab/s'
    1st RX              |  '1st rx'
    CX TO               |  'cx to'
    Pattern             |  'pattern'
    Min PDU             |  'min pdu'
    Max PDU             |  'max pdu'
    Min Rate            |  'min rate'
    Max Rate            |  'max rate'
    Send Buf            |  'send buf'
    Rcv Buf             |  'rcv buf'
    CWND                |  'cwnd'
    TCP MSS             |  'tcp mss'
    Bursty              |  'bursty'
    A/B                 |  'a/b'
    Elapsed             |  'elapsed'
    Destination Addr    |  'destination addr'
    Source Addr         |  'source addr'

    Using the port_mgr_cols flag:
         '4way time (us)'
         'activity'
         'alias'
         'anqp time (us)'
         'ap'
         'beacon'
         'bps rx'
         'bps rx ll'
         'bps tx'
         'bps tx ll'
         'bytes rx ll'
         'bytes tx ll'
         'channel'
         'collisions'
         'connections'
         'crypt'
         'cx ago'
         'cx time (us)'
         'device'
         'dhcp (ms)'
         'down'
         'entity id'
         'gateway ip'
         'ip'
         'ipv6 address'
         'ipv6 gateway'
         'key/phrase'
         'login-fail'
         'login-ok'
         'logout-fail'
         'logout-ok'
         'mac'
         'mask'
         'misc'
         'mode'
         'mtu'
         'no cx (us)'
         'noise'
         'parent dev'
         'phantom'
         'port'
         'port type'
         'pps rx'
         'pps tx'
         'qlen'
         'reset'
         'retry failed'
         'rx bytes'
         'rx crc'
         'rx drop'
         'rx errors'
         'rx fifo'
         'rx frame'
         'rx length'
         'rx miss'
         'rx over'
         'rx pkts'
         'rx-rate'
         'sec'
         'signal'
         'ssid'
         'status'
         'time-stamp'
         'tx abort'
         'tx bytes'
         'tx crr'
         'tx errors'
         'tx fifo'
         'tx hb'
         'tx pkts'
         'tx wind'
         'tx-failed %'
         'tx-rate'
         'wifi retries'

    Can't decide what columns to use? You can just use 'all' to select all available columns from both tables.

Toolbox Examples with Custom CX Names:
    Information needed is ssid ssid_pw security
  - Create stations & build cross-connection with custom name 'wlan0':
      python3 py-scripts/test_l3.py --lfmgr 192.168.244.45 --toolbox --create_station --radio "radio==wiphy0 stations==1 ssid==<ssid> ssid_pw== security==wpa2" --build_cxs --upstream_port 1.1.eth1 --cx_names wlan0

  - Build cross-connections with custom names for specific ports:
      python3 py-scripts/test_l3.py --lfmgr 192.168.244.45 --toolbox --build_cxs --upstream_port 1.1.eth1 --ports 1.1.eth2,1.1.eth3 --cx_names cx_eth2,cx_eth3

  - Start specific cross-connections by name:
      python3 py-scripts/test_l3.py --lfmgr 192.168.244.45 --toolbox --start_cx wlan0

  - Stop specific cross-connections by name:
      python3 py-scripts/test_l3.py --lfmgr 192.168.244.45 --toolbox --stop_cx wlan0,cx_eth2

  - Delete specific cross-connections by name:
      python3 py-scripts/test_l3.py --lfmgr 192.168.244.45 --toolbox --del_cx wlan0

STATUS: Functional

VERIFIED_ON: MAY 2025,
             GUI Version:  5.5.1
             Kernel Version: 6.11.12+

LICENSE:
          Free to distribute and modify. LANforge systems must be licensed.
          Copyright (C) 2020-2026 Candela Technologies Inc

INCLUDE_IN_README: False

        ''')
    test_l3_parser = parser.add_argument_group(
        'arguments defined in test_l3.py file')
    # add argument group
    # the local_lf_report_dir is the parent directory of where the results are used with lf_check.py
    test_l3_parser.add_argument('--local_lf_report_dir',
                                help='--local_lf_report_dir override the report path (lanforge/html-reports), primary used when making another directory lanforge/html-report/<test_rig>',
                                default="")
    optional = parser.add_argument_group('Optional arguments to run test_l3.py')

    test_l3_parser.add_argument(
        "--results_dir_name",
        default="test_l3",
        help="the name of the directory that contains the output from the test /lanforge/html-reports/<results_dir_name> default: test_l3")

    test_l3_parser.add_argument(
        "--test_rig",
        default="",
        help="test rig for kpi.csv, testbed that the tests are run on")
    test_l3_parser.add_argument(
        "--test_tag",
        default="",
        help="test tag for kpi.csv,  test specific information to differenciate the test")
    test_l3_parser.add_argument(
        "--dut_hw_version",
        default="",
        help="dut hw version for kpi.csv, hardware version of the device under test")
    test_l3_parser.add_argument(
        "--dut_sw_version",
        default="",
        help="dut sw version for kpi.csv, software version of the device under test")
    test_l3_parser.add_argument(
        "--dut_model_num",
        default="",
        help="dut model for kpi.csv,  model number / name of the device under test")
    test_l3_parser.add_argument(
        "--dut_serial_num",
        default="",
        help="dut serial for kpi.csv, serial number / serial number of the device under test")
    test_l3_parser.add_argument(
        "--test_priority",
        default="",
        help="dut model for kpi.csv,  test-priority is arbitrary number")
    test_l3_parser.add_argument(
        "--test_id",
        default="test l3",
        help="test-id for kpi.csv,  script or test name")
    '''
    Other values that are included in the kpi.csv row.
    short-description : short description of the test
    pass/fail : set blank for performance tests
    numeric-score : this is the value for the y-axis (x-axis is a timestamp),  numeric value of what was measured
    test details : what was measured in the numeric-score,  e.g. bits per second, bytes per second, upload speed, minimum cx time (ms)
    Units : units used for the numeric-scort
    Graph-Group - For the lf_qa.py dashboard

    '''
    test_l3_parser.add_argument(
        '-o',
        '--csv_outfile',
        help="--csv_outfile <Output file for csv data>",
        default="")

    test_l3_parser.add_argument(
        '--tty',
        help='--tty \"/dev/ttyUSB2\" the serial interface to the AP',
        default="")
    test_l3_parser.add_argument(
        '--baud',
        help='--baud \"9600\"  AP baud rate for the serial interface',
        default="9600")
    test_l3_parser.add_argument(
        '--mgr',
        '--lfmgr',
        dest='lfmgr',
        help='--lfmgr <hostname for where LANforge GUI is running>',
        default='localhost')
    test_l3_parser.add_argument(
        '--mgr_port',
        '--lfmgr_port',
        dest='lfmgr_port',
        help='--lfmgr_port <port LANforge GUI HTTP service is running on>',
        default=8080)

    test_l3_parser.add_argument(
        '--test_duration',
        help='--test_duration <how long to run>  example --time 5d (5 days) default: 3m options: number followed by d, h, m or s',
        default='3m')
    test_l3_parser.add_argument(
        '--tos',
        help='--tos:  Support different ToS settings: BK,BE,VI,VO,numeric',
        default="BE")
    test_l3_parser.add_argument(
        '--debug',
        help='--debug this will enable debugging in py-json method',
        action='store_true')
    test_l3_parser.add_argument('--log_level',
                                default=None,
                                help='Set logging level: debug | info | warning | error | critical')

    test_l3_parser.add_argument('--interopt_mode',
                                help="For Interopt continue to try running even if some clients do not get an IP.",
                                action='store_true')

    test_l3_parser.add_argument(
        '-t',
        '--endp_type',
        help=(
            '--endp_type <types of traffic> example --endp_type \"lf_udp lf_tcp mc_udp\" '
            ' Default: lf_udp , options: lf_udp, lf_udp6, lf_tcp, lf_tcp6, mc_udp, mc_udp6'),
        default='lf_udp',
        type=valid_endp_types)
    test_l3_parser.add_argument(
        '-u',
        '--upstream_port',
        help='--upstream_port <cross connect upstream_port> example: --upstream_port eth1',
        default='eth1')
    test_l3_parser.add_argument(
        '--downstream_port',
        help='''--downstream_port <cross connect downstream_port>  for use when downstream is ethernet
        (eth to eth connection) do not use with wifi stations example: --downstream_port eth2''',
        default=None)
    test_l3_parser.add_argument(
        '--polling_interval',
        help="--polling_interval <seconds>",
        default='60s')

    test_l3_parser.add_argument(
        '-r', '--radio',
        action='append',
        nargs=1,
        help=(' --radio'
              ' "radio==<number_of_wiphy stations==<number of stations>'
              ' ssid==<ssid> ssid_pw==<ssid password> security==<security> '
              ' wifi_settings==True wifi_mode==<wifi_mode>'
              ' enable_flags==<enable_flags> '
              ' reset_port_enable==True reset_port_time_min==<min>s'
              ' reset_port_time_max==<max>s" ')
    )
    test_l3_parser.add_argument(
        '-amr',
        '--side_a_min_bps',
        '--upload_min_bps',
        dest='side_a_min_bps',
        help='''--side_a_min_bps, requested downstream min tx rate at stations / client, comma separated list for multiple iterations.  Default 0
                When running with tcp/udp traffic along with mcast , mcast will ignore the upload value''',
        default="0")
    test_l3_parser.add_argument(
        '-amp',
        '--side_a_min_pdu',
        help='--side_a_min_pdu, downstream pdu size, comma separated list for multiple iterations.  Default MTU',
        default="MTU")
    test_l3_parser.add_argument(
        '-bmr',
        '--download_min_bps',
        '--side_b_min_bps',
        '--do',
        dest='side_b_min_bps',
        help='''--side_b_min_bps or --download_min_bps, requested upstream min tx rate, comma separated list for multiple iterations.  Default 256000
                When runnign with tcp/udp and mcast will use this value''',
        default="256000")
    test_l3_parser.add_argument(
        '-bmp',
        '--side_b_min_pdu',
        help='--side_b_min_pdu, upstream pdu size, comma separated list for multiple iterations. Default MTU',
        default="MTU")
    test_l3_parser.add_argument(
        "--rates_are_totals",
        default=False,
        help="Treat configured rates as totals instead of using the un-modified rate for every connection.",
        action='store_true')
    test_l3_parser.add_argument(
        "--multiconn",
        default=1,
        help="Configure multi-conn setting for endpoints.  Default is 1 (auto-helper is enabled by default as well).")

    test_l3_parser.add_argument(
        '--attenuators',
        help='--attenuators,  comma separated list of attenuator module eids:  shelf.resource.atten-serno.atten-idx',
        default="")
    test_l3_parser.add_argument(
        '--atten_vals',
        help='--atten_vals,  comma separated list of attenuator settings in ddb units (1/10 of db)',
        default="")

    test_l3_parser.add_argument(
        "--wait",
        help="Time (in seconds) to pause at end of test",
        type=int,
        default=0)

    test_l3_parser.add_argument('--sta_start_offset', help='Station start offset for building stations',
                                default='0')

    test_l3_parser.add_argument('--no_pre_cleanup', help='Do not pre cleanup stations on start',
                                action='store_true')

    test_l3_parser.add_argument('--no_cleanup', help='Do not cleanup before exit',
                                action='store_true')

    test_l3_parser.add_argument(
        '--cleanup_cx', help='cleanup cx before exit', action='store_true')

    test_l3_parser.add_argument(
        '--csv_data_to_report', help='collected interval data in csv for each cx will be put in report', action='store_true')

    test_l3_parser.add_argument('--no_stop_traffic', help='leave traffic running after the last iteration only; earlier rate/PDU iterations stop before the next configuration',
                                action='store_true')

    test_l3_parser.add_argument('--quiesce_cx', help='--quiesce store true,  allow the cx to drain then stop so as to not have rx drop pkts',
                                action='store_true')

    test_l3_parser.add_argument('--use_existing_station_list', help='--use_station_list ,full eid must be given,'
                                'the script will use stations from the list, no configuration on the list, also prevents pre_cleanup',
                                action='store_true')

    # TODO pass in the station list
    test_l3_parser.add_argument('--existing_station_list',
                                action='append',
                                nargs=1,
                                help='--station_list [list of stations] , use the stations in the list , multiple station lists may be entered')

    # Wait for IP made configurable
    test_l3_parser.add_argument(
        '--wait_for_ip_sec', help='--wait_for_ip_sec <seconds>  default : 120s ', default="120s")

    test_l3_parser.add_argument(
        '--exit_on_ip_acquired', help='--exit_on_ip_acquired store true', action='store_true')

    # logging configuration
    test_l3_parser.add_argument(
        "--lf_logger_config_json",
        help="--lf_logger_config_json <json file> , json configuration of logger")

    test_l3_parser.add_argument(
        '--ap_read', help='--ap_read  flag present enable reading ap', action='store_true')
    test_l3_parser.add_argument("--ap_module", type=str, help="series module")

    test_l3_parser.add_argument(
        '--ap_test_mode', help='--ap_mode ', default=True)

    test_l3_parser.add_argument('--ap_scheme', help="--ap_scheme '/dev/ttyUSB0'", choices=[
                                'serial', 'telnet', 'ssh', 'mux_serial'], default='serial')
    test_l3_parser.add_argument(
        '--ap_serial_port', help="--ap_serial_port '/dev/ttyUSB0'", default='/dev/ttyUSB0')
    test_l3_parser.add_argument(
        '--ap_serial_baud', help="--ap_baud '115200'',  default='115200", default="115200")
    test_l3_parser.add_argument(
        '--ap_ip', help='--ap_ip', default='192.168.50.1')
    test_l3_parser.add_argument(
        '--ap_ssh_port', help='--ap_ssh_port', default='1025')
    test_l3_parser.add_argument(
        '--ap_telnet_port', help='--ap_telnet_port', default='23')
    test_l3_parser.add_argument(
        '--ap_user', help='--ap_user , the user name for the ap, default = lanforge', default='lanforge')
    test_l3_parser.add_argument(
        '--ap_passwd', help='--ap_passwd, the password for the ap default = lanforge', default='lanforge')
    # ASUS interfaces
    test_l3_parser.add_argument(
        '--ap_if_2g', help='--ap_if_2g eth6', default='wl0')
    test_l3_parser.add_argument(
        '--ap_if_5g', help='--ap_if_5g eth7', default='wl1')
    test_l3_parser.add_argument(
        '--ap_if_6g', help='--ap_if_6g eth8', default='wl2')
    test_l3_parser.add_argument(
        '--ap_file', help="--ap_file 'ap_file.txt'", default=None)
    test_l3_parser.add_argument(
        '--ap_band_list', help="--ap_band_list '2g,5g,6g' supported bands", default='2g,5g,6g')
    # WebGUI argumemnts
    test_l3_parser.add_argument(
        '--dowebgui',
        help='--dowebgui True  if running through webgui',
        default=False)
    test_l3_parser.add_argument(
        '--test_name',
        help='Test name when running through webgui'
    )

    test_l3_parser.add_argument(
        '--ssid',
        help='Specify SSID for real clients will be configured only when --config is set to true.'
    )
    test_l3_parser.add_argument(
        '--passwd',
        type=str, nargs='?', const='',
        help='Password for the SSID specified with --ssid; only applicable when --ssid is set.'
    )
    test_l3_parser.add_argument(
        '--security',
        help='Specify the security protocol for the SSID and password (e.g., WPA, WPA2, WPA3)'
    )
    test_l3_parser.add_argument(
        '--device_list',
        action='append',
        help='Specify the Resource IDs for real clients. Accepts a comma-separated list (e.g., 1.11,1.95,1.360).'
    )
    test_l3_parser.add_argument("--expected_passfail_value", help="Specify the expected download rate in Mbps", default=None)
    test_l3_parser.add_argument("--device_csv_name", type=str, help='Specify the csv name to store expected url values', default=None)
    test_l3_parser.add_argument('--file_name', type=str, help='Specify the file name containing group details. Example:file1')
    test_l3_parser.add_argument('--group_name', type=str, help='Specify the groups name that contains a list of devices. Example: group1,group2')
    test_l3_parser.add_argument('--profile_name', type=str, help='specify the profile name')
    test_l3_parser.add_argument("--eap_method", type=str, default='DEFAULT', help="Specify the EAP method for authentication.")
    test_l3_parser.add_argument("--eap_identity", type=str, default='')
    test_l3_parser.add_argument("--ieee8021x", action="store_true", help='Enables 802.1X enterprise authentication for test stations.')
    test_l3_parser.add_argument("--ieee80211u", action="store_true", help='Enables IEEE 802.11u (Hotspot 2.0) support.')
    test_l3_parser.add_argument("--ieee80211w", type=int, default=1, help='Enables IEEE 802.11w (Management Frame Protection) support.')
    test_l3_parser.add_argument("--enable_pkc", action="store_true", help='Enables pkc support.')
    test_l3_parser.add_argument("--bss_transition", action="store_true", help='Enables BSS transition support.')
    test_l3_parser.add_argument("--power_save", action="store_true", help='Enables power-saving features.')
    test_l3_parser.add_argument("--disable_ofdma", action="store_true", help='Disables OFDMA support.')
    test_l3_parser.add_argument("--roam_ft_ds", action="store_true", help='Enables fast BSS transition (FT) support')
    test_l3_parser.add_argument("--key_management", type=str, default='DEFAULT', help='Specify the key management method (e.g., WPA-PSK, WPA-EAP')
    test_l3_parser.add_argument("--pairwise", type=str, default='NA')
    test_l3_parser.add_argument("--private_key", type=str, default='NA', help='Specify EAP private key certificate file.')
    test_l3_parser.add_argument("--ca_cert", type=str, default='NA', help='Specifiy the CA certificate file name')
    test_l3_parser.add_argument("--client_cert", type=str, default='NA', help='Specify the client certificate file name')
    test_l3_parser.add_argument("--pk_passwd", type=str, default='NA', help='Specify the password for the private key')
    test_l3_parser.add_argument("--pac_file", type=str, default='NA', help='Specify the pac file name')
    test_l3_parser.add_argument("--config", action="store_true", help="Specify for configuring the devices")
    test_l3_parser.add_argument("--wait_time", type=int, help='Specify the maximum time to wait for Configuration', default=60)
    test_l3_parser.add_argument("--real", action="store_true", help='For testing on real devies')
    test_l3_parser.add_argument('--wifi_analysis',
                                action='store_true',
                                help='Analyze real-client wifi-msgs (connects/disconnects/scans/association rejections) '
                                     'for the duration of the test and include the results in the modernized '
                                     'multicast report')
    test_l3_parser.add_argument('--get_live_view', help="If true will heatmap will be generated from testhouse automation WebGui ", action='store_true')
    test_l3_parser.add_argument('--total_floors', help="Total floors from testhouse automation WebGui ", default="0")
    test_l3_parser.add_argument('--robot_test', help='To trigger robot test', action='store_true')
    test_l3_parser.add_argument('--robot_ip', type=str, help='IP where Robot server is running')
    test_l3_parser.add_argument('--coordinate', type=str, default=None, help="Provide the coordinates to be placed on heatmap")
    test_l3_parser.add_argument('--rotation', type=str, default=None, help="Provide the rotations involved for each coordinate")
    test_l3_parser.add_argument('--do_bandsteering', help='Enable bandsteering', action='store_true')
    test_l3_parser.add_argument('--measurement_mode', choices=['per_point', 'continuous'], default='per_point',
                                help="Robot measurement mode: 'per_point' stops and measures at each point (and rotation) for --test_duration, "
                                     "'continuous' keeps the multicast traffic running the whole time the robot drives the route "
                                     "(repeated --cycles times, no rotation). --do_bandsteering is continuous plus BSSID tracking")
    test_l3_parser.add_argument('--cycles', type=int, default=1, help='No of times the robot goes through the points in a continuous or band steering run')
    test_l3_parser.add_argument('--bssids', type=str, default='', help='hostname for where Robot server is running')
    test_l3_parser.add_argument("--duration_to_skip", type=int, help='Specify the maximum time in seconds to skip a point if there is an obstacle', default=60)

    parser.add_argument('--help_summary',
                        default=None,
                        action="store_true",
                        help='Show summary of what this script does')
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

    # TOOLBOX ARGS
    optional.add_argument('--toolbox', '--tool_box',
                          dest='toolbox',
                          action='store_true',
                          help='Enable toolbox mode to execute a single building block action and exit immediately.')

    optional.add_argument('--create_station', '--create_stations',
                          dest='create_station',
                          action='store_true',
                          help='Toolbox action: Create stations using specified --radio configuration.')

    optional.add_argument('--ports', '--downstream_ports',
                          dest='ports',
                          nargs='+',
                          default=None,
                          help='Specify target/downstream port EIDs / names (comma or space separated, e.g. "1.1.eth1,1.1.eth2" or "sta0000,sta0001").')

    optional.add_argument('--cx_names', '--cx_name',
                          dest='cx_names',
                          nargs='+',
                          default=None,
                          help='Specify custom cross-connection name(s) when creating cross-connections (comma or space separated, e.g. "wlan0" or "cx_1,cx_2").')

    optional.add_argument('--build_cxs', '--build_cx',
                          dest='build_cxs',
                          action='store_true',
                          help='Toolbox action: Build Layer-3 cross-connections between --upstream_port and --ports for specified --endp_type.')

    optional.add_argument('--stop_cx',
                          nargs='?',
                          const='all',
                          default=None,
                          help='Toolbox action: Stop specified cross-connections (comma-separated list, e.g. "cx_1,cx_2" or "all" [default]).')

    optional.add_argument('--start_cx',
                          nargs='?',
                          const='all',
                          default=None,
                          help='Toolbox action: Start specified cross-connections (comma-separated list, e.g. "cx_1,cx_2" or "all" [default]).')

    optional.add_argument('--del_cx',
                          nargs='?',
                          const='all',
                          default=None,
                          help='Toolbox action: Delete specified cross-connections (comma-separated list, e.g. "cx_1,cx_2" or "all" [default]). Also removes associated endpoints.')

    optional.add_argument('--del_stations',
                          nargs='?',
                          const='all',
                          default=None,
                          help='Toolbox action: Delete specified Wi-Fi stations (comma-separated list, e.g. "sta0000,sta0001" or default: all stations with "sta" prefix).')

    optional.add_argument('--ports_up',
                          nargs='?',
                          const='all',
                          default=None,
                          help='Toolbox action: Set specified stations/ports admin UP (comma-separated list, e.g. "sta0000,sta0001" or default: all stations with "sta" prefix).')

    optional.add_argument('--ports_down',
                          nargs='?',
                          const='all',
                          default=None,
                          help='Toolbox action: Set specified stations/ports admin DOWN (comma-separated list, e.g. "sta0000,sta0001" or default: all stations with "sta" prefix).')

    # Background ping (used alongside --wifi_analysis to build the modernized multicast report),
    # same options as lf_interop_throughput.py
    background_ping = parser.add_argument_group('Background ping')
    background_ping.add_argument('--enable_bg_ping',
                                 action='store_true',
                                 help='Run a ping on the real clients in the background while the multicast test runs and report its statistics at the end of the report')
    background_ping.add_argument('--bg_ping_target',
                                 type=str,
                                 default=None,
                                 help='IP, domain name or LANforge port the background ping should target. Defaults to the upstream port of the test when not given')
    background_ping.add_argument('--bg_ping_interval',
                                 type=float,
                                 default=1,
                                 help='Packet interval of the background ping in seconds. Defaults to 1')

    return parser.parse_args()


def handle_toolbox(args):
    """Execute standalone toolbox actions for LANforge building-block operations.

    Args:
        args: Parsed command line arguments instance.

    Returns:
        bool: True if all toolbox actions succeeded, otherwise False.
    """
    if not args.toolbox:
        return False

    logger.info("Toolbox mode enabled.")
    lf_realm = Realm(lfclient_host=args.lfmgr, lfclient_port=args.lfmgr_port, debug_=args.debug)
    action_performed = False
    action_success = True
    created_stations_session = []

    # Helper function to parse comma/space separated argument lists
    def parse_list(raw_val):
        if not raw_val:
            return []
        if isinstance(raw_val, list):
            items = []
            for item in raw_val:
                cleaned = str(item).replace('[', '').replace(']', '').replace("'", '').replace('"', '').split(',')
                for sub in cleaned:
                    if sub.strip():
                        items.append(sub.strip())
            return items
        return [p.strip() for p in str(raw_val).replace('[', '').replace(']', '').replace("'", '').replace('"', '').split(',') if p.strip()]

    # Action 1: Station Creation (--create_station)
    if getattr(args, 'create_station', False):
        action_performed = True
        logger.info("Toolbox: Creating station(s)...")

        if not args.radio:
            logger.error("Toolbox: --create_station specified, but no --radio configuration provided.")
            action_success = False
        else:
            radios = args.radio if isinstance(args.radio, list) else [args.radio]
            user_offset_specified = getattr(args, 'sta_start_offset', None) is not None
            sta_offset = int(args.sta_start_offset) if user_offset_specified else 0
            total_processed = 0

            existing_all_ports = lf_realm.get_all_ports() or []
            existing_sta_indices = []
            for p in existing_all_ports:
                eid = lf_realm.name_to_eid(p)
                p_name = str(eid[2]) if len(eid) >= 3 else str(p)
                if p_name.startswith('sta'):
                    digits = ''.join(c for c in p_name[3:] if c.isdigit())
                    if digits:
                        existing_sta_indices.append(int(digits))

            # Auto-adjust start offset if user did not specify one and existing stations are found
            if not user_offset_specified and existing_sta_indices:
                next_avail = max(existing_sta_indices) + 1
                if sta_offset < next_avail:
                    logger.info(
                        "Toolbox: Existing station(s) detected on LANforge (e.g. sta%04d). Auto-adjusting start offset from %d to %d to avoid station overwrite collision.",
                        max(existing_sta_indices), sta_offset, next_avail
                    )
                    sta_offset = next_avail

            for radio_ in radios:
                try:
                    radio_info_dict = dict(
                        map(
                            lambda x: x.split('=='),
                            str(radio_).replace('"', '').replace('[', '').replace(']', '').replace("'", "").replace(',', ' ').split()
                        )
                    )
                except Exception as parse_err:
                    logger.error("Toolbox: Failed to parse radio configuration '%s': %s", radio_, parse_err)
                    action_success = False
                    continue

                radio_name = radio_info_dict.get('radio', 'wiphy0')
                num_stations = int(radio_info_dict.get('stations', 1))
                ssid = radio_info_dict.get('ssid', '')
                ssid_pw = radio_info_dict.get('ssid_pw', '[BLANK]')
                security = radio_info_dict.get('security', 'open')
                wifi_mode = radio_info_dict.get('mode', None)

                # Validate radio interface via LANforge JSON API port-type
                r_eid = lf_realm.name_to_eid(radio_name)
                radio_clean = str(r_eid[2]) if len(r_eid) >= 3 else str(radio_name)
                port_type = None
                try:
                    port_info = lf_realm.json_get("/port/1/1/%s?fields=alias,port+type" % radio_clean)
                    if port_info and 'interface' in port_info:
                        port_type = str(port_info['interface'].get('port type', port_info['interface'].get('type', ''))).strip().upper()
                except Exception as p_err:
                    logger.debug("Toolbox: Could not query port type for radio '%s': %s", radio_name, p_err)

                if port_type:
                    # Validate port type returned by LANforge JSON API
                    is_radio_type = any(t in port_type for t in ('RADIO', 'WIFI', 'WIPHY', 'DEV', 'PHY'))
                    is_non_radio = any(t in port_type for t in ('ETH', 'ETHERNET', 'BRIDGE', 'VLAN', 'MACVLAN', 'BOND', 'TUN', 'TAP', 'GRE'))
                    if is_non_radio or not is_radio_type:
                        logger.error(
                            "Toolbox: Port '%s' has port-type '%s' and cannot be used for station creation. Radio interface must be a wireless radio (e.g., WIFI-RADIO).",
                            radio_name, port_type
                        )
                        action_success = False
                        continue
                else:
                    # Fallback to name check if port-type is not returned by JSON API
                    radio_clean_lower = radio_clean.lower()
                    invalid_prefixes = ('eth', 'br', 'macvlan', 'bond', 'vlan', 'lo', 'gre', 'tun', 'tap')
                    if any(radio_clean_lower.startswith(p) for p in invalid_prefixes) or 'eth' in radio_clean_lower:
                        logger.error(
                            "Toolbox: Invalid radio '%s' specified for station creation. Non-wireless interfaces (e.g., eth, bridge, macvlan) cannot be used as radios for station creation.",
                            radio_name
                        )
                        action_success = False
                        continue

                if num_stations <= 0:
                    logger.error("Toolbox: Invalid station count (%d) specified for radio '%s'. Count must be at least 1.", num_stations, radio_name)
                    action_success = False
                    continue

                logger.info(
                    "Toolbox: Creating %d station(s) on radio '%s' (SSID: '%s', Security: '%s', Start Offset: %d)...",
                    num_stations, radio_name, ssid, security, sta_offset
                )

                station_profile = lf_realm.new_station_profile()
                station_profile.lfclient_url = lf_realm.lfclient_url
                station_profile.ssid = ssid
                station_profile.ssid_pass = ssid_pw
                station_profile.security = security
                if wifi_mode is not None:
                    station_profile.mode = wifi_mode

                station_list = LFUtils.portNameSeries(
                    prefix_="sta",
                    start_id_=sta_offset,
                    end_id_=sta_offset + num_stations - 1,
                    padding_number_=10000,
                    radio=radio_name
                )

                # Separate brand new stations from already existing stations to avoid LANforge add_sta overwrite error
                new_stations = []
                already_existing = []
                for sta in station_list:
                    if lf_realm.is_port_exists(sta, existing_all_ports):
                        already_existing.append(sta)
                    else:
                        new_stations.append(sta)

                if already_existing:
                    logger.info("Toolbox: Station(s) %s already exist on LANforge manager. Re-using existing station(s).", already_existing)

                if new_stations:
                    station_profile.use_security(security, ssid, ssid_pw)
                    try:
                        res = station_profile.create(
                            radio=radio_name,
                            sta_names_=new_stations,
                            debug=args.debug,
                            up_=True
                        )
                        if res is False:
                            logger.error("Toolbox: station_profile.create returned failure status for radio '%s'.", radio_name)
                            action_success = False
                    except Exception as create_err:
                        logger.error("Toolbox: Station creation API error on radio '%s': %s", radio_name, create_err)
                        action_success = False

                for sta in station_list:
                    lf_realm.admin_up(sta)
                    created_stations_session.append(sta)

                sta_offset += 1000
                total_processed += num_stations

            if total_processed > 0 and action_success:
                logger.info("Toolbox: Successfully processed %d station(s).", total_processed)
            else:
                action_success = False

        if not action_success:
            logger.error("Toolbox: Station creation action failed. Halting remaining actions.")
            return False

    # Action 2: Layer-3 Cross-Connection Building (--build_cxs / --build_cx)
    if getattr(args, 'build_cxs', False) or getattr(args, 'build_cx', False):
        action_performed = True
        logger.info("Toolbox: Building Layer-3 cross-connection(s)...")
        raw_ports = getattr(args, 'ports', None) or getattr(args, 'downstream_ports', None)
        ports = parse_list(raw_ports) if raw_ports else created_stations_session

        if not ports:
            logger.error("Toolbox: --build_cxs specified, but no --ports/--downstream_ports provided and no stations created in this session.")
            action_success = False
        else:
            upstream_port = getattr(args, 'upstream_port', None)
            existing_ports = lf_realm.get_all_ports()

            if existing_ports is None:
                logger.error("Toolbox: Failed to query ports from LANforge API at %s:%s. Check connection.", args.lfmgr, args.lfmgr_port)
                action_success = False
            elif not upstream_port:
                logger.error("Toolbox: --build_cxs specified, but no --upstream_port provided.")
                action_success = False
            else:
                matched_upstream = lf_realm.is_port_exists(upstream_port, existing_ports)
                if not matched_upstream:
                    logger.error("Toolbox: Specified upstream port '%s' not found on LANforge manager.", upstream_port)
                    action_success = False

                valid_ports = []
                for p in ports:
                    matched_p = lf_realm.is_port_exists(p, existing_ports)
                    if matched_p:
                        valid_ports.append(matched_p)
                    else:
                        logger.error("Toolbox: Specified target port '%s' not found on LANforge manager.", p)
                        action_success = False

                if valid_ports and matched_upstream and action_success:
                    endp_types = args.endp_type if isinstance(args.endp_type, list) else [args.endp_type] if args.endp_type else ["lf_udp"]
                    tos_list = args.tos if isinstance(args.tos, list) else [args.tos] if args.tos else ["BE"]
                    raw_cx_names = getattr(args, 'cx_names', None)
                    parsed_cx_names = parse_list(raw_cx_names)
                    custom_cx_name = parsed_cx_names[0] if parsed_cx_names else None

                    cx_profile = lf_realm.new_l3_cx_profile()
                    cx_profile.host = args.lfmgr
                    cx_profile.port = args.lfmgr_port
                    if custom_cx_name:
                        cx_profile.name_prefix = str(custom_cx_name)

                    min_rate = getattr(args, 'side_a_min_bps', None) or getattr(args, 'rates_a', None) or "256000"
                    min_rate_b = getattr(args, 'side_b_min_bps', None) or getattr(args, 'rates_b', None) or min_rate
                    cx_profile.side_a_min_bps = min_rate
                    cx_profile.side_a_max_bps = min_rate
                    cx_profile.side_b_min_bps = min_rate_b
                    cx_profile.side_b_max_bps = min_rate_b

                    for etype in endp_types:
                        for _tos in tos_list:
                            logger.info("Creating Layer-3 connections for endpoint type: %s, TOS: %s between upstream '%s' and ports %s (CX name prefix: %s)",
                                        etype, _tos, matched_upstream, valid_ports, cx_profile.name_prefix)
                            try:
                                these_cx, these_endp = cx_profile.create(
                                    endp_type=etype,
                                    side_a=valid_ports,
                                    side_b=matched_upstream,
                                    sleep_time=0,
                                    tos=_tos,
                                    add_tos_to_name=True
                                )
                                if not these_cx:
                                    logger.error("Toolbox: Failed to create Layer-3 cross-connections.")
                                    action_success = False
                                else:
                                    logger.info("Created Layer-3 cross-connections: %s", these_cx)
                            except Exception as cx_err:
                                logger.error("Toolbox: Failed to create Layer-3 cross-connections: %s", cx_err)
                                action_success = False

        if not action_success:
            logger.error("Toolbox: Cross-connection building action failed. Halting remaining actions.")
            return False

    # Action 3: Stop Cross Connections (--stop_cx)
    if args.stop_cx is not None:
        action_performed = True
        target_cxs = str(args.stop_cx).strip()
        existing_cxs = lf_realm.get_all_cxs()

        if existing_cxs is None:
            logger.error("Toolbox: Failed to query cross-connections from LANforge API at %s:%s. Check connection.", args.lfmgr, args.lfmgr_port)
            action_success = False
        elif not target_cxs or target_cxs.lower() == 'all':
            logger.info("Toolbox: Stopping all cross-connections ('all')...")
            if not existing_cxs:
                logger.warning("No cross-connections found on LANforge manager to stop.")
            else:
                logger.info("Found %d cross-connection(s): %s", len(existing_cxs), existing_cxs)
                success_count = 0
                for cx_name in existing_cxs:
                    logger.info("Stopping cross-connection '%s'", cx_name)
                    res = lf_realm.stop_cx(cx_name)
                    if res is None or res is False:
                        logger.error("Toolbox: Failed to stop cross-connection '%s'.", cx_name)
                        action_success = False
                    else:
                        success_count += 1
                if action_success:
                    logger.info("Successfully stopped %d cross-connection(s).", success_count)
                else:
                    logger.error("Failed to stop some cross-connections (%d of %d succeeded).", success_count, len(existing_cxs))
        else:
            cx_list = parse_list(target_cxs)
            logger.info("Toolbox: Stopping specified cross-connections: %s", cx_list)
            stopped_count = 0
            for cx_name in cx_list:
                matched_cx = lf_realm.is_cx_exists(cx_name, existing_cxs)
                if matched_cx:
                    logger.info("Stopping cross-connection '%s'", matched_cx)
                    res = lf_realm.stop_cx(matched_cx)
                    if res is None or res is False:
                        logger.error("Toolbox: Failed to stop cross-connection '%s'.", matched_cx)
                        action_success = False
                    else:
                        stopped_count += 1
                else:
                    logger.error("Requested cross-connection '%s' not found on LANforge manager.", cx_name)
                    action_success = False

            if stopped_count == 0 and cx_list:
                logger.error("Failed to stop any requested cross-connections.")
                action_success = False
            elif action_success:
                logger.info("Completed stopping %d cross-connection(s).", stopped_count)
            else:
                logger.error("Completed stopping cross-connections with errors (%d of %d succeeded).", stopped_count, len(cx_list))

        if not action_success:
            logger.error("Toolbox: Stop cross-connections action failed. Halting remaining actions.")
            return False

    # Action 4: Start Cross Connections (--start_cx)
    if args.start_cx is not None:
        action_performed = True
        target_cxs = str(args.start_cx).strip()
        existing_cxs = lf_realm.get_all_cxs()

        if existing_cxs is None:
            logger.error("Toolbox: Failed to query cross-connections from LANforge API at %s:%s. Check connection.", args.lfmgr, args.lfmgr_port)
            action_success = False
        elif not target_cxs or target_cxs.lower() == 'all':
            logger.info("Toolbox: Starting all cross-connections ('all')...")
            if not existing_cxs:
                logger.warning("No cross-connections found on LANforge manager to start.")
            else:
                logger.info("Found %d cross-connection(s): %s", len(existing_cxs), existing_cxs)
                success_count = 0
                for cx_name in existing_cxs:
                    logger.info("Starting cross-connection '%s'", cx_name)
                    res = lf_realm.start_cx(cx_name)
                    if res is None or res is False:
                        logger.error("Toolbox: Failed to start cross-connection '%s'.", cx_name)
                        action_success = False
                    else:
                        success_count += 1
                if action_success:
                    logger.info("Successfully started %d cross-connection(s).", success_count)
                else:
                    logger.error("Failed to start some cross-connections (%d of %d succeeded).", success_count, len(existing_cxs))
        else:
            cx_list = parse_list(target_cxs)
            logger.info("Toolbox: Starting specified cross-connections: %s", cx_list)
            started_count = 0
            for cx_name in cx_list:
                matched_cx = lf_realm.is_cx_exists(cx_name, existing_cxs)
                if matched_cx:
                    logger.info("Starting cross-connection '%s'", matched_cx)
                    res = lf_realm.start_cx(matched_cx)
                    if res is None or res is False:
                        logger.error("Toolbox: Failed to start cross-connection '%s'.", matched_cx)
                        action_success = False
                    else:
                        started_count += 1
                else:
                    logger.error("Requested cross-connection '%s' not found on LANforge manager.", cx_name)
                    action_success = False

            if started_count == 0 and cx_list:
                logger.error("Failed to start any requested cross-connections.")
                action_success = False
            elif action_success:
                logger.info("Completed starting %d cross-connection(s).", started_count)
            else:
                logger.error("Completed starting cross-connections with errors (%d of %d succeeded).", started_count, len(cx_list))

        if not action_success:
            logger.error("Toolbox: Start cross-connections action failed. Halting remaining actions.")
            return False

    # Action 5: Delete Cross Connections (--del_cx)
    if args.del_cx is not None:
        action_performed = True
        target_cxs = str(args.del_cx).strip()
        existing_cxs = lf_realm.get_all_cxs()

        if existing_cxs is None:
            logger.error("Toolbox: Failed to query cross-connections from LANforge API at %s:%s. Check connection.", args.lfmgr, args.lfmgr_port)
            action_success = False
        elif not target_cxs or target_cxs.lower() == 'all':
            logger.info("Toolbox: Deleting all cross-connections ('all')...")
            if not existing_cxs:
                logger.warning("No cross-connections found on LANforge manager to delete.")
            else:
                logger.info("Found %d cross-connection(s) to delete: %s", len(existing_cxs), existing_cxs)
                success_count = 0
                for cx_name in existing_cxs:
                    logger.info("Deleting cross-connection '%s'", cx_name)
                    res1 = lf_realm.rm_cx(cx_name)
                    if res1 is None or res1 is False:
                        logger.error("Toolbox: Failed to delete cross-connection '%s'.", cx_name)
                        action_success = False
                    else:
                        success_count += 1
                if action_success:
                    logger.info("Successfully deleted %d cross-connection(s).", success_count)
                else:
                    logger.error("Failed to delete some cross-connections (%d of %d succeeded).", success_count, len(existing_cxs))
        else:
            cx_list = parse_list(target_cxs)
            logger.info("Toolbox: Deleting specified cross-connections: %s", cx_list)
            deleted_count = 0
            for cx_name in cx_list:
                matched_cx = lf_realm.is_cx_exists(cx_name, existing_cxs)
                if matched_cx:
                    logger.info("Deleting cross-connection '%s'", matched_cx)
                    res1 = lf_realm.rm_cx(matched_cx)
                    if res1 is None or res1 is False:
                        logger.error("Toolbox: Failed to delete cross-connection '%s'.", matched_cx)
                        action_success = False
                    else:
                        deleted_count += 1
                else:
                    logger.info("Requested cross-connection '%s' not found on LANforge manager (already deleted).", cx_name)
                    deleted_count += 1

            if action_success:
                logger.info("Completed deleting %d cross-connection(s).", deleted_count)
            else:
                logger.error("Completed deleting cross-connections with errors (%d of %d succeeded).", deleted_count, len(cx_list))

        if not action_success:
            logger.error("Toolbox: Delete cross-connections action failed. Halting remaining actions.")
            return False

    # Action 6: Delete Stations (--del_stations)
    if getattr(args, 'del_stations', None) is not None:
        action_performed = True
        target_stas = str(args.del_stations).strip()
        existing_stas = lf_realm.get_all_stations()

        if existing_stas is None:
            logger.error("Toolbox: Failed to query stations from LANforge API at %s:%s. Check connection.", args.lfmgr, args.lfmgr_port)
            action_success = False
        elif not target_stas or target_stas.lower() == 'all':
            logger.info("Toolbox: Deleting all station ports...")
            if not existing_stas:
                logger.warning("No station ports found on LANforge manager to delete.")
            else:
                logger.info("Found %d station port(s) to delete: %s", len(existing_stas), existing_stas)
                success_count = 0
                for sta_name in existing_stas:
                    logger.info("Deleting station '%s'", sta_name)
                    lf_realm.admin_down(sta_name)
                    res = lf_realm.rm_port(sta_name, check_exists=False)
                    if res is False or res is None:
                        logger.error("Toolbox: Failed to delete station '%s'.", sta_name)
                        action_success = False
                    else:
                        success_count += 1
                if action_success:
                    logger.info("Successfully deleted %d station port(s).", success_count)
                else:
                    logger.error("Failed to delete some station ports (%d of %d succeeded).", success_count, len(existing_stas))
        else:
            sta_list = parse_list(target_stas)
            logger.info("Toolbox: Deleting specified stations: %s", sta_list)
            deleted_count = 0
            all_ports = lf_realm.get_all_ports() or existing_stas
            for sta_name in sta_list:
                matched_sta = lf_realm.is_port_exists(sta_name, all_ports)
                if matched_sta:
                    logger.info("Deleting station '%s'", matched_sta)
                    lf_realm.admin_down(matched_sta)
                    res = lf_realm.rm_port(matched_sta, check_exists=False)
                    if res is False or res is None:
                        logger.error("Toolbox: Failed to delete station '%s'.", matched_sta)
                        action_success = False
                    else:
                        deleted_count += 1
                else:
                    logger.info("Requested station '%s' not found on LANforge manager (already deleted).", sta_name)
                    deleted_count += 1

            if action_success:
                logger.info("Completed deleting %d station(s).", deleted_count)
            else:
                logger.error("Completed deleting stations with errors (%d of %d succeeded).", deleted_count, len(sta_list))

        if not action_success:
            logger.error("Toolbox: Delete stations action failed. Halting remaining actions.")
            return False

    # Action 7: Ports Admin UP (--ports_up)
    if args.ports_up is not None:
        action_performed = True
        target_ports = str(args.ports_up).strip()
        existing_ports = lf_realm.get_all_ports()

        if existing_ports is None:
            logger.error("Toolbox: Failed to query ports from LANforge API at %s:%s. Check connection.", args.lfmgr, args.lfmgr_port)
            action_success = False
        elif not target_ports or target_ports.lower() == 'all':
            logger.info("Toolbox: Setting all station/wireless ports admin UP...")
            sta_ports = lf_realm.get_all_stations() or []
            if not sta_ports:
                logger.warning("No ports found on LANforge manager to set admin UP.")
            else:
                logger.info("Found %d station/wireless port(s) to set admin UP: %s", len(sta_ports), sta_ports)
                success_count = 0
                for sta_name in sta_ports:
                    logger.info("Setting port '%s' admin UP", sta_name)
                    res = lf_realm.admin_up(sta_name)
                    if res is False or res is None:
                        logger.error("Toolbox: Failed to set port '%s' admin UP.", sta_name)
                        action_success = False
                    else:
                        success_count += 1
                if action_success:
                    logger.info("Successfully set %d station/wireless port(s) admin UP.", success_count)
                else:
                    logger.error("Failed to set some ports admin UP (%d of %d succeeded).", success_count, len(sta_ports))
        else:
            port_list = parse_list(target_ports)
            logger.info("Toolbox: Setting specified ports admin UP: %s", port_list)
            up_count = 0
            for port_name in port_list:
                matched_port = lf_realm.is_port_exists(port_name, existing_ports)
                if matched_port:
                    logger.info("Setting port '%s' admin UP", matched_port)
                    res = lf_realm.admin_up(matched_port)
                    if res is False or res is None:
                        logger.error("Toolbox: Failed to set port '%s' admin UP.", matched_port)
                        action_success = False
                    else:
                        up_count += 1
                else:
                    logger.error("Requested port '%s' not found on LANforge manager.", port_name)
                    action_success = False

            if up_count == 0 and port_list:
                logger.error("Failed to set any requested ports admin UP.")
                action_success = False
            elif action_success:
                logger.info("Completed setting %d port(s) admin UP.", up_count)
            else:
                logger.error("Completed setting ports admin UP with errors (%d of %d succeeded).", up_count, len(port_list))

        if not action_success:
            logger.error("Toolbox: Ports admin UP action failed. Halting remaining actions.")
            return False

    # Action 8: Ports Admin DOWN (--ports_down)
    if args.ports_down is not None:
        action_performed = True
        target_ports = str(args.ports_down).strip()
        existing_ports = lf_realm.get_all_ports()

        if existing_ports is None:
            logger.error("Toolbox: Failed to query ports from LANforge API at %s:%s. Check connection.", args.lfmgr, args.lfmgr_port)
            action_success = False
        elif not target_ports or target_ports.lower() == 'all':
            logger.info("Toolbox: Setting all station/wireless ports admin DOWN...")
            sta_ports = lf_realm.get_all_stations() or []
            if not sta_ports:
                logger.warning("No ports found on LANforge manager to set admin DOWN.")
            else:
                logger.info("Found %d station/wireless port(s) to set admin DOWN: %s", len(sta_ports), sta_ports)
                success_count = 0
                for sta_name in sta_ports:
                    logger.info("Setting port '%s' admin DOWN", sta_name)
                    res = lf_realm.admin_down(sta_name)
                    if res is False or res is None:
                        logger.error("Toolbox: Failed to set port '%s' admin DOWN.", sta_name)
                        action_success = False
                    else:
                        success_count += 1
                if action_success:
                    logger.info("Successfully set %d station/wireless port(s) admin DOWN.", success_count)
                else:
                    logger.error("Failed to set some ports admin DOWN (%d of %d succeeded).", success_count, len(sta_ports))
        else:
            port_list = parse_list(target_ports)
            logger.info("Toolbox: Setting specified ports admin DOWN: %s", port_list)
            down_count = 0
            for port_name in port_list:
                matched_port = lf_realm.is_port_exists(port_name, existing_ports)
                if matched_port:
                    logger.info("Setting port '%s' admin DOWN", matched_port)
                    res = lf_realm.admin_down(matched_port)
                    if res is False or res is None:
                        logger.error("Toolbox: Failed to set port '%s' admin DOWN.", matched_port)
                        action_success = False
                    else:
                        down_count += 1
                else:
                    logger.error("Requested port '%s' not found on LANforge manager.", port_name)
                    action_success = False

            if down_count == 0 and port_list:
                logger.error("Failed to set any requested ports admin DOWN.")
                action_success = False
            elif action_success:
                logger.info("Completed setting %d port(s) admin DOWN.", down_count)
            else:
                logger.error("Completed setting ports admin DOWN with errors (%d of %d succeeded).", down_count, len(port_list))

    # Final Result Evaluation
    if action_performed:
        if action_success:
            logger.info("Toolbox action completed successfully.")
            return True
        else:
            logger.error("Toolbox action failed with errors.")
            return False

    logger.error("Toolbox flag specified, but no valid toolbox action provided.")
    return False


# Starting point for running this from cmd line.
# note: when adding command line delimiters : +,=@
# https://stackoverflow.com/questions/37304799/cross-platform-safe-to-use-command-line-string-separator
#
# Safe to exit in this function, as this should only be called by this script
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
    endp_types = "lf_udp"

    help_summary = '''\
The Layer 3 Traffic Generation Test is designed to test the performance of the
Access Point by running layer 3 TCP and/or UDP Traffic. Layer-3 Cross-Connects represent a stream
of data flowing through the system under test. A Cross-Connect (CX) is composed of two Endpoints,
each of which is associated with a particular Port (physical or virtual interface).

The test will create stations, create CX traffic between upstream port and stations, run traffic
and generate a report.

Toolbox Mode (--toolbox):
Executes standalone, atomic LANforge building-block actions and exits immediately with status code 0 on success or 1 on failure.

Toolbox Actions:
  --create_station       Create stations using specified --radio config
  --build_cxs            Build Layer-3 cross-connections between --upstream_port and --ports (or --downstream_ports)
  --cx_names             Specify custom cross-connection name or prefix (e.g. wlan0, toolbox)
  --start_cx             Start specified cross-connection(s) by name or 'all'
  --stop_cx              Stop specified cross-connection(s) by name or 'all'
  --del_cx               Delete specified cross-connection(s) by name or 'all'
  --del_stations         Delete specified Wi-Fi station ports by name or 'all'
  --ports_up             Set specified ports Admin UP
  --ports_down           Set specified ports Admin DOWN

Examples:
  # Create station & build cross-connection with custom name 'wlan0':
  python3 py-scripts/test_l3.py --lfmgr 192.168.244.45 --toolbox --create_station --radio "radio==wiphy0 stations==1 ssid==<ssid> ssid_pw== security==wpa2" --build_cxs --upstream_port 1.1.eth1 --cx_names wlan0

  # Start, stop, or delete specific cross-connection by name:
  python3 py-scripts/test_l3.py --lfmgr 192.168.244.45 --toolbox --start_cx wlan0
  python3 py-scripts/test_l3.py --lfmgr 192.168.244.45 --toolbox --stop_cx wlan0
  python3 py-scripts/test_l3.py --lfmgr 192.168.244.45 --toolbox --del_cx wlan0
'''
    args = parse_args()

    if args.help_summary:
        print(help_summary)
        exit(0)

    test_name = ""
    ip = ""
    if args.dowebgui:
        logger.info("In webGUI execution")
        if args.dowebgui:
            test_name = args.test_name
            ip = args.lfmgr
            logger.info(" dowebgui %s %s %s", args.dowebgui, test_name, ip)
    if args.iot_test:
        iot_ip = args.iot_ip
        iot_port = args.iot_port
        iot_iterations = args.iot_iterations
        iot_delay = args.iot_delay
        iot_device_list = args.iot_device_list
        iot_testname = args.iot_testname
        iot_increment = args.iot_increment

    # initialize pass / fail
    test_passed = False

    # Configure logging
    logger_config = lf_logger_config.lf_logger_config()

    # set the logger level to debug
    if args.log_level:
        logger_config.set_level(level=args.log_level)

    # lf_logger_config_json will take presidence to changing debug levels
    if args.lf_logger_config_json:
        # logger_config.lf_logger_config_json = "lf_logger_config.json"
        logger_config.lf_logger_config_json = args.lf_logger_config_json
        logger_config.load_lf_logger_config()

    if args.toolbox:
        toolbox_success = handle_toolbox(args)
        sys.exit(0 if toolbox_success else 1)

    validate_args(args)
    endp_input_list = []
    graph_input_list = []
    if args.real:
        endp_input_list, graph_input_list, config_devices, group_device_map = query_real_clients(args)
    # Validate existing station list configuration if specified before starting test
    if not args.use_existing_station_list and args.existing_station_list:
        logger.error("Existing stations specified, but argument \'--use_existing_station_list\' not specified")
        exit(1)
    elif args.use_existing_station_list and not args.existing_station_list:
        logger.error(
            "Argument \'--use_existing_station_list\' specified, but no existing stations provided. See \'--existing_station_list\'")
        exit(1)

    # Gather data for test reporting and KPI generation
    logger.info("Read in command line paramaters")
    interopt_mode = args.interopt_mode

    if args.endp_type:
        endp_types = args.endp_type

    if args.radio:
        radios = args.radio
    else:
        radios = None

    MAX_NUMBER_OF_STATIONS = 1000

    # Lists to help with station creation
    radio_name_list = []
    number_of_stations_per_radio_list = []
    ssid_list = []
    ssid_password_list = []
    ssid_security_list = []
    station_lists = []
    existing_station_lists = []

    # wifi settings configuration
    wifi_mode_list = []
    wifi_enable_flags_list = []

    # optional radio configuration
    reset_port_enable_list = []
    reset_port_time_min_list = []
    reset_port_time_max_list = []

    # wifi extra configuration
    key_mgmt_list = []
    pairwise_list = []
    group_list = []
    psk_list = []
    wep_key_list = []
    ca_cert_list = []
    eap_list = []
    identity_list = []
    anonymous_identity_list = []
    phase1_list = []
    phase2_list = []
    passwd_list = []
    pin_list = []
    pac_file_list = []
    private_key_list = []
    pk_password_list = []
    hessid_list = []
    realm_list = []
    client_cert_list = []
    imsi_list = []
    milenage_list = []
    domain_list = []
    roaming_consortium_list = []
    venue_group_list = []
    network_type_list = []
    ipaddr_type_avail_list = []
    network_auth_type_list = []
    anqp_3gpp_cell_net_list = []
    ieee80211w_list = []
    if args.iot_test:
        if args.iot_iterations > 1:
            thread = threading.Thread(target=trigger_iot, args=(iot_ip, iot_port, iot_iterations, iot_delay, iot_device_list, iot_testname, iot_increment))
            thread.start()
        else:
            total_secs = int(LFCliBase.parse_time(args.test_duration).total_seconds())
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

    logger.debug("Parse radio arguments used for station configuration")
    if radios is not None:
        logger.info("radios {}".format(radios))
        for radio_ in radios:
            radio_keys = ['radio', 'stations', 'ssid', 'ssid_pw', 'security']
            logger.info("radio_dict before format {}".format(radio_))
            radio_info_dict = dict(
                map(
                    lambda x: x.split('=='),
                    str(radio_).replace(
                        '"',
                        '').replace(
                        '[',
                        '').replace(
                        ']',
                        '').replace(
                        "'",
                        "").replace(
                            ",",
                        " ").split()))

            logger.debug("radio_dict {}".format(radio_info_dict))

            for key in radio_keys:
                if key not in radio_info_dict:
                    logger.critical(
                        "missing config, for the {}, all of the following need to be present {} ".format(
                            key, radio_keys))
                    exit(1)

            radio_name_list.append(radio_info_dict['radio'])
            number_of_stations_per_radio_list.append(
                radio_info_dict['stations'])
            ssid_list.append(radio_info_dict['ssid'])
            ssid_password_list.append(radio_info_dict['ssid_pw'])
            ssid_security_list.append(radio_info_dict['security'])

            # check for set_wifi_extra
            # check for wifi_settings
            wifi_extra_keys = ['wifi_extra']
            wifi_extra_found = False
            for wifi_extra_key in wifi_extra_keys:
                if wifi_extra_key in radio_info_dict:
                    logger.info("wifi_extra_keys found")
                    wifi_extra_found = True
                    break

            if wifi_extra_found:
                logger.debug("wifi_extra: {extra}".format(
                    extra=radio_info_dict['wifi_extra']))

                wifi_extra_dict = dict(
                    map(
                        lambda x: x.split('&&'),
                        str(radio_info_dict['wifi_extra']).replace(
                            '"',
                            '').replace(
                            '[',
                            '').replace(
                            ']',
                            '').replace(
                            "'",
                            "").replace(
                            ",",
                            " ").replace(
                            "!!",
                            " "
                        )
                        .split()))

                logger.info("wifi_extra_dict: {wifi_extra}".format(
                    wifi_extra=wifi_extra_dict))

                if 'key_mgmt' in wifi_extra_dict:
                    key_mgmt_list.append(wifi_extra_dict['key_mgmt'])
                else:
                    key_mgmt_list.append('[BLANK]')

                if 'pairwise' in wifi_extra_dict:
                    pairwise_list.append(wifi_extra_dict['pairwise'])
                else:
                    pairwise_list.append('[BLANK]')

                if 'group' in wifi_extra_dict:
                    group_list.append(wifi_extra_dict['group'])
                else:
                    group_list.append('[BLANK]')

                if 'psk' in wifi_extra_dict:
                    psk_list.append(wifi_extra_dict['psk'])
                else:
                    psk_list.append('[BLANK]')

                if 'wep_key' in wifi_extra_dict:
                    wep_key_list.append(wifi_extra_dict['wep_key'])
                else:
                    wep_key_list.append('[BLANK]')

                if 'ca_cert' in wifi_extra_dict:
                    ca_cert_list.append(wifi_extra_dict['ca_cert'])
                else:
                    ca_cert_list.append('[BLANK]')

                if 'eap' in wifi_extra_dict:
                    eap_list.append(wifi_extra_dict['eap'])
                else:
                    eap_list.append('[BLANK]')

                if 'identity' in wifi_extra_dict:
                    identity_list.append(wifi_extra_dict['identity'])
                else:
                    identity_list.append('[BLANK]')

                if 'anonymous' in wifi_extra_dict:
                    anonymous_identity_list.append(
                        wifi_extra_dict['anonymous'])
                else:
                    anonymous_identity_list.append('[BLANK]')

                if 'phase1' in wifi_extra_dict:
                    phase1_list.append(wifi_extra_dict['phase1'])
                else:
                    phase1_list.append('[BLANK]')

                if 'phase2' in wifi_extra_dict:
                    phase2_list.append(wifi_extra_dict['phase2'])
                else:
                    phase2_list.append('[BLANK]')

                if 'passwd' in wifi_extra_dict:
                    passwd_list.append(wifi_extra_dict['passwd'])
                else:
                    passwd_list.append('[BLANK]')

                if 'pin' in wifi_extra_dict:
                    pin_list.append(wifi_extra_dict['pin'])
                else:
                    pin_list.append('[BLANK]')

                if 'pac_file' in wifi_extra_dict:
                    pac_file_list.append(wifi_extra_dict['pac_file'])
                else:
                    pac_file_list.append('[BLANK]')

                if 'private_key' in wifi_extra_dict:
                    private_key_list.append(wifi_extra_dict['private_key'])
                else:
                    private_key_list.append('[BLANK]')

                if 'pk_password' in wifi_extra_dict:
                    pk_password_list.append(wifi_extra_dict['pk_password'])
                else:
                    pk_password_list.append('[BLANK]')

                if 'hessid' in wifi_extra_dict:
                    hessid_list.append(wifi_extra_dict['hessid'])
                else:
                    hessid_list.append("00:00:00:00:00:00")

                if 'realm' in wifi_extra_dict:
                    realm_list.append(wifi_extra_dict['realm'])
                else:
                    realm_list.append('[BLANK]')

                if 'client_cert' in wifi_extra_dict:
                    client_cert_list.append(wifi_extra_dict['client_cert'])
                else:
                    client_cert_list.append('[BLANK]')

                if 'imsi' in wifi_extra_dict:
                    imsi_list.append(wifi_extra_dict['imsi'])
                else:
                    imsi_list.append('[BLANK]')

                if 'milenage' in wifi_extra_dict:
                    milenage_list.append(wifi_extra_dict['milenage'])
                else:
                    milenage_list.append('[BLANK]')

                if 'domain' in wifi_extra_dict:
                    domain_list.append(wifi_extra_dict['domain'])
                else:
                    domain_list.append('[BLANK]')

                if 'roaming_consortium' in wifi_extra_dict:
                    roaming_consortium_list.append(
                        wifi_extra_dict['roaming_consortium'])
                else:
                    roaming_consortium_list.append('[BLANK]')

                if 'venue_group' in wifi_extra_dict:
                    venue_group_list.append(wifi_extra_dict['venue_group'])
                else:
                    venue_group_list.append('[BLANK]')

                if 'network_type' in wifi_extra_dict:
                    network_type_list.append(wifi_extra_dict['network_type'])
                else:
                    network_type_list.append('[BLANK]')

                if 'ipaddr_type_avail' in wifi_extra_dict:
                    ipaddr_type_avail_list.append(
                        wifi_extra_dict['ipaddr_type_avail'])
                else:
                    ipaddr_type_avail_list.append('[BLANK]')

                if 'network_auth_type' in wifi_extra_dict:
                    network_auth_type_list.append(
                        wifi_extra_dict['network_auth_type'])
                else:
                    network_auth_type_list.append('[BLANK]')

                if 'anqp_3gpp_cell_net' in wifi_extra_dict:
                    anqp_3gpp_cell_net_list.append(
                        wifi_extra_dict['anqp_3gpp_cell_net'])
                else:
                    anqp_3gpp_cell_net_list.append('[BLANK]')

                if 'ieee80211w' in wifi_extra_dict:
                    ieee80211w_list.append(wifi_extra_dict['ieee80211w'])
                else:
                    ieee80211w_list.append('Optional')

                '''
                # wifi extra configuration
                key_mgmt_list.append(key_mgmt)
                pairwise_list.append(pairwise)
                group_list.append(group)
                psk_list.append(psk)
                eap_list.append(eap)
                identity_list.append(identity)
                anonymous_identity_list.append(anonymous_identity)
                phase1_list.append(phase1)
                phase2_list.append(phase2)
                passwd_list.append(passwd)
                pin_list.append(pin)
                pac_file_list.append(pac_file)
                private_key_list.append(private)
                pk_password_list.append(pk_password)
                hessid_list.append(hssid)
                realm_list.append(realm)
                client_cert_list.append(client_cert)
                imsi_list.append(imsi)
                milenage_list.append(milenage)
                domain_list.append(domain)
                roaming_consortium_list.append(roaming_consortium)
                venue_group_list.append(venue_group)
                network_type_list.append(network_type)
                ipaddr_type_avail_list.append(ipaddr_type_avail)
                network_auth_type_list.append(network_ath_type)
                anqp_3gpp_cell_net_list.append(anqp_3gpp_cell_net)

                '''
            # no wifi extra for this station
            else:
                key_mgmt_list.append('[BLANK]')
                pairwise_list.append('[BLANK]')
                group_list.append('[BLANK]')
                psk_list.append('[BLANK]')
                # for testing
                # psk_list.append(radio_info_dict['ssid_pw'])
                wep_key_list.append('[BLANK]')
                ca_cert_list.append('[BLANK]')
                eap_list.append('[BLANK]')
                identity_list.append('[BLANK]')
                anonymous_identity_list.append('[BLANK]')
                phase1_list.append('[BLANK]')
                phase2_list.append('[BLANK]')
                passwd_list.append('[BLANK]')
                pin_list.append('[BLANK]')
                pac_file_list.append('[BLANK]')
                private_key_list.append('[BLANK]')
                pk_password_list.append('[BLANK]')
                hessid_list.append("00:00:00:00:00:00")
                realm_list.append('[BLANK]')
                client_cert_list.append('[BLANK]')
                imsi_list.append('[BLANK]')
                milenage_list.append('[BLANK]')
                domain_list.append('[BLANK]')
                roaming_consortium_list.append('[BLANK]')
                venue_group_list.append('[BLANK]')
                network_type_list.append('[BLANK]')
                ipaddr_type_avail_list.append('[BLANK]')
                network_auth_type_list.append('[BLANK]')
                anqp_3gpp_cell_net_list.append('[BLANK]')
                ieee80211w_list.append('Optional')

            # check for wifi_settings
            wifi_settings_keys = ['wifi_settings']
            wifi_settings_found = True
            for key in wifi_settings_keys:
                if key not in radio_info_dict:
                    logger.debug("wifi_settings_keys not enabled")
                    wifi_settings_found = False
                    break

            if wifi_settings_found:
                # Check for additional flags
                if {'wifi_mode', 'enable_flags'}.issubset(
                        radio_info_dict.keys()):
                    logger.debug("wifi_settings flags set")
                else:
                    logger.debug("wifi_settings is present wifi_mode, enable_flags need to be set "
                                 "or remove the wifi_settings or set wifi_settings==False flag on "
                                 "the radio for defaults")
                    exit(1)
                wifi_mode_list.append(radio_info_dict['wifi_mode'])
                enable_flags_str = radio_info_dict['enable_flags'].replace(
                    '(', '').replace(')', '').replace('|', ',').replace('&&', ',')
                enable_flags_list = list(enable_flags_str.split(","))
                wifi_enable_flags_list.append(enable_flags_list)
            else:
                wifi_mode_list.append(0)
                wifi_enable_flags_list.append(
                    ["wpa2_enable", "80211u_enable", "create_admin_down"])
                # 8021x_radius is the same as Advanced/8021x on the gui

            # check for optional radio key , currently only reset is enabled
            # update for checking for reset_port_time_min, reset_port_time_max
            optional_radio_reset_keys = ['reset_port_enable']
            radio_reset_found = True
            for key in optional_radio_reset_keys:
                if key not in radio_info_dict:
                    # logger.debug("port reset test not enabled")
                    radio_reset_found = False
                    break

            if radio_reset_found:
                reset_port_enable_list.append(
                    radio_info_dict['reset_port_enable'])
                reset_port_time_min_list.append(
                    radio_info_dict['reset_port_time_min'])
                reset_port_time_max_list.append(
                    radio_info_dict['reset_port_time_max'])
            else:
                reset_port_enable_list.append(False)
                reset_port_time_min_list.append('0s')
                reset_port_time_max_list.append('0s')

        index = 0
        for (radio_name_, number_of_stations_per_radio_) in zip(
                radio_name_list, number_of_stations_per_radio_list):
            number_of_stations = int(number_of_stations_per_radio_)
            if number_of_stations > MAX_NUMBER_OF_STATIONS:
                logger.critical("number of stations per radio exceeded max of : {}".format(
                    MAX_NUMBER_OF_STATIONS))
                quit(1)
            station_list = LFUtils.portNameSeries(
                prefix_="sta",
                start_id_=0 + index * 1000 + int(args.sta_start_offset),
                end_id_=number_of_stations - 1 + index *
                1000 + int(args.sta_start_offset),
                padding_number_=10000,
                radio=radio_name_)
            station_lists.append(station_list)
            index += 1

    # create a secondary station_list
    if args.use_existing_station_list:
        if args.existing_station_list is not None:
            # these are entered stations
            for existing_sta_list in args.existing_station_list:
                existing_stations = str(existing_sta_list).replace(
                    '"',
                    '').replace(
                    '[',
                    '').replace(
                    ']',
                    '').replace(
                    "'",
                    "").replace(
                        ",",
                    " ").split()

                for existing_sta in existing_stations:
                    existing_station_lists.append(existing_sta)
        else:
            logger.error(
                "--use_station_list set true, --station_list is None Exiting")
            raise Exception(
                "--use_station_list is used in conjunction with a --station_list")

    logger.info("existing_station_lists: {sta}".format(
        sta=existing_station_lists))

    # logger.info("endp-types: %s"%(endp_types))
    ul_rates = args.side_a_min_bps.replace(',', ' ').split()
    dl_rates = args.side_b_min_bps.replace(',', ' ').split()
    ul_pdus = args.side_a_min_pdu.replace(',', ' ').split()
    dl_pdus = args.side_b_min_pdu.replace(',', ' ').split()
    if args.attenuators == "":
        attenuators = []
    else:
        attenuators = args.attenuators.split(",")
    if args.atten_vals == "":
        atten_vals = [-1]
    else:
        atten_vals = args.atten_vals.split(",")

    if len(ul_rates) != len(dl_rates):
        # todo make fill assignable
        logger.info(
            "ul_rates %s and dl_rates %s arrays are of different length will fill shorter list with 256000\n" %
            (len(ul_rates), len(dl_rates)))
    if len(ul_pdus) != len(dl_pdus):
        logger.info(
            "ul_pdus %s and dl_pdus %s arrays are of different lengths will fill shorter list with size AUTO \n" %
            (len(ul_pdus), len(dl_pdus)))

    # True only when every requested endp_type is multicast; a mixed run like "lf_udp,mc_udp"
    # still needs the regular generate_report() for its unicast traffic.
    endp_type_list = args.endp_type.split(',') if args.endp_type else []
    is_multicast_mode = bool(endp_type_list) and all(etype in ["mc_udp", "mc_udp6"] for etype in endp_type_list)

    # Configure reporting
    logger.info("Configuring report")
    report, kpi_csv, csv_outfile = configure_reporting(is_multicast_mode=is_multicast_mode, **vars(args))

    # a continuous robot run keeps the traffic running while the robot moves: it never rotates
    if args.robot_test and args.rotation and (args.do_bandsteering or args.measurement_mode == "continuous"):
        logger.warning("--rotation is ignored in a continuous robot run")
        args.rotation = None

    logger.debug("Configure test object")
    ip_var_test = L3VariableTime(
        endp_types=endp_types,
        args=args,
        tos=args.tos,
        side_b=args.upstream_port,
        side_a=args.downstream_port,
        radio_name_list=radio_name_list,
        number_of_stations_per_radio_list=number_of_stations_per_radio_list,
        ssid_list=ssid_list,
        ssid_password_list=ssid_password_list,
        ssid_security_list=ssid_security_list,
        wifi_mode_list=wifi_mode_list,
        enable_flags_list=wifi_enable_flags_list,
        station_lists=station_lists,
        name_prefix="LT-",
        outfile=csv_outfile,
        reset_port_enable_list=reset_port_enable_list,
        reset_port_time_min_list=reset_port_time_min_list,
        reset_port_time_max_list=reset_port_time_max_list,
        side_a_min_rate=ul_rates,
        side_b_min_rate=dl_rates,
        side_a_min_pdu=ul_pdus,
        side_b_min_pdu=dl_pdus,
        rates_are_totals=args.rates_are_totals,
        mconn=args.multiconn,
        attenuators=attenuators,
        atten_vals=atten_vals,
        number_template="00",
        test_duration=args.test_duration,
        polling_interval=args.polling_interval,
        lfclient_host=args.lfmgr,
        lfclient_port=args.lfmgr_port,
        debug=args.debug,
        kpi_csv=kpi_csv,
        no_cleanup=args.no_cleanup,
        use_existing_station_lists=args.use_existing_station_list,
        existing_station_lists=existing_station_lists,
        wait_for_ip_sec=args.wait_for_ip_sec,
        exit_on_ip_acquired=args.exit_on_ip_acquired,
        ap_read=args.ap_read,
        ap_module=args.ap_module,
        ap_test_mode=args.ap_test_mode,
        ap_ip=args.ap_ip,
        ap_user=args.ap_user,
        ap_passwd=args.ap_passwd,
        ap_scheme=args.ap_scheme,
        ap_serial_port=args.ap_serial_port,
        ap_ssh_port=args.ap_ssh_port,
        ap_telnet_port=args.ap_telnet_port,
        ap_serial_baud=args.ap_serial_baud,
        ap_if_2g=args.ap_if_2g,
        ap_if_5g=args.ap_if_5g,
        ap_if_6g=args.ap_if_6g,
        ap_report_dir="",
        ap_file=args.ap_file,
        ap_band_list=args.ap_band_list.split(','),

        # for webgui execution
        test_name=test_name,
        dowebgui=args.dowebgui,
        ip=ip,
        get_live_view=args.get_live_view,
        total_floors=args.total_floors,
        # for uniformity from webGUI result_dir as variable is used insead of local_lf_report_dir
        result_dir=args.local_lf_report_dir,

        # for Robot execution
        robot_test=args.robot_test,
        robot_ip=args.robot_ip,
        coordinate=args.coordinate,
        rotation=args.rotation,

        do_bandsteering=args.do_bandsteering,
        measurement_mode=args.measurement_mode,
        duration_to_skip=args.duration_to_skip,
        cycles=args.cycles,
        bssids=args.bssids,

        # wifi extra configuration
        key_mgmt_list=key_mgmt_list,
        pairwise_list=pairwise_list,
        group_list=group_list,
        psk_list=psk_list,
        wep_key_list=wep_key_list,
        ca_cert_list=ca_cert_list,
        eap_list=eap_list,
        identity_list=identity_list,
        anonymous_identity_list=anonymous_identity_list,
        phase1_list=phase1_list,
        phase2_list=phase2_list,
        passwd_list=passwd_list,
        pin_list=pin_list,
        pac_file_list=pac_file_list,
        private_key_list=private_key_list,
        pk_password_list=pk_password_list,
        hessid_list=hessid_list,
        realm_list=realm_list,
        client_cert_list=client_cert_list,
        imsi_list=imsi_list,
        milenage_list=milenage_list,
        domain_list=domain_list,
        roaming_consortium_list=roaming_consortium_list,
        venue_group_list=venue_group_list,
        network_type_list=network_type_list,
        ipaddr_type_avail_list=ipaddr_type_avail_list,
        network_auth_type_list=network_auth_type_list,
        anqp_3gpp_cell_net_list=anqp_3gpp_cell_net_list,
        ieee80211w_list=ieee80211w_list,
        interopt_mode=interopt_mode,
        endp_input_list=endp_input_list,
        graph_input_list=graph_input_list,
        real=args.real,
        expected_passfail_value=args.expected_passfail_value,
        device_csv_name=args.device_csv_name,
        group_name=args.group_name
    )

    # Perform pre-test cleanup, if configured to do so
    if args.no_pre_cleanup:
        logger.info("Skipping pre-test cleanup, '--no_pre_cleanup' specified")
    elif args.use_existing_station_list:
        logger.info("Skipping pre-test cleanup, '--use_existing_station_list' specified")
    else:
        logger.info("Performing pre-test cleanup")
        ip_var_test.pre_cleanup()

    # Build test configuration
    logger.info("Building test configuration")
    ip_var_test.build()
    if not ip_var_test.passes():
        logger.critical("Test configuration build failed")
        logger.critical(ip_var_test.get_fail_message())
        exit(1)

    if is_multicast_mode and args.wifi_analysis:
        ip_var_test.start_wifi_analysis(host=args.lfmgr, port=args.lfmgr_port,
                                        device_list=ip_var_test.station_names_list)

    try:
        # Run test
        logger.info("Starting test")
        # Check if this is a robot-based test AND involves multicast traffic types
        if args.robot_test and is_multicast_mode:
            # Continuous robot run (band steering or measurement mode 'continuous')
            if ip_var_test.is_continuous_run:
                ip_var_test.perform_bandsteering()
            else:
                # Otherwise, run standard multicast robot test
                logger.info("Multicast robot test detected")
                ip_var_test.perform_robo()
        else:
            ip_var_test.start(False)

        # Stop ping before the optional manual wait and station shutdown.
        ip_var_test.stop_background_ping()

        if args.wait > 0:
            logger.info(f"Pausing {args.wait} seconds for manual inspection before test conclusion and "
                        "possible traffic stop/post-test cleanup")
            time.sleep(args.wait)

        # Admin down the stations
        if args.no_stop_traffic:
            logger.info("Test complete, '--no_stop_traffic' specified, leaving the last iteration running")
        else:
            if args.quiesce_cx:
                logger.info("Test complete, quiescing traffic")
                ip_var_test.quiesce_cx()
                time.sleep(3)
            else:
                logger.info("Test complete, stopping traffic")
                ip_var_test.stop()

        # Collect Wi-Fi analysis after traffic has stopped.
        if is_multicast_mode and args.wifi_analysis:
            ip_var_test.stop_wifi_analysis()

        # Set DUT information for reporting
        ip_var_test.set_dut_info(
            dut_model_num=args.dut_model_num,
            dut_hw_version=args.dut_hw_version,
            dut_sw_version=args.dut_sw_version,
            dut_serial_num=args.dut_serial_num)
        ip_var_test.set_report_obj(report=report)
        if args.dowebgui:
            ip_var_test.webgui_finalize()
        iot_summary = None
        if args.iot_test and args.iot_testname:
            base = os.path.join("results", args.iot_testname)
            p = os.path.join(base, "iot_summary.json")
            if os.path.exists(p):
                with open(p) as f:
                    iot_summary = json.load(f)
        # Generate and write out test report. Multicast mode gets the modernized report; throughput
        # and unicast modes keep using the existing generic report.
        logger.info("Generating test report")
        if is_multicast_mode and args.robot_test and not ip_var_test.is_continuous_run:
            # Robot per-point run: one results section per coordinate / rotation
            ip_var_test.generate_multicast_report_robo(iot_summary=iot_summary)
        elif is_multicast_mode:
            # Normal and continuous robot (band steering / measurement mode continuous) multicast runs
            ip_var_test.generate_multicast_report(iot_summary=iot_summary)
        elif args.real:
            ip_var_test.generate_report(config_devices, group_device_map, iot_summary=iot_summary)
            ip_var_test.write_report()
        else:
            ip_var_test.generate_report(iot_summary=iot_summary)
            ip_var_test.write_report()

    finally:
        # Also runs when the test fails part way: stop the Wi-Fi monitoring and the background
        # ping (both do nothing if already stopped) and remove the background ping endpoints.
        ip_var_test.stop_wifi_analysis()
        ip_var_test.stop_background_ping()
        ip_var_test.cleanup_background_ping()

    # TODO move to after reporting
    if not ip_var_test.passes():
        logger.warning("Test Ended: There were Failures")
        logger.warning(ip_var_test.get_fail_message())

    if args.no_cleanup:
        logger.info("Skipping post-test cleanup, '--no_cleanup' specified")
    elif args.no_stop_traffic:
        logger.info("Skipping post-test cleanup, '--no_stop_traffic' specified")
    else:
        logger.info("Performing post-test cleanup")
        ip_var_test.cleanup()

    # TODO: This is redundant if '--no_cleanup' is not specified (already taken care of there)
    if args.cleanup_cx:
        logger.info("Performing post-test CX traffic pair cleanup")
        ip_var_test.cleanup_cx()

    if ip_var_test.passes():
        test_passed = True
        logger.info("Full test passed, all connections increased rx bytes")

    # Run WebGUI-specific post test logic
    if args.dowebgui:
        ip_var_test.copy_reports_to_home_dir()

    if test_passed:
        ip_var_test.exit_success()
    else:
        ip_var_test.exit_fail()


if __name__ == "__main__":
    main()
