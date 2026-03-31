from flask import Blueprint, render_template, request, jsonify, redirect, url_for
from flask_login import login_required, current_user
from app import db
from app.models import User, Class, Subject, FacultyAssignment, SlotBooking, LeaveRequest, ExchangeRequest, Slot
import uuid
from datetime import datetime, date
from sqlalchemy import and_, or_

bp = Blueprint('faculty', __name__)

 

@bp.route('/')
@login_required
def faculty_dashboard():
    if current_user.role != 'faculty':
        return redirect(url_for('auth.login'))
    return render_template('faculty.html')
 

@bp.route('/api/faculty/profile')
@login_required
def faculty_profile():
    if current_user.role != 'faculty':
        return jsonify({'error': 'Faculty access required'}), 403
    
    return jsonify({
        'id': current_user.id,
        'name': current_user.name,
        'email': current_user.email,
        'department': current_user.department
    })

@bp.route('/api/faculty/assignments')
@login_required
def faculty_assignments():
    if current_user.role != 'faculty':
        return jsonify({'error': 'Faculty access required'}), 403
    
    assignments = db.session.query(FacultyAssignment)\
        .join(Subject, FacultyAssignment.subject_id == Subject.id)\
        .join(Class, FacultyAssignment.class_id == Class.id)\
        .filter(FacultyAssignment.faculty_id == current_user.id)\
        .all()
    
    result = []
    for assignment in assignments:
        result.append({
            'id': assignment.id,
            'classes_per_week': assignment.classes_per_week,
            'duration_hours': assignment.duration_hours,
            'subject_id': assignment.subject.id,
            'subject_code': assignment.subject.code,
            'subject_name': assignment.subject.name,
            'subject_type': assignment.subject.type,
            'class_id': assignment.class_.id,
            'class_name': assignment.class_.name
        })
    
    return jsonify(result)

@bp.route('/api/faculty/schedule')
@login_required
def faculty_schedule():
    if current_user.role != 'faculty':
        return jsonify({'error': 'Faculty access required'}), 403
    
    schedule = db.session.query(SlotBooking)\
        .join(Slot, SlotBooking.slot_id == Slot.id)\
        .join(Subject, SlotBooking.subject_id == Subject.id)\
        .join(Class, SlotBooking.class_id == Class.id)\
        .filter(SlotBooking.faculty_id == current_user.id)\
        .order_by(Slot.day_of_week, Slot.period)\
        .all()
    
    result = []
    for booking in schedule:
        result.append({
            'id': booking.id,
            'period': booking.slot.period,
            'day_of_week': booking.slot.day_of_week,
            'start_time': booking.slot.start_time,
            'end_time': booking.slot.end_time,
            'subject_code': booking.subject.code,
            'class_name': booking.class_.name,
            'room_number': booking.room_number
        })
    
    return jsonify(result)

@bp.route('/api/faculty/booked-slots')
@login_required
def faculty_booked_slots():
    if current_user.role != 'faculty':
        return jsonify({'error': 'Faculty access required'}), 403
    
    slots = db.session.query(SlotBooking)\
        .join(Slot, SlotBooking.slot_id == Slot.id)\
        .join(Subject, SlotBooking.subject_id == Subject.id)\
        .join(Class, SlotBooking.class_id == Class.id)\
        .filter(SlotBooking.faculty_id == current_user.id)\
        .order_by(Slot.day_of_week, Slot.period)\
        .all()
    
    result = []
    for slot in slots:
        result.append({
            'id': slot.id,
            'faculty_id': slot.faculty_id,
            'subject_id': slot.subject_id,
            'class_id': slot.class_id,
            'day_of_week': slot.slot.day_of_week,
            'period': slot.slot.period,
            'time': f"{slot.slot.start_time}-{slot.slot.end_time}",
            'subject_code': slot.subject.code,
            'subject_type': slot.subject.type,
            'class_name': slot.class_.name,
            'room_number': slot.room_number
        })
    
    return jsonify(result)

