import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.database import SessionLocal, engine, Base
from app.models import User, FinancialRecord, UserRole, TransactionType
from app.auth import get_password_hash
from datetime import datetime, timedelta
import random

def create_sample_data():
    db = SessionLocal()
    
    try:
        Base.metadata.create_all(bind=engine)
        
        if db.query(User).count() > 0:
            print("Database already contains data. Skipping initialization.")
            return
        
        users = [
            User(
                username="admin",
                email="admin@example.com",
                hashed_password=get_password_hash("admin123")[:72],
                role=UserRole.ADMIN,
                is_active=True
            ),
            User(
                username="analyst1",
                email="analyst1@example.com",
                hashed_password=get_password_hash("analyst123")[:72],
                role=UserRole.ANALYST,
                is_active=True
            ),
            User(
                username="viewer1",
                email="viewer1@example.com",
                hashed_password=get_password_hash("viewer123")[:72],
                role=UserRole.VIEWER,
                is_active=True
            ),
            User(
                username="analyst2",
                email="analyst2@example.com",
                hashed_password=get_password_hash("analyst123")[:72],
                role=UserRole.ANALYST,
                is_active=True
            )
        ]
        
        for user in users:
            db.add(user)
        db.commit()
        
        for user in users:
            db.refresh(user)
        
        categories = ["Salary", "Food", "Transport", "Entertainment", "Utilities", "Healthcare", "Shopping", "Investment", "Rent", "Other"]
        
        sample_records = []
        for i in range(50):
            user = random.choice(users)
            transaction_type = random.choice([TransactionType.INCOME, TransactionType.EXPENSE])
            category = random.choice(categories)
            
            if transaction_type == TransactionType.INCOME:
                amount = random.uniform(1000, 10000)
                if category not in ["Salary", "Investment", "Other"]:
                    category = random.choice(["Salary", "Investment", "Other"])
            else:
                amount = random.uniform(50, 1000)
                if category in ["Salary", "Investment"]:
                    category = random.choice(["Food", "Transport", "Entertainment", "Utilities", "Healthcare", "Shopping", "Rent", "Other"])
            
            record = FinancialRecord(
                amount=round(amount, 2),
                transaction_type=transaction_type,
                category=category,
                description=f"Sample transaction {i+1}",
                date=datetime.utcnow() - timedelta(days=random.randint(0, 365)),
                owner_id=user.id
            )
            sample_records.append(record)
        
        for record in sample_records:
            db.add(record)
        
        db.commit()
        
        print("Sample data created successfully!")
        print("\nDefault users:")
        print("Admin: username='admin', password='admin123'")
        print("Analyst 1: username='analyst1', password='analyst123'")
        print("Analyst 2: username='analyst2', password='analyst123'")
        print("Viewer: username='viewer1', password='viewer123'")
        
    except Exception as e:
        print(f"Error creating sample data: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    create_sample_data()
