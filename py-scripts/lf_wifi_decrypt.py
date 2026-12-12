#!/usr/bin/env python3
r"""
NAME:       lf_wifi_decrypt.py

PURPOSE:    Decode a Wi-Fi capture using keys from LANforge Wi-Fi events or
            supplicant logs. Keep keys from multiple stations, reconnects
            and group rekeys. Write TShark text and optionally a capture
            retaining Wi-Fi headers and all original packets.

EXAMPLE:    # Decode one capture using events from multiple resources
            ./lf_wifi_decrypt.py --pcap capture.pcapng \
                --events resource1.txt --events resource2.txt -o decoded.txt

            # Show only decoded protected data, with packet details
            ./lf_wifi_decrypt.py --pcap capture.pcapng \
                --events wifi_events.txt --mode verbose --decrypted-only \
                -o details.txt

NOTES:      Requires Python 3.8+ and TShark with the "tk" key type.
            Matching TK/GTK values allow decoding without captured EAPOL.
            Keys are tried across the capture, independent of event times.
            The report verifies frames; it does not label reconnect sessions.
            Text time is epoch seconds. Brief output includes radio metadata
            and Action fields; --remove_beamforming hides HE/EHT/VHT reports.
            --anonymous replaces MAC addresses with stable labels in brief text.
            --anonymous-ssid also masks displayed SSIDs; either option can be used alone.

            Python callers can import decrypt_capture without running the CLI.
"""

import argparse
import csv
import getpass
import hashlib
import io
import json
import os
import re
import shlex
import sqlite3
import stat
import struct
import subprocess
import sys
import tempfile
import zlib
import zipfile
from collections import Counter
from contextlib import ExitStack, contextmanager, nullcontext
from dataclasses import dataclass, field as dataclass_field
from pathlib import Path
from typing import Optional, Tuple
from urllib.parse import quote


MAX_KEYS_PER_PASS = 64
WORKSPACE_PREFIX = "lf_wifi_decrypt_"
WORKSPACE_MARKER = ".workspace.json"
WORKSPACE_LOCK = ".workspace.lock"
CAPTURE_LUA = r'''
-- Export TShark's decrypted data source; never implement cryptography here.
local wlan = Field.new("wlan")
local llc = Field.new("llc")
local management = Field.new("wlan.mgt")
local frame_type = Field.new("wlan.fc.type")
local ccmp = Field.new("wlan.ccmp.extiv")
local flags = Field.new("radiotap.flags")
local fcs = Field.new("wlan.fcs")
local listener = Listener.new("frame",
    "wlan.fc.protected == 1 && ((wlan.fc.type == 2 && llc) || (wlan.fc.type == 0 && wlan.mgt))", true)
io.write("LF_WIFI_PLAINTEXT_V1\n")
local function export_packet(pinfo, tvb)
    local w, l, c, f, checksum = wlan(), llc(), ccmp(), flags(), fcs()
    -- Unicast PMF uses the station's temporal key. Its decrypted body is
    -- exposed through wlan.mgt rather than LLC; group BIP is not encrypted.
    if tonumber(frame_type().value) == 0 then l = management() end
    if w and l and c and c.len == 8 and l.source and l.source ~= tvb
            and w.source == tvb and c.source == tvb then
        if checksum and checksum.len ~= 4 then return end
        io.write(string.format("%d\t%d\t%d\t%d\t%d\t%d\t%s\n",
            pinfo.number, w.offset, c.offset, f and f.offset or -1,
            checksum and checksum.offset or -1, tvb:len(),
            l.source:bytes():tohex(false, "")))
    end
end
function listener.packet(pinfo, tvb)
    local ok, err = pcall(export_packet, pinfo, tvb)
    if not ok then io.write("ERROR\t", tostring(err):gsub("[\r\n]", " "), "\n") end
end
function listener.draw()
    io.write("END\n")
    io.flush()
end
'''
COLUMNS = ('"No.","%m","Time","%t","Source","%s",'
           '"Destination","%d","Protocol","%p","Length","%L","Freq","%F",'
           '"RSSI","%Cus:wlan_radio.signal_dbm","Info","%i",'
           '"Category","%Cus:wlan.fixed.category_code","EHT Action","%Cus:wlan.eht.action",'
           '"HE Action","%Cus:wlan.he.action","VHT Action","%Cus:wlan.vht.action"')
BEAMFORMING_FILTER = "!(wlan.eht.action == 0 || wlan.he.action == 0 || wlan.vht.action == 0)"
# Match six hex byte pairs, without taking a substring of an IPv6/EUI-64 address.
MAC_ADDRESS = re.compile(r"(?<![0-9a-fA-F:\-])([0-9a-fA-F]{2})([:\-])"
                         r"(?:[0-9a-fA-F]{2}\2){4}[0-9a-fA-F]{2}(?![0-9a-fA-F:\-])")
EVENT_RECORD = re.compile(r"^wifi_event\s+(\S+)\s+\S+\s+\S+\s+'(.*)'$")
KEY_EVENT = re.compile(r"WPA:\s*(PMK|PTK|TK|GTK|IGTK|BIGTK)\s+([0-9a-fA-F]+)\s*$")
SCOPE = re.compile(r"(?:(?<![\d.])(\d{1,3}\.\d{1,3}):\s+)?IFNAME=(\S+)")
RAW_SCOPE = re.compile(r"^\d+(?:\.\d+)?:\s+([\w.-]+):\s+")
HEX_EVENT = re.compile(
    r"WPA:\s*(PMK|PTK|TK|GTK|IGTK|BIGTK)\s+- hexdump\(len=(\d+)\):\s*"
    r"((?:[0-9a-fA-F]{2}\s*)+)$"
)
GTK_EVENT = re.compile(
    r"(?:WPA: GTK in EAPOL-Key|RSN: received GTK in pairwise handshake)"
    r" - hexdump\(len=(\d+)\):\s*((?:[0-9a-fA-F]{2}\s*)+)$"
)
SCAN_FIELDS = ("frame.number", "frame.protocols", "wlan.fc.protected",
               "wlan.fc.type", "wlan.ra")


@dataclass(frozen=True)
class KeyRecord:
    """One key with source/address context; key bytes are hidden from repr()."""

    key_type: str
    key: str = dataclass_field(repr=False)
    interface: Optional[str] = None
    resource: Optional[str] = None
    cipher: Optional[str] = None
    key_id: Optional[int] = None
    link_id: Optional[int] = None
    ap_mld: Optional[str] = None
    sta_mld: Optional[str] = None
    packet_number: Optional[str] = None
    line_number: Optional[int] = dataclass_field(default=None, compare=False)
    source_format: str = dataclass_field(default="legacy", compare=False)

    def as_dict(self, include_keys=False):
        """Return metadata for callers; include key material only by request."""
        result = {name: getattr(self, name) for name in self.__dataclass_fields__ if name != "key"}
        if include_keys:
            result["key"] = self.key
        return result


@dataclass(frozen=True)
class KeyMaterial:
    """Reusable parsing result, independent of packet storage and TShark."""

    records: Tuple[KeyRecord, ...] = ()
    warnings: Tuple[str, ...] = ()

    def values(self, *types):
        return list(dict.fromkeys(record.key for record in self.records if record.key_type in types))

    def as_dict(self, include_keys=False):
        return {"records": [record.as_dict(include_keys) for record in self.records], "warnings": list(self.warnings)}


def normalize_mld_mac(value):
    """Validate an MLD unicast address and return the colon-separated form."""
    if re.fullmatch(r"[0-9a-fA-F]{12}", value):
        value = ":".join(value[index:index + 2] for index in range(0, 12, 2))
    if not re.fullmatch(r"(?:[0-9a-fA-F]{2}:){5}[0-9a-fA-F]{2}", value):
        raise ValueError("Invalid MLD MAC address.")
    value = value.lower()
    if value == "00:00:00:00:00:00" or int(value[:2], 16) & 1:
        raise ValueError("MLD MAC addresses must be nonzero unicast addresses.")
    return value


def installed_key_record(line, scope, line_no):
    """Parse the versioned INFO event emitted after an MLO key installation."""
    fields = {}
    for item in line.split("CTRL-EVENT-WIFI-KEY ", 1)[1].split():
        name, separator, value = item.partition("=")
        if not separator or name in fields:
            raise ValueError("Malformed or duplicate key-event field.")
        fields[name] = value
    required = {"version", "type", "cipher", "key_id", "link_id", "ap_mld", "sta_mld", "key", "pn"}
    if set(fields) != required or fields["version"] != "1":
        raise ValueError("Unsupported key-event version or fields.")
    kind, cipher, key = fields["type"], fields["cipher"], fields["key"].lower()
    if kind not in ("TK", "GTK", "IGTK", "BIGTK"):
        raise ValueError("Unsupported installed-key type.")
    lengths = {"CCMP": 16, "GCMP": 16, "CCMP-256": 32, "GCMP-256": 32,
               "BIP-CMAC-128": 16, "AES-128-CMAC": 16, "BIP-CMAC-256": 32,
               "BIP-GMAC-128": 16, "BIP-GMAC-256": 32}
    if cipher not in lengths or not re.fullmatch(r"[0-9a-f]{%d}" % (2 * lengths[cipher]), key):
        raise ValueError("Unsupported cipher or key length.")
    if (kind in ("TK", "GTK")) != (cipher in ("CCMP", "CCMP-256", "GCMP", "GCMP-256")):
        raise ValueError("Cipher does not match the key type.")
    if not re.fullmatch(r"\d+", fields["key_id"]) or not re.fullmatch(r"-?\d+", fields["link_id"]):
        raise ValueError("Invalid key index or link ID.")
    key_id, link_id = int(fields["key_id"]), int(fields["link_id"])
    if not 0 <= key_id <= 4095 or (kind in ("TK", "GTK") and key_id > 3):
        raise ValueError("Invalid key index.")
    if (kind == "TK" and link_id != -1) or (kind != "TK" and not 0 <= link_id < 15):
        raise ValueError("Invalid key link ID.")
    if kind == "BIGTK" and key_id not in (6, 7):
        raise ValueError("Invalid beacon key index.")
    ap, sta = normalize_mld_mac(fields["ap_mld"]), normalize_mld_mac(fields["sta_mld"])
    if ap == sta:
        raise ValueError("AP and station MLD addresses must differ.")
    pn = fields["pn"].lower()
    if pn != "-" and not re.fullmatch(r"[0-9a-f]{12}", pn):
        raise ValueError("Invalid key packet number.")
    return KeyRecord(kind, key, scope[1], scope[0], cipher, key_id, link_id, ap, sta,
                     None if pn == "-" else pn, line_no, "installed-event")


