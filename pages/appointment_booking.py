import streamlit as st
import datetime
import os.path
import sys
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
import pytz
import json
from datetime import timedelta
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from src.validators import InputValidator, validate_appointment_form
from src.data_store import get_data_store
from src.logger import HealthcareLogger, log_user_action, log_error_with_context
from src.config import Config
from pages.send_email import EmailHandler

# Set up logger
logger = HealthcareLogger.get_logger("appointment_booking")

SCOPES = ['https://www.googleapis.com/auth/calendar']
ist_timezone = pytz.timezone('Asia/Kolkata')
CREDENTIALS_PATH = Config.CREDENTIALS_PATH
TOKEN_PATH = Config.TOKEN_PATH
data_store = get_data_store()

DAYS_OF_WEEK = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]

class CalendarManager:
    def __init__(self):
        self.service = self._get_calendar_service()

    def _get_calendar_service(self):
        if not os.path.exists(CREDENTIALS_PATH):
            st.error("⚠️ credentials.json not found!")
            self._show_setup_instructions()
            return None

        creds = None
        if os.path.exists(TOKEN_PATH):
            try:
                creds = Credentials.from_authorized_user_file(TOKEN_PATH, SCOPES)
            except Exception as e:
                st.warning(f"Previous authentication expired: {str(e)}")
                if os.path.exists(TOKEN_PATH):
                    os.remove(TOKEN_PATH)

        try:
            if not creds or not creds.valid:
                if creds and creds.expired and creds.refresh_token:
                    creds.refresh(Request())
                else:
                    flow = InstalledAppFlow.from_client_secrets_file(CREDENTIALS_PATH, SCOPES)
                    creds = flow.run_local_server(port=0)
                with open(TOKEN_PATH, 'w') as token:
                    token.write(creds.to_json())
            return build('calendar', 'v3', credentials=creds)
        except Exception as e:
            st.error(f"⚠️ Authentication Error: {str(e)}")
            return None

    def _show_setup_instructions(self):
        st.warning("""
        ## Google Calendar API Setup Required
        1. Go to [Google Cloud Console](https://console.cloud.google.com/)
        2. Create/select a project → Enable Google Calendar API
        3. Credentials → OAuth 2.0 Client ID → Download as `credentials.json`
        4. Place `credentials.json` in the project root directory
        """)

    def create_calendar_event(self, doctor, patient_name, patient_email, date_str, start_time, end_time, details=""):
        """Create a Google Calendar event for a booked appointment."""
        if not self.service:
            return None
        target_date = datetime.datetime.strptime(date_str, "%Y-%m-%d").date()
        start_h, start_m = map(int, start_time.split(":"))
        end_h, end_m = map(int, end_time.split(":"))
        start_dt = ist_timezone.localize(datetime.datetime.combine(target_date, datetime.time(start_h, start_m)))
        end_dt = ist_timezone.localize(datetime.datetime.combine(target_date, datetime.time(end_h, end_m)))

        attendees = [{'email': patient_email}]
        doctor_email = doctor.get('email')
        if doctor_email:
            attendees.append({'email': doctor_email})

        event = {
            'summary': f"Appointment: {patient_name} with {doctor['name']}",
            'description': (
                f"Patient: {patient_name}\n"
                f"Doctor: {doctor['name']} ({doctor.get('specialization', '')})\n\n"
                f"{details}\n\n"
                f"Booked at: {datetime.datetime.now(ist_timezone).strftime('%Y-%m-%d %H:%M:%S %Z')}"
            ),
            'start': {'dateTime': start_dt.isoformat(), 'timeZone': 'Asia/Kolkata'},
            'end': {'dateTime': end_dt.isoformat(), 'timeZone': 'Asia/Kolkata'},
            'attendees': attendees,
            'transparency': 'opaque',
            'reminders': {
                'useDefault': False,
                'overrides': [{'method': 'popup', 'minutes': 30}],
            },
        }

        try:
            created = self.service.events().insert(
                calendarId='primary', body=event, sendUpdates='none'
            ).execute()
            return created
        except HttpError as error:
            st.error(f"Error creating calendar event: {error}")
            return None

