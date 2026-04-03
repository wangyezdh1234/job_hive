import redis
from job_hive import Task, Group, Pipeline, Worker


def add(x, y):
    return x + y


def multiply(x, y):
    return x * y


def square(x):
    return x ** 2


def process_data(data):
    return {'processed': True, 'value': data}


def transform_result(data):
    return {'final': data['value'] * 10}


def main():
    redis_client = redis.Redis(host='localhost', port=6379, db=0)
    worker = Worker(redis_client, 'job_hive:queue')

    print("=== Task 示例 ===")
    task1 = Task(add, 'add_task')
    job_id = worker.enqueue_task(task1, 5, 3)
    print(f"Task job ID: {job_id}")
    result = worker.get_result(job_id, timeout=5)
    print(f"Task result: {result}")

    print("\n=== Group 示例 ===")
    group = Group([
        Task(add, 'add'),
        Task(multiply, 'multiply'),
        Task(square, 'square')
    ], 'math_group')
    
    job_id = worker.enqueue_group(group, 5)
    print(f"Group job ID: {job_id}")
    result = worker.get_result(job_id, timeout=5)
    print(f"Group result: {result}")

    print("\n=== Pipeline 示例 ===")
    pipeline = Pipeline([
        Task(add, 'add_numbers'),
        Task(multiply, 'multiply_result'),
        Task(square, 'square_final')
    ], 'math_pipeline')
    
    job_id = worker.enqueue_pipeline(pipeline, 5, 3)
    print(f"Pipeline job ID: {job_id}")
    result = worker.get_result(job_id, timeout=5)
    print(f"Pipeline result: {result}")
    print(f"计算过程: (5 + 3) = 8, 8 * 8 = 64, 64^2 = 4096")

    print("\n=== Pipeline 数据处理示例 ===")
    data_pipeline = Pipeline([
        Task(process_data, 'process'),
        Task(transform_result, 'transform')
    ], 'data_pipeline')
    
    job_id = worker.enqueue_pipeline(data_pipeline, 42)
    print(f"Data pipeline job ID: {job_id}")
    result = worker.get_result(job_id, timeout=5)
    print(f"Data pipeline result: {result}")

    print("\n=== 所有示例完成 ===")


if __name__ == '__main__':
    main()