import os
import sys
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import streamlit as st
from datetime import datetime, timedelta
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from src.config import Config

class EmailHandler:
    def __init__(self):
        # Load email configuration from centralized config
        email_config = Config.get_email_config()
        
        self.smtp_config = {
            'host': email_config['smtp_server'],
            'port': email_config['smtp_port'],
            'username': email_config['sender'],
            'password': email_config['password'],
            'sender_email': email_config['sender']
        }

    def send_email(self, recipient_email, subject, body):
        message = MIMEMultipart()
        message['From'] = self.smtp_config['sender_email']
        message['To'] = recipient_email
        message['Subject'] = subject
        message.attach(MIMEText(body, 'plain'))

        try:
            with smtplib.SMTP(self.smtp_config['host'], self.smtp_config['port']) as server:
                server.starttls()  # Upgrade connection to secure
                server.login(self.smtp_config['username'], self.smtp_config['password'])
                server.send_message(message)
            print(f"Email sent successfully to {recipient_email}")
            return True
        except Exception as e:
            print(f"Failed to send email: {str(e)}")
            return False

    def send_appointment_confirmation(self, patient_email: str, appointment_details: dict):
        """Sends appointment confirmation email."""
        subject = "Appointment Confirmation - Healthcare Virtual Assistant"
        body = f"""
        Dear {appointment_details.get('patient_name')},

        Your appointment has been confirmed:
        
        Date: {appointment_details.get('date')}
        Time: {appointment_details.get('time')}
        Type: {appointment_details.get('type')}
        
        Additional Details:
        {appointment_details.get('details', '')}
        
        Please arrive 10 minutes before your scheduled time.
        If you need to reschedule, please contact us at least 24 hours in advance.
        
        Location: [Your Clinic Address]
        Contact: [Clinic Phone Number]
        
        Best regards,
        Healthcare Virtual Assistant Team
        """
        return self.send_email(patient_email, subject, body)

    def send_medication_reminder(self, patient_email: str, medication_details: dict):
        """Sends medication reminder email."""
        subject = "Medication Reminder - Healthcare Virtual Assistant"
        body = f"""
        Dear {medication_details.get('patient_name')},

        This is a reminder to take your medication:
        
        Medication: {medication_details.get('medication_name')}
        Dosage: {medication_details.get('dosage')}
        Time: {medication_details.get('time')}
        
        Important Notes:
        - Take medication as prescribed
        - Take with/without food as directed
        - Don't skip doses
        
        If you experience any side effects, please contact your healthcare provider.
        
        Best regards,
        Healthcare Virtual Assistant Team
        """
        return self.send_email(patient_email, subject, body)

    def send_followup_reminder(self, patient_email: str, followup_details: dict):
        """Sends follow-up appointment reminder."""
        subject = "Follow-up Appointment Reminder"
        body = f"""
        Dear {followup_details.get('patient_name')},

        This is a reminder for your upcoming follow-up appointment:
        
        Date: {followup_details.get('date')}
        Time: {followup_details.get('time')}
        Provider: {followup_details.get('provider')}
        
        Please bring:
        - Any new symptoms or concerns to discuss
        - Current medications list
        - Recent test results (if any)
        
        Location: [Your Clinic Address]
        Contact: [Clinic Phone Number]
        
        Best regards,
        Healthcare Virtual Assistant Team
        """
        return self.send_email(patient_email, subject, body)

def main():
    st.title("📧 Healthcare Email Management")
    
    email_handler = EmailHandler()
    
    tab1, tab2, tab3 = st.tabs(["Appointment Emails", "Medication Reminders", "Follow-up Reminders"])
    
    with tab1:
        st.header("Send Appointment Confirmations")
        patient_name = st.text_input("Patient Name", key="appointment_name")
        patient_email = st.text_input("Patient Email", key="appointment_email")
        appointment_date = st.date_input("Appointment Date", key="appointment_date")
        appointment_time = st.time_input("Appointment Time", key="appointment_time")
        appointment_type = st.selectbox(
            "Appointment Type", 
            ["General Consultation", "Follow-up", "Specialist Consultation"],
            key="appointment_type"
        )
        
        if st.button("Send Appointment Confirmation", key="send_appointment"):
            if patient_email and patient_name:
                details = {
                    "patient_name": patient_name,
                    "date": appointment_date.strftime("%B %d, %Y"),
                    "time": appointment_time.strftime("%I:%M %p"),
                    "type": appointment_type
                }
                if email_handler.send_appointment_confirmation(patient_email, details):
                    st.success("✅ Confirmation email sent successfully!")
                else:
                    st.error("Failed to send confirmation email")
            else:
                st.warning("Please fill in patient name and email")
    
    with tab2:
        st.header("Schedule Medication Reminders")
        patient_name = st.text_input("Patient Name", key="medication_name")
        patient_email = st.text_input("Patient Email", key="medication_email")
        medication_name = st.text_input("Medication Name", key="medicine_name")
        dosage = st.text_input("Dosage", key="medicine_dosage")
        medication_time = st.time_input("Medication Time", key="medicine_time")
        
        if st.button("Send Medication Reminder", key="send_medication"):
            if patient_email and patient_name and medication_name and dosage:
                details = {
                    "patient_name": patient_name,
                    "medication_name": medication_name,
                    "dosage": dosage,
                    "time": medication_time.strftime("%I:%M %p")
                }
                if email_handler.send_medication_reminder(patient_email, details):
                    st.success("✅ Medication reminder email sent successfully!")
                else:
                    st.error("Failed to send medication reminder email")
            else:
                st.warning("Please fill in all fields")
    
    with tab3:
        st.header("Schedule Follow-up Reminders")
        patient_name = st.text_input("Patient Name", key="followup_name")
        patient_email = st.text_input("Patient Email", key="followup_email")
        followup_date = st.date_input("Follow-up Date", key="followup_date")
        followup_time = st.time_input("Follow-up Time", key="followup_time")
        provider = st.text_input("Provider Name", key="provider_name")
        
        if st.button("Send Follow-up Reminder", key="send_followup"):
            if patient_email and patient_name and followup_date and followup_time and provider:
                details = {
                    "patient_name": patient_name,
                    "date": followup_date.strftime("%B %d, %Y"),
                    "time": followup_time.strftime("%I:%M %p"),
                    "provider": provider
                }
                if email_handler.send_followup_reminder(patient_email, details):
                    st.success("✅ Follow-up reminder email sent successfully!")
                else:
                    st.error("Failed to send follow-up reminder email")
            else:
                st.warning("Please fill in all fields")

if __name__ == "__main__":
    main()