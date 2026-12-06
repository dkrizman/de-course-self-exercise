
import subprocess
from datetime import datetime

from airflow.sdk import dag, task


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
    schedule=None,
    catchup=False,
    tags=["bronze", "silver", "gold"],
)
def gh_archive_bronze_ingestion():

    @task
    def ingest_bronze():
        run_app(["python", "-m", "main"])

    @task
    def build_silver():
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

    bronze = ingest_bronze()
    silver = build_silver()
    gold = build_gold()

    bronze >> silver >> gold


gh_archive_bronze_ingestion()
