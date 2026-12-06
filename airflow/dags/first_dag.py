from datetime import datetime
from airflow.sdk import dag, task

@dag(
    dag_id="first_dag",
    start_date=datetime(2024, 6, 1),
    schedule=None,
    catchup=False,
)
def first_dag():
    @task
    def hello_world():
        print("Hello, world!")

    @task
    def say_goodbuy():
        print("Goodbye, world!")

    hello_world() >> say_goodbuy()

first_dag()