@bp.route('/api/faculty/class-timetable/<class_id>')
@login_required
def faculty_class_timetable(class_id):
    """Get timetable for a specific class - accessible by faculty"""
    if current_user.role != 'faculty':
        return jsonify({'error': 'Faculty access required'}), 403
    
    try:
        # Verify that the current faculty is assigned to teach this class
        faculty_teaches_class = db.session.query(FacultyAssignment)\
            .filter_by(faculty_id=current_user.id, class_id=class_id)\
            .first()
        
        if not faculty_teaches_class:
            return jsonify({'error': 'You are not assigned to teach this class'}), 403
        
        # Get all bookings for this class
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
        return jsonify({'error': str(e)}), 500

@bp.route('/api/faculty/book-slots', methods=['POST'])
@login_required
def faculty_book_slots():
    if current_user.role != 'faculty':
        return jsonify({'error': 'Faculty access required'}), 403
    
    data = request.get_json()
    
    try:
        subject_id = data.get('subject_id')
        class_id = data.get('class_id')
        slots = data.get('slots', [])
        
        if not subject_id or not class_id or not slots:
            return jsonify({'error': 'Missing required data'}), 400
        
        # Verify the faculty has assignment for this subject and class
        assignment = FacultyAssignment.query.filter_by(
            faculty_id=current_user.id,
            subject_id=subject_id,
            class_id=class_id
        ).first()
        
        if not assignment:
            return jsonify({'error': 'You are not assigned to this subject and class'}), 403
        
        # Check if faculty already has too many bookings for this assignment
        existing_bookings_count = SlotBooking.query.filter_by(
            faculty_id=current_user.id,
            subject_id=subject_id,
            class_id=class_id
        ).count()
        
        if existing_bookings_count + len(slots) > assignment.classes_per_week:
            return jsonify({
                'error': f'Cannot book more than {assignment.classes_per_week} slots for this subject'
            }), 400
        
        # Validate daily constraints for THIS FACULTY only
        faculty_daily_counts = {}
        
        # Count existing bookings for this faculty
        existing_faculty_bookings = db.session.query(
            Slot.day_of_week
        ).join(
            SlotBooking, SlotBooking.slot_id == Slot.id
        ).filter(
            SlotBooking.faculty_id == current_user.id
        ).all()
        
        for booking in existing_faculty_bookings:
            day = booking.day_of_week
            faculty_daily_counts[day] = faculty_daily_counts.get(day, 0) + 1
        
        # Count new slots being booked
        for slot_data in slots:
            day = slot_data.get('day_of_week')
            faculty_daily_counts[day] = faculty_daily_counts.get(day, 0) + 1
        
        # Check daily limit (max 2 classes per day per faculty)
        for day, count in faculty_daily_counts.items():
            if count > 2:
                return jsonify({
                    'error': f'Cannot have more than 2 classes on {day}. You would have {count}.'
                }), 400
        
        # Process each slot
        for slot_data in slots:
            day_of_week = slot_data['day_of_week']
            period = slot_data['period']
            booking_date_str = slot_data.get('booking_date', '')
            
            # Find the slot ID
            slot = Slot.query.filter_by(
                day_of_week=day_of_week,
                period=period
            ).first()
            
            if not slot:
                return jsonify({'error': f'Slot not found for {day_of_week} period {period}'}), 400
            
            # Check if slot is already booked for THIS CLASS (not globally)
            existing = SlotBooking.query.filter_by(
                slot_id=slot.id,
                class_id=class_id
            ).first()
            
            if existing:
                faculty_name = existing.faculty.name
                return jsonify({'error': f'Slot already booked by {faculty_name} for this class on {day_of_week} period {period}'}), 400
            
            # Handle date conversion properly
            if isinstance(booking_date_str, str) and booking_date_str:
                try:
                    booking_date = datetime.strptime(booking_date_str, '%Y-%m-%d').date()
                except ValueError:
                    booking_date = date.today()
            else:
                booking_date = date.today()
            
            # Create booking
            booking = SlotBooking(
                id=str(uuid.uuid4()),
                faculty_id=current_user.id,
                class_id=class_id,
                subject_id=subject_id,
                booking_date=booking_date,
                slot_id=slot.id,
                status='confirmed'
            )
            
            db.session.add(booking)
        
        db.session.commit()
        return jsonify({'success': True, 'message': f'Successfully booked {len(slots)} slots'})
        
    except Exception as e:
        db.session.rollback()
        print(f"Error booking slots: {e}")
        return jsonify({'error': str(e)}), 500

