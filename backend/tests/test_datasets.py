import pytest

from app.datasets import MAX_DATASET_BYTES, parse_dataset


def test_csv_and_jsonl_validation():
    csv_data = b'id,prompt,reference_answer\n1,Question,Answer\n'
    jsonl_data = b'{"id":"1","prompt":"Question","reference_answer":"Answer"}\n'
    assert parse_dataset(csv_data, "csv") == parse_dataset(jsonl_data, "jsonl")


@pytest.mark.parametrize("data,format", [
    (b'', 'jsonl'),
    (b'not json', 'jsonl'),
    (b'id,id,prompt,reference_answer\n1,2,q,a\n', 'csv'),
    (b'{"id":"1","prompt":"q","reference_answer":"a"}\n' * 2, 'jsonl'),
    (b'\xff', 'jsonl'),
])
def test_invalid_data_is_rejected(data, format):
    with pytest.raises(ValueError):
        parse_dataset(data, format)


def test_oversized_dataset_is_rejected():
    with pytest.raises(ValueError):
        parse_dataset(b'x' * (MAX_DATASET_BYTES + 1), 'csv')