def show_admin_interface(calendar_manager):
    st.title("📅 Admin — Doctor & Schedule Management")

    admin_tab1, admin_tab2, admin_tab3, admin_tab4 = st.tabs([
        "👨‍⚕️ Manage Doctors", "🕒 Set Schedules", "📅 Schedule Overrides", "📋 View Bookings"
    ])

    # ── Tab 1: Manage Doctors ───────────────────────────────────────
    with admin_tab1:
        st.subheader("Add New Doctor")
        with st.form("add_doctor_form", clear_on_submit=True):
            ad_col1, ad_col2 = st.columns(2)
            with ad_col1:
                new_name = st.text_input("Doctor Name *", placeholder="e.g., Dr. John Smith")
                new_email = st.text_input("Email", placeholder="doctor@hospital.com")
            with ad_col2:
                new_spec = st.text_input("Specialization *", placeholder="e.g., Cardiologist")
                new_slot_dur = st.number_input("Slot Duration (minutes)", min_value=10, max_value=120, value=30, step=5)
            add_submitted = st.form_submit_button("➕ Add Doctor", type="primary", use_container_width=True)

        if add_submitted:
            if not new_name or not new_spec:
                st.error("Name and Specialization are required.")
            else:
                success = data_store.add_doctor({
                    "name": InputValidator.sanitize_text_input(new_name, 100),
                    "specialization": InputValidator.sanitize_text_input(new_spec, 100),
                    "email": new_email.strip(),
                    "slot_duration_minutes": new_slot_dur,
                })
                if success:
                    st.success(f"✅ {new_name} added successfully!")
                    st.rerun()

        st.markdown("---")
        st.subheader("Current Doctors")
        doctors = data_store.get_all_doctors()
        if not doctors:
            st.info("No doctors registered yet.")
        else:
            for doc in doctors:
                status_icon = "🟢" if doc.get("active", True) else "🔴"
                with st.expander(f"{status_icon} {doc['name']} — {doc.get('specialization', '')}  ({doc['id']})"):
                    dc1, dc2, dc3 = st.columns([2, 2, 1])
                    with dc1:
                        st.text(f"Email: {doc.get('email', 'N/A')}")
                        st.text(f"Slot Duration: {doc.get('slot_duration_minutes', 30)} min")
                    with dc2:
                        sched = doc.get("default_schedule", {})
                        working_days = [d.capitalize() for d in DAYS_OF_WEEK if sched.get(d)]
                        st.text(f"Working Days: {', '.join(working_days) if working_days else 'None'}")
                        if working_days:
                            first_day = next((d for d in DAYS_OF_WEEK if sched.get(d)), None)
                            if first_day:
                                st.text(f"Default Hours: {sched[first_day]['start']} - {sched[first_day]['end']}")
                    with dc3:
                        if doc.get("active", True):
                            if st.button("⏸️ Deactivate", key=f"deact_{doc['id']}"):
                                data_store.update_doctor(doc['id'], {"active": False})
                                st.rerun()
                        else:
                            if st.button("▶️ Activate", key=f"act_{doc['id']}"):
                                data_store.update_doctor(doc['id'], {"active": True})
                                st.rerun()
                        if st.button("🗑️ Remove", key=f"del_{doc['id']}"):
                            data_store.delete_doctor(doc['id'])
                            st.success(f"Removed {doc['name']}")
                            st.rerun()

    # ── Tab 2: Set Default Schedules ────────────────────────────────
    with admin_tab2:
        st.subheader("Set Default Weekly Schedule")
        doctors = data_store.get_all_doctors()
        if not doctors:
            st.info("Add doctors first.")
        else:
            doc_options = {f"{d['name']} ({d['id']})": d['id'] for d in doctors}
            chosen_label = st.selectbox("Select Doctor", list(doc_options.keys()), key="sched_doc")
            chosen_id = doc_options[chosen_label]
            doctor = data_store.get_doctor(chosen_id)
            current_sched = doctor.get("default_schedule", {})

            st.markdown("Set working hours for each day. Leave unchecked for days off.")
            new_schedule = {}
            for day in DAYS_OF_WEEK:
                d_col1, d_col2, d_col3 = st.columns([1, 2, 2])
                with d_col1:
                    is_working = st.checkbox(
                        day.capitalize(), value=current_sched.get(day) is not None, key=f"wd_{day}"
                    )
                if is_working:
                    existing = current_sched.get(day) or {"start": "09:00", "end": "17:00"}
                    with d_col2:
                        s_h, s_m = map(int, existing["start"].split(":"))
                        start = st.time_input(f"Start", datetime.time(s_h, s_m), key=f"st_{day}")
                    with d_col3:
                        e_h, e_m = map(int, existing["end"].split(":"))
                        end = st.time_input(f"End", datetime.time(e_h, e_m), key=f"et_{day}")
                    new_schedule[day] = {"start": start.strftime("%H:%M"), "end": end.strftime("%H:%M")}
                else:
                    new_schedule[day] = None

            sc1, sc2 = st.columns(2)
            with sc1:
                new_dur = st.number_input(
                    "Slot Duration (minutes)", min_value=10, max_value=120,
                    value=doctor.get("slot_duration_minutes", 30), step=5, key="edit_dur"
                )
            if st.button("💾 Save Schedule", type="primary", use_container_width=True):
                data_store.update_doctor(chosen_id, {
                    "default_schedule": new_schedule,
                    "slot_duration_minutes": new_dur
                })
                st.success(f"✅ Schedule updated for {doctor['name']}")
                st.rerun()

    # ── Tab 3: Schedule Overrides (extra hours, day off, modified hours) ──
    with admin_tab3:
        st.subheader("Schedule Overrides")
        st.caption("Add extra hours, block a day, or modify hours for a specific date.")
        doctors = data_store.get_all_doctors()
        if not doctors:
            st.info("Add doctors first.")
        else:
            doc_options_ov = {f"{d['name']} ({d['id']})": d['id'] for d in doctors}
            ov_label = st.selectbox("Select Doctor", list(doc_options_ov.keys()), key="ov_doc")
            ov_doctor_id = doc_options_ov[ov_label]

            with st.form("override_form", clear_on_submit=True):
                ov_c1, ov_c2 = st.columns(2)
                with ov_c1:
                    ov_date = st.date_input("Date", datetime.datetime.now(ist_timezone).date() + timedelta(days=1))
                    ov_type = st.selectbox("Override Type", ["extra_hours", "unavailable", "modified"])
                with ov_c2:
                    ov_start = st.time_input("Start Time", datetime.time(9, 0), key="ov_start")
                    ov_end = st.time_input("End Time", datetime.time(17, 0), key="ov_end")
                st.caption("For 'unavailable', start/end times are ignored — the doctor will have no slots that day.")
                ov_submit = st.form_submit_button("➕ Add Override", type="primary", use_container_width=True)

            if ov_submit:
                override_data = {
                    "doctor_id": ov_doctor_id,
                    "date": ov_date.strftime("%Y-%m-%d"),
                    "type": ov_type,
                    "start": ov_start.strftime("%H:%M"),
                    "end": ov_end.strftime("%H:%M"),
                }
                data_store.add_schedule_override(override_data)
                st.success("✅ Override added!")
                st.rerun()

            # Show existing overrides
            st.markdown("---")
            st.subheader("Existing Overrides")
            overrides = data_store.get_schedule_overrides(ov_doctor_id)
            if not overrides:
                st.info("No overrides for this doctor.")
            else:
                for ov in overrides:
                    ov_icon = {"extra_hours": "➕", "unavailable": "🚫", "modified": "✏️"}.get(ov["type"], "📌")
                    ov_desc = f"{ov_icon} **{ov['date']}** — {ov['type'].replace('_', ' ').title()}"
                    if ov["type"] != "unavailable":
                        ov_desc += f"  ({ov.get('start', '')} - {ov.get('end', '')})"
                    oc1, oc2 = st.columns([4, 1])
                    with oc1:
                        st.markdown(ov_desc)
                    with oc2:
                        if st.button("🗑️", key=f"rmov_{ov['doctor_id']}_{ov['date']}_{ov['type']}"):
                            data_store.remove_schedule_override(ov["doctor_id"], ov["date"], ov["type"])
                            st.rerun()

    # ── Tab 4: View Bookings ────────────────────────────────────────
    with admin_tab4:
        st.subheader("Appointment Bookings")
        bk_date = st.date_input("Filter by date", datetime.datetime.now(ist_timezone).date(), key="bk_date")
        bookings = data_store.get_appointments(date=bk_date.strftime("%Y-%m-%d"))
        if not bookings:
            st.info("No bookings for this date.")
        else:
            for bk in bookings:
                with st.container():
                    bc1, bc2, bc3 = st.columns([2, 2, 1])
                    with bc1:
                        st.markdown(f"**{bk.get('name', 'N/A')}** — {bk.get('email', '')}")
                        st.caption(f"Phone: {bk.get('phone', 'N/A')}")
                    with bc2:
                        doc_info = data_store.get_doctor(bk.get('doctor_id', ''))
                        doc_name = doc_info['name'] if doc_info else bk.get('doctor', 'N/A')
                        st.markdown(f"🩺 {doc_name}")
                        st.caption(f"🕒 {bk.get('time', '')} | {bk.get('reason', '')}")
                    with bc3:
                        st.markdown(f"**{bk.get('status', 'confirmed').upper()}**")
                    st.markdown("---")