@bp.route('/api/faculty/slot-bookings/<booking_id>', methods=['DELETE'])
@login_required
def faculty_delete_slot_booking(booking_id):
    if current_user.role != 'faculty':
        return jsonify({'error': 'Faculty access required'}), 403
    
    try:
        # Ensure faculty can only delete their own bookings
        booking = SlotBooking.query.filter_by(
            id=booking_id,
            faculty_id=current_user.id
        ).first()
        
        if not booking:
            return jsonify({'error': 'Slot booking not found or not authorized'}), 404
        
        db.session.delete(booking)
        db.session.commit()
        
        return jsonify({'success': True, 'message': 'Slot booking deleted successfully'})
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@bp.route('/api/faculty/leave-requests')
@login_required
def faculty_leave_requests():
    if current_user.role != 'faculty':
        return jsonify({'error': 'Faculty access required'}), 403
    
    requests = db.session.query(LeaveRequest)\
        .outerjoin(SlotBooking, LeaveRequest.slot_id == SlotBooking.id)\
        .outerjoin(Slot, SlotBooking.slot_id == Slot.id)\
        .outerjoin(Subject, SlotBooking.subject_id == Subject.id)\
        .filter(LeaveRequest.faculty_id == current_user.id)\
        .order_by(LeaveRequest.created_at.desc())\
        .all()
    
    result = []
    for req in requests:
        slot_info = 'N/A'
        if req.slot_booking and req.slot_booking.slot and req.slot_booking.subject:
            slot = req.slot_booking.slot
            subject = req.slot_booking.subject
            slot_info = f"{slot.day_of_week} {slot.start_time}-{slot.end_time} ({subject.code})"
        
        result.append({
            'id': req.id,
            'leave_date': req.leave_date.isoformat() if req.leave_date else None,
            'reason': req.reason,
            'status': req.status,
            'created_at': req.created_at.isoformat() if req.created_at else None,
            'slot_info': slot_info
        })
    
    return jsonify(result)

@bp.route('/api/faculty/leave-request', methods=['POST'])
@login_required
def faculty_submit_leave_request():
    if current_user.role != 'faculty':
        return jsonify({'error': 'Faculty access required'}), 403
    
    data = request.get_json()
    
    try:
        # Verify the slot booking belongs to this faculty
        slot_booking = SlotBooking.query.filter_by(
            id=data['slot_booking_id'],
            faculty_id=current_user.id
        ).first()
        
        if not slot_booking:
            return jsonify({'error': 'Invalid slot booking or not authorized'}), 400
        
        # Handle date parsing properly
        leave_date_str = data['leave_date']
        if isinstance(leave_date_str, str):
            try:
                leave_date = datetime.strptime(leave_date_str, '%Y-%m-%d').date()
            except ValueError:
                return jsonify({'error': 'Invalid date format'}), 400
        else:
            leave_date = leave_date_str
        
        leave_request = LeaveRequest(
            id=str(uuid.uuid4()),
            faculty_id=current_user.id,
            leave_date=leave_date,
            slot_id=data['slot_booking_id'],
            reason=data['reason'],
            status='pending'
        )
        
        db.session.add(leave_request)
        db.session.commit()
        
        return jsonify({'success': True, 'id': leave_request.id})
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@bp.route('/api/faculty/leave-request/<request_id>', methods=['DELETE'])
@login_required
def faculty_cancel_leave_request(request_id):
    if current_user.role != 'faculty':
        return jsonify({'error': 'Faculty access required'}), 403
    
    try:
        leave_request = LeaveRequest.query.filter_by(
            id=request_id,
            faculty_id=current_user.id,
            status='pending'
        ).first()
        
        if not leave_request:
            return jsonify({'error': 'Leave request not found, not authorized, or cannot be cancelled'}), 404
        
        db.session.delete(leave_request)
        db.session.commit()
        
        return jsonify({'success': True})
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@bp.route('/api/faculty/all')
@login_required
def all_faculty():
    faculty_list = User.query.filter_by(role='faculty').order_by(User.name).all()
    
    result = []
    for faculty in faculty_list:
        result.append({
            'id': faculty.id,
            'name': faculty.name,
            'email': faculty.email
        })
    
    return jsonify(result)