def parse_key_material_lines(lines, interfaces=(), resources=()):
    """Return unique TK/GTK values, PMKs and warnings from an event iterator.

    Scope PTK parsing by resource/interface so interleaved stations do not
    overwrite each other's pending negotiations. Retain every distinct key
    across reconnects and rekeys, rather than keeping only the latest key.
    """
    records, warnings, pending, contexts = [], [], {}, {}

    def remember(kind, value, scope, line_no, **metadata):
        if kind in ("TK", "GTK", "IGTK", "BIGTK"):
            metadata = dict(contexts.get(scope, {}), **metadata)
        records.append(KeyRecord(kind, value.lower(), scope[1], scope[0], line_number=line_no, **metadata))
    for line_no, line in enumerate(lines, 1):
        wrapper = EVENT_RECORD.match(line.rstrip())
        wrapper_interface = wrapper.group(1).strip("'\"") if wrapper else None
        if wrapper:
            line = wrapper.group(2)
        # Event clocks and capture clocks can differ. Use interface/resource
        # labels for log selection; leave key-to-frame matching to TShark.
        scope_match = SCOPE.search(line)
        raw_match = RAW_SCOPE.search(line)
        # Event exports identify the resource and interface. File logs use
        # IFNAME or an interface name after the timestamp.
        scope = (scope_match.groups() if scope_match
                 else (None, raw_match.group(1) if raw_match else None))
        if scope[1] is None and wrapper_interface:
            scope = (scope[0], wrapper_interface)
        # Only explicit interface-labelled debug records can bind an old log's
        # MLD context. Never assign unlabelled interleaved keys to the last STA.
        own = re.search(r"\bMLME event.*\bon ([\w.-]+)\(((?:[0-9a-fA-F]{2}:){5}[0-9a-fA-F]{2})\)", line)
        if own:
            try:
                contexts.setdefault((scope[0], own.group(1)), {})["sta_mld"] = normalize_mld_mac(own.group(2))
            except ValueError:
                warnings.append(f"Invalid station MLD context on line {line_no}.")
        if interfaces and scope[1] not in interfaces:
            continue
        if resources and scope[0] not in resources:
            continue
        if "CTRL-EVENT-DISCONNECTED" in line or "Trying to associate" in line:
            contexts.pop(scope, None)
        ap = re.search(r"\bMLO:.*\bmld-addr:\s*((?:[0-9a-fA-F]{2}:){5}[0-9a-fA-F]{2})", line)
        if ap and scope[1]:
            try:
                contexts.setdefault(scope, {})["ap_mld"] = normalize_mld_mac(ap.group(1))
            except ValueError:
                warnings.append(f"Invalid AP MLD context on line {line_no}.")
        if "CTRL-EVENT-WIFI-KEY " in line:
            try:
                records.append(installed_key_record(line, scope, line_no))
            except ValueError as error:
                warnings.append(f"Invalid installed key event on line {line_no}: {error}")
            continue
        match = KEY_EVENT.search(line)
        hexdump = HEX_EVENT.search(line)
        if hexdump:
            kind, declared, value = hexdump.groups()
            value = "".join(value.split())
            if len(value) != int(declared) * 2:
                warnings.append(f"Invalid {kind} hexdump length on line {line_no}.")
                continue
        elif match:
            kind, value = match.groups()
        else:
            kind, value = None, None
        if value is not None:
            value = value.lower()
            if kind == "PTK":
                if scope in pending and pending[scope][0] != value:
                    warnings.append(f"PTK on line {pending[scope][1]} lacks a matching negotiation event.")
                pending[scope] = (value, line_no)
            elif kind == "PMK" and len(value) in (64, 96):
                remember("PMK", value, scope, line_no)
            elif kind in ("TK", "GTK", "IGTK", "BIGTK") and len(value) in (32, 64):
                remember(kind, value, scope, line_no)
            else:
                warnings.append(f"Unsupported {kind} length on line {line_no}.")
        gtk_match = GTK_EVENT.search(line)
        if gtk_match:
            # These records include a key index and other metadata. Only the
            # GTK bytes belong in TShark's key table.
            declared, value = gtk_match.groups()
            data = bytes.fromhex(value)
            gtk = None
            if len(data) == int(declared):
                mlo = re.search(r"MLO link\[(\d+)\]:\s+RSN: received GTK in pairwise handshake", line)
                if mlo:
                    # MLO uses one key/link-info byte and a six-byte PN,
                    # unlike the legacy two-byte GTK header. Require the
                    # encoded link ID to agree with the log's link label.
                    link_id = int(mlo.group(1))
                    if (len(data) in (23, 39) and 0 <= link_id < 15
                            and data[0] & 0x08 == 0 and data[0] >> 4 == link_id):
                        gtk = data[7:]
                elif "GTK in EAPOL-Key" in line:
                    if (len(data) in (24, 40) and data[0] == 0xdd
                            and data[1] == len(data) - 2
                            and data[2:6] == b"\x00\x0f\xac\x01"
                            and data[6] & 0xf8 == 0 and data[7] == 0):
                        gtk = data[8:]
                elif (len(data) in (18, 34) and data[0] & 0xf8 == 0 and data[1] == 0):
                    gtk = data[2:]
            if gtk is not None:
                remember("GTK", gtk.hex(), scope, line_no,
                         link_id=int(mlo.group(1)) if mlo else None,
                         key_id=(data[0] & 3) if mlo or "GTK in EAPOL-Key" not in line else data[6] & 3,
                         packet_number=data[1:7].hex() if mlo else None)
            else:
                warnings.append(f"Unsupported GTK metadata or length on line {line_no}.")
        integrity = re.search(r"RSN: Link ID (\d+) - MLO (IGTK|BIGTK) KDE in EAPOL-Key"
                              r" - hexdump\(len=(\d+)\):\s*((?:[0-9a-fA-F]{2}\s*)+)$", line)
        if integrity:
            link, kind, declared, value = integrity.groups()
            data, link_id = bytes.fromhex(value), int(link)
            selector = 17 if kind == "IGTK" else 18
            # Vendor KDE header (6), key index (2), PN (6), link-info (1).
            if (len(data) == int(declared) and len(data) in (31, 47)
                    and data[:2] == bytes((0xdd, len(data) - 2))
                    and data[2:6] == bytes((0, 15, 172, selector))
                    and 0 <= link_id < 15 and data[14] == link_id << 4):
                remember(kind, data[15:].hex(), scope, line_no,
                         link_id=link_id, key_id=int.from_bytes(data[6:8], "little"),
                         packet_number=data[8:14].hex())
            else:
                warnings.append(f"Unsupported MLO integrity-key metadata on line {line_no}.")
        cipher = re.search(r"Key negotiation completed.*\[PTK=([^\s\]]+)", line)
        if cipher and scope in pending:
            value, key_line = pending.pop(scope)
            if scope[1] and cipher.group(1) == "CCMP" and len(value) == 96:
                # A 48-byte CCMP PTK is KCK(16) + KEK(16) + TK(16).
                remember("PTK", value, scope, key_line, cipher="CCMP")
                remember("TK", value[64:96], scope, key_line, cipher="CCMP")
            else:
                warnings.append(f"PTK on line {key_line}: unsupported layout/cipher or missing interface; use an explicit --tk.")
    for _, line_no in pending.values():
        warnings.append(f"PTK on line {line_no} has no matching negotiation event; its cipher could not be confirmed.")
    return KeyMaterial(tuple(dict.fromkeys(records)), tuple(warnings))


def parse_key_material(text, interfaces=(), resources=()):
    """Read structured/legacy event text without requiring a packet capture."""
    return parse_key_material_lines(text.splitlines(), interfaces, resources)


def load_key_material(paths, interfaces=(), resources=()):
    """Read matching files, retaining each session/link key and its context."""
    if isinstance(paths, (str, Path)):
        paths = [paths]
    records, warnings = [], []
    for path in map(Path, paths):
        with path.open(encoding="utf-8", errors="replace") as stream:
            material = parse_key_material_lines(stream, interfaces, resources)
        records.extend(material.records)
        warnings.extend(f"{path.name}: {message}" for message in material.warnings)
    return KeyMaterial(tuple(dict.fromkeys(records)), tuple(warnings))


def parse_event_lines(lines, interfaces=(), resources=()):
    """Legacy tuple API: return raw TK/GTK values, PMKs and warnings."""
    material = parse_key_material_lines(lines, interfaces, resources)
    return material.values("TK", "GTK"), material.values("PMK"), list(material.warnings)


def parse_events(text, interfaces=(), resources=()):
    """Read event text; return unique temporal keys, PMKs and warnings."""
    return parse_event_lines(text.splitlines(), interfaces, resources)


def valid_tk(value):
    """Validate a CLI temporal key without guessing its cipher from its length."""
    if not re.fullmatch(r"(?:[0-9a-fA-F]{32}|[0-9a-fA-F]{64})(?::[0-9a-fA-F]{12}:[0-9a-fA-F]{12})?", value):
        raise argparse.ArgumentTypeError("Use a 32/64-hex TK, optionally followed by :AP_MLD_MAC:STA_MLD_MAC (12 hex digits each).")
    if ":" in value:
        _, ap, sta = value.split(":")
        try:
            if normalize_mld_mac(ap) == normalize_mld_mac(sta):
                raise ValueError("AP and station MLD addresses must differ.")
        except ValueError as error:
            raise argparse.ArgumentTypeError(str(error)) from error
    return value.lower()


