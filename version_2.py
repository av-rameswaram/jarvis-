# api and voice working fine here .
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
        
        
        # Set voice properties - FIXED VOICE SELECTION
        voices = self.tts_engine.getProperty('voices')
        
        # Print all available voices for debugging
        print("Available voices on your system:")
        for i, voice in enumerate(voices):
            print(f"{i}: {voice.name}")
        
        # Find and set a male voice - IMPROVED LOGIC
        male_voice_found = False
        for voice in voices:
            # Better logic to identify male voices
            voice_name_lower = voice.name.lower()
            # Look for male voice indicators
            if ('male' in voice_name_lower or 
                'david' in voice_name_lower or 
                'microsoft david' in voice_name_lower or
                'zira' not in voice_name_lower and 'hazel' not in voice_name_lower):
                self.tts_engine.setProperty('voice', voice.id)
                print(f"Using MALE voice: {voice.name}")
                male_voice_found = True
                break
        
        # If no specific male voice found, try to avoid female voices
        if not male_voice_found and voices:
            for voice in voices:
                voice_name_lower = voice.name.lower()
                # Avoid known female voices
                if ('female' not in voice_name_lower and 
                    'zira' not in voice_name_lower and 
                    'hazel' not in voice_name_lower):
                    self.tts_engine.setProperty('voice', voice.id)
                    print(f"Using alternative voice: {voice.name}")
                    male_voice_found = True
                    break
        
        # If still no voice found, use the first available
        if not male_voice_found and voices:
            self.tts_engine.setProperty('voice', voices[0].id)
            print(f"Using default voice: {voices[0].name}")
        
        self.tts_engine.setProperty('rate', 280)  # Slightly slower rate
        self.tts_engine.setProperty('volume', 0.9)  # Volume (0.0 to 1.0)
        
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
        self.model = "deepseek/deepseek-chat"
        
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
        try:
            self.tts_engine.say(text)
            self.tts_engine.runAndWait()
        except Exception as e:
            print(f"TTS Error: {e}")
    
    def get_llm_response(self, prompt):
        """Get response from LLM via OpenRouter API"""
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "http://localhost:3000",
            "X-Title": "Personal Assistant"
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
            print(f"Sending request to: {self.api_url}")
            print(f"Using model: {self.model}")
            
            response = requests.post(self.api_url, headers=headers, json=payload)
            
            # Debug: Print the response status and text
            print(f"Response Status: {response.status_code}")
            if response.status_code != 200:
                print(f"Error: {response.text}")
            
            response.raise_for_status()
            result = response.json()
            return result['choices'][0]['message']['content']
        except Exception as e:
            print(f"Full error: {e}")
            return f"Sorry, I encountered an error: {str(e)}"
    
    def run(self):
        """Main loop for the assistant"""
        self.speak("Hello Akshay Sir, I am your personal assistant.")
        
        while True:
            # Listen for user input
            print("\nSay something")
            user_input = self.listen()
            
            if not user_input:
                continue  # Go back to listening if no speech was detected
                
            # Handle the exit command first
            if "exit" in user_input or "quit" in user_input or "बाहर" in user_input:
                self.speak("Goodbye!")
                break
                
            # The program will always treat the user's input as a request
            # You don't need a wake word to trigger the API call.
            
            # Get response from LLM
            response = self.get_llm_response(user_input)
            time.sleep(1)
            a = "I got the response:"
            # Speak the response
            bc = pyttsx3.init()
            bc.say(a)
            bc.say(response)
            bc.runAndWait()

            # Print the response to the terminal for viewing
            print("Response:", response)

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