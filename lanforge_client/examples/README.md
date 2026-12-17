# LANforge API Examples

## Table of Contents

- [Example Scripts](#example-scripts)
- [L3 Toolbox](#l3-toolbox)
  - [Subcommands](#subcommands)
  - [Passing names between steps](#passing-names-between-steps)
  - [Using existing stations](#using-existing-stations)
  - [Admin up / down](#admin-up--down)
  - [Step-by-step example](#step-by-step-example)
  - [Example script](#example-script)
  - [Ping](#ping)
  - [QoS](#qos)
  - [Multicast](#multicast)
  - [Generic commands](#generic-commands)
  - [Port reset](#port-reset)
- [L4 Toolbox](#l4-toolbox)
  - [L4 subcommands](#l4-subcommands)
  - [HTTP](#http)
  - [FTP](#ftp)
  - [L4 example script](#l4-example-script)
- [Supported Functionality](#supported-functionality)

**NOTE:** These examples require the environment variable `LF_SCRIPTS` to exist and point to the LANforge scripts base directory.

For example, to invoke the `query_all_ports.py` script:

```Bash
LF_SCRIPTS=/home/lanforge/scripts ./query_all_ports.py
```

## Example Scripts

| Script                                                             | Purpose                                                                           |
| ------------------------------------------------------------------ | --------------------------------------------------------------------------------- |
| [`lf_l3_toolbox.py`](./lf_l3_toolbox.py)                           | Modular L3 toolbox: create stations/CXs, run, collect CSV (CLI + module).         |
| [`lf_l3_toolbox_example.sh`](./lf_l3_toolbox_example.sh)           | Example shell script chaining `lf_l3_toolbox.py` steps into a test.               |
| [`lf_l3_toolbox_ping_example.sh`](./lf_l3_toolbox_ping_example.sh) | Example ping test: create stations, ping, gather stats to CSV, clean up.          |
| [`lf_l4_toolbox.py`](./lf_l4_toolbox.py)                           | Modular L4 toolbox: HTTP and FTP tests from stations, collect CSV (CLI + module). |
| [`lf_l4_toolbox_example.sh`](./lf_l4_toolbox_example.sh)           | Example L4 test: create a station, HTTP (and optionally FTP) test, CSV, clean up. |
| [`query_all_ports.py`](./query_all_ports.py)                       | Query and display basic port data for all ports.                                  |
| [`query_json_endpoint.py`](./query_json_endpoint.py)               | Query and display data for arbitrary LANforge API JSON endpoints.                 |
| [`query_metrics.py`](./query_metrics/query_metrics.py)             | Query and display data for LANforge ports, CXs, and vAP stations.                 |
| [`query_specific_port.py`](./query_specific_port.py)               | Query and display variable data for a specific port.                              |
| [`query_vap_stations.py`](./query_all_vap_stations.py)             | Query and display stations associated to all LANforge vAPs.                       |
| [`visualize_latency.py`](./visualize_latency.py)                   | Query and visualize latency for a specific endpoint.                              |

## L3 Toolbox

[`lf_l3_toolbox.py`](./lf_l3_toolbox.py) provides Layer-3 building blocks on top of the
LANforge API. Each subcommand performs exactly one step and exits with status 0 on success
or 1 on failure, so you can insert your own logic (reconfigure the AP, load a DB, etc.)
between steps. The same steps are available from Python through the `L3Toolbox` class.

`LF_SCRIPTS` is optional for this script; if unset, the LANforge scripts directory is found
relative to the script.

### Subcommands

| Subcommand        | Purpose                                                                                 |
| ----------------- | --------------------------------------------------------------------------------------- |
| `create_stations` | Create WiFi stations on a radio and wait for an IP address                              |
| `get_stations`    | Use existing stations: find or verify them, optionally wait for IP, write their EIDs    |
| `create_cx`       | Create L3 UDP/TCP cross-connects between an upstream port and stations; `--tos` for QoS |
| `create_generic`  | Create generic cross-connects running any command on each station                       |
| `create_mcast`    | Create a multicast stream: one transmitter, one receiver per station                    |
| `create_ping`     | Create ping (`lfping`) cross-connects, one per station, to a destination IP or port     |
| `start_cx`        | Start cross-connects                                                                    |
| `monitor`         | Sample CX, endpoint and station port stats to CSV for a duration                        |
| `stop_cx`         | Stop cross-connects                                                                     |
| `del_cx`          | Delete cross-connects and their endpoints                                               |
| `del_stations`    | Delete stations                                                                         |
| `stations_up`     | Admin up stations (or any ports); `--wait_ip` waits for an IP address                   |
| `stations_down`   | Admin down stations (or any ports); `--wait` waits until they are down                  |
| `reset_ports`     | Reset stations (disconnect and re-associate); `--wait_ip` waits for an IP address       |
| `list_cx`         | List existing cross-connects and their state                                            |

### Passing names between steps

Each create step can write the names it created to a plain text file, one name per line, using
`--out_file`. The next step reads that file back: any list argument (`--stations`, `--cx`,
`--ports`) accepts either a comma-separated list (`a,b,c`) or `@file`, where `@` means "read the
list from this file".

| Step                            | Reads                                     | Writes (`--out_file`)    |
| ------------------------------- | ----------------------------------------- | ------------------------ |
| `create_stations`               | -                                         | station EIDs             |
| `get_stations`                  | optional `--stations @file`               | station EIDs             |
| `create_cx`                     | `--stations @file`                        | CX names                 |
| `create_ping`                   | `--stations @file`                        | CX names                 |
| `create_generic`                | `--stations @file`                        | CX names                 |
| `create_mcast`                  | `--stations @file`                        | multicast endpoint names |
| `reset_ports`                   | `--stations @file`                        | -                        |
| `start_cx`, `stop_cx`, `del_cx` | `--cx @file`                              | -                        |
| `stations_up`, `stations_down`  | `--stations @file`                        | -                        |
| `monitor`                       | `--cx @file`, optional `--stations @file` | CSV files in `--csv_dir` |
| `del_stations`                  | `--stations @file`                        | -                        |

For example, with 5 stations:

```Bash
$TB create_stations --radio 1.1.wiphy0 --num_stations 5 ... --out_file stations.txt
# stations.txt:
#   1.1.sta0000
#   1.1.sta0001
#   1.1.sta0002
#   1.1.sta0003
#   1.1.sta0004

$TB create_cx --upstream 1.1.eth2 --stations @stations.txt --out_file cxs.txt
# cxs.txt (one CX per station, named <cx_prefix><station>, default prefix l3tb-):
#   l3tb-sta0000
#   ...
#   l3tb-sta0004

$TB start_cx --cx @cxs.txt
$TB monitor  --cx @cxs.txt --stations @stations.txt --duration 30 --csv_dir ./out
```

Other ways to use this:

- The names are also printed to stdout, so a script can capture them instead of using a file,
  e.g. `STAS=$($TB create_stations ... | paste -sd,)`.
- Stations created outside the toolbox (for example by loading a database) can be used with
  `get_stations` instead of `create_stations`; see [Using existing stations](#using-existing-stations).
- The files can be edited between steps; removing a line from `cxs.txt` drops that CX from the
  following steps.

### Using existing stations

`get_stations` replaces `create_stations` as step 1 when the stations already exist. It writes
the same station file, so every later step is unchanged. Stations can be selected by name, or
found from the LANforge port data (port type `WIFI-STA`, parent radio, name prefix):

```Bash
# All WiFi stations on radio wiphy3
$TB get_stations --radio 1.1.wiphy3 --out_file stations.txt

# Stations on resource 1 whose names start with sta00
$TB get_stations --sta_prefix sta00 --out_file stations.txt

# Explicit list; fails if any do not exist
$TB get_stations --stations 1.1.sta0000,1.1.sta0001 --admin_up --out_file stations.txt
```

By default it waits for every station to have an IP address (`--no_wait_ip` to skip) and exits
with status 1 if a station is missing or has no IP. `create_cx` also checks that the stations
and upstream port exist before creating anything.

### Admin up / down

`stations_up` and `stations_down` take the same station file, so a test can take stations down
and bring them back between steps (for example to force a re-association after an AP change).
`ports_up` / `ports_down` (with `--ports`) are aliases and work on any port.

```Bash
$TB stations_down --stations @stations.txt --wait
# ... change the AP ...
$TB stations_up --stations @stations.txt --wait_ip
```

### Step-by-step example

```Bash
TB="./lf_l3_toolbox.py --mgr 192.168.50.103"

# Step 1: create a station and save its EID
$TB create_stations --radio 1.1.wiphy3 --num_stations 1 --ssid ax1800_2g \
    --passwd lf_ax1800_2g --security wpa2 --replace --out_file stations.txt

# Step 2: your own changes to the AP / environment go here

# Step 3: create UDP CXs from the upstream port to the stations
$TB create_cx --upstream 1.1.eth2 --stations @stations.txt \
    --traffic_type lf_udp --rate_down 10M --rate_up 1M --out_file cxs.txt

# Step 4: run traffic and collect 20 seconds of stats to CSV
$TB start_cx --cx @cxs.txt
$TB monitor --cx @cxs.txt --stations @stations.txt --duration 20 --csv_dir ./out --tag run1
$TB stop_cx --cx @cxs.txt

# Optional cleanup
$TB del_cx --cx @cxs.txt
$TB del_stations --stations @stations.txt
```

`monitor` writes `<tag>_cx.csv`, `<tag>_endp.csv` (L3 endpoints), `<tag>_ping.csv` (ping CXs)
and, when `--stations` is given, `<tag>_port.csv` to `--csv_dir`; only files with data are
written. Run `./lf_l3_toolbox.py <subcommand> --help` for all options.

### Example script

[`lf_l3_toolbox_example.sh`](./lf_l3_toolbox_example.sh) chains the steps into a full test:
create a station, run UDP traffic, run a second set of TCP CXs on the same station, write CSV
results to `./l3tb_results`, and clean up. It shows where user-specific logic (such as AP
changes) fits between steps.

```Bash
./lf_l3_toolbox_example.sh [mgr] [upstream] [radio]

# Example: BE200 radio, AX1800 AP upstream on eth2
./lf_l3_toolbox_example.sh 192.168.50.103 1.1.eth2 1.1.wiphy3 2>&1 | tee l3_tool.txt
```

Defaults are `192.168.50.103`, `1.1.eth2` and `1.1.wiphy3`. Edit the SSID and passphrase in the
script to match your AP.

### Ping

`create_ping` creates one ping cross-connect per station. Each runs `lfping` on the station
against `--dest`, which can be an IP address or hostname, or a port EID such as `1.1.eth2`
(its current IP is used). The CX names are saved with `--out_file` like any other CX, so
`start_cx`, `monitor`, `stop_cx` and `del_cx` work on them unchanged. If a CX with the same
name already exists, `create_ping` (like `create_cx`) stops with an error; add `--replace` to
delete and recreate it.

```Bash
$TB create_stations --radio 1.1.wiphy3 --num_stations 1 --ssid ax1800_2g \
    --passwd lf_ax1800_2g --security wpa2 --replace --out_file stations.txt
$TB create_ping --stations @stations.txt --dest 1.1.eth2 --interval 1 --out_file pings.txt
# pings.txt:
#   ping-sta0000
$TB start_cx --cx @pings.txt
$TB monitor --cx @pings.txt --stations @stations.txt --duration 30 --csv_dir ./out --tag ping
$TB stop_cx --cx @pings.txt
$TB del_cx --cx @pings.txt
```

`monitor` writes the ping results to `<tag>_ping.csv`, one row per sample: packets sent and
received (`tx pkts`, `rx pkts`), `dropped`, and from the newest `lfping` line the last RTT
(`rtt_ms`), running `rtt_min_ms` / `rtt_avg_ms` / `rtt_max_ms`, `icmp_seq`, and the line itself
(`last_line`). At the end it logs sent / received / loss and RTT min/avg/max for each ping CX.

Only CSV files that have data are written, so a ping-only run produces `<tag>_ping.csv` and,
with `--stations`, `<tag>_port.csv`. There is no `<tag>_cx.csv`, because LANforge does not
list ping CXs under `/cx`.

[`lf_l3_toolbox_ping_example.sh`](./lf_l3_toolbox_ping_example.sh) runs these steps as a
complete test:

```Bash
./lf_l3_toolbox_ping_example.sh [mgr] [dest] [radio] [num_stations] [duration] [cleanup]

# Example: 1 BE200 station pinging the AX1800 upstream port for 30 seconds, then clean up
./lf_l3_toolbox_ping_example.sh 192.168.50.103 1.1.eth2 1.1.wiphy3 1 30 yes 2>&1 | tee ping.txt
```

### QoS

`create_cx --tos` sets the Type of Service on both endpoints of each CX. Use `BK`, `BE`, `VI`,
`VO`, `Voice`, `Video` (the same names as `test_l3.py`) or a number such as `0xb8`. With several
values, one CX per station per ToS is created and the ToS is added to the CX name:

```Bash
$TB create_cx --upstream 1.1.eth2 --stations @stations.txt --rate_down 5M \
    --tos BK,BE,VI,VO --replace --out_file qos.txt
# qos.txt:
#   l3tb-sta0000-BK
#   l3tb-sta0000-BE
#   l3tb-sta0000-VI
#   l3tb-sta0000-VO
$TB start_cx --cx @qos.txt
$TB monitor --cx @qos.txt --duration 30 --csv_dir ./out --tag qos
$TB stop_cx --cx @qos.txt
```

### Multicast

`create_mcast` creates one multicast transmitter on the upstream port and one receiver per
station, joined to `--group` (default `224.9.9.9`) on `--dest_port` (default `9999`).
LANforge multicast uses endpoints rather than cross-connects; they are named
`<prefix>tx-<upstream port>` and `<prefix>rx-<station>`, and `start_cx`, `monitor`, `stop_cx`
and `del_cx` accept these names. `monitor` writes them to `<tag>_endp.csv` and logs the average
rx / tx rate of each.

```Bash
$TB create_mcast --upstream 1.1.eth2 --stations @stations.txt --rate 5M --replace --out_file mcast.txt
# mcast.txt:
#   mcast-tx-eth2
#   mcast-rx-sta0000
$TB start_cx --cx @mcast.txt
$TB monitor --cx @mcast.txt --duration 30 --csv_dir ./out --tag mcast
$TB stop_cx --cx @mcast.txt
$TB del_cx --cx @mcast.txt
```

`--tos` (one value), `--pkt_size`, `--ttl` and `--mcast_prefix` are also available.

### Generic commands

`create_generic` runs any command on each station as a LANforge generic endpoint, the same
way `create_ping` runs `lfping`. In `--cmd`, `{port}` is replaced by the station's port name
(`sta0000`), `{eid}` by its EID (`1.1.sta0000`) and `{ip}` by its IP address. `monitor` writes
generic results to `<tag>_ping.csv`.

```Bash
$TB create_generic --stations @stations.txt --gen_prefix iperf- \
    --cmd 'iperf3 -c 192.168.50.217 -B {ip} -t 30' --replace --out_file gen.txt
$TB start_cx --cx @gen.txt
$TB monitor --cx @gen.txt --duration 30 --csv_dir ./out --tag gen
$TB stop_cx --cx @gen.txt
```

### Port reset

`reset_ports` resets stations (or any ports) with LANforge `reset_port`: a station disconnects
and re-associates. `--wait_ip` waits until each has an IP address again.

```Bash
$TB reset_ports --stations @stations.txt --wait_ip
```

## L4 Toolbox

[`lf_l4_toolbox.py`](./lf_l4_toolbox.py) provides Layer-4 (HTTP and FTP) building blocks in the
same style as the L3 toolbox: each subcommand performs one step and exits with 0 or 1, names
are passed between steps with `--out_file` and `@file`, and the same steps are available from
Python through the `L4Toolbox` class (which extends `L3Toolbox`). It needs
`lf_l3_toolbox.py` in the same directory.

The station commands (`create_stations`, `get_stations`, `del_stations`, `stations_up`,
`stations_down`, `reset_ports`) are the same as in the L3 toolbox and can be run from
`lf_l4_toolbox.py` too. Browser and video tests are not included yet.

The server is usually a LANforge port such as `1.1.eth2`. HTTP is served by LANforge's nginx
(`/usr/local/lanforge/nginx/html`, which has test files such as `10m.bin`) and FTP by vsftpd
(user `lanforge` / `lanforge` sees `/home/lanforge`). When `--server` is a port EID,
`create_http` / `create_ftp` turn that port's HTTP or FTP service on first; use
`--no_enable_server` to skip this, or `server_services` to turn the services on or off as a
separate step:

```Bash
$TB server_services --port 1.1.eth2 --http on --ftp on
$TB server_services --port 1.1.eth2 --ftp off
```

### L4 subcommands

| Subcommand        | Purpose                                                                                  |
| ----------------- | ---------------------------------------------------------------------------------------- |
| `server_services` | Turn the HTTP (nginx) and/or FTP (vsftpd) service on or off on a LANforge port           |
| `create_http`     | Create one HTTP cross-connect per station (download or upload)                           |
| `create_ftp`      | Create one FTP cross-connect per station (download or upload)                            |
| `start_cx`        | Start L4 cross-connects                                                                  |
| `monitor`         | Sample L4 stats to `<tag>_l4.csv` (and station stats to `<tag>_port.csv`) for a duration |
| `stop_cx`         | Stop L4 cross-connects                                                                   |
| `del_cx`          | Delete L4 cross-connects and their endpoints                                             |
| `list_l4`         | List L4 endpoints with their status, URLs completed and errors                           |

Common options for `create_http` / `create_ftp`: `--server` (port EID, IP or hostname),
`--path`, `--direction dl|ul`, `--requests_per_ten` (URLs per station per 10 minutes; 600 =
one per second), `--max_speed` (rate cap per station, e.g. `5M`), `--timeout_ms`,
`--l4_prefix`, `--cx_names`, `--replace` and `--out_file`. `--url` takes a full LANforge URL
spec instead, e.g. `'dl http://192.168.50.217/10m.bin /dev/null'`.

`monitor` writes one row per sample per CX with `total-urls`, `urls/s`, `bytes-rd`, `bytes-wr`,
`rx rate`, `tx rate`, URL completion time (`uc-avg`, `uc-min`, `uc-max`), `dns-avg`, `fb-avg`
and the error counters (`total-err`, `!conn`, `timeout`, `nf (4xx)`, `bad-url`, ...). At the end
it logs URLs completed, bytes, average rates, URL time and errors for each CX, as a warning if
there were errors or no URLs completed.

### HTTP

```Bash
TB="./lf_l4_toolbox.py --mgr 192.168.50.103"
$TB create_stations --radio 1.1.wiphy3 --num_stations 1 --ssid ax1800_2g \
    --passwd lf_ax1800_2g --security wpa2 --replace --out_file stations.txt
$TB create_http --stations @stations.txt --server 1.1.eth2 --path /10m.bin --replace --out_file http.txt
# http.txt:
#   http-sta0000
$TB start_cx --cx @http.txt
$TB monitor --cx @http.txt --stations @stations.txt --duration 30 --csv_dir ./out --tag http
$TB stop_cx --cx @http.txt
$TB del_cx --cx @http.txt
```

### FTP

Download a file from the server's FTP service, or upload a file that is on the LANforge. The
FTP service on `--server` is turned on automatically, but the file to transfer must already
exist on the LANforge. Create a 10 MB test file there first (run this on the LANforge):

```Bash
dd if=/dev/urandom of=/home/lanforge/large-file.bin bs=1k count=10240
```

Then create the FTP CXs:

```Bash
# download /home/lanforge/large-file.bin
$TB create_ftp --stations @stations.txt --server 1.1.eth2 --path /large-file.bin --replace --out_file ftp.txt

# upload: send /home/lanforge/large-file.bin to the server as /tmp/upload.bin
$TB create_ftp --stations @stations.txt --server 1.1.eth2 --direction ul \
    --path /tmp/upload.bin --local_file /home/lanforge/large-file.bin --replace --out_file ftp_ul.txt
```

Then `start_cx`, `monitor`, `stop_cx` and `del_cx` with `--cx @ftp.txt` as for HTTP.

### L4 example script

[`lf_l4_toolbox_example.sh`](./lf_l4_toolbox_example.sh) runs a complete L4 test: create a
station, run an HTTP download test, optionally an FTP download test, write CSV results to
`./l4tb_results`, and clean up.

```Bash
./lf_l4_toolbox_example.sh [mgr] [server] [radio] [duration] [ftp] [cleanup]

# Example: BE200 station, HTTP only, 30 seconds, clean up
./lf_l4_toolbox_example.sh 192.168.50.103 1.1.eth2 1.1.wiphy3 30 no yes 2>&1 | tee l4.txt

# Example: HTTP and FTP
./lf_l4_toolbox_example.sh 192.168.50.103 1.1.eth2 1.1.wiphy3 30 yes yes 2>&1 | tee l4.txt
```

The FTP test (`[ftp]` = `yes`, default `no`) downloads `/home/lanforge/large-file.bin`, so
create that file on the LANforge first:

```Bash
dd if=/dev/urandom of=/home/lanforge/large-file.bin bs=1k count=10240
```

## Supported Functionality

Status as of 2026-12-13. "Tested" means run against a LANforge system (5.5.4) with a BE200
station on an AX1800 AP.

### lf_l3_toolbox.py (Layer 3)

| Area            | Commands                                                                                                  | Tested                        |
| --------------- | --------------------------------------------------------------------------------------------------------- | ----------------------------- |
| Stations        | `create_stations`, `get_stations` (use existing), `del_stations`                                          | Yes                           |
| Admin up / down | `stations_up`, `stations_down` (aliases `ports_up`, `ports_down`)                                         | Not yet                       |
| Port reset      | `reset_ports` (re-associate, optionally wait for IP)                                                      | Yes                           |
| UDP / TCP       | `create_cx` with `lf_udp`, `lf_tcp`, `lf_udp6`, `lf_tcp6`                                                 | UDP yes; TCP and IPv6 not yet |
| QoS             | `create_cx --tos BK,BE,VI,VO,Voice,Video` or a number (one CX per ToS)                                    | Yes                           |
| Multicast       | `create_mcast` (one transmitter, one receiver per station)                                                | Yes                           |
| Ping            | `create_ping` (`lfping` to an IP or port)                                                                 | Yes                           |
| Generic         | `create_generic --cmd '...'` (any command on each station)                                                | Yes                           |
| Run and collect | `start_cx`, `stop_cx`, `del_cx`, `list_cx`, `monitor` (`_cx`, `_endp`, `_ping`, `_port` CSVs and summary) | Yes                           |

Example scripts: `lf_l3_toolbox_example.sh` (UDP then TCP), `lf_l3_toolbox_ping_example.sh`.

### lf_l4_toolbox.py (Layer 4)

| Area            | Commands                                                                                                       | Tested  |
| --------------- | -------------------------------------------------------------------------------------------------------------- | ------- |
| Stations        | Same as L3 (handled by `lf_l3_toolbox.py`)                                                                     | As L3   |
| Server services | `server_services` (HTTP / FTP on or off on a port); also done automatically by `create_http` / `create_ftp`    | Not yet |
| HTTP            | `create_http` (download or upload, request rate, speed cap, https)                                             | Not yet |
| FTP             | `create_ftp` (download or upload, user and password)                                                           | Not yet |
| Run and collect | `start_cx`, `stop_cx`, `del_cx`, `list_l4`, `monitor` (`_l4` CSV with URLs, bytes, rates, URL time and errors) | Not yet |

Example script: `lf_l4_toolbox_example.sh`.

### Common to both

- Each command performs one step and exits with 0 on success or 1 on failure.
- Names are passed between steps with `--out_file` and `@file`.
- `--replace` deletes and recreates stations, CXs or endpoints that already exist.
- Every command has `--help` with a description of each option, plus `--help_summary`.
- The same steps are available from Python (`L3Toolbox`, `L4Toolbox`).

### Not supported yet

- Browser and video tests (Layer 4).
