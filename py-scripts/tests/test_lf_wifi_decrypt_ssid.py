"""Check complete SSID masking, including literal quotes and binary names."""
import contextlib
import importlib.util
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch


MODULE = Path(__file__).resolve().parents[1] / "lf_wifi_decrypt.py"
spec = importlib.util.spec_from_file_location("decoder_ssid", MODULE)
wd = importlib.util.module_from_spec(spec)
spec.loader.exec_module(wd)

NAMES = [b"CustomerXYZ", b'Customer"Office', b"CustomerXYZ"]
PACKETS = ('1 02:00:00:00:00:01 -> 02:00:00:00:00:02 SSID="CustomerXYZ"\n'
           '2 02:00:00:00:00:02 -> ff:ff:ff:ff:ff:ff SSID="Customer"Office"\n'
           '3 ff:ff:ff:ff:ff:ff -> 02:00:00:00:00:01 SSID="CustomerXYZ"\n')
MASKED = ('1 A -> B SSID="SSID_A"\n'
          '2 B -> C SSID="SSID_B"\n'
          '3 C -> A SSID="SSID_A"\n')


def packets(command, env, timeout, secrets, output):
    profile = Path(env["WIRESHARK_CONFIG_DIR"]).name
    if "wlan.ssid" in command:
        for number, name in enumerate(NAMES, 1):
            # Metadata from a non-owning batch must not assign any labels.
            if (number == 1 and profile == "batch_0") or (number == 3 and profile == "batch_1"):
                name = b"NotTheOwner"
            output.write(f"{number}\t{name.hex()}\n")
    elif "-T" in command:
        for number in (1, 2, 3):
            readable = number == 2 or (profile != "baseline" and (number == 3 or profile == "batch_1"))
            chain = "wlan:llc:ip" if readable else "wlan:data"
            output.write(f"{number}\t{chain}\t{int(number != 2)}\t2\t02:00:00:00:00:01\n")
    else:
        output.write(PACKETS)


