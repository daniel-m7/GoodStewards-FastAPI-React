from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
import tempfile
import os
from datetime import datetime
import pandas as pd

class FormGenerator:
    """Generates NC Department of Revenue E585 and E536 PDF forms"""
    
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self.page_width, self.page_height = letter
    
    def generate_e585_form(self, receipts_data, period):
        """Generate E585 form for sales tax refund"""
        try:
            # Create temporary file
            temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.pdf')
            temp_file.close()
            
            # Create PDF document
            doc = SimpleDocTemplate(temp_file.name, pagesize=letter)
            story = []
            
            # Title
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=self.styles['Heading1'],
                fontSize=16,
                spaceAfter=30,
                alignment=1  # Center alignment
            )
            
            story.append(Paragraph("North Carolina Department of Revenue", title_style))
            story.append(Paragraph("Form E-585 - Sales and Use Tax Refund Application", title_style))
            story.append(Paragraph(f"Period: {period}", self.styles['Normal']))
            story.append(Spacer(1, 20))
            
            # Organization information section
            story.append(Paragraph("ORGANIZATION INFORMATION", self.styles['Heading2']))
            
            org_info = [
                ["Organization Name:", "[TO BE FILLED BY TREASURER]"],
                ["Address:", "[TO BE FILLED BY TREASURER]"],
                ["City, State, ZIP:", "[TO BE FILLED BY TREASURER]"],
                ["Federal Employer ID:", "[TO BE FILLED BY TREASURER]"],
                ["Account ID:", "[TO BE FILLED BY TREASURER]"],
            ]
            
            org_table = Table(org_info, colWidths=[2*inch, 4*inch])
            org_table.setStyle(TableStyle([
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ]))
            
            story.append(org_table)
            story.append(Spacer(1, 20))
            
            # Summary section
            story.append(Paragraph("REFUND SUMMARY", self.styles['Heading2']))
            
            # Calculate totals
            if isinstance(receipts_data, pd.DataFrame):
                total_purchases = receipts_data['subtotal_amount'].sum()
                total_tax = receipts_data['tax_amount'].sum()
                total_amount = receipts_data['total_amount'].sum()
                receipt_count = len(receipts_data)
            else:
                total_purchases = sum(item.get('subtotal_amount', 0) for item in receipts_data)
                total_tax = sum(item.get('tax_amount', 0) for item in receipts_data)
                total_amount = sum(item.get('total_amount', 0) for item in receipts_data)
                receipt_count = len(receipts_data)
            
            summary_data = [
                ["Number of Receipts:", str(receipt_count)],
                ["Total Purchases (Subtotal):", f"${total_purchases:.2f}"],
                ["Total Sales Tax Paid:", f"${total_tax:.2f}"],
                ["Total Amount:", f"${total_amount:.2f}"],
                ["", ""],
                ["TOTAL REFUND REQUESTED:", f"${total_tax:.2f}"],
            ]
            
            summary_table = Table(summary_data, colWidths=[3*inch, 2*inch])
            summary_table.setStyle(TableStyle([
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
                ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -2), 10),
                ('FONTSIZE', (0, -1), (-1, -1), 12),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
                ('LINEBELOW', (0, -2), (-1, -2), 1, colors.black),
                ('BACKGROUND', (0, -1), (-1, -1), colors.lightgrey),
            ]))
            
            story.append(summary_table)
            story.append(Spacer(1, 20))
            
            # Instructions
            story.append(Paragraph("INSTRUCTIONS", self.styles['Heading2']))
            instructions = [
                "1. Complete the organization information section above",
                "2. Attach supporting documentation (receipts are maintained separately)",
                "3. Sign and date the form",
                "4. Submit to NC Department of Revenue within required timeframe",
                "5. Keep copies for your records"
            ]
            
            for instruction in instructions:
                story.append(Paragraph(instruction, self.styles['Normal']))
            
            story.append(Spacer(1, 30))
            
            # Signature section
            story.append(Paragraph("CERTIFICATION", self.styles['Heading2']))
            story.append(Paragraph(
                "I certify that the information provided is true and accurate to the best of my knowledge.",
                self.styles['Normal']
            ))
            story.append(Spacer(1, 20))
            
            sig_data = [
                ["Treasurer Signature:", "_" * 40, "Date:", "_" * 20],
                ["", "", "", ""],
                ["Treasurer Name:", "[TO BE FILLED]", "Phone:", "[TO BE FILLED]"],
            ]
            
            sig_table = Table(sig_data, colWidths=[1.5*inch, 2.5*inch, 1*inch, 1.5*inch])
            sig_table.setStyle(TableStyle([
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                ('FONTNAME', (2, 0), (2, -1), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ]))
            
            story.append(sig_table)
            
            # Build PDF
            doc.build(story)
            
            return temp_file.name
            
        except Exception as e:
            print(f"Error generating E585 form: {e}")
            return None
    
    def generate_e536_form(self, county_data, county_name, period):
        """Generate E536 form for specific county"""
        try:
            # Create temporary file
            temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.pdf')
            temp_file.close()
            
            # Create PDF document
            doc = SimpleDocTemplate(temp_file.name, pagesize=letter)
            story = []
            
            # Title
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=self.styles['Heading1'],
                fontSize=16,
                spaceAfter=30,
                alignment=1
            )
            
            story.append(Paragraph("North Carolina Department of Revenue", title_style))
            story.append(Paragraph("Form E-536R - County Sales Tax Refund", title_style))
            story.append(Paragraph(f"County: {county_name}", self.styles['Normal']))
            story.append(Paragraph(f"Period: {period}", self.styles['Normal']))
            story.append(Spacer(1, 20))
            
            # Organization information
            story.append(Paragraph("ORGANIZATION INFORMATION", self.styles['Heading2']))
            
            org_info = [
                ["Organization Name:", "[TO BE FILLED BY TREASURER]"],
                ["Address:", "[TO BE FILLED BY TREASURER]"],
                ["City, State, ZIP:", "[TO BE FILLED BY TREASURER]"],
                ["Federal Employer ID:", "[TO BE FILLED BY TREASURER]"],
            ]
            
            org_table = Table(org_info, colWidths=[2*inch, 4*inch])
            org_table.setStyle(TableStyle([
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ]))
            
            story.append(org_table)
            story.append(Spacer(1, 20))
            
            # County-specific summary
            story.append(Paragraph(f"{county_name.upper()} COUNTY REFUND SUMMARY", self.styles['Heading2']))
            
            # Calculate county totals
            if isinstance(county_data, pd.DataFrame):
                county_subtotal = county_data['subtotal_amount'].sum()
                county_tax = county_data['tax_amount'].sum()
                county_total = county_data['total_amount'].sum()
                county_receipts = len(county_data)
            else:
                county_subtotal = sum(item.get('subtotal_amount', 0) for item in county_data)
                county_tax = sum(item.get('tax_amount', 0) for item in county_data)
                county_total = sum(item.get('total_amount', 0) for item in county_data)
                county_receipts = len(county_data)
            
            county_summary = [
                ["County:", county_name],
                ["Number of Receipts:", str(county_receipts)],
                ["Total Purchases:", f"${county_subtotal:.2f}"],
                ["County Sales Tax Paid:", f"${county_tax:.2f}"],
                ["", ""],
                ["COUNTY REFUND REQUESTED:", f"${county_tax:.2f}"],
            ]
            
            county_table = Table(county_summary, colWidths=[3*inch, 2*inch])
            county_table.setStyle(TableStyle([
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
                ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -2), 10),
                ('FONTSIZE', (0, -1), (-1, -1), 12),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
                ('LINEBELOW', (0, -2), (-1, -2), 1, colors.black),
                ('BACKGROUND', (0, -1), (-1, -1), colors.lightgrey),
            ]))
            
            story.append(county_table)
            story.append(Spacer(1, 20))
            
            # Receipt details table (first 10 receipts as sample)
            story.append(Paragraph("SAMPLE RECEIPT DETAILS", self.styles['Heading2']))
            
            if isinstance(county_data, pd.DataFrame):
                sample_receipts = county_data.head(10)
                receipt_details = [["Date", "Business", "Subtotal", "Tax", "Total"]]
                
                for _, receipt in sample_receipts.iterrows():
                    receipt_details.append([
                        str(receipt.get('purchase_date', '')),
                        receipt.get('business_name', '')[:20] + "..." if len(receipt.get('business_name', '')) > 20 else receipt.get('business_name', ''),
                        f"${receipt.get('subtotal_amount', 0):.2f}",
                        f"${receipt.get('tax_amount', 0):.2f}",
                        f"${receipt.get('total_amount', 0):.2f}"
                    ])
            else:
                receipt_details = [["Date", "Business", "Subtotal", "Tax", "Total"]]
                for receipt in county_data[:10]:  # First 10 receipts
                    receipt_details.append([
                        str(receipt.get('purchase_date', '')),
                        receipt.get('business_name', '')[:20] + "..." if len(receipt.get('business_name', '')) > 20 else receipt.get('business_name', ''),
                        f"${receipt.get('subtotal_amount', 0):.2f}",
                        f"${receipt.get('tax_amount', 0):.2f}",
                        f"${receipt.get('total_amount', 0):.2f}"
                    ])
            
            details_table = Table(receipt_details, colWidths=[1*inch, 2*inch, 1*inch, 1*inch, 1*inch])
            details_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('FONTSIZE', (0, 1), (-1, -1), 8),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ]))
            
            story.append(details_table)
            story.append(Spacer(1, 20))
            
            # Note about additional receipts
            if county_receipts > 10:
                story.append(Paragraph(
                    f"Note: {county_receipts - 10} additional receipts not shown. Complete documentation available upon request.",
                    self.styles['Normal']
                ))
                story.append(Spacer(1, 20))
            
            # Signature section
            story.append(Paragraph("CERTIFICATION", self.styles['Heading2']))
            story.append(Paragraph(
                "I certify that this county refund request is accurate and supporting documentation is available.",
                self.styles['Normal']
            ))
            story.append(Spacer(1, 20))
            
            sig_data = [
                ["Treasurer Signature:", "_" * 40, "Date:", "_" * 20],
                ["", "", "", ""],
                ["Treasurer Name:", "[TO BE FILLED]", "Phone:", "[TO BE FILLED]"],
            ]
            
            sig_table = Table(sig_data, colWidths=[1.5*inch, 2.5*inch, 1*inch, 1.5*inch])
            sig_table.setStyle(TableStyle([
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                ('FONTNAME', (2, 0), (2, -1), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ]))
            
            story.append(sig_table)
            
            # Build PDF
            doc.build(story)
            
            return temp_file.name
            
        except Exception as e:
            print(f"Error generating E536 form for {county_name}: {e}")
            return None
    
    def cleanup_temp_files(self, file_paths):
        """Clean up temporary PDF files"""
        for file_path in file_paths:
            try:
                if os.path.exists(file_path):
                    os.unlink(file_path)
            except Exception as e:
                print(f"Error cleaning up {file_path}: {e}")
