#!/bin/bash
# Test the WANLink toolbox features not covered by lf_wanlink_toolbox_example.sh:
#
#   1. drops        --drop_freq 1% gives about 1% random drops, even if LANforge's
#                   Drop-Xth flag was left on (e.g. from the GUI): on LANforge 5.5.4
#                   that flag stops all drops, so --drop_freq turns it off.  Then
#                   --drop_freq 0 stops the drops.
#   2. pcap         capture packets on the WANLink endpoints, one directory per
#                   endpoint on the LANforge (check the files there afterwards)
#   3. --kernel_mode  recreate the WANLink in kernel mode; checks list_wl reports
#                   kernel mode and that traffic still passes
#
# Uses the same virtual setup as lf_wanlink_toolbox_example.sh (no cabling):
#   rd0a ----- rd0b ==== WANLink wltf ==== rd1b ----- rd1a
# with UDP traffic well below the WANLink speed, so the only drops are the ones
# being tested.
#
# Usage: ./lf_wanlink_toolbox_features_example.sh [mgr] [duration] [pcap_dir] [cleanup]
#   duration  seconds per test (default 20)
#   pcap_dir  capture directory on the LANforge (default /home/lanforge/wltf_pcap)
#   cleanup   "yes" to delete the CX, WANLink and redirect devices at the end (default yes)
set -e

MGR=${1:-192.168.50.103}
DURATION=${2:-20}
PCAP_DIR=${3:-/home/lanforge/wltf_pcap}
CLEANUP=${4:-yes}
OUT=./wltf_results
DIR="$(dirname "$0")"
TB="$DIR/lf_wanlink_toolbox.py --mgr $MGR"
L3="$DIR/lf_l3_toolbox.py --mgr $MGR"
WL="--name wltf --port_a 1.1.rd0b --port_b 1.1.rd1b --speed 100M --latency 10 --drop_freq 0"
mkdir -p "$OUT"
RESULTS=()

trap 'echo "step failed; stopping traffic"; $L3 stop_cx --cx @"$OUT/cx.txt" 2>/dev/null; $TB stop_cx --cx @"$OUT/wl.txt" 2>/dev/null' ERR

# check_drop <csv> <nth>: drop % of each WANLink endpoint should be about 100/nth (100 = 1%)
check_drop() {
    python3 - "$1" "$2" <<'EOF'
import csv, sys
path, nth = sys.argv[1], float(sys.argv[2])
last = {}
for row in csv.DictReader(open(path)):
    last[row["name"]] = row
want = 100.0 / nth
ok = True
for name, r in sorted(last.items()):
    rx, dropped = float(r.get("rx pkts") or 0), float(r.get("dropped") or 0)
    pct = 100.0 * dropped / rx if rx else 0.0
    good = rx > 0 and abs(pct - want) <= max(0.2 * want, 0.05)
    ok &= good
    print(f"  {name}: rx={rx:g} dropped={dropped:g} -> {pct:.2f}% (want about {want:.2f}%)"
          f"  {'ok' if good else 'NOT OK'}")
sys.exit(0 if ok else 1)
EOF
}

# ----- setup -----------------------------------------------------------------
$TB create_test_ports
$TB create_wanlink $WL --replace --out_file "$OUT/wl.txt"
$L3 create_cx --upstream 1.1.rd0a --stations 1.1.rd1a --traffic_type lf_udp \
    --rate_down 5M --rate_up 5M --cx_prefix wltf- --replace --out_file "$OUT/cx.txt"
$TB start_cx --cx @"$OUT/wl.txt"
$L3 start_cx --cx @"$OUT/cx.txt"
sleep 3

# ----- 1. random drops, with Drop-Xth cleared ------------------------------
echo "=== 1. --drop_freq 1% (with Drop-Xth left on beforehand) ==="
# set_flag <endp> <0|1>: DropXthPkt straight through the API, as the GUI's Drop-Xth box would
set_flag() {
    curl -s -X POST -H 'Content-Type: application/json' "http://$MGR:8080/cli-json/set_endp_flag" \
        -d "{\"name\":\"$1\",\"flag\":\"DropXthPkt\",\"val\":\"$2\"}" > /dev/null
}
set_flag wltf-A 1
set_flag wltf-B 1
$TB set_impairment --cx @"$OUT/wl.txt" --drop_freq 1%
$TB monitor --cx @"$OUT/wl.txt" --duration "$DURATION" --csv_dir "$OUT" --tag drop_1pct
if check_drop "$OUT/drop_1pct_wl_endp.csv" 100; then
    RESULTS+=("PASS  --drop_freq 1% drops about 1% (Drop-Xth cleared)")
