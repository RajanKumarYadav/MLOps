"""Create missing scaffolding beside this script. Supply diabetes.csv separately."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FILES = [
    "requirements.txt",
    "Dockerfile",
    ".dockerignore",
    "src/__init__.py",
    "src/MLOPs_project_auto_template_exception_and_logging/__init__.py",
    "src/MLOPs_project_auto_template_exception_and_logging/components/__init__.py",
    "src/MLOPs_project_auto_template_exception_and_logging/pipelines/__init__.py",
    "src/MLOPs_project_auto_template_exception_and_logging/utils.py",
    "src/MLOPs_project_auto_template_exception_and_logging/logger.py",
    "src/MLOPs_project_auto_template_exception_and_logging/exception.py",
    "src/MLOPs_project_auto_template_exception_and_logging/components/data_ingestion.py",
    "src/MLOPs_project_auto_template_exception_and_logging/components/data_transformation.py",
    "src/MLOPs_project_auto_template_exception_and_logging/components/model_training.py",
    "src/MLOPs_project_auto_template_exception_and_logging/components/model_monitoring.py",
    "src/MLOPs_project_auto_template_exception_and_logging/pipelines/training_pipeline.py",
    "src/MLOPs_project_auto_template_exception_and_logging/pipelines/inference_pipeline.py",
    "main.py",
    "app.py",
    "deployment.yaml",
    "service.yaml",
    "template.py",
    "README.md",
    "src/MLOPs_project_auto_template_exception_and_logging/notebooks/use_case_name.ipynb",
]


def scaffold(root=ROOT):
    for relative in FILES:
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        if path.exists():
            continue
        content = "# TODO implement " + path.name
        if path.suffix == ".ipynb":
            content = json.dumps(
                {"cells": [], "metadata": {}, "nbformat": 4, "nbformat_minor": 5}
            )
        with path.open("x", encoding="utf-8") as stream:
            stream.write(content + "\n")
        print(f"Created {relative}")


if __name__ == "__main__":
    scaffold()
