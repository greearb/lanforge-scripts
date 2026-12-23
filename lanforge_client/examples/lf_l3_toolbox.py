#!/usr/bin/env python3
r"""
NAME:       lf_l3_toolbox.py

PURPOSE:    Modular Layer-3 "toolbox" built on the generated LANforge API
            (lanforge_client/lanforge_api.py).

            Each step of a typical L3 test is a separate building block, usable
            either as a CLI subcommand or as a method on the L3Toolbox class:

                create_stations   create WiFi stations on a radio, wait for IP
                get_stations      use existing stations: find/verify them, optionally
                                  bring them up and wait for IP, write their EIDs
                create_cx         create L3 (UDP/TCP) cross-connects between an
                                  upstream port and stations (new or existing)
                                  (--tos for QoS, one CX per ToS if several)
                create_ping       create ping (lfping) cross-connects, one per
                                  station, pinging a destination IP or port
                create_generic    create generic cross-connects running any
                                  command on each station
                create_mcast      create a multicast stream: one transmitter,
                                  one receiver per station
                start_cx          start cross-connects
                monitor           sample CX / endpoint / port stats to CSV
                stop_cx           stop cross-connects
                del_cx            delete cross-connects and their endpoints
                del_stations      delete stations
                stations_up       admin-up stations (or any ports), optionally wait for IP
                stations_down     admin-down stations (or any ports), optionally wait until down
                                  (ports_up / ports_down are aliases)
                reset_ports       reset stations (re-associate), optionally wait for IP
                list_cx           list existing CXs and their state

            Each call performs exactly one step and exits.  Because each step
            is separate, you can insert your own logic (reconfigure the AP,
            load a DB, etc.) between steps.  Steps share state through plain
            text files: one station EID or CX name per line.
            Any list argument accepts either a comma-separated list or
            @file to read the list from a file.

            Where the names are stored: create_stations / get_stations
            --out_file <file> writes the station EIDs (e.g. 1.1.sta0000) and
            create_cx --out_file <file> writes the CX names (e.g. l3tb-sta0000)
            to the path given, relative to the current directory.  No file is
            written without --out_file.  The stations and CXs themselves live
            on the LANforge; the files only record which ones a test uses.

EXAMPLE:    # 1. create 2 stations on wiphy0, save their EIDs
            ./lf_l3_toolbox.py --mgr 192.168.50.103 create_stations \
                --radio 1.1.wiphy0 --num_stations 2 --ssid ax1800_2g \
                --passwd lf_ax1800_2g --security wpa2 --out_file stations.txt

            #    or use stations that already exist
            ./lf_l3_toolbox.py --mgr 192.168.50.103 get_stations \
                --radio 1.1.wiphy0 --out_file stations.txt

            # 2. (your own logic here: reconfigure AP, etc.)  To force the
            #    stations to re-associate, admin them down and back up:
            ./lf_l3_toolbox.py --mgr 192.168.50.103 stations_down \
                --stations @stations.txt --wait
            #    ... change the AP ...
            ./lf_l3_toolbox.py --mgr 192.168.50.103 stations_up \
                --stations @stations.txt --wait_ip

            # 3. create UDP CXs from eth2 (AX1800 upstream) to those stations
            ./lf_l3_toolbox.py --mgr 192.168.50.103 create_cx \
                --upstream 1.1.eth2 --stations @stations.txt \
                --traffic_type lf_udp --rate_down 10M --rate_up 1M --out_file cxs.txt

            #    or ping from each station to the upstream port's IP
            ./lf_l3_toolbox.py --mgr 192.168.50.103 create_ping \
                --stations @stations.txt --dest 1.1.eth2 --out_file cxs.txt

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
            # or: stas = tb.get_stations(radio="1.1.wiphy0")
            tb.stations_down(stas, wait=True)
            tb.stations_up(stas, wait_ip=True)
            cxs = tb.create_cx("1.1.eth2", stas, traffic_type="lf_udp", rate_down=10_000_000)
            tb.start_cx(cxs)
            tb.monitor(cxs, duration=30, stations=stas, csv_dir="results")
            tb.stop_cx(cxs)
            pings = tb.create_ping(stas, dest="1.1.eth2")

EXIT CODE:  0 on success, 1 on failure.

NOTES:      Requires the LANforge GUI to be running on the manager (it serves
            the HTTP API on port 8080).  The lanforge_client package is found
            relative to this file, or via the LF_SCRIPTS environment variable.
"""
import argparse
import csv
import logging
import os
import re
import sys
import textwrap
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

HELP_SUMMARY = "Modular Layer-3 toolbox using the LANforge API (lanforge_client)."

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

# QoS: ToS names accepted by --tos, as used by test_l3.py / realm.set_endp_tos
TOS_NAMES = {"BK": "32", "BE": "100", "VI": "128", "VO": "192", "VOICE": "184", "VIDEO": "136"}


def tos_value(tos) -> str:
    """BK/BE/VI/VO/Voice/Video -> LANforge ToS value; numbers (decimal or 0x hex) pass through."""
    t = str(tos).strip()
    if t.upper() in TOS_NAMES:
        return TOS_NAMES[t.upper()]
    try:
        int(t, 0)
    except ValueError:
        raise ToolboxError(f"unknown ToS '{tos}': use {', '.join(TOS_NAMES)} or a number such as 0xb8")
    return t


