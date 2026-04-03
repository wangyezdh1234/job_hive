import pickle
from typing import Any, List
from .task import Task


class Pipeline:
    def __init__(self, tasks: List[Task], name: str = None):
        if not tasks:
            raise ValueError("Pipeline must contain at least one task")
        self.tasks = tasks
        self.name = name or f"pipeline_{len(tasks)}_tasks"
        self._id = None

    def execute(self, *args, **kwargs) -> Any:
        result = None
        for i, task in enumerate(self.tasks):
            if i == 0:
                result = task.execute(*args, **kwargs)
            else:
                result = task.execute(result)
        return result

    def serialize(self) -> bytes:
        return pickle.dumps({
            'tasks': [task.serialize() for task in self.tasks],
            'name': self.name
        })

    @classmethod
    def deserialize(cls, data: bytes) -> 'Pipeline':
        pipeline_data = pickle.loads(data)
        tasks = [Task.deserialize(task_data) for task_data in pipeline_data['tasks']]
        return cls(tasks, pipeline_data['name'])

    def __repr__(self) -> str:
        return f"Pipeline(name='{self.name}', tasks={len(self.tasks)})"

    def __len__(self) -> int:
        return len(self.tasks)

    def __iter__(self):
        return iter(self.tasks)