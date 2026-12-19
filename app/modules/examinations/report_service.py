
from decimal import Decimal, ROUND_HALF_UP

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.modules.examinations.models import (
    Examination,
    AssessmentComponent,
    StudentMark,
    GradingScale,
    GradeBand,
)
from app.modules.examinations.report_models import (
    StudentReportCard,
    ReportCardSubjectResult,
    ReportCardComponentResult,
)
from app.modules.academics.models import Classroom, Subject
from app.modules.students.models import (
    Student,
    StudentEnrollment,
    StudentClassHistory,
)


def round_score(value: Decimal) -> Decimal:
    return value.quantize(
        Decimal("0.01"),
        rounding=ROUND_HALF_UP,
    )


def get_grade_band(
    db: Session,
    grading_scale_id,
    score: Decimal,
):
    band = (
        db.query(GradeBand)
        .filter(
            GradeBand.grading_scale_id == grading_scale_id,
            GradeBand.minimum_score <= score,
            GradeBand.maximum_score >= score,
        )
        .first()
    )

    if not band:
        raise HTTPException(
            status_code=400,
            detail=f"No grading band configured for score {score}.",
        )

    return band


def get_student_grade(
    db: Session,
    grading_scale_id,
    score: Decimal,
):
    band = get_grade_band(db, grading_scale_id, score)

    return {
        "grade": band.grade,
        "points": band.points,
        "remarks": band.remarks,
    }


