# 📧 Email Campaign Sender

A Python solution for sending personalized one-to-one campaign emails via Microsoft 365 using the Microsoft Graph API with delegated authentication.

## ✨ Features

- **🔐 Secure Authentication**: Uses MSAL with device code flow for secure Microsoft 365 authentication
- **📊 Excel Integration**: Read recipient data from Excel files with automatic validation
- **🎨 Template Engine**: Jinja2 templating for personalized email subjects and HTML bodies
- **👀 Dry Run Preview**: Preview emails before sending with CSV export
- **📈 Progress Tracking**: Real-time progress tracking and comprehensive logging
- **🌐 Web UI**: Beautiful Streamlit interface for easy campaign management
- **⚡ Rate Limiting**: Configurable delays to avoid overwhelming the API
- **📝 Detailed Logging**: CSV logs with send status, errors, and timestamps

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Azure AD App Registration Setup

#### Step 1: Create App Registration
1. Go to [Azure Portal](https://portal.azure.com)
2. Navigate to **Azure Active Directory** → **App registrations**
3. Click **New registration**
4. Enter a name (e.g., "Email Campaign Sender")
5. Select **Accounts in any organizational directory and personal Microsoft accounts**
6. Click **Register**

#### Step 2: Configure Authentication
1. Go to **Authentication** in your app
2. Click **Add a platform** → **Mobile and desktop applications**
3. Check **https://login.microsoftonline.com/common/oauth2/nativeclient**
4. Click **Configure**

#### Step 3: Add API Permissions
1. Go to **API permissions**
2. Click **Add a permission**
3. Select **Microsoft Graph** → **Delegated permissions**
4. Search for and select **Mail.Send**
5. Click **Add permissions**
6. Click **Grant admin consent** (if required)

#### Step 4: Get Client ID
1. Copy the **Application (client) ID** from the Overview page
2. Use this ID in the application

### 3. Run the Application

#### Option A: Streamlit Web UI (Recommended)
```bash
streamlit run streamlit_app.py
```

#### Option B: Command Line Interface
```bash
python send_emails.py --client-id YOUR_CLIENT_ID --excel-file sample_recipients.xlsx --subject-template "{{ company|default('Mavensoft') }} — Solving Pharma Manufacturing Pain Points" --body-template templates/email_body.html.j2 --dry-run
```

## 📁 Project Structure

```
InstaMail/
├── requirements.txt              # Python dependencies
├── send_emails.py               # Core email sending module
├── streamlit_app.py             # Web UI application
├── templates/
│   └── email_body.html.j2      # Default HTML email template
├── sample_recipients.xlsx       # Sample recipient data
├── token_cache.json             # Authentication token cache (auto-generated)
└── README.md                    # This file
```

## 📊 Excel File Format

Your Excel file must contain these **required columns**:

| Column | Description | Example |
|--------|-------------|---------|
| `email` | Recipient email address | `john.doe@company.com` |
| `first_name` | Recipient first name | `John` |
| `last_name` | Recipient last name | `Doe` |

**Optional columns** can be used in templates:
- `company` - Company name
- `title` - Job title
- `industry` - Industry sector
- Any other custom columns

## 🎨 Template Variables

### Basic Variables
- `{{ email }}` - Recipient email
- `{{ first_name }}` - First name
- `{{ last_name }}` - Last name

### Advanced Variables
- `{{ company|default('Mavensoft') }}` - Company with fallback
- `{{ title|default('') }}` - Job title (empty if missing)
- `{{ variable|default('fallback') }}` - Any variable with default

### Template Examples

**Subject Template:**
```
{{ company|default('Mavensoft') }} — Solving {{ industry|default('Manufacturing') }} Pain Points
```

**HTML Body Template:**
```html
<h2>Hello {{ first_name }} {{ last_name }},</h2>
<p>Welcome to {{ company|default('our company') }}!</p>
```

## 🔧 Configuration

### Authentication Settings
- **Client ID**: Your Azure AD application client ID
- **Authority**: Microsoft identity platform authority URL
- **Scopes**: `Mail.Send` and `offline_access` (automatically configured)

### Rate Limiting
- **Default Delay**: 1 second between emails
- **Configurable**: 0.5 to 5 seconds via UI or CLI
- **Purpose**: Avoid overwhelming Microsoft Graph API

### Token Persistence
- **Automatic**: Tokens are cached to disk
- **File**: `token_cache.json` (auto-generated)
- **Benefit**: No re-authentication needed between sessions

## 📱 Usage Examples

### 1. Send Test Campaign (Dry Run)
```bash
python send_emails.py \
  --client-id "your-client-id" \
  --excel-file "recipients.xlsx" \
  --subject-template "Test: {{ first_name }}, welcome!" \
  --body-template "templates/email_body.html.j2" \
  --dry-run \
  --output-csv "preview.csv"
```

### 2. Send Real Campaign
```bash
python send_emails.py \
  --client-id "your-client-id" \
  --excel-file "recipients.xlsx" \
  --subject-template "{{ company|default('Mavensoft') }} — {{ industry|default('Business') }} Solutions" \
  --body-template "templates/email_body.html.j2" \
  --output-csv "campaign_results.csv"
```

### 3. Custom Template with Variables
```html
<!-- Subject -->
{{ company|default('Mavensoft') }} — {{ title|default('Professional') }} Solutions for {{ industry|default('Manufacturing') }}

<!-- Body -->
<p>Dear {{ first_name }} {{ last_name }},</p>
<p>As a {{ title|default('professional') }} in {{ industry|default('your industry') }}, 
you understand the challenges of {{ industry|default('modern business') }}.</p>
```

## 🚨 Error Handling

### Common Issues

#### 1. Authentication Errors
- **Invalid Client ID**: Verify your Azure AD app registration
- **Missing Permissions**: Ensure Mail.Send permission is granted
- **Token Expired**: Re-authenticate using the UI or CLI

#### 2. Excel File Errors
- **Missing Columns**: Ensure `email`, `first_name`, `last_name` are present
- **Invalid Emails**: Check for proper email format (contains `@`)
- **File Format**: Use `.xlsx` format (not `.xls`)

#### 3. Template Errors
- **Syntax Errors**: Check Jinja2 template syntax
- **Missing Variables**: Use `|default()` for optional variables
- **HTML Issues**: Ensure valid HTML structure

#### 4. API Errors
- **Rate Limiting**: Increase delay between emails
- **Network Issues**: Check internet connection
- **Service Unavailable**: Microsoft Graph API maintenance

### Troubleshooting Steps

1. **Check Authentication**: Verify client ID and permissions
2. **Validate Excel**: Ensure required columns exist
3. **Test Templates**: Use dry-run to preview emails
4. **Check Logs**: Review CSV output for error details
5. **Verify Network**: Ensure internet connectivity

## 📈 Performance & Limits

### Microsoft Graph API Limits
- **Rate Limiting**: 10,000 requests per 10 minutes per user
- **Burst Limit**: 200 requests per 10 seconds per user
- **Recommended**: 1-2 second delay between emails

### Application Performance
- **Memory Usage**: ~50MB for 1000 recipients
- **Processing Speed**: ~1 email per second (with delays)
- **File Size**: Excel files up to 100MB supported

## 🔒 Security Considerations

### Data Protection
- **Local Storage**: All data processed locally
- **Token Security**: Tokens stored securely on disk
- **No Cloud Storage**: Recipient data never leaves your system

### Authentication Security
- **Device Code Flow**: Secure authentication without password input
- **Token Refresh**: Automatic token renewal
- **Scope Limitation**: Only Mail.Send permission requested

## 🧪 Testing

### Test Environment
1. Use `--dry-run` flag for testing
2. Test with small recipient lists first
3. Verify template rendering with preview
4. Check CSV output for accuracy

### Sample Data
- Use `sample_recipients.xlsx` for testing
- Modify templates to test different scenarios
- Test with various data combinations

## 🤝 Contributing

### Development Setup
1. Clone the repository
2. Install dependencies: `pip install -r requirements.txt`
3. Set up Azure AD app registration
4. Run tests: `python -m pytest` (if tests exist)

### Code Style
- Follow PEP 8 guidelines
- Use type hints for function parameters
- Add docstrings for all functions
- Handle exceptions gracefully

## 📄 License

This project is provided as-is for educational and business use. Ensure compliance with Microsoft's terms of service and your organization's email policies.

## 🆘 Support

### Getting Help
1. Check this README for common issues
2. Review error messages in CSV logs
3. Verify Azure AD configuration
4. Test with minimal data first

### Microsoft Resources
- [Microsoft Graph API Documentation](https://docs.microsoft.com/en-us/graph/)
- [Azure AD App Registration Guide](https://docs.microsoft.com/en-us/azure/active-directory/develop/quickstart-register-app)
- [MSAL Python Documentation](https://msal-python.readthedocs.io/)

---

**Built with ❤️ using Python, Microsoft Graph API, and Streamlit**

*For business use, ensure compliance with email regulations and Microsoft's terms of service.*
