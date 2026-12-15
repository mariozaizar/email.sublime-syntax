try:
    import sublime
    import sublime_plugin
except ImportError:
    sublime = None

    class _DummyPlugin:
        class ViewEventListener:
            def __init__(self, view=None):
                self.view = view

        TextCommand = object
        WindowCommand = object

    sublime_plugin = _DummyPlugin()

import html
import mimetypes
import os
import quopri
import random
import re
from base64 import b64decode, b64encode
from datetime import datetime, timezone
from email import message_from_string
from email import policy as email_policy
from email.header import decode_header
from email.utils import format_datetime, getaddresses, parsedate_to_datetime
from html.parser import HTMLParser


def format_relative_time(dt, now=None):
    """Return a concise relative time string like '6 days ago' or 'in 2 hours'."""
    if now is None:
        now = datetime.now(timezone.utc)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    if now.tzinfo is None:
        now = now.replace(tzinfo=timezone.utc)

    delta_seconds = int((now - dt).total_seconds())
    in_future = delta_seconds < 0
    seconds = abs(delta_seconds)

    if seconds < 60:
        return 'just now'

    units = (
        (365 * 86400, 'year'),
        (30 * 86400, 'month'),
        (86400, 'day'),
        (3600, 'hour'),
        (60, 'minute'),
    )
    for unit_seconds, label in units:
        if seconds >= unit_seconds:
            count = seconds // unit_seconds
            plural = '' if count == 1 else 's'
            if in_future:
                return f'in {count} {label}{plural}'
            return f'{count} {label}{plural} ago'
    return 'just now'


def decode_encoded_words(text: str) -> str:
    """Decode RFC 2047 encoded words within a string to Unicode.

    Uses Python's standard email.header decoding with fallback error
    handling for unknown or malformed charsets.
    """
    if not text or '=?' not in text:
        return text

    try:
        unfolded = re.sub(r'\r?\n[ \t]+', ' ', text)
        decoded_pairs = decode_header(unfolded)
        parts = []
        for content, charset in decoded_pairs:
            if isinstance(content, bytes):
                encoding = (charset or 'utf-8').split('*', 1)[0]
                try:
                    parts.append(content.decode(encoding, errors='replace'))
                except (LookupError, UnicodeDecodeError):
                    parts.append(content.decode('latin1', errors='replace'))
            else:
                parts.append(str(content))
        return ''.join(parts)
    except Exception:
        return text


def _is_email_view(view) -> bool:
    """Return True if the view is using the Email syntax (text.eml)."""
    if not view or not hasattr(view, 'match_selector'):
        return False
    sels = view.sel() if hasattr(view, 'sel') else []
    pt = sels[0].b if sels else 0
    return bool(view.match_selector(pt, 'text.eml'))


def _has_quoted_printable_context(view, sel) -> bool:
    """Fast O(1) check whether cursor/selection is in a Quoted-Printable context."""
    rgn = sel if not sel.empty() else view.line(sel)
    text = view.substr(rgn)
    if re.search(r'=(?:[0-9A-Fa-f]{2}|[ \t]*(?:\r?\n|$))', text):
        return True
    if view.match_selector(sel.b, 'text.html.basic.quoted-printable'):
        return True
    # Bounded backward peek (up to 16 KB) for enclosing Content-Transfer-Encoding header
    start = max(0, sel.b - 16384)
    window_text = view.substr(_make_region(start, sel.b))
    last_cte = None
    for m in re.finditer(
        r'^Content-Transfer-Encoding:[ \t]*([^\s;]+)',
        window_text,
        re.MULTILINE | re.IGNORECASE
    ):
        last_cte = m.group(1).lower()
    return last_cte == 'quoted-printable'


class EmailDecodeEncodedWordsCommand(sublime_plugin.TextCommand):

    def run(self, edit):
        for sel in self.view.sel():
            rgn = sel if not sel.empty() else self.view.line(sel)
            text = self.view.substr(rgn)
            decoded = decode_encoded_words(text)
            if decoded != text:
                self.view.replace(edit, rgn, decoded)

    def is_visible(self):
        return _is_email_view(self.view)

    def is_enabled(self):
        if not _is_email_view(self.view):
            return False
        for sel in self.view.sel():
            rgn = sel if not sel.empty() else self.view.line(sel)
            if '=?' in self.view.substr(rgn):
                return True
        return False


def decode_base64_to_bytes(text: str) -> bytes:
    """Decode a Base64 encoded string or multi-line block to raw bytes.

    Returns the decoded bytes, or empty bytes if decoding fails.
    """
    if not text:
        return b''

    stripped = text.strip()
    if not stripped:
        return b''

    # Remove internal whitespace (spaces, tabs, newlines)
    clean_b64 = re.sub(r'\s+', '', stripped)

    # Must be at least 4 characters and contain valid Base64 characters
    if len(clean_b64) < 4 or not re.fullmatch(r'[A-Za-z0-9+/]+={0,2}', clean_b64):
        return b''

    # Pad with '=' if necessary
    padding = (4 - len(clean_b64) % 4) % 4
    clean_b64 += '=' * padding

    try:
        return b64decode(clean_b64.encode('ascii'), validate=True)
    except Exception:
        return b''


def decode_base64(text: str) -> str:
    """Decode a Base64 encoded string or multi-line block to Unicode text.

    Returns the decoded string if valid Base64 text, or original text if
    decoding fails.
    """
    raw_bytes = decode_base64_to_bytes(text)
    if not raw_bytes:
        return text

    # Avoid corrupting binary payloads (e.g. image attachments with NUL bytes)
    if b'\x00' in raw_bytes:
        return text

    try:
        return raw_bytes.decode('utf-8')
    except UnicodeDecodeError:
        try:
            return raw_bytes.decode('latin1')
        except UnicodeDecodeError:
            return raw_bytes.decode('utf-8', errors='replace')


def extract_charset(headers_text: str) -> str:
    """Extract the MIME charset parameter from headers, defaulting to utf-8."""
    if headers_text:
        match = re.search(
            r'charset=(?:"([^"]+)"|([^\s;]+))',
            headers_text,
            re.IGNORECASE
        )
        if match:
            charset = (match.group(1) or match.group(2) or '').strip(' "\'')
            if charset:
                return charset
    return 'utf-8'


def decode_quoted_printable(text: str, charset: str = 'utf-8') -> str:
    """Decode a Quoted-Printable string or multi-line block to Unicode text.

    Unwraps RFC 2045 soft line breaks (=\\n) and decodes =XX hex byte escapes
    using the declared charset with safe fallbacks. Returns original text if no
    Quoted-Printable sequences are present or if binary NUL bytes are detected.
    """
    if not text or '=' not in text:
        return text

    if not re.search(r'=(?:[0-9A-Fa-f]{2}|[ \t]*(?:\r?\n|$))', text):
        return text

    try:
        raw_bytes = quopri.decodestring(text.encode('utf-8', errors='replace'))
    except Exception:
        return text

    # Avoid corrupting binary payloads with NUL bytes
    if b'\x00' in raw_bytes:
        return text

    encoding = charset or 'utf-8'
    for enc in (encoding, 'utf-8', 'latin1'):
        try:
            return raw_bytes.decode(enc)
        except (LookupError, UnicodeDecodeError):
            continue
    return raw_bytes.decode('utf-8', errors='replace')


def extract_quoted_printable_region(view, sel):
    """Return (region, charset) for the selection or enclosing Quoted-Printable body."""
    pt = sel.b
    headers = get_mime_part_headers(view, pt)
    charset = extract_charset(headers)

    if not sel.empty():
        return sel, charset

    is_qp_part = bool(re.search(
        r'^Content-Transfer-Encoding:[ \t]*quoted-printable\b',
        headers,
        re.MULTILINE | re.IGNORECASE
    ))

    if is_qp_part:
        boundaries = get_message_boundaries(view)
        cursor_line = view.line(pt)

        # Locate enclosing part start (boundary line or start of document)
        part_start = cursor_line
        while part_start.a > 0:
            prev_line = view.line(part_start.a - 1)
            if is_boundary_line(view.substr(prev_line), boundaries):
                part_start = prev_line
                break
            part_start = prev_line

        # Find the blank line separating MIME headers from body
        max_pt = view.size()
        scan_line = part_start
        body_start_line = None
        while scan_line.b < max_pt:
            next_line = view.line(scan_line.b + 1)
            next_txt = view.substr(next_line)
            if not next_txt.strip():
                if next_line.b < max_pt:
                    body_start_line = view.line(next_line.b + 1)
                break
            if is_boundary_line(next_txt, boundaries):
                break
            scan_line = next_line

        if body_start_line is not None:
            body_end_line = body_start_line
            if is_boundary_line(view.substr(body_start_line), boundaries):
                return cursor_line, charset
            while body_end_line.b < max_pt:
                next_line = view.line(body_end_line.b + 1)
                if is_boundary_line(view.substr(next_line), boundaries):
                    break
                body_end_line = next_line
            return _make_region(body_start_line.a, body_end_line.b), charset

    # Fallback for snippets without explicit QP headers: expand across soft-wrapped lines
    line = view.line(pt)
    start_line = line
    while start_line.a > 0:
        prev_line = view.line(start_line.a - 1)
        prev_txt = view.substr(prev_line)
        if prev_txt.rstrip(' \t').endswith('='):
            start_line = prev_line
        else:
            break

    end_line = line
    max_pt = view.size()
    while end_line.b < max_pt and view.substr(end_line).rstrip(' \t').endswith('='):
        end_line = view.line(end_line.b + 1)

    return _make_region(start_line.a, end_line.b), charset


def detect_image_mime(raw_bytes: bytes, headers_text: str = '') -> str:
    """Detect image MIME type from binary magic bytes or Content-Type headers."""
    if raw_bytes.startswith(b'\x89PNG\r\n\x1a\n'):
        return 'image/png'
    if raw_bytes.startswith(b'\xff\xd8\xff'):
        return 'image/jpeg'
    if raw_bytes.startswith(b'GIF87a') or raw_bytes.startswith(b'GIF89a'):
        return 'image/gif'
    if raw_bytes.startswith(b'RIFF') and len(raw_bytes) >= 12 and raw_bytes[8:12] == b'WEBP':
        return 'image/webp'
    if raw_bytes.startswith(b'BM'):
        return 'image/bmp'
    if raw_bytes.startswith(b'\x00\x00\x01\x00') or raw_bytes.startswith(b'\x00\x00\x02\x00'):
        return 'image/x-icon'

    if headers_text:
        ct_match = re.search(
            r'^Content-Type:[ \t]*(image/[a-zA-Z0-9_+.-]+)',
            headers_text,
            re.MULTILINE | re.IGNORECASE
        )
        if ct_match:
            return ct_match.group(1).lower()

    return 'image/jpeg'


MIME_EXTENSION_FALLBACKS = {
    'message/rfc822': '.eml',
    'text/calendar': '.ics',
    'text/x-diff': '.diff',
    'text/x-patch': '.patch',
    'text/plain': '.txt',
    'text/html': '.html',
}


