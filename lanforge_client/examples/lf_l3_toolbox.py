#!/usr/bin/env python3
r"""
NAME:       lf_l3_toolbox.py

PURPOSE:    Modular Layer-3 "toolbox" built on the generated LANforge API
            (lanforge_client/lanforge_api.py).

            Each step of a typical L3 test is a separate building block, usable
            either as a CLI subcommand or as a method on the L3Toolbox class:

                create_stations   create WiFi stations on a radio, wait for IP
                create_cx         create L3 (UDP/TCP) cross-connects between an
                                  upstream port and stations (new or existing)
                start_cx          start cross-connects
                monitor           sample CX / endpoint / port stats to CSV
                stop_cx           stop cross-connects
                del_cx            delete cross-connects and their endpoints
                del_stations      delete stations
                ports_up          admin-up ports
                ports_down        admin-down ports
                list_cx           list existing CXs and their state

            Each call performs exactly one step and exits.  Because each step is separate, you can insert your own logic
            (reconfigure the AP, load a DB, etc.) between steps.  Steps share
            state through plain text files: one station EID or CX name per line.
            Any list argument accepts either a comma-separated list or
            @file to read the list from a file.

EXAMPLE:    # 1. create 2 stations on wiphy0, save their EIDs
            ./lf_l3_toolbox.py --mgr 192.168.50.103 create_stations \
                --radio 1.1.wiphy0 --num_stations 2 --ssid ax1800_2g \
                --passwd lf_ax1800_2g --security wpa2 --out_file stations.txt

            # 2. (your own logic here: reconfigure AP, etc.)

            # 3. create UDP CXs from eth2 (AX1800 upstream) to those stations
            ./lf_l3_toolbox.py --mgr 192.168.50.103 create_cx \
                --upstream 1.1.eth2 --stations @stations.txt \
                --traffic_type lf_udp --rate_down 10M --rate_up 1M --out_file cxs.txt

            # 4. start, collect 30s of stats to CSV, stop
            ./lf_l3_toolbox.py --mgr 192.168.50.103 start_cx --cx @cxs.txt
            ./lf_l3_toolbox.py --mgr 192.168.50.103 monitor --cx @cxs.txt \
                --stations @stations.txt --duration 30 --csv_dir ./results
            ./lf_l3_toolbox.py --mgr 192.168.50.103 stop_cx --cx @cxs.txt

            # 5. optional cleanup
            ./lf_l3_toolbox.py --mgr 192.168.50.103 del_cx --cx @cxs.txt
            ./lf_l3_toolbox.py --mgr 192.168.50.103 del_stations --stations @stations.txt

            # Python use
            from lf_l3_toolbox import L3Toolbox
            tb = L3Toolbox(mgr="192.168.50.103")
            stas = tb.create_stations("1.1.wiphy0", 2, "ax1800_2g", "lf_ax1800_2g", "wpa2")
            cxs = tb.create_cx("1.1.eth2", stas, traffic_type="lf_udp", rate_down=10_000_000)
            tb.start_cx(cxs)
            tb.monitor(cxs, duration=30, stations=stas, csv_dir="results")
            tb.stop_cx(cxs)

EXIT CODE:  0 on success, 1 on failure.

NOTES:      Requires the LANforge GUI to be running on the manager (it serves
            the HTTP API on port 8080).  The lanforge_client package is found
            relative to this file, or via the LF_SCRIPTS environment variable.
"""
import argparse
import csv
import logging
import os
import sys
import time
from datetime import datetime


def _scripts_root() -> str:
    env = os.environ.get("LF_SCRIPTS")
    if env:
        return os.path.abspath(env)
    return os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))


sys.path.insert(0, _scripts_root())
from lanforge_client.lanforge_api import LFSession, LFJsonCommand, LFJsonQuery  # noqa: E402

logger = logging.getLogger("lf_l3_toolbox")

TEST_MGR = "default_tm"

