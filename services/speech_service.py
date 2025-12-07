import speech_recognition as sr
from gtts import gTTS
import os
from datetime import datetime

class SpeechService:
    def __init__(self):
        self.recognizer = sr.Recognizer()
        self.recognizer.energy_threshold = 4000
        self.recognizer.dynamic_energy_threshold = True
        
        self.languages = {
            'hindi': 'hi-IN',
            'telugu': 'te-IN',
            'tamil': 'ta-IN',
            'english': 'en-IN'
        }
    
    def transcribe_audio(self, audio_file_path, language='hindi'):
        """Convert speech to text"""
        lang_code = self.languages.get(language, 'hi-IN')
        
        try:
            with sr.AudioFile(audio_file_path) as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                audio = self.recognizer.record(source)
                text = self.recognizer.recognize_google(audio, language=lang_code)
                
                return {
                    "success": True,
                    "text": text,
                    "language": language,
                    "confidence": 0.9
                }
        except sr.UnknownValueError:
            return {"success": False, "error": "आवाज़ समझ नहीं आई"}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def text_to_speech(self, text, language='hindi', output_folder='static/uploads'):
        """Convert text to speech"""
        lang_map = {'hindi': 'hi', 'telugu': 'te', 'tamil': 'ta', 'english': 'en'}
        lang_code = lang_map.get(language, 'hi')
        
        try:
            os.makedirs(output_folder, exist_ok=True)
            filename = f"response_{datetime.now().timestamp()}.mp3"
            filepath = os.path.join(output_folder, filename)
            
            tts = gTTS(text=text, lang=lang_code, slow=False)
            tts.save(filepath)
            
            return {
                "success": True,
                "file": filename,
                "path": filepath,
                "url": f"/static/uploads/{filename}"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    