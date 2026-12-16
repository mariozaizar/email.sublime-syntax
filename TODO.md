# TODO

Tracked enhancements and known bugs for `email.sublime-syntax`.

## Phase 1: Low-Risk Enhancements & Bug Fixes

### Bugs

- [ ] Fix `Preferences/Symbol List - Headers.tmPreferences` requiring `keyword.other.eml`, which omits `Header Section` from `Goto Symbol` whenever an email's first header is `From:`, `Subject:`, `Date:`, `Return-Path:`, `X-*`, or `Authentication-Results:`
- [ ] Show a binary payload notice (instead of raw Base64 text) when hovering non-image binary Base64 blocks such as PDF or ZIP attachments
- [ ] Sanitize path traversal segments and illegal filename characters from untrusted attachment filenames in `Email: Save Attachment`
- [ ] Broaden `image/\w+` to match `image/x-icon`, and switch `text/calendar`, `text/x-diff`/`patch`, and XML parts to Base64 highlighting when followed by `Content-Transfer-Encoding: base64`

### Syntax & Embedded Formats

- [ ] Highlight Apple Watch HTML parts (`text/watch-html`) as embedded HTML
- [ ] Make `Subject:`, authentication headers (`ARC-*`, `DKIM-Signature`, `Authentication-Results`, `Received-SPF`), and `Content-Type` values (`text/html`, `text/calendar`, `text/x-diff`, `message/rfc822`, XML, JSON) case-insensitive
- [ ] Add `audio/*`, `video/*`, and `.`/`+` MIME subtypes to header-value MIME type highlighting (avoiding trailing `.` matches)
- [ ] Match mixed-case `Mime-Version:` and `Message-Id:` in `first_line_match`

### Hover Previews

- [ ] Include seconds and short timezone name in `Local Time:` timestamp hover tooltips (guarding long `%Z` names on Windows)
- [ ] Enforce a 1 MB inline size cap on Base64 image hover previews (checked before decoding) with a fallback notice to use **Email: Save Attachment**
- [ ] Detect PNG/JPEG/GIF images by magic bytes on any Base64 block hover (even without an `image/*` `Content-Type` header; return `None` instead of defaulting to `image/jpeg` when unmatched)
- [ ] Honor the enclosing MIME part's `charset=` parameter when decoding Base64 text hover previews
- [ ] Display byte count and an explicit truncation notice (`… (N more lines truncated)`) on Base64 text hover previews

### Live Email Preview

- [ ] Include `Message-ID` in the preview header summary

### Commands & Attachments

- [ ] Honor the enclosing MIME part's `charset=` parameter in `Email: Decode Base64`
- [ ] Add overwrite confirmation before replacing an existing file in `Email: Save Attachment`
- [ ] Anchor `default_dir` to the open project/workspace root when creating email templates from the Command Palette or editor context menu

## Phase 2: Complex, High-Care, or Blocked Items

### Syntax & Navigation

- [ ] Route `image/svg+xml` as embedded XML when unencoded and Base64 when `Content-Transfer-Encoding: base64` (avoid routing unencoded SVG into `body-content-image`)
- [ ] Add `<...>` auto-closing and surrounding bracket pairs for email addresses and `Message-ID` values (requires `.sublime-keymap` bindings strictly scoped to header address/ID contexts so embedded HTML, prose, and `Subject:` lines are unaffected)
- [ ] Detect `Content-Disposition: attachment; filename=...` attachments in `Goto Symbol` even when `Content-Type` omits a `name=` parameter (single-line `.sublime-syntax` matching risks duplicate symbols when both headers are present or context-state explosion)
- [ ] Quoted-Printable HTML highlighting in `bat` once `syntect` supports Sublime Text 4 `extends:` syntax inheritance

### Live Email Preview

- [ ] Support `text/x-amp-html` as a fallback HTML body candidate in `Email: Preview Contents` (only when no `text/html` part exists, with `<amp-img>` mapped to `<img>` in the sanitizer)
- [ ] Optionally follow active email tab switches when a preview sheet is open (opt-in setting; requires careful ST4 multi-sheet and layout handling to avoid focus jumps)

### Commands & Attachments

- [ ] Strengthen binary detection in `Email: Decode Base64` (check `>10%` control bytes in addition to NUL bytes, with exemptions for declared charsets such as `iso-2022-*` and `utf-16*`) and display a status bar notice when skipping binary or non-Base64 input
- [ ] Recurse into embedded `message/rfc822` parts in `Email: Save Attachment` so cursor inside a forwarded email's attachment saves the inner attachment (without breaking saving the forwarded `.eml` itself when cursor is on its headers)
