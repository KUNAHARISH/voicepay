import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # Flask Config
    SECRET_KEY = os.getenv('SECRET_KEY', 'voicebank-dev-key')
    UPLOAD_FOLDER = os.getenv('UPLOAD_FOLDER', 'static/uploads')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB
    
    # Razorpay Config (Test Mode)
    RAZORPAY_KEY_ID = os.getenv('RAZORPAY_KEY_ID', 'rzp_test_key')
    RAZORPAY_KEY_SECRET = os.getenv('RAZORPAY_KEY_SECRET', 'test_secret')
    
    # Supported Languages
    LANGUAGES = {
        'hindi': {'code': 'hi-IN', 'tts': 'hi', 'name': 'हिंदी'},
        'telugu': {'code': 'te-IN', 'tts': 'te', 'name': 'తెలుగు'},
        'tamil': {'code': 'ta-IN', 'tts': 'ta', 'name': 'தமிழ்'},
        'english': {'code': 'en-IN', 'tts': 'en', 'name': 'English'}
    }
    
    DEFAULT_LANGUAGE = 'hindi'
    
    # Banking Config
    TRANSACTION_FEE = 0  # No fee for transfers
    MIN_BALANCE = 100  # Minimum balance in rupees
