import streamlit as st
import pandas as pd
import os
import tempfile
from datetime import datetime
import json
from send_emails import MicrosoftGraphEmailSender

# Page configuration
st.set_page_config(
    page_title="Email Campaign Sender",
    page_icon="📧",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .section-header {
        font-size: 1.5rem;
        font-weight: bold;
        color: #2c3e50;
        margin-top: 2rem;
        margin-bottom: 1rem;
    }
    .info-box {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
    }
    .success-box {
        background-color: #d4edda;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #28a745;
    }
    .error-box {
        background-color: #f8d7da;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #dc3545;
    }
</style>
""", unsafe_allow_html=True)

def main():
    st.markdown('<h1 class="main-header">📧 Email Campaign Sender</h1>', unsafe_allow_html=True)
    st.markdown('<p style="text-align: center; font-size: 1.2rem;">Send personalized emails via Microsoft 365 using Microsoft Graph API</p>', unsafe_allow_html=True)
    
    # Sidebar for configuration
    with st.sidebar:
        st.markdown('<h3 class="section-header">⚙️ Configuration</h3>', unsafe_allow_html=True)
        
        # Client ID input
        client_id = st.text_input(
            "Azure AD Client ID",
            help="Enter your Azure AD application client ID",
            type="default"
        )
        
        # Authority selection
        authority = st.selectbox(
            "Authority",
            ["https://login.microsoftonline.com/common", "https://login.microsoftonline.com/organizations"],
            help="Select the appropriate authority for your organization"
        )
        
        # Rate limiting
        delay_seconds = st.slider(
            "Delay between emails (seconds)",
            min_value=0.5,
            max_value=5.0,
            value=1.0,
            step=0.5,
            help="Rate limiting to avoid overwhelming the API"
        )
        
        st.markdown("---")
        st.markdown("### 📋 Required Excel Columns")
        st.markdown("- **email**: Recipient email address")
        st.markdown("- **first_name**: Recipient first name")
        st.markdown("- **last_name**: Recipient last name")
        st.markdown("- *Optional: Any other columns can be used in templates*")
        
        st.markdown("---")
        st.markdown("### 🔑 Setup Instructions")
        st.markdown("1. Create Azure AD app registration")
        st.markdown("2. Add Mail.Send delegated permission")
        st.markdown("3. Enable device code flow")
        st.markdown("4. Copy the Client ID above")
    
    # Main content area
    if not client_id:
        st.warning("⚠️ Please enter your Azure AD Client ID in the sidebar to continue.")
        return
    
    # Initialize email sender
    try:
        sender = MicrosoftGraphEmailSender(client_id, authority)
    except Exception as e:
        st.error(f"❌ Failed to initialize email sender: {str(e)}")
        return
    
    # Authentication section
    st.markdown('<h2 class="section-header">🔐 Authentication</h2>', unsafe_allow_html=True)
    
    if 'authenticated' not in st.session_state:
        st.session_state.authenticated = False
    
    if not st.session_state.authenticated:
        if st.button("🔑 Sign In with Microsoft", type="primary"):
            with st.spinner("Authenticating..."):
                if sender.authenticate():
                    st.session_state.authenticated = True
                    st.session_state.sender = sender
                    st.success("✅ Authentication successful!")
                    st.rerun()
                else:
                    st.error("❌ Authentication failed. Please check your client ID and try again.")
    else:
        st.success("✅ You are authenticated and ready to send emails!")
        if st.button("🔄 Re-authenticate"):
            st.session_state.authenticated = False
            st.rerun()
    
    if not st.session_state.authenticated:
        return
    
    # File upload section
    st.markdown('<h2 class="section-header">📁 Upload Recipients Excel File</h2>', unsafe_allow_html=True)
    
    uploaded_file = st.file_uploader(
        "Choose an Excel file (.xlsx)",
        type=['xlsx'],
        help="Upload your Excel file with recipient information"
    )
    
    if uploaded_file is not None:
        try:
            # Read and validate Excel file
            df = sender.process_excel_file(uploaded_file)
            st.success(f"✅ Successfully loaded {len(df)} recipients")
            
            # Show preview
            st.subheader("📊 Recipients Preview")
            st.dataframe(df.head(10), use_container_width=True)
            
            if len(df) > 10:
                st.info(f"Showing first 10 of {len(df)} recipients")
            
            st.session_state.df = df
            
        except Exception as e:
            st.error(f"❌ Error reading Excel file: {str(e)}")
            return
    
    if 'df' not in st.session_state:
        return
    
    # Template section
    st.markdown('<h2 class="section-header">✏️ Email Template</h2>', unsafe_allow_html=True)
    
    # Subject template
    subject_template = st.text_input(
        "📧 Email Subject Template",
        value="{{ company|default('Mavensoft') }} — Solving Pharma Manufacturing Pain Points with Dynamics 365 Business Central",
        help="Use Jinja2 syntax with placeholders like {{ first_name }}, {{ last_name }}, {{ company }}"
    )
    
    # Body template
    st.subheader("📝 Email Body Template (HTML)")
    
    # Default template
    default_template = """<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>Email Template</title>
</head>
<body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
    <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
        <h2 style="color: #1f77b4;">Hello {{ first_name }} {{ last_name }},</h2>
        
        <p>I hope this email finds you well. I wanted to reach out because I believe your organization could benefit from our expertise in solving pharmaceutical manufacturing challenges.</p>
        
        <p>At <strong>{{ company|default('Mavensoft') }}</strong>, we specialize in implementing <strong>Microsoft Dynamics 365 Business Central</strong> solutions that address the unique pain points faced by pharmaceutical manufacturers:</p>
        
        <ul style="margin: 20px 0;">
            <li><strong>Regulatory Compliance:</strong> Built-in features for FDA, GMP, and other regulatory requirements</li>
            <li><strong>Batch Tracking:</strong> Complete traceability from raw materials to finished products</li>
            <li><strong>Quality Control:</strong> Integrated quality management and testing workflows</li>
            <li><strong>Supply Chain Visibility:</strong> Real-time monitoring of inventory and supplier performance</li>
            <li><strong>Cost Management:</strong> Accurate cost allocation and profitability analysis</li>
        </ul>
        
        <p>Would you be interested in a brief 30-minute conversation to discuss how we could help streamline your manufacturing operations?</p>
        
        <p>Best regards,<br>
        <strong>Your Name</strong><br>
        <strong>{{ company|default('Mavensoft') }}</strong></p>
        
        <hr style="border: none; border-top: 1px solid #eee; margin: 30px 0;">
        <p style="font-size: 12px; color: #666;">
            This email was sent to {{ email }}. If you'd prefer not to receive future communications, please reply with "Unsubscribe".
        </p>
    </div>
</body>
</html>"""
    
    body_template = st.text_area(
        "HTML Body Template",
        value=default_template,
        height=400,
        help="Use Jinja2 syntax with placeholders. Supports HTML formatting."
    )
    
    # Template variables info
    with st.expander("📋 Available Template Variables"):
        st.markdown("**Required variables (from Excel):**")
        st.markdown("- `{{ email }}` - Recipient email address")
        st.markdown("- `{{ first_name }}` - Recipient first name")
        st.markdown("- `{{ last_name }}` - Recipient last name")
        
        st.markdown("**Optional variables:**")
        st.markdown("- `{{ company|default('Mavensoft') }}` - Company name with fallback")
        st.markdown("- Any other columns from your Excel file")
        st.markdown("- `{{ variable|default('fallback') }}` - Use default values if variable is missing")
    
    # Dry run section
    st.markdown('<h2 class="section-header">👀 Preview Emails (Dry Run)</h2>', unsafe_allow_html=True)
    
    if st.button("🔍 Run Dry Run Preview", type="secondary"):
        with st.spinner("Generating preview..."):
            try:
                preview_data = sender.dry_run(
                    st.session_state.df, 
                    subject_template, 
                    body_template
                )
                
                st.session_state.preview_data = preview_data
                st.success(f"✅ Preview generated for {len(preview_data)} emails")
                
                # Show preview table
                preview_df = pd.DataFrame(preview_data)
                st.dataframe(preview_df, use_container_width=True)
                
                # Download preview CSV
                csv = preview_df.to_csv(index=False)
                st.download_button(
                    label="📥 Download Preview CSV",
                    data=csv,
                    file_name=f"email_preview_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                    mime="text/csv"
                )
                
            except Exception as e:
                st.error(f"❌ Error generating preview: {str(e)}")
    
    # Send campaign section
    st.markdown('<h2 class="section-header">🚀 Send Campaign</h2>', unsafe_allow_html=True)
    
    if 'preview_data' not in st.session_state:
        st.info("ℹ️ Please run a dry run preview first to ensure your templates are correct.")
        return
    
    # Campaign settings
    col1, col2 = st.columns(2)
    
    with col1:
        campaign_name = st.text_input(
            "📛 Campaign Name",
            value=f"Campaign_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            help="Name for this campaign (used in log files)"
        )
    
    with col2:
        confirm_send = st.checkbox(
            "✅ I confirm I want to send real emails",
            help="Check this box to enable the send button"
        )
    
    # Send button
    if st.button("📤 Send Campaign", type="primary", disabled=not confirm_send):
        if not confirm_send:
            st.warning("⚠️ Please confirm you want to send real emails.")
            return
        
        # Progress tracking
        progress_bar = st.progress(0)
        status_text = st.empty()
        results_container = st.container()
        
        try:
            with st.spinner("Sending campaign..."):
                results = sender.send_campaign(
                    st.session_state.df,
                    subject_template,
                    body_template,
                    dry_run=False,
                    delay_seconds=delay_seconds
                )
                
                st.session_state.campaign_results = results
                
                # Save results to CSV
                results_filename = f"{campaign_name}_results.csv"
                sender.save_results_to_csv(results, results_filename)
                
                st.success(f"✅ Campaign completed! Results saved to {results_filename}")
                
                # Show results summary
                results_df = pd.DataFrame(results)
                
                # Summary statistics
                col1, col2, col3, col4 = st.columns(4)
                
                with col1:
                    total = len(results)
                    st.metric("Total Emails", total)
                
                with col2:
                    success_count = len(results_df[results_df['status'] == 'SUCCESS'])
                    st.metric("Success", success_count)
                
                with col3:
                    failed_count = len(results_df[results_df['status'] == 'FAILED'])
                    st.metric("Failed", failed_count)
                
                with col4:
                    error_count = len(results_df[results_df['status'] == 'ERROR'])
                    st.metric("Errors", error_count)
                
                # Results table
                st.subheader("📊 Campaign Results")
                st.dataframe(results_df, use_container_width=True)
                
                # Download results
                csv = results_df.to_csv(index=False)
                st.download_button(
                    label="📥 Download Results CSV",
                    data=csv,
                    file_name=results_filename,
                    mime="text/csv"
                )
                
                # Error details if any
                if failed_count > 0 or error_count > 0:
                    st.subheader("⚠️ Failed/Error Details")
                    failed_df = results_df[results_df['status'].isin(['FAILED', 'ERROR'])]
                    st.dataframe(failed_df, use_container_width=True)
                
        except Exception as e:
            st.error(f"❌ Error sending campaign: {str(e)}")
    
    # Footer
    st.markdown("---")
    st.markdown(
        "<p style='text-align: center; color: #666; font-size: 0.9rem;'>"
        "Built with ❤️ using Python, Microsoft Graph API, and Streamlit"
        "</p>",
        unsafe_allow_html=True
    )

if __name__ == "__main__":
    main()
