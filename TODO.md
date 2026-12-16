# TODO

Tracked enhancements and known bugs for `email.sublime-syntax`.

## Syntax & Embedded Formats

- [ ] Quoted-Printable HTML highlighting in `bat` once `syntect` supports Sublime Text 4 `extends:` syntax inheritance
- [ ] Highlight Apple Watch HTML parts (`text/watch-html`) as embedded HTML
- [ ] Make `Subject:`, authentication headers (`ARC-*`, `DKIM-Signature`, `Authentication-Results`, `Received-SPF`), and `Content-Type` values (`text/html`, `text/calendar`, `text/x-diff`, `message/rfc822`, XML, JSON) case-insensitive
- [ ] Add `audio/*`, `video/*`, and `.`/`+` MIME subtypes to header-value MIME type highlighting
- [ ] Match mixed-case `Mime-Version:` and `Message-Id:` in `first_line_match`
- [ ] Add `<...>` auto-closing and surrounding bracket pairs for email addresses and `Message-ID` values

## Hover Previews

- [ ] Include seconds and short timezone name in `Local Time:` timestamp hover tooltips
- [ ] Enforce a 1 MB inline size cap on Base64 image hover previews with a fallback notice to use **Email: Save Attachment**
- [ ] Detect PNG/JPEG/GIF images by magic bytes on any Base64 block hover (even without an `image/*` `Content-Type` header)
- [ ] Honor the enclosing MIME part's `charset=` parameter when decoding Base64 text hover previews
- [ ] Display byte count and an explicit truncation notice (`… (N more lines truncated)`) on Base64 text hover previews

## Live Email Preview

- [ ] Support `text/x-amp-html` as an HTML body candidate in `Email: Preview Contents`
- [ ] Include `Message-ID` in the preview header summary
- [ ] Optionally follow active email tab switches when a preview sheet is open

## Commands & Attachments

- [ ] Honor the enclosing MIME part's `charset=` parameter in `Email: Decode Base64`
- [ ] Strengthen binary detection in `Email: Decode Base64` (check `>10%` control bytes in addition to NUL bytes) and display a status bar notice when skipping binary or non-Base64 input
- [ ] Add overwrite confirmation before replacing an existing file in `Email: Save Attachment`
- [ ] Recurse into embedded `message/rfc822` parts in `Email: Save Attachment` so cursor inside a forwarded email's attachment saves the inner attachment
- [ ] Anchor `default_dir` to the open project/workspace root when creating email templates from the Command Palette or editor context menu

## Navigation & Outline

- [ ] Detect `Content-Disposition: attachment; filename=...` attachments in `Goto Symbol` even when `Content-Type` omits a `name=` parameter

## Bugs

- [ ] Fix `Preferences/Symbol List - Headers.tmPreferences` requiring `keyword.other.eml`, which omits `Header Section` from `Goto Symbol` whenever an email's first header is `From:`, `Subject:`, `Date:`, `Return-Path:`, `X-*`, or `Authentication-Results:`
- [ ] Show a binary payload notice (instead of raw Base64 text) when hovering non-image binary Base64 blocks such as PDF or ZIP attachments
- [ ] Sanitize path traversal segments and illegal filename characters from untrusted attachment filenames in `Email: Save Attachment`
- [ ] Broaden `image/\w+` to match `image/svg+xml` and `image/x-icon`, and switch `text/calendar`, `text/x-diff`/`patch`, and XML parts to Base64 highlighting when followed by `Content-Transfer-Encoding: base64`
