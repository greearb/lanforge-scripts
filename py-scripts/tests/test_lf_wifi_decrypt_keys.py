"""Structured key events and passive Wireshark profile export (synthetic keys)."""
import argparse
import csv
import importlib.util
import io
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile

spec = importlib.util.spec_from_file_location("lf_wifi_decrypt_keys", Path(__file__).resolve().parents[1] / "lf_wifi_decrypt.py")
wd = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = wd
spec.loader.exec_module(wd)


def event(kind="TK", key="aa" * 16, link=-1, index=0, cipher="CCMP", sta="02:00:00:00:00:02"):
    return (f"1.1: IFNAME=sta0 <3>CTRL-EVENT-WIFI-KEY version=1 type={kind} cipher={cipher} "
            f"key_id={index} link_id={link} ap_mld=02:00:00:00:00:01 sta_mld={sta} key={key} pn=-")


class KeyMaterialTest(unittest.TestCase):
    def test_installed_events_keep_mld_and_integrity_context(self):
        text = "\n".join([event(), event("GTK", "bb" * 16, 2, 1),
                          event("IGTK", "cc" * 32, 2, 4, "BIP-GMAC-256"),
                          event("BIGTK", "dd" * 16, 2, 6, "AES-128-CMAC")])
        material = wd.parse_key_material(text)
        self.assertEqual(material.warnings, ())
        self.assertEqual(len(material.records), 4)
        self.assertEqual(material.records[1].link_id, 2)
        self.assertNotIn("aa" * 16, repr(material))
        self.assertNotIn("key", material.as_dict()["records"][0])
        self.assertEqual(material.as_dict(True)["records"][0]["key"], "aa" * 16)
        self.assertEqual(wd.key_entries(material)[1], [
            ("tk", "aa" * 16 + ":020000000001:020000000002"), ("tk", "bb" * 16)])

    def test_interleaved_reconnects_keep_every_scoped_key(self):
        text = "\n".join([event(), event(sta="02:00:00:00:00:03").replace("sta0", "sta1"),
                          event(key="ee" * 16), event()])
        material = wd.parse_key_material(text)
        self.assertEqual(len(material.records), 3)
        self.assertEqual(len(wd.key_entries(material)[1]), 3)
        self.assertEqual(len(wd.parse_key_material(text, interfaces=["sta1"]).records), 1)
        self.assertEqual(len(wd.parse_key_material(text, resources=["1.2"]).records), 0)

    def test_malformed_event_warns_without_exposing_key(self):
        for text in [event().replace("version=1", "version=2"), event(link=0),
                     event().replace("pn=-", "pn=oops"), event().replace("key_id=0", "key_id=9"),
                     event().replace("sta_mld=02", "sta_mld=03"), event()+" type=TK",
                     event(cipher="TKIP"), event(key="ab" * 15)]:
            with self.subTest(text=text[:60]):
                material = wd.parse_key_material(text)
                self.assertEqual(material.records, ())
                self.assertEqual(len(material.warnings), 1)
                self.assertNotIn("aa" * 16, str(material.warnings))

    def test_old_debug_context_does_not_cross_stations(self):
        text = ("1.0: MLME event on sta0(02:00:00:00:00:02)\n"
                "1.1: sta0: MLO: mld-addr: 02:00:00:00:00:01\n"
                f"1.2: sta1: WPA: TK {'bb' * 16}\n1.3: sta0: WPA: TK {'aa' * 16}\n"
                f"1.4: sta0: CTRL-EVENT-DISCONNECTED\n1.5: sta0: WPA: TK {'cc' * 16}")
        values = [v for _, v in wd.key_entries(wd.parse_key_material(text))[1]]
        self.assertEqual(values, ["bb" * 16, "aa" * 16 + ":020000000001:020000000002", "cc" * 16])

    def test_quoted_wifi_event_wrapper(self):
        text = "wifi_event 'sta0' x y '" + event().split("<3>")[1] + "'"
        self.assertEqual(wd.parse_key_material(text, interfaces=["sta0"]).records[0].interface, "sta0")

    def test_legacy_mlo_integrity_kde_retains_link_and_pn(self):
        kde = bytes.fromhex("dd1d000fac11040001020304050620" + "cc" * 16)
        text = f"IFNAME=sta0 RSN: Link ID 2 - MLO IGTK KDE in EAPOL-Key - hexdump(len=31): {kde.hex(' ')}"
        material = wd.parse_key_material(text)
        self.assertFalse(material.warnings)
        record = material.records[0]
        self.assertEqual((record.key_type, record.key, record.link_id, record.key_id, record.packet_number),
                         ("IGTK", "cc" * 16, 2, 4, "010203040506"))
        self.assertEqual(wd.parse_key_material(text.replace("Link ID 2", "Link ID 1")).records, ())

    def test_qualified_cli_key(self):
        good = "ab" * 16 + ":020000000001:020000000002"
        self.assertEqual(wd.valid_tk(good.upper()), good)
        for bad in [good+":00", good.replace("020000000001", "030000000001")]:
            with self.assertRaises(argparse.ArgumentTypeError):
                wd.valid_tk(bad)

    def test_zero_exit_key_table_error_is_not_success(self):
        key = "ab" * 16
        process = unittest.mock.MagicMock()
        process.__enter__.return_value = process
        process.communicate.return_value = ("", "Error loading table 'WEP and WPA Decryption Keys': " + key)
        process.returncode = 0
        with patch.object(wd.subprocess, "Popen", return_value=process):
            with self.assertRaises(RuntimeError) as error:
                wd.run_checked(["tshark"], {}, 1, [key+":020000000001:020000000002"], io.StringIO())
        self.assertNotIn(key, str(error.exception))
        self.assertIn("MLO-capable", str(error.exception))


