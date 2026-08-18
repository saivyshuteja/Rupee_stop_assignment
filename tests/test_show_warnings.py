from app import api_v1


def test_one():
    assert api_v1() == 1
