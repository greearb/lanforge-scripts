# Decode Wi-Fi captures from key events

`lf_wifi_decrypt.py` reads matching LANforge Wi-Fi events or supplicant logs
and runs TShark to produce brief or verbose text. It also writes a JSON report
showing whether protected data frames actually decoded. The input capture is
left unchanged. Python 3.8+ and TShark with the `tk` key type are required.

From the `py-scripts` directory:

```sh
python3 lf_wifi_decrypt.py --pcap capture.pcapng --events wifi_events.txt -o decoded.txt
python3 lf_wifi_decrypt.py --pcap capture.pcapng --events wifi_events.txt --mode verbose --decrypted-only -o details.txt
python3 lf_wifi_decrypt.py --pcap capture.pcapng --events resource1.txt --events resource2.txt -o combined.txt
```

To use a job-specific cache label, save a decrypted capture and mask MACs in
brief text in the same run:

```sh
python3 lf_wifi_decrypt.py --pcap capture.pcapng --events wifi_events.txt --user-db-prefix overnight --decrypted-pcap decoded.pcapng --anonymous -o summary.txt
```

`--anonymous` applies to the text only. The saved capture retains the original
MAC addresses and Wi-Fi/radiotap headers. Text filters, including
`--remove_beamforming`, do not remove packets from the saved capture.

The report defaults to `OUTPUT.json`. Exit status is 0 when some new
decryption is verified, 2 when none is verified, and 1 on a processing error.
Check `protected_data_remaining` to distinguish partial from complete decoding.
The report covers the whole capture even when `--filter` narrows the text.

## Text display and beamforming reports

The time column uses epoch seconds. Brief output also includes frequency/channel,
RSSI in dBm, the Action category and EHT/HE/VHT action values when present in
the packet. Missing radio metadata or action fields leave those columns empty.

Use `--remove_beamforming` to hide HE/EHT/VHT compressed beamforming/CQI
reports in either brief or verbose text:

```sh
python3 lf_wifi_decrypt.py --pcap capture.pcapng --events wifi_events.txt --remove_beamforming -o decoded.txt
python3 lf_wifi_decrypt.py --pcap capture.pcapng --events wifi_events.txt --remove_beamforming --filter 'wlan.fc.type == 0' --mode verbose -o management.txt
```

The option adds `!(wlan.eht.action == 0 || wlan.he.action == 0 || wlan.vht.action == 0)`
and combines it with the caller's `--filter` and `--decrypted-only` using AND.
These reports use category-specific action fields; `wlan.fixed.action_code`
does not identify them. This option does not remove HT feedback, sounding
triggers or every other beamforming-related frame. Verification/decryption
counts still cover the complete input capture. The report records the requested
filter, `remove_beamforming` and the actual `effective_output_filter`.

The CLI prints quoted TShark text-render commands to stderr, with key values
redacted. `--quiet` hides those commands and batch progress; warnings and the
final summary remain. Imported callers receive commands through the optional
progress callback and control their own logging. Python callers select this
filter with `remove_beamforming=True` in `decrypt_capture()`.

## Anonymous brief output

Use `--anonymous` to replace MAC addresses in brief packet text with labels:

```sh
python3 lf_wifi_decrypt.py --pcap capture.pcapng --events wifi_events.txt --anonymous -o anonymous.txt
python3 lf_wifi_decrypt.py --pcap capture.pcapng --events wifi_events.txt --anonymous --remove_beamforming --no-sqlite -o anonymous.txt
```

The first MAC in the final filtered output becomes `A`, the next becomes `B`,
and repeated addresses keep their label, including inside the Info column.
After `Z`, labels continue as `AA`, `AB`, and so on. Matching ignores case and
accepts six hex byte pairs separated by colons or hyphens; both forms of the
same address share a label. Broadcast and multicast addresses are replaced too.
Short hex values and IPv6 addresses are left alone.

One mapping is kept in RAM for the current output and discarded afterward.
Both storage modes assign labels in capture order, after filtering and key-batch
deduplication. A new call starts again at `A`; changing the filter can change
the labels. Reports record `anonymous` and `anonymous_mac_count`, without
exporting the original-address mapping. Python callers use `anonymous=True`.
Combining this option with `--mode verbose` is rejected.

This masks MAC addresses in packet text only. It leaves input captures/events,
IP addresses, SSIDs and payload text unchanged. JSON reports and diagnostic
messages are not anonymized; review those separately before sharing.

To mask customer names in the displayed SSID fields, use `--anonymous-ssid`:

