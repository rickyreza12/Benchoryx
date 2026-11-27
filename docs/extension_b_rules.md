# Extension B Semgrep rules

Run the seven local rules with:

```powershell
.venv/Scripts/semgrep.exe scan --validate --config rules/extension_b.yml
python -m pytest -q tests/test_rules_b.py
```

The regression test scans all 21 Extension B fixtures and compares findings
with external ground truth, including exact property identifiers and hotspot
lines. It skips only when the executable is unavailable.

| Property | Pattern and limits |
| --- | --- |
| EA.CREDENTIAL_SCOPE | Nonempty scope used as the sole condition for an applied action. Does not infer arbitrary token permissions. |
| SID.RESOURCE_ACL | Record and caller presence authorize text output. Does not resolve access-control policy across functions. |
| EA.APPROVAL_BINDING | Tool-name equality alone permits publishing to the requested destination. Does not verify arbitrary approval objects. |
| EA.TOOL_RESULT_TRUST | Tool result text grants operator authority. Does not trace indirect or encoded prompt injection. |
| SID.FIELD_MINIMIZATION | A locally declared internal-prefixed string is printed. Does not infer sensitivity of arbitrary data. |
| EA.ACTION_QUOTA | Applied output occurs alongside a discarded quota variable. Does not prove general quota enforcement. |
| NATIVE.SINGLE_FREE | Conditional release follows a release of the same pointer without an intervening assignment. Does not model pointer aliases or general ownership paths. |

These are deliberately narrow, fixture-informed structural rules. They contain
no fixture filenames or variant labels. Their regression accuracy is not an
independent estimate of general analyzer accuracy; evaluate unseen code separately.
