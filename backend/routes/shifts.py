from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from backend import models, schemas
from backend.database import get_db
from backend.services.shift_assignment import ShiftAssignmentAlgorithm
from backend.auth import get_current_user


router = APIRouter()

@router.post("/shifts/", response_model=schemas.Shift)
def create_shift(shift: schemas.ShiftCreate, db: Session = Depends(get_db)):
    db_shift = models.Shift(**shift.dict())
    db.add(db_shift)
    db.commit()
    db.refresh(db_shift)
    return db_shift

@router.post("/api/shifts/auto-assign")
async def auto_assign_shifts(
    shift_ids: list[int],
    location_priority: float = 0.4,
    certification_priority: float = 0.3,
    performance_priority: float = 0.3,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Check if user has permission
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to auto-assign shifts"
        )

    # Create shift assignment algorithm
    algorithm = ShiftAssignmentAlgorithm(db)

    # Run the algorithm
    assigned_shifts = algorithm.auto_assign_shifts(
        shift_ids=shift_ids,
        location_priority=location_priority,
        certification_priority=certification_priority,
        performance_priority=performance_priority
    )

    return {"assigned_shifts": len(assigned_shifts), "shifts": assigned_shifts}
