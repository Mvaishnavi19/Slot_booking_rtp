from app import create_app, socketio

# Create the Flask app
app = create_app('development')

if __name__ == '__main__':
    print("🚀 Starting RTP (Real-time Timetable Project) Flask Application...")
    print("📱 Open http://localhost:5000 in your browser")
    print("🔧 Running in development mode with SocketIO support")
    print("📊 Database will be created automatically on first run")
    
    # Run with SocketIO support
    socketio.run(app, debug=True, host='127.0.0.1', port=5000)