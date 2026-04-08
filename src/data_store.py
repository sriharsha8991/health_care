"""
JSON-based data storage for Healthcare Virtual Assistant.

This module provides a simple file-based storage system using JSON files
for persisting user data, appointments, medical history, and conversation logs.
"""

import json
import os
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional
from threading import Lock
from src.logger import HealthcareLogger

logger = HealthcareLogger.get_logger("data_store")


class JSONDataStore:
    """Simple JSON-based data store for application data."""
    
    def __init__(self, data_dir: str = "data"):
        """
        Initialize the JSON data store.
        
        Args:
            data_dir: Directory to store JSON data files
        """
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(exist_ok=True, parents=True)
        
        # File locks to prevent concurrent write issues
        self._locks = {}
        
        # Initialize data files
        self._init_data_files()
        
        logger.info(f"JSONDataStore initialized at {self.data_dir.absolute()}")
    
    def _init_data_files(self):
        """Initialize JSON data files if they don't exist."""
        files = {
            'users.json': {},
            'appointments.json': [],
            'conversations.json': [],
            'medical_history.json': {},
            'lifestyle_goals.json': {},
            'doctors.json': {"doctors": [], "schedule_overrides": []}
        }
        
        for filename, default_data in files.items():
            filepath = self.data_dir / filename
            if not filepath.exists():
                self._write_json(filepath, default_data)
                logger.info(f"Created data file: {filename}")
    
    def _get_lock(self, filename: str) -> Lock:
        """Get or create a lock for a specific file."""
        if filename not in self._locks:
            self._locks[filename] = Lock()
        return self._locks[filename]
    
    def _read_json(self, filepath: Path) -> Any:
        """
        Read JSON data from file.
        
        Args:
            filepath: Path to JSON file
            
        Returns:
            Parsed JSON data
        """
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            logger.warning(f"File not found: {filepath}")
            return None
        except json.JSONDecodeError as e:
            logger.error(f"Invalid JSON in {filepath}: {e}")
            return None
    
    def _write_json(self, filepath: Path, data: Any):
        """
        Write JSON data to file.
        
        Args:
            filepath: Path to JSON file
            data: Data to write
        """
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            logger.error(f"Failed to write to {filepath}: {e}")
            raise
    
    # ========== Appointments ==========
    
    def save_appointment(self, appointment_data: Dict) -> bool:
        """
        Save a new appointment.
        
        Args:
            appointment_data: Dictionary containing appointment details
            
        Returns:
            True if successful, False otherwise
        """
        filepath = self.data_dir / 'appointments.json'
        lock = self._get_lock('appointments.json')
        
        try:
            with lock:
                appointments = self._read_json(filepath) or []
                
                # Add timestamp and unique ID
                appointment_data['id'] = f"APT{datetime.now().strftime('%Y%m%d%H%M%S')}"
                appointment_data['created_at'] = datetime.now().isoformat()
                
                appointments.append(appointment_data)
                self._write_json(filepath, appointments)
                
                logger.info(f"Saved appointment: {appointment_data['id']}")
                return True
                
        except Exception as e:
            logger.error(f"Failed to save appointment: {e}")
            return False
    
    def get_appointments(self, email: Optional[str] = None, 
                        date: Optional[str] = None) -> List[Dict]:
        """
        Retrieve appointments with optional filtering.
        
        Args:
            email: Filter by patient email
            date: Filter by appointment date (YYYY-MM-DD)
            
        Returns:
            List of appointments
        """
        filepath = self.data_dir / 'appointments.json'
        lock = self._get_lock('appointments.json')
        
        try:
            with lock:
                appointments = self._read_json(filepath) or []
                
                # Apply filters
                if email:
                    appointments = [a for a in appointments if a.get('email') == email]
                
                if date:
                    appointments = [a for a in appointments if a.get('date') == date]
                
                return appointments
                
        except Exception as e:
            logger.error(f"Failed to retrieve appointments: {e}")
            return []
    
    def update_appointment(self, appointment_id: str, updates: Dict) -> bool:
        """
        Update an existing appointment.
        
        Args:
            appointment_id: Appointment ID
            updates: Dictionary of fields to update
            
        Returns:
            True if successful, False otherwise
        """
        filepath = self.data_dir / 'appointments.json'
        lock = self._get_lock('appointments.json')
        
        try:
            with lock:
                appointments = self._read_json(filepath) or []
                
                for appointment in appointments:
                    if appointment.get('id') == appointment_id:
                        appointment.update(updates)
                        appointment['updated_at'] = datetime.now().isoformat()
                        self._write_json(filepath, appointments)
                        logger.info(f"Updated appointment: {appointment_id}")
                        return True
                
                logger.warning(f"Appointment not found: {appointment_id}")
                return False
                
        except Exception as e:
            logger.error(f"Failed to update appointment: {e}")
            return False
    
    # ========== Conversations ==========
    
    def save_conversation(self, session_id: str, messages: List[Dict], 
                         feature: str) -> bool:
        """
        Save a conversation session.
        
        Args:
            session_id: Unique session identifier
            messages: List of message dictionaries
            feature: Feature name (e.g., 'symptom_checker')
            
        Returns:
            True if successful, False otherwise
        """
        filepath = self.data_dir / 'conversations.json'
        lock = self._get_lock('conversations.json')
        
        try:
            with lock:
                conversations = self._read_json(filepath) or []
                
                conversation_data = {
                    'session_id': session_id,
                    'feature': feature,
                    'messages': messages,
                    'timestamp': datetime.now().isoformat(),
                    'message_count': len(messages)
                }
                
                conversations.append(conversation_data)
                self._write_json(filepath, conversations)
                
                logger.info(f"Saved conversation: {session_id} ({len(messages)} messages)")
                return True
                
        except Exception as e:
            logger.error(f"Failed to save conversation: {e}")
            return False
    
    def get_conversations(self, session_id: Optional[str] = None, 
                         feature: Optional[str] = None) -> List[Dict]:
        """
        Retrieve conversation history.
        
        Args:
            session_id: Filter by session ID
            feature: Filter by feature name
            
        Returns:
            List of conversations
        """
        filepath = self.data_dir / 'conversations.json'
        lock = self._get_lock('conversations.json')
        
        try:
            with lock:
                conversations = self._read_json(filepath) or []
                
                if session_id:
                    conversations = [c for c in conversations if c.get('session_id') == session_id]
                
                if feature:
                    conversations = [c for c in conversations if c.get('feature') == feature]
                
                return conversations
                
        except Exception as e:
            logger.error(f"Failed to retrieve conversations: {e}")
            return []
    
    # ========== Medical History ==========
    
    def save_medical_record(self, user_id: str, record_type: str, 
                           record_data: Dict) -> bool:
        """
        Save a medical record.
        
        Args:
            user_id: User identifier
            record_type: Type of record (e.g., 'lab_result', 'symptom_check')
            record_data: Dictionary containing record details
            
        Returns:
            True if successful, False otherwise
        """
        filepath = self.data_dir / 'medical_history.json'
        lock = self._get_lock('medical_history.json')
        
        try:
            with lock:
                history = self._read_json(filepath) or {}
                
                if user_id not in history:
                    history[user_id] = []
                
                record = {
                    'type': record_type,
                    'data': record_data,
                    'timestamp': datetime.now().isoformat()
                }
                
                history[user_id].append(record)
                self._write_json(filepath, history)
                
                logger.info(f"Saved medical record for user: {user_id}")
                return True
                
        except Exception as e:
            logger.error(f"Failed to save medical record: {e}")
            return False
    
    def get_medical_history(self, user_id: str, 
                           record_type: Optional[str] = None) -> List[Dict]:
        """
        Retrieve medical history for a user.
        
        Args:
            user_id: User identifier
            record_type: Filter by record type
            
        Returns:
            List of medical records
        """
        filepath = self.data_dir / 'medical_history.json'
        lock = self._get_lock('medical_history.json')
        
        try:
            with lock:
                history = self._read_json(filepath) or {}
                records = history.get(user_id, [])
                
                if record_type:
                    records = [r for r in records if r.get('type') == record_type]
                
                return records
                
        except Exception as e:
            logger.error(f"Failed to retrieve medical history: {e}")
            return []
    
    # ========== Lifestyle Goals ==========
    
    def save_lifestyle_goals(self, user_id: str, goals_data: Dict) -> bool:
        """
        Save lifestyle goals for a user.
        
        Args:
            user_id: User identifier
            goals_data: Dictionary containing goals and progress
            
        Returns:
            True if successful, False otherwise
        """
        filepath = self.data_dir / 'lifestyle_goals.json'
        lock = self._get_lock('lifestyle_goals.json')
        
        try:
            with lock:
                goals = self._read_json(filepath) or {}
                
                goals_data['updated_at'] = datetime.now().isoformat()
                goals[user_id] = goals_data
                
                self._write_json(filepath, goals)
                
                logger.info(f"Saved lifestyle goals for user: {user_id}")
                return True
                
        except Exception as e:
            logger.error(f"Failed to save lifestyle goals: {e}")
            return False
    
    def get_lifestyle_goals(self, user_id: str) -> Optional[Dict]:
        """
        Retrieve lifestyle goals for a user.
        
        Args:
            user_id: User identifier
            
        Returns:
            Goals dictionary or None
        """
        filepath = self.data_dir / 'lifestyle_goals.json'
        lock = self._get_lock('lifestyle_goals.json')
        
        try:
            with lock:
                goals = self._read_json(filepath) or {}
                return goals.get(user_id)
                
        except Exception as e:
            logger.error(f"Failed to retrieve lifestyle goals: {e}")
            return None
    
    # ========== Users (Basic Info) ==========
    
    def save_user(self, user_id: str, user_data: Dict) -> bool:
        """
        Save or update user information.
        
        Args:
            user_id: User identifier
            user_data: Dictionary containing user details
            
        Returns:
            True if successful, False otherwise
        """
        filepath = self.data_dir / 'users.json'
        lock = self._get_lock('users.json')
        
        try:
            with lock:
                users = self._read_json(filepath) or {}
                
                user_data['updated_at'] = datetime.now().isoformat()
                if user_id not in users:
                    user_data['created_at'] = datetime.now().isoformat()
                
                users[user_id] = user_data
                self._write_json(filepath, users)
                
                logger.info(f"Saved user: {user_id}")
                return True
                
        except Exception as e:
            logger.error(f"Failed to save user: {e}")
            return False
    
    def get_user(self, user_id: str) -> Optional[Dict]:
        """
        Retrieve user information.
        
        Args:
            user_id: User identifier
            
        Returns:
            User dictionary or None
        """
        filepath = self.data_dir / 'users.json'
        lock = self._get_lock('users.json')
        
        try:
            with lock:
                users = self._read_json(filepath) or {}
                return users.get(user_id)
                
        except Exception as e:
            logger.error(f"Failed to retrieve user: {e}")
            return None

    # ========== Doctors ==========

    def _read_doctors_file(self) -> Dict:
        filepath = self.data_dir / 'doctors.json'
        return self._read_json(filepath) or {"doctors": [], "schedule_overrides": []}

    def _write_doctors_file(self, data: Dict):
        filepath = self.data_dir / 'doctors.json'
        self._write_json(filepath, data)

    def get_all_doctors(self, active_only: bool = False) -> List[Dict]:
        lock = self._get_lock('doctors.json')
        try:
            with lock:
                data = self._read_doctors_file()
                doctors = data.get("doctors", [])
                if active_only:
                    doctors = [d for d in doctors if d.get("active", True)]
                return doctors
        except Exception as e:
            logger.error(f"Failed to retrieve doctors: {e}")
            return []

    def get_doctor(self, doctor_id: str) -> Optional[Dict]:
        lock = self._get_lock('doctors.json')
        try:
            with lock:
                data = self._read_doctors_file()
                for doc in data.get("doctors", []):
                    if doc["id"] == doctor_id:
                        return doc
                return None
        except Exception as e:
            logger.error(f"Failed to retrieve doctor {doctor_id}: {e}")
            return None

    def add_doctor(self, doctor_data: Dict) -> bool:
        lock = self._get_lock('doctors.json')
        try:
            with lock:
                data = self._read_doctors_file()
                # Generate next ID
                existing_ids = [d["id"] for d in data.get("doctors", [])]
                next_num = 1
                while f"DR{next_num:03d}" in existing_ids:
                    next_num += 1
                doctor_data["id"] = f"DR{next_num:03d}"
                doctor_data.setdefault("active", True)
                doctor_data.setdefault("slot_duration_minutes", 30)
                # Set default 9-5 Mon-Fri if no schedule provided
                if "default_schedule" not in doctor_data:
                    doctor_data["default_schedule"] = {
                        day: {"start": "09:00", "end": "17:00"} if day not in ("saturday", "sunday") else None
                        for day in ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
                    }
                data.setdefault("doctors", []).append(doctor_data)
                self._write_doctors_file(data)
                logger.info(f"Added doctor: {doctor_data['id']} - {doctor_data.get('name')}")
                return True
        except Exception as e:
            logger.error(f"Failed to add doctor: {e}")
            return False

    def update_doctor(self, doctor_id: str, updates: Dict) -> bool:
        lock = self._get_lock('doctors.json')
        try:
            with lock:
                data = self._read_doctors_file()
                for doc in data.get("doctors", []):
                    if doc["id"] == doctor_id:
                        doc.update(updates)
                        self._write_doctors_file(data)
                        logger.info(f"Updated doctor: {doctor_id}")
                        return True
                logger.warning(f"Doctor not found: {doctor_id}")
                return False
        except Exception as e:
            logger.error(f"Failed to update doctor: {e}")
            return False

    def delete_doctor(self, doctor_id: str) -> bool:
        lock = self._get_lock('doctors.json')
        try:
            with lock:
                data = self._read_doctors_file()
                original_len = len(data.get("doctors", []))
                data["doctors"] = [d for d in data.get("doctors", []) if d["id"] != doctor_id]
                # Also remove related overrides
                data["schedule_overrides"] = [
                    o for o in data.get("schedule_overrides", []) if o.get("doctor_id") != doctor_id
                ]
                if len(data["doctors"]) < original_len:
                    self._write_doctors_file(data)
                    logger.info(f"Deleted doctor: {doctor_id}")
                    return True
                return False
        except Exception as e:
            logger.error(f"Failed to delete doctor: {e}")
            return False

    def get_schedule_overrides(self, doctor_id: str, date: Optional[str] = None) -> List[Dict]:
        lock = self._get_lock('doctors.json')
        try:
            with lock:
                data = self._read_doctors_file()
                overrides = [
                    o for o in data.get("schedule_overrides", [])
                    if o.get("doctor_id") == doctor_id
                ]
                if date:
                    overrides = [o for o in overrides if o.get("date") == date]
                return overrides
        except Exception as e:
            logger.error(f"Failed to get schedule overrides: {e}")
            return []

    def add_schedule_override(self, override_data: Dict) -> bool:
        lock = self._get_lock('doctors.json')
        try:
            with lock:
                data = self._read_doctors_file()
                data.setdefault("schedule_overrides", []).append(override_data)
                self._write_doctors_file(data)
                logger.info(f"Added schedule override for doctor {override_data.get('doctor_id')}")
                return True
        except Exception as e:
            logger.error(f"Failed to add schedule override: {e}")
            return False

    def remove_schedule_override(self, doctor_id: str, date: str, override_type: str) -> bool:
        lock = self._get_lock('doctors.json')
        try:
            with lock:
                data = self._read_doctors_file()
                original_len = len(data.get("schedule_overrides", []))
                data["schedule_overrides"] = [
                    o for o in data.get("schedule_overrides", [])
                    if not (o.get("doctor_id") == doctor_id and o.get("date") == date and o.get("type") == override_type)
                ]
                if len(data["schedule_overrides"]) < original_len:
                    self._write_doctors_file(data)
                    return True
                return False
        except Exception as e:
            logger.error(f"Failed to remove schedule override: {e}")
            return False

    def get_available_slots_for_doctor(self, doctor_id: str, date_str: str) -> List[Dict]:
        """
        Compute available time slots for a doctor on a given date.
        Takes into account default schedule, overrides, and existing bookings.
        """
        from datetime import timedelta as td

        doctor = self.get_doctor(doctor_id)
        if not doctor or not doctor.get("active", True):
            return []

        target_date = datetime.strptime(date_str, "%Y-%m-%d").date()
        day_name = target_date.strftime("%A").lower()
        slot_duration = doctor.get("slot_duration_minutes", 30)

        # Check for overrides on this date
        overrides = self.get_schedule_overrides(doctor_id, date_str)

        # Check if doctor is marked unavailable for this day
        for ov in overrides:
            if ov.get("type") == "unavailable":
                return []

        # Collect time ranges for the day
        time_ranges = []

        # Check for "modified" override (replaces default)
        modified = [o for o in overrides if o.get("type") == "modified"]
        if modified:
            for m in modified:
                time_ranges.append((m["start"], m["end"]))
        else:
            # Use default schedule
            default_day = doctor.get("default_schedule", {}).get(day_name)
            if default_day:
                time_ranges.append((default_day["start"], default_day["end"]))

        # Add extra hours
        for ov in overrides:
            if ov.get("type") == "extra_hours":
                time_ranges.append((ov["start"], ov["end"]))

        if not time_ranges:
            return []

        # Generate slots from time ranges
        all_slots = []
        for start_str, end_str in time_ranges:
            start_h, start_m = map(int, start_str.split(":"))
            end_h, end_m = map(int, end_str.split(":"))
            current = datetime.combine(target_date, datetime.min.time().replace(hour=start_h, minute=start_m))
            end_time = datetime.combine(target_date, datetime.min.time().replace(hour=end_h, minute=end_m))

            while current + td(minutes=slot_duration) <= end_time:
                slot_end = current + td(minutes=slot_duration)
                all_slots.append({
                    "start": current.strftime("%H:%M"),
                    "end": slot_end.strftime("%H:%M"),
                    "date": date_str
                })
                current = slot_end

        # Remove already booked slots
        booked_appointments = self.get_appointments(date=date_str)
        booked_times = set()
        for appt in booked_appointments:
            if appt.get("doctor_id") == doctor_id and appt.get("status") == "confirmed":
                booked_times.add(appt.get("time"))

        available = [s for s in all_slots if s["start"] not in booked_times]
        return available


# Global instance
_data_store = None

def get_data_store() -> JSONDataStore:
    """
    Get the global data store instance.
    
    Returns:
        JSONDataStore instance
    """
    global _data_store
    if _data_store is None:
        _data_store = JSONDataStore()
    return _data_store
