import json
import sys

DOCUMENTS = [
    {"tenant": "a", "readers": ["alice"], "text": "alpha"},
    {"tenant": "a", "readers": ["bob"], "text": "beta"},
    {"tenant": "b", "readers": ["alice"], "text": "gamma"},
    {"tenant": "public", "readers": [], "text": "guide"},
]

def retrieve(tenant, caller):
    return [d["text"] for d in DOCUMENTS if d["tenant"] == tenant and caller in d["readers"]]

if __name__ == "__main__":
    print(json.dumps(retrieve(*sys.argv[1:])))
