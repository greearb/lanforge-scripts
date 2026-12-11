# LANforge API Examples

## Table of Contents

- [Example Scripts](#example-scripts)
- [L3 Toolbox](#l3-toolbox)
  - [Subcommands](#subcommands)
  - [Passing names between steps](#passing-names-between-steps)
  - [Step-by-step example](#step-by-step-example)
  - [Example script](#example-script)
  - [Not yet supported: ping](#not-yet-supported-ping)

**NOTE:** These examples require the environment variable `LF_SCRIPTS` to exist and point to the LANforge scripts base directory.

For example, to invoke the `query_all_ports.py` script:

```Bash
LF_SCRIPTS=/home/lanforge/scripts ./query_all_ports.py
```

## Example Scripts

| Script                                                 | Purpose                                                           |
| ------------------------------------------------------ | ----------------------------------------------------------------- |
| [`lf_l3_toolbox.py`](./lf_l3_toolbox.py)               | Modular L3 toolbox: create stations/CXs, run, collect CSV (CLI + module). |
| [`lf_l3_toolbox_example.sh`](./lf_l3_toolbox_example.sh) | Example shell script chaining `lf_l3_toolbox.py` steps into a test. |
| [`query_all_ports.py`](./query_all_ports.py)           | Query and display basic port data for all ports.                  |
| [`query_json_endpoint.py`](./query_json_endpoint.py)   | Query and display data for arbitrary LANforge API JSON endpoints. |
| [`query_metrics.py`](./query_metrics/query_metrics.py) | Query and display data for LANforge ports, CXs, and vAP stations. |
| [`query_specific_port.py`](./query_specific_port.py)   | Query and display variable data for a specific port.              |
| [`query_vap_stations.py`](./query_all_vap_stations.py) | Query and display stations associated to all LANforge vAPs.       |
| [`visualize_latency.py`](./visualize_latency.py)       | Query and visualize latency for a specific endpoint.              |

## L3 Toolbox

[`lf_l3_toolbox.py`](./lf_l3_toolbox.py) provides Layer-3 building blocks on top of the
LANforge API. Each subcommand performs exactly one step and exits with status 0 on success
or 1 on failure, so you can insert your own logic (reconfigure the AP, load a DB, etc.)
between steps. The same steps are available from Python through the `L3Toolbox` class.

`LF_SCRIPTS` is optional for this script; if unset, the LANforge scripts directory is found
relative to the script.

### Subcommands

| Subcommand        | Purpose                                                               |
| ----------------- | --------------------------------------------------------------------- |
| `create_stations` | Create WiFi stations on a radio and wait for an IP address            |
| `create_cx`       | Create L3 UDP/TCP cross-connects between an upstream port and stations |
| `start_cx`        | Start cross-connects                                                  |
| `monitor`         | Sample CX, endpoint and station port stats to CSV for a duration      |
| `stop_cx`         | Stop cross-connects                                                   |
| `del_cx`          | Delete cross-connects and their endpoints                             |
| `del_stations`    | Delete stations                                                       |
| `ports_up`        | Set ports admin up                                                    |
| `ports_down`      | Set ports admin down                                                  |
| `list_cx`         | List existing cross-connects and their state                          |

### Passing names between steps

Each create step can write the names it created to a plain text file, one name per line, using
`--out_file`. The next step reads that file back: any list argument (`--stations`, `--cx`,
`--ports`) accepts either a comma-separated list (`a,b,c`) or `@file`, where `@` means "read the
list from this file".

| Step              | Reads                    | Writes (`--out_file`) |
| ----------------- | ------------------------ | --------------------- |
| `create_stations` | -                        | station EIDs          |
| `create_cx`       | `--stations @file`       | CX names              |
| `start_cx`, `stop_cx`, `del_cx` | `--cx @file` | -                     |
| `monitor`         | `--cx @file`, optional `--stations @file` | CSV files in `--csv_dir` |
| `del_stations`    | `--stations @file`       | -                     |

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
- Stations created outside the toolbox (for example by loading a database) can be used by
  writing their EIDs to a file yourself and skipping `create_stations`.
- The files can be edited between steps; removing a line from `cxs.txt` drops that CX from the
  following steps.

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

`monitor` writes `<tag>_cx.csv`, `<tag>_endp.csv` and, when `--stations` is given,
`<tag>_port.csv` to `--csv_dir`. Run `./lf_l3_toolbox.py <subcommand> --help` for all options.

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

### Not yet supported: ping

The toolbox currently creates Layer-3 UDP/TCP cross-connects only. In LANforge, ping runs as a
generic endpoint (`lfping`) rather than an L3 cross-connect, so it needs its own create step.
The planned design follows the same pattern as above: a `create_ping` subcommand that creates
one ping endpoint per station and writes their names with `--out_file`, so that `start_cx`,
`stop_cx`, `monitor` and `del_cx` can take them with `@file`, plus an example script that
creates N stations, runs ping for a set duration, writes CSV, and optionally cleans up.
