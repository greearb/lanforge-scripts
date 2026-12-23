#!/usr/bin/env python3
r"""
NAME:       lf_wanlink_toolbox.py

PURPOSE:    Modular WANLink (network impairment) "toolbox" built on the generated
            LANforge API (lanforge_client/lanforge_api.py) and on lf_l3_toolbox.py.
            Based on py-scripts/lf_create_wanlink.py.

            A WANLink sits between two LANforge ports (endpoint A and endpoint B)
            and impairs the traffic passing through it: rate limit, latency,
            jitter, drops, duplicates and reordering, set the same for both
            directions or separately per side.  Each step is a separate building
            block, usable either as a CLI subcommand or as a method on the
            WanlinkToolbox class:

                create_test_ports create two virtual redirect-device pairs so traffic
                                  can run through a WANLink without any cabling:
                                  rd0a <-> rd0b ==WANLink== rd1b <-> rd1a
                del_test_ports    delete those redirect-device pairs
                create_wanlink    create a WANLink between two ports with impairments
                set_impairment    change impairments of an existing WANLink (only the
                                  options given change; works while it is running)
                passthrough       turn pass-through (no impairment) on or off without
                                  stopping traffic
                pcap              start or stop packet capture on the WANLink endpoints
                start_cx          start WANLinks
                monitor           sample WANLink and endpoint stats (rates, packets,
                                  drops, dups, out-of-order) to CSV for a duration
                stop_cx           stop WANLinks
                del_cx            delete WANLinks and their endpoints
                list_wl           list WANLinks, their state and impairment settings

            Each call performs exactly one step and exits.  Steps share state
            through plain text files: create_wanlink --out_file writes the WANLink
            name, and later steps read it with @file.  Traffic through the WANLink
            comes from lf_l3_toolbox.py / lf_l4_toolbox.py or another source.

            Self-contained test (no cabling, nothing on the real network):
            create_test_ports makes rd0a<->rd0b and rd1a<->rd1b with IPs on rd0a and
            rd1a (none on rd0b / rd1b); put the WANLink on rd0b / rd1b and run lf_l3_toolbox.py traffic
            from rd0a to rd1a, which then has to pass through the WANLink.  See
            lf_wanlink_toolbox_example.sh.

            Side A impairs packets received on port A and sent out port B; side B
            the reverse.  Options ending in _a / _b apply to one side only and
            override the option without a suffix, which applies to both sides.

EXAMPLE:    # 1. WANLink between eth1 and eth2: 10 Mbps, 50 ms, 1% loss both ways
            ./lf_wanlink_toolbox.py --mgr 192.168.50.103 create_wanlink \
                --name wl-test --port_a 1.1.eth1 --port_b 1.1.eth2 \
                --speed 10M --latency 50 --drop_freq 1% --replace --out_file wl.txt

            #    or asymmetric: 20 Mbps A->B, 5 Mbps B->A, jitter on side B only
            ./lf_wanlink_toolbox.py --mgr 192.168.50.103 create_wanlink \
                --name wl-test --port_a 1.1.eth1 --port_b 1.1.eth2 \
                --speed_a 20M --speed_b 5M --latency 30 \
                --max_jitter_b 20 --jitter_freq_b 10% --replace --out_file wl.txt

            # 2. run and collect 30s of stats to CSV
            ./lf_wanlink_toolbox.py --mgr 192.168.50.103 start_cx --cx @wl.txt
            ./lf_wanlink_toolbox.py --mgr 192.168.50.103 monitor --cx @wl.txt \
                --duration 30 --csv_dir ./results --tag wl_50ms

            # 3. change impairments while running, collect again
            ./lf_wanlink_toolbox.py --mgr 192.168.50.103 set_impairment --cx @wl.txt \
                --latency 200 --drop_freq 5%
            ./lf_wanlink_toolbox.py --mgr 192.168.50.103 monitor --cx @wl.txt \
                --duration 30 --csv_dir ./results --tag wl_200ms

            #    remove all impairment without stopping traffic, then restore it
            ./lf_wanlink_toolbox.py --mgr 192.168.50.103 passthrough --cx @wl.txt --mode on
            ./lf_wanlink_toolbox.py --mgr 192.168.50.103 passthrough --cx @wl.txt --mode off

            # 4. stop, optional cleanup
            ./lf_wanlink_toolbox.py --mgr 192.168.50.103 stop_cx --cx @wl.txt
            ./lf_wanlink_toolbox.py --mgr 192.168.50.103 del_cx --cx @wl.txt

            # Python use
            from lf_wanlink_toolbox import WanlinkToolbox
            tb = WanlinkToolbox(mgr="192.168.50.103")
            wl = tb.create_wanlink("wl-test", "1.1.eth1", "1.1.eth2",
                                   impair={"speed": "10M", "latency": 50, "drop_freq": "1%"})
            tb.start_cx([wl])
            tb.monitor([wl], duration=30, csv_dir="results")
            tb.set_impairment(wl, impair={"latency": 200})
            tb.stop_cx([wl])

EXIT CODE:  0 on success, 1 on failure.

NOTES:      Requires the LANforge GUI to be running on the manager (it serves
            the HTTP API on port 8080).  lf_l3_toolbox.py must be in the same
            directory.  Both WANLink ports must be on the same resource, exist, be
            admin up and have link.  WANLink ports must NOT have an IP address:
            LANforge removes it (and turns off receive/send offload), so do not put
            a WANLink on a port you also use for management or traffic generation.
            Frequencies (drop, dup, jitter, reorder) are out of 1,000,000 packets;
            a % suffix is accepted, e.g. 1% = 10000.  Drops are random.  LANforge's
            drop-every-Xth-packet option (DropXthPkt, GUI: Drop-Xth) is not offered:
            on LANforge 5.5.4 it stops all drops, so --drop_freq turns it off.
"""
import argparse
import logging
import os
import sys
import time
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lf_l3_toolbox as l3  # noqa: E402
from lf_l3_toolbox import (L3Toolbox, ToolboxError, TEST_MGR, parse_eid, to_eid,  # noqa: E402
                           parse_rate, read_list, write_list, _rows_by_key, _clean, _write_csv, _num)

