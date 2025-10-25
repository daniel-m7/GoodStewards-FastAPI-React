# GoodStewards Backend API

FastAPI backend for the GoodStewards Sales Tax Refund Assistant.

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Configure PostgreSQL connection in `.env`:
```
DATABASE_URL=postgresql://username:password@localhost:5432/goodstewards
```

3. The database tables will be created automatically on first run.

4. Run the development server:
```bash
cd backend
uvicorn main:app --reload --port 8000
```

## API Endpoints

### Health Check
- `GET /` - API health check

### Receipts
- `POST /api/upload` - Upload and process receipt/invoice files
- `GET /api/receipts` - Get all receipts (paginated)
- `GET /api/receipts/{id}` - Get specific receipt
- `PUT /api/receipts/{id}` - Update receipt
- `DELETE /api/receipts/{id}` - Delete receipt
- `GET /api/receipts/summary/stats` - Get summary statistics

## Features

- Reuses existing file_processor.py for BAML-based receipt extraction
- PostgreSQL database with SQLAlchemy ORM
- Pydantic validation for API requests/responses
- CORS enabled for React frontend
- Auto-generated API documentation at `/docs`

## Next Steps

- Add JWT authentication
- Implement organization management
- Add form generation endpoints
- Enhance error handling