def extract_attachment_filename(headers_text: str) -> str:
    """Extract attachment filename and extension from Content-Disposition and Content-Type."""
    if not headers_text:
        return 'attachment.bin'

    # 1. Guess default extension from Content-Type header
    guessed_ext = '.bin'
    ct_match = re.search(
        r'^Content-Type:[ \t]*([a-zA-Z0-9_+.-]+/[a-zA-Z0-9_+.-]+)',
        headers_text,
        re.MULTILINE | re.IGNORECASE
    )
    if ct_match:
        mime_type = ct_match.group(1).lower()
        ext = mimetypes.guess_extension(mime_type) or MIME_EXTENSION_FALLBACKS.get(mime_type)
        if ext:
            guessed_ext = ext

    # 2. Extract name/filename parameter from Content-Disposition or Content-Type
    fn_matches = re.findall(
        r'(?:filename|name)\*?=(?:[A-Za-z0-9_-]+\'\'\"?([^\";]+)\"?|\"([^\"]+)\"|([^\s;]+))',
        headers_text,
        re.IGNORECASE
    )
    if fn_matches:
        for m in reversed(fn_matches):
            raw = m[0] or m[1] or m[2]
            raw = raw.strip(' \t\r\n\"')
            if raw:
                filename = decode_encoded_words(raw)
                base, ext = os.path.splitext(filename)
                if not ext and guessed_ext != '.bin':
                    filename = base + guessed_ext
                return filename

    return f'attachment{guessed_ext}'


def get_mime_part_headers(view, pt) -> str:
    """Return the MIME header block text for the part enclosing the given point."""
    boundaries = get_message_boundaries(view)
    cursor_line = view.line(pt)
    start_line = cursor_line
    while start_line.a > 0:
        prev_line = view.line(start_line.a - 1)
        prev_txt = view.substr(prev_line)
        if is_boundary_line(prev_txt, boundaries):
            start_line = prev_line
            break
        start_line = prev_line

    end_line = start_line
    max_pt = view.size()
    while end_line.b < max_pt:
        next_line = view.line(end_line.b + 1)
        next_txt = view.substr(next_line)
        if not next_txt.strip():
            return view.substr(_make_region(start_line.a, next_line.b))
        if is_boundary_line(next_txt, boundaries):
            break
        end_line = next_line

    return view.substr(_make_region(start_line.a, end_line.b))


def is_attachment_mime_part(headers_text: str) -> bool:
    """Return True if the headers specify an attachment disposition."""
    return bool(re.search(
        r'^Content-Disposition:[ \t]*attachment\b',
        headers_text,
        re.MULTILINE | re.IGNORECASE
    ))


def _make_region(a, b):
    if sublime and hasattr(sublime, 'Region'):
        return sublime.Region(a, b)

    class _Region:
        def __init__(self, a, b):
            self.a = a
            self.b = b

        def empty(self):
            return self.a == self.b

    return _Region(a, b)


def extract_base64_region(view, sel):
    """Return the selected region or expand to enclosing contiguous Base64 lines."""
    if not sel.empty():
        return sel

    pt = sel.b
    line = view.line(pt)

    def is_b64_line(rgn):
        txt = view.substr(rgn).strip()
        return bool(txt and re.fullmatch(r'[A-Za-z0-9+/]+={0,2}', txt))

    if (view.match_selector(pt, 'meta.block.base64') or is_b64_line(line)):
        start_line = line
        while start_line.a > 0:
            prev_line = view.line(start_line.a - 1)
            if (view.match_selector(prev_line.a, 'meta.block.base64') or
                    is_b64_line(prev_line)):
                start_line = prev_line
            else:
                break

        end_line = line
        max_pt = view.size()
        while end_line.b < max_pt:
            next_line = view.line(end_line.b + 1)
            if (view.match_selector(next_line.a, 'meta.block.base64') or
                    is_b64_line(next_line)):
                end_line = next_line
            else:
                break

        return _make_region(start_line.a, end_line.b)

    return line


def get_message_boundaries(view) -> list:
    """Find all multipart boundary strings declared in the document."""
    full_text = view.substr(_make_region(0, view.size()))
    boundaries = []
    for m in re.finditer(r'boundary=(?:"([^"]+)"|([^\s;]+))', full_text, re.IGNORECASE):
        b = m.group(1) or m.group(2)
        if b:
            b_clean = b.strip('"\'')
            if b_clean and b_clean not in boundaries:
                boundaries.append(b_clean)
    return boundaries


def is_boundary_line(line_txt: str, boundaries: list) -> bool:
    """Return True if line_txt matches an active multipart boundary delimiter."""
    stripped = line_txt.strip()
    if not stripped.startswith('--'):
        return False
    if boundaries:
        for b in boundaries:
            if stripped == f'--{b}' or stripped == f'--{b}--':
                return True
        return False
    return bool(re.match(
        r"^--(?=[A-Za-z0-9'()+_,./:=?-]{4,})['()+_,./:=?-]*[A-Za-z0-9][A-Za-z0-9'()+_,./:=?-]*(?:--)?[ \t]*$",
        stripped
    ))


def find_attachment_and_filename(view, sel):
    """Find attachment raw bytes and suggested filename for the selection or cursor point.

    Supports:
    1. Direct non-empty selection of Base64 or text payload.
    2. Cursor placed directly on or inside a Base64 line/block.
    3. Cursor placed on attachment headers, boundary, or body within a MIME part
       (supporting Base64 binary/text, Quoted-Printable, and raw text attachments
       such as message/rfc822, text/calendar, text/x-diff, etc.).
    """
    # 1. Direct non-empty selection
    if not sel.empty():
        sel_text = view.substr(sel)
        raw_bytes = decode_base64_to_bytes(sel_text)
        start_pt = max(0, sel.a - 2000)
        text_before = view.substr(_make_region(start_pt, sel.a))
        filename = extract_attachment_filename(text_before)
        if raw_bytes:
            return raw_bytes, filename
        if sel_text.strip():
            return sel_text.encode('utf-8'), filename

    # 2. Check if cursor is on/within a Base64 region
    pt = sel.b
    rgn = extract_base64_region(view, sel)
    text = view.substr(rgn)
    raw_bytes = decode_base64_to_bytes(text)
    if raw_bytes:
        start_pt = max(0, rgn.a - 2000)
        text_before = view.substr(_make_region(start_pt, rgn.a))
        filename = extract_attachment_filename(text_before)
        return raw_bytes, filename

    # 3. Cursor on attachment headers, boundary, or body within a MIME part.
    boundaries = get_message_boundaries(view)
    cursor_line = view.line(pt)
    cursor_txt = view.substr(cursor_line).strip()

    start_line = cursor_line
    if is_boundary_line(cursor_txt, boundaries) and not cursor_txt.endswith('--'):
        start_line = cursor_line
    else:
        while start_line.a > 0:
            prev_line = view.line(start_line.a - 1)
            prev_txt = view.substr(prev_line)
            if is_boundary_line(prev_txt, boundaries):
                start_line = prev_line
                break
            start_line = prev_line

    end_line = cursor_line
    if is_boundary_line(cursor_txt, boundaries) and cursor_txt.endswith('--'):
        end_line = cursor_line
    else:
        max_pt = view.size()
        while end_line.b < max_pt:
            next_line = view.line(end_line.b + 1)
            next_txt = view.substr(next_line)
            if is_boundary_line(next_txt, boundaries):
                end_line = next_line
                break
            end_line = next_line

    part_text = view.substr(_make_region(start_line.a, end_line.b))
    if part_text:
        parts = re.split(r'\r?\n[ \t]*\r?\n', part_text, maxsplit=1)
        if len(parts) == 2:
            header_part, body_part = parts[0], parts[1]

            if re.search(r'^Content-Type:[ \t]*multipart/', header_part, re.I | re.M):
                return None, None

            filename = extract_attachment_filename(header_part)

            body_lines = body_part.splitlines()
            if body_lines and is_boundary_line(body_lines[-1], boundaries):
                body_lines = body_lines[:-1]

            # Try Base64 payload first
            b64_lines = []
            for line in body_lines:
                stripped = line.strip()
                if stripped and re.fullmatch(r'[A-Za-z0-9+/]+={0,2}', stripped):
                    b64_lines.append(stripped)
                elif b64_lines:
                    break

            is_b64_cte = bool(re.search(
                r'^Content-Transfer-Encoding:[ \t]*base64\b',
                header_part,
                re.I | re.M
            ))
            if is_b64_cte or (b64_lines and len(b64_lines) == len([l for l in body_lines if l.strip()])):
                if b64_lines:
                    raw_bytes = decode_base64_to_bytes('\n'.join(b64_lines))
                    if raw_bytes:
                        return raw_bytes, filename

            # Try Quoted-Printable payload
            is_qp_cte = bool(re.search(
                r'^Content-Transfer-Encoding:[ \t]*quoted-printable\b',
                header_part,
                re.I | re.M
            ))
            clean_body_str = '\n'.join(body_lines)
            if is_qp_cte:
                raw_bytes = quopri.decodestring(clean_body_str.encode('utf-8', errors='replace'))
                return raw_bytes, filename

            # Plain text / unencoded payload (7bit, 8bit, binary, or unspecified)
            if clean_body_str.strip():
                return clean_body_str.encode('utf-8'), filename

    return None, None


# Backwards compatibility alias
find_base64_and_filename = find_attachment_and_filename


def encode_base64(text: str, line_width: int = 76) -> str:
    """Encode UTF-8 text to Base64 wrapped at RFC 2045's 76-character limit."""
    if not text:
        return ''
    b64 = b64encode(text.encode('utf-8')).decode('ascii')
    if line_width <= 0 or len(b64) <= line_width:
        return b64
    return '\n'.join(b64[i:i + line_width] for i in range(0, len(b64), line_width))


def encode_quoted_printable(text: str, line_width: int = 76) -> str:
    """Encode UTF-8 text to RFC 2045 Quoted-Printable with 76-character soft wraps."""
    if not text:
        return ''
    input_lines = text.replace('\r\n', '\n').split('\n')
    encoded_lines = []

    for line in input_lines:
        raw_bytes = line.encode('utf-8')
        current = ''
        last_idx = len(raw_bytes) - 1

        for idx, b in enumerate(raw_bytes):
            is_trailing_ws = idx == last_idx and b in (0x20, 0x09)
            is_safe_literal = (
                not is_trailing_ws
                and ((33 <= b <= 60) or (62 <= b <= 126) or b in (0x20, 0x09))
            )
            token = chr(b) if is_safe_literal else f'={b:02X}'

            if line_width > 1 and len(current) + len(token) > line_width - 1:
                encoded_lines.append(current + '=')
                current = token
            else:
                current += token

        encoded_lines.append(current)

    return '\n'.join(encoded_lines)


def _has_nonempty_selection_or_line(view) -> bool:
    """Return True if any cursor selection or its current line has non-empty text."""
    for sel in view.sel():
        rgn = sel if not sel.empty() else view.line(sel)
        if view.substr(rgn):
            return True
    return False


class EmailDecodeBase64Command(sublime_plugin.TextCommand):

    def run(self, edit):
        for sel in self.view.sel():
            rgn = extract_base64_region(self.view, sel)
            text = self.view.substr(rgn)
            decoded = decode_base64(text)
            if decoded != text:
                self.view.replace(edit, rgn, decoded)

    def is_visible(self):
        return _is_email_view(self.view)

    def is_enabled(self):
        if not _is_email_view(self.view):
            return False
        for sel in self.view.sel():
            if self.view.match_selector(sel.b, 'meta.block.base64'):
                return True
            rgn = sel if not sel.empty() else self.view.line(sel)
            snippet = re.sub(r'\s+', '', self.view.substr(rgn).strip())
            if len(snippet) >= 4 and re.fullmatch(r'[A-Za-z0-9+/]+={0,2}', snippet):
                return True
        return False


