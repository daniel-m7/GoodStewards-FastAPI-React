from fastapi import FastAPI, UploadFile, File, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List
import sys
import os
from datetime import datetime

# Add parent directory to path to import file_processor
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from file_processor import FileProcessor
from backend.database import get_db, engine
import backend.models as models
import backend.schemas as schemas

# Create database tables
models.Base.metadata.create_all(bind=engine)

# Initialize FastAPI app
app = FastAPI(
    title="GoodStewards API",
    description="Sales Tax Refund Assistant API",
    version="1.0.0"
)

# Configure CORS - allow React frontend to connect
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],  # React dev servers
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize file processor
file_processor = FileProcessor()


@app.get("/")
def read_root():
    """Health check endpoint"""
    return {
        "message": "GoodStewards API is running",
        "version": "1.0.0",
        "status": "healthy"
    }


@app.post("/api/upload", response_model=List[schemas.Receipt])
async def upload_files(
    files: List[UploadFile] = File(...),
    org_id: int = 1,  # Default to org_id 1 for now (will add auth later)
    db: Session = Depends(get_db)
):
    """
    Upload and process receipt/invoice files
    Accepts: PNG, JPG, JPEG, PDF
    Returns: List of extracted receipt data
    """
    results = []
    
    for file in files:
        try:
            # Use existing file_processor logic
            extracted_data = await file_processor.extract_receipt_data_async(file, "default")
            
            # Create receipt record in database
            db_receipt = models.Receipt(
                org_id=org_id,
                business_name=extracted_data.get('business_name'),
                purchase_date=extracted_data.get('purchase_date'),
                county=extracted_data.get('county'),
                subtotal_amount=extracted_data.get('subtotal_amount', 0.0),
                tax_amount=extracted_data.get('tax_amount', 0.0),
                tax_rate=extracted_data.get('tax_rate', 0.0),
                total_amount=extracted_data.get('total_amount', 0.0),
                expense_category=extracted_data.get('expense_category'),
                is_donation=extracted_data.get('is_donation', False),
                confidence_score=extracted_data.get('confidence_score', 0.0),
                document_type=extracted_data.get('document_type', 'receipt'),
                order_number=extracted_data.get('order_number'),
                ship_to_address=extracted_data.get('ship_to_address'),
                file_name=extracted_data.get('file_name'),
                file_size=extracted_data.get('file_size'),
                processed_at=datetime.utcnow()
            )
            
            db.add(db_receipt)
            db.commit()
            db.refresh(db_receipt)
            
            results.append(db_receipt)
            
        except Exception as e:
            # Log error but continue processing other files
            print(f"Error processing file {file.filename}: {str(e)}")
            continue
    
    return results


@app.get("/api/receipts", response_model=List[schemas.Receipt])
def get_receipts(
    skip: int = 0,
    limit: int = 100,
    org_id: int = 1,  # Default to org_id 1 for now
    db: Session = Depends(get_db)
):
    """Get all receipts for an organization"""
    receipts = db.query(models.Receipt)\
        .filter(models.Receipt.org_id == org_id)\
        .order_by(models.Receipt.purchase_date.desc())\
        .offset(skip)\
        .limit(limit)\
        .all()
    return receipts


@app.get("/api/receipts/{receipt_id}", response_model=schemas.Receipt)
def get_receipt(
    receipt_id: int,
    db: Session = Depends(get_db)
):
    """Get a specific receipt by ID"""
    receipt = db.query(models.Receipt)\
        .filter(models.Receipt.id == receipt_id)\
        .first()
    
    if not receipt:
        raise HTTPException(status_code=404, detail="Receipt not found")
    
    return receipt


@app.put("/api/receipts/{receipt_id}", response_model=schemas.Receipt)
def update_receipt(
    receipt_id: int,
    receipt_update: schemas.ReceiptUpdate,
    db: Session = Depends(get_db)
):
    """Update a receipt"""
    db_receipt = db.query(models.Receipt)\
        .filter(models.Receipt.id == receipt_id)\
        .first()
    
    if not db_receipt:
        raise HTTPException(status_code=404, detail="Receipt not found")
    
    # Update fields that are provided
    update_data = receipt_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_receipt, field, value)
    
    db_receipt.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(db_receipt)
    
    return db_receipt


@app.delete("/api/receipts/{receipt_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_receipt(
    receipt_id: int,
    db: Session = Depends(get_db)
):
    """Delete a receipt"""
    db_receipt = db.query(models.Receipt)\
        .filter(models.Receipt.id == receipt_id)\
        .first()
    
    if not db_receipt:
        raise HTTPException(status_code=404, detail="Receipt not found")
    
    db.delete(db_receipt)
    db.commit()
    
    return None


@app.get("/api/receipts/summary/stats", response_model=schemas.ReceiptSummary)
def get_receipt_summary(
    org_id: int = 1,
    db: Session = Depends(get_db)
):
    """Get summary statistics for receipts"""
    receipts = db.query(models.Receipt)\
        .filter(models.Receipt.org_id == org_id)\
        .all()
    
    total_receipts = len(receipts)
    total_tax_amount = sum(r.tax_amount or 0 for r in receipts)
    total_amount = sum(r.total_amount or 0 for r in receipts)
    
    # Group by county
    by_county = {}
    for receipt in receipts:
        county = receipt.county or "Unknown"
        if county not in by_county:
            by_county[county] = {
                "count": 0,
                "tax_amount": 0,
                "total_amount": 0
            }
        by_county[county]["count"] += 1
        by_county[county]["tax_amount"] += receipt.tax_amount or 0
        by_county[county]["total_amount"] += receipt.total_amount or 0
    
    return {
        "total_receipts": total_receipts,
        "total_tax_amount": total_tax_amount,
        "total_amount": total_amount,
        "by_county": by_county
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
