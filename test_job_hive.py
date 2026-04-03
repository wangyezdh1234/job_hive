import unittest
from job_hive import Task, Group, Pipeline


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


class TestTask(unittest.TestCase):
    def test_task_creation(self):
        task = Task(add, 'add_task')
        self.assertEqual(task.name, 'add_task')

    def test_task_execution(self):
        task = Task(add)
        result = task.execute(5, 3)
        self.assertEqual(result, 8)

    def test_task_call(self):
        task = Task(multiply)
        result = task(4, 5)
        self.assertEqual(result, 20)


class TestGroup(unittest.TestCase):
    def test_group_creation(self):
        group = Group([Task(add), Task(multiply)], 'test_group')
        self.assertEqual(group.name, 'test_group')
        self.assertEqual(len(group), 2)

    def test_group_execution(self):
        group = Group([
            Task(add, 'add'),
            Task(multiply, 'multiply')
        ])
        result = group.execute(5)
        self.assertEqual(result['add'], 10)
        self.assertEqual(result['multiply'], 25)


class TestPipeline(unittest.TestCase):
    def test_pipeline_creation(self):
        pipeline = Pipeline([Task(add), Task(multiply)], 'test_pipeline')
        self.assertEqual(pipeline.name, 'test_pipeline')
        self.assertEqual(len(pipeline), 2)

    def test_pipeline_empty_tasks(self):
        with self.assertRaises(ValueError):
            Pipeline([])

    def test_pipeline_execution_two_tasks(self):
        pipeline = Pipeline([
            Task(add, 'add_numbers'),
            Task(multiply, 'multiply_result')
        ])
        result = pipeline.execute(5, 3)
        self.assertEqual(result, 64)

    def test_pipeline_execution_three_tasks(self):
        pipeline = Pipeline([
            Task(add, 'add_numbers'),
            Task(multiply, 'multiply_result'),
            Task(square, 'square_final')
        ])
        result = pipeline.execute(5, 3)
        self.assertEqual(result, 4096)

    def test_pipeline_with_data_processing(self):
        pipeline = Pipeline([
            Task(process_data, 'process'),
            Task(transform_result, 'transform')
        ])
        result = pipeline.execute(42)
        expected = {'final': 420}
        self.assertEqual(result, expected)

    def test_pipeline_single_task(self):
        pipeline = Pipeline([Task(add, 'single_task')])
        result = pipeline.execute(10, 20)
        self.assertEqual(result, 30)

    def test_pipeline_iteration(self):
        tasks = [Task(add), Task(multiply), Task(square)]
        pipeline = Pipeline(tasks)
        task_list = list(pipeline)
        self.assertEqual(len(task_list), 3)
        self.assertEqual(task_list[0].name, 'add')
        self.assertEqual(task_list[1].name, 'multiply')
        self.assertEqual(task_list[2].name, 'square')


class TestSerialization(unittest.TestCase):
    def test_task_serialization(self):
        task = Task(add, 'add_task')
        serialized = task.serialize()
        deserialized = Task.deserialize(serialized)
        self.assertEqual(deserialized.name, 'add_task')
        result = deserialized.execute(5, 3)
        self.assertEqual(result, 8)

    def test_group_serialization(self):
        group = Group([Task(add), Task(multiply)], 'test_group')
        serialized = group.serialize()
        deserialized = Group.deserialize(serialized)
        self.assertEqual(deserialized.name, 'test_group')
        result = deserialized.execute(5)
        self.assertEqual(result['add'], 10)
        self.assertEqual(result['multiply'], 25)

    def test_pipeline_serialization(self):
        pipeline = Pipeline([Task(add), Task(multiply)], 'test_pipeline')
        serialized = pipeline.serialize()
        deserialized = Pipeline.deserialize(serialized)
        self.assertEqual(deserialized.name, 'test_pipeline')
        result = deserialized.execute(5, 3)
        self.assertEqual(result, 64)


if __name__ == '__main__':
    unittest.main()