import redis
from job_hive import Worker


def start_worker():
    redis_client = redis.Redis(host='localhost', port=6379, db=0)
    worker = Worker(redis_client, 'job_hive:queue')
    
    try:
        worker.start(poll_interval=1.0)
    except KeyboardInterrupt:
        worker.stop()


if __name__ == '__main__':
    start_worker()