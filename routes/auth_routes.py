from flask import Blueprint, request, jsonify

auth_bp = Blueprint('auth', __name__)

users_db = {
    "9876543210": {
        "user_id": "USER001",
        "name": "Kuna Harish",
        "phone": "9876543210",
        "pin": "1234"
    },
    "9876543211": {
        "user_id": "USER002",
        "name": "Test User",
        "phone": "9876543211",
        "pin": "5678"
    }
}

@auth_bp.route('/register', methods=['POST'])
def register():
    """Register new user"""
    data = request.json
    phone = data.get('phone')
    name = data.get('name')
    pin = data.get('pin')
    
    if not all([phone, name, pin]):
        return jsonify({
            "success": False,
            "error": "फोन, नाम और पिन आवश्यक है"
        }), 400
    
    if phone in users_db:
        return jsonify({
            "success": False,
            "error": "यह फोन नंबर पहले से पंजीकृत है"
        }), 400
    
    user_id = f"USER{len(users_db) + 1:03d}"
    users_db[phone] = {
        "user_id": user_id,
        "name": name,
        "phone": phone,
        "pin": pin
    }
    
    return jsonify({
        "success": True,
        "message": "पंजीकरण सफल (Registration successful)",
        "user_id": user_id,
        "name": name
    })

@auth_bp.route('/login', methods=['POST'])
def login():
    """Login user with phone and PIN"""
    data = request.json
    phone = data.get('phone')
    pin = data.get('pin')
    
    if not all([phone, pin]):
        return jsonify({
            "success": False,
            "error": "फोन और पिन आवश्यक है"
        }), 400
    
    user = users_db.get(phone)
    
    if not user:
        return jsonify({
            "success": False,
            "error": "उपयोगकर्ता नहीं मिला"
        }), 404
    
    if user['pin'] != pin:
        return jsonify({
            "success": False,
            "error": "गलत पिन"
        }), 401
    
    return jsonify({
        "success": True,
        "message": "लॉगिन सफल (Login successful)",
        "user_id": user['user_id'],
        "name": user['name'],
        "phone": user['phone']
    })

@auth_bp.route('/verify-phone', methods=['POST'])
def verify_phone():
    """Verify if phone number exists"""
    data = request.json
    phone = data.get('phone')
    
    if phone in users_db:
        return jsonify({
            "success": True,
            "exists": True,
            "message": "फोन नंबर पंजीकृत है"
        })
    
    return jsonify({
        "success": True,
        "exists": False,
        "message": "फोन नंबर पंजीकृत नहीं है"
    })
