import pyttsx3
import requests
import json
import time
import sys

# Try to import speech recognition
try:
    import speech_recognition as sr
    HAS_SPEECH_RECOGNITION = True
except ImportError:
    print("SpeechRecognition module not found. Using text input only.")
    HAS_SPEECH_RECOGNITION = False

class PersonalAssistant:
    def __init__(self, api_key):
        self.api_key = api_key
        self.tts_engine = pyttsx3.init()
        
        # Set voice properties
        voices = self.tts_engine.getProperty('voices')
        self.tts_engine.setProperty('rate', 150)  # Speed of speech
        
        # Set up speech recognition if available
        self.has_speech = HAS_SPEECH_RECOGNITION
        if self.has_speech:
            try:
                self.recognizer = sr.Recognizer()
                self.microphone = sr.Microphone()
                print("Microphone input enabled.")
            except Exception as e:
                print(f"Microphone initialization failed: {e}")
                self.has_speech = False
        
        # OpenRouter API details
        self.api_url = "url"
        self.model = "deepseek/deepseek-chat-v1"
        
        print("Assistant initialized. Type 'hello' or say it to start!")
    
    def listen(self):
        """Listen for audio input and convert to text"""
        if not self.has_speech:
            return input("You (type): ")
            
        with self.microphone as source:
            print("Listening...")
            self.recognizer.adjust_for_ambient_noise(source)
            try:
                audio = self.recognizer.listen(source, timeout=5)
            except sr.WaitTimeoutError:
                print("No speech detected.")
                return ""
        
        try:
            print("Recognizing...")
            text = self.recognizer.recognize_google(audio)
            print(f"You said: {text}")
            return text.lower()
        except sr.UnknownValueError:
            print("Sorry, I didn't understand that.")
            return ""
        except sr.RequestError:
            print("Could not request results from speech recognition service.")
            return ""
    
    def speak(self, text):
        """Convert text to speech"""
        print(f"Assistant: {text}")
        self.tts_engine.say(text)
        self.tts_engine.runAndWait()
    
    def get_llm_response(self, prompt):
        """Get response from LLM via OpenRouter API"""
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        # System prompt to guide the model's behavior
        system_prompt = (
            "You are a helpful personal assistant named Jarvis. "
            "You can speak both English and Hindi. "
            "Respond in the same language the user speaks to you in. "
            "Keep your responses concise and natural for speech. "
            "Be friendly and helpful."
        )
        
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt}
            ],
            "temperature": 0.7
        }
        
        try:
            response = requests.post(self.api_url, headers=headers, json=payload)
            response.raise_for_status()
            result = response.json()
            return result['choices'][0]['message']['content']
        except Exception as e:
            return f"Sorry, I encountered an error: {str(e)}"
    
    def run(self):
        """Main loop for the assistant"""
        while True:
            # Listen for wake word
            print("\nSay or type 'hello', 'hi', 'नमस्ते', or 'exit' to quit...")
            text = self.listen()
            
            if not text:
                continue
                
            if "exit" in text or "quit" in text or "बाहर" in text:
                self.speak("Goodbye!")
                break
                
            if "hello" in text or "hi" in text or "नमस्ते" in text or "हैलो" in text:
                self.speak("Hello! How can I help you?")
                
                # Get user request
                request = self.listen()
                if not request:
                    continue
                
                # Get response from LLM
                response = self.get_llm_response(request)
                
                # Speak the response
                self.speak(response)
            else:
                # If user didn't say hello but said something else
                response = self.get_llm_response(text)
                self.speak(response)

# Main execution
if __name__ == "__main__":
    # Replace with your actual OpenRouter API key
    API_KEY = "key"
    API_URL = "url"

    assistant = PersonalAssistant(API_KEY)
    
    try:
        assistant.run()
    except KeyboardInterrupt:
        print("\nGoodbye!")
    except Exception as e:
        print(f"An error occurred: {e}")