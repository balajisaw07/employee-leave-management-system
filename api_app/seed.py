import os

from api_app.app import create_app, db
from api_app.app.models import Employee


app = create_app()

with app.app_context():
    db.create_all()
    admin_email = os.getenv("ADMIN_EMAIL", "admin@example.com")
    admin_password = os.getenv("ADMIN_PASSWORD")

    if not admin_password:
        raise RuntimeError("Set ADMIN_PASSWORD in the environment before seeding")

    admin = Employee.query.filter_by(email=admin_email.lower()).first()
    if admin:
        admin.full_name = "System Administrator"
        admin.role = "Admin"
        admin.is_active = True
        admin.set_password(admin_password)
    else:
        admin = Employee(full_name="System Administrator", email=admin_email.lower(), role="Admin", is_active=True)
        admin.set_password(admin_password)
        db.session.add(admin)
    employee_email = os.getenv("EMPLOYEE_EMAIL", "employee@example.com")
    employee_password = os.getenv("EMPLOYEE_PASSWORD")

    if employee_password:
        employee = Employee.query.filter_by(email=employee_email.lower()).first()
        if employee:
            employee.full_name = "Evaluation Employee"
            employee.role = "Employee"
            employee.is_active = True
            employee.set_password(employee_password)
        else:
            employee = Employee(full_name="Evaluation Employee", email=employee_email.lower(), role="Employee", is_active=True)
            employee.set_password(employee_password)
            db.session.add(employee)

    db.session.commit()
    print(f"Admin ready: {admin.email}")
    if employee_password:
        print(f"Employee ready: {employee_email}")
