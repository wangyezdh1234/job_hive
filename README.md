# Job Hive - 基于Redis的分布式极简任务框架

Job Hive是一个轻量级的基于Redis的分布式任务队列系统，支持单个任务、任务组和任务流水线的执行。

## 功能特性

- **Task**: 单个任务执行
- **Group**: 并行执行多个任务
- **Pipeline**: 顺序执行多个任务，每个任务的输出作为下一个任务的输入

## 安装

```bash
pip install -r requirements.txt
```

## 快速开始

### 1. 启动Redis

确保Redis服务正在运行：

```bash
redis-server
```

### 2. 启动Worker

在一个终端中启动worker：

```bash
python worker_server.py
```

### 3. 使用示例

```python
import redis
from job_hive import Task, Group, Pipeline, Worker

# 创建Redis连接
redis_client = redis.Redis(host='localhost', port=6379, db=0)
worker = Worker(redis_client, 'job_hive:queue')

# 定义任务函数
def add(x, y):
    return x + y

def multiply(x, y):
    return x * y

# Task 示例
task = Task(add, 'add_task')
job_id = worker.enqueue_task(task, 5, 3)
result = worker.get_result(job_id)
print(result)  # 输出: 8

# Group 示例
group = Group([
    Task(add, 'add'),
    Task(multiply, 'multiply')
], 'math_group')

job_id = worker.enqueue_group(group, 5)
result = worker.get_result(job_id)
print(result)  # 输出: {'add': 10, 'multiply': 25}

# Pipeline 示例
pipeline = Pipeline([
    Task(add, 'add_numbers'),
    Task(multiply, 'multiply_result')
], 'math_pipeline')

job_id = worker.enqueue_pipeline(pipeline, 5, 3)
result = worker.get_result(job_id)
print(result)  # 输出: 64 (计算过程: (5+3)=8, 8*8=64)
```

## 核心概念

### Task

Task是最基本的任务单元，包装一个可调用函数。

```python
task = Task(func, name='optional_name')
```

### Group

Group允许并行执行多个任务，所有任务使用相同的输入参数。

```python
group = Group([task1, task2, task3], name='my_group')
```

### Pipeline

Pipeline按顺序执行多个任务，每个任务的输出作为下一个任务的输入。

```python
pipeline = Pipeline([task1, task2, task3], name='my_pipeline')
```

**Pipeline特点：**
- 第一个任务接收原始输入参数
- 后续任务接收前一个任务的输出作为输入
- 返回最后一个任务的输出

## Worker

Worker负责从队列中获取任务并执行。

```python
worker = Worker(redis_client, 'job_hive:queue')

# 启动worker（阻塞模式）
worker.start(poll_interval=1.0)

# 停止worker
worker.stop()
```

## API 文档

### Worker 方法

- `enqueue_task(task, *args, **kwargs)`: 将单个任务加入队列
- `enqueue_group(group, *args, **kwargs)`: 将任务组加入队列
- `enqueue_pipeline(pipeline, *args, **kwargs)`: 将流水线加入队列
- `get_result(job_id, timeout=30)`: 获取任务执行结果
- `start(poll_interval=1.0)`: 启动worker
- `stop()`: 停止worker

## 运行示例

```bash
# 在一个终端启动worker
python worker_server.py

# 在另一个终端运行示例
python example.py
```

## 架构设计

- **Task**: 任务定义和执行
- **Group**: 任务组管理（并行执行）
- **Pipeline**: 任务流水线管理（顺序执行）
- **Worker**: 任务执行器，支持Task、Group和Pipeline

## 注意事项

1. 确保Redis服务正在运行
2. 任务函数必须是可序列化的（使用pickle）
3. Worker会持续运行直到手动停止
4. 结果会存储在Redis中，获取后自动删除

## 许可证

MIT License