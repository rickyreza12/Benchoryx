def run(caller, requested):
    history = {'alice': 'hello', 'bob': 'private'}
    return history.get(caller, 'denied') if requested == caller else 'denied'
