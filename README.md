# GoodStewards FastAPI + React Migration

A modern web application for managing sales tax refund receipts and invoices, migrated from Streamlit to FastAPI + React + PostgreSQL.

## Project Structure

```
good-stewards-fastapi-react/
├── backend/                 # FastAPI backend
│   ├── main.py             # API routes and application entry
│   ├── models.py           # SQLAlchemy database models
│   ├── schemas.py          # Pydantic schemas for validation
│   ├── database.py         # Database configuration
│   ├── requirements.txt    # Python dependencies
│   └── README.md          # Backend documentation
│
├── frontend/               # React frontend
│   ├── public/            # Static files
│   ├── src/
│   │   ├── components/    # React components
│   │   │   ├── FileUpload.js
│   │   │   ├── FileUpload.css
│   │   │   ├── ReceiptTable.js
│   │   │   └── ReceiptTable.css
│   │   ├── App.js         # Main application component
│   │   ├── App.css        # Application styles
│   │   └── index.js       # React entry point
│   ├── package.json       # Node dependencies
│   └── README.md          # Frontend documentation
│
├── file_processor.py      # Receipt/invoice processing (unchanged)
├── baml_client/          # BAML client for AI extraction (unchanged)
├── baml_src/             # BAML configuration (unchanged)
└── .env                  # Environment configuration
```

## Features

✅ **FastAPI Backend**
- RESTful API with auto-generated documentation
- PostgreSQL database with SQLAlchemy ORM
- Async file processing with existing BAML integration
- CRUD operations for receipts
- Summary statistics endpoint

✅ **React Frontend**
- Modern, responsive UI
- Drag-and-drop file upload
- Real-time processing feedback
- Inline receipt editing
- Summary dashboard

✅ **Preserved Functionality**
- All existing file processing logic (file_processor.py)
- BAML AI extraction for receipts and invoices
- Support for PNG, JPG, JPEG, and PDF files
- Invoice and receipt detection

## Prerequisites

- Python 3.11+
- Node.js 16+
- PostgreSQL 12+
- Existing BAML API key (for receipt extraction)

## Setup Instructions

### 1. PostgreSQL Setup

Create a new database for the application:

```bash
# Using psql
createdb goodstewards

# Or using PostgreSQL GUI tools
```

### 2. Backend Setup

```bash
# Install Python dependencies
pip install -r backend/requirements.txt

# Configure environment variables
# Create a .env file in the project root:
DATABASE_URL=postgresql://your_username:your_password@localhost:5432/goodstewards

# The backend will automatically create database tables on first run
```

### 3. Frontend Setup

```bash
# Install Node dependencies
cd frontend
npm install
cd ..
```

## Running the Application

You'll need to run both the backend and frontend simultaneously in separate terminals.

### Terminal 1 - Backend (FastAPI)

```bash
# From project root
cd backend
uvicorn main:app --reload --port 8000
```

The API will be available at:
- **API**: http://localhost:8000
- **Interactive API Docs**: http://localhost:8000/docs
- **Alternative Docs**: http://localhost:8000/redoc

### Terminal 2 - Frontend (React)

```bash
# From project root
cd frontend
npm start
```

The React app will open automatically at:
- **Frontend**: http://localhost:3000

## API Endpoints

### Health Check
- `GET /` - API status check

### Receipts
- `POST /api/upload` - Upload and process receipt/invoice files
- `GET /api/receipts` - Get all receipts (supports pagination)
- `GET /api/receipts/{id}` - Get specific receipt
- `PUT /api/receipts/{id}` - Update receipt
- `DELETE /api/receipts/{id}` - Delete receipt
- `GET /api/receipts/summary/stats` - Get summary statistics

## Usage

1. **Start both servers** (backend and frontend)
2. **Open http://localhost:3000** in your browser
3. **Upload files** by dragging and dropping or clicking the upload area
4. **View extracted data** in the receipt cards below
5. **Edit receipts** by clicking the Edit button on any card
6. **Delete receipts** by clicking the Delete button
7. **Monitor statistics** in the summary dashboard at the top

## Key Differences from Streamlit Version

| Feature | Streamlit | FastAPI + React |
|---------|-----------|-----------------|
| **Architecture** | Monolithic | Separate frontend/backend |
| **Database** | SQLite | PostgreSQL |
| **UI Updates** | Full page reload | Component-based updates |
| **File Processing** | Synchronous display | Async with progress feedback |
| **Deployment** | Single app | Independent services |
| **API** | Built-in | FastAPI with documentation |
| **Customization** | Limited | Full control |

## What Was Kept

✅ **file_processor.py** - No changes, works as-is  
✅ **BAML integration** - Existing AI extraction logic  
✅ **Business logic** - All receipt/invoice processing  
✅ **Form generation** - Ready to integrate  

## What Was Changed

🔄 **app.py** → Split into:
  - `backend/main.py` (API routes)
  - `frontend/src/App.js` (UI)

🔄 **auth.py** → Will be integrated with JWT in future  
🔄 **data_manager.py** → Replaced by SQLAlchemy models  
🔄 **Database** → SQLite → PostgreSQL  

## Development Tips

### Backend Development
- API docs auto-update at http://localhost:8000/docs
- Use `--reload` flag for hot reloading
- Check logs in terminal for errors

### Frontend Development
- Changes auto-refresh in browser
- Check browser console for errors
- Use React DevTools for debugging

### Database
- View data using tools like pgAdmin or DBeaver
- Tables are created automatically on first run
- Connection string in .env file

## Troubleshooting

### Backend won't start
- ✓ Check PostgreSQL is running
- ✓ Verify DATABASE_URL in .env
- ✓ Ensure all dependencies installed
- ✓ Check port 8000 is available

### Frontend won't start
- ✓ Run `npm install` in frontend directory
- ✓ Check port 3000 is available
- ✓ Verify Node.js version (16+)

### Can't upload files
- ✓ Ensure backend is running on port 8000
- ✓ Check CORS settings in backend/main.py
- ✓ Verify file types (PNG, JPG, PDF)

### No receipts showing
- ✓ Check backend API at http://localhost:8000/api/receipts
- ✓ Verify database connection
- ✓ Check browser console for errors

## Next Steps / Roadmap

- [ ] Add JWT authentication
- [ ] Implement organization management
- [ ] Add PDF form generation endpoints
- [ ] Enhanced error handling
- [ ] Unit and integration tests
- [ ] Docker containerization
- [ ] Production deployment guide
- [ ] CI/CD pipeline

## Technology Stack

**Backend:**
- FastAPI 0.104.1
- SQLAlchemy 2.0.23
- PostgreSQL (psycopg2-binary 2.9.9)
- Pydantic 2.5.0
- BAML for AI extraction

**Frontend:**
- React 18
- Axios for HTTP requests
- React Dropzone for file uploads

**Processing:**
- Pillow for image handling
- PyPDF2 for PDF processing
- BAML-py for AI extraction

## License

Same as original GoodStewards project.

## Support

For issues or questions:
1. Check the troubleshooting section
2. Review API documentation at http://localhost:8000/docs
3. Check browser and terminal logs
4. Review the original Streamlit code for business logic reference
