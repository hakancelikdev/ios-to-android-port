import codecs
import tempfile
import unittest
from pathlib import Path

from ios_strings_import import parse


class StringsEncodingTests(unittest.TestCase):
    def test_first_key_and_non_ascii_values_survive_export_encodings(self):
        text = '"first" = "你好";\r\n"last" = "café";\r\n'
        for bom, encoding in [(b"", "utf-8"), (codecs.BOM_UTF8, "utf-8"),
                              (codecs.BOM_UTF16_LE, "utf-16-le"),
                              (codecs.BOM_UTF16_BE, "utf-16-be")]:
            with self.subTest(bom=bom), tempfile.TemporaryDirectory() as folder:
                src = Path(folder) / "Localizable.strings"
                src.write_bytes(bom + text.encode(encoding))
                self.assertEqual(parse(src), {"first": "你好", "last": "café"})

    def test_invalid_utf8_is_not_silently_replaced(self):
        with tempfile.TemporaryDirectory() as folder:
            src = Path(folder) / "Localizable.strings"
            self.assertIsNone(parse(src))
            src.write_bytes(b'"bad" = "\xff";')
            with self.assertRaises(UnicodeDecodeError):
                parse(src)


if __name__ == "__main__":
    unittest.main()