# security name -> (add_sta flag names, ieee80211w)
SECURITY = {
    "open": ([], None),
    "wpa": (["wpa_enable"], None),
    "wpa2": (["wpa2_enable"], None),
    "wpa3": (["use_wpa3"], "2"),
    "owe": (["use_owe"], "2"),
}
_SEC_MASK_FLAGS = ["wpa_enable", "wpa2_enable", "use_wpa3", "use_owe", "create_admin_down"]

# bandwidth -> add_sta flags.  AUTO clears all of them so the station uses the
# widest width the band/AP allow (e.g. 20/40 on 2.4 GHz) and resets old settings.
BANDWIDTH = {
    "AUTO": [],
    "20": ["ht40_disable"],
    "40": ["disable_ht80"],
    "80": [],
    "160": ["ht160_enable"],
    "320": ["ht160_enable", "be320_enable"],
}
_BW_MASK_FLAGS = ["ht40_disable", "disable_ht80", "ht160_enable", "be320_enable"]

# Port columns sampled by monitor() (URL-encoded; LANforge ignores unknown names)
PORT_FIELDS = ["alias", "ip", "down", "phantom", "mac", "ssid", "channel", "signal",
               "mode", "rx-rate", "tx-rate", "bps+rx", "bps+tx", "rx+bytes", "tx+bytes"]


class ToolboxError(Exception):
    pass


# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------
def parse_eid(eid: str, default_resource: int = 1):
    """Split 'shelf.resource.port', 'resource.port' or 'port' into (shelf, resource, port)."""
    parts = str(eid).strip().split(".")
    if len(parts) >= 3 and parts[0].isdigit() and parts[1].isdigit():
        return int(parts[0]), int(parts[1]), ".".join(parts[2:])
    if len(parts) >= 2 and parts[0].isdigit():
        return 1, int(parts[0]), ".".join(parts[1:])
    return 1, default_resource, str(eid).strip()


def to_eid(eid: str) -> str:
    s, r, p = parse_eid(eid)
    return f"{s}.{r}.{p}"


def parse_rate(val) -> int:
    """'10M' -> 10000000, '512K' -> 512000, '1G', or plain int (bps)."""
    if val is None:
        return 0
    if isinstance(val, int):
        return val
    s = str(val).strip().upper().rstrip("BPS")
    mult = 1
    if s and s[-1] in "KMG":
        mult = {"K": 1_000, "M": 1_000_000, "G": 1_000_000_000}[s[-1]]
        s = s[:-1]
    return int(float(s) * mult)


def read_list(value) -> list:
    """Accept a list, 'a,b,c', or '@file' (one item per line, # comments allowed)."""
    if value is None:
        return []
    if isinstance(value, (list, tuple)):
        items = []
        for v in value:
            items.extend(read_list(v))
        return items
    value = str(value).strip()
    if value.startswith("@"):
        with open(value[1:]) as f:
            return [ln.strip() for ln in f if ln.strip() and not ln.strip().startswith("#")]
    return [v.strip() for v in value.split(",") if v.strip()]


def write_list(path: str, items: list):
    with open(path, "w") as f:
        for i in items:
            f.write(f"{i}\n")
    logger.info(f"wrote {len(items)} entries to {path}")


def _flags(names: list) -> int:
    v = 0
    for n in names:
        v |= LFJsonCommand.AddStaFlags[n].value
    return v


def _rows_by_key(result) -> dict:
    """Normalize LANforge list results ([{key: data}, ...] or {key: data}) to {key: data}."""
    out = {}
    if not result:
        return out
    if isinstance(result, list):
        for item in result:
            if isinstance(item, dict):
                for k, v in item.items():
                    if isinstance(v, dict):
                        out[k] = v
    elif isinstance(result, dict):
        for k, v in result.items():
            if isinstance(v, dict):
                out[k] = v
    return out


