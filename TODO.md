# TODO

This document tracks planned features, technical debt, and backlog enhancements for `email.sublime-syntax`.

## Plugin Features (`email_plugin.py`)

- [ ] **Base64 Image Export**: Add an action link in the hover preview popup to export the decoded image directly to disk.
- [ ] **Decode Base64 in New View**: Add an action link in the hover preview popup to decode the entire Base64 block and open it in a new Sublime Text buffer/tab (`view`).

## Syntax & Parser Improvements (`email.sublime-syntax`)

- [ ] **Timestamp Backtracking / Lookahead**: Modernize the timestamp regex (RFC 5322 section 3.3). Previously constrained by the Sublime Text 3 regex engine when numbers 0–31 appeared at the end of a line; leverage Sublime Text 4 lookaheads/backtracking to prevent false positive matches.
- [ ] **Multipart Scanning State Transitions**: Refactor header scanning state transitions to avoid assuming `multipart/*` by default and cleanly handle non-multipart message headers.
- [ ] **RFC 2047 Trailing Newline Clarification**: Clarify and validate whether trailing newlines within encoded-word blocks (`=?utf-8?...?=`) should be flagged as `invalid.illegal.eml`.
