import asyncio
import os
from file_processor import FileProcessor

async def test_pdf():
    """Simple test for PDF processing"""
    processor = FileProcessor()
    
    # Simple mock file class
    class MockFile:
        def __init__(self, file_path):
            self.name = os.path.basename(file_path)
            with open(file_path, 'rb') as f:
                self._content = f.read()
            self.size = len(self._content)
        
        def getvalue(self):
            return self._content
    
    # Your PDF file path
    pdf_path = "OrderDetails.pdf"
    
    if not os.path.exists(pdf_path):
        print(f"❌ File not found: {pdf_path}")
        return
    
    print(f"🔄 Testing: {pdf_path}")
    
    try:
        mock_pdf = MockFile(pdf_path)
        result = await processor.extract_receipt_data_async(mock_pdf, "default")
        
        print("✅ Success!")
        print(f"Business: {result['business_name']}")
        print(f"Amount: ${result['total_amount']:.2f}")
        print(f"Type: {result.get('document_type', 'unknown')}")
        
    except Exception as e:
        print(f"❌ Error: {e}")

# Run the test
asyncio.run(test_pdf()) 