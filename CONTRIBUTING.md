# Contributing

Thanks for considering a contribution. Changes should keep the project focused on explaining code-execution boundaries rather than expanding it into a general job platform.

## Local Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt
pytest
```

You can also verify the container build:

```bash
docker build -t secure-python-runner .
```

## Pull Requests

- Open an issue first for behavior changes or security-sensitive design changes.
- Keep each pull request focused and include tests for changed behavior.
- Update the README, decision records, and security assumptions when applicable.
- Do not describe an isolation control as implemented unless a test demonstrates that the runtime enforces it.
- Complete the pull-request template and confirm tests pass locally.

Please report vulnerabilities privately as described in [SECURITY.md](SECURITY.md).
