# Quick Start Guide - No Database Setup Required!

Your application is now configured to use **SQLite** - no database server setup needed!

## ✅ What's Already Done

- ✅ Backend Python dependencies installed
- ✅ Frontend npm packages installed (axios, react-dropzone)
- ✅ SQLite database configured (no server needed)
- ✅ `backend/__init__.py` created (fixes import issues)
- ✅ All files created and ready

## 🚀 Start the Application

You need **TWO** terminal windows:

### Terminal 1: Start Backend (FastAPI)

```bash
cd backend
python -m uvicorn main:app --reload --port 8000
```

**What you'll see:**
```
INFO:     Uvicorn running on http://127.0.0.1:8000
INFO:     Application startup complete.
```

**Visit:** http://localhost:8000/docs to see the API documentation

### Terminal 2: Start Frontend (React)

```bash
cd frontend
npm start
```

**What you'll see:**
```
Compiled successfully!
You can now view frontend in the browser.
  Local: http://localhost:3000
```

**Visit:** http://localhost:3000 to use the application

## 🎯 How to Use

1. **Drag and drop** receipt/invoice files (PNG, JPG, PDF) into the upload area
2. Files will be **automatically processed** using your existing BAML extraction
3. **View extracted data** in the receipt cards below
4. **Edit any receipt** by clicking the Edit button
5. **Delete receipts** by clicking the Delete button
6. **Monitor totals** in the summary dashboard at the top

## 🔍 Troubleshooting

### Import errors still showing in IDE?

1. **Reload your IDE window:** 
   - Press `Ctrl+Shift+P` (or `Cmd+Shift+P` on Mac)
   - Type "Developer: Reload Window"
   - Press Enter

2. **Check Python interpreter:**
   - Press `Ctrl+Shift+P`
   - Type "Python: Select Interpreter"
   - Select the interpreter from your `venv` folder

### Backend won't start?

- Make sure you're in the `backend` directory
- Verify virtual environment is active (you should see `(venv)` in terminal)
- Check that all packages are installed: `pip list | grep fastapi`

### Frontend won't start?

- Make sure you're in the `frontend` directory
- Try: `npm install` again
- Clear cache: `npm cache clean --force` then `npm install`

### Uploads not working?

- Ensure backend is running on port 8000
- Check browser console (F12) for errors
- Verify BAML API key is set in `.env` file

## 📂 Database

The SQLite database file `goodstewards.db` will be created automatically in the `backend` directory when you first upload a file.

**To view the database:**
- Use [DB Browser for SQLite](https://sqlitebrowser.org/)
- Or any SQLite viewer
- File location: `backend/goodstewards.db`

## 🔄 Switch to PostgreSQL Later

When ready for production, just change the `.env` file:

```bash
# Change from:
DATABASE_URL=sqlite:///goodstewards.db

# To:
DATABASE_URL=postgresql://username:password@localhost:5432/goodstewards
```

No code changes needed!

## 🎉 You're Ready!

Start both terminals and visit http://localhost:3000 to begin using your application!