else
    RESULTS+=("FAIL  --drop_freq 1% did not drop about 1% (see $OUT/drop_1pct_wl_endp.csv)")
fi
$TB set_impairment --cx @"$OUT/wl.txt" --drop_freq 0
$TB monitor --cx @"$OUT/wl.txt" --duration 10 --csv_dir "$OUT" --tag drop_off
if python3 -c "
import csv, sys
last = {r['name']: r for r in csv.DictReader(open('$OUT/drop_off_wl_endp.csv'))}
sys.exit(0 if last and all(float(r.get('dropped') or 0) == 0 and float(r.get('rx pkts') or 0) > 0
                           for r in last.values()) else 1)"; then
    RESULTS+=("PASS  no drops after --drop_freq 0")
else
    RESULTS+=("FAIL  still dropping after --drop_freq 0 (see $OUT/drop_off_wl_endp.csv)")
fi

# ----- 2. packet capture -----------------------------------------------------
echo "=== 2. pcap into $PCAP_DIR/wltf-A and $PCAP_DIR/wltf-B ==="
if $TB pcap --cx @"$OUT/wl.txt" --capture on --dir "$PCAP_DIR"; then
    sleep 10
    $TB pcap --cx @"$OUT/wl.txt" --capture off
    RESULTS+=("CHECK pcap: started $(date '+%H:%M:%S') on this machine; look for new files in $PCAP_DIR/wltf-A and $PCAP_DIR/wltf-B")
else
    RESULTS+=("FAIL  pcap --capture on was rejected")
fi

# ----- 3. kernel mode --------------------------------------------------------
echo "=== 3. --kernel_mode ==="
$L3 stop_cx --cx @"$OUT/cx.txt"
$TB create_wanlink $WL --kernel_mode --replace --out_file "$OUT/wl.txt"
$TB start_cx --cx @"$OUT/wl.txt"
$L3 start_cx --cx @"$OUT/cx.txt"
sleep 3
LIST=$($TB list_wl)
echo "$LIST"
echo "  LANforge /wl reports:"
curl -s "http://$MGR:8080/wl/wltf?fields=name,state,k-m" || true
echo
$L3 monitor --cx @"$OUT/cx.txt" --duration "$DURATION" --csv_dir "$OUT" --tag kernel
if echo "$LIST" | grep -E "^wltf " | grep -qiE "kernel-mode=(true|yes|1)\b"; then
    RESULTS+=("PASS  kernel mode reported by list_wl")
else
    RESULTS+=("FAIL  list_wl does not show kernel mode for wltf (see output above; check the GUI messages for a kernel-mode warning)")
fi
if python3 -c "
import csv, sys
rows = [r for r in csv.DictReader(open('$OUT/kernel_cx.csv')) if r.get('state', '').lower() == 'run']
a = sum(float(r.get('bps rx a') or 0) for r in rows) / len(rows) if rows else 0
b = sum(float(r.get('bps rx b') or 0) for r in rows) / len(rows) if rows else 0
print(f'  kernel mode traffic: rx A={a/1e6:.2f} Mbps  rx B={b/1e6:.2f} Mbps (sent 5 Mbps each way)')
sys.exit(0 if a > 4e6 and b > 4e6 else 1)"; then
    RESULTS+=("PASS  traffic passes the kernel-mode WANLink")
else
    RESULTS+=("FAIL  little or no traffic through the kernel-mode WANLink (see $OUT/kernel_cx.csv)")
fi

# ----- stop, cleanup ---------------------------------------------------------
$L3 stop_cx --cx @"$OUT/cx.txt"
$TB stop_cx --cx @"$OUT/wl.txt"
trap - ERR
if [ "$CLEANUP" = "yes" ]; then
    $L3 del_cx --cx @"$OUT/cx.txt"
    $TB del_cx --cx @"$OUT/wl.txt"
    $TB del_test_ports
fi

echo
echo "===== results ====="
printf '%s\n' "${RESULTS[@]}"
echo "CSV files in $OUT"
