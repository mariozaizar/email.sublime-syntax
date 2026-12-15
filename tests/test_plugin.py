import ast
import base64
import json
import os
import plistlib
import random
import re
import unittest
from datetime import datetime, timedelta, timezone
from unittest import mock
import email_plugin
from email_plugin import (
    SETTINGS_DEFAULTS,
    SETTINGS_FILE,
    anonymize_email_text,
    build_delivery_report_markdown,
    build_email_template,
    build_preview_minihtml,
    decode_base64,
    decode_base64_to_bytes,
    decode_encoded_words,
    decode_quoted_printable,
    detect_image_mime,
    encode_base64,
    encode_quoted_printable,
    extract_attachment_filename,
    extract_charset,
    extract_email_preview,
    extract_quoted_printable_region,
    find_attachment_and_filename,
    find_base64_and_filename,
    format_duration_seconds,
    format_hop_delay,
    format_relative_time,
    get_message_boundaries,
    get_mime_part_headers,
    get_setting,
    is_attachment_mime_part,
    is_boundary_line,
    parse_delivery_route,
    parse_received_header,
    sanitize_email_html,
    toggle_header_comment_on_line,
    toggle_header_comment_selection,
    EmailAnonymizeCommand,
    EmailDecodeBase64Command,
    EmailDecodeEncodedWordsCommand,
    EmailDecodeQuotedPrintableCommand,
    EmailEditSettingsCommand,
    EmailEncodeBase64Command,
    EmailEncodeQuotedPrintableCommand,
    EmailExportAttachmentCommand,
    EmailExportBase64Command,
    EmailGenerateDeliveryReportCommand,
    EmailNewTemplateCommand,
    EmailPreviewCommand,
    EmailToggleCommentCommand,
    EmailViewListener,
)


FIXTURES_ROOT = os.path.join(os.path.dirname(__file__), "fixtures", "emails")


