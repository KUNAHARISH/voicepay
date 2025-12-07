from datetime import datetime
import os

def format_currency(amount):
    """Format amount in Indian rupee format"""
    return f"₹{amount:,.2f}"

def format_timestamp(timestamp):
    """Format ISO timestamp to readable format"""
    dt = datetime.fromisoformat(timestamp)
    return dt.strftime("%d %b %Y, %I:%M %p")

def clean_old_audio_files(folder='static/uploads', hours=24):
    """Delete audio files older than specified hours"""
    now = datetime.now()
    for filename in os.listdir(folder):
        filepath = os.path.join(folder, filename)
        if os.path.isfile(filepath):
            file_time = datetime.fromtimestamp(os.path.getmtime(filepath))
            if (now - file_time).total_seconds() > hours * 3600:
                os.remove(filepath)

def validate_phone(phone):
    """Validate Indian phone number"""
    if len(phone) == 10 and phone.isdigit():
        return True
    return False

def validate_account_number(account_number):
    """Validate bank account number"""
    if len(account_number) >= 9 and len(account_number) <= 18 and account_number.isdigit():
        return True
    return False

def validate_ifsc(ifsc):
    """Validate IFSC code"""
    if len(ifsc) == 11 and ifsc[:4].isalpha() and ifsc[4] == '0':
        return True
    return False
