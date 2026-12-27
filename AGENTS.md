# AGENTS.md

This document provides operational context, technical constraints, testing protocols, and contribution rules for AI coding agents (such as GitHub Copilot, Claude Code, Cursor, Windsurf, Aider, Codex, and Antigravity) working in this repository.

## 1. Project Overview

`email.sublime-syntax` is a Sublime Text package and syntax highlighting grammar for emails. It is also compatible with `bat` via `syntect`.

### Key Components

- **`email.sublime-syntax`**: The primary syntax definition. Implements RFC 5322 headers, MIME multipart boundaries, encoded-words (RFC 2047), timestamps, IPv4/IPv6 addresses, URIs, and embedded syntax routing (XML, HTML).
- **`email_qp.sublime-syntax`**: A hidden Sublime Text 4 companion syntax extension (`scope: text.html.basic.quoted-printable`) using `version: 2` and `extends: Packages/HTML/HTML.sublime-syntax` to safely parse Quoted-Printable HTML without hitting Sublime Text's 25,000 recursion context sanity limit.
- **`email_plugin.py`**: A Sublime Text Python plugin (`sublime_plugin.ViewEventListener`) that provides hover tooltips:
  - Previews decoded text (first 50 lines) or displays inline images for Base64 blocks.
  - Parses and converts email date headers (`Date:`) to both local time and UTC.
- **`tests/syntax_test_email.eml`**: The official Sublime Text test suite with cursor scope assertions.
- **`tests/fixtures/emails/`**: Centralized raw email fixture corpus synced from the `emails/` directory of [`mariozaizar/emails`](https://github.com/mariozaizar/emails) release archives (updated via `.github/workflows/sync-fixtures.yml` or `./scripts/sync_fixtures.sh`) for plugin tests, `bat` validation, visual verification, and tooltip testing.
- **`docs/`**: Zero-dependency GitHub Pages promotional landing page (`https://mariozaizar.github.io/email.sublime-syntax/`, excluded from Package Control archives via `.gitattributes`).

## 2. Technical Guidelines & Constraints for Agents

### Scope Naming
- Always strictly follow the official [Sublime Text Scope Naming Guidelines](https://www.sublimetext.com/docs/scope_naming.html).
- Do not invent non-standard root scopes. All scopes should attach to standard selectors (e.g., `keyword.other.eml`, `constant.numeric.ip-address.*`, `comment.block.eml`, `markup.underline.link.*`).
- Color schemes depend on standard hierarchical scope prefixes for proper theme rendering across dark and light modes.

### Regular Expressions & ReDoS Guardrails
- Avoid unbounded quantifier nesting (`(?:a+)+`) or ambiguous overlapping regex branches that can cause catastrophic backtracking.
- Keep capture groups explicit, and prefer non-capturing groups `(?:...)` unless captures are mapped to scope keys.
- Preserve Sublime Text syntax version compatibility:
  - Main syntax uses standard Sublime Text syntax conventions.
  - `email_qp.sublime-syntax` requires Sublime Text 4 (`version: 2`).

### Whitespace & Formatting
- **YAML / `.sublime-syntax`**: Strictly 2-space indentation, no tabs.
- **Python (`email_plugin.py`)**: Strictly 4-space indentation, PEP 8 compliant.
- **Markdown**: Do not add horizontal rules (`---`) between sections, since GitHub renders headings with a bottom line automatically.
- **Line Endings**: Unix `LF` only (enforced by `.editorconfig` and `.gitattributes`).

## 3. Verification & Testing Commands

When modifying syntax or Python code, run the following verification steps:

### 1. Python Plugin Compilation
Validate syntax and bytecode compilation of the plugin:
```bash
python3 -m py_compile email_plugin.py
```

### 2. Syntax Test Suite
The automated test suite runs in Sublime Text or via GitHub Actions using `SublimeText/syntax-test-action@v2`:
- Test file: `tests/syntax_test_email.eml`
- When adding or changing header or token scoping, update or add corresponding test assertions in `tests/syntax_test_email.eml`.
- Format:
  ```eml
  Header-Name: Value
  # <- meta.mapping.key.header.eml keyword.other.eml
  #^^^^^^^^^^ meta.mapping.key.header.eml keyword.other.eml
  ```

### 3. Bat Integration (macOS / Linux)
To test syntax compilation in `syntect` and preview with `bat`:
```bash
./scripts/link_bat.sh
bat tests/fixtures/emails/basic/basic_mime.eml
```

## 4. Pull Request & Contribution Rules

- **AI Contribution Policy**: All AI-assisted contributions must follow [AI_POLICY.md](AI_POLICY.md) (human accountability, local verification, human communication, and no unattended bot submissions).
- **Branch Protection & Direct Pushes**: AI agents must **never** push commits directly to the default branch (`main`). All work must be developed on a dedicated feature or topic branch and submitted via a Pull Request.
- **No Self-Merging**: AI agents must **never** merge Pull Requests into the default branch (`main`). PR reviews, approvals, and merging are strictly reserved for human maintainers, as merging to the default branch automatically triggers `.github/workflows/release.yml` to tag and publish the release.
- **Focused Scope**: Keep changes focused on a single feature, scope fix, or enhancement.
- **Changelog & Full Release Preparation**:
  - AI agents **must** do all the work required to prepare a complete release in their PRs.
  - Determine and propose the appropriate [Semantic Versioning](https://semver.org/) bump based on the scope of changes:
    - **Patch** (`0.3.x` -> `0.3.x+1`): Backwards-compatible bug fixes, test additions, documentation updates, or refactoring.
    - **Minor** (`0.3.x` -> `0.4.0`): Backwards-compatible new features, new header grammars, or new plugin capabilities.
    - **Major** (`0.3.x` -> `1.0.0`): Breaking changes, major architectural migrations, or dropped platform/editor support.
  - Stage the proposed version directly in `CHANGELOG.md` with today's date in `YYYY-MM-DD` (e.g., `## [0.3.4] - 2026-11-29`), document all added/changed/fixed features under standard subheadings with PR links, and update the comparison links at the bottom of `CHANGELOG.md`.
  - Keep these entries synchronized and accurate as the PR evolves across commits and reviews.
  - *Note*: Agents propose the version and stage the release notes; the maintainer reviews and merges the PR. Merging into `main` automatically triggers `.github/workflows/release.yml`, which tags the commit and publishes the GitHub Release.
- **Security**: Never file public issues or PRs for security vulnerabilities or ReDoS exploits. Refer to `SECURITY.md` for private disclosure via GitHub Security Advisories.
