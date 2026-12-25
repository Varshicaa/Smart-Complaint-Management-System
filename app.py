from dotenv import load_dotenv
load_dotenv()
from flask import Flask, render_template, request, redirect, url_for, session, flash
from datetime import datetime, timedelta
from config import Config
from extensions import db
from werkzeug.security import generate_password_hash, check_password_hash
from apscheduler.schedulers.background import BackgroundScheduler

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)

import models

with app.app_context():
    departments = [
        ('IT Department', 'Handles technical issues'),
        ('Maintenance', 'Handles infrastructure issues'),
        ('Administration', 'Handles administrative issues'),
        ('Finance', 'Handles financial issues'),
        ('General Support', 'Handles other complaints')
    ]

    for name, description in departments:
        existing = models.Department.query.filter_by(
            department_name=name
        ).first()

        if not existing:
            department = models.Department(
                department_name=name,
                description=description
            )
            db.session.add(department)

    db.session.commit()


@app.route('/')
def home():
    return render_template('login.html')


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']

        existing_user = models.User.query.filter_by(email=email).first()

        if existing_user:
            flash('Email already registered!')
            return redirect(url_for('register'))

        hashed_password = generate_password_hash(password)

        new_user = models.User(
            name=name,
            email=email,
            password=hashed_password,
            role='user'
        )

        db.session.add(new_user)
        db.session.commit()

        flash('Registration successful! Please login.')
        return redirect(url_for('login'))

    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        user = models.User.query.filter_by(email=email).first()

        if user and check_password_hash(user.password, password):
            session['user_id'] = user.user_id
            session['role'] = user.role
            session['name'] = user.name

            if user.role == 'admin':
                return redirect(url_for('admin_dashboard'))
            elif user.role == 'staff':
                return redirect(url_for('staff_dashboard'))
            else:
                return redirect(url_for('user_dashboard'))

        flash('Invalid email or password!')
        return redirect(url_for('login'))

    return render_template('login.html')


@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))


@app.route('/user-dashboard')
def user_dashboard():
    if 'user_id' not in session or session['role'] != 'user':
        return redirect(url_for('login'))

    complaints = models.Complaint.query.filter_by(
        user_id=session['user_id']
    ).order_by(models.Complaint.created_at.desc()).all()

    return render_template(
        'user_dashboard.html',
        complaints=complaints
    )

@app.route('/raise-complaint', methods=['GET', 'POST'])
def raise_complaint():

    if 'user_id' not in session or session['role'] != 'user':
        return redirect(url_for('login'))

    if request.method == 'POST':

        title = request.form['title']
        description = request.form['description']
        category = request.form['category']
        priority = request.form['priority']
        deadline_hours = {
            'Critical': 12,
            'High': 24,
            'Medium': 48,
            'Low': 72
        }
        deadline_at = datetime.now() + timedelta(
            hours=deadline_hours[priority]
        )

        department_mapping = {
            'Technical': 'IT Department',
            'Infrastructure': 'Maintenance',
            'Administration': 'Administration',
            'Finance': 'Finance',
            'Other': 'General Support'
        }

        department_name = department_mapping.get(category)

        staff = models.User.query.filter_by(
            role='staff',
            department=department_name
        ).first()

        new_complaint = models.Complaint(
            user_id=session['user_id'],
            title=title,
            description=description,
            category=category,
            priority=priority,
            status='Pending',
            assigned_to=staff.user_id if staff else None,
            deadline_at=deadline_at
        )

        db.session.add(new_complaint)
        db.session.flush()

        if staff:
            assignment = models.Assignment(
                complaint_id=new_complaint.complaint_id,
                staff_id=staff.user_id
            )
            db.session.add(assignment)

        db.session.commit()

        flash('Complaint submitted successfully!')
        return redirect(url_for('user_dashboard'))

    return render_template('raise_complaint.html')


@app.route('/staff-dashboard')
def staff_dashboard():
    if 'user_id' not in session or session['role'] != 'staff':
        return redirect(url_for('login'))

    complaints = models.Complaint.query.filter_by(
        assigned_to=session['user_id']
    ).order_by(models.Complaint.created_at.desc()).all()

    return render_template(
        'staff_dashboard.html',
        complaints=complaints
    )

