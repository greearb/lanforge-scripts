#!/bin/bash
# Example: chain lf_l3_toolbox.py building blocks into a test.
#
# Each step is a separate call, so you can put your own logic between them
# (reconfigure the AP, change attenuation, load a DB, ...).
# Steps pass state through plain files: stations.txt and cxs.txt.
#
# Usage: ./lf_l3_toolbox_example.sh [mgr] [upstream] [radio]
set -e

MGR=${1:-192.168.50.103}
UPSTREAM=${2:-1.1.eth2}   # AX1800 upstream; use 1.1.eth1 for the TP-Link
RADIO=${3:-1.1.wiphy3}    # BE200; wiphy0=2g, wiphy1=5g, wiphy2=6g (mt7996)
OUT=./l3tb_results
TB="$(dirname "$0")/lf_l3_toolbox.py --mgr $MGR"
mkdir -p "$OUT"

# Step 1: create clients.  To use stations that already exist, replace this with e.g.
#   $TB get_stations --radio "$RADIO" --out_file "$OUT/stations.txt"
$TB create_stations --radio "$RADIO" --num_stations 1 \
    --ssid ax1800_2g --passwd lf_ax1800_2g --security wpa2 --bandwidth AUTO --replace \
    --out_file "$OUT/stations.txt"

# Step 2: make changes to your AP / environment here
# e.g. ssh admin@ap 'set channel 6'

# Step 3: create L3 CXs on the same clients
$TB create_cx --upstream "$UPSTREAM" --stations @"$OUT/stations.txt" \
    --traffic_type lf_udp --rate_down 10M --rate_up 1M --replace \
    --out_file "$OUT/cxs.txt"

# Step 4: run the CXs for 30 seconds, collecting CSV data
$TB start_cx --cx @"$OUT/cxs.txt"
$TB monitor --cx @"$OUT/cxs.txt" --stations @"$OUT/stations.txt" \
    --duration 30 --csv_dir "$OUT" --tag udp_run
$TB stop_cx --cx @"$OUT/cxs.txt"

# Step 5: run another set of CXs (TCP) on the same stations
$TB create_cx --upstream "$UPSTREAM" --stations @"$OUT/stations.txt" \
    --traffic_type lf_tcp --rate_down 50M --cx_prefix l3tb-tcp- --replace \
    --out_file "$OUT/cxs_tcp.txt"
$TB start_cx --cx @"$OUT/cxs_tcp.txt"
$TB monitor --cx @"$OUT/cxs_tcp.txt" --duration 30 --csv_dir "$OUT" --tag tcp_run
$TB stop_cx --cx @"$OUT/cxs_tcp.txt"

# Step 6: report generation -- process the CSVs in $OUT with your own tools

# Optional cleanup
$TB del_cx --cx @"$OUT/cxs.txt"
$TB del_cx --cx @"$OUT/cxs_tcp.txt"
$TB del_stations --stations @"$OUT/stations.txt"
echo "CSV results in $OUT"
