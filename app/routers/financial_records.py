from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, func
from typing import List, Optional
from datetime import datetime, date
from ..database import get_db
from ..models import FinancialRecord, User, TransactionType, UserRole
from ..schemas import FinancialRecord as FinancialRecordSchema, FinancialRecordCreate, FinancialRecordUpdate
from ..auth import get_current_user, require_min_role

router = APIRouter(prefix="/financial-records", tags=["financial-records"])

@router.post("/", response_model=FinancialRecordSchema, status_code=status.HTTP_201_CREATED)
def create_financial_record(
    record: FinancialRecordCreate, 
    db: Session = Depends(get_db), 
    current_user: User = Depends(require_min_role(UserRole.ANALYST))
):
    if current_user.role.value == "viewer":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Viewers cannot create financial records"
        )
    
    db_record = FinancialRecord(
        amount=record.amount,
        transaction_type=record.transaction_type,
        category=record.category,
        description=record.description,
        date=record.date,
        owner_id=current_user.id
    )
    db.add(db_record)
    db.commit()
    db.refresh(db_record)
    return db_record

@router.get("/", response_model=List[FinancialRecordSchema])
def read_financial_records(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    category: Optional[str] = Query(None),
    transaction_type: Optional[TransactionType] = Query(None),
    start_date: Optional[date] = Query(None),
    end_date: Optional[date] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(FinancialRecord)
    
    if current_user.role.value == "viewer":
        query = query.filter(FinancialRecord.owner_id == current_user.id)
    elif current_user.role.value == "analyst":
        query = query.filter(or_(FinancialRecord.owner_id == current_user.id, FinancialRecord.owner_id.in_(
            db.query(User.id).filter(User.role == "admin")
        )))
    
    if category:
        query = query.filter(FinancialRecord.category == category)
    
    if transaction_type:
        query = query.filter(FinancialRecord.transaction_type == transaction_type)
    
    if start_date:
        query = query.filter(FinancialRecord.date >= start_date)
    
    if end_date:
        query = query.filter(FinancialRecord.date <= end_date)
    
    records = query.order_by(FinancialRecord.date.desc()).offset(skip).limit(limit).all()
    return records

@router.get("/{record_id}", response_model=FinancialRecordSchema)
def read_financial_record(
    record_id: int, 
    db: Session = Depends(get_db), 
    current_user: User = Depends(get_current_user)
):
    record = db.query(FinancialRecord).filter(FinancialRecord.id == record_id).first()
    if record is None:
        raise HTTPException(status_code=404, detail="Financial record not found")
    
    if current_user.role.value == "viewer" and record.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions to view this record"
        )
    
    if current_user.role.value == "analyst" and record.owner_id != current_user.id:
        owner = db.query(User).filter(User.id == record.owner_id).first()
        if owner.role.value != "admin":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not enough permissions to view this record"
            )
    
    return record

@router.put("/{record_id}", response_model=FinancialRecordSchema)
def update_financial_record(
    record_id: int,
    record_update: FinancialRecordUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.role.value == "viewer":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Viewers cannot update financial records"
        )
    
    record = db.query(FinancialRecord).filter(FinancialRecord.id == record_id).first()
    if record is None:
        raise HTTPException(status_code=404, detail="Financial record not found")
    
    if current_user.role.value == "analyst" and record.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Analysts can only update their own records"
        )
    
    update_data = record_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(record, field, value)
    
    record.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(record)
    return record

@router.delete("/{record_id}")
def delete_financial_record(
    record_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.role.value == "viewer":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Viewers cannot delete financial records"
        )
    
    record = db.query(FinancialRecord).filter(FinancialRecord.id == record_id).first()
    if record is None:
        raise HTTPException(status_code=404, detail="Financial record not found")
    
    if current_user.role.value == "analyst" and record.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Analysts can only delete their own records"
        )
    
    db.delete(record)
    db.commit()
    return {"message": "Financial record deleted successfully"}