# Generic (ping) endpoint columns sampled by monitor() (URL-encoded)
GEN_FIELDS = ["name", "status", "tx+pkts", "rx+pkts", "dropped", "delay", "jitter",
              "tx+bytes", "rx+bytes", "elapsed", "last+results"]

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
        path = value[1:]
        if not os.path.isfile(path):
            raise ToolboxError(f"list file not found: {os.path.abspath(path)} "
                               f"(it is written by an earlier step's --out_file; did that step fail?)")
        with open(path) as f:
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

    def stations_up(self, eids: list, wait_ip: bool = False, timeout_sec: int = 120) -> list:
        """Admin-up stations; with wait_ip, wait for every one to have an IP (error if not)."""
        eids = self._existing(eids)
        self.ports_up(eids)
        if wait_ip:
            ips = self.wait_for_ip(eids, timeout_sec=timeout_sec)
            if len(ips) != len(eids):
                raise ToolboxError(f"only {len(ips)}/{len(eids)} stations got an IP")
        return eids

    def stations_down(self, eids: list, wait: bool = False, timeout_sec: int = 30) -> list:
        """Admin-down stations; with wait, wait until LANforge reports them down (error if not)."""
        eids = self._existing(eids)
        self.ports_down(eids)
        if wait:
            deadline = time.time() + timeout_sec
            while True:
                found = self.query_ports(eids, ["alias", "down"])
                still_up = [e for e in eids if not found.get(e, {}).get("down")]
                if not still_up:
                    logger.info(f"admin down confirmed: {eids}")
                    break
                if time.time() >= deadline:
                    raise ToolboxError(f"still up after {timeout_sec}s: {still_up}")
                time.sleep(1)
        return eids

    def reset_ports(self, eids: list, wait_ip: bool = False, timeout_sec: int = 120) -> list:
        """Reset ports/stations (LANforge reset_port: the station disconnects and
        re-associates).  With wait_ip, wait for every one to have an IP again."""
        eids = self._existing(eids)
        for e in eids:
            s, r, p = parse_eid(e)
            logger.info(f"resetting port {e}")
            self._post(self.command.post_reset_port, f"reset_port {e}", shelf=s, resource=r, port=p)
        if wait_ip:
            time.sleep(2)  # let the reset take the port down before polling
            ips = self.wait_for_ip(eids, timeout_sec=timeout_sec)
            if len(ips) != len(eids):
                raise ToolboxError(f"only {len(ips)}/{len(eids)} ports have an IP after reset")
        return eids

    def _existing(self, eids: list) -> list:
        eids = [to_eid(e) for e in eids]
        found = self.query_ports(eids, ["alias", "phantom"])
        missing = [e for e in eids if e not in found]
        if missing:
            raise ToolboxError(f"port(s) not found: {missing}")
        return eids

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

    def list_ports(self, shelf: int = 1, resource: int = 1, fields: list = None) -> dict:
        """Return {eid: {column: value}} for every port on a resource."""
        res = self.query.get_port(eid_list=[f"{shelf}.{resource}"], requested_col_names=fields,
                                  errors_warnings=[])
        if isinstance(res, dict) and not any(isinstance(v, dict) for v in res.values()):
            res = [{f"{shelf}.{resource}.{res.get('alias')}": res}]
        return {to_eid(k): v for k, v in _rows_by_key(res).items()}

    def get_stations(self, stations: list = None, radio: str = None, prefix: str = None,
                     resource: int = 1, admin_up: bool = False, wait_ip: bool = True,
                     timeout_sec: int = 120) -> list:
        """Select existing stations instead of creating new ones.

        stations: explicit station EIDs to use; all must exist.
        radio / prefix: otherwise, find WiFi stations on this radio (e.g. '1.1.wiphy3')
                        and/or whose name starts with prefix. With neither, every WiFi
                        station on `resource` is used.
        admin_up: set the stations admin-up first.
        wait_ip:  wait until every station has an IP (error if not).
        Returns the station EIDs.
        """
        fields = ["alias", "port+type", "parent+dev", "ip", "down", "phantom"]
        if stations:
            eids = [to_eid(e) for e in stations]
            found = self.query_ports(eids, fields)
            missing = [e for e in eids if e not in found or found[e].get("phantom")]
            if missing:
                raise ToolboxError(f"station(s) not found: {missing}")
        else:
            shelf, res = 1, resource
            radio_name = None
            if radio:
                shelf, res, radio_name = parse_eid(radio)
            ports = self.list_ports(shelf, res, fields)
            eids = []
            for eid, d in sorted(ports.items()):
                name = parse_eid(eid)[2]
                if str(d.get("port type", "")).upper() != "WIFI-STA" or d.get("phantom"):
                    continue
                if radio_name and d.get("parent dev") != radio_name:
                    continue
                if prefix and not name.startswith(prefix):
                    continue
                eids.append(eid)
            if not eids:
                raise ToolboxError(f"no existing stations found (resource {shelf}.{res}"
                                   f"{', radio ' + radio_name if radio_name else ''}"
                                   f"{', prefix ' + prefix if prefix else ''})")
        logger.info(f"using existing station(s): {eids}")
        if admin_up:
            self.ports_up(eids)
        if wait_ip:
            ips = self.wait_for_ip(eids, timeout_sec=timeout_sec)
            if len(ips) != len(eids):
                raise ToolboxError(f"only {len(ips)}/{len(eids)} stations have an IP")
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
                  prefix: str = "l3tb-", cx_names: list = None, report_timer_ms: int = 1000,
                  replace: bool = False, tos: list = None) -> list:
        """Create one L3 CX per station.  Side A = upstream, side B = station.

        tos (QoS): ToS for both endpoints, e.g. ["VO"].  With several values, e.g.
        ["BK", "BE", "VI", "VO"], one CX per station per ToS is created, named
        <cx>-<tos>.

        rate_down is what the upstream sends to the station (A tx), rate_up what
        the station sends (B tx), in bps.  If a CX of the same name exists it is an
        error, unless replace=True, which deletes it (and its endpoints) first.
        Returns the CX names.
        """
        rate_down, rate_up = parse_rate(rate_down), parse_rate(rate_up)
        us, ur, up = parse_eid(upstream)
        stations = [to_eid(s) for s in stations]
        found = self.query_ports(stations + [to_eid(upstream)], ["alias", "phantom"])
        missing = [e for e in stations + [to_eid(upstream)] if e not in found]
        if missing:
            raise ToolboxError(f"port(s) not found: {missing}")
        names = self._cx_names(stations, prefix, cx_names)
        tos = [t for t in (tos or []) if str(t).strip()]
        for t in tos:
            tos_value(t)  # validate before creating anything
        if len(tos) > 1:
            jobs = [(sta, f"{names[i]}-{t}", t) for i, sta in enumerate(stations) for t in tos]
        else:
            jobs = [(sta, names[i], tos[0] if tos else None) for i, sta in enumerate(stations)]
        self._check_existing_cx([j[1] for j in jobs], replace)
        created = []
        for sta, cx, t in jobs:
            ss, sr, sp = parse_eid(sta)
            a, b = f"{cx}-A", f"{cx}-B"
            logger.info(f"creating CX {cx}: {us}.{ur}.{up} -> {sta}  {traffic_type} "
                        f"down={rate_down}bps up={rate_up}bps{'  tos=' + str(t) if t else ''}")
            for endp, (s, r, p), rate in ((a, (us, ur, up), rate_down), (b, (ss, sr, sp), rate_up)):
                self._post(self.command.post_add_endp, f"add_endp {endp}",
                           alias=endp, shelf=s, resource=r, port=p,
                           p_type=traffic_type, ip_port="-1",
                           is_rate_bursty="NO", min_rate=str(rate), max_rate=str(rate),
                           min_pkt=str(pkt_size), max_pkt="0")
                self.command.post_set_endp_report_timer(endp_name=endp, milliseconds=str(report_timer_ms),
                                                        suppress_related_commands=True)
                if t:
                    self._post(self.command.post_set_endp_tos, f"set_endp_tos {endp}",
                               name=endp, tos=tos_value(t))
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

    def resolve_dest(self, dest: str) -> str:
        """Return an IP for dest: a port EID (e.g. 1.1.eth2) is looked up, anything else
        (IP address or hostname) is used as given."""
        parts = str(dest).split(".")
        is_ip = len(parts) == 4 and all(x.isdigit() for x in parts)
        if is_ip or not parts[0].isdigit():
            return dest
        eid = to_eid(dest)
        port = self.query_ports([eid], ["alias", "ip"]).get(eid)
        if not port:
            raise ToolboxError(f"destination port not found: {eid}")
        ip = port.get("ip")
        if not ip or ip == "0.0.0.0":
            raise ToolboxError(f"destination port {eid} has no IP")
        logger.info(f"destination {eid} -> {ip}")
        return ip

    def create_ping(self, stations: list, dest: str, interval: float = 1.0,
                    prefix: str = "ping-", cx_names: list = None, report_timer_ms: int = 1000,
                    replace: bool = False) -> list:
        """Create one ping cross-connect per station.

        Each CX has a generic endpoint on the station running
        'lfping -I <station> -i <interval> <dest>'.  dest is an IP/hostname or a port
        EID (its current IP is used).  CXs are named <prefix><station>, endpoints
        <cx>-A.  If a CX of the same name exists it is an error, unless replace=True,
        which deletes it (and its endpoint) first.  Returns the CX names;
        start/stop/monitor/del_cx work on them.
        """
        dest_ip = self.resolve_dest(dest)
        return self.create_generic(stations, f"lfping -I {{port}} -i {interval:g} {dest_ip}",
                                   prefix=prefix, cx_names=cx_names, report_timer_ms=report_timer_ms,
                                   replace=replace, kind="ping")

    def create_generic(self, stations: list, command: str, prefix: str = "gen-", cx_names: list = None,
                       report_timer_ms: int = 1000, replace: bool = False, kind: str = "generic") -> list:
        """Create one generic cross-connect per station, running `command` on it.

        In `command`, {port} is replaced by the station's port name (e.g. sta0000),
        {eid} by its EID (1.1.sta0000) and {ip} by its current IP.  CXs are named
        <prefix><station>, endpoints <cx>-A.  If a CX of the same name exists it is an
        error, unless replace=True, which deletes it (and its endpoint) first.
        Returns the CX names; start/stop/monitor/del_cx work on them.
        """
        stations = [to_eid(s) for s in stations]
        found = self.query_ports(stations, ["alias", "ip", "phantom"])
        missing = [e for e in stations if e not in found]
        if missing:
            seen = sorted({parse_eid(e)[2] for e in self.list_ports(*parse_eid(missing[0])[:2], ["alias"])})
            raise ToolboxError(f"station(s) not found: {missing}; ports on that resource: {seen}")
        names = self._cx_names(stations, prefix, cx_names)
        self._check_existing_ping(names, replace)
        created = []
        for i, sta in enumerate(stations):
            s, r, port = parse_eid(sta)
            cx = names[i]
            endp = f"{cx}-A"
            try:
                cmd = command.format(port=port, eid=sta, ip=found[sta].get("ip", ""))
            except (KeyError, IndexError) as e:
                raise ToolboxError(f"bad placeholder {e} in command; use {{port}}, {{eid}} or {{ip}}")
            logger.info(f"creating {kind} CX {cx} on {sta}: {cmd}")
            self._post(self.command.post_add_gen_endp, f"add_gen_endp {endp}",
                       alias=endp, shelf=s, resource=r, port=port, p_type="gen_generic")
            self.command.post_set_endp_flag(name=endp, flag="ClearPortOnStart", val="1",
                                            suppress_related_commands=True)
            self._post(self.command.post_set_gen_cmd, f"set_gen_cmd {endp}", name=endp, command=cmd)
            self.command.post_set_endp_report_timer(endp_name=endp, milliseconds=str(report_timer_ms),
                                                    suppress_related_commands=True)
            self._post(self.command.post_add_cx, f"add_cx {cx}", alias=cx, test_mgr=TEST_MGR, tx_endp=endp)
            self.command.post_set_cx_report_timer(test_mgr=TEST_MGR, cx_name=cx,
                                                  milliseconds=str(report_timer_ms),
                                                  suppress_related_commands=True)
            created.append(cx)

        # generic CXs are not listed under /cx; confirm through their endpoints
        deadline = time.time() + 15
        while time.time() < deadline:
            gen = self.generic_endps(["name"])
            missing = [c for c in created if f"{c}-A" not in gen]
            if not missing:
                return created
            time.sleep(1)
        raise ToolboxError(f"{kind} CX endpoints not created: {[f'{c}-A' for c in missing]}")

    # ----- multicast ---------------------------------------------------------
    def l3_endps(self, fields: list = None) -> dict:
        """Return {endpoint name: {column: value}} for every L3 endpoint (incl. multicast)."""
        return _rows_by_key(self.query.get_endp(eid_list=["/all"], requested_col_names=fields,
                                                errors_warnings=[]))

    def create_mcast(self, upstream: str, stations: list, group: str = "224.9.9.9", dest_port: int = 9999,
                     rate=1_000_000, pkt_size: int = 1472, ttl: int = 32, tos: str = None,
                     prefix: str = "mcast-", report_timer_ms: int = 1000, replace: bool = False) -> list:
        """Create a multicast stream: one transmitter on `upstream` sending to
        group:dest_port at `rate` bps, and one receiver per station joined to the group.

        LANforge multicast uses standalone mc_udp endpoints rather than a CX.  They
        are named <prefix>tx-<upstream port> and <prefix>rx-<station>; the returned
        list (transmitter first) works with start_cx / stop_cx / monitor / del_cx.
        """
        rate = parse_rate(rate)
        us, ur, up = parse_eid(upstream)
        stations = [to_eid(s) for s in stations]
        found = self.query_ports(stations + [to_eid(upstream)], ["alias", "phantom"])
        missing = [e for e in stations + [to_eid(upstream)] if e not in found]
        if missing:
            raise ToolboxError(f"port(s) not found: {missing}")
        tos_v = tos_value(tos) if tos else None
        tx = f"{prefix}tx-{up}"
        plan = [(tx, us, ur, up, rate, "-1", "No")]
        plan += [(f"{prefix}rx-{parse_eid(s)[2]}", *parse_eid(s), 0, str(dest_port), "Yes") for s in stations]
        names = [p[0] for p in plan]

        existing = [n for n in names if n in self.l3_endps(["name"])]
        if existing:
            if not replace:
                raise ToolboxError(f"multicast endpoint(s) already exist: {existing}. Delete them with "
                                   f"del_cx, use --replace, or choose another --mcast_prefix")
            logger.info(f"replacing existing multicast endpoint(s): {existing}")
            self.del_cx(existing)
            deadline = time.time() + 15
            while any(n in self.l3_endps(["name"]) for n in existing):
                if time.time() > deadline:
                    raise ToolboxError(f"could not delete existing multicast endpoint(s): {existing}")
                time.sleep(1)

        logger.info(f"creating multicast {group}:{dest_port} from {us}.{ur}.{up} at {rate}bps "
                    f"to {len(stations)} receiver(s){'  tos=' + str(tos) if tos else ''}")
        for name, s, r, p, ep_rate, ip_port, rcv in plan:
            self._post(self.command.post_add_endp, f"add_endp {name}",
                       alias=name, shelf=s, resource=r, port=p, p_type="mc_udp", ip_port=ip_port,
                       is_rate_bursty="NO", min_rate=str(ep_rate), max_rate=str(ep_rate),
                       min_pkt=str(pkt_size), max_pkt="0", ttl=str(ttl))
            self._post(self.command.post_set_mc_endp, f"set_mc_endp {name}",
                       name=name, ttl=str(ttl), mcast_group=group, mcast_dest_port=str(dest_port),
                       rcv_mcast=rcv)
            self.command.post_set_endp_report_timer(endp_name=name, milliseconds=str(report_timer_ms),
                                                    suppress_related_commands=True)
            if tos_v:
                self._post(self.command.post_set_endp_tos, f"set_endp_tos {name}", name=name, tos=tos_v)

        deadline = time.time() + 15
        while time.time() < deadline:
            have = self.l3_endps(["name"])
            missing = [n for n in names if n not in have]
            if not missing:
                return names
            time.sleep(1)
        raise ToolboxError(f"multicast endpoints not created: {missing}")

    def generic_endps(self, fields: list = None) -> dict:
        """Return {endpoint name: {column: value}} for every generic (ping) endpoint.

        Generic CXs are not listed under /cx, so ping CXs are found through their
        endpoint, which is named <cx>-A."""
        res = self.query.get_generic(eid_list=["/all"], requested_col_names=fields, errors_warnings=[])
        if isinstance(res, dict) and "name" in res and not any(isinstance(v, dict) for v in res.values()):
            res = [{res["name"]: res}]
        return _rows_by_key(res)

    def _check_existing_ping(self, names: list, replace: bool):
        """Like _check_existing_cx, for ping CXs (detected by their generic endpoint)."""
        gen = self.generic_endps(["name"])
        existing = [n for n in names if f"{n}-A" in gen or n in self.list_cx()]
        if not existing:
            return
        if not replace:
            raise ToolboxError(f"ping CX(s) already exist: {existing}. Delete them with del_cx, "
                               f"use --replace, or choose other names (--ping_prefix/--cx_names)")
        logger.info(f"replacing existing ping CX(s): {existing}")
        self.del_cx(existing)
        deadline = time.time() + 15
        while time.time() < deadline:
            gen = self.generic_endps(["name"])
            if not any(f"{n}-A" in gen for n in existing):
                return
            time.sleep(1)
        raise ToolboxError(f"could not delete existing ping CX(s): {existing}")

    @staticmethod
    def _cx_names(stations: list, prefix: str, cx_names: list = None) -> list:
        """CX name per station: explicit names, a single name, a prefix, or <prefix><station>."""
        ports = [parse_eid(s)[2] for s in stations]
        if not cx_names:
            return [f"{prefix}{p}" for p in ports]
        if len(cx_names) == len(stations) and len(stations) > 1:
            return list(cx_names)
        if len(cx_names) == 1:
            return [cx_names[0]] if len(stations) == 1 else [f"{cx_names[0]}{p}" for p in ports]
        raise ToolboxError("--cx_names must be a single name/prefix or one name per station")

    def _check_existing_cx(self, names: list, replace: bool):
        """Fail if any CX already exists, or with replace delete them and wait until gone."""
        existing = [n for n in names if n in self.list_cx()]
        if not existing:
            return
        if not replace:
            raise ToolboxError(f"CX(s) already exist: {existing}. Delete them with del_cx, "
                               f"use --replace, or choose other names (--cx_prefix/--ping_prefix/--cx_names)")
        logger.info(f"replacing existing CX(s): {existing}")
        self.del_cx(existing)
        deadline = time.time() + 15
        while time.time() < deadline:
            if not any(n in self.list_cx() for n in existing):
                return
            time.sleep(1)
        raise ToolboxError(f"could not delete existing CX(s): {existing}")

    def _standalone_endps(self, names: list) -> set:
        """Names that are standalone L3 endpoints (multicast) rather than CXs."""
        if not names or any(n.lower() == "all" for n in names):
            return set()
        cxs = self.list_cx()
        candidates = [n for n in names if n not in cxs]
        if not candidates:
            return set()
        endps = self.l3_endps(["name"])
        return {n for n in candidates if n in endps}

    def _set_cx_state(self, names: list, state: str):
        endps = self._standalone_endps(names)
        for cx in names:
            if cx.lower() == "all":
                self.command.post_set_cx_state(test_mgr="all", cx_name="all", cx_state=state)
            elif cx in endps:
                fn = self.command.post_start_endp if state == "RUNNING" else self.command.post_stop_endp
                fn(endp_name=cx, suppress_related_commands=True)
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
        gen = self.generic_endps(["name"])
        names = self.resolve_cx(names)
        standalone = self._standalone_endps(names)
        for cx in names:
            if cx in standalone:
                logger.info(f"deleting endpoint {cx}")
                self.command.post_stop_endp(endp_name=cx, suppress_related_commands=True)
                self.command.post_rm_endp(endp_name=cx, suppress_related_commands=True)
                continue
            if cx in existing:
                endps = [e for e in (existing[cx].get("endpoints") or []) if e] or [f"{cx}-A", f"{cx}-B"]
            elif f"{cx}-A" in gen:
                endps = [f"{cx}-A"]  # ping CX: one generic endpoint
            else:
                endps = [f"{cx}-A", f"{cx}-B"]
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

        Writes <tag>_cx.csv, <tag>_endp.csv (L3 endpoints), <tag>_ping.csv (ping /
        generic endpoints) and <tag>_port.csv to csv_dir; files with no data are not
        written.  Returns {'cx': path, 'endp': path, 'ping': path, 'port': path}
        (None for files not written).
        """
        cx_names = self.resolve_cx(cx_names)
        stations = [to_eid(s) for s in (stations or [])]
        existing = self.list_cx()
        gen = self.generic_endps(["name"])
        standalone = self._standalone_endps(cx_names)
        missing = [c for c in cx_names if c not in existing and f"{c}-A" not in gen and c not in standalone]
        if missing:
            raise ToolboxError(f"CX/endpoint not found: {missing}")
        endp_names = set()
        for c in cx_names:
            if c in standalone:
                endp_names.add(c)  # multicast endpoint
            elif c in existing:
                endp_names.update([e for e in (existing[c].get("endpoints") or []) if e]
                                  or [f"{c}-A", f"{c}-B"])
            else:
                endp_names.add(f"{c}-A")  # ping CX
        if clear_counters:
            self.clear_cx_counters([c for c in cx_names if c not in standalone])

        cx_rows, endp_rows, ping_rows, port_rows = [], [], [], []
        logger.info(f"monitoring {len(cx_names)} CX(s) for {duration}s every {interval}s")
        start = time.time()
        while True:
            now = time.time()
            ts = datetime.now().isoformat(timespec="seconds")
            elapsed = round(now - start, 1)
            # Ask LANforge to push fresh L3 stats first; without this /cx and /endp can stay
            # stale for the whole run (same as l3_cxprofile.refresh_cx / multicast_profile.refresh_mc)
            self._refresh_l3(cx_names, endp_names, standalone)
            for name, d in self.list_cx().items():
                if name in cx_names:
                    row = {"timestamp": ts, "elapsed_s": elapsed, "name": name}
                    row.update(_clean(d))
                    cx_rows.append(row)
            l3_seen = set()
            for name, d in _rows_by_key(self.query.get_endp(eid_list=["/all"], errors_warnings=[])).items():
                if name in endp_names:
                    l3_seen.add(name)
                    row = {"timestamp": ts, "elapsed_s": elapsed, "name": name}
                    row.update(_clean(d))
                    endp_rows.append(row)
            # endpoints not in /endp are generic (ping) endpoints, reported under /generic
            gen_rows = self.generic_endps(GEN_FIELDS) if endp_names - l3_seen else {}
            for name, d in gen_rows.items():
                if name in endp_names:
                    row = {"timestamp": ts, "elapsed_s": elapsed, "name": name}
                    row.update(_clean(d))
                    row.update(_parse_lfping(row.pop("last results", "")))
                    ping_rows.append(row)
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
        paths = {}
        for key, rows in (("cx", cx_rows), ("endp", endp_rows), ("ping", ping_rows), ("port", port_rows)):
            paths[key] = os.path.join(csv_dir, f"{tag}_{key}.csv") if rows else None
            if rows:
                _write_csv(paths[key], rows)
        self._summary(cx_rows, cx_names)
        self._latency_summary(endp_rows, standalone)
        self._endp_summary(endp_rows, standalone)
        self._ping_summary(ping_rows)
        return paths

    def _refresh_l3(self, cx_names: list, endp_names: set, standalone: set):
        """Request fresh stats for L3 CXs and endpoints (incl. multicast) before reading them."""
        cxs = self.list_cx()
        for cx in cx_names:
            if cx in cxs:
                self.command.post_show_cxe(test_mgr="ALL", cross_connect=cx, suppress_related_commands=True)
        for e in sorted(endp_names):
            if e in standalone or any(e in (cxs.get(c, {}).get("endpoints") or []) for c in cx_names):
                self.command.post_nc_show_endpoints(endpoint=e, suppress_related_commands=True)

    @staticmethod
    def _summary(cx_rows: list, cx_names: list):
        """Log average rx bps per CX side over the samples taken while running."""
        for cx in cx_names:
            rows = [r for r in cx_rows if r["name"] == cx and str(r.get("state", "")).lower() == "run"]
            if not rows or "bps rx a" not in rows[0]:
                continue  # not running, or a ping CX (see _ping_summary)
            logger.info(f"{cx}: avg rx A={_avg(rows, 'bps rx a') / 1e6:.2f} Mbps  "
                        f"avg rx B={_avg(rows, 'bps rx b') / 1e6:.2f} Mbps  "
                        f"last state={rows[-1].get('state')}")

    @staticmethod
    def _latency_summary(endp_rows: list, standalone: set):
        """Log average latency, jitter and rx drop % per CX endpoint (packets it received)."""
        by_name = {}
        for r in endp_rows:
            if r["name"] not in standalone:
                by_name.setdefault(r["name"], []).append(r)
        for name, rows in sorted(by_name.items()):
            if "delay" not in rows[0]:
                continue
            drop = rows[-1].get("rx drop %")
            drop = f"{_num(drop):.2f}%" if drop not in (None, "") else "n/a"
            logger.info(f"{name}: avg rx latency={_avg(rows, 'delay'):.2f} ms  "
                        f"avg jitter={_avg(rows, 'jitter'):.2f} ms  rx drop={drop}")

    @staticmethod
    def _endp_summary(endp_rows: list, names: set):
        """Log average rx / tx rate for standalone (multicast) endpoints."""
        for name in sorted(names):
            rows = [r for r in endp_rows if r["name"] == name]
            if rows:
                logger.info(f"{name}: avg rx={_avg(rows, 'rx rate') / 1e6:.2f} Mbps  "
                            f"avg tx={_avg(rows, 'tx rate') / 1e6:.2f} Mbps")

    @staticmethod
    def _ping_summary(ping_rows: list):
        """Log sent / received / loss and the last RTT for each ping endpoint."""
        last = {}
        for r in ping_rows:
            last[r["name"]] = r
        for name, r in last.items():
            tx = _num(r.get("tx pkts"))
            rx = _num(r.get("rx pkts"))
            loss = (100.0 * (tx - rx) / tx) if tx else 0.0
            logger.info(f"{name}: ping sent={tx:g} received={rx:g} loss={loss:.1f}%  "
                        f"rtt min/avg/max={r.get('rtt_min_ms', '')}/{r.get('rtt_avg_ms', '')}/"
                        f"{r.get('rtt_max_ms', '')} ms  last rtt={r.get('rtt_ms', '')} ms")


# lfping prints one line per reply, e.g.
#   64 bytes from 192.168.50.217: icmp_seq=16 ttl=64 time=3.14 ms *** drop: 0 (0, 0.000)
#   rx: 16  fail: 0  bytes: 1024 min/avg/max: 1.200/5.472/48.800 gap: 1.002 ...
_LFPING_FIELDS = (
    ("icmp_seq", re.compile(r"icmp_seq=(\d+)")),
    ("rtt_ms", re.compile(r"time=([\d.]+) ms")),
    ("lfping_drop", re.compile(r"drop: (\d+)")),
    ("lfping_rx", re.compile(r"rx: (\d+)")),
    ("lfping_fail", re.compile(r"fail: (\d+)")),
)
_LFPING_MINAVGMAX = re.compile(r"min/avg/max: ([\d.]+)/([\d.]+)/([\d.]+)")


def _parse_lfping(last_results: str) -> dict:
    """Reduce LANforge's 'last results' (every lfping line so far) to the newest line,
    plus its numbers as separate columns."""
    lines = [ln for ln in str(last_results or "").splitlines() if ln.strip()]
    line = lines[-1].strip() if lines else ""
    out = {"last_line": line}
    for key, rx in _LFPING_FIELDS:
        m = rx.search(line)
        out[key] = m.group(1) if m else ""
    m = _LFPING_MINAVGMAX.search(line)
    out["rtt_min_ms"], out["rtt_avg_ms"], out["rtt_max_ms"] = m.groups() if m else ("", "", "")
    return out


def _num(v) -> float:
    try:
        return float(v)
    except (TypeError, ValueError):
        return 0.0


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
_FMT = argparse.RawDescriptionHelpFormatter
_LIST = "Comma-separated list (a,b,c) or @file to read one per line from a file."


def _add_station_args(p):
    p.add_argument("--radio", required=True,
                   help="Radio to create the stations on, as shelf.resource.radio, e.g. 1.1.wiphy0.")
    p.add_argument("--num_stations", type=int, default=1,
                   help="Number of stations to create. Default: 1.")
    p.add_argument("--ssid", required=True,
                   help="SSID of the AP the stations connect to.")
    p.add_argument("--passwd", "--password", dest="passwd", default=None,
                   help="WiFi passphrase/key. Not needed for --security open.")
    p.add_argument("--security", default="wpa2", choices=list(SECURITY),
                   help="Security type. wpa3 also sets PMF (802.11w) to required. Default: wpa2.")
    p.add_argument("--sta_prefix", default="sta",
                   help="Station name prefix; names are <prefix><4-digit id>, e.g. sta0000. Default: sta.")
    p.add_argument("--start_id", type=int, default=0,
                   help="Number of the first station, e.g. 5 -> sta0005, sta0006, ... Default: 0.")
    p.add_argument("--mode", default=None,
                   help="WiFi mode number passed to add_sta (see LANforge add_sta docs). Default: AUTO.")
    p.add_argument("--bandwidth", default="AUTO", type=str.upper, choices=list(BANDWIDTH),
                   help="Maximum station channel width in MHz. AUTO uses the widest the band/AP "
                        "allows. Default: AUTO.")
    p.add_argument("--report_timer", type=int, default=1000,
                   help="How often LANforge refreshes the station's port stats, in ms. Default: 1000.")
    p.add_argument("--replace", action="store_true",
                   help="If stations with the same names exist, delete and recreate them. "
                        "Without this, existing stations are an error.")
    p.add_argument("--no_wait_ip", action="store_true",
                   help="Return right after creating the stations instead of waiting for an IP.")
    p.add_argument("--ip_timeout", type=int, default=120,
                   help="Seconds to wait for every station to get an IP before failing. Default: 120.")


def _add_cx_args(p):
    p.add_argument("--upstream", required=True,
                   help="Upstream (A side) port, e.g. 1.1.eth2. Each CX runs between this port "
                        "and one station.")
    p.add_argument("--traffic_type", default="lf_udp",
                   choices=["lf_udp", "lf_tcp", "lf_udp6", "lf_tcp6"],
                   help="Layer-3 protocol: UDP or TCP, over IPv4 or IPv6 (the 6 variants). "
                        "Default: lf_udp.")
    p.add_argument("--rate_down", default="1M",
                   help="Rate the upstream port sends to each station (downstream), in bps; "
                        "K/M/G suffixes allowed, e.g. 10M. Default: 1M.")
    p.add_argument("--rate_up", default="0",
                   help="Rate each station sends to the upstream port (upstream), in bps; "
                        "K/M/G allowed. 0 sends nothing. Default: 0.")
    p.add_argument("--pkt_size", type=int, default=-1,
                   help="Packet size in bytes including headers; -1 lets LANforge choose. Default: -1.")
    p.add_argument("--cx_prefix", default="l3tb-",
                   help="CX name prefix; CXs are named <prefix><station>, e.g. l3tb-sta0000. "
                        "Default: l3tb-.")
    p.add_argument("--cx_names", default=None,
                   help="Override CX names: one name (single station), one name per station "
                        "(a,b,c or @file), or a single prefix for several stations.")
    p.add_argument("--tos", default=None,
                   help="QoS: ToS for both endpoints: BK, BE, VI, VO, Voice, Video or a number "
                        "(e.g. 0xb8). Several values (e.g. BK,BE,VI,VO) create one CX per station "
                        "per ToS, named <cx>-<tos>. Default: none.")


def _add_monitor_args(p):
    p.add_argument("--duration", type=int, default=30,
                   help="How long to collect stats, in seconds. Default: 30.")
    p.add_argument("--interval", type=float, default=1.0,
                   help="Seconds between samples. Default: 1.")
    p.add_argument("--csv_dir", default=".",
                   help="Directory for the CSV files; created if missing. Default: current directory.")
    p.add_argument("--tag", default=None,
                   help="CSV file name prefix: files are <tag>_cx.csv, <tag>_endp.csv, <tag>_ping.csv, "
                        "<tag>_port.csv (only those with data are written). "
                        "Default: l3tb_<date>_<time>.")
    p.add_argument("--no_clear_counters", action="store_true",
                   help="Do not reset the CX counters before sampling (by default they are cleared).")


def _sub(sub, name, help_text, description, examples, aliases=()):
    epilog = "examples:\n" + "\n".join(f"  lf_l3_toolbox.py --mgr 192.168.50.103 {e}" for e in examples)
    return sub.add_parser(name, aliases=list(aliases), help=help_text, formatter_class=_FMT,
                          description=description, epilog=epilog)


def command_options_text(parser: argparse.ArgumentParser, overrides: dict = None) -> str:
    """Every subcommand's options, formatted like --help, for the main --help.

    overrides maps a subcommand name to another parser to describe it (used by
    lf_l4_toolbox.py for the station commands it hands to this script)."""
    overrides = overrides or {}
    sub = next(a for a in parser._actions if isinstance(a, argparse._SubParsersAction))
    out, seen = ["command options (also shown by '<command> --help'):"], set()
    for name, sp in sub.choices.items():
        sp = overrides.get(name, sp)
        if id(sp) in seen:
            continue  # alias, e.g. ports_up
        seen.add(id(sp))
        actions = [a for a in sp._actions if not isinstance(a, argparse._HelpAction)]
        fmt = argparse.HelpFormatter(prog=name, width=100, max_help_position=30)
        if actions:
            fmt.add_arguments(actions)
            body = fmt.format_help().rstrip("\n")
        else:
            body = "(no options)"
        out.append(f"\n  {name}:\n" + "\n".join("    " + ln if ln else ln for ln in body.split("\n")))
    return "\n".join(out) + "\n\n"


def _doc_examples() -> str:
    """The EXAMPLE section of the module docstring, evenly indented, for --help."""
    text = __doc__.split("EXAMPLE:")[1].split("EXIT CODE:")[0]
    first, _, rest = text.partition("\n")
    body = (first.strip() + "\n" + textwrap.dedent(rest)).strip("\n")
    return "examples:\n" + textwrap.indent(body, "  ") + "\n"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="lf_l3_toolbox.py",
        formatter_class=_FMT,
        description=(HELP_SUMMARY + "\n"
                     "Run 'lf_l3_toolbox.py <command> --help' for the options of each command.\n\n"
                     "Where station and CX names are stored:\n"
                     "  create_stations / get_stations --out_file stations.txt  -> station EIDs\n"
                     "  create_cx / create_ping --out_file cxs.txt              -> CX names\n"
                     "  Each file is plain text, one name per line, at the path you give (relative to\n"
                     "  the current directory).  Pass it to the next step with @file, e.g.\n"
                     "  --stations @stations.txt or --cx @cxs.txt.  LANforge itself keeps the stations\n"
                     "  and CXs; the files only record which ones this test uses."),
        epilog=_doc_examples())
    parser.add_argument("--mgr", "--lfmgr", dest="mgr", default="localhost",
                        help="IP or hostname of the LANforge manager (where the GUI runs). "
                             "Default: localhost.")
    parser.add_argument("--mgr_port", type=int, default=8080,
                        help="LANforge HTTP API port. Default: 8080.")
    parser.add_argument("--log_level", default="info", choices=["debug", "info", "warning", "error"],
                        help="Toolbox logging level. Default: info.")
    parser.add_argument("--debug", action="store_true",
                        help="Print LANforge API request/response debug output.")
    parser.add_argument("--help_summary", action="store_true",
                        help="Print a one-line summary of what this script does and exit.")
    sub = parser.add_subparsers(dest="subcommand", required=True, metavar="command")

    p = _sub(sub, "create_stations", "create stations and wait for IP",
             "Create WiFi stations on a radio, enable DHCP, admin them up and wait for an IP.\n"
             "Prints the station EIDs; --out_file also writes them for later steps.",
             ["create_stations --radio 1.1.wiphy3 --num_stations 1 --ssid ax1800_2g "
              "--passwd lf_ax1800_2g --security wpa2 --out_file stations.txt"])
    _add_station_args(p)
    p.add_argument("--out_file",
                   help="File to save the station EIDs in (e.g. stations.txt). Plain text, one EID per line "
                   "(e.g. 1.1.sta0000), written to the given path (relative to the current directory). "
                   "Later steps read it with --stations @<file>. Nothing is saved without this option.")

    p = _sub(sub, "get_stations", "use existing stations: verify, optionally wait for IP, write their EIDs",
             "Use stations that already exist instead of creating them.  Select them by name with\n"
             "--stations, or find them by --radio and/or --sta_prefix (with neither, every WiFi\n"
             "station on --resource is used).  Fails if none are found or one has no IP.",
             ["get_stations --radio 1.1.wiphy3 --out_file stations.txt",
              "get_stations --stations 1.1.sta0000 --admin_up --out_file stations.txt"])
    p.add_argument("--stations", default=None,
                   help="Exact stations to use; all must exist. " + _LIST)
    p.add_argument("--radio", default=None,
                   help="Find the stations whose parent radio is this, e.g. 1.1.wiphy3.")
    p.add_argument("--sta_prefix", default=None,
                   help="Only use stations whose name starts with this, e.g. sta00.")
    p.add_argument("--resource", type=int, default=1,
                   help="Resource to search when neither --stations nor --radio is given. Default: 1.")
    p.add_argument("--admin_up", action="store_true",
                   help="Admin the stations up before checking them.")
    p.add_argument("--no_wait_ip", action="store_true",
                   help="Do not wait for or require an IP on each station.")
    p.add_argument("--ip_timeout", type=int, default=120,
                   help="Seconds to wait for every station to have an IP before failing. Default: 120.")
    p.add_argument("--out_file",
                   help="File to save the station EIDs in (e.g. stations.txt). Plain text, one EID per line "
                   "(e.g. 1.1.sta0000), written to the given path (relative to the current directory). "
                   "Later steps read it with --stations @<file>. Nothing is saved without this option.")

    p = _sub(sub, "create_cx", "create L3 CXs between upstream and stations",
             "Create one Layer-3 cross-connect per station: side A on --upstream, side B on the\n"
             "station.  Checks that the stations and upstream port exist first.  Prints the CX names;\n"
             "--out_file also writes them for later steps.",
             ["create_cx --upstream 1.1.eth2 --stations @stations.txt --rate_down 10M --rate_up 1M "
              "--out_file cxs.txt"])
    p.add_argument("--stations", required=True,
                   help="Stations (or other ports) for side B, one CX each. " + _LIST)
    _add_cx_args(p)
    p.add_argument("--replace", action="store_true",
                   help="If CXs with the same names exist, delete them (and their endpoints) and "
                        "recreate them. Without this, existing CXs are an error.")
    p.add_argument("--out_file",
                   help="File to save the CX names in (e.g. cxs.txt). Plain text, one name per line "
                        "(e.g. l3tb-sta0000), written to the given path (relative to the current "
                        "directory). Later steps read it with --cx @<file>. Nothing is saved without "
                        "this option.")

    p = _sub(sub, "create_ping", "create ping (lfping) CXs, one per station",
             "Create one ping cross-connect per station.  Each runs 'lfping' on the station to\n"
             "--dest.  Use start_cx / monitor / stop_cx / del_cx on the CX names like any other CX;\n"
             "monitor writes the ping results (sent, received, dropped, delay) to <tag>_ping.csv.\n"
             "Prints the CX names; --out_file also writes them for later steps.",
             ["create_ping --stations @stations.txt --dest 1.1.eth2 --out_file pings.txt",
              "create_ping --stations 1.1.sta0000 --dest 192.168.50.1 --interval 0.2"])
    p.add_argument("--stations", required=True,
                   help="Stations to ping from, one ping CX each. " + _LIST)
    p.add_argument("--dest", required=True,
                   help="What to ping: an IP address or hostname, or a port EID such as 1.1.eth2 "
                        "(its current IP is used).")
    p.add_argument("--interval", type=float, default=1.0,
                   help="Seconds between pings (lfping -i). Default: 1.")
    p.add_argument("--ping_prefix", default="ping-",
                   help="CX name prefix; CXs are named <prefix><station>, e.g. ping-sta0000. "
                        "Default: ping-.")
    p.add_argument("--cx_names", default=None,
                   help="Override CX names: one name (single station), one name per station "
                        "(a,b,c or @file), or a single prefix for several stations.")
    p.add_argument("--replace", action="store_true",
                   help="If CXs with the same names exist, delete them (and their endpoints) and "
                        "recreate them. Without this, existing CXs are an error.")
    p.add_argument("--out_file",
                   help="File to save the CX names in (e.g. pings.txt). Plain text, one name per line "
                        "(e.g. ping-sta0000), written to the given path (relative to the current "
                        "directory). Later steps read it with --cx @<file>. Nothing is saved without "
                        "this option.")

    p = _sub(sub, "create_generic", "create generic CXs running a command on each station",
             "Create one generic cross-connect per station, running --cmd on the station.\n"
             "In --cmd, {port} becomes the station port (sta0000), {eid} its EID (1.1.sta0000)\n"
             "and {ip} its IP.  Use start_cx / monitor / stop_cx / del_cx on the CX names;\n"
             "monitor writes the results to <tag>_ping.csv (all generic CXs share that file).",
             ["create_generic --stations @stations.txt --cmd 'lfping -I {port} -i 0.5 192.168.50.1' "
              "--out_file gen.txt",
              "create_generic --stations @stations.txt --cmd 'iperf3 -c 192.168.50.217 -B {ip} -t 30' "
              "--gen_prefix iperf-"])
    p.add_argument("--stations", required=True,
                   help="Stations to run the command on, one generic CX each. " + _LIST)
    p.add_argument("--cmd", required=True,
                   help="Command to run on each station; quote it. Placeholders: {port}, {eid}, {ip}.")
    p.add_argument("--gen_prefix", default="gen-",
                   help="CX name prefix; CXs are named <prefix><station>, e.g. gen-sta0000. Default: gen-.")
    p.add_argument("--cx_names", default=None,
                   help="Override CX names: one name (single station), one name per station "
                        "(a,b,c or @file), or a single prefix for several stations.")
    p.add_argument("--replace", action="store_true",
                   help="If CXs with the same names exist, delete them (and their endpoints) and "
                        "recreate them. Without this, existing CXs are an error.")
    p.add_argument("--out_file",
                   help="File to save the CX names in (e.g. gen.txt). Plain text, one name per line, "
                        "written to the given path (relative to the current directory). Later steps "
                        "read it with --cx @<file>. Nothing is saved without this option.")

    p = _sub(sub, "create_mcast", "create a multicast stream from upstream to stations",
             "Create a multicast stream: one transmitter on --upstream sending to --group:--dest_port,\n"
             "and one receiver per station joined to the group.  LANforge multicast uses endpoints,\n"
             "not CXs; they are named <prefix>tx-<upstream port> and <prefix>rx-<station>.\n"
             "start_cx / monitor / stop_cx / del_cx accept these endpoint names; monitor writes them\n"
             "to <tag>_endp.csv.",
             ["create_mcast --upstream 1.1.eth2 --stations @stations.txt --rate 5M --out_file mcast.txt",
              "create_mcast --upstream 1.1.eth2 --stations @stations.txt --group 224.1.1.2 --tos VI"])
    p.add_argument("--upstream", required=True,
                   help="Port that transmits the multicast stream, e.g. 1.1.eth2.")
    p.add_argument("--stations", required=True,
                   help="Stations that receive (join) the multicast group. " + _LIST)
    p.add_argument("--group", default="224.9.9.9",
                   help="Multicast group IP address. Default: 224.9.9.9.")
    p.add_argument("--dest_port", type=int, default=9999,
                   help="Multicast destination UDP port. Default: 9999.")
    p.add_argument("--rate", default="1M",
                   help="Transmit rate in bps; K/M/G suffixes allowed, e.g. 5M. Default: 1M.")
    p.add_argument("--pkt_size", type=int, default=1472,
                   help="Packet size in bytes. Default: 1472.")
    p.add_argument("--ttl", type=int, default=32,
                   help="Multicast TTL. Default: 32.")
    p.add_argument("--tos", default=None,
                   help="QoS: ToS for the endpoints: BK, BE, VI, VO, Voice, Video or a number. Default: none.")
    p.add_argument("--mcast_prefix", default="mcast-",
                   help="Endpoint name prefix: <prefix>tx-<port>, <prefix>rx-<station>. Default: mcast-.")
    p.add_argument("--replace", action="store_true",
                   help="If endpoints with the same names exist, delete and recreate them. "
                        "Without this, existing endpoints are an error.")
    p.add_argument("--out_file",
                   help="File to save the endpoint names in (e.g. mcast.txt). Plain text, one name per "
                        "line, transmitter first, written to the given path (relative to the current "
                        "directory). Later steps read it with --cx @<file>. Nothing is saved without "
                        "this option.")

    for name, verb, desc in (("start_cx", "start", "Start (run) cross-connects."),
                             ("stop_cx", "stop", "Stop cross-connects; they can be started again."),
                             ("del_cx", "delete", "Delete cross-connects and their A/B endpoints.")):
        p = _sub(sub, name, f"{verb} CXs", desc, [f"{name} --cx @cxs.txt", f"{name} --cx l3tb-sta0000"])
        p.add_argument("--cx", required=True,
                       help=f"Cross-connects to {verb} (L3, ping, generic, or multicast endpoint "
                            "names): a,b,c, @file, or 'all' for every L3 CX on the system.")

    p = _sub(sub, "monitor", "collect CX/endpoint/port stats to CSV",
             "Sample CX, endpoint and (with --stations) station port stats every --interval seconds\n"
             "for --duration seconds and write them to CSV: <tag>_cx.csv, <tag>_endp.csv (L3),\n"
             "<tag>_ping.csv (ping CXs) and <tag>_port.csv.  Start the CXs first with start_cx.",
             ["monitor --cx @cxs.txt --stations @stations.txt --duration 30 --csv_dir ./out --tag run1"])
    p.add_argument("--cx", required=True,
                   help="Cross-connects to sample: names a,b,c, @file, or 'all'.")
    p.add_argument("--stations", default=None,
                   help="Also sample these stations' port stats (IP, signal, rates) into <tag>_port.csv. "
                        + _LIST)
    _add_monitor_args(p)

    p = _sub(sub, "del_stations", "delete stations",
             "Delete stations.",
             ["del_stations --stations @stations.txt"])
    p.add_argument("--stations", required=True, help="Stations to delete. " + _LIST)

    p = _sub(sub, "stations_up", "admin up stations (or ports), optionally wait for IP",
             "Admin up stations (or any ports).  ports_up is an alias.",
             ["stations_up --stations @stations.txt --wait_ip",
              "stations_up --stations 1.1.sta0000,1.1.sta0001"],
             aliases=["ports_up"])
    p.add_argument("--stations", "--ports", dest="stations", required=True,
                   help="Stations or ports to admin up; all must exist. " + _LIST)
    p.add_argument("--wait_ip", action="store_true",
                   help="Wait until every station has an IP; fail if one does not within --timeout.")
    p.add_argument("--timeout", type=int, default=120,
                   help="Seconds to wait with --wait_ip. Default: 120.")

    p = _sub(sub, "stations_down", "admin down stations (or ports), optionally wait until down",
             "Admin down stations (or any ports).  ports_down is an alias.",
             ["stations_down --stations @stations.txt --wait",
              "stations_down --stations 1.1.sta0000"],
             aliases=["ports_down"])
    p.add_argument("--stations", "--ports", dest="stations", required=True,
                   help="Stations or ports to admin down; all must exist. " + _LIST)
    p.add_argument("--wait", action="store_true",
                   help="Wait until LANforge reports every port down; fail if not within --timeout.")
    p.add_argument("--timeout", type=int, default=30,
                   help="Seconds to wait with --wait. Default: 30.")

    p = _sub(sub, "reset_ports", "reset stations (or ports), optionally wait for IP",
             "Reset stations (or any ports) with LANforge reset_port: a station disconnects and\n"
             "re-associates.  Use --wait_ip to wait until each has an IP again.",
             ["reset_ports --stations @stations.txt --wait_ip",
              "reset_ports --stations 1.1.sta0000"])
    p.add_argument("--stations", "--ports", dest="stations", required=True,
                   help="Stations or ports to reset; all must exist. " + _LIST)
    p.add_argument("--wait_ip", action="store_true",
                   help="Wait until every station has an IP again; fail if one does not within --timeout.")
    p.add_argument("--timeout", type=int, default=120,
                   help="Seconds to wait with --wait_ip. Default: 120.")

    _sub(sub, "list_cx", "list existing CXs and their state",
         "List every cross-connect on the system with its state and type.", ["list_cx"])

    parser.epilog = command_options_text(parser) + parser.epilog
    return parser


def main(argv=None) -> int:
    # --help_summary works on its own, without a command
    if "--help_summary" in (sys.argv[1:] if argv is None else argv):
        print(HELP_SUMMARY)
        return 0
    args = build_parser().parse_args(argv)
    logging.basicConfig(level=getattr(logging, args.log_level.upper()),
                        format="%(asctime)s %(levelname)-7s %(message)s")
    try:
        tb = L3Toolbox(mgr=args.mgr, mgr_port=args.mgr_port, debug=args.debug)
        c = args.subcommand
        if c == "create_stations":
            eids = tb.create_stations(args.radio, args.num_stations, args.ssid, args.passwd,
                                      args.security, args.sta_prefix, args.start_id, args.mode,
                                      not args.no_wait_ip, args.ip_timeout,
                                      args.bandwidth, args.replace, args.report_timer)
            print("\n".join(eids))
            if args.out_file:
                write_list(args.out_file, eids)
        elif c == "get_stations":
            eids = tb.get_stations(read_list(args.stations), args.radio, args.sta_prefix,
                                   args.resource, args.admin_up, not args.no_wait_ip, args.ip_timeout)
            print("\n".join(eids))
            if args.out_file:
                write_list(args.out_file, eids)
        elif c == "create_cx":
            cxs = tb.create_cx(args.upstream, read_list(args.stations), args.traffic_type,
                               args.rate_down, args.rate_up, args.pkt_size, args.cx_prefix,
                               read_list(args.cx_names) or None, replace=args.replace,
                               tos=read_list(args.tos))
            print("\n".join(cxs))
            if args.out_file:
                write_list(args.out_file, cxs)
        elif c == "create_ping":
            cxs = tb.create_ping(read_list(args.stations), args.dest, args.interval,
                                 args.ping_prefix, read_list(args.cx_names) or None,
                                 replace=args.replace)
            print("\n".join(cxs))
            if args.out_file:
                write_list(args.out_file, cxs)
        elif c == "create_generic":
            cxs = tb.create_generic(read_list(args.stations), args.cmd, args.gen_prefix,
                                    read_list(args.cx_names) or None, replace=args.replace)
            print("\n".join(cxs))
            if args.out_file:
                write_list(args.out_file, cxs)
        elif c == "create_mcast":
            names = tb.create_mcast(args.upstream, read_list(args.stations), args.group, args.dest_port,
                                    args.rate, args.pkt_size, args.ttl, args.tos, args.mcast_prefix,
                                    replace=args.replace)
            print("\n".join(names))
            if args.out_file:
                write_list(args.out_file, names)
        elif c == "reset_ports":
            tb.reset_ports(read_list(args.stations), args.wait_ip, args.timeout)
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
        elif c in ("stations_up", "ports_up"):
            tb.stations_up(read_list(args.stations), args.wait_ip, args.timeout)
        elif c in ("stations_down", "ports_down"):
            tb.stations_down(read_list(args.stations), args.wait, args.timeout)
        elif c == "list_cx":
            for name, d in tb.list_cx().items():
                print(f"{name:30} {d.get('state', ''):10} {d.get('type', '')}")
        else:
            raise ToolboxError(f"unknown command: {c}")
    except ToolboxError as e:
        logger.error(str(e))
        return 1
    except Exception:
        logger.exception("toolbox failed")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
