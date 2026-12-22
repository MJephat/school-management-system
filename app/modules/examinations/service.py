
from decimal import Decimal
from uuid import UUID

from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.modules.examinations.models import (
    Examination,
    AssessmentComponent,
    StudentMark,
    GradingScale,
    GradeBand,
)
from app.modules.examinations.schemas import (
    ExaminationCreate,
    AssessmentComponentCreate,
    BulkMarksCreate,
    GradingScaleCreate,
    GradeBandCreate,
)
from app.modules.students.models import (
    Student,
    StudentEnrollment,
    StudentClassHistory,
)
from app.modules.academics.models import Classroom, ClassSubject
from app.models.academic_year import AcademicYear


def create_examination(
    db: Session,
    school_id: UUID,
    data: ExaminationCreate,
):
    academic_year = db.query(AcademicYear).filter(
        AcademicYear.id == data.academic_year_id,
        AcademicYear.school_id == school_id,
    ).first()

    if not academic_year:
        raise HTTPException(404, "Academic year not found")

    if (
        data.start_date < academic_year.start_date
        or data.end_date > academic_year.end_date
    ):
        raise HTTPException(
            400,
            "Examination dates must fall within the academic year",
        )

    examination = Examination(
        school_id=school_id,
        academic_year_id=academic_year.id,
        name=data.name,
        exam_type=data.exam_type,
        term=data.term,
        start_date=data.start_date,
        end_date=data.end_date,
        description=data.description,
    )

    db.add(examination)

    try:
        db.commit()
        db.refresh(examination)
        return examination
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            409,
            "An examination with this name already exists in the academic year",
        )


def list_examinations(
    db: Session,
    school_id: UUID,
    academic_year_id: UUID | None = None,
):
    query = db.query(Examination).filter(
        Examination.school_id == school_id
    )

    if academic_year_id:
        query = query.filter(
            Examination.academic_year_id == academic_year_id
        )

    return query.order_by(Examination.start_date.desc()).all()


def get_examination(
    db: Session,
    school_id: UUID,
    examination_id: UUID,
):
    examination = db.query(Examination).filter(
        Examination.id == examination_id,
        Examination.school_id == school_id,
    ).first()

    if not examination:
        raise HTTPException(404, "Examination not found")

    return examination


def create_assessment_component(
    db: Session,
    school_id: UUID,
    examination_id: UUID,
    data: AssessmentComponentCreate,
):
    examination = get_examination(db, school_id, examination_id)

    if examination.status != "draft":
        raise HTTPException(
            409,
            "Assessment components can only be added to draft examinations",
        )

    classroom = db.query(Classroom).filter(
        Classroom.id == data.classroom_id,
        Classroom.school_id == school_id,
        Classroom.academic_year_id == examination.academic_year_id,
    ).first()

    if not classroom:
        raise HTTPException(
            404,
            "Classroom not found in this examination's academic year",
        )

    class_subject = db.query(ClassSubject).filter(
        ClassSubject.school_id == school_id,
        ClassSubject.classroom_id == classroom.id,
        ClassSubject.subject_id == data.subject_id,
    ).first()

    if not class_subject:
        raise HTTPException(
            400,
            "This subject has not been assigned to the classroom",
        )

    component = AssessmentComponent(
        school_id=school_id,
        examination_id=examination.id,
        classroom_id=classroom.id,
        subject_id=data.subject_id,
        name=data.name,
        assessment_type=data.assessment_type,
        max_score=data.max_score,
        weight=data.weight,
    )

    db.add(component)

    try:
        db.commit()
        db.refresh(component)
        return component
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            409,
            "This assessment component already exists",
        )


def list_assessment_components(
    db: Session,
    school_id: UUID,
    examination_id: UUID,
    classroom_id: UUID | None = None,
):
    get_examination(db, school_id, examination_id)

    query = db.query(AssessmentComponent).filter(
        AssessmentComponent.school_id == school_id,
        AssessmentComponent.examination_id == examination_id,
    )

    if classroom_id:
        query = query.filter(
            AssessmentComponent.classroom_id == classroom_id
        )

    return query.order_by(AssessmentComponent.name).all()


