# GitHub Copilot Instructions

These instructions guide GitHub Copilot (Workspace, IDE chat, code completion, and PR reviews) for `email.sublime-syntax`.

For complete operational details, test commands, and architectural constraints, refer to [AGENTS.md](../AGENTS.md).

---

## Key Conventions

1. **Sublime Text Scope Naming**:
   - Strictly follow the official [Sublime Text Scope Naming Guidelines](https://www.sublimetext.com/docs/scope_naming.html).
   - Use standard hierarchical scope selectors (e.g. `keyword.other.eml`, `constant.numeric.*`, `markup.underline.link.*`, `comment.block.eml`).
   - Never invent arbitrary top-level scope names.

2. **Regex Safety**:
   - Prevent ReDoS by avoiding nested repetition operators (`(a+)+`) or unbounded overlapping alternatives.
   - Use non-capturing groups `(?:...)` unless captures are specifically mapped to scopes.

3. **Code Style & Formatting**:
   - `.sublime-syntax` and YAML files: 2-space indentation, no tabs.
   - Python files (`email_plugin.py`): 4-space indentation, PEP 8, compatible with Sublime Text 4's Python 3.8 plugin host (`.python-version`).
   - Always use Unix `LF` line endings.

4. **Testing & Verification**:
   - Verify Python changes with `python3 -m py_compile email_plugin.py` and `python3 -m unittest discover -s tests -v`.
   - Update or add cursor scope assertions in `tests/syntax_test_*.eml` when changing syntax rules.
   - Test `bat` compatibility with `./scripts/link_bat.sh` when modifying `email.sublime-syntax`.

5. **PR & Versioning Guidelines**:
   - Never push commits directly to the default branch (`master`/`main`) or attempt to merge PRs into the default branch; all work must be submitted through a branch PR, and merging is strictly reserved for human maintainers.
   - Perform end-to-end release preparation for every PR: determine the appropriate SemVer bump (Major, Minor, or Patch), stage the new version block in `CHANGELOG.md` with the current date (`YYYY-MM-DD`), and update comparison links.
   - Keep changelog entries and PR descriptions synchronized as the PR evolves.
   - Merging to `master` automatically tags and publishes the release via GitHub Actions.
