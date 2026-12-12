#!/bin/bash
# Example: ping test built from lf_l3_toolbox.py steps.
#
#   1. create N stations (names saved to stations.txt)
#   2. create one ping CX per station (names saved to pings.txt)
#   3. start the pings
#   4. gather stats for DURATION seconds (CSV in $OUT)
#   5. stop, and optionally clean up
#
# Each step reads the names the previous step saved, so you can put your own
# logic between steps (reconfigure the AP, etc.).
#
# Usage: ./lf_l3_toolbox_ping_example.sh [mgr] [dest] [radio] [num_stations] [duration] [cleanup]
#   dest     what to ping: a port EID (its IP is used) or an IP address
#   cleanup  "yes" to delete the ping CXs and stations at the end (default yes)
set -e

MGR=${1:-192.168.50.103}
DEST=${2:-1.1.eth2}       # AX1800 upstream port; or an IP such as 192.168.50.1
RADIO=${3:-1.1.wiphy3}    # BE200; wiphy0=2g, wiphy1=5g, wiphy2=6g (mt7996)
NUM=${4:-1}               # BE200 supports 1 station per radio
DURATION=${5:-30}
CLEANUP=${6:-yes}
OUT=./l3tb_ping_results
TB="$(dirname "$0")/lf_l3_toolbox.py --mgr $MGR"
mkdir -p "$OUT"

# Step 1: create the stations.  To use stations that already exist, replace with e.g.
#   $TB get_stations --radio "$RADIO" --out_file "$OUT/stations.txt"
$TB create_stations --radio "$RADIO" --num_stations "$NUM" \
    --ssid ax1800_2g --passwd lf_ax1800_2g --security wpa2 --replace \
    --out_file "$OUT/stations.txt"

# (your own changes to the AP / environment can go here)

# Step 2: one ping CX per station, pinging $DEST once a second
$TB create_ping --stations @"$OUT/stations.txt" --dest "$DEST" --interval 1 --replace \
    --out_file "$OUT/pings.txt"

# Step 3: start the pings
$TB start_cx --cx @"$OUT/pings.txt"

# Step 4: gather stats; writes ping_ping.csv and ping_port.csv
$TB monitor --cx @"$OUT/pings.txt" --stations @"$OUT/stations.txt" \
    --duration "$DURATION" --csv_dir "$OUT" --tag ping

# Step 5: stop, then optional cleanup
$TB stop_cx --cx @"$OUT/pings.txt"
if [ "$CLEANUP" = "yes" ]; then
    $TB del_cx --cx @"$OUT/pings.txt"
    $TB del_stations --stations @"$OUT/stations.txt"
fi
echo "CSV results in $OUT"