logger = logging.getLogger("lf_wanlink_toolbox")

HELP_SUMMARY = "Modular WANLink (network impairment) toolbox using the LANforge API (lanforge_client)."

# Impairments: option name -> (set_wanlink_info parameter, create_wanlink default, help)
# Defaults match py-scripts/lf_create_wanlink.py.
IMPAIRMENTS = {
    "speed": ("speed", "1000000",
              "Maximum rate in bps the WANLink passes; K/M/G allowed, e.g. 10M."),
    "latency": ("latency", "20",
                "Base latency added to every packet, in ms (add 'us' for microseconds, e.g. 500us)."),
    "max_jitter": ("max_jitter", "10",
                   "Maximum extra jitter delay, in ms (or 'us'). Only applied with --jitter_freq."),
    "jitter_freq": ("jitter_freq", "0",
                    "How many packets per 1,000,000 get jitter applied; % allowed, e.g. 10%."),
    "drop_freq": ("drop_freq", "0",
                  "How many packets per 1,000,000 to drop; % allowed, e.g. 1% = 10000."),
    "dup_freq": ("dup_freq", "0",
                 "How many packets per 1,000,000 to duplicate; % allowed."),
    "reorder_freq": ("reorder_freq", "0",
                     "How many packets per 1,000,000 to send out of order; % allowed."),
    "min_drop_amt": ("min_drop_amt", "1", "Minimum number of packets dropped in a row."),
    "max_drop_amt": ("max_drop_amt", "1", "Maximum number of packets dropped in a row."),
    "min_reorder_amt": ("min_reorder_amt", "1", "Minimum number of packets by which to reorder."),
    "max_reorder_amt": ("max_reorder_amt", "10", "Maximum number of packets by which to reorder."),
    "extra_buffer": ("extra_buffer", "-1",
                     "Extra backlog buffer before dropping, in units of 1024 bytes; -1 = AUTO."),
    "max_lateness": ("max_lateness", "AUTO",
                     "Maximum unintended delay in ms before a packet is dropped; AUTO by default."),
}
FREQ_KEYS = ("jitter_freq", "drop_freq", "dup_freq", "reorder_freq")

# /wl columns: None = every column.  The packet columns are named with HTML entities
# ('pkt tx a&nbsp;&#x2192;&nbsp;b') that LANforge does not match when requested by name,
# so all columns are fetched and the keys tidied (_tidy_key) instead.
WL_FIELDS = None
# WANLink states that mean it cannot run (usually a port is down, has no IP or is missing)
WL_NOT_RUNNING = ("WAITING", "PHANTOM", "FTM_WAIT")
# /wl-endp columns sampled by monitor()
WL_ENDP_FIELDS = ["name", "run", "max+rate", "delay", "maxjitter", "jitfreq+%25", "dropfreq+%25",
                  "dupfreq+%25", "reordfrq+%25", "rx+pkts", "rx+bytes", "rx+rate+%283s%29",
                  "tx+pkts", "tx+bytes", "tx+rate", "tx+rate+%283s%29", "dropped", "dup+pkts",
                  "ooo+pkts", "tx-failed", "failed-late", "tx+drop+%25", "buffer", "extrabuf",
                  "serdelay", "elapsed"]


def parse_freq(val) -> str:
    """Per-million frequency: '1%' -> '10000', '0.5%' -> '5000', '250' -> '250'."""
    s = str(val).strip()
    if s.endswith("%"):
        return str(int(round(float(s[:-1]) * 10_000)))
    return str(int(float(s)))


def _tidy_key(k: str) -> str:
    """'pkt tx a&nbsp;&#x2190;&nbsp;b' -> 'pkt tx a<-b' (also for raw unicode)."""
    for a, b in (("&nbsp;", ""), ("\u00a0", ""), ("&#x2190;", "<-"), ("\u2190", "<-"),
                 ("&#x2192;", "->"), ("\u2192", "->"), ("&#x2194;", "<->"), ("\u2194", "<->")):
        k = k.replace(a, b)
    return k


def _tidy(d: dict) -> dict:
    return {_tidy_key(k): v for k, v in _clean(d).items()}


def _side_values(impair: dict = None, impair_side: dict = None, defaults: bool = False) -> dict:
    """Merge impairments for one side: side-specific > both > (defaults or unchanged)."""
    out = {k: v[1] for k, v in IMPAIRMENTS.items() if v[1] is not None} if defaults else {}
    for src in (impair or {}, impair_side or {}):
        for k, v in src.items():
            if k not in IMPAIRMENTS:
                raise ToolboxError(f"unknown impairment '{k}'; use one of {list(IMPAIRMENTS)}")
            if v is not None:
                out[k] = v
    if "speed" in out:
        out["speed"] = str(parse_rate(out["speed"]))
    for k in FREQ_KEYS:
        if k in out:
            out[k] = parse_freq(out[k])
    return out