# ---------------------------------------------------------------------------
# toolbox
# ---------------------------------------------------------------------------
class L3Toolbox:
    def __init__(self, mgr: str = "localhost", mgr_port: int = 8080, debug: bool = False):
        self.mgr = mgr
        self.debug = debug
        self.session = LFSession(lfclient_url=f"http://{mgr}:{mgr_port}",
                                 debug=debug,
                                 connection_timeout_sec=5.0,
                                 stream_errors=True,
                                 stream_warnings=False,
                                 require_session=True,
                                 exit_on_error=False)
        self.command: LFJsonCommand = self.session.get_command()
        self.query: LFJsonQuery = self.session.get_query()

    @staticmethod
    def _post(fn, what: str, **kwargs):
        """Call an LFJsonCommand.post_* method and raise ToolboxError if LANforge reports an error."""
        errs = []
        resp = fn(errors_warnings=errs, suppress_related_commands=True, **kwargs)
        bad = [e for e in errs if "error" in str(e).lower()]
        if resp is None or bad:
            raise ToolboxError(f"{what} failed: {bad or 'no response'}")
        return resp

    # ----- ports -----------------------------------------------------------
    def query_ports(self, eids: list, fields: list = None, timeout_sec: float = 3.0) -> dict:
        """Return {shelf.resource.port: {column: value}} for the given port EIDs."""
        groups = {}
        for e in eids:
            s, r, p = parse_eid(e)
            groups.setdefault((s, r), []).append(p)
        if fields and "alias" not in fields:
            fields = ["alias"] + list(fields)
        out = {}
        for (s, r), names in groups.items():
            # Query every port on the resource and filter locally: asking for a
            # port that does not exist returns HTTP 404, which the library logs as an error.
            res = self.query.get_port(eid_list=[f"{s}.{r}"], requested_col_names=fields,
                                      timeout_sec=timeout_sec, errors_warnings=[])
            if not res:
                continue
            if isinstance(res, dict) and not any(isinstance(v, dict) for v in res.values()):
                res = [{f"{s}.{r}.{res.get('alias')}": res}]
            for k, v in _rows_by_key(res).items():
                eid = to_eid(k)
                if parse_eid(eid)[2] in names:
                    out[eid] = v
        return out

    def _set_admin(self, eids: list, up: bool):
        ifdown = LFJsonCommand.SetPortInterest.ifdown.value
        down_flag = LFJsonCommand.SetPortCurrentFlags.if_down.value
        for e in eids:
            s, r, p = parse_eid(e)
            self.command.post_set_port(shelf=s, resource=r, port=p,
                                       current_flags=str(0 if up else down_flag),
                                       current_flags_msk=str(down_flag),
                                       interest=str(ifdown),
                                       suppress_related_commands=True)

    def ports_up(self, eids: list):
        logger.info(f"admin up: {eids}")
        self._set_admin(eids, True)

    def ports_down(self, eids: list):
        logger.info(f"admin down: {eids}")
        self._set_admin(eids, False)

    def wait_for_ports(self, eids: list, timeout_sec: int = 30) -> bool:
        """Wait until ports exist (and are not phantom)."""
        want = {to_eid(e) for e in eids}
        deadline = time.time() + timeout_sec
        while time.time() < deadline:
            found = self.query_ports(list(want), ["alias", "phantom"])
            missing = [e for e in want if e not in found or found[e].get("phantom")]
            if not missing:
                return True
            time.sleep(1)
        logger.error(f"ports did not appear: {missing}")
        return False

    def wait_for_gone(self, eids: list, timeout_sec: int = 30) -> bool:
        """Wait until ports no longer exist."""
        deadline = time.time() + timeout_sec
        while time.time() < deadline:
            if not self.query_ports(eids, ["alias"], timeout_sec=1.0):
                return True
            time.sleep(1)
        return False

    def wait_for_ip(self, eids: list, timeout_sec: int = 120) -> dict:
        """Wait until every port has an IPv4 address. Returns {eid: ip} (missing ones absent)."""
        want = [to_eid(e) for e in eids]
        deadline = time.time() + timeout_sec
        ips = {}
        while time.time() < deadline:
            found = self.query_ports(want, ["alias", "ip", "down", "phantom"])
            ips = {e: d.get("ip") for e, d in found.items()
                   if d.get("ip") and d.get("ip") != "0.0.0.0" and not d.get("down")}
            if len(ips) == len(want):
                break
            logger.info(f"waiting for IP: {len(ips)}/{len(want)} have IP")
            time.sleep(2)
        for e in want:
            if e in ips:
                logger.info(f"  {e}  {ips[e]}")
            else:
                logger.warning(f"  {e}  no IP")
        return ips

    # ----- stations --------------------------------------------------------
    def create_stations(self, radio: str, num_stations: int, ssid: str, passwd: str = None,
                        security: str = "wpa2", prefix: str = "sta", start_id: int = 0,
                        mode: str = None, wait_ip: bool = True, timeout_sec: int = 120,
                        bandwidth: str = "AUTO", replace: bool = False,
                        report_timer_ms: int = 1000) -> list:
        """Create stations on a radio (e.g. '1.1.wiphy0'), bring them up with DHCP.

        bandwidth: AUTO (default), 20, 40, 80, 160 or 320.
        replace:   delete stations of the same name first; otherwise existing
                   stations are an error.
        report_timer_ms: how often LANforge refreshes the station's port stats.

        Returns the list of station EIDs ('1.1.sta0000', ...).
        """
        security = (security or "open").lower()
        if security not in SECURITY:
            raise ToolboxError(f"unknown security '{security}', use one of {list(SECURITY)}")
        sec_flags, ieee80211w = SECURITY[security]
        bandwidth = str(bandwidth or "AUTO").upper()
        if bandwidth not in BANDWIDTH:
            raise ToolboxError(f"unknown bandwidth '{bandwidth}', use one of {list(BANDWIDTH)}")
        flags = _flags(sec_flags + BANDWIDTH[bandwidth] + ["create_admin_down"])
        mask = _flags(_SEC_MASK_FLAGS + _BW_MASK_FLAGS)
        key = passwd if (passwd and security != "open") else "[BLANK]"

        shelf, resource, radio_name = parse_eid(radio)
        names = [f"{prefix}{i:04d}" for i in range(start_id, start_id + num_stations)]
        eids = [f"{shelf}.{resource}.{n}" for n in names]
        existing = list(self.query_ports(eids, ["alias"], timeout_sec=1.0).keys())
        if existing:
            if not replace:
                raise ToolboxError(f"station(s) already exist: {existing}. Delete them with "
                                   f"del_stations, use --replace, or pick another --sta_prefix/--start_id")
            logger.info(f"replacing existing station(s): {existing}")
            self.del_stations(existing)
            if not self.wait_for_gone(existing):
                raise ToolboxError(f"could not delete existing station(s): {existing}")

        logger.info(f"creating {num_stations} station(s) on {shelf}.{resource}.{radio_name} "
                    f"ssid={ssid} security={security} bandwidth={bandwidth}: {names}")

        for n in names:
            self._post(self.command.post_add_sta, f"add_sta {n}",
                       shelf=shelf, resource=resource, radio=radio_name,
                       sta_name=n, ssid=ssid, key=key,
                       mac="xx:xx:xx:*:*:xx", mode=mode,
                       flags=str(flags), flags_mask=str(mask),
                       ieee80211w=ieee80211w)
        if not self.wait_for_ports(eids):
            raise ToolboxError("stations were not created")

        # DHCP on, still admin-down; then admin-up
        cur = LFJsonCommand.SetPortCurrentFlags
        intr = LFJsonCommand.SetPortInterest
        for n in names:
            self.command.post_set_port(shelf=shelf, resource=resource, port=n,
                                       current_flags=str(cur.use_dhcp.value | cur.if_down.value),
                                       current_flags_msk=str(cur.use_dhcp.value | cur.if_down.value),
                                       interest=str(intr.dhcp.value | intr.current_flags.value
                                                    | intr.ifdown.value | intr.rpt_timer.value),
                                       report_timer=report_timer_ms,
                                       suppress_related_commands=True)
        self.ports_up(eids)

        if wait_ip:
            ips = self.wait_for_ip(eids, timeout_sec=timeout_sec)
            if len(ips) != len(eids):
                raise ToolboxError(f"only {len(ips)}/{len(eids)} stations got an IP")
        return eids

    def del_stations(self, eids: list):
        for e in eids:
            s, r, p = parse_eid(e)
            logger.info(f"deleting station {s}.{r}.{p}")
            self.command.post_rm_vlan(shelf=s, resource=r, port=p, suppress_related_commands=True)

    # ----- cross-connects --------------------------------------------------
    def list_cx(self) -> dict:
        return {k: v for k, v in _rows_by_key(self.query.get_cx(eid_list=["/all"], errors_warnings=[])).items()
                if k not in ("handler", "uri")}

    def resolve_cx(self, names: list) -> list:
        """Expand 'all' to every existing CX."""
        if any(n.lower() == "all" for n in names):
            return list(self.list_cx().keys())
        return list(names)

    def create_cx(self, upstream: str, stations: list, traffic_type: str = "lf_udp",
                  rate_down=1_000_000, rate_up=0, pkt_size: int = -1,
                  prefix: str = "l3tb-", cx_names: list = None, report_timer_ms: int = 1000) -> list:
        """Create one L3 CX per station.  Side A = upstream, side B = station.

        rate_down is what the upstream sends to the station (A tx), rate_up what
        the station sends (B tx), in bps.  Returns the CX names.
        """
        rate_down, rate_up = parse_rate(rate_down), parse_rate(rate_up)
        us, ur, up = parse_eid(upstream)
        stations = [to_eid(s) for s in stations]
        if cx_names and len(cx_names) not in (1, len(stations)):
            raise ToolboxError("--cx_names must be a single prefix or one name per station")
        created = []
        for i, sta in enumerate(stations):
            ss, sr, sp = parse_eid(sta)
            if cx_names and len(cx_names) == len(stations) and len(stations) > 1:
                cx = cx_names[i]
            elif cx_names and len(stations) == 1:
                cx = cx_names[0]
            elif cx_names:
                cx = f"{cx_names[0]}{sp}"
            else:
                cx = f"{prefix}{sp}"
            a, b = f"{cx}-A", f"{cx}-B"
            logger.info(f"creating CX {cx}: {us}.{ur}.{up} -> {sta}  {traffic_type} "
                        f"down={rate_down}bps up={rate_up}bps")
            for endp, (s, r, p), rate in ((a, (us, ur, up), rate_down), (b, (ss, sr, sp), rate_up)):
                self._post(self.command.post_add_endp, f"add_endp {endp}",
                           alias=endp, shelf=s, resource=r, port=p,
                           p_type=traffic_type, ip_port="-1",
                           is_rate_bursty="NO", min_rate=str(rate), max_rate=str(rate),
                           min_pkt=str(pkt_size), max_pkt="0")
                self.command.post_set_endp_report_timer(endp_name=endp, milliseconds=str(report_timer_ms),
                                                        suppress_related_commands=True)
            self._post(self.command.post_add_cx, f"add_cx {cx}",
                       alias=cx, test_mgr=TEST_MGR, tx_endp=a, rx_endp=b)
            self.command.post_set_cx_report_timer(test_mgr=TEST_MGR, cx_name=cx,
                                                  milliseconds=str(report_timer_ms),
                                                  suppress_related_commands=True)
            created.append(cx)

        # verify
        deadline = time.time() + 15
        while time.time() < deadline:
            existing = self.list_cx()
            missing = [c for c in created if c not in existing]
            if not missing:
                return created
            time.sleep(1)
        raise ToolboxError(f"CXs not created: {missing}")

    def _set_cx_state(self, names: list, state: str):
        for cx in names:
            if cx.lower() == "all":
                self.command.post_set_cx_state(test_mgr="all", cx_name="all", cx_state=state)
            else:
                self.command.post_set_cx_state(test_mgr=TEST_MGR, cx_name=cx, cx_state=state,
                                               suppress_related_commands=True)

    def start_cx(self, names: list):
        logger.info(f"starting CX: {names}")
        self._set_cx_state(names, "RUNNING")

    def stop_cx(self, names: list):
        logger.info(f"stopping CX: {names}")
        self._set_cx_state(names, "STOPPED")

    def del_cx(self, names: list):
        existing = self.list_cx()
        for cx in self.resolve_cx(names):
            endps = existing.get(cx, {}).get("endpoints") or [f"{cx}-A", f"{cx}-B"]
            logger.info(f"deleting CX {cx} and endpoints {endps}")
            self.command.post_rm_cx(test_mgr=TEST_MGR, cx_name=cx, suppress_related_commands=True)
            for e in endps:
                self.command.post_rm_endp(endp_name=e, suppress_related_commands=True)

    def clear_cx_counters(self, names: list):
        for cx in names:
            self.command.post_clear_cx_counters(cx_name=cx, suppress_related_commands=True)

    # ----- stats -----------------------------------------------------------
    def monitor(self, cx_names: list, duration: int = 30, interval: float = 1.0,
                stations: list = None, csv_dir: str = ".", tag: str = None,
                clear_counters: bool = True) -> dict:
        """Sample CX, endpoint and (optionally) station port stats for `duration` seconds.

        Writes <tag>_cx.csv, <tag>_endp.csv and <tag>_port.csv to csv_dir and returns
        {'cx': path, 'endp': path, 'port': path or None}.
        """
        cx_names = self.resolve_cx(cx_names)
        stations = [to_eid(s) for s in (stations or [])]
        existing = self.list_cx()
        missing = [c for c in cx_names if c not in existing]
        if missing:
            raise ToolboxError(f"CX not found: {missing}")
        endp_names = set()
        for c in cx_names:
            endp_names.update(existing[c].get("endpoints") or [f"{c}-A", f"{c}-B"])
        if clear_counters:
            self.clear_cx_counters(cx_names)

        cx_rows, endp_rows, port_rows = [], [], []
        logger.info(f"monitoring {len(cx_names)} CX(s) for {duration}s every {interval}s")
        start = time.time()
        while True:
            now = time.time()
            ts = datetime.now().isoformat(timespec="seconds")
            elapsed = round(now - start, 1)
            for name, d in self.list_cx().items():
                if name in cx_names:
                    row = {"timestamp": ts, "elapsed_s": elapsed, "name": name}
                    row.update(_clean(d))
                    cx_rows.append(row)
            for name, d in _rows_by_key(self.query.get_endp(eid_list=["/all"], errors_warnings=[])).items():
                if name in endp_names:
                    row = {"timestamp": ts, "elapsed_s": elapsed, "name": name}
                    row.update(_clean(d))
                    endp_rows.append(row)
            if stations:
                for eid, d in self.query_ports(stations, PORT_FIELDS).items():
                    row = {"timestamp": ts, "elapsed_s": elapsed, "eid": eid}
                    row.update(_clean(d))
                    port_rows.append(row)
            if now - start >= duration:
                break
            time.sleep(max(0.0, interval - (time.time() - now)))

        os.makedirs(csv_dir, exist_ok=True)
        tag = tag or datetime.now().strftime("l3tb_%Y%m%d_%H%M%S")
        paths = {"cx": os.path.join(csv_dir, f"{tag}_cx.csv"),
                 "endp": os.path.join(csv_dir, f"{tag}_endp.csv"),
                 "port": os.path.join(csv_dir, f"{tag}_port.csv") if stations else None}
        _write_csv(paths["cx"], cx_rows)
        _write_csv(paths["endp"], endp_rows)
        if stations:
            _write_csv(paths["port"], port_rows)
        self._summary(cx_rows, cx_names)
        return paths

    @staticmethod
    def _summary(cx_rows: list, cx_names: list):
        """Log average rx bps per CX side over the samples taken while running."""
        for cx in cx_names:
            rows = [r for r in cx_rows if r["name"] == cx and str(r.get("state", "")).lower() == "run"]
            if not rows:
                continue
            logger.info(f"{cx}: avg rx A={_avg(rows, 'bps rx a') / 1e6:.2f} Mbps  "
                        f"avg rx B={_avg(rows, 'bps rx b') / 1e6:.2f} Mbps  "
                        f"last state={rows[-1].get('state')}")


