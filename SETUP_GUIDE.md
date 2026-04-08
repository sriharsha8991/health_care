# Healthcare Virtual Assistant - Setup & Security Guide

## 🔒 CRITICAL SECURITY UPDATES (February 2026)

This codebase has been **completely refactored** to address critical security vulnerabilities:

### ✅ Fixed Issues:
- **Removed all hardcoded API keys** from source files
- **Centralized configuration** using environment variables
- **Added input validation** and sanitization
- **Implemented comprehensive error handling**
- **Added audit logging** for all user actions
- **Created JSON-based data storage** with thread-safe operations
- **Protected sensitive files** with proper .gitignore rules

### ⚠️ BEFORE YOU START:
1. **Never commit `.env` files** with real credentials
2. **Rotate any API keys** that were previously exposed
3. **Review `.gitignore`** to ensure sensitive files are excluded
4. **Use app passwords** for Gmail (not your main password)

---

## 🚀 Quick Start Guide

### Step 1: Environment Setup

```bash
# Clone the repository
cd healthcare

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Step 2: Configure Environment Variables

```bash
# Copy the example environment file
cp .env.example .env

# Edit .env with your actual credentials
# CRITICAL: Never commit this file!
```

Required environment variables in `.env`:
```bash
# Google Gemini AI
GEMINI_API_KEY=your_actual_api_key_here
GEMINI_MODEL=gemini-2.0-flash

# Email Configuration
EMAIL_SENDER=your_email@gmail.com
EMAIL_PASSWORD=your_gmail_app_password
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587

# Google Calendar API
CREDENTIALS_PATH=credentials.json
TOKEN_PATH=token.json

# Admin Contact
DOCTOR_EMAIL=doctor@example.com
```

### Step 3: Get API Keys

#### Google Gemini API Key:
1. Visit https://makersuite.google.com/app/apikey
2. Sign in with your Google account
3. Click "Create API Key"
4. Copy the key to your `.env` file

#### Gmail App Password:
1. Enable 2-Factor Authentication on your Google account
2. Visit https://myaccount.google.com/apppasswords
3. Generate a new app password
4. Use this password in `.env` (not your regular Gmail password)

#### Google Calendar API:
1. Visit https://console.cloud.google.com/
2. Create a new project or select existing
3. Enable Google Calendar API
4. Create OAuth 2.0 credentials
5. Download `credentials.json` to project root
6. **Important**: Add `credentials.json` to `.gitignore`

### Step 4: Verify Security

```bash
# Check that sensitive files are ignored
git status

# These should NOT appear:
# - .env
# - credentials.json
# - token.json
# - data/ directory

# If they appear, add them to .gitignore immediately
```

### Step 5: Run the Application

```bash
# Start the Streamlit app
streamlit run app.py

# The app will open in your browser at http://localhost:8501
```

---

## 📁 Project Structure

```
healthcare/
├── app.py                      # Main application entry point
├── .env                        # Environment variables (NEVER COMMIT!)
├── .env.example                # Template for environment setup
├── .gitignore                  # Git ignore rules (protects sensitive files)
├── requirements.txt            # Python dependencies
├── credentials.json            # Google API credentials (NEVER COMMIT!)
│
├── pages/                      # Streamlit pages
│   ├── symptom_check.py        # AI symptom checker
│   ├── appointment_booking.py  # Calendar integration
│   ├── lab_results.py          # Lab report interpreter
│   ├── emergency.py            # Emergency assistant
│   ├── lifestyle.py            # Lifestyle coach
│   ├── health_education.py     # Health info portal
│   └── send_email.py           # Email handler
│
├── src/                        # Core utilities
│   ├── config.py               # ✨ NEW: Centralized configuration
│   ├── validators.py           # ✨ NEW: Input validation
│   ├── logger.py               # ✨ NEW: Logging system
│   ├── data_store.py           # ✨ NEW: JSON data storage
│   ├── agent.py                # Health education agent
│   └── ui_components.py        # Reusable UI components
│
├── data/                       # JSON data files (auto-created)
│   ├── users.json
│   ├── appointments.json
│   ├── conversations.json
│   ├── medical_history.json
│   └── lifestyle_goals.json
│
└── logs/                       # Application logs (auto-created)
    ├── healthcare_app_*.log
    ├── healthcare_errors_*.log
    └── healthcare_audit_*.log
```

---

## 🔧 New Features & Improvements

### 1. Centralized Configuration (`src/config.py`)
- All API keys loaded from environment variables
- No hardcoded secrets in source code
- Validation to ensure required config is set
- Easy to switch between environments

### 2. Input Validation (`src/validators.py`)
- Email format validation
- Phone number validation
- Name sanitization
- Date/time validation
- File upload validation
- AI prompt injection prevention

### 3. Comprehensive Logging (`src/logger.py`)
- Application logs for debugging
- Error logs with full context
- Audit logs for compliance
- Security event tracking
- Automatic log rotation

### 4. JSON Data Storage (`src/data_store.py`)
- Thread-safe file operations
- Appointment history
- Conversation logs
- Medical records
- User profiles
- Lifestyle goals tracking

### 5. Error Handling
- Specific exception handling
- User-friendly error messages
- Automatic error logging
- Graceful degradation

---

## 🛡️ Security Best Practices

### For Development:
```bash
# 1. Check .gitignore before committing
cat .gitignore