def key_entries(material, temporal_keys=(), source="auto", ssid=None, password=None):
    """Build TShark candidates while retaining explicit MLD address bindings.

    An unscoped legacy dump remains a raw candidate. Only records carrying both
    MLD addresses produce an address-qualified pairwise key; timestamps do not
    supply that context. Integrity keys stay available through KeyMaterial.
    """
    temporal = []
    for record in material.records:
        if record.key_type not in ("TK", "GTK"):
            continue
        value = record.key
        if record.key_type == "TK" and record.ap_mld and record.sta_mld:
            value += ":" + record.ap_mld.replace(":", "") + ":" + record.sta_mld.replace(":", "")
        temporal.append(value)
    try:
        temporal.extend(valid_tk(value) for value in temporal_keys)
    except argparse.ArgumentTypeError as error:
        raise ValueError(str(error)) from error
    return choose_keys(source, temporal, material.values("PMK"), ssid, password)


def choose_keys(source, tks, pmks, ssid=None, password=None):
    """Build ordered, unique TShark key entries for the selected key sources.

    This is the complete candidate pool. The per-pass key limit is applied
    later, so duplicate logs are harmless and older session keys are retained.
    """
    groups = {
        "tk": [("tk", value) for value in tks],
        "pmk": [("wpa-psk", value) for value in pmks],
        "password": [],
    }
    if ssid is not None and password is not None:
        groups["password"] = [("wpa-pwd", quote(password, safe="") + ":" + quote(ssid, safe=""))]
    if source == "auto":
        keys = groups["tk"] + groups["pmk"] + groups["password"]
        used = [kind for kind, values in groups.items() if values]
        source = used[0] if len(used) == 1 else "mixed"
    elif source in groups:
        keys = groups[source]
    else:
        raise ValueError("Unknown key source.")
    keys = list(dict.fromkeys(keys))
    if not keys:
        raise ValueError("No usable keys. Supply matching --events, --tk, or both --ssid and --password.")
    return source, keys


def file_sha256(path):
    """Hash an input in chunks to detect capture changes without loading it."""
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def lock_workspace(stream):
    """Take a nonblocking OS lock; closing the stream/process releases it."""
    if os.name == "nt":
        import msvcrt
        stream.seek(0)
        msvcrt.locking(stream.fileno(), msvcrt.LK_NBLCK, 1)
    else:
        import fcntl
        fcntl.flock(stream.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)


def valid_user_db_prefix(value):
    """Accept a short workspace label, never a path or a glob expression."""
    if value is not None and not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,63}", value):
        raise ValueError("User DB prefix must be 1-64 letters, digits, underscores or hyphens, starting with a letter or digit.")
    return value


def workspace_prefix(user_db_prefix=None):
    """Group named jobs while TemporaryDirectory still makes each run unique."""
    valid_user_db_prefix(user_db_prefix)
    return WORKSPACE_PREFIX + (user_db_prefix + "_" if user_db_prefix is not None else "")


def workspace_identity(storage, user_db_prefix=None):
    """Identify our workspace without putting any session keys in its marker."""
    identity = {"tool": "lf_wifi_decrypt", "version": 1, "storage": storage,
                "user": getpass.getuser(), "uid": os.getuid() if hasattr(os, "getuid") else None}
    if user_db_prefix is not None:
        identity["user_db_prefix"] = valid_user_db_prefix(user_db_prefix)
    return identity


@contextmanager
def temporary_workspace(storage, user_db_prefix=None):
    """Keep the workspace locked through child/store cleanup; close before removal."""
    with tempfile.TemporaryDirectory(prefix=workspace_prefix(user_db_prefix)) as directory:
        root = Path(directory)
        with (root / WORKSPACE_LOCK).open("xb+") as guard:
            guard.write(b"0")
            guard.flush()
            lock_workspace(guard)
            (root / WORKSPACE_MARKER).write_text(json.dumps(workspace_identity(storage, user_db_prefix)), encoding="utf-8")
            yield root


def owned_plain_path(path, directory=False):
    """Reject links/junctions and, on Unix, entries belonging to another account."""
    info = path.lstat()
    reparse = getattr(info, "st_file_attributes", 0) & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0)
    kind = stat.S_ISDIR if directory else stat.S_ISREG
    return (not reparse and kind(info.st_mode)
            and (not hasattr(os, "getuid") or info.st_uid == os.getuid()))


def workspace_files(root):
    """Recognize the entire cache layout before deleting any of its contents.

    Only the DB, its sidecars, our metadata and numbered key profiles belong
    here. An unexpected item leaves the whole directory untouched.
    """
    files, profiles = [], []
    names = {"frames.sqlite", "frames.sqlite-journal", "frames.sqlite-wal", "frames.sqlite-shm",
             WORKSPACE_MARKER, WORKSPACE_LOCK, "packet_export.lua"}
    for item in root.iterdir():
        if item.name in names and owned_plain_path(item):
            files.append(item)
        elif re.fullmatch(r"baseline|batch_\d+", item.name) and owned_plain_path(item, directory=True):
            for key_file in item.iterdir():
                if key_file.name != "80211_keys" or not owned_plain_path(key_file):
                    raise ValueError("unrecognized key-profile contents")
                files.append(key_file)
            profiles.append(item)
        else:
            raise ValueError("unrecognized workspace contents")
    return files, profiles


def sqlite_workspace(root, user_db_prefix=None):
    """Recognize marked caches, or old Unix caches with a valid SQLite header.

    Old releases have no marker/lock: the operator must ensure they are idle.
    Unmarked Windows directories are left alone because Unix UID ownership
    checks are not available there.
    """
    if not owned_plain_path(root, directory=True):
        return False
    marker = root / WORKSPACE_MARKER
    if marker.exists():
        if not owned_plain_path(marker) or marker.stat().st_size > 1024:
            return False
        return json.loads(marker.read_text(encoding="utf-8")) == workspace_identity("sqlite", user_db_prefix)
    if user_db_prefix is not None:
        return False  # Unmarked legacy caches cannot establish a named group.
    database = root / "frames.sqlite"
    if os.name == "nt" or not owned_plain_path(database):
        return False
    with database.open("rb") as stream:
        return stream.read(16) == b"SQLite format 3\0"


def purge_sqlite_workspaces(temp_root=None, *, user_db_prefix=None):
    """Remove recognized abandoned SQLite workspaces, never user output files.

    Scan the current temp root only. Lock every candidate before removing any;
    a busy cache aborts the purge. Locks protect current releases, not legacy
    unmarked caches. Run this maintenance operation when decoding is idle.
    """
    prefix = workspace_prefix(user_db_prefix)
    parent = Path(temp_root if temp_root is not None else tempfile.gettempdir()).resolve(strict=True)
    removed, skipped, candidates = [], [], []
    with ExitStack() as guards:
        for root in sorted(parent.glob(prefix + "*")):
            try:
                if not sqlite_workspace(root, user_db_prefix):
                    skipped.append(root.name)
                    continue
                workspace_files(root)
                guard = guards.enter_context((root / WORKSPACE_LOCK).open("ab+"))
                try:
                    lock_workspace(guard)
                except OSError as exc:
                    raise RuntimeError("Cleanup stopped: a SQLite workspace is busy. Run purge when decoding is idle.") from exc
                candidates.append((root, guard))
            except (FileNotFoundError, ValueError):
                skipped.append(root.name)
        for root, guard in candidates:
            # Recheck under the lock. Delete only enumerated files/directories,
            # without following links or recursively removing unknown items.
            files, profiles = workspace_files(root)
            for item in files:
                if item.name != WORKSPACE_LOCK:
                    item.unlink()
            for profile in profiles:
                profile.rmdir()
            guard.close()  # Windows cannot unlink an open lock file.
            (root / WORKSPACE_LOCK).unlink()
            root.rmdir()
            removed.append(root.name)
    return {"temp_root": str(parent), "removed": removed, "skipped": skipped}


def make_profile(root, name, keys):
    """Create one temporary TShark key table and its process environment.

    Keep key bytes out of command arguments and leave the user's Wireshark
    profile alone. The caller owns the temporary directory and its cleanup.
    """
    path = root / name
    path.mkdir(mode=0o700)
    with (path / "80211_keys").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, quoting=csv.QUOTE_ALL, lineterminator="\n")
        writer.writerows(keys)
    env = dict(os.environ, WIRESHARK_CONFIG_DIR=str(path))
    if os.name != "nt":
        env["LC_ALL"] = "C"
    return env


def base_command(tshark, pcap, enabled):
    """Use the same capture and resolution settings for baseline and key passes."""
    return [str(tshark), "-n", "-r", str(pcap), "-o",
            "wlan.enable_decryption:" + ("TRUE" if enabled else "FALSE")]


PROFILE_FILES = {"preferences", "colorfilters", "decode_as_entries", "dfilter_buttons", "io_graphs"}


def profile_layout(template):
    """Read passive display settings only, never plugins, history or extcap."""
    if template is None:
        return {}
    template = Path(template)
    result = {}
    if template.is_dir():
        for name in sorted(PROFILE_FILES):
            path = template / name
            if path.is_symlink():
                raise ValueError("Profile templates must not contain symbolic links.")
            if path.is_file():
                if path.stat().st_size > 4 * 1024 * 1024:
                    raise ValueError("Profile setting file exceeds 4 MiB.")
                result[name] = path.read_bytes()
    elif zipfile.is_zipfile(template):
        with zipfile.ZipFile(template) as archive:
            for item in archive.infolist():
                parts = item.filename.replace("\\", "/").split("/")
                if ".." in parts or item.filename.startswith(("/", "\\")):
                    raise ValueError("Unsafe path in profile template ZIP.")
                name = parts[-1]
                if name not in PROFILE_FILES or item.is_dir():
                    continue
                if name in result or stat.S_ISLNK(item.external_attr >> 16):
                    raise ValueError("Duplicate setting file or symbolic link in profile template ZIP.")
                if item.file_size > 4 * 1024 * 1024:
                    raise ValueError("Profile setting file exceeds 4 MiB.")
                result[name] = archive.read(item)
    else:
        raise ValueError("Profile template must be a directory or ZIP file.")
    return result


