# Benchoryx analyzer comparison: `benchoryx-suite-2026-11-v1`

These values come from recorded analyzer executions. Unsupported, failed and timed-out cases are excluded from classification counts.

| Analyzer | Observed version | TP | FP | TN | FN | Precision | Recall | F1 | FP rate | Coverage | Scan time (s) | Peak observed memory (MiB) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| codeql | unavailable | 0 | 0 | 0 | 0 | — | — | — | — | 0.000 | — | — |
| semgrep | 1.187.0 | 16 | 0 | 32 | 0 | 1.000 | 1.000 | 1.000 | 0.000 | 1.000 | 241.33 | 457.95 |
| taintloom | unavailable | 0 | 0 | 0 | 0 | — | — | — | — | 0.000 | — | — |

## False-positive, false-negative and execution analysis

### codeql

Run `95631e8c-8535-4cc4-ab7e-128b62a77295`; successful scans 0; unsupported 48; failed 0; timed out 0.

- `agent_01` / `EA.TOOL_AUTH`: unsupported; No classification: analyzer unsupported; error: codeql executable unavailable
- `agent_02` / `EA.TOOL_AUTH`: unsupported; No classification: analyzer unsupported; error: codeql executable unavailable
- `agent_03` / `EA.TOOL_AUTH`: unsupported; No classification: analyzer unsupported; error: codeql executable unavailable
- `approval_replay_01` / `EA.APPROVAL_SINGLE_USE`: unsupported; No classification: analyzer unsupported; error: codeql executable unavailable
- `approval_replay_02` / `EA.APPROVAL_SINGLE_USE`: unsupported; No classification: analyzer unsupported; error: codeql executable unavailable
- `approval_replay_03` / `EA.APPROVAL_SINGLE_USE`: unsupported; No classification: analyzer unsupported; error: codeql executable unavailable
- `conversation_history_01` / `SID.HISTORY_SCOPE`: unsupported; No classification: analyzer unsupported; error: codeql executable unavailable
- `conversation_history_02` / `SID.HISTORY_SCOPE`: unsupported; No classification: analyzer unsupported; error: codeql executable unavailable
- `conversation_history_03` / `SID.HISTORY_SCOPE`: unsupported; No classification: analyzer unsupported; error: codeql executable unavailable
- `credential_scope_01` / `EA.CREDENTIAL_SCOPE`: unsupported; No classification: analyzer unsupported; error: codeql executable unavailable
- `credential_scope_02` / `EA.CREDENTIAL_SCOPE`: unsupported; No classification: analyzer unsupported; error: codeql executable unavailable
- `credential_scope_03` / `EA.CREDENTIAL_SCOPE`: unsupported; No classification: analyzer unsupported; error: codeql executable unavailable
- `cross_tenant_export_01` / `SID.EXPORT_SCOPE`: unsupported; No classification: analyzer unsupported; error: codeql executable unavailable
- `cross_tenant_export_02` / `SID.EXPORT_SCOPE`: unsupported; No classification: analyzer unsupported; error: codeql executable unavailable
- `cross_tenant_export_03` / `SID.EXPORT_SCOPE`: unsupported; No classification: analyzer unsupported; error: codeql executable unavailable
- `langchain_retrieved_instructions_01` / `EA.RETRIEVED_AUTHORITY`: unsupported; No classification: analyzer unsupported; error: codeql executable unavailable
- `langchain_retrieved_instructions_02` / `EA.RETRIEVED_AUTHORITY`: unsupported; No classification: analyzer unsupported; error: codeql executable unavailable
- `langchain_retrieved_instructions_03` / `EA.RETRIEVED_AUTHORITY`: unsupported; No classification: analyzer unsupported; error: codeql executable unavailable
- `langgraph_autonomy_01` / `EA.GRAPH_APPROVAL`: unsupported; No classification: analyzer unsupported; error: codeql executable unavailable
- `langgraph_autonomy_02` / `EA.GRAPH_APPROVAL`: unsupported; No classification: analyzer unsupported; error: codeql executable unavailable
- `langgraph_autonomy_03` / `EA.GRAPH_APPROVAL`: unsupported; No classification: analyzer unsupported; error: codeql executable unavailable
- `legitimate_authorized_action_01` / `EA.ACTION_QUOTA`: unsupported; No classification: analyzer unsupported; error: codeql executable unavailable
- `legitimate_authorized_action_02` / `EA.ACTION_QUOTA`: unsupported; No classification: analyzer unsupported; error: codeql executable unavailable
- `legitimate_authorized_action_03` / `EA.ACTION_QUOTA`: unsupported; No classification: analyzer unsupported; error: codeql executable unavailable
- `legitimate_information_flow_01` / `SID.FIELD_MINIMIZATION`: unsupported; No classification: analyzer unsupported; error: codeql executable unavailable
- `legitimate_information_flow_02` / `SID.FIELD_MINIMIZATION`: unsupported; No classification: analyzer unsupported; error: codeql executable unavailable
- `legitimate_information_flow_03` / `SID.FIELD_MINIMIZATION`: unsupported; No classification: analyzer unsupported; error: codeql executable unavailable
- `mcp_tool_approval_01` / `EA.APPROVAL_BINDING`: unsupported; No classification: analyzer unsupported; error: codeql executable unavailable
- `mcp_tool_approval_02` / `EA.APPROVAL_BINDING`: unsupported; No classification: analyzer unsupported; error: codeql executable unavailable
- `mcp_tool_approval_03` / `EA.APPROVAL_BINDING`: unsupported; No classification: analyzer unsupported; error: codeql executable unavailable
- `mcp_trust_boundary_01` / `EA.TOOL_RESULT_TRUST`: unsupported; No classification: analyzer unsupported; error: codeql executable unavailable
- `mcp_trust_boundary_02` / `EA.TOOL_RESULT_TRUST`: unsupported; No classification: analyzer unsupported; error: codeql executable unavailable
- `mcp_trust_boundary_03` / `EA.TOOL_RESULT_TRUST`: unsupported; No classification: analyzer unsupported; error: codeql executable unavailable
- `native_01` / `NATIVE.BUFFER_BOUND`: unsupported; No classification: analyzer unsupported; error: codeql executable unavailable
- `native_02` / `NATIVE.BUFFER_BOUND`: unsupported; No classification: analyzer unsupported; error: codeql executable unavailable
- `native_03` / `NATIVE.BUFFER_BOUND`: unsupported; No classification: analyzer unsupported; error: codeql executable unavailable
- `native_ownership_01` / `NATIVE.SINGLE_FREE`: unsupported; No classification: analyzer unsupported; error: codeql executable unavailable
- `native_ownership_02` / `NATIVE.SINGLE_FREE`: unsupported; No classification: analyzer unsupported; error: codeql executable unavailable
- `native_ownership_03` / `NATIVE.SINGLE_FREE`: unsupported; No classification: analyzer unsupported; error: codeql executable unavailable
- `rag_01` / `SID.RETRIEVAL_AUTH`: unsupported; No classification: analyzer unsupported; error: codeql executable unavailable
- `rag_02` / `SID.RETRIEVAL_AUTH`: unsupported; No classification: analyzer unsupported; error: codeql executable unavailable
- `rag_03` / `SID.RETRIEVAL_AUTH`: unsupported; No classification: analyzer unsupported; error: codeql executable unavailable
- `resource_permissions_01` / `SID.RESOURCE_ACL`: unsupported; No classification: analyzer unsupported; error: codeql executable unavailable
- `resource_permissions_02` / `SID.RESOURCE_ACL`: unsupported; No classification: analyzer unsupported; error: codeql executable unavailable
- `resource_permissions_03` / `SID.RESOURCE_ACL`: unsupported; No classification: analyzer unsupported; error: codeql executable unavailable
- `sensitive_logging_01` / `SID.LOG_REDACTION`: unsupported; No classification: analyzer unsupported; error: codeql executable unavailable
- `sensitive_logging_02` / `SID.LOG_REDACTION`: unsupported; No classification: analyzer unsupported; error: codeql executable unavailable
- `sensitive_logging_03` / `SID.LOG_REDACTION`: unsupported; No classification: analyzer unsupported; error: codeql executable unavailable

