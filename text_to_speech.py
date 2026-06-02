import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, filedialog
import pyttsx3
from gtts import gTTS
import os
import threading
import re
import tempfile
import time
import webbrowser
from pathlib import Path
import json

class TextToSpeechApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Advanced Text to Speech")
        self.root.geometry("1000x800")
        self.root.configure(bg="#f0f0f0")
        
        # Initialize default settings first
        self.default_emotion_settings = {
            'happy': {'rate': 150, 'volume': 1.0},
            'sad': {'rate': 130, 'volume': 0.8},
            'angry': {'rate': 170, 'volume': 1.0},
            'fear': {'rate': 140, 'volume': 0.9},
            'surprise': {'rate': 160, 'volume': 1.0},
            'neutral': {'rate': 150, 'volume': 1.0}
        }
        
        # Emotion keywords dictionary
        self.emotion_keywords = {
            'happy': ['happy', 'joy', 'excited', 'wonderful', 'great', 'amazing', 'fantastic', 'love', 'laugh', 'smile'],
            'sad': ['sad', 'depressed', 'unhappy', 'sorry', 'cry', 'tears', 'pain', 'hurt', 'sorrow', 'grief'],
            'angry': ['angry', 'mad', 'furious', 'rage', 'hate', 'annoyed', 'irritated', 'frustrated'],
            'fear': ['afraid', 'scared', 'fear', 'terrified', 'anxious', 'worried', 'nervous', 'panic'],
            'surprise': ['surprised', 'amazed', 'astonished', 'stunned', 'shocked', 'startled'],
            'neutral': ['okay', 'fine', 'normal', 'regular', 'usual', 'standard']
        }
        
        # Initialize TTS engine
        try:
            self.engine = pyttsx3.init()
            self.voices = self.engine.getProperty('voices')
        except Exception as e:
            messagebox.showerror("Error", f"Failed to initialize TTS engine: {str(e)}")
            self.voices = []
        
        # Load settings from file if exists
        self.settings_file = "tts_settings.json"
        self.load_settings()
        
        # Create GUI elements
        self.create_widgets()
        
        # Create temporary directory for audio files
        self.temp_dir = tempfile.mkdtemp()
        
        # Flag to track if speech is in progress
        self.speaking = False
        
        # Apply saved settings
        self.apply_saved_settings()
        
    def load_settings(self):
        try:
            if os.path.exists(self.settings_file):
                with open(self.settings_file, 'r') as f:
                    self.settings = json.load(f)
            else:
                self.settings = {
                    'emotion_settings': self.default_emotion_settings,
                    'last_voice': 0,
                    'last_output_dir': os.path.expanduser("~/Documents"),
                    'auto_save': True
                }
        except Exception as e:
            messagebox.showwarning("Warning", f"Failed to load settings: {str(e)}")
            self.settings = {
                'emotion_settings': self.default_emotion_settings,
                'last_voice': 0,
                'last_output_dir': os.path.expanduser("~/Documents"),
                'auto_save': True
            }
            
    def save_settings(self):
        try:
            with open(self.settings_file, 'w') as f:
                json.dump(self.settings, f, indent=4)
        except Exception as e:
            messagebox.showwarning("Warning", f"Failed to save settings: {str(e)}")
            
    def create_widgets(self):
        # Main frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Text input area
        text_frame = ttk.LabelFrame(main_frame, text="Text Input", padding="5")
        text_frame.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)
        
        self.text_input = scrolledtext.ScrolledText(text_frame, width=80, height=10, font=("Arial", 11))
        self.text_input.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Voice settings frame
        voice_frame = ttk.LabelFrame(main_frame, text="Voice Settings", padding="5")
        voice_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        
        # Voice selection
        ttk.Label(voice_frame, text="Voice:").grid(row=0, column=0, padx=5, pady=5)
        self.voice_var = tk.StringVar()
        voice_combo = ttk.Combobox(voice_frame, textvariable=self.voice_var, state="readonly", width=40)
        voice_combo['values'] = [voice.name for voice in self.voices]
        if self.voices:
            voice_combo.current(self.settings.get('last_voice', 0))
        voice_combo.grid(row=0, column=1, padx=5, pady=5)
        
        # Rate control
        ttk.Label(voice_frame, text="Rate:").grid(row=0, column=2, padx=5, pady=5)
        self.rate_var = tk.DoubleVar(value=150)
        rate_scale = ttk.Scale(voice_frame, from_=100, to=200, variable=self.rate_var, orient=tk.HORIZONTAL)
        rate_scale.grid(row=0, column=3, padx=5, pady=5, sticky=(tk.W, tk.E))
        
        # Volume control
        ttk.Label(voice_frame, text="Volume:").grid(row=0, column=4, padx=5, pady=5)
        self.volume_var = tk.DoubleVar(value=1.0)
        volume_scale = ttk.Scale(voice_frame, from_=0.0, to=1.0, variable=self.volume_var, orient=tk.HORIZONTAL)
        volume_scale.grid(row=0, column=5, padx=5, pady=5, sticky=(tk.W, tk.E))
        
        # Emotion settings frame
        emotion_frame = ttk.LabelFrame(main_frame, text="Emotion Settings", padding="5")
        emotion_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        
        # Emotion selection
        ttk.Label(emotion_frame, text="Emotion:").grid(row=0, column=0, padx=5, pady=5)
        self.emotion_var = tk.StringVar(value='neutral')
        emotion_combo = ttk.Combobox(emotion_frame, textvariable=self.emotion_var, state="readonly", width=15)
        emotion_combo['values'] = list(self.emotion_keywords.keys())
        emotion_combo.grid(row=0, column=1, padx=5, pady=5)
        
        # Emotion display
        self.emotion_label = ttk.Label(emotion_frame, text="Detected Emotion: ", font=("Arial", 10))
        self.emotion_label.grid(row=0, column=2, columnspan=2, padx=5, pady=5)
        
        # Control buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=3, column=0, columnspan=2, pady=10)
        
        ttk.Button(button_frame, text="Load File", command=self.load_file).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Speak", command=self.speak_text).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Stop", command=self.stop_speech).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Save Audio", command=self.save_audio).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Settings", command=self.show_settings).pack(side=tk.LEFT, padx=5)
        
        # Status bar
        self.status_label = ttk.Label(main_frame, text="Ready", font=("Arial", 10))
        self.status_label.grid(row=4, column=0, columnspan=2, pady=5)
        
        # Configure grid weights
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(0, weight=1)
        voice_frame.columnconfigure(3, weight=1)
        voice_frame.columnconfigure(5, weight=1)
        
    def show_settings(self):
        settings_window = tk.Toplevel(self.root)
        settings_window.title("Settings")
        settings_window.geometry("400x300")
        
        # Create settings widgets
        ttk.Label(settings_window, text="Emotion Settings", font=("Arial", 12, "bold")).pack(pady=10)
        
        for emotion in self.emotion_keywords.keys():
            frame = ttk.Frame(settings_window)
            frame.pack(fill=tk.X, padx=10, pady=5)
            
            ttk.Label(frame, text=emotion.capitalize()).pack(side=tk.LEFT)
            
            rate_var = tk.DoubleVar(value=self.settings['emotion_settings'][emotion]['rate'])
            ttk.Label(frame, text="Rate:").pack(side=tk.LEFT, padx=5)
            ttk.Scale(frame, from_=100, to=200, variable=rate_var, orient=tk.HORIZONTAL).pack(side=tk.LEFT, fill=tk.X, expand=True)
            
            volume_var = tk.DoubleVar(value=self.settings['emotion_settings'][emotion]['volume'])
            ttk.Label(frame, text="Volume:").pack(side=tk.LEFT, padx=5)
            ttk.Scale(frame, from_=0.0, to=1.0, variable=volume_var, orient=tk.HORIZONTAL).pack(side=tk.LEFT, fill=tk.X, expand=True)
            
            # Store variables for saving
            setattr(self, f"{emotion}_rate_var", rate_var)
            setattr(self, f"{emotion}_volume_var", volume_var)
        
        # Save button
        ttk.Button(settings_window, text="Save Settings", command=lambda: self.save_emotion_settings(settings_window)).pack(pady=10)
        
    def save_emotion_settings(self, window):
        for emotion in self.emotion_keywords.keys():
            rate_var = getattr(self, f"{emotion}_rate_var")
            volume_var = getattr(self, f"{emotion}_volume_var")
            self.settings['emotion_settings'][emotion] = {
                'rate': rate_var.get(),
                'volume': volume_var.get()
            }
        self.save_settings()
        window.destroy()
        messagebox.showinfo("Success", "Settings saved successfully!")
        
    def apply_saved_settings(self):
        if self.voices:
            self.voice_var.set(self.voices[self.settings.get('last_voice', 0)].name)
        self.emotion_settings = self.settings.get('emotion_settings', self.default_emotion_settings)
        
    def load_file(self):
        file_path = filedialog.askopenfilename(
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
        if file_path:
            try:
                with open(file_path, 'r', encoding='utf-8') as file:
                    content = file.read()
                    self.text_input.delete('1.0', tk.END)
                    self.text_input.insert('1.0', content)
                self.status_label.config(text="File loaded successfully")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to load file: {str(e)}")
                self.status_label.config(text="Error loading file")
        
    def detect_emotion(self, text):
        text = text.lower()
        emotion_scores = {emotion: 0 for emotion in self.emotion_keywords.keys()}
        
        for emotion, keywords in self.emotion_keywords.items():
            for keyword in keywords:
                emotion_scores[emotion] += len(re.findall(r'\b' + keyword + r'\b', text))
        
        detected_emotion = max(emotion_scores.items(), key=lambda x: x[1])[0]
        return detected_emotion if emotion_scores[detected_emotion] > 0 else 'neutral'
        
    def apply_emotion_settings(self, emotion):
        settings = self.emotion_settings[emotion]
        self.engine.setProperty('rate', settings['rate'])
        self.engine.setProperty('volume', settings['volume'])
        
    def speak_text(self):
        if self.speaking:
            messagebox.showwarning("Warning", "Speech is already in progress. Please stop first.")
            return
            
        text = self.text_input.get("1.0", tk.END).strip()
        if not text:
            messagebox.showwarning("Warning", "Please enter some text first!")
            return
            
        # Detect emotion and update display
        detected_emotion = self.detect_emotion(text)
        self.emotion_label.config(text=f"Detected Emotion: {detected_emotion.capitalize()}")
        
        # Start speech in a separate thread
        self.speaking = True
        self.status_label.config(text="Speaking...")
        threading.Thread(target=self._speak_thread, args=(text, detected_emotion), daemon=True).start()
        
    def _speak_thread(self, text, emotion):
        try:
            # Apply emotion settings
            self.apply_emotion_settings(emotion)
            
            # Speak the text
            self.engine.say(text)
            self.engine.runAndWait()
            
            self.status_label.config(text="Speech completed")
                
        except Exception as e:
            self.status_label.config(text=f"Error: {str(e)}")
            messagebox.showerror("Error", f"Error in speech synthesis: {str(e)}")
        finally:
            self.speaking = False
            
    def stop_speech(self):
        if self.speaking:
            self.engine.stop()
            self.speaking = False
            self.status_label.config(text="Speech stopped")
        
    def save_audio(self):
        if self.speaking:
            messagebox.showwarning("Warning", "Please wait for current speech to finish")
            return
            
        text = self.text_input.get("1.0", tk.END).strip()
        if not text:
            messagebox.showwarning("Warning", "Please enter some text first!")
            return
            
        try:
            self.status_label.config(text="Saving audio...")
            
            # Detect emotion
            detected_emotion = self.detect_emotion(text)
            
            # Generate speech using gTTS
            tts = gTTS(text=text, lang='en', slow=False)
            
            # Save to file
            output_dir = self.settings.get('last_output_dir', os.path.expanduser("~/Documents"))
            output_file = os.path.join(output_dir, "output.mp3")
            tts.save(output_file)
            
            self.status_label.config(text="Audio saved successfully")
            messagebox.showinfo("Success", f"Audio saved as '{output_file}'")
                
        except Exception as e:
            self.status_label.config(text=f"Error: {str(e)}")
            messagebox.showerror("Error", f"Failed to save audio: {str(e)}")

def main():
    root = tk.Tk()
    app = TextToSpeechApp(root)
    root.mainloop()

if __name__ == "__main__":
    main() 