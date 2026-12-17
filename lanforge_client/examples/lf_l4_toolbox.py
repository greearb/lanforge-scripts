#!/usr/bin/env python3
r"""
NAME:       lf_l4_toolbox.py

PURPOSE:    Modular Layer-4 (HTTP / FTP) "toolbox" built on the generated LANforge
            API (lanforge_client/lanforge_api.py) and on lf_l3_toolbox.py.

            Each step of a typical L4 test is a separate building block, usable
            either as a CLI subcommand or as a method on the L4Toolbox class:

                server_services   turn the HTTP (nginx) and/or FTP (vsftpd) service on
                                  or off on a LANforge port, e.g. the upstream port
                create_http       create one HTTP CX per station (download or upload)
                create_ftp        create one FTP CX per station (download or upload)
                start_cx          start L4 cross-connects
                monitor           sample L4 stats (URLs, bytes, rates, URL time,
                                  errors) to CSV for a duration
                stop_cx           stop L4 cross-connects
                del_cx            delete L4 cross-connects and their endpoints
                list_l4           list L4 endpoints and their status

            Station steps are shared with lf_l3_toolbox.py and can be run from
            here too: create_stations, get_stations, del_stations, stations_up,
            stations_down, reset_ports.

            Each call performs exactly one step and exits.  Steps share state
            through plain text files: create_stations / get_stations --out_file
            writes station EIDs, create_http / create_ftp --out_file writes CX
            names, and later steps read them with @file.

            Servers: a LANforge port (e.g. the upstream port) can serve both.
            create_http / create_ftp turn the service on for a --server given as
            a port EID (--no_enable_server to skip), or use server_services.
            HTTP is LANforge's nginx (/usr/local/lanforge/nginx/html, e.g.
            10m.bin); FTP is vsftpd, user lanforge / lanforge sees /home/lanforge.

EXAMPLE:    # 1. a station to test from (or get_stations for existing ones)
            ./lf_l4_toolbox.py --mgr 192.168.50.103 create_stations \
                --radio 1.1.wiphy3 --ssid ax1800_2g --passwd lf_ax1800_2g \
                --security wpa2 --replace --out_file stations.txt

            # 2. HTTP downloads of 10m.bin from eth2's web server, 600 per 10 minutes
            ./lf_l4_toolbox.py --mgr 192.168.50.103 create_http \
                --stations @stations.txt --server 1.1.eth2 --path /10m.bin \
                --replace --out_file http.txt

            #    or FTP: download, or upload a local file from the LANforge
            ./lf_l4_toolbox.py --mgr 192.168.50.103 create_ftp \
                --stations @stations.txt --server 1.1.eth2 --path /large-file.bin \
                --replace --out_file ftp.txt

            # 3. run for 30s, collect CSV, stop
            ./lf_l4_toolbox.py --mgr 192.168.50.103 start_cx --cx @http.txt
            ./lf_l4_toolbox.py --mgr 192.168.50.103 monitor --cx @http.txt \
                --duration 30 --csv_dir ./results --tag http
            ./lf_l4_toolbox.py --mgr 192.168.50.103 stop_cx --cx @http.txt

            # 4. optional cleanup
            ./lf_l4_toolbox.py --mgr 192.168.50.103 del_cx --cx @http.txt
            ./lf_l4_toolbox.py --mgr 192.168.50.103 del_stations --stations @stations.txt

            # Python use
            from lf_l4_toolbox import L4Toolbox
            tb = L4Toolbox(mgr="192.168.50.103")
            stas = tb.get_stations(radio="1.1.wiphy3")
            cxs = tb.create_http(stas, server="1.1.eth2", path="/10m.bin")
            tb.start_cx(cxs)
            tb.monitor(cxs, duration=30, csv_dir="results")
            tb.stop_cx(cxs)

EXIT CODE:  0 on success, 1 on failure.

NOTES:      Requires the LANforge GUI to be running on the manager (it serves
            the HTTP API on port 8080).  lf_l3_toolbox.py must be in the same
            directory.  Browser and video tests are not included yet.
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

logger = logging.getLogger("lf_l4_toolbox")

HELP_SUMMARY = "Modular Layer-4 (HTTP/FTP) toolbox using the LANforge API (lanforge_client)."

# Station subcommands handled by lf_l3_toolbox.py
STATION_COMMANDS = ("create_stations", "get_stations", "del_stations", "stations_up", "ports_up",
                    "stations_down", "ports_down", "reset_ports")

# /layer4 columns sampled by monitor() (URL-encoded: + for space, %28/%29 for parentheses)
L4_FIELDS = ["name", "status", "type", "total-urls", "urls/s", "bytes-rd", "bytes-wr",
             "rx+rate", "tx+rate", "uc-avg", "uc-min", "uc-max", "dns-avg", "fb-avg",
             "total-err", "!conn", "bad-url", "bad-proto", "timeout", "nf+%284xx%29",
             "http-r", "http-p", "http-t", "login-denied", "rslv-h", "rslv-p", "other-err", "elapsed"]
# error counters summed for the summary
L4_ERROR_COLS = ["!conn", "bad-url", "bad-proto", "timeout", "nf (4xx)", "http-r", "http-p", "http-t",
                 "login-denied", "rslv-h", "rslv-p", "other-err"]

# add_l4_endp proxy_auth_type: send DNS out of the endpoint's port (as test_l4.py does)
BIND_DNS = 0x200


class L4Toolbox(L3Toolbox):
    """L3Toolbox plus Layer-4 (HTTP/FTP) building blocks."""

    # ----- L4 endpoints ------------------------------------------------------
    def l4_endps(self, fields: list = None) -> dict:
        """Return {endpoint name: {column: value}} for every L4 endpoint."""
        res = self.query.get_layer4(eid_list=["list"], requested_col_names=fields or ["name"],
                                    errors_warnings=[])
        if isinstance(res, dict) and "name" in res and not any(isinstance(v, dict) for v in res.values()):
            res = [{res["name"]: res}]
        return _rows_by_key(res)

    def _check_existing_l4(self, names: list, replace: bool):
        """Fail if any L4 CX exists (found by its endpoint <cx>-A), or with replace delete it."""
        have = self.l4_endps()
        existing = [n for n in names if f"{n}-A" in have]
        if not existing:
            return
        if not replace:
            raise ToolboxError(f"L4 CX(s) already exist: {existing}. Delete them with del_cx, "
                               f"use --replace, or choose other names (--l4_prefix/--cx_names)")
        logger.info(f"replacing existing L4 CX(s): {existing}")
        self.del_cx(existing)
        deadline = time.time() + 15
        while any(f"{n}-A" in self.l4_endps() for n in existing):
            if time.time() > deadline:
                raise ToolboxError(f"could not delete existing L4 CX(s): {existing}")
            time.sleep(1)

    def server_services(self, port: str, http: bool = None, ftp: bool = None):
        """Turn the HTTP (nginx) and/or FTP (vsftpd) service on (True) or off (False) on a
        LANforge port, like Port Mgr -> Modify Port -> HTTP / FTP.  None leaves it as is."""
        cur = l3.LFJsonCommand.SetPortCurrentFlags
        intr = l3.LFJsonCommand.SetPortInterest
        flags = mask = interest = 0
        for on, flag, bit, name in ((http, cur.http_enabled, intr.svc_httpd, "HTTP"),
                                    (ftp, cur.ftp_enabled, intr.svc_ftpd, "FTP")):
            if on is None:
                continue
            mask |= flag.value
            interest |= bit.value
            if on:
                flags |= flag.value
            logger.info(f"{'enabling' if on else 'disabling'} {name} service on {to_eid(port)}")
        if not interest:
            raise ToolboxError("nothing to change: give http and/or ftp")
        eid = self._existing([port])[0]
        s, r, p = parse_eid(eid)
        self._post(self.command.post_set_port, f"set_port {eid}", shelf=s, resource=r, port=p,
                   current_flags=str(flags), current_flags_msk=str(mask), interest=str(interest))

    def _enable_server(self, server: str, http: bool = None, ftp: bool = None):
        """If server is a LANforge port EID (e.g. 1.1.eth2), turn its service on."""
        parts = str(server).split(".")
        is_ip = len(parts) == 4 and all(x.isdigit() for x in parts)
        if is_ip or not parts[0].isdigit():
            logger.info(f"server {server} is not a LANforge port EID; not changing its services")
            return
        self.server_services(server, http=http, ftp=ftp)

    def create_l4(self, stations: list, url: str, prefix: str = "l4-", cx_names: list = None,
                  requests_per_ten: int = 600, max_speed=0, timeout_ms: int = 10000,
                  report_timer_ms: int = 1000, replace: bool = False, kind: str = "L4",
                  proxy_auth_type: int = BIND_DNS) -> list:
        """Create one L4 cross-connect per station with the LANforge URL spec `url`,
        e.g. 'dl http://192.168.50.217/10m.bin /dev/null'.  {port}, {eid} and {ip} in
        url are replaced per station.  CXs are named <prefix><station>, endpoints
        <cx>-A.  Returns the CX names."""
        stations = [to_eid(s) for s in stations]
        found = self.query_ports(stations, ["alias", "ip", "phantom"])
        missing = [e for e in stations if e not in found]
        if missing:
            raise ToolboxError(f"station(s) not found: {missing}")
        names = self._cx_names(stations, prefix, cx_names)
        self._check_existing_l4(names, replace)
        max_speed = parse_rate(max_speed)
        created = []
        for i, sta in enumerate(stations):
            s, r, port = parse_eid(sta)
            cx = names[i]
            endp = f"{cx}-A"
            try:
                sta_url = url.format(port=port, eid=sta, ip=found[sta].get("ip", ""))
            except (KeyError, IndexError) as e:
                raise ToolboxError(f"bad placeholder {e} in URL; use {{port}}, {{eid}} or {{ip}}")
            logger.info(f"creating {kind} CX {cx} on {sta}: '{sta_url}'  {requests_per_ten}/10min"
                        f"{'  max ' + str(max_speed) + 'bps' if max_speed else ''}")
            self._post(self.command.post_add_l4_endp, f"add_l4_endp {endp}",
                       alias=endp, shelf=s, resource=r, port=port, p_type="l4_generic",
                       url=sta_url, url_rate=str(requests_per_ten), timeout=str(timeout_ms),
                       max_speed=str(max_speed), proxy_auth_type=str(proxy_auth_type))
            self.command.post_set_endp_report_timer(endp_name=endp, milliseconds=str(report_timer_ms),
                                                    suppress_related_commands=True)
            self._post(self.command.post_add_cx, f"add_cx {cx}",
                       alias=cx, test_mgr=TEST_MGR, tx_endp=endp, rx_endp="NA")
            self.command.post_set_cx_report_timer(test_mgr=TEST_MGR, cx_name=cx,
                                                  milliseconds=str(report_timer_ms),
                                                  suppress_related_commands=True)
            created.append(cx)

        deadline = time.time() + 15
        while time.time() < deadline:
            have = self.l4_endps()
            missing = [c for c in created if f"{c}-A" not in have]
            if not missing:
                return created
            time.sleep(1)
        raise ToolboxError(f"{kind} CX endpoints not created: {[f'{c}-A' for c in missing]}")

    def _server_host(self, server: str) -> str:
        """IP for a server given as a port EID (e.g. 1.1.eth2), IP address or hostname."""
        return self.resolve_dest(server)

    def create_http(self, stations: list, server: str = None, path: str = "/", url: str = None,
                    direction: str = "dl", dest: str = "/dev/null", https: bool = False,
                    prefix: str = "http-", enable_server: bool = True, **kwargs) -> list:
        """Create one HTTP CX per station.

        Download (direction 'dl', default): fetch http://<server><path> and write it to
        dest (default /dev/null).  Upload ('ul'): send the local file dest to
        http://<server><path>.  server is a port EID (its IP is used), IP or hostname.
        url overrides everything with a full LANforge URL spec.  With enable_server, a
        server given as a port EID gets its HTTP service turned on.  kwargs go to
        create_l4 (requests_per_ten, max_speed, timeout_ms, cx_names, replace, ...)."""
        if server and enable_server:
            self._enable_server(server, http=True)
        if not url:
            if not server:
                raise ToolboxError("create_http needs --server (or a full --url)")
            if direction not in ("dl", "ul"):
                raise ToolboxError("direction must be dl or ul")
            scheme = "https" if https else "http"
            path = path if path.startswith("/") else "/" + path
            url = f"{direction} {scheme}://{self._server_host(server)}{path} {dest}"
        return self.create_l4(stations, url, prefix=prefix, kind="HTTP", **kwargs)

    def create_ftp(self, stations: list, server: str = None, path: str = "/", url: str = None,
                   direction: str = "dl", local_file: str = None, user: str = "lanforge",
                   passwd: str = "lanforge", prefix: str = "ftp-", enable_server: bool = True,
                   **kwargs) -> list:
        """Create one FTP CX per station.

        Download ('dl', default): fetch ftp://<user>:<passwd>@<server><path> to local_file
        (default /dev/null).  Upload ('ul'): send local_file (a file on the LANforge,
        e.g. /home/lanforge/large-file.bin) to ftp://...<server><path>.  url overrides
        everything with a full LANforge URL spec.  With enable_server, a server given
        as a port EID gets its FTP service turned on.  kwargs go to create_l4."""
        if server and enable_server:
            self._enable_server(server, ftp=True)
        if not url:
            if not server:
                raise ToolboxError("create_ftp needs --server (or a full --url)")
            if direction not in ("dl", "ul"):
                raise ToolboxError("direction must be dl or ul")
            if direction == "ul" and not local_file:
                raise ToolboxError("FTP upload needs --local_file: the file on the LANforge to send")
            path = path if path.startswith("/") else "/" + path
            cred = f"{user}:{passwd}@" if user else ""
            url = f"{direction} ftp://{cred}{self._server_host(server)}{path} {local_file or '/dev/null'}"
        return self.create_l4(stations, url, prefix=prefix, kind="FTP", **kwargs)

    # ----- start / stop / delete ----------------------------------------------
    def del_cx(self, names: list):
        """Delete L4 CXs and their endpoint; other names are handled by L3Toolbox.del_cx."""
        names = self.resolve_cx(names)
        have = self.l4_endps()
        l4 = [n for n in names if f"{n}-A" in have]
        for cx in l4:
            logger.info(f"deleting L4 CX {cx} and endpoint {cx}-A")
            self.command.post_rm_cx(test_mgr=TEST_MGR, cx_name=cx, suppress_related_commands=True)
            self.command.post_rm_endp(endp_name=f"{cx}-A", suppress_related_commands=True)
        rest = [n for n in names if n not in l4]
        if rest:
            super().del_cx(rest)

    # ----- stats ---------------------------------------------------------------
    def monitor(self, cx_names: list, duration: int = 30, interval: float = 1.0,
                stations: list = None, csv_dir: str = ".", tag: str = None,
                clear_counters: bool = True) -> dict:
        """Sample L4 stats for `duration` seconds.  Writes <tag>_l4.csv (and
        <tag>_port.csv with stations) and returns {'l4': path, 'port': path or None}."""
        cx_names = self.resolve_cx(cx_names)
        stations = [to_eid(s) for s in (stations or [])]
        have = self.l4_endps()
        missing = [c for c in cx_names if f"{c}-A" not in have]
        if missing:
            raise ToolboxError(f"L4 CX not found: {missing}")
        endps = {f"{c}-A": c for c in cx_names}
        if clear_counters:
            self.clear_cx_counters(cx_names)

        l4_rows, port_rows = [], []
        logger.info(f"monitoring {len(cx_names)} L4 CX(s) for {duration}s every {interval}s")
        start = time.time()
        while True:
            now = time.time()
            ts = datetime.now().isoformat(timespec="seconds")
            elapsed = round(now - start, 1)
            for e in endps:
                self.command.post_nc_show_endpoints(endpoint=e, suppress_related_commands=True)
            for name, d in self.l4_endps(L4_FIELDS).items():
                if name in endps:
                    row = {"timestamp": ts, "elapsed_s": elapsed, "cx": endps[name], "name": name}
                    row.update(_clean(d))
                    l4_rows.append(row)
            if stations:
                for eid, d in self.query_ports(stations, l3.PORT_FIELDS).items():
                    row = {"timestamp": ts, "elapsed_s": elapsed, "eid": eid}
                    row.update(_clean(d))
                    port_rows.append(row)
            if now - start >= duration:
                break
            time.sleep(max(0.0, interval - (time.time() - now)))

        os.makedirs(csv_dir, exist_ok=True)
        tag = tag or datetime.now().strftime("l4tb_%Y%m%d_%H%M%S")
        paths = {}
        for key, rows in (("l4", l4_rows), ("port", port_rows)):
            paths[key] = os.path.join(csv_dir, f"{tag}_{key}.csv") if rows else None
            if rows:
                _write_csv(paths[key], rows)
        self._l4_summary(l4_rows)
        return paths

    @staticmethod
    def _l4_summary(rows: list):
        """Log URLs completed, bytes, average rx/tx rate, URL time and errors per CX."""
        last = {}
        for r in rows:
            last.setdefault(r["cx"], []).append(r)
        for cx, rs in last.items():
            r = rs[-1]
            errors = sum(_num(r.get(c)) for c in L4_ERROR_COLS)
            rx = [_num(x.get("rx rate")) for x in rs if x.get("rx rate") not in (None, "")]
            tx = [_num(x.get("tx rate")) for x in rs if x.get("tx rate") not in (None, "")]
            msg = (f"{cx}: urls={r.get('total-urls')}  urls/s={r.get('urls/s')}  "
                   f"bytes-rd={r.get('bytes-rd')}  bytes-wr={r.get('bytes-wr')}  "
                   f"avg rx={(sum(rx) / len(rx) if rx else 0) / 1e6:.2f} Mbps  "
                   f"avg tx={(sum(tx) / len(tx) if tx else 0) / 1e6:.2f} Mbps  "
                   f"url time avg={r.get('uc-avg')} ms  errors={errors:g}  status={r.get('status')}")
            if errors or not _num(r.get("total-urls")):
                logger.warning(msg + "  <-- check errors / no URLs completed")
            else:
                logger.info(msg)


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------
_FMT = argparse.RawDescriptionHelpFormatter
_LIST = l3._LIST


def _sub(sub, name, help_text, description, examples):
    epilog = "examples:\n" + "\n".join(f"  lf_l4_toolbox.py --mgr 192.168.50.103 {e}" for e in examples)
    return sub.add_parser(name, help=help_text, formatter_class=_FMT, description=description, epilog=epilog)


def _add_l4_common(p, prefix_default):
    p.add_argument("--stations", required=True,
                   help="Stations to run the test from, one L4 CX each. " + _LIST)
    p.add_argument("--server",
                   help="Server: a port EID such as 1.1.eth2 (its current IP is used), an IP address "
                        "or a hostname. Not needed with --url.")
    p.add_argument("--path", default="/",
                   help="Path of the file on the server, e.g. /10m.bin. Default: /.")
    p.add_argument("--direction", default="dl", choices=["dl", "ul"],
                   help="dl = download from the server, ul = upload to it. Default: dl.")
    p.add_argument("--no_enable_server", action="store_true",
                   help="Do not turn on the HTTP/FTP service of --server. By default, when --server "
                        "is a LANforge port EID (e.g. 1.1.eth2), its service is turned on.")
    p.add_argument("--url",
                   help="Full LANforge URL spec instead of --server/--path/--direction, e.g. "
                        "'dl http://192.168.50.217/10m.bin /dev/null'. {port}, {eid}, {ip} are "
                        "replaced per station.")
    p.add_argument("--requests_per_ten", type=int, default=600,
                   help="How many URLs each station requests per 10 minutes (600 = 1 per second). "
                        "Default: 600.")
    p.add_argument("--max_speed", default="0",
                   help="Cap each station's transfer rate in bps; K/M/G allowed, e.g. 5M. 0 = no cap. "
                        "Default: 0.")
    p.add_argument("--timeout_ms", type=int, default=10000,
                   help="How long to wait for a connection, in ms. Default: 10000.")
    p.add_argument("--l4_prefix", default=prefix_default,
                   help=f"CX name prefix; CXs are named <prefix><station>, e.g. {prefix_default}sta0000. "
                        f"Default: {prefix_default}.")
    p.add_argument("--cx_names", default=None,
                   help="Override CX names: one name (single station), one name per station "
                        "(a,b,c or @file), or a single prefix for several stations.")
    p.add_argument("--replace", action="store_true",
                   help="If CXs with the same names exist, delete them (and their endpoints) and "
                        "recreate them. Without this, existing CXs are an error.")
    p.add_argument("--out_file",
                   help="File to save the CX names in (e.g. http.txt). Plain text, one name per line, "
                        "written to the given path (relative to the current directory). Later steps "
                        "read it with --cx @<file>. Nothing is saved without this option.")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="lf_l4_toolbox.py", formatter_class=_FMT,
        description=(HELP_SUMMARY + "\n"
                     "Run 'lf_l4_toolbox.py <command> --help' for the options of each command.\n\n"
                     "Station commands (" + ", ".join(c for c in STATION_COMMANDS if "ports_" not in c)
                     + ")\nare the same as in lf_l3_toolbox.py and can be run from either script.\n\n"
                     "Where names are stored: --out_file on create_stations / get_stations (station EIDs)\n"
                     "and create_http / create_ftp (CX names) writes plain text, one name per line, at the\n"
                     "path you give.  Pass it to the next step with @file, e.g. --cx @http.txt."),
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

    for name in STATION_COMMANDS:
        if "ports_" in name:
            continue
        sub.add_parser(name, add_help=False, help=f"same as lf_l3_toolbox.py {name} "
                                                  f"(see lf_l4_toolbox.py {name} --help)")

    p = _sub(sub, "server_services", "turn HTTP and/or FTP service on or off on a port",
             "Turn the HTTP (nginx) and/or FTP (vsftpd) service on or off on a LANforge port, like\n"
             "Port Mgr -> Modify Port -> HTTP / FTP.  Options not given are left unchanged.",
             ["server_services --port 1.1.eth2 --http on --ftp on",
              "server_services --port 1.1.eth2 --ftp off"])
    p.add_argument("--port", required=True, help="LANforge port to change, e.g. 1.1.eth2.")
    p.add_argument("--http", choices=["on", "off"], help="Turn the HTTP (nginx) service on or off.")
    p.add_argument("--ftp", choices=["on", "off"], help="Turn the FTP (vsftpd) service on or off.")

    p = _sub(sub, "create_http", "create one HTTP CX per station",
             "Create one HTTP cross-connect per station.  Downloads fetch http://<server><path>;\n"
             "uploads send a local file to it.  When --server is a LANforge port, its HTTP service\n"
             "is turned on first (--no_enable_server to skip).  Prints the CX names; --out_file\n"
             "also writes them.",
             ["create_http --stations @stations.txt --server 1.1.eth2 --path /10m.bin --out_file http.txt",
              "create_http --stations @stations.txt --server 1.1.eth2 --requests_per_ten 6000 --max_speed 5M",
              "create_http --stations @stations.txt --url 'dl http://192.168.50.217/ /dev/null'"])
    _add_l4_common(p, "http-")
    p.add_argument("--dest", default="/dev/null",
                   help="Download: where to write the file on the LANforge. Upload: the local file to send. "
                        "Default: /dev/null.")
    p.add_argument("--https", action="store_true", help="Use https:// instead of http://.")

    p = _sub(sub, "create_ftp", "create one FTP CX per station",
             "Create one FTP cross-connect per station.  Downloads fetch\n"
             "ftp://<user>:<passwd>@<server><path>; uploads send --local_file to it.  When --server\n"
             "is a LANforge port, its FTP service is turned on first (--no_enable_server to skip).\n"
             "Prints the CX names; --out_file also writes them.",
             ["create_ftp --stations @stations.txt --server 1.1.eth2 --path /large-file.bin --out_file ftp.txt",
              "create_ftp --stations @stations.txt --server 1.1.eth2 --direction ul "
              "--path /tmp/upload.bin --local_file /home/lanforge/large-file.bin"])
    _add_l4_common(p, "ftp-")
    p.add_argument("--user", default="lanforge", help="FTP user name. Default: lanforge.")
    p.add_argument("--passwd", default="lanforge", help="FTP password. Default: lanforge.")
    p.add_argument("--local_file", default=None,
                   help="Download: where to write the file on the LANforge (default /dev/null). "
                        "Upload: the file on the LANforge to send (required).")

    for name, verb in (("start_cx", "start"), ("stop_cx", "stop"), ("del_cx", "delete")):
        p = _sub(sub, name, f"{verb} L4 CXs", f"{verb.capitalize()} L4 cross-connects"
                 + (" and their endpoints." if verb == "delete" else "."),
                 [f"{name} --cx @http.txt"])
        p.add_argument("--cx", required=True, help=f"L4 cross-connects to {verb}: names a,b,c or @file.")

    p = _sub(sub, "monitor", "collect L4 stats to CSV",
             "Sample L4 stats every --interval seconds for --duration seconds and write them to\n"
             "<tag>_l4.csv (and <tag>_port.csv with --stations).  Start the CXs first with start_cx.\n"
             "Logs URLs completed, bytes, average rate, URL completion time and errors per CX.",
             ["monitor --cx @http.txt --stations @stations.txt --duration 30 --csv_dir ./out --tag http"])
    p.add_argument("--cx", required=True, help="L4 cross-connects to sample: names a,b,c or @file.")
    p.add_argument("--stations", default=None,
                   help="Also sample these stations' port stats into <tag>_port.csv. " + _LIST)
    p.add_argument("--duration", type=int, default=30, help="How long to collect stats, in seconds. Default: 30.")
    p.add_argument("--interval", type=float, default=1.0, help="Seconds between samples. Default: 1.")
    p.add_argument("--csv_dir", default=".", help="Directory for the CSV files; created if missing. Default: .")
    p.add_argument("--tag", default=None,
                   help="CSV file name prefix: <tag>_l4.csv, <tag>_port.csv. Default: l4tb_<date>_<time>.")
    p.add_argument("--no_clear_counters", action="store_true",
                   help="Do not reset the CX counters before sampling (by default they are cleared).")

    _sub(sub, "list_l4", "list L4 endpoints and their status",
         "List every L4 endpoint on the system with its status, URLs completed and errors.", ["list_l4"])

    l3_sub = next(a for a in l3.build_parser()._actions if isinstance(a, argparse._SubParsersAction))
    overrides = {n: l3_sub.choices[n] for n in STATION_COMMANDS if n in l3_sub.choices}
    parser.epilog = l3.command_options_text(parser, overrides) + parser.epilog
    return parser


def _doc_examples() -> str:
    import textwrap
    text = __doc__.split("EXAMPLE:")[1].split("EXIT CODE:")[0]
    first, _, rest = text.partition("\n")
    body = (first.strip() + "\n" + textwrap.dedent(rest)).strip("\n")
    return "examples:\n" + textwrap.indent(body, "  ") + "\n"


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else list(argv)
    if "--help_summary" in argv:
        print(HELP_SUMMARY)
        return 0
    # station commands: hand the whole command line to lf_l3_toolbox
    if any(a in STATION_COMMANDS for a in argv):
        return l3.main(argv)
    args = build_parser().parse_args(argv)
    logging.basicConfig(level=getattr(logging, args.log_level.upper()),
                        format="%(asctime)s %(levelname)-7s %(message)s")
    try:
        tb = L4Toolbox(mgr=args.mgr, mgr_port=args.mgr_port, debug=args.debug)
        c = args.subcommand
        if c == "server_services":
            def onoff(v):
                return None if v is None else v == "on"
            tb.server_services(args.port, http=onoff(args.http), ftp=onoff(args.ftp))
        elif c in ("create_http", "create_ftp"):
            common = dict(requests_per_ten=args.requests_per_ten, max_speed=args.max_speed,
                          timeout_ms=args.timeout_ms, cx_names=read_list(args.cx_names) or None,
                          replace=args.replace, enable_server=not args.no_enable_server)
            if c == "create_http":
                cxs = tb.create_http(read_list(args.stations), args.server, args.path, args.url,
                                     args.direction, args.dest, args.https, args.l4_prefix, **common)
            else:
                cxs = tb.create_ftp(read_list(args.stations), args.server, args.path, args.url,
                                    args.direction, args.local_file, args.user, args.passwd,
                                    args.l4_prefix, **common)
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
            paths = tb.monitor(read_list(args.cx), args.duration, args.interval, read_list(args.stations),
                               args.csv_dir, args.tag, not args.no_clear_counters)
            print("\n".join(p for p in paths.values() if p))
        elif c == "list_l4":
            for name, d in sorted(tb.l4_endps(["name", "status", "total-urls", "total-err"]).items()):
                print(f"{name:30} {str(d.get('status', '')):10} urls={d.get('total-urls')}  "
                      f"errors={d.get('total-err')}")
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