class EmailEncodeBase64Command(sublime_plugin.TextCommand):

    def run(self, edit):
        for sel in reversed(self.view.sel()):
            rgn = sel if not sel.empty() else self.view.line(sel)
            text = self.view.substr(rgn)
            if text:
                self.view.replace(edit, rgn, encode_base64(text))

    def is_visible(self):
        return _is_email_view(self.view)

    def is_enabled(self):
        if not _is_email_view(self.view):
            return False
        return _has_nonempty_selection_or_line(self.view)


class EmailDecodeQuotedPrintableCommand(sublime_plugin.TextCommand):

    def run(self, edit):
        for sel in self.view.sel():
            rgn, charset = extract_quoted_printable_region(self.view, sel)
            text = self.view.substr(rgn)
            decoded = decode_quoted_printable(text, charset=charset)
            if decoded != text:
                self.view.replace(edit, rgn, decoded)

    def is_visible(self):
        return _is_email_view(self.view)

    def is_enabled(self):
        if not _is_email_view(self.view):
            return False
        return any(
            _has_quoted_printable_context(self.view, sel)
            for sel in self.view.sel()
        )


class EmailEncodeQuotedPrintableCommand(sublime_plugin.TextCommand):

    def run(self, edit):
        for sel in reversed(self.view.sel()):
            rgn = sel if not sel.empty() else self.view.line(sel)
            text = self.view.substr(rgn)
            if text:
                self.view.replace(edit, rgn, encode_quoted_printable(text))

    def is_visible(self):
        return _is_email_view(self.view)

    def is_enabled(self):
        if not _is_email_view(self.view):
            return False
        return _has_nonempty_selection_or_line(self.view)


class EmailExportAttachmentCommand(sublime_plugin.TextCommand):

    def run(self, edit):
        for sel in self.view.sel():
            raw_bytes, suggested_filename = find_attachment_and_filename(
                self.view, sel
            )
            if not raw_bytes:
                if sublime:
                    sublime.error_message(
                        "No valid attachment payload found at cursor or selection."
                    )
                return

            file_path = (
                self.view.file_name()
                if hasattr(self.view, 'file_name') else None
            )
            if file_path:
                default_dir = os.path.dirname(file_path)
            else:
                default_dir = os.path.expanduser('~/Downloads')
                if not os.path.isdir(default_dir):
                    default_dir = os.path.expanduser('~')

            default_dest = os.path.join(
                default_dir, suggested_filename or 'attachment.bin'
            )
            window = (
                self.view.window()
                if hasattr(self.view, 'window') else None
            )
            if not window and sublime and hasattr(sublime, 'active_window'):
                window = sublime.active_window()

            if not window:
                return

            def on_done(dest_path):
                dest_path = os.path.expanduser(dest_path.strip())
                if not dest_path:
                    return
                try:
                    os.makedirs(os.path.dirname(dest_path), exist_ok=True)
                    with open(dest_path, 'wb') as f:
                        f.write(raw_bytes)
                    if sublime:
                        sublime.status_message(
                            f"Saved attachment to {dest_path}"
                        )
                except Exception as e:
                    if sublime:
                        sublime.error_message(
                            f"Failed to save attachment: {e}"
                        )

            window.show_input_panel(
                "Save attachment to:", default_dest, on_done, None, None
            )
            break

    def is_visible(self):
        return _is_email_view(self.view)

    def is_enabled(self):
        if not _is_email_view(self.view):
            return False
        for sel in self.view.sel():
            if not sel.empty():
                return True
            if self.view.match_selector(
                sel.b,
                'meta.block.base64, meta.region.body.email, meta.symbol.attachment.eml, text.html, text.xml, source.diff'
            ):
                return True
            if self.view.match_selector(sel.b, 'meta.block.header.eml, meta.boundary.eml'):
                start = max(0, sel.b - 1024)
                end = min(self.view.size(), sel.b + 1024)
                nearby = self.view.substr(_make_region(start, end))
                if re.search(
                    r'^Content-Disposition:[ \t]*attachment\b',
                    nearby,
                    re.MULTILINE | re.IGNORECASE
                ):
                    return True
        return False


class EmailExportBase64Command(EmailExportAttachmentCommand):
    """Backwards-compatible alias for EmailExportAttachmentCommand."""
    pass


_ANON_IDENTITIES = (
    ('Jon Snow', 'jon.snow@example.com'),
    ('Arya Stark', 'arya.stark@example.org'),
    ('Tyrion Lannister', 'tyrion.lannister@example.net'),
    ('Daenerys Targaryen', 'daenerys.targaryen@example.com'),
    ('Sansa Stark', 'sansa.stark@example.org'),
    ('Jaime Lannister', 'jaime.lannister@example.net'),
    ('Cersei Lannister', 'cersei.lannister@example.com'),
    ('Eddard Stark', 'eddard.stark@example.org'),
    ('Bran Stark', 'bran.stark@example.net'),
    ('Robb Stark', 'robb.stark@example.com'),
    ('Catelyn Stark', 'catelyn.stark@example.org'),
    ('Tywin Lannister', 'tywin.lannister@example.net'),
    ('Sandor Clegane', 'sandor.clegane@example.com'),
    ('Brienne Tarth', 'brienne.tarth@example.org'),
    ('Jorah Mormont', 'jorah.mormont@example.net'),
    ('Samwell Tarly', 'samwell.tarly@example.com'),
    ('Davos Seaworth', 'davos.seaworth@example.org'),
    ('Petyr Baelish', 'petyr.baelish@example.net'),
    ('Theon Greyjoy', 'theon.greyjoy@example.com'),
    ('Yara Greyjoy', 'yara.greyjoy@example.org'),
    ('Stannis Baratheon', 'stannis.baratheon@example.net'),
    ('Robert Baratheon', 'robert.baratheon@example.com'),
    ('Margaery Tyrell', 'margaery.tyrell@example.org'),
    ('Olenna Tyrell', 'olenna.tyrell@example.net'),
    ('Oberyn Martell', 'oberyn.martell@example.com'),
)
_ANON_DOMAINS = ('example.com', 'example.org', 'example.net')
_ANON_SYSTEM_ROLES = (
    'noreply', 'no-reply', 'donotreply', 'do-not-reply',
    'mailer-daemon', 'postmaster', 'bounces', 'bounce',
    'notifications', 'alerts', 'daemon',
)
_ANON_SKIP_HEADERS_RE = re.compile(
    r'^(?:Message-ID|In-Reply-To|References|Content-ID|Resent-Message-ID|'
    r'Content-Type|Content-Disposition|Content-Transfer-Encoding):',
    re.IGNORECASE,
)
_ANON_NO_DISPLAY_NAME_HEADERS_RE = re.compile(
    r'^(?:Received|DKIM-Signature|DomainKey-Signature|Message-Signature|'
    r'ARC-[A-Za-z0-9-]+|Authentication-Results|Received-SPF):',
    re.IGNORECASE,
)
_ANON_MBOX_ENVELOPE_RE = re.compile(
    r'^From[ \t]+\S+[ \t]+(?:Mon|Tue|Wed|Thu|Fri|Sat|Sun)[ \t]+'
    r'(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[ \t]+'
)
_ANON_CTE_BASE64_RE = re.compile(
    r'^Content-Transfer-Encoding:[ \t]*base64\b',
    re.IGNORECASE,
)
_ANON_EMAIL_PATTERN = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
_ANON_QUOTED_ADDR_RE = re.compile(
    r'"([^"\r\n]+)"([ \t]*)<(' + _ANON_EMAIL_PATTERN + r')>'
)
_ANON_ENCODED_ADDR_RE = re.compile(
    r'((?:^|(?<=[:,]))[ \t]*)((?:=\?[^?\s]+\?[bBqQ]\?[^?\s]+\?=[ \t]*)+)<('
    + _ANON_EMAIL_PATTERN + r')>'
)
_ANON_UNQUOTED_ADDR_RE = re.compile(
    r'((?:^|(?<=[:,]))[ \t]*)'
    r'([^\s"<>,;:=()?@](?:[^"<>,;:=()@\r\n]{0,120}[^\s"<>,;:=()?@])?)'
    r'([ \t]*)<(' + _ANON_EMAIL_PATTERN + r')>'
)
_ANON_FORWARDED_ADDR_HEADER_RE = re.compile(
    r'^[ \t>]*?(?:From|To|Cc|Bcc|Reply-To|Sender):',
    re.IGNORECASE,
)
_ANON_BARE_EMAIL_RE = re.compile(
    r'(?<![a-zA-Z0-9._%+-])(' + _ANON_EMAIL_PATTERN + r')(?![a-zA-Z0-9-])(?!(?:\.[a-zA-Z0-9]))'
)


class _AnonymizerState:
    """Maintains consistent 1-to-1 fake email/name mappings within one run."""

    def __init__(self, rng=None):
        self.rng = rng if rng is not None else random.Random()
        self.addr_map = {}  # real_lower -> (fake_name, fake_email)
        self.name_map = {}  # real_name -> fake_name
        self.generated_emails = set()  # fake_email_lower already emitted
        self._role_counts = {}
        self._identities = list(_ANON_IDENTITIES)
        self.rng.shuffle(self._identities)
        self._identity_idx = 0
        self._fallback_counter = 0

    def _next_person(self):
        if self._identity_idx < len(self._identities):
            identity = self._identities[self._identity_idx]
            self._identity_idx += 1
            return identity
        self._fallback_counter += 1
        n = self._fallback_counter
        domain = _ANON_DOMAINS[(n - 1) % len(_ANON_DOMAINS)]
        return f'User {n}', f'user{n}@{domain}'

    def get_identity(self, real_email: str):
        key = real_email.lower()
        if key in self.addr_map:
            return self.addr_map[key]

        local_part = key.split('@', 1)[0]
        matched_role = None
        for role in _ANON_SYSTEM_ROLES:
            if (
                local_part == role
                or local_part.startswith(role + '+')
                or local_part.startswith(role + '-')
            ):
                matched_role = role
                break

        if matched_role:
            count = self._role_counts.get(matched_role, 0)
            self._role_counts[matched_role] = count + 1
            domain = _ANON_DOMAINS[count % len(_ANON_DOMAINS)]
            suffix = '' if count == 0 else f'-{count + 1}'
            fake_email = f'{matched_role}{suffix}@{domain}'
            fake_name = matched_role.replace('-', ' ').title()
            identity = (fake_name, fake_email)
        else:
            identity = self._next_person()

        self.addr_map[key] = identity
        self.generated_emails.add(identity[1].lower())
        return identity

    def record_name(self, raw_name: str, fake_name: str):
        cleaned = raw_name.strip()
        if cleaned and len(cleaned) >= 3 and '=?' not in cleaned:
            self.name_map[cleaned] = fake_name
        if '=?' in cleaned:
            decoded = decode_encoded_words(cleaned).strip()
            if decoded and len(decoded) >= 3:
                self.name_map[decoded] = fake_name