def _avg(rows: list, col: str) -> float:
    """Average of the numeric values of `col` across rows (non-numeric values skipped)."""
    vals = [float(r[col]) for r in rows if str(r.get(col, "")).replace(".", "", 1).isdigit()]
    return sum(vals) / len(vals) if vals else 0.0


def _clean(d: dict) -> dict:
    """Keep scalar values; drop placeholders like '/endp/32?fields=latency-5m'
    that LANforge returns for columns that must be requested explicitly."""
    return {k: v for k, v in d.items()
            if not isinstance(v, (list, dict)) and not (isinstance(v, str) and "?fields=" in v)}


def _write_csv(path: str, rows: list):
    cols = []
    for r in rows:
        for k in r:
            if k not in cols:
                cols.append(k)
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)
    logger.info(f"wrote {len(rows)} rows to {path}")


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------
def _add_station_args(p):
    p.add_argument("--radio", required=True, help="radio EID, e.g. 1.1.wiphy0")
    p.add_argument("--num_stations", type=int, default=1)
    p.add_argument("--ssid", required=True)
    p.add_argument("--passwd", "--password", dest="passwd", default=None)
    p.add_argument("--security", default="wpa2", choices=list(SECURITY))
    p.add_argument("--sta_prefix", default="sta", help="station name prefix (default sta -> sta0000)")
    p.add_argument("--start_id", type=int, default=0)
    p.add_argument("--mode", default=None, help="add_sta WiFi mode number (default AUTO)")
    p.add_argument("--no_wait_ip", action="store_true", help="do not wait for stations to get IP")
    p.add_argument("--ip_timeout", type=int, default=120)
    p.add_argument("--bandwidth", default="AUTO", type=str.upper, choices=list(BANDWIDTH),
                   help="station bandwidth: AUTO (default), 20, 40, 80, 160, 320")
    p.add_argument("--report_timer", type=int, default=1000,
                   help="station port stats refresh in ms (default 1000)")
    p.add_argument("--replace", action="store_true",
                   help="delete existing stations with the same names first")


