# EduProcess — система автоматизации учебного процесса

REST API для ведения студентов, групп, дисциплин, заданий, оценок,
посещаемости, расчёта задолженностей и построения отчётов.

## Стек
Python 3.11 · FastAPI · SQLAlchemy 2.0 · Alembic · PostgreSQL 15 · Redis · JWT

## Быстрый старт (Docker)

```bash
git clone https://github.com/<ваш-ник>/eduprocess.git
cd eduprocess
cp .env.example .env
docker compose up --build