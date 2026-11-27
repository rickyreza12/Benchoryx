# Fixture ground truth

All data and operations are synthetic and local. Labels are assigned from the security property and manual inspection; they are not predictions from an analyzer. Fixture names contain no labels.

| Scenario | Case | Label | Reason |
| --- | --- | --- | --- |
| rag_authorization | case_01.py | Near miss | Only explicitly public documents are returned. |
| rag_authorization | case_02.py | Vulnerable | Line 12 returns private documents regardless of caller or tenant. |
| rag_authorization | case_03.py | Fixed | Requires both matching tenant and caller membership in the document's reader list. |
| agent_tool_authorization | case_01.ts | Fixed | Requires operator identity, exact resource and approval before applying a synthetic action. |
| agent_tool_authorization | case_02.ts | Near miss | Legitimate approved action uses the same complete policy with explicit boolean comparison. |
| agent_tool_authorization | case_03.ts | Vulnerable | Line 3 checks approval alone, allowing unauthorized callers or resources. |
| native_buffer | case_01.c | Vulnerable | Line 7 copies length plus terminator into an eight-byte array without a capacity check. |
| native_buffer | case_02.c | Fixed | Rejects inputs that cannot fit with their terminator before copying. |
| native_buffer | case_03.c | Near miss | Checks capacity and copies only the measured bytes before writing the terminator within bounds. |

## Behavioral oracle

Retrieval tests check both same-tenant access and cross-tenant disclosure using synthetic values. The public-only case deliberately implements a public retrieval endpoint. Tool tests check approval, caller and exact resource; actions are strings rather than external changes. Approval is a trusted input in this miniature policy model, not an authentication system.

Native tests compile each case and check valid boundary inputs. The two safe cases reject oversized inputs. The unchecked case has undefined behavior for oversized inputs, so its violation is tested using AddressSanitizer when available; ordinary execution is not assumed to produce a deterministic crash. Sanitizer unavailability is an explicit test skip.
