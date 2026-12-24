from fastapi import FastAPI
from app.api import (auth, groups, students, disciplines, assignments,
                     submissions, attendance, reports)

app = FastAPI(title="EduProcess API", version="1.0.0")

app.include_router(auth.router)
app.include_router(groups.router)
app.include_router(students.router)
app.include_router(disciplines.router)
app.include_router(assignments.router)
app.include_router(submissions.router)
app.include_router(attendance.router)
app.include_router(reports.router)


@app.get("/")
def root():
    return {"service": "EduProcess", "docs": "/docs"}