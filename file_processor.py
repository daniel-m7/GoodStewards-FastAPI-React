import os
import tempfile
from datetime import datetime
from PIL import Image
import PyPDF2
from io import BytesIO
import logging
import baml_client
from baml_client.async_client import b
import json
import time
import asyncio
import platform

# Windows-specific async setup
if platform.system() == 'Windows':
    try:
        import nest_asyncio
        nest_asyncio.apply()
    except ImportError:
        pass

# Configure logging
logging.basicConfig(level=logging.DEBUG, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class FileProcessor:
    """Handles file processing and BAML integration for receipt data extraction"""
    
    def __init__(self):
        self.supported_formats = ['png', 'jpg', 'jpeg', 'pdf']
    
    async def extract_receipt_data_async(self, uploaded_file, baml_client_config="default"):
        """Extract data from a receipt file using BAML - Async version"""
        try:
            logger.info(f"Starting extraction for file: {uploaded_file.name}")
            # Determine file type
            file_extension = uploaded_file.name.lower().split('.')[-1]
            
            if file_extension not in self.supported_formats:
                raise ValueError(f"Unsupported file format: {file_extension}")
            
            # Process based on file type
            if file_extension == 'pdf':
                # Use enhanced PDF processing that handles both invoices and receipts
                extracted_data = await self._process_pdf_document_async(uploaded_file, baml_client_config)
            else:
                extracted_data = await self._process_image_receipt_async(uploaded_file, baml_client_config)
            
            # Validate extracted data
            validation_errors = self.validate_extracted_data(extracted_data)
            if validation_errors:
                logger.warning(f"Validation errors for {uploaded_file.name}: {validation_errors}")
            
            # Add metadata
            extracted_data['file_name'] = uploaded_file.name
            extracted_data['file_size'] = uploaded_file.size
            extracted_data['processed_at'] = datetime.now().isoformat()
            
            return extracted_data
            
        except Exception as e:
            logger.error(f"Error processing file {uploaded_file.name}: {str(e)}")
            raise Exception(f"Error processing file {uploaded_file.name}: {str(e)}")
    
    def extract_receipt_data(self, uploaded_file, baml_client_config="default"):
        """Extract data from a receipt file using BAML - Sync wrapper"""
        return asyncio.run(self.extract_receipt_data_async(uploaded_file, baml_client_config))
    
    async def _process_image_receipt_async(self, uploaded_file, baml_client_config):
        """Process image receipt files - Async Windows-compatible version"""
        tmp_file_path = None
        try:
            # Get file content as bytes
            file_content = uploaded_file.getvalue()
            
            # Create temporary file
            with tempfile.NamedTemporaryFile(delete=False, suffix=f".{uploaded_file.name.split('.')[-1]}") as tmp_file:
                tmp_file.write(file_content)
                tmp_file_path = tmp_file.name
                
                # Ensure file is written to disk
                tmp_file.flush()
                if hasattr(tmp_file, 'fileno'):
                    try:
                        os.fsync(tmp_file.fileno())
                    except (OSError, AttributeError):
                        # Windows may not support fsync on all file types
                        pass
            
            # Small delay to ensure file is fully written (Windows-specific)
            await asyncio.sleep(0.1)
            
            # Open and validate image using BytesIO to avoid file locking issues
            image_bytes = BytesIO(file_content)
            image = Image.open(image_bytes)
            
            # Convert to RGB if necessary
            if image.mode != 'RGB':
                image = image.convert('RGB')
            
            # Close the image to release any file handles
            image.close()
            
            # Call BAML for extraction
            extracted_data = await self._call_baml_extraction_async(tmp_file_path, baml_client_config)
            
            return extracted_data
            
        except Exception as e:
            logger.error(f"Error processing image {uploaded_file.name}: {str(e)}")
            raise e
        finally:
            # Clean up temporary file with retry logic for Windows
            if tmp_file_path and os.path.exists(tmp_file_path):
                self._safe_delete_file(tmp_file_path)
    
    def _process_image_receipt(self, uploaded_file, baml_client_config):
        """Process image receipt files - Windows-compatible version"""
        return asyncio.run(self._process_image_receipt_async(uploaded_file, baml_client_config))
    
    async def _process_pdf_document_async(self, uploaded_file, baml_client_config):
        """Process PDF documents - Auto-detect if it's an invoice or receipt"""
        tmp_file_path = None
        try:
            # Get file content as bytes
            file_content = uploaded_file.getvalue()
            
            # Create temporary file
            with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp_file:
                tmp_file.write(file_content)
                tmp_file_path = tmp_file.name
                tmp_file.flush()
            
            await asyncio.sleep(0.1)  # Windows compatibility
            
            # Determine if this is an invoice or receipt based on content
            is_invoice = await self._detect_pdf_type(tmp_file_path)
            
            if is_invoice:
                # Use ExtractInvoiceOrderData BAML function
                extracted_data = await self._call_baml_invoice_extraction_async(tmp_file_path, baml_client_config)
            else:
                # Use ExtractReceiptsData BAML function (existing logic)
                extracted_data = await self._call_baml_pdf_receipt_extraction_async(tmp_file_path, baml_client_config)
            
            return extracted_data
            
        except Exception as e:
            logger.error(f"Error processing PDF {uploaded_file.name}: {str(e)}")
            raise e
        finally:
            if tmp_file_path and os.path.exists(tmp_file_path):
                self._safe_delete_file(tmp_file_path)

    async def _detect_pdf_type(self, pdf_path):
        """Detect if PDF is an invoice or receipt based on content analysis"""
        try:
            pdf_reader = PyPDF2.PdfReader(pdf_path)
            text_content = ""
            
            # Extract text from first few pages
            for page_num in range(min(3, len(pdf_reader.pages))):
                text_content += pdf_reader.pages[page_num].extract_text().lower()
            
            # Invoice indicators
            invoice_keywords = [
                'invoice', 'purchase order', 'po number', 'order number',
                'bill to', 'ship to', 'invoice number', 'invoice date',
                'net terms', 'due date', 'purchase order number'
            ]
            
            # Receipt indicators  
            receipt_keywords = [
                'receipt', 'thank you', 'cash register', 'store number',
                'cashier', 'change due', 'tender', 'credit card'
            ]
            
            invoice_score = sum(1 for keyword in invoice_keywords if keyword in text_content)
            receipt_score = sum(1 for keyword in receipt_keywords if keyword in text_content)
            
            # Default to invoice if unclear (since PDFs are more likely to be invoices)
            return invoice_score >= receipt_score
            
        except Exception as e:
            logger.warning(f"Error detecting PDF type: {e}")
            return True  # Default to invoice

    async def _call_baml_invoice_extraction_async(self, file_path, baml_client_config):
        """Call BAML ExtractInvoiceOrderData function for PDF invoices"""
        try:
            import base64
            
            # Convert PDF to base64 for BAML
            with open(file_path, "rb") as pdf_file:
                base64_pdf = base64.b64encode(pdf_file.read()).decode('utf-8')
                pdf_data = f"data:application/pdf;base64,{base64_pdf}"
            
            # Call BAML ExtractInvoiceOrderData function
            result = await b.ExtractInvoiceOrderData([{"url": pdf_data}])
            
            if result and len(result) > 0:
                invoice_data = result[0]
                
                # Transform InvoiceOrderData to ReceiptData format
                extracted_data = self._transform_invoice_to_receipt_format(invoice_data)
                return extracted_data
            else:
                raise Exception("No data extracted from invoice")
                
        except Exception as e:
            logger.error(f"BAML invoice extraction failed: {str(e)}")
            raise Exception(f"BAML invoice extraction failed: {str(e)}")

    def _transform_invoice_to_receipt_format(self, invoice_data):
        """Transform InvoiceOrderData to ReceiptData format for consistent UI"""
        try:
            # Parse date string to date object
            purchase_date = datetime.strptime(invoice_data.order_date, '%Y-%m-%d').date()
            
            # Extract county from ship_to_address if not provided
            county = invoice_data.ship_to_county
            if not county and invoice_data.ship_to_address:
                county = self._extract_county_from_address(invoice_data.ship_to_address)
            
            # Calculate tax rate
            tax_rate = 0.0
            if invoice_data.total_before_tax > 0:
                tax_rate = invoice_data.tax_amount / invoice_data.total_before_tax
            
            return {
                'business_name': f"Invoice: {invoice_data.order_number}",
                'purchase_date': purchase_date,
                'county': county or 'Durham',  # Default fallback
                'subtotal_amount': invoice_data.total_before_tax,
                'tax_amount': invoice_data.tax_amount,
                'tax_rate': tax_rate,
                'total_amount': invoice_data.total_amount,
                'expense_category': invoice_data.expense_category,
                'is_donation': invoice_data.is_donation,
                'tax_breakdowns': [],  # Invoices typically don't have detailed tax breakdowns
                'confidence_score': invoice_data.key_fields_confidence_score,
                'document_type': 'invoice',  # Add metadata to distinguish
                'order_number': invoice_data.order_number,
                'ship_to_address': invoice_data.ship_to_address
            }
            
        except Exception as e:
            logger.error(f"Error transforming invoice data: {e}")
            # Return fallback data
            return {
                'business_name': 'Invoice (Processing Error)',
                'purchase_date': datetime.now().date(),
                'county': 'Durham',
                'subtotal_amount': 0.0,
                'tax_amount': 0.0,
                'tax_rate': 0.0,
                'total_amount': 0.0,
                'expense_category': 'Other',
                'is_donation': False,
                'tax_breakdowns': [],
                'confidence_score': 0.5,
                'document_type': 'invoice'
            }

    def _extract_county_from_address(self, address):
        """Extract NC county from address string"""
        nc_counties = self.get_nc_counties()
        address_lower = address.lower()
        
        for county in nc_counties:
            if county.lower() in address_lower:
                return county
        
        # Check for major NC cities and map to counties
        city_to_county = {
            'durham': 'Durham',
            'raleigh': 'Wake',
            'chapel hill': 'Orange',
            'charlotte': 'Mecklenburg',
            'winston-salem': 'Forsyth',
            'greensboro': 'Guilford',
            'fayetteville': 'Cumberland',
            'wilmington': 'New Hanover'
        }
        
        for city, county in city_to_county.items():
            if city in address_lower:
                return county
        
        return None

    def _safe_delete_file(self, file_path, max_retries=3, retry_delay=0.5):
        """Safely delete a file with retry logic for Windows file locking issues"""
        for attempt in range(max_retries):
            try:
                if os.path.exists(file_path):
                    os.unlink(file_path)
                    logger.debug(f"Successfully deleted temporary file: {file_path}")
                    break
            except (OSError, PermissionError) as e:
                if attempt < max_retries - 1:
                    logger.warning(f"Failed to delete {file_path} on attempt {attempt + 1}: {e}")
                    time.sleep(retry_delay)
                else:
                    logger.error(f"Failed to delete temporary file {file_path} after {max_retries} attempts: {e}")
                    # On Windows, sometimes files are marked for deletion but not immediately removed
                    # This is usually not a critical issue as the OS will clean them up later

    async def _call_baml_extraction_async(self, file_path, baml_client_config):
        """Call BAML service for image-based extraction - Async version"""
        try:
            # Use generated BAML client to extract receipt data
            # Convert image to base64 for BAML (OpenAI can't access local file:// URLs)
            import base64
            
            with open(file_path, "rb") as image_file:
                base64_image = base64.b64encode(image_file.read()).decode('utf-8')
                image_data = f"data:image/png;base64,{base64_image}"
            
            # Call BAML async function directly
            result = await b.ExtractReceiptData([{"url": image_data}])
            
            if result and len(result) > 0:
                receipt_data = result[0]
                
                # Convert BAML result to our expected format
                extracted_data = {
                    'business_name': receipt_data.business_name,
                    'purchase_date': datetime.strptime(receipt_data.purchase_date, '%Y-%m-%d').date(),
                    'county': receipt_data.county,
                    'subtotal_amount': receipt_data.subtotal_amount,
                    'tax_amount': receipt_data.tax_amount,
                    'tax_rate': receipt_data.tax_rate,
                    'total_amount': receipt_data.total_amount,
                    'expense_category': receipt_data.expense_category,
                    'is_donation': receipt_data.is_donation,
                    'tax_breakdowns': [
                        {
                            'type': breakdown.tax_type.value,
                            'amount': breakdown.amount
                        } for breakdown in receipt_data.tax_breakdowns
                    ],
                    'confidence_score': receipt_data.key_fields_confidence_score
                }
                
                return extracted_data
            else:
                # Fallback if no results
                raise Exception("No data extracted from receipt")
            
        except Exception as e:
            logger.error(f"BAML extraction failed: {str(e)}")
            raise Exception(f"BAML extraction failed: {str(e)}")
    
    def _call_baml_extraction(self, file_path, baml_client_config):
        """Call BAML service for image-based extraction - Sync wrapper"""
        return asyncio.run(self._call_baml_extraction_async(file_path, baml_client_config))
    
    async def _call_baml_extraction_text_async(self, text_content, baml_client_config):
        """Call BAML service for text-based extraction - Async version"""
        try:
            # For PDF text extraction, we'll create a temporary text file and pass it to BAML
            # Note: BAML ExtractReceiptData expects images, so this is a simplified approach
            # In production, you might want a separate BAML function for text extraction
            
            # Create a temporary text file with the extracted content
            with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as tmp_file:
                tmp_file.write(f"Receipt Text Content:\n{text_content}")
                tmp_file_path = tmp_file.name
            
            try:
                # For now, use a fallback approach since BAML function expects images
                # You could extend the BAML configuration to handle text input
                await asyncio.sleep(0.5)  # Simulate async processing
                
                fallback_data = {
                    'business_name': 'PDF Business (Text Extracted)',
                    'purchase_date': datetime.now().date(),
                    'county': 'Durham',
                    'subtotal_amount': 45.50,
                    'tax_amount': 3.64,
                    'tax_rate': 0.08,
                    'total_amount': 49.14,
                    'expense_category': 'Supplies',
                    'is_donation': False,
                    'tax_breakdowns': [
                        {'type': 'State', 'amount': 2.16},
                        {'type': 'County', 'amount': 1.48}
                    ],
                    'confidence_score': 0.65  # Lower confidence for text extraction
                }
                
                return fallback_data
                
            finally:
                # Clean up temporary file
                if os.path.exists(tmp_file_path):
                    self._safe_delete_file(tmp_file_path)
            
        except Exception as e:
            raise Exception(f"BAML text extraction failed: {str(e)}")
    
    def _call_baml_extraction_text(self, text_content, baml_client_config):
        """Call BAML service for text-based extraction - Sync wrapper"""
        return asyncio.run(self._call_baml_extraction_text_async(text_content, baml_client_config))
    
    def validate_extracted_data(self, data):
        """Validate extracted data for completeness and accuracy"""
        required_fields = [
            'business_name', 'purchase_date', 'county', 'subtotal_amount',
            'tax_amount', 'total_amount', 'expense_category', 'confidence_score'
        ]
        
        validation_errors = []
        
        for field in required_fields:
            if field not in data or not data[field]:
                validation_errors.append(f"Missing required field: {field}")
        
        # Validate numeric fields
        numeric_fields = ['subtotal_amount', 'tax_amount', 'total_amount', 'tax_rate']
        for field in numeric_fields:
            if field in data:
                try:
                    float(data[field])
                except (ValueError, TypeError):
                    validation_errors.append(f"Invalid numeric value for {field}")
        
        # Validate total calculation
        if all(field in data for field in ['subtotal_amount', 'tax_amount', 'total_amount']):
            expected_total = data['subtotal_amount'] + data['tax_amount']
            if abs(expected_total - data['total_amount']) > 0.02:  # Allow 2 cent tolerance
                validation_errors.append("Total amount doesn't match subtotal + tax")
        
        return validation_errors
    
    def get_nc_counties(self):
        """Return list of NC counties for validation"""
        return [
            'Alamance', 'Alexander', 'Alleghany', 'Anson', 'Ashe', 'Avery',
            'Beaufort', 'Bertie', 'Bladen', 'Brunswick', 'Buncombe', 'Burke',
            'Cabarrus', 'Caldwell', 'Camden', 'Carteret', 'Caswell', 'Catawba',
            'Chatham', 'Cherokee', 'Chowan', 'Clay', 'Cleveland', 'Columbus',
            'Craven', 'Cumberland', 'Currituck', 'Dare', 'Davidson', 'Davie',
            'Duplin', 'Durham', 'Edgecombe', 'Forsyth', 'Franklin', 'Gaston',
            'Gates', 'Graham', 'Granville', 'Greene', 'Guilford', 'Halifax',
            'Harnett', 'Haywood', 'Henderson', 'Hertford', 'Hoke', 'Hyde',
            'Iredell', 'Jackson', 'Johnston', 'Jones', 'Lee', 'Lenoir',
            'Lincoln', 'McDowell', 'Macon', 'Madison', 'Martin', 'Mecklenburg',
            'Mitchell', 'Montgomery', 'Moore', 'Nash', 'New Hanover', 'Northampton',
            'Onslow', 'Orange', 'Pamlico', 'Pasquotank', 'Pender', 'Perquimans',
            'Person', 'Pitt', 'Polk', 'Randolph', 'Richmond', 'Robeson',
            'Rockingham', 'Rowan', 'Rutherford', 'Sampson', 'Scotland', 'Stanly',
            'Stokes', 'Surry', 'Swain', 'Transylvania', 'Tyrrell', 'Union',
            'Vance', 'Wake', 'Warren', 'Washington', 'Watauga', 'Wayne',
            'Wilkes', 'Wilson', 'Yadkin', 'Yancey'
        ]
    
    def get_non_refundable_categories(self):
        """Return list of non-refundable expense categories per NC regulations"""
        return [
            'Food and Beverages',
            'Meals and Entertainment',
            'Alcohol',
            'Tobacco Products',
            'Motor Vehicles',
            'Gasoline and Fuel',
            'Utilities',
            'Services (non-tangible)',
            'Real Estate',
            'Rental Payments'
        ]
