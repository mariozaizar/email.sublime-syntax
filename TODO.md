# TODO

This document tracks planned features, technical debt, and backlog enhancements for `email.sublime-syntax`.

## Plugin Features (`email_plugin.py`)

- [ ] **Base64 Image Export**: Add an action link in the hover preview popup to export the decoded image directly to disk.
- [ ] **Decode Base64 in New View**: Add an action link in the hover preview popup to decode the entire Base64 block and open it in a new Sublime Text buffer/tab (`view`).

## Syntax & Parser Improvements (`email.sublime-syntax`)

- [x] **Timestamp Backtracking / Lookahead**: Modernized the timestamp regex (RFC 5322 section 3.3) by requiring the month name to follow the day (`\b(?=(?:0?[1-9]|[12]\d|3[01])\s{{month3}}\b)`). Prevents false positive date-time scoping on arbitrary numbers 1–31 appearing at line endings.
- [ ] **Multipart Scanning State Transitions**: Refactor header scanning state transitions to avoid assuming `multipart/*` by default and cleanly handle non-multipart message headers (currently handled via fallback scanning heuristics for embedded HTML, XML, and plaintext).
- [x] **RFC 2047 Trailing Newline Clarification**: Validated per RFC 2047 Section 5 ("An encoded-word MUST NOT extend across more than one line"). Enforced single-line scoping on Quoted-Printable and Base64 encoded-words by popping at line endings (`$`) to prevent multi-line scope leakage.
