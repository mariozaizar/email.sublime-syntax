# Release Process

This document details the release process for `email.sublime-syntax`.

This package follows [Semantic Versioning (SemVer)](https://semver.org/). Releases are published to GitHub Releases and distributed to Sublime Text users via [Package Control](https://packagecontrol.io).

---

## Managing External Pull Requests

When receiving contributions from external contributors, follow **Strategy 1 (Clean Feature Merge & Post-Merge Release)**:

1. **Review & Merge Cleanly**:
   - Review code for correctness, performance, and security.
   - Do **not** require contributors to update `CHANGELOG.md` or version files.
   - Merge the pull request directly into `master` as-is, ensuring the contributor receives full git commit authorship and the official purple **Merged** badge on GitHub.
2. **Post-Merge Release Curation**:
   - On `master` (or in a release preparation PR), update `CHANGELOG.md` under `[Unreleased]` with clear user-facing descriptions and explicit credit (e.g. `(contributed by @username in #PR)`).
   - If introducing breaking changes or major features, prepare `messages/<version>.txt` and map it in `messages.json`.
   - When ready, trigger the automated GitHub Actions release workflow.

---

## Pre-Release Checklist

Before cutting a new release:

1. **Update `CHANGELOG.md`**:
   - Move entries from the `## [Unreleased]` section into a new version section:
     ```markdown
     ## [0.2.0] - YYYY-MM-DD
     ### Added
     ...
     ```
   - Ensure comparison links at the bottom of `CHANGELOG.md` are updated.

2. **Configure Upgrade Messages (Sublime Text Package Control)**:
   - If notifying users of breaking changes, deprecations, or major features directly in Sublime Text:
     1. Add a plain-text release summary to `messages/<version>.txt` (e.g., `messages/0.2.0.txt`).
     2. Register the version mapping in `messages.json`:
        ```json
        {
          "0.2.0": "messages/0.2.0.txt"
        }
        ```
   - Package Control automatically renders this file in an editor tab upon upgrading.

3. **Verify Tests and CI Checks**:
   - Ensure all CI security analyses and tests pass on the PR branch.
   - Test locally in Sublime Text via `./scripts/link_sublime.sh` and run `syntax_test_email.eml` (<kbd>Cmd</kbd>+<kbd>B</kbd> / <kbd>Ctrl</kbd>+<kbd>B</kbd>).

4. **Merge to `master`**:
   - Merge the pull request into `master`.

---

## Cutting a Release

### Method 1: Automatic on Merge to `master` (Default & Recommended)

The repository's release workflow (`.github/workflows/release.yml`) monitors merges into `master`:

1. When a PR is merged into `master` containing a new version block in `CHANGELOG.md` (e.g., `## [0.3.1] - 2026-11-29`), GitHub Actions automatically:
   - Detects the newest released version.
   - Confirms that the corresponding tag does not yet exist on GitHub.
   - Extracts the version's release notes from `CHANGELOG.md`.
   - Creates and pushes the annotated Git tag (e.g., `v0.3.1`).
   - Publishes the **GitHub Release** with the extracted release notes.
2. If the tag already exists (or no new version was declared), the workflow skips automatically without error.

---

### Method 2: Manual Trigger via GitHub Actions

If you need to cut or re-publish a release manually:

1. Navigate to the **Actions** tab on GitHub:
   - Select the **Release** workflow in the left sidebar.
   - Click **Run workflow**.
   - Enter the target version (e.g., `0.3.1`).
   - Click **Run workflow**.
2. Alternatively, trigger it via the GitHub CLI:
   ```bash
   gh workflow run release.yml -f version=0.3.1
   ```

---

### Method 3: Manual Git CLI Tag Push

If preferred, you can tag the release locally and push:

```bash
# 1. Ensure master is up-to-date
git checkout master
git pull origin master

# 2. Create an annotated tag
git tag -a v0.2.0 -m "Release v0.2.0"

# 3. Push the tag to GitHub
git push origin v0.2.0
```

Once pushed:
- The GitHub Actions release workflow will detect the `v*` tag and automatically create the matching GitHub Release with release notes parsed from `CHANGELOG.md`.
- Or manually create the release at `https://github.com/mariozaizar/email.sublime-syntax/releases/new`.

---

## Post-Release: Package Control Distribution

1. **Package Control Crawler**:
   - Package Control automatically monitors the repository for new SemVer Git tags.
   - Crawling typically takes 1–3 hours. Once detected, Package Control creates a cached `.sublime-package` archive and distributes it to users.
2. **Verification**:
   - Check the package status and latest indexed version on Package Control.

---

## Post-Release: `bat` Users

`bat` syntaxes are compiled from local definitions:
- Users updating `bat` syntax will pull the latest release tag or `master` and rebuild their cache:
  ```bash
  git checkout v0.2.0
  bat cache --build
  ```
