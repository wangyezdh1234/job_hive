import time
import uuid
import pickle
from typing import Any, Optional
import redis
from .task import Task
from .group import Group
from .pipeline import Pipeline


class Worker:
    def __init__(self, redis_client: redis.Redis, queue_name: str = 'job_hive:queue'):
        self.redis_client = redis_client
        self.queue_name = queue_name
        self.result_queue = f'{queue_name}:results'
        self.worker_id = str(uuid.uuid4())
        self.running = False

    def enqueue_task(self, task: Task, *args, **kwargs) -> str:
        job_id = str(uuid.uuid4())
        job_data = {
            'id': job_id,
            'type': 'task',
            'task': task.serialize(),
            'args': pickle.dumps(args),
            'kwargs': pickle.dumps(kwargs)
        }
        self.redis_client.lpush(self.queue_name, pickle.dumps(job_data))
        return job_id

    def enqueue_group(self, group: Group, *args, **kwargs) -> str:
        job_id = str(uuid.uuid4())
        job_data = {
            'id': job_id,
            'type': 'group',
            'group': group.serialize(),
            'args': pickle.dumps(args),
            'kwargs': pickle.dumps(kwargs)
        }
        self.redis_client.lpush(self.queue_name, pickle.dumps(job_data))
        return job_id

    def enqueue_pipeline(self, pipeline: Pipeline, *args, **kwargs) -> str:
        job_id = str(uuid.uuid4())
        job_data = {
            'id': job_id,
            'type': 'pipeline',
            'pipeline': pipeline.serialize(),
            'args': pickle.dumps(args),
            'kwargs': pickle.dumps(kwargs)
        }
        self.redis_client.lpush(self.queue_name, pickle.dumps(job_data))
        return job_id

    def process_task(self, job_data: dict) -> Any:
        task = Task.deserialize(job_data['task'])
        args = pickle.loads(job_data['args'])
        kwargs = pickle.loads(job_data['kwargs'])
        return task.execute(*args, **kwargs)

    def process_group(self, job_data: dict) -> Any:
        group = Group.deserialize(job_data['group'])
        args = pickle.loads(job_data['args'])
        kwargs = pickle.loads(job_data['kwargs'])
        return group.execute(*args, **kwargs)

    def process_pipeline(self, job_data: dict) -> Any:
        pipeline = Pipeline.deserialize(job_data['pipeline'])
        args = pickle.loads(job_data['args'])
        kwargs = pickle.loads(job_data['kwargs'])
        return pipeline.execute(*args, **kwargs)

    def save_result(self, job_id: str, result: Any) -> None:
        self.redis_client.hset(self.result_queue, job_id, pickle.dumps(result))

    def get_result(self, job_id: str, timeout: int = 30) -> Optional[Any]:
        start_time = time.time()
        while time.time() - start_time < timeout:
            result_data = self.redis_client.hget(self.result_queue, job_id)
            if result_data:
                self.redis_client.hdel(self.result_queue, job_id)
                return pickle.loads(result_data)
            time.sleep(0.1)
        return None

    def process_job(self, job_data: bytes) -> None:
        job = pickle.loads(job_data)
        job_id = job['id']
        job_type = job['type']

        try:
            if job_type == 'task':
                result = self.process_task(job)
            elif job_type == 'group':
                result = self.process_group(job)
            elif job_type == 'pipeline':
                result = self.process_pipeline(job)
            else:
                raise ValueError(f"Unknown job type: {job_type}")

            self.save_result(job_id, result)
        except Exception as e:
            self.save_result(job_id, {'error': str(e)})

    def start(self, poll_interval: float = 1.0) -> None:
        self.running = True
        print(f"Worker {self.worker_id} started...")
        
        while self.running:
            job_data = self.redis_client.brpop(self.queue_name, timeout=poll_interval)
            if job_data:
                _, data = job_data
                self.process_job(data)

    def stop(self) -> None:
        self.running = False
        print(f"Worker {self.worker_id} stopped...")

    def __repr__(self) -> str:
        return f"Worker(id='{self.worker_id}', queue='{self.queue_name}')"