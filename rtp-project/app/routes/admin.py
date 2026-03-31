from flask import Blueprint, render_template, request, jsonify, redirect, url_for
from flask_login import login_required, current_user
from app import db
from app.models import User, Class, Subject, FacultyAssignment, SlotBooking, LeaveRequest, ExchangeRequest, Slot
import uuid
from datetime import datetime, date, timedelta
from sqlalchemy import and_, or_
from werkzeug.security import generate_password_hash

bp = Blueprint('admin', __name__)
 

@bp.route('/')
@login_required
def admin_dashboard():
    if current_user.role != 'admin':
        return redirect(url_for('auth.login'))
    return render_template('admin.html')
 

@bp.route('/api/admin/stats')
@login_required
def admin_stats():
    """Get admin dashboard statistics"""
    if current_user.role != 'admin':
        return jsonify({'error': 'Admin access required'}), 403
    
    try:
        # Basic counts
        faculty_count = User.query.filter_by(role='faculty').count()
        class_count = Class.query.count()
        subject_count = Subject.query.count()
        
        # Leave request statistics
        pending_leave_requests = LeaveRequest.query.filter_by(status='pending').count()
        
        # Exchange request statistics
        pending_exchange_requests = ExchangeRequest.query.filter_by(status='pending').count()
        
        return jsonify({
            'faculty_count': faculty_count,
            'class_count': class_count,
            'subject_count': subject_count,
            'pending_requests': pending_leave_requests,
            'pending_exchanges': pending_exchange_requests
        })
        
    except Exception as e:
        print(f"Error loading admin stats: {e}")
        return jsonify({'error': str(e)}), 500
 

@bp.route('/api/admin/faculty')
@login_required
def admin_faculty():
    if current_user.role != 'admin':
        return jsonify({'error': 'Admin access required'}), 403
    
    faculty = User.query.filter_by(role='faculty').order_by(User.name).all()
    
    result = []
    for f in faculty:
        result.append({
            'id': f.id,
            'name': f.name,
            'email': f.email,
            'department': f.department,
            'created_at': f.created_at.isoformat() if f.created_at else None
        })
    
    return jsonify(result)

@bp.route('/api/admin/faculty', methods=['POST'])
@login_required
def admin_add_faculty():
    if current_user.role != 'admin':
        return jsonify({'error': 'Admin access required'}), 403
    
    data = request.get_json()
    
    try:
        # Check if email already exists
        existing_user = User.query.filter_by(email=data['email']).first()
        if existing_user:
            return jsonify({'error': 'Email already exists'}), 400
        
        faculty = User(
            id=str(uuid.uuid4()),
            name=data['name'],
            email=data['email'],
            password_hash=generate_password_hash(data['password']),
            role='faculty',
            department=data['department']
        )
        
        db.session.add(faculty)
        db.session.commit()
        
        return jsonify({'success': True, 'id': faculty.id})
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@bp.route('/api/admin/faculty/<faculty_id>', methods=['DELETE'])
@login_required
def admin_delete_faculty(faculty_id):
    if current_user.role != 'admin':
        return jsonify({'error': 'Admin access required'}), 403
    
    try:
        faculty = User.query.filter_by(id=faculty_id, role='faculty').first()
        if not faculty:
            return jsonify({'error': 'Faculty not found'}), 404
        
        # Delete related records first
        FacultyAssignment.query.filter_by(faculty_id=faculty_id).delete()
        SlotBooking.query.filter_by(faculty_id=faculty_id).delete()
        LeaveRequest.query.filter_by(faculty_id=faculty_id).delete()
        ExchangeRequest.query.filter(
            or_(ExchangeRequest.requester_faculty_id == faculty_id,
                ExchangeRequest.requested_faculty_id == faculty_id)
        ).delete()
        
        db.session.delete(faculty)
        db.session.commit()
        
        return jsonify({'success': True})
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500
 

@bp.route('/api/admin/classes')
@login_required
def admin_classes():
    if current_user.role != 'admin':
        return jsonify({'error': 'Admin access required'}), 403
    
    classes = Class.query.order_by(Class.department, Class.semester, Class.name).all()
    
    result = []
    for c in classes:
        result.append({
            'id': c.id,
            'name': c.name,
            'department': c.department,
            'semester': c.semester,
            'academic_year': c.academic_year,
            'created_at': c.created_at.isoformat() if c.created_at else None
        })
    
    return jsonify(result)

