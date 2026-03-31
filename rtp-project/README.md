# RTP Project - Real-Time Programming
## MGIT IT Department Management System

A real-time web application for managing faculty assignments, schedules, and leave requests with live Socket.IO notifications.

### 🚀 Features
- **Real-time Updates**: Assignment changes appear instantly across all connected users
- **Role-based Access**: Separate dashboards for Admin and Faculty
- **Socket.IO Integration**: Live notifications and real-time synchronization
- **SQLite Database**: Lightweight, portable database with sample data
- **Responsive Design**: Works on desktop and mobile devices

### 🔧 Quick Start

#### Option 1: Automatic Setup (Windows)
```batch
# Double-click this file:
start.bat
```

#### Option 2: Manual Setup
```powershell
# 1. Activate virtual environment
venv\Scripts\Activate.ps1

# 2. Install dependencies
pip install -r requirements.txt

# 3. Initialize database
python init_db.py

# 4. Start server
python run.py
```

### 🌐 Access the Application
1. Open browser to: `http://localhost:5000`
2. Login with demo credentials:
   - **Admin**: `admin@mgit.ac.in` / `admin123`
   - **Faculty**: `rajesh@mgit.ac.in` / `faculty123`

### 🧪 Test Real-time Features
1. Open two browser windows
2. Login as Admin in one, Faculty in another
3. Create assignments as Admin
4. Watch Faculty dashboard update instantly!

### 📁 Project Structure
```
rtp-project/
├── app/                 # Flask application package
│   ├── models.py       # Database models
│   ├── routes/         # Route handlers
│   └── templates/      # HTML templates
├── database/           # SQLite database files
├── venv/              # Virtual environment
├── run.py             # Main application entry point
├── init_db.py         # Database initialization
└── requirements.txt   # Python dependencies
```

### 🔑 Demo Accounts
- **Administrator**: Full system access, can create assignments
- **Faculty**: View assignments, receive real-time notifications

### 🛠️ Technology Stack
- **Backend**: Flask, SQLAlchemy, Socket.IO
- **Frontend**: HTML, CSS, JavaScript
- **Database**: SQLite
- **Real-time**: Socket.IO WebSockets

### 📊 Course Information
- **Course**: Real-Time Programming (RTP)
- **Institution**: MGIT (Mahatma Gandhi Institute of Technology)
- **Department**: Information Technology
- **Purpose**: Demonstrate real-time web application development

---
**Made with ❤️ for Real-Time Programming Course**
