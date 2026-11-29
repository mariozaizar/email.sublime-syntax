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
   - Python files (`email_plugin.py`): 4-space indentation, PEP 8.
   - Always use Unix `LF` line endings.

4. **Testing & Verification**:
   - Verify Python changes with `python3 -m py_compile email_plugin.py`.
   - Update cursor scope assertions in `tests/syntax_test_email.eml` when changing syntax rules.

5. **PR & Changelog Guidelines**:
   - Always update `CHANGELOG.md` under `## [Unreleased]` when opening or updating a PR, describing all changes with a link to the PR. Keep changelog entries synchronized as the PR evolves.
   - Do not bump versions or declare release dates in feature PRs; maintainers manage release cuts on `master`.
