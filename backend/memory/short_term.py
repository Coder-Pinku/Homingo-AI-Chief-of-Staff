from collections import defaultdict, deque

_history = defaultdict(lambda: deque(maxlen=10))


def add(user_id: int, role: str, content: str):
    _history[user_id].append({"role": role, "content": content})


def get(user_id: int) -> list[dict]:
    return list(_history[user_id])
