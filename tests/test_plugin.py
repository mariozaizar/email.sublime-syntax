import unittest
from email_plugin import decode_encoded_words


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


if __name__ == '__main__':
    unittest.main()
