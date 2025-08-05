#!/usr/bin/env python3
"""
STT - Speech-to-Text GUI
Simple speech-to-text application using OpenAI Whisper.
Press Enter to start/stop recording, text is automatically copied to clipboard.
"""

import whisper
import pyaudio
import wave
import tempfile
import os
import time
import threading
import tkinter as tk
from tkinter import messagebox, scrolledtext


class VoiceToText:
    def __init__(self, model_size="base"):
        """Initialize with Whisper model. Options: tiny, base, small, medium, large"""
        print(f"Loading Whisper model '{model_size}'...")
        self.model = whisper.load_model(model_size)
        print("Model loaded successfully!")

        # Audio recording settings
        self.chunk = 1024
        self.format = pyaudio.paInt16
        self.channels = 1
        self.rate = 16000

    def save_audio(self, frames, filename):
        """Save recorded audio to file"""
        audio = pyaudio.PyAudio()

        with wave.open(filename, "wb") as wf:
            wf.setnchannels(self.channels)
            wf.setsampwidth(audio.get_sample_size(self.format))
            wf.setframerate(self.rate)
            wf.writeframes(b"".join(frames))

        audio.terminate()

    def transcribe_audio(self, audio_file):
        """Transcribe audio file to text using Whisper"""
        print("🔄 Transcribing...")
        result = self.model.transcribe(audio_file)
        return result["text"].strip()


class STTGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("STT - Speech to Text")
        self.root.geometry("600x400")
        self.root.configure(bg="#2b2b2b")

        # Initialize voice-to-text engine
        self.vtt = None
        self.is_recording = False
        self.recording_thread = None
        self.recorded_frames = None

        self.setup_ui()
        self.setup_bindings()

        # Initialize Whisper model in background
        self.init_whisper()

    def setup_ui(self):
        # Main frame
        main_frame = tk.Frame(self.root, bg="#2b2b2b")
        main_frame.pack(expand=True, fill="both", padx=20, pady=20)

        # Title
        title_label = tk.Label(
            main_frame,
            text="🎙️ STT - Speech to Text",
            font=("Arial", 18, "bold"),
            fg="#ffffff",
            bg="#2b2b2b",
        )
        title_label.pack(pady=(0, 20))

        # Status label
        self.status_label = tk.Label(
            main_frame,
            text="Initializing Whisper model...",
            font=("Arial", 12),
            fg="#cccccc",
            bg="#2b2b2b",
        )
        self.status_label.pack(pady=(0, 10))

        # Record button
        self.record_button = tk.Button(
            main_frame,
            text="🎤 Press Enter to Record",
            font=("Arial", 14, "bold"),
            bg="#4CAF50",
            fg="white",
            relief="raised",
            bd=3,
            pady=15,
            state="disabled",
            command=self.toggle_recording,
        )
        self.record_button.pack(pady=10, fill="x")

        # Instructions
        instructions = tk.Label(
            main_frame,
            text="Press Enter to start/stop recording\nTranscribed text will appear below and be copied to clipboard",
            font=("Arial", 10),
            fg="#888888",
            bg="#2b2b2b",
            justify="center",
        )
        instructions.pack(pady=(10, 20))

        # Text output area
        self.text_output = scrolledtext.ScrolledText(
            main_frame,
            height=12,
            font=("Arial", 11),
            bg="#1e1e1e",
            fg="#ffffff",
            insertbackground="white",
            selectbackground="#404040",
            wrap="word",
        )
        self.text_output.pack(expand=True, fill="both")

        # Clear button
        clear_button = tk.Button(
            main_frame,
            text="Clear Text",
            font=("Arial", 10),
            bg="#ff4444",
            fg="white",
            command=self.clear_text,
        )
        clear_button.pack(pady=(10, 0), side="right")

    def setup_bindings(self):
        # Bind Enter key to toggle recording
        self.root.bind("<Return>", lambda e: self.toggle_recording())
        
        # Bind quit shortcuts
        self.root.bind("<Control-q>", lambda e: self.quit_app())
        self.root.bind("<Control-c>", lambda e: self.quit_app())
        self.root.bind("<Control-w>", lambda e: self.quit_app())
        
        self.root.focus_set()  # Make sure window can receive key events

    def init_whisper(self):
        """Initialize Whisper model in background thread"""

        def load_model():
            try:
                self.vtt = VoiceToText("base")
                self.root.after(0, self.on_model_loaded)
            except Exception as e:
                self.root.after(0, lambda: self.on_model_error(str(e)))

        thread = threading.Thread(target=load_model, daemon=True)
        thread.start()

    def on_model_loaded(self):
        """Called when Whisper model is loaded"""
        self.status_label.config(text="Ready! Press Enter to start recording")
        self.record_button.config(state="normal")
        self.record_button.config(bg="#4CAF50")

    def on_model_error(self, error):
        """Called when model loading fails"""
        self.status_label.config(text=f"Error loading model: {error}")
        messagebox.showerror("Model Error", f"Failed to load Whisper model:\n{error}")

    def toggle_recording(self):
        """Start or stop recording"""
        if not self.vtt:
            return

        if not self.is_recording:
            self.start_recording()
        else:
            self.stop_recording()

    def start_recording(self):
        """Start recording audio"""
        self.is_recording = True
        self.record_button.config(
            text="🔴 Recording... (Press Enter to stop)", bg="#ff4444"
        )
        self.status_label.config(text="🎤 Recording in progress...")

        # Start recording in background thread
        self.recording_thread = threading.Thread(
            target=self.record_audio_thread, daemon=True
        )
        self.recording_thread.start()

    def stop_recording(self):
        """Stop recording and process audio"""
        if not self.is_recording:
            return

        self.is_recording = False
        self.record_button.config(
            text="🔄 Processing...", bg="#FFA500", state="disabled"
        )
        self.status_label.config(text="⏹️ Stopped recording, processing...")

    def record_audio_thread(self):
        """Record audio in background thread"""
        try:
            audio = pyaudio.PyAudio()
            stream = audio.open(
                format=self.vtt.format,
                channels=self.vtt.channels,
                rate=self.vtt.rate,
                input=True,
                frames_per_buffer=self.vtt.chunk,
            )

            frames = []
            while self.is_recording:
                try:
                    data = stream.read(self.vtt.chunk, exception_on_overflow=False)
                    frames.append(data)
                except Exception:
                    break

            stream.stop_stream()
            stream.close()
            audio.terminate()

            if frames:
                self.recorded_frames = frames
                # Process the recording
                self.root.after(0, self.process_recording)
            else:
                self.root.after(0, self.on_recording_cancelled)

        except Exception as e:
            self.root.after(0, lambda: self.on_recording_error(str(e)))

    def process_recording(self):
        """Process recorded audio and transcribe"""

        def transcribe():
            try:
                # Save audio to temporary file
                with tempfile.NamedTemporaryFile(
                    suffix=".wav", delete=False
                ) as tmp_file:
                    self.vtt.save_audio(self.recorded_frames, tmp_file.name)

                    # Transcribe
                    text = self.vtt.transcribe_audio(tmp_file.name)

                    # Clean up
                    os.unlink(tmp_file.name)

                    # Update UI with results
                    self.root.after(0, lambda: self.on_transcription_complete(text))

            except Exception as e:
                self.root.after(0, lambda: self.on_transcription_error(str(e)))

        # Start transcription in background
        thread = threading.Thread(target=transcribe, daemon=True)
        thread.start()

    def on_transcription_complete(self, text):
        """Called when transcription is complete"""
        # Add text to output area with better formatting
        self.text_output.insert(tk.END, f"\n[{time.strftime('%H:%M:%S')}] {text}\n")
        self.text_output.insert(tk.END, "-" * 50 + "\n")
        self.text_output.see(tk.END)

        # Copy to clipboard
        self.copy_to_clipboard(text)

        # Reset button
        self.record_button.config(
            text="🎤 Press Enter to Record", bg="#4CAF50", state="normal"
        )

        # Show prominent status with color change
        self.status_label.config(
            text="✅ Transcription complete! Text copied to clipboard",
            fg="#4CAF50",  # Green color to highlight success
        )

        # Reset status color after 3 seconds
        self.root.after(3000, lambda: self.status_label.config(fg="#cccccc"))

    def on_transcription_error(self, error):
        """Called when transcription fails"""
        self.status_label.config(text=f"❌ Transcription error: {error}")
        self.record_button.config(
            text="🎤 Press Enter to Record", bg="#4CAF50", state="normal"
        )
        messagebox.showerror(
            "Transcription Error", f"Failed to transcribe audio:\n{error}"
        )

    def on_recording_cancelled(self):
        """Called when recording is cancelled"""
        self.record_button.config(
            text="🎤 Press Enter to Record", bg="#4CAF50", state="normal"
        )
        self.status_label.config(text="Recording cancelled")

    def on_recording_error(self, error):
        """Called when recording fails"""
        self.status_label.config(text=f"❌ Recording error: {error}")
        self.record_button.config(
            text="🎤 Press Enter to Record", bg="#4CAF50", state="normal"
        )
        messagebox.showerror("Recording Error", f"Failed to record audio:\n{error}")

    def copy_to_clipboard(self, text):
        """Copy text to clipboard"""
        try:
            self.root.clipboard_clear()
            self.root.clipboard_append(text)
            self.root.update()  # Ensure clipboard is updated
        except Exception as e:
            print(f"Failed to copy to clipboard: {e}")

    def clear_text(self):
        """Clear the text output area"""
        self.text_output.delete("1.0", tk.END)

    def quit_app(self):
        """Quit the application gracefully"""
        try:
            # Stop any ongoing recording
            if self.is_recording:
                self.is_recording = False
            
            # Close the application
            self.root.quit()
            self.root.destroy()
        except Exception:
            pass  # Ignore errors during shutdown


def main():
    root = tk.Tk()
    app = STTGUI(root)

    try:
        root.mainloop()
    except KeyboardInterrupt:
        print("Goodbye!")


if __name__ == "__main__":
    main()
