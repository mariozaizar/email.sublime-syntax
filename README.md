![social](https://raw.githubusercontent.com/mariozaizar/email.sublime-syntax/master/.github/social.png)

[![GitHub issues](https://img.shields.io/github/issues/mariozaizar/email.sublime-syntax.svg)](https://github.com/mariozaizar/email.sublime-syntax/issues)
[![GitHub license](https://img.shields.io/badge/license-MIT-blue.svg)](https://raw.githubusercontent.com/mariozaizar/email.sublime-syntax/master/LICENSE.md)

# Email.sublime-syntax

Comprehensive email syntax highlighting and tooltips for **Sublime Text** and **bat**, created by [@mariozaizar](https://about.me/mariozaizar).

Supports `.eml`, `.msg`, `.mbx`, and `.mboxz` files.

---

## Features

- **Clear Email Header Highlighting**: Highlights standard headers (`From`, `To`, `Subject`, `Date`), security headers (`DKIM`, `SPF`, `ARC`), and delivery trace hops (`Received`) with relay servers, IPs, TLS info, and timestamps.
- **International Text Support**: Highlights encoded text across international charsets in subjects, headers, and message bodies.
- **Multipart Messages & Embedded Formats**: Cleanly separates nested email sections and highlights embedded HTML, XML, calendar invites (`.ics`), code patches (`.diff`/`.patch`), and attached emails (`.eml`).
- **Code Folding (Sublime Text 4)**: Collapse long multi-line headers, individual email sections, comments, and large Base64 attachments directly from the gutter.
- **Quick Navigation (`Goto Symbol`)**: Jump straight to `Header Section`, `Message-ID`, `Multipart` containers, `Part` bodies, or attachments with <kbd>Cmd</kbd>+<kbd>R</kbd>, or find any email across a folder by `Message-ID` with <kbd>Cmd</kbd>+<kbd>Shift</kbd>+<kbd>R</kbd>.
- **Hover Previews (Sublime Text)**:
  - **Base64 & Image Previews**: Hover over Base64 blocks to preview decoded text or view embedded images (`PNG`, `JPEG`, `GIF`, `WebP`, `BMP`, `SVG`) inline.
  - **Time Zone Conversion**: Hover over timestamps to see both your local time and UTC.
- **Built-in Commands (Sublime Text)**:
  - **Decode Encoded Words** and **Decode Base64** right in place.
  - **Export Attachment to File** to save image, document, calendar, patch, or email attachments directly to disk.
- **Addresses & Links**: Highlights IPv4/IPv6 addresses, web links, and email addresses.
- **Works with Sublime Text 4 & `bat`**: Fast syntax highlighting both in the editor and in the terminal.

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

## Links

* Roadmap to 1.0.0: [ROADMAP.md](ROADMAP.md)
* Task Backlog: [TODO.md](TODO.md)
* Email on Sublime Text and bat: [email.sublime-syntax](https://github.com/mariozaizar/email.sublime-syntax)
* Email on Atom & Pulsar: [language-eml](https://github.com/mariozaizar/language-eml)
* Email on TextMate: [eml-tmLanguage](https://github.com/mariozaizar/eml-tmLanguage)
* Security Policy: [SECURITY.md](SECURITY.md)
* Code of Conduct: [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