class WanlinkToolbox(L3Toolbox):
    """L3Toolbox plus WANLink (impairment) building blocks."""

    # ----- queries --------------------------------------------------------------
    def _get(self, fn, fields: list = None) -> dict:
        # With no WANLinks the API library warns "response did not contain <wanlinks>";
        # that is normal here, so hide its warnings unless --debug is on.
        api_log = logging.getLogger("lanforge_client.lanforge_api")
        level = api_log.level
        if not self.debug:
            api_log.setLevel(logging.ERROR)
        try:
            res = fn(eid_list=["all"], requested_col_names=fields, errors_warnings=[])
        except Exception as e:  # no WANLinks: LANforge may answer 404
            logger.debug(f"query failed: {e}")
            return {}
        finally:
            api_log.setLevel(level)
        if isinstance(res, dict) and "name" in res and not any(isinstance(v, dict) for v in res.values()):
            res = [{res["name"]: res}]
        return {k: v for k, v in _rows_by_key(res).items() if k not in ("handler", "uri")}

    def wanlinks(self, fields: list = None) -> dict:
        """Return {WANLink name: {column: value}} for every WANLink."""
        return self._get(self.query.get_wl, fields)

    def wl_endps(self, fields: list = None) -> dict:
        """Return {endpoint name: {column: value}} for every WANLink endpoint."""
        return self._get(self.query.get_wl_endp, fields or ["name"])

    def _require(self, names: list) -> list:
        names = self.resolve_cx(names)
        have = self.wanlinks()
        missing = [n for n in names if n not in have]
        if missing:
            raise ToolboxError(f"WANLink(s) not found: {missing} (list them with list_wl)")
        return names

    def resolve_cx(self, names: list) -> list:
        """Expand 'all' to every WANLink."""
        if any(n.lower() == "all" for n in names):
            return list(self.wanlinks().keys())
        return list(names)

    # ----- create / modify ------------------------------------------------------
    def _set_flag(self, endp: str, flag: str, on: bool):
        self._post(self.command.post_set_endp_flag, f"set_endp_flag {endp} {flag}",
                   name=endp, flag=flag, val="1" if on else "0")

    def _apply(self, endp: str, values: dict):
        """set_wanlink_info for one endpoint.

        Setting drop_freq also clears the endpoint's DropXthPkt flag (GUI: Drop-Xth).
        On LANforge 5.5.4 that flag stops all drops, whatever drop_freq is (tested
        with drop_freq 10 to 500000), so it must be off for drop_freq to work."""
        params = {IMPAIRMENTS[k][0]: str(v) for k, v in values.items()}
        if params:
            logger.info(f"{endp}: " + "  ".join(f"{k}={v}" for k, v in params.items()))
            self._post(self.command.post_set_wanlink_info, f"set_wanlink_info {endp}", name=endp, **params)
        if "drop_freq" in values:
            self._set_flag(endp, "DropXthPkt", False)

    def _wait_gone(self, names: list, timeout_sec: int = 15):
        deadline = time.time() + timeout_sec
        while True:
            have, endps = self.wanlinks(), self.wl_endps()
            left = [n for n in names if n in have or f"{n}-A" in endps or f"{n}-B" in endps]
            if not left:
                return
            if time.time() > deadline:
                raise ToolboxError(f"could not delete WANLink(s): {left}")
            time.sleep(1)

    def create_wanlink(self, name: str, port_a: str, port_b: str, impair: dict = None,
                       impair_a: dict = None, impair_b: dict = None, kernel_mode: bool = False,
                       passthrough: bool = False, description: str = None, cpu_id: str = None,
                       report_timer_ms: int = 1000, replace: bool = False) -> str:
        """Create WANLink `name` between port_a and port_b (EIDs, e.g. 1.1.eth1).

        impair applies to both sides, impair_a / impair_b to one side and override it.
        Keys: speed, latency, max_jitter, jitter_freq, drop_freq, dup_freq, reorder_freq,
        min_drop_amt, max_drop_amt, min_reorder_amt, max_reorder_amt, extra_buffer,
        max_lateness.  Unset keys use lf_create_wanlink.py's defaults.
        Endpoints are named <name>-A and <name>-B.  Returns the WANLink name."""
        port_a, port_b = to_eid(port_a), to_eid(port_b)
        sa, ra, pa = parse_eid(port_a)
        sb, rb, pb = parse_eid(port_b)
        if (sa, ra) != (sb, rb):
            raise ToolboxError(f"both WANLink ports must be on the same resource: {port_a}, {port_b}")
        if port_a == port_b:
            raise ToolboxError("port_a and port_b must be different ports")
        found = self.query_ports([port_a, port_b], ["alias", "ip", "phantom"])
        missing = [e for e in (port_a, port_b) if e not in found]
        if missing:
            raise ToolboxError(f"port(s) not found: {missing}")
        for e in (port_a, port_b):
            ip = str(found[e].get("ip") or "")
            if ip and ip != "0.0.0.0":
                logger.warning(f"{e} has IP {ip}: LANforge removes the IP address (and turns off "
                               f"offload) on WANLink ports. Use ports you do not need for management "
                               f"or traffic, or restore the IP after deleting the WANLink.")

        endp_a, endp_b = f"{name}-A", f"{name}-B"
        have, endps = self.wanlinks(), self.wl_endps()
        if name in have or endp_a in endps or endp_b in endps:
            if not replace:
                raise ToolboxError(f"WANLink {name} (or its endpoints) already exists. Delete it with "
                                   f"del_cx, use --replace, change it with set_impairment, or choose "
                                   f"another --name")
            logger.info(f"replacing existing WANLink {name}")
            self.del_cx([name])

        vals = {endp_a: _side_values(impair, impair_a, defaults=True),
                endp_b: _side_values(impair, impair_b, defaults=True)}
        for endp, port in ((endp_a, pa), (endp_b, pb)):
            logger.info(f"creating WANLink endpoint {endp} on {sa}.{ra}.{port}")
            self._post(self.command.post_add_wl_endp, f"add_wl_endp {endp}",
                       alias=endp, shelf=sa, resource=ra, port=port,
                       latency=str(vals[endp].get("latency", "NA")),
                       max_rate=str(vals[endp].get("speed", "NA")),
                       description=description, cpu_id=cpu_id,
                       wle_flags=str(self.command.AddWlEndpWleFlags.SHOW_WP.value))
        # mode flags on the endpoints before the WANLink exists (and again after, below)
        for endp in (endp_a, endp_b):
            self._set_flag(endp, "KernelMode", kernel_mode)
        logger.info(f"creating WANLink {name}: {port_a} (A) <-> {port_b} (B)"
                    + ("  [kernel mode]" if kernel_mode else ""))
        self._post(self.command.post_add_cx, f"add_cx {name}",
                   alias=name, test_mgr=TEST_MGR, tx_endp=endp_a, rx_endp=endp_b)
        self.command.post_set_cx_report_timer(test_mgr=TEST_MGR, cx_name=name,
                                              milliseconds=str(report_timer_ms),
                                              suppress_related_commands=True)
        for endp in (endp_a, endp_b):
            self._apply(endp, vals[endp])
            self._set_flag(endp, "KernelMode", kernel_mode)
            self._set_flag(endp, "PassthroughMode", passthrough)

        deadline = time.time() + 15
        while time.time() < deadline:
            if name in self.wanlinks():
                return name
            time.sleep(1)
        raise ToolboxError(f"WANLink {name} not created")

    def set_impairment(self, name: str, impair: dict = None, impair_a: dict = None,
                       impair_b: dict = None):
        """Change only the given impairments of an existing WANLink (it may be running)."""
        name = self._require([name])[0]
        vals = {f"{name}-A": _side_values(impair, impair_a),
                f"{name}-B": _side_values(impair, impair_b)}
        if not any(vals.values()):
            raise ToolboxError("nothing to change: give at least one impairment option")
        for endp, v in vals.items():
            if v:
                self._apply(endp, v)

    def passthrough(self, names: list, on: bool, side: str = "both"):
        """Turn pass-through (all impairments off) on or off without stopping traffic."""
        for name in self._require(names):
            for s in ("A", "B"):
                if side in ("both", s.lower()):
                    logger.info(f"{'enabling' if on else 'disabling'} pass-through on {name}-{s}")
                    self._set_flag(f"{name}-{s}", "PassthroughMode", on)

    def pcap(self, names: list, on: bool, directory: str = None, side: str = "both"):
        """Start (on) or stop packet capture on the WANLink endpoints.

        Each endpoint captures into its own subdirectory, <directory>/<endpoint>
        (e.g. /home/lanforge/pcap/wl-test-A), because both endpoints use the same
        file name and would otherwise overwrite each other."""
        for name in self._require(names):
            for s in ("A", "B"):
                if side in ("both", s.lower()):
                    endp = f"{name}-{s}"
                    where = f"{directory.rstrip('/')}/{endp}" if on and directory else None
                    logger.info(f"{'starting' if on else 'stopping'} capture on {endp}"
                                + (f" into {where}" if where else ""))
                    self._post(self.command.post_set_wanlink_pcap, f"set_wanlink_pcap {endp}",
                               name=endp, capture="ON" if on else "OFF", directory=where)

    # ----- virtual test ports ---------------------------------------------------
    @staticmethod
    def test_port_names(resource: int = 1, pair_a: str = "rd0", pair_b: str = "rd1") -> dict:
        """EIDs of the test ports: 'traffic_a'/'traffic_b' carry the L3 traffic,
        'wl_a'/'wl_b' are where the WANLink goes."""
        return {"traffic_a": f"1.{resource}.{pair_a}a", "wl_a": f"1.{resource}.{pair_a}b",
                "traffic_b": f"1.{resource}.{pair_b}a", "wl_b": f"1.{resource}.{pair_b}b"}

    def _set_ip(self, eid: str, ip: str, netmask: str):
        cur = l3.LFJsonCommand.SetPortCurrentFlags
        intr = l3.LFJsonCommand.SetPortInterest
        interest = (intr.ip_address.value | intr.ip_Mask.value | intr.ip_gateway.value | intr.dhcp.value
                    | intr.ifdown.value)
        s, r, p = parse_eid(eid)
        logger.info(f"setting {eid} to {ip}/{netmask} (static, admin up)")
        self._post(self.command.post_set_port, f"set_port {eid}", shelf=s, resource=r, port=p,
                   ip_addr=ip, netmask=netmask, gateway="0.0.0.0",
                   current_flags="0", current_flags_msk=str(cur.use_dhcp.value | cur.if_down.value),
                   interest=str(interest))

    def _up_no_ip(self, eid: str):
        """Admin up with no IP address and DHCP off (for WANLink ports)."""
        cur = l3.LFJsonCommand.SetPortCurrentFlags
        intr = l3.LFJsonCommand.SetPortInterest
        interest = intr.ip_address.value | intr.ip_Mask.value | intr.dhcp.value | intr.ifdown.value
        s, r, p = parse_eid(eid)
        logger.info(f"setting {eid} admin up with no IP (WANLink port)")
        self._post(self.command.post_set_port, f"set_port {eid}", shelf=s, resource=r, port=p,
                   ip_addr="0.0.0.0", netmask="0.0.0.0",
                   current_flags="0", current_flags_msk=str(cur.use_dhcp.value | cur.if_down.value),
                   interest=str(interest))

    def create_test_ports(self, resource: int = 1, pair_a: str = "rd0", pair_b: str = "rd1",
                          ip_a: str = "10.40.40.1", ip_b: str = "10.40.40.2",
                          netmask: str = "255.255.255.0") -> dict:
        """Create redirect-device pairs <pair_a>a<-><pair_a>b and <pair_b>a<-><pair_b>b.

        Traffic sent from <pair_a>a comes out of <pair_a>b; with a WANLink between
        <pair_a>b and <pair_b>b it is impaired and arrives on <pair_b>a.  ip_a / ip_b
        go on the traffic ports (same subnet); the WANLink ports get no IP, as
        LANforge requires.  Ports that already exist are reused.  Returns
        test_port_names()."""
        names = self.test_port_names(resource, pair_a, pair_b)
        have = self.query_ports(list(names.values()), ["alias", "phantom"])
        for pair in (pair_a, pair_b):
            a, b = f"1.{resource}.{pair}a", f"1.{resource}.{pair}b"
            if a in have and b in have:
                logger.info(f"redirect pair {pair}a <-> {pair}b exists; reusing it")
                continue
            logger.info(f"creating redirect pair {pair}a <-> {pair}b on resource {resource}")
            for port, peer in ((f"{pair}a", f"{pair}b"), (f"{pair}b", f"{pair}a")):
                if f"1.{resource}.{port}" not in have:
                    self._post(self.command.post_add_rdd, f"add_rdd {port}",
                               shelf=1, resource=resource, port=port, peer_ifname=peer)
        if not self.wait_for_ports(list(names.values()), timeout_sec=30):
            raise ToolboxError(f"redirect devices not created: {list(names.values())}")
        for key, ip in (("traffic_a", ip_a), ("traffic_b", ip_b)):
            self._set_ip(names[key], ip, netmask)
        for key in ("wl_a", "wl_b"):
            self._up_no_ip(names[key])
        traffic = [names["traffic_a"], names["traffic_b"]]
        ips = self.wait_for_ip(traffic, timeout_sec=30)
        missing = [e for e in traffic if e not in ips]
        if missing:
            raise ToolboxError(f"test ports have no IP: {missing}")
        return names

    def del_test_ports(self, resource: int = 1, pair_a: str = "rd0", pair_b: str = "rd1"):
        """Delete the redirect-device pairs made by create_test_ports."""
        eids = list(self.test_port_names(resource, pair_a, pair_b).values())
        for e in eids:
            s, r, p = parse_eid(e)
            logger.info(f"deleting redirect device {e}")
            self.command.post_rm_vlan(shelf=s, resource=r, port=p, suppress_related_commands=True)
        if not self.wait_for_gone(eids, timeout_sec=30):
            logger.warning(f"some test ports may still exist: {eids}")

    # ----- start / stop / delete -----------------------------------------------
    def _set_cx_state(self, names: list, state: str):
        for wl in self._require(names):
            self.command.post_set_cx_state(test_mgr=TEST_MGR, cx_name=wl, cx_state=state,
                                           suppress_related_commands=True)

    def start_cx(self, names: list, wait_sec: int = 10):
        """Start WANLinks and wait up to wait_sec for them to run; warn if they cannot."""
        logger.info(f"starting WANLink: {names}")
        self._set_cx_state(names, "RUNNING")
        names = self.resolve_cx(names)
        deadline = time.time() + wait_sec
        while True:
            states = {n: str(d.get("state", "")) for n, d in self.wanlinks(["name", "state"]).items()
                      if n in names}
            if all(s.lower().startswith("run") for s in states.values()) or time.time() > deadline:
                break
            time.sleep(1)
        for n, s in states.items():
            if s.lower().startswith("run"):
                logger.info(f"{n}: {s}")
            elif s.upper() in WL_NOT_RUNNING:
                logger.warning(f"{n}: {s} - cannot run; check that both ports exist, are admin up "
                               f"and have link")
            else:
                logger.warning(f"{n}: state {s} after {wait_sec}s")

    def stop_cx(self, names: list, wait_sec: int = 10):
        """Stop WANLinks and wait up to wait_sec until LANforge reports them stopped."""
        logger.info(f"stopping WANLink: {names}")
        self._set_cx_state(names, "STOPPED")
        names = self.resolve_cx(names)
        deadline = time.time() + wait_sec
        while True:
            states = {n: str(d.get("state", "")) for n, d in self.wanlinks(["name", "state"]).items()
                      if n in names}
            running = {n: s for n, s in states.items() if not s.lower().startswith("stop")}
            if not running:
                logger.info(f"stopped: {list(states)}")
                return
            if time.time() > deadline:
                logger.warning(f"still not stopped after {wait_sec}s: {running}")
                return
            time.sleep(1)

    def del_cx(self, names: list):
        """Stop and delete WANLinks and their -A / -B endpoints."""
        names = self.resolve_cx(names)
        for wl in names:
            logger.info(f"deleting WANLink {wl} and endpoints {wl}-A, {wl}-B")
            self.command.post_set_cx_state(test_mgr=TEST_MGR, cx_name=wl, cx_state="STOPPED",
                                           suppress_related_commands=True)
            self.command.post_rm_cx(test_mgr=TEST_MGR, cx_name=wl, suppress_related_commands=True)
            for s in ("A", "B"):
                self.command.post_rm_endp(endp_name=f"{wl}-{s}", suppress_related_commands=True)
        self._wait_gone(names)

    def clear_cx_counters(self, names: list):
        for wl in names:
            self.command.post_clear_cx_counters(cx_name=wl, suppress_related_commands=True)
            for s in ("A", "B"):
                self.command.post_clear_endp_counters(endp_name=f"{wl}-{s}", suppress_related_commands=True)

    # ----- stats ---------------------------------------------------------------
    def monitor(self, cx_names: list, duration: int = 30, interval: float = 1.0,
                csv_dir: str = ".", tag: str = None, clear_counters: bool = True) -> dict:
        """Sample WANLink and endpoint stats for `duration` seconds.  Writes <tag>_wl.csv
        and <tag>_wl_endp.csv and returns {'wl': path, 'wl_endp': path}."""
        cx_names = self._require(cx_names)
        endps = {f"{w}-{s}": w for w in cx_names for s in ("A", "B")}
        if clear_counters:
            self.clear_cx_counters(cx_names)

        wl_rows, endp_rows = [], []
        logger.info(f"monitoring {len(cx_names)} WANLink(s) for {duration}s every {interval}s")
        start = time.time()
        while True:
            now = time.time()
            ts = datetime.now().isoformat(timespec="seconds")
            elapsed = round(now - start, 1)
            for e in endps:
                self.command.post_nc_show_endpoints(endpoint=e, suppress_related_commands=True)
            for name, d in self.wanlinks(WL_FIELDS).items():
                if name in cx_names:
                    row = {"timestamp": ts, "elapsed_s": elapsed, "wanlink": name}
                    row.update(_tidy(d))
                    wl_rows.append(row)
            for name, d in self.wl_endps(WL_ENDP_FIELDS).items():
                if name in endps:
                    row = {"timestamp": ts, "elapsed_s": elapsed, "wanlink": endps[name],
                           "side": name.rsplit("-", 1)[-1]}
                    row.update(_tidy(d))
                    endp_rows.append(row)
            if now - start >= duration:
                break
            time.sleep(max(0.0, interval - (time.time() - now)))

        os.makedirs(csv_dir, exist_ok=True)
        tag = tag or datetime.now().strftime("wltb_%Y%m%d_%H%M%S")
        paths = {}
        for key, rows in (("wl", wl_rows), ("wl_endp", endp_rows)):
            paths[key] = os.path.join(csv_dir, f"{tag}_{key}.csv") if rows else None
            if rows:
                _write_csv(paths[key], rows)
        self._wl_summary(endp_rows)
        last = {r["wanlink"]: str(r.get("state", "")) for r in wl_rows}
        for wl, st in last.items():
            if st.upper() in WL_NOT_RUNNING or st.lower().startswith("stop"):
                logger.warning(f"{wl} was {st}, not running: no traffic is impaired. "
                               f"Start it with start_cx; if it stays {st}, check its ports")
        return paths

    @staticmethod
    def _wl_summary(rows: list):
        """Log packets, drops, dups, reorders, tx failures and average rate per endpoint."""
        by_endp = {}
        for r in rows:
            by_endp.setdefault(r.get("name"), []).append(r)
        for endp, rs in by_endp.items():
            r = rs[-1]
            rx = _num(r.get("rx pkts"))
            dropped = _num(r.get("dropped"))
            rates = [_num(x.get("tx rate (3s)")) for x in rs if x.get("tx rate (3s)") not in (None, "")]
            msg = (f"{endp}: rx pkts={rx:g}  tx pkts={_num(r.get('tx pkts')):g}  dropped={dropped:g}"
                   f" ({(100 * dropped / rx if rx else 0):.2f}%)  dup={_num(r.get('dup pkts')):g}"
                   f"  ooo={_num(r.get('ooo pkts')):g}  tx-failed={_num(r.get('tx-failed')):g}"
                   f"  avg tx={(sum(rates) / len(rates) if rates else 0) / 1e6:.2f} Mbps"
                   f"  delay={r.get('delay')} us  max rate={r.get('max rate')}")
            if not rx or _num(r.get("tx-failed")):
                logger.warning(msg + "  <-- no traffic received or tx failures")
            else:
                logger.info(msg)


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------
_FMT = argparse.RawDescriptionHelpFormatter
_CX_LIST = "WANLink names: a,b,c, @file (one per line, e.g. written by create_wanlink --out_file), or all."


