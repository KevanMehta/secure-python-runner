# Security Policy

## Supported Versions

This repository is a portfolio reference implementation and does not currently publish versioned releases. Security fixes are applied to the latest commit on the default branch.

## Reporting a Vulnerability

Please use GitHub's **Security** tab to submit a private vulnerability report. Include the affected commit, reproduction steps, expected impact, and any suggested mitigation. Avoid opening a public issue until the report has been reviewed.

There is no guaranteed response or remediation SLA. Reports will be acknowledged and assessed on a best-effort basis.

## Security Assumptions

- Submitted scripts are trusted.
- The service runs in a disposable, single-user development environment.
- The API is not exposed to an untrusted network.
- Docker is used for reproducibility, not as a complete isolation boundary.

## Known Limitations

The service executes submitted Python with the same operating-system privileges as the Flask process. It does not restrict imports, filesystem or network access, subprocess creation, CPU or memory consumption, output size, or the number of processes. The 15-second timeout is a wall-clock control, not a sandbox.

`nsjail.cfg` is not connected to the runtime. Its presence must not be interpreted as evidence that namespace, cgroup, mount, or syscall restrictions are enforced.

There is no authentication, authorization, rate limiting, audit log, encrypted transport configuration, or request-size policy in the application. Do not deploy the current implementation as a public code-execution service.
