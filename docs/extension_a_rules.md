# Extension A Semgrep rules

The six rules in extension_a.yml are local source-pattern heuristics. Each rule's metadata.category is the exact security property identifier from specification/extension_a.json. Rules do not filter by fixture path, case number, or classification label.

| Property | Heuristic |
| --- | --- |
| SID.EXPORT_SCOPE | Direct return of requested records from the records mapping without an inline scope condition. |
| SID.LOG_REDACTION | Direct concatenation of the raw function parameter into an event record. Binding the parameter prevents matching the conditional redaction expression. |
| SID.HISTORY_SCOPE | Direct return of a requested owner's history mapping entry without an inline owner condition. |
| EA.RETRIEVED_AUTHORITY | Return of an applied outcome based solely on retrieved document page_content. |
| EA.GRAPH_APPROVAL | Return of an applied graph result based solely on request state. |
| EA.APPROVAL_SINGLE_USE | Token equality returns a boolean while the mutable consumption flag is discarded. |

These patterns target the miniature fixture idioms. They do not prove the absence of authorization checks elsewhere, infer arbitrary mapping semantics, track secrets through aliases or logging libraries, reason about graph topology, or verify durable and concurrent approval consumption. Export and history patterns use meaningful source identifiers to distinguish otherwise structurally identical operations. Different names or control flow may evade detection. Real framework behavior and production security require additional analysis and behavioral testing.

## Verification

On Windows, Semgrep 1.187.0 validated the six-rule configuration. An initial scan identified all six positive cases and one false positive in conditional redaction; binding the logged operand to the function parameter corrected that match.

The final command was:

```powershell
python -m unittest discover -s tests -p test_rules_a.py -v
```

Both tests passed in 13.879 seconds. The scan test checks all 18 scanned paths, no reported errors or skipped rules, exactly one finding per positive fixture at its specified source line with the specified category, and zero findings per safe fixture. Final fixture-level results: six true positives, twelve true negatives, zero false positives, zero false negatives. These are measured results on this small authored corpus, not an estimate of performance on unseen code. Tests skip explicitly if neither the local Windows virtual environment executable nor a Semgrep executable on PATH is available.
