# Optional CodeQL adapter

Use a locally installed CodeQL command-line interface (CLI), a prebuilt database extracted from the synthetic fixtures, and an available local query suite. This adapter deliberately does not extract databases or download query packs. Database preparation and query selection are the caller's responsibility.

Pass a JSON configuration file as rule_config. Example, relative to the configuration file:

```json
{
  "languages": {
    "python": {
      "source_root": "../fixtures",
      "database": "../local-codeql-python-db",
      "query_suite": "../local-queries/python.qls"
    }
  }
}
```

Use only synthetic sources. The database must correspond to the exact fixture source revision and root. Each language requires its own database and suite; support depends on the installed CodeQL version. The adapter invokes database analyze with SARIF v2.1.0 output (Static Analysis Results Interchange Format, a structured static-analysis report). It filters results to the exact fixture path, using file URIs, relative paths, indexed artifacts and local URI bases. Rule metadata properties.category is preserved verbatim; missing categories become unknown, never guessed from query names. For benchmark property matches, provide local queries with appropriate category metadata in the exported rule descriptors.

Integration in run_analyzer, before the generic executable check:

```python
if analyzer.lower() == "codeql":
    from .codeql import run_codeql
    return run_codeql(fixture_path, timeout, rule_config)
```

Missing executable, configuration, unsupported language or absent database/suite returns unsupported. Failed commands or malformed reports return failed; subprocess timeouts return timeout. Successful scans report elapsed milliseconds and tool version if present in the report. Peak memory remains null. This workflow analyzes the configured database each call, so it can be expensive. It cannot certify database freshness or completeness, infer missing category metadata, or establish security of unreported source. It relies on the caller to ensure the database contains the fixture.

CodeQL is not installed on the development Windows machine. Tests exercise mocked command execution and SARIF reports, not real extraction, query execution, or analyzer accuracy.