def export_wireshark_profiles(destination, material, *, temporal_keys=(), template=None,
                              key_source="auto", ssid=None, password=None, key_batch_size=64):
    """Save persistent, private profiles for manual Wireshark use.

    Each profile has at most 64 keys. Large histories produce numbered profiles
    rather than dropping keys. The destination must be new; existing profiles
    are never changed. Returned metadata contains no key values.
    """
    if not 1 <= key_batch_size <= MAX_KEYS_PER_PASS:
        raise ValueError("Key batch size must be between 1 and 64.")
    source, keys = key_entries(material, temporal_keys, key_source, ssid, password)
    layout = profile_layout(template)
    preferences = layout.get("preferences", b"").decode("utf-8", errors="replace")
    preferences = re.sub(r"(?m)^\s*wlan\.enable_decryption\s*:.*$", "", preferences)
    layout["preferences"] = (preferences.rstrip() + "\nwlan.enable_decryption: TRUE\n").encode("utf-8")
    destination = Path(destination).absolute()
    if destination.exists() or destination.is_symlink():
        raise ValueError("Profile output directory already exists; choose a new directory.")
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".wifi-profile-", dir=destination.parent) as staging:
        root = Path(staging) / "export"
        root.mkdir(mode=0o700)
        profiles = []
        for index, start in enumerate(range(0, len(keys), key_batch_size), 1):
            name = "AutoDecrypt" if len(keys) <= key_batch_size else f"AutoDecrypt-{index:03d}"
            path = root / name
            path.mkdir(mode=0o700)
            for filename, content in layout.items():
                target = path / filename
                target.write_bytes(content)
                target.chmod(0o600)
            with (path / "80211_keys").open("w", encoding="utf-8", newline="") as stream:
                csv.writer(stream, quoting=csv.QUOTE_ALL, lineterminator="\n").writerows(keys[start:start + key_batch_size])
            (path / "80211_keys").chmod(0o600)
            profiles.append({"name": name, "key_count": len(keys[start:start + key_batch_size])})
        report = {"directory": str(destination), "key_source": source, "key_count": len(keys),
                  "profiles": profiles, "warnings": list(material.warnings),
                  "note": "Each profile covers its own key batch. Contains session secrets; share privately."}
        (root / "manifest.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        (root / "manifest.json").chmod(0o600)
        if destination.exists() or destination.is_symlink():
            raise ValueError("Profile output directory was created by another process.")
        root.rename(destination)
    return report


def run_checked(command, env, timeout, secrets, stdout):
    """Run TShark with a deadline and redact this pass's keys from errors.

    SQLite mode streams packet output to a temporary file. Memory mode uses
    a StringIO buffer. Stop and reap the child before unwinding on Ctrl-C,
    errors or timeouts, so it cannot outlive its private key profiles.
    """
    in_memory = isinstance(stdout, io.StringIO)
    with subprocess.Popen(command, stdout=subprocess.PIPE if in_memory else stdout,
                          stderr=subprocess.PIPE, encoding="utf-8", errors="replace", env=env) as process:
        try:
            text, stderr = process.communicate(timeout=timeout)
        except BaseException:
            # In particular, SIGINT may reach Python without reaching TShark.
            # Wait for the killed child before closing buffers/removing keys.
            process.kill()
            process.communicate()
            raise
    # Some releases print a UAT parse error and still exit zero. Continuing
    # would silently run with an empty/partial key table, especially for MLO.
    key_table_error = "Error loading table" in stderr and "Decryption Keys" in stderr
    if process.returncode or key_table_error:
        message = stderr
        for secret in secrets:
            message = message.replace(secret, "<redacted>")
            message = message.replace(secret.split(":", 1)[0], "<redacted>")
        if key_table_error:
            raise RuntimeError("TShark rejected the Wi-Fi key table. MLD-qualified TKs require an MLO-capable TShark build. " + message.strip())
        raise RuntimeError(f"TShark exited with {process.returncode}: {message.strip()}")
    if in_memory:
        stdout.write(text)


class MemoryFrameStore:
    """Keep frame metadata and rendered text in Python containers, without SQLite.

    The first successful batch owns a frame in both backends. A set deduplicates
    EAPOL numbers, and the final text is sorted by original capture frame number.
    """

    storage = "memory"

    def __init__(self):
        self.decoded = {}
        self.eapol = set()
        self.output = {}
        self.capture = {}

    def transaction(self):
        return nullcontext()

    def add_eapol(self, number):
        self.eapol.add(number)

    def add_decoded(self, number, baseline, owner, protocols):
        self.decoded.setdefault(number, (baseline, owner, protocols))

    def decoded_count(self, new_only=False):
        return sum(not row[0] for row in self.decoded.values()) if new_only else len(self.decoded)

    def eapol_count(self):
        return len(self.eapol)

    def protocol_counts(self):
        return dict(Counter(row[2] for row in self.decoded.values()))

    def examples(self):
        return sorted(number for number, row in self.decoded.items() if not row[0])[:20]

    def owners(self):
        return {row[1] for row in self.decoded.values()}

    def add_output(self, number, body, batch):
        if self.decoded.get(number, (False, 0, ""))[1] == batch:
            self.output[number] = body

    def text_count(self):
        return len(self.output)

    def add_capture(self, number, metadata, batch):
        row = self.decoded.get(number)
        # Management bodies have no LLC record. Their first successful Lua
        # export owns the frame; data keeps the owner selected by scan().
        if row is None or (not row[0] and row[1] == batch):
            self.capture.setdefault(number, metadata)

    def iter_capture(self):
        for number in sorted(self.capture):
            yield number, self.capture[number]

    def iter_text(self):
        for number in sorted(self.output):
            yield self.output[number]

    def close(self):
        self.decoded.clear()
        self.eapol.clear()
        self.output.clear()
        self.capture.clear()


class SqliteFrameStore:
    """Keep the same frame records in a fresh, per-run on-disk database.

    The caller closes this connection before removing its temporary workspace.
    SQLite's journal and any associated files are inside that workspace too.
    """

    storage = "sqlite"

    def __init__(self, path):
        self.database = sqlite3.connect(str(path))
        try:
            self.database.executescript(
                "CREATE TABLE decoded(frame INTEGER PRIMARY KEY, baseline INTEGER, owner INTEGER, protocols TEXT);"
                "CREATE TABLE eapol(frame INTEGER PRIMARY KEY);"
                "CREATE TABLE output(frame INTEGER PRIMARY KEY, body TEXT);"
                "CREATE TABLE capture(frame INTEGER PRIMARY KEY, wlan_offset INTEGER, crypto_offset INTEGER, "
                "flags_offset INTEGER, fcs_offset INTEGER, packet_length INTEGER, body BLOB);"
            )
        except BaseException:
            self.database.close()
            raise

    def transaction(self):
        return self.database

    def add_eapol(self, number):
        self.database.execute("INSERT OR IGNORE INTO eapol VALUES (?)", (number,))

    def add_decoded(self, number, baseline, owner, protocols):
        self.database.execute("INSERT OR IGNORE INTO decoded VALUES (?, ?, ?, ?)",
                              (number, int(baseline), owner, protocols))

    def decoded_count(self, new_only=False):
        where = " WHERE baseline = 0" if new_only else ""
        return self.database.execute("SELECT COUNT(*) FROM decoded" + where).fetchone()[0]

    def eapol_count(self):
        return self.database.execute("SELECT COUNT(*) FROM eapol").fetchone()[0]

    def protocol_counts(self):
        return dict(self.database.execute("SELECT protocols, COUNT(*) FROM decoded GROUP BY protocols"))

    def examples(self):
        return [row[0] for row in self.database.execute(
            "SELECT frame FROM decoded WHERE baseline = 0 ORDER BY frame LIMIT 20")]

    def owners(self):
        return {row[0] for row in self.database.execute("SELECT DISTINCT owner FROM decoded")}

    def add_output(self, number, body, batch):
        self.database.execute(
            "INSERT OR REPLACE INTO output SELECT ?, ? "
            "WHERE COALESCE((SELECT owner FROM decoded WHERE frame = ?), 0) = ?",
            (number, body, number, batch),
        )

    def text_count(self):
        return self.database.execute("SELECT COUNT(*) FROM output").fetchone()[0]

    def add_capture(self, number, metadata, batch):
        self.database.execute(
            "INSERT OR IGNORE INTO capture SELECT ?, ?, ?, ?, ?, ?, ? "
            "WHERE NOT EXISTS(SELECT 1 FROM decoded WHERE frame = ? AND (owner != ? OR baseline = 1))",
            (number, *metadata, number, batch),
        )

    def iter_capture(self):
        for row in self.database.execute("SELECT * FROM capture ORDER BY frame"):
            yield row[0], row[1:]

    def iter_text(self):
        for row in self.database.execute("SELECT body FROM output ORDER BY frame"):
            yield row[0]

    def close(self):
        self.database.close()


def packet_buffer(store):
    """Use the chosen storage medium for each TShark pass's packet text too."""
    if store.storage == "memory":
        return io.StringIO()
    return tempfile.TemporaryFile(mode="w+", encoding="utf-8", errors="replace")


def scan(tshark, pcap, env, timeout, store, batch, secrets):
    """Scan a pass and retain successful protected frame numbers in the store.

    A protected frame containing LLC is a decoding candidate. The baseline
    marks frames already readable with decryption disabled, so they cannot
    count as new successes. Frame-number keys deduplicate results across passes.
    """
    command = base_command(tshark, pcap, batch is not None)
    command += ["-Y", "eapol || ((wlan.fc.type == 2 || wlan.fc.type == 0) && wlan.fc.protected == 1)",
                "-T", "fields", "-E", "occurrence=f"]
    for field in SCAN_FIELDS:
        command += ["-e", field]
    counts = Counter(eapol=0, protected_data=0, protected_unicast=0,
                     protected_group=0, decoded_protected_llc=0, protected_management=0)
    with packet_buffer(store) as output:
        run_checked(command, env, timeout, secrets, output)
        output.seek(0)
        with store.transaction():
            for line in output:
                row = line.rstrip("\r\n").split("\t")
                row += [""] * (len(SCAN_FIELDS) - len(row))
                number, chain, protected, frame_type, receiver = row[:5]
                if not number:
                    continue
                number = int(number)
                protocols = chain.split(":")
                if "eapol" in protocols:
                    counts["eapol"] += 1
                    store.add_eapol(number)
                if protected.lower() not in ("1", "true"):
                    continue
                if frame_type == "0":
                    counts["protected_management"] += 1
                    continue
                if frame_type != "2":
                    continue
                counts["protected_data"] += 1
                if receiver:
                    group = bool(int(receiver.split(":")[0], 16) & 1)
                    counts["protected_group" if group else "protected_unicast"] += 1
                if "llc" in protocols:
                    counts["decoded_protected_llc"] += 1
                    # Preserve the first successful pass for rendering. An
                    # owner identifies a key batch, not an individual key or
                    # reconnect session; several keys can share that batch.
                    store.add_decoded(number, batch is None, batch or 0, chain)
    return dict(counts)


def packet_text(stream, mode):
    """Yield original capture frame numbers and their TShark text records.

    Brief mode has one record per line. Verbose mode has variable-length
    blocks, so its Frame headers define boundaries. Preserve the text verbatim.
    """
    if mode == "brief":
        for line in stream:
            if not line.strip():
                continue
            match = re.match(r"^\s*(\d+)(?:\s|$)", line)
            if not match:
                raise RuntimeError("Cannot identify a frame number in TShark brief output.")
            yield int(match.group(1)), line
        return
    number, block = None, []
    for line in stream:
        match = re.match(r"^Frame (\d+):", line)
        if match:
            if number is not None:
                yield number, "".join(block)
            number, block = int(match.group(1)), []
        elif number is None and line.strip():
            raise RuntimeError("Cannot identify a frame boundary in TShark verbose output.")
        if number is not None:
            block.append(line)
    if number is not None:
        yield number, "".join(block)


def text_filter(display_filter=None, decrypted_only=False, remove_beamforming=False):
    """Combine text selections without changing capture-wide verification."""
    filters = [f"({display_filter})"] if display_filter else []
    if decrypted_only:
        filters.append("(wlan.fc.type == 2 && wlan.fc.protected == 1 && llc)")
    if remove_beamforming:
        # Each generation has its own action field; the generic action code
        # does not identify these compressed beamforming/CQI reports.
        filters.append(BEAMFORMING_FILTER)
    return " && ".join(filters) or None


def command_text(command, secrets):
    """Show a quoted render command, keeping this pass's keys out of logs."""
    arguments = [str(argument) for argument in command]
    for secret in secrets:
        if secret:
            arguments = [argument.replace(secret, "<redacted>") for argument in arguments]
    return subprocess.list2cmdline(arguments) if os.name == "nt" else shlex.join(arguments)


def render_batch(tshark, pcap, env, timeout, store, batch, mode,
                 display_filter, decrypted_only, secrets, *, remove_beamforming=False,
                 progress=None, anonymous_ssid=False):
    """Store each frame's text from its first successful decoding batch.

    Other frames come from batch zero. Rendering follows verification, so an
    output display filter can narrow text without changing capture-wide counts.
    TShark's stream reassembly remains local to each batch.
    """
    command = base_command(tshark, pcap, True)
    command += ["-t", "e", "-o", "gui.column.format:" + COLUMNS]
    selection = text_filter(display_filter, decrypted_only, remove_beamforming)
    if selection:
        command += ["-Y", selection]
    if mode == "verbose":
        command.append("-V")
    # The CLI prints this callback event to stderr unless --quiet is set.
    # Imported callers keep control of logging; the API never prints here.
    if progress is not None:
        progress({"stage": "command", "command": command_text(command, secrets)})
    with packet_buffer(store) as output:
        run_checked(command, env, timeout, secrets, output)
        output.seek(0)
        # SSID display strings can contain unescaped quotes. Read their actual
        # bytes from the same key pass instead of guessing text boundaries.
        context = packet_buffer(store) if anonymous_ssid else nullcontext(None)
        with context as ssid_output:
            records, pending = iter(()), None
            if anonymous_ssid:
                selection = f"({selection}) && wlan.ssid" if selection else "wlan.ssid"
                ssid_command = base_command(tshark, pcap, True) + [
                    "-Y", selection, "-T", "fields", "-E", "occurrence=a",
                    "-E", "aggregator=,", "-e", "frame.number", "-e", "wlan.ssid"]
                if progress is not None:
                    progress({"stage": "command", "command": command_text(ssid_command, secrets)})
                run_checked(ssid_command, env, timeout, secrets, ssid_output)
                ssid_output.seek(0)
                records = ssid_records(ssid_output)
                pending = next(records, None)
            with store.transaction():
                for number, body in packet_text(output, mode):
                    if anonymous_ssid:
                        while pending is not None and pending[0] < number:
                            pending = next(records, None)
                        ssids = pending[1] if pending is not None and pending[0] == number else []
                        body = json.dumps([body, ssids], ensure_ascii=False)
                    # The earliest successful batch owns a decrypted frame.
                    # Other frames are emitted from batch zero exactly once.
                    store.add_output(number, body, batch)
                if anonymous_ssid:
                    # Validate any trailing metadata as well as emitted frames.
                    for _ in records:
                        pass


def ssid_records(stream):
    """Read ordered frame/SSID byte records without keeping a capture in RAM."""
    previous = 0
    for line in stream:
        parts = line.rstrip("\r\n").split("\t")
        if len(parts) != 2 or not parts[0].isdigit() or int(parts[0]) <= previous:
            raise RuntimeError("Invalid SSID metadata from TShark.")
        previous = int(parts[0])
        values = []
        for value in parts[1].split(","):
            if value in ("", "<MISSING>"):
                continue
            if not re.fullmatch(r"(?:[0-9a-fA-F]{2})+", value):
                raise RuntimeError("Invalid SSID bytes from TShark.")
            values.append(value.lower())
        yield previous, list(dict.fromkeys(values))


def collect_plaintext(tshark, pcap, root, env, timeout, store, batch, secrets):
    """Keep complete decrypted payloads only from each frame's successful batch.

    Lua reads the decrypted Tvb used for LLC or management dissection. The
    output stays in the selected packet buffer: RAM for memory mode, a
    temporary file for SQLite. A completion marker detects script failures.
    """
    script = root / "packet_export.lua"
    if not script.exists():
        script.write_text(CAPTURE_LUA, encoding="utf-8")
    command = base_command(tshark, pcap, True) + ["-q", "-X", "lua_script:" + str(script)]
    with packet_buffer(store) as output:
        run_checked(command, env, timeout, secrets, output)
        output.seek(0)
        if output.readline().rstrip("\r\n") != "LF_WIFI_PLAINTEXT_V1":
            raise RuntimeError("Capture export did not start; TShark must support Lua.")
        complete = False
        with store.transaction():
            for line in output:
                row = line.rstrip("\r\n").split("\t")
                if row == ["END"]:
                    complete = True
                    continue
                if complete or len(row) != 7:
                    raise RuntimeError("TShark's plaintext export was incomplete or invalid.")
                number, wlan_offset, crypto_offset, flags_offset, fcs_offset, length = map(int, row[:6])
                payload = bytes.fromhex(row[6])
                store.add_capture(number, (wlan_offset, crypto_offset, flags_offset, fcs_offset, length, payload), batch)
        if not complete:
            raise RuntimeError("TShark did not finish its plaintext export.")


def rebuild_wlan_frame(packet, linktype, metadata):
    """Replace CCMP-family ciphertext while retaining the original MAC/radio header.

    Leave fragments and layouts we cannot validate unchanged. Recompute FCS
    when present; radiotap's driver-only data padding is excluded from CRC.
    """
    wlan_offset, crypto_offset, flags_offset, fcs_offset, length, payload = metadata
    if len(packet) != length:
        raise RuntimeError("Packet length changed after plaintext extraction.")
    if linktype == 127:
        if len(packet) < 8 or packet[0] != 0 or struct.unpack_from("<H", packet, 2)[0] != wlan_offset:
            raise RuntimeError("Radiotap header does not match the exported packet.")
    elif linktype != 105 or wlan_offset != 0:
        return None, "unsupported link type"
    if not (0 <= wlan_offset <= crypto_offset <= len(packet)) or crypto_offset < wlan_offset + 24:
        raise RuntimeError("Invalid 802.11 header boundaries in plaintext export.")
    fc0, fc1 = packet[wlan_offset:wlan_offset + 2]
    frame_type = fc0 & 15
    if frame_type not in (0, 8) or not (fc1 & 64):
        raise RuntimeError("Plaintext export does not identify protected data or management.")
    if frame_type == 0 and (packet[wlan_offset + 4] & 1 or crypto_offset != wlan_offset + 24):
        return None, "unsupported management header"
    if fc1 & 4 or packet[wlan_offset + 22] & 15:
        return None, "fragmented data" if frame_type == 8 else "fragmented management"
    if flags_offset != -1 and not 0 <= flags_offset < wlan_offset:
        raise RuntimeError("Invalid radiotap flags offset in plaintext export.")
    flags = packet[flags_offset] if flags_offset >= 0 else 0
    has_fcs = fcs_offset >= 0
    if (has_fcs and fcs_offset != len(packet) - 4) or (flags_offset >= 0 and bool(flags & 16) != has_fcs):
        return None, "ambiguous FCS layout"
    overhead = len(packet) - crypto_offset - len(payload) - (4 if has_fcs else 0)
    if overhead not in (16, 24):
        return None, "unsupported plaintext layout"
    header = bytearray(packet[:crypto_offset])
    header[wlan_offset + 1] &= ~64  # Payload is now plaintext, so clear Protected.
    if flags_offset >= 0:
        header[flags_offset] &= ~4  # Clear radiotap's protected/WEP indicator too.
        if has_fcs:
            header[flags_offset] &= ~64  # The replacement FCS is valid.
    crc_header = bytes(header[wlan_offset:])
    if flags & 32:
        qos = frame_type == 8 and bool(fc0 & 128)
        mac_length = 24 + (6 if frame_type == 8 and fc1 & 3 == 3 else 0) + (2 if qos else 0) + (4 if qos and fc1 & 128 else 0)
        if crypto_offset - wlan_offset != ((mac_length + 3) & ~3):
            return None, "unsupported padded MAC header"
        crc_header = bytes(header[wlan_offset:wlan_offset + mac_length])
    result = bytes(header) + payload
    if has_fcs:
        result += struct.pack("<I", zlib.crc32(crc_header + payload) & 0xffffffff)
    return result, None


def read_capture_bytes(stream, length):
    """Read a bounded capture record and reject truncation before writing output."""
    if not 0 <= length <= 64 * 1024 * 1024:
        raise ValueError("Capture record is too large or invalid.")
    data = stream.read(length)
    if len(data) != length:
        raise ValueError("Truncated capture record.")
    return data


def packet_options(data, endian):
    """Keep packet options except hashes that would describe the old ciphertext."""
    result, offset = bytearray(), 0
    while offset < len(data):
        if offset + 4 > len(data):
            raise ValueError("Truncated pcapng packet option.")
        code, length = struct.unpack_from(endian + "HH", data, offset)
        size = 4 + ((length + 3) & ~3)
        if offset + size > len(data):
            raise ValueError("Invalid pcapng packet option length.")
        if code == 0:
            if length:
                raise ValueError("Invalid pcapng end-of-options marker.")
            result.extend(data[offset:])
            break
        if code != 3:
            result.extend(data[offset:offset + size])
        offset += size
    return bytes(result)


def rewrite_pcap(source, target, rewrite):
    """Copy standard pcap records with timestamps and file header intact."""
    header = read_capture_bytes(source, 24)
    formats = {b"\xd4\xc3\xb2\xa1": "<", b"\xa1\xb2\xc3\xd4": ">",
               b"\x4d\x3c\xb2\xa1": "<", b"\xa1\xb2\x3c\x4d": ">"}
    endian = formats.get(header[:4])
    if endian is None or struct.unpack_from(endian + "HH", header, 4) != (2, 4):
        raise ValueError("Capture output requires standard pcap 2.4 or pcapng input.")
    linktype = struct.unpack_from(endian + "I", header, 20)[0] & 0xffff
    target.write(header)
    while True:
        record = source.read(16)
        if not record:
            break
        if len(record) != 16:
            raise ValueError("Truncated pcap packet header.")
        caplen, wirelen = struct.unpack_from(endian + "II", record, 8)
        packet = read_capture_bytes(source, caplen)
        replacement, size = rewrite(packet, wirelen, linktype)
        target.write(record if replacement is packet else record[:8] + struct.pack(endian + "II", len(replacement), size))
        target.write(replacement)


def rewrite_pcapng(source, target, rewrite):
    """Preserve sections, interfaces and other blocks while replacing packet data."""
    endian, interfaces = None, []
    while True:
        header = source.read(8)
        if not header:
            break
        if len(header) != 8:
            raise ValueError("Truncated pcapng block header.")
        section = header[:4] == b"\x0a\x0d\x0d\x0a"
        prefix = b""
        if section:
            prefix = read_capture_bytes(source, 4)
            if prefix not in (b"\x4d\x3c\x2b\x1a", b"\x1a\x2b\x3c\x4d"):
                raise ValueError("Invalid pcapng byte-order marker.")
            endian = "<" if prefix == b"\x4d\x3c\x2b\x1a" else ">"
            interfaces = []
        if endian is None:
            raise ValueError("pcapng input has no section header.")
        kind, length = struct.unpack(endian + "II", header)
        if length < 12 + len(prefix) or length % 4:
            raise ValueError("Invalid pcapng block length.")
        if section and length < 28:
            raise ValueError("Invalid pcapng section header.")
        block = header + prefix + read_capture_bytes(source, length - 8 - len(prefix))
        if struct.unpack_from(endian + "I", block, length - 4)[0] != length:
            raise ValueError("pcapng block lengths disagree.")
        if kind == 1:
            if length < 20:
                raise ValueError("Invalid pcapng interface block.")
            interfaces.append((struct.unpack_from(endian + "H", block, 8)[0], struct.unpack_from(endian + "I", block, 12)[0]))
        elif kind in (2, 3, 6):
            if length < (16 if kind == 3 else 32):
                raise ValueError("Invalid pcapng packet block.")
            interface = 0 if kind == 3 else struct.unpack_from(endian + ("H" if kind == 2 else "I"), block, 8)[0]
            if interface >= len(interfaces):
                raise ValueError("pcapng packet references a missing interface.")
            linktype, snaplen = interfaces[interface]
            start = 12 if kind == 3 else 28
            if kind == 3:
                wirelen = struct.unpack_from(endian + "I", block, 8)[0]
                caplen = min(wirelen, snaplen or wirelen)
            else:
                caplen, wirelen = struct.unpack_from(endian + "II", block, 20)
            end = start + ((caplen + 3) & ~3)
            if end > length - 4:
                raise ValueError("pcapng packet exceeds its block.")
            if kind == 3 and end != length - 4:
                raise ValueError("Invalid pcapng simple packet length.")
            packet = block[start:start + caplen]
            replacement, size = rewrite(packet, wirelen, linktype)
            if replacement is not packet:
                prefix = bytearray(block[8:start])
                struct.pack_into(endian + "I", prefix, 0 if kind == 3 else 12, size if kind == 3 else len(replacement))
                if kind != 3:
                    struct.pack_into(endian + "I", prefix, 16, size)
                options = b"" if kind == 3 else packet_options(block[end:-4], endian)
                body = bytes(prefix) + replacement + b"\0" * (-len(replacement) % 4) + options
                length = len(body) + 12
                block = struct.pack(endian + "II", kind, length) + body + struct.pack(endian + "I", length)
        target.write(block)


def write_capture(pcap, path, store, digest):
    """Atomically write a capture containing every original packet, in order.

    Unknown keys, fragments and unsupported payload layouts stay encrypted.
    Untouched packet records and metadata blocks are copied byte for byte.
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    payloads = iter(store.iter_capture())
    pending = next(payloads, None)
    stats = {"frames_written": 0, "frames_decrypted": 0, "data_frames_decrypted": 0,
             "management_frames_decrypted": 0, "skipped": Counter()}

    def rewrite(packet, wirelen, linktype):
        nonlocal pending
        stats["frames_written"] += 1
        number = stats["frames_written"]
        if pending is None or pending[0] > number:
            return packet, wirelen
        if pending[0] < number:
            raise RuntimeError("Plaintext frame order does not match the capture.")
        metadata = pending[1]
        pending = next(payloads, None)
        if wirelen != len(packet):
            replacement, reason = None, "truncated packet"
        else:
            replacement, reason = rebuild_wlan_frame(packet, linktype, metadata)
        if replacement is None:
            stats["skipped"][reason] += 1
            return packet, wirelen
        stats["frames_decrypted"] += 1
        stats["management_frames_decrypted" if (packet[metadata[0]] & 12) == 0 else "data_frames_decrypted"] += 1
        return replacement, wirelen + len(replacement) - len(packet)

    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode="wb", prefix=".lf_wifi_decrypt_", dir=path.parent, delete=False) as target:
            temporary = Path(target.name)
            with pcap.open("rb") as source:
                magic = source.read(4)
                source.seek(0)
                if magic == b"\x0a\x0d\x0d\x0a":
                    rewrite_pcapng(source, target, rewrite)
                    stats["format"] = "pcapng"
                else:
                    rewrite_pcap(source, target, rewrite)
                    stats["format"] = "pcap"
        if pending is not None or file_sha256(pcap) != digest:
            raise RuntimeError("Capture changed or plaintext records do not match its frame count.")
        temporary.replace(path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)
    stats["skipped"] = dict(stats["skipped"])
    return stats


def alphabetic_label(index):
    """Name an output identity A through Z, then AA, AB, and so on."""
    number, name = index + 1, ""
    while number:
        number, remainder = divmod(number - 1, 26)
        name = chr(ord("A") + remainder) + name
    return name


class MacAnonymizer:
    """Keep one in-memory MAC-to-label map for a single text output.

    Apply this after frame ordering and filtering so key batches and storage
    choice do not change labels. Never export the original-address mapping.
    """

    def __init__(self):
        self.labels = {}

    def replace(self, text):
        """Replace every colon/hyphen MAC, including addresses in Info text."""
        def label(match):
            address = match.group().replace(":", "").replace("-", "").lower()
            if address not in self.labels:
                self.labels[address] = alphabetic_label(len(self.labels))
            return self.labels[address]

        return MAC_ADDRESS.sub(label, text)


class SsidAnonymizer:
    """Mask complete displayed SSIDs using byte identities from TShark.

    A quoted SSID can contain literal quotes and even another 'SSID=' string.
    Match the full known value, longest first, rather than a quoted-text regex.
    Labels are assigned only as final, filtered records are written.
    """

    marker = re.compile(r"(?<!\w)SSID=")

    def __init__(self):
        self.labels = {}

    def replace(self, text, ssids):
        candidates = {}
        for value in ssids:
            raw = bytes.fromhex(value)
            for form in (value.lower(), value.upper()):
                candidates["SSID=" + form] = value
            try:
                # Plain brief columns retain literal quotes and backslashes;
                # -T fields applies an additional escaping layer to its text.
                display = raw.decode("utf-8")
                candidates['SSID="' + display + '"'] = value
            except UnicodeDecodeError:
                pass
        candidates = sorted(candidates.items(), key=lambda item: len(item[0]), reverse=True)
        output, offset = [], 0
        while match := self.marker.search(text, offset):
            output.append(text[offset:match.start()])
            wildcard = "SSID=Wildcard (Broadcast)"
            end = match.start() + len(wildcard)
            if text.startswith(wildcard, match.start()) and (end == len(text) or text[end] in " \t\r\n,["):
                output.append(wildcard)
                offset = end
                continue
            for token, value in candidates:
                end = match.start() + len(token)
                if text.startswith(token, match.start()) and (end == len(text) or text[end] in " \t\r\n,["):
                    if value not in self.labels:
                        self.labels[value] = "SSID_" + alphabetic_label(len(self.labels))
                    output.append('SSID="' + self.labels[value] + '"')
                    offset = end
                    break
            else:
                # Never leave part of a customer name in a supposedly masked file.
                raise RuntimeError("Cannot match a displayed SSID to TShark's SSID bytes.")
        output.append(text[offset:])
        return "".join(output)


def write_text(store, path, stream, anonymous=False, *, ssid_anonymizer=None):
    """Write stored records in capture order to a stream or replace a text file.

    Build file output beside its destination and rename it only when complete.
    A caller-supplied stream is written directly and remains open for its owner.
    Return the number of distinct MACs replaced, without returning the mapping.
    """
    anonymizer = MacAnonymizer() if anonymous else None

    def records():
        for body in store.iter_text():
            if ssid_anonymizer is not None:
                body, ssids = json.loads(body)
                # Hide SSIDs before MAC matching: an SSID may itself contain a MAC.
                body = ssid_anonymizer.replace(body, ssids)
            yield anonymizer.replace(body) if anonymizer is not None else body

    if path is None:
        if stream is not None:
            for body in records():
                stream.write(body)
        return len(anonymizer.labels) if anonymizer is not None else 0
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", newline="",
                                         dir=path.parent, prefix=".lf_wifi_decrypt_",
                                         delete=False) as output:
            temporary = Path(output.name)
            for body in records():
                output.write(body)
        temporary.replace(path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)
    return len(anonymizer.labels) if anonymizer is not None else 0


def decrypt_capture(pcap, *, events=(), temporal_keys=(), ssid=None, password=None,
                    key_source="auto", mode="brief", display_filter=None,
                    decrypted_only=False, output=None, report_path=None,
                    tshark="tshark", timeout=120, key_batch_size=64,
                    interfaces=(), resources=(), progress=None, output_stream=None,
                    storage="sqlite", remove_beamforming=False, user_db_prefix=None,
                    decrypted_pcap=None, anonymous=False, anonymous_ssid=False):
    """Decode a capture and return a JSON-compatible verification report.

    Supply an output path for decoded text, or output_stream for a text stream.
    With neither, only verification runs. This function does not print, change
    global logging or exit the caller. Errors raise exceptions. The caller may
    provide progress(dict) to receive stage and batch counts without key values.

    Read every supplied event file, keep all distinct session keys, and scan
    the full capture for each key batch. Packet times are not used to discard
    keys. Missing session keys can therefore leave a partially decoded capture;
    callers should inspect protected_data_remaining as well as verified.

    storage="memory" keeps packet records/text in Python containers and avoids
    SQLite. The default "sqlite" backend limits packet-text RAM usage. Both
    use private, per-call temporary key profiles and clean up on normal Ctrl-C.

    remove_beamforming excludes HE/EHT/VHT compressed beamforming/CQI reports
    from text only. Verification still scans the whole capture. Text timestamps
    use epoch seconds; progress callbacks also receive redacted render commands.

    decrypted_pcap writes all original records and metadata, replacing supported
    decoded CCMP data payloads. It needs TShark Lua and uncompressed pcap/pcapng
    input. Unsupported/unknown frames stay unchanged; inspect the returned
    decrypted_capture counts to distinguish text decoding from capture export.

    anonymous replaces MAC addresses with per-call A, B, ... labels in brief
    packet text. It does not anonymize captures, reports or diagnostic messages.
    anonymous_ssid separately masks displayed SSIDs with SSID_A, SSID_B, ...
    labels. It uses the SSID bytes from the same key pass, including binary
    names and names containing quotes. Wildcard SSIDs remain recognizable.
    """
    pcap = Path(pcap)
    if isinstance(events, (str, Path)):
        events = [events]
    events = [Path(path) for path in events]
    output = Path(output) if output is not None else None
    report_path = Path(report_path) if report_path is not None else None
    decrypted_pcap = Path(decrypted_pcap) if decrypted_pcap is not None else None
    inputs = {path.resolve() for path in [pcap] + events}
    destinations = [path.resolve() for path in [output, report_path, decrypted_pcap] if path is not None]
    if any(path in inputs for path in destinations) or len(destinations) != len(set(destinations)):
        raise ValueError("Output paths must differ from one another and from the inputs.")
    if not pcap.is_file():
        raise ValueError("Capture file does not exist.")
    if mode not in ("brief", "verbose"):
        raise ValueError("Output mode must be brief or verbose.")
    if (anonymous or anonymous_ssid) and mode != "brief":
        raise ValueError("Anonymous output requires brief mode.")
    if timeout <= 0:
        raise ValueError("Timeout must be positive.")
    if not 1 <= key_batch_size <= MAX_KEYS_PER_PASS:
        raise ValueError("Key batch size must be between 1 and 64.")
    if storage not in ("sqlite", "memory"):
        raise ValueError("Storage must be sqlite or memory.")
    valid_user_db_prefix(user_db_prefix)
    # Gather the whole key history. A reconnect does not invalidate earlier
    # keys: earlier frames in this same capture still need them.
    material = load_key_material(events, interfaces, resources)
    warnings = list(material.warnings)
    source, keys = key_entries(material, temporal_keys, key_source, ssid, password)
    batches = [keys[start:start + key_batch_size] for start in range(0, len(keys), key_batch_size)]
    digest = file_sha256(pcap)
    notify = progress or (lambda event: None)
    with temporary_workspace(storage, user_db_prefix) as root:
        store = None
        try:
            store = MemoryFrameStore() if storage == "memory" else SqliteFrameStore(root / "frames.sqlite")
            notify({"stage": "baseline"})
            baseline_env = make_profile(root, "baseline", [])
            # Compare keyed decoding against a clean profile with decryption
            # disabled, including captures that already contain readable data.
            before = scan(tshark, pcap, baseline_env, timeout, store, None, [])
            profiles, tried = {}, 0
            for index, batch in enumerate(batches):
                notify({"stage": "keys", "batch": index + 1, "batches": len(batches)})
                profiles[index] = make_profile(root, f"batch_{index}", batch)
                scan(tshark, pcap, profiles[index], timeout, store, index,
                     [value for _, value in batch])
                tried += 1
                count = store.decoded_count()
                # Stop only after all counted protected data is readable.
                # Otherwise later batches may hold keys for older/newer sessions.
                # Capture export also needs batches holding management-only
                # keys, even when all data was decoded by an earlier batch.
                if decrypted_pcap is None and before["protected_data"] and count == before["protected_data"]:
                    break
            newly_decoded = store.decoded_count(new_only=True)
            after = dict(before)
            after["eapol"] = store.eapol_count()
            after["decoded_protected_llc"] = store.decoded_count()
            protocols = store.protocol_counts()
            examples = store.examples()
            if output is not None or output_stream is not None:
                owners = {0} | store.owners()
                for index in sorted(owners):
                    notify({"stage": "text", "batch": index + 1, "batches": len(batches)})
                    render_batch(tshark, pcap, profiles[index], timeout, store, index, mode,
                                 display_filter, decrypted_only, [value for _, value in batches[index]],
                                 remove_beamforming=remove_beamforming, progress=notify,
                                 anonymous_ssid=anonymous_ssid)
            if decrypted_pcap is not None:
                for index in sorted(profiles):
                    notify({"stage": "capture", "batch": index + 1, "batches": len(batches)})
                    collect_plaintext(tshark, pcap, root, profiles[index], timeout, store, index,
                                      [value for _, value in batches[index]])
            if file_sha256(pcap) != digest:
                raise RuntimeError("Capture changed during decoding; use a completed capture.")
            report = {
                "pcap": str(pcap.resolve()), "sha256": digest,
                "storage": storage,
                "user_db_prefix": user_db_prefix,
                "key_source": source, "key_count": len(keys),
                "key_types": dict(Counter(kind for kind, _ in keys)),
                "key_batch_size": key_batch_size, "key_batches": len(batches),
                "batches_tried": tried, "warnings": warnings,
                "baseline": before, "with_keys": after, "decoded_protocols": protocols,
                "newly_decoded_protected_frames": newly_decoded,
                "example_frame_numbers": examples, "verified": bool(newly_decoded),
                "protected_data_remaining": before["protected_data"] - after["decoded_protected_llc"],
                "verification_scope": "Full capture; newly decoded protected data with LLC versus decryption disabled",
                "output_filter": display_filter, "decrypted_only": decrypted_only,
                "remove_beamforming": bool(remove_beamforming),
                "effective_output_filter": text_filter(display_filter, decrypted_only, remove_beamforming),
                "text_frames_written": store.text_count(),
                "text_reassembly_scope": "Per key batch; cross-batch stream reassembly is not combined",
            }
            report["anonymous"] = bool(anonymous)
            ssid_anonymizer = SsidAnonymizer() if anonymous_ssid else None
            report["anonymous_mac_count"] = write_text(
                store, output, output_stream, anonymous, ssid_anonymizer=ssid_anonymizer)
            report["anonymous_ssid"] = bool(anonymous_ssid)
            report["anonymous_ssid_count"] = len(ssid_anonymizer.labels) if ssid_anonymizer is not None else 0
            if decrypted_pcap is not None:
                capture = write_capture(pcap, decrypted_pcap, store, digest)
                capture["path"] = str(decrypted_pcap.resolve())
                capture["data_frames_left_protected"] = before["protected_data"] - capture["data_frames_decrypted"]
                capture["management_frames_left_protected"] = before["protected_management"] - capture["management_frames_decrypted"]
                capture["frames_left_protected"] = capture["data_frames_left_protected"] + capture["management_frames_left_protected"]
                capture["decoded_not_rewritten"] = newly_decoded - capture["data_frames_decrypted"]
                report["decrypted_capture"] = capture
                report["verified"] = report["verified"] or bool(capture["management_frames_decrypted"])
                report["verification_scope"] += "; capture export also checks TShark's decrypted unicast management bodies"
            if report_path is not None:
                report_path.parent.mkdir(parents=True, exist_ok=True)
                report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
            return report
        finally:
            if store is not None:
                store.close()


def parse_args(argv=None):
    """Parse offline capture inputs and output options for the command line."""
    parser = argparse.ArgumentParser(
        prog="lf_wifi_decrypt.py",
        description=__doc__,
        epilog=("Example: python3 lf_wifi_decrypt.py --pcap capture.pcapng "
                "--events wifi_events.txt --decrypted-only -o decoded.txt\n"
                "Repeat --events for multiple files. Exit codes: 0 = some decryption "
                "verified, 2 = none verified, 1 = processing error."),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--help_summary", action="version",
                        version=("Decode a Wi-Fi capture using all supplied session keys from "
                                 "LANforge Wi-Fi events or supplicant logs. Supports reconnects, "
                                 "multiple stations and brief/verbose TShark text."),
                        help="Show a short script summary and exit")
    parser.add_argument("--pcap", type=Path)
    parser.add_argument("--purge_sqlite", action="store_true",
                        help="Remove recognized abandoned SQLite workspaces from the current temp directory; run only when decoding is idle")
    parser.add_argument("--user-db-prefix", type=valid_user_db_prefix,
                        help="Group temporary workspaces and scope purge to this label; each run still gets a unique directory")
    parser.add_argument("--events", action="append", default=[], type=Path,
                        help="Matching Wi-Fi events or supplicant log; repeat for multiple files")
    parser.add_argument("--tk", action="append", default=[], type=valid_tk,
                        help="Explicit pairwise/group temporal key; repeat for multiple keys")
    parser.add_argument("--ssid")
    parser.add_argument("--password", help="WPA/WPA2-Personal password; WPA3-SAE needs session keys")
    parser.add_argument("--key-source", choices=("auto", "tk", "pmk", "password"), default="auto",
                        help="auto tries all supplied temporal keys, PMKs and password")
    parser.add_argument("--interface", action="append", default=[],
                        help="Keep keys from this interface name; repeat as needed")
    parser.add_argument("--resource", action="append", default=[],
                        help="Keep keys from this resource, e.g. 1.1; requires resource-tagged logs")
    parser.add_argument("--mode", choices=("brief", "verbose"), default="brief")
    parser.add_argument("--anonymous", action="store_true",
                        help="Replace MAC addresses in brief packet text with stable A, B, ... labels")
    parser.add_argument("--anonymous-ssid", action="store_true",
                        help="Replace displayed SSIDs in brief packet text with stable SSID_A, SSID_B, ... labels")
    parser.add_argument("--filter", help="Display filter for text; verification scans the full capture")
    parser.add_argument("--remove_beamforming", action="store_true",
                        help="Exclude HE/EHT/VHT compressed beamforming/CQI reports from text; combines with --filter")
    parser.add_argument("--decrypted-only", action="store_true")
    parser.add_argument("-o", "--output", type=Path, help="Decoded text; default is standard output")
    parser.add_argument("--report", type=Path, help="JSON report; defaults to the text/capture output name plus .json")
    parser.add_argument("--decrypted-pcap", type=Path,
                        help="Save all packets, decrypting supported CCMP data and unicast management bodies; retains MAC addresses and requires TShark Lua")
    parser.add_argument("--wireshark-profile", type=Path,
                        help="Export keys into new AutoDecrypt profile directory/directories; can be used without --pcap")
    parser.add_argument("--profile-template", type=Path,
                        help="Optional Wireshark profile directory or ZIP supplying display settings")
    parser.add_argument("--tshark", default="tshark")
    parser.add_argument("--timeout", type=float, default=120, help="Timeout per TShark invocation")
    parser.add_argument("--key-batch-size", type=int, default=64, help="Keys per pass, from 1 to 64")
    storage_group = parser.add_mutually_exclusive_group()
    storage_group.add_argument("--storage", choices=("sqlite", "memory"),
                               help="Packet/text storage: sqlite on disk (default) or Python memory")
    storage_group.add_argument("--no-sqlite", dest="storage", action="store_const", const="memory",
                               help="Keep packet records and text in Python RAM instead of SQLite")
    parser.set_defaults(storage="sqlite")
    parser.add_argument("--quiet", action="store_true", help="Hide batch progress and TShark render commands")
    args = parser.parse_args(argv)
    if args.purge_sqlite:
        if any([args.pcap, args.events, args.tk, args.ssid, args.password, args.output, args.report, args.decrypted_pcap,
                args.wireshark_profile, args.profile_template]):
            parser.error("Use --purge_sqlite by itself, without capture/key/output arguments.")
    elif args.pcap is None and args.wireshark_profile is None:
        parser.error("--pcap is required for decoding.")
    if args.profile_template and not args.wireshark_profile:
        parser.error("--profile-template requires --wireshark-profile.")
    if args.pcap is None and any([args.output, args.report, args.decrypted_pcap]):
        parser.error("Text, report and capture outputs require --pcap.")
    if args.anonymous and args.mode != "brief":
        parser.error("--anonymous requires --mode brief.")
    if args.anonymous_ssid and args.mode != "brief":
        parser.error("--anonymous-ssid requires --mode brief.")
    if args.output is not None and args.report is None:
        args.report = Path(str(args.output) + ".json")
    elif args.decrypted_pcap is not None and args.report is None:
        args.report = Path(str(args.decrypted_pcap) + ".json")
    return args


def main(argv=None):
    """Adapt the reusable API to CLI progress, text output and exit statuses."""
    args = parse_args(argv)

    # Keep progress on stderr so stdout remains usable as decoded packet text.
    def progress(event):
        if args.quiet:
            return
        if event["stage"] == "keys":
            print(f"Checking key batch {event['batch']}/{event['batches']}", file=sys.stderr)
        elif event["stage"] == "command":
            print("tshark command: " + event["command"], file=sys.stderr)
        elif event["stage"] == "capture":
            print(f"Exporting capture payloads from key batch {event['batch']}/{event['batches']}", file=sys.stderr)

    try:
        if args.purge_sqlite:
            result = purge_sqlite_workspaces(user_db_prefix=args.user_db_prefix)
            print(f"Removed {len(result['removed'])} SQLite workspace(s) from {result['temp_root']}. "
                  f"Skipped {len(result['skipped'])} unrecognized or non-SQLite workspace(s).")
            return 0
        if args.wireshark_profile:
            profile = export_wireshark_profiles(
                args.wireshark_profile, load_key_material(args.events, args.interface, args.resource),
                temporal_keys=args.tk, template=args.profile_template, key_source=args.key_source,
                ssid=args.ssid, password=args.password, key_batch_size=args.key_batch_size)
            print(f"Exported {len(profile['profiles'])} Wireshark profile(s) to {profile['directory']}.", file=sys.stderr)
            if args.pcap is None:
                for warning in profile["warnings"]:
                    print("Warning: " + warning, file=sys.stderr)
                return 0
        report = decrypt_capture(
            args.pcap, events=args.events, temporal_keys=args.tk, ssid=args.ssid,
            password=args.password, key_source=args.key_source, mode=args.mode,
            display_filter=args.filter, decrypted_only=args.decrypted_only,
            output=args.output, report_path=args.report, tshark=args.tshark,
            timeout=args.timeout, key_batch_size=args.key_batch_size,
            interfaces=args.interface, resources=args.resource, progress=progress,
            output_stream=sys.stdout if args.output is None else None,
            storage=args.storage,
            remove_beamforming=args.remove_beamforming,
            user_db_prefix=args.user_db_prefix,
            decrypted_pcap=args.decrypted_pcap,
            anonymous=args.anonymous,
            anonymous_ssid=args.anonymous_ssid,
        )
        for warning in report["warnings"][:20]:
            print("Warning: " + warning, file=sys.stderr)
        if len(report["warnings"]) > 20:
            print(f"{len(report['warnings']) - 20} more warnings are in the report.", file=sys.stderr)
        print(f"Newly decoded protected data frames: {report['newly_decoded_protected_frames']}. "
              f"Still undecoded: {report['protected_data_remaining']}.", file=sys.stderr)
        if "decrypted_capture" in report:
            capture = report["decrypted_capture"]
            print(f"Capture: {capture['data_frames_decrypted']} data and "
                  f"{capture['management_frames_decrypted']} management frames rewritten; "
                  f"{capture['frames_left_protected']} protected frames left. "
                  f"All {capture['frames_written']} packets retained.", file=sys.stderr)
        return 0 if report["verified"] else 2
    except KeyboardInterrupt:
        print("Interrupted.", file=sys.stderr)
        return 130
    except (OSError, ValueError, RuntimeError, sqlite3.Error, subprocess.TimeoutExpired) as exc:
        message = "TShark timed out; increase --timeout if needed." if isinstance(exc, subprocess.TimeoutExpired) else str(exc)
        print("Error: " + message, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
