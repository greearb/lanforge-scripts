#!/bin/bash
# Example: Layer-4 HTTP and FTP test built from lf_l4_toolbox.py steps.
#
#   1. create a station (EID saved to stations.txt)
#   2. HTTP download test: create, start, monitor to CSV, stop
#   3. FTP download test on the same station (if FTP is enabled on the server port)
#   4. optional cleanup
#
# The server is a LANforge port: HTTP is served by LANforge's nginx, FTP by vsftpd.
# create_http / create_ftp turn the port's HTTP / FTP service on automatically.
#
# Usage: ./lf_l4_toolbox_example.sh [mgr] [server] [radio] [duration] [ftp] [cleanup]
#   server   port EID (its IP is used) or IP of the HTTP/FTP server
#   ftp      "yes" to also run the FTP test (default no)
#   cleanup  "yes" to delete the CXs and the station at the end (default yes)
set -e

MGR=${1:-192.168.50.103}
SERVER=${2:-1.1.eth2}     # AX1800 upstream port, also the HTTP/FTP server
RADIO=${3:-1.1.wiphy3}    # BE200
DURATION=${4:-30}
FTP=${5:-no}
CLEANUP=${6:-yes}
OUT=./l4tb_results
TB="$(dirname "$0")/lf_l4_toolbox.py --mgr $MGR"
mkdir -p "$OUT"

# Step 1: station.  To use stations that already exist, replace with e.g.
#   $TB get_stations --radio "$RADIO" --out_file "$OUT/stations.txt"
$TB create_stations --radio "$RADIO" --num_stations 1 \
    --ssid ax1800_2g --passwd lf_ax1800_2g --security wpa2 --replace \
    --out_file "$OUT/stations.txt"

# (your own changes to the AP / environment can go here)

# Step 2: HTTP: download 10m.bin from the server's nginx, once a second per station
$TB create_http --stations @"$OUT/stations.txt" --server "$SERVER" --path /10m.bin \
    --requests_per_ten 600 --replace --out_file "$OUT/http.txt"
$TB start_cx --cx @"$OUT/http.txt"
$TB monitor --cx @"$OUT/http.txt" --stations @"$OUT/stations.txt" \
    --duration "$DURATION" --csv_dir "$OUT" --tag http
$TB stop_cx --cx @"$OUT/http.txt"

# Step 3: FTP download (needs /home/lanforge/large-file.bin on the server)
if [ "$FTP" = "yes" ]; then
    $TB create_ftp --stations @"$OUT/stations.txt" --server "$SERVER" --path /large-file.bin \
        --replace --out_file "$OUT/ftp.txt"
    $TB start_cx --cx @"$OUT/ftp.txt"
    $TB monitor --cx @"$OUT/ftp.txt" --duration "$DURATION" --csv_dir "$OUT" --tag ftp
    $TB stop_cx --cx @"$OUT/ftp.txt"
fi

# Step 4: optional cleanup
if [ "$CLEANUP" = "yes" ]; then
    $TB del_cx --cx @"$OUT/http.txt"
    [ "$FTP" = "yes" ] && $TB del_cx --cx @"$OUT/ftp.txt"
    $TB del_stations --stations @"$OUT/stations.txt"
fi
echo "CSV results in $OUT"
