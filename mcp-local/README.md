# SoulInTime local MCP adapter (0.1.0)

Local stdio adapter, tested with official `mcp==2.3.0` on Python 3.13 (Python 3.11+ recommended). This package does not host a remote MCP endpoint. The separate hosted Streamable HTTP endpoint is documented in the root README, but its live availability is not verified by this repository's offline CI. This local package is a preview and is not yet published to PyPI. No GitHub account/repository or hosting required to run locally.

Calling `stamp` creates a receipt. `verify` and `first_at` do not. Test with the sealed hash below; do not call `stamp` to evaluate.

## Install and launch

The local adapter is packaged as a CLI preview. It is not yet published to PyPI. From a checkout of the repository:

```sh
python3 -m pip install ./mcp-local
soulintime-mcp
```

To install the current review branch directly before a tagged release:

```sh
python3 -m pip install "git+https://github.com/SoulinTime/soulintime-client.git@hardening/offline-verifier-ci#subdirectory=mcp-local"
```

The stdio process waits silently for MCP messages. It performs no network I/O at startup or during tool listing. Only an explicit `stamp`, `verify` or `first_at` call makes the documented upstream request.

Example host configuration:

```json
{"mcpServers":{"soulintime":{"command":"soulintime-mcp"}}}
```

If a host uses a managed Python environment, install into that environment and point its command to the installed `soulintime-mcp` executable. No shell activation is needed. Windows users can use the installed `soulintime-mcp.exe` command.

For source development, the existing virtual-environment flow remains available:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.lock.txt
.venv/bin/python server.py
```

`requirements.lock.txt` records the tested transitive dependency versions. No API key or account is required. Internet is needed for dependency installation and explicit tool requests.

## Test without creating
Invoke `verify` with:

```json
{"hash":"019bd3056ae35f6eee3f61fcabdaabcfe5f374c07168a7e4d6fa38a828cbac2f"}
```

Existing Door: https://soulintime.com/moment/a-hash-is-a-door-that-2026-019bd305 — block 965906 at the tested read. Re-check before citing. This is a GET, not a new stamp. Our test is our probe, not evidence of external use/M1.

## Tools and rules
- `stamp(hash)`: explicit invocation POSTs hash only to createMoment. Never invoked on startup/listing, never used in live tests. Default server behavior is unlisted. Requires user intent to create. May return pending, failed, 400 or 429. Tool response is the upstream status/body, not a claim of confirmation.
- `verify(hash)`: GET existing receipt; adds `citable`, `citation`, and reason. Cite `slug@height` only when v1Verify returns confirmed, nonempty proofFile, matching hash, slug, and positive integer height. Pending, height_asserted and missing proof refuse citing. This checks server metadata; it does not download or cryptographically validate the proof. Keep file and .ots for independent OpenTimestamps verification.
- `first_at(hash,height?)`: GET earliest confirmed PUBLIC receipt; excludes unlisted/private. Optional nonnegative strict integer maps to atOrBefore. Zero returns no possible confirmed receipt locally without a request (upstream only accepts positive heights). Rechecks v1Verify for proofFile, same slug/height and requested bound before providing a citation. Null/disagreement/missing proof refuses.

Fixed origin https://soulintime.com; redirects disabled. 15-second HTTP timeout; response cap 1 MiB. HTTP status, decoded raw body, parsed JSON/body, X-RateLimit-Reset and Retry-After preserved for bounded responses. Oversize/network failures return explicit errors. No retry, loop, polling, background job, persistence, telemetry, file uploads or keys. On 429 respect reset (Unix seconds) before a future intentional retry. `already_stamped` does not clear: inspect existing slug instead. Standard-library HTTP trusts the OS TLS CA configuration; system proxy environment may apply. Bounded reads are not a global wall-clock execution deadline.

Height is not a truth claim. Tip is never this file’s height. API availability still depends on this host; downloaded .ots can be checked independently.

## Tests
```
.venv/bin/python test_http.py
.venv/bin/python test_protocol.py
```
`test_protocol.py` runs the official SDK client → stdio subprocess server → initialize/tools/list/tools/call. All upstream HTTP calls are fixture-mocked by default, unexpected requests are rejected, and no live request is made. The optional read-only Door GET probe runs only when `SOULINTIME_LIVE_PROBE=1`; it never calls stamp or creates a receipt. Do not count it as M1. `test_http.py` mocks transport and checks bounded body, fixed origin, timeout, 429 body/reset preservation, one request and redirects.

Receipt issues: https://github.com/SoulinTime/soulintime-client/issues (include the slug and the hash).