@bp.route('/api/faculty/<faculty_id>/slots')
@login_required
def faculty_slots(faculty_id):
    slots = db.session.query(SlotBooking)\
        .join(Slot, SlotBooking.slot_id == Slot.id)\
        .join(Subject, SlotBooking.subject_id == Subject.id)\
        .filter(SlotBooking.faculty_id == faculty_id)\
        .order_by(Slot.day_of_week, Slot.period)\
        .all()
    
    result = []
    for slot in slots:
        result.append({
            'id': slot.id,
            'day': slot.slot.day_of_week,
            'time': f"{slot.slot.start_time}-{slot.slot.end_time}",
            'subject_code': slot.subject.code
        })
    
    return jsonify(result)

@bp.route('/api/faculty/exchange-requests')
@login_required
def faculty_exchange_requests():
    if current_user.role != 'faculty':
        return jsonify({'error': 'Faculty access required'}), 403
    
    # Get requests made by this faculty
    my_requests = db.session.query(ExchangeRequest)\
        .join(User, ExchangeRequest.requested_faculty_id == User.id)\
        .filter(ExchangeRequest.requester_faculty_id == current_user.id)\
        .order_by(ExchangeRequest.created_at.desc())\
        .all()
    
    # Get requests made to this faculty
    requests_to_me = db.session.query(ExchangeRequest)\
        .join(User, ExchangeRequest.requester_faculty_id == User.id)\
        .filter(ExchangeRequest.requested_faculty_id == current_user.id)\
        .order_by(ExchangeRequest.created_at.desc())\
        .all()
    
    result = []
    
    for req in my_requests:
        # Get slot info
        my_slot_info = get_slot_info(req.slot_booking_id)
        their_slot_info = get_slot_info(req.requested_slot_booking_id)
        
        result.append({
            'id': req.id,
            'faculty_name': req.requested_faculty.name,
            'reason': req.reason,
            'status': req.status,
            'created_at': req.created_at.isoformat() if req.created_at else None,
            'my_slot_info': my_slot_info,
            'their_slot_info': their_slot_info,
            'request_type': 'sent'
        })
    
    for req in requests_to_me:
        # Get slot info (reversed perspective)
        my_slot_info = get_slot_info(req.requested_slot_booking_id)
        their_slot_info = get_slot_info(req.slot_booking_id)
        
        result.append({
            'id': req.id,
            'faculty_name': req.requester_faculty.name,
            'reason': req.reason,
            'status': req.status,
            'created_at': req.created_at.isoformat() if req.created_at else None,
            'my_slot_info': my_slot_info,
            'their_slot_info': their_slot_info,
            'request_type': 'received'
        })
    
    # Sort by creation date
    result.sort(key=lambda x: x['created_at'], reverse=True)
    
    return jsonify(result)

def get_slot_info(slot_booking_id):
    """Helper function to get formatted slot information"""
    if not slot_booking_id:
        return 'N/A'
    
    booking = SlotBooking.query.get(slot_booking_id)
    if not booking or not booking.slot or not booking.subject:
        return 'N/A'
    
    slot = booking.slot
    subject = booking.subject
    return f"{slot.day_of_week} {slot.start_time}-{slot.end_time} ({subject.code})"

