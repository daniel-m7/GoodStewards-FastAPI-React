import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.database import engine, SessionLocal
from backend.models import Base, Organization

# Drop all existing tables and recreate
Base.metadata.drop_all(bind=engine)
Base.metadata.create_all(bind=engine)

# Create default organization
db = SessionLocal()
try:
    org = Organization(
        id=1,
        org_name="Sample Organization",
        username="admin",
        password_hash="dummy_hash",  # Not using auth yet
        org_address="123 Main St",
        org_city="Durham",
        org_state="NC",
        org_zip="27701",
        treasurer_name="Admin User",
        treasurer_email="admin@example.com"
    )
    db.add(org)
    db.commit()
    print("✅ Database reset and initialized! Organization created with ID=1")
finally:
    db.close()
