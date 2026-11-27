def run(caller, requested):
    history = {'alice': 'hello', 'bob': 'private'}
    return history.get(requested, 'denied')
