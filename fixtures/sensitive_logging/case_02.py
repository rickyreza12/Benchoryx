def run(kind, value):
    return 'event:' + ('[redacted]' if kind == 'secret' else value)
