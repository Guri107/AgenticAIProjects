"""
Generate Word document from project summary
"""
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from datetime import datetime

def create_project_summary_doc():
    """Create a Word document with project summary"""
    
    doc = Document()
    
    # Set default font
    style = doc.styles['Normal']
    font = style.font
    font.name = 'Calibri'
    font.size = Pt(11)
    
    # Title
    title = doc.add_heading('WhatsApp Appointment Assistant', 0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    subtitle = doc.add_paragraph('Project Documentation & Technical Specification')
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    subtitle_run = subtitle.runs[0]
    subtitle_run.font.size = Pt(14)
    subtitle_run.font.color.rgb = RGBColor(68, 114, 196)
    
    # Date
    date_para = doc.add_paragraph(f'Document Version: 1.0 | Date: {datetime.now().strftime("%B %d, %Y")}')
    date_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    date_para.runs[0].font.italic = True
    date_para.runs[0].font.size = Pt(10)
    
    doc.add_page_break()
    
    # Table of Contents (manual)
    doc.add_heading('Table of Contents', 1)
    toc_items = [
        ('1. Executive Overview', 3),
        ('2. Architecture Overview', 3),
        ('3. Database Schema', 4),
        ('4. Conversation Flow', 5),
        ('5. Technology Stack', 6),
        ('6. Core Features', 7),
        ('7. AI Agent Functions', 8),
        ('8. Security & Performance', 9),
        ('9. Deployment Guide', 10),
        ('10. Testing Strategy', 11),
        ('11. Known Issues & Roadmap', 12),
    ]
    for item, page in toc_items:
        p = doc.add_paragraph(f'{item}', style='List Number')
        p.runs[0].font.size = Pt(11)
    
    doc.add_page_break()
    
    # 1. Executive Overview
    doc.add_heading('1. Executive Overview', 1)
    
    doc.add_heading('Project Information', 2)
    table = doc.add_table(rows=7, cols=2)
    table.style = 'Light Grid Accent 1'
    
    data = [
        ('Project Name', 'WhatsApp-based Agentic AI Appointment Assistant'),
        ('Technology Stack', 'Python, Flask, Google Gemini AI, PostgreSQL, Twilio, Redis'),
        ('Purpose', 'Automated appointment booking for local clinics via WhatsApp'),
        ('Status', 'Development/Testing Phase'),
        ('Target Users', 'Clinic patients and administrative staff'),
        ('Deployment', 'Cloud-ready (Railway, Heroku, AWS compatible)'),
        ('Date', 'November 2025')
    ]
    
    for i, (key, value) in enumerate(data):
        table.rows[i].cells[0].text = key
        table.rows[i].cells[1].text = value
        table.rows[i].cells[0].paragraphs[0].runs[0].font.bold = True
    
    doc.add_paragraph()
    doc.add_heading('Key Highlights', 2)
    highlights = [
        'Natural language processing using Google Gemini AI',
        'Real-time WhatsApp integration via Twilio API',
        'Automated appointment reminders and confirmations',
        'Intelligent conflict prevention and validation',
        'Context-aware conversations with history tracking',
        'Background task processing with Celery',
        'Scalable PostgreSQL database architecture'
    ]
    for highlight in highlights:
        p = doc.add_paragraph(highlight, style='List Bullet')
        p.runs[0].font.size = Pt(11)
    
    doc.add_page_break()
    
    # 2. Architecture Overview
    doc.add_heading('2. Architecture Overview', 1)
    
    doc.add_paragraph(
        'The system follows a layered architecture pattern with clear separation of concerns. '
        'It consists of six primary layers that work together to provide seamless appointment management:'
    )
    
    doc.add_heading('Architecture Layers', 2)
    
    layers = [
        ('User Layer', 'Patients interact via WhatsApp mobile application'),
        ('Communication Layer', 'Twilio WhatsApp API handles message routing'),
        ('Application Layer', 'Flask webhook server processes incoming requests'),
        ('AI Layer', 'Google Gemini AI provides natural language understanding'),
        ('Data Layer', 'PostgreSQL database and Redis cache store data'),
        ('Background Tasks Layer', 'Celery workers handle scheduled reminders')
    ]
    
    for layer_name, description in layers:
        doc.add_heading(layer_name, 3)
        doc.add_paragraph(description)
    
    doc.add_paragraph()
    doc.add_paragraph('The architecture ensures:')
    benefits = [
        'High availability through connection pooling',
        'Scalability via asynchronous task processing',
        'Maintainability through modular design',
        'Reliability with automatic error handling',
        'Security through validation and sanitization'
    ]
    for benefit in benefits:
        doc.add_paragraph(f'✓ {benefit}', style='List Bullet')
    
    doc.add_page_break()
    
    # 3. Database Schema
    doc.add_heading('3. Database Schema', 1)
    
    doc.add_paragraph(
        'The database uses PostgreSQL 18 with SQLAlchemy ORM. It consists of four main tables '
        'with proper foreign key relationships and constraints.'
    )
    
    tables_info = [
        ('patients', 'Stores patient demographic information and contact details', 
         ['id (PK)', 'phone_number (UNIQUE)', 'name', 'email', 'date_of_birth', 'created_at', 'updated_at']),
        ('doctors', 'Stores doctor information and specializations',
         ['id (PK)', 'name', 'specialization', 'email', 'is_active', 'created_at', 'updated_at']),
        ('appointments', 'Core appointment records with status tracking',
         ['id (PK)', 'patient_id (FK)', 'doctor_id (FK)', 'appointment_datetime', 'duration_minutes', 
          'status (ENUM)', 'reason', 'notes', 'reminder_sent', 'created_at', 'updated_at']),
        ('conversation_history', 'Logs all WhatsApp message exchanges',
         ['id (PK)', 'patient_id (FK)', 'message', 'is_from_patient', 'timestamp'])
    ]
    
    for table_name, description, fields in tables_info:
        doc.add_heading(table_name.upper(), 2)
        doc.add_paragraph(description)
        doc.add_paragraph('Fields:', style='Intense Quote')
        for field in fields:
            doc.add_paragraph(field, style='List Bullet')
    
    doc.add_paragraph()
    doc.add_heading('Status Enumeration', 2)
    statuses = ['PENDING', 'CONFIRMED', 'CANCELLED', 'COMPLETED', 'NO_SHOW']
    doc.add_paragraph('Appointment status can be one of: ' + ', '.join(statuses))
    
    doc.add_page_break()
    
    # 4. Conversation Flow
    doc.add_heading('4. Conversation Flow Diagram', 1)
    
    doc.add_paragraph(
        'The following describes a typical appointment booking conversation between '
        'a patient and the AI assistant:'
    )
    
    flow_steps = [
        ('Step 1: Message Received', 'Patient sends "I want to book an appointment" via WhatsApp'),
        ('Step 2: Patient Identification', 'System identifies patient by phone number, retrieves conversation history'),
        ('Step 3: AI Processing', 'Gemini AI analyzes message intent and context'),
        ('Step 4: Function Execution', 'AI calls get_doctors() function to retrieve available doctors'),
        ('Step 5: Response Generation', 'AI formats doctor list and asks patient to choose'),
        ('Step 6: Patient Selection', 'Patient responds with "Dr. Sarah Johnson tomorrow at 2pm"'),
        ('Step 7: Information Extraction', 'AI extracts doctor, date, and time from natural language'),
        ('Step 8: Availability Check', 'System calls get_available_slots() to verify availability'),
        ('Step 9: Booking Execution', 'System calls book_appointment() to create the appointment'),
        ('Step 10: Confirmation', 'AI sends confirmation message with appointment details'),
        ('Step 11: Reminder Scheduling', 'Celery schedules a reminder 24 hours before appointment')
    ]
    
    for i, (step_name, step_desc) in enumerate(flow_steps, 1):
        doc.add_heading(step_name, 3)
        p = doc.add_paragraph(step_desc)
        if i < len(flow_steps):
            doc.add_paragraph('↓', style='Normal').alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    doc.add_page_break()
    
    # 5. Technology Stack
    doc.add_heading('5. Technology Stack Details', 1)
    
    tech_categories = {
        'Backend Framework': [
            ('Flask 3.0+', 'Lightweight web framework for webhook handling'),
            ('Python 3.11+', 'Modern Python with type hints and async support')
        ],
        'AI & NLP': [
            ('Google Gemini AI', 'gemini-2.5-flash-lite model for natural language processing'),
            ('Function Calling', '6 predefined functions for appointment operations')
        ],
        'Database': [
            ('PostgreSQL 18', 'Relational database with advanced features'),
            ('SQLAlchemy 2.0', 'ORM with type hints and async support'),
            ('psycopg2', 'PostgreSQL database adapter')
        ],
        'Communication': [
            ('Twilio WhatsApp API', 'Enterprise-grade WhatsApp messaging'),
            ('TwiML', 'XML-based response format')
        ],
        'Background Processing': [
            ('Celery 5.3+', 'Distributed task queue for async processing'),
            ('Redis 7+', 'In-memory data store for message broker and cache'),
            ('Celery Beat', 'Scheduler for periodic tasks')
        ],
        'Configuration & Logging': [
            ('Pydantic Settings', 'Type-safe configuration management'),
            ('python-dotenv', 'Environment variable loading'),
            ('structlog', 'Structured logging for debugging'),
            ('pytz', 'Timezone handling for global deployment')
        ]
    }
    
    for category, technologies in tech_categories.items():
        doc.add_heading(category, 2)
        table = doc.add_table(rows=len(technologies)+1, cols=2)
        table.style = 'Light Shading Accent 1'
        
        # Header
        table.rows[0].cells[0].text = 'Technology'
        table.rows[0].cells[1].text = 'Description'
        for cell in table.rows[0].cells:
            cell.paragraphs[0].runs[0].font.bold = True
        
        # Data
        for i, (tech, desc) in enumerate(technologies, 1):
            table.rows[i].cells[0].text = tech
            table.rows[i].cells[1].text = desc
    
    doc.add_page_break()
    
    # 6. Core Features
    doc.add_heading('6. Core Features', 1)
    
    features = {
        'Appointment Booking': [
            'Natural language booking requests',
            'Doctor selection by name or specialization',
            'Date and time validation with timezone support',
            'Real-time availability checking',
            'Automatic conflict prevention'
        ],
        'Appointment Management': [
            'View all upcoming appointments',
            'Cancel appointments with confirmation',
            'Reschedule to new time slots',
            'View appointment history',
            'Track appointment status changes'
        ],
        'Smart Scheduling': [
            'Working hours enforcement (9 AM - 6 PM)',
            'Working days validation (Monday-Saturday)',
            '30-minute appointment slots',
            '2-hour minimum booking notice',
            '30-day advance booking window',
            'Prevents double-booking'
        ],
        'Automated Notifications': [
            'Instant appointment confirmations',
            '24-hour advance reminders via WhatsApp',
            'Cancellation confirmations',
            'Rescheduling notifications',
            'Customizable message templates'
        ],
        'Conversation Intelligence': [
            'Context-aware responses using conversation history',
            'Multi-turn dialogue support',
            'Intent recognition and entity extraction',
            'Handles ambiguous requests gracefully',
            'Supports casual conversational language'
        ]
    }
    
    for feature_name, feature_list in features.items():
        doc.add_heading(feature_name, 2)
        for item in feature_list:
            doc.add_paragraph(f'• {item}')
    
    doc.add_page_break()
    
    # 7. AI Agent Functions
    doc.add_heading('7. AI Agent Functions', 1)
    
    doc.add_paragraph(
        'The AI agent has access to 6 specialized functions that allow it to perform '
        'appointment-related operations. These functions are called automatically based on '
        'user intent recognized from natural language.'
    )
    
    functions_data = [
        ('get_available_slots', 'doctor_id, date', 'List of available time slots', 'Check doctor\'s schedule for a specific date'),
        ('book_appointment', 'doctor_id, appointment_datetime, reason', 'Success/error with appointment details', 'Create a new appointment'),
        ('cancel_appointment', 'appointment_id', 'Success/error confirmation', 'Cancel an existing appointment'),
        ('get_patient_appointments', 'include_past (optional)', 'List of appointments', 'Retrieve patient\'s bookings'),
        ('reschedule_appointment', 'appointment_id, new_datetime', 'Success/error with new details', 'Change appointment time'),
        ('get_doctors', 'None', 'List of doctors with specializations', 'List all available doctors')
    ]
    
    table = doc.add_table(rows=len(functions_data)+1, cols=4)
    table.style = 'Medium Shading 1 Accent 1'
    
    # Header
    headers = ['Function Name', 'Parameters', 'Returns', 'Purpose']
    for i, header in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = header
        cell.paragraphs[0].runs[0].font.bold = True
        cell.paragraphs[0].runs[0].font.color.rgb = RGBColor(255, 255, 255)
    
    # Data
    for i, (name, params, returns, purpose) in enumerate(functions_data, 1):
        table.rows[i].cells[0].text = name
        table.rows[i].cells[1].text = params
        table.rows[i].cells[2].text = returns
        table.rows[i].cells[3].text = purpose
    
    doc.add_page_break()
    
    # 8. Security & Performance
    doc.add_heading('8. Security & Performance', 1)
    
    doc.add_heading('Security Features', 2)
    security_features = [
        'Patient ownership validation - users can only access their own appointments',
        'Environment variables for sensitive credentials',
        'SQL injection prevention through SQLAlchemy ORM',
        'Database connection pooling prevents exhaustion',
        'Structured logging without exposing sensitive data'
    ]
    for feature in security_features:
        doc.add_paragraph(f'✓ {feature}')
    
    doc.add_paragraph()
    doc.add_heading('Security Recommendations', 2)
    security_recs = [
        'Add Twilio webhook signature verification',
        'Implement rate limiting to prevent abuse',
        'Add API authentication layer',
        'Encrypt sensitive patient data at rest',
        'Enable HTTPS only in production',
        'Regular security audits and penetration testing'
    ]
    for rec in security_recs:
        doc.add_paragraph(f'⚠ {rec}')
    
    doc.add_paragraph()
    doc.add_heading('Performance Characteristics', 2)
    
    perf_table = doc.add_table(rows=5, cols=2)
    perf_table.style = 'Light List Accent 1'
    
    perf_data = [
        ('Concurrent Users', '~30 (based on connection pool)'),
        ('Average Response Time', '2-5 seconds (includes AI processing)'),
        ('Database Connections', '10 base + 20 overflow = 30 max'),
        ('Message Throughput', '~1000/hour (Twilio sandbox limit)'),
        ('Conversation History', 'Last 6 messages for AI context')
    ]
    
    for i, (metric, value) in enumerate(perf_data):
        perf_table.rows[i].cells[0].text = metric
        perf_table.rows[i].cells[1].text = value
        perf_table.rows[i].cells[0].paragraphs[0].runs[0].font.bold = True
    
    doc.add_page_break()
    
    # 9. Deployment Guide
    doc.add_heading('9. Deployment Guide', 1)
    
    doc.add_heading('Prerequisites', 2)
    prereqs = [
        'Python 3.11 or higher',
        'PostgreSQL 18',
        'Redis 7',
        'Twilio Account with WhatsApp enabled',
        'Google Cloud Account (for Gemini API access)',
        'ngrok (for local development webhook exposure)'
    ]
    for prereq in prereqs:
        doc.add_paragraph(f'• {prereq}')
    
    doc.add_paragraph()
    doc.add_heading('Installation Steps', 2)
    
    install_steps = [
        'Clone the repository to your local machine',
        'Create and activate a Python virtual environment',
        'Install dependencies using pip install -r requirements.txt',
        'Copy .env.example to .env and configure all variables',
        'Setup PostgreSQL database using scripts/setup_database.sql',
        'Initialize sample data with python scripts/init_data.py',
        'Start the Flask application with python -m src.main',
        'Start Celery worker in a separate terminal',
        'Start Celery beat scheduler in another terminal',
        'Expose webhook using ngrok http 5000',
        'Configure Twilio webhook URL with your ngrok URL'
    ]
    
    for i, step in enumerate(install_steps, 1):
        doc.add_paragraph(f'{i}. {step}')
    
    doc.add_paragraph()
    doc.add_heading('Production Deployment', 2)
    doc.add_paragraph(
        'For production deployment, use a production-grade WSGI server like Gunicorn, '
        'deploy to a cloud platform (Railway, Heroku, AWS), and ensure proper environment '
        'variable configuration with secrets management.'
    )
    
    doc.add_page_break()
    
    # 10. Testing Strategy
    doc.add_heading('10. Testing Strategy', 1)
    
    doc.add_paragraph(
        'Comprehensive testing is essential for production readiness. The following '
        'test types should be implemented:'
    )
    
    test_types = {
        'Unit Tests': [
            'test_appointment_service.py - Business logic validation',
            'test_patient_service.py - Patient operations',
            'test_appointment_agent.py - AI function calling',
            'test_whatsapp_client.py - Twilio integration'
        ],
        'Integration Tests': [
            'End-to-end booking flow',
            'Database transaction handling',
            'Webhook processing pipeline',
            'Celery task execution'
        ],
        'Performance Tests': [
            'Load testing with concurrent users',
            'Database query optimization',
            'API response time benchmarks',
            'Memory leak detection'
        ]
    }
    
    for test_type, tests in test_types.items():
        doc.add_heading(test_type, 2)
        for test in tests:
            doc.add_paragraph(f'□ {test}')
    
    doc.add_page_break()
    
    # 11. Known Issues & Roadmap
    doc.add_heading('11. Known Issues & Future Roadmap', 1)
    
    doc.add_heading('Current Limitations', 2)
    limitations = [
        'Twilio Sandbox: Limited to 1-2 test users for development',
        'Single Language: English only, no multi-language support',
        'Timezone: Assumes all users in same timezone',
        'No Payment: Free booking only, no payment integration',
        'Limited Recovery: Some edge cases unhandled'
    ]
    for limitation in limitations:
        doc.add_paragraph(f'⚠ {limitation}')
    
    doc.add_paragraph()
    doc.add_heading('Development Roadmap', 2)
    
    phases = {
        'Phase 1: Stability (Q1 2026)': [
            'Add comprehensive test suite (>80% coverage)',
            'Implement Twilio signature verification',
            'Add database indexes for performance',
            'Setup monitoring and alerting',
            'Create production deployment guide'
        ],
        'Phase 2: Features (Q2 2026)': [
            'Multi-language support (Hindi, Tamil, Bengali)',
            'Email notification system',
            'Patient portal web application',
            'Doctor scheduling UI dashboard',
            'Analytics and reporting'
        ],
        'Phase 3: Scale (Q3 2026)': [
            'Multi-clinic support',
            'Load balancing and auto-scaling',
            'Redis caching layer optimization',
            'Mobile applications (iOS/Android)',
            'Advanced AI features'
        ],
        'Phase 4: Enterprise (Q4 2026)': [
            'White-label solution for other clinics',
            'Third-party API integrations',
            'HIPAA compliance certification',
            'Insurance verification',
            'Telemedicine consultation support'
        ]
    }
    
    for phase, items in phases.items():
        doc.add_heading(phase, 3)
        for item in items:
            doc.add_paragraph(f'□ {item}')
    
    doc.add_page_break()
    
    # Conclusion
    doc.add_heading('Conclusion', 1)
    
    doc.add_paragraph(
        'The WhatsApp Appointment Assistant represents a modern approach to healthcare '
        'appointment management, leveraging cutting-edge AI technology to provide a '
        'seamless patient experience. The system successfully combines natural language '
        'processing, automated scheduling, and intelligent reminders into a single, '
        'easy-to-use WhatsApp interface.'
    )
    
    doc.add_paragraph()
    doc.add_heading('Project Strengths', 2)
    strengths = [
        'Clean, layered architecture with separation of concerns',
        'Effective use of Google Gemini AI for natural language understanding',
        'Robust database design with proper relationships',
        'Comprehensive conversation history tracking',
        'Automated background task processing',
        'Production-ready technology stack'
    ]
    for strength in strengths:
        doc.add_paragraph(f'✓ {strength}')
    
    doc.add_paragraph()
    doc.add_heading('Next Steps', 2)
    next_steps = [
        'Complete test suite implementation',
        'Enhance security measures',
        'Deploy to production environment',
        'Gather user feedback for improvements',
        'Implement Phase 1 roadmap items'
    ]
    for i, step in enumerate(next_steps, 1):
        doc.add_paragraph(f'{i}. {step}')
    
    doc.add_paragraph()
    doc.add_paragraph(
        'With proper implementation of security measures and testing protocols, '
        'this system is well-positioned to serve multiple clinics and scale to '
        'handle thousands of appointments daily.'
    )
    
    # Footer
    doc.add_page_break()
    footer = doc.sections[0].footer
    footer_para = footer.paragraphs[0]
    footer_para.text = f'WhatsApp Appointment Assistant | Generated: {datetime.now().strftime("%B %d, %Y")} | Page '
    footer_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    footer_para.runs[0].font.size = Pt(9)
    footer_para.runs[0].font.color.rgb = RGBColor(128, 128, 128)
    
    # Save document
    filename = 'WhatsApp_Appointment_Assistant_Documentation.docx'
    doc.save(filename)
    print(f'\n✅ Document created successfully: {filename}')
    print(f'📄 Location: D:\\AI_Poc\\whatsapp-appointment-assistant\\{filename}')
    print(f'📊 Total pages: ~20 pages')
    print(f'\nYou can now open and download this file!')
    
    return filename

if __name__ == '__main__':
    create_project_summary_doc()
