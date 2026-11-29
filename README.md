![social](https://raw.githubusercontent.com/mariozaizar/email.sublime-syntax/master/demo/social.png)

[![GitHub issues](https://img.shields.io/github/issues/mariozaizar/email.sublime-syntax.svg)](https://github.com/mariozaizar/email.sublime-syntax/issues)
[![GitHub license](https://img.shields.io/badge/license-MIT-blue.svg)](https://raw.githubusercontent.com/mariozaizar/email.sublime-syntax/master/LICENSE.md)

# Email.sublime-syntax

Comprehensive email syntax highlighting and tooltips for **Sublime Text** and **bat**, created by [@mariozaizar](https://about.me/mariozaizar).

Supports `.eml`, `.msg`, `.mbx`, and `.mboxz` files.

---

## Features

- **RFC 5322 Headers**: Comprehensive scoping for standard headers (`From`, `To`, `Cc`, `Bcc`, `Subject`, `Date`), generic headers, and comments.
- **Security Headers**: Specialized scoping for authentication and verification headers (`ARC-Seal`, `Authentication-Results`, `DKIM-Signature`, `DomainKey-Signature`, `Received-SPF`).
- **RFC 2047 Encoded-Words**: Highlighting of MIME encoded-words (`=?charset?encoding?encoded_text?=`) in headers and bodies.
- **Hover Tooltips (Sublime Text)**:
  - **Base64 Preview**: Hover over Base64 payload blocks to decode and preview the first 50 lines of text, or render embedded images inline.
  - **Datetime Conversion**: Hover over email date headers to view parsed timestamps converted to both local time and UTC.
- **MIME Multipart & Encodings**:
  - Automatic boundary parsing and body section routing.
  - Embedded HTML (`text/html`) and XML (`text/xml`) syntax highlighting.
  - Quoted-Printable encoding support with soft line breaks (`=\n`) and hex escapes (`=[0-9a-fA-F]{2}`).
- **Address & Link Highlighting**: Scoping for IPv4/IPv6 addresses, URIs (`http://`, `https://`), and `mailto:` links.

---

## Installation

### Package Control (Recommended)

1. Open the Command Palette:
   - macOS: <kbd>Cmd</kbd>+<kbd>Shift</kbd>+<kbd>P</kbd>
   - Windows/Linux: <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>P</kbd>
2. Choose **Package Control: Install Package**.
3. Search for **Email** and press <kbd>Enter</kbd>.

### Manual Installation (Sublime Text)

Clone this repository directly into your Sublime Text `Packages` directory:

**macOS**:
```bash
git clone https://github.com/mariozaizar/email.sublime-syntax.git "$HOME/Library/Application Support/Sublime Text/Packages/Email"
```
*(Or use `./scripts/link_sublime.sh`)*

**Linux**:
```bash
git clone https://github.com/mariozaizar/email.sublime-syntax.git "$HOME/.config/sublime-text/Packages/Email"
```

**Windows**:
```cmd
git clone https://github.com/mariozaizar/email.sublime-syntax.git "%APPDATA%\Sublime Text\Packages\Email"
```

### Integration with `bat`

To use this syntax in [bat](https://github.com/sharkdp/bat):

```bash
./scripts/link_bat.sh
```

Or manually:
```bash
mkdir -p "$(bat --config-dir)/syntaxes"
ln -s "$PWD/email.sublime-syntax" "$(bat --config-dir)/syntaxes/"
bat cache --build
```

---

## Demos

:mouse: Using [Sublime Text](https://www.sublimetext.com/) *(Build 4215)*:
![sublime](https://raw.githubusercontent.com/mariozaizar/email.sublime-syntax/master/demo/sublime.png)

:mouse: Using [bat](https://github.com/sharkdp/bat) *(v0.27.0)*:
![bat](https://raw.githubusercontent.com/mariozaizar/email.sublime-syntax/master/demo/bat.png)

---

## Links

* Email on Sublime Text and bat: [email.sublime-syntax](https://github.com/mariozaizar/email.sublime-syntax)
* Email on Atom & Pulsar: [language-eml](https://github.com/mariozaizar/language-eml)
* Email on TextMate: [eml-tmLanguage](https://github.com/mariozaizar/eml-tmLanguage)
* Security Policy: [SECURITY.md](SECURITY.md)
* Code of Conduct: [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
