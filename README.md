# GoodStewards Sales Tax Refund Assistant

A Python/Streamlit web application that automates the North Carolina sales tax refund process for non-profit organizations.

## Features

- **User Authentication**: Simple username/password login system
- **Receipt Processing**: Upload and process PNG, JPEG, and PDF receipt files
- **BAML Integration**: Automated data extraction from receipt images
- **Data Review**: Interactive interface for reviewing and correcting extracted data
- **Form Generation**: Automated E585 and E536 PDF form creation
- **Export Functionality**: Download forms and data as ZIP archives

## Installation

1. **Clone or download the project files**

2. **Install Python dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables**:
   - Copy `.env` file and update with your BAML API key
   - Update `SECRET_KEY` for production use

4. **Run the application**:
   ```bash
   streamlit run app.py
   ```

5. **Access the application**:
   - Open your browser to `http://localhost:8501`

## Usage

### First Time Setup
1. Register your non-profit organization
2. Create login credentials
3. Login to access the main application

### Processing Receipts
1. **Upload**: Select receipt files (PNG, JPEG, PDF)
2. **Process**: Choose batch size and BAML client configuration
3. **Review**: Examine extracted data and make corrections
4. **Preview**: View form summaries and refund calculations
5. **Generate**: Create E585 and E536 PDF forms
6. **Download**: Get forms and data as ZIP archive

### Form Completion
- Generated forms have placeholder fields for sensitive information
- Treasurer must manually complete:
  - Treasurer name and phone number
  - Organization account ID
  - Federal Employer ID number
- Print, sign, and mail completed forms to NC Department of Revenue

## File Structure

```
├── app.py                 # Main Streamlit application
├── auth.py               # Authentication and user management
├── file_processor.py     # File upload and BAML integration
├── data_manager.py       # Database operations and data management
├── form_generator.py     # PDF form generation
├── requirements.txt      # Python dependencies
├── .env                 # Environment configuration
├── baml_src/            # BAML configuration files
│   ├── clients.baml
│   └── extract_receipts.baml
└── forms/               # NC Department of Revenue form templates
    ├── e585-Webfill-Final-01052021.pdf
    ├── E-536R_5-20-24_webfill_v1_Final.pdf
    └── e585_example_6-11-24_v.03.pdf
```

## Technical Stack

- **Framework**: Python 3.9+ with Streamlit
- **Database**: SQLite (development) / PostgreSQL (production)
- **PDF Processing**: PyPDF2, ReportLab
- **Image Processing**: Pillow (PIL)
- **Data Processing**: Pandas
- **Authentication**: bcrypt password hashing
- **ML Integration**: BAML for receipt data extraction

## Configuration

### Environment Variables
- `DATABASE_URL`: Database connection string
- `SECRET_KEY`: Application secret key
- `BAML_API_KEY`: BAML service API key
- `DEBUG`: Enable debug mode (True/False)

### BAML Configuration
- Update `baml_src/extract_receipts.baml` for custom extraction rules
- Configure multiple client profiles in `baml_src/clients.baml`

## Security Features

- Password hashing with bcrypt
- Session management
- No storage of sensitive data (phone numbers, account IDs)
- Temporary file cleanup after processing
- No permanent receipt image storage

## Deployment

### Local Development
```bash
streamlit run app.py
```

### Production Deployment
1. **Docker**: Use provided Dockerfile for containerization
2. **Cloud Platforms**: Deploy to AWS, GCP, or Azure
3. **Database**: Configure PostgreSQL for production
4. **SSL**: Enable HTTPS for secure access

## Support

For technical issues or feature requests, refer to the requirements documentation or contact the development team.

## License

This application is designed specifically for North Carolina non-profit organizations and their sales tax refund processes.
