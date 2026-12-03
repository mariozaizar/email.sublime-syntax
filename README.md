# email.sublime-syntax (bat-source)

Automated `syntect`-compatible mirror of [`mariozaizar/email.sublime-syntax`](https://github.com/mariozaizar/email.sublime-syntax) for [`sharkdp/bat`](https://github.com/sharkdp/bat), synced on release.

- Omits `email_qp.sublime-syntax` (which uses Sublime Text 4 `extends:` / `meta_prepend:`, not yet supported by `syntect`).
- Routes quoted-printable HTML bodies to `scope:text.html.basic`.
- For the full Sublime Text 4 package, see the `master` branch.
