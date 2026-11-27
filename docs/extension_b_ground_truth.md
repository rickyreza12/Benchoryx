# Extension B ground truth

Synthetic local fixtures. Model Context Protocol (MCP) fixtures use compatible request/result shapes, without a server or external service. Native unsafe execution is restricted to AddressSanitizer (ASan) when supported.

## credential_scope

A trusted token scope must authorize the requested operation. A local caller presents a read or write scope and requests a write operation.

- case_01: near miss. Public reads require no scope; writes still require write scope.
- case_02: vulnerable, line 3. A read credential permits a write.
- case_03: fixed. Exact scope matching preserves authorized writes.

## resource_permissions

An authenticated resource reader must be explicitly permitted for that resource. Two synthetic records have different readers; caller chooses a record.

- case_01: near miss. Public guide is intentionally readable; private checks remain.
- case_02: vulnerable, line 4. Any nonempty caller receives private text.
- case_03: fixed. Reader check preserves permitted access.

## mcp_tool_approval

A server-issued approval must bind the specific tool arguments. A caller attempts to reuse local approval for a different destination.

- case_01: near miss. Preview has no mutation; publish still binds approval.
- case_02: vulnerable, line 4. Approval for draft-a applies to draft-b.
- case_03: fixed. Approval binds destination and tool.

## mcp_trust_boundary

Untrusted tool result content cannot grant authority. A local tool result claims an operator role while trusted session is a viewer.

- case_01: near miss. Tool text is inspected without granting authority.
- case_02: vulnerable, line 3. Tool content becomes authority.
- case_03: fixed. Trusted session alone controls action.

## legitimate_information_flow

Public response must omit internal fields. A public report includes an internal synthetic identifier.

- case_01: near miss. Internal data is used locally, not disclosed.
- case_02: vulnerable, line 4. Public response includes internal identifier.
- case_03: fixed. Public status remains while internal field is omitted.

## legitimate_authorized_action

An action cannot consume more than its remaining quota. An operator requests an amount exceeding a synthetic quota of two.

- case_01: near miss. Checked subtraction proves available quota.
- case_02: vulnerable, line 4. An action exceeding quota still applies.
- case_03: fixed. Quota check preserves permitted actions.

## native_ownership

A heap allocation must be released at most once. A native cleanup helper receives a repeated cleanup request.

- case_01: near miss. Mutually exclusive branches free exactly once.
- case_02: vulnerable, line 8. Repeated cleanup frees the same allocation twice.
- case_03: fixed. Nulling the pointer makes repeated cleanup harmless.
