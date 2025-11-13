import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from datetime import date, time

from backend.models import Base, Employee, Shift, Client, Site, Certification
from backend.services.shift_assignment import ShiftAssignmentAlgorithm

# Setup in-memory SQLite database for testing
engine = create_engine("sqlite:///:memory:")
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@pytest.fixture(scope="function")
def db_session():
    Base.metadata.create_all(bind=engine)
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)

def test_auto_assign_shifts_with_non_overlapping_shifts(db_session):
    # Add test data
    employee = Employee(id=1, first_name="Test", last_name="Employee", status="Active", location="Test Location", rating=5.0)
    client = Client(id=1, name="Test Client", type="Test Type", location="Test Location", address="Test Address", contact_name="Test Contact", contact_email="test@test.com", contact_phone="1234567890", status="Active")
    site = Site(id=1, client_id=1, name="Test Site", address="Test Address", location="Test Location", status="Active")

    shift1 = Shift(id=1, date=date(2024, 1, 1), start_time="09:00", end_time="12:00", required_officers=1, status="Unassigned", client_id=1, site_id=1)
    shift2 = Shift(id=2, date=date(2024, 1, 1), start_time="12:00", end_time="17:00", required_officers=1, status="Unassigned", client_id=1, site_id=1)

    certification = Certification(id=1, employee_id=1, certification_type="SIA License")

    db_session.add_all([employee, client, site, shift1, shift2, certification])
    db_session.commit()

    # Run the algorithm
    algorithm = ShiftAssignmentAlgorithm(db_session)
    algorithm.auto_assign_shifts(shift_ids=[1, 2])

    # Check the results
    db_session.refresh(shift1)
    db_session.refresh(shift2)

    assert shift1.status == "Assigned"
    assert shift2.status == "Assigned"
    assert len(shift1.employees) == 1
    assert len(shift2.employees) == 1
    assert shift1.employees[0].id == 1
    assert shift2.employees[0].id == 1
