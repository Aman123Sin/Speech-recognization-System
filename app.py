"""
Responsive Speech Recognition System
-------------------------------------
Real-time speech-to-text application with a responsive Tkinter GUI.

Features:
- Live microphone capture (background listening thread)
- Real-time transcription using the SpeechRecognition library
- NLP-based text post-processing (cleanup, capitalization, filler removal)
- Responsive UI that resizes/reflows with the window
- Save transcript to a text file
- Adjustable settings (language, pause threshold, energy threshold)

Author: (your name)
"""

import os
import sys
import time
import queue
import threading
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime

import speech_recognition as sr

from utils.nlp_processor import clean_transcript
from utils.audio_utils import list_microphones, get_recognizer


class SpeechRecognitionApp:
    """Main application class wrapping the Tkinter UI and recognition engine."""

    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Responsive Speech Recognition")
        self.root.geometry("820x600")
        self.root.minsize(520, 420)

        # ---- Recognition state ----
        self.recognizer = get_recognizer()
        self.microphone = None
        self.stop_listening = None  # callable returned by listen_in_background
        self.is_listening = False
        self.audio_queue: "queue.Queue" = queue.Queue()
        self.full_transcript = []

        # ---- Build UI ----
        self._configure_grid()
        self._build_widgets()
        self._populate_microphones()

        # Poll the audio queue for new recognized text
        self.root.after(150, self._process_queue)

        # Graceful shutdown
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

    # ------------------------------------------------------------------
    # UI construction
    # ------------------------------------------------------------------
    def _configure_grid(self):
        """Configure root grid weights so the layout stays responsive."""
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(2, weight=1)

    def _build_widgets(self):
        pad = {"padx": 10, "pady": 6}

        # --- Top control bar ---
        control_frame = ttk.Frame(self.root)
        control_frame.grid(row=0, column=0, sticky="ew", **pad)
        for i in range(5):
            control_frame.columnconfigure(i, weight=1 if i in (1,) else 0)

        ttk.Label(control_frame, text="Microphone:").grid(row=0, column=0, sticky="w")
        self.mic_var = tk.StringVar()
        self.mic_combo = ttk.Combobox(control_frame, textvariable=self.mic_var, state="readonly")
        self.mic_combo.grid(row=0, column=1, sticky="ew", padx=6)

        ttk.Label(control_frame, text="Language:").grid(row=0, column=2, sticky="w")
        self.lang_var = tk.StringVar(value="en-US")
        lang_combo = ttk.Combobox(
            control_frame, textvariable=self.lang_var, state="readonly", width=10,
            values=["en-US", "en-GB", "hi-IN", "es-ES", "fr-FR", "de-DE"]
        )
        lang_combo.grid(row=0, column=3, sticky="w", padx=6)

        self.start_btn = ttk.Button(control_frame, text="Start Listening", command=self.start_listening)
        self.start_btn.grid(row=0, column=4, sticky="e", padx=(6, 0))

        # --- Status bar ---
        status_frame = ttk.Frame(self.root)
        status_frame.grid(row=1, column=0, sticky="ew", **pad)
        status_frame.columnconfigure(1, weight=1)

        self.status_dot = tk.Canvas(status_frame, width=14, height=14, highlightthickness=0)
        self.status_dot.grid(row=0, column=0, sticky="w")
        self._draw_status(False)

        self.status_label = ttk.Label(status_frame, text="Idle — press Start Listening")
        self.status_label.grid(row=0, column=1, sticky="w", padx=8)

        # --- Transcript area (expands with window) ---
        text_frame = ttk.Frame(self.root)
        text_frame.grid(row=2, column=0, sticky="nsew", padx=10, pady=6)
        text_frame.columnconfigure(0, weight=1)
        text_frame.rowconfigure(0, weight=1)

        self.transcript_box = tk.Text(text_frame, wrap="word", font=("Segoe UI", 12), undo=True)
        self.transcript_box.grid(row=0, column=0, sticky="nsew")

        scrollbar = ttk.Scrollbar(text_frame, command=self.transcript_box.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.transcript_box.configure(yscrollcommand=scrollbar.set)

        # --- Bottom action bar ---
        action_frame = ttk.Frame(self.root)
        action_frame.grid(row=3, column=0, sticky="ew", **pad)
        action_frame.columnconfigure(3, weight=1)

        ttk.Button(action_frame, text="Clear", command=self.clear_transcript).grid(row=0, column=0, padx=4)
        ttk.Button(action_frame, text="Save As...", command=self.save_transcript).grid(row=0, column=1, padx=4)
        ttk.Button(action_frame, text="Refresh Mics", command=self._populate_microphones).grid(row=0, column=2, padx=4)

        self.word_count_label = ttk.Label(action_frame, text="Words: 0")
        self.word_count_label.grid(row=0, column=4, sticky="e")

    def _draw_status(self, active: bool):
        self.status_dot.delete("all")
        color = "#2ecc71" if active else "#95a5a6"
        self.status_dot.create_oval(2, 2, 12, 12, fill=color, outline="")

    # ------------------------------------------------------------------
    # Microphone handling
    # ------------------------------------------------------------------
    def _populate_microphones(self):
        try:
            mics = list_microphones()
        except Exception as exc:
            mics = []
            messagebox.showwarning("Microphone list unavailable", str(exc))
        self.mic_combo["values"] = mics if mics else ["Default System Microphone"]
        self.mic_combo.current(0)

    # ------------------------------------------------------------------
    # Listening control
    # ------------------------------------------------------------------
    def start_listening(self):
        if self.is_listening:
            self.stop_listening_now()
            return

        try:
            mic_index = None
            values = list(self.mic_combo["values"])
            if values and self.mic_var.get() in values and values[0] != "Default System Microphone":
                mic_index = values.index(self.mic_var.get())

            self.microphone = sr.Microphone(device_index=mic_index)
            with self.microphone as source:
                self.status_label.config(text="Calibrating for ambient noise...")
                self.root.update_idletasks()
                self.recognizer.adjust_for_ambient_noise(source, duration=1)

        except Exception as exc:
            messagebox.showerror(
                "Microphone Error",
                f"Could not access microphone:\n{exc}\n\n"
                "Make sure a microphone is connected and PyAudio is installed."
            )
            return

        self.is_listening = True
        self.start_btn.config(text="Stop Listening")
        self._draw_status(True)
        self.status_label.config(text="Listening...")

        self.stop_listening = self.recognizer.listen_in_background(
            self.microphone, self._audio_callback, phrase_time_limit=8
        )

    def stop_listening_now(self):
        if self.stop_listening:
            self.stop_listening(wait_for_stop=False)
            self.stop_listening = None
        self.is_listening = False
        self.start_btn.config(text="Start Listening")
        self._draw_status(False)
        self.status_label.config(text="Idle — press Start Listening")

    def _audio_callback(self, recognizer: sr.Recognizer, audio: sr.AudioData):
        """Runs on a background thread every time a phrase is captured."""
        self.audio_queue.put(("processing", None))
        try:
            raw_text = recognizer.recognize_google(audio, language=self.lang_var.get())
            cleaned = clean_transcript(raw_text)
            self.audio_queue.put(("result", cleaned))
        except sr.UnknownValueError:
            self.audio_queue.put(("info", "(unrecognized audio)"))
        except sr.RequestError as exc:
            self.audio_queue.put(("error", f"API error: {exc}"))

    # ------------------------------------------------------------------
    # Main-thread queue processing (keeps Tkinter thread-safe)
    # ------------------------------------------------------------------
    def _process_queue(self):
        try:
            while True:
                kind, payload = self.audio_queue.get_nowait()
                if kind == "processing":
                    self.status_label.config(text="Processing speech...")
                elif kind == "result":
                    self._append_text(payload)
                    self.status_label.config(text="Listening..." if self.is_listening else "Idle")
                elif kind == "info":
                    self.status_label.config(text=payload)
                elif kind == "error":
                    self.status_label.config(text=payload)
        except queue.Empty:
            pass
        finally:
            self.root.after(150, self._process_queue)

    def _append_text(self, text: str):
        if not text:
            return
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.full_transcript.append(text)
        self.transcript_box.insert("end", f"[{timestamp}] {text}\n")
        self.transcript_box.see("end")
        total_words = sum(len(t.split()) for t in self.full_transcript)
        self.word_count_label.config(text=f"Words: {total_words}")

    # ------------------------------------------------------------------
    # Transcript actions
    # ------------------------------------------------------------------
    def clear_transcript(self):
        if messagebox.askyesno("Clear transcript", "Clear all transcribed text?"):
            self.transcript_box.delete("1.0", "end")
            self.full_transcript.clear()
            self.word_count_label.config(text="Words: 0")

    def save_transcript(self):
        content = self.transcript_box.get("1.0", "end").strip()
        if not content:
            messagebox.showinfo("Nothing to save", "The transcript is empty.")
            return
        path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text file", "*.txt")],
            initialfile=f"transcript_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
        )
        if path:
            with open(path, "w", encoding="utf-8") as f:
                f.write(content)
            messagebox.showinfo("Saved", f"Transcript saved to:\n{path}")

    def _on_close(self):
        self.stop_listening_now()
        self.root.destroy()


def main():
    root = tk.Tk()
    try:
        ttk.Style().theme_use("clam")
    except tk.TclError:
        pass
    app = SpeechRecognitionApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
