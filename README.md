![Email.sublime-syntax](.github/logo.svg)

# Email.sublime-syntax

**An RFC-faithful email syntax highlighting and inspection toolkit for Sublime Text 4.**

Turn raw `.eml`, `.msg`, `.mbx`, and `.mboxz` files into readable, navigable documents — with delivery trace highlighting, nested MIME support, inline previews, in-place decoding, and attachment export.

---

## Screenshots

![Email.sublime-syntax preview](.github/social.png)

---

## Highlights

- **Headers & Delivery Traces** — Highlights standard, authentication (`DKIM`, `SPF`, `ARC`), and multi-hop `Received:` headers with relay IPs, protocols, TLS details, and timestamps.
- **Nested MIME & Embedded Formats** — Separates nested multipart sections and highlights embedded HTML, XML, `.ics` invites, `.diff`/`.patch` files, and attached `.eml` messages.
- **Hover Previews** — Preview inline Base64 images, decoded text blocks, and Local + UTC timestamps on hover, even in multi-megabyte emails.
- **In-Place Decode & Export** — Decode Base64, Encoded-Words, and Quoted-Printable right in place, or export binary and text attachments straight to disk.
- **Folding & Quick Navigation** — Fold wrapped headers, MIME parts, and Base64 blobs, jump through message structure with `Goto Symbol`, or search folders by `Message-ID`.
- **Theme-Native** — Uses standard Sublime Text scopes so emails look crisp across any dark or light color scheme.

See **[FEATURES.md](FEATURES.md)** for the complete feature guide and shortcuts.

---

## Installation

### macOS

```bash
mkdir -p "$HOME/Library/Application Support/Sublime Text/Packages/Email" && curl -fsSL https://github.com/mariozaizar/email.sublime-syntax/archive/refs/heads/master.tar.gz | tar -xz --strip-components=1 -C "$HOME/Library/Application Support/Sublime Text/Packages/Email"
```

### Linux

```bash
mkdir -p "$HOME/.config/sublime-text/Packages/Email" && curl -fsSL https://github.com/mariozaizar/email.sublime-syntax/archive/refs/heads/master.tar.gz | tar -xz --strip-components=1 -C "$HOME/.config/sublime-text/Packages/Email"
```

### Windows (PowerShell)

```powershell
git clone https://github.com/mariozaizar/email.sublime-syntax.git "$env:APPDATA\Sublime Text\Packages\Email"
```

For Package Control, manual git setup, local development symlinks, or `bat` integration, see **[INSTALL.md](INSTALL.md)**.

---

## FAQ

### Does this work with Sublime Text 3?

No. `v1.0.0` requires **Sublime Text 4 (Build 4077+)**. If you need Sublime Text 3 support, pin to [`v0.2.0`](https://github.com/mariozaizar/email.sublime-syntax/releases/tag/v0.2.0).

### Why aren't Quoted-Printable HTML bodies highlighted in `bat`?

Quoted-Printable HTML uses Sublime Text 4 syntax inheritance, which `bat`'s highlighting engine does not yet support. Those parts fall back to plain text in `bat`, while everything else highlights normally.

### Can I export non-Base64 attachments like `.ics`, `.patch`, or forwarded `.eml` files?

Yes. **Email: Export Attachment to File** exports both binary Base64 attachments and text-based MIME parts (`.eml`, `.ics`, `.diff`, `.patch`, `.txt`, `.html`) with automatic filename and extension detection.

### How do I inspect scopes or contribute local changes?

Press `Cmd+Option+P` (macOS) or `Ctrl+Alt+Shift+P` (Windows/Linux) to inspect the scope under your cursor. See [CONTRIBUTING.md](CONTRIBUTING.md) for local setup and testing.

---

## Links

- **Documentation**: [FEATURES.md](FEATURES.md) · [INSTALL.md](INSTALL.md) · [CHANGELOG.md](CHANGELOG.md) · [CONTRIBUTING.md](CONTRIBUTING.md)
- **Community & Policies**: [ACCESSIBILITY.md](ACCESSIBILITY.md) · [SECURITY.md](SECURITY.md) · [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) · [LICENSE.md](LICENSE.md)
- **Sibling Packages**: [language-eml](https://github.com/mariozaizar/language-eml) *(Atom & Pulsar)* · [eml-tmLanguage](https://github.com/mariozaizar/eml-tmLanguage) *(TextMate)*
- **Created by**: [@mariozaizar](https://about.me/mariozaizar)
