from app import db, login_manager
from flask_login import UserMixin
from datetime import datetime
import uuid

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(user_id)

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    role = db.Column(db.String(20), nullable=False)  # 'admin' or 'faculty'
    department = db.Column(db.String(50), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships with explicit foreign_keys to avoid ambiguity
    faculty_assignments = db.relationship('FacultyAssignment', 
                                        foreign_keys='FacultyAssignment.faculty_id', 
                                        backref='faculty', 
                                        lazy='dynamic')
    assigned_by_assignments = db.relationship('FacultyAssignment', 
                                            foreign_keys='FacultyAssignment.assigned_by', 
                                            backref='assigned_by_user', 
                                            lazy='dynamic')
    
    slot_bookings = db.relationship('SlotBooking', 
                                  foreign_keys='SlotBooking.faculty_id',
                                  backref='faculty', 
                                  lazy='dynamic')
    
    leave_requests = db.relationship('LeaveRequest', 
                                   foreign_keys='LeaveRequest.faculty_id',
                                   backref='faculty', 
                                   lazy='dynamic')
    substitute_requests = db.relationship('LeaveRequest', 
                                        foreign_keys='LeaveRequest.substitute_faculty_id',
                                        backref='substitute_faculty', 
                                        lazy='dynamic')
    
    exchange_requests_sent = db.relationship('ExchangeRequest', 
                                           foreign_keys='ExchangeRequest.requester_faculty_id', 
                                           backref='requester_faculty', 
                                           lazy='dynamic')
    exchange_requests_received = db.relationship('ExchangeRequest', 
                                               foreign_keys='ExchangeRequest.requested_faculty_id', 
                                               backref='requested_faculty', 
                                               lazy='dynamic')
    
    def __repr__(self):
        return f'<User {self.name}>'

class Class(db.Model):
    __tablename__ = 'classes'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = db.Column(db.String(50), nullable=False)
    department = db.Column(db.String(50), nullable=False)
    semester = db.Column(db.Integer, nullable=False)
    academic_year = db.Column(db.String(10), default='2024-25')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    faculty_assignments = db.relationship('FacultyAssignment', backref='class_', lazy='dynamic')
    slot_bookings = db.relationship('SlotBooking', backref='class_', lazy='dynamic')
    
    def __repr__(self):
        return f'<Class {self.name}>'

class Subject(db.Model):
    __tablename__ = 'subjects'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = db.Column(db.String(100), nullable=False)
    code = db.Column(db.String(20), unique=True, nullable=False)
    department = db.Column(db.String(50), nullable=False)
    semester = db.Column(db.Integer, nullable=False)
    type = db.Column(db.String(20), nullable=False)  # 'theory' or 'lab'
    credits = db.Column(db.Integer, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    faculty_assignments = db.relationship('FacultyAssignment', backref='subject', lazy='dynamic')
    slot_bookings = db.relationship('SlotBooking', backref='subject', lazy='dynamic')
    
    def __repr__(self):
        return f'<Subject {self.code} - {self.name}>'

class Slot(db.Model):
    __tablename__ = 'slots'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    period = db.Column(db.Integer, nullable=False)
    start_time = db.Column(db.String(10), nullable=False)
    end_time = db.Column(db.String(10), nullable=False)
    day_of_week = db.Column(db.String(10), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    slot_bookings = db.relationship('SlotBooking', backref='slot', lazy='dynamic')
    
    def __repr__(self):
        return f'<Slot {self.day_of_week} {self.start_time}-{self.end_time}>'

class FacultyAssignment(db.Model):
    __tablename__ = 'faculty_assignments'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    faculty_id = db.Column(db.String(36), db.ForeignKey('users.id'), nullable=False)
    assigned_by = db.Column(db.String(36), db.ForeignKey('users.id'), nullable=False)
    class_id = db.Column(db.String(36), db.ForeignKey('classes.id'), nullable=False)
    subject_id = db.Column(db.String(36), db.ForeignKey('subjects.id'), nullable=False)
    classes_per_week = db.Column(db.Integer, nullable=False)
    duration_hours = db.Column(db.Integer, default=1)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<FacultyAssignment {self.faculty.name} - {self.subject.code}>'

class SlotBooking(db.Model):
    __tablename__ = 'slot_bookings'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    faculty_id = db.Column(db.String(36), db.ForeignKey('users.id'), nullable=False)
    class_id = db.Column(db.String(36), db.ForeignKey('classes.id'), nullable=False)
    subject_id = db.Column(db.String(36), db.ForeignKey('subjects.id'), nullable=False)
    booking_date = db.Column(db.Date, nullable=False)
    slot_id = db.Column(db.String(36), db.ForeignKey('slots.id'), nullable=False)
    room_number = db.Column(db.String(20))
    status = db.Column(db.String(20), default='confirmed')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    leave_requests = db.relationship('LeaveRequest', 
                                   foreign_keys='LeaveRequest.slot_id',
                                   backref='slot_booking', 
                                   lazy='dynamic')
    
    # Exchange request relationships with explicit foreign keys
    exchange_requests_my_slot = db.relationship('ExchangeRequest', 
                                              foreign_keys='ExchangeRequest.slot_booking_id',
                                              backref='my_slot_booking', 
                                              lazy='dynamic')
    exchange_requests_their_slot = db.relationship('ExchangeRequest', 
                                                 foreign_keys='ExchangeRequest.requested_slot_booking_id',
                                                 backref='their_slot_booking', 
                                                 lazy='dynamic')
    
    def __repr__(self):
        return f'<SlotBooking {self.faculty.name} - {self.subject.code}>'

class LeaveRequest(db.Model):
    __tablename__ = 'leave_requests'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    faculty_id = db.Column(db.String(36), db.ForeignKey('users.id'), nullable=False)
    substitute_faculty_id = db.Column(db.String(36), db.ForeignKey('users.id'), nullable=True)
    leave_date = db.Column(db.Date, nullable=False)
    slot_id = db.Column(db.String(36), db.ForeignKey('slot_bookings.id'), nullable=False)
    reason = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(20), default='pending')  # 'pending', 'approved', 'rejected'
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<LeaveRequest {self.faculty.name} - {self.leave_date}>'

class ExchangeRequest(db.Model):
    __tablename__ = 'exchange_requests'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    requester_faculty_id = db.Column(db.String(36), db.ForeignKey('users.id'), nullable=False)
    requested_faculty_id = db.Column(db.String(36), db.ForeignKey('users.id'), nullable=False)
    slot_booking_id = db.Column(db.String(36), db.ForeignKey('slot_bookings.id'), nullable=False)
    requested_slot_booking_id = db.Column(db.String(36), db.ForeignKey('slot_bookings.id'), nullable=False)
    reason = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(20), default='pending')  # 'pending', 'approved', 'rejected'
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<ExchangeRequest {self.requester_faculty.name} -> {self.requested_faculty.name}>'

# Create indexes for better performance
db.Index('idx_users_email', User.email)
db.Index('idx_users_role', User.role)
db.Index('idx_subjects_code', Subject.code)
db.Index('idx_slot_bookings_faculty', SlotBooking.faculty_id)
db.Index('idx_slot_bookings_date', SlotBooking.booking_date)
db.Index('idx_leave_requests_faculty', LeaveRequest.faculty_id)
db.Index('idx_leave_requests_status', LeaveRequest.status)
db.Index('idx_exchange_requests_requester', ExchangeRequest.requester_faculty_id)
db.Index('idx_exchange_requests_requested', ExchangeRequest.requested_faculty_id)
db.Index('idx_exchange_requests_status', ExchangeRequest.status)