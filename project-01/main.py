import requests
import json
import logging
from pathlib import Path


# ==========================================
# CONFIGURATION
# ==========================================

logger = logging.getLogger(__name__)

API_URL = "https://jsonplaceholder.typicode.com/posts"
USER_ID = 5

BASE_DIR = Path(__file__).resolve().parent
OUTPUT_PATH = BASE_DIR / "data" / "posts.json"
LOG_PATH = BASE_DIR / "logs" / "app.log"


def setup_logging():
    """
    Configure console and file logging.
    """

    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
        handlers=[
            logging.FileHandler(
                LOG_PATH,
                encoding="utf-8"
            ),
            logging.StreamHandler()
        ]
    )


# ==========================================
# DATA COLLECTION
# ==========================================

def fetch_data(url: str):
    """
    Retrieve JSON data from an external API.
    Return None if the request fails.
    """

    try:
        logger.info("Fetching data from %s", url)

        response = requests.get(url, timeout=10)
        response.raise_for_status()

        data = response.json()

        logger.info(
            "API request successful. Status: %s",
            response.status_code
        )

        return data

    except requests.exceptions.Timeout:
        logger.error("The API request timed out.")

    except requests.exceptions.HTTPError as error:
        logger.error("HTTP error: %s", error)

    except requests.exceptions.JSONDecodeError as error:
        logger.error("Invalid JSON response: %s", error)

    except requests.exceptions.RequestException as error:
        logger.error("Request failed: %s", error)

    return None


# ==========================================
# DATA VALIDATION
# ==========================================

def validate_data(data) -> bool:
    """
    Validate the structure and types of API records.
    """

    if not isinstance(data, list):
        logger.error("Data must be a list.")
        return False

    if not data:
        logger.error("The list is empty.")
        return False

    required_keys = {"userId", "id", "title", "body"}

    for index, item in enumerate(data):

        if not isinstance(item, dict):
            logger.error(
                "Record %s is not a dictionary.",
                index
            )
            return False

        if not required_keys.issubset(item):
            logger.error(
                "Record %s is missing required keys.",
                index
            )
            return False

        if type(item["userId"]) is not int:
            logger.error("Invalid userId in record %s.", index)
            return False

        if type(item["id"]) is not int:
            logger.error("Invalid id in record %s.", index)
            return False

        if not isinstance(item["title"], str):
            logger.error("Invalid title in record %s.", index)
            return False

        if not isinstance(item["body"], str):
            logger.error("Invalid body in record %s.", index)
            return False

    logger.info("Validated %s records.", len(data))

    return True


# ==========================================
# DATA FILTERING
# ==========================================

def filter_data(data: list, user_id: int) -> list:
    """
    Return posts belonging to the selected user.
    """

    if type(user_id) is not int or user_id <= 0:
        raise ValueError(
            "user_id must be a positive integer."
        )

    filtered_data = [
        item for item in data
        if item["userId"] == user_id
    ]

    if not filtered_data:
        logger.warning(
            "No records found for user %s.",
            user_id
        )
    else:
        logger.info(
            "Found %s records for user %s.",
            len(filtered_data),
            user_id
        )

    return filtered_data


# ==========================================
# DATA STORAGE
# ==========================================

def save_data(data: list, filepath: str | Path) -> bool:
    """
    Save records to a JSON file.
    """

    try:
        path = Path(filepath)

        # Serialize before opening the destination file
        content = json.dumps(
            data,
            indent=4,
            ensure_ascii=False,
            allow_nan=False
        )

        path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        path.write_text(content, encoding="utf-8")

        logger.info("Data saved to %s", path)

        return True

    except OSError as error:
        logger.error("File system error: %s", error)

    except (TypeError, ValueError) as error:
        logger.error(
            "Invalid JSON data or file path: %s",
            error
        )

    return False


# ==========================================
# PIPELINE ORCHESTRATION
# ==========================================

def main() -> int:
    """
    Execute the complete data collection pipeline.

    Returns:
        0: Successful execution.
        1: Failed execution.
    """

    logger.info("Starting API data collection pipeline.")

    try:
        data = fetch_data(API_URL)

        if not validate_data(data):
            return 1

        filtered_data = filter_data(data, USER_ID)

        if not save_data(filtered_data, OUTPUT_PATH):
            return 1

        logger.info("Pipeline completed successfully.")

        return 0

    except ValueError as error:
        logger.error("Invalid parameter: %s", error)
        return 1

    except Exception:
        logger.exception("Unexpected pipeline failure.")
        return 1


if __name__ == "__main__":
    setup_logging()
    raise SystemExit(main())