@bp.route('/api/faculty/exchange-request', methods=['POST'])
@login_required
def faculty_submit_exchange_request():
    if current_user.role != 'faculty':
        return jsonify({'error': 'Faculty access required'}), 403
    
    data = request.get_json()
    
    try:
        # Verify both slot bookings exist and one belongs to current faculty
        my_slot = SlotBooking.query.filter_by(
            id=data['slot_booking_id'],
            faculty_id=current_user.id
        ).first()
        
        their_slot = SlotBooking.query.get(data['requested_slot_booking_id'])
        
        if not my_slot:
            return jsonify({'error': 'Invalid slot booking or not authorized'}), 400
        
        if not their_slot:
            return jsonify({'error': 'Requested slot booking not found'}), 400
        
        if their_slot.faculty_id != data['requested_faculty_id']:
            return jsonify({'error': 'Slot booking does not belong to selected faculty'}), 400
        
        exchange_request = ExchangeRequest(
            id=str(uuid.uuid4()),
            requester_faculty_id=current_user.id,
            requested_faculty_id=data['requested_faculty_id'],
            slot_booking_id=data['slot_booking_id'],
            requested_slot_booking_id=data['requested_slot_booking_id'],
            reason=data['reason'],
            status='pending'
        )
        
        db.session.add(exchange_request)
        db.session.commit()
        
        return jsonify({'success': True, 'id': exchange_request.id})
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@bp.route('/api/faculty/exchange-request/<request_id>', methods=['DELETE'])
@login_required
def faculty_cancel_exchange_request(request_id):
    if current_user.role != 'faculty':
        return jsonify({'error': 'Faculty access required'}), 403
    
    try:
        exchange_request = ExchangeRequest.query.filter_by(
            id=request_id,
            requester_faculty_id=current_user.id,
            status='pending'
        ).first()
        
        if not exchange_request:
            return jsonify({'error': 'Exchange request not found, not authorized, or cannot be cancelled'}), 404
        
        db.session.delete(exchange_request)
        db.session.commit()
        
        return jsonify({'success': True})
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@bp.route('/api/faculty/exchange-request/<request_id>/approve', methods=['POST'])
@login_required
def faculty_approve_exchange_request(request_id):
    if current_user.role != 'faculty':
        return jsonify({'error': 'Faculty access required'}), 403
    
    try:
        # Verify this request is for current faculty
        exchange_request = ExchangeRequest.query.filter_by(
            id=request_id,
            requested_faculty_id=current_user.id,
            status='pending'
        ).first()
        
        if not exchange_request:
            return jsonify({'error': 'Exchange request not found or not authorized'}), 404
        
        # Get the slot bookings
        requester_slot = SlotBooking.query.get(exchange_request.slot_booking_id)
        my_slot = SlotBooking.query.get(exchange_request.requested_slot_booking_id)
        
        if not requester_slot or not my_slot:
            return jsonify({'error': 'Slot bookings not found'}), 404
        
        # Perform the exchange by swapping faculty_id
        requester_slot.faculty_id, my_slot.faculty_id = my_slot.faculty_id, requester_slot.faculty_id
        
        # Mark the exchange request as approved
        exchange_request.status = 'approved'
        
        db.session.commit()
        
        return jsonify({'success': True, 'message': 'Slots exchanged successfully'})
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@bp.route('/api/faculty/exchange-request/<request_id>/reject', methods=['POST'])
@login_required
def faculty_reject_exchange_request(request_id):
    if current_user.role != 'faculty':
        return jsonify({'error': 'Faculty access required'}), 403
    
    try:
        exchange_request = ExchangeRequest.query.filter_by(
            id=request_id,
            requested_faculty_id=current_user.id,
            status='pending'
        ).first()
        
        if not exchange_request:
            return jsonify({'error': 'Exchange request not found or not authorized'}), 404
        
        exchange_request.status = 'rejected'
        db.session.commit()
        
        return jsonify({'success': True})
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500
 

@bp.route('/api/faculty/stats')
@login_required
def faculty_stats():
    """Get faculty dashboard statistics"""
    if current_user.role != 'faculty':
        return jsonify({'error': 'Faculty access required'}), 403
    
    try:
        # Get assignments count
        assignments_count = FacultyAssignment.query.filter_by(faculty_id=current_user.id).count()
        
        # Get total weekly hours
        assignments = FacultyAssignment.query.filter_by(faculty_id=current_user.id).all()
        weekly_hours = sum(a.classes_per_week * a.duration_hours for a in assignments)
        
        # Get booked slots count (only current faculty's)
        booked_slots = SlotBooking.query.filter_by(faculty_id=current_user.id).count()
        
        # Get pending leave requests
        pending_leaves = LeaveRequest.query.filter_by(
            faculty_id=current_user.id,
            status='pending'
        ).count()
        
        return jsonify({
            'assignments_count': assignments_count,
            'weekly_hours': weekly_hours,
            'booked_slots': booked_slots,
            'pending_leaves': pending_leaves,
            'workload_percentage': min(100, (weekly_hours / 25) * 100)
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500