# 2. Verify no secrets in staged files
git diff --staged

# 3. Use environment-specific .env files
# .env.development
# .env.production
```

### For Production:
1. **Use a secrets manager** (AWS Secrets Manager, Azure Key Vault)
2. **Enable HTTPS** for all connections
3. **Implement rate limiting** on API endpoints
4. **Set up monitoring** for security events
5. **Regular security audits** of logs
6. **Database encryption** for sensitive data

### API Key Security:
```bash
# If you accidentally committed secrets:
1. Immediately rotate ALL exposed keys
2. Remove from git history: git filter-branch
3. Force push: git push --force
4. Notify team members
```

---

## 📊 Data Storage

All data is stored in JSON files under `data/` directory:

### Appointments (`data/appointments.json`)
```json
[
  {
    "id": "APT20260204123045",
    "name": "John Doe",
    "email": "john@example.com",
    "phone": "+1234567890",
    "date": "2026-02-10",
    "time": "10:00",
    "reason": "Annual checkup",
    "status": "confirmed",
    "created_at": "2026-02-04T12:30:45"
  }
]
```

### Conversations (`data/conversations.json`)
- Session ID for tracking
- Full message history
- Feature identification
- Timestamps

### Medical History (`data/medical_history.json`)
- User-specific records
- Lab results
- Symptom check history
- Type categorization

---

## 🔍 Troubleshooting

### Issue: "Configuration errors found"
**Solution**: Check that all required variables are set in `.env`

### Issue: "Failed to initialize Gemini model"
**Solution**: Verify your `GEMINI_API_KEY` is valid and active

### Issue: "Email sending failed"
**Solution**: 
1. Enable 2FA on Gmail
2. Use App Password (not regular password)
3. Check SMTP settings

### Issue: "Google Calendar authentication failed"
**Solution**:
1. Delete `token.json`
2. Restart the app
3. Complete OAuth flow in browser
4. Accept all calendar permissions

### Issue: "Permission denied" errors
**Solution**: Check file permissions on `data/` and `logs/` directories

---

## 📝 Logging & Monitoring

### Log Files:
- `logs/healthcare_app_*.log` - All application events
- `logs/healthcare_errors_*.log` - Errors only
- `logs/healthcare_audit_*.log` - User actions and AI interactions

### Log Format:
```
2026-02-04 12:30:45 - symptom_check - INFO - Generated response for symptom check
2026-02-04 12:30:45 - AUDIT - Action: appointment_booked | User: john@example.com
```

### Monitoring Tips:
```bash
# Watch logs in real-time
tail -f logs/healthcare_app_$(date +%Y%m%d).log

# Search for errors
grep "ERROR" logs/healthcare_errors_*.log

# Check audit trail
grep "appointment_booked" logs/healthcare_audit_*.log
```

---

## 🧪 Testing

### Manual Testing Checklist:
- [ ] Symptom checker accepts and validates input
- [ ] Appointment booking validates email/phone
- [ ] Lab results processes PDF/images
- [ ] Emergency assistant handles voice input
- [ ] Lifestyle coach saves goals
- [ ] All errors are logged
- [ ] Data persists in JSON files

### Security Testing:
- [ ] API keys not visible in source
- [ ] Input sanitization prevents injection
- [ ] File uploads validated
- [ ] Error messages don't leak secrets
- [ ] Audit logs track user actions

---

## 📚 Additional Resources

- [Streamlit Documentation](https://docs.streamlit.io/)
- [Google Gemini API](https://ai.google.dev/docs)
- [Google Calendar API](https://developers.google.com/calendar)
- [HIPAA Compliance Guide](https://www.hhs.gov/hipaa/index.html)

---

## ⚖️ Legal & Compliance

### Medical Disclaimer:
This application provides information only and is **not a substitute for professional medical advice**. Always consult qualified healthcare professionals for medical decisions.

### Data Privacy:
- User data stored locally in JSON files
- No data transmitted to third parties (except Google APIs)
- Users responsible for protecting their data/
- No guarantees of HIPAA compliance in current state

### Liability:
- This is a demonstration/educational project
- Not intended for production medical use
- Developers not liable for medical decisions based on this tool

---

## 🤝 Contributing

Before contributing:
1. Review security guidelines above
2. Never commit secrets or credentials
3. Add tests for new features
4. Update documentation
5. Follow existing code style

---

## 📞 Support

For issues or questions:
1. Check troubleshooting section above
2. Review logs in `logs/` directory
3. Check that `.env` is configured correctly
4. Verify all API keys are valid

---

**Last Updated**: February 4, 2026  
**Version**: 2.0 (Security Refactor)
