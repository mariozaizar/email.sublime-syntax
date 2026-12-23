# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [1.6.1] - 2026-12-23

### Added
- Added a single-page GitHub Pages promotional website in `docs/` (`index.html`, `styles.css`, `theme.js`, `.nojekyll`, and `docs/images/`) with Sublime Text orange brand accents, top navigation, Package Control & install CTAs, theme-switching editor screenshots with a Sublime app icon badge (`docs/images/app.png`) and full-resolution lightbox modal, an 8-card feature highlight grid linking to `FEATURES.md`, and footer links ([#52](https://github.com/mariozaizar/email.sublime-syntax/pull/52), [#54](https://github.com/mariozaizar/email.sublime-syntax/pull/54), [#55](https://github.com/mariozaizar/email.sublime-syntax/pull/55)).

### Changed
- Updated the promotional site (`docs/index.html`, `docs/styles.css`) to use `email.sublime-syntax` as the site title and top-nav brand name, shorten the hero heading to `Sublime`, refresh `docs/images/light.png` and `docs/images/dark.png`, and display the Sublime app icon badge over the hero screenshot.
- Consolidated image assets under `docs/images/`, removed the duplicate root `images/` directory and its `.gitattributes` entry, updated `README.md` to reference raw GitHub URLs under `docs/images/`, and removed badges and the author tagline from `README.md`.
- Reworked the 1280×640 dark-mode `social.png` banner ([#53](https://github.com/mariozaizar/email.sublime-syntax/pull/53)), updated default branch references from `master` to `main` ([#56](https://github.com/mariozaizar/email.sublime-syntax/pull/56)), excluded `/docs` from Package Control release archives via `.gitattributes`, and updated `README.md` and `AGENTS.md` to reference `https://mariozaizar.github.io/email.sublime-syntax/`.

## [1.6.0] - 2026-12-14

### Added

#### Bounce Report (`message/delivery-status`) Highlighting
- Added dedicated RFC 3464 scoping and structured highlighting for `message/delivery-status` bounce/DSN parts in `email.sublime-syntax`, highlighting DSN field names (`Reporting-MTA`, `Received-From-MTA`, `Remote-MTA`, `Original-Recipient`, `Final-Recipient`, `Action`, `Status`, `Diagnostic-Code`, `Arrival-Date`, `Last-Attempt-Date`, `Will-Retry-Until`, `Original-Envelope-Id`, `Final-Log-ID`), `Action` keywords (`failed`, `delayed`, `delivered`, `relayed`, `expanded`), type prefixes (`dns;`, `rfc822;`, `smtp;`, `X-*;`), enhanced status codes (`5.1.1`, `4.4.1`), and SMTP reply codes (`550`, `451`, `552`) across folded continuation lines, with syntax tests in `tests/syntax_test_delivery_status.eml` ([#50](https://github.com/mariozaizar/email.sublime-syntax/pull/50)).

## [1.5.0] - 2026-12-14

### Added

#### Live Email Preview
- Added `Email: Preview Contents` (`email_preview`) to open a live-updating side-by-side Sublime Text 4 `HtmlSheet` preview of `.eml`/`.mbox` files (with `cid:` inline images, attachment summary, HTML sanitization with remote-image blocking, and debounced refreshes on edit), wired into `Default.sublime-commands` and `Context.sublime-menu` ([#48](https://github.com/mariozaizar/email.sublime-syntax/pull/48)).

#### One-Click Email Templates
- Added `Email: New Plain-Text Email`, `Email: New HTML Email`, and `Email: New Multipart Email` (`email_new_template`) in `email_plugin.py`, `Default.sublime-commands`, `Context.sublime-menu`, and `Side Bar.sublime-menu` (`Email ▸ Templates ▸`), creating uniquely named untitled `.eml` views (`plain.eml`, `html.eml`, `multipart.eml`) with live UTC `Date:`, unique `Message-ID`, `scope:text.eml` syntax assignment, interactive snippet tabstops, and sidebar `default_dir` resolution ([#48](https://github.com/mariozaizar/email.sublime-syntax/pull/48)).

#### Package Settings (`Email.sublime-settings`)
- Added `Email.sublime-settings` with `hover_enabled` (default `true`), `Preferences: Email Settings` (`email_edit_settings`) in `Default.sublime-commands`, and **Preferences → Package Settings → Email → Settings** in `Main.sublime-menu` ([#48](https://github.com/mariozaizar/email.sublime-syntax/pull/48)).

#### MBOX Outline & Message Folding
- Added `Preferences/Symbol List - MBOX.tmPreferences` to surface individual MBOX `From ` messages as `Message: <sender> (<timestamp>)` entries in `Goto Symbol` (`Cmd+R` / `Ctrl+R`), and updated `Preferences/Folding.tmPreferences` to fold individual MBOX messages from envelope to envelope while terminating MIME and Base64 folds at MBOX boundaries ([#48](https://github.com/mariozaizar/email.sublime-syntax/pull/48)).

#### Context-Aware Comment Toggling
- Added `EmailToggleCommentCommand` (`email_toggle_comment`) in `email_plugin.py` along with `Default (OSX).sublime-keymap`, `Default (Linux).sublime-keymap`, and `Default (Windows).sublime-keymap` (`Cmd+/` / `Ctrl+/` on `text.eml`) to automatically toggle RFC 5322 `( ... )` comments inside headers (preserving `Header-Name:` prefixes and folded indentation) while delegating body lines to `> ` reply-quote toggling ([#48](https://github.com/mariozaizar/email.sublime-syntax/pull/48)).

### Removed

#### UTC Timestamp Hover Conversion
- Removed the deprecated UTC line from the timestamp hover tooltip in `EmailViewListener.hover_datetime` (`email_plugin.py`); hovering an RFC 5322 or MBOX timestamp now shows only the Local time with relative time (e.g., `6 days ago`), and updated `FEATURES.md` and `tests/test_plugin.py` accordingly ([#48](https://github.com/mariozaizar/email.sublime-syntax/pull/48)).

### Changed

#### Base64 Text Hover Line Limit
- Raised the Base64 text hover preview limit in `EmailViewListener.hover_base64` (`email_plugin.py`) from 50 to 100 decoded lines via a new `BASE64_HOVER_MAX_LINES` constant, with a regression test in `tests/test_plugin.py` and an updated `FEATURES.md` ([#48](https://github.com/mariozaizar/email.sublime-syntax/pull/48)).

## [1.4.0] - 2026-12-10

### Added

#### Base64 & Quoted-Printable Encode Commands
- Added `Email: Encode Base64` (`email_encode_base64`) and `Email: Encode Quoted-Printable` (`email_encode_quoted_printable`) to `email_plugin.py`, `Default.sublime-commands`, and the `Base64 ▸` and `Quoted-Printable ▸` submenus in `Context.sublime-menu`, supporting multi-selection and current-line fallback with RFC 2045 76-character wrapping ([#46](https://github.com/mariozaizar/email.sublime-syntax/pull/46)).

## [1.3.0] - 2026-12-10

### Added

#### Email Address Anonymizer Command
- Added `Email: Anonymize Email Addresses` (`email_anonymize`) to the Command Palette and the primary actions section of the `Email` context menu, performing consistent 2-pass replacement of email addresses and associated display names (quoted, unquoted, RFC 2047 encoded-words, and standalone body mentions) across RFC 2606 domains (`example.com`, `example.org`, `example.net`) while preserving system role prefixes (`noreply`, `postmaster`, etc.), ID/MIME headers, MIME boundaries, Base64 payloads, and `CRLF`/`LF` line endings in `email_plugin.py` ([#41](https://github.com/mariozaizar/email.sublime-syntax/pull/41)).

## [1.2.1] - 2026-12-10

### Changed

#### README Style Refresh & Image Organization
- Refreshed `README.md` with Package Control and GitHub Release badges, a concise `Features` bullet list, updated Documentation and Sibling Packages references, and removed the `FAQ` section ([#45](https://github.com/mariozaizar/email.sublime-syntax/pull/45)).
- Moved image assets from `.github/` to `images/` (`images/social.png`, refreshed `images/dark.png`, and new `images/light.png`), removed `.github/BAT-demo.png`, and excluded `/images` from Package Control archives in `.gitattributes` ([#45](https://github.com/mariozaizar/email.sublime-syntax/pull/45)).

#### Context Menu & Command Palette Organization
- Reorganized the right-click **Email** context menu (`Context.sublime-menu`) into primary actions (`Save Attachment`, `See Delivery Report`) separated from transform submenus (`Base64 ▸ Decode`, `Quoted-Printable ▸ Decode`, `Encoded-Words ▸ Decode`), and updated command ordering in `Default.sublime-commands` ([#45](https://github.com/mariozaizar/email.sublime-syntax/pull/45)).

## [1.2.0] - 2026-12-10

### Added

#### Email Delivery Report Command
- Added `Email: See Delivery Report` (`email_generate_delivery_report`) to the Command Palette and `Email` context menu, tracing top-level `Date:` and `Received:` headers oldest → newest and opening a unique Markdown scratch tab (`email-delivery-report.md`) with a fenced `eml` header summary, `Sender`/`Relay`/`Recipient` delay table, Mermaid `pie` chart, horizontal `flowchart LR` diagram, and escaped untrusted header rendering in `email_plugin.py` ([#42](https://github.com/mariozaizar/email.sublime-syntax/pull/42)).

### Changed

#### Command Name Alignment
- Renamed `Email: Export Attachment to File` to `Email: Save Attachment` (`Save Attachment` in the `Email` context menu) across `Default.sublime-commands`, `Context.sublime-menu`, `email_plugin.py`, and documentation while preserving the `email_export_attachment` command ID ([#42](https://github.com/mariozaizar/email.sublime-syntax/pull/42)).

## [1.1.1] - 2026-12-09

### Added

#### Project TODO Checklist
- Added `TODO.md` tracking upcoming feature parity items and in-flight experimental commands ([#39](https://github.com/mariozaizar/email.sublime-syntax/pull/39)).

### Changed

#### Documentation Cleanup
- Removed the `Test Fixtures` entry from the `References` section of `README.md`, removed the trailing `Note:` callout from `INSTALL.md`, and removed the Quoted-Printable HTML footnote from `FEATURES.md` ([#39](https://github.com/mariozaizar/email.sublime-syntax/pull/39)).

## [1.1.0] - 2026-12-06

### Added

#### `.mbox` Support, MBOX Envelopes & First-Line Auto-Detection
- Added `mbox` to `file_extensions`, `first_line_match` (matching MBOX `From ` envelopes and standard RFC 5322 headers for extensionless Maildir/email files), and RFC 4155 `From <sender> <timestamp>` MBOX envelope highlighting with multi-message boundary resets (`tests/syntax_test_mbox.eml`) in `email.sublime-syntax` ([#38](https://github.com/mariozaizar/email.sublime-syntax/pull/38)).

#### Expanded Embedded Language Routing
- Added embedded JSON highlighting (`application/json`, `text/json`, `*+json` → `source.json`), AMP HTML routing (`text/x-amp-html` → `text.html.basic`), and `application/x-patch` diff routing (`source.diff`) across root and multipart MIME parts with syntax test coverage ([#38](https://github.com/mariozaizar/email.sublime-syntax/pull/38)).

#### Address Display Names & Null Bounce Paths
- Added unquoted display-name highlighting (`string.unquoted.display-name.eml`) before `<user@domain>` and empty bounce path highlighting (`Return-Path: <>` as `constant.language.null-sender.eml`) in headers ([#38](https://github.com/mariozaizar/email.sublime-syntax/pull/38)).

#### Encoded-Words Hover Preview (RFC 2047)
- Scoped RFC 2047 encoded-words as `meta.encoded-word.eml` and added `EmailViewListener.hover_encoded_word` in `email_plugin.py` to preview decoded Unicode text on hover (including folded multi-line headers and RFC 2231 `*lang` charset tags) ([#38](https://github.com/mariozaizar/email.sublime-syntax/pull/38)).

### Changed

#### RFC 5322 Header Grouping & ID Scoping
- Grouped header field name scopes into MIME & delivery headers (`keyword.other.eml`), authentication & security headers (`support.type.header.eml`, covering all `ARC-*` headers), custom `X-*` headers (`entity.other.attribute-name.header.eml`), and standard/generic headers (`entity.name.tag.header.eml`), scoped `<id@domain>` tokens in `In-Reply-To`, `References`, and `Content-ID` as `entity.name.label.eml`, and updated syntax test assertions across `tests/syntax_test_*.eml` ([#38](https://github.com/mariozaizar/email.sublime-syntax/pull/38)).

#### Reply-Quoted Lines (`> ...`)
- Updated `plaintext-blockquote` to highlight full reply-quoted lines (including nested `> >` quotes) as `markup.quote.eml comment.line.quote.eml` with `punctuation.definition.comment.eml` markers ([#38](https://github.com/mariozaizar/email.sublime-syntax/pull/38)).

#### Compact Date Hover Preview
- Updated `EmailViewListener.hover_datetime` in `email_plugin.py` to display concise `Mon DD, YYYY HH:MM AM/PM` Local (with relative time, e.g., `6 days ago`) and UTC timestamps, including support for MBOX `asctime` envelope timestamps ([#38](https://github.com/mariozaizar/email.sublime-syntax/pull/38)).

#### Documentation, Assets & Dev Script Refresh
- Refreshed `README.md`, `FEATURES.md`, `INSTALL.md`, `CHANGELOG.md` (subheader + bullet formatting), and `.github/social.png`, added `zed-email` under sibling packages, removed backticks around `bat` in prose/headings, and updated `scripts/link_sublime.sh` to target Sublime Text 4 exclusively ([#38](https://github.com/mariozaizar/email.sublime-syntax/pull/38)).

### Fixed

#### Base64 Hover Previews & Image Format Fallback
- Updated `EmailViewListener.hover_base64` in `email_plugin.py` to expand across contiguous body Base64 lines via `extract_base64_region`, removed the stray space after `base64,` in inline `data:` image URIs, and added a concise fallback (`image/<type> preview is unsupported`) for non-minihtml image formats (`WebP`, `BMP`, `ICO`, `SVG`) ([#38](https://github.com/mariozaizar/email.sublime-syntax/pull/38)).

### Removed

#### Obsolete `text/watch-html` Routing
- Removed `text/watch-html` from HTML MIME routing in `email.sublime-syntax` ([#38](https://github.com/mariozaizar/email.sublime-syntax/pull/38)).

## [1.0.5] - 2026-12-04

### Changed

#### Automated Release-Based Email Fixtures Sync
- Replaced the `tests/fixtures` Git submodule with vendored email-only fixtures in `tests/fixtures/emails/` extracted from the `emails/` directory of [`mariozaizar/emails`](https://github.com/mariozaizar/emails) releases, added `scripts/sync_fixtures.sh` with SHA-256 checksum verification, added `.github/workflows/sync-fixtures.yml` to check weekly (or on demand) for new `mariozaizar/emails` releases and open Dependabot-style update PRs whenever fixture files change, preserved raw fixture line endings via `tests/fixtures/emails/** -text` in `.gitattributes`, and updated CI workflows, unit tests, and developer docs ([#36](https://github.com/mariozaizar/email.sublime-syntax/pull/36)).

## [1.0.4] - 2026-12-04

### Changed

#### Centralized Email Test Fixtures (`mariozaizar/emails@v1.0.0`)
- Replaced locally committed raw email fixtures in `tests/fixtures/` with the versioned [`mariozaizar/emails`](https://github.com/mariozaizar/emails) Git submodule mounted at `tests/fixtures` (pinned to `v1.0.0`, with categorized messages under `tests/fixtures/emails/`), updated plugin unit tests (adding `manifest.json` and multi-format fixture coverage), enabled `submodules: true` and full-corpus `bat` validation in CI/release workflows, excluded `.gitmodules` in `.gitattributes`, and updated developer documentation and scripts ([#35](https://github.com/mariozaizar/email.sublime-syntax/pull/35)).

#### Documentation Cleanup
- Added a Pulsar FAQ (`language-eml`) to `README.md`, simplified screenshot headings and references to emails across docs, and removed redundant `---` horizontal rules across Markdown files ([#35](https://github.com/mariozaizar/email.sublime-syntax/pull/35)).

## [1.0.3] - 2026-12-02

### Added

#### Automated `bat-source` Release Branch
- Added a `sync-bat-source` job to `.github/workflows/release.yml` that publishes a `syntect`-compatible `bat-source` branch (`email.sublime-syntax`, `LICENSE.md`, and `README.md`, omitting the Sublime Text 4-only `email_qp.sublime-syntax` and routing quoted-printable HTML bodies to `scope:text.html.basic`) and validates it with `bat cache --build` on every release ([#34](https://github.com/mariozaizar/email.sublime-syntax/pull/34)).

## [1.0.2] - 2026-12-02

### Changed

#### README & Demo Screenshots
- Replaced the legacy single screenshot (`.github/demo.png`) with dedicated **Sublime Text 4 (Build 4215)** (`.github/ST4-demo.png`) and **`bat` (0.27.0)** (`.github/BAT-demo.png`) demo screenshots, refined README formatting/alt text, and updated Sublime Text 3 FAQ & sibling package references to point to `eml-tmLanguage` ([#33](https://github.com/mariozaizar/email.sublime-syntax/pull/33)).

## [1.0.1] - 2026-12-02

### Fixed

#### Conditional Context Menu & Command Visibility
- Scoped all email commands (`is_visible` and `is_enabled`) to `text.eml` views and active cursor context, and grouped right-click actions under a compact `Email` submenu so non-email files are never cluttered ([#32](https://github.com/mariozaizar/email.sublime-syntax/pull/32)).

### Changed

#### Package Control Archive Hygiene
- Added `.gitattributes` `export-ignore` rules to exclude CI files, tests, helper scripts, and repository-only docs from Package Control release archives ([#32](https://github.com/mariozaizar/email.sublime-syntax/pull/32)).

#### README & Documentation Alignment
- Updated README preview/demo imagery and links, aligned the minimum supported Sublime Text 4 baseline to Build 4143+ (covering `foldScopes`), and updated Package Control installation docs to reference the `EML (E-Mail)` package name ([#32](https://github.com/mariozaizar/email.sublime-syntax/pull/32)).

## [1.0.0] - 2026-12-01

First stable release of `email.sublime-syntax` for **Sublime Text 4** (Build 4077+) and **`bat`**, establishing a stable standard scope contract and consolidating the complete email highlighting, inspection, navigation, folding, and decoding toolkit built across the `0.x` series.

### Added

#### In-Place Quoted-Printable Decoder
- Added `Email: Decode Quoted-Printable` to unwrap soft line breaks and decode `=XX` text/HTML bodies in place across selections or enclosing MIME parts, with declared-charset support, binary safeguards, a 76-character capped test fixture, and unit tests ([#31](https://github.com/mariozaizar/email.sublime-syntax/pull/31)).

#### Sublime Text 4 Python 3.8 Plugin Host
- Pinned the package to Sublime Text 4's Python 3.8 plugin host with an automated Python 3.8 AST compatibility test ([#31](https://github.com/mariozaizar/email.sublime-syntax/pull/31)).

#### User & Community Documentation
- Consolidated roadmap/backlog notes into a user-focused feature guide, split detailed setup instructions into an installation guide, added an accessibility guide following GitHub standards, and added a `v1.0.0` Package Control upgrade message ([#31](https://github.com/mariozaizar/email.sublime-syntax/pull/31)).

### Changed

#### Refreshed README & Logo
- Redesigned the README in pure Markdown with a modern neon envelope icon, high-level highlights, single-command installation, and a concise FAQ ([#31](https://github.com/mariozaizar/email.sublime-syntax/pull/31)).

#### Consistent Menu Ordering
- Alphabetically ordered all email actions across the Command Palette and context menu and simplified the Encoded-Words caption ([#31](https://github.com/mariozaizar/email.sublime-syntax/pull/31)).

#### Governance & Release Docs
- Updated the MIT license (`2020-2026`), upgraded the Code of Conduct to Contributor Covenant v2.1, modernized the security policy around GitHub Private Vulnerability Reporting and a 90-day disclosure process, and streamlined the release guide to the automated merge workflow ([#31](https://github.com/mariozaizar/email.sublime-syntax/pull/31)).

#### GitHub Workflows & Templates
- Hardened CI and release workflows with least-privilege permissions, concurrency guards, and safe environment-variable passing; expanded CodeQL to scan both `python` and `actions`; upgraded issue templates to YAML Issue Forms with security reporting links; batched Dependabot updates; and sanitized all `.eml` fixtures to remove PII ([#31](https://github.com/mariozaizar/email.sublime-syntax/pull/31)).

### Removed

#### Pre-1.0 Planning Docs & Legacy Scanner
- Retired the pre-1.0 roadmap/backlog files and removed the deprecated OSSAR workflow in favor of native CodeQL scanning ([#31](https://github.com/mariozaizar/email.sublime-syntax/pull/31)).

## [0.11.1] - 2026-12-01

### Changed

#### Rename & Hide Internal Companion Syntax (`email_qp.sublime-syntax`)
- Renamed `HTML (Quoted Printable).sublime-syntax` to `email_qp.sublime-syntax` so it sits cleanly alongside `email.sublime-syntax` without spaces or parentheses, and added `hidden: true` so Sublime Text collapses the `Email ▸` syntax submenu into a single top-level `Email` entry while keeping embedded Quoted-Printable HTML highlighting (`scope:text.html.basic.quoted-printable`) intact ([#30](https://github.com/mariozaizar/email.sublime-syntax/pull/30)).

#### Hardened `bat` / `syntect` Tooling (`scripts/link_bat.sh`, `.github/workflows/syntax-tests.yml`, `README.md`)
- Updated `scripts/link_bat.sh` with `set -euo pipefail`, automatic `bat`/`batcat` binary detection, actionable cross-platform install guidance, removal of unused empty `themes/` directory creation, and clean completion instructions matching `scripts/link_sublime.sh` instead of automatically opening a fixture preview ([#30](https://github.com/mariozaizar/email.sublime-syntax/pull/30)).
- Updated `README.md` installation docs to note that `bat` ships `email.sublime-syntax` built in, provide a standard `curl` + `bat cache --build` override for installing the latest version without cloning, position `scripts/link_sublime.sh` and `scripts/link_bat.sh` as local development helpers, and document why `email_qp.sublime-syntax` is excluded from `bat` (`syntect` lacks ST4 `extends:` support) ([#30](https://github.com/mariozaizar/email.sublime-syntax/pull/30)).
- Updated the CI `Test bat integration` workflow step to execute `./scripts/link_bat.sh` directly and render every fixture in `tests/fixtures/*.eml` through `bat` ([#30](https://github.com/mariozaizar/email.sublime-syntax/pull/30)).

### Added

#### Quoted-Printable HTML Comparison Fixture (`tests/fixtures/quoted_printable_html.eml`)
- Added a multipart fixture combining Quoted-Printable plain text, standard HTML, and Quoted-Printable HTML to make side-by-side manual verification in Sublime Text 4 vs. `bat` straightforward ([#30](https://github.com/mariozaizar/email.sublime-syntax/pull/30)).

## [0.11.0] - 2026-12-01

### Added

#### Structural Symbol Indexing (`Goto Symbol` / `Cmd+R` & `Cmd+Shift+R`)
- Added `Preferences/Symbol List - Message-ID.tmPreferences` to index unique `Message-ID` values in both single-file `Goto Symbol` (`Cmd+R`) and project-wide `Goto Symbol in Project` (`Cmd+Shift+R`) ([#29](https://github.com/mariozaizar/email.sublime-syntax/pull/29)).
- Added `Preferences/Symbol List - Parts.tmPreferences` to index `Content-Type` multipart containers (`Multipart: multipart/mixed`, `Multipart: multipart/alternative`) and MIME body parts (`Part: text/plain`, `Part: text/html`, etc.) ([#29](https://github.com/mariozaizar/email.sublime-syntax/pull/29)).
- Added `Preferences/Symbol List - Implicit Parts.tmPreferences` with `body-content-default-implicit` fallback so MIME parts or plain messages omitting `Content-Type:` still surface as `Part: text/plain` ([#29](https://github.com/mariozaizar/email.sublime-syntax/pull/29)).
- Added `Preferences/Symbol List - Attachments.tmPreferences` to index `Content-Type` headers declaring `name=` as `Attachment: <mime/type> (<name>)` (e.g., `Attachment: text/plain ("report.txt")`, `Attachment: image/png ("sample_icon_64x64.png")`) without creating duplicate `Part:` entries ([#29](https://github.com/mariozaizar/email.sublime-syntax/pull/29)).
- Added `Preferences/Symbol List - Hide.tmPreferences` to suppress Sublime Text's default `entity.name` and embedded symbol indexing (`Received:` domains, encoded-word charsets, diff `@@` hunks, HTML `#id`s, and embedded `<style>` CSS selectors) ([#29](https://github.com/mariozaizar/email.sublime-syntax/pull/29)).
- Added lightweight structural symbol scopes (`meta.symbol.headers.eml`, `meta.symbol.message-id.eml`, `meta.symbol.part.eml`, `meta.symbol.part.implicit.eml`, `meta.symbol.attachment.eml`) in `email.sublime-syntax` ([#29](https://github.com/mariozaizar/email.sublime-syntax/pull/29)).

#### Symbol Indexing Tests
- Added `tests/syntax_test_symbols.eml` validating `Headers`, `Message-ID`, `Part: <mime/type>`, `Attachment: <mime/type> (<name>)`, implicit `Part: text/plain` fallback, and negative exclusions ([#29](https://github.com/mariozaizar/email.sublime-syntax/pull/29)).
- Added `test_symbol_list_preferences_plist_valid` in `tests/test_plugin.py` validating all `Symbol List - *.tmPreferences` plist files and asserting removal of the legacy body symbol preference ([#29](https://github.com/mariozaizar/email.sublime-syntax/pull/29)).

### Changed

#### Semantic Scope Alignment for `Subject:` and `Message-ID:` (`email.sublime-syntax`)
- Updated `Subject:` values from `entity.name.class.eml` to `markup.heading.eml` to follow Sublime Text scope naming guidelines for document titles ([#29](https://github.com/mariozaizar/email.sublime-syntax/pull/29)).
- Scoped `Message-ID:` identifiers (`<id@domain>`) as `entity.name.label.eml` (within `meta.symbol.message-id.eml`) so each message's globally unique identifier follows Sublime Text scope guidelines for reference anchors/labels rather than being styled as a clickable email address ([#29](https://github.com/mariozaizar/email.sublime-syntax/pull/29)).

#### Focused `Header Section` Symbol Entry (`Preferences/Symbol List - Headers.tmPreferences`)
- Updated `Symbol List - Headers.tmPreferences` to show a single top-level `Header Section` anchor at line 1 instead of flooding `Goto Symbol` with every header key name, and disabled project-wide indexed symbol pollution (`showInIndexedSymbolList: 0`) ([#29](https://github.com/mariozaizar/email.sublime-syntax/pull/29)).

#### RFC 5322 Fixture Compliance (`tests/fixtures/*.eml`)
- Added unique `Message-ID:` headers across all remaining test fixtures and added an automated uniqueness check (`test_all_fixtures_have_unique_message_id`) in `tests/test_plugin.py` ([#29](https://github.com/mariozaizar/email.sublime-syntax/pull/29)).

#### Updated README Features Overview (`README.md`)
- Refreshed the `Features` section in `README.md` with plain, scannable highlights covering shipped v1 roadmap capabilities including header traces, international text, multipart/embedded formats, code folding, `Goto Symbol` navigation, hover previews, and built-in decode/export commands ([#29](https://github.com/mariozaizar/email.sublime-syntax/pull/29)).

#### Task Backlog & Roadmap Tracking (`TODO.md`, `ROADMAP.md`)
- Marked "Symbol Indexing Overhaul" as completed, aligned descriptions with the RFC-aligned structural outline (`Header Section`, `Message-ID`, `Multipart: ...`, `Part: ...`, `Attachment: ...`), and dropped "Package Settings (`Preferences/Email.sublime-settings`)" from the v1.0 scope ([#29](https://github.com/mariozaizar/email.sublime-syntax/pull/29)).

### Removed

#### Legacy Full-Body Symbol List (`Preferences/Symbol List - Body.tmPreferences`)
- Removed `Symbol List - Body.tmPreferences` to eliminate `"Body region"` pollution in `Goto Symbol` ([#29](https://github.com/mariozaizar/email.sublime-syntax/pull/29)).

## [0.10.0] - 2026-12-01

### Added

#### Sublime Text 4 Code Folding (`Preferences/Folding.tmPreferences`, `email.sublime-syntax`)
- Added native ST4 scope-based code folding rules (`foldScopes`) with `indentationFoldingEnabled` preserved for folded multi-line headers (`Received:`, `DKIM-Signature:`, etc.) and indented HTML/XML bodies ([#28](https://github.com/mariozaizar/email.sublime-syntax/pull/28)).
- **MIME Multipart Section Folding**: Scoped MIME boundary delimiters with `meta.boundary.eml` so each opening `--boundary` folds cleanly down to the next `--boundary` or closing `--boundary--` while keeping the delimiter line visible ([#28](https://github.com/mariozaizar/email.sublime-syntax/pull/28)).
- **Multi-Line Base64 Payload Folding**: Added `meta.fold.base64.begin.eml` and `meta.fold.base64.end.eml` in `body-content-base64` and `body-content-image` so large Base64 attachment blocks collapse from their first line down to the trailing blank line, next boundary, or EOF without breaking `meta.block.base64` hover extraction ([#28](https://github.com/mariozaizar/email.sublime-syntax/pull/28)).
- **Multi-Line Comment Folding**: Added folding support for multi-line parenthesized RFC 5322 header comments (`comment.block.eml`) ([#28](https://github.com/mariozaizar/email.sublime-syntax/pull/28)).

#### Code Folding Verification Tests & Fixture
- Added `tests/syntax_test_folding.eml` validating MIME boundary and Base64 payload fold marker scopes ([#28](https://github.com/mariozaizar/email.sublime-syntax/pull/28)).
- Added `tests/fixtures/code_folding.eml` with multi-line folded headers, nested TLS comments, MIME parts, indented HTML, and multi-line Base64 text/PNG attachments for manual verification in Sublime Text 4 ([#28](https://github.com/mariozaizar/email.sublime-syntax/pull/28)).
- Added `test_folding_preferences_plist_valid` in `tests/test_plugin.py` validating `Preferences/Folding.tmPreferences` XML/plist structure and fold scope definitions ([#28](https://github.com/mariozaizar/email.sublime-syntax/pull/28)).

### Changed

#### Task Backlog Tracking (`TODO.md`, `ROADMAP.md`)
- Marked "Code Folding (`Preferences/Folding.tmPreferences`)" and all sub-items as completed ([#28](https://github.com/mariozaizar/email.sublime-syntax/pull/28)).

## [0.9.0] - 2026-12-01

### Added

#### Structured `Received:` Header Scoping (`email.sublime-syntax`)
- Added dedicated RFC 5321 §4.4 / RFC 5322 §3.6.7 grammar contexts (`received-header-value`, `received-hop-host`, `received-with-protocol`, `received-hop-id`, `received-header-comment`, `received-tls-tokens`) for granular highlighting of MTA trace headers ([#27](https://github.com/mariozaizar/email.sublime-syntax/pull/27)).
- Scoped hop clause keywords (`from`, `by`, `via`, `with`, `id`, `for`, `tls`) with whitespace-bounded lookarounds so hyphenated/dotted hostnames containing those words (e.g., `mail-from-relay.example.com`) are never falsely split ([#27](https://github.com/mariozaizar/email.sublime-syntax/pull/27)).
- Added granular scoping for relay domains (`entity.name.domain.eml`), mail transmission protocols (`SMTP`, `ESMTP`, `ESMTPS`, `ESMTPSA`, `LMTP`, `UTF8SMTP`, etc. as `constant.language.protocol.eml`), queue/transaction IDs (`constant.other.id.eml`), and TLS version/cipher tokens (`constant.language.tls.eml`) ([#27](https://github.com/mariozaizar/email.sublime-syntax/pull/27)).
- Highlighted relay IPv4/IPv6 addresses and TLS key-value parameters (`version=TLS1_3`, `cipher=TLS_AES_256_GCM_SHA384`, `bits=256/256`, `helo=...`) inside parenthesized `Received:` comments while guarding against unclosed comments leaking past the header ([#27](https://github.com/mariozaizar/email.sublime-syntax/pull/27)).
- Preserved trailing `; <date-time>` timestamp highlighting (`constant.numeric.date-time.eml`) so Local/UTC hover tooltips work across every hop ([#27](https://github.com/mariozaizar/email.sublime-syntax/pull/27)).

#### RFC 5321 `[IPv6:...]` Address Literal Support (`email.sublime-syntax`)
- Extended `ip-addresses` to recognize bracketed `[IPv6:<address>]` literals (e.g., `[IPv6:2001:db8::1]`) commonly emitted by Gmail, Postfix, Exim, and Sendmail ([#27](https://github.com/mariozaizar/email.sublime-syntax/pull/27)).

#### Multi-Hop `Received:` Syntax Tests & Fixture
- Added `tests/syntax_test_received_header.eml` covering hop clauses, relay IPs inside comments, `[IPv6:...]` literals, TLS metadata, Exchange dotted IDs, folded multi-line headers, `Received-SPF:` isolation, negative keyword boundary checks, and unclosed comment recovery ([#27](https://github.com/mariozaizar/email.sublime-syntax/pull/27)).
- Added `tests/fixtures/received_headers.eml` for visual inspection and `bat` verification ([#27](https://github.com/mariozaizar/email.sublime-syntax/pull/27)).

### Changed

#### Task Backlog Tracking (`TODO.md`)
- Moved "Structured `Received:` Header Scoping" to Completed (completing all Milestone 1 grammar modernization tasks) and marked "Extended Syntax Tests" as completed ([#27](https://github.com/mariozaizar/email.sublime-syntax/pull/27)).

## [0.8.2] - 2026-12-01

### Fixed

#### Nested Multipart MIME Boundary Stack Unwinding (`email.sublime-syntax`)
- Separated top-level `body-block-multipart` from nested `body-block-multipart-nested` so closing delimiters (`--boundary--`) inside nested containers (`multipart/mixed` → `multipart/related` → `multipart/alternative`) cleanly pop one stack level instead of leaking duplicate `meta.block.body.eml` scopes across the remainder of the message ([#26](https://github.com/mariozaizar/email.sublime-syntax/pull/26)).
- Added a dedicated `body-epilogue` context for content following the top-level closing boundary so epilogue lines starting with `--` cannot falsely re-enter MIME header parsing ([#26](https://github.com/mariozaizar/email.sublime-syntax/pull/26)).
- Added `pop-before-boundary` guards to part-level header contexts (`expect-body-instructions*`) so empty or headerless MIME parts cleanly yield back to their enclosing multipart container ([#26](https://github.com/mariozaizar/email.sublime-syntax/pull/26)).

#### RFC 2046 Boundary Character & Escape Consistency (`email.sublime-syntax`, `email_plugin.py`)
- Expanded `boundary_name` to support full RFC 2046 §5.1.1 `bcharsnospace` characters (including `.`, `+`, `/`, `'`, `(`, `)`, `,`) with a linear-time disjoint pattern and optional trailing linear whitespace (`[ \t]*`), fixing boundary recognition for Outlook and JavaMail/SendGrid dotted delimiters (e.g., `----=_NextPart_000_0001_01D6A7B2.3C4D5E60`) ([#26](https://github.com/mariozaizar/email.sublime-syntax/pull/26)).
- Made `Content-Type: multipart/*` detection case-insensitive per RFC 2045 §5.1 (e.g., `Multipart/Related`) ([#26](https://github.com/mariozaizar/email.sublime-syntax/pull/26)).
- Unified all embedded payload `escape:` lookaheads (`html`, `html-quoted-printable`, `xml`, `rfc822`, `diff`) and `pop-before-boundary` behind a shared `boundary_lookahead` variable, eliminating false escapes on punctuation-only dividers like `----` ([#26](https://github.com/mariozaizar/email.sublime-syntax/pull/26)).
- Updated `get_mime_part_headers` and `is_boundary_line` in `email_plugin.py` to use message-declared boundaries and RFC 2046 fallback boundary matching across nested containers ([#26](https://github.com/mariozaizar/email.sublime-syntax/pull/26)).

### Added

#### Nested Multipart Syntax Tests & Fixture
- Added `tests/syntax_test_nested_multipart.eml` validating 3-level MIME nesting (`multipart/mixed` → `multipart/related` → `multipart/alternative`), scope stack unwinding after closing delimiters, Outlook/JavaMail dotted boundaries, folded `Content-Type` headers, case-insensitive `Multipart/*`, punctuation-only dividers inside HTML, empty parts, and top-level epilogues ([#26](https://github.com/mariozaizar/email.sublime-syntax/pull/26)).
- Added `tests/fixtures/nested_multipart.eml` and corresponding plugin unit tests in `tests/test_plugin.py` ([#26](https://github.com/mariozaizar/email.sublime-syntax/pull/26)).

### Changed

#### Task Backlog Tracking (`TODO.md`)
- Marked "Nested Multipart MIME Boundaries" as completed in the core grammar modernization checklist ([#26](https://github.com/mariozaizar/email.sublime-syntax/pull/26)).

## [0.8.1] - 2026-11-30

### Changed

#### Relocated Repository Social Banner
- Moved `.github/assets/social-preview.png` to standard `.github/social.png` and updated references in `README.md` ([#25](https://github.com/mariozaizar/email.sublime-syntax/pull/25)).

## [0.8.0] - 2026-11-29

### Added

#### MIME Payload Routing for Attached Emails (`message/rfc822`)
- Embedded `scope:text.eml` for attached/forwarded email parts (`Content-Type: message/rfc822`), rendering full recursive header and body syntax highlighting within the enclosing multipart message ([#24](https://github.com/mariozaizar/email.sublime-syntax/pull/24)).

#### MIME Payload Routing for Calendar Invites (`text/calendar`)
- Added dedicated syntax scoping for iCalendar meeting requests (`BEGIN:VCALENDAR`, `BEGIN:VEVENT`, properties, parameters, and key-values per RFC 5545) ([#24](https://github.com/mariozaizar/email.sublime-syntax/pull/24)).

#### MIME Payload Routing for Code Diffs and Patches (`text/x-diff`, `text/x-patch`)
- Embedded `scope:source.diff` for unified diffs and patches attached or sent inline in developer email threads ([#24](https://github.com/mariozaizar/email.sublime-syntax/pull/24)).

#### Generic Attachment Export to File (`EmailExportAttachmentCommand`)
- Generalized attachment export in `email_plugin.py` to support exporting both Base64 binary/text and text-based MIME attachments (`message/rfc822`, `text/calendar`, `text/x-diff`, `text/x-patch`, `text/plain`, etc.) directly to disk ([#24](https://github.com/mariozaizar/email.sublime-syntax/pull/24)).
- Implemented boundary-aware MIME part extraction that accurately isolates the payload without capturing container preamble or trailing boundary lines, including handling diff chunks containing lines starting with `---` ([#24](https://github.com/mariozaizar/email.sublime-syntax/pull/24)).
- Added fallback extension guessing for `.eml`, `.ics`, `.diff`, `.patch`, `.txt`, and `.html` when no explicit filename parameter is declared ([#24](https://github.com/mariozaizar/email.sublime-syntax/pull/24)).
- Maintained `EmailExportBase64Command` (`email_export_base64`) and `find_base64_and_filename` as backwards-compatible aliases ([#24](https://github.com/mariozaizar/email.sublime-syntax/pull/24)).

#### Common Text Attachments Test Fixture (`tests/fixtures/text_attachments.eml`)
- Added test fixture with multipart sections containing `message/rfc822`, `text/calendar`, and `text/x-diff` ([#24](https://github.com/mariozaizar/email.sublime-syntax/pull/24)).

#### Syntax Test Assertions (`tests/syntax_test_email.eml`)
- Added cursor scope assertions validating scoping of `message/rfc822`, `text/calendar`, and `text/x-diff` payload blocks and boundary termination ([#24](https://github.com/mariozaizar/email.sublime-syntax/pull/24)).

#### Unit Tests for Generic Attachment Export (`tests/test_plugin.py`)
- Added automated test cases verifying export of `.eml`, `.ics`, and `.patch` attachments, boundary isolation, direct text selection exports, and command aliasing ([#24](https://github.com/mariozaizar/email.sublime-syntax/pull/24)).

### Changed

#### Renamed Command Palette & Context Menu Actions
- Renamed `"Email: Export Base64 Attachment to File"` (`email_export_base64`) to `"Email: Export Attachment to File"` (`email_export_attachment`) in `Default.sublime-commands` and `Context.sublime-menu` ([#24](https://github.com/mariozaizar/email.sublime-syntax/pull/24)).

#### Task Backlog Tracking (`TODO.md`, `ROADMAP.md`)
- Marked MIME payload routing for `message/rfc822`, `text/calendar`, and diffs as completed ([#24](https://github.com/mariozaizar/email.sublime-syntax/pull/24)).
- Pruned rarely inline text formats (JSON, Markdown, CSV) from the roadmap in favor of common real-world email formats ([#24](https://github.com/mariozaizar/email.sublime-syntax/pull/24)).

## [0.7.1] - 2026-11-29

### Performance

#### Hover UI Thread Optimization (`email_plugin.py`)
- Replaced full-buffer `self.view.find_by_selector()` scans on hover with localized scope extraction via `self.view.extract_scope(point)`.
- Eliminates UI thread lag and frame drops when hovering over Base64 blocks or timestamps in large `.eml` files.

### Added

#### Dynamic Image MIME Detection for Hover Previews (`email_plugin.py`)
- Implemented `detect_image_mime(raw_bytes, headers)` to dynamically identify image types from magic bytes (`image/png`, `image/jpeg`, `image/gif`, `image/webp`, `image/bmp`, `image/x-icon`).
- Added fallback inspection of the enclosing MIME part's `Content-Type` header (e.g. `image/svg+xml`) before falling back to `image/jpeg`.
- Replaced hardcoded `image/jpeg` in `hover_base64` so inline hover previews render correctly across all supported image formats.

#### Unit Tests for Image MIME Detection (`tests/test_plugin.py`)
- Added test cases in `TestEmailPlugin.test_detect_image_mime` verifying PNG, JPEG, GIF87a/GIF89a, WebP, BMP, ICO, header fallback, and default fallback.

#### Multi-Format Image Attachments Test Fixture (`tests/fixtures/image_formats.eml`)
- Added test fixture with valid Base64 payloads across PNG, JPEG, GIF, WebP, and BMP for manual hover verification and automated parsing tests.

### Changed

#### Task Backlog Tracking (`TODO.md`, `ROADMAP.md`)
- Marked "Hover UI Thread Optimization" and "Dynamic Image MIME Detection" as completed.
- Removed "Base64 Image Export" and "Decode Base64 in New View" popup action link goals in favor of direct in-place decoding and command palette export.

## [0.7.0] - 2026-11-29

### Added

#### Base64 In-Place Decoder Command (`email_plugin.py`)
- Implemented `EmailDecodeBase64Command` (`email_decode_base64`) to decode single-line or multi-line Base64 payload blocks directly in-place across active selections or the block under cursor ([#22](https://github.com/mariozaizar/email.sublime-syntax/pull/22)).
- Automatically detects contiguous `meta.block.base64` lines around cursor when selection is empty ([#22](https://github.com/mariozaizar/email.sublime-syntax/pull/22)).
- Includes safe decoding fallbacks (UTF-8, Latin-1, replacement chars) and binary guardrails to prevent buffer corruption from null bytes ([#22](https://github.com/mariozaizar/email.sublime-syntax/pull/22)).
- Added Command Palette action in `Default.sublime-commands` (`Email: Decode Base64`) and context menu entry in `Context.sublime-menu` ([#22](https://github.com/mariozaizar/email.sublime-syntax/pull/22)).

#### Base64 Attachment Export Command (`email_plugin.py`)
- Implemented `EmailExportBase64Command` (`email_export_base64`) to export binary Base64 payloads (images, PDFs, documents) or text directly to disk ([#22](https://github.com/mariozaizar/email.sublime-syntax/pull/22)).
- Automatically parses and decodes suggested filenames from `Content-Disposition` or `Content-Type` parameters, and derives appropriate file extensions from the `Content-Type` MIME type via `mimetypes` ([#22](https://github.com/mariozaizar/email.sublime-syntax/pull/22)).
- Limits file export availability to MIME parts with `Content-Disposition: attachment` via dynamic `is_enabled` and `is_visible` guards ([#22](https://github.com/mariozaizar/email.sublime-syntax/pull/22)).
- Added Command Palette action in `Default.sublime-commands` (`Email: Export Base64 Attachment to File`) and context menu entry in `Context.sublime-menu` ([#22](https://github.com/mariozaizar/email.sublime-syntax/pull/22)).

#### Base64 Test Fixtures (`tests/fixtures/base64_decode.eml`)
- Added sample fixture demonstrating single-line, multi-line, and binary attachment Base64 blocks for manual in-editor verification ([#22](https://github.com/mariozaizar/email.sublime-syntax/pull/22)).

#### Automated Base64 Plugin Unit Tests (`tests/test_plugin.py`)
- Added test cases covering single-line, multi-line, unpadded strings, non-base64 passthrough, binary null-byte protection, raw byte decoding, and filename extraction ([#22](https://github.com/mariozaizar/email.sublime-syntax/pull/22)).

### Changed

#### Task Backlog & Roadmap Modernization (`ROADMAP.md`, `TODO.md`)
- Updated Base64 decoding goal to in-place decoding (`Email: Decode Base64`) matching the behavior of `Email: Decode Encoded Words` ([#22](https://github.com/mariozaizar/email.sublime-syntax/pull/22)).
- Dropped redundant `Email: Copy Decoded Subject` goal ([#22](https://github.com/mariozaizar/email.sublime-syntax/pull/22)).

## [0.6.1] - 2026-11-29

### Added

#### International Charsets Test Fixture (`tests/fixtures/encoded_words_charsets.eml`)
- Added sample fixture demonstrating encoded-words across Asian charsets (Chinese GB2312, Japanese Shift_JIS), Cyrillic (KOI8-R), Western European (Windows-1252), ASCII (US-ASCII), and RFC 2231 language-tagged charsets ([#21](https://github.com/mariozaizar/email.sublime-syntax/pull/21)).

#### Plugin Unit Tests for International Charsets (`tests/test_plugin.py`)
- Added test cases verifying in-place decoding of GB2312, Shift_JIS, KOI8-R, Windows-1252, and US-ASCII encoded words ([#21](https://github.com/mariozaizar/email.sublime-syntax/pull/21)).

### Fixed

#### RFC 2047 Charset Recognition (`email.sublime-syntax`)
- Expanded the encoded-words charset regex pattern using `{{charset}}` to support all IANA/RFC registered token charsets (`[a-z0-9_.-]+(?:\*[a-z0-9_.-]+)?`), case-insensitively ([#21](https://github.com/mariozaizar/email.sublime-syntax/pull/21)).
- Resolves missed highlighting on East Asian charsets (`gb2312`, `gbk`, `gb18030`, `euc-jp`, `shift_jis`, `iso-2022-jp`, `big5`), Cyrillic (`koi8-r`, `koi8-u`), Western European (`windows-1250` through `windows-1258`), `us-ascii`, and uppercase variants (e.g. `UTF-8`) ([#21](https://github.com/mariozaizar/email.sublime-syntax/pull/21)).

#### Syntax Test Assertions (`tests/syntax_test_email.eml`)
- Added test assertions for uppercase `UTF-8`, `Shift_JIS`, `gb2312`, and RFC 2231 language-tagged charsets (`utf-8*en`) ([#21](https://github.com/mariozaizar/email.sublime-syntax/pull/21)).

### Changed

#### Task Backlog Tracking (`TODO.md`)
- Marked the RFC 2047 Charset Expansion task as completed in the core grammar modernization checklist ([#21](https://github.com/mariozaizar/email.sublime-syntax/pull/21)).

## [0.6.0] - 2026-11-29

### Added

#### RFC 2047 Encoded-Words Decoder Command (`email_plugin.py`)
- Implemented `EmailDecodeEncodedWordsCommand` (`email_decode_encoded_words`) to decode RFC 2047 Quoted-Printable and Base64 encoded-words across charsets (UTF-8, ISO-8859-*, Windows-125*, etc.) in selections or under cursor ([#20](https://github.com/mariozaizar/email.sublime-syntax/pull/20)).
- Added Command Palette action in `Default.sublime-commands` (`Email: Decode Encoded Words (RFC 2047)`) and context menu entry in `Context.sublime-menu` ([#20](https://github.com/mariozaizar/email.sublime-syntax/pull/20)).

#### Automated Plugin Unit Testing (`tests/test_plugin.py`)
- Added unit test suite for plugin decoding logic verifying Quoted-Printable, Base64, adjacent words, and folded continuation lines in CI ([#20](https://github.com/mariozaizar/email.sublime-syntax/pull/20)).

#### Subject Encoded-Words Test Fixtures
- Added `tests/fixtures/encoded_words_subject.eml` demonstrating internationalized Quoted-Printable and Base64 encoded-words in the `Subject:` header ([#20](https://github.com/mariozaizar/email.sublime-syntax/pull/20)).
- Added `tests/fixtures/encoded_words_subject_folded.eml` demonstrating multi-line folded `Subject:` headers with encoded words and comments ([#20](https://github.com/mariozaizar/email.sublime-syntax/pull/20)).

### Fixed

#### `Subject:` Encoded-Word Scoping (`email.sublime-syntax`)
- Integrated `encoded-words`, `header-comment`, and `common` within the `Subject:` header context so internationalized encoded-words (`=?UTF-8?B?...?=`, `=?utf-8?q?...?=`) and comments are properly scoped instead of masked by `entity.name.class.eml` ([#20](https://github.com/mariozaizar/email.sublime-syntax/pull/20)).

#### Syntax Test Suite (`tests/syntax_test_email.eml`)
- Added test assertions for internationalized Quoted-Printable, Base64, and folded multi-line encoded-words appearing within `Subject:` headers ([#20](https://github.com/mariozaizar/email.sublime-syntax/pull/20)).

### Changed

#### Task Backlog Tracking (`TODO.md`)
- Marked the `Subject:` encoded-word scoping and encoded-words decoder tasks as completed in the task checklists ([#20](https://github.com/mariozaizar/email.sublime-syntax/pull/20)).

## [0.5.0] - 2026-11-29

### Changed

#### Sublime Text 4 `version: 2` Migration (`email.sublime-syntax`)
- Upgraded `email.sublime-syntax` to `version: 2` to leverage Sublime Text 4's modern DFA execution engine and refined scope inheritance ([#19](https://github.com/mariozaizar/email.sublime-syntax/pull/19)).

#### Task Backlog Tracking (`TODO.md`)
- Marked the ST4 `version: 2` migration task as completed in the core grammar modernization checklist ([#19](https://github.com/mariozaizar/email.sublime-syntax/pull/19)).

### Fixed

#### Timestamp State Transition Scoping
- Added explicit `scope: constant.numeric.date-time.eml` to intermediate timestamp match rules (`day`, `month`, `year`, `time-of-day`) to conform with Sublime Text 4 `version: 2` strict transition scope boundary rules ([#19](https://github.com/mariozaizar/email.sublime-syntax/pull/19)).

### Removed

#### Sublime Text 3 Compatibility & CI Matrix
- Removed legacy Sublime Text 3 (Build 3211) from the automated test matrix (`.github/workflows/syntax-tests.yml`), establishing Sublime Text 4 (Build 4077+) as the minimum supported editor baseline ([#19](https://github.com/mariozaizar/email.sublime-syntax/pull/19)).

## [0.4.1] - 2026-11-29

### Added

#### Roadmap to 1.0.0 (`ROADMAP.md`)
- Authored a comprehensive roadmap document articulating strategic milestones and architectural goals for releasing `v1.0.0` ([#18](https://github.com/mariozaizar/email.sublime-syntax/pull/18)).
- Documented five core milestones: Grammar Hardening & ST4 Engine Modernization, Editor Ergonomics, Plugin Performance, Testing & Tooling, and Package Control Submission ([#18](https://github.com/mariozaizar/email.sublime-syntax/pull/18)).

### Changed

#### Task Backlog Expansion (`TODO.md`)
- Expanded backlog with concrete, actionable task checklists grouped across syntax improvements, editor ergonomics (folding, symbol indexing, settings, commands), plugin optimizations, and ecosystem verification ([#18](https://github.com/mariozaizar/email.sublime-syntax/pull/18)).

#### Documentation Links (`README.md`)
- Added direct links to `ROADMAP.md` and `TODO.md` in the Links section ([#18](https://github.com/mariozaizar/email.sublime-syntax/pull/18)).

## [0.4.0] - 2026-11-29

### Added

#### Non-Multipart Syntax Test Fixtures
- Added `tests/syntax_test_non_multipart_html.eml` verifying HTML syntax embedding for non-multipart emails starting without root `<html>` tags ([#17](https://github.com/mariozaizar/email.sublime-syntax/pull/17)).
- Added `tests/syntax_test_non_multipart_image.eml` verifying `meta.block.base64.image.eml` scoping for standalone Base64 images to support plugin hover previews ([#17](https://github.com/mariozaizar/email.sublime-syntax/pull/17)).
- Added `tests/syntax_test_non_multipart_qp.eml` verifying Quoted-Printable byte escape and continuation scoping in standalone plain text messages ([#17](https://github.com/mariozaizar/email.sublime-syntax/pull/17)).
- Added `tests/syntax_test_non_multipart_plain.eml` asserting that plain text emails containing HTML code snippets do not trigger false-positive HTML scoping ([#17](https://github.com/mariozaizar/email.sublime-syntax/pull/17)).

### Fixed

#### Multipart Scanning State Transitions & Non-Multipart Header Support
- Refactored header scanning state machine to inspect top-level `Content-Type` and `Content-Transfer-Encoding` rather than assuming all messages are `multipart/*` by default ([#17](https://github.com/mariozaizar/email.sublime-syntax/pull/17)).
- Supported arbitrary header declaration orders (e.g. `Content-Type` before or after `Content-Transfer-Encoding`) and multi-line folded headers ([#17](https://github.com/mariozaizar/email.sublime-syntax/pull/17)).
- Removed fragile fallback lookahead embeddings (`^(?=(?:<html|<!DOCTYPE html)\b)` and `^(?=<\?xml\b)`) from `body-content-default`, preventing false-positive HTML embedding inside plain text emails with code blocks ([#17](https://github.com/mariozaizar/email.sublime-syntax/pull/17)).
- Scoped `quoted-printable` and `base64` transfer encodings with `constant.language.eml` ([#17](https://github.com/mariozaizar/email.sublime-syntax/pull/17)).
- Unified header scoping under `meta.block.header.eml` across top-level and part-level header blocks ([#17](https://github.com/mariozaizar/email.sublime-syntax/pull/17)).

### Changed

#### Backlog Tracking
- Updated `TODO.md` marking the multipart scanning state transitions refactoring as completed ([#17](https://github.com/mariozaizar/email.sublime-syntax/pull/17)).

#### AI Agent Guidelines (`AGENTS.md`, `.github/copilot-instructions.md`)
- Enforced strict rules prohibiting AI agents from pushing directly to the default branch or self-merging Pull Requests ([#17](https://github.com/mariozaizar/email.sublime-syntax/pull/17)).

#### Repository Structure & Test Fixtures Consolidation
- Consolidated all demo and verification `.eml` files (`email.eml`, `addresses.eml`, `non_multipart_html.eml`, `non_multipart_image.eml`, `non_multipart_plain.eml`) into `tests/fixtures/` ([#17](https://github.com/mariozaizar/email.sublime-syntax/pull/17)).
- Cleaned up demo images, migrated repository social banner to `.github/assets/social-preview.png`, and removed the legacy `demo/` folder ([#17](https://github.com/mariozaizar/email.sublime-syntax/pull/17)).

## [0.3.5] - 2026-11-29

### Fixed

#### Timestamp False Positive Highlighting
- Refactored RFC 5322 timestamp lookahead to require a month name directly following day-of-month (`\b(?=(?:0?[1-9]|[12]\d|3[01])\s{{month3}}\b)`), eliminating false positive date scoping and invalid date hover popups on plain numbers 1–31 appearing at line endings ([#15](https://github.com/mariozaizar/email.sublime-syntax/pull/15)).

#### RFC 2047 Encoded-Words Boundary Enforcement
- Enforced single-line scoping on Quoted-Printable and Base64 encoded-words per RFC 2047 Section 5 by popping at line endings (`$`), preventing unclosed encoded-word syntax states from leaking across subsequent lines ([#15](https://github.com/mariozaizar/email.sublime-syntax/pull/15)).

### Added

#### Syntax Test Assertions
- Added test coverage in `tests/syntax_test_email.eml` verifying date without weekday, non-date trailing integers, and encoded-word boundaries ([#15](https://github.com/mariozaizar/email.sublime-syntax/pull/15)).

### Changed

#### Social Preview Banner (`demo/social.png`)
- Replaced legacy banner with a refreshed, modern dark-mode social card (1280x640 px) featuring subtle grid textures, atmospheric ambient glow, and updated syntax preview ([#15](https://github.com/mariozaizar/email.sublime-syntax/pull/15)).

#### Backlog Tracking
- Updated `TODO.md` resolving timestamp lookahead constraints and RFC 2047 trailing newline specifications ([#15](https://github.com/mariozaizar/email.sublime-syntax/pull/15)).

## [0.3.4] - 2026-11-29

### Added

#### IP Address Test Fixture (`tests/addresses.eml`)
- Added a dedicated test fixture showcasing IPv4 and IPv6 highlighting across headers (`X-Originating-IP`, `X-Forwarded-For`, `X-Sender-IPv6`, `Received`, `Received-SPF`) and body content ([#14](https://github.com/mariozaizar/email.sublime-syntax/pull/14)).

### Changed

#### Demo Screenshots
- Refreshed visual demo previews in `demo/sublime.png` and `demo/bat.png` ([#14](https://github.com/mariozaizar/email.sublime-syntax/pull/14)).

#### AI Agent Guidelines (`AGENTS.md`, `.github/copilot-instructions.md`)
- Updated AI coding agent instructions to perform end-to-end release preparation for all PRs, proposing appropriate SemVer version bumps and staging changelog entries directly ([#14](https://github.com/mariozaizar/email.sublime-syntax/pull/14)).

## [0.3.3] - 2026-11-29

### Added

#### Security Policy (`SECURITY.md`)
- Defined supported versions matrix (`0.3.x` on Sublime Text 4) and established confidential vulnerability disclosure procedures via GitHub Private Vulnerability Reporting or direct maintainer contact ([#13](https://github.com/mariozaizar/email.sublime-syntax/pull/13)).

#### Code of Conduct (`CODE_OF_CONDUCT.md`)
- Adopted the Contributor Covenant v1.4 code of conduct, aligning with the `language-eml` package family ([#13](https://github.com/mariozaizar/email.sublime-syntax/pull/13)).

#### AI Agent Guidelines (`AGENTS.md`)
- Implemented an open-standard operational guide for AI coding assistants and autonomous agents detailing scope conventions, regex ReDoS guardrails, testing workflows, and PR boundaries ([#13](https://github.com/mariozaizar/email.sublime-syntax/pull/13)).

#### GitHub Copilot Instructions (`.github/copilot-instructions.md`)
- Added native repository custom instructions for GitHub Copilot Workspace and IDE extensions ([#13](https://github.com/mariozaizar/email.sublime-syntax/pull/13)).

#### Formatting & Cross-Platform Normalization
- Added `.editorconfig` enforcing standard indentation (2 spaces for YAML/syntax definitions, 4 spaces for Python), UTF-8 encoding, and LF line endings ([#13](https://github.com/mariozaizar/email.sublime-syntax/pull/13)).
- Added `.gitattributes` to automatically normalize line endings (`* text=auto eol=lf`) and mark binary image assets ([#13](https://github.com/mariozaizar/email.sublime-syntax/pull/13)).

### Changed

#### Documentation
- Updated `CONTRIBUTING.md` and `README.md` to reference the newly established Code of Conduct and Security Policy ([#13](https://github.com/mariozaizar/email.sublime-syntax/pull/13)).

## [0.3.2] - 2026-11-29

### Fixed

#### Header Scopes Alignment
- Aligned special headers (`From`, `To`, `Cc`, `Bcc`, `Date`, and `Subject`) from `entity.name.label.eml` to `keyword.other.eml` ([#12](https://github.com/mariozaizar/email.sublime-syntax/pull/12)).
- Harmonized security headers (`ARC-Seal`, `Authentication-Results`, `DKIM-Signature`, `DomainKey-Signature`, `Received-SPF`, etc.) from `support.function.eml` to `keyword.other.eml` ([#12](https://github.com/mariozaizar/email.sublime-syntax/pull/12)).
- Removed nested `(x-)` capture group and `variable.annotation.eml` scope on `X-` header prefixes (`X-Mailer`, `X-DKIM-Signature`), ensuring entire header names render in a single, unbroken uniform color across themes ([#12](https://github.com/mariozaizar/email.sublime-syntax/pull/12)).

### Added

#### Syntax Test Suite Expansion
- Added comprehensive test coverage in `tests/syntax_test_email.eml` verifying all special, security, and generic header variants ([#12](https://github.com/mariozaizar/email.sublime-syntax/pull/12)).

#### Backlog Tracking
- Added root `TODO.md` checklist consolidating planned plugin features, syntax parser enhancements, and RFC questions ([#12](https://github.com/mariozaizar/email.sublime-syntax/pull/12)).

### Removed

#### Inline TODO Comments
- Cleaned up inline `# TODO:` comments from `email_plugin.py` now tracked centrally in `TODO.md` ([#12](https://github.com/mariozaizar/email.sublime-syntax/pull/12)).

## [0.3.1] - 2026-11-29

### Changed

#### CI Dependency Updates
- Bumped `actions/checkout` from `v2`/`v4` to `v7` across all GitHub Actions workflows ([#9](https://github.com/mariozaizar/email.sublime-syntax/pull/9)).
- Bumped `github/codeql-action` from `v1`/`v3` to `v4` in CodeQL and OSSAR workflows ([#8](https://github.com/mariozaizar/email.sublime-syntax/pull/8)).

#### Workflow & Release Automation
- Scoped OSSAR analysis workflow to `master` and added explicit `security-events: write` permissions, resolving 403 API authorization failures on pull requests.
- Enhanced the release workflow (`.github/workflows/release.yml`) to automatically tag and publish GitHub Releases upon merging new version releases into `master`.

## [0.3.0] - 2026-11-29

### Added

#### Sublime Text 4 Syntax Extension (`HTML (Quoted Printable).sublime-syntax`)
- Implemented custom Quoted-Printable HTML grammar using Sublime Text 4's `extends: Packages/HTML/HTML.sublime-syntax` and `version: 2`.
- Permanently resolves the `Apparent recursion within a with_prototype action: 25000 context sanity limit hit` crash when parsing Quoted-Printable HTML emails in modern Sublime Text 4 builds (contributed by [@michaelblyons](https://github.com/michaelblyons) in [#6](https://github.com/mariozaizar/email.sublime-syntax/pull/6)).

#### External PR Contribution Strategy
- Documented the pull request review and release workflow for external contributors in `CONTRIBUTING.md` and `RELEASE.md`.

### Changed

#### HTML Routing
- Updated `email.sublime-syntax` to embed `scope:text.html.basic.quoted-printable` instead of using `with_prototype` on `scope:text.html.basic`.

#### CI Syntax Testing
- Updated automated syntax testing workflow (`.github/workflows/syntax-tests.yml`) to run as a multi-version matrix across both Sublime Text 4 and Sublime Text 3 environments.

#### Documentation
- Refreshed demo screenshots in `demo/` and updated demo references to Sublime Text (Build 4215) and bat (v0.27.0) in `README.md`.

### Breaking Changes

#### Sublime Text 3 Compatibility
- The syntax now requires Sublime Text 4 to support `extends:` and `version: 2`. Users on Sublime Text 3 should remain on the [`v0.2.0`](https://github.com/mariozaizar/email.sublime-syntax/releases/tag/v0.2.0) release.

## [0.2.0] - 2026-11-28

### Added

#### Native Comment Toggling
- Added `Preferences/Comments.tmPreferences` enabling standard line and block comment shortcuts (<kbd>Cmd</kbd>+<kbd>/</kbd> / <kbd>Ctrl</kbd>+<kbd>/</kbd>) using email quoting (`> `) and RFC 5322 parentheses (`(` `)`).

#### Automated Syntax Testing
- Added official Sublime Text syntax test suite (`tests/syntax_test_email.eml`) and automated CI test workflow (`.github/workflows/syntax-tests.yml`).

#### Upgrade Messaging
- Added `messages.json` and `messages/0.2.0.txt` to display in-editor release notes and upcoming compatibility notices via Package Control.

#### Automated Release Workflow
- Added GitHub Actions workflow (`.github/workflows/release.yml`) supporting both automated SemVer tagging via `workflow_dispatch` and tag-triggered releases.

#### Release Documentation
- Added `RELEASE.md` detailing the release lifecycle, Package Control distribution, and `bat` integration.

#### Repository Hygiene
- Added `.gitignore` covering Sublime Text workspace files, Python bytecode (`__pycache__/`, `*.pyc`), macOS metadata (`.DS_Store`), and `bat` cache.

#### Dependabot Configuration
- Added `.github/dependabot.yml` to automatically track and update GitHub Actions dependencies on a monthly schedule.

#### Changelog
- Added `CHANGELOG.md` adhering to the Keep a Changelog standard.

### Changed

#### Package Structure & Conventions
- Renamed `support.py` to `email_plugin.py` to resolve import ambiguity and avoid shadowing Python's standard library `email` module.
- Moved symbol preference files from `support/` to `Preferences/` and normalized filenames (`Symbol List - Headers.tmPreferences`, `Symbol List - Body.tmPreferences`) matching core Sublime Text conventions.
- Relocated developer linking scripts into a dedicated `scripts/` directory (`scripts/link_sublime.sh`, `scripts/link_bat.sh`) with dynamic repository root resolution.

#### Helper Scripts
- Updated `scripts/link_sublime.sh` to auto-detect the operating system (macOS, Linux, Windows) and support both Sublime Text 4 and Sublime Text 3 `Packages` directories.
- Ensured idempotent symlinking across both helper scripts.

#### Plugin Improvements
- Added viewport boundaries (`max_width=800`, `max_height=600`) to hover popups in `email_plugin.py` to prevent display overflow on large text or images.

#### Documentation & Templates
- Expanded `README.md` with a detailed features overview, multi-platform installation instructions, supported extensions, and updated links.
- Expanded `CONTRIBUTING.md` with local dev workflows, live scope inspection shortcuts, release process links, and testing guidelines.
- Refactored `.github/ISSUE_TEMPLATE/bug_report.md` with editor-relevant fields and removed the redundant `pull-request.md` from issue templates.
- Fixed typos in `PULL_REQUEST_TEMPLATE.md` and helper scripts.

### Deprecated

#### Sublime Text 3 & bat Compatibility Notice
- Future releases will migrate to native Sublime Text 4 syntax features (`version: 2` and `extends: Packages/HTML/HTML.sublime-syntax`) to fix the 25,000 context sanity limit recursion bug. This will deprecate Sublime Text 3 and break `bat` (`syntect`) compatibility in subsequent releases.

## [0.1.0]

### Added

#### Email Syntax Definition (`email.sublime-syntax`)
- RFC 5322 header parsing including standard headers (`From`, `To`, `Cc`, `Bcc`, `Date`, `Subject`), generic headers, and security headers (`DKIM-Signature`, `Authentication-Results`, `Received-SPF`, `ARC-Seal`).
- Support for RFC 2047 encoded-words in headers and body.
- RFC 5322 timestamp parsing with timezone support and date line wrapping.
- IP address (IPv4 and IPv6), URI, and email address highlighting.
- MIME multipart boundary parsing and content-type routing.
- Quoted-Printable encoding support with soft line breaks (`=\n`) and byte escapes (`=[0-9a-fA-F]{2}`).
- Embedded HTML (`text/html`) and XML (`text/xml`) body highlighting with Quoted-Printable handling.
- Base64 encoded body block scoping.

#### Sublime Text Plugin
- Hover tooltip for Base64 blocks: previews the first 50 decoded lines of text or displays inline image previews for embedded images.
- Hover tooltip for timestamps: parses dates and displays conversions for local time and UTC.

#### Preferences & Editor Integration
- `tmPreferences` metadata for symbol indexing (headers and body region).

#### Repository Setup
- CI workflows for CodeQL and OSSAR security analysis.
- Issue templates, pull request template, and CODEOWNERS.

[Unreleased]: https://github.com/mariozaizar/email.sublime-syntax/compare/v1.6.1...HEAD
[1.6.1]: https://github.com/mariozaizar/email.sublime-syntax/compare/v1.6.0...v1.6.1
[1.6.0]: https://github.com/mariozaizar/email.sublime-syntax/compare/v1.5.0...v1.6.0
[1.5.0]: https://github.com/mariozaizar/email.sublime-syntax/compare/v1.4.0...v1.5.0
[1.4.0]: https://github.com/mariozaizar/email.sublime-syntax/compare/v1.3.0...v1.4.0
[1.3.0]: https://github.com/mariozaizar/email.sublime-syntax/compare/v1.2.1...v1.3.0
[1.2.1]: https://github.com/mariozaizar/email.sublime-syntax/compare/v1.2.0...v1.2.1
[1.2.0]: https://github.com/mariozaizar/email.sublime-syntax/compare/v1.1.1...v1.2.0
[1.1.1]: https://github.com/mariozaizar/email.sublime-syntax/compare/v1.1.0...v1.1.1
[1.1.0]: https://github.com/mariozaizar/email.sublime-syntax/compare/v1.0.5...v1.1.0
[1.0.5]: https://github.com/mariozaizar/email.sublime-syntax/compare/v1.0.4...v1.0.5
[1.0.4]: https://github.com/mariozaizar/email.sublime-syntax/compare/v1.0.3...v1.0.4
[1.0.3]: https://github.com/mariozaizar/email.sublime-syntax/compare/v1.0.2...v1.0.3
[1.0.2]: https://github.com/mariozaizar/email.sublime-syntax/compare/v1.0.1...v1.0.2
[1.0.1]: https://github.com/mariozaizar/email.sublime-syntax/compare/v1.0.0...v1.0.1
[1.0.0]: https://github.com/mariozaizar/email.sublime-syntax/compare/v0.11.1...v1.0.0
[0.11.1]: https://github.com/mariozaizar/email.sublime-syntax/compare/v0.11.0...v0.11.1
[0.11.0]: https://github.com/mariozaizar/email.sublime-syntax/compare/v0.10.0...v0.11.0
[0.10.0]: https://github.com/mariozaizar/email.sublime-syntax/compare/v0.9.0...v0.10.0
[0.9.0]: https://github.com/mariozaizar/email.sublime-syntax/compare/v0.8.2...v0.9.0
[0.8.2]: https://github.com/mariozaizar/email.sublime-syntax/compare/v0.8.1...v0.8.2
[0.8.1]: https://github.com/mariozaizar/email.sublime-syntax/compare/v0.8.0...v0.8.1
[0.8.0]: https://github.com/mariozaizar/email.sublime-syntax/compare/v0.7.1...v0.8.0
[0.7.1]: https://github.com/mariozaizar/email.sublime-syntax/compare/v0.7.0...v0.7.1
[0.7.0]: https://github.com/mariozaizar/email.sublime-syntax/compare/v0.6.1...v0.7.0
[0.6.1]: https://github.com/mariozaizar/email.sublime-syntax/compare/v0.6.0...v0.6.1
[0.6.0]: https://github.com/mariozaizar/email.sublime-syntax/compare/v0.5.0...v0.6.0
[0.5.0]: https://github.com/mariozaizar/email.sublime-syntax/compare/v0.4.1...v0.5.0
[0.4.1]: https://github.com/mariozaizar/email.sublime-syntax/compare/v0.4.0...v0.4.1
[0.4.0]: https://github.com/mariozaizar/email.sublime-syntax/compare/v0.3.5...v0.4.0
[0.3.5]: https://github.com/mariozaizar/email.sublime-syntax/compare/v0.3.4...v0.3.5
[0.3.4]: https://github.com/mariozaizar/email.sublime-syntax/compare/v0.3.3...v0.3.4
[0.3.3]: https://github.com/mariozaizar/email.sublime-syntax/compare/v0.3.2...v0.3.3
[0.3.2]: https://github.com/mariozaizar/email.sublime-syntax/compare/v0.3.1...v0.3.2
[0.3.1]: https://github.com/mariozaizar/email.sublime-syntax/compare/v0.3.0...v0.3.1
[0.3.0]: https://github.com/mariozaizar/email.sublime-syntax/compare/v0.2.0...v0.3.0
[0.2.0]: https://github.com/mariozaizar/email.sublime-syntax/compare/v0.1.0...v0.2.0
[0.1.0]: https://github.com/mariozaizar/email.sublime-syntax/releases/tag/v0.1.0
