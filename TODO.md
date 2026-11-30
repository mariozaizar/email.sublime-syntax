# TODO

This document tracks planned features, technical debt, and backlog enhancements for `email.sublime-syntax` on the path to **v1.0.0**. For high-level milestones and architectural context, see [ROADMAP.md](ROADMAP.md).

## Syntax & Parser Improvements (`email.sublime-syntax`)

### Core Grammar & Modernization
- [ ] **Nested Multipart MIME Boundaries**: Audit and harden multipart boundary stack transitions for nested MIME structures (e.g. `multipart/mixed` enclosing `multipart/alternative`).
- [ ] **Additional MIME Payload Routing**:
  - [ ] Embed `scope:text.eml` for `message/rfc822` (attached or forwarded emails).
  - [ ] Embed `text/calendar` (`.ics` meeting invitations).
  - [ ] Add routing for common text attachments (`application/json`, `text/markdown`, `text/csv`).
- [ ] **Structured `Received:` Header Scoping**: Provide granular scoping for MTA hops (`from`, `by`, `with`, `id`, `for`, `tls`), relay IPs (`[IPv4]`, `[IPv6]`), and trailing timestamps.

### Completed
- [x] **RFC 2047 Charset Expansion**: Expanded encoded-word charset detection in `email.sublime-syntax` with `{{charset}}` supporting all IANA/RFC registered charsets, including East Asian (`gb2312`, `gbk`, `gb18030`, `euc-jp`, `shift_jis`, `iso-2022-jp`, `big5`), Cyrillic (`koi8-r`, `koi8-u`), Western European (`windows-1250` through `windows-1258`), `us-ascii`, and RFC 2231 language-tagged charsets.
- [x] **`Subject:` Encoded-Word Scoping**: Integrated `encoded-words` and `common` contexts within `Subject:` so internationalized headers (`=?UTF-8?B?...?=`, `=?utf-8?q?...?=`) are properly highlighted instead of masked by `entity.name.class.eml`.
- [x] **Sublime Text 4 `version: 2` Migration**: Upgraded `email.sublime-syntax` to `version: 2` with strict lookaheads and modern DFA execution, establishing Sublime Text 4 (Build 4077+) as the minimum supported editor baseline.
- [x] **Timestamp Backtracking / Lookahead**: Modernized the timestamp regex (RFC 5322 section 3.3) by requiring the month name to follow the day (`\b(?=(?:0?[1-9]|[12]\d|3[01])\s{{month3}}\b)`). Prevents false positive date-time scoping on arbitrary numbers 1–31 appearing at line endings.
- [x] **Multipart Scanning State Transitions**: Refactored header scanning state transitions to inspect `Content-Type` and `Content-Transfer-Encoding` at the top level, eliminating the default `multipart/*` assumption. Cleanly routes non-multipart HTML, XML, Base64 image, and Quoted-Printable message bodies without fragile fallback regex heuristics in `body-content-default`.
- [x] **RFC 2047 Trailing Newline Clarification**: Validated per RFC 2047 Section 5 ("An encoded-word MUST NOT extend across more than one line"). Enforced single-line scoping on Quoted-Printable and Base64 encoded-words by popping at line endings (`$`) to prevent multi-line scope leakage.

## Editor Ergonomics & Sublime Text Integration

- [ ] **Code Folding (`Preferences/Folding.tmPreferences`)**:
  - [ ] Fold email header blocks (from `From:` to empty body separator).
  - [ ] Fold individual MIME parts (`--boundary` to next boundary).
  - [ ] Fold large Base64 attachment blocks.
- [ ] **Symbol Indexing Overhaul (`Preferences/Symbol List - *.tmPreferences`)**:
  - [ ] Index the `Subject:` value as the primary document symbol (`Goto Symbol` / <kbd>Cmd</kbd>+<kbd>R</kbd>).
  - [ ] Index sender and recipient headers (`From:`, `To:`).
  - [ ] Index MIME attachments and body parts (`Part: text/html`, `Attachment: invoice.pdf`).
  - [ ] Remove full-body line indexing in `Symbol List - Body.tmPreferences` to prevent symbol list pollution.
- [ ] **Package Settings (`Preferences/Email.sublime-settings`)**:
  - [ ] Configurable hover popups (enable/disable).
  - [ ] Configurable max lines for Base64 text preview.
  - [ ] Configurable date display preferences (local time vs. UTC order).
- [ ] **Command Palette Actions (`Default.sublime-commands`)**:
  - [x] Add `Email: Decode Encoded Words (RFC 2047)`.
  - [ ] Add `Email: Decode Base64 in New Tab`.
  - [ ] Add `Email: Export Base64 Attachment to File`.
  - [ ] Add `Email: Copy Decoded Subject`.

## Plugin Features & Performance (`email_plugin.py`)

- [ ] **Hover UI Thread Optimization**: Replace full-buffer `self.view.find_by_selector()` scans on hover with localized scope extraction (`extract_scope`) to eliminate UI lag on large `.eml` files.
- [ ] **Dynamic Image MIME Detection**: Replace hardcoded `image/jpeg` with dynamic format detection (`image/png`, `image/gif`, `image/webp`, `image/jpeg`) based on `Content-Type` headers or magic bytes.
- [ ] **Base64 Image Export**: Add an action link in the hover preview popup to export the decoded image/payload directly to disk.
- [ ] **Decode Base64 in New View**: Add an action link in the hover preview popup to decode the entire Base64 block and open it in a new Sublime Text buffer/tab (`view`).

## Testing, Tooling & Distribution

- [ ] **Extended Syntax Tests**: Add test fixtures and assertions for nested multiparts, folded continuation headers, international encoded-words, and `Received:` header parsing.
- [x] **Automated Plugin Unit Tests**: Added unit test suite (`tests/test_plugin.py`) verifying RFC 2047 encoded-word decoding in CI.
- [ ] **Complete `bat` / `syntect` Tooling**: Update `scripts/link_bat.sh` to link companion syntax files (`HTML (Quoted Printable).sublime-syntax`).
- [ ] **Package Control Registration**: Submit `email.sublime-syntax` to the Package Control default channel repository.
