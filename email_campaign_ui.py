import streamlit as st
import pandas as pd
import os
from simple_smtp_sender import GraphEmailSender, SimpleSMTPSender
from smtp_config import GRAPH_CONFIG as ACTIVE_GRAPH
import json
from datetime import datetime
from streamlit.components.v1 import html as st_html
import html as html_lib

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
        background: linear-gradient(90deg, #1e3c72 0%, #2a5298 100%);
        padding: 1rem;
        border-radius: 10px;
        color: white;
        text-align: center;
        margin-bottom: 2rem;
    }
    .success-box {
        background-color: #d4edda;
        border: 1px solid #c3e6cb;
        border-radius: 5px;
        padding: 1rem;
        margin: 1rem 0;
    }
    .error-box {
        background-color: #f8d7da;
        border: 1px solid #f5c6cb;
        border-radius: 5px;
        padding: 1rem;
        margin: 1rem 0;
    }
    .info-box {
        background-color: #d1ecf1;
        border: 1px solid #bee5eb;
        border-radius: 5px;
        padding: 1rem;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

def load_contacts():
    """Load contacts from Excel file."""
    try:
        if os.path.exists("pharma_contacts.xlsx"):
            return pd.read_excel("pharma_contacts.xlsx")
        else:
            st.error("Contacts file not found. Please run the campaign script first to create contacts.")
            return None
    except Exception as e:
        st.error(f"Error loading contacts: {e}")
        return None

def save_template(template_name, subject, body):
    """Save email template."""
    templates_dir = "templates"
    if not os.path.exists(templates_dir):
        os.makedirs(templates_dir)
    
    template_data = {
        "name": template_name,
        "subject": subject,
        "body": body,
        "created_at": datetime.now().isoformat()
    }
    
    template_file = os.path.join(templates_dir, f"{template_name}.json")
    with open(template_file, "w", encoding="utf-8") as f:
        json.dump(template_data, f, indent=2, ensure_ascii=False)
    
    return template_file

def load_templates():
    """Load saved templates."""
    templates_dir = "templates"
    if not os.path.exists(templates_dir):
        return []
    
    templates = []
    for file in os.listdir(templates_dir):
        if file.endswith(".json"):
            try:
                with open(os.path.join(templates_dir, file), "r", encoding="utf-8") as f:
                    template_data = json.load(f)
                    templates.append(template_data)
            except:
                continue
    
    return templates

# send using Graph

def send_custom_campaign(recipients, subject_template, body_template, delay_seconds=3.0):
    try:
        sender = GraphEmailSender(
            client_id=ACTIVE_GRAPH["client_id"],
            client_secret=ACTIVE_GRAPH["client_secret"],
            tenant_id=ACTIVE_GRAPH["tenant_id"],
            sender=ACTIVE_GRAPH["sender"]
        )
        results = sender.send_campaign(
            recipients=recipients,
            subject_template=subject_template,
            body_template=body_template,
            delay_seconds=delay_seconds
        )
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        results_file = f"campaign_results_{timestamp}.csv"
        # Reuse CSV utility via SimpleSMTPSender for convenience
        SimpleSMTPSender("", 0, "", "").save_results_to_csv(results, results_file)
        return results, results_file
    except Exception as e:
        st.error(f"Error sending campaign: {e}")
        return None, None

def build_simple_html(greeting_name, intro_line, challenges_lines, solutions_lines, results_line, cta_text, cta_email, footer_name, footer_email, footer_phone, company, address):
    """Compose a nice-looking HTML email from simple fields. Placeholders remain for personalization."""
    def render_list(items, color):
        lis = "\n".join([f'<li style="margin-bottom: 10px;">{html_lib.escape(i)}</li>' for i in items if i.strip()])
        if not lis:
            return ""
        return f"<ul style=\"margin: 0; padding-left: 20px; color: {color};\">{lis}</ul>"

    challenges_html = render_list(challenges_lines, "#d84315")
    solutions_html = render_list(solutions_lines, "#1b5e20")

    body = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset=\"utf-8\">
    <meta name=\"viewport\" content=\"width=device-width, initial-scale=1.0\">
    <title>Pharmaceutical Industry Solution</title>
</head>
<body style=\"font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; line-height: 1.6; color: #333; margin: 0; padding: 0; background-color: #f8f9fa;\">
    <div style=\"max-width: 650px; margin: 0 auto; background-color: #ffffff; box-shadow: 0 4px 6px rgba(0,0,0,0.1);\">
        <div style=\"background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%); padding: 30px 20px; text-align: center;\">
            <h1 style=\"color: #ffffff; margin: 0; font-size: 28px; font-weight: 300;\">Mavensoft Systems</h1>
            <p style=\"color: #e3f2fd; margin: 10px 0 0 0; font-size: 16px;\">Pharmaceutical Industry Solutions</p>
        </div>
        <div style=\"padding: 40px 30px;\">
            <h2 style=\"color: #1e3c72; margin-bottom: 25px; font-size: 24px;\">Dear {{first_name}} {{last_name}},</h2>
            <p style=\"margin-bottom: 20px; font-size: 16px;\">I'm <strong>{greeting_name}</strong> from <strong>Mavensoft</strong>. {intro_line}</p>
            <div style=\"background-color: #fff3e0; padding: 25px; border-radius: 8px; margin: 25px 0; border-left: 4px solid #ff9800;\">
                <h3 style=\"color: #e65100; margin-top: 0; margin-bottom: 20px; font-size: 20px;\">Current Industry Challenges</h3>
                {challenges_html}
            </div>
            <div style=\"background-color: #e8f5e8; padding: 25px; border-radius: 8px; margin: 25px 0; border-left: 4px solid #4caf50;\">
                <h3 style=\"color: #2e7d32; margin-top: 0; margin-bottom: 20px; font-size: 20px;\">Our Solution</h3>
                {solutions_html}
            </div>
            <div style=\"background-color: #e3f2fd; padding: 25px; border-radius: 8px; margin: 25px 0; border-left: 4px solid #2196f3;\">
                <p style=\"margin: 0; color: #0d47a1; font-size: 18px; font-weight: 600;\">{results_line}</p>
            </div>
            <div style=\"text-align: center; margin: 30px 0;\">
                <a href=\"mailto:{cta_email}?subject=Pharmaceutical%20Industry%20Solution%20Discussion\" style=\"background-color: #1e3c72; color: #ffffff; padding: 15px 30px; text-decoration: none; border-radius: 25px; font-weight: 600; display: inline-block;\">{cta_text}</a>
            </div>
        </div>
        <div style=\"background-color: #f5f5f5; padding: 30px; text-align: center; border-top: 1px solid #e0e0e0;\">
            <p style=\"margin: 0 0 15px 0; color: #666; font-size: 16px;\"><strong>Thanks & Regards,</strong></p>
            <p style=\"margin: 0 0 20px 0; color: #1e3c72; font-size: 18px; font-weight: 600;\">{footer_name}</p>
            <div style=\"margin-bottom: 20px;\">
                <p style=\"margin: 5px 0; color: #666;\"><a href=\"mailto:{footer_email}\" style=\"color: #1e3c72; text-decoration: none;\">{footer_email}</a></p>
                <p style=\"margin: 5px 0; color: #666;\"><a href=\"tel:{footer_phone}\" style=\"color: #1e3c72; text-decoration: none;\">{footer_phone}</a></p>
            </div>
            <div style=\"border-top: 1px solid #e0e0e0; padding-top: 20px;\">
                <p style=\"margin: 0; color: #666; font-size: 14px;\"><strong>{company}</strong></p>
                <p style=\"margin: 5px 0; color: #666; font-size: 14px;\">{address}</p>
            </div>
        </div>
    </div>
</body>
</html>"""
    return body

def main():
    # Header
    st.markdown("""
    <div class="main-header">
        <h1>📧 Email Campaign Sender</h1>
        <p>Manage your pharmaceutical outreach campaigns with ease</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Sidebar
    st.sidebar.title("🎯 Campaign Settings")
    
    # Load contacts
    contacts_df = load_contacts()
    
    if contacts_df is None:
        st.error("Please run the campaign script first to create contacts.")
        return
    
    # Company filter
    companies = ["All"] + list(contacts_df['company'].unique())
    selected_company = st.sidebar.selectbox("Filter by Company:", companies)
    
    # Position filter
    if selected_company != "All":
        company_contacts = contacts_df[contacts_df['company'] == selected_company]
        positions = ["All"] + list(company_contacts['position'].unique())
        selected_position = st.sidebar.selectbox("Filter by Position:", positions)
    else:
        positions = ["All"] + list(contacts_df['position'].unique())
        selected_position = st.sidebar.selectbox("Filter by Position:", positions)
    
    # Filter contacts
    filtered_contacts = contacts_df.copy()
    if selected_company != "All":
        filtered_contacts = filtered_contacts[filtered_contacts['company'] == selected_company]
    if selected_position != "All":
        filtered_contacts = filtered_contacts[filtered_contacts['position'] == selected_position]
    
    # Recipient selection
    st.sidebar.subheader("👥 Select Recipients")
    
    # Select all checkbox
    select_all = st.sidebar.checkbox("Select All Filtered", value=True)
    
    if select_all:
        selected_recipients = filtered_contacts.to_dict('records')
    else:
        # Individual selection
        selected_recipients = []
        for _, row in filtered_contacts.iterrows():
            if st.sidebar.checkbox(
                f"{row['first_name']} {row['last_name']} ({row['company']})",
                value=True,
                key=f"recipient_{row['email']}"
            ):
                selected_recipients.append(row.to_dict())
    
    st.sidebar.info(f"Selected: {len(selected_recipients)} recipients")
    
    # Main content area
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("📝 Email Template Editor")
        mode = st.radio("Mode:", ["Simple (No HTML)", "Advanced (HTML)"] , index=0, horizontal=True)
        
        if mode == "Simple (No HTML)":
            st.markdown("Fill these fields. We create the design automatically.")
            template_name = st.text_input("Template Name:", placeholder="e.g., Pharma Simple Template")
            subject_template = st.text_input(
                "Subject:",
                value="Pharmaceutical Solution for {company} - {position}",
            )
            greeting_name = st.text_input("Your name:", value="Sesha")
            intro_line = st.text_input("Intro line:", value="Many pharmaceutical manufacturers face challenges like the following.")
            col_a, col_b = st.columns(2)
            with col_a:
                challenges_raw = st.text_area("Challenges (one per line):", height=120, value="Disconnected systems causing delays\nBatch tracking and compliance complexity\nNo real-time visibility on key metrics\nManual reporting slows decisions")
            with col_b:
                solutions_raw = st.text_area("Solutions (one per line):", height=120, value="Unified Finance, Manufacturing, Inventory, Quality\nAutomated batch tracking & compliance\nReal-time dashboards for decisions\nScalable growth without extra manual work")
            results_line = st.text_input("Results line:", value="Companies achieved up to 40% faster planning and strong ROI within months.")
            cta_text = st.text_input("Button text:", value="Schedule a Discussion")
            cta_email = st.text_input("Button email:", value=ACTIVE_GRAPH["sender"])
            st.markdown("---")
            st.markdown("Footer")
            footer_name = st.text_input("Footer name:", value="Sesha Reddy")
            footer_email = st.text_input("Footer email:", value=ACTIVE_GRAPH["sender"])
            footer_phone = st.text_input("Footer phone:", value="+91 8790616324")
            company = st.text_input("Company:", value="Mavensoft Systems Pvt. Ltd.")
            address = st.text_input("Address:", value="Plot No: 203, Kavuri Hills, Madhapur, Hyderabad-500081")

            challenges_lines = [l.strip() for l in challenges_raw.split("\n") if l.strip()]
            solutions_lines = [l.strip() for l in solutions_raw.split("\n") if l.strip()]

            # Build HTML template from simple fields
            body_template = build_simple_html(
                greeting_name, intro_line, challenges_lines, solutions_lines, results_line,
                cta_text, cta_email, footer_name, footer_email, footer_phone, company, address
            )

            st.markdown("#### Preview")
            preview_html = body_template.replace("{{first_name}}", "First").replace("{{last_name}}", "Last")
            st_html(preview_html, height=500)

            if st.button("💾 Save Template", type="primary"):
                if template_name and subject_template and body_template:
                    save_template(template_name, subject_template, body_template)
                    st.success(f"Template '{template_name}' saved successfully!")
                else:
                    st.error("Please fill in all template fields.")
        else:
            # Advanced HTML mode (existing editor)
            template_tab1, template_tab2 = st.tabs(["Create New", "Load Saved"])
            with template_tab1:
                template_name = st.text_input("Template Name:", placeholder="e.g., Pharma Company A, Medical Device B")
                subject_template = st.text_input(
                    "Subject Template:",
                    value="Pharmaceutical Industry Solution - {company} {position} Role",
                    help="Use {field_name} for placeholders (e.g., {first_name}, {company})"
                )
                st.subheader("Email Body Template")
                st.markdown("**Available placeholders:** `{first_name}`, `{last_name}`, `{company}`, `{position}`, `{industry}`")
                default_template = """<!DOCTYPE html>
<html>
<head>
    <meta charset=\"utf-8\">
    <meta name=\"viewport\" content=\"width=device-width, initial-scale=1.0\">
    <title>Pharmaceutical Industry Solution</title>
</head>
<body style=\"font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; line-height: 1.6; color: #333; margin: 0; padding: 0; background-color: #f8f9fa;\">\n    <div style=\"max-width: 650px; margin: 0 auto; background-color: #ffffff; box-shadow: 0 4px 6px rgba(0,0,0,0.1);\">\n        <!-- your HTML here -->\n    </div>
</body>
</html>"""
                body_template = st.text_area(
                    "Email Body (HTML):",
                    value=default_template,
                    height=400,
                    help="Write your HTML email template here. Use placeholders like {first_name}, {company}, etc."
                )
                if st.button("💾 Save Template", type="primary"):
                    if template_name and subject_template and body_template:
                        save_template(template_name, subject_template, body_template)
                        st.success(f"Template '{template_name}' saved successfully!")
                    else:
                        st.error("Please fill in all template fields.")
            with template_tab2:
                st.subheader("Load Saved Templates")
                templates = load_templates()
                if templates:
                    template_names = [t["name"] for t in templates]
                    selected_template_name = st.selectbox("Select Template:", template_names)
                    if selected_template_name:
                        template = next(t for t in templates if t["name"] == selected_template_name)
                        st.text_input("Subject:", value=template["subject"], key="loaded_subject")
                        st.text_area("Body:", value=template["body"], height=300, key="loaded_body")
                        if st.button("📤 Use This Template"):
                            subject_template = template["subject"]
                            body_template = template["body"]
                            st.success("Template loaded! You can now send the campaign.")
                else:
                    st.info("No saved templates found. Create a new one first.")
    
    with col2:
        st.subheader("📊 Recipients Preview")
        
        if selected_recipients:
            st.write(f"**Total Recipients:** {len(selected_recipients)}")
            preview_df = pd.DataFrame(selected_recipients)
            st.dataframe(preview_df[['first_name', 'last_name', 'company', 'position']].head(5))
            if len(selected_recipients) > 5:
                st.info(f"... and {len(selected_recipients) - 5} more recipients")
        else:
            st.warning("No recipients selected. Use the sidebar to select recipients.")
        
        # Campaign settings
        st.subheader("⚙️ Campaign Settings")
        delay_seconds = st.slider("Delay between emails (seconds):", 1.0, 10.0, 3.0, 0.5)
        
        # Send campaign button
        if selected_recipients and 'subject_template' in locals() and 'body_template' in locals() and subject_template and body_template:
            if st.button("🚀 Send Campaign", type="primary", use_container_width=True):
                with st.spinner("Sending emails..."):
                    results, results_file = send_custom_campaign(
                        selected_recipients, subject_template, body_template, delay_seconds
                    )
                if results:
                    st.success("Campaign completed successfully!")
                    st.subheader("📈 Campaign Results")
                    success_count = sum(1 for r in results if r["status"] == "SUCCESS")
                    total_count = len(results)
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("Total Emails", total_count)
                    with col2:
                        st.metric("Successful", success_count)
                    with col3:
                        st.metric("Success Rate", f"{(success_count/total_count)*100:.1f}%")
                    if os.path.exists(results_file):
                        with open(results_file, "r") as f:
                            st.download_button(
                                label="📥 Download Results CSV",
                                data=f.read(),
                                file_name=results_file,
                                mime="text/csv"
                            )
                    st.subheader("📋 Detailed Results")
                    results_df = pd.DataFrame(results)
                    st.dataframe(results_df)
                else:
                    st.error("Campaign failed. Check the error messages above.")
        else:
            st.info("Configure template and select recipients to send campaign.")
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; color: #666; padding: 1rem;">
        <p>📧 Email Campaign Sender | Powered by Mavensoft Systems</p>
        <p>Sender: {sender}</p>
    </div>
    """.format(sender=ACTIVE_GRAPH["sender"]), unsafe_allow_html=True)

if __name__ == "__main__":
    main()

