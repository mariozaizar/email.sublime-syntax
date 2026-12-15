# Features

`email.sublime-syntax` turns raw email files (`.eml`, `.msg`, `.mbx`, `.mbox`, `.mboxz`, plus extensionless Maildir/email files matched via `first_line_match`) into readable, easy-to-navigate documents in [Sublime Text 4](https://www.sublimetext.com/) and in the terminal with [bat](https://github.com/sharkdp/bat).

## Syntax Highlighting

### Headers
- Distinctly highlights header groups — MIME & delivery headers (`Received`, `MIME-Version`, `Content-Type`, `Content-Transfer-Encoding`, `Content-Disposition`, `Content-Description`, `Content-ID`), authentication/security headers (`DKIM`, `SPF`, `ARC`, `Authentication-Results`), custom `X-*` headers, and standard RFC 5322 headers (`From`, `To`, `Subject`, `Date`, `Message-ID`, `In-Reply-To`, `References`), along with `key=value` parameters, multi-line folded continuations, and parenthesized RFC 5322 comments.

### Delivery Traces (`Received:`)
- Highlights relay hops (`from`, `by`, `via`, `with`, `id`, `for`, `tls`), hostnames, transmission protocols (`SMTP`, `ESMTP`, `ESMTPS`, `ESMTPSA`, `LMTP`, etc.), queue IDs, relay IPs, TLS parameters inside comments, and trailing timestamps across single- and multi-line headers.

### International Text
- Highlights RFC 2047 Quoted-Printable (`?Q?`) and Base64 (`?B?`) encoded-words across UTF-8, European, Cyrillic, East Asian charsets, and RFC 2231 language tags — including inside `Subject:` and folded headers, with single-line boundary guards.

### Addresses, Links & Encodings
- Highlights email addresses (`Display Name <user@domain>`, `"Quoted Name" <user@domain>`, `<user@domain>`, `<>` empty bounce paths, bare `user@domain`, `mailto:`), HTTP(S) URIs, IPv4/IPv6 and `[IPv6:...]` address literals, RFC 5322 timestamps, Quoted-Printable escapes (`=XX`, soft breaks), reply-quoted lines (`> ...`), and Base64 payload blocks.

### MBOX Envelopes
- Highlights `From <sender> <timestamp>` message separators and resets header/MIME parsing for every message in multi-message `.mbox`, `.mbx`, and `.mboxz` archives.

### Theme-Friendly
- Uses standard Sublime Text scopes so highlighting adapts naturally across any dark or light color scheme.

## Multipart & Embedded Formats

### Nested MIME & Single-Part Messages
- Cleanly delimits multi-level multipart trees (RFC 2046 boundaries) and isolates epilogues, while accurately routing standalone HTML, XML, JSON, Base64 image, Quoted-Printable, and plain-text emails.

### Embedded Languages
- Automatically highlights embedded HTML (`text/html`, `text/x-amp-html`, including Quoted-Printable HTML in Sublime Text 4), XML (`text/xml`, `application/xml`, `*+xml`), JSON (`application/json`, `text/json`, `*+json`), calendar invites (`text/calendar` / `.ics`), diffs & patches (`text/x-diff`, `text/x-patch`, `application/x-patch`), bounce reports (`message/delivery-status` with RFC 3464 DSN fields, actions, type prefixes, and SMTP/enhanced status codes), and attached emails (`message/rfc822`).

## Hover Previews *(Sublime Text 4)*

### Inline Images
- Hover over Base64 image blocks to preview `PNG`, `JPEG`, and `GIF` images inline, or see a concise unsupported-format notice for `WebP`, `BMP`, `ICO`, and `SVG` attachments.

### Base64 Text
- Hover over Base64 text blocks to preview the first 100 decoded lines without modifying the file.

### Encoded-Words (RFC 2047)
- Hover over `=?charset?Q|B?...?=` encoded-words (including folded multi-line headers and RFC 2231 language tags) to preview the decoded Unicode text without modifying the file.

### Local Time Conversion
- Hover over any RFC 5322 or MBOX envelope timestamp to view a compact Local time conversion with relative time (e.g., `6 days ago`).

### Fast on Large Files
- Inspects only the block under your cursor to stay responsive on multi-megabyte emails.

### Toggleable via Settings
- Hover previews can be enabled or disabled at any time via `"hover_enabled"` in `Email.sublime-settings` (**Preferences → Package Settings → Email → Settings** or `Preferences: Email Settings` in the Command Palette).

## Built-in Commands *(Sublime Text 4)*

Available from the Command Palette (`Cmd+Shift+P` / `Ctrl+Shift+P`) and the scoped **Email** right-click submenu (hidden outside `text.eml` views):

### Email: Preview Contents
- Opens a live-updating side-by-side preview sheet (`HtmlSheet`) of the current email with decoded headers, sanitized HTML or plain-text body, inline `cid:` images, and an attachment list. Scripts and external HTTP/HTTPS images are blocked to protect against tracking pixels.

### Email: New Plain-Text / HTML / Multipart Email
- Creates a new untitled `.eml` tab (`plain.eml`, `html.eml`, or `multipart.eml`) prefilled with a live UTC `Date:`, unique `Message-ID`, and interactive snippet tabstops, accessible from the Command Palette, the editor **Email ▸ Templates ▸** context submenu, or the sidebar **Email ▸ Templates ▸** menu.

### Email: Decode Base64 & Email: Encode Base64
- Decodes Base64 text blocks in place (with binary safeguards to avoid corrupting the buffer) or encodes text into 76-character MIME-wrapped Base64.

### Email: Decode Encoded-Words
- Decodes RFC 2047 encoded header text into readable Unicode in place across a line, selection, or folded header.

### Email: Decode Quoted-Printable & Email: Encode Quoted-Printable
- Unwraps soft line breaks and decodes `=XX` Quoted-Printable text or HTML bodies in place using the part's declared charset, or encodes text to RFC 2045 Quoted-Printable with 76-character soft wraps.

### Email: Save Attachment
- Saves binary or text-based attachments directly to disk with automatic filename and extension detection.

### Email: See Delivery Report
- Traces top-level `Date:` and `Received:` headers oldest → newest and opens a Markdown delivery report (`email-delivery-report.md`) with a fenced `eml` header summary, `Sender`/`Relay`/`Recipient` delay table, Mermaid `pie` chart, and horizontal `flowchart LR` diagram.

### Email: Anonymize Email Addresses
- Consistently replaces email addresses and associated display names (quoted, unquoted, RFC 2047 encoded, and standalone body mentions) in place using RFC 2606 safe domains (`example.com`, `example.org`, `example.net`), while preserving `Message-ID` headers, MIME boundaries, Base64 payloads, system role prefixes, and `CRLF` line endings.

## Navigation, Folding & Editing *(Sublime Text 4)*

### Code Folding
- Fold individual MBOX messages, wrapped headers, multi-line comments, individual MIME parts, Base64 attachment blocks, and indented HTML/XML from the gutter.

### Message Outline (`Goto Symbol`)
- Press `Cmd+R` / `Ctrl+R` to jump straight to MBOX `Message` entries, `Header Section`, `Message-ID`, `Multipart` containers, `Part` bodies, and named `Attachment` entries.

### Cross-File Lookup (`Goto Symbol in Project`)
- Press `Cmd+Shift+R` / `Ctrl+Shift+R` to find any email across a folder by `Message-ID`.

### Comment Toggling
- Press `Cmd+/` / `Ctrl+/` for context-aware comment toggling: toggles RFC 5322 `( ... )` comments inside headers (preserving `Header-Name:` prefixes and folded indentation) and `> ` reply quotes inside message bodies.

## Sublime Text 4 vs. bat

| Capability | Sublime Text 4 | bat |
| --- | :---: | :---: |
| Headers, `Received:` traces, links, IPs & timestamps | Yes | Yes |
| International RFC 2047 text & nested MIME parts | Yes | Yes |
| Embedded HTML, XML, JSON, `.ics`, `.diff`/`.patch` & `.eml` | Yes | Yes |
| Embedded Quoted-Printable HTML | Yes | Plain text fallback |
| Code folding, `Goto Symbol` & comment toggling | Yes | — |
| Hover previews & decode/export commands | Yes | — |
