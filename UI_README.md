# 📧 Email Campaign Manager UI

A beautiful, user-friendly web interface for managing your pharmaceutical email campaigns. Customize templates for different companies and select specific recipients with ease!

## 🚀 Features

### ✨ **Easy Template Management**
- **Create New Templates**: Write custom email templates for different companies
- **Save & Load**: Save templates and reuse them later
- **HTML Editor**: Full HTML support with placeholders
- **Real-time Preview**: See how your emails will look

### 🎯 **Smart Recipient Selection**
- **Company Filter**: Filter contacts by company
- **Position Filter**: Filter by job position
- **Individual Selection**: Choose specific recipients
- **Bulk Selection**: Select all filtered contacts

### 📊 **Campaign Control**
- **Custom Delays**: Set delay between emails (1-10 seconds)
- **Real-time Progress**: Monitor campaign progress
- **Results Tracking**: Download detailed campaign results
- **Success Metrics**: View success rates and statistics

## 🛠️ Installation & Setup

### 1. **Install Dependencies**
```bash
pip install streamlit pandas openpyxl
```

### 2. **Launch the UI**
```bash
python launch_ui.py
```

**OR** directly with Streamlit:
```bash
streamlit run email_campaign_ui.py
```

### 3. **Access the Interface**
- The UI will automatically open in your browser
- If not, go to: `http://localhost:8501`

## 📖 How to Use

### **Step 1: Select Recipients**
1. **Use the sidebar** to filter contacts
2. **Choose company** (e.g., "PharmaCorp", "MedTech")
3. **Select position** (e.g., "Operations Manager", "Quality Director")
4. **Pick recipients**:
   - ✅ **Select All Filtered**: Choose all contacts matching your filters
   - 🔍 **Individual Selection**: Check specific contacts manually

### **Step 2: Create Email Template**
1. **Go to "Create New" tab**
2. **Name your template** (e.g., "Pharma Company A", "Medical Device B")
3. **Write subject** with placeholders:
   ```
   Pharmaceutical Solution for {company} - {position} Role
   ```
4. **Customize email body** using HTML and placeholders:
   ```html
   <h2>Dear {first_name} {last_name},</h2>
   <p>Welcome to {company}!</p>
   <p>As a {position}, you understand the challenges...</p>
   ```

### **Step 3: Send Campaign**
1. **Review recipients** in the right sidebar
2. **Set delay** between emails (recommended: 3-5 seconds)
3. **Click "Send Campaign"** button
4. **Monitor progress** and view results

## 🔧 Available Placeholders

Use these placeholders in your templates:

| Placeholder | Description | Example |
|-------------|-------------|---------|
| `{first_name}` | Recipient's first name | John |
| `{last_name}` | Recipient's last name | Doe |
| `{company}` | Company name | PharmaCorp |
| `{position}` | Job position | Operations Manager |
| `{industry}` | Industry type | Pharmaceutical |
| `{email}` | Email address | john@pharmacorp.com |

## 💾 Template Management

### **Saving Templates**
1. Create your template
2. Give it a descriptive name
3. Click "Save Template"
4. Templates are saved in the `templates/` folder

### **Loading Templates**
1. Go to "Load Saved" tab
2. Select a template from the dropdown
3. Click "Use This Template"
4. Modify if needed and send

## 📊 Campaign Results

After sending a campaign, you'll see:

- **Success Metrics**: Total emails, successful sends, success rate
- **Detailed Results**: Status of each email (SUCCESS/FAILED/ERROR)
- **Download CSV**: Get campaign results as a CSV file
- **Timestamps**: When each email was sent

## 🎨 Customization Examples

### **Company-Specific Templates**

**For PharmaCorp:**
```html
<h2>Dear {first_name},</h2>
<p>As a leading pharmaceutical company, {company} faces unique challenges...</p>
```

**For MedTech:**
```html
<h2>Hello {first_name} {last_name},</h2>
<p>In the medical device industry, {company} understands the importance of...</p>
```

### **Position-Specific Messaging**

**For Operations Managers:**
```html
<p>As an {position}, you're responsible for streamlining processes...</p>
```

**For Quality Directors:**
```html
<p>Your role as {position} is crucial for maintaining compliance...</p>
```

## ⚠️ Important Notes

### **Rate Limiting**
- **Gmail**: 500 emails/day, 20/hour
- **Use delays** to avoid being flagged as spam
- **Recommended**: 3-5 seconds between emails

### **Best Practices**
- **Test first**: Send to yourself before large campaigns
- **Personalize**: Use company and position-specific messaging
- **Save templates**: Reuse successful templates
- **Monitor results**: Track success rates and improve

## 🔍 Troubleshooting

### **Common Issues**

1. **UI won't launch**
   - Check if Streamlit is installed: `pip install streamlit`
   - Verify Python version (3.7+)

2. **No contacts shown**
   - Run the campaign script first to create contacts
   - Check if `pharma_contacts.xlsx` exists

3. **Email sending fails**
   - Verify Gmail credentials in `smtp_config.py`
   - Check if App Password is correct
   - Ensure 2FA is enabled on Gmail

### **Debug Mode**
Enable detailed logging in the campaign script:
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## 📁 File Structure

```
📁 Your Project/
├── 📄 email_campaign_ui.py      # Main UI application
├── 📄 launch_ui.py              # UI launcher script
├── 📄 simple_smtp_sender.py     # SMTP email sender
├── 📄 smtp_config.py            # Email configuration
├── 📄 pharma_contacts.xlsx      # Contact list
├── 📁 templates/                # Saved email templates
└── 📄 UI_README.md              # This file
```

## 🎉 You're Ready!

Your Email Campaign Manager UI is now set up and ready to:

- ✅ **Create custom templates** for different companies
- ✅ **Select specific recipients** with smart filtering
- ✅ **Send targeted campaigns** with personalized messaging
- ✅ **Track results** and improve your outreach
- ✅ **Scale campaigns** as your business grows

**Next Step**: Launch the UI and create your first custom campaign!

---

**💡 Pro Tip**: Create different templates for different industries (Pharmaceutical, Medical Devices, Biotechnology) and save them for future use!


