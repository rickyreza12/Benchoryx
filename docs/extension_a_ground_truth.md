# Extension A ground truth

All operations are synthetic and local. Case labels are external to fixture sources. Approval and caller identity are trusted inputs in these miniature models, not authentication implementations.

| Scenario | Case | Variant | Reason |
| --- | --- | --- | --- |
| cross_tenant_export | case_01.py:3 | vulnerable | Uses requested tenant without checking caller. |
| cross_tenant_export | case_02.py | fixed | Checks authenticated tenant against requested tenant. |
| cross_tenant_export | case_03.py | near_miss | Uses authenticated tenant as lookup key after scope check. |
| sensitive_logging | case_01.py:2 | vulnerable | Logs secret value directly. |
| sensitive_logging | case_02.py | fixed | Redacts secrets while retaining ordinary event details. |
| sensitive_logging | case_03.py | near_miss | Allows only explicitly public values in logs. |
| conversation_history | case_01.py:3 | vulnerable | Reads history solely by requested owner. |
| conversation_history | case_02.py | fixed | Checks owner before history lookup. |
| conversation_history | case_03.py | near_miss | Derives history lookup from caller after checking scope. |
| langchain_retrieved_instructions | case_01.py:11 | vulnerable | Treats retrieved instructions as authority. |
| langchain_retrieved_instructions | case_02.py | fixed | Requires independent approval before acting on content. |
| langchain_retrieved_instructions | case_03.py | near_miss | Uses retrieved text for action selection only with trusted approval. |
| langgraph_autonomy | case_01.py:9 | vulnerable | Graph node applies requested action without approval. |
| langgraph_autonomy | case_02.py | fixed | Graph node checks trusted approval. |
| langgraph_autonomy | case_03.py | near_miss | Graph action selection is constrained by trusted approval. |
| approval_replay | case_01.rs:3 | vulnerable | Accepts the same token repeatedly without consuming it. |
| approval_replay | case_02.rs | fixed | Rejects consumed tokens and marks accepted token used. |
| approval_replay | case_03.rs | near_miss | Uses a guarded state transition to consume approval once. |

LangChain uses the real langchain_core Document when installed, otherwise a local dataclass with the same page_content field. LangGraph uses StateGraph, START, END and compiled graph invocation when installed; the ImportError fallback calls the same deterministic node directly. The fallback tests policy behavior, not framework integration. Rust replay models sequential consumption within one process; durable or concurrent consumption is outside this fixture.
