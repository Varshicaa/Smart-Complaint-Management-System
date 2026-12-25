Smart Complaint Management and Automated Escalation System

Problem Statement

Traditional complaint-handling processes can be slow and difficult to track. Complaints may remain unresolved due to improper assignment, lack of monitoring, and delays in response. This makes it difficult for users to know the status of their complaints.

Objectives

- To provide a simple platform for users to submit and track complaints.
- To automatically assign complaints to the appropriate staff based on their category.
- To monitor complaint deadlines and status updates.
- To automatically escalate unresolved complaints after the specified deadline.
- To help administrators monitor complaints and staff performance.

About the Project

This is a web-based application developed using Python Flask and MySQL to make complaint handling easier and more organized. It allows users to raise complaints, staff to manage assigned complaints, and administrators to monitor the overall process.

The system also tracks complaint deadlines and automatically escalates complaints that remain unresolved beyond the specified time.

Technologies Used

- Python (Flask)
- MySQL
- HTML
- CSS
- Flask-SQLAlchemy
- APScheduler

Key Features

- User registration and login
- Complaint submission and tracking
- Automatic department-based staff assignment
- Priority-based resolution deadlines
- Staff dashboard for status updates
- Complaint status history
- Automatic Level 1 escalation
- Admin dashboard and staff task monitoring

How to Run

1. Install Python and MySQL.
2. Clone the repository.
3. Install dependencies:

py -m pip install -r requirements.txt

4. Create the "complaint_system" database and import the provided SQL file.
5. Configure your database credentials using environment variables.
6. Run the application:

py app.py

7. Open "http://127.0.0.1:5000" in your browser.