def _sub(sub, name, help_text, description, examples, aliases=()):
    epilog = "examples:\n" + "\n".join(f"  lf_wanlink_toolbox.py --mgr 192.168.50.103 {e}" for e in examples)
    return sub.add_parser(name, aliases=list(aliases), help=help_text, formatter_class=_FMT,
                          description=description, epilog=epilog)


def _add_impairment_args(p, create: bool):
    g = p.add_argument_group(
        "impairments",
        "Each option applies to both sides.  Add _a or _b (e.g. --speed_a 20M --speed_b 5M) to set\n"
        "one side only; that overrides the option without a suffix.  Side A impairs traffic\n"
        "entering port A (A->B), side B traffic entering port B (B->A).")
    for key, (_, default, text) in IMPAIRMENTS.items():
        dflt = f" Default: {default}." if create and default is not None else (
            "" if create else " Unchanged if not given.")
        g.add_argument(f"--{key}", default=None, help=(text + dflt).replace("%", "%%"))
        for s in ("a", "b"):
            g.add_argument(f"--{key}_{s}", f"--{key}_{s.upper()}", dest=f"{key}_{s}", default=None,
                           help=argparse.SUPPRESS)


def _impair_from_args(args) -> tuple:
    both = {k: getattr(args, k) for k in IMPAIRMENTS if getattr(args, k) is not None}
    a = {k: getattr(args, f"{k}_a") for k in IMPAIRMENTS if getattr(args, f"{k}_a") is not None}
    b = {k: getattr(args, f"{k}_b") for k in IMPAIRMENTS if getattr(args, f"{k}_b") is not None}
    return both, a, b


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="lf_wanlink_toolbox.py", formatter_class=_FMT,
        description=(HELP_SUMMARY + "\n"
                     "Run 'lf_wanlink_toolbox.py <command> --help' for the options of each command.\n\n"
                     "Where names are stored: create_wanlink --out_file writes the WANLink name, plain\n"
                     "text, at the path you give.  Pass it to the next step with @file, e.g. --cx @wl.txt.\n"
                     "Traffic through the WANLink comes from lf_l3_toolbox.py / lf_l4_toolbox.py."),
        epilog=_doc_examples())
    parser.add_argument("--mgr", "--lfmgr", dest="mgr", default="localhost",
                        help="IP or hostname of the LANforge manager (where the GUI runs). Default: localhost.")
    parser.add_argument("--mgr_port", type=int, default=8080, help="LANforge HTTP API port. Default: 8080.")
    parser.add_argument("--log_level", default="info", choices=["debug", "info", "warning", "error"],
                        help="Toolbox logging level. Default: info.")
    parser.add_argument("--debug", action="store_true", help="Print LANforge API request/response debug output.")
    parser.add_argument("--help_summary", action="store_true",
                        help="Print a one-line summary of what this script does and exit.")
    sub = parser.add_subparsers(dest="subcommand", required=True, metavar="command")

    p = _sub(sub, "create_test_ports", "create virtual redirect-device pairs for a WANLink test",
             "Create two redirect-device pairs, <pair_a>a <-> <pair_a>b and <pair_b>a <-> <pair_b>b,\n"
             "with static IPs on <pair_a>a / <pair_b>a (none on the b-sides, which carry the\n"
             "WANLink).  Put the WANLink on <pair_a>b / <pair_b>b and run traffic\n"
             "between <pair_a>a and <pair_b>a (e.g. lf_l3_toolbox.py create_cx --upstream 1.1.rd0a\n"
             "--stations 1.1.rd1a): it has to cross the WANLink.  Nothing touches real ports.\n"
             "Existing ports are reused.  Prints the four port EIDs.",
             ["create_test_ports",
              "create_test_ports --pair_a rd2 --pair_b rd3 --ip_a 10.50.0.1 --ip_b 10.50.0.2"])
    p.add_argument("--resource", type=int, default=1, help="LANforge resource. Default: 1.")
    p.add_argument("--pair_a", default="rd0", help="First pair name: <pair_a>a and <pair_a>b. Default: rd0.")
    p.add_argument("--pair_b", default="rd1", help="Second pair name. Default: rd1.")
    p.add_argument("--ip_a", default="10.40.40.1", help="IP of <pair_a>a (traffic). Default: 10.40.40.1.")
    p.add_argument("--ip_b", default="10.40.40.2", help="IP of <pair_b>a (traffic). Default: 10.40.40.2.")
    p.add_argument("--netmask", default="255.255.255.0", help="Netmask for both IPs. Default: 255.255.255.0.")

    p = _sub(sub, "del_test_ports", "delete the virtual redirect-device pairs",
             "Delete the redirect-device pairs made by create_test_ports.  Delete the WANLink and\n"
             "the traffic CXs that use them first.",
             ["del_test_ports", "del_test_ports --pair_a rd2 --pair_b rd3"])
    p.add_argument("--resource", type=int, default=1, help="LANforge resource. Default: 1.")
    p.add_argument("--pair_a", default="rd0", help="First pair name. Default: rd0.")
    p.add_argument("--pair_b", default="rd1", help="Second pair name. Default: rd1.")

    p = _sub(sub, "create_wanlink", "create a WANLink between two ports",
             "Create a WANLink between --port_a and --port_b (same resource) with endpoints\n"
             "<name>-A and <name>-B, and set its impairments.  Options not given use the defaults\n"
             "of lf_create_wanlink.py.  Prints the WANLink name; --out_file also writes it.",
             ["create_wanlink --name wl-test --port_a 1.1.eth1 --port_b 1.1.eth2 --speed 10M "
              "--latency 50 --out_file wl.txt",
              "create_wanlink --name wl-test --port_a 1.1.eth1 --port_b 1.1.eth2 --speed_a 20M "
              "--speed_b 5M --drop_freq_b 1% --replace"])
    p.add_argument("--name", "--wl_name", "--alias", dest="name", required=True,
                   help="WANLink name; endpoints are named <name>-A and <name>-B.")
    p.add_argument("--port_a", "--port_A", dest="port_a", required=True,
                   help="Port of endpoint A, e.g. 1.1.eth1 (shelf.resource.port; 'eth1' = 1.1.eth1).")
    p.add_argument("--port_b", "--port_B", dest="port_b", required=True,
                   help="Port of endpoint B, e.g. 1.1.eth2. Must be on the same resource as --port_a.")
    p.add_argument("--kernel_mode", action="store_true",
                   help="Use kernel-mode WANLink endpoints (both sides).")
    p.add_argument("--passthrough", action="store_true",
                   help="Create with pass-through on (no impairment until 'passthrough --mode off').")
    p.add_argument("--description", default=None, help="Endpoint description.")
    p.add_argument("--cpu_id", default=None, help="CPU/thread to run on (kernel mode only).")
    p.add_argument("--report_timer", type=int, default=1000, help="Report timer in ms. Default: 1000.")
    p.add_argument("--replace", action="store_true",
                   help="If the WANLink (or its endpoints) exists, delete and recreate it. Without "
                        "this, an existing WANLink is an error (use set_impairment to change it).")
    p.add_argument("--out_file",
                   help="File to save the WANLink name in (e.g. wl.txt). Later steps read it with "
                        "--cx @<file>. Nothing is saved without this option.")
    _add_impairment_args(p, create=True)

    p = _sub(sub, "set_impairment", "change impairments of an existing WANLink",
             "Change the impairments of existing WANLinks.  Only the options given change; the\n"
             "WANLink can keep running.  --drop_freq also turns LANforge's Drop-Xth flag off,\n"
             "which otherwise stops all drops.",
             ["set_impairment --cx @wl.txt --latency 200 --drop_freq 5%",
              "set_impairment --cx wl-test --speed_a 1M --max_jitter_b 30 --jitter_freq_b 20%"],
             aliases=["modify"])
    p.add_argument("--cx", "--wl", dest="cx", required=True, help=_CX_LIST)
    _add_impairment_args(p, create=False)

    p = _sub(sub, "passthrough", "turn pass-through (no impairment) on or off",
             "Turn pass-through mode on (all impairments off) or off (impairments applied again)\n"
             "without stopping traffic.",
             ["passthrough --cx @wl.txt --mode on", "passthrough --cx @wl.txt --mode off --side b"])
    p.add_argument("--cx", "--wl", dest="cx", required=True, help=_CX_LIST)
    p.add_argument("--mode", required=True, choices=["on", "off"], help="on = pass through, off = impair.")
    p.add_argument("--side", default="both", choices=["both", "a", "b"], help="Which side. Default: both.")

    p = _sub(sub, "pcap", "start or stop packet capture on WANLink endpoints",
             "Start or stop packet capture on the WANLink endpoints.  Files are written on the\n"
             "LANforge, one subdirectory per endpoint: <dir>/<wanlink>-A and <dir>/<wanlink>-B.",
             ["pcap --cx @wl.txt --capture on --dir /home/lanforge/wl_pcap", "pcap --cx @wl.txt --capture off"])
    p.add_argument("--cx", "--wl", dest="cx", required=True, help=_CX_LIST)
    p.add_argument("--capture", required=True, choices=["on", "off"], help="Start (on) or stop (off) capture.")
    p.add_argument("--dir", default=None, help="Directory on the LANforge for the capture files.")
    p.add_argument("--side", default="both", choices=["both", "a", "b"], help="Which side. Default: both.")

    for name, verb in (("start_cx", "start"), ("stop_cx", "stop"), ("del_cx", "delete")):
        p = _sub(sub, name, f"{verb} WANLinks", f"{verb.capitalize()} WANLinks"
                 + (" (stopping them first) and their endpoints." if verb == "delete" else "."),
                 [f"{name} --cx @wl.txt"])
        p.add_argument("--cx", "--wl", dest="cx", required=True, help=_CX_LIST)

    p = _sub(sub, "monitor", "collect WANLink stats to CSV",
             "Sample WANLink and endpoint stats every --interval seconds for --duration seconds and\n"
             "write them to <tag>_wl.csv and <tag>_wl_endp.csv.  Start the WANLink first with\n"
             "start_cx.  Logs packets, drops, dups, out-of-order and average rate per endpoint.",
             ["monitor --cx @wl.txt --duration 30 --csv_dir ./out --tag wl"])
    p.add_argument("--cx", "--wl", dest="cx", required=True, help=_CX_LIST)
    p.add_argument("--duration", type=int, default=30, help="How long to collect stats, in seconds. Default: 30.")
    p.add_argument("--interval", type=float, default=1.0, help="Seconds between samples. Default: 1.")
    p.add_argument("--csv_dir", default=".", help="Directory for the CSV files; created if missing. Default: .")
    p.add_argument("--tag", default=None,
                   help="CSV file name prefix: <tag>_wl.csv, <tag>_wl_endp.csv. Default: wltb_<date>_<time>.")
    p.add_argument("--no_clear_counters", action="store_true",
                   help="Do not reset the counters before sampling (by default they are cleared).")

    _sub(sub, "list_wl", "list WANLinks, their state and impairments",
         "List every WANLink with its state, and each endpoint's rate, delay, jitter and drop settings.",
         ["list_wl"])

    parser.epilog = l3.command_options_text(parser) + parser.epilog
    return parser