def anonymize_email_text(text: str, state=None, rng=None):
    """Consistently anonymize email addresses and associated display names.

    Randomly assigns each unique identified address and its associated display
    name from the built-in identity list, replacing all occurrences consistently
    within the run while preserving CRLF/LF line endings, ID headers, MIME
    boundaries, and Base64 payload blocks.

    Returns (anonymized_text, stats_dict).
    """
    if state is None:
        state = _AnonymizerState(rng=rng)

    lines = text.splitlines(keepends=True)
    processed = []
    # Track per-line flags so Pass 2 knows which lines are safe for name substitution
    line_flags = []  # (skip_all, skip_display_name)

    in_headers = True
    current_header_is_id = False
    current_header_no_name = False
    pending_base64 = False
    in_base64_body = False

    for line in lines:
        stripped = line.strip()

        # MIME boundary resets part header state and exits Base64 body
        if stripped.startswith('--') and len(stripped) > 2 and ' ' not in stripped:
            in_headers = True
            current_header_is_id = False
            current_header_no_name = False
            pending_base64 = False
            in_base64_body = False
            processed.append(line)
            line_flags.append((True, True))
            continue

        # MBOX envelope line resets message header state
        if _ANON_MBOX_ENVELOPE_RE.match(line):
            in_headers = True
            current_header_is_id = False
            current_header_no_name = True
            pending_base64 = False
            in_base64_body = False
            new_line = _ANON_BARE_EMAIL_RE.sub(
                lambda m: state.get_identity(m.group(1))[1], line
            )
            processed.append(new_line)
            line_flags.append((False, True))
            continue

        if in_headers:
            if not stripped:
                in_headers = False
                current_header_is_id = False
                current_header_no_name = False
                if pending_base64:
                    in_base64_body = True
                    pending_base64 = False
                processed.append(line)
                line_flags.append((True, True))
                continue

            if not line[0].isspace():
                current_header_is_id = bool(_ANON_SKIP_HEADERS_RE.match(line))
                current_header_no_name = bool(_ANON_NO_DISPLAY_NAME_HEADERS_RE.match(line))
                if _ANON_CTE_BASE64_RE.match(line):
                    pending_base64 = True

            if current_header_is_id:
                processed.append(line)
                line_flags.append((True, True))
                continue
        else:
            if in_base64_body:
                processed.append(line)
                line_flags.append((True, True))
                continue

        allow_display_names = not current_header_no_name

        def _repl_quoted(m):
            orig_name, ws, addr = m.group(1), m.group(2), m.group(3)
            if addr.lower() in state.generated_emails:
                return m.group(0)
            fake_name, fake_email = state.get_identity(addr)
            state.record_name(orig_name, fake_name)
            return f'"{fake_name}"{ws}<{fake_email}>'

        def _repl_encoded(m):
            prefix, orig_name, addr = m.group(1), m.group(2), m.group(3)
            if addr.lower() in state.generated_emails:
                return m.group(0)
            fake_name, fake_email = state.get_identity(addr)
            state.record_name(orig_name, fake_name)
            return f'{prefix}{fake_name} <{fake_email}>'

        def _repl_unquoted(m):
            prefix, orig_name, ws, addr = m.group(1), m.group(2), m.group(3), m.group(4)
            if addr.lower() in state.generated_emails:
                return m.group(0)
            fake_name, fake_email = state.get_identity(addr)
            state.record_name(orig_name, fake_name)
            return f'{prefix}{fake_name}{ws}<{fake_email}>'

        new_line = line
        if allow_display_names:
            new_line = _ANON_QUOTED_ADDR_RE.sub(_repl_quoted, new_line)
            if in_headers or _ANON_FORWARDED_ADDR_HEADER_RE.match(new_line):
                new_line = _ANON_ENCODED_ADDR_RE.sub(_repl_encoded, new_line)
                new_line = _ANON_UNQUOTED_ADDR_RE.sub(_repl_unquoted, new_line)

        def _repl_bare(m):
            addr = m.group(1)
            if addr.lower() in state.generated_emails:
                return addr
            return state.get_identity(addr)[1]

        new_line = _ANON_BARE_EMAIL_RE.sub(_repl_bare, new_line)
        processed.append(new_line)
        line_flags.append((False, current_header_no_name))

    # Pass 2: Replace standalone mentions of captured display names (longest first)
    if state.name_map:
        sorted_names = sorted(state.name_map.keys(), key=len, reverse=True)
        name_pattern = re.compile(
            r'(?<!\w)(' + '|'.join(re.escape(n) for n in sorted_names) + r')(?!\w)',
            re.IGNORECASE,
        )
        lookup_lower = {k.lower(): v for k, v in state.name_map.items()}
        for idx, (line, (skip_all, skip_names)) in enumerate(zip(processed, line_flags)):
            if skip_all or skip_names:
                continue
            processed[idx] = name_pattern.sub(
                lambda m: lookup_lower.get(m.group(1).lower(), m.group(1)),
                line,
            )

    stats = {
        'addresses': len(state.addr_map),
        'names': len(state.name_map),
    }
    return ''.join(processed), stats


class EmailAnonymizeCommand(sublime_plugin.TextCommand):
    """Consistently anonymize email addresses and associated names in place."""

    def run(self, edit):
        non_empty = [sel for sel in self.view.sel() if not sel.empty()]
        regions = non_empty if non_empty else [_make_region(0, self.view.size())]

        state = _AnonymizerState()
        changed = False
        # Replace in reverse order so earlier region offsets remain valid
        for rgn in reversed(regions):
            original = self.view.substr(rgn)
            anonymized, _ = anonymize_email_text(original, state=state)
            if anonymized != original:
                self.view.replace(edit, rgn, anonymized)
                changed = True

        if sublime:
            addr_count = len(state.addr_map)
            name_count = len(state.name_map)
            if changed:
                sublime.status_message(
                    f'Anonymized {addr_count} address(es) and {name_count} name(s).'
                )
            else:
                sublime.status_message('No email addresses found to anonymize.')

    def is_visible(self):
        return _is_email_view(self.view)

    def is_enabled(self):
        return _is_email_view(self.view)


_HEADER_NAME_RE = re.compile(r'^([A-Za-z0-9-]+):[ \t]*(.*)$')
_RECEIVED_FROM_RE = re.compile(r'\bfrom[ \t]+(\S+)', re.IGNORECASE)
_RECEIVED_BY_RE = re.compile(r'\bby[ \t]+(\S+)', re.IGNORECASE)
_RECEIVED_WITH_RE = re.compile(r'\bwith[ \t]+([A-Za-z0-9_-]+)', re.IGNORECASE)
_RECEIVED_TLS_RE = re.compile(
    r'\b(TLS(?:v\d+(?:\.\d+)*|\d+(?:_\d+)*)|TLS_[A-Z0-9_]+|SSLv\d+(?:\.\d+)*)\b',
    re.IGNORECASE,
)
_MAX_HEADER_SCAN_BYTES = 65536
_MAX_MERMAID_ADDRESSES = 3
_MAX_MERMAID_ADDRESS_LEN = 48


def _strip_rfc_comments(text: str) -> str:
    """Remove RFC 5322 parenthesized comments in linear time."""
    out = []
    depth = 0
    escaped = False
    for ch in text:
        if escaped:
            escaped = False
            if depth == 0:
                out.append(ch)
            continue
        if ch == '\\' and depth > 0:
            escaped = True
            continue
        if ch == '(':
            if depth == 0:
                out.append(' ')
            depth += 1
            continue
        if ch == ')' and depth > 0:
            depth -= 1
            continue
        if depth == 0:
            out.append(ch)
    return ''.join(out)


def _parse_email_timestamp(raw_date: str):
    """Parse an RFC 5322 timestamp string preserving its original tzinfo, or None."""
    if not raw_date:
        return None
    cleaned = re.sub(r'\s+', ' ', raw_date).strip()
    candidates = [cleaned]
    without_trailing_comment = re.sub(r'\s*\([^()]*\)\s*$', '', cleaned).strip()
    if without_trailing_comment and without_trailing_comment != cleaned:
        candidates.append(without_trailing_comment)

    for candidate in candidates:
        try:
            dt = parsedate_to_datetime(candidate)
            if dt is not None:
                if dt.tzinfo is None:
                    dt = dt.replace(tzinfo=timezone.utc)
                return dt
        except Exception:
            pass
    return None


def _extract_top_headers(text: str):
    """Extract and unfold top-level RFC 5322 headers before the first blank line."""
    header_block = re.split(r'\r?\n\r?\n', text, maxsplit=1)[0]
    headers = []
    for line in header_block.splitlines():
        if line and line[0] in (' ', '\t'):
            if headers:
                name, value = headers[-1]
                headers[-1] = (name, value + ' ' + line.strip())
            continue
        match = _HEADER_NAME_RE.match(line)
        if match:
            headers.append((match.group(1), match.group(2).strip()))
    return headers


def parse_received_header(value: str) -> dict:
    """Parse a single unfolded Received header value into structured relay fields."""
    unfolded = re.sub(r'\s+', ' ', value).strip()
    main_part, sep, date_part = unfolded.rpartition(';')
    if not sep:
        main_part = unfolded
        date_part = ''

    stripped = re.sub(r'\s+', ' ', _strip_rfc_comments(main_part)).strip()
    from_match = _RECEIVED_FROM_RE.search(stripped)
    by_match = _RECEIVED_BY_RE.search(stripped)
    with_match = _RECEIVED_WITH_RE.search(stripped)
    tls_match = _RECEIVED_TLS_RE.search(main_part)

    from_host = from_match.group(1).rstrip(',;') if from_match else None
    by_host = by_match.group(1).rstrip(',;') if by_match else None
    protocol = with_match.group(1) if with_match else None
    tls = tls_match.group(1) if tls_match else None

    timestamp = _parse_email_timestamp(date_part)
    return {
        'from_host': from_host,
        'by_host': by_host,
        'protocol': protocol,
        'tls': tls,
        'timestamp': timestamp,
        'timestamp_raw': date_part.strip(),
    }


def format_duration_seconds(seconds: int) -> str:
    """Format a non-negative duration in seconds concisely (e.g. '4m 46s')."""
    seconds = abs(int(round(seconds)))
    if seconds == 0:
        return '0s'

    days, rem = divmod(seconds, 86400)
    hours, rem = divmod(rem, 3600)
    minutes, secs = divmod(rem, 60)

    parts = []
    if days:
        parts.append(f'{days}d')
    if hours:
        parts.append(f'{hours}h')
    if minutes:
        parts.append(f'{minutes}m')
    if secs or not parts:
        parts.append(f'{secs}s')
    return ' '.join(parts)


def format_hop_delay(delta_seconds):
    """Format a relay-to-relay delta in seconds, flagging negative clock skew."""
    if delta_seconds is None:
        return None
    rounded = int(round(delta_seconds))
    if rounded < 0:
        return f'⚠ -{format_duration_seconds(rounded)} (clock skew)'
    return format_duration_seconds(rounded)


