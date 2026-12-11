
import subprocess
from datetime import datetime, timedelta

from airflow.sdk import dag, task, TaskGroup


APP_IMAGE = "de-course-self-exercise-app"
DOCKER_NETWORK = "de-course-self-exercise_default"
DATABASE_URL = "postgresql://pipeline:pipeline@db:5432/pipeline"

DBT_PROJECT = "/app/dbt/gh_archive_dbt"
DBT_PROFILES = "/app/.dbt"


def run_app(command: list[str]) -> None:
    docker_command = [
        "docker",
        "run",
        "--rm",
        "--network",
        DOCKER_NETWORK,
        "-e",
        f"DATABASE_URL={DATABASE_URL}",
        APP_IMAGE,
        *command,
    ]

    subprocess.run(docker_command, check=True)


@dag(
    dag_id="gh_archive_bronze_ingestion",
    start_date=datetime(2025, 1, 1),
    schedule="@hourly",
    catchup=False,
    default_args={
        "retries": 2,
        "retry_delay": timedelta(minutes=2),
    },
    tags=["bronze", "silver", "gold"],
)
def gh_archive_bronze_ingestion():

    @task
    def ingest_bronze():
        run_app(["python", "-m", "main"])

    def notify_task_failure(context):
        task_instance = context["ti"]

        print("TASK FAILURE NOTIFICATION")
        print(f"DAG: {task_instance.dag_id}")
        print(f"Task: {task_instance.task_id}")
        print(f"Run ID: {task_instance.run_id}")
        print(f"Error: {context.get('exception')}")

    
    with TaskGroup(group_id="transform") as transform:

        @task
        def build_silver(on_failure_callback=notify_task_failure):
            run_app([
                "dbt",
                "run",
                "--project-dir", DBT_PROJECT,
                "--profiles-dir", DBT_PROFILES,
                "--select", "path:models/silver",
            ])

        @task
        def build_gold():
            run_app([
                "dbt",
                "run",
                "--project-dir", DBT_PROJECT,
                "--profiles-dir", DBT_PROFILES,
                "--select", "path:models/gold",
            ])

        silver = build_silver()
        gold = build_gold()

        silver >> gold

    bronze = ingest_bronze()
    bronze >> transform



gh_archive_bronze_ingestion()