class TestEmailPlugin(unittest.TestCase):

    def test_decode_quoted_printable(self):
        text = "Subject: Important: =?utf-8?q?Actualizaci=C3=B3n_del_sistema?= (urgent)"
        expected = "Subject: Important: Actualización del sistema (urgent)"
        self.assertEqual(decode_encoded_words(text), expected)

    def test_decode_base64_international(self):
        text = "Subject: Order confirmation =?utf-8?b?44GK55+l44KJ44Gb?="
        expected = "Subject: Order confirmation お知らせ"
        self.assertEqual(decode_encoded_words(text), expected)

    def test_decode_adjacent_encoded_words(self):
        text = "Subject: =?utf-8?b?UmVwb3J0IA==?= =?utf-8?q?Summary_2026?="
        expected = "Subject: Report Summary 2026"
        self.assertEqual(decode_encoded_words(text), expected)

    def test_decode_folded_multiline(self):
        text = "Subject: =?utf-8?b?UmVwb3J0IA==?=\n =?utf-8?q?Summary_2026?="
        expected = "Subject: Report Summary 2026"
        self.assertEqual(decode_encoded_words(text), expected)

    def test_decode_international_charsets(self):
        self.assertEqual(decode_encoded_words("Subject: =?GB2312?B?suLK1LGouOY=?="), "Subject: 测试报告")
        self.assertEqual(decode_encoded_words("Subject: =?Shift_JIS?B?k/qWe4zq?="), "Subject: 日本語")
        self.assertEqual(decode_encoded_words("Subject: =?KOI8-R?B?9OXz9A==?="), "Subject: ТЕСТ")
        self.assertEqual(decode_encoded_words("Subject: =?windows-1252?Q?caf=E9?="), "Subject: café")
        self.assertEqual(decode_encoded_words("Subject: =?US-ASCII?Q?Keith_Moore?="), "Subject: Keith Moore")

    def test_non_encoded_text_passthrough(self):
        text = "Subject: Regular Plain Text Subject"
        self.assertEqual(decode_encoded_words(text), text)

    def test_malformed_encoded_words(self):
        text = "Subject: =?invalid-syntax?="
        self.assertEqual(decode_encoded_words(text), text)

    def test_decode_base64_single_line(self):
        text = "VGhpcyBpcyBhIHRlc3Q="
        expected = "This is a test"
        self.assertEqual(decode_base64(text), expected)

    def test_decode_base64_multiline(self):
        text = (
            "PGh0bWw+CiAgPGhlYWQ+CiAgPC9oZWFkPgogIDxib2R5PgogICAgPHA+VGhpcyBpcy"
            "B0aGUg\nYm9keSBvZiB0aGUgbWVzc2FnZS48L3A+CiAgPC9ib2R5Pgo8L2h0bWw+Cg=="
        )
        expected = (
            "<html>\n  <head>\n  </head>\n  <body>\n    <p>This is the body"
            " of the message.</p>\n  </body>\n</html>\n"
        )
        self.assertEqual(decode_base64(text), expected)

    def test_decode_base64_unpadded(self):
        text = "VGhpcyBpcyBhIHRlc3Q"
        expected = "This is a test"
        self.assertEqual(decode_base64(text), expected)

    def test_decode_base64_non_base64_passthrough(self):
        text = "This is plain text with spaces and punctuation!"
        self.assertEqual(decode_base64(text), text)

    def test_decode_base64_binary_safeguard(self):
        # A 1x1 transparent PNG Base64 starts with bytes containing NUL characters
        png_b64 = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNkYAAAAAYAAjCB0C8AAAAASUVORK5CYII="
        self.assertEqual(decode_base64(png_b64), png_b64)

    def test_decode_base64_to_bytes_binary(self):
        png_b64 = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNkYAAAAAYAAjCB0C8AAAAASUVORK5CYII="
        raw = decode_base64_to_bytes(png_b64)
        self.assertTrue(raw.startswith(b'\x89PNG\r\n\x1a\n'))
        self.assertEqual(len(raw), 68)

    def test_extract_attachment_filename(self):
        headers1 = (
            'Content-Type: application/pdf\n'
            'Content-Disposition: attachment; filename="document.pdf"\n'
        )
        self.assertEqual(extract_attachment_filename(headers1), "document.pdf")

        headers2 = 'Content-Type: image/png; name="logo.png"\n'
        self.assertEqual(extract_attachment_filename(headers2), "logo.png")

        headers3 = (
            'Content-Disposition: attachment; '
            'filename="=?utf-8?q?presupuesto=2Epdf?="\n'
        )
        self.assertEqual(extract_attachment_filename(headers3), "presupuesto.pdf")

        # Filename from Content-Type without extension -> guesses from MIME type
        headers4 = 'Content-Type: application/pdf; name="invoice"\n'
        self.assertEqual(extract_attachment_filename(headers4), "invoice.pdf")

        # No name parameter -> derives default name with extension from Content-Type
        headers5 = 'Content-Type: image/png\nContent-Disposition: attachment\n'
        self.assertEqual(extract_attachment_filename(headers5), "attachment.png")

        self.assertEqual(extract_attachment_filename("No filename here\n"), "attachment.bin")

    def test_attachment_mime_part_detection(self):
        body_headers = (
            '--part-boundary\n'
            'Content-Type: text/html; charset=utf-8\n'
            'Content-Transfer-Encoding: base64\n'
        )
        self.assertFalse(is_attachment_mime_part(body_headers))

        attach_headers = (
            '--part-boundary\n'
            'Content-Type: image/png; name="sample_logo.png"\n'
            'Content-Disposition: attachment; filename="sample_logo.png"\n'
            'Content-Transfer-Encoding: base64\n'
        )
        self.assertTrue(is_attachment_mime_part(attach_headers))

    def test_find_base64_and_filename_from_headers(self):
        class MockRegion:
            def __init__(self, a, b):
                self.a = a
                self.b = b

            def empty(self):
                return self.a == self.b

        class MockView:
            def __init__(self, text):
                self._text = text
                self._lines = []
                idx = 0
                for line in text.splitlines(keepends=True):
                    self._lines.append((idx, idx + len(line.rstrip('\r\n'))))
                    idx += len(line)

            def substr(self, rgn):
                return self._text[rgn.a:rgn.b]

            def line(self, pt):
                for a, b in self._lines:
                    if a <= pt <= b:
                        return MockRegion(a, b)
                return MockRegion(0, 0)

            def size(self):
                return len(self._text)

            def match_selector(self, pt, scope):
                return False

        sample_eml = (
            "--part-boundary\n"
            "Content-Type: image/png; name=\"sample_logo.png\"\n"
            "Content-Disposition: attachment; filename=\"sample_logo.png\"\n"
            "Content-Transfer-Encoding: base64\n"
            "\n"
            "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNkYAAAAAYAAjCB0C8AAAAASUVORK5CYII=\n"
            "--part-boundary--\n"
        )
        view = MockView(sample_eml)

        # 1. Test cursor placed on header line "Content-Disposition..."
        cursor_pt = sample_eml.index("Content-Disposition")
        sel = MockRegion(cursor_pt, cursor_pt)
        raw_bytes, fn = find_base64_and_filename(view, sel)
        self.assertIsNotNone(raw_bytes)
        self.assertEqual(fn, "sample_logo.png")
        self.assertTrue(raw_bytes.startswith(b'\x89PNG\r\n\x1a\n'))

        # 2. Test cursor placed directly on the base64 payload
        b64_pt = sample_eml.index("iVBORw0KGgo")
        sel_b64 = MockRegion(b64_pt, b64_pt)
        raw_bytes, fn = find_base64_and_filename(view, sel_b64)
        self.assertIsNotNone(raw_bytes)
        self.assertEqual(fn, "sample_logo.png")
        self.assertTrue(raw_bytes.startswith(b'\x89PNG\r\n\x1a\n'))

    def test_find_base64_multiline_attachment_fixture(self):
        fixture_path = os.path.join(
            FIXTURES_ROOT, "attachments", "base64_attachment.eml"
        )
        with open(fixture_path, "r", encoding="utf-8") as f:
            eml_text = f.read()

        class MockRegion:
            def __init__(self, a, b):
                self.a = a
                self.b = b

            def empty(self):
                return self.a == self.b

        class MockView:
            def __init__(self, text):
                self._text = text
                self._lines = []
                idx = 0
                for line in text.splitlines(keepends=True):
                    self._lines.append((idx, idx + len(line.rstrip('\r\n'))))
                    idx += len(line)

            def substr(self, rgn):
                return self._text[rgn.a:rgn.b]

            def line(self, pt):
                for a, b in self._lines:
                    if a <= pt <= b:
                        return MockRegion(a, b)
                return MockRegion(0, 0)

            def size(self):
                return len(self._text)

            def match_selector(self, pt, scope):
                return False

        view = MockView(eml_text)

        # 1. From cursor at header "Content-Disposition: attachment"
        pt_header = eml_text.index("Content-Disposition: attachment")
        sel_header = MockRegion(pt_header, pt_header)
        raw_bytes, fn = find_base64_and_filename(view, sel_header)
        self.assertIsNotNone(raw_bytes)
        self.assertEqual(fn, "sample_icon_64x64.png")
        self.assertEqual(len(raw_bytes), 238)
        self.assertTrue(raw_bytes.startswith(b'\x89PNG\r\n\x1a\n'))

        # 2. From cursor inside the 3rd line of the multi-line base64 payload
        pt_body = eml_text.index("kvTfLXIN/gn9LY3HgA")
        sel_body = MockRegion(pt_body, pt_body)
        raw_bytes, fn = find_base64_and_filename(view, sel_body)
        self.assertIsNotNone(raw_bytes)
        self.assertEqual(fn, "sample_icon_64x64.png")
        self.assertEqual(len(raw_bytes), 238)
        self.assertTrue(raw_bytes.startswith(b'\x89PNG\r\n\x1a\n'))

    def test_detect_image_mime(self):
        # Magic bytes detection
        self.assertEqual(detect_image_mime(b'\x89PNG\r\n\x1a\n\x00\x00'), 'image/png')
        self.assertEqual(detect_image_mime(b'\xff\xd8\xff\xe0\x00\x10JFIF'), 'image/jpeg')
        self.assertEqual(detect_image_mime(b'GIF87a\x01\x00'), 'image/gif')
        self.assertEqual(detect_image_mime(b'GIF89a\x01\x00'), 'image/gif')
        self.assertEqual(detect_image_mime(b'RIFF\x20\x00\x00\x00WEBPVP8 '), 'image/webp')
        self.assertEqual(detect_image_mime(b'BM\x36\x00\x00\x00'), 'image/bmp')
        self.assertEqual(detect_image_mime(b'\x00\x00\x01\x00\x01\x00'), 'image/x-icon')

        # Header fallback when magic bytes unknown
        svg_headers = 'Content-Type: image/svg+xml; name="logo.svg"\n'
        self.assertEqual(detect_image_mime(b'<svg></svg>', svg_headers), 'image/svg+xml')

        # Default fallback
        self.assertEqual(detect_image_mime(b'unknown-binary-data'), 'image/jpeg')

    def test_image_formats_fixture_mimes(self):
        fixture_path = os.path.join(
            FIXTURES_ROOT, "attachments", "image_formats.eml"
        )
        with open(fixture_path, "r", encoding="utf-8") as f:
            eml_text = f.read()

        parts_expected = [
            ("sample.png", "image/png"),
            ("sample.jpg", "image/jpeg"),
            ("sample.gif", "image/gif"),
            ("sample.webp", "image/webp"),
            ("sample.bmp", "image/bmp"),
        ]

        for filename, expected_mime in parts_expected:
            pt = eml_text.index(f'filename="{filename}"')
            sub = eml_text[pt:]
            # Find base64 line after blank line
            b64_line = [l for l in sub.splitlines() if l.strip() and not l.startswith("Content-") and not l.startswith("--") and not l.startswith("filename")][0].strip()
            raw = decode_base64_to_bytes(b64_line)
            detected = detect_image_mime(raw)
            self.assertEqual(detected, expected_mime, f"Failed for {filename}")

    def test_export_commands_inheritance_and_aliasing(self):
        self.assertTrue(issubclass(EmailExportBase64Command, EmailExportAttachmentCommand))
        self.assertIs(find_base64_and_filename, find_attachment_and_filename)

    def test_find_attachment_text_attachments_fixture(self):
        fixture_path = os.path.join(
            FIXTURES_ROOT, "attachments", "text_attachments.eml"
        )
        with open(fixture_path, "r", encoding="utf-8") as f:
            eml_text = f.read()

        class MockRegion:
            def __init__(self, a, b):
                self.a = a
                self.b = b

            def empty(self):
                return self.a == self.b

        class MockView:
            def __init__(self, text):
                self._text = text
                self._lines = []
                idx = 0
                for line in text.splitlines(keepends=True):
                    self._lines.append((idx, idx + len(line.rstrip('\r\n'))))
                    idx += len(line)

            def substr(self, rgn):
                return self._text[rgn.a:rgn.b]

            def line(self, pt):
                for a, b in self._lines:
                    if a <= pt <= b:
                        return MockRegion(a, b)
                return MockRegion(0, 0)

            def size(self):
                return len(self._text)

            def match_selector(self, pt, scope):
                return False

        view = MockView(eml_text)

        # 1. Preamble should not be detected as attachment
        pt_pre = eml_text.index("This fixture tests MIME payload routing")
        raw, fn = find_attachment_and_filename(view, MockRegion(pt_pre, pt_pre))
        self.assertIsNone(raw)
        self.assertIsNone(fn)

        # 2. Forwarded email (message/rfc822) from header
        pt_rfc_h = eml_text.index("Content-Type: message/rfc822")
        raw, fn = find_attachment_and_filename(view, MockRegion(pt_rfc_h, pt_rfc_h))
        self.assertIsNotNone(raw)
        self.assertEqual(fn, "forwarded_email.eml")
        self.assertTrue(raw.startswith(b"From: original-sender@example.com"))
        self.assertTrue(raw.rstrip().endswith(b"This is the body of the forwarded email message."))

        # 3. Forwarded email (message/rfc822) from body
        pt_rfc_b = eml_text.index("This is the body of the forwarded email message.")
        raw, fn = find_attachment_and_filename(view, MockRegion(pt_rfc_b, pt_rfc_b))
        self.assertIsNotNone(raw)
        self.assertEqual(fn, "forwarded_email.eml")

        # 4. Calendar invite (text/calendar) from body
        pt_cal = eml_text.index("BEGIN:VCALENDAR")
        raw, fn = find_attachment_and_filename(view, MockRegion(pt_cal, pt_cal))
        self.assertIsNotNone(raw)
        self.assertEqual(fn, "invite.ics")
        self.assertTrue(raw.startswith(b"BEGIN:VCALENDAR"))
        self.assertTrue(raw.rstrip().endswith(b"END:VCALENDAR"))

        # 5. Diff / patch (text/x-diff) from body (including --- and + lines)
        pt_diff = eml_text.index("diff --git a/email.sublime-syntax")
        raw, fn = find_attachment_and_filename(view, MockRegion(pt_diff, pt_diff))
        self.assertIsNotNone(raw)
        self.assertEqual(fn, "fix.patch")
        self.assertTrue(raw.startswith(b"diff --git a/email.sublime-syntax"))
        self.assertTrue(raw.endswith(b"+new_line"))

        # 6. Diff cursor placed directly on diff chunk line '+new_line'
        pt_diff_line = eml_text.index("+new_line")
        raw, fn = find_attachment_and_filename(view, MockRegion(pt_diff_line, pt_diff_line))
        self.assertIsNotNone(raw)
        self.assertEqual(fn, "fix.patch")

        # 7. Direct selection of arbitrary text in diff part
        sel_text_rgn = MockRegion(pt_diff, pt_diff + 20)
        raw_sel, fn_sel = find_attachment_and_filename(view, sel_text_rgn)
        self.assertEqual(raw_sel, eml_text[pt_diff:pt_diff + 20].encode('utf-8'))
        self.assertEqual(fn_sel, "fix.patch")

    def test_nested_multipart_boundaries_and_extraction(self):
        fixture_path = os.path.join(
            FIXTURES_ROOT, "multipart", "nested_multipart.eml"
        )
        with open(fixture_path, "r", encoding="utf-8") as f:
            eml_text = f.read()

        class MockRegion:
            def __init__(self, a, b):
                self.a = a
                self.b = b

            def empty(self):
                return self.a == self.b

        class MockView:
            def __init__(self, text):
                self._text = text
                self._lines = []
                idx = 0
                for line in text.splitlines(keepends=True):
                    self._lines.append((idx, idx + len(line.rstrip('\r\n'))))
                    idx += len(line)

            def substr(self, rgn):
                return self._text[rgn.a:rgn.b]

            def line(self, pt):
                for a, b in self._lines:
                    if a <= pt <= b:
                        return MockRegion(a, b)
                return MockRegion(0, 0)

            def size(self):
                return len(self._text)

            def match_selector(self, pt, scope):
                return False

        view = MockView(eml_text)

        # 1. All 3 nested boundary identifiers (dotted Outlook/JavaMail + '+'/'/') detected
        boundaries = get_message_boundaries(view)
        self.assertEqual(
            boundaries,
            [
                "----=_NextPart_000_0001_01D6A7B2.3C4D5E60",
                "----=_Part_123456_7890123.1678901234567",
                "alt+boundary/2026",
            ],
        )

        # 2. Boundary line matching and punctuation-only fallback rejection
        self.assertTrue(is_boundary_line("------=_NextPart_000_0001_01D6A7B2.3C4D5E60", boundaries))
        self.assertTrue(is_boundary_line("--alt+boundary/2026--  ", boundaries))
        self.assertFalse(is_boundary_line("-- ", boundaries))
        self.assertFalse(is_boundary_line("--epilogue-marker-not-a-boundary", boundaries))
        self.assertTrue(is_boundary_line("------=_NextPart_000_0001_01D6A7B2.3C4D5E60", []))
        self.assertFalse(is_boundary_line("----", []))
        self.assertFalse(is_boundary_line("-- ", []))

        # 3. Enclosing MIME headers for inline PNG inside nested multipart/related
        pt_img = eml_text.index("iVBORw0KGgo")
        img_headers = get_mime_part_headers(view, pt_img)
        self.assertIn("Content-Type: image/png; name=\"logo.png\"", img_headers)
        self.assertNotIn("multipart/alternative", img_headers)

        # 4. Attachment extraction for outer multipart/mixed Base64 attachment
        pt_att = eml_text.index("Content-Disposition: attachment")
        raw_att, fn_att = find_attachment_and_filename(view, MockRegion(pt_att, pt_att))
        self.assertEqual(fn_att, "summary.txt")
        self.assertEqual(raw_att, b"Release checklist complete.\n")

    def test_folding_preferences_plist_valid(self):
        pref_path = os.path.join(
            os.path.dirname(__file__), "..", "Preferences", "Folding.tmPreferences"
        )
        with open(pref_path, "rb") as f:
            plist = plistlib.load(f)

        self.assertEqual(plist["scope"], "text.eml")
        settings = plist["settings"]
        self.assertTrue(settings["indentationFoldingEnabled"])
        fold_scopes = settings["foldScopes"]
        self.assertGreaterEqual(len(fold_scopes), 4)
        begins = [entry["begin"] for entry in fold_scopes]
        self.assertIn("meta.fold.base64.begin.eml", begins)
        self.assertTrue(any("meta.envelope.mbox.eml" in b for b in begins))
        self.assertTrue(any("meta.boundary.eml" in b for b in begins))
        self.assertTrue(any("comment.block.eml" in b for b in begins))
        mbox_entry = next(e for e in fold_scopes if "meta.envelope.mbox.eml" in e["begin"])
        self.assertIn("constant.numeric.date-time.eml", mbox_entry["begin"])
        self.assertIn("keyword.other.envelope.eml", mbox_entry["end"])
        self.assertTrue(mbox_entry["excludeTrailingNewlines"])
        for entry in fold_scopes:
            self.assertIn("begin", entry)
            self.assertIn("end", entry)
            self.assertIsInstance(entry["begin"], str)
            self.assertIsInstance(entry["end"], str)

    def test_symbol_list_preferences_plist_valid(self):
        prefs_dir = os.path.join(os.path.dirname(__file__), "..", "Preferences")

        # Legacy full-body symbol preference must be removed
        self.assertFalse(
            os.path.exists(os.path.join(prefs_dir, "Symbol List - Body.tmPreferences"))
        )

        expected = {
            "Symbol List - Headers.tmPreferences": "meta.symbol.headers.eml",
            "Symbol List - MBOX.tmPreferences": "meta.envelope.mbox.eml",
            "Symbol List - Parts.tmPreferences": "meta.symbol.part.eml",
            "Symbol List - Implicit Parts.tmPreferences": "meta.symbol.part.implicit.eml",
            "Symbol List - Attachments.tmPreferences": "meta.symbol.attachment.eml",
        }
        for filename, expected_scope_token in expected.items():
            path = os.path.join(prefs_dir, filename)
            with open(path, "rb") as f:
                plist = plistlib.load(f)
            self.assertIn(expected_scope_token, plist["scope"])
            settings = plist["settings"]
            self.assertEqual(settings["showInSymbolList"], 1)
            self.assertEqual(settings["showInIndexedSymbolList"], 0)
            self.assertTrue(settings["symbolTransformation"].strip())

        hide_path = os.path.join(prefs_dir, "Symbol List - Hide.tmPreferences")
        with open(hide_path, "rb") as f:
            hide_plist = plistlib.load(f)
        self.assertIn("text.eml entity.name", hide_plist["scope"])
        self.assertIn("text.eml meta.toc-list", hide_plist["scope"])
        self.assertIn("text.eml source.css meta.selector", hide_plist["scope"])
        self.assertEqual(hide_plist["settings"]["showInSymbolList"], 0)
        self.assertEqual(hide_plist["settings"]["showInIndexedSymbolList"], 0)

        mid_path = os.path.join(prefs_dir, "Symbol List - Message-ID.tmPreferences")
        with open(mid_path, "rb") as f:
            mid_plist = plistlib.load(f)
        self.assertIn("meta.symbol.message-id.eml", mid_plist["scope"])
        self.assertEqual(mid_plist["settings"]["showInSymbolList"], 1)
        self.assertEqual(mid_plist["settings"]["showInIndexedSymbolList"], 1)
        self.assertTrue(mid_plist["settings"]["symbolTransformation"].strip())

    def test_synced_fixtures_and_formats(self):
        expected_categories = {
            "attachments",
            "basic",
            "encodings",
            "formats",
            "headers",
            "multipart",
            "reports",
        }
        top_entries = {
            name for name in os.listdir(FIXTURES_ROOT) if not name.startswith(".")
        }
        self.assertTrue(
            expected_categories.issubset(top_entries),
            f"Missing fixture categories: {expected_categories - top_entries}",
        )
        for name in top_entries:
            self.assertTrue(
                os.path.isdir(os.path.join(FIXTURES_ROOT, name)),
                f"Unexpected non-directory entry in tests/fixtures/emails/: {name}",
            )

        fixture_files = []
        for category in sorted(top_entries):
            cat_dir = os.path.join(FIXTURES_ROOT, category)
            for fname in sorted(os.listdir(cat_dir)):
                if fname.startswith("."):
                    continue
                path = os.path.join(cat_dir, fname)
                self.assertTrue(os.path.isfile(path), f"Expected file: {path}")
                with open(path, "r", encoding="utf-8") as f:
                    self.assertTrue(f.read().strip(), f"Empty fixture: {category}/{fname}")
                fixture_files.append(path)
        self.assertGreaterEqual(len(fixture_files), 30)

        # Exercise the formats/ fixtures (.msg, .mbx, .mbox, .mboxz)
        class MockRegion:
            def __init__(self, a, b):
                self.a = a
                self.b = b

            def empty(self):
                return self.a == self.b

        class MockView:
            def __init__(self, text):
                self._text = text
                self._lines = []
                idx = 0
                for line in text.splitlines(keepends=True):
                    self._lines.append((idx, idx + len(line.rstrip('\r\n'))))
                    idx += len(line)

            def substr(self, rgn):
                return self._text[rgn.a:rgn.b]

            def line(self, pt):
                for a, b in self._lines:
                    if a <= pt <= b:
                        return MockRegion(a, b)
                return MockRegion(0, 0)

            def size(self):
                return len(self._text)

            def match_selector(self, pt, scope):
                return False

        msg_path = os.path.join(FIXTURES_ROOT, "formats", "rfc5322_message.msg")
        with open(msg_path, "r", encoding="utf-8") as f:
            msg_text = f.read()
        self.assertEqual(get_message_boundaries(MockView(msg_text)), ["----=_Part_MSG_20261202"])

        mbx_path = os.path.join(FIXTURES_ROOT, "formats", "mailbox_archive.mbx")
        with open(mbx_path, "r", encoding="utf-8") as f:
            mbx_text = f.read()
        self.assertEqual(get_message_boundaries(MockView(mbx_text)), ["mbx-reply-boundary-002"])

        mbox_path = os.path.join(FIXTURES_ROOT, "formats", "unix_mailbox.mbox")
        with open(mbox_path, "r", encoding="utf-8") as f:
            mbox_text = f.read()
        mbox_view = MockView(mbox_text)
        pt_csv = mbox_text.index("Content-Disposition: attachment")
        raw_csv, fn_csv = find_attachment_and_filename(mbox_view, MockRegion(pt_csv, pt_csv))
        self.assertEqual(fn_csv, "latency_summary.csv")
        self.assertTrue(raw_csv.startswith(b"timestamp,region,p99_ms\n"))

        mboxz_path = os.path.join(FIXTURES_ROOT, "formats", "mozilla_mailbox.mboxz")
        with open(mboxz_path, "r", encoding="utf-8") as f:
            mboxz_text = f.read()
        self.assertIn(
            "Subject: Weekly Digest — December 2026",
            decode_encoded_words(mboxz_text),
        )

    def test_python_version_and_38_syntax(self):
        repo_root = os.path.join(os.path.dirname(__file__), "..")
        pyver_path = os.path.join(repo_root, ".python-version")
        with open(pyver_path, "r", encoding="utf-8") as f:
            self.assertEqual(f.read().strip(), "3.8")

        plugin_path = os.path.join(repo_root, "email_plugin.py")
        with open(plugin_path, "r", encoding="utf-8") as f:
            src = f.read()
        ast.parse(src, filename="email_plugin.py", feature_version=(3, 8))

    def test_decode_quoted_printable_basic_and_soft_breaks(self):
        qp = (
            "Hello caf=C3=A9 =\n"
            "world (a =3D b) =E2=80=94 ready.=20"
        )
        self.assertEqual(
            decode_quoted_printable(qp),
            "Hello café world (a = b) — ready. ",
        )

    def test_decode_quoted_printable_charset_and_safeguards(self):
        # ISO-8859-1 encoded "café" (=E9)
        self.assertEqual(
            decode_quoted_printable("caf=E9", charset="iso-8859-1"),
            "café",
        )
        # Plain text with non-QP '=' must pass through unchanged
        plain = "a = b + c"
        self.assertEqual(decode_quoted_printable(plain), plain)
        # Binary NUL byte safeguard
        nul_qp = "abc=00def"
        self.assertEqual(decode_quoted_printable(nul_qp), nul_qp)
        # Charset extraction
        self.assertEqual(
            extract_charset('Content-Type: text/plain; charset="iso-8859-1"'),
            "iso-8859-1",
        )
        self.assertEqual(extract_charset("Content-Type: text/plain"), "utf-8")
        self.assertTrue(hasattr(EmailDecodeQuotedPrintableCommand, "run"))

    def test_quoted_printable_decode_fixture_76_char_cap_and_region(self):
        fixture_path = os.path.join(
            FIXTURES_ROOT, "encodings", "quoted_printable_decode.eml"
        )
        with open(fixture_path, "r", encoding="utf-8") as f:
            eml_text = f.read()

        # Verify every Quoted-Printable body line is strictly <= 76 chars (RFC 2045 §6.7)
        mime_parts = eml_text.split("------=_Part_QP_76_Boundary")[1:3]
        self.assertEqual(len(mime_parts), 2)
        for part in mime_parts:
            body = part.split("\n\n", 1)[1].rstrip("\n")
            for line in body.splitlines():
                self.assertLessEqual(
                    len(line),
                    76,
                    f"Quoted-Printable line exceeds 76 chars ({len(line)}): {line!r}",
                )

        class MockRegion:
            def __init__(self, a, b):
                self.a = a
                self.b = b

            def empty(self):
                return self.a == self.b

        class MockView:
            def __init__(self, text):
                self._text = text
                self._lines = []
                idx = 0
                for line in text.splitlines(keepends=True):
                    self._lines.append((idx, idx + len(line.rstrip('\r\n'))))
                    idx += len(line)

            def substr(self, rgn):
                return self._text[rgn.a:rgn.b]

            def line(self, pt):
                for a, b in self._lines:
                    if a <= pt <= b:
                        return MockRegion(a, b)
                return MockRegion(0, 0)

            def size(self):
                return len(self._text)

        view = MockView(eml_text)

        # 1. Cursor inside text/plain QP part expands and decodes the whole part body
        pt_plain = eml_text.index("caf=C3=A9")
        rgn_plain, cs_plain = extract_quoted_printable_region(
            view, MockRegion(pt_plain, pt_plain)
        )
        self.assertEqual(cs_plain, "utf-8")
        decoded_plain = decode_quoted_printable(view.substr(rgn_plain), cs_plain)
        self.assertIn("café review session — every line in this Quoted-Printable section is strictly wrapped at 76 characters per RFC 2045 §6.7", decoded_plain)
        self.assertIn("naïve, résumé, über, España, München, São Paulo, Zürich, and 日本語.", decoded_plain)
        self.assertIn("https://example.com/releases?version=1.0.0&format=full&lang=en&section=quoted-printable#highlights", decoded_plain)
        self.assertNotIn("------=_Part_QP_76_Boundary", decoded_plain)

        # 2. Cursor inside text/html QP part expands and decodes HTML cleanly
        pt_html = eml_text.index("<html lang=3D")
        rgn_html, cs_html = extract_quoted_printable_region(
            view, MockRegion(pt_html, pt_html)
        )
        decoded_html = decode_quoted_printable(view.substr(rgn_html), cs_html)
        self.assertIn('<html lang="en">', decoded_html)
        self.assertIn("<strong>résumé</strong>, <strong>München</strong>, and <strong>日本語</strong>", decoded_html)
        self.assertIn('href="https://example.com/releases?version=1.0.0&amp;format=full&amp;theme=dark&amp;lang=en"', decoded_html)

        # 3. Snippet without MIME headers expands across soft-wrapped lines
        snippet = "Line one =\nwrapped with caf=C3=A9\nNext paragraph"
        snippet_view = MockView(snippet)
        pt_snip = snippet.index("wrapped")
        rgn_snip, _ = extract_quoted_printable_region(
            snippet_view, MockRegion(pt_snip, pt_snip)
        )
        self.assertEqual(
            decode_quoted_printable(snippet_view.substr(rgn_snip)),
            "Line one wrapped with café",
        )

    def test_commands_visible_and_enabled_conditionally(self):
        class MockRegion:
            def __init__(self, a, b):
                self.a = a
                self.b = b

            def empty(self):
                return self.a == self.b

        class MockView:
            def __init__(self, text, scopes, cursor=0, sel_end=None):
                self._text = text
                self._scopes = scopes
                self._sel = [MockRegion(cursor, cursor if sel_end is None else sel_end)]

            def sel(self):
                return self._sel

            def match_selector(self, pt, selector):
                for part in selector.split(','):
                    token = part.strip()
                    if any(s.startswith(token) for s in self._scopes):
                        return True
                return False

            def substr(self, rgn):
                return self._text[rgn.a:rgn.b]

            def line(self, pt):
                if isinstance(pt, MockRegion):
                    pt = pt.b
                start = self._text.rfind('\n', 0, pt) + 1
                end = self._text.find('\n', pt)
                if end == -1:
                    end = len(self._text)
                return MockRegion(start, end)

            def size(self):
                return len(self._text)

        def make_cmd(cls, view):
            cmd = cls()
            cmd.view = view
            return cmd

        # 1. Non-email view (e.g. Python file): all commands hidden & disabled
        py_view = MockView("print('hello')", ["source.python"])
        for cls in (
            EmailAnonymizeCommand,
            EmailDecodeBase64Command,
            EmailDecodeEncodedWordsCommand,
            EmailDecodeQuotedPrintableCommand,
            EmailEncodeBase64Command,
            EmailEncodeQuotedPrintableCommand,
            EmailExportAttachmentCommand,
        ):
            cmd = make_cmd(cls, py_view)
            self.assertFalse(cmd.is_visible())
            self.assertFalse(cmd.is_enabled())

        # 2. Email view on encoded-word Subject: all visible, only Encoded-Words enabled
        ew_view = MockView(
            "Subject: =?UTF-8?Q?Caf=C3=A9?=\n",
            ["text.eml", "meta.block.header.eml"],
            cursor=10,
        )
        self.assertTrue(make_cmd(EmailDecodeEncodedWordsCommand, ew_view).is_visible())
        self.assertTrue(make_cmd(EmailDecodeEncodedWordsCommand, ew_view).is_enabled())
        self.assertFalse(make_cmd(EmailDecodeBase64Command, ew_view).is_enabled())
        self.assertFalse(make_cmd(EmailExportAttachmentCommand, ew_view).is_enabled())

        # 3. Email view on Base64 block: Decode Base64 & Export enabled
        b64_view = MockView(
            "SGVsbG8gd29ybGQ=\n",
            ["text.eml", "meta.block.base64.eml"],
            cursor=0,
        )
        self.assertTrue(make_cmd(EmailDecodeBase64Command, b64_view).is_enabled())
        self.assertTrue(make_cmd(EmailExportAttachmentCommand, b64_view).is_enabled())
        self.assertFalse(make_cmd(EmailDecodeEncodedWordsCommand, b64_view).is_enabled())

        # 4. Email view inside Quoted-Printable body: Decode QP & Export enabled
        qp_text = "Content-Transfer-Encoding: quoted-printable\n\nHello caf=C3=A9\n"
        qp_view = MockView(
            qp_text,
            ["text.eml", "meta.region.body.email"],
            cursor=qp_text.index("Hello"),
        )
        self.assertTrue(make_cmd(EmailDecodeQuotedPrintableCommand, qp_view).is_enabled())
        self.assertTrue(make_cmd(EmailExportAttachmentCommand, qp_view).is_enabled())
        self.assertFalse(make_cmd(EmailDecodeBase64Command, qp_view).is_enabled())

    def test_hover_base64_multiline_png_and_unsupported_webp(self):
        b64_lines = [
            "iVBORw0KGgoAAAANSUhEUgAAAEAAAABACAMAAACdt4HsAAAAMFBMVEUAAAARIzUiRmozaZ9EjNRV",
            "rwlm0j539XOIGKiZO92qXhK7gUfMpHzdx7Hu6ub/DRsmUWO5AAAAeUlEQVR42uWPyRHCQADDNuQG",
            "kvTfLXIN/gn9LY3HgAleMMMCK2ywwwEnvOEDX7jghgeGQPDv/0MzTtwgaMaJGwTNOHGDoBknbhA0",
            "48QNgmacuEHQjBM3CJpx4gZBM07cIGjGiRsEzThxg6AZJ24QNOPEDYJmnLhA8ANJYXgBUpDnOQAA",
            "AABJRU5ErkJggg==",
        ]
        eml_text = (
            'Content-Type: image/png; name="icon.png"\n'
            "Content-Transfer-Encoding: base64\n"
            "\n"
            + "\n".join(b64_lines)
            + "\n"
        )

        class MockRegion:
            def __init__(self, a, b):
                self.a = a
                self.b = b

            def empty(self):
                return self.a == self.b

        class MockView:
            def __init__(self, text, body_start):
                self._text = text
                self._lines = []
                idx = 0
                for line in text.splitlines(True):
                    self._lines.append((idx, idx + len(line.rstrip('\r\n'))))
                    idx += len(line)
                self._body_start = body_start

            def substr(self, rgn):
                return self._text[rgn.a:rgn.b]

            def line(self, pt):
                for a, b in self._lines:
                    if a <= pt <= b:
                        return MockRegion(a, b)
                return MockRegion(0, 0)

            def size(self):
                return len(self._text)

            def extract_scope(self, pt):
                return self.line(pt)

            def match_selector(self, pt, selector):
                in_b64 = pt >= self._body_start and bool(self.substr(self.line(pt)).strip())
                for part in selector.split(','):
                    token = part.strip()
                    if token in ('meta.block.base64', 'meta.block.base64.image') and in_b64:
                        return True
                return False

        listener = EmailViewListener.__new__(EmailViewListener)
        listener.view = MockView(eml_text, eml_text.index(b64_lines[0]))

        pt_line2 = eml_text.index(b64_lines[1]) + 5
        popup_html = listener.hover_base64(pt_line2)
        expected_src = "data:image/png;base64," + "".join(b64_lines)
        expected_bytes = len(decode_base64_to_bytes("".join(b64_lines)))
        self.assertIn(f"Base64 Image Preview</b> (image/png, {expected_bytes} bytes)", popup_html)
        self.assertIn(f'<img src="{expected_src}" />', popup_html)

        webp_b64 = "UklGRiAAAABXRUJQVlA4TBQAAAAvIAAQAAAAAAAAAAAAAAAA"
        webp_eml = (
            'Content-Type: image/webp; name="sample.webp"\n'
            "Content-Transfer-Encoding: base64\n"
            "\n"
            + webp_b64
            + "\n"
        )
        listener.view = MockView(webp_eml, webp_eml.index(webp_b64))
        webp_html = listener.hover_base64(webp_eml.index(webp_b64))
        self.assertNotIn("<img ", webp_html)
        self.assertIn("image/webp preview is unsupported", webp_html)

    def test_hover_base64_text_limited_to_100_lines(self):
        self.assertEqual(EmailViewListener.BASE64_HOVER_MAX_LINES, 100)
        plain = "\n".join(f"hover-line-{i:03d}" for i in range(1, 151))
        b64 = base64.b64encode(plain.encode("utf-8")).decode("ascii")
        b64_lines = [b64[i:i + 76] for i in range(0, len(b64), 76)]
        eml_text = (
            "Content-Type: text/plain; charset=utf-8\n"
            "Content-Transfer-Encoding: base64\n"
            "\n"
            + "\n".join(b64_lines)
            + "\n"
        )
        body_start = eml_text.index(b64_lines[0])

        class MockRegion:
            def __init__(self, a, b):
                self.a = a
                self.b = b

            def empty(self):
                return self.a == self.b

        class MockView:
            def __init__(self, text):
                self._text = text
                self._lines = []
                idx = 0
                for line in text.splitlines(True):
                    self._lines.append((idx, idx + len(line.rstrip('\r\n'))))
                    idx += len(line)

            def substr(self, rgn):
                return self._text[rgn.a:rgn.b]

            def line(self, pt):
                for a, b in self._lines:
                    if a <= pt <= b:
                        return MockRegion(a, b)
                return MockRegion(0, 0)

            def size(self):
                return len(self._text)

            def extract_scope(self, pt):
                return self.line(pt)

            def match_selector(self, pt, selector):
                in_b64 = pt >= body_start and bool(self.substr(self.line(pt)).strip())
                tokens = [part.strip() for part in selector.split(',')]
                return in_b64 and 'meta.block.base64' in tokens

        listener = EmailViewListener.__new__(EmailViewListener)
        listener.view = MockView(eml_text)
        popup_html = listener.hover_base64(body_start + 5)
        self.assertIn("hover-line-001", popup_html)
        self.assertIn("hover-line-100", popup_html)
        self.assertNotIn("hover-line-101", popup_html)

    def test_format_relative_time_and_hover_datetime(self):
        now = datetime(2026, 12, 6, 17, 23, 0, tzinfo=timezone.utc)
        self.assertEqual(format_relative_time(now - timedelta(seconds=20), now), "just now")
        self.assertEqual(format_relative_time(now - timedelta(minutes=1), now), "1 minute ago")
        self.assertEqual(format_relative_time(now - timedelta(hours=3), now), "3 hours ago")
        self.assertEqual(format_relative_time(now - timedelta(days=6), now), "6 days ago")
        self.assertEqual(format_relative_time(now + timedelta(days=2), now), "in 2 days")

        class MockRegion:
            def __init__(self, a, b):
                self.a = a
                self.b = b

        class MockView:
            def __init__(self, text):
                self._text = text

            def extract_scope(self, pt):
                return MockRegion(0, len(self._text))

            def match_selector(self, pt, scope):
                return True

            def substr(self, rgn):
                return self._text[rgn.a:rgn.b]

        listener = EmailViewListener.__new__(EmailViewListener)
        listener.view = MockView("Sun, 06 Dec 2026 09:23:00 -0800")
        popup_html = listener.hover_datetime(0)
        self.assertIn("Local Time:", popup_html)
        self.assertNotIn("UTC", popup_html)
        expected_local = datetime(2026, 12, 6, 17, 23, 0, tzinfo=timezone.utc).astimezone()
        self.assertIn(f"{expected_local:%b %d, %Y %I:%M %p}", popup_html)

        listener.view = MockView("Tue Dec  2 08:00:12 2026")
        mbox_html = listener.hover_datetime(0)
        expected_mbox = datetime(2026, 12, 2, 8, 0, 12, tzinfo=timezone.utc).astimezone()
        self.assertIn(f"{expected_mbox:%b %d, %Y %I:%M %p}", mbox_html)

    def test_hover_encoded_word_folded_and_charsets(self):
        eml_text = (
            "Subject: =?utf-8?b?UmVwb3J0Xw==?=\n"
            " =?utf-8*en?q?2026_Caf=C3=A9?=\n"
            "From: =?Shift_JIS?B?k/qWe4zq?= <sender@example.com>\n"
        )

        class MockRegion:
            def __init__(self, a, b):
                self.a = a
                self.b = b

        class MockView:
            def __init__(self, text):
                self._text = text
                self._lines = []
                idx = 0
                for line in text.splitlines(True):
                    self._lines.append((idx, idx + len(line.rstrip('\r\n'))))
                    idx += len(line)

            def substr(self, rgn):
                return self._text[rgn.a:rgn.b]

            def line(self, pt):
                for a, b in self._lines:
                    if a <= pt <= b:
                        return MockRegion(a, b)
                return MockRegion(0, 0)

            def size(self):
                return len(self._text)

        listener = EmailViewListener.__new__(EmailViewListener)
        listener.view = MockView(eml_text)

        pt_folded = eml_text.index("Caf=C3=A9")
        subj_html = listener.hover_encoded_word(pt_folded)
        self.assertIn("Report_2026 Café", subj_html)

        pt_sjis = eml_text.index("Shift_JIS")
        from_html = listener.hover_encoded_word(pt_sjis)
        self.assertIn("&lt;sender@example.com&gt;", from_html)
        self.assertNotIn("=?Shift_JIS?", from_html)

    def test_delivery_route_parser_and_mermaid_diagram(self):
        # Verify the synced corpus fixture parses cleanly
        fixture_path = os.path.join(
            FIXTURES_ROOT, "headers", "received_headers.eml"
        )
        with open(fixture_path, "r", encoding="utf-8") as f:
            fixture_route = parse_delivery_route(f.read())
        self.assertGreaterEqual(len(fixture_route["hops"]), 4)

        eml_text = (
            "Delivered-To: recipient@example.com\n"
            "Received: by 2002:a05:6402:1389:b0:5a1:2c3d:4e5f with SMTP id x12csp987654edc;\n"
            "        Tue, 01 Dec 2026 12:32:01 -0800 (PST)\n"
            "Received: from mx.example.com (mx.example.com [198.51.100.12])\n"
            "        by imap-relay-02.example.com (Dovecot) with LMTP id d8f9a1b2c3\n"
            "        for <recipient@example.com>;\n"
            "        Tue, 01 Dec 2026 12:31:56 -0800 (PST)\n"
            "Received: from spam-filter-01.example.net (spam-filter-01.example.net [203.0.113.45])\n"
            "        by mx.example.com (Postfix) with ESMTPS id 4R8x9Z3m2Nz1234\n"
            "        for <recipient@example.com>;\n"
            "        Tue, 01 Dec 2026 12:31:30 -0800 (PST)\n"
            "Received: from mail-sor-f41.google.com (mail-sor-f41.google.com [209.85.220.41])\n"
            "        by spam-filter-01.example.net with ESMTPS id 9k2LMN-000456-78\n"
            "        for <recipient@example.com>;\n"
            "        Tue, 01 Dec 2026 20:30:08 +0000 (UTC)\n"
            "Received: from [IPv6:2001:db8:85a3::8a2e:370:7334] (helo=outbound.example.com)\n"
            "        by mail-sor-f41.google.com with ESMTPSA\n"
            "        (version=TLS1_3 cipher=TLS_AES_256_GCM_SHA384 bits=256/256)\n"
            "        id 1r9ABC-000123-45\n"
            "        for <recipient@example.com>; Tue, 01 Dec 2026 20:30:10 +0000 (UTC)\n"
            "Received: from NAM10-DM6-obe.outbound.protection.outlook.com (40.107.93.55)\n"
            "        by BYAPR05MB5432.namprd05.prod.outlook.com (2603:10b6:a03:120::18)\n"
            "        with Microsoft SMTP Server (version=TLS1_2,\n"
            "        cipher=TLS_ECDHE_RSA_WITH_AES_256_GCM_SHA384) id 15.20.7123.18\n"
            "        via Frontend Transport; Tue, 01 Dec 2026 20:29:55 +0000\n"
            "From: Alice Smith <alice@example.com>\n"
            "To: Bob Jones <recipient@example.com>\n"
            "Subject: Multi-Hop Received Header Trace Fixture\n"
            "Date: Tue, 01 Dec 2026 12:29:50 -0800\n"
            "\n"
            "Body\n"
        )

        route = parse_delivery_route(eml_text)
        self.assertEqual(route["subject"], "Multi-Hop Received Header Trace Fixture")
        self.assertIsNotNone(route["date"])
        self.assertEqual(len(route["hops"]), 6)

        # Oldest -> newest ordering
        h1, h2, h3, h4, h5, h6 = route["hops"]
        self.assertEqual(h1["from_host"], "NAM10-DM6-obe.outbound.protection.outlook.com")
        self.assertEqual(h1["by_host"], "BYAPR05MB5432.namprd05.prod.outlook.com")
        self.assertEqual(h1["protocol"], "Microsoft")
        self.assertEqual(h1["tls"], "TLS1_2")
        self.assertEqual(h1["delay_seconds"], 5.0)

        self.assertEqual(h2["from_host"], "[IPv6:2001:db8:85a3::8a2e:370:7334]")
        self.assertEqual(h2["by_host"], "mail-sor-f41.google.com")
        self.assertEqual(h2["protocol"], "ESMTPSA")
        self.assertEqual(h2["tls"], "TLS1_3")
        self.assertEqual(h2["delay_seconds"], 15.0)

        self.assertEqual(h3["from_host"], "mail-sor-f41.google.com")
        self.assertEqual(h3["by_host"], "spam-filter-01.example.net")
        self.assertEqual(h3["delay_seconds"], -2.0)

        self.assertEqual(h4["from_host"], "spam-filter-01.example.net")
        self.assertEqual(h4["by_host"], "mx.example.com")
        self.assertEqual(h4["delay_seconds"], 82.0)

        self.assertEqual(h5["by_host"], "imap-relay-02.example.com")
        self.assertEqual(h5["delay_seconds"], 26.0)

        self.assertIsNone(h6["from_host"])
        self.assertEqual(h6["by_host"], "2002:a05:6402:1389:b0:5a1:2c3d:4e5f")
        self.assertEqual(h6["delay_seconds"], 5.0)

        # Total time from Date (20:29:50 UTC) to newest hop (20:32:01 UTC) = 2m 11s
        self.assertEqual(route["total_seconds"], 131.0)

        md = build_delivery_report_markdown(eml_text)
        self.assertIn("# Email Delivery Report\n", md)
        self.assertNotIn("received_headers.eml", md)
        self.assertIn(
            "```eml\n"
            "Subject: Multi-Hop Received Header Trace Fixture\n"
            "From: Alice Smith <alice@example.com>\n"
            "To: Bob Jones <recipient@example.com>\n"
            "Delivered-To: recipient@example.com\n"
            "Date: Tue, 01 Dec 2026 12:29:50 -0800\n"
            "```\n",
            md,
        )
        self.assertIn("```mermaid\nflowchart LR", md)
        self.assertIn('S0(["<b>Sender</b><br/><small>alice@example.com</small>"])', md)
        self.assertIn('H1["<b>Relay 1</b><br/><small>BYAPR05MB5432.namprd05.prod.outlook.com</small>"]', md)
        self.assertIn('H6["<b>Relay 6</b><br/><small>2002:a05:6402:1389:b0:5a1:2c3d:4e5f</small>"]', md)
        self.assertIn('D0(["<b>Recipient</b><br/><small>recipient@example.com</small>"])', md)
        self.assertIn('S0 -->|"5s"| H1', md)
        self.assertIn('H2 -->|"⚠ -2s (clock skew)"| H3', md)
        self.assertIn('H5 -->|"5s"| H6', md)
        self.assertIn('H6 -->|"Delivered"| D0', md)
        self.assertIn("classDef origin", md)
        self.assertNotIn("classDef proto_", md)
        self.assertIn("classDef dest", md)
        self.assertNotIn("## Hop Summary", md)
        self.assertIn("| Relay | Host | Timestamp | Delay |\n| :---: | --- | --- | :---: |", md)
        self.assertIn("| Sender | Alice Smith &lt;alice@example.com&gt; | Tue, 01 Dec 2026 12:29:50 -0800 | 0s |", md)
        self.assertIn("| Relay 1 | BYAPR05MB5432.namprd05.prod.outlook.com | Tue, 01 Dec 2026 20:29:55 +0000 | 5s |", md)
        self.assertIn("| Relay 6 | 2002:a05:6402:1389:b0:5a1:2c3d:4e5f | Tue, 01 Dec 2026 12:32:01 -0800 (PST) | 5s |", md)
        self.assertIn("| Recipient | recipient@example.com |  | 2m 11s |", md)
        self.assertNotIn("- **Hops**:", md)
        self.assertNotIn("## Delay Breakdown", md)
        pie_section = md[md.index("```mermaid\npie\n"):]
        self.assertIn("```mermaid\npie\n", pie_section)
        self.assertNotIn("    title ", pie_section)
        # Slices stay in chronological delivery order (Relay 1 -> Relay 2 -> Relay 4 -> Relay 5 -> Relay 6); clock-skewed Relay 3 excluded
        self.assertIn('"Relay 4: 62%" : 82', pie_section)
        self.assertNotIn('"Relay 3', pie_section)
        self.assertLess(
            pie_section.index('"Relay 1: 4%" : 5'),
            pie_section.index('"Relay 2: 11%" : 15'),
        )
        self.assertLess(
            pie_section.index('"Relay 2: 11%" : 15'),
            pie_section.index('"Relay 4: 62%" : 82'),
        )
        self.assertLess(
            pie_section.index('"Relay 4: 62%" : 82'),
            pie_section.index('"Relay 5: 20%" : 26'),
        )
        self.assertLess(
            pie_section.index('"Relay 5: 20%" : 26'),
            pie_section.index('"Relay 6: 4%" : 5'),
        )
        # Verify report section order: eml block -> table -> pie chart -> flowchart
        self.assertLess(md.index("```eml\n"), md.index("| Relay | Host |"))
        self.assertLess(md.index("| Relay | Host |"), md.index("```mermaid\npie\n"))
        self.assertLess(md.index("```mermaid\npie\n"), md.index("```mermaid\nflowchart LR\n"))

    def test_delivery_route_edge_cases_and_command(self):
        # 1. No Received headers -> empty report output
        no_received = "From: a@example.com\nSubject: Plain\n\nBody text\n"
        self.assertEqual(build_delivery_report_markdown(no_received), "")

        # 2. Body Received: lines must be ignored; missing Date: starts at Relay 1
        eml_with_body_received = (
            "Received: from relay2.example.com by mx.example.org with ESMTPS; "
            "Mon, 07 Dec 2026 10:01:30 +0000\r\n"
            "Received: from client.example.com by relay2.example.com with SMTP; "
            "Mon, 07 Dec 2026 10:00:00 +0000\r\n"
            "Subject: No Date Header\r\n"
            "\r\n"
            "Forwarded message:\r\n"
            "Received: from fake.body.example by ignored.example with SMTP; "
            "Mon, 07 Dec 2026 09:00:00 +0000\r\n"
        )
        route = parse_delivery_route(eml_with_body_received)
        self.assertIsNone(route["date"])
        self.assertEqual(len(route["hops"]), 2)
        self.assertEqual(route["total_seconds"], 90.0)
        md = build_delivery_report_markdown(eml_with_body_received)
        self.assertNotIn("S0(", md)
        self.assertNotIn("fake.body.example", md)
        self.assertIn('H1 -->|"1m 30s"| H2', md)

        # 3. Multiple recipients deduplication, 3-address overflow cap (+N more), 48-char truncation & 0s relay in pie chart
        long_sender = "very.long.sender.address.name.that.exceeds.limit@subdomain.example.com"
        multi_rcpt = (
            "From sender@example.com Mon Dec  7 10:02:00 2026\n"
            "Delivered-To: bob@example.com\n"
            "Received: from c.example.com by d.example.com with ESMTPS; "
            "Mon, 07 Dec 2026 10:02:00 +0000\n"
            "Received: from b.example.com by c.example.com with SMTP; "
            "Mon, 07 Dec 2026 10:01:00 +0000\n"
            "Received: from a.example.com by b.example.com with esmtps; "
            "Mon, 07 Dec 2026 10:01:00 +0000\n"
            f"From: Alice <{long_sender}>\n"
            "To: Bob <bob@example.com>, Carol <carol@example.com>, "
            "Dave <dave@example.com>, Eve <eve@example.com>, "
            "Frank <frank@example.com>, Grace <grace@example.com>\n"
            "Cc: Heidi <heidi@example.com>\n"
            "\nBody\n"
        )
        md_multi = build_delivery_report_markdown(multi_rcpt)
        self.assertIn(
            f'S0(["<b>Sender</b><br/><small>{long_sender[:47]}…</small>"])',
            md_multi,
        )
        self.assertIn(
            'D0(["<b>Recipient</b><br/><small>bob@example.com<br/>carol@example.com'
            '<br/>dave@example.com<br/>+4 more</small>"])',
            md_multi,
        )
        self.assertIn('"Relay 2: 0%" : 0', md_multi)
        self.assertIn('"Relay 3: 100%" : 60', md_multi)

        # 4. Security hardening: neutralize HTML, Markdown links/images, backslash+pipe, and code-fence breakouts
        malicious_eml = (
            "Received: from a.example.com by evil|<img/src=x>```host.example; "
            "Mon, 07 Dec 2026 10:01:00 +0000\n"
            'From: "Evil\\|Sender <script>alert(1)</script>" <"a```b"@evil.example>\n'
            "To: Victim <victim@example.com>\n"
            "Subject: =?UTF-8?B?PGltZyBzcmM9eCBvbmVycm9yPWFsZXJ0KDEpPgphW3R5XShodHRwczovL2V2aWwuZXhhbXBsZS9wLnBuZyk=?=\n"
            "\nBody\n"
        )
        md_safe = build_delivery_report_markdown(malicious_eml)
        # Outside the ```eml fenced header block, raw HTML/Markdown/fences must be neutralized
        after_eml_block = md_safe.split("```\n\n| Relay |", 1)[1]
        self.assertNotIn("<script>", after_eml_block)
        self.assertNotIn("<img", after_eml_block)
        self.assertNotIn("```host", md_safe)
        self.assertIn("Evil\\\\\\|Sender", after_eml_block)
        self.assertIn("evil\\|&lt;img/src=x&gt;\\`\\`\\`host.example", after_eml_block)
        # Triple backticks inside header values cannot break out of the ```eml or ```mermaid fences
        self.assertEqual(md_safe.count("```eml"), 1)
        self.assertEqual(md_safe.count("```mermaid"), 1)

        # 5. Duration & delay helpers
        self.assertEqual(format_duration_seconds(0), "0s")
        self.assertEqual(format_duration_seconds(3665), "1h 1m 5s")
        self.assertEqual(format_hop_delay(5), "5s")
        self.assertEqual(format_hop_delay(-12), "⚠ -12s (clock skew)")
        self.assertIsNone(format_hop_delay(None))

        # 6. Command visibility, enabled state, 64KB scan cap, and unique scratch tab naming
        class MockScratchView:
            def __init__(self):
                self.scratch = False
                self._name = None
                self.syntax = None
                self.appended = ""

            def set_scratch(self, val):
                self.scratch = val

            def set_name(self, name):
                self._name = name

            def name(self):
                return self._name

            def assign_syntax(self, syntax):
                self.syntax = syntax

            def run_command(self, cmd, args=None):
                if cmd == "append" and args:
                    self.appended += args.get("characters", "")

        class MockWindow:
            def __init__(self):
                self.created = []

            def views(self):
                return list(self.created)

            def new_file(self):
                v = MockScratchView()
                self.created.append(v)
                return v

        class MockRegion:
            def __init__(self, a, b):
                self.a = a
                self.b = b

        class MockView:
            def __init__(self, text, scopes, window):
                self._text = text
                self._scopes = scopes
                self._window = window
                self.last_read_len = 0

            def sel(self):
                return [MockRegion(0, 0)]

            def match_selector(self, pt, selector):
                return any(s.startswith(selector.strip()) for s in self._scopes)

            def size(self):
                return len(self._text)

            def substr(self, rgn):
                chunk = self._text[rgn.a:rgn.b]
                self.last_read_len = len(chunk)
                return chunk

            def window(self):
                return self._window

        win = MockWindow()
        large_eml = eml_with_body_received + ("A" * 100000)
        eml_view = MockView(large_eml, ["text.eml"], win)
        cmd = EmailGenerateDeliveryReportCommand()
        cmd.view = eml_view
        self.assertTrue(cmd.is_visible())
        self.assertTrue(cmd.is_enabled())
        cmd.run(None)
        self.assertEqual(eml_view.last_read_len, 65536)
        self.assertEqual(len(win.created), 1)
        scratch = win.created[0]
        self.assertTrue(scratch.scratch)
        self.assertEqual(scratch.name(), "email-delivery-report.md")
        self.assertEqual(scratch.syntax, "Packages/Markdown/Markdown.sublime-syntax")
        self.assertIn("```mermaid", scratch.appended)
        self.assertIn("relay2.example.com", scratch.appended)

        # Running again deduplicates the open report scratch tab name
        cmd.run(None)
        self.assertEqual(len(win.created), 2)
        self.assertEqual(win.created[1].name(), "email-delivery-report-2.md")

        py_cmd = EmailGenerateDeliveryReportCommand()
        py_cmd.view = MockView("print(1)", ["source.python"], win)
        self.assertFalse(py_cmd.is_visible())
        self.assertFalse(py_cmd.is_enabled())

    def test_anonymize_email_addresses_names_and_safeguards(self):
        b64_payload = "SGVsbG8gd29ybGQhIFRoaXMgaXMgYSBCYXNlNjQgcGF5bG9hZCB3aXRoIGFsaWNlQGFjbWUuY29t"
        raw_eml = (
            "From alice@acme.com Mon Dec  1 14:22:09 2026\r\n"
            "Received: from mail.acme.com ([198.51.100.10])\r\n"
            "\tby mx.corp.org with ESMTPS for <bob@corp.org>; Mon, 01 Dec 2026 14:22:09 +0000\r\n"
            "From: Alice Smith <alice@acme.com>\r\n"
            "To: \"Bob Jones\" <bob@corp.org>, =?utf-8?B?Q2Fyb2wgV2FuZw==?= <carol@corp.org>\r\n"
            "Reply-To: noreply+alerts@acme.com\r\n"
            "Subject: Follow-up for Alice Smith and Bob Jones\r\n"
            "Message-ID: <unique-msg-001@mail.acme.com>\r\n"
            "In-Reply-To: <parent-msg-000@mail.corp.org>\r\n"
            "References: <root-000@mail.corp.org> <parent-msg-000@mail.corp.org>\r\n"
            "Content-Type: multipart/mixed; boundary=\"--=_Part_alice@acme.com_01\"\r\n"
            "\r\n"
            "----=_Part_alice@acme.com_01\r\n"
            "Content-Type: text/plain; charset=\"utf-8\"\r\n"
            "\r\n"
            "Hi Bob Jones,\r\n"
            "Please reply to ALICE@ACME.COM or mailto:bob@corp.org.\r\n"
            "Best, Alice Smith (cc Carol Wang)\r\n"
            "\r\n"
            "----=_Part_alice@acme.com_01\r\n"
            "Content-Type: application/octet-stream; name=\"data.bin\"\r\n"
            "Content-ID: <cid-001@mail.acme.com>\r\n"
            "Content-Transfer-Encoding: base64\r\n"
            "\r\n"
            + b64_payload + "\r\n"
            "----=_Part_alice@acme.com_01--\r\n"
        )

        result, stats = anonymize_email_text(raw_eml, rng=random.Random(42))

        # Consistent 1-to-1 mapping across MBOX From, headers, and body
        from_line = [l for l in result.splitlines() if l.startswith("From: ")][0]
        alice_fake_email = from_line.split("<")[1].split(">")[0]
        alice_fake_name = from_line[len("From: "):from_line.index(" <")]
        self.assertTrue(alice_fake_email.endswith(("@example.com", "@example.org", "@example.net")))
        self.assertIn(f"From {alice_fake_email} Mon Dec  1 14:22:09 2026\r\n", result)
        self.assertIn(f"Please reply to {alice_fake_email} or mailto:", result)
        self.assertIn(f"Best, {alice_fake_name} (cc ", result)

        # Original addresses and names are gone (except inside preserved IDs/boundaries/Base64)
        self.assertEqual(stats["addresses"], 4)
        self.assertGreaterEqual(stats["names"], 3)
        self.assertNotIn("Alice Smith", result)
        self.assertNotIn("Bob Jones", result)
        self.assertNotIn("Carol Wang", result)
        self.assertNotIn("ALICE@ACME.COM", result)
        self.assertNotIn("bob@corp.org", result)
        self.assertNotIn("carol@corp.org", result)
        self.assertNotIn("noreply+alerts@acme.com", result)

        # System role prefix preserved on RFC 2606 domain
        self.assertIn("Reply-To: noreply@example.", result)

        # Safeguards: Message-ID, In-Reply-To, References, Content-ID, boundary, Base64, CRLF preserved
        self.assertIn("Message-ID: <unique-msg-001@mail.acme.com>\r\n", result)
        self.assertIn("In-Reply-To: <parent-msg-000@mail.corp.org>\r\n", result)
        self.assertIn("References: <root-000@mail.corp.org> <parent-msg-000@mail.corp.org>\r\n", result)
        self.assertIn("Content-ID: <cid-001@mail.acme.com>\r\n", result)
        self.assertIn("----=_Part_alice@acme.com_01\r\n", result)
        self.assertIn(b64_payload + "\r\n", result)

        # Command visibility, enabled state, and in-place replacement
        class MockRegion:
            def __init__(self, a, b):
                self.a = a
                self.b = b

            def empty(self):
                return self.a == self.b

        class MockView:
            def __init__(self, is_eml, text=""):
                self._is_eml = is_eml
                self._text = text

            def sel(self):
                return [MockRegion(0, 0)]

            def size(self):
                return len(self._text)

            def substr(self, rgn):
                return self._text[rgn.a:rgn.b]

            def replace(self, edit, rgn, replacement):
                self._text = self._text[:rgn.a] + replacement + self._text[rgn.b:]

            def match_selector(self, pt, sel):
                return self._is_eml and sel == "text.eml"

        cmd = EmailAnonymizeCommand()
        eml_view = MockView(True, "From: Alice Smith <alice@acme.com>\n\nHi Alice Smith\n")
        cmd.view = eml_view
        self.assertTrue(cmd.is_visible())
        self.assertTrue(cmd.is_enabled())
        cmd.run(None)
        self.assertNotIn("alice@acme.com", eml_view._text)
        self.assertNotIn("Alice Smith", eml_view._text)

        cmd.view = MockView(False, "print(1)")
        self.assertFalse(cmd.is_visible())
        self.assertFalse(cmd.is_enabled())

        # Bare selection, no-space quoted display name, and forwarded body header
        bare_out, bare_stats = anonymize_email_text(
            "Jane Doe <jane.doe@something.com>", rng=random.Random(7)
        )
        self.assertNotIn("Jane Doe", bare_out)
        self.assertNotIn("jane.doe@something.com", bare_out)
        self.assertRegex(bare_out, r"^[A-Z][a-z]+ [A-Z][a-z]+ <[a-z]+\.[a-z]+@example\.(?:com|org|net)>$")
        self.assertEqual(bare_stats, {"addresses": 1, "names": 1})

        nospace_out, _ = anonymize_email_text(
            'From: "Jane Doe"<jane.doe@something.com>\n', rng=random.Random(7)
        )
        self.assertNotIn("Jane Doe", nospace_out)
        self.assertRegex(nospace_out, r'^From: "[A-Z][a-z]+ [A-Z][a-z]+"<[a-z]+\.[a-z]+@example\.(?:com|org|net)>\n$')

        fwd_out, _ = anonymize_email_text(
            "Subject: Fwd\n\n> From: Dana Lee <dana@company.io>\nHi Dana Lee,\n",
            rng=random.Random(7),
        )
        self.assertNotIn("Dana Lee", fwd_out)
        self.assertNotIn("dana@company.io", fwd_out)
        fwd_name = fwd_out.split("> From: ")[1].split(" <")[0]
        self.assertIn(f"Hi {fwd_name},\n", fwd_out)

    def test_encode_base64_and_quoted_printable_commands(self):
        # 1. Base64 wrapping at 76 chars and round-trip with UTF-8
        original = "Hello from email.sublime-syntax!\nLine 2 with UTF-8: café 🚀 " + ("x" * 60)
        encoded_b64 = encode_base64(original, line_width=76)
        for line in encoded_b64.splitlines():
            self.assertLessEqual(len(line), 76)
        self.assertEqual(decode_base64(encoded_b64), original)
        self.assertEqual(encode_base64(""), "")

        # 2. Quoted-Printable soft line breaks, trailing whitespace, '=' escaping, and round-trip
        qp_original = (
            "Café = 100% ready for testing with a long line that should soft-wrap cleanly "
            "at seventy-six characters.   \nSecond line\t"
        )
        encoded_qp = encode_quoted_printable(qp_original, line_width=76)
        self.assertIn("=\n", encoded_qp)
        self.assertIn("=3D", encoded_qp)
        self.assertIn("=20\n", encoded_qp)
        self.assertTrue(encoded_qp.endswith("=09"))
        for line in encoded_qp.splitlines():
            self.assertLessEqual(len(line), 76)
        self.assertEqual(decode_quoted_printable(encoded_qp, charset="utf-8"), qp_original)
        self.assertEqual(encode_quoted_printable(""), "")

        # 3. Command visibility, enabled state, selection & line fallback
        class MockRegion:
            def __init__(self, a, b):
                self.a = a
                self.b = b

            def empty(self):
                return self.a == self.b

        class MockView:
            def __init__(self, text, scopes, sels=None):
                self._text = text
                self._scopes = scopes
                self._sels = sels if sels is not None else [MockRegion(0, 0)]

            def sel(self):
                return list(self._sels)

            def line(self, rgn):
                pt = rgn.b if hasattr(rgn, "b") else rgn
                start = self._text.rfind("\n", 0, pt) + 1
                end = self._text.find("\n", pt)
                if end == -1:
                    end = len(self._text)
                return MockRegion(start, end)

            def substr(self, rgn):
                return self._text[rgn.a:rgn.b]

            def replace(self, edit, rgn, replacement):
                self._text = self._text[:rgn.a] + replacement + self._text[rgn.b:]

            def match_selector(self, pt, selector):
                return any(s.startswith(selector.strip()) for s in self._scopes)

        # Empty line -> visible in text.eml, disabled
        empty_view = MockView("", ["text.eml"])
        for cls in (EmailEncodeBase64Command, EmailEncodeQuotedPrintableCommand):
            cmd = cls()
            cmd.view = empty_view
            self.assertTrue(cmd.is_visible())
            self.assertFalse(cmd.is_enabled())

        # Selection encoding for Base64
        b64_view = MockView("Body: Hello Café", ["text.eml"], [MockRegion(6, 16)])
        b64_cmd = EmailEncodeBase64Command()
        b64_cmd.view = b64_view
        self.assertTrue(b64_cmd.is_visible())
        self.assertTrue(b64_cmd.is_enabled())
        b64_cmd.run(None)
        self.assertEqual(b64_view._text, "Body: " + encode_base64("Hello Café"))

        # Empty selection falls back to current line for Quoted-Printable
        qp_view = MockView("Café = 100%\nNext line", ["text.eml"], [MockRegion(2, 2)])
        qp_cmd = EmailEncodeQuotedPrintableCommand()
        qp_cmd.view = qp_view
        self.assertTrue(qp_cmd.is_visible())
        self.assertTrue(qp_cmd.is_enabled())
        qp_cmd.run(None)
        self.assertEqual(qp_view._text, "Caf=C3=A9 =3D 100%\nNext line")

    def test_settings_menus_commands_and_hover_toggle(self):
        repo_root = os.path.dirname(os.path.dirname(__file__))

        # Email.sublime-settings parses cleanly (stripping // comments) and matches defaults
        settings_path = os.path.join(repo_root, SETTINGS_FILE)
        with open(settings_path, "r", encoding="utf-8") as handle:
            raw_settings = re.sub(r"^\s*//.*$", "", handle.read(), flags=re.M)
        parsed_settings = json.loads(raw_settings)
        self.assertEqual(parsed_settings, SETTINGS_DEFAULTS)

        # Commands and menus are valid JSON and wire up all new commands
        with open(os.path.join(repo_root, "Default.sublime-commands"), "r", encoding="utf-8") as handle:
            commands = json.load(handle)
        command_names = {entry["command"] for entry in commands}
        for expected_cmd in (
            "email_preview",
            "email_new_template",
            "email_edit_settings",
        ):
            self.assertIn(expected_cmd, command_names)
        self.assertNotIn("email_preview_in_browser", command_names)

        with open(os.path.join(repo_root, "Context.sublime-menu"), "r", encoding="utf-8") as handle:
            context_menu = json.load(handle)
        root_children = context_menu[0]["children"]
        top_commands = {entry.get("command") for entry in root_children}
        self.assertIn("email_preview", top_commands)
        self.assertNotIn("email_preview_in_browser", top_commands)
        templates_menu = next(e for e in root_children if e.get("id") == "email_templates")
        self.assertEqual(
            [c["args"]["template"] for c in templates_menu["children"]],
            ["plain", "html", "multipart"],
        )
        self.assertTrue(all(c["args"]["context_menu"] is True for c in templates_menu["children"]))

        with open(os.path.join(repo_root, "Main.sublime-menu"), "r", encoding="utf-8") as handle:
            main_menu = json.load(handle)
        self.assertIn("email_edit_settings", json.dumps(main_menu))

        with open(os.path.join(repo_root, "Side Bar.sublime-menu"), "r", encoding="utf-8") as handle:
            sidebar_menu = json.load(handle)
        sidebar_templates = sidebar_menu[0]["children"][0]["children"]
        self.assertEqual(
            [c["args"]["template"] for c in sidebar_templates],
            ["plain", "html", "multipart"],
        )
        self.assertTrue(all("paths" in c["args"] for c in sidebar_templates))

        # get_setting falls back to defaults when sublime is unavailable
        self.assertTrue(get_setting("hover_enabled"))

        # EmailViewListener.on_hover respects hover_enabled=False
        class DummySettings:
            def __init__(self, data):
                self._data = data

            def get(self, key, default=None):
                return self._data.get(key, default)

        class DummySublime:
            def __init__(self, data):
                self._data = data

            def load_settings(self, _name):
                return DummySettings(self._data)

        class DummyView:
            def __init__(self):
                self.popup_shown = False

            def match_selector(self, _pt, _sel):
                return True

            def show_popup(self, *args, **kwargs):
                self.popup_shown = True

        with mock.patch.object(email_plugin, "sublime", DummySublime({"hover_enabled": False})):
            self.assertFalse(get_setting("hover_enabled"))
            view = DummyView()
            listener = EmailViewListener(view)
            listener.on_hover(0, 1)
            self.assertFalse(view.popup_shown)

        # EmailEditSettingsCommand delegates to Sublime's edit_settings command
        class DummyWindow:
            def __init__(self):
                self.calls = []

            def run_command(self, name, args=None):
                self.calls.append((name, args))

        win = DummyWindow()
        edit_cmd = EmailEditSettingsCommand()
        edit_cmd.window = win
        edit_cmd.run()
        self.assertEqual(len(win.calls), 1)
        self.assertEqual(win.calls[0][0], "edit_settings")
        self.assertTrue(win.calls[0][1]["base_file"].endswith("/" + SETTINGS_FILE))

    def test_email_templates_and_command(self):
        fixed_now = datetime(2026, 12, 14, 18, 30, 0, tzinfo=timezone.utc)
        for key, expected_ct in (
            ("plain", 'Content-Type: text/plain; charset="UTF-8"'),
            ("html", 'Content-Type: text/html; charset="UTF-8"'),
            ("multipart", 'Content-Type: multipart/mixed; boundary="mixed-boundary"'),
        ):
            rendered = build_email_template(key, now=fixed_now)
            self.assertIn("From: Sender <${1:sender@example.com}>", rendered)
            self.assertIn("To: Recipient <${2:recipient@example.com}>", rendered)
            self.assertIn("Date: Mon, 14 Dec 2026 18:30:00 +0000", rendered)
            self.assertIn("Message-ID: <msg-", rendered)
            self.assertIn("MIME-Version: 1.0", rendered)
            self.assertIn(expected_ct, rendered)
            self.assertIn("${0:", rendered)

        class MockSettings:
            def __init__(self):
                self.values = {}

            def set(self, key, value):
                self.values[key] = value

        class MockNewView:
            def __init__(self, name="", file_name=None, is_email=True):
                self._name = name
                self._file_name = file_name
                self._is_email = is_email
                self._settings = MockSettings()
                self.syntax = None
                self.snippet = None

            def name(self):
                return self._name

            def set_name(self, name):
                self._name = name

            def file_name(self):
                return self._file_name

            def settings(self):
                return self._settings

            def assign_syntax(self, syntax):
                self.syntax = syntax

            def run_command(self, cmd, args=None):
                if cmd == "insert_snippet":
                    self.snippet = args["contents"]

            def match_selector(self, _pt, selector):
                return self._is_email and selector == "text.eml"

        class MockWindow:
            def __init__(self, views=None, active=None):
                self._views = list(views or [])
                self._active = active

            def views(self):
                return list(self._views)

            def active_view(self):
                return self._active

            def new_file(self):
                v = MockNewView()
                self._views.append(v)
                return v

        existing_plain = MockNewView(name="plain.eml", is_email=False)
        win = MockWindow(views=[existing_plain], active=existing_plain)
        cmd = EmailNewTemplateCommand()
        cmd.window = win

        # Command palette is always visible; context menu respects text.eml scope
        self.assertTrue(cmd.is_visible(template="plain", context_menu=False))
        self.assertFalse(cmd.is_visible(template="plain", context_menu=True))
        existing_plain._is_email = True
        self.assertTrue(cmd.is_visible(template="plain", context_menu=True))

        cmd.run(template="plain")
        created = win._views[-1]
        self.assertEqual(created.name(), "plain-2.eml")
        self.assertEqual(created.syntax, "scope:text.eml")
        self.assertIn("Content-Type: text/plain", created.snippet)

        # Sidebar invocation resolves default_dir from folder or file paths
        tests_dir = os.path.dirname(__file__)
        cmd.run(template="html", paths=[tests_dir])
        self.assertEqual(win._views[-1].settings().values.get("default_dir"), tests_dir)
        cmd.run(template="multipart", paths=[__file__])
        self.assertEqual(win._views[-1].settings().values.get("default_dir"), tests_dir)

    def test_preview_extraction_sanitization_and_rendering(self):
        png_b64 = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNkYAAAAAYAAjCB0C8AAAAASUVORK5CYII="
        sample_eml = (
            "From: Alice <alice@example.com>\r\n"
            "To: Bob <bob@example.com>\r\n"
            "Date: Mon, 14 Dec 2026 18:30:00 +0000\r\n"
            "Subject: Preview <Test>\r\n"
            "MIME-Version: 1.0\r\n"
            'Content-Type: multipart/related; boundary="rel-bound"\r\n'
            "\r\n"
            "--rel-bound\r\n"
            'Content-Type: text/html; charset="UTF-8"\r\n'
            "\r\n"
            '<html><body><p onclick="alert(1)">Hello</p>'
            "<script>evil()</script>"
            '<a href="javascript:alert(1)">bad</a>'
            '<a href="https://example.com">ok</a>'
            '<img src="cid:logo@example.com" alt="Logo">'
            '<img src="https://tracker.example.com/px.gif" alt="Pixel">'
            "</body></html>\r\n"
            "--rel-bound\r\n"
            'Content-Type: image/png; name="logo.png"\r\n'
            "Content-Transfer-Encoding: base64\r\n"
            "Content-ID: <logo@example.com>\r\n"
            'Content-Disposition: attachment; filename="logo.png"\r\n'
            "\r\n"
            + png_b64
            + "\r\n--rel-bound--\r\n"
        )

        preview = extract_email_preview(sample_eml)
        header_dict = dict(preview["headers"])
        self.assertEqual(header_dict["Subject"], "Preview <Test>")
        self.assertIn("logo@example.com", preview["cid_map"])
        self.assertEqual(len(preview["attachments"]), 1)
        self.assertEqual(preview["attachments"][0]["filename"], "logo.png")

        # Minihtml sanitization: blocks script/JS/remote image, resolves cid:
        sanitized_html, blocked = sanitize_email_html(
            preview["body_html"],
            cid_map=preview["cid_map"],
        )
        self.assertEqual(blocked, 1)
        self.assertNotIn("<script", sanitized_html)
        self.assertNotIn("evil()", sanitized_html)
        self.assertNotIn("onclick", sanitized_html)
        self.assertNotIn("javascript:", sanitized_html)
        self.assertIn('href="https://example.com"', sanitized_html)
        self.assertIn("data:image/png;base64,", sanitized_html)
        self.assertIn("[blocked image: Pixel]", sanitized_html)

        # Minihtml preview renders escaped headers, blocked-image notice, and attachments
        mini = build_preview_minihtml(preview)
        self.assertIn("Preview &lt;Test&gt;", mini)
        self.assertIn("1 remote image(s) not shown.", mini)
        self.assertIn("logo.png", mini)
        self.assertIn("data:image/png;base64,", mini)

        # MBOX extraction previews only the first message
        mbox = (
            "From alice@example.com Mon Dec 14 18:00:00 2026\n"
            "Subject: First\n\nBody one\n"
            "From bob@example.com Mon Dec 14 19:00:00 2026\n"
            "Subject: Second\n\nBody two\n"
        )
        mbox_preview = extract_email_preview(mbox)
        self.assertEqual(dict(mbox_preview["headers"])["Subject"], "First")
        self.assertIn("Body one", mbox_preview["body_text"])
        self.assertNotIn("Body two", mbox_preview["body_text"])

    def test_preview_commands_and_sheet_lifecycle(self):
        class MockSheet:
            def __init__(self, name, contents, window):
                self._name = name
                self._contents = contents
                self._window = window

            def window(self):
                return self._window

            def set_name(self, name):
                self._name = name

            def set_contents(self, contents):
                self._contents = contents

        class MockWindow:
            def __init__(self):
                self.sheets = []
                self.selected = None
                self.focused = None

            def new_html_sheet(self, name, contents, _flags=0):
                s = MockSheet(name, contents, self)
                self.sheets.append(s)
                return s

            def select_sheets(self, sheets):
                self.selected = sheets

            def focus_view(self, view):
                self.focused = view

        class MockView:
            def __init__(self, text, is_email=True):
                self._text = text
                self._is_email = is_email
                self._window = MockWindow()
                self._sheet = object()

            def id(self):
                return 4242

            def size(self):
                return len(self._text)

            def substr(self, rgn):
                return self._text[rgn.a:rgn.b]

            def file_name(self):
                return "/tmp/sample.eml"

            def window(self):
                return self._window

            def sheet(self):
                return self._sheet

            def match_selector(self, _pt, selector):
                return self._is_email and selector == "text.eml"

        view = MockView("From: a@example.com\nSubject: Hi\n\nHello world\n")
        cmd = EmailPreviewCommand()
        cmd.view = view
        self.assertTrue(cmd.is_visible())
        self.assertTrue(cmd.is_enabled())

        try:
            cmd.run(None)
            self.assertEqual(len(view._window.sheets), 1)
            sheet = view._window.sheets[0]
            self.assertEqual(sheet._name, "Preview: sample.eml")
            self.assertIn("Hello world", sheet._contents)

            # Second run refreshes existing sheet instead of opening a duplicate
            view._text = "From: a@example.com\nSubject: Updated\n\nNew body\n"
            cmd.run(None)
            self.assertEqual(len(view._window.sheets), 1)
            self.assertIn("New body", sheet._contents)

            # Closing view cleans up tracked preview sheet
            EmailViewListener(view).on_close()
            self.assertNotIn(view.id(), email_plugin._PREVIEW_SHEETS)
        finally:
            email_plugin._PREVIEW_SHEETS.pop(view.id(), None)
            email_plugin._PREVIEW_GENERATIONS.pop(view.id(), None)

    def test_context_aware_comment_toggling_and_keymaps(self):
        # Pure helper tests (header lines, folded continuations, selections)
        self.assertEqual(
            toggle_header_comment_on_line("Subject: Hello World"),
            "Subject: ( Hello World )",
        )
        self.assertEqual(
            toggle_header_comment_on_line("Subject: ( Hello World )"),
            "Subject: Hello World",
        )
        self.assertEqual(
            toggle_header_comment_on_line("Subject: (compact)"),
            "Subject: compact",
        )
        self.assertEqual(toggle_header_comment_on_line("X-Note:"), "X-Note: ( )")
        self.assertEqual(
            toggle_header_comment_on_line("  folded continuation"),
            "  ( folded continuation )",
        )
        self.assertEqual(
            toggle_header_comment_on_line("  ( folded continuation )"),
            "  folded continuation",
        )
        self.assertEqual(
            toggle_header_comment_selection("  urgent  "),
            "  ( urgent )  ",
        )
        self.assertEqual(
            toggle_header_comment_selection("  ( urgent )  "),
            "  urgent  ",
        )
        self.assertEqual(toggle_header_comment_selection("   "), "( )")

        # Keymap files are valid JSON and bind email_toggle_comment on text.eml
        repo_root = os.path.dirname(os.path.dirname(__file__))
        for keymap_file, expected_key in (
            ("Default (OSX).sublime-keymap", "super+/"),
            ("Default (Linux).sublime-keymap", "ctrl+/"),
            ("Default (Windows).sublime-keymap", "ctrl+/"),
        ):
            with open(os.path.join(repo_root, keymap_file), "r", encoding="utf-8") as handle:
                bindings = json.load(handle)
            self.assertEqual(len(bindings), 1)
            self.assertEqual(bindings[0]["keys"], [expected_key])
            self.assertEqual(bindings[0]["command"], "email_toggle_comment")
            self.assertEqual(bindings[0]["context"][0]["operand"], "text.eml")

        class MockRegion:
            def __init__(self, a, b):
                self.a = a
                self.b = b

            def empty(self):
                return self.a == self.b

        class MockView:
            def __init__(self, text, header_end, sels):
                self._text = text
                self._header_end = header_end
                self._sels = sels
                self.commands = []

            def sel(self):
                return list(self._sels)

            def line(self, rgn):
                pt = rgn.a if hasattr(rgn, "a") else rgn
                start = self._text.rfind("\n", 0, pt) + 1
                end = self._text.find("\n", pt)
                if end == -1:
                    end = len(self._text)
                return MockRegion(start, end)

            def lines(self, rgn):
                lo, hi = min(rgn.a, rgn.b), max(rgn.a, rgn.b)
                result = []
                pos = self.line(lo).a
                while pos <= len(self._text):
                    lr = self.line(pos)
                    result.append(lr)
                    if lr.b >= hi or lr.b >= len(self._text):
                        break
                    pos = lr.b + 1
                return result

            def substr(self, rgn):
                return self._text[rgn.a:rgn.b]

            def replace(self, edit, rgn, replacement):
                self._text = self._text[:rgn.a] + replacement + self._text[rgn.b:]

            def match_selector(self, pt, selector):
                if selector == "text.eml":
                    return True
                if selector == "meta.block.header.eml":
                    return pt < self._header_end
                return False

            def run_command(self, name, args=None):
                self.commands.append((name, args))

        eml = "From: alice@example.com\nSubject: Hello\n\nBody line\n"
        header_end = eml.index("\n\n")

        # 1. Caret in header toggles RFC 5322 ( ... ) comment
        v1 = MockView(eml, header_end, [MockRegion(eml.index("Hello"), eml.index("Hello"))])
        cmd = EmailToggleCommentCommand()
        cmd.view = v1
        cmd.run(None)
        self.assertEqual(v1._text, "From: alice@example.com\nSubject: ( Hello )\n\nBody line\n")
        self.assertEqual(v1.commands, [])

        # 2. Inline selection inside header wraps only selection
        v2 = MockView(eml, header_end, [MockRegion(eml.index("Hello"), eml.index("Hello") + 5)])
        cmd.view = v2
        cmd.run(None)
        self.assertEqual(v2._text, "From: alice@example.com\nSubject: ( Hello )\n\nBody line\n")

        # 3. Caret in body delegates to Sublime's toggle_comment (> )
        body_pt = eml.index("Body line")
        v3 = MockView(eml, header_end, [MockRegion(body_pt, body_pt)])
        cmd.view = v3
        cmd.run(None)
        self.assertEqual(v3.commands, [("toggle_comment", {"block": False})])

        # 4. Mixed header + body selection delegates to toggle_comment
        v4 = MockView(eml, header_end, [MockRegion(0, body_pt)])
        cmd.view = v4
        cmd.run(None)
        self.assertEqual(v4.commands, [("toggle_comment", {"block": False})])


if __name__ == '__main__':
    unittest.main()
