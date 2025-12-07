from flask import Blueprint, request, jsonify
from services.voice_assistant import VoiceAssistant
from services.face_auth_service import FaceAuthService
import os
from datetime import datetime

voice_bp = Blueprint('voice', __name__)
voice_assistant = VoiceAssistant()
face_auth = FaceAuthService()

@voice_bp.route('/register-face', methods=['POST'])
def register_face():
    """Register user face for authentication"""
    data = request.json
    user_id = data.get('user_id')
    
    if not user_id:
        return jsonify({"success": False, "error": "User ID required"}), 400
    
    result = face_auth.capture_face(user_id)
    return jsonify(result)

@voice_bp.route('/verify-face', methods=['POST'])
def verify_face():
    """Verify user face"""
    data = request.json
    user_id = data.get('user_id')
    
    if not user_id:
        return jsonify({"success": False, "error": "User ID required"}), 400
    
    result = face_auth.verify_face(user_id)
    return jsonify(result)

@voice_bp.route('/voice-command', methods=['POST'])
def voice_command():
    """Process voice command with face authentication"""
    
    # Get user_id from form or JSON
    user_id = request.form.get('user_id') or request.json.get('user_id', 'USER001')
    preferred_language = request.form.get('language') or request.json.get('language', 'hi')
    require_face_auth = request.form.get('require_face_auth', 'false').lower() == 'true'
    
    # Step 1: Face Authentication (if required)
    if require_face_auth:
        face_result = face_auth.verify_face(user_id)
        if not face_result.get('verified', False):
            return jsonify({
                "success": False,
                "error": "Face verification failed",
                "message": "चेहरा सत्यापन विफल रहा"
            }), 401
    
    # Step 2: Process voice command
    audio_file = None
    audio_path = None
    
    if 'audio' in request.files:
        audio_file = request.files['audio']
        audio_path = os.path.join('static/uploads', f'voice_{user_id}_{datetime.now().timestamp()}.wav')
        audio_file.save(audio_path)
    
    # Process the command
    result = voice_assistant.process_voice_command(user_id, audio_path, preferred_language)
    
    # Cleanup
    if audio_path and os.path.exists(audio_path):
        os.remove(audio_path)
    
    return jsonify(result)

@voice_bp.route('/speak', methods=['POST'])
def speak():
    """Convert text to speech in specified language"""
    data = request.json
    text = data.get('text')
    language = data.get('language', 'hi')
    
    if not text:
        return jsonify({"success": False, "error": "Text required"}), 400
    
    result = voice_assistant.speak_response(text, language)
    return jsonify(result)

@voice_bp.route('/listen', methods=['POST'])
def listen():
    """Listen to voice and transcribe"""
    data = request.json
    language = data.get('language', 'hi')
    
    if 'audio' in request.files:
        audio_file = request.files['audio']
        audio_path = os.path.join('static/uploads', f'temp_{datetime.now().timestamp()}.wav')
        audio_file.save(audio_path)
        
        result = voice_assistant.listen_to_voice(audio_path, language)
        
        if os.path.exists(audio_path):
            os.remove(audio_path)
        
        return jsonify(result)
    
    return jsonify({"success": False, "error": "No audio file provided"}), 400