@bp.route('/api/admin/classes', methods=['POST'])
@login_required
def admin_add_class():
    if current_user.role != 'admin':
        return jsonify({'error': 'Admin access required'}), 403
    
    data = request.get_json()
    
    try:
        # Check if class name already exists
        existing_class = Class.query.filter_by(name=data['name']).first()
        if existing_class:
            return jsonify({'error': 'Class name already exists'}), 400
        
        class_obj = Class(
            id=str(uuid.uuid4()),
            name=data['name'],
            department=data['department'],
            semester=data['semester'],
            academic_year=data.get('academic_year', '2024-25')
        )
        
        db.session.add(class_obj)
        db.session.commit()
        
        return jsonify({'success': True, 'id': class_obj.id})
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@bp.route('/api/admin/classes/<class_id>', methods=['DELETE'])
@login_required
def admin_delete_class(class_id):
    if current_user.role != 'admin':
        return jsonify({'error': 'Admin access required'}), 403
    
    try:
        class_obj = Class.query.get(class_id)
        if not class_obj:
            return jsonify({'error': 'Class not found'}), 404
        
        # Delete related records first
        FacultyAssignment.query.filter_by(class_id=class_id).delete()
        SlotBooking.query.filter_by(class_id=class_id).delete()
        
        db.session.delete(class_obj)
        db.session.commit()
        
        return jsonify({'success': True})
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500
 

@bp.route('/api/admin/subjects')
@login_required
def admin_subjects():
    if current_user.role != 'admin':
        return jsonify({'error': 'Admin access required'}), 403
    
    subjects = Subject.query.order_by(Subject.department, Subject.semester, Subject.code).all()
    
    result = []
    for s in subjects:
        result.append({
            'id': s.id,
            'name': s.name,
            'code': s.code,
            'department': s.department,
            'semester': s.semester,
            'type': s.type,
            'credits': s.credits,
            'created_at': s.created_at.isoformat() if s.created_at else None
        })
    
    return jsonify(result)

@bp.route('/api/admin/subjects', methods=['POST'])
@login_required
def admin_add_subject():
    if current_user.role != 'admin':
        return jsonify({'error': 'Admin access required'}), 403
    
    data = request.get_json()
    
    try:
        # Check if subject code already exists
        existing_subject = Subject.query.filter_by(code=data['code']).first()
        if existing_subject:
            return jsonify({'error': 'Subject code already exists'}), 400
        
        subject = Subject(
            id=str(uuid.uuid4()),
            name=data['name'],
            code=data['code'],
            department=data['department'],
            semester=data['semester'],
            type=data['type'],
            credits=data['credits']
        )
        
        db.session.add(subject)
        db.session.commit()
        
        return jsonify({'success': True, 'id': subject.id})
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@bp.route('/api/admin/subjects/<subject_id>', methods=['DELETE'])
@login_required
def admin_delete_subject(subject_id):
    if current_user.role != 'admin':
        return jsonify({'error': 'Admin access required'}), 403
    
    try:
        subject = Subject.query.get(subject_id)
        if not subject:
            return jsonify({'error': 'Subject not found'}), 404
        
        # Delete related records first
        FacultyAssignment.query.filter_by(subject_id=subject_id).delete()
        SlotBooking.query.filter_by(subject_id=subject_id).delete()
        
        db.session.delete(subject)
        db.session.commit()
        
        return jsonify({'success': True})
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500
 

@bp.route('/api/admin/assignments')
@login_required
def admin_assignments():
    if current_user.role != 'admin':
        return jsonify({'error': 'Admin access required'}), 403
    
    assignments = db.session.query(FacultyAssignment)\
        .join(User, FacultyAssignment.faculty_id == User.id)\
        .join(Subject, FacultyAssignment.subject_id == Subject.id)\
        .join(Class, FacultyAssignment.class_id == Class.id)\
        .order_by(User.name, Subject.code)\
        .all()
    
    result = []
    for assignment in assignments:
        result.append({
            'id': assignment.id,
            'faculty_name': assignment.faculty.name,
            'faculty_email': assignment.faculty.email,
            'subject_code': assignment.subject.code,
            'subject_name': assignment.subject.name,
            'subject_type': assignment.subject.type,
            'class_name': assignment.class_.name,
            'classes_per_week': assignment.classes_per_week,
            'duration_hours': assignment.duration_hours,
            'created_at': assignment.created_at.isoformat() if assignment.created_at else None
        })
    
    return jsonify(result)

