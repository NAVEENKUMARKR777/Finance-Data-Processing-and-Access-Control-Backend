from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, extract, or_
from typing import List, Optional
from datetime import datetime, date, timedelta
from ..database import get_db
from ..models import FinancialRecord, User, TransactionType, UserRole
from ..schemas import FinancialRecord as FinancialRecordSchema, DashboardSummary
from ..auth import get_current_user, require_min_role

router = APIRouter(prefix="/dashboard", tags=["dashboard"])

@router.get("/summary", response_model=DashboardSummary)
def get_dashboard_summary(
    start_date: Optional[date] = Query(None),
    end_date: Optional[date] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(FinancialRecord)
    
    if current_user.role.value == "viewer":
        query = query.filter(FinancialRecord.owner_id == current_user.id)
    elif current_user.role.value == "analyst":
        query = query.filter(FinancialRecord.owner_id.in_(
            db.query(User.id).filter(or_(User.id == current_user.id, User.role == "admin"))
        ))
    
    if start_date:
        query = query.filter(FinancialRecord.date >= start_date)
    if end_date:
        query = query.filter(FinancialRecord.date <= end_date)
    
    income_total = query.filter(FinancialRecord.transaction_type == TransactionType.INCOME).with_entities(
        func.sum(FinancialRecord.amount)
    ).scalar() or 0.0
    
    expense_total = query.filter(FinancialRecord.transaction_type == TransactionType.EXPENSE).with_entities(
        func.sum(FinancialRecord.amount)
    ).scalar() or 0.0
    
    net_balance = income_total - expense_total
    
    category_totals = query.with_entities(
        FinancialRecord.category,
        func.sum(FinancialRecord.amount).label("total")
    ).group_by(FinancialRecord.category).all()
    
    category_dict = {category: float(total) for category, total in category_totals}
    
    recent_activity = query.order_by(FinancialRecord.date.desc()).limit(10).all()
    
    monthly_trends = query.with_entities(
        extract('year', FinancialRecord.date).label('year'),
        extract('month', FinancialRecord.date).label('month'),
        FinancialRecord.transaction_type,
        func.sum(FinancialRecord.amount).label('total')
    ).group_by(
        extract('year', FinancialRecord.date),
        extract('month', FinancialRecord.date),
        FinancialRecord.transaction_type
    ).order_by('year', 'month').all()
    
    trends_dict = {}
    for year, month, trans_type, total in monthly_trends:
        key = f"{int(year)}-{int(month):02d}"
        if key not in trends_dict:
            trends_dict[key] = {"income": 0.0, "expense": 0.0}
        trends_dict[key][trans_type.value] = float(total)
    
    return DashboardSummary(
        total_income=float(income_total),
        total_expenses=float(expense_total),
        net_balance=float(net_balance),
        category_totals=category_dict,
        recent_activity=recent_activity,
        monthly_trends=trends_dict
    )

@router.get("/analytics")
def get_analytics(
    period: str = Query("monthly", regex="^(weekly|monthly|yearly)$"),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_min_role(UserRole.ANALYST))
):
    query = db.query(FinancialRecord)
    
    if current_user.role.value == "analyst":
        query = query.filter(FinancialRecord.owner_id.in_(
            db.query(User.id).filter(or_(User.id == current_user.id, User.role == "admin"))
        ))
    
    if period == "weekly":
        time_unit = extract('week', FinancialRecord.date)
        date_format = func.strftime("%Y-W%W", FinancialRecord.date)
    elif period == "monthly":
        time_unit = extract('month', FinancialRecord.date)
        date_format = func.strftime("%Y-%m", FinancialRecord.date)
    else:
        time_unit = extract('year', FinancialRecord.date)
        date_format = func.strftime("%Y", FinancialRecord.date)
    
    analytics = query.with_entities(
        date_format.label('period'),
        FinancialRecord.transaction_type,
        func.count(FinancialRecord.id).label('count'),
        func.sum(FinancialRecord.amount).label('total'),
        func.avg(FinancialRecord.amount).label('average')
    ).group_by(
        date_format,
        FinancialRecord.transaction_type
    ).order_by('period').all()
    
    result = []
    for period_key, trans_type, count, total, avg in analytics:
        result.append({
            "period": period_key,
            "transaction_type": trans_type.value,
            "count": int(count),
            "total": float(total),
            "average": float(avg)
        })
    
    return {"analytics": result}

@router.get("/categories")
def get_category_breakdown(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(FinancialRecord)
    
    if current_user.role.value == "viewer":
        query = query.filter(FinancialRecord.owner_id == current_user.id)
    elif current_user.role.value == "analyst":
        query = query.filter(FinancialRecord.owner_id.in_(
            db.query(User.id).filter(or_(User.id == current_user.id, User.role == "admin"))
        ))
    
    category_breakdown = query.with_entities(
        FinancialRecord.category,
        FinancialRecord.transaction_type,
        func.count(FinancialRecord.id).label('count'),
        func.sum(FinancialRecord.amount).label('total')
    ).group_by(
        FinancialRecord.category,
        FinancialRecord.transaction_type
    ).order_by(FinancialRecord.category).all()
    
    result = {}
    for category, trans_type, count, total in category_breakdown:
        if category not in result:
            result[category] = {"income": {"count": 0, "total": 0.0}, "expense": {"count": 0, "total": 0.0}}
        result[category][trans_type.value]["count"] = int(count)
        result[category][trans_type.value]["total"] = float(total)
    
    return {"categories": result}