def generate_class_report_cards(
    db: Session,
    school_id,
    examination_id,
    classroom_id,
    grading_scale_id,
):
    # 1. Validate examination
    examination = (
        db.query(Examination)
        .filter(
            Examination.id == examination_id,
            Examination.school_id == school_id,
        )
        .first()
    )

    if not examination:
        raise HTTPException(404, "Examination not found.")

    if examination.status not in ("completed", "published"):
        raise HTTPException(
            400,
            "Complete the examination before generating report cards.",
        )

    # 2. Validate classroom
    classroom = (
        db.query(Classroom)
        .filter(
            Classroom.id == classroom_id,
            Classroom.school_id == school_id,
            Classroom.academic_year_id == examination.academic_year_id,
        )
        .first()
    )

    if not classroom:
        raise HTTPException(404, "Classroom not found.")

    # 3. Validate grading scale
    grading_scale = (
        db.query(GradingScale)
        .filter(
            GradingScale.id == grading_scale_id,
            GradingScale.school_id == school_id,
            GradingScale.is_active.is_(True),
        )
        .first()
    )

    if not grading_scale:
        raise HTTPException(404, "Active grading scale not found.")

    # 4. Find assessment components for this classroom
    components = (
        db.query(AssessmentComponent)
        .filter(
            AssessmentComponent.school_id == school_id,
            AssessmentComponent.examination_id == examination_id,
            AssessmentComponent.classroom_id == classroom_id,
        )
        .order_by(
            AssessmentComponent.subject_id,
            AssessmentComponent.name,
        )
        .all()
    )

    if not components:
        raise HTTPException(
            400,
            "No assessment components found for this classroom.",
        )

    # Group components by subject
    components_by_subject = {}

    for component in components:
        components_by_subject.setdefault(
            component.subject_id, []
        ).append(component)

    # 5. Validate component weights
    for subject_id, subject_components in components_by_subject.items():
        total_weight = sum(
            (Decimal(str(c.weight)) for c in subject_components),
            Decimal("0"),
        )

        if total_weight != Decimal("100"):
            raise HTTPException(
                400,
                f"Assessment weights for subject {subject_id} "
                f"must total 100%. Current total: {total_weight}%.",
            )

    # 6. Find eligible student enrollments
    enrollments = (
        db.query(StudentEnrollment)
        .join(
            Student,
            Student.id == StudentEnrollment.student_id,
        )
        .filter(
            StudentEnrollment.school_id == school_id,
            StudentEnrollment.academic_year_id
            == examination.academic_year_id,
            StudentEnrollment.status == "active",
            Student.school_id == school_id,
            Student.status == "active",
        )
        .all()
    )

    eligible_students = []

    for enrollment in enrollments:
        history = (
            db.query(StudentClassHistory)
            .filter(
                StudentClassHistory.school_id == school_id,
                StudentClassHistory.student_id == enrollment.student_id,
                StudentClassHistory.enrollment_id == enrollment.id,
                StudentClassHistory.classroom_id == classroom_id,
                StudentClassHistory.start_date
                <= examination.end_date,
                (
                    StudentClassHistory.end_date.is_(None)
                    | (
                        StudentClassHistory.end_date
                        >= examination.start_date
                    )
                ),
            )
            .first()
        )

        if history:
            eligible_students.append(enrollment)

    if not eligible_students:
        raise HTTPException(
            400,
            "No eligible students found in this classroom.",
        )

    # 7. Prevent accidental regeneration of existing report cards
    student_ids = [e.student_id for e in eligible_students]

    existing_reports = (
        db.query(StudentReportCard)
        .filter(
            StudentReportCard.school_id == school_id,
            StudentReportCard.examination_id == examination_id,
            StudentReportCard.student_id.in_(student_ids),
        )
        .all()
    )

    if existing_reports:
        raise HTTPException(
            409,
            "Report cards already exist for one or more students. "
            "Do not regenerate them; use a separate draft revision "
            "workflow if recalculation is required.",
        )

    # 8. Calculate each student's subject results
    generated_reports = []

    for enrollment in eligible_students:
        student = (
            db.query(Student)
            .filter(
                Student.id == enrollment.student_id,
                Student.school_id == school_id,
            )
            .first()
        )

        report = StudentReportCard(
            school_id=school_id,
            examination_id=examination_id,
            student_id=student.id,
            enrollment_id=enrollment.id,
            classroom_id=classroom_id,
            status="draft",
        )

        db.add(report)
        db.flush()

        subject_scores = []

        for subject_id, subject_components in components_by_subject.items():

            # Get subject name
            subject = (
                db.query(Subject)
                .filter(
                    Subject.id == subject_id,
                    Subject.school_id == school_id,
                )
                .first()
            )

            if not subject:
                raise HTTPException(
                    400,
                    f"Subject {subject_id} was not found.",
                )

            subject_total = Decimal("0")

            subject_result = ReportCardSubjectResult(
                school_id=school_id,
                report_card_id=report.id,
                subject_id=subject_id,
                subject_name=subject.name,
                total_score=Decimal("0"),
            )

            db.add(subject_result)
            db.flush()

            for component in subject_components:

                mark = (
                    db.query(StudentMark)
                    .filter(
                        StudentMark.school_id == school_id,
                        StudentMark.assessment_component_id
                        == component.id,
                        StudentMark.student_id == student.id,
                        StudentMark.enrollment_id == enrollment.id,
                    )
                    .first()
                )

                if not mark:
                    raise HTTPException(
                        400,
                        f"Missing mark for student {student.id}, "
                        f"assessment component {component.name}.",
                    )

                score = Decimal(str(mark.score))
                max_score = Decimal(str(component.max_score))
                weight = Decimal(str(component.weight))

                if score < 0 or score > max_score:
                    raise HTTPException(
                        400,
                        f"Invalid score for component {component.name}.",
                    )

                contribution = round_score(
                    (score / max_score) * weight
                )

                subject_total += contribution

                db.add(
                    ReportCardComponentResult(
                        school_id=school_id,
                        subject_result_id=subject_result.id,
                        assessment_component_id=component.id,
                        component_name=component.name,
                        score=score,
                        max_score=max_score,
                        weight=weight,
                        weighted_contribution=contribution,
                    )
                )

            subject_total = round_score(subject_total)

            grade_data = get_student_grade(
                db,
                grading_scale_id,
                subject_total,
            )

            subject_result.total_score = subject_total
            subject_result.grade = grade_data["grade"]
            subject_result.points = grade_data["points"]
            subject_result.remarks = grade_data["remarks"]

            subject_scores.append(subject_total)

        # 9. Calculate overall result
        total_score = sum(subject_scores, Decimal("0"))
        average_score = round_score(
            total_score / Decimal(len(subject_scores))
        )

        overall_grade_data = get_student_grade(
            db,
            grading_scale_id,
            average_score,
        )

        report.total_score = round_score(total_score)
        report.average_score = average_score
        report.overall_grade = overall_grade_data["grade"]
        report.aggregate_points = overall_grade_data["points"]

        generated_reports.append(report)

    # 10. Calculate class positions
    generated_reports.sort(
        key=lambda r: r.average_score,
        reverse=True,
    )

    previous_average = None
    current_position = 0

    for index, report in enumerate(generated_reports, start=1):
        if report.average_score != previous_average:
            current_position = index

        report.position = current_position
        previous_average = report.average_score

    db.commit()

    for report in generated_reports:
        db.refresh(report)

    return generated_reports
