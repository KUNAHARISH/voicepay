from flask import Flask, render_template, request, jsonify, send_from_directory
from flask_cors import CORS
import os
from dotenv import load_dotenv
from datetime import datetime

load_dotenv()

app = Flask(__name__)
CORS(app)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'voicebank-secret')
app.config['UPLOAD_FOLDER'] = os.getenv('UPLOAD_FOLDER', 'static/uploads')
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB

# Import routes
from routes.banking_routes import banking_bp
from routes.auth_routes import auth_bp
from routes.voice_routes import voice_bp

# Register blueprints
app.register_blueprint(banking_bp, url_prefix='/api/banking')
app.register_blueprint(auth_bp, url_prefix='/api/auth')
app.register_blueprint(voice_bp, url_prefix='/api/voice')

@app.route('/')
def index():
    return jsonify({
        "project": "VoiceBank - Banking for the Illiterate",
        "developer": "Kuna Harish",
        "college": "Sri Sivani Engineering College",
        "version": "2.0",
        "features": [
            "Voice-activated banking",
            "Face authentication",
            "Multi-language support (Hindi, Telugu, Tamil, English)",
            "Auto language detection",
            "Razorpay integration"
        ],
        "endpoints": {
            "voice_interface": "GET /voice",
            "voice_command": "POST /api/voice/voice-command",
            "register_face": "POST /api/voice/register-face",
            "verify_face": "POST /api/voice/verify-face"
        }
    })

@app.route('/voice')
def voice_interface():
    """Voice banking interface"""
    return render_template('voice_interface.html')

@app.route('/static/audio/<filename>')
def serve_audio(filename):
    """Serve audio files"""
    return send_from_directory('static/audio', filename)

@app.route('/static/uploads/<filename>')
def uploaded_file(filename):
    """Serve uploaded files"""
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

if __name__ == '__main__':
    # Create necessary folders
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    os.makedirs('static/audio', exist_ok=True)
    os.makedirs('static/face_data', exist_ok=True)
    
    print("\n" + "="*70)
    print("VoiceBank API v2.0 - Voice-Activated Banking")
    print("="*70)
    print("Server: http://localhost:5000")
    print("Voice Interface: http://localhost:5000/voice")
    print("API Docs: http://localhost:5000/")
    print("="*70)
    print("Features:")
    print("  - Voice-activated banking")
    print("  - Face authentication")
    print("  - Multi-language (Hindi, Telugu, Tamil, English)")
    print("  - Auto language detection")
    print("  - Razorpay integration")
    print("="*70)
    print("\nVoiceBank is ready! Press CTRL+C to stop.\n")
    
    app.run(debug=True, host='0.0.0.0', port=5000)
