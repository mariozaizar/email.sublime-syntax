# Email.sublime-syntax

An RFC-faithful email syntax highlighting and inspection toolkit for Sublime Text 4 and `bat`.

![Email.sublime-syntax preview](.github/social.png)

## Sublime Text 4

![Email.sublime-syntax demo in Sublime Text 4](.github/ST4-demo.png)

## `bat`

![Email.sublime-syntax demo](.github/BAT-demo.png)

## Highlights

- **Headers & Delivery Traces** — Highlights standard, authentication (`DKIM`, `SPF`, `ARC`), and multi-hop `Received:` headers with relay IPs, protocols, TLS details, and timestamps.
- **Nested MIME & Embedded Formats** — Separates nested multipart sections and highlights embedded HTML, XML, `.ics` invites, `.diff`/`.patch` files, and attached `.eml` messages.
- **Hover Previews** — Preview inline Base64 images, decoded text blocks, and Local + UTC timestamps on hover, even in multi-megabyte emails.
- **In-Place Decode & Export** — Decode Base64, Encoded-Words, and Quoted-Printable right in place, or export binary and text attachments straight to disk.
- **Folding & Quick Navigation** — Fold wrapped headers, MIME parts, and Base64 blobs, jump through message structure with `Goto Symbol`, or search folders by `Message-ID`.
- **Theme-Native** — Uses standard Sublime Text scopes so emails look crisp across any dark or light color scheme.

See **[FEATURES.md](FEATURES.md)** for the complete feature guide and shortcuts.

## Installation

1. Open the Command Palette:
   - **macOS**: `Cmd+Shift+P`
   - **Windows / Linux**: `Ctrl+Shift+P`
2. Choose **Package Control: Install Package**.
3. Search for **EML (E-Mail)** and press `Enter`.

For manual git setup, local development symlinks, or `bat` integration, see **[INSTALL.md](INSTALL.md)**.

## FAQ

### Does this work with Sublime Text 3?

No. `v1.0.0+` requires **Sublime Text 4 (Build 4143+)**. For **Sublime Text 3** (and **TextMate 2**), use the dedicated **[eml-tmLanguage](https://github.com/mariozaizar/eml-tmLanguage)** package — Package Control installs it automatically for Sublime Text 3 when you install **EML (E-Mail)**.

### Does this work with Pulsar?

No. For **Pulsar**, use the dedicated **[language-eml](https://github.com/mariozaizar/language-eml)** package — you can install it directly from Pulsar's package manager or via `ppm install language-eml`.

## References

- **PackageControl:** [EML (E-Mail)](https://packagecontrol.io/packages/EML%20(E-Mail))
- **Documentation**: [FEATURES.md](FEATURES.md) · [INSTALL.md](INSTALL.md) · [CHANGELOG.md](CHANGELOG.md) · [CONTRIBUTING.md](CONTRIBUTING.md)
- **Community & Policies**: [ACCESSIBILITY.md](ACCESSIBILITY.md) · [SECURITY.md](SECURITY.md) · [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) · [LICENSE.md](LICENSE.md)
- **Sibling Packages**: [eml-tmLanguage](https://github.com/mariozaizar/eml-tmLanguage) *(Sublime Text 3 & TextMate 2)* · [language-eml](https://github.com/mariozaizar/language-eml) *(Pulsar)*
- **Test Fixtures**: [emails](https://github.com/mariozaizar/emails) *(synced from release archives into `tests/fixtures/emails/`)*
- **Created by**: [@mariozaizar](https://about.me/mariozaizar)
