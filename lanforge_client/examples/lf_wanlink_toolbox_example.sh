#!/bin/bash
# Example: WANLink impairment test with real traffic through it, built from
# lf_wanlink_toolbox.py and lf_l3_toolbox.py steps.  No cabling needed.
#
#   rd0a ----- rd0b ==== WANLink wltb ==== rd1b ----- rd1a
#   10.40.40.1     (redirect pairs; the WANLink impairs rd0b <-> rd1b)     10.40.40.2
#
#   1. create two virtual redirect-device pairs (rd0a<->rd0b, rd1a<->rd1b)
#   2. create the WANLink on rd0b <-> rd1b
#   3. create a UDP CX rd0a <-> rd1a sending RATE each way; it must cross the WANLink
#   4. three profiles, each collecting WANLink and L3 stats to CSV at the same time:
#        50ms         10 Mbps both ways, 50 ms, 0.1% loss
#        200ms        200 ms, jitter 40 ms on 10% of packets, B->A capped at 8 Mbps
#        passthrough  no impairment (baseline)
#   5. stop, optional cleanup
#
# RATE is a little above the caps, so the L3 rx rates show the caps (about 10 and 8 Mbps).
# Keep the overload moderate: the two directions carry each other's ARP replies, and a
# direction dropping most of its packets (e.g. 20M into a 2M cap) also drops ARP, so the
# OTHER direction's sender loses its ARP entry and stops sending.  The
# L3 latency shows the added delay, and the WANLink CSV shows its drops.
#
# Usage: ./lf_wanlink_toolbox_example.sh [mgr] [duration] [rate] [cleanup]
#   rate     UDP rate sent each way, K/M/G allowed (default 12M)
#   cleanup  "yes" to delete the CX, WANLink and redirect devices at the end (default yes)
set -e

MGR=${1:-192.168.50.103}
DURATION=${2:-30}
RATE=${3:-12M}
CLEANUP=${4:-yes}
OUT=./wltb_results
DIR="$(dirname "$0")"
TB="$DIR/lf_wanlink_toolbox.py --mgr $MGR"
L3="$DIR/lf_l3_toolbox.py --mgr $MGR"
mkdir -p "$OUT"

# Stop traffic if a step fails, so nothing is left running
trap 'echo "step failed; stopping traffic"; $L3 stop_cx --cx @"$OUT/cx.txt" 2>/dev/null; $TB stop_cx --cx @"$OUT/wl.txt" 2>/dev/null' ERR

# Run WANLink and L3 monitors at the same time for one profile
collect() {
    local tag=$1
    $L3 monitor --cx @"$OUT/cx.txt" --duration "$DURATION" --csv_dir "$OUT" --tag "$tag" &
    local l3pid=$!
    $TB monitor --cx @"$OUT/wl.txt" --duration "$DURATION" --csv_dir "$OUT" --tag "$tag"
    wait $l3pid
}

# Step 1: virtual test ports (reused if they exist)
$TB create_test_ports

# Step 2: WANLink on the b-sides: 10 Mbps, 50 ms, 0.1% loss both ways
$TB create_wanlink --name wltb --port_a 1.1.rd0b --port_b 1.1.rd1b \
    --speed 10M --latency 50 --drop_freq 0.1% --replace --out_file "$OUT/wl.txt"

# Step 3: UDP traffic rd0a <-> rd1a, RATE each way (CX name: wltb-rd1a)
$L3 create_cx --upstream 1.1.rd0a --stations 1.1.rd1a --traffic_type lf_udp \
    --rate_down "$RATE" --rate_up "$RATE" --cx_prefix wltb- --replace --out_file "$OUT/cx.txt"

# Step 4: run the profiles
$TB start_cx --cx @"$OUT/wl.txt"
$L3 start_cx --cx @"$OUT/cx.txt"
sleep 3   # let traffic settle
collect 50ms

$TB set_impairment --cx @"$OUT/wl.txt" --latency 200 --max_jitter 40 --jitter_freq 10% --speed_b 8M
collect 200ms

$TB passthrough --cx @"$OUT/wl.txt" --mode on
collect passthrough
$TB passthrough --cx @"$OUT/wl.txt" --mode off

# Step 5: stop, optional cleanup
$L3 stop_cx --cx @"$OUT/cx.txt"
$TB stop_cx --cx @"$OUT/wl.txt"
$TB list_wl
trap - ERR
if [ "$CLEANUP" = "yes" ]; then
    $L3 del_cx --cx @"$OUT/cx.txt"
    $TB del_cx --cx @"$OUT/wl.txt"
    $TB del_test_ports
fi
echo "CSV results in $OUT: <profile>_cx.csv / _endp.csv (L3), <profile>_wl.csv / _wl_endp.csv (WANLink)"
