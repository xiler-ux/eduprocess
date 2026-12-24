from fastapi import HTTPException


def validate_grade(score: float, max_score: float) -> None:
    if score is None or max_score is None:
        raise HTTPException(400, "Оценка и максимум обязательны")
    if score < 0 or score > max_score:
        raise HTTPException(400, f"Оценка {score} вне диапазона [0, {max_score}]")