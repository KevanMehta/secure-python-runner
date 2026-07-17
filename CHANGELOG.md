# Changelog

Notable changes to this project are documented here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/); the project does not currently publish versioned releases.

## Unreleased

### Added

- API test suite and GitHub Actions CI workflow.
- Security policy, contribution guide, architecture decision records, and repository templates.
- Dependabot configuration for Python packages and GitHub Actions.

### Changed

- Reworked the README to document the implemented architecture, engineering decisions, tradeoffs, test scope, and known limitations.
- Clarified that nsjail is not integrated and the current executor is not a security boundary.
- Pinned Werkzeug to a Flask 2.0-compatible release for reproducible installation.
- Execute child processes with the service's active Python interpreter so local virtual environments work consistently.