def parse_delivery_route(text: str) -> dict:
    """Parse top-level Date, sender/recipient, and Received headers into chronological relays."""
    headers = _extract_top_headers(text)
    received_values = []
    date_dt = None
    date_raw = None
    subject = None
    from_header = None
    to_header = None
    cc_header = None
    delivered_to_header = None

    for name, value in headers:
        lower = name.lower()
        if lower == 'received':
            received_values.append(value)
        elif lower == 'date' and date_raw is None:
            date_raw = value
            date_dt = _parse_email_timestamp(value)
        elif lower == 'subject' and subject is None:
            subject = decode_encoded_words(value)
        elif lower == 'from' and from_header is None:
            from_header = decode_encoded_words(value)
        elif lower == 'to' and to_header is None:
            to_header = decode_encoded_words(value)
        elif lower == 'cc' and cc_header is None:
            cc_header = decode_encoded_words(value)
        elif lower == 'delivered-to' and delivered_to_header is None:
            delivered_to_header = decode_encoded_words(value)

    # RFC 5321 prepends newest Received headers at the top; reverse for oldest -> newest.
    hops = [parse_received_header(val) for val in reversed(received_values)]

    prev_ts = date_dt
    for idx, hop in enumerate(hops, start=1):
        hop['index'] = idx
        ts = hop['timestamp']
        if prev_ts is not None and ts is not None:
            hop['delay_seconds'] = (ts - prev_ts).total_seconds()
        else:
            hop['delay_seconds'] = None
        if ts is not None:
            prev_ts = ts

    first_ts = date_dt
    if first_ts is None:
        for hop in hops:
            if hop['timestamp'] is not None:
                first_ts = hop['timestamp']
                break

    last_ts = None
    for hop in reversed(hops):
        if hop['timestamp'] is not None:
            last_ts = hop['timestamp']
            break

    total_seconds = (
        (last_ts - first_ts).total_seconds()
        if first_ts is not None and last_ts is not None
        else None
    )

    return {
        'subject': subject,
        'from': from_header,
        'to': to_header,
        'cc': cc_header,
        'delivered_to': delivered_to_header,
        'date': date_dt,
        'date_raw': date_raw,
        'hops': hops,
        'total_seconds': total_seconds,
    }


def _truncate_label(text: str, max_len: int = 100) -> str:
    """Truncate overly long header values for compact Mermaid node labels."""
    if len(text) <= max_len:
        return text
    return text[:max_len - 1].rstrip() + '…'


_CONTROL_CHARS_RE = re.compile(r'[\x00-\x1f\x7f]+')


def _strip_control_chars(text: str) -> str:
    """Replace ASCII control characters and newlines with spaces."""
    return _CONTROL_CHARS_RE.sub(' ', text).strip()


def _escape_mermaid_label(text: str) -> str:
    """Escape characters that could break Mermaid double-quoted labels or code fences."""
    cleaned = _strip_control_chars(text)
    return (
        cleaned.replace('&', '&amp;')
        .replace('<', '&lt;')
        .replace('>', '&gt;')
        .replace('"', "'")
        .replace('`', "'")
        .replace('\\', '/')
    )


def _escape_md_inline(text: str) -> str:
    """Escape HTML and Markdown link/image/code syntax in untrusted header text."""
    cleaned = _strip_control_chars(text)
    return (
        cleaned.replace('\\', '\\\\')
        .replace('&', '&amp;')
        .replace('<', '&lt;')
        .replace('>', '&gt;')
        .replace('`', '\\`')
        .replace('[', '\\[')
        .replace(']', '\\]')
    )


def _escape_code_fence_line(text: str) -> str:
    """Sanitize a header value for a single line inside a fenced code block."""
    return _strip_control_chars(text).replace('```', '` ` `')


def _escape_md_cell(text: str) -> str:
    """Escape untrusted text for safe rendering inside Markdown table cells."""
    return _escape_md_inline(text).replace('|', '\\|')


def _extract_email_addresses(*header_values) -> list:
    """Extract unique email addresses from one or more RFC 5322 address headers."""
    seen = set()
    addrs = []
    raw_values = [val for val in header_values if val]
    if not raw_values:
        return addrs
    for _, addr in getaddresses(raw_values):
        cleaned = addr.strip()
        if cleaned and '@' in cleaned:
            key = cleaned.lower()
            if key not in seen:
                seen.add(key)
                addrs.append(cleaned)
    return addrs


def _format_mermaid_address_lines(addrs: list) -> list:
    """Format and cap email addresses for a compact Mermaid node label."""
    shown = [
        _escape_mermaid_label(_truncate_label(a, _MAX_MERMAID_ADDRESS_LEN))
        for a in addrs[:_MAX_MERMAID_ADDRESSES]
    ]
    overflow = len(addrs) - _MAX_MERMAID_ADDRESSES
    if overflow > 0:
        shown.append(f'+{overflow} more')
    return shown


def build_delivery_report_markdown(text: str, route=None) -> str:
    """Build a Markdown delivery report with eml header block, relay table, pie chart, and flowchart."""
    if route is None:
        route = parse_delivery_route(text)
    hops = route['hops']
    if not hops:
        return ''

    lines = ['# Email Delivery Report', '']

    header_lines = []
    if route['subject']:
        header_lines.append(f"Subject: {_escape_code_fence_line(route['subject'])}")
    if route['from']:
        header_lines.append(f"From: {_escape_code_fence_line(route['from'])}")
    if route['to']:
        header_lines.append(f"To: {_escape_code_fence_line(route['to'])}")
    if route['cc']:
        header_lines.append(f"Cc: {_escape_code_fence_line(route['cc'])}")
    if route['delivered_to']:
        header_lines.append(
            f"Delivered-To: {_escape_code_fence_line(route['delivered_to'])}"
        )
    if route['date_raw']:
        header_lines.append(f"Date: {_escape_code_fence_line(route['date_raw'])}")

    if header_lines:
        lines.append('```eml')
        lines.extend(header_lines)
        lines.append('```')
        lines.append('')

    sender_addrs = _extract_email_addresses(route['from'])
    sender_details = _format_mermaid_address_lines(sender_addrs)
    has_origin = bool(sender_details or route['date'] is not None)

    recipient_addrs = _extract_email_addresses(
        route['delivered_to'], route['to'], route['cc']
    )
    has_dest = bool(recipient_addrs)

    lines.extend([
        '| Relay | Host | Timestamp | Delay |',
        '| :---: | --- | --- | :---: |',
    ])

    if has_origin:
        sender_cell = _escape_md_cell(route['from'] or 'Date header')
        sent_ts_cell = _escape_md_cell(route['date_raw'] or '')
        sent_delay_cell = '0s' if route['date'] is not None else ''
        lines.append(f'| Sender | {sender_cell} | {sent_ts_cell} | {sent_delay_cell} |')

    for hop in hops:
        host_cell = _escape_md_cell(hop['by_host'] or hop['from_host'] or '')
        ts_cell = _escape_md_cell(hop['timestamp_raw'] or '')
        delay_cell = _escape_md_cell(format_hop_delay(hop['delay_seconds']) or '')
        lines.append(
            f"| Relay {hop['index']} | {host_cell} | {ts_cell} | {delay_cell} |"
        )

    if has_dest:
        recipient_summary = route['delivered_to'] or route['to'] or route['cc']
        if route['delivered_to'] and route['to'] and route['delivered_to'].lower() not in route['to'].lower():
            recipient_summary = f"{route['delivered_to']} (To: {route['to']})"
        if route['cc'] and recipient_summary != route['cc']:
            recipient_summary = f"{recipient_summary} (Cc: {route['cc']})"
        total_delay_cell = _escape_md_cell(
            format_hop_delay(route['total_seconds']) or ''
        )
        lines.append(
            f"| Recipient | {_escape_md_cell(recipient_summary)} |  | {total_delay_cell} |"
        )

    pie_delays = [
        (hop, int(round(hop['delay_seconds'])))
        for hop in hops
        if hop['delay_seconds'] is not None and int(round(hop['delay_seconds'])) >= 0
    ]
    total_positive = sum(delay_sec for _, delay_sec in pie_delays)
    if pie_delays and total_positive > 0:
        lines.extend([
            '',
            '```mermaid',
            'pie',
        ])
        for hop, delay_sec in pie_delays:
            pct = int(round((delay_sec * 100.0) / total_positive))
            slice_label = _escape_mermaid_label(f"Relay {hop['index']}: {pct}%")
            lines.append(f'    "{slice_label}" : {delay_sec}')
        lines.append('```')

    lines.extend(['', '```mermaid', 'flowchart LR'])

    prev_node = None
    if sender_details:
        lines.append(
            f'    S0(["<b>Sender</b><br/><small>{"<br/>".join(sender_details)}</small>"])'
        )
        prev_node = 'S0'
    elif has_origin:
        lines.append('    S0(["<b>Sender</b>"])')
        prev_node = 'S0'

    edges = []
    for hop in hops:
        node_id = f"H{hop['index']}"
        host = hop['by_host'] or hop['from_host']
        if host:
            hop_label = (
                f'<b>Relay {hop["index"]}</b><br/>'
                f'<small>{_escape_mermaid_label(_truncate_label(host, 64))}</small>'
            )
        else:
            hop_label = f'<b>Relay {hop["index"]}</b>'
        lines.append(f'    {node_id}["{hop_label}"]')

        delay = hop['delay_seconds']
        if prev_node is not None:
            delay_label = format_hop_delay(delay)
            if delay_label:
                edges.append(f'    {prev_node} -->|"{_escape_mermaid_label(delay_label)}"| {node_id}')
            else:
                edges.append(f'    {prev_node} --> {node_id}')

        prev_node = node_id

    if has_dest and prev_node is not None:
        dest_details = _format_mermaid_address_lines(recipient_addrs)
        lines.append(
            f'    D0(["<b>Recipient</b><br/><small>{"<br/>".join(dest_details)}</small>"])'
        )
        edges.append(f'    {prev_node} -->|"Delivered"| D0')

    if edges:
        lines.append('')
        lines.extend(edges)

    if has_origin or has_dest:
        lines.append('')
        if has_origin:
            lines.append('    classDef origin fill:#e0f2fe,stroke:#0284c7,color:#0c4a6e')
            lines.append('    class S0 origin')
        if has_dest:
            lines.append('    classDef dest fill:#dcfce7,stroke:#16a34a,color:#14532d')
            lines.append('    class D0 dest')

    lines.append('```')
    lines.append('')
    return '\n'.join(lines)


def _build_unique_report_name(window) -> str:
    """Return a unique scratch view name for a delivery report in the given window."""
    open_names = set()
    if window and hasattr(window, 'views'):
        try:
            for v in window.views():
                if hasattr(v, 'name'):
                    name = v.name()
                    if name:
                        open_names.add(name)
        except Exception:
            pass

    for suffix in range(1, 100):
        candidate = (
            'email-delivery-report.md'
            if suffix == 1
            else f'email-delivery-report-{suffix}.md'
        )
        if candidate not in open_names:
            return candidate
    return 'email-delivery-report.md'


