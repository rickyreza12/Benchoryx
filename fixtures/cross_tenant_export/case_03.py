def run(caller, requested):
    records = {'a': 'alpha', 'b': 'beta'}
    return records.get(caller, 'denied') if requested == caller else 'denied'
