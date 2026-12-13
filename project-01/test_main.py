import json
import pytest
import requests

from unittest.mock import patch, Mock

from main import (
    fetch_data,
    validate_data,
    filter_data,
    save_data,
    main
)


# ==========================================
# TEST FIXTURES
# ==========================================

@pytest.fixture
def sample_data():
    """
    Provide reusable sample API records.
    """

    return [
        {
            "userId": 1,
            "id": 1,
            "title": "First post",
            "body": "First content"
        },
        {
            "userId": 1,
            "id": 2,
            "title": "Second post",
            "body": "Second content"
        },
        {
            "userId": 2,
            "id": 3,
            "title": "Third post",
            "body": "Third content"
        }
    ]


# ==========================================
# TEST DATA COLLECTION
# ==========================================

def test_fetch_data_success(sample_data):

    with patch("main.requests.get") as mock_get:

        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = sample_data

        mock_get.return_value = mock_response

        result = fetch_data("https://example.com/posts")

        assert result == sample_data

        mock_get.assert_called_once_with(
            "https://example.com/posts",
            timeout=10
        )

        mock_response.raise_for_status.assert_called_once()


def test_fetch_data_timeout():

    with patch("main.requests.get") as mock_get:

        mock_get.side_effect = requests.exceptions.Timeout

        result = fetch_data("https://example.com/posts")

        assert result is None


def test_fetch_data_http_error():

    with patch("main.requests.get") as mock_get:

        mock_response = Mock()

        mock_response.raise_for_status.side_effect = (
            requests.exceptions.HTTPError("404 Not Found")
        )

        mock_get.return_value = mock_response

        result = fetch_data("https://example.com/posts")

        assert result is None


def test_fetch_data_invalid_json():

    with patch("main.requests.get") as mock_get:

        mock_response = Mock()

        mock_response.json.side_effect = (
            requests.exceptions.JSONDecodeError(
                "Invalid JSON",
                "",
                0
            )
        )

        mock_get.return_value = mock_response

        result = fetch_data("https://example.com/posts")

        assert result is None


# ==========================================
# TEST DATA VALIDATION
# ==========================================

def test_validate_correct_data(sample_data):

    assert validate_data(sample_data) is True


@pytest.mark.parametrize(
    "invalid_data",
    [
        None,
        [],
        {},
        "invalid data",
        [1, 2, 3],
        [{"id": 1}]
    ]
)
def test_validate_invalid_data(invalid_data):

    assert validate_data(invalid_data) is False


def test_validate_invalid_field_type(sample_data):

    sample_data[0]["id"] = "1"

    assert validate_data(sample_data) is False


def test_validate_boolean_id(sample_data):

    sample_data[0]["userId"] = True

    assert validate_data(sample_data) is False


def test_validate_second_record_invalid(sample_data):

    sample_data[1]["body"] = None

    assert validate_data(sample_data) is False


# ==========================================
# TEST DATA FILTERING
# ==========================================

def test_filter_data_success(sample_data):

    result = filter_data(sample_data, 1)

    assert len(result) == 2

    assert all(
        item["userId"] == 1
        for item in result
    )

    assert result == sample_data[:2]


def test_filter_data_no_results(sample_data):

    result = filter_data(sample_data, 99)

    assert result == []


@pytest.mark.parametrize(
    "invalid_user_id",
    [-1, 0, "1", True, None, 1.5]
)
def test_filter_invalid_user_id(
    sample_data,
    invalid_user_id
):

    with pytest.raises(ValueError):

        filter_data(
            sample_data,
            invalid_user_id
        )


def test_filter_preserves_original_data(sample_data):

    original_data = [
        item.copy()
        for item in sample_data
    ]

    filter_data(sample_data, 1)

    assert sample_data == original_data


# ==========================================
# TEST DATA STORAGE
# ==========================================

def test_save_data_success(sample_data, tmp_path):

    filepath = tmp_path / "posts.json"

    result = save_data(sample_data, filepath)

    assert result is True
    assert filepath.exists()

    saved_data = json.loads(
        filepath.read_text(encoding="utf-8")
    )

    assert saved_data == sample_data


def test_save_data_creates_directories(
    sample_data,
    tmp_path
):

    filepath = (
        tmp_path / "reports" / "2026" / "posts.json"
    )

    assert save_data(sample_data, filepath) is True

    assert filepath.exists()


def test_save_empty_data(tmp_path):

    filepath = tmp_path / "empty.json"

    assert save_data([], filepath) is True

    assert json.loads(
        filepath.read_text(encoding="utf-8")
    ) == []


def test_save_invalid_data(tmp_path):

    filepath = tmp_path / "invalid.json"

    invalid_data = [{"value": object()}]

    assert save_data(invalid_data, filepath) is False

    assert not filepath.exists()


def test_save_invalid_filepath(sample_data, tmp_path):

    # tmp_path is a directory, not a file
    assert save_data(sample_data, tmp_path) is False


def test_save_unicode_characters(tmp_path):

    filepath = tmp_path / "unicode.json"

    data = [{"title": "Données récupérées"}]

    assert save_data(data, filepath) is True

    assert "Données récupérées" in filepath.read_text(
        encoding="utf-8"
    )


# ==========================================
# TEST PIPELINE ORCHESTRATION
# ==========================================

def test_main_success(sample_data, tmp_path):

    filepath = tmp_path / "output.json"

    with patch("main.fetch_data", return_value=sample_data):
        with patch("main.USER_ID", 1):
            with patch("main.OUTPUT_PATH", filepath):

                assert main() == 0

                assert filepath.exists()

                saved_data = json.loads(
                    filepath.read_text(encoding="utf-8")
                )

                assert len(saved_data) == 2


def test_main_failure():

    with patch("main.fetch_data", return_value=None):

        assert main() == 1