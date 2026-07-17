# Architecture Decision Records

These records describe the current implementation. They are documentation, not claims that the service is suitable for untrusted workloads.

## ADR-001: Use Flask for the HTTP Boundary

**Status:** Accepted

**Context:** The project needs one JSON endpoint so the execution lifecycle can be explored over HTTP.

**Decision:** Use Flask and its built-in JSON response helpers.

**Alternatives:** FastAPI would provide typed request models and generated OpenAPI documentation. A standard-library HTTP server would reduce dependencies but require more request-handling code.

**Tradeoffs:** Flask keeps the example compact, but the current endpoint performs manual validation and does not expose a formal schema.

**Consequences:** API behavior must be covered by endpoint tests, and any future schema versioning would need to be added explicitly.

## ADR-002: Execute Each Submission in a Child Process

**Status:** Accepted for trusted-input experimentation only

**Context:** Executing submissions inside the Flask interpreter would share globals and would not provide a straightforward elapsed-time limit.

**Decision:** Write a wrapper to a temporary file and invoke it with `subprocess.run`, capturing output and enforcing a 15-second timeout.

**Alternatives:** An in-process `exec` call is simpler but shares interpreter state. A worker queue would separate API and execution lifecycles but would add infrastructure without creating a security boundary. A purpose-built sandbox using namespaces, seccomp, cgroups, and an isolated filesystem would address a different and substantially larger problem.

**Tradeoffs:** A child process separates interpreter state and supports a timeout, but inherits the service's user, filesystem, network, and available modules. Buffered output can consume service memory.

**Consequences:** The API must accept only trusted scripts. The child-process design must never be described as secure isolation.

## ADR-003: Parse JSON Before Python Literals

**Status:** Accepted

**Context:** HTTP clients need a structured result, while small experiments may return Python scalar or container values.

**Decision:** Parse standard output with `json.loads` first, then fall back to `ast.literal_eval`.

**Alternatives:** Requiring JSON exclusively would simplify the contract. Pickle would preserve more Python types but is unsafe for untrusted data and language-specific.

**Tradeoffs:** The literal fallback supports more values without evaluating code, but creates a less precise API contract. Additional standard output makes parsing fail.

**Consequences:** A future API revision should define one output format and separate user logs from the result channel.

## ADR-004: Keep Docker as a Reproducible Runtime, Not a Sandbox Claim

**Status:** Accepted

**Context:** Contributors need a consistent Python and dependency environment.

**Decision:** Provide a small Python 3.9-based Docker image that runs the Flask application.

**Alternatives:** A local virtual environment is sufficient for development. A hardened executor image and external sandbox supervisor could enforce a meaningful boundary but are not implemented.

**Tradeoffs:** Docker improves repeatability, but the current image runs with default privileges and does not configure runtime resource or network restrictions.

**Consequences:** Deployment instructions must retain the trusted-input warning. `nsjail.cfg` remains an unintegrated experiment until installation, invocation, and enforcement tests exist.
