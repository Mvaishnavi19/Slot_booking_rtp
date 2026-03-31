#!/usr/bin/env python3
"""
Database setup script for MGIT Faculty Management System
This script creates the database tables and populates them with sample data
"""

import os
import sys
from datetime import datetime, date
from werkzeug.security import generate_password_hash
import uuid

# Add the project root to the Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app, db
from app.models import User, Class, Subject, Slot, FacultyAssignment, SlotBooking

def create_database():
    """Create database and populate with sample data"""
    
    app = create_app('development')
    
    with app.app_context():
        print("🏗️ Creating database tables...")
        
        # Drop and recreate all tables
        db.drop_all()
        db.create_all()
        
        print("👤 Creating admin user...")
        
        # Create admin user
        admin = User(
            id=str(uuid.uuid4()),
            name='Admin User',
            email='admin@mgit.ac.in',
            password_hash=generate_password_hash('admin123'),
            role='admin',
            department='IT'
        )
        db.session.add(admin)
        
        print("👥 Adding faculty members...")
        
        # Faculty data with unique passwords
        faculty_data = [
            {'name': 'Dr. Rajesh Kumar', 'email': 'rajesh@mgit.ac.in', 'password': 'rajesh2024', 'specialization': 'Data Structures'},
            {'name': 'Prof. Priya Sharma', 'email': 'priya@mgit.ac.in', 'password': 'priya2024', 'specialization': 'Programming'},
            {'name': 'Dr. Anil Reddy', 'email': 'anil@mgit.ac.in', 'password': 'anil2024', 'specialization': 'Database Systems'},
            {'name': 'Prof. Sunita Devi', 'email': 'sunita@mgit.ac.in', 'password': 'sunita2024', 'specialization': 'Web Technologies'},
            {'name': 'Dr. Vijay Singh', 'email': 'vijay@mgit.ac.in', 'password': 'vijay2024', 'specialization': 'Computer Networks'},
            {'name': 'Prof. Meera Jain', 'email': 'meera@mgit.ac.in', 'password': 'meera2024', 'specialization': 'Software Engineering'},
            {'name': 'Dr. Kiran Kumar', 'email': 'kiran@mgit.ac.in', 'password': 'kiran2024', 'specialization': 'Operating Systems'},
            {'name': 'Prof. Radha Krishna', 'email': 'radha@mgit.ac.in', 'password': 'radha2024', 'specialization': 'Mathematics'},
            {'name': 'Dr. Suresh Babu', 'email': 'suresh@mgit.ac.in', 'password': 'suresh2024', 'specialization': 'Digital Logic'},
            {'name': 'Prof. Lakshmi Devi', 'email': 'lakshmi@mgit.ac.in', 'password': 'lakshmi2024', 'specialization': 'Physics'},
            {'name': 'Dr. Ramesh Chandra', 'email': 'ramesh@mgit.ac.in', 'password': 'ramesh2024', 'specialization': 'Chemistry'},
            {'name': 'Prof. Sita Ram', 'email': 'sitaram@mgit.ac.in', 'password': 'sitaram2024', 'specialization': 'English'},
            {'name': 'Dr. Mohan Lal', 'email': 'mohan@mgit.ac.in', 'password': 'mohan2024', 'specialization': 'Machine Learning'},
            {'name': 'Prof. Geeta Sharma', 'email': 'geeta@mgit.ac.in', 'password': 'geeta2024', 'specialization': 'Computer Graphics'},
            {'name': 'Dr. Prakash Rao', 'email': 'prakash@mgit.ac.in', 'password': 'prakash2024', 'specialization': 'Artificial Intelligence'}
        ]
        
        faculty_list = []
        for faculty_data_item in faculty_data:
            faculty = User(
                id=str(uuid.uuid4()),
                name=faculty_data_item['name'],
                email=faculty_data_item['email'],
                password_hash=generate_password_hash(faculty_data_item['password']),
                role='faculty',
                department='IT'
            )
            db.session.add(faculty)
            faculty_list.append(faculty)
            print(f"   ✅ Added: {faculty_data_item['name']}")
        
        print("📚 Adding subjects...")
        
        # Subjects data
        subjects_data = [
            # 1st Semester
            {'code': 'MA101', 'name': 'Engineering Mathematics-I', 'semester': 1, 'type': 'theory', 'credits': 4},
            {'code': 'PH101', 'name': 'Engineering Physics', 'semester': 1, 'type': 'theory', 'credits': 3},
            {'code': 'CH101', 'name': 'Engineering Chemistry', 'semester': 1, 'type': 'theory', 'credits': 3},
            {'code': 'CS101', 'name': 'Programming for Problem Solving', 'semester': 1, 'type': 'theory', 'credits': 3},
            {'code': 'EG101', 'name': 'Engineering Graphics', 'semester': 1, 'type': 'theory', 'credits': 3},
            {'code': 'EN101', 'name': 'Communicative English', 'semester': 1, 'type': 'theory', 'credits': 2},
            {'code': 'PH102', 'name': 'Physics Lab', 'semester': 1, 'type': 'lab', 'credits': 1},
            {'code': 'CH102', 'name': 'Chemistry Lab', 'semester': 1, 'type': 'lab', 'credits': 1},
            {'code': 'CS102', 'name': 'Programming Lab', 'semester': 1, 'type': 'lab', 'credits': 2},
            {'code': 'EG102', 'name': 'Engineering Graphics Lab', 'semester': 1, 'type': 'lab', 'credits': 2},
            
            # 2nd Semester
            {'code': 'MA201', 'name': 'Engineering Mathematics-II', 'semester': 2, 'type': 'theory', 'credits': 4},
            {'code': 'CS201', 'name': 'Data Structures', 'semester': 2, 'type': 'theory', 'credits': 3},
            {'code': 'CS202', 'name': 'Digital Logic Design', 'semester': 2, 'type': 'theory', 'credits': 3},
            {'code': 'EC201', 'name': 'Electronic Devices & Circuits', 'semester': 2, 'type': 'theory', 'credits': 3},
            {'code': 'CS203', 'name': 'Computer Organization', 'semester': 2, 'type': 'theory', 'credits': 3},
            {'code': 'EN201', 'name': 'Technical Communication', 'semester': 2, 'type': 'theory', 'credits': 2},
            {'code': 'CS204', 'name': 'Data Structures Lab', 'semester': 2, 'type': 'lab', 'credits': 2},
            {'code': 'CS205', 'name': 'Digital Logic Lab', 'semester': 2, 'type': 'lab', 'credits': 1},
            {'code': 'EC202', 'name': 'Electronics Lab', 'semester': 2, 'type': 'lab', 'credits': 1},
            {'code': 'CS206', 'name': 'IT Workshop', 'semester': 2, 'type': 'lab', 'credits': 1}
        ]
        
        subject_list = []
        for subject_data in subjects_data:
            subject = Subject(
                id=str(uuid.uuid4()),
                code=subject_data['code'],
                name=subject_data['name'],
                department='IT',
                semester=subject_data['semester'],
                type=subject_data['type'],
                credits=subject_data['credits']
            )
            db.session.add(subject)
            subject_list.append(subject)
            print(f"   ✅ Added: {subject_data['code']} - {subject_data['name']}")
        
        print("🏫 Adding classes...")
        
        # Classes data
        classes_data = [
            {'name': 'IT-1A', 'semester': 1},
            {'name': 'IT-1B', 'semester': 1},
            {'name': 'IT-1C', 'semester': 1},
            {'name': 'IT-2A', 'semester': 2},
            {'name': 'IT-2B', 'semester': 2},
            {'name': 'IT-2C', 'semester': 2},
        ]
        
        class_list = []
        for class_data in classes_data:
            class_obj = Class(
                id=str(uuid.uuid4()),
                name=class_data['name'],
                department='IT',
                semester=class_data['semester'],
                academic_year='2024-25'
            )
            db.session.add(class_obj)
            class_list.append(class_obj)
            print(f"   ✅ Added: {class_data['name']}")
        
        print("⏰ Creating time slots...")
        
        # Create time slots
        days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday']
        periods = [
            (1, '09:15', '10:15'),
            (2, '10:15', '11:15'),
            (3, '11:15', '12:15'),
            (4, '13:05', '14:05'),
            (5, '14:05', '15:05'),
            (6, '15:05', '16:05'),
        ]
        
        slot_list = []
        for day in days:
            for period_num, start_time, end_time in periods:
                slot = Slot(
                    id=str(uuid.uuid4()),
                    period=period_num,
                    start_time=start_time,
                    end_time=end_time,
                    day_of_week=day
                )
                db.session.add(slot)
                slot_list.append(slot)
        
        print(f"   ✅ Created {len(slot_list)} time slots")
        
        # Commit all basic data first
        db.session.commit()
        
        print("📝 Creating sample faculty assignments...")
        
        # Create subject and class mappings for easy lookup
        subject_map = {s.code: s for s in subject_list}
        class_map = {c.name: c for c in class_list}
        
        # Sample assignments
        sample_assignments = [
            # Dr. Rajesh Kumar - Data Structures expert
            {'faculty_idx': 0, 'subject_code': 'CS201', 'class_name': 'IT-2A', 'classes_per_week': 3, 'duration_hours': 1},
            {'faculty_idx': 0, 'subject_code': 'CS204', 'class_name': 'IT-2A', 'classes_per_week': 1, 'duration_hours': 3},
            
            # Prof. Priya Sharma - Programming expert  
            {'faculty_idx': 1, 'subject_code': 'CS101', 'class_name': 'IT-1A', 'classes_per_week': 3, 'duration_hours': 1},
            {'faculty_idx': 1, 'subject_code': 'CS102', 'class_name': 'IT-1A', 'classes_per_week': 1, 'duration_hours': 3},
            
            # Dr. Anil Reddy - Database Systems
            {'faculty_idx': 2, 'subject_code': 'CS203', 'class_name': 'IT-2B', 'classes_per_week': 3, 'duration_hours': 1},
            
            # Prof. Sunita Devi - Web Technologies
            {'faculty_idx': 3, 'subject_code': 'CS206', 'class_name': 'IT-2C', 'classes_per_week': 1, 'duration_hours': 3},
            
            # Dr. Vijay Singh - Computer Networks
            {'faculty_idx': 4, 'subject_code': 'CS202', 'class_name': 'IT-2A', 'classes_per_week': 3, 'duration_hours': 1},
            
            # Prof. Radha Krishna - Mathematics
            {'faculty_idx': 7, 'subject_code': 'MA101', 'class_name': 'IT-1A', 'classes_per_week': 4, 'duration_hours': 1},
            {'faculty_idx': 7, 'subject_code': 'MA201', 'class_name': 'IT-2A', 'classes_per_week': 4, 'duration_hours': 1},
            
            # Prof. Lakshmi Devi - Physics
            {'faculty_idx': 9, 'subject_code': 'PH101', 'class_name': 'IT-1B', 'classes_per_week': 3, 'duration_hours': 1},
            {'faculty_idx': 9, 'subject_code': 'PH102', 'class_name': 'IT-1B', 'classes_per_week': 1, 'duration_hours': 2},
        ]
        
        assignment_list = []
        for assignment in sample_assignments:
            if (assignment['faculty_idx'] < len(faculty_list) and 
                assignment['subject_code'] in subject_map and 
                assignment['class_name'] in class_map):
                
                faculty_assignment = FacultyAssignment(
                    id=str(uuid.uuid4()),
                    faculty_id=faculty_list[assignment['faculty_idx']].id,
                    assigned_by=admin.id,
                    class_id=class_map[assignment['class_name']].id,
                    subject_id=subject_map[assignment['subject_code']].id,
                    classes_per_week=assignment['classes_per_week'],
                    duration_hours=assignment['duration_hours']
                )
                
                db.session.add(faculty_assignment)
                assignment_list.append(faculty_assignment)
                print(f"   ✅ Assigned: {faculty_list[assignment['faculty_idx']].name} -> {assignment['subject_code']}")
        
        print("📅 Creating sample slot bookings...")
        
        # Create some sample slot bookings
        sample_bookings = [
            # Dr. Rajesh Kumar - CS201 for IT-2A
            {'faculty_idx': 0, 'subject_code': 'CS201', 'class_name': 'IT-2A', 'day': 'Monday', 'period': 1},
            {'faculty_idx': 0, 'subject_code': 'CS201', 'class_name': 'IT-2A', 'day': 'Wednesday', 'period': 2},
            {'faculty_idx': 0, 'subject_code': 'CS201', 'class_name': 'IT-2A', 'day': 'Friday', 'period': 3},
            
            # Prof. Priya Sharma - CS101 for IT-1A
            {'faculty_idx': 1, 'subject_code': 'CS101', 'class_name': 'IT-1A', 'day': 'Tuesday', 'period': 1},
            {'faculty_idx': 1, 'subject_code': 'CS101', 'class_name': 'IT-1A', 'day': 'Thursday', 'period': 2},
            {'faculty_idx': 1, 'subject_code': 'CS101', 'class_name': 'IT-1A', 'day': 'Saturday', 'period': 6},
        ]
        
        # Create slot mapping for easy lookup
        slot_map = {}
        for slot in slot_list:
            key = f"{slot.day_of_week}-{slot.period}"
            slot_map[key] = slot
        
        for booking in sample_bookings:
            if (booking['faculty_idx'] < len(faculty_list) and 
                booking['subject_code'] in subject_map and 
                booking['class_name'] in class_map):
                
                slot_key = f"{booking['day']}-{booking['period']}"
                if slot_key in slot_map:
                    slot_booking = SlotBooking(
                        id=str(uuid.uuid4()),
                        faculty_id=faculty_list[booking['faculty_idx']].id,
                        class_id=class_map[booking['class_name']].id,
                        subject_id=subject_map[booking['subject_code']].id,
                        booking_date=date.today(),
                        slot_id=slot_map[slot_key].id,
                        status='confirmed'
                    )
                    
                    db.session.add(slot_booking)
                    print(f"   ✅ Booked: {faculty_list[booking['faculty_idx']].name} - {booking['day']} {booking['period']}")
        
        # Final commit
        db.session.commit()
        
        print("\n✅ Database created successfully with sample data!")
        print(f"📂 Database: {app.config['SQLALCHEMY_DATABASE_URI']}")
        print(f"👥 Faculty added: {len(faculty_list)}")
        print(f"📚 Subjects added: {len(subject_list)}")
        print(f"🏫 Classes added: {len(class_list)}")
        print(f"⏰ Time slots added: {len(slot_list)}")
        print(f"📝 Sample assignments added: {len(assignment_list)}")
        
        print("\n🔑 Login credentials:")
        print("   Admin: admin@mgit.ac.in / admin123")
        print("\n📋 Faculty login examples:")
        print("   - rajesh@mgit.ac.in / rajesh2024 (Data Structures)")
        print("   - priya@mgit.ac.in / priya2024 (Programming)")
        print("   - anil@mgit.ac.in / anil2024 (Database Systems)")
        print("   - sunita@mgit.ac.in / sunita2024 (Web Technologies)")
        print("   - vijay@mgit.ac.in / vijay2024 (Computer Networks)")
        print("   - radha@mgit.ac.in / radha2024 (Mathematics)")
        print("   - lakshmi@mgit.ac.in / lakshmi2024 (Physics)")
        
        print("\n📊 Ready to use features:")
        print("   ✅ Admin can view all faculty and assignments")
        print("   ✅ Faculty can see their assigned subjects")
        print("   ✅ Faculty can book time slots")
        print("   ✅ Leave request system ready")
        print("   ✅ Exchange request system ready")
        
        return True

if __name__ == '__main__':
    try:
        create_database()
    except Exception as e:
        print(f"❌ Error creating database: {e}")
        sys.exit(1)