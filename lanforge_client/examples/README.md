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

**NOTE:** These examples require the environment variable `LF_SCRIPTS` to exist and point to the LANforge scripts base directory.

For example, to invoke the `query_all_ports.py` script:

```Bash
LF_SCRIPTS=/home/lanforge/scripts ./query_all_ports.py
```

## Example Scripts

| Script                                                             | Purpose                                                                   |
| ------------------------------------------------------------------ | ------------------------------------------------------------------------- |
| [`lf_l3_toolbox.py`](./lf_l3_toolbox.py)                           | Modular L3 toolbox: create stations/CXs, run, collect CSV (CLI + module). |
| [`lf_l3_toolbox_example.sh`](./lf_l3_toolbox_example.sh)           | Example shell script chaining `lf_l3_toolbox.py` steps into a test.       |
| [`lf_l3_toolbox_ping_example.sh`](./lf_l3_toolbox_ping_example.sh) | Example ping test: create stations, ping, gather stats to CSV, clean up.  |
| [`query_all_ports.py`](./query_all_ports.py)                       | Query and display basic port data for all ports.                          |
| [`query_json_endpoint.py`](./query_json_endpoint.py)               | Query and display data for arbitrary LANforge API JSON endpoints.         |
| [`query_metrics.py`](./query_metrics/query_metrics.py)             | Query and display data for LANforge ports, CXs, and vAP stations.         |
| [`query_specific_port.py`](./query_specific_port.py)               | Query and display variable data for a specific port.                      |
| [`query_vap_stations.py`](./query_all_vap_stations.py)             | Query and display stations associated to all LANforge vAPs.               |
| [`visualize_latency.py`](./visualize_latency.py)                   | Query and visualize latency for a specific endpoint.                      |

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
