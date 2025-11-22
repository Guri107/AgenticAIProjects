# 🤖 WhatsApp Appointment Assistant

An intelligent, AI-powered appointment booking system for local clinics using WhatsApp as the primary interface. Built with Google Gemini AI, Flask, and PostgreSQL.

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![Flask](https://img.shields.io/badge/Flask-3.0+-green.svg)](https://flask.palletsprojects.com/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

## 📋 Table of Contents

- [Features](#-features)
- [Architecture](#-architecture)
- [Technology Stack](#-technology-stack)
- [Prerequisites](#-prerequisites)
- [Installation](#-installation)
- [Configuration](#-configuration)
- [Usage](#-usage)
- [API Documentation](#-api-documentation)
- [Testing](#-testing)
- [Deployment](#-deployment)
- [Contributing](#-contributing)
- [License](#-license)

## ✨ Features

### Core Capabilities
- 🗣️ **Natural Language Processing**: Understand conversational booking requests using Google Gemini AI
- 📱 **WhatsApp Integration**: Seamless communication via Twilio WhatsApp API
- 📅 **Smart Scheduling**: Intelligent appointment management with conflict prevention
- 🔔 **Automated Reminders**: 24-hour advance WhatsApp reminders
- 💬 **Context-Aware Conversations**: Maintains conversation history for natural interactions
- 🔄 **Multi-Function Support**: Book, cancel, reschedule, and view appointments

### Advanced Features
- ⚡ Background task processing with Celery
- 🗄️ Robust PostgreSQL database with proper relationships
- 🔐 Patient data privacy and security
- 📊 Conversation history tracking
- ⏰ Timezone-aware scheduling
- 🎯 Working hours and days validation

## 🏗️ Architecture

```
┌─────────────┐
│   Patient   │ ──WhatsApp──▶ ┌──────────────┐
│  (WhatsApp) │               │    Twilio    │
└─────────────┘               │  WhatsApp API│
                              └──────┬───────┘
                                     │
                              ┌──────▼───────┐
                              │     Flask    │
                              │   Webhook    │
                              └──────┬───────┘
                                     │
                    ┌────────────────┼────────────────┐
                    │                │                │
            ┌───────▼────┐   ┌──────▼──────┐  ┌─────▼─────┐
            │  Gemini AI │   │ PostgreSQL  │  │   Redis   │
            │   Agent    │   │  Database   │  │   Cache   │
            └────────────┘   └─────────────┘  └───────────┘
                    │
            ┌───────▼────────┐
            │ Celery Workers │
            │  (Reminders)   │
            └────────────────┘
```

## 🛠️ Technology Stack

| Category | Technology |
|----------|-----------|
| **Backend** | Python 3.11+, Flask 3.0+ |
| **AI/NLP** | Google Gemini AI (gemini-2.5-flash-lite) |
| **Database** | PostgreSQL 18, SQLAlchemy 2.0 |
| **Cache/Queue** | Redis 7+ |
| **Task Queue** | Celery 5.3+ |
| **Communication** | Twilio WhatsApp API |
| **Configuration** | Pydantic Settings, python-dotenv |
| **Logging** | structlog |

## 📋 Prerequisites

- Python 3.11 or higher
- PostgreSQL 18
- Redis 7
- Twilio Account (with WhatsApp sandbox enabled)
- Google Cloud Account (for Gemini API)
- ngrok (for local development)

## 🚀 Installation

### 1. Clone Repository

```bash
git clone https://github.com/Guri107/AgenticAIProjects.git
cd AgenticAIProjects/whatsapp-appointment-assistant
```

### 2. Create Virtual Environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Setup Database

```bash
# Start PostgreSQL service
# Windows: services.msc → Start postgresql-x64-18
# Linux: sudo systemctl start postgresql

# Create database
psql -U postgres -f scripts/setup_database.sql

# Initialize with sample data
python scripts/init_data.py
```

### 5. Configure Environment

```bash
# Copy example environment file
cp .env.example .env

# Edit .env with your credentials
# Required: GOOGLE_API_KEY, TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, DATABASE_URL
```

### 6. Start Services

```bash
# Terminal 1: Flask Application
python -m src.main

# Terminal 2: Celery Worker
celery -A src.utils.tasks.celery_app worker --loglevel=info --pool=solo

# Terminal 3: Celery Beat (Scheduler)
celery -A src.utils.tasks.celery_app beat --loglevel=info

# Terminal 4: ngrok (for webhook)
ngrok http 5000
```

## ⚙️ Configuration

### Environment Variables

Create a `.env` file with the following variables:

```bash
# Google AI Configuration
GOOGLE_API_KEY=your_gemini_api_key
GOOGLE_PROJECT_ID=your_project_id

# Twilio WhatsApp Configuration
TWILIO_ACCOUNT_SID=your_twilio_sid
TWILIO_AUTH_TOKEN=your_twilio_token
TWILIO_WHATSAPP_NUMBER=whatsapp:+14155238886

# Database Configuration
DATABASE_URL=postgresql://user:password@localhost:5432/appointment_db
DATABASE_ECHO=False

# Redis Configuration
REDIS_URL=redis://localhost:6379/0

# Clinic Configuration (India)
CLINIC_NAME=My Health Clinic
CLINIC_TIMEZONE=Asia/Kolkata
CLINIC_WORKING_HOURS_START=09:00
CLINIC_WORKING_HOURS_END=18:00
CLINIC_WORKING_DAYS=Monday,Tuesday,Wednesday,Thursday,Friday,Saturday

# Appointment Configuration
APPOINTMENT_DURATION_MINUTES=30
BOOKING_ADVANCE_DAYS=30
BOOKING_MINIMUM_HOURS=2

# Notification Configuration
SEND_REMINDERS=True
REMINDER_HOURS_BEFORE=24
```

### Twilio Webhook Configuration

1. Get your ngrok URL (e.g., `https://abc123.ngrok.io`)
2. Go to [Twilio Console](https://console.twilio.com/)
3. Navigate to: Messaging → Try it out → WhatsApp sandbox
4. Set webhook URL: `https://your-ngrok-url.ngrok.io/webhook/whatsapp`
5. Method: POST
6. Save configuration

## 📱 Usage

### Booking an Appointment

**Patient**: "Hi, I want to book an appointment"

**Assistant**: 
```
I can help you book an appointment. We have 3 doctors available:
1. Dr. Sarah Johnson (General Practice)
2. Dr. Michael Chen (Cardiology)
3. Dr. Emily Rodriguez (Pediatrics)

Which doctor would you like to see?
```

**Patient**: "Dr. Sarah Johnson tomorrow at 2pm"

**Assistant**:
```
✅ Your appointment is confirmed!
Doctor: Dr. Sarah Johnson
Date: November 23, 2025
Time: 2:00 PM

We'll send you a reminder 24 hours before.
```

### Other Commands

- View appointments: "Show me my appointments"
- Cancel appointment: "Cancel my appointment"
- Reschedule: "Reschedule my appointment to next Monday"
- Check availability: "What slots are available tomorrow?"

## 📚 API Documentation

### Webhook Endpoints

#### POST /webhook/whatsapp
Receives incoming WhatsApp messages from Twilio

**Request** (from Twilio):
```
Body: Message text
From: whatsapp:+919876543210
MessageSid: Unique message ID
```

**Response**: TwiML XML

#### POST /webhook/whatsapp/status
Receives message delivery status updates

#### GET /health
Health check endpoint

**Response**:
```json
{
  "status": "healthy",
  "service": "whatsapp-appointment-assistant"
}
```

## 🧪 Testing

```bash
# Run unit tests
pytest tests/

# Run with coverage
pytest --cov=src tests/

# Run specific test file
pytest tests/test_appointment_service.py

# Test health endpoint
curl http://localhost:5000/health
```

## 🌐 Deployment

### Production Deployment Options

1. **Railway**: Deploy with one click
2. **Heroku**: Use Procfile for easy deployment
3. **AWS**: Deploy using EC2/ECS
4. **Docker**: Use docker-compose for containerization

### Production Checklist

- [ ] Update `.env` with production credentials
- [ ] Set `FLASK_ENV=production`
- [ ] Use production-grade WSGI server (Gunicorn)
- [ ] Setup SSL/HTTPS
- [ ] Configure production database
- [ ] Setup monitoring and logging
- [ ] Enable error tracking (Sentry)
- [ ] Configure backup strategy
- [ ] Implement rate limiting
- [ ] Add Twilio signature verification

### Docker Deployment

```bash
# Build image
docker build -t whatsapp-appointment-assistant .

# Run container
docker-compose up -d
```

## 📂 Project Structure

```
whatsapp-appointment-assistant/
├── config/                    # Configuration management
│   └── settings.py
├── scripts/                   # Setup and initialization
│   ├── init_data.py
│   └── setup_database.sql
├── src/
│   ├── agents/               # AI agent logic
│   │   └── appointment_agent.py
│   ├── database/             # Database models
│   │   ├── database.py
│   │   └── models.py
│   ├── utils/                # Business logic
│   │   ├── appointment_service.py
│   │   ├── patient_service.py
│   │   └── tasks.py
│   ├── whatsapp/             # WhatsApp integration
│   │   ├── client.py
│   │   └── webhook.py
│   └── main.py               # Application entry
├── tests/                    # Test suite
├── .env.example              # Environment template
├── .gitignore
├── requirements.txt
├── README.md
└── PROJECT_SUMMARY.md        # Detailed documentation
```

## 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 🐛 Known Issues

- Twilio sandbox limited to 1-2 test users
- No multi-language support yet
- Single timezone support only

## 🗺️ Roadmap

### Phase 1: Stability
- [ ] Add comprehensive test suite
- [ ] Implement security enhancements
- [ ] Add database indexes
- [ ] Setup monitoring

### Phase 2: Features
- [ ] Multi-language support (Hindi, Tamil)
- [ ] Email notifications
- [ ] Patient portal web app
- [ ] Doctor dashboard

### Phase 3: Scale
- [ ] Multi-clinic support
- [ ] Load balancing
- [ ] Mobile apps (iOS/Android)
- [ ] Advanced AI features

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 👥 Authors

- **Guri107** - *Initial work* - [GitHub](https://github.com/Guri107)

## 🙏 Acknowledgments

- Google Gemini AI for powerful NLP capabilities
- Twilio for WhatsApp messaging infrastructure
- PostgreSQL community for robust database
- Flask community for lightweight web framework

## 📞 Support

For support, email support@clinic.com or create an issue in the repository.

## 🔗 Links

- [Documentation](./PROJECT_SUMMARY.md)
- [API Reference](./docs/api.md)
- [Contributing Guidelines](./CONTRIBUTING.md)

---

**Built with ❤️ for local clinics**
