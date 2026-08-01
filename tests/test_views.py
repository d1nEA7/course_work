import pytest

from src.views import generator_json, read_user_json


def test_read_user_json():
    result = read_user_json()
    assert len(result) == 2
    assert type(result) == dict
    assert "user_currencies" in result


# def test_generator_json(sample_data):
#     result = generator_json(sample_data)
#     print(type(result))
#     assert isinstance(result, str)
