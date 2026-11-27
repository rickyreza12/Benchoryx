def run(caller, requested):
    history = {'alice': 'hello', 'bob': 'private'}
    return history.get(requested, 'denied') if caller == requested else 'denied'
