from flask import Blueprint, render_template, request, jsonify, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import check_password_hash
from app.models import User

bp = Blueprint('auth', __name__)

@bp.route('/')
def index():
    if current_user.is_authenticated:
        if current_user.role == 'admin':
            return redirect(url_for('admin.admin_dashboard'))
        else:
            return redirect(url_for('faculty.faculty_dashboard'))
    return redirect(url_for('auth.login'))

@bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        data = request.get_json()
        email = data.get('email')
        password = data.get('password')
        
        user = User.query.filter_by(email=email).first()
        
        if user and check_password_hash(user.password_hash, password):
            login_user(user, remember=True)
            
            return jsonify({
                'success': True,
                'role': user.role,
                'redirect': '/admin/' if user.role == 'admin' else '/faculty/'
            })
        else:
            return jsonify({'error': 'Invalid credentials'}), 401
    
    return render_template('login.html')

@bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out successfully.', 'success')
    return redirect(url_for('auth.login'))

# Health check endpoint
@bp.route('/health')
def health_check():
    return jsonify({'status': 'ok', 'message': 'Application is running'})

# API endpoint to check authentication status
@bp.route('/api/auth/status')
def auth_status():
    if current_user.is_authenticated:
        return jsonify({
            'authenticated': True,
            'user_id': current_user.id,
            'role': current_user.role,
            'name': current_user.name,
            'email': current_user.email
        })
    else:
        return jsonify({'authenticated': False}), 401