def enter_bulk_marks(
    db: Session,
    school_id: UUID,
    user_id: UUID,
    component_id: UUID,
    data: BulkMarksCreate,
):
    component = db.query(AssessmentComponent).filter(
        AssessmentComponent.id == component_id,
        AssessmentComponent.school_id == school_id,
    ).first()

    if not component:
        raise HTTPException(404, "Assessment component not found")

    examination = get_examination(
        db,
        school_id,
        component.examination_id,
    )

    if examination.status not in ("draft", "ongoing"):
        raise HTTPException(
            409,
            "Marks can only be entered while the examination is draft or ongoing",
        )

    seen_students = set()
    prepared_marks = []

    for item in data.records:
        if item.student_id in seen_students:
            raise HTTPException(
                400,
                f"Duplicate student in request: {item.student_id}",
            )

        seen_students.add(item.student_id)

        if item.score > component.max_score:
            raise HTTPException(
                400,
                f"Score for student {item.student_id} exceeds the maximum score of {component.max_score}",
            )

        student = db.query(Student).filter(
            Student.id == item.student_id,
            Student.school_id == school_id,
        ).first()

        if not student:
            raise HTTPException(
                404,
                f"Student {item.student_id} not found",
            )

        enrollment = db.query(StudentEnrollment).filter(
            StudentEnrollment.school_id == school_id,
            StudentEnrollment.student_id == student.id,
            StudentEnrollment.academic_year_id == examination.academic_year_id,
            StudentEnrollment.status == "active",
        ).first()

        if not enrollment:
            raise HTTPException(
                400,
                f"Student {student.admission_number} has no active enrollment for this academic year",
            )

        class_history = db.query(StudentClassHistory).filter(
            StudentClassHistory.school_id == school_id,
            StudentClassHistory.student_id == student.id,
            StudentClassHistory.enrollment_id == enrollment.id,
            StudentClassHistory.classroom_id == component.classroom_id,
            StudentClassHistory.start_date <= examination.end_date,
            (
                StudentClassHistory.end_date.is_(None)
                | (StudentClassHistory.end_date >= examination.start_date)
            ),
        ).first()

        if not class_history:
            raise HTTPException(
                400,
                f"Student {student.admission_number} was not assigned to this classroom during the examination period",
            )

        existing_mark = db.query(StudentMark).filter(
            StudentMark.school_id == school_id,
            StudentMark.assessment_component_id == component.id,
            StudentMark.student_id == student.id,
        ).first()

        if existing_mark:
            raise HTTPException(
                409,
                f"A mark already exists for student {student.admission_number}",
            )

        prepared_marks.append(
            StudentMark(
                school_id=school_id,
                assessment_component_id=component.id,
                student_id=student.id,
                enrollment_id=enrollment.id,
                score=item.score,
                remarks=item.remarks,
                entered_by=user_id,
            )
        )

    db.add_all(prepared_marks)

    try:
        db.commit()
        for mark in prepared_marks:
            db.refresh(mark)
        return prepared_marks
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            409,
            "One or more marks already exist. Refresh the marks list and try again.",
        )


def list_component_marks(
    db: Session,
    school_id: UUID,
    component_id: UUID,
):
    component = db.query(AssessmentComponent).filter(
        AssessmentComponent.id == component_id,
        AssessmentComponent.school_id == school_id,
    ).first()

    if not component:
        raise HTTPException(404, "Assessment component not found")

    return db.query(StudentMark).filter(
        StudentMark.school_id == school_id,
        StudentMark.assessment_component_id == component_id,
    ).order_by(StudentMark.created_at).all()


