import sqlite3
import uuid
from werkzeug.security import generate_password_hash
from datetime import datetime

def create_database():
    # Create database in project root
    db_path = 'rtp_project.db'
    
    print(f"📍 Creating database at: {db_path}")
    
    try:
        # Connect to SQLite database (creates file if doesn't exist)
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Fix for Python 3.12 datetime deprecation warning
        conn.execute("PRAGMA table_info(users)")
        
        print("🏗️ Creating tables...")
        
        # Drop existing tables to start fresh
        print("🧹 Cleaning existing data...")
        tables = ['exchange_requests', 'slot_bookings', 'timetable_entries', 'timetables', 
                 'leave_requests', 'faculty_assignments', 'slots', 'subjects', 'classes', 'users']
        
        for table in tables:
            cursor.execute(f'DROP TABLE IF EXISTS {table}')
        
        # Users table
        cursor.execute('''
            CREATE TABLE users (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL,
                department TEXT NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Classes table
        cursor.execute('''
            CREATE TABLE classes (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                department TEXT NOT NULL,
                semester INTEGER NOT NULL,
                academic_year TEXT DEFAULT '2024-25',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Subjects table
        cursor.execute('''
            CREATE TABLE subjects (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                code TEXT UNIQUE NOT NULL,
                department TEXT NOT NULL,
                semester INTEGER NOT NULL,
                type TEXT NOT NULL,
                credits INTEGER NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Slots table
        cursor.execute('''
            CREATE TABLE slots (
                id TEXT PRIMARY KEY,
                period INTEGER NOT NULL,
                start_time TEXT NOT NULL,
                end_time TEXT NOT NULL,
                day_of_week TEXT NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Faculty assignments table
        cursor.execute('''
            CREATE TABLE faculty_assignments (
                id TEXT PRIMARY KEY,
                faculty_id TEXT NOT NULL,
                assigned_by TEXT NOT NULL,
                class_id TEXT NOT NULL,
                subject_id TEXT NOT NULL,
                classes_per_week INTEGER NOT NULL,
                duration_hours INTEGER DEFAULT 1,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Leave requests table
        cursor.execute('''
            CREATE TABLE leave_requests (
                id TEXT PRIMARY KEY,
                faculty_id TEXT NOT NULL,
                substitute_faculty_id TEXT,
                leave_date TEXT NOT NULL,
                slot_id TEXT NOT NULL,
                reason TEXT NOT NULL,
                status TEXT DEFAULT 'pending',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Timetables table
        cursor.execute('''
            CREATE TABLE timetables (
                id TEXT PRIMARY KEY,
                class_id TEXT NOT NULL,
                week_start_date TEXT NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Timetable entries table
        cursor.execute('''
            CREATE TABLE timetable_entries (
                id TEXT PRIMARY KEY,
                faculty_id TEXT NOT NULL,
                subject_id TEXT NOT NULL,
                slot_id TEXT NOT NULL,
                timetable_id TEXT NOT NULL,
                room_number TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Slot bookings table
        cursor.execute('''
            CREATE TABLE slot_bookings (
                id TEXT PRIMARY KEY,
                faculty_id TEXT NOT NULL,
                class_id TEXT NOT NULL,
                subject_id TEXT NOT NULL,
                booking_date TEXT NOT NULL,
                slot_id TEXT NOT NULL,
                status TEXT DEFAULT 'confirmed',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Exchange requests table
        cursor.execute('''
            CREATE TABLE exchange_requests (
                id TEXT PRIMARY KEY,
                requester_faculty_id TEXT NOT NULL,
                requested_faculty_id TEXT NOT NULL,
                slot_booking_id TEXT NOT NULL,
                requested_slot_booking_id TEXT NOT NULL,
                reason TEXT NOT NULL,
                status TEXT DEFAULT 'pending',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        print("👤 Creating admin user...")
        admin_id = str(uuid.uuid4())
        admin_password = generate_password_hash('admin123')
        
        cursor.execute('''
            INSERT INTO users 
            (id, name, email, password_hash, role, department, created_at) 
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (admin_id, 'Admin User', 'admin@mgit.ac.in', admin_password, 'admin', 'IT', datetime.now().isoformat()))
        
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
        
        faculty_count = 0
        faculty_ids = []
        for faculty in faculty_data:
            faculty_id = str(uuid.uuid4())
            faculty_ids.append(faculty_id)
            faculty_password = generate_password_hash(faculty['password'])
            
            cursor.execute('''
                INSERT INTO users 
                (id, name, email, password_hash, role, department, created_at) 
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (faculty_id, faculty['name'], faculty['email'], faculty_password, 'faculty', 'IT', datetime.now().isoformat()))
            
            faculty_count += 1
            print(f"   ✅ Added: {faculty['name']}")
        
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
        
        subjects_count = 0
        subject_ids = []
        for subject in subjects_data:
            subject_id = str(uuid.uuid4())
            subject_ids.append(subject_id)
            
            cursor.execute('''
                INSERT INTO subjects 
                (id, code, name, department, semester, type, credits, created_at) 
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (subject_id, subject['code'], subject['name'], 'IT', subject['semester'], 
                  subject['type'], subject['credits'], datetime.now().isoformat()))
            
            subjects_count += 1
            print(f"   ✅ Added: {subject['code']} - {subject['name']}")
        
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
        
        classes_count = 0
        class_ids = []
        for class_data in classes_data:
            class_id = str(uuid.uuid4())
            class_ids.append(class_id)
            
            cursor.execute('''
                INSERT INTO classes 
                (id, name, department, semester, academic_year, created_at) 
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (class_id, class_data['name'], 'IT', class_data['semester'], '2024-25', datetime.now().isoformat()))
            
            classes_count += 1
            print(f"   ✅ Added: {class_data['name']}")
        
        print("⏰ Creating time slots...")
        days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday']
        periods = [
            (1, '09:15', '10:15'),
            (2, '10:15', '11:15'),
            (3, '11:15', '12:15'),
            (4, '13:05', '14:05'),
            (5, '14:05', '15:05'),
            (6, '15:05', '16:05'),
        ]
        
        slots_count = 0
        for day in days:
            for period_num, start_time, end_time in periods:
                slot_id = str(uuid.uuid4())
                cursor.execute('''
                    INSERT INTO slots 
                    (id, period, start_time, end_time, day_of_week, created_at) 
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (slot_id, period_num, start_time, end_time, day, datetime.now().isoformat()))
                
                slots_count += 1
        
        print("📝 Creating sample faculty assignments...")
        
        # Create some sample assignments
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
        
        assignments_count = 0
        
        # Get subject and class mappings
        cursor.execute('SELECT id, code FROM subjects')
        subject_map = {row[1]: row[0] for row in cursor.fetchall()}
        
        cursor.execute('SELECT id, name FROM classes')
        class_map = {row[1]: row[0] for row in cursor.fetchall()}
        
        for assignment in sample_assignments:
            if (assignment['faculty_idx'] < len(faculty_ids) and 
                assignment['subject_code'] in subject_map and 
                assignment['class_name'] in class_map):
                
                assignment_id = str(uuid.uuid4())
                cursor.execute('''
                    INSERT INTO faculty_assignments 
                    (id, faculty_id, assigned_by, class_id, subject_id, classes_per_week, duration_hours, created_at) 
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    assignment_id,
                    faculty_ids[assignment['faculty_idx']],
                    admin_id,  # Assigned by admin
                    class_map[assignment['class_name']],
                    subject_map[assignment['subject_code']],
                    assignment['classes_per_week'],
                    assignment['duration_hours'],
                    datetime.now().isoformat()
                ))
                
                assignments_count += 1
                print(f"   ✅ Assigned: {faculty_data[assignment['faculty_idx']]['name']} -> {assignment['subject_code']}")
        
        conn.commit()
        conn.close()
        
        print("\n✅ Database created successfully with sample data!")
        print(f"📂 Database file: {db_path}")
        print(f"👥 Faculty added: {faculty_count}")
        print(f"📚 Subjects added: {subjects_count}")
        print(f"🏫 Classes added: {classes_count}")
        print(f"⏰ Time slots added: {slots_count}")
        print(f"📝 Sample assignments added: {assignments_count}")
        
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
        
    except Exception as e:
        print(f"❌ Error creating database: {e}")
        return False

if __name__ == '__main__':
    create_database()