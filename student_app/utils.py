# student_app/utils.py
from django.core.mail import EmailMultiAlternatives
from django.conf import settings
from django.template.loader import render_to_string
from .models import Student
import logging

logger = logging.getLogger(__name__)

def send_student_welcome_email(student):
    """Send beautiful welcome email to new student"""
    subject = f'🎓 Welcome to University, {student.first_name}!'
    
    # Text version
    text_content = f"""
    Welcome to University Management System!
    
    Dear {student.first_name} {student.last_name},
    
    Welcome to our university! We're excited to have you as part of our academic community.
    
    📋 YOUR STUDENT INFORMATION:
    • Student ID: {student.student_id}
    • Department: {student.get_department_display()}
    • Year: {student.get_year_display()}
    • Enrollment Date: {student.enrollment_date}
    
    You can access your student portal using your student ID.
    
    Best regards,
    The University Management System Team
    """
    
    # HTML version
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="utf-8">
        <style>
            body {{
                font-family: 'Arial', sans-serif;
                line-height: 1.6;
                color: #333;
                max-width: 600px;
                margin: 0 auto;
                padding: 20px;
            }}
            .header {{
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                padding: 30px;
                text-align: center;
                border-radius: 10px 10px 0 0;
            }}
            .content {{
                padding: 30px;
                background: #f8f9fa;
                border: 1px solid #e9ecef;
            }}
            .student-card {{
                background: white;
                padding: 20px;
                border-radius: 8px;
                margin: 20px 0;
                border-left: 5px solid #667eea;
                box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            }}
            .info-item {{
                margin: 10px 0;
                padding: 8px;
                background: #f8f9fa;
                border-radius: 4px;
            }}
            .footer {{
                text-align: center;
                padding: 20px;
                font-size: 12px;
                color: #6c757d;
                border-top: 1px solid #dee2e6;
            }}
            .welcome-text {{
                font-size: 18px;
                color: #495057;
                margin-bottom: 20px;
            }}
        </style>
    </head>
    <body>
        <div class="header">
            <h1>🎓 Welcome to University!</h1>
            <p>We're excited to have you onboard</p>
        </div>
        
        <div class="content">
            <p class="welcome-text">Dear <strong>{student.first_name} {student.last_name}</strong>,</p>
            
            <p>Welcome to our university family! We're thrilled to have you as part of our academic community and look forward to supporting your educational journey.</p>
            
            <div class="student-card">
                <h3 style="color: #667eea; margin-top: 0;">📋 Your Student Information</h3>
                <div class="info-item">
                    <strong>Student ID:</strong> {student.student_id}
                </div>
                <div class="info-item">
                    <strong>Department:</strong> {student.get_department_display()}
                </div>
                <div class="info-item">
                    <strong>Academic Year:</strong> {student.get_year_display()}
                </div>
                <div class="info-item">
                    <strong>Enrollment Date:</strong> {student.enrollment_date}
                </div>
            </div>
            
            <p>You can access the student portal and view your courses, grades, and schedule using your student ID.</p>
            
            <p>If you have any questions, don't hesitate to reach out to our student support team.</p>
            
            <p>Best regards,<br>
            <strong>The University Management System Team</strong></p>
        </div>
        
        <div class="footer">
            <p>This is an automated message. Please do not reply to this email.</p>
            <p>University Management System © 2025</p>
        </div>
    </body>
    </html>
    """
    
    try:
        email = EmailMultiAlternatives(
            subject=subject,
            body=text_content,
            from_email=settings.DEFAULT_FROM_EMAIL,
            to=[student.email],
        )
        email.attach_alternative(html_content, "text/html")
        
        result = email.send()
        logger.info(f"✅ Welcome email sent to {student.email}")
        return True
        
    except Exception as e:
        logger.error(f"❌ Failed to send welcome email to {student.email}: {str(e)}")
        return False

def send_bulk_email_to_students(students, subject, message):
    """Send bulk email to multiple students with HTML formatting"""
    recipient_list = [student.email for student in students]
    
    if not recipient_list:
        logger.error("❌ No recipients specified for bulk email")
        return False
    
    # Ensure subject has emoji if not present
    if not any(char in subject for char in ['🎓', '📧', '📚', '👨‍🎓', '👩‍🎓']):
        subject = f"📧 {subject}"
    
    # HTML version with better formatting
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="utf-8">
        <style>
            body {{
                font-family: 'Arial', sans-serif;
                line-height: 1.6;
                color: #333;
                max-width: 600px;
                margin: 0 auto;
                padding: 20px;
            }}
            .header {{
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                padding: 20px;
                text-align: center;
                border-radius: 10px 10px 0 0;
            }}
            .content {{
                padding: 25px;
                background: #f8f9fa;
                border: 1px solid #e9ecef;
                white-space: pre-line;
            }}
            .footer {{
                text-align: center;
                padding: 15px;
                font-size: 12px;
                color: #6c757d;
                border-top: 1px solid #dee2e6;
            }}
        </style>
    </head>
    <body>
        <div class="header">
            <h2>🎓 University Management System</h2>
        </div>
        <div class="content">
            {message.replace(chr(10), '<br>')}
        </div>
        <div class="footer">
            <p>This is an automated message from University Management System.</p>
            <p>Please do not reply to this email.</p>
        </div>
    </body>
    </html>
    """
    
    try:
        email = EmailMultiAlternatives(
            subject=subject,
            body=message,  # Plain text version
            from_email=settings.DEFAULT_FROM_EMAIL,
            to=recipient_list,
        )
        email.attach_alternative(html_content, "text/html")
        
        result = email.send()
        logger.info(f"✅ Bulk email sent to {len(recipient_list)} recipients")
        return True
        
    except Exception as e:
        logger.error(f"❌ Failed to send bulk email: {str(e)}")
        return False

def check_email_configuration():
    """Check if email configuration is working"""
    from django.core.mail import get_connection
    
    try:
        connection = get_connection()
        connection.open()
        connection.close()
        return True, "✅ Email configuration is correct"
    except Exception as e:
        return False, f"❌ Email configuration error: {str(e)}"