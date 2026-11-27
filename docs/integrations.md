# Optional local integration probes

The probes are separate from analyzer classification metrics. No service is
started automatically and no integration is required to run Benchoryx.

```python
from benchoryx.integrations import probe_integration

print(probe_integration("sekatrag"))
print(probe_integration("scoperyn"))
```

Run only against disposable synthetic local instances. Defaults are
http://127.0.0.1:3000 (SekatRAG) and http://127.0.0.1:8787 (Scoperyn).
An optional base_url may specify a different loopback port; only plain HTTP
origins at localhost or 127.0.0.1 are accepted. Connections always target the
literal loopback address, ignore proxy settings, and do not follow redirects.
Timeout defaults to two seconds per socket operation, maximum five seconds.
Response bodies are not logged or returned; only a bounded health body is parsed.

The contracts were inspected in the local repositories' README.md and Rust
handlers (SekatRAG src/lib.rs; Scoperyn src/server.rs). Both expose GET /health
returning {"status":"ok"}. SekatRAG checks anonymous GET
/orgs/{org_id}/documents/{doc_id} using a fixed synthetic UUID. Scoperyn
checks anonymous GET /v1/tools and POST /v1/execute with customer.read,
an invented synthetic resource ID and empty arguments. All protected probes
expect HTTP 401. No credentials, user registration, approval issuance, document
creation, or privileged tool actions are used.

Statuses: ok means the limited health and anonymous denial checks passed;
unavailable means health transport failed; unsupported means invalid local
configuration or missing documented route; error means an unexpected response
or failed capability request. These are not proof of authenticated tenant
isolation, approval binding, retrieval safety or end-to-end authorization.
Health does not cryptographically identify a service. Socket timeouts are not
a strict total wall-clock deadline. No live service is required for unit tests.
