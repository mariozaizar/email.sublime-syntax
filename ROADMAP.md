# Roadmap to 1.0.0

This document outlines the strategic milestones, architectural requirements, and release criteria for `email.sublime-syntax` to reach **v1.0.0**.

The goal of 1.0.0 is to establish this package as the definitive, production-grade email grammar and inspection toolkit for **Sublime Text** and **bat**, delivering complete RFC compliance, fast performance on large email payloads, and seamless editor ergonomics.

---

## Strategic Milestones

```mermaid
flowchart LR
    M1["Milestone 1<br/>Grammar & Engine"] --> M2["Milestone 2<br/>Editor Ergonomics"]
    M2 --> M3["Milestone 3<br/>Plugin & Tooltips"]
    M3 --> M4["Milestone 4<br/>Test & Tooling"]
    M4 --> M5["Milestone 5<br/>1.0.0 Release"]
```

### Milestone 1: Grammar Hardening & Engine Modernization

Modernize the core syntax definition and address known edge cases in email formats:

- **Sublime Text 4 `version: 2` Migration**:
  - Upgrade `email.sublime-syntax` from legacy `version: 1` to `version: 2`.
  - Validate non-empty lookahead rules and ensure compatibility across both modern ST4 DFA execution and `syntect`/`bat`.
- **`Subject:` Encoded-Word Scoping**:
  - Resolve the scope masking issue in `Subject:` by integrating `encoded-words` and `common` scopes so internationalized subjects (`=?UTF-8?B?...?=`) highlight correctly.
- **International Charset Expansion (RFC 2047)**:
  - Expand encoded-word charset detection beyond `utf-8|windows-1251|iso-*` to support Asian charsets (`gb2312`, `gbk`, `euc-jp`, `shift_jis`, `iso-2022-jp`), Cyrillic (`koi8-r`), and standard `us-ascii`.
- **Nested Multipart MIME Boundaries**:
  - Audit and refine multipart boundary state popping to cleanly support hierarchical MIME trees (e.g. `multipart/mixed` enclosing `multipart/alternative`).
- **Additional MIME Payload Routing**:
  - Route `message/rfc822` (forwarded/attached emails) into `scope:text.eml`.
  - Route `text/calendar` (`.ics` calendar invites).
  - Provide fallback routing for common text attachments (`application/json`, `text/markdown`, `text/csv`).
- **Structured `Received:` Header Scoping**:
  - Add granular scoping for MTA hops (`from`, `by`, `with`, `id`, `for`, `tls`), relay IPs (`[IPv4]`, `[IPv6]`), and trailing timestamps.

---

### Milestone 2: Editor Ergonomics & Sublime Text Integration

Align package behavior with top-tier Sublime Text packages:

- **Code Folding Support (`Preferences/Folding.tmPreferences`)**:
  - Add indentation and folding markers to collapse:
    - Primary header blocks (`From:` down to empty separator line).
    - Individual MIME boundary blocks (`--boundary` to next boundary).
    - Large Base64 attachment payloads.
- **Symbol Indexing Overhaul (`Goto Symbol` / <kbd>Cmd</kbd>+<kbd>R</kbd>)**:
  - Eliminate full-body line indexing in `Preferences/Symbol List - Body.tmPreferences`.
  - Configure `Goto Symbol` to surface:
    - The `Subject:` line as the primary document title.
    - Senders and recipients (`From:`, `To:`).
    - MIME attachments and body parts (`Part: text/html`, `Attachment: file.pdf`).
- **Package Settings (`Preferences/Email.sublime-settings`)**:
  - Provide user-configurable settings:
    - Toggle hover tooltips on/off.
    - Configure max preview lines for Base64 text (default: 50).
    - Configure date formatting preferences (local time vs. UTC order).
- **Command Palette Actions (`Default.sublime-commands`)**:
  - Provide palette commands for email inspection:
    - `Email: Decode Encoded Words (RFC 2047)`
    - `Email: Decode Base64`
    - `Email: Export Base64 Attachment to File`

---

### Milestone 3: Plugin Performance & Tooltip Enhancements (`email_plugin.py`)

Ensure responsiveness on multi-megabyte emails and enhance hover preview capabilities:

- **UI Thread Performance Optimization**:
  - Replace full-buffer `self.view.find_by_selector()` scans on hover with localized scope extraction around `point` (`extract_scope`), eliminating UI stutter on large `.eml` files.
- **Dynamic Image MIME Detection**:
  - Remove hardcoded `data:image/jpeg;base64` in `hover_base64`.
  - Detect actual image format (`image/png`, `image/gif`, `image/webp`, `image/jpeg`) from the enclosing `Content-Type` header or binary magic bytes.
- **Base64 Payload Actions in Hover Popup**:
  - Add interactive link to decode Base64 payload and open in a new tab (`view`).
  - Add interactive link to export decoded binary/image to disk via file dialog.

---

### Milestone 4: Testing & Tooling Infrastructure

- **Expanded Syntax Test Matrix**:
  - Add test suites for nested multiparts, folded continuation headers, international encoded-words, and `Received:` header parsing.
- **Automated Plugin Unit Tests**:
  - Add automated test runs in CI validating `email_plugin.py` datetime parsing, Base64 decoding, and sanitization logic.
- **Complete `bat` / `syntect` Tooling**:
  - Update `scripts/link_bat.sh` to link both `email.sublime-syntax` and `HTML (Quoted Printable).sublime-syntax` into bat's syntax directory.

---

### Milestone 5: Package Control & v1.0.0 Release

- **Package Control Default Channel Submission**:
  - Submit `email.sublime-syntax` to the Package Control default channel repository (`packagecontrol.io`) for one-click installation.
- **Scope Contract Freeze**:
  - Guarantee stable, standard scope names conforming to Sublime Text guidelines.
- **Official v1.0.0 Release**:
  - Tag and release v1.0.0 with full documentation, updated changelog, and release announcements.

---

## Implementation Workflow

To ensure stability, each task from this roadmap will be implemented in dedicated, isolated Pull Requests following the repository guidelines:
1. One feature or fix per PR.
2. Corresponding syntax test assertions in `tests/`.
3. Updating checkboxes in `TODO.md`.
4. Staging release notes in `CHANGELOG.md`.
