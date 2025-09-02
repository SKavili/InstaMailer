## InstaMailer — How It Works

This document explains the project structure and the end-to-end flow so you can quickly understand, run, and extend InstaMailer.

### What this app does
InstaMailer sends personalized bulk emails over SMTP using a simple desktop UI. You select an Excel file of recipients, choose an HTML email template, configure SMTP, and send. While sending, the UI shows progress and saves a timestamped CSV with results.

### Repository structure (key files)
- `launch_ui.py`: Entry point that launches the UI.
- `email_campaign_ui.py`: The main Tkinter GUI — file pickers, SMTP config inputs, start/stop controls, progress, and logs.
- `simple_smtp_sender.py`: Core engine that builds messages, connects to SMTP, sends with retries, and reports per-recipient results.
- `smtp_config.py`: Loads/validates SMTP settings (host, port, TLS/SSL, username, password).
- `pharma_outreach_template.html`: Example HTML template with placeholders (can be adapted for your campaign).
- `sample_recipients.xlsx`, `pharma_contacts.xlsx`: Example recipient sheets; at minimum an `Email` column is required.
- `campaign_results_YYYYMMDD_HHMMSS.csv`: Auto-generated after a run; shows sent/failed and any error message per recipient.
- `UI_README.md`: User-oriented guide to operating the UI.

### Data flow at a glance
1) You run `python launch_ui.py` → opens `email_campaign_ui.py` (Tkinter window).
2) In the UI you select:
   - Recipients Excel (must include an `Email` column; other columns are optional merge fields)
   - HTML template file (e.g., `pharma_outreach_template.html`)
   - SMTP settings (host/port, TLS or SSL, username, password)
3) You click Send. The UI calls functions in `simple_smtp_sender.py` to:
   - Read one row at a time from the Excel file
   - Merge row data into the HTML template (if the sender implements placeholders)
   - Construct the MIME email with subject/sender/recipient and HTML body
   - Connect to the SMTP server using `smtp_config.py` settings
   - Send, retry if configured, and capture success/failure for each recipient
4) The sender reports progress back to the UI so you can see counts and logs live.
5) When finished (or on demand), the UI writes `campaign_results_<timestamp>.csv` with the per-recipient outcome.

### Typical usage
1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Launch the UI:
   ```bash
   python launch_ui.py
   ```
3. In the app:
   - Choose your recipients Excel file
   - Choose an HTML template file
   - Enter SMTP settings (host, port, TLS/SSL, username, password)
   - Click Send; monitor progress; save results CSV when done

### File responsibilities in more detail
- `email_campaign_ui.py`
  - Presents controls to pick files and enter SMTP settings
  - Validates basic inputs (e.g., required columns)
  - Spawns the sending operation and updates progress/logs in real time
  - Writes the results CSV

- `simple_smtp_sender.py`
  - Reads recipients from Excel
  - Builds and sends HTML emails via SMTP
  - Implements retries, error handling, and per-recipient status reporting

- `smtp_config.py`
  - Centralizes SMTP configuration
  - May support loading from environment variables or prompts

### Recipients and templates
- Recipients Excel must include an `Email` column. Other columns (like `Name`, `Company`) can be used to personalize templates.
- HTML templates can include placeholders (e.g., `{{Name}}`) if the sender code supports placeholder substitution.

### Extending the app
- Add new placeholder rules or personalization logic in `simple_smtp_sender.py`.
- Support additional SMTP providers, OAuth, or token-based auth in `smtp_config.py`.
- Add scheduling, A/B tests, or more analytics in `email_campaign_ui.py`.

### Troubleshooting tips
- Authentication errors: Re-check SMTP host/port, TLS/SSL mode, username/password.
- HTML rendering issues: Validate your template and inline critical styles.
- Delivery failures: Verify recipient addresses and your SMTP provider's sending limits/quotas.

If you need a deeper dive into specific functions or class flows, open `email_campaign_ui.py` and `simple_smtp_sender.py` side by side and follow the call path from the UI button handlers to the send loop.


