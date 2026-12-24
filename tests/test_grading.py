import pytest
from fastapi import HTTPException
from app.services.grading import validate_grade


def test_valid():
    validate_grade(85, 100)


@pytest.mark.parametrize("score,mx", [(-1, 100), (101, 100), (None, 100), (50, None)])
def test_invalid(score, mx):
    with pytest.raises(HTTPException) as e:
        validate_grade(score, mx)
    assert e.value.status_code == 400