class ProfileExportTest(unittest.TestCase):
    def test_template_and_keys_round_trip(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            template = root / "layout.zip"
            with zipfile.ZipFile(template, "w") as archive:
                archive.writestr("LANforgeWiFi/preferences", "gui.column.format: test\nwlan.enable_decryption: FALSE\n")
                archive.writestr("LANforgeWiFi/colorfilters", "# colors\n")
                archive.writestr("LANforgeWiFi/extcap.cfg", "ignored")
                archive.writestr("LANforgeWiFi/recent", "ignored")
            result = wd.export_wireshark_profiles(root / "export", wd.parse_key_material(event()), template=template)
            path = root / "export" / "AutoDecrypt"
            with (path / "80211_keys").open() as stream:
                self.assertEqual(list(csv.reader(stream)), [["tk", "aa" * 16+":020000000001:020000000002"]])
            self.assertIn("wlan.enable_decryption: TRUE", (path / "preferences").read_text())
            self.assertFalse((path / "extcap.cfg").exists())
            self.assertNotIn("aa" * 16, str(result))
            with self.assertRaises(ValueError):
                wd.export_wireshark_profiles(root / "export", wd.parse_key_material(event()))

    def test_large_history_batches_without_key_loss(self):
        with tempfile.TemporaryDirectory() as tmp:
            keys = [f"{i:032x}" for i in range(130)]
            report = wd.export_wireshark_profiles(Path(tmp)/"export", wd.KeyMaterial(), temporal_keys=keys+keys)
            self.assertEqual([p["key_count"] for p in report["profiles"]], [64, 64, 2])
            found = []
            for name in sorted((Path(tmp)/"export").glob("*/80211_keys")):
                with name.open() as stream:
                    found.extend(row[1] for row in csv.reader(stream))
            self.assertEqual(found, keys)

    def test_unsafe_or_duplicate_zip_settings_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            for names in [("../preferences",), ("a/preferences", "b/preferences")]:
                template = Path(tmp)/"bad.zip"
                with zipfile.ZipFile(template, "w") as archive:
                    for name in names:
                        archive.writestr(name, "x")
                with self.assertRaises(ValueError):
                    wd.export_wireshark_profiles(Path(tmp)/"export", wd.parse_key_material(event()), template=template)
                self.assertFalse((Path(tmp)/"export").exists())

    def test_interrupted_export_removes_staging(self):
        with tempfile.TemporaryDirectory() as tmp:
            with patch.object(wd.csv, "writer", side_effect=KeyboardInterrupt):
                with self.assertRaises(KeyboardInterrupt):
                    wd.export_wireshark_profiles(Path(tmp)/"export", wd.parse_key_material(event()))
            self.assertEqual(list(Path(tmp).iterdir()), [])

    def test_profile_only_cli(self):
        with tempfile.TemporaryDirectory() as tmp:
            with unittest.mock.patch("sys.stderr", io.StringIO()):
                self.assertEqual(wd.main(["--tk", "ab"*16, "--wireshark-profile", str(Path(tmp)/"export")]), 0)


if __name__ == "__main__":
    unittest.main()
