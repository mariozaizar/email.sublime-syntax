# TODO

This document tracks planned features, technical debt, and backlog enhancements for `email.sublime-syntax` on the path to **v1.0.0**. For high-level milestones and architectural context, see [ROADMAP.md](ROADMAP.md).

## Syntax & Parser Improvements (`email.sublime-syntax`)

### Completed
- [x] **Structured `Received:` Header Scoping**: Added dedicated `Received:` header grammar (RFC 5321 §4.4 / RFC 5322 §3.6.7) scoping MTA hop clauses (`from`, `by`, `via`, `with`, `id`, `for`, `tls`), relay hostnames, protocols (`ESMTP`, `ESMTPS`, `ESMTPSA`, etc.), queue IDs, RFC 5321 `[IPv6:...]` literals, relay IPs and TLS metadata (`version=`, `cipher=`, `bits=`) inside comments, and trailing timestamps.
- [x] **Nested Multipart MIME Boundaries**: Audited and hardened multipart boundary stack transitions for nested MIME structures (`multipart/mixed` → `multipart/related` → `multipart/alternative`), proper closing-boundary unwinding, RFC 2046 boundary characters, empty part guards, and top-level epilogue isolation.
- [x] **Additional MIME Payload Routing**:
  - [x] Embed `scope:text.eml` for `message/rfc822` (attached or forwarded emails).
  - [x] Route `text/calendar` (`.ics` meeting invitations per RFC 5545).
  - [x] Embed `scope:source.diff` for unified diffs and patches (`text/x-diff`, `text/x-patch`).
- [x] **RFC 2047 Charset Expansion**: Expanded encoded-word charset detection in `email.sublime-syntax` with `{{charset}}` supporting all IANA/RFC registered charsets, including East Asian (`gb2312`, `gbk`, `gb18030`, `euc-jp`, `shift_jis`, `iso-2022-jp`, `big5`), Cyrillic (`koi8-r`, `koi8-u`), Western European (`windows-1250` through `windows-1258`), `us-ascii`, and RFC 2231 language-tagged charsets.
- [x] **`Subject:` Encoded-Word Scoping**: Integrated `encoded-words` and `common` contexts within `Subject:` so internationalized headers (`=?UTF-8?B?...?=`, `=?utf-8?q?...?=`) are properly highlighted instead of masked by `entity.name.class.eml`.
- [x] **Sublime Text 4 `version: 2` Migration**: Upgraded `email.sublime-syntax` to `version: 2` with strict lookaheads and modern DFA execution, establishing Sublime Text 4 (Build 4077+) as the minimum supported editor baseline.
- [x] **Timestamp Backtracking / Lookahead**: Modernized the timestamp regex (RFC 5322 section 3.3) by requiring the month name to follow the day (`\b(?=(?:0?[1-9]|[12]\d|3[01])\s{{month3}}\b)`). Prevents false positive date-time scoping on arbitrary numbers 1–31 appearing at line endings.
- [x] **Multipart Scanning State Transitions**: Refactored header scanning state transitions to inspect `Content-Type` and `Content-Transfer-Encoding` at the top level, eliminating the default `multipart/*` assumption. Cleanly routes non-multipart HTML, XML, Base64 image, and Quoted-Printable message bodies without fragile fallback regex heuristics in `body-content-default`.
- [x] **RFC 2047 Trailing Newline Clarification**: Validated per RFC 2047 Section 5 ("An encoded-word MUST NOT extend across more than one line"). Enforced single-line scoping on Quoted-Printable and Base64 encoded-words by popping at line endings (`$`) to prevent multi-line scope leakage.

## Editor Ergonomics & Sublime Text Integration

- [x] **Code Folding (`Preferences/Folding.tmPreferences`)**:
  - [x] Fold multi-line continuation headers (e.g. `Received:`, `DKIM-Signature:`) and multi-line header comments.
  - [x] Fold individual MIME parts (`--boundary` to next boundary).
  - [x] Fold large Base64 attachment blocks.
- [x] **Symbol Indexing Overhaul (`Preferences/Symbol List - *.tmPreferences`)**:
  - [x] Surface a single top-level `Header Section` structural anchor (`Goto Symbol` / <kbd>Cmd</kbd>+<kbd>R</kbd>).
  - [x] Index unique `Message-ID` values in both single-file (`Cmd+R`) and project-wide (`Cmd+Shift+R`) symbol lookup.
  - [x] Index multipart containers (`Multipart: multipart/mixed`, `Multipart: multipart/alternative`) and MIME body parts (`Part: text/plain`, `Part: text/html`) with implicit `Part: text/plain` fallback when `Content-Type` is omitted.
  - [x] Index named MIME attachments (`Attachment: text/plain ("report.txt")`, `Attachment: image/png ("sample_icon_64x64.png")`) without duplicating `Part:` entries.
  - [x] Remove full-body line indexing in `Symbol List - Body.tmPreferences` to prevent symbol list pollution.
- [x] **Command Palette Actions (`Default.sublime-commands`)**:
  - [x] Add `Email: Decode Encoded Words (RFC 2047)`.
  - [x] Add `Email: Decode Base64`.
  - [x] Add `Email: Export Attachment to File` (supporting Base64 binary & text attachments).

## Plugin Features & Performance (`email_plugin.py`)

- [x] **Hover UI Thread Optimization**: Replace full-buffer `self.view.find_by_selector()` scans on hover with localized scope extraction (`extract_scope`) to eliminate UI lag on large `.eml` files.
- [x] **Dynamic Image MIME Detection**: Replace hardcoded `image/jpeg` with dynamic format detection (`image/png`, `image/gif`, `image/webp`, `image/jpeg`) based on `Content-Type` headers or magic bytes.

## Testing, Tooling & Distribution

- [x] **Extended Syntax Tests**: Added test fixtures and cursor scope assertions for nested multiparts (`tests/syntax_test_nested_multipart.eml`), folded continuation headers, international encoded-words, and `Received:` header parsing (`tests/syntax_test_received_header.eml`).
- [x] **Automated Plugin Unit Tests**: Added unit test suite (`tests/test_plugin.py`) verifying RFC 2047 encoded-word decoding in CI.
- [x] **Complete `bat` / `syntect` Tooling**: Hardened `scripts/link_bat.sh` for cross-platform `bat`/`batcat` support, expanded CI `bat` verification across all `tests/fixtures/*.eml`, added `tests/fixtures/quoted_printable_html.eml`, and documented why `email_qp.sublime-syntax` is excluded from `bat` (`syntect` lacks ST4 `extends:` support).
- [ ] **Package Control Registration**: Submit `email.sublime-syntax` to the Package Control default channel repository.
