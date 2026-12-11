
from datetime import datetime

from airflow.sdk import dag, task, get_current_context


@dag(
    dag_id="catchup_demo",
    start_date=datetime(2026, 12, 8, 10, 0),
    schedule="@hourly",
    catchup=True,
    max_active_runs=1,
    tags=["learning"],
)
def catchup_demo():

    @task
    def show_interval():
        context = get_current_context()

        print(f"Logical date: {context['logical_date']}")
        print(f"Interval start: {context['data_interval_start']}")
        print(f"Interval end: {context['data_interval_end']}")

    show_interval()


catchup_demo()


# More advanced orchestration Upcoming

# - TaskGroups
# - Dynamic task mapping
    # Understand dynamic task mapping.
    # Create a small example using your GH Archive project.
    # Map over a list of input windows.
    # Observe the dynamically generated tasks in the Airflow UI.
# - Parameters and DAG run configuration
# - Managing concurrency