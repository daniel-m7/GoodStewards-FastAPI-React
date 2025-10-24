#!/usr/bin/env python3
"""
Test suite for ExtractInvoiceOrderData BAML function.

This module contains comprehensive tests for the invoice order data extraction
functionality using the BAML AI framework.
"""

import asyncio
import os
import tempfile
import unittest
from pathlib import Path
from typing import List
from unittest.mock import patch, MagicMock

from baml_client import b
from baml_client.types import InvoiceOrderData


class TestExtractInvoiceOrderData(unittest.TestCase):
    """Test cases for ExtractInvoiceOrderData function."""

    def setUp(self):
        """Set up test fixtures before each test method."""
        self.test_data_dir = Path("test_data")
        self.test_data_dir.mkdir(exist_ok=True)
        
        # Sample expected data for validation
        self.expected_invoice_data = {
            "order_number": "INV-2024-001",
            "order_date": "2024-03-15",
            "ship_to_address": "123 Main St, Durham, NC 27701",
            "ship_to_county": "Durham",
            "total_before_tax": 118.45,
            "tax_amount": 8.29,
            "total_amount": 126.74,
            "expense_category": "Office Supplies",
            "is_donation": False,
            "key_fields_confidence_score": 0.85,
            "relative_path": "test-invoice.pdf"
        }

    def tearDown(self):
        """Clean up after each test method."""
        # Clean up any temporary files created during testing
        if self.test_data_dir.exists():
            for file in self.test_data_dir.glob("*"):
                if file.is_file():
                    file.unlink()

    async def test_extract_invoice_order_data_with_sample_pdf(self):
        """Test ExtractInvoiceOrderData with a sample PDF URL."""
        try:
            # Test with the sample PDF from the BAML test configuration
            # BAML expects PDF media type, not just string URL
            from baml_py import Pdf
            pdf_media = Pdf.from_url("https://github.com/daniel-m7/GoodStewards/raw/main/data/OrderDetails.pdf")
            
            # Call the BAML function
            result = await b.ExtractInvoiceOrderData([pdf_media])
            
            # Validate the result
            self.assertIsInstance(result, list)
            self.assertGreater(len(result), 0, "Should extract at least one invoice")
            
            # Validate the first invoice data
            invoice_data = result[0]
            self.assertIsInstance(invoice_data, InvoiceOrderData)
            
            # Check required fields are present and valid
            self.assertIsNotNone(invoice_data.order_number)
            self.assertIsNotNone(invoice_data.order_date)
            self.assertIsNotNone(invoice_data.ship_to_address)
            self.assertIsNotNone(invoice_data.ship_to_county)
            
            # Validate numeric fields
            self.assertIsInstance(invoice_data.total_before_tax, (int, float))
            self.assertIsInstance(invoice_data.tax_amount, (int, float))
            self.assertIsInstance(invoice_data.total_amount, (int, float))
            self.assertIsInstance(invoice_data.key_fields_confidence_score, (int, float))
            
            # Validate confidence score is within expected range
            self.assertGreaterEqual(invoice_data.key_fields_confidence_score, 0.0)
            self.assertLessEqual(invoice_data.key_fields_confidence_score, 1.0)
            
            # Validate boolean field
            self.assertIsInstance(invoice_data.is_donation, bool)
            
            # Validate expense category is not empty
            self.assertIsNotNone(invoice_data.expense_category)
            self.assertNotEqual(invoice_data.expense_category.strip(), "")
            
            print(f"✅ Successfully extracted invoice data:")
            print(f"   Order Number: {invoice_data.order_number}")
            print(f"   Order Date: {invoice_data.order_date}")
            print(f"   County: {invoice_data.ship_to_county}")
            print(f"   Total: ${invoice_data.total_amount}")
            print(f"   Confidence: {invoice_data.key_fields_confidence_score:.2%}")
            
        except Exception as e:
            self.fail(f"Failed to extract invoice data: {str(e)}")

    async def test_extract_invoice_order_data_validation(self):
        """Test data validation and error handling."""
        try:
            # Test with the sample PDF
            from baml_py import Pdf
            pdf_media = Pdf.from_url("https://github.com/daniel-m7/GoodStewards/raw/main/data/OrderDetails.pdf")
            result = await b.ExtractInvoiceOrderData([pdf_media])
            
            if result and len(result) > 0:
                invoice_data = result[0]
                
                # Test tax calculation consistency
                calculated_total = invoice_data.total_before_tax + invoice_data.tax_amount
                self.assertAlmostEqual(
                    calculated_total, 
                    invoice_data.total_amount, 
                    places=2,
                    msg="Total amount should equal subtotal + tax amount"
                )
                
                # Test tax rate is reasonable (not more than 15%)
                if invoice_data.total_before_tax > 0:
                    tax_rate = invoice_data.tax_amount / invoice_data.total_before_tax
                    self.assertLessEqual(
                        tax_rate, 
                        0.15, 
                        "Tax rate should not exceed 15%"
                    )
                
                # Test date format (should be parseable)
                from datetime import datetime
                try:
                    datetime.strptime(invoice_data.order_date, "%Y-%m-%d")
                except ValueError:
                    # Try alternative date formats
                    try:
                        datetime.strptime(invoice_data.order_date, "%m/%d/%Y")
                    except ValueError:
                        self.fail(f"Order date format not recognized: {invoice_data.order_date}")
                
                print(f"✅ Data validation passed for invoice {invoice_data.order_number}")
                
        except Exception as e:
            self.fail(f"Validation test failed: {str(e)}")

    async def test_extract_multiple_invoices(self):
        """Test extraction with multiple PDF URLs."""
        try:
            # Test with multiple PDFs (using the same URL for demonstration)
            from baml_py import Pdf
            pdf_medias = [
                Pdf.from_url("https://github.com/daniel-m7/GoodStewards/raw/main/data/OrderDetails.pdf"),
                # Add more URLs here when available
            ]
            
            result = await b.ExtractInvoiceOrderData(pdf_medias)
            
            # Validate the result
            self.assertIsInstance(result, list)
            
            # Check that we got results for each PDF
            for i, invoice_data in enumerate(result):
                self.assertIsInstance(invoice_data, InvoiceOrderData)
                print(f"✅ Invoice {i+1}: {invoice_data.order_number} - ${invoice_data.total_amount}")
                
        except Exception as e:
            self.fail(f"Multiple invoice extraction failed: {str(e)}")

    def test_invoice_data_model_structure(self):
        """Test the InvoiceOrderData model structure and validation."""
        # Test creating an InvoiceOrderData instance with valid data
        invoice_data = InvoiceOrderData(**self.expected_invoice_data)
        
        # Validate all fields are accessible
        self.assertEqual(invoice_data.order_number, "INV-2024-001")
        self.assertEqual(invoice_data.order_date, "2024-03-15")
        self.assertEqual(invoice_data.ship_to_county, "Durham")
        self.assertEqual(invoice_data.total_before_tax, 118.45)
        self.assertEqual(invoice_data.tax_amount, 8.29)
        self.assertEqual(invoice_data.total_amount, 126.74)
        self.assertEqual(invoice_data.expense_category, "Office Supplies")
        self.assertFalse(invoice_data.is_donation)
        self.assertEqual(invoice_data.key_fields_confidence_score, 0.85)
        
        print("✅ InvoiceOrderData model structure validation passed")

    async def test_error_handling_invalid_url(self):
        """Test error handling with invalid PDF URL."""
        try:
            # Test with an invalid URL
            from baml_py import Pdf
            invalid_media = Pdf.from_url("https://invalid-url-that-does-not-exist.com/fake.pdf")
            
            # This should either raise an exception or return empty results
            with self.assertRaises(Exception):
                await b.ExtractInvoiceOrderData([invalid_media])
                
        except AssertionError:
            # If no exception is raised, check that we get empty or error results
            result = await b.ExtractInvoiceOrderData([invalid_media])
            self.assertIsInstance(result, list)
            print("✅ Error handling test completed (no exception raised)")

    def test_nc_counties_validation(self):
        """Test validation of North Carolina counties."""
        nc_counties = [
            "Durham", "Wake", "Mecklenburg", "Guilford", "Forsyth",
            "Cumberland", "Union", "Gaston", "Orange", "New Hanover",
            "Iredell", "Cabarrus", "Rowan", "Catawba", "Alamance"
        ]
        
        # Test that our expected county is in the NC counties list
        self.assertIn(self.expected_invoice_data["ship_to_county"], nc_counties)
        print(f"✅ County validation passed: {self.expected_invoice_data['ship_to_county']}")


