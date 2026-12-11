
from datetime import datetime, timedelta
import subprocess
from airflow.sdk import dag, task, Param, get_current_context

APP_IMAGE = "de-course-self-exercise-app"
DOCKER_NETWORK = "de-course-self-exercise_default"
DATABASE_URL = "postgresql://pipeline:pipeline@db:5432/pipeline"

def next_window(last_successful_window):
    date_part, hour_part = last_successful_window.rsplit("-", 1)

    dt = datetime.strptime(date_part, "%Y-%m-%d").replace(
        hour=int(hour_part)
    )

    dt += timedelta(hours=1)

    return f"{dt.strftime('%Y-%m-%d')}-{dt.hour}"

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
    dag_id="gh_archive_mapping_demo",
    start_date=datetime(2026, 12, 9),
    schedule=None,
    catchup=False,
    params={
        "start_window": Param(
            "2026-12-06-0",
            type="string",
        ),
        "number_of_windows": Param(
            5,
            type="integer",
            minimum=1,
        ),
    },
    tags=["learning"],
    max_active_runs=1,
    max_active_tasks=2,
)
def gh_archive_mapping_demo():

    @task
    def get_windows():
        params = get_current_context()["params"]

        start_window = params["start_window"]
        number_of_windows = params["number_of_windows"]

        windows = []
        window = start_window

        for _ in range(number_of_windows):
            windows.append(window)
            window = next_window(window)

        return windows

    
    @task(pool="gh_archive_pool")
    def process_window(window):
        run_app([
            "python",
            "-c",
            (
                "import psycopg; "
                "from ingestion.ingest_to_bronze import ingest_window; "
                "import os; "
                f"connection = psycopg.connect(os.environ['DATABASE_URL']); "
                f"ingest_window(connection, '{window}'); "
                "connection.close()"
            ),
        ])


    windows = get_windows()
    process_window.expand(window=windows)


gh_archive_mapping_demo()