def show_booking_interface(calendar_manager):
    st.title("📅 Book an Appointment")

    # --- Step 1: Select Doctor ---
    st.subheader("🩺 Select a Doctor")
    doctors = data_store.get_all_doctors(active_only=True)
    if not doctors:
        st.warning("No doctors available at the moment. Please check back later.")
        return

    doc_options = {f"{d['name']} — {d.get('specialization', '')}": d['id'] for d in doctors}
    selected_doc_label = st.selectbox("Choose Doctor", list(doc_options.keys()))
    selected_doc_id = doc_options[selected_doc_label]
    selected_doctor = data_store.get_doctor(selected_doc_id)

    st.markdown("---")

    # --- Step 2: Patient Information ---
    st.subheader("👤 Patient Information")
    info_col1, info_col2, info_col3 = st.columns(3)
    with info_col1:
        client_name = st.text_input("Full Name *")
    with info_col2:
        client_email = st.text_input("Email Address *")
    with info_col3:
        client_phone = st.text_input("Phone Number")

    validation_errors = []
    if client_name:
        is_valid, error = InputValidator.validate_name(client_name, "Name")
        if not is_valid:
            validation_errors.append(error)
    if client_email:
        is_valid, error = InputValidator.validate_email(client_email)
        if not is_valid:
            validation_errors.append(error)
    if client_phone:
        is_valid, error = InputValidator.validate_phone(client_phone)
        if not is_valid:
            validation_errors.append(error)
    if validation_errors:
        for error in validation_errors:
            st.error(error)

    st.markdown("---")

    # --- Step 3: Select Date & Slot ---
    st.subheader("📆 Select Date & Time Slot")

    today = datetime.datetime.now(ist_timezone).date()
    selected_date = st.date_input(
        "Select Date *", today,
        min_value=today, max_value=today + timedelta(days=30)
    )
    date_str = selected_date.strftime("%Y-%m-%d")

    available_slots = data_store.get_available_slots_for_doctor(selected_doc_id, date_str)

    if not available_slots:
        day_name = selected_date.strftime("%A")
        st.info(f"No available slots for {selected_doctor['name']} on {day_name}, {selected_date.strftime('%B %d, %Y')}. Try another date.")
        return

    slot_labels = []
    for s in available_slots:
        # Convert to 12-hour format for display
        sh, sm = map(int, s["start"].split(":"))
        eh, em = map(int, s["end"].split(":"))
        start_display = datetime.time(sh, sm).strftime("%I:%M %p")
        end_display = datetime.time(eh, em).strftime("%I:%M %p")
        slot_labels.append(f"🕒 {start_display} - {end_display}")

    selected_slot_label = st.radio("Available Slots", slot_labels, index=0, key="slot_selection")
    selected_idx = slot_labels.index(selected_slot_label)
    chosen_slot = available_slots[selected_idx]

    st.markdown("---")

    # --- Step 4: Confirm Booking ---
    st.subheader("📝 Confirm Your Booking")

    with st.form(key="booking_form", clear_on_submit=False):
        sh, sm = map(int, chosen_slot["start"].split(":"))
        eh, em = map(int, chosen_slot["end"].split(":"))
        start_disp = datetime.time(sh, sm).strftime("%I:%M %p")
        end_disp = datetime.time(eh, em).strftime("%I:%M %p")

        st.markdown(
            f"**Doctor:** {selected_doctor['name']} ({selected_doctor.get('specialization', '')})\n\n"
            f"**Date:** {selected_date.strftime('%B %d, %Y')}  |  "
            f"**Time:** {start_disp} - {end_disp} IST"
        )

        reason = st.text_area("Reason for Visit", placeholder="e.g., General checkup, follow-up...")
        medical_history = st.text_area("Relevant Medical History (optional)", placeholder="e.g., Diabetes, allergies...")
        submitted = st.form_submit_button("✅ Confirm Booking", type="primary", use_container_width=True)

    if submitted:
        if not client_name or not client_email:
            st.error("⚠️ Please fill in your Name and Email above before booking.")
            return
        if validation_errors:
            st.error("⚠️ Please fix the validation errors above before booking.")
            return

        # Re-check slot availability to prevent double-booking
        fresh_slots = data_store.get_available_slots_for_doctor(selected_doc_id, date_str)
        still_available = any(s["start"] == chosen_slot["start"] for s in fresh_slots)
        if not still_available:
            st.error("⚠️ This slot was just booked by someone else. Please select another slot.")
            st.rerun()
            return

        try:
            sanitized_name = InputValidator.sanitize_text_input(client_name, 50)
            sanitized_reason = InputValidator.sanitize_text_input(reason, 500)
            sanitized_history = InputValidator.sanitize_text_input(medical_history, 1000)

            meeting_details = (
                f"Reason for Visit: {sanitized_reason}\n"
                f"Medical History: {sanitized_history}\n"
                f"Phone: {client_phone}"
            )

            # Save appointment to data store (this blocks the slot)
            appointment_data = {
                'name': sanitized_name,
                'email': client_email,
                'phone': client_phone,
                'doctor_id': selected_doc_id,
                'doctor': f"{selected_doctor['name']} - {selected_doctor.get('specialization', '')}",
                'date': date_str,
                'time': chosen_slot["start"],
                'end_time': chosen_slot["end"],
                'slot_duration': selected_doctor.get('slot_duration_minutes', 30),
                'reason': sanitized_reason,
                'medical_history': sanitized_history,
                'status': 'confirmed'
            }
            data_store.save_appointment(appointment_data)

            # Create Google Calendar event
            with st.spinner("⏳ Creating calendar event..."):
                calendar_manager.create_calendar_event(
                    selected_doctor, sanitized_name, client_email,
                    date_str, chosen_slot["start"], chosen_slot["end"], meeting_details
                )

            log_user_action("appointment_booked", client_email, {
                'date': date_str, 'time': chosen_slot["start"],
                'doctor': selected_doctor['name']
            })
            logger.info(f"Appointment booked: {client_email} with {selected_doctor['name']} on {date_str}")

            # Send confirmation email
            try:
                email_handler = EmailHandler()
                email_handler.send_appointment_confirmation(
                    client_email,
                    {
                        'patient_name': sanitized_name,
                        'date': selected_date.strftime('%B %d, %Y'),
                        'time': start_disp,
                        'type': selected_doctor.get('specialization', 'Consultation'),
                        'details': f"Doctor: {selected_doctor['name']}\n{sanitized_reason}"
                    }
                )
                doctor_email = selected_doctor.get('email') or Config.DOCTOR_EMAIL
                if doctor_email:
                    email_handler.send_email(
                        doctor_email,
                        f"New Appointment Booked - {sanitized_name}",
                        f"New appointment booked:\n\n"
                        f"Patient: {sanitized_name}\nEmail: {client_email}\nPhone: {client_phone}\n"
                        f"Date: {selected_date.strftime('%B %d, %Y')}\nTime: {start_disp}\n"
                        f"Reason: {sanitized_reason}\nMedical History: {sanitized_history}"
                    )
                st.success("✅ Appointment booked successfully! Confirmation email sent.")
            except Exception as email_err:
                logger.warning(f"Failed to send confirmation email: {email_err}")
                st.success("✅ Appointment booked successfully!")
                st.warning("⚠️ Could not send confirmation email, but your booking is confirmed.")

            st.balloons()

        except Exception as e:
            log_error_with_context(logger, e, {'feature': 'appointment_booking', 'email': client_email})
            st.error("An error occurred while booking. Please try again or contact support.")


def main():
    calendar_manager = CalendarManager()
    if not calendar_manager.service:
        return

    page = st.query_params.get("page", "admin")

    if page == "booking":
        show_booking_interface(calendar_manager)
    else:
        tab1, tab2 = st.tabs(["Admin Interface", "Booking Interface"])
        with tab1:
            show_admin_interface(calendar_manager)
        with tab2:
            st.markdown("Share this link with the client to book a meeting: ")
            st.markdown("[Book a Meeting](/appointment_booking?page=booking)")
            st.write("Note: This link will work when accessed through your deployed application.")
            show_booking_interface(calendar_manager)


if __name__ == '__main__':
    main()