def _doc_examples() -> str:
    import textwrap
    text = __doc__.split("EXAMPLE:")[1].split("EXIT CODE:")[0]
    first, _, rest = text.partition("\n")
    body = (first.strip() + "\n" + textwrap.dedent(rest)).strip("\n")
    return "examples:\n" + textwrap.indent(body, "  ") + "\n"


def _list_wl(tb: WanlinkToolbox):
    endps = tb.wl_endps(["name", "max+rate", "delay", "maxjitter", "jitfreq+%25", "dropfreq+%25"])

    def pct(v):
        return f"{_num(v):g}%" if v not in (None, "") else "?"
    for name, d in sorted(tb.wanlinks(["name", "state", "k-m"]).items()):
        state = str(d.get("state", ""))
        note = "  <-- cannot run: check ports (up, link, IP)" if state.upper() in WL_NOT_RUNNING else ""
        print(f"{name:30} {state:12} kernel-mode={d.get('k-m')}{note}")
        for s in ("A", "B"):
            e = endps.get(f"{name}-{s}", {})
            print(f"    {name}-{s}: max rate={e.get('max rate')}  delay={e.get('delay')} us  "
                  f"max jitter={e.get('maxjitter')} us  jitter freq={pct(e.get('jitfreq %'))}  "
                  f"drop freq={pct(e.get('dropfreq %'))}")


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else list(argv)
    if "--help_summary" in argv:
        print(HELP_SUMMARY)
        return 0
    args = build_parser().parse_args(argv)
    logging.basicConfig(level=getattr(logging, args.log_level.upper()),
                        format="%(asctime)s %(levelname)-7s %(message)s")
    try:
        tb = WanlinkToolbox(mgr=args.mgr, mgr_port=args.mgr_port, debug=args.debug)
        c = args.subcommand
        if c == "create_test_ports":
            names = tb.create_test_ports(args.resource, args.pair_a, args.pair_b, args.ip_a, args.ip_b,
                                         args.netmask)
            for k in ("traffic_a", "wl_a", "wl_b", "traffic_b"):
                print(f"{k:10} {names[k]}")
        elif c == "del_test_ports":
            tb.del_test_ports(args.resource, args.pair_a, args.pair_b)
        elif c == "create_wanlink":
            both, a, b = _impair_from_args(args)
            wl = tb.create_wanlink(args.name, args.port_a, args.port_b, both, a, b, args.kernel_mode,
                                   args.passthrough, args.description, args.cpu_id, args.report_timer,
                                   args.replace)
            print(wl)
            if args.out_file:
                write_list(args.out_file, [wl])
        elif c in ("set_impairment", "modify"):
            both, a, b = _impair_from_args(args)
            for wl in read_list(args.cx):
                tb.set_impairment(wl, both, a, b)
        elif c == "passthrough":
            tb.passthrough(read_list(args.cx), args.mode == "on", args.side)
        elif c == "pcap":
            tb.pcap(read_list(args.cx), args.capture == "on", args.dir, args.side)
        elif c == "start_cx":
            tb.start_cx(read_list(args.cx))
        elif c == "stop_cx":
            tb.stop_cx(read_list(args.cx))
        elif c == "del_cx":
            tb.del_cx(read_list(args.cx))
        elif c == "monitor":
            paths = tb.monitor(read_list(args.cx), args.duration, args.interval, args.csv_dir,
                               args.tag, not args.no_clear_counters)
            print("\n".join(p for p in paths.values() if p))
        elif c == "list_wl":
            _list_wl(tb)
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
