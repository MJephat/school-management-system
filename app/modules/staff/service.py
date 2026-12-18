
from uuid import UUID

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.modules.staff.models import (
    StaffMember,
    TeacherProfile,
    TeacherSubject,
)
from app.modules.academics.models import Department, Subject
from app.models.membership import SchoolMembership


def create_staff(db: Session, school_id: UUID, data):
    if data.department_id:
        department = db.scalar(
            select(Department).where(
                Department.id == data.department_id,
                Department.school_id == school_id,
            )
        )
        if not department:
            raise HTTPException(404, "Department not found")

    if data.user_id:
        membership = db.scalar(
            select(SchoolMembership).where(
                SchoolMembership.user_id == data.user_id,
                SchoolMembership.school_id == school_id,
                SchoolMembership.status == "ACTIVE",
            )
        )
        if not membership:
            raise HTTPException(
                400,
                "The selected user does not have an active membership in this school",
            )

    staff = StaffMember(
        school_id=school_id,
        **data.model_dump(),
    )

    db.add(staff)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            409,
            "Staff number or linked user conflicts with an existing record",
        )

    db.refresh(staff)
    return staff


def list_staff(db: Session, school_id: UUID):
    return db.scalars(
        select(StaffMember)
        .where(StaffMember.school_id == school_id)
        .order_by(StaffMember.last_name, StaffMember.first_name)
    ).all()


def get_staff(db: Session, school_id: UUID, staff_id: UUID):
    staff = db.scalar(
        select(StaffMember).where(
            StaffMember.id == staff_id,
            StaffMember.school_id == school_id,
        )
    )

    if not staff:
        raise HTTPException(404, "Staff member not found")

    return staff


def update_staff(
    db: Session,
    school_id: UUID,
    staff_id: UUID,
    data,
):
    staff = get_staff(db, school_id, staff_id)
    changes = data.model_dump(exclude_unset=True)

    if "department_id" in changes and changes["department_id"] is not None:
        department = db.scalar(
            select(Department).where(
                Department.id == changes["department_id"],
                Department.school_id == school_id,
            )
        )
        if not department:
            raise HTTPException(404, "Department not found")

    if "employment_date" in changes or "termination_date" in changes:
        employment_date = changes.get(
            "employment_date", staff.employment_date
        )
        termination_date = changes.get(
            "termination_date", staff.termination_date
        )

        if termination_date and termination_date < employment_date:
            raise HTTPException(
                422,
                "Termination date cannot precede employment date",
            )

    for field, value in changes.items():
        setattr(staff, field, value)

    db.commit()
    db.refresh(staff)
    return staff


def create_teacher_profile(
    db: Session,
    school_id: UUID,
    staff_id: UUID,
    data,
):
    staff = get_staff(db, school_id, staff_id)

    if staff.staff_category != "TEACHING":
        raise HTTPException(
            400,
            "A teacher profile can only be created for teaching staff",
        )

    existing = db.scalar(
        select(TeacherProfile).where(
            TeacherProfile.staff_id == staff_id,
            TeacherProfile.school_id == school_id,
        )
    )

    if existing:
        raise HTTPException(409, "Teacher profile already exists")

    profile = TeacherProfile(
        school_id=school_id,
        staff_id=staff_id,
        **data.model_dump(),
    )

    db.add(profile)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            409,
            "A teacher profile with this staff member or TSC number already exists",
        )

    db.refresh(profile)
    return profile


def get_teacher_profile(
    db: Session,
    school_id: UUID,
    teacher_id: UUID,
):
    profile = db.scalar(
        select(TeacherProfile).where(
            TeacherProfile.id == teacher_id,
            TeacherProfile.school_id == school_id,
        )
    )

    if not profile:
        raise HTTPException(404, "Teacher profile not found")

    return profile


def list_teachers(db: Session, school_id: UUID):
    return db.scalars(
        select(TeacherProfile)
        .where(TeacherProfile.school_id == school_id)
        .order_by(TeacherProfile.created_at.desc())
    ).all()


def assign_teacher_subject(
    db: Session,
    school_id: UUID,
    teacher_id: UUID,
    subject_id: UUID,
):
    teacher = get_teacher_profile(db, school_id, teacher_id)

    subject = db.scalar(
        select(Subject).where(
            Subject.id == subject_id,
            Subject.school_id == school_id,
        )
    )

    if not subject:
        raise HTTPException(404, "Subject not found")

    existing = db.scalar(
        select(TeacherSubject).where(
            TeacherSubject.school_id == school_id,
            TeacherSubject.teacher_id == teacher.id,
            TeacherSubject.subject_id == subject_id,
        )
    )

    if existing:
        if existing.is_active:
            raise HTTPException(
                409,
                "This subject is already assigned to the teacher",
            )

        existing.is_active = True
        db.commit()
        db.refresh(existing)
        return existing

    assignment = TeacherSubject(
        school_id=school_id,
        teacher_id=teacher.id,
        subject_id=subject_id,
    )

    db.add(assignment)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Subject assignment already exists")

    db.refresh(assignment)
    return assignment


def list_teacher_subjects(
    db: Session,
    school_id: UUID,
    teacher_id: UUID,
):
    get_teacher_profile(db, school_id, teacher_id)

    return db.scalars(
        select(TeacherSubject).where(
            TeacherSubject.school_id == school_id,
            TeacherSubject.teacher_id == teacher_id,
            TeacherSubject.is_active.is_(True),
        )
    ).all()


def remove_teacher_subject(
    db: Session,
    school_id: UUID,
    teacher_id: UUID,
    assignment_id: UUID,
):
    assignment = db.scalar(
        select(TeacherSubject).where(
            TeacherSubject.id == assignment_id,
            TeacherSubject.school_id == school_id,
            TeacherSubject.teacher_id == teacher_id,
        )
    )

    if not assignment:
        raise HTTPException(404, "Subject assignment not found")

    assignment.is_active = False
    db.commit()

    return {"message": "Teacher subject assignment deactivated"}