@bp.route('/api/admin/assignments', methods=['POST'])
@login_required
def admin_add_assignment():
    if current_user.role != 'admin':
        return jsonify({'error': 'Admin access required'}), 403
    
    data = request.get_json()
    
    try:
        # Check if assignment already exists
        existing = FacultyAssignment.query.filter_by(
            faculty_id=data['faculty_id'],
            class_id=data['class_id'],
            subject_id=data['subject_id']
        ).first()
        
        if existing:
            return jsonify({'error': 'Assignment already exists for this faculty, class, and subject'}), 400
        
        assignment = FacultyAssignment(
            id=str(uuid.uuid4()),
            faculty_id=data['faculty_id'],
            class_id=data['class_id'],
            subject_id=data['subject_id'],
            assigned_by=current_user.id,
            classes_per_week=data['classes_per_week'],
            duration_hours=data.get('duration_hours', 1)
        )
        
        db.session.add(assignment)
        db.session.commit()
        
        return jsonify({'success': True, 'id': assignment.id})
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@bp.route('/api/admin/assignments/<assignment_id>', methods=['DELETE'])
@login_required
def admin_delete_assignment(assignment_id):
    if current_user.role != 'admin':
        return jsonify({'error': 'Admin access required'}), 403
    
    try:
        assignment = FacultyAssignment.query.get(assignment_id)
        if not assignment:
            return jsonify({'error': 'Assignment not found'}), 404
        
        # Delete related slot bookings
        SlotBooking.query.filter_by(
            faculty_id=assignment.faculty_id,
            class_id=assignment.class_id,
            subject_id=assignment.subject_id
        ).delete()
        
        db.session.delete(assignment)
        db.session.commit()
        
        return jsonify({'success': True})
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500
 

@bp.route('/api/admin/timetable/<class_id>')
@login_required
def admin_class_timetable(class_id):
    """Get timetable for a specific class"""
    if current_user.role != 'admin':
        return jsonify({'error': 'Admin access required'}), 403
    
    try:
        timetable = db.session.query(SlotBooking)\
            .join(Slot, SlotBooking.slot_id == Slot.id)\
            .join(Subject, SlotBooking.subject_id == Subject.id)\
            .join(User, SlotBooking.faculty_id == User.id)\
            .filter(SlotBooking.class_id == class_id)\
            .order_by(Slot.day_of_week, Slot.period)\
            .all()
        
        result = []
        for t in timetable:
            result.append({
                'id': t.id,
                'period': t.slot.period,
                'day_of_week': t.slot.day_of_week,
                'start_time': t.slot.start_time,
                'end_time': t.slot.end_time,
                'subject_code': t.subject.code,
                'subject_name': t.subject.name,
                'faculty_name': t.faculty.name,
                'faculty_id': t.faculty.id,
                'room_number': t.room_number,
                'class_id': t.class_id
            })
        
        return jsonify(result)
        
    except Exception as e:
        print(f"Error loading class timetable: {e}")
        return jsonify({'error': str(e)}), 500
 

