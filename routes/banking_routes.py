from flask import Blueprint, request, jsonify, send_from_directory
from services.banking_service import BankingService
from services.speech_service import SpeechService
from services.nlp_service import NLPService
import os
from datetime import datetime

banking_bp = Blueprint('banking', __name__)
banking_service = BankingService()
speech_service = SpeechService()
nlp_service = NLPService()

@banking_bp.route('/balance', methods=['POST'])
def check_balance():
    """Check account balance via voice"""
    data = request.json
    user_id = data.get('user_id', 'USER001')
    language = data.get('language', 'hindi')
    
    result = banking_service.get_balance(user_id)
    
    if result['success']:
        response_text = f"नमस्ते {result['name']}, आपका खाता शेष {result['balance']} रुपये है। खाता नंबर {result['account_number']}"
        audio = speech_service.text_to_speech(response_text, language)
        
        return jsonify({
            "success": True,
            "balance": result['balance'],
            "account_number": result['account_number'],
            "name": result['name'],
            "audio_url": audio.get('url'),
            "text": response_text
        })
    
    return jsonify(result), 400

@banking_bp.route('/transfer', methods=['POST'])
def transfer():
    """Transfer money using Razorpay"""
    data = request.json
    user_id = data.get('user_id', 'USER001')
    to_account = data.get('to_account')
    amount = data.get('amount')
    language = data.get('language', 'hindi')
    
    if not to_account or not amount:
        error_text = "खाता नंबर और राशि आवश्यक है"
        audio = speech_service.text_to_speech(error_text, language)
        return jsonify({
            "success": False, 
            "error": error_text,
            "audio_url": audio.get('url')
        }), 400
    
    result = banking_service.transfer_money(user_id, to_account, amount)
    
    if result['success']:
        response_text = f"{amount} रुपये {to_account} को सफलतापूर्वक भेजे गए। आपका नया शेष {result['new_balance']} रुपये है। लेनदेन आईडी {result['transaction_id']}"
        audio = speech_service.text_to_speech(response_text, language)
        
        return jsonify({
            "success": True,
            "transaction_id": result['transaction_id'],
            "razorpay_order_id": result.get('razorpay_order_id'),
            "new_balance": result['new_balance'],
            "amount": amount,
            "to_account": to_account,
            "audio_url": audio.get('url'),
            "text": response_text
        })
    
    error_audio = speech_service.text_to_speech(result['error'], language)
    return jsonify({
        "success": False,
        "error": result['error'],
        "audio_url": error_audio.get('url')
    }), 400

@banking_bp.route('/pay-bill', methods=['POST'])
def pay_bill():
    """Pay utility bill using Razorpay payment link"""
    data = request.json
    user_id = data.get('user_id', 'USER001')
    bill_type = data.get('bill_type')
    amount = data.get('amount')
    bill_number = data.get('bill_number', '')
    language = data.get('language', 'hindi')
    
    if not bill_type or not amount:
        error_text = "बिल प्रकार और राशि आवश्यक है"
        audio = speech_service.text_to_speech(error_text, language)
        return jsonify({
            "success": False,
            "error": error_text,
            "audio_url": audio.get('url')
        }), 400
    
    result = banking_service.pay_bill(user_id, bill_type, amount, bill_number)
    
    if result['success']:
        response_text = f"{bill_type} बिल का {amount} रुपये का भुगतान सफल रहा। नया शेष {result['new_balance']} रुपये है। लेनदेन आईडी {result['transaction_id']}"
        audio = speech_service.text_to_speech(response_text, language)
        
        return jsonify({
            "success": True,
            "transaction_id": result['transaction_id'],
            "payment_link": result.get('payment_link'),
            "new_balance": result['new_balance'],
            "bill_type": bill_type,
            "amount": amount,
            "audio_url": audio.get('url'),
            "text": response_text
        })
    
    error_audio = speech_service.text_to_speech(result['error'], language)
    return jsonify({
        "success": False,
        "error": result['error'],
        "audio_url": error_audio.get('url')
    }), 400

@banking_bp.route('/transactions/<user_id>', methods=['GET'])
def get_transactions(user_id):
    """Get transaction history"""
    limit = request.args.get('limit', 10, type=int)
    result = banking_service.get_transactions(user_id, limit)
    return jsonify(result)

@banking_bp.route('/voice-command', methods=['POST'])
def voice_command():
    """Process voice command using NLP"""
    if 'audio' not in request.files:
        return jsonify({"success": False, "error": "No audio file provided"}), 400
    
    audio_file = request.files['audio']
    user_id = request.form.get('user_id', 'USER001')
    language = request.form.get('language', 'hindi')
    
    # Save audio temporarily
    audio_path = os.path.join('static/uploads', f'voice_{user_id}_{datetime.now().timestamp()}.wav')
    audio_file.save(audio_path)
    
    # Transcribe
    transcription = speech_service.transcribe_audio(audio_path, language)
    
    if not transcription['success']:
        return jsonify(transcription), 400
    
    # Parse command
    command = nlp_service.parse_command(transcription['text'])
    
    # Execute based on intent
    response_text = "मुझे समझ नहीं आया। कृपया फिर से बोलें"
    result = {"success": False}
    
    if command['intent'] == 'check_balance':
        result = banking_service.get_balance(user_id)
        if result['success']:
            response_text = f"आपका खाता शेष {result['balance']} रुपये है"
    
    elif command['intent'] == 'transfer' and command['amount'] and command['account_number']:
        result = banking_service.transfer_money(user_id, command['account_number'], command['amount'])
        if result['success']:
            response_text = f"{command['amount']} रुपये सफलतापूर्वक भेजे गए"
        else:
            response_text = result['error']
    
    elif command['intent'] == 'pay_bill' and command['amount']:
        result = banking_service.pay_bill(user_id, command['bill_type'], command['amount'])
        if result['success']:
            response_text = f"{command['bill_type']} बिल का भुगतान सफल रहा"
        else:
            response_text = result['error']
    
    # Convert to speech
    audio = speech_service.text_to_speech(response_text, language)
    
    # Cleanup
    if os.path.exists(audio_path):
        os.remove(audio_path)
    
    return jsonify({
        "success": result.get('success', False),
        "transcription": transcription['text'],
        "intent": command['intent'],
        "response_text": response_text,
        "audio_url": audio.get('url'),
        "command_data": command,
        "result": result
    })

@banking_bp.route('/user/<user_id>', methods=['GET'])
def get_user_info(user_id):
    """Get user account information"""
    result = banking_service.get_user_info(user_id)
    return jsonify(result)
                 