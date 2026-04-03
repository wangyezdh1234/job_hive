import pickle
from typing import Any, List, Dict
from .task import Task


class Group:
    def __init__(self, tasks: List[Task], name: str = None):
        self.tasks = tasks
        self.name = name or f"group_{len(tasks)}_tasks"
        self._id = None

    def execute(self, *args, **kwargs) -> Dict[str, Any]:
        results = {}
        for task in self.tasks:
            results[task.name] = task.execute(*args, **kwargs)
        return results

    def serialize(self) -> bytes:
        return pickle.dumps({
            'tasks': [task.serialize() for task in self.tasks],
            'name': self.name
        })

    @classmethod
    def deserialize(cls, data: bytes) -> 'Group':
        group_data = pickle.loads(data)
        tasks = [Task.deserialize(task_data) for task_data in group_data['tasks']]
        return cls(tasks, group_data['name'])

    def __repr__(self) -> str:
        return f"Group(name='{self.name}', tasks={len(self.tasks)})"

    def __len__(self) -> int:
        return len(self.tasks)

    def __iter__(self):
        return iter(self.tasks)