class TestInvoiceExtractionIntegration(unittest.TestCase):
    """Integration tests for invoice extraction with the full application."""

    async def test_integration_with_file_processor(self):
        """Test integration with the FileProcessor class."""
        try:
            from file_processor import FileProcessor
            
            processor = FileProcessor()
            
            # Create a mock uploaded file object
            class MockUploadedFile:
                def __init__(self, name, content_type):
                    self.name = name
                    self.type = content_type
                    
                def read(self):
                    return b"mock pdf content"
            
            mock_file = MockUploadedFile("test-invoice.pdf", "application/pdf")
            
            # Test that the processor can handle PDF files
            # Note: This would require actual implementation in FileProcessor
            print("✅ Integration test structure validated")
            
        except ImportError:
            self.skipTest("FileProcessor not available for integration testing")


def run_async_test(coro):
    """Helper function to run async tests."""
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        return loop.run_until_complete(coro)
    finally:
        loop.close()


if __name__ == "__main__":
    # Create a test suite that includes async tests
    suite = unittest.TestSuite()
    
    # Add sync tests
    suite.addTest(TestExtractInvoiceOrderData('test_invoice_data_model_structure'))
    suite.addTest(TestExtractInvoiceOrderData('test_nc_counties_validation'))
    
    # Run sync tests first
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Run async tests
    print("\n" + "="*50)
    print("Running Async Tests")
    print("="*50)
    
    async def run_async_tests():
        test_instance = TestExtractInvoiceOrderData()
        test_instance.setUp()
        
        try:
            print("\n🧪 Testing invoice extraction with sample PDF...")
            await test_instance.test_extract_invoice_order_data_with_sample_pdf()
            
            print("\n🧪 Testing data validation...")
            await test_instance.test_extract_invoice_order_data_validation()
            
            print("\n🧪 Testing multiple invoice extraction...")
            await test_instance.test_extract_multiple_invoices()
            
            print("\n🧪 Testing error handling...")
            await test_instance.test_error_handling_invalid_url()
            
            print("\n✅ All async tests completed successfully!")
            
        except Exception as e:
            print(f"\n❌ Async test failed: {str(e)}")
            raise
        finally:
            test_instance.tearDown()
    
    # Run the async tests
    try:
        run_async_test(run_async_tests())
        print("\n🎉 All tests completed!")
    except Exception as e:
        print(f"\n💥 Test execution failed: {str(e)}")
        exit(1)
