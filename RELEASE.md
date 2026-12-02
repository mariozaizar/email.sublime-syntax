# Release Process

This package follows [Semantic Versioning (SemVer)](https://semver.org/). Releases are tagged and published automatically to GitHub Releases and distributed to Sublime Text users via [Package Control](https://packagecontrol.io).

---

## External Pull Requests

1. **Merge Cleanly**: Review and merge external PRs directly into `master` without asking contributors to edit `CHANGELOG.md` or version files.
2. **Curate the Release**: Follow up with a release preparation PR that updates `CHANGELOG.md` (with contributor credit) and adds an upgrade message if needed.

---

## Pre-Release Checklist

1. **Update `CHANGELOG.md`**: Move unreleased entries into a new `## [X.Y.Z] - YYYY-MM-DD` section and update the comparison links at the bottom.
2. **Add an Upgrade Message *(Optional)***: For major releases or breaking changes, add a plain-text summary in `messages/<version>.txt` and map it in `messages.json`.
3. **Verify Checks**: Confirm all CI workflows pass and test locally in Sublime Text (`./scripts/link_sublime.sh`).
4. **Merge to `master`**: Merging the PR triggers the release automatically.

---

## Automated Release

When a PR introducing a new version heading in `CHANGELOG.md` is merged into `master`, GitHub Actions automatically:

- Detects the new version and confirms no matching tag exists yet.
- Extracts the release notes for that version from `CHANGELOG.md`.
- Creates and pushes the annotated `vX.Y.Z` tag and publishes the **GitHub Release**.

If no new version is declared (or the tag already exists), the workflow skips cleanly.

---

## Package Control Distribution

Package Control automatically crawls the repository for new SemVer tags (typically within 1–3 hours) and distributes the updated package to Sublime Text users.