```sh
python3 lf_wifi_decrypt.py --pcap capture.pcapng --events wifi_events.txt --anonymous-ssid -o ssids.txt
python3 lf_wifi_decrypt.py --pcap capture.pcapng --events wifi_events.txt --anonymous --anonymous-ssid -o anonymous.txt
```

This option works independently of MAC masking. Names become `SSID_A`,
`SSID_B`, and so on, with case-sensitive byte identities and one mapping per
output. Wildcard/broadcast SSIDs stay recognizable. Labels are assigned in
the final filtered capture order, including across key batches and reconnects.

TShark can print literal quotes inside an SSID, and binary names as hex.
The script reads SSID bytes from the same key pass to identify the complete
displayed value. It adds one metadata pass per rendered batch, using the
selected RAM or temporary-file buffers. No Lua support is needed for SSID
masking. An unrecognized display format stops output instead of leaving part
of a name visible; file output retains the previous completed file on error.

Python callers use `anonymous_ssid=True`. Reports contain `anonymous_ssid`
and `anonymous_ssid_count`, without the original-name mapping. Both masking
options currently require brief mode. Verbose masking is a future follow-up.
They apply only to packet text: captures, Wireshark profiles, JSON reports,
diagnostics, IP addresses and arbitrary payload strings retain their data.

## Storage and cleanup

By default `--storage sqlite` keeps frame metadata and decoded text in an
on-disk SQLite database. Use `--storage memory` or `--no-sqlite` to keep those
records and TShark packet-output buffers in Python RAM, without opening SQLite:

```sh
python3 lf_wifi_decrypt.py --pcap capture.pcapng --events wifi_events.txt --no-sqlite -o decoded.txt
```

Both backends preserve the same frame ordering and deduplication. Memory use
grows with the retained records and text in RAM mode, particularly for verbose
output. Temporary TShark key profiles are still written in a private per-run
directory; the user's Wireshark profile is left alone. The report records the
selected `storage` backend.

Each call creates a fresh temporary workspace; earlier databases are never
reopened. On normal completion, processing errors, timeouts or Ctrl-C, the
script stops and waits for any active TShark child, closes its storage/buffers,
then removes its own temporary directory, including the SQLite database and
key profiles. Interrupted text-file writes remove the partial temporary file
and preserve any earlier completed output at the requested destination.

Concurrent calls use separate workspaces and databases. Give each call distinct
output/report filenames too. Startup never reuses old DB rows or removes another
run's cache.

Forced termination such as SIGKILL or power loss can leave temporary files.
When decoding is idle, remove recognized abandoned SQLite workspaces with:

```sh
python3 lf_wifi_decrypt.py --purge_sqlite
```

No capture or key file is needed. The command scans the current account's temporary directory
(`tempfile.gettempdir()`), using the `lf_wifi_decrypt_` prefix, account marker
and expected cache layout. It removes the database/sidecars and temporary key
profiles together; requested output files are outside this scope. Unknown
contents, other accounts and links/junctions are left alone.

Each new run holds an OS file lock. If a recognized SQLite workspace is busy,
purge stops before deleting any candidates. Older versions did not hold these
locks: make sure those decoders and any leftover TShark children have stopped
before purging. Old unmarked caches are recognized by their SQLite header and
layout on Unix, with UID ownership checks. Unmarked Windows caches are skipped;
review those manually. RAM-mode workspaces are outside this SQLite purge.

Use `--user-db-prefix NAME` to keep one automation job's caches separate from
another job running under the same account. The label scopes cleanup, while a
random suffix still gives every concurrent call its own directory and DB:

```sh
python3 lf_wifi_decrypt.py --pcap capture.pcapng --events wifi_events.txt --user-db-prefix overnight -o decoded.txt
python3 lf_wifi_decrypt.py --purge_sqlite --user-db-prefix overnight
```

The second command only considers caches whose marker has the exact
`overnight` label. An active job with a different label does not block this
cleanup; an active SQLite job with the same label does. With no label, purge
only considers the default, unnamed group. Labels use 1-64 letters, digits,
underscores or hyphens and start with a letter or digit; they are not paths.
Python callers use `user_db_prefix="overnight"` with `decrypt_capture` or
`purge_sqlite_workspaces`. This option works with both storage backends; the
SQLite purge continues to skip RAM workspaces.

## Reconnects in one capture

The same station can reconnect many times, and many stations can share one
capture. Supply the event history covering all those connections and group
rekeys. Every distinct TK/GTK is retained; a new connection does not replace
the keys needed by earlier frames. Captured EAPOL is optional when matching
temporal keys are available.

