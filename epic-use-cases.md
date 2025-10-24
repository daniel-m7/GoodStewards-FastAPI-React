# GoodStewards Web Application Requirements

## Epic
A non-profit organization treasurer needs an efficient and effective mechanism for automating the sales tax capture, processing, and refund process so that the organization receives its rightful sales tax refund in a timely manner without forfeiting it.

## Current Process
Currently, a volunteer treasurer at a North Carolina non-profit organization stores expense receipts in a shared Google Drive folder. Using a spreadsheet template, they calculate the relevant sales tax refund fields and use them as input for preparing E585 and E586 forms for the NC Department of Revenue for each half of the year. These forms are then submitted to the NC Department of Revenue, which accepts forms retroactively for up to 3 years. The NC Department of Revenue processes the forms and sends a refund back to the non-profit organization. The treasurer then deposits the refund into the organization's bank account.

## Challenges
- The volunteer treasurer lacks time to manually process the sales tax refund workflow
- The treasurer is unfamiliar with the sales tax refund process
- The treasurer is unfamiliar with NC Department of Revenue forms

## Web Application Features

### User Registration and Authentication
- The treasurer can register the non-profit organization with the following information:
    - Organization name
    - Organization address (street, city, state, zip code)
    - Treasurer name
    - Treasurer email address
- The treasurer can log in using username/password authentication with session persistence

### Receipt Upload and Processing
- The application enables bulk receipt upload from a shared Google Drive folder
- Supported file formats: PNG, JPEG, and PDF files
- Receipt processing occurs asynchronously in batches of 10 with corresponding BAML client configurations
- Progress is displayed to the treasurer during processing
- If BAML errors occur, the treasurer can retry processing using different BAML client configurations

### Data Extraction
For each receipt, the application extracts and infers the following fields using BAML and the [extract_receipts.baml](baml_src/extract_receipts.baml) file:
- Business name
- Purchase date
- County
- Subtotal amount
- Tax amount
- Tax rate
- Total amount
- Expense category
- Donation status
- Tax breakdowns
- Confidence score for key fields

### Data Review and Management
- Extracted data is automatically ordered by purchase date and displayed in a table
- Each row displays: confidence score, purchase date, county, subtotal amount, tax amount, total amount, and expense category
- When expanding a row, the treasurer can view the receipt image all extracted data and make corrections
- Use a threashold of 0.8 for confidence score to mark rows as low confidence and highlight them in red
- Rows with non-refundable categories (per [E585 Webfill template](forms/e585-Webfill-Final-01052021.pdf)) are marked accordingly
- The treasurer can expand each row to view full details, compare with the receipt image, and make corrections
- All corrections are tracked for quality assurance and accuracy improvement

### Form Preview and Generation
- A preview of key E585 and E586 form fields is displayed below the extracted data
- The preview includes:
    - Data aggregated by half-year periods
    - Dropdown to select the current half-year period
    - Data aggregated by county
    - Total refund amount highlighted in larger font
- After data review, the treasurer can generate pre-filled E585 and E586 PDF forms for each half-year

### PDF Form Generation Process
The PDF generation strictly adheres to instructions from these NC Department of Revenue forms:
- [E585 Webfill template](forms/e585-Webfill-Final-01052021.pdf)
- [E536 Webfill template](forms/E-536R_5-20-24_webfill_v1_Final.pdf)
- [E585 Example](forms/e585_example_6-11-24_v.03.pdf)

**Generation Process:**
- Data for each half-year is aggregated to compute relevant E585 and E586 form fields
- All form fields are pre-filled except the following (excluded for privacy and security):
    - Treasurer name
    - Treasurer phone number
    - Account ID
    - Federal Employer ID Number
- Receipts in non-refundable categories are excluded from forms
- If multiple counties are present, a separate E-536 form is generated for each county

### Download and Export
- After form generation, the treasurer can download:
    - Pre-filled PDF forms
    - Extracted data as CSV
    - All files packaged in a ZIP archive
- The treasurer can then update, print, sign, and mail the forms to the NC Department of Revenue (outside application scope)   

## Technical Architecture

### **Technology Stack**
- **Backend Framework:** Python with Streamlit for rapid web application development
- **Data Processing:** Python libraries for receipt processing and form generation
- **Machine Learning:** BAML integration for receipt data extraction
- **File Processing:** Python libraries for PDF, PNG, and JPEG handling
- **Authentication:** Simple username/password with session management
- **Database:** SQLite for development, PostgreSQL for production
- **Deployment:** Docker containers with cloud deployment capability

### **Required Python Libraries**
- **Core Framework:** `streamlit` for web interface
- **File Processing:** `Pillow` (PIL), `PyPDF2` or `pdfplumber` for document handling
- **PDF Generation:** `reportlab` or `fpdf` for form creation
- **Data Processing:** `pandas` for data manipulation and CSV export
- **Authentication:** `streamlit-authenticator` for username/password login
- **Password Security:** `bcrypt` or `argon2` for password hashing
- **Database:** `sqlite3` (built-in) or `psycopg2` for PostgreSQL
- **HTTP Requests:** `requests` for external API calls
- **File Upload:** `streamlit-dropzone` for enhanced file upload experience
- **Progress Tracking:** `streamlit-progress-bar` for batch processing visualization

### **Development Environment**
- **Python Version:** 3.9+ for compatibility with all dependencies
- **Package Management:** `requirements.txt` or `poetry` for dependency management
- **Environment Variables:** `.env` files for configuration management
- **Testing Framework:** `pytest` for unit and integration testing
- **Code Quality:** `black` for formatting, `flake8` for linting

## Security and Privacy Constraints
- **Sensitive Data Protection:** The application must not store:
    - Treasurer's phone number, account ID, or federal employer ID number
    - Organization's account ID, federal employer ID number, or other sensitive data
    - E585 and E586 form data
    - NC Department of Revenue form data
- **Receipt Storage:** The application must not store receipt images permanently; temporary processing only
- **Data Handling:** All sensitive information is excluded from forms intentionally for privacy and security compliance


