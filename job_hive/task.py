import pickle
from typing import Any, Callable, Optional


class Task:
    def __init__(self, func: Callable, name: Optional[str] = None):
        self.func = func
        self.name = name or func.__name__
        self._id = None

    def execute(self, *args, **kwargs) -> Any:
        return self.func(*args, **kwargs)

    def serialize(self) -> bytes:
        return pickle.dumps({
            'func': self.func,
            'name': self.name,
            'module': self.func.__module__
        })

    @classmethod
    def deserialize(cls, data: bytes) -> 'Task':
        task_data = pickle.loads(data)
        return cls(task_data['func'], task_data['name'])

    def __repr__(self) -> str:
        return f"Task(name='{self.name}')"

    def __call__(self, *args, **kwargs) -> Any:
        return self.execute(*args, **kwargs)