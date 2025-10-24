// Define the structured data model we want to extract.
class InvoiceOrderData {
  order_number string @description("The order number of the invoice")
  order_date string @description("The order date of the invoice")
  ship_to_address string @description("The ship to address of the invoice")
  ship_to_county string @description("The ship to county of the invoice")
  total_before_tax float @description("The total amount of the invoice before tax")
  tax_amount float @description("The tax amount of the invoice")
  total_amount float @description("The total amount of the invoice")
  expense_category string @description("Infer the the expense cat based on invoice items. Examples: Food, Office Supplies, Travel, Utilities, etc.")
  is_donation bool @description("Is the invoice marked as a donation invoice? By default it is false.")
  key_fields_confidence_score float @description("The confidence score for key fields: order_number, order_date, ship_to_county, total_before_tax, tax_amount, total_amount, expense_category")
  relative_path string @description("The relative path of the invoice document")
}

class ReceiptData {
  business_name string @description("The name of the business or vendor or merchant")
  purchase_date string @description("The date of the purchase")
  county string @description("The county of the business is not listed on the receipt, so you need to infer it from the address")
  subtotal_amount float @description("The subtotal amount of the receipt")
  tax_amount float @description("The tax amount of the receipt")
  tax_rate float @description("The tax rate of the receipt. It cannot be more than 10 percent.)
  total_amount float @description("The total amount of the receipt")
  expense_category string @description("Infer the the expense cat based on receipt items. Examples: Food, Office Supplies, Travel, Utilities, etc.")
  is_donation bool @description("Is the receipt marked as a donation receipt? By default it is false.")
  tax_breakdowns TaxBreakdown[] @description("The tax breakdown of the tax amount of the receipt. Examples: State Sales Tax, Food County Transit Sales Tax, etc.")
  key_fields_confidence_score float @description("The confidence score for key fields: purchase_date, county, subtotal_amount, tax_amount, tax_rate, total_amount, expense_category, tax_breakdowns")
  relative_path string @description("The relative path of the invoice document")
}

enum TaxType {
  State @description("State Sales Tax")
  County @description("County Sales Tax")
  Transit @description("Transit Sales Tax")
  Food @description("Food Sales Tax")
} 

class TaxBreakdown {
  tax_type TaxType @description("The type of tax. Examples: State Sales Tax, Food County Transit Sales Tax, etc.")
  amount float @description("The amount of tax")
}

// The implementation of this function will be handled by the BAML runtime,
// which will call the specified LLM provider (e.g., OpenAI, Google Gemini).
function ExtractReceiptsData( receipts: image[]) -> ReceiptData[] {
  client CustomGPT4o
    prompt #"
        {{_.role("user")}}
        
        You are an expert in extracting structured data from images of receipts.
        Sometimes the receipt images may be embedded in PDF files. 
        Your task is to extract the following details from the receipt image:
        - Business name
        - Purchase date
        - County
        - Subtotal amount
        - Tax amount
        - Tax rate
        - Total amount
        - Expense category
        - Is donation
        - Tax breakdowns

        Additionally you should provide an overall confidence score for the extracted data.

        Extract details from this image of a receipt: {{ receipts }}

        The county name may needs to be inferred from the address info extracted. 

        Return the extracted data in the following JSON format:
        ```json
        {
            "business_name": "Example Business",
            "purchase_date": "2023-10-01",
            "county": "Example County",
            "subtotal_amount": 118.45,
            "tax_amount": 5.00,
            "tax_rate": 5.00,
            "total_amount": 123.45,
            "expense_category": "Food",
            "is_donation": false,
            "tax_breakdowns": [
                {"tax_type": "State", "amount": 2.50},
                {"tax_type": "County", "amount": 1.50},
                {"tax_type": "Transit", "amount": 1.00}
            ]
            "confidence_score": 0.95
            "relative_path": "receipt-1.png"
        }
        ```

        Ensure that the output is in the specified JSON format and includes all relevant fields.
        {{ ctx.output_format }}
    "#
}

function ExtractInvoiceOrderData(invoice_order: pdf[]) -> InvoiceOrderData[] {
  client CustomGPT4o
    prompt #"
        {{_.role("user")}}
        You are an expert in extracting structured data from PDF invoices and purchase orders.
        Your task is to extract the following details from the invoice/order PDF:
        - Order number (invoice number, PO number, or reference number)
        - Order date (invoice date, purchase date, or order date)
        - Ship to address (delivery address or billing address)
        - Ship to county (infer from the address if not explicitly stated)
        - Total amount before tax (subtotal, pre-tax amount)
        - Tax amount (sales tax, VAT, or other taxes)
        - Total amount (final total including all taxes and fees)
        - Expense category (infer from items: Office Supplies, Equipment, Food, Travel, Utilities, etc.)
        - Is donation (check if marked as donation or charitable contribution)
        - Relative path (file path reference)

        Extract details from this PDF invoice/order: {{ invoice_order }}

        Important notes:
        - If county is not explicitly listed, infer it from the city/state in the address
        - Focus on North Carolina counties when possible
        - Tax rate should not exceed 10%
        - Categorize expenses based on line items or business type
        - Look for donation indicators like "charitable contribution" or "donation"

        Return the extracted data in the following JSON format:
        ```json
        [
            {
                "order_number": "INV-2024-001",
                "order_date": "2024-03-15",
                "ship_to_address": "123 Main St, Durham, NC 27701",
                "ship_to_county": "Durham",
                "total_before_tax": 118.45,
                "tax_amount": 8.29,
                "total_amount": 126.74,
                "expense_category": "Office Supplies",
                "is_donation": false,
                "relative_path": "invoice-001.pdf"
            }
        ]
        ```

        Ensure that the output is in the specified JSON format and includes all relevant fields.
        {{ ctx.output_format }}
    "#
}

test Test_InvoiceOrder_Extracttion {
  functions [ExtractInvoiceOrderData]
  args {
    invoice_order [
      { url "https://github.com/daniel-m7/GoodStewards/raw/main/data/OrderDetails.pdf" }
    ]
  }
}


test Test_Receipts_Extracttion {
functions [ExtractReceiptsData]
  args {
    receipts [
      { url "https://github.com/daniel-m7/GoodStewards/raw/main/data/receipt-1.png" }
      { url "https://github.com/daniel-m7/GoodStewards/raw/main/data/receipt2.jpg" }
    ]
  }
}
