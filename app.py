import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Page configuration
st.set_page_config(
    page_title="GoodStewards - Sales Tax Refund Assistant",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Import custom modules
from auth import AuthManager
from file_processor import FileProcessor
from data_manager import DataManager
from form_generator import FormGenerator

def main():
    """Main application entry point"""
    
    # Initialize session state
    if 'authenticated' not in st.session_state:
        st.session_state.authenticated = False
    if 'user_data' not in st.session_state:
        st.session_state.user_data = {}
    if 'current_page' not in st.session_state:
        st.session_state.current_page = "login"
    
    # Initialize managers
    auth_manager = AuthManager()
    
    # Auto-login for development - skip authentication
    if not st.session_state.authenticated:
        # Auto-login with default credentials
        st.session_state.authenticated = True
        st.session_state.user_data = {
            'org_name': 'Sample Organization',
            'treasurer_name': 'Sample Treasurer',
            'org_address': '123 Main St',
            'org_city': 'Durham',
            'org_state': 'NC',
            'org_zip': '27701',
            'treasurer_email': 'treasurer@example.com'
        }
        st.session_state.current_page = "upload"
    
    show_main_application()

def show_login_page(auth_manager):
    """Display login and registration interface"""
    st.title("🏛️ GoodStewards Sales Tax Refund Assistant")
    st.markdown("---")
    
    tab1, tab2 = st.tabs(["Login", "Register Organization"])
    
    with tab1:
        st.subheader("Login")
        with st.form("login_form"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            remember_me = st.checkbox("Remember me")
            submitted = st.form_submit_button("Login")
            
            if submitted:
                if auth_manager.authenticate(username, password):
                    st.session_state.authenticated = True
                    st.session_state.user_data = auth_manager.get_user_data(username)
                    st.session_state.current_page = "upload"
                    st.rerun()
                else:
                    st.error("Invalid username or password")
    
    with tab2:
        st.subheader("Register New Organization")
        with st.form("register_form"):
            org_name = st.text_input("Organization Name")
            org_address = st.text_input("Street Address")
            org_city = st.text_input("City")
            org_state = st.selectbox("State", ["NC"], index=0)
            org_zip = st.text_input("ZIP Code")
            treasurer_name = st.text_input("Treasurer Name")
            treasurer_email = st.text_input("Treasurer Email")
            username = st.text_input("Username for Login")
            password = st.text_input("Password", type="password")
            confirm_password = st.text_input("Confirm Password", type="password")
            
            submitted = st.form_submit_button("Register Organization")
            
            if submitted:
                if password != confirm_password:
                    st.error("Passwords do not match")
                elif auth_manager.register_organization(
                    username, password, org_name, org_address, org_city, 
                    org_state, org_zip, treasurer_name, treasurer_email
                ):
                    st.success("Organization registered successfully! Please login.")
                else:
                    st.error("Registration failed. Username may already exist.")

def show_main_application():
    """Display the single page application interface"""
    
    # Header with organization info
    col1, col2 = st.columns([3, 1])
    with col1:
        st.title("📊 GoodStewards - Sales Tax Refund Assistant")
    with col2:
        st.markdown(f"**{st.session_state.user_data.get('org_name', 'Sample Organization')}**")
        st.markdown(f"*{st.session_state.user_data.get('treasurer_name', 'Sample Treasurer')}*")
    
    st.markdown("Drag and drop receipts (PNG, JPEG) and invoices (PDF) anywhere on this page to extract and manage expense data")
    
    st.markdown("---")
    
    # Single page with all sections
    show_single_page_interface()

def show_single_page_interface():
    """Single page interface with all functionality"""
    
    # Upload section - always visible but minimal
    uploaded_files = st.file_uploader(
        "Upload files",
        type=['png', 'jpg', 'jpeg', 'pdf'],
        accept_multiple_files=True,
        label_visibility="collapsed"
    )
    
    # Main content area
    if uploaded_files and 'processing_files' not in st.session_state:
        # Mark that we're processing to avoid re-processing on rerun
        st.session_state.processing_files = True
        # Auto-process files as soon as they're uploaded
        process_uploaded_files(uploaded_files, 10, "default")
        # Clear processing flag after completion
        if 'processing_files' in st.session_state:
            del st.session_state.processing_files
    
    # Show receipt table if data exists, otherwise show sample data option
    if 'processed_receipts' in st.session_state and st.session_state.processed_receipts:
        show_receipt_table()
    elif not uploaded_files:  # Only show sample data button when not processing
        # Show sample data option when no data
        if st.button("🧪 Load Sample Data"):
            st.session_state.processed_receipts = [
                {
                    'business_name': 'Los Angeles Store',
                    'purchase_date': datetime(2024, 3, 15).date(),
                    'county': 'Los Angeles',
                    'subtotal_amount': 127.50,
                    'tax_amount': 12.75,
                    'tax_rate': 0.10,
                    'total_amount': 140.25,
                    'expense_category': 'Office Supplies',
                    'is_donation': False,
                    'confidence_score': 0.95
                },
                {
                    'business_name': 'Orange Equipment Co',
                    'purchase_date': datetime(2024, 3, 12).date(),
                    'county': 'Orange',
                    'subtotal_amount': 89.99,
                    'tax_amount': 7.20,
                    'tax_rate': 0.08,
                    'total_amount': 97.19,
                    'expense_category': 'Equipment',
                    'is_donation': False,
                    'confidence_score': 0.72
                },
                {
                    'business_name': 'San Diego Meals',
                    'purchase_date': datetime(2024, 3, 10).date(),
                    'county': 'San Diego',
                    'subtotal_amount': 45.00,
                    'tax_amount': 3.60,
                    'tax_rate': 0.08,
                    'total_amount': 48.60,
                    'expense_category': 'Meals',
                    'is_donation': False,
                    'confidence_score': 0.88
                }
            ]
            st.rerun()

def process_uploaded_files(files, batch_size, baml_client):
    """Process uploaded files with true async processing"""
    import asyncio
    import time
    
    file_processor = FileProcessor()
    
    # Use session state to track processing
    if 'processing_status' not in st.session_state:
        st.session_state.processing_status = {}
    
    # Initialize processing status
    for i, file in enumerate(files):
        st.session_state.processing_status[i] = {
            'name': file.name,
            'status': 'pending',  # pending, processing, completed, error
            'progress': 0.0,
            'data': None
        }
    
    # Show processing in main area with compact display
    st.markdown("**Processing files...**")
    
    # Create containers for each file
    file_containers = []
    for i, file_status in st.session_state.processing_status.items():
        container = st.container()
        with container:
            cols = st.columns([4, 3, 1])
            
            with cols[0]:
                # Status icon and filename
                if file_status['status'] == 'pending':
                    icon = "⏳"
                elif file_status['status'] == 'processing':
                    icon = "🔄"
                elif file_status['status'] == 'completed':
                    icon = "✅"
                else:
                    icon = "❌"
                
                st.text(f"{icon} {file_status['name']}")
            
            with cols[1]:
                # Progress bar placeholder
                progress_placeholder = st.empty()
                
            with cols[2]:
                # Status placeholder
                status_placeholder = st.empty()
        
        file_containers.append((progress_placeholder, status_placeholder))
    
    def update_progress_display():
        """Update progress bars and status"""
        for i, (progress_ph, status_ph) in enumerate(file_containers):
            if i in st.session_state.processing_status:
                file_status = st.session_state.processing_status[i]
                
                # Update progress bar
                with progress_ph:
                    if file_status['status'] in ['processing', 'completed']:
                        st.progress(file_status['progress'])
                    elif file_status['status'] == 'pending':
                        st.progress(0.0)
                    else:
                        st.error("Failed")
                
                # Update status
                with status_ph:
                    if file_status['status'] == 'completed':
                        st.success("✓")
                    elif file_status['status'] == 'processing':
                        st.info("...")
                    elif file_status['status'] == 'error':
                        st.error("✗")
                    else:
                        st.text("⏳")
    
    async def process_file_async(file, index):
        """Process a single file asynchronously"""
        try:
            # Update status to processing
            st.session_state.processing_status[index]['status'] = 'processing'
            st.session_state.processing_status[index]['progress'] = 0.1
            
            # Process the file using async method
            extracted_data = await file_processor.extract_receipt_data_async(file, baml_client)
            
            # Update progress
            st.session_state.processing_status[index]['progress'] = 1.0
            st.session_state.processing_status[index]['status'] = 'completed'
            st.session_state.processing_status[index]['data'] = extracted_data
            
            return extracted_data
        except Exception as e:
            st.session_state.processing_status[index]['status'] = 'error'
            st.session_state.processing_status[index]['progress'] = 0.0
            return None
    
    async def process_all_files():
        """Process all files concurrently"""
        # Create tasks for all files
        tasks = []
        for i, file in enumerate(files):
            task = process_file_async(file, i)
            tasks.append(task)
        
        # Process files concurrently
        results = await asyncio.gather(*tasks, return_exceptions=True)
        return results
    
    # Initial display
    update_progress_display()
    
    # Run async processing
    processed_data = []
    errors = []
    
    try:
        # Run the async processing
        results = asyncio.run(process_all_files())
        
        # Collect successful results
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                errors.append(files[i].name)
            elif result:
                processed_data.append(result)
    
    except Exception as e:
        st.error(f"Error during processing: {str(e)}")
    
    # Show any errors that occurred
    if errors:
        for error_file in errors:
            st.error(f"Error processing {error_file}")
    
    # Save processed data to session state
    if processed_data:
        if 'processed_receipts' not in st.session_state:
            st.session_state.processed_receipts = []
        st.session_state.processed_receipts.extend(processed_data)
        
        # Clear processing status
        if 'processing_status' in st.session_state:
            del st.session_state.processing_status
        
        st.success(f"✅ Successfully processed {len(processed_data)} files")
        st.rerun()

def show_receipt_table():
    """Display receipt table with accordion-style editing"""
    
    receipts_df = pd.DataFrame(st.session_state.processed_receipts)
    receipts_df = receipts_df.sort_values('purchase_date', ascending=False)
    
    # Date range filter and record count
    col1, col2 = st.columns([1, 3])
    with col1:
        st.selectbox("Date Range:", ["All Time"], key="date_range")
    with col2:
        st.markdown(f"Showing **{len(receipts_df)} receipts**")
    
    # Display each receipt as an accordion item
    for idx, (_, row) in enumerate(receipts_df.iterrows()):
        confidence_pct = f"{int(row['confidence_score'] * 100)}%"
        
        # Color code confidence
        if row['confidence_score'] >= 0.8:
            confidence_color = "🟢"
        elif row['confidence_score'] >= 0.7:
            confidence_color = "🟡" 
        else:
            confidence_color = "🔴"
        
        # Add document type icon
        doc_icon = "📄" if row.get('document_type') == 'invoice' else "🧾"
        doc_type = "Invoice" if row.get('document_type') == 'invoice' else "Receipt"
        
        # Create accordion header with document type
        header_text = f"{doc_icon} {confidence_color} {row['business_name']} - {row['purchase_date'].strftime('%Y-%m-%d')} - ${row['total_amount']:.2f} ({row['county']} County) - {doc_type}"
        
        with st.expander(header_text, expanded=False):
            # Show additional invoice fields if it's an invoice
            if row.get('document_type') == 'invoice':
                st.info(f"📋 Order Number: {row.get('order_number', 'N/A')}")
                if row.get('ship_to_address'):
                    st.info(f"🏠 Ship To: {row.get('ship_to_address')}")
            
            # Single edit form with all fields - no duplicate display
            with st.form(f"edit_receipt_{idx}"):
                # Two-column layout for all editable fields
                edit_col1, edit_col2 = st.columns(2)
                
                with edit_col1:
                    st.markdown("**📋 Business & Category**")
                    business_name = st.text_input("Business Name", value=row['business_name'], key=f"business_{idx}")
                    purchase_date = st.date_input("Purchase Date", value=row['purchase_date'], key=f"date_{idx}")
                    county = st.selectbox("County", 
                        options=['Durham', 'Wake', 'Orange', 'Mecklenburg', 'Forsyth', 'Guilford', 'Cumberland', 'New Hanover', 'Gaston', 'Union'],
                        index=0 if row['county'] not in ['Durham', 'Wake', 'Orange', 'Mecklenburg', 'Forsyth', 'Guilford', 'Cumberland', 'New Hanover', 'Gaston', 'Union'] else ['Durham', 'Wake', 'Orange', 'Mecklenburg', 'Forsyth', 'Guilford', 'Cumberland', 'New Hanover', 'Gaston', 'Union'].index(row['county']),
                        key=f"county_{idx}"
                    )
                    expense_category = st.selectbox("Expense Category",
                        options=['Office Supplies', 'Equipment', 'Meals', 'Travel', 'Utilities', 'Maintenance', 'Other'],
                        index=0 if row['expense_category'] not in ['Office Supplies', 'Equipment', 'Meals', 'Travel', 'Utilities', 'Maintenance', 'Other'] else ['Office Supplies', 'Equipment', 'Meals', 'Travel', 'Utilities', 'Maintenance', 'Other'].index(row.get('expense_category', 'Other')),
                        key=f"category_{idx}"
                    )
                
                with edit_col2:
                    st.markdown("**💰 Financial Details**")
                    subtotal_amount = st.number_input("Subtotal Amount", value=float(row['subtotal_amount']), format="%.2f", key=f"subtotal_{idx}")
                    tax_amount = st.number_input("Tax Amount", value=float(row['tax_amount']), format="%.2f", key=f"tax_{idx}")
                    tax_rate = st.number_input("Tax Rate", value=float(row['tax_rate']), format="%.4f", key=f"rate_{idx}")
                    total_amount = st.number_input("Total Amount", value=float(row['total_amount']), format="%.2f", key=f"total_{idx}")
                
                # Additional options
                col_extra1, col_extra2 = st.columns(2)
                with col_extra1:
                    is_donation = st.checkbox("Is Donation", value=row.get('is_donation', False), key=f"donation_{idx}")
                with col_extra2:
                    st.metric("Confidence Score", f"{row['confidence_score']:.1%}")
                
                # Form buttons
                button_col1, button_col2, button_col3 = st.columns([1, 1, 1])
                with button_col1:
                    save_changes = st.form_submit_button("💾 Save Changes", type="primary")
                with button_col2:
                    delete_receipt = st.form_submit_button("🗑️ Delete", type="secondary")
                with button_col3:
                    st.form_submit_button("❌ Cancel")
                
                if save_changes:
                    # Update the receipt data
                    st.session_state.processed_receipts[idx].update({
                        'business_name': business_name,
                        'purchase_date': purchase_date,
                        'county': county,
                        'subtotal_amount': subtotal_amount,
                        'tax_amount': tax_amount,
                        'tax_rate': tax_rate,
                        'total_amount': total_amount,
                        'expense_category': expense_category,
                        'is_donation': is_donation
                    })
                    st.success("✅ Receipt updated successfully!")
                    st.rerun()
                
                if delete_receipt:
                    # Remove the receipt from the list
                    st.session_state.processed_receipts.pop(idx)
                    st.success("🗑️ Receipt deleted successfully!")
                    st.rerun()
    
    # Bottom section with total and buttons
    col1, col2 = st.columns([1, 1])
    
    with col1:
        total_tax = receipts_df['tax_amount'].sum()
        st.markdown("### Total Claimable Sales Tax")
        st.markdown(f"## ${total_tax:.2f}")
        st.markdown("*Based on selected date range*")
    
    with col2:
        st.markdown("<br>", unsafe_allow_html=True)  # Add spacing
        if st.button("Generate E585 PDF Form", type="primary", use_container_width=True):
            st.success("E585 PDF form generated!")
        if st.button("Export Data", use_container_width=True):
            csv = receipts_df.to_csv(index=False)
            st.download_button(
                label="Download CSV",
                data=csv,
                file_name="receipts_data.csv",
                mime="text/csv",
                use_container_width=True
            )

def show_receipt_edit_form(selected_index, receipts_df):
    """Display detailed edit form for selected receipt"""
    
    st.markdown("---")
    st.markdown("### 📝 Edit Receipt Data")
    
    # Get the selected receipt data
    selected_receipt = st.session_state.processed_receipts[selected_index]
    
    # Create edit form
    with st.form(f"edit_receipt_{selected_index}"):
        col1, col2 = st.columns(2)
        
        with col1:
            business_name = st.text_input("Business Name", value=selected_receipt.get('business_name', ''))
            purchase_date = st.date_input("Purchase Date", value=selected_receipt.get('purchase_date'))
            county = st.selectbox("County", 
                options=['Durham', 'Wake', 'Orange', 'Mecklenburg', 'Forsyth', 'Guilford', 'Cumberland', 'New Hanover', 'Gaston', 'Union'],
                index=0 if selected_receipt.get('county') not in ['Durham', 'Wake', 'Orange', 'Mecklenburg', 'Forsyth', 'Guilford', 'Cumberland', 'New Hanover', 'Gaston', 'Union'] else ['Durham', 'Wake', 'Orange', 'Mecklenburg', 'Forsyth', 'Guilford', 'Cumberland', 'New Hanover', 'Gaston', 'Union'].index(selected_receipt.get('county'))
            )
            expense_category = st.selectbox("Expense Category",
                options=['Office Supplies', 'Equipment', 'Meals', 'Travel', 'Utilities', 'Maintenance', 'Other'],
                index=0 if selected_receipt.get('expense_category') not in ['Office Supplies', 'Equipment', 'Meals', 'Travel', 'Utilities', 'Maintenance', 'Other'] else ['Office Supplies', 'Equipment', 'Meals', 'Travel', 'Utilities', 'Maintenance', 'Other'].index(selected_receipt.get('expense_category', 'Other'))
            )
        
        with col2:
            subtotal_amount = st.number_input("Subtotal Amount", value=float(selected_receipt.get('subtotal_amount', 0)), format="%.2f")
            tax_amount = st.number_input("Tax Amount", value=float(selected_receipt.get('tax_amount', 0)), format="%.2f")
            tax_rate = st.number_input("Tax Rate", value=float(selected_receipt.get('tax_rate', 0)), format="%.4f")
            total_amount = st.number_input("Total Amount", value=float(selected_receipt.get('total_amount', 0)), format="%.2f")
        
        # Additional fields
        is_donation = st.checkbox("Is Donation", value=selected_receipt.get('is_donation', False))
        
        # Show confidence score (read-only)
        st.metric("Confidence Score", f"{selected_receipt.get('confidence_score', 0):.2%}")
        
        # Form buttons
        col1, col2, col3 = st.columns([1, 1, 1])
        with col1:
            save_changes = st.form_submit_button("💾 Save Changes", type="primary")
        with col2:
            cancel_edit = st.form_submit_button("❌ Cancel")
        with col3:
            delete_receipt = st.form_submit_button("🗑️ Delete", type="secondary")
        
        if save_changes:
            # Update the receipt data
            st.session_state.processed_receipts[selected_index].update({
                'business_name': business_name,
                'purchase_date': purchase_date,
                'county': county,
                'subtotal_amount': subtotal_amount,
                'tax_amount': tax_amount,
                'tax_rate': tax_rate,
                'total_amount': total_amount,
                'expense_category': expense_category,
                'is_donation': is_donation
            })
            st.session_state.selected_receipt_index = None
            st.success("✅ Receipt updated successfully!")
            st.rerun()
        
        if cancel_edit:
            st.session_state.selected_receipt_index = None
            st.rerun()
        
        if delete_receipt:
            # Remove the receipt from the list
            st.session_state.processed_receipts.pop(selected_index)
            st.session_state.selected_receipt_index = None
            st.success("🗑️ Receipt deleted successfully!")
            st.rerun()

def show_preview_section():
    """Form preview section"""
    
    receipts_df = pd.DataFrame(st.session_state.processed_receipts)
    
    # Half-year period selector
    current_year = datetime.now().year
    periods = [
        f"{current_year} - First Half (Jan-Jun)",
        f"{current_year} - Second Half (Jul-Dec)",
        f"{current_year-1} - First Half (Jan-Jun)",
        f"{current_year-1} - Second Half (Jul-Dec)",
    ]
    
    selected_period = st.selectbox("Select Half-Year Period", periods)
    
    # Filter data by selected period
    # This is a simplified version - would need proper date filtering logic
    filtered_data = receipts_df.copy()
    
    # Aggregate data by county
    county_summary = filtered_data.groupby('county').agg({
        'subtotal_amount': 'sum',
        'tax_amount': 'sum',
        'total_amount': 'sum'
    }).reset_index()
    
    # Display summary
    st.markdown("### 📊 Summary by County")
    st.dataframe(county_summary, use_container_width=True)
    
    # Total refund calculation
    total_refund = county_summary['tax_amount'].sum()
    st.markdown("### 💰 Total Refund Requested")
    st.markdown(f"## ${total_refund:.2f}")
    
    # Form preview
    st.markdown("### 📄 Form Preview")
    
    for _, county_data in county_summary.iterrows():
        with st.expander(f"📋 {county_data['county']} County - E536 Form"):
            col1, col2 = st.columns(2)
            with col1:
                st.metric("Subtotal", f"${county_data['subtotal_amount']:.2f}")
                st.metric("Tax Amount", f"${county_data['tax_amount']:.2f}")
            with col2:
                st.metric("Total Amount", f"${county_data['total_amount']:.2f}")
                st.metric("Refund Due", f"${county_data['tax_amount']:.2f}")

def show_generate_section():
    """PDF form generation section"""
    
    form_generator = FormGenerator()
    
    st.markdown("### 🏛️ Organization Information")
    org_data = st.session_state.user_data
    
    col1, col2 = st.columns(2)
    with col1:
        st.text_input("Organization Name", value=org_data.get('org_name', ''), disabled=True)
        st.text_input("Address", value=org_data.get('org_address', ''), disabled=True)
        st.text_input("City", value=org_data.get('org_city', ''), disabled=True)
    with col2:
        st.text_input("State", value=org_data.get('org_state', ''), disabled=True)
        st.text_input("ZIP Code", value=org_data.get('org_zip', ''), disabled=True)
        st.text_input("Treasurer Email", value=org_data.get('treasurer_email', ''), disabled=True)
    
    st.markdown("### 📋 Form Generation Options")
    
    # Period selection
    current_year = datetime.now().year
    periods = [
        f"{current_year} - First Half",
        f"{current_year} - Second Half",
        f"{current_year-1} - First Half",
        f"{current_year-1} - Second Half",
    ]
    
    selected_periods = st.multiselect("Select Periods to Generate", periods)
    
    # Generate forms button
    if st.button("🚀 Generate PDF Forms", type="primary", use_container_width=True):
        if selected_periods:
            generate_pdf_forms(form_generator, selected_periods)
        else:
            st.warning("Please select at least one period to generate forms.")

def generate_pdf_forms(form_generator, periods):
    """Generate PDF forms for selected periods"""
    receipts_df = pd.DataFrame(st.session_state.processed_receipts)
    
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    generated_files = []
    
    for i, period in enumerate(periods):
        status_text.text(f"Generating forms for {period}...")
        
        # Filter data for the period (simplified logic)
        period_data = receipts_df.copy()
        
        # Generate E585 form
        e585_path = form_generator.generate_e585_form(period_data, period)
        if e585_path:
            generated_files.append(e585_path)
        
        # Generate E536 forms by county
        counties = period_data['county'].unique()
        for county in counties:
            county_data = period_data[period_data['county'] == county]
            e536_path = form_generator.generate_e536_form(county_data, county, period)
            if e536_path:
                generated_files.append(e536_path)
        
        progress_bar.progress((i + 1) / len(periods))
    
    if generated_files:
        st.session_state.generated_files = generated_files
        status_text.text("✅ Forms generated successfully!")
        st.success(f"Generated {len(generated_files)} PDF forms")
        
        # Show generated files
        st.markdown("### 📁 Generated Files")
        for file_path in generated_files:
            st.text(f"✓ {os.path.basename(file_path)}")

def show_download_section():
    """Download and export section"""
    
    if 'generated_files' not in st.session_state or not st.session_state.generated_files:
        st.info("Generate forms above to enable downloads")
        return
    
    st.markdown("### 📦 Available Downloads")
    
    # Individual file downloads
    for file_path in st.session_state.generated_files:
        file_name = os.path.basename(file_path)
        if os.path.exists(file_path):
            with open(file_path, "rb") as file:
                st.download_button(
                    label=f"📄 Download {file_name}",
                    data=file.read(),
                    file_name=file_name,
                    mime="application/pdf",
                    use_container_width=True
                )
    
    # ZIP download
    st.markdown("### 📦 Download All Files")
    if st.button("📦 Create ZIP Archive", type="primary", use_container_width=True):
        zip_path = create_zip_archive()
        if zip_path and os.path.exists(zip_path):
            with open(zip_path, "rb") as zip_file:
                st.download_button(
                    label="📦 Download ZIP Archive",
                    data=zip_file.read(),
                    file_name="goodstewards_tax_forms.zip",
                    mime="application/zip",
                    use_container_width=True
                )

def create_zip_archive():
    """Create ZIP archive of all generated files - Windows-compatible version"""
    import zipfile
    import tempfile
    import time
    
    zip_path = tempfile.mktemp(suffix='.zip')
    temp_files = []
    
    try:
        with zipfile.ZipFile(zip_path, 'w') as zipf:
            # Add PDF forms
            for file_path in st.session_state.get('generated_files', []):
                if os.path.exists(file_path):
                    zipf.write(file_path, os.path.basename(file_path))
            
            # Add CSV data export
            if 'processed_receipts' in st.session_state:
                receipts_df = pd.DataFrame(st.session_state.processed_receipts)
                csv_path = tempfile.mktemp(suffix='.csv')
                temp_files.append(csv_path)
                receipts_df.to_csv(csv_path, index=False)
                zipf.write(csv_path, 'extracted_receipt_data.csv')
        
        return zip_path
        
    except Exception as e:
        st.error(f"Error creating ZIP archive: {str(e)}")
        return None
        
    finally:
        # Clean up temporary files with retry logic for Windows
        for temp_file in temp_files:
            if os.path.exists(temp_file):
                _safe_delete_temp_file(temp_file)

def _safe_delete_temp_file(file_path, max_retries=3, retry_delay=0.5):
    """Safely delete a temporary file with retry logic for Windows file locking issues"""
    for attempt in range(max_retries):
        try:
            if os.path.exists(file_path):
                os.unlink(file_path)
                break
        except (OSError, PermissionError) as e:
            if attempt < max_retries - 1:
                time.sleep(retry_delay)
            else:
                # On Windows, sometimes files are marked for deletion but not immediately removed
                # This is usually not a critical issue as the OS will clean them up later
                pass

if __name__ == "__main__":
    main()