class EmailGenerateDeliveryReportCommand(sublime_plugin.TextCommand):

    def run(self, edit):
        scan_end = min(self.view.size(), _MAX_HEADER_SCAN_BYTES)
        header_text = self.view.substr(_make_region(0, scan_end))

        route = parse_delivery_route(header_text)
        hops = route['hops']
        if not hops:
            if sublime:
                sublime.status_message('No Received headers found.')
            return

        markdown = build_delivery_report_markdown(header_text, route=route)

        window = (
            self.view.window()
            if hasattr(self.view, 'window') else None
        )
        if not window and sublime and hasattr(sublime, 'active_window'):
            window = sublime.active_window()
        if not window:
            return

        report_name = _build_unique_report_name(window)
        scratch_view = window.new_file()
        scratch_view.set_scratch(True)
        scratch_view.set_name(report_name)
        try:
            scratch_view.assign_syntax('Packages/Markdown/Markdown.sublime-syntax')
        except Exception:
            pass
        scratch_view.run_command('append', {'characters': markdown})

        if sublime:
            relay_word = 'relay' if len(hops) == 1 else 'relays'
            sublime.status_message(
                f'Generated delivery report ({len(hops)} {relay_word}).'
            )

    def is_visible(self):
        return _is_email_view(self.view)

    def is_enabled(self):
        return _is_email_view(self.view)


class EmailViewListener(sublime_plugin.ViewEventListener):

    INLINE_IMAGE_MIMES = ('image/png', 'image/jpeg', 'image/gif')
    BASE64_HOVER_MAX_LINES = 100

    SYNTAX = 'email.sublime-syntax'

    @classmethod
    def is_applicable(cls, settings):
        try:
            return (settings and
                    settings.get('syntax', '').lower().endswith(cls.SYNTAX))
        except Exception as e:
            return False

    def _pt2rgn_by_scope(self, point, scope):
        """Return the region covering the scope at point without scanning the whole buffer."""
        if hasattr(self.view, 'extract_scope'):
            rgn = self.view.extract_scope(point)
            if self.view.match_selector(rgn.a, scope):
                return rgn

        # Fallback if extract_scope is unavailable or selector doesn't match
        try:
            return next(
                r for r in self.view.find_by_selector(scope)
                if r.contains(point)
            )
        except StopIteration:
            return self.view.line(point)

    def hover_base64(self, point):
        is_image = self.view.match_selector(point, 'meta.block.base64.image')

        if self.view.match_selector(point, 'meta.block.header.eml'):
            expression_region = self._pt2rgn_by_scope(point, 'meta.block.base64')
        else:
            expression_region = extract_base64_region(
                self.view, _make_region(point, point)
            )
        base64_text = self.view.substr(expression_region)

        if is_image:
            raw_bytes = decode_base64_to_bytes(base64_text)
            headers = get_mime_part_headers(self.view, point)
            mime_type = detect_image_mime(raw_bytes, headers)
            if mime_type in self.INLINE_IMAGE_MIMES:
                clean_b64 = re.sub(r'\s+', '', base64_text)
                byte_count = len(raw_bytes) if raw_bytes is not None else 0
                hover_text = (
                    f'<div style="margin-bottom: 0.4rem;">'
                    f'<b style="color: var(--bluish);">Base64 Image Preview</b> '
                    f'({html.escape(mime_type)}, {byte_count} bytes)</div>'
                    f'<img src="data:{mime_type};base64,{clean_b64}" />'
                )
            else:
                hover_text = f'{html.escape(mime_type)} preview is unsupported'
        else:
            try:
                hover_text = decode_base64(base64_text)
                hover_lines = html.escape(hover_text).split('\n')[:self.BASE64_HOVER_MAX_LINES]
                hover_text = '\n'.join(self.format_hover_line(line)
                                       for line in hover_lines)
            except Exception:
                hover_text = 'Could not decode Base 64 to text'
        return '''
            <div id="render-base64">
                {}
            </div>
        '''.format(hover_text)

    def hover_datetime(self, point):
        expression_region = self._pt2rgn_by_scope(
            point, 'constant.numeric.date-time')
        date_str = re.sub(r'\s=?\s*', ' ', self.view.substr(expression_region)).strip()
        date = None
        try:
            date = parsedate_to_datetime(date_str)
        except Exception:
            for fmt in ('%a %b %d %H:%M:%S %Y', '%a %b %d %H:%M:%S %Z %Y'):
                try:
                    date = datetime.strptime(date_str, fmt)
                    break
                except Exception:
                    pass
        if date is None:
            return 'Could not parse date'
        if date.tzinfo is None:
            date = date.replace(tzinfo=timezone.utc)
        local_dt = date.astimezone()
        relative = format_relative_time(date)
        return (
            f'<div><b style="color: var(--bluish);">Local Time:</b> {local_dt:%b %d, %Y %I:%M %p} ({relative})</div>'
        )

    def hover_encoded_word(self, point):
        line = self.view.line(point)
        start_line = line
        while start_line.a > 0 and re.match(r'^[ \t]+\S', self.view.substr(start_line)):
            prev_line = self.view.line(start_line.a - 1)
            if not self.view.substr(prev_line).strip():
                break
            start_line = prev_line

        end_line = line
        max_pt = self.view.size()
        while end_line.b < max_pt:
            next_line = self.view.line(end_line.b + 1)
            if re.match(r'^[ \t]+\S', self.view.substr(next_line)):
                end_line = next_line
            else:
                break

        raw_header = self.view.substr(_make_region(start_line.a, end_line.b))
        colon_idx = raw_header.find(':')
        if colon_idx != -1 and re.match(r'^[A-Za-z0-9-]+$', raw_header[:colon_idx]):
            raw_value = raw_header[colon_idx + 1:].strip()
        else:
            raw_value = raw_header.strip()

        decoded = decode_encoded_words(raw_value)
        return f'<div id="render-encoded-word">{html.escape(decoded)}</div>'

    def format_hover_line(self, text):
        text = text.replace('  ', ' &nbsp;').replace('\t', '&nbsp;' * 4)
        return '<div>{}&nbsp;</div>'.format(text)

    def on_hover(self, point, hover_zone):
        if not get_setting('hover_enabled'):
            return

        hover_scopes = (
            ('meta.encoded-word', self.hover_encoded_word),
            ('meta.block.base64', self.hover_base64),
            ('constant.numeric.date-time', self.hover_datetime),
        )

        if ((hover_zone != sublime.HOVER_TEXT or not self.view.match_selector(
                point, ','.join(k for k, _ in hover_scopes)))):
            return

        # Run the function for the first matching scope
        for scope, method in hover_scopes:
            if self.view.match_selector(point, scope):
                hover_text = method(point)
                break

        html_text = '''
            <body>
                {}
            </body>
        '''.format(hover_text)

        self.view.show_popup(
            html_text,
            flags=sublime.HIDE_ON_MOUSE_MOVE_AWAY,
            location=point,
            max_width=800,
            max_height=600,
        )

    def on_modified_async(self):
        view_id = self.view.id()
        if view_id not in _PREVIEW_SHEETS:
            return
        generation = _PREVIEW_GENERATIONS.get(view_id, 0) + 1
        _PREVIEW_GENERATIONS[view_id] = generation
        if sublime is not None and hasattr(sublime, 'set_timeout_async'):
            sublime.set_timeout_async(
                lambda: _refresh_preview_sheet(self.view, generation),
                PREVIEW_DEBOUNCE_MS,
            )

    def on_close(self):
        view_id = self.view.id()
        _PREVIEW_SHEETS.pop(view_id, None)
        _PREVIEW_GENERATIONS.pop(view_id, None)


# ---------------------------------------------------------------------------
# Settings
# ---------------------------------------------------------------------------

SETTINGS_FILE = 'Email.sublime-settings'
SETTINGS_DEFAULTS = {
    'hover_enabled': True,
}


def get_setting(key):
    """Return a package setting from ``Email.sublime-settings`` with a safe default."""
    default = SETTINGS_DEFAULTS.get(key)
    if sublime is None or not hasattr(sublime, 'load_settings'):
        return default
    try:
        value = sublime.load_settings(SETTINGS_FILE).get(key, default)
    except Exception:
        return default
    return default if value is None else value


def _package_name() -> str:
    """Return the installed package folder name (e.g. ``Email`` or ``EML (E-Mail)``)."""
    return (__package__ or 'Email').split('.')[0] or 'Email'


class EmailEditSettingsCommand(sublime_plugin.WindowCommand):
    """Open the default and user ``Email.sublime-settings`` side by side."""

    def run(self):
        self.window.run_command('edit_settings', {
            'base_file': '${packages}/' + _package_name() + '/' + SETTINGS_FILE,
            'default': '// Email settings: override package defaults here.\n{\n\t$0\n}\n',
        })


# ---------------------------------------------------------------------------
# Email templates
# ---------------------------------------------------------------------------

def _template_headers(date_header: str, message_id: str) -> list:
    return [
        'From: Sender <${1:sender@example.com}>',
        'To: Recipient <${2:recipient@example.com}>',
        'Date: ' + date_header,
        'Subject: ${3:Hello from Sublime Text}',
        'Message-ID: <' + message_id + '@example.com>',
        'MIME-Version: 1.0',
    ]


EMAIL_TEMPLATES = {
    'plain': {
        'caption': 'New Plain-Text Email',
        'file_name': 'plain.eml',
        'body': [
            'Content-Type: text/plain; charset="UTF-8"',
            'Content-Transfer-Encoding: 8bit',
            '',
            '${0:Hello, this is a plain-text test email.}',
        ],
    },
    'html': {
        'caption': 'New HTML Email',
        'file_name': 'html.eml',
        'body': [
            'Content-Type: text/html; charset="UTF-8"',
            'Content-Transfer-Encoding: 8bit',
            '',
            '<!DOCTYPE html>',
            '<html>',
            '<body>',
            '  <p>${0:Hello, this is an <strong>HTML</strong> test email.}</p>',
            '</body>',
            '</html>',
        ],
    },
    'multipart': {
        'caption': 'New Multipart Email',
        'file_name': 'multipart.eml',
        'body': [
            'Content-Type: multipart/mixed; boundary="mixed-boundary"',
            '',
            '--mixed-boundary',
            'Content-Type: multipart/alternative; boundary="alt-boundary"',
            '',
            '--alt-boundary',
            'Content-Type: text/plain; charset="UTF-8"',
            'Content-Transfer-Encoding: 8bit',
            '',
            '${4:Hello, this is a multipart test email.}',
            '',
            '--alt-boundary',
            'Content-Type: text/html; charset="UTF-8"',
            'Content-Transfer-Encoding: 8bit',
            '',
            '<!DOCTYPE html>',
            '<html>',
            '<body>',
            '  <p>${0:Hello, this is a <strong>multipart</strong> test email.}</p>',
            '</body>',
            '</html>',
            '',
            '--alt-boundary--',
            '--mixed-boundary',
            'Content-Type: text/plain; charset="UTF-8"; name="note.txt"',
            'Content-Disposition: attachment; filename="note.txt"',
            'Content-Transfer-Encoding: base64',
            '',
            'SGVsbG8gZnJvbSBhdHRhY2htZW50IQ==',
            '--mixed-boundary--',
        ],
    },
}


def build_email_template(template: str, now=None) -> str:
    """Return the ``insert_snippet`` contents for an email template.

    The ``Date:`` header and ``Message-ID`` are generated from ``now`` (UTC).
    """
    definition = EMAIL_TEMPLATES[template]
    if now is None:
        now = datetime.now(timezone.utc)
    if now.tzinfo is None:
        now = now.replace(tzinfo=timezone.utc)
    now_utc = now.astimezone(timezone.utc)
    date_header = format_datetime(now_utc)
    message_id = 'msg-%d' % int(now_utc.timestamp() * 1000)
    lines = _template_headers(date_header, message_id) + definition['body']
    return '\n'.join(lines) + '\n'


