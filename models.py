from extensions import db
from datetime import datetime


class User(db.Model):
    __tablename__ = 'users'

    user_id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    role = db.Column(db.Enum('user', 'admin', 'staff'), default='user')
    department = db.Column(db.String(100))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class Department(db.Model):
    __tablename__ = 'departments'

    department_id = db.Column(db.Integer, primary_key=True)
    department_name = db.Column(db.String(100), unique=True, nullable=False)
    description = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class Complaint(db.Model):
    __tablename__ = 'complaints'

    complaint_id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.user_id'), nullable=False)
    title = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text, nullable=False)
    category = db.Column(db.String(100))
    priority = db.Column(
        db.Enum('Low', 'Medium', 'High', 'Critical'),
        default='Medium'
    )
    status = db.Column(
        db.Enum('Pending', 'In Progress', 'Resolved', 'Rejected'),
        default='Pending'
    )
    assigned_to = db.Column(db.Integer, db.ForeignKey('users.user_id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow)
    deadline_at = db.Column(db.DateTime, nullable=True)


class Assignment(db.Model):
    __tablename__ = 'assignments'

    assignment_id = db.Column(db.Integer, primary_key=True)
    complaint_id = db.Column(
        db.Integer, db.ForeignKey('complaints.complaint_id'), nullable=False
    )
    staff_id = db.Column(
        db.Integer, db.ForeignKey('users.user_id'), nullable=False
    )
    assigned_at = db.Column(db.DateTime, default=datetime.utcnow)


class StatusHistory(db.Model):
    __tablename__ = 'status_history'

    history_id = db.Column(db.Integer, primary_key=True)
    complaint_id = db.Column(
        db.Integer, db.ForeignKey('complaints.complaint_id'), nullable=False
    )
    changed_by = db.Column(
        db.Integer, db.ForeignKey('users.user_id'), nullable=False
    )
    status = db.Column(db.String(30), nullable=False)
    remarks = db.Column(db.Text)
    changed_at = db.Column(db.DateTime, default=datetime.utcnow)


class Escalation(db.Model):
    __tablename__ = 'escalations'

    escalation_id = db.Column(db.Integer, primary_key=True)
    complaint_id = db.Column(
        db.Integer, db.ForeignKey('complaints.complaint_id'), nullable=False
    )
    escalation_level = db.Column(db.Integer, default=1)
    reason = db.Column(db.String(255))
    escalated_at = db.Column(db.DateTime, default=datetime.utcnow)
    complaint = db.relationship('Complaint', backref='escalations')