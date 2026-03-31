import sqlite3
import os

# Check if database file exists
db_file = 'rtp_project.db'
if os.path.exists(db_file):
    print(f"✅ Database file exists: {db_file}")
    
    try:
        conn = sqlite3.connect(db_file)
        cursor = conn.cursor()
        
        # Check admin users
        cursor.execute("SELECT name, email, role FROM users WHERE role='admin'")
        admin_users = cursor.fetchall()
        print(f"👤 Admin users found: {len(admin_users)}")
        for user in admin_users:
            print(f"   - {user[0]} ({user[1]}) - {user[2]}")
        
        # Check total users
        cursor.execute("SELECT COUNT(*) FROM users")
        total_users = cursor.fetchone()[0]
        print(f"📊 Total users: {total_users}")
        
        # Check time slots
        cursor.execute("SELECT COUNT(*) FROM slots")
        total_slots = cursor.fetchone()[0]
        print(f"⏰ Time slots: {total_slots}")
        
        conn.close()
        
    except Exception as e:
        print(f"❌ Database error: {e}")
        
else:
    print(f"❌ Database file not found: {db_file}")
    print("Run 'python create_db_direct.py' to create it")