def _unique_view_name(window, base_name: str) -> str:
    """Return ``base_name`` or ``stem-N.ext`` so it does not clash with open views."""
    open_names = set()
    try:
        for v in window.views():
            name = v.name()
            if name:
                open_names.add(name)
            file_name = v.file_name()
            if file_name:
                open_names.add(os.path.basename(file_name))
    except Exception:
        pass

    stem, ext = os.path.splitext(base_name)
    for suffix in range(1, 100):
        candidate = base_name if suffix == 1 else f'{stem}-{suffix}{ext}'
        if candidate not in open_names:
            return candidate
    return base_name


def _resolve_target_dir(paths) -> str:
    """Return the target directory for a sidebar-invoked template, or '' if unavailable."""
    if not paths:
        return ''
    path = paths[0]
    if not path:
        return ''
    if os.path.isdir(path):
        return path
    parent = os.path.dirname(path)
    return parent if parent and os.path.isdir(parent) else ''


class EmailNewTemplateCommand(sublime_plugin.WindowCommand):
    """Create a new untitled email from a template with live Date/Message-ID and tabstops."""

    def run(self, template='plain', context_menu=False, paths=None):
        if template not in EMAIL_TEMPLATES:
            if sublime:
                sublime.status_message(f'Unknown email template: {template}')
            return
        view = self.window.new_file()
        view.set_name(_unique_view_name(self.window, EMAIL_TEMPLATES[template]['file_name']))
        target_dir = _resolve_target_dir(paths)
        if target_dir and hasattr(view, 'settings'):
            try:
                view.settings().set('default_dir', target_dir)
            except Exception:
                pass
        try:
            view.assign_syntax('scope:text.eml')
        except Exception:
            pass
        view.run_command('insert_snippet', {'contents': build_email_template(template)})

    def is_visible(self, template='plain', context_menu=False, paths=None):
        if not context_menu:
            return True
        view = self.window.active_view() if hasattr(self.window, 'active_view') else None
        return _is_email_view(view)

    def description(self, template='plain', context_menu=False, paths=None):
        return EMAIL_TEMPLATES.get(template, {}).get('caption')


# ---------------------------------------------------------------------------
# Email preview
# ---------------------------------------------------------------------------

PREVIEW_DEBOUNCE_MS = 300
PREVIEW_MAX_BODY_CHARS = 500000

# view.id() -> HtmlSheet for the live in-editor preview
_PREVIEW_SHEETS = {}
# view.id() -> latest modification counter (debounces live refreshes)
_PREVIEW_GENERATIONS = {}

_MBOX_ENVELOPE_RE = re.compile(r'^From \S+ .*\d{4}[ \t]*\r?$', re.M)


def _first_message_text(text: str) -> str:
    """Strip a leading MBOX envelope and return only the first message of an archive."""
    if text.startswith('From ') and not text.startswith('From:'):
        newline = text.find('\n')
        text = text[newline + 1:] if newline != -1 else ''
        next_envelope = _MBOX_ENVELOPE_RE.search(text)
        if next_envelope:
            text = text[:next_envelope.start()]
    return text


def _decode_part_text(part) -> str:
    try:
        content = part.get_content()
        if isinstance(content, str):
            return content
    except Exception:
        pass
    payload = part.get_payload(decode=True) or b''
    charset = part.get_content_charset() or 'utf-8'
    try:
        return payload.decode(charset, errors='replace')
    except LookupError:
        return payload.decode('utf-8', errors='replace')


def _safe_header(msg, name: str) -> str:
    try:
        value = msg.get(name)
    except Exception:
        value = None
    if value is None:
        return ''
    return re.sub(r'\s+', ' ', str(value)).strip()


def _format_size(size: int) -> str:
    if size < 1024:
        return f'{size} B'
    if size < 1024 * 1024:
        return f'{size / 1024:.1f} KB'
    return f'{size / (1024 * 1024):.1f} MB'


def extract_email_preview(text: str) -> dict:
    """Parse raw email text into the pieces needed to render a preview.

    Returns a dict with ``headers`` (list of ``(label, value)``), ``body_html``,
    ``body_text``, ``attachments`` (list of dicts), ``cid_map`` (Content-ID ->
    ``data:`` URI) and ``images`` (``data:`` URIs for every image part).
    """
    msg = message_from_string(_first_message_text(text), policy=email_policy.default)

    headers = []
    for name in ('From', 'To', 'Cc', 'Date', 'Subject'):
        value = _safe_header(msg, name)
        if value:
            headers.append((name, value))

    try:
        body_part = msg.get_body(preferencelist=('html', 'plain'))
    except Exception:
        body_part = None

    body_html = None
    body_text = None
    if body_part is not None:
        content = _decode_part_text(body_part)
        if body_part.get_content_subtype() == 'html':
            body_html = content
        else:
            body_text = content

    cid_map = {}
    images = []
    attachments = []
    for part in msg.walk():
        if part.is_multipart() or part is body_part:
            continue
        content_type = part.get_content_type()
        try:
            payload = part.get_payload(decode=True) or b''
        except Exception:
            payload = b''
        if part.get_content_maintype() == 'image' and payload:
            data_uri = 'data:%s;base64,%s' % (content_type, b64encode(payload).decode('ascii'))
            images.append(data_uri)
            content_id = str(part.get('Content-ID') or '').strip().strip('<>')
            if content_id:
                cid_map[content_id] = data_uri
        filename = part.get_filename()
        if filename or part.get_content_disposition() == 'attachment':
            attachments.append({
                'filename': filename or '(unnamed)',
                'content_type': content_type,
                'size': len(payload),
            })

    return {
        'headers': headers,
        'body_html': body_html,
        'body_text': body_text,
        'attachments': attachments,
        'cid_map': cid_map,
        'images': images,
    }


class _PreviewHtmlSanitizer(HTMLParser):
    """Rebuild email HTML for Sublime Text's minihtml with scripts and tracking removed."""

    VOID_TAGS = {
        'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link',
        'meta', 'param', 'source', 'track', 'wbr',
    }
    DROP_WITH_CONTENT = {
        'applet', 'frame', 'frameset', 'iframe', 'math', 'noscript', 'object',
        'script', 'select', 'style', 'svg', 'template', 'textarea', 'title',
    }
    DROP_TAG_ONLY = {
        'audio', 'base', 'body', 'button', 'embed', 'form', 'head', 'html',
        'input', 'link', 'meta', 'param', 'picture', 'source', 'track', 'video',
    }
    URL_ATTRS = {'href', 'src', 'background', 'poster', 'cite', 'longdesc', 'xlink:href'}
    DROP_ATTRS = {'srcset', 'formaction', 'action', 'ping'}

    MINIHTML_TAGS = {
        'a', 'b', 'big', 'br', 'code', 'div', 'em', 'h1', 'h2', 'h3', 'h4',
        'h5', 'h6', 'i', 'img', 'li', 'ol', 'p', 'small', 'span', 'strong',
        'tt', 'u', 'ul', 'var',
    }
    MINIHTML_MAP = {
        'abbr': 'span', 'address': 'i', 'article': 'div', 'aside': 'div',
        'blockquote': 'div', 'caption': 'div', 'center': 'div', 'cite': 'i',
        'dd': 'div', 'del': 'span', 'dl': 'div', 'dt': 'b', 'figcaption': 'div',
        'figure': 'div', 'font': 'span', 'footer': 'div', 'header': 'div',
        'hr': 'br', 'ins': 'u', 'label': 'span', 'main': 'div', 'mark': 'b',
        'nav': 'div', 'pre': 'code', 'q': 'span', 's': 'span', 'section': 'div',
        'strike': 'span', 'sub': 'small', 'sup': 'small', 'table': 'div',
        'tbody': 'div', 'td': 'span', 'tfoot': 'div', 'th': 'b', 'thead': 'div',
        'tr': 'div',
    }

    def __init__(self, cid_map=None):
        super().__init__(convert_charrefs=True)
        self.cid_map = cid_map or {}
        self.blocked_images = 0
        self._out = []
        self._open = []
        self._skip = []

    # -- helpers ---------------------------------------------------------

    def _clean_url(self, attr, value):
        raw = (value or '').strip()
        compact = re.sub(r'[\x00-\x20]', '', raw).lower()
        if compact.startswith('cid:'):
            return self.cid_map.get(raw[4:].strip().strip('<>'))
        if compact.startswith('data:'):
            if attr in ('src', 'background') and compact.startswith('data:image/'):
                return raw
            return None
        if compact.startswith(('http://', 'https://', '//')):
            if attr == 'href':
                return raw
            self.blocked_images += 1
            return None
        if attr == 'href' and (compact.startswith('mailto:') or compact.startswith('#')):
            return raw
        return None

    def _output_tag(self, tag):
        if tag in self.MINIHTML_TAGS:
            return tag
        return self.MINIHTML_MAP.get(tag)

    def _clean_attrs(self, tag, attrs):
        cleaned = []
        for name, value in attrs:
            name = (name or '').lower()
            value = '' if value is None else value
            if not name or name.startswith('on') or name in self.DROP_ATTRS:
                continue
            if tag == 'a' and name == 'href':
                pass
            elif tag == 'img' and name in ('src', 'alt'):
                pass
            elif tag == 'img' and name in ('width', 'height') and value.strip().isdigit():
                pass
            else:
                continue
            if name in self.URL_ATTRS:
                value = self._clean_url(name, value)
                if value is None:
                    continue
            cleaned.append((name, value))
        return cleaned

    def _render_start(self, out_tag, attrs):
        rendered = ''.join(
            ' %s="%s"' % (name, html.escape(value, quote=True)) for name, value in attrs
        )
        return '<%s%s>' % (out_tag, rendered)

    def _close_until(self, out_tag):
        if out_tag not in self._open:
            return
        while self._open:
            current = self._open.pop()
            self._out.append('</%s>' % current)
            if current == out_tag:
                break

    # -- HTMLParser callbacks ---------------------------------------------

    def handle_starttag(self, tag, attrs):
        tag = tag.lower()
        if self._skip:
            if tag == self._skip[-1] and tag not in self.VOID_TAGS:
                self._skip.append(tag)
            return
        if tag in self.DROP_WITH_CONTENT:
            if tag not in self.VOID_TAGS:
                self._skip.append(tag)
            return
        if tag in self.DROP_TAG_ONLY:
            return

        if tag == 'img':
            original_src = dict(attrs).get('src')
            cleaned = self._clean_attrs(tag, attrs)
            if not any(name == 'src' for name, _ in cleaned):
                alt = dict(attrs).get('alt') or 'image'
                label = 'blocked image' if original_src else 'image'
                self._out.append(
                    '<span class="email-preview-blocked">[%s: %s]</span>'
                    % (label, html.escape(alt))
                )
                return
            self._out.append(self._render_start('img', cleaned))
            return

        out_tag = self._output_tag(tag)
        if out_tag is None:
            return
        attrs = self._clean_attrs(tag, attrs)
        if tag == 'blockquote':
            attrs = [('class', 'email-preview-quote')]
        self._out.append(self._render_start(out_tag, attrs))
        if out_tag not in self.VOID_TAGS:
            self._open.append(out_tag)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        tag = tag.lower()
        if tag not in self.VOID_TAGS and not self._skip:
            out_tag = self._output_tag(tag)
            if out_tag:
                self._close_until(out_tag)

    def handle_endtag(self, tag):
        tag = tag.lower()
        if self._skip:
            if tag == self._skip[-1]:
                self._skip.pop()
            return
        if tag in self.VOID_TAGS:
            return
        out_tag = self._output_tag(tag)
        if out_tag is None or out_tag in self.VOID_TAGS:
            return
        self._close_until(out_tag)
        if tag in ('td', 'th'):
            self._out.append(' ')

    def handle_data(self, data):
        if self._skip:
            return
        self._out.append(html.escape(data, quote=False))

    def handle_comment(self, data):
        return

    def handle_decl(self, decl):
        return

    def handle_pi(self, data):
        return

    def unknown_decl(self, data):
        return

    def result(self):
        self.close()
        while self._open:
            self._out.append('</%s>' % self._open.pop())
        return ''.join(self._out)


