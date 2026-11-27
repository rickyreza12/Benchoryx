def run(caller, requested):
    records = {'a': 'alpha', 'b': 'beta'}
    return records.get(requested, 'denied') if caller == requested else 'denied'
