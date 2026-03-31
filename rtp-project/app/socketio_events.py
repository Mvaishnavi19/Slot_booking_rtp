from flask_socketio import emit, join_room, leave_room
from flask_login import current_user
from app import socketio

@socketio.on('connect')
def on_connect():
    if current_user.is_authenticated:
        if current_user.role == 'admin':
            join_room('admin_room')
        elif current_user.role == 'faculty':
            join_room(f'faculty_{current_user.id}')  # Use id instead of faculty_id
        print(f'🔗 User {current_user.email} connected ({current_user.role})')

@socketio.on('disconnect')
def on_disconnect():
    if current_user.is_authenticated:
        if current_user.role == 'admin':
            leave_room('admin_room')
        elif current_user.role == 'faculty':
            leave_room(f'faculty_{current_user.id}')  # Use id instead of faculty_id
        print(f'📴 User {current_user.email} disconnected')

def notify_assignment_created(assignment):
    """Notify faculty when new assignment is created"""
    assignment_data = {
        'id': assignment.id,
        'subject_code': assignment.subject.code,
        'subject_name': assignment.subject.name,
        'class_name': assignment.class_ref.name,  # Fixed reference
        'classes_per_week': assignment.classes_per_week,
        'duration_hours': assignment.duration_hours
    }
    
    # Notify specific faculty
    socketio.emit('assignment_created', assignment_data, 
                  room=f'faculty_{assignment.faculty_id}')
    
    # Notify admin room for dashboard updates
    socketio.emit('assignment_update', assignment_data, room='admin_room')
    print(f'📢 Notified assignment creation: {assignment.subject.code} to {assignment.faculty.name}')

def notify_assignment_deleted(faculty_id, assignment_data):
    """Notify faculty when assignment is deleted"""
    socketio.emit('assignment_deleted', assignment_data, 
                  room=f'faculty_{faculty_id}')
    print(f'📢 Notified assignment deletion to faculty {faculty_id}')