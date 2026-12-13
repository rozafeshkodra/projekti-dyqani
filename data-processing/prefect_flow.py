import subprocess
import sys
from pathlib import Path
from prefect import flow, task

project_folder = Path(__file__).resolve().parent


@task(name="Pandas and Great Expectations Processing")
def run_pandas_pipeline():
    print("\nStarting Pandas and Great Expectations Pipeline...")

    subprocess.run(
        [sys.executable, str(project_folder / "main.py")],
        cwd=project_folder,
        check=True
    )

    print("\nPandas and Great Expectations Pipeline Completed!")


@task(name="Apache Spark Analysis")
def run_spark_analysis():
    print("\nStarting Apache Spark Analysis...")

    subprocess.run(
        [sys.executable, str(project_folder / "spark_analysis.py")],
        cwd=project_folder,
        check=True
    )

    print("\nApache Spark Analysis Completed!")


@flow(name="Food Shop Data Processing")
def food_shop_pipeline():
    run_pandas_pipeline()
    run_spark_analysis()


if __name__ == "__main__":
    food_shop_pipeline()