def update_student_mark(
    db: Session,
    school_id: UUID,
    mark_id: UUID,
    score: Decimal,
    remarks: str | None,
):
    mark = db.query(StudentMark).filter(
        StudentMark.id == mark_id,
        StudentMark.school_id == school_id,
    ).first()

    if not mark:
        raise HTTPException(404, "Student mark not found")

    component = db.query(AssessmentComponent).filter(
        AssessmentComponent.id == mark.assessment_component_id,
        AssessmentComponent.school_id == school_id,
    ).first()

    examination = get_examination(
        db,
        school_id,
        component.examination_id,
    )

    if examination.status not in ("draft", "ongoing"):
        raise HTTPException(
            409,
            "Marks cannot be changed after the examination is completed",
        )

    if score < 0 or score > component.max_score:
        raise HTTPException(
            400,
            f"Score must be between 0 and {component.max_score}",
        )

    mark.score = score
    mark.remarks = remarks

    db.commit()
    db.refresh(mark)

    return mark


def create_grading_scale(
    db: Session,
    school_id: UUID,
    data: GradingScaleCreate,
):
    curriculum = data.curriculum.upper()

    if curriculum not in {"CBC", "8-4-4", "BOTH"}:
        raise HTTPException(
            400,
            "Curriculum must be CBC, 8-4-4 or BOTH",
        )

    scale = GradingScale(
        school_id=school_id,
        name=data.name,
        curriculum=curriculum,
        description=data.description,
    )

    db.add(scale)

    try:
        db.commit()
        db.refresh(scale)
        return scale
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            409,
            "A grading scale with this name already exists",
        )


def add_grade_band(
    db: Session,
    school_id: UUID,
    grading_scale_id: UUID,
    data: GradeBandCreate,
):
    scale = db.query(GradingScale).filter(
        GradingScale.id == grading_scale_id,
        GradingScale.school_id == school_id,
    ).first()

    if not scale:
        raise HTTPException(404, "Grading scale not found")

    if data.maximum_score < data.minimum_score:
        raise HTTPException(
            400,
            "Maximum score cannot be below minimum score",
        )

    overlapping_band = db.query(GradeBand).filter(
        GradeBand.grading_scale_id == grading_scale_id,
        GradeBand.minimum_score <= data.maximum_score,
        GradeBand.maximum_score >= data.minimum_score,
    ).first()

    if overlapping_band:
        raise HTTPException(
            409,
            f"This score range overlaps with grade {overlapping_band.grade}",
        )

    band = GradeBand(
        grading_scale_id=grading_scale_id,
        grade=data.grade,
        minimum_score=data.minimum_score,
        maximum_score=data.maximum_score,
        points=data.points,
        remarks=data.remarks,
    )

    db.add(band)

    try:
        db.commit()
        db.refresh(band)
        return band
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            409,
            "This grade already exists in the grading scale",
        )


def list_grading_scales(
    db: Session,
    school_id: UUID,
):
    return db.query(GradingScale).filter(
        GradingScale.school_id == school_id,
    ).order_by(GradingScale.name).all()


def list_grade_bands(
    db: Session,
    school_id: UUID,
    grading_scale_id: UUID,
):
    scale = db.query(GradingScale).filter(
        GradingScale.id == grading_scale_id,
        GradingScale.school_id == school_id,
    ).first()

    if not scale:
        raise HTTPException(404, "Grading scale not found")

    return db.query(GradeBand).filter(
        GradeBand.grading_scale_id == grading_scale_id,
    ).order_by(GradeBand.minimum_score.desc()).all()


def change_examination_status(
    db: Session,
    school_id: UUID,
    examination_id: UUID,
    new_status: str,
):
    examination = get_examination(db, school_id, examination_id)

    allowed_transitions = {
        "draft": {"ongoing"},
        "ongoing": {"completed"},
        "completed": {"published"},
        "published": set(),
    }

    if new_status not in allowed_transitions[examination.status]:
        raise HTTPException(
            409,
            f"Cannot change examination from {examination.status} to {new_status}",
        )

    examination.status = new_status

    db.commit()
    db.refresh(examination)

    return examination