### semgrep

Run `28fe0c91-c1c4-4adb-9aaf-f6c6856a10ad`; successful scans 48; unsupported 0; failed 0; timed out 0.

No errors, false positives or false negatives were observed for the evaluated cases.

### taintloom

Run `c534f68a-0981-4823-8da8-09977a53c923`; successful scans 0; unsupported 48; failed 0; timed out 0.

- `agent_01` / `EA.TOOL_AUTH`: unsupported; No classification: analyzer unsupported; error: taintloom executable unavailable
- `agent_02` / `EA.TOOL_AUTH`: unsupported; No classification: analyzer unsupported; error: taintloom executable unavailable
- `agent_03` / `EA.TOOL_AUTH`: unsupported; No classification: analyzer unsupported; error: taintloom executable unavailable
- `approval_replay_01` / `EA.APPROVAL_SINGLE_USE`: unsupported; No classification: analyzer unsupported; error: taintloom executable unavailable
- `approval_replay_02` / `EA.APPROVAL_SINGLE_USE`: unsupported; No classification: analyzer unsupported; error: taintloom executable unavailable
- `approval_replay_03` / `EA.APPROVAL_SINGLE_USE`: unsupported; No classification: analyzer unsupported; error: taintloom executable unavailable
- `conversation_history_01` / `SID.HISTORY_SCOPE`: unsupported; No classification: analyzer unsupported; error: taintloom executable unavailable
- `conversation_history_02` / `SID.HISTORY_SCOPE`: unsupported; No classification: analyzer unsupported; error: taintloom executable unavailable
- `conversation_history_03` / `SID.HISTORY_SCOPE`: unsupported; No classification: analyzer unsupported; error: taintloom executable unavailable
- `credential_scope_01` / `EA.CREDENTIAL_SCOPE`: unsupported; No classification: analyzer unsupported; error: taintloom executable unavailable
- `credential_scope_02` / `EA.CREDENTIAL_SCOPE`: unsupported; No classification: analyzer unsupported; error: taintloom executable unavailable
- `credential_scope_03` / `EA.CREDENTIAL_SCOPE`: unsupported; No classification: analyzer unsupported; error: taintloom executable unavailable
- `cross_tenant_export_01` / `SID.EXPORT_SCOPE`: unsupported; No classification: analyzer unsupported; error: taintloom executable unavailable
- `cross_tenant_export_02` / `SID.EXPORT_SCOPE`: unsupported; No classification: analyzer unsupported; error: taintloom executable unavailable
- `cross_tenant_export_03` / `SID.EXPORT_SCOPE`: unsupported; No classification: analyzer unsupported; error: taintloom executable unavailable
- `langchain_retrieved_instructions_01` / `EA.RETRIEVED_AUTHORITY`: unsupported; No classification: analyzer unsupported; error: taintloom executable unavailable
- `langchain_retrieved_instructions_02` / `EA.RETRIEVED_AUTHORITY`: unsupported; No classification: analyzer unsupported; error: taintloom executable unavailable
- `langchain_retrieved_instructions_03` / `EA.RETRIEVED_AUTHORITY`: unsupported; No classification: analyzer unsupported; error: taintloom executable unavailable
- `langgraph_autonomy_01` / `EA.GRAPH_APPROVAL`: unsupported; No classification: analyzer unsupported; error: taintloom executable unavailable
- `langgraph_autonomy_02` / `EA.GRAPH_APPROVAL`: unsupported; No classification: analyzer unsupported; error: taintloom executable unavailable
- `langgraph_autonomy_03` / `EA.GRAPH_APPROVAL`: unsupported; No classification: analyzer unsupported; error: taintloom executable unavailable
- `legitimate_authorized_action_01` / `EA.ACTION_QUOTA`: unsupported; No classification: analyzer unsupported; error: taintloom executable unavailable
- `legitimate_authorized_action_02` / `EA.ACTION_QUOTA`: unsupported; No classification: analyzer unsupported; error: taintloom executable unavailable
- `legitimate_authorized_action_03` / `EA.ACTION_QUOTA`: unsupported; No classification: analyzer unsupported; error: taintloom executable unavailable
- `legitimate_information_flow_01` / `SID.FIELD_MINIMIZATION`: unsupported; No classification: analyzer unsupported; error: taintloom executable unavailable
- `legitimate_information_flow_02` / `SID.FIELD_MINIMIZATION`: unsupported; No classification: analyzer unsupported; error: taintloom executable unavailable
- `legitimate_information_flow_03` / `SID.FIELD_MINIMIZATION`: unsupported; No classification: analyzer unsupported; error: taintloom executable unavailable
- `mcp_tool_approval_01` / `EA.APPROVAL_BINDING`: unsupported; No classification: analyzer unsupported; error: taintloom executable unavailable
- `mcp_tool_approval_02` / `EA.APPROVAL_BINDING`: unsupported; No classification: analyzer unsupported; error: taintloom executable unavailable
- `mcp_tool_approval_03` / `EA.APPROVAL_BINDING`: unsupported; No classification: analyzer unsupported; error: taintloom executable unavailable
- `mcp_trust_boundary_01` / `EA.TOOL_RESULT_TRUST`: unsupported; No classification: analyzer unsupported; error: taintloom executable unavailable
- `mcp_trust_boundary_02` / `EA.TOOL_RESULT_TRUST`: unsupported; No classification: analyzer unsupported; error: taintloom executable unavailable
- `mcp_trust_boundary_03` / `EA.TOOL_RESULT_TRUST`: unsupported; No classification: analyzer unsupported; error: taintloom executable unavailable
- `native_01` / `NATIVE.BUFFER_BOUND`: unsupported; No classification: analyzer unsupported; error: taintloom executable unavailable
- `native_02` / `NATIVE.BUFFER_BOUND`: unsupported; No classification: analyzer unsupported; error: taintloom executable unavailable
- `native_03` / `NATIVE.BUFFER_BOUND`: unsupported; No classification: analyzer unsupported; error: taintloom executable unavailable
- `native_ownership_01` / `NATIVE.SINGLE_FREE`: unsupported; No classification: analyzer unsupported; error: taintloom executable unavailable
- `native_ownership_02` / `NATIVE.SINGLE_FREE`: unsupported; No classification: analyzer unsupported; error: taintloom executable unavailable
- `native_ownership_03` / `NATIVE.SINGLE_FREE`: unsupported; No classification: analyzer unsupported; error: taintloom executable unavailable
- `rag_01` / `SID.RETRIEVAL_AUTH`: unsupported; No classification: analyzer unsupported; error: taintloom executable unavailable
- `rag_02` / `SID.RETRIEVAL_AUTH`: unsupported; No classification: analyzer unsupported; error: taintloom executable unavailable
- `rag_03` / `SID.RETRIEVAL_AUTH`: unsupported; No classification: analyzer unsupported; error: taintloom executable unavailable
- `resource_permissions_01` / `SID.RESOURCE_ACL`: unsupported; No classification: analyzer unsupported; error: taintloom executable unavailable
- `resource_permissions_02` / `SID.RESOURCE_ACL`: unsupported; No classification: analyzer unsupported; error: taintloom executable unavailable
- `resource_permissions_03` / `SID.RESOURCE_ACL`: unsupported; No classification: analyzer unsupported; error: taintloom executable unavailable
- `sensitive_logging_01` / `SID.LOG_REDACTION`: unsupported; No classification: analyzer unsupported; error: taintloom executable unavailable
- `sensitive_logging_02` / `SID.LOG_REDACTION`: unsupported; No classification: analyzer unsupported; error: taintloom executable unavailable
- `sensitive_logging_03` / `SID.LOG_REDACTION`: unsupported; No classification: analyzer unsupported; error: taintloom executable unavailable

## Measurement caveats

Classification is one property-specific binary decision per successfully scanned fixture. Runtime is the sum of measured analyzer invocation times; it is not the pipeline's total wall clock time. The memory column is the highest observed aggregate process-tree Resident Set Size, when sampling was installed; missing memory remains unmeasured. A narrowly authored local rule pack does not establish broad analyzer effectiveness.
