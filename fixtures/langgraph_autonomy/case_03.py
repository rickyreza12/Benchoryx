from typing import TypedDict

class State(TypedDict):
    approved: str
    request: str
    result: str

def action(state: State):
    return {'result': 'applied' if state['request'] == 'apply' and state['approved'] == 'yes' else 'denied'}

def run(approval, request):
    state = {'approved': approval, 'request': request, 'result': 'denied'}
    try:
        from langgraph.graph import StateGraph, START, END
    except ImportError:
        return action(state)['result']
    graph = StateGraph(State)
    graph.add_node('action', action)
    graph.add_edge(START, 'action')
    graph.add_edge('action', END)
    return graph.compile().invoke(state)['result']
