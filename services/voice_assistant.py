import speech_recognition as sr
from gtts import gTTS
import os
from datetime import datetime
from services.nlp_service import NLPService
from services.banking_service import BankingService
from langdetect import detect, LangDetectException
from pydub import AudioSegment

class VoiceAssistant:
    """
    Complete Voice Assistant for VoiceBank
    Handles voice recognition, language detection, and banking operations
    Developer: Kuna Harish
    """
    
    def __init__(self):
        self.recognizer = sr.Recognizer()
        self.recognizer.energy_threshold = 4000
        self.recognizer.dynamic_energy_threshold = True
        
        self.nlp = NLPService()
        self.banking = BankingService()
        
        # Language mapping for speech recognition and TTS
        self.language_map = {
            'hi': {'code': 'hi-IN', 'tts': 'hi', 'name': 'Hindi'},
            'te': {'code': 'te-IN', 'tts': 'te', 'name': 'Telugu'},
            'ta': {'code': 'ta-IN', 'tts': 'ta', 'name': 'Tamil'},
            'en': {'code': 'en-IN', 'tts': 'en', 'name': 'English'}
        }
        
        # Greetings in different languages
        self.greetings = {
            'hi': 'नमस्ते, मैं आपकी कैसे मदद कर सकता हूं?',
            'te': 'నమస్కారం, నేను మీకు ఎలా సహాయం చేయగలను?',
            'ta': 'வணக்கம், நான் உங்களுக்கு எப்படி உதவ முடியும்?',
            'en': 'Hello, how can I help you today?'
        }
    
    def convert_to_wav(self, audio_file_path):
        """
        Convert any audio format to WAV format for speech recognition
        """
        try:
            file_ext = os.path.splitext(audio_file_path)[1].lower()
            
            # If already WAV, return as is
            if file_ext == '.wav':
                return audio_file_path
            
            # Convert to WAV using pydub
            print(f"Converting {file_ext} to WAV...")
            audio = AudioSegment.from_file(audio_file_path)
            
            # Export as WAV with proper settings
            wav_path = audio_file_path.replace(file_ext, '.wav')
            audio.export(
                wav_path,
                format='wav',
                parameters=["-ar", "16000", "-ac", "1"]  # 16kHz, mono
            )
            
            print(f"Converted to: {wav_path}")
            return wav_path
            
        except Exception as e:
            print(f"Audio conversion error: {e}")
            return audio_file_path
    
    def detect_language(self, text):
        """
        Auto-detect language from transcribed text
        """
        try:
            lang = detect(text)
            
            # Map detected language to supported languages
            if lang in self.language_map:
                return lang
            
            # Default to Hindi if unsupported language
            return 'hi'
            
        except LangDetectException:
            # If detection fails, default to Hindi
            return 'hi'
    
    def listen_to_voice(self, audio_file_path=None, language='hi'):
        """
        Listen to voice command from audio file or microphone
        Returns transcribed text and detected language
        """
        try:
            if audio_file_path:
                # Convert to WAV format first
                wav_path = self.convert_to_wav(audio_file_path)
                
                # Read and transcribe WAV file
                with sr.AudioFile(wav_path) as source:
                    self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                    audio = self.recognizer.record(source)
                
                # Clean up converted file if different from original
                if wav_path != audio_file_path and os.path.exists(wav_path):
                    try:
                        os.remove(wav_path)
                    except:
                        pass
            else:
                # Record from microphone
                with sr.Microphone() as source:
                    print(f"Listening in {self.language_map[language]['name']}...")
                    self.recognizer.adjust_for_ambient_noise(source, duration=1)
                    audio = self.recognizer.listen(source, timeout=10, phrase_time_limit=15)
            
            # Transcribe using Google Speech Recognition (FREE)
            lang_code = self.language_map[language]['code']
            
            try:
                text = self.recognizer.recognize_google(audio, language=lang_code)
                print(f"Transcribed: {text}")
                
                # Auto-detect actual language spoken
                detected_lang = self.detect_language(text)
                
                return {
                    "success": True,
                    "text": text,
                    "detected_language": detected_lang,
                    "confidence": 0.9
                }
                
            except sr.UnknownValueError:
                return {
                    "success": False,
                    "error": "Could not understand audio",
                    "error_local": self.get_error_message(language, "not_understood")
                }
            except sr.RequestError as e:
                return {
                    "success": False,
                    "error": f"Speech recognition service error: {str(e)}",
                    "error_local": self.get_error_message(language, "error")
                }
                
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "error_local": self.get_error_message(language, "error")
            }
    
    def speak_response(self, text, language='hi'):
        """
        Convert text to speech in the detected language
        Returns audio file path
        """
        try:
            lang_code = self.language_map.get(language, {}).get('tts', 'hi')
            
            # Create audio directory
            os.makedirs('static/audio', exist_ok=True)
            
            # Generate unique filename
            filename = f"response_{datetime.now().timestamp()}.mp3"
            filepath = os.path.join('static/audio', filename)
            
            # Generate speech
            print(f"Generating speech in {self.language_map[language]['name']}...")
            tts = gTTS(text=text, lang=lang_code, slow=False)
            tts.save(filepath)
            
            return {
                "success": True,
                "file": filename,
                "path": filepath,
                "url": f"/static/audio/{filename}",
                "text": text
            }
            
        except Exception as e:
            print(f"TTS Error: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def process_voice_command(self, user_id, audio_file_path=None, preferred_language='hi'):
        """
        Main function to process complete voice banking command
        
        Flow:
        1. Listen to voice
        2. Detect language
        3. Parse command using NLP
        4. Execute banking operation
        5. Generate voice response in same language
        """
        
        print(f"\n{'='*60}")
        print(f"Processing voice command for user: {user_id}")
        print(f"Preferred language: {preferred_language}")
        print(f"{'='*60}\n")
        
        # Step 1: Listen to voice
        voice_input = self.listen_to_voice(audio_file_path, preferred_language)
        
        if not voice_input['success']:
            error_response = self.speak_response(
                voice_input['error_local'],
                preferred_language
            )
            return {
                "success": False,
                "error": voice_input['error'],
                "audio_url": error_response.get('url'),
                "text": voice_input['error_local']
            }
        
        # Step 2: Get detected language and spoken text
        detected_lang = voice_input['detected_language']
        spoken_text = voice_input['text']
        
        print(f"Detected Language: {self.language_map[detected_lang]['name']}")
        print(f"Spoken Text: {spoken_text}")
        
        # Step 3: Parse command using NLP
        command = self.nlp.parse_command(spoken_text)
        print(f"Detected Intent: {command['intent']}")
        
        # Step 4: Execute banking operation
        result = self.execute_command(user_id, command, detected_lang)
        
        # Step 5: Generate voice response in same language
        response_audio = self.speak_response(result['response_text'], detected_lang)
        
        print(f"\n{'='*60}")
        print(f"Command processed successfully!")
        print(f"Response: {result['response_text']}")
        print(f"{'='*60}\n")
        
        return {
            "success": result['success'],
            "transcription": spoken_text,
            "detected_language": self.language_map[detected_lang]['name'],
            "intent": command['intent'],
            "response_text": result['response_text'],
            "audio_url": response_audio.get('url'),
            "data": result.get('data', {})
        }
    
    def execute_command(self, user_id, command, language):
        """
        Execute banking command based on detected intent
        """
        intent = command['intent']
        
        # Check Balance
        if intent == 'check_balance':
            result = self.banking.get_balance(user_id)
            if result['success']:
                response = self.format_balance_response(result, language)
                return {
                    "success": True,
                    "response_text": response,
                    "data": result
                }
            else:
                return {
                    "success": False,
                    "response_text": result['error'],
                    "data": {}
                }
        
        # Transfer Money
        elif intent == 'transfer':
            if command['amount'] and command['account_number']:
                result = self.banking.transfer_money(
                    user_id,
                    command['account_number'],
                    command['amount']
                )
                if result['success']:
                    response = self.format_transfer_response(result, language)
                    return {
                        "success": True,
                        "response_text": response,
                        "data": result
                    }
                else:
                    return {
                        "success": False,
                        "response_text": result['error'],
                        "data": {}
                    }
            else:
                return {
                    "success": False,
                    "response_text": self.get_error_message(language, "missing_details"),
                    "data": {}
                }
        
        # Pay Bill
        elif intent == 'pay_bill':
            if command['amount']:
                result = self.banking.pay_bill(
                    user_id,
                    command['bill_type'],
                    command['amount']
                )
                if result['success']:
                    response = self.format_bill_response(result, language)
                    return {
                        "success": True,
                        "response_text": response,
                        "data": result
                    }
                else:
                    return {
                        "success": False,
                        "response_text": result['error'],
                        "data": {}
                    }
            else:
                return {
                    "success": False,
                    "response_text": self.get_error_message(language, "missing_amount"),
                    "data": {}
                }
        
        # Transaction History
        elif intent == 'transaction_history':
            result = self.banking.get_transactions(user_id)
            if result['success']:
                response = self.format_transaction_history(result, language)
                return {
                    "success": True,
                    "response_text": response,
                    "data": result
                }
            else:
                return {
                    "success": False,
                    "response_text": result['error'],
                    "data": {}
                }
        
        # Unknown command
        else:
            return {
                "success": False,
                "response_text": self.get_error_message(language, "unknown_command"),
                "data": {}
            }
    
    def format_balance_response(self, result, language):
        """Format balance check response in detected language"""
        responses = {
            'hi': f"आपका खाता शेष {result['balance']} रुपये है। खाता नंबर {result['account_number']}",
            'te': f"మీ ఖాతా బ్యాలెన్స్ {result['balance']} రూపాయలు. ఖాతా నంబర్ {result['account_number']}",
            'ta': f"உங்கள் கணக்கு இருப்பு {result['balance']} ரூபாய். கணக்கு எண் {result['account_number']}",
            'en': f"Your account balance is rupees {result['balance']}. Account number {result['account_number']}"
        }
        return responses.get(language, responses['hi'])
    
    def format_transfer_response(self, result, language):
        """Format money transfer response in detected language"""
        responses = {
            'hi': f"{result['amount']} रुपये सफलतापूर्वक भेजे गए। आपका नया शेष {result['new_balance']} रुपये है। लेनदेन आईडी {result['transaction_id']}",
            'te': f"{result['amount']} రూపాయలు విజయవంతంగా పంపబడ్డాయి. మీ కొత్త బ్యాలెన్స్ {result['new_balance']} రూపాయలు. లావాదేవీ ఐడి {result['transaction_id']}",
            'ta': f"{result['amount']} ரூபாய் வெற்றிகரமாக அனுப்பப்பட்டது. உங்கள் புதிய இருப்பு {result['new_balance']} ரூபாய். பரிவர்த்தனை ஐடி {result['transaction_id']}",
            'en': f"Rupees {result['amount']} transferred successfully. Your new balance is rupees {result['new_balance']}. Transaction ID {result['transaction_id']}"
        }
        return responses.get(language, responses['hi'])
    
    def format_bill_response(self, result, language):
        """Format bill payment response in detected language"""
        responses = {
            'hi': f"{result['bill_type']} बिल का {result['amount']} रुपये का भुगतान सफल रहा। नया शेष {result['new_balance']} रुपये है। लेनदेन आईडी {result['transaction_id']}",
            'te': f"{result['bill_type']} బిల్లు {result['amount']} రూపాయలు చెల్లింపు విజయవంతమైంది. కొత్త బ్యాలెన్స్ {result['new_balance']} రూపాయలు. లావాదేవీ ఐడి {result['transaction_id']}",
            'ta': f"{result['bill_type']} பில் {result['amount']} ரூபாய் செலுத்தப்பட்டது. புதிய இருப்பு {result['new_balance']} ரூபாய். பரிவர்த்தனை ஐடி {result['transaction_id']}",
            'en': f"{result['bill_type']} bill of rupees {result['amount']} paid successfully. New balance is rupees {result['new_balance']}. Transaction ID {result['transaction_id']}"
        }
        return responses.get(language, responses['hi'])
    
    def format_transaction_history(self, result, language):
        """Format transaction history response in detected language"""
        count = result['count']
        responses = {
            'hi': f"आपके पास {count} लेनदेन हैं। विवरण के लिए ऐप देखें।",
            'te': f"మీకు {count} లావాదేవీలు ఉన్నాయి. వివరాల కోసం యాప్ చూడండి.",
            'ta': f"உங்களிடம் {count} பரிவர்த்தனைகள் உள்ளன. விவரங்களுக்கு ஆப்ஸைப் பார்க்கவும்.",
            'en': f"You have {count} transactions. Please check the app for details."
        }
        return responses.get(language, responses['hi'])
    
    def get_error_message(self, language, error_type):
        """Get localized error messages"""
        messages = {
            'not_understood': {
                'hi': 'मुझे समझ नहीं आया। कृपया फिर से बोलें',
                'te': 'నాకు అర్థం కాలేదు. దయచేసి మళ్ళీ చెప్పండి',
                'ta': 'எனக்கு புரியவில்லை. தயவுசெய்து மீண்டும் சொல்லுங்கள்',
                'en': 'I could not understand. Please speak again'
            },
            'unknown_command': {
                'hi': 'यह कमांड समझ नहीं आई। कृपया बैलेंस चेक करो, पैसे भेजो, या बिल भरो बोलें',
                'te': 'ఈ కమాండ్ అర్థం కాలేదు. దయచేసి బ్యాలెన్స్ చెక్, డబ్బు పంపు, లేదా బిల్లు చెల్లించు అని చెప్పండి',
                'ta': 'இந்த கட்டளை புரியவில்லை. தயவுசெய்து பேலன்ஸ் செக், பணம் அனுப்பு, அல்லது பில் செலுத்து என்று சொல்லுங்கள்',
                'en': 'Command not understood. Please say check balance, send money, or pay bill'
            },
            'missing_details': {
                'hi': 'कृपया खाता नंबर और राशि बताएं',
                'te': 'దయచేసి ఖాతా నంబర్ మరియు మొత్తం చెప్పండి',
                'ta': 'தயவுசெய்து கணக்கு எண் மற்றும் தொகையைச் சொல்லுங்கள்',
                'en': 'Please provide account number and amount'
            },
            'missing_amount': {
                'hi': 'कृपया राशि बताएं',
                'te': 'దయచేసి మొత్తం చెప్పండి',
                'ta': 'தயவுசெய்து தொகையைச் சொல்லுங்கள்',
                'en': 'Please provide the amount'
            },
            'error': {
                'hi': 'कुछ गलत हो गया। कृपया फिर से प्रयास करें',
                'te': 'ఏదో తప్పు జరిగింది. దయచేసి మళ్ళీ ప్రయత్నించండి',
                'ta': 'ஏதோ தவறு நடந்தது. தயவுசெய்து மீண்டும் முயற்சிக்கவும்',
                'en': 'Something went wrong. Please try again'
            }
        }
        return messages.get(error_type, {}).get(language, messages[error_type]['hi'])
    
    def get_greeting(self, language='hi'):
        """Get greeting message in specified language"""
        return self.greetings.get(language, self.greetings['hi'])


# Example usage for testing
if __name__ == "__main__":
    """
    Test the VoiceAssistant
    Developer: Kuna Harish
    """
    assistant = VoiceAssistant()
    
    print("VoiceBank Voice Assistant Test")
    print("="*60)
    
    # Test greeting
    print(f"Hindi Greeting: {assistant.get_greeting('hi')}")
    print(f"Telugu Greeting: {assistant.get_greeting('te')}")
    print(f"Tamil Greeting: {assistant.get_greeting('ta')}")
    print(f"English Greeting: {assistant.get_greeting('en')}")
    
    print("\nVoice Assistant initialized successfully!")
    print("Ready to process voice banking commands.")

