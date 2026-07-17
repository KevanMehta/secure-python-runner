# Secure Python Runner

[![CI](https://github.com/KevanMehta/secure-python-runner/actions/workflows/ci.yml/badge.svg)](https://github.com/KevanMehta/secure-python-runner/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

A small Flask API for exploring the mechanics—and risks—of running submitted Python code in a separate process.

> [!WARNING]
> Despite the repository name, the current implementation is **not a security boundary**. It executes submitted code with the API process's user and filesystem access. Run it only with trusted input in a disposable environment. See [Security](SECURITY.md).

## Why I Built This

I built this project to understand the request lifecycle of a code-execution service: validating a submission, writing it to a temporary file, invoking a child process, enforcing a wall-clock timeout, and returning structured output. The project also makes the gap between a timeout and a real sandbox explicit.

## Features

- `POST /execute` endpoint accepting a Python script in JSON
- Required zero-argument `main()` entry point
- Execution in a separate Python process with a 15-second timeout
- JSON-object and Python-literal result parsing
- Captured standard output and standard error
- Temporary-file cleanup after execution
- Docker image for local evaluation

## Quick Start

```bash
docker build -t secure-python-runner .
docker run --rm -p 8080:8080 secure-python-runner
```

In another terminal:

```bash
curl --request POST http://localhost:8080/execute \
  --header 'Content-Type: application/json' \
  --data '{"script":"def main():\n    return {\"sum\": 2 + 2}"}'
```

The response includes the parsed result and captured streams:

```json
{"result":{"sum":4},"stderr":"","stdout":"{\"sum\": 4}"}
```

The submitted script must define `def main():`. Empty submissions, missing entry points, timeouts, and unparseable output return HTTP 400.

## Architecture

```mermaid
flowchart LR
    Client["HTTP client"] -->|"POST /execute"| Flask["Flask API"]
    Flask --> Validate["Input validation"]
    Validate --> Temp["Temporary Python file"]
    Temp --> Child["Python child process"]
    Child -->|"stdout / stderr"| Parse["Result parser"]
    Parse -->|"JSON response"| Client
    Flask -.->|"15-second wall-clock limit"| Child
```

The API generates a wrapper that imports the submitted script, calls `main()`, and prints its return value. `subprocess.run` starts the wrapper using the same Python installation as the service. The checked-in `nsjail.cfg` is an exploratory configuration only; the application and Docker image do not install or invoke nsjail.

## Engineering Decisions

- **Flask:** keeps a single-endpoint HTTP service small and direct. FastAPI would add request schemas and generated API documentation, but those are not necessary for this experiment.
- **Child process execution:** isolates interpreter state and enables a wall-clock timeout. It does not isolate the filesystem, network, processes, or operating-system credentials.
- **Temporary source files:** make execution and cleanup easy to inspect. Passing code through standard input could avoid a filesystem artifact but would not materially improve isolation.
- **Docker:** provides a repeatable Python 3.9 environment. A container alone is not treated as a sandbox, and this image does not apply a read-only filesystem, non-root user, or resource limits.
- **JSON-first output parsing:** gives API clients a predictable result when `main()` returns a dictionary. `ast.literal_eval` retains support for simple Python literals without executing output as code.

Longer-form decision records are in [docs/decisions.md](docs/decisions.md).

## Tradeoffs

- Validation is intentionally minimal and checks for the literal text `def main():`; it is not an AST-based interface check.
- The timeout limits elapsed execution time only. There are no CPU, memory, process-count, output-size, filesystem, or network limits.
- Submitted code can import modules available in the image, including `os` and `subprocess`.
- The development server is used directly; there is no authentication, authorization, rate limiting, persistence, job queue, or deployment configuration.
- Output is buffered in memory. Extra `print` calls can make otherwise valid results unparseable.

## Testing

The pytest suite covers request validation, successful dictionary execution, literal output, invalid output, and timeouts. Tests exercise the Flask endpoint locally; there are no browser, load, or external-service integration tests.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt
pytest
```

GitHub Actions runs the test suite on Python 3.9 and builds the Docker image. No coverage percentage or performance benchmark is claimed.

## Project Structure

```text
.
├── app.py                 # HTTP endpoint, validation, execution, and parsing
├── tests/                 # Flask API tests
├── docs/decisions.md      # Architecture decision records
├── nsjail.cfg             # Unintegrated sandbox configuration experiment
├── Dockerfile             # Local container image
└── .github/               # CI, dependency updates, and contribution templates
```

## Future Improvements

- Replace string validation with AST-based contract validation.
- Run jobs inside a deliberately configured isolation boundary with a non-root identity, disabled network, read-only filesystem, syscall filtering, and enforceable resource quotas.
- Add request-size and output-size limits plus authentication and rate limiting before any shared deployment.
- Add container-level adversarial tests that verify isolation properties rather than assuming them.
- Define a versioned response schema and distinguish client errors from executor failures.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for the local workflow and pull-request expectations.

## License

This project is licensed under the [MIT License](LICENSE).
