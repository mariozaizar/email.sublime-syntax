# TODO

This document tracks planned features, technical debt, and backlog enhancements for `email.sublime-syntax`.

## Plugin Features (`email_plugin.py`)

- [ ] **Base64 Image Export**: Add an action link in the hover preview popup to export the decoded image directly to disk.
- [ ] **Decode Base64 in New View**: Add an action link in the hover preview popup to decode the entire Base64 block and open it in a new Sublime Text buffer/tab (`view`).

## Syntax & Parser Improvements (`email.sublime-syntax`)

- [x] **Timestamp Backtracking / Lookahead**: Modernized the timestamp regex (RFC 5322 section 3.3) by requiring the month name to follow the day (`\b(?=(?:0?[1-9]|[12]\d|3[01])\s{{month3}}\b)`). Prevents false positive date-time scoping on arbitrary numbers 1–31 appearing at line endings.
- [x] **Multipart Scanning State Transitions**: Refactored header scanning state transitions to inspect `Content-Type` and `Content-Transfer-Encoding` at the top level, eliminating the default `multipart/*` assumption. Cleanly routes non-multipart HTML, XML, Base64 image, and Quoted-Printable message bodies without fragile fallback regex heuristics in `body-content-default`.
- [x] **RFC 2047 Trailing Newline Clarification**: Validated per RFC 2047 Section 5 ("An encoded-word MUST NOT extend across more than one line"). Enforced single-line scoping on Quoted-Printable and Base64 encoded-words by popping at line endings (`$`) to prevent multi-line scope leakage.
