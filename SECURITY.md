# Security Policy

The maintainers of `email.sublime-syntax` take the security of this project seriously. This document outlines our supported versions and the procedure for privately reporting security vulnerabilities.

---

## Supported Versions

Security fixes and regular updates are provided for the latest minor and patch releases.

| Version | Supported          | Notes                                                 |
| ------- | ------------------ | ----------------------------------------------------- |
| `0.3.x` | :white_check_mark: | Current active release branch (Sublime Text 4)        |
| `0.2.x` | :x:                | Legacy release branch (Sublime Text 3; no new updates)|
| `< 0.2` | :x:                | Unsupported                                           |

---

## Reporting a Vulnerability

**Please do not report security vulnerabilities via public GitHub issues, discussions, or pull requests.**

### Preferred Method: GitHub Private Vulnerability Reporting

Please submit vulnerability reports through GitHub's [Private Vulnerability Reporting](https://github.com/mariozaizar/email.sublime-syntax/security/advisories/new):

1. Navigate to the **Security** tab of the repository on GitHub.
2. Select **Advisories** from the left-hand menu.
3. Click **Report a vulnerability** to open a confidential disclosure draft.

### Alternative Contact

If you cannot use GitHub's advisory form, you may contact the maintainer directly via the contact options on [@mariozaizar's profile](https://github.com/mariozaizar) or email `164819+mariozaizar@users.noreply.github.com` with the subject line `[SECURITY] email.sublime-syntax vulnerability report`.

---

## What to Include in Your Report

To help us triage and resolve the issue quickly, please provide as much relevant information as possible:

- **Type of vulnerability**: (e.g., Regular Expression Denial of Service / ReDoS in header parsing, script/HTML injection in hover tooltips, arbitrary file access or unhandled exceptions in `email_plugin.py`).
- **Proof of Concept**: A minimal sample `.eml` or payload demonstrating the issue.
- **Environment**: Operating system (macOS, Linux, Windows), Sublime Text build number, and package version.
- **Impact**: An explanation of what an attacker could achieve if the vulnerability is exploited.
- **Suggested Fix**: Any potential patches, workarounds, or mitigations (if known).

---

## Response Process & Timeline

1. **Initial Acknowledgment**: We will acknowledge receipt of your vulnerability report within **48 hours**.
2. **Investigation & Triage**: We will verify the vulnerability, determine its severity, and provide an initial assessment within **5 business days**.
3. **Resolution**: Once confirmed, a fix will be developed in a private security advisory branch.
4. **Coordinated Disclosure**: A patched release will be published alongside a GitHub Security Advisory crediting the reporter (unless the reporter prefers to remain anonymous).