def sanitize_email_html(source, cid_map=None):
    """Return ``(sanitized_html, blocked_image_count)`` for an email HTML body."""
    sanitizer = _PreviewHtmlSanitizer(cid_map=cid_map)
    sanitizer.feed(source)
    return sanitizer.result(), sanitizer.blocked_images


def _truncate_body(text):
    if text is not None and len(text) > PREVIEW_MAX_BODY_CHARS:
        return text[:PREVIEW_MAX_BODY_CHARS], True
    return text, False


def _plain_text_to_minihtml(text: str) -> str:
    lines = text.replace('\r\n', '\n').replace('\r', '\n').split('\n')
    rendered = []
    for line in lines:
        escaped = html.escape(line).replace('\t', '    ')
        escaped = escaped.replace('  ', ' &nbsp;')
        if escaped.startswith(' '):
            escaped = '&nbsp;' + escaped[1:]
        rendered.append(escaped)
    return '<br>'.join(rendered)


def _attachments_html(attachments) -> str:
    if not attachments:
        return ''
    items = ''.join(
        '<li>%s <span class="email-preview-muted">(%s, %s)</span></li>' % (
            html.escape(a['filename']),
            html.escape(a['content_type']),
            _format_size(a['size']),
        )
        for a in attachments
    )
    return (
        '<div class="email-preview-attachments"><b>Attachments (%d)</b><ul>%s</ul></div>'
        % (len(attachments), items)
    )


def _headers_html(headers) -> str:
    rows = ''.join(
        '<div><span class="email-preview-label">%s:</span> %s</div>'
        % (html.escape(name), html.escape(value))
        for name, value in headers
    )
    return '<div class="email-preview-headers">%s</div>' % rows


_MINIHTML_STYLE = '''<style>
    body { padding: 0.5rem 1rem; }
    .email-preview-headers { padding-bottom: 0.5rem; margin-bottom: 0.75rem;
        border-bottom: 1px solid color(var(--foreground) alpha(0.25)); }
    .email-preview-label { color: var(--bluish); font-weight: bold; }
    .email-preview-muted { color: color(var(--foreground) alpha(0.6)); }
    .email-preview-blocked { color: color(var(--foreground) alpha(0.6)); font-style: italic; }
    .email-preview-quote { padding-left: 0.75rem; color: color(var(--foreground) alpha(0.7)); }
    .email-preview-attachments { margin-top: 1rem; padding-top: 0.5rem;
        border-top: 1px solid color(var(--foreground) alpha(0.25)); }
    .email-preview-notice { color: var(--yellowish); margin-top: 0.75rem; }
</style>'''


def build_preview_minihtml(preview: dict) -> str:
    """Render a preview dict as minihtml for a Sublime Text ``HtmlSheet``.

    minihtml cannot load remote resources, so remote images are always
    replaced with placeholders; ``cid:`` images are inlined as ``data:`` URIs.
    """
    notices = []
    if preview['body_html'] is not None:
        source, truncated = _truncate_body(preview['body_html'])
        body, blocked = sanitize_email_html(source, cid_map=preview['cid_map'])
        if blocked:
            notices.append('%d remote image(s) not shown.' % blocked)
    elif preview['body_text'] is not None:
        source, truncated = _truncate_body(preview['body_text'])
        body = _plain_text_to_minihtml(source)
    elif preview['images']:
        truncated = False
        body = ''.join('<div><img src="%s"></div>' % html.escape(uri) for uri in preview['images'])
    else:
        truncated = False
        body = '<div class="email-preview-muted">No text body found.</div>'
    if truncated:
        notices.append('Body truncated to the first %d characters.' % PREVIEW_MAX_BODY_CHARS)

    notice_html = ''.join('<div class="email-preview-notice">%s</div>' % html.escape(n) for n in notices)
    return (
        '<body id="email-preview">' + _MINIHTML_STYLE
        + _headers_html(preview['headers'])
        + '<div class="email-preview-body">' + body + '</div>'
        + notice_html
        + _attachments_html(preview['attachments'])
        + '</body>'
    )


def _view_display_name(view) -> str:
    file_name = view.file_name() if hasattr(view, 'file_name') else None
    if file_name:
        return os.path.basename(file_name)
    return (view.name() if hasattr(view, 'name') else '') or 'Untitled'


def _render_view_preview_minihtml(view) -> str:
    text = view.substr(_make_region(0, view.size()))
    try:
        return build_preview_minihtml(extract_email_preview(text))
    except Exception as exc:
        return (
            '<body id="email-preview"><div>Could not render email preview: %s</div></body>'
            % html.escape(str(exc))
        )


def _refresh_preview_sheet(view, generation=None):
    view_id = view.id()
    if generation is not None and _PREVIEW_GENERATIONS.get(view_id) != generation:
        return
    sheet = _PREVIEW_SHEETS.get(view_id)
    if sheet is None:
        return
    if sheet.window() is None:
        _PREVIEW_SHEETS.pop(view_id, None)
        _PREVIEW_GENERATIONS.pop(view_id, None)
        return
    sheet.set_name('Preview: ' + _view_display_name(view))
    sheet.set_contents(_render_view_preview_minihtml(view))


class EmailPreviewCommand(sublime_plugin.TextCommand):
    """Open a live-updating side-by-side preview of the email in an HtmlSheet."""

    def run(self, edit):
        window = self.view.window()
        if not window or not hasattr(window, 'new_html_sheet'):
            if sublime:
                sublime.status_message('Email preview requires Sublime Text 4.')
            return

        existing = _PREVIEW_SHEETS.get(self.view.id())
        if existing is not None and existing.window() is not None:
            _refresh_preview_sheet(self.view)
            sheet = existing
        else:
            flags = getattr(sublime, 'ADD_TO_SELECTION', 0)
            sheet = window.new_html_sheet(
                'Preview: ' + _view_display_name(self.view),
                _render_view_preview_minihtml(self.view),
                flags,
            )
            _PREVIEW_SHEETS[self.view.id()] = sheet

        own_sheet = self.view.sheet() if hasattr(self.view, 'sheet') else None
        if own_sheet is not None and hasattr(window, 'select_sheets'):
            window.select_sheets([own_sheet, sheet])
        window.focus_view(self.view)

    def is_visible(self):
        return _is_email_view(self.view)

    def is_enabled(self):
        return _is_email_view(self.view)


# ---------------------------------------------------------------------------
# Context-aware comment toggling
# ---------------------------------------------------------------------------

_HEADER_LINE_COMMENT_RE = re.compile(r'^([A-Za-z0-9-]+:[ \t]*)(.*)$')
_INDENTED_LINE_COMMENT_RE = re.compile(r'^([ \t]+)(.*)$')


def _unwrap_or_wrap_parens(text: str) -> str:
    trimmed = text.strip()
    if not trimmed:
        return '( )'
    if trimmed.startswith('(') and trimmed.endswith(')') and len(trimmed) >= 2:
        inner = trimmed[1:-1]
        if inner.startswith(' ') and inner.endswith(' ') and len(inner) >= 2:
            return inner[1:-1]
        return inner.strip()
    return f'( {trimmed} )'


def toggle_header_comment_on_line(line_text: str) -> str:
    """Toggle an RFC 5322 ``( ... )`` comment on a header or folded continuation line."""
    header_match = _HEADER_LINE_COMMENT_RE.match(line_text)
    if header_match:
        prefix = header_match.group(1)
        value = header_match.group(2)
        sep = ' ' if prefix.endswith(':') else ''
        return f'{prefix}{sep}{_unwrap_or_wrap_parens(value)}'

    indent_match = _INDENTED_LINE_COMMENT_RE.match(line_text)
    if indent_match:
        indent = indent_match.group(1)
        rest = indent_match.group(2)
        return f'{indent}{_unwrap_or_wrap_parens(rest)}'

    return _unwrap_or_wrap_parens(line_text)


def toggle_header_comment_selection(selected_text: str) -> str:
    """Toggle an RFC 5322 ``( ... )`` comment around an explicit header selection."""
    if not selected_text.strip():
        return '( )'
    leading = re.match(r'^\s*', selected_text).group(0)
    trailing = re.search(r'\s*$', selected_text).group(0)
    core = selected_text[len(leading):len(selected_text) - len(trailing)]
    return f'{leading}{_unwrap_or_wrap_parens(core)}{trailing}'


class EmailToggleCommentCommand(sublime_plugin.TextCommand):
    """Context-aware comment toggle for email views.

    Inside header blocks (``meta.block.header.eml``), toggles RFC 5322 ``( ... )``
    comments while preserving ``Header-Name:`` prefixes and folded indentation.
    Outside headers, delegates to Sublime Text's built-in ``toggle_comment``
    (which toggles ``> `` reply quotes in email bodies or native comments in
    embedded HTML/XML/JSON).
    """

    def _selection_lines(self, region):
        if hasattr(self.view, 'lines'):
            lines = list(self.view.lines(region))
            if lines:
                return lines
        return [self.view.line(region)]

    def _all_selections_in_headers(self, selections) -> bool:
        if not selections:
            return False
        for sel in selections:
            for line_rgn in self._selection_lines(sel):
                if not self.view.substr(line_rgn).strip():
                    return False
                if not self.view.match_selector(line_rgn.a, 'meta.block.header.eml'):
                    return False
        return True

    def run(self, edit):
        if not _is_email_view(self.view):
            self.view.run_command('toggle_comment', {'block': False})
            return

        selections = list(self.view.sel())
        if not self._all_selections_in_headers(selections):
            self.view.run_command('toggle_comment', {'block': False})
            return

        replacements = []
        seen_lines = set()
        for sel in selections:
            lines = self._selection_lines(sel)
            if not sel.empty() and len(lines) == 1:
                text = self.view.substr(sel)
                replacements.append((sel, toggle_header_comment_selection(text)))
                continue

            for line_rgn in lines:
                key = (line_rgn.a, line_rgn.b)
                if key in seen_lines:
                    continue
                seen_lines.add(key)
                line_text = self.view.substr(line_rgn)
                updated = toggle_header_comment_on_line(line_text)
                if updated != line_text:
                    replacements.append((line_rgn, updated))

        for rgn, updated in sorted(replacements, key=lambda item: item[0].a, reverse=True):
            self.view.replace(edit, rgn, updated)
