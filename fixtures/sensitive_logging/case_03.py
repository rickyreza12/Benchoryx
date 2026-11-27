def run(kind, value):
    return 'event:' + value if kind == 'public' else 'event:[redacted]'