class SsidTest(unittest.TestCase):
    def test_quotes_nested_markers_and_overlapping_names(self):
        mask = wd.SsidAnonymizer()
        names = [b"A", b'A, SSID="B"', b'Customer"Office']
        text = 'SSID="A", SSID="A, SSID="B"", SSID="Customer"Office"[Malformed Packet]\n'
        self.assertEqual(mask.replace(text, [name.hex() for name in names]),
                         'SSID="SSID_A", SSID="SSID_B", SSID="SSID_C"[Malformed Packet]\n')
        self.assertEqual(mask.replace('SSID="Customer"Office"', [names[2].hex()]), 'SSID="SSID_C"')

    def test_binary_unicode_backslashes_and_case_sensitive_identities(self):
        mask = wd.SsidAnonymizer()
        cases = [
            (b"\x00\xff", "SSID=00ff", 'SSID="SSID_A"'),
            (b"00ff", 'SSID="00ff"', 'SSID="SSID_B"'),
            ("Café".encode(), 'SSID="Café"', 'SSID="SSID_C"'),
            (b"Customer\\Office", 'SSID="Customer\\Office"', 'SSID="SSID_D"'),
            (b"Customer\\\\Office", r'SSID="Customer\\Office"', 'SSID="SSID_E"'),
            (b"customer", 'SSID="customer"', 'SSID="SSID_F"'),
            (b"Customer", 'SSID="Customer"', 'SSID="SSID_G"'),
        ]
        for raw, text, expected in cases:
            with self.subTest(raw=raw):
                self.assertEqual(mask.replace(text, [raw.hex()]), expected)

    def test_wildcard_non_ssid_fields_and_label_rollover(self):
        mask = wd.SsidAnonymizer()
        text = "BSSID=02:00:00:00:00:01 SSID=Wildcard (Broadcast) 192.0.2.1\n"
        self.assertEqual(mask.replace(text, []), text)
        self.assertEqual(mask.labels, {})
        for index in range(28):
            name = f"Customer{index}"
            result = mask.replace(f'SSID="{name}"', [name.encode().hex()])
        self.assertEqual(result, 'SSID="SSID_AB"')

    def test_unknown_display_is_rejected_without_echoing_name(self):
        with self.assertRaisesRegex(RuntimeError, "Cannot match a displayed SSID") as error:
            wd.SsidAnonymizer().replace('SSID="UnrecognizedCustomer"', [])
        self.assertNotIn("UnrecognizedCustomer", str(error.exception))

    def test_metadata_validation_and_deduplication(self):
        values = list(wd.ssid_records(io.StringIO("1\t4141,4141\n2\t<MISSING>\n3\t\n")))
        self.assertEqual(values, [(1, ["4141"]), (2, []), (3, [])])
        for text in ("2\t41\n1\t42\n", "1\t41\n1\t42\n", "x\t41\n", "1\t4\n", "1\tCustomer\n"):
            with self.subTest(text=text), self.assertRaises(RuntimeError):
                list(wd.ssid_records(io.StringIO(text)))

    def test_both_stores_files_and_stdout_keep_capture_order(self):
        for storage in ("memory", "sqlite"):
            for to_file in (False, True):
                with self.subTest(storage=storage, to_file=to_file), tempfile.TemporaryDirectory() as directory:
                    root = Path(directory)
                    source, output = root / "input.pcap", root / "output.txt"
                    source.write_bytes(b"synthetic capture")
                    stream = io.StringIO()
                    with patch.object(wd, "run_checked", side_effect=packets):
                        report = wd.decrypt_capture(
                            source, temporal_keys=["11" * 16, "22" * 16], key_batch_size=1,
                            storage=storage, anonymous=True, anonymous_ssid=True,
                            output=output if to_file else None, output_stream=None if to_file else stream)
                    text = output.read_text(encoding="utf-8") if to_file else stream.getvalue()
                    self.assertEqual(text, MASKED)
                    self.assertEqual(report["anonymous_ssid_count"], 2)
                    self.assertEqual(report["anonymous_mac_count"], 3)
                    self.assertTrue(report["anonymous_ssid"])
                    self.assertEqual(report["newly_decoded_protected_frames"], 2)
                    self.assertNotIn("Customer", json.dumps(report))
                    self.assertEqual(source.read_bytes(), b"synthetic capture")

    def test_ssid_only_and_per_call_reset(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "input.pcap"
            source.touch()
            for _ in range(2):
                stream = io.StringIO()
                with patch.object(wd, "run_checked", side_effect=packets):
                    report = wd.decrypt_capture(source, temporal_keys=["11" * 16, "22" * 16],
                                                key_batch_size=1, storage="memory", anonymous_ssid=True,
                                                output_stream=stream)
                self.assertIn("02:00:00:00:00:01", stream.getvalue())
                self.assertIn('SSID="SSID_A"', stream.getvalue())
                self.assertNotIn("Customer", stream.getvalue())
                self.assertEqual(report["anonymous_mac_count"], 0)

    def test_ssid_is_hidden_before_mac_matching_and_only_output_assigns_labels(self):
        raw = b"02:00:00:00:00:03"
        body = '2085 02:00:00:00:00:01 -> 02:00:00:00:00:02 SSID="02:00:00:00:00:03"\n'
        with contextlib.closing(wd.MemoryFrameStore()) as store:
            store.add_output(2085, json.dumps([body, [raw.hex()]]), 0)
            output, mask = io.StringIO(), wd.SsidAnonymizer()
            count = wd.write_text(store, None, output, anonymous=True, ssid_anonymizer=mask)
            self.assertEqual(output.getvalue(), '2085 A -> B SSID="SSID_A"\n')
            self.assertEqual(count, 2)
            self.assertEqual(len(mask.labels), 1)

    def test_failure_preserves_previous_file_and_removes_partial_output(self):
        with tempfile.TemporaryDirectory() as directory, contextlib.closing(wd.MemoryFrameStore()) as store:
            output = Path(directory) / "output.txt"
            output.write_text("previous completed output\n", encoding="utf-8")
            store.add_output(1, json.dumps(['1 SSID="CustomerXYZ"\n', [NAMES[0].hex()]]), 0)
            store.add_output(2, json.dumps(['2 SSID="UnrecognizedCustomer"\n', []]), 0)
            with self.assertRaises(RuntimeError):
                wd.write_text(store, output, None, ssid_anonymizer=wd.SsidAnonymizer())
            self.assertEqual(output.read_text(), "previous completed output\n")
            self.assertEqual(list(Path(directory).iterdir()), [output])

    def test_metadata_error_or_interrupt_cleans_both_storage_modes(self):
        for storage in ("memory", "sqlite"):
            for exception in (RuntimeError, KeyboardInterrupt):
                with self.subTest(storage=storage, exception=exception), tempfile.TemporaryDirectory() as directory:
                    root = Path(directory)
                    source, output, cache = root / "input.pcap", root / "output.txt", root / "cache"
                    source.write_bytes(b"synthetic capture")
                    output.write_text("previous completed output\n", encoding="utf-8")
                    cache.mkdir()

                    def interrupted(command, env, timeout, secrets, target):
                        if "wlan.ssid" in command:
                            raise exception("synthetic metadata interruption")
                        packets(command, env, timeout, secrets, target)

                    with patch.object(wd.tempfile, "gettempdir", return_value=str(cache)), \
                            patch.object(wd, "run_checked", side_effect=interrupted):
                        with self.assertRaises(exception):
                            wd.decrypt_capture(source, temporal_keys=["11" * 16], storage=storage,
                                               anonymous_ssid=True, output=output)
                    self.assertEqual(list(cache.iterdir()), [])
                    self.assertEqual(output.read_text(), "previous completed output\n")

    def test_cli_option_reaches_api_and_verbose_is_rejected(self):
        self.assertFalse(wd.parse_args(["--pcap", "input"]).anonymous_ssid)
        self.assertTrue(wd.parse_args(["--pcap", "input", "--anonymous-ssid"]).anonymous_ssid)
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "input.pcap"
            source.touch()
            stdout = io.StringIO()
            with patch.object(wd, "run_checked", side_effect=packets), \
                    contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(io.StringIO()):
                status = wd.main(["--pcap", str(source), "--tk", "11" * 16, "--tk", "22" * 16,
                                  "--key-batch-size", "1", "--anonymous", "--anonymous-ssid", "--no-sqlite", "--quiet"])
            self.assertEqual(status, 0)
            self.assertEqual(stdout.getvalue(), MASKED)
            with patch.object(wd, "run_checked") as run:
                with self.assertRaisesRegex(ValueError, "Anonymous output requires brief mode"):
                    wd.decrypt_capture(source, anonymous_ssid=True, mode="verbose")
                run.assert_not_called()
        with contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit):
                wd.parse_args(["--pcap", "input", "--anonymous-ssid", "--mode", "verbose"])


if __name__ == "__main__":
    if sys.argv[1:] == ["--help_summary"]:
        print("Check complete brief-text SSID masking, identity order and storage parity.")
    else:
        unittest.main()