def _add_cx_args(p):
    p.add_argument("--upstream", required=True, help="upstream port EID, e.g. 1.1.eth2")
    p.add_argument("--traffic_type", default="lf_udp",
                   choices=["lf_udp", "lf_tcp", "lf_udp6", "lf_tcp6"])
    p.add_argument("--rate_down", default="1M", help="upstream->station rate, e.g. 10M (default 1M)")
    p.add_argument("--rate_up", default="0", help="station->upstream rate, e.g. 1M (default 0)")
    p.add_argument("--pkt_size", type=int, default=-1, help="packet size, -1 = AUTO")
    p.add_argument("--cx_prefix", default="l3tb-")
    p.add_argument("--cx_names", default=None,
                   help="CX name (1 station), name list (one per station), or prefix")


def _add_monitor_args(p):
    p.add_argument("--duration", type=int, default=30, help="seconds to collect stats")
    p.add_argument("--interval", type=float, default=1.0, help="seconds between samples")
    p.add_argument("--csv_dir", default=".")
    p.add_argument("--tag", default=None, help="CSV file name prefix")
    p.add_argument("--no_clear_counters", action="store_true")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="lf_l3_toolbox.py",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        description="Modular Layer-3 toolbox using the LANforge API (lanforge_client).",
        epilog=__doc__.split("EXAMPLE:")[1].split("EXIT CODE:")[0])
    parser.add_argument("--mgr", "--lfmgr", dest="mgr", default="localhost", help="LANforge manager IP")
    parser.add_argument("--mgr_port", type=int, default=8080)
    parser.add_argument("--log_level", default="info", choices=["debug", "info", "warning", "error"])
    parser.add_argument("--debug", action="store_true", help="LANforge API debug output")
    sub = parser.add_subparsers(dest="cmd", required=True, metavar="command")

    p = sub.add_parser("create_stations", help="create stations and wait for IP")
    _add_station_args(p)
    p.add_argument("--out_file", help="write station EIDs here (one per line)")

    p = sub.add_parser("create_cx", help="create L3 CXs between upstream and stations")
    _add_cx_args(p)
    p.add_argument("--stations", required=True, help="station/port EIDs: a,b,c or @file")
    p.add_argument("--out_file", help="write CX names here (one per line)")

    for name, hlp in (("start_cx", "start CXs"), ("stop_cx", "stop CXs"),
                      ("del_cx", "delete CXs and their endpoints")):
        p = sub.add_parser(name, help=hlp)
        p.add_argument("--cx", required=True, help="CX names: a,b,c, @file, or all")

    p = sub.add_parser("monitor", help="collect CX/endpoint/port stats to CSV")
    p.add_argument("--cx", required=True, help="CX names: a,b,c, @file, or all")
    p.add_argument("--stations", default=None, help="also sample these ports: a,b,c or @file")
    _add_monitor_args(p)

    p = sub.add_parser("del_stations", help="delete stations")
    p.add_argument("--stations", required=True, help="station EIDs: a,b,c or @file")

    for name, hlp in (("ports_up", "admin up ports"), ("ports_down", "admin down ports")):
        p = sub.add_parser(name, help=hlp)
        p.add_argument("--ports", required=True, help="port EIDs: a,b,c or @file")

    p = sub.add_parser("list_cx", help="list existing CXs and their state")

    return parser


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    logging.basicConfig(level=getattr(logging, args.log_level.upper()),
                        format="%(asctime)s %(levelname)-7s %(message)s")
    try:
        tb = L3Toolbox(mgr=args.mgr, mgr_port=args.mgr_port, debug=args.debug)
        c = args.cmd
        if c == "create_stations":
            eids = tb.create_stations(args.radio, args.num_stations, args.ssid, args.passwd,
                                      args.security, args.sta_prefix, args.start_id, args.mode,
                                      not args.no_wait_ip, args.ip_timeout,
                                      args.bandwidth, args.replace, args.report_timer)
            print("\n".join(eids))
            if args.out_file:
                write_list(args.out_file, eids)
        elif c == "create_cx":
            cxs = tb.create_cx(args.upstream, read_list(args.stations), args.traffic_type,
                               args.rate_down, args.rate_up, args.pkt_size, args.cx_prefix,
                               read_list(args.cx_names) or None)
            print("\n".join(cxs))
            if args.out_file:
                write_list(args.out_file, cxs)
        elif c == "start_cx":
            tb.start_cx(read_list(args.cx))
        elif c == "stop_cx":
            tb.stop_cx(read_list(args.cx))
        elif c == "del_cx":
            tb.del_cx(read_list(args.cx))
        elif c == "monitor":
            paths = tb.monitor(read_list(args.cx), args.duration, args.interval,
                               read_list(args.stations), args.csv_dir, args.tag,
                               not args.no_clear_counters)
            print("\n".join(p for p in paths.values() if p))
        elif c == "del_stations":
            tb.del_stations(read_list(args.stations))
        elif c == "ports_up":
            tb.ports_up(read_list(args.ports))
        elif c == "ports_down":
            tb.ports_down(read_list(args.ports))
        elif c == "list_cx":
            for name, d in tb.list_cx().items():
                print(f"{name:30} {d.get('state', ''):10} {d.get('type', '')}")
    except ToolboxError as e:
        logger.error(str(e))
        return 1
    except Exception:
        logger.exception("toolbox failed")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
