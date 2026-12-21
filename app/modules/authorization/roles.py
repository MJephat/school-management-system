DEFAULT_ROLES = {
    "school_admin": {
        "name": "School Administrator",
        "description": "Full administrative access within the school",
        "permissions": "*",
    },

    "principal": {
        "name": "Principal",
        "description": "Academic and administrative oversight",
        "permissions": [
            "schools.view",
            "users.view",
            "students.view",
            "students.update",
            "staff.view",
            "staff.manage",
            "academics.view",
            "academics.manage",
            "attendance.view",
            "assessments.view",
            "assessments.manage",
            "examinations.publish",
            "reports.view",
            "reports.publish",
            "finance.view",
            "fees.view",
            "fees.view_reports",
            "audit.view",
        ],
    },

    "deputy_principal": {
        "name": "Deputy Principal",
        "description": "Daily academic and operational management",
        "permissions": [
            "students.view",
            "students.update",
            "staff.view",
            "academics.view",
            "academics.manage",
            "timetable.view",
            "timetable.manage",
            "attendance.view",
            "attendance.manage",
            "assessments.view",
            "assessments.manage",
            "reports.view",
        ],
    },

    "teacher": {
        "name": "Teacher",
        "description": "Teaching, attendance and assessment",
        "permissions": [
            "students.view",
            "academics.view",
            "subjects.view",
            "timetable.view",
            "attendance.view",
            "attendance.manage",
            "assessments.view",
            "assessments.manage",
        ],
    },

    "class_teacher": {
        "name": "Class Teacher",
        "description": "Class administration and student monitoring",
        "permissions": [
            "students.view",
            "students.update",
            "guardians.view",
            "academics.view",
            "timetable.view",
            "attendance.view",
            "attendance.manage",
            "assessments.view",
            "assessments.manage",
            "reports.view",
        ],
    },

    "bursar": {
        "name": "Bursar",
        "description": "School fee management and financial operations",
        "permissions": [
            "students.view",
            "finance.view",
            "finance.manage",
            "fees.view",
            "fees.manage",
            "fees.record_payment",
            "fees.allocate_payment",
            "fees.view_reports",
        ],
    },

    "accountant": {
        "name": "Accountant",
        "description": "Financial records and reporting",
        "permissions": [
            "finance.view",
            "fees.view",
            "fees.view_reports",
        ],
    },

    "registrar": {
        "name": "Registrar",
        "description": "Student admissions and enrollment management",
        "permissions": [
            "students.view",
            "students.create",
            "students.update",
            "guardians.view",
            "guardians.manage",
            "academics.view",
        ],
    },
}