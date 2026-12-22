from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session
api_router = APIRouter()

from app.db.database import get_db

from app.modules.tenancy.router import router as school_router
from app.modules.authentication.router import router as auth_router
from app.modules.academics.router import router as academics_router
from app.modules.students.router import router as students_router
from app.modules.academics.academic_years.router import (router as academic_years_router,)
from app.modules.guardians.router import router as guardians_router
from app.modules.staff.router import router as staff_router
from app.modules.timetable.router import router as timetable_router
from app.modules.attendance.router import router as attendance_router
from app.modules.examinations.router import router as examinations_router
from app.modules.examinations.report_router import (router as report_cards_router,)
from app.modules.fees.router import router as fees_router
from app.modules.authorization.router import router as authorization_router
from app.modules.audit.router import router as audit_router

router = APIRouter()

router.include_router(school_router)
router.include_router(auth_router)
router.include_router(academics_router)
router.include_router(students_router)
router.include_router(academic_years_router)
router.include_router(guardians_router)
router.include_router(staff_router)
router.include_router(timetable_router)
router.include_router(attendance_router)
router.include_router(examinations_router)
router.include_router(report_cards_router)
router.include_router(fees_router)
router.include_router(authorization_router)
router.include_router(audit_router)

@router.get("/health")
def health_check():
    return {
        "status": "success",
        "message": "School Management API is running"
    }


@router.get("/health/db")
def database_health_check(db: Session = Depends(get_db)):
    db.execute(text("SELECT 1"))

    return {
        "status": "success", "message": "PostgreSQL connection successful"
    }