@bp.route('/api/admin/leave-requests')
@login_required
def admin_leave_requests():
    """Get all leave requests with enhanced information"""
    if current_user.role != 'admin':
        return jsonify({'error': 'Admin access required'}), 403
    
    try:
        # Get leave requests with faculty and slot information
        requests = db.session.query(LeaveRequest)\
            .join(User, LeaveRequest.faculty_id == User.id)\
            .outerjoin(SlotBooking, LeaveRequest.slot_id == SlotBooking.id)\
            .outerjoin(Slot, SlotBooking.slot_id == Slot.id)\
            .outerjoin(Subject, SlotBooking.subject_id == Subject.id)\
            .outerjoin(Class, SlotBooking.class_id == Class.id)\
            .order_by(
                LeaveRequest.status.asc(),  # Pending first
                LeaveRequest.leave_date.asc(),  # Then by date
                LeaveRequest.created_at.desc()  # Then by request date
            ).all()
        
        result = []
        for req in requests:
            # Build slot info
            slot_info = 'N/A'
            if req.slot_booking and req.slot_booking.slot and req.slot_booking.subject:
                slot = req.slot_booking.slot
                subject = req.slot_booking.subject
                class_name = req.slot_booking.class_.name if req.slot_booking.class_ else ''
                slot_info = f"{slot.day_of_week} {slot.start_time}-{slot.end_time} ({subject.code})"
                if class_name:
                    slot_info += f" - {class_name}"
            
            # Calculate urgency
            is_urgent = False
            days_until_leave = None
            if req.status == 'pending' and req.leave_date:
                today = date.today()
                days_until_leave = (req.leave_date - today).days
                is_urgent = days_until_leave <= 2 and days_until_leave >= 0
            
            result.append({
                'id': req.id,
                'faculty_id': req.faculty_id,
                'faculty_name': req.faculty.name,
                'faculty_email': req.faculty.email,
                'faculty_department': req.faculty.department,
                'leave_date': req.leave_date.isoformat() if req.leave_date else None,
                'reason': req.reason,
                'status': req.status,
                'created_at': req.created_at.isoformat() if req.created_at else None,
                'slot_info': slot_info,
                'is_urgent': is_urgent,
                'days_until_leave': days_until_leave,
                'can_approve': req.status == 'pending',
                'can_reject': req.status == 'pending'
            })
        
        return jsonify(result)
        
    except Exception as e:
        print(f"Error loading leave requests: {e}")
        return jsonify({'error': str(e)}), 500

@bp.route('/api/admin/leave-requests/<request_id>/approve', methods=['POST'])
@login_required
def admin_approve_leave_request(request_id):
    """Admin approves a leave request"""
    if current_user.role != 'admin':
        return jsonify({'error': 'Admin access required'}), 403
    
    try:
        leave_request = LeaveRequest.query.filter_by(
            id=request_id,
            status='pending'
        ).first()
        
        if not leave_request:
            return jsonify({'error': 'Leave request not found or already processed'}), 404
        
        # Update leave request status
        leave_request.status = 'approved'
        
        db.session.commit()
        
        print(f"Leave request {request_id} approved by {current_user.name} for faculty {leave_request.faculty.name}")
        
        return jsonify({
            'success': True, 
            'message': f'Leave request approved for {leave_request.faculty.name}'
        })
        
    except Exception as e:
        db.session.rollback()
        print(f"Error approving leave request: {e}")
        return jsonify({'error': str(e)}), 500

@bp.route('/api/admin/leave-requests/<request_id>/reject', methods=['POST'])
@login_required
def admin_reject_leave_request(request_id):
    """Admin rejects a leave request"""
    if current_user.role != 'admin':
        return jsonify({'error': 'Admin access required'}), 403
    
    try:
        data = request.get_json() or {}
        rejection_reason = data.get('rejection_reason', '')
        
        leave_request = LeaveRequest.query.filter_by(
            id=request_id,
            status='pending'
        ).first()
        
        if not leave_request:
            return jsonify({'error': 'Leave request not found or already processed'}), 404
        
        # Update leave request status
        leave_request.status = 'rejected'
        
        db.session.commit()
        
        print(f"Leave request {request_id} rejected by {current_user.name} for faculty {leave_request.faculty.name}")
        
        return jsonify({
            'success': True, 
            'message': f'Leave request rejected for {leave_request.faculty.name}'
        })
        
    except Exception as e:
        db.session.rollback()
        print(f"Error rejecting leave request: {e}")
        return jsonify({'error': str(e)}), 500

# ==================== EXCHANGE REQUEST MANAGEMENT ====================

