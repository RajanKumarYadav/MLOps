from src.MLOPs_project_auto_template_exception_and_logging.exception import (
    CustomException,
)
from src.MLOPs_project_auto_template_exception_and_logging.logger import (
    LOG_FILE_PATH,
    logger,
)
from src.MLOPs_project_auto_template_exception_and_logging.pipelines.inference_pipeline import (
    infer,
)
from src.MLOPs_project_auto_template_exception_and_logging.pipelines.training_pipeline import (
    train,
)


def main():
    try:
        example, score = train()
        prediction = infer(example)[0]
        print(f"Accuracy: {score:.3f}")
        print(f"First test prediction: {prediction}")
        print(f"Log: {LOG_FILE_PATH}")
    except Exception as error:
        logger.exception("Training failed")
        raise CustomException(error) from error


if __name__ == "__main__":
    main()
