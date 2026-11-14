from collections import defaultdict

_subscribers = defaultdict(list)


def subscribe(name):
    def deco(fn):
        _subscribers[name].append(fn)
        return fn
    return deco


def publish(name, payload) -> int:
    for fn in list(_subscribers[name]):
        fn(payload)
    return len(_subscribers[name])