Event timestamps are not used to select packet ranges. TShark tries the key
candidates against the encrypted frames, so different log and capture clock
offsets do not discard otherwise usable keys. Event times alone cannot decrypt
traffic: the events must contain the required key values. Missing keys can
leave some sessions readable and others encrypted; check the remaining count.

Decoded text keeps original capture frame numbers. Verbose output includes
802.11 addresses for packet inspection. The JSON report gives capture-wide
counts, not an exact frame-to-key or reconnect-session map. Internally a frame
belongs to its first successful key batch; that batch may contain several
stations and sessions. Shared GTKs also do not identify a unique station.

Each key batch scans the full capture. For large completed files, allow enough
disk space for temporary output and raise the per-process `--timeout` if
needed. Capture duration alone is not a key-selection limit.

## Many stations and rekeys

The reader accepts raw INFO events, LANforge exports, quoted `wifi_event`
records from btbits, and the supported supplicant hexdump formats. Repeated
keys are deduplicated; different connection and group-rekey keys are retained.
Repeat `--events` for multiple files. Optional `--interface sta0000` and
`--resource 1.1` select log records; resource selection requires tagged logs.

[Wireshark supports 64 configured Wi-Fi keys per pass](https://www.wireshark.org/docs/wsug_html/).
The script handles larger sets in batches of up to 64, combines successful
frame results, and writes each frame once in capture order. More batches mean
more capture scans. Text protocol/stream reassembly is limited to the keys in
each pass; it is not combined across batches. `--key-batch-size` can reduce
the batch size. A temporary private configuration holds each key table; the
script does not change the user's Wireshark profile or place keys in TShark's
arguments or its JSON report.

## Key sources

MLO supplicant records beginning `MLO link[N]: RSN: received GTK in pairwise
handshake` include a seven-byte prefix: one key/link-info byte and a six-byte
packet number. The parser removes that prefix and retains each distinct
16- or 32-byte GTK, checking the declared length, reserved bit and link ID.
Legacy GTK records keep their existing two-byte-prefix handling. Recognizing
keys from an MLO log does not verify MLO packet decryption; that also depends
on the capture and the installed TShark.

The default `--key-source auto` tries all supplied TK/GTK values, PMKs and an
optional SSID/password. Use `--key-source tk`, `pmk` or `password` to select one.
For example:

```sh
python3 lf_wifi_decrypt.py --pcap capture.pcapng --events wifi_events.txt --key-source tk -o decoded.txt
python3 lf_wifi_decrypt.py --pcap capture.pcapng --ssid LabSSID --password LabPassword -o decoded.txt
```

With no captured four-way handshake, matching TK/GTK events are needed.
A password alone does not decrypt WPA3-SAE; use session keys. Legacy PTK
extraction is restricted to a confirmed 48-byte CCMP layout. Other PTK layouts
are skipped with a warning rather than guessed; direct TK events are preferred.
IGTK/BIGTK are not treated as data-decryption keys. Authentication/cipher support
ultimately depends on the installed TShark. Text verification uses protected
data with LLC; protected management-frame verification is outside its scope.

## Save a decrypted capture

Add `--decrypted-pcap OUTPUT` to save a second capture that keeps every original
packet in order, with original timestamps, interface information and radio/MAC
headers. Supported decoded data and unicast PMF management frames get plaintext payloads and a cleared
Protected flag. FCS is recalculated when present. Other packet records are
copied unchanged. Capture output always retains every input packet, independent
of the text filters.

```sh
python3 lf_wifi_decrypt.py --pcap capture.pcapng --events wifi_events.txt --decrypted-pcap decoded.pcapng -o decoded.txt
```

This needs a TShark build with Lua enabled and uncompressed pcap or pcapng
input. The output keeps the input file format, including pcap timestamp
precision and pcapng sections/interfaces. SQLite mode spools the extra export
pass to disk; memory mode keeps it in RAM. Temporary key profiles and the Lua
helper are removed with the workspace.

The writer handles complete decrypted CCMP-family data and unicast management
bodies exposed by TShark. Matching station/session TKs can decrypt unicast PMF
without captured EAPOL, just as they can decrypt unicast data. Group management
uses BIP integrity protection rather than payload encryption; IGTK/BIGTK MIC
verification is not implemented here, and those packets stay unchanged.

Frames with unknown keys, fragments and layouts the writer cannot validate
stay unchanged. This includes captures where a driver removed crypto headers
but left the Protected flag set; the script does not guess missing headers.
The report's `decrypted_capture` section gives total packets, rewritten data
and management counts, and separate counts still protected. All key batches
are tried when saving a capture, including batches needed only by management
frames. `decoded_not_rewritten` identifies text-decodable data frames that were
not safe to rewrite. Hash options describing the original ciphertext are
removed from rewritten packet records; packet comments and other options stay.

The output is written atomically. Errors or normal Ctrl-C remove the partial
file and preserve an earlier completed output. The input capture is left alone.
The JSON report defaults to the text output name plus `.json`, or the capture
output name plus `.json` when only a capture filename is supplied.

## Python callers

Add `py-scripts` to the caller's module search path, then:

```python
from lf_wifi_decrypt import decrypt_capture

report = decrypt_capture(
    "capture.pcapng",
    events=["wifi_events.txt"],
    output="decoded.txt",
    report_path="decoded.json",
    mode="brief",
    storage="memory",  # Omit to use the default on-disk SQLite store.
)
```

The function returns the report, raises exceptions on processing errors, and
does not print or exit the caller. Omit `output` for verification only. A
`progress` callback can receive stage/batch counts. A btserver/GUI caller may
also invoke the CLI and read its exit status and JSON report; GUI integration
is not included here.

Run the standalone tests from the repository root:

```sh
python3 -m unittest discover -s py-scripts/tests -p 'test_lf_wifi_decrypt*.py' -v
```

## MLO keys

MLO pairwise decryption needs the TK and both AP/station MLD addresses. A
link's over-the-air MAC addresses are not substitutes for the MLD addresses.
The versioned `CTRL-EVENT-WIFI-KEY` INFO events bind these fields together.
GTK events also carry the link ID, key index and packet number. Repeated
connections and rekeys retain all distinct candidates, including different
MLD pairs using the same raw key value.

Older supplicant debug logs are accepted too: MLO GTK metadata is removed,
and explicitly interface-labelled MLD records can qualify the TK. Unlabelled
interleaved lines are never assigned to whichever station appeared last.
Events from the original flat key logger may lack the MLD context; collect
the new events or supply it explicitly:

```sh
python3 lf_wifi_decrypt.py --pcap capture.pcapng --tk TK_HEX:AP_MLD_12_HEX:STA_MLD_12_HEX -o decoded.txt
```

This needs a TShark build accepting `TK:AP_MLD_MAC:STA_MLD_MAC` temporal keys.
Some older builds reject that format but return exit status zero. The script
treats their key-table load error as a processing failure. A version number
alone is not a reliable feature check for development/vendor builds.

## Export a Wireshark profile

Export keys alone, or add these options to a normal capture-decoding command:

```sh
python3 lf_wifi_decrypt.py --events wifi_events.txt --wireshark-profile profiles
python3 lf_wifi_decrypt.py --events supplicant.log --wireshark-profile profiles --profile-template LANforgeWiFi.zip
```

The output directory must be new. Copy its `AutoDecrypt` subdirectory into
Wireshark's personal `profiles` directory and select that profile before
opening the capture. For more than 64 keys, numbered profiles contain successive
batches; each profile covers only its own batch. The decoder itself combines
results from all batches. MLO-qualified keys require a capable Wireshark build
as well as a capable TShark build.

The template supplies preferences, colors, display-filter buttons, decode-as
settings and graphs. History, extcap configuration and executable files are
excluded. Existing profiles are never overwritten. These exported profiles
contain session secrets and persist until removed by the caller; temporary
SQLite cleanup does not remove them. Profile-only export returns 0 when files
were saved; it does not claim capture decryption was verified.

## Read key material in another tool

The parser can be used without TShark, SQLite, a capture or LANforge services:

```python
from lf_wifi_decrypt import load_key_material, key_entries

material = load_key_material(["wifi_events.txt"])
for record in material.records:
    metadata = record.as_dict()  # Key bytes omitted by default.
    if record.key_type == "IGTK":
        # A trusted caller can access record.key for its own implementation.
        pass
source, candidates = key_entries(material)
```

Records retain interface/resource, cipher, key/link IDs, MLD addresses and
packet-number bytes when present. Legacy records leave unavailable fields
empty. `as_dict(include_keys=True)` explicitly includes secrets. Packet-number
bytes are logged snapshots, not a live transmit counter or replay-state service.
IGTK/BIGTK are exposed as integrity keys but are excluded from TShark's data-key
table. No frame-construction, injection or Frame Generator dependency is added.