@bp.route('/api/admin/exchange-requests')
@login_required
def admin_exchange_requests():
    """Get all exchange requests for admin monitoring"""
    if current_user.role != 'admin':
        return jsonify({'error': 'Admin access required'}), 403
    
    try:
        requests = db.session.query(ExchangeRequest)\
            .join(User, ExchangeRequest.requester_faculty_id == User.id)\
            .order_by(ExchangeRequest.created_at.desc())\
            .all()
        
        result = []
        for req in requests:
            result.append({
                'id': req.id,
                'requester_name': req.requester_faculty.name,
                'requested_name': req.requested_faculty.name,
                'reason': req.reason,
                'status': req.status,
                'created_at': req.created_at.isoformat() if req.created_at else None
            })
        
        return jsonify(result)
        
    except Exception as e:
        print(f"Error loading exchange requests: {e}")
        return jsonify({'error': str(e)}), 500
 

@bp.route('/api/admin/system-health')
@login_required
def admin_system_health():
    """Get system health statistics"""
    if current_user.role != 'admin':
        return jsonify({'error': 'Admin access required'}), 403
    
    try:
        # Check for potential scheduling conflicts (same slot, same class, multiple bookings)
        scheduling_conflicts = db.session.query(
            SlotBooking.slot_id,
            SlotBooking.class_id,
            db.func.count(SlotBooking.id).label('booking_count')
        ).group_by(
            SlotBooking.slot_id, 
            SlotBooking.class_id
        ).having(
            db.func.count(SlotBooking.id) > 1
        ).all()
        
        # Check for overloaded faculty (more than 25 hours per week)
        overloaded_faculty = db.session.query(
            User.name,
            User.department,
            db.func.sum(FacultyAssignment.classes_per_week * FacultyAssignment.duration_hours).label('total_hours')
        ).join(
            FacultyAssignment, User.id == FacultyAssignment.faculty_id
        ).group_by(
            User.id, User.name, User.department
        ).having(
            db.func.sum(FacultyAssignment.classes_per_week * FacultyAssignment.duration_hours) > 25
        ).all()
        
        # Check for unassigned classes (classes without any faculty assignments)
        unassigned_classes = db.session.query(Class).outerjoin(
            FacultyAssignment, Class.id == FacultyAssignment.class_id
        ).filter(FacultyAssignment.id.is_(None)).all()
        
        return jsonify({
            'scheduling_conflicts': len(scheduling_conflicts),
            'overloaded_faculty': [{
                'name': f.name,
                'department': f.department,
                'total_hours': float(f.total_hours)
            } for f in overloaded_faculty],
            'unassigned_classes': [{
                'id': c.id,
                'name': c.name,
                'department': c.department,
                'semester': c.semester
            } for c in unassigned_classes],
            'health_score': calculate_system_health_score(
                len(scheduling_conflicts),
                len(overloaded_faculty),
                len(unassigned_classes)
            )
        })
        
    except Exception as e:
        print(f"Error checking system health: {e}")
        return jsonify({'error': str(e)}), 500

def calculate_system_health_score(conflicts, overloaded, unassigned):
    """Calculate a system health score from 0-100"""
    max_score = 100
    
    # Deduct points for each issue
    score = max_score
    score -= min(conflicts * 15, 40)    # Max 40 points for conflicts
    score -= min(overloaded * 20, 40)   # Max 40 points for overloaded faculty
    score -= min(unassigned * 10, 20)   # Max 20 points for unassigned classes
    
    return max(0, score)

# ==================== UTILITY ENDPOINTS ====================

@bp.route('/api/admin/backup-data')
@login_required
def admin_backup_data():
    """Create a backup of system data"""
    if current_user.role != 'admin':
        return jsonify({'error': 'Admin access required'}), 403
    
    try:
        # Get all data for backup
        faculty = User.query.filter_by(role='faculty').all()
        classes = Class.query.all()
        subjects = Subject.query.all()
        assignments = FacultyAssignment.query.all()
        slot_bookings = SlotBooking.query.all()
        leave_requests = LeaveRequest.query.all()
        
        backup_data = {
            'timestamp': datetime.utcnow().isoformat(),
            'faculty_count': len(faculty),
            'class_count': len(classes),
            'subject_count': len(subjects),
            'assignment_count': len(assignments),
            'booking_count': len(slot_bookings),
            'leave_request_count': len(leave_requests)
        }
        
        return jsonify({
            'success': True,
            'backup_info': backup_data,
            'message': 'System data summary generated'
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500