@app.route('/update-complaint/<int:complaint_id>', methods=['GET', 'POST'])
def update_complaint(complaint_id):

    if 'user_id' not in session or session['role'] != 'staff':
        return redirect(url_for('login'))

    complaint = models.Complaint.query.filter_by(
        complaint_id=complaint_id,
        assigned_to=session['user_id']
    ).first_or_404()

    if request.method == 'POST':
        new_status = request.form['status']
        remarks = request.form['remarks']

        if new_status not in ['In Progress', 'Resolved']:
            flash('Invalid status selected.')
            return redirect(url_for('update_complaint', complaint_id=complaint_id))

        complaint.status = new_status

        history = models.StatusHistory(
            complaint_id=complaint_id,
            changed_by=session['user_id'],
            status=new_status,
            remarks=remarks
        )

        db.session.add(history)
        db.session.commit()

        flash('Complaint status updated successfully!')
        return redirect(url_for('staff_dashboard'))

    return render_template('update_complaint.html', complaint=complaint)


@app.route('/admin-dashboard')
def admin_dashboard():
    if 'user_id' not in session or session['role'] != 'admin':
        return redirect(url_for('login'))

    complaints = models.Complaint.query.order_by(
        models.Complaint.created_at.desc()
    ).all()

    total_complaints = models.Complaint.query.count()

    pending_complaints = models.Complaint.query.filter_by(
        status='Pending'
    ).count()

    resolved_complaints = models.Complaint.query.filter_by(
        status='Resolved'
    ).count()

    escalated_complaints = models.Escalation.query.count()
    escalations = models.Escalation.query.order_by(
        models.Escalation.escalated_at.desc()
    ).all()
    staff_members = models.User.query.filter_by(role='staff').all()
    staff_task_counts = {
        staff.user_id: models.Complaint.query.filter_by(
            assigned_to=staff.user_id
        ).count()
        for staff in staff_members
    }

    return render_template(
        'admin_dashboard.html',
        complaints=complaints,
        total_complaints=total_complaints,
        pending_complaints=pending_complaints,
        resolved_complaints=resolved_complaints,
        escalated_complaints=escalated_complaints,
        escalations=escalations,
        staff_members=staff_members,
        staff_task_counts=staff_task_counts
    )

@app.route('/create-staff', methods=['GET', 'POST'])
def create_staff():

    if 'user_id' not in session or session['role'] != 'admin':
        return redirect(url_for('login'))

    if request.method == 'POST':

        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        department = request.form['department']

        existing_staff = models.User.query.filter_by(
            email=email
        ).first()

        if existing_staff:
            flash('This email is already registered!')
            return redirect(url_for('create_staff'))

        new_staff = models.User(
            name=name,
            email=email,
            password=generate_password_hash(password),
            role='staff',
            department=department
        )

        db.session.add(new_staff)
        db.session.commit()

        flash('Staff account created successfully!')
        return redirect(url_for('admin_dashboard'))

    return render_template('create_staff.html')

def check_overdue_complaints():

    with app.app_context():

        overdue_complaints = models.Complaint.query.filter(
            models.Complaint.deadline_at <= datetime.now(),
            models.Complaint.status.in_(['Pending', 'In Progress'])
        ).all()

        for complaint in overdue_complaints:

            existing_escalation = models.Escalation.query.filter_by(
                complaint_id=complaint.complaint_id
            ).first()

            if not existing_escalation:

                escalation = models.Escalation(
                    complaint_id=complaint.complaint_id,
                    escalation_level=1,
                    reason='Complaint resolution deadline exceeded'
                )

                db.session.add(escalation)

        db.session.commit()


if __name__ == '__main__':

    with app.app_context():

        admin = models.User.query.filter_by(
            email='admin@gmail.com'
        ).first()

        if not admin:
            admin = models.User(
                name='System Admin',
                email='admin@gmail.com',
                password=generate_password_hash('Admin@12345'),
                role='admin'
            )
            db.session.add(admin)
            db.session.commit()

    scheduler = BackgroundScheduler()

    scheduler.add_job(
        func=check_overdue_complaints,
        trigger='interval',
        minutes=1,
        id='complaint_escalation',
        replace_existing=True
    )

    scheduler.start()

    app.run(debug=True, use_reloader=False)