# 🎙️ Responsive Speech Recognition System

A real-time speech-to-text application built with **Python** and the
**SpeechRecognition** library, featuring a responsive desktop GUI, live
microphone capture, and NLP-based transcript cleanup.

---

## ✨ Features

- **Real-time voice capture** — listens continuously through a background
  thread using `recognizer.listen_in_background()`, so the UI never freezes.
- **Speech-to-text conversion** — converts spoken audio into text using
  Google's Web Speech API via the `SpeechRecognition` library.
- **NLP text processing** — cleans raw transcripts by removing filler words
  (um, uh, like...), normalizing whitespace, capitalizing sentences, and
  adding terminal punctuation.
- **Responsive UI** — built with Tkinter's grid layout manager; the window,
  transcript box, and controls resize and reflow smoothly at any window size.
- **Multi-microphone support** — detects and lists all connected input
  devices, with a refresh option.
- **Multi-language support** — switch recognition language (en-US, en-GB,
  hi-IN, es-ES, fr-FR, de-DE) directly from the UI.
- **Live status indicator** — colored dot + status text shows Idle /
  Listening / Processing states in real time.
- **Save & clear transcript** — export the session transcript to a `.txt`
  file with a timestamp, or clear it to start fresh.
- **Word count tracker** — running word count of the current session.

---

## 🗂️ Project Structure

```
speech_recognition_project/
├── app.py                  # Main Tkinter GUI application (entry point)
├── requirements.txt        # Python dependencies
├── README.md                # Project documentation (this file)
└── utils/
    ├── __init__.py
    ├── audio_utils.py       # Microphone discovery & recognizer setup
    └── nlp_processor.py     # NLP cleanup: filler removal, capitalization, keywords
```

---

## 🛠️ Tech Stack

| Component            | Technology                     |
|-----------------------|---------------------------------|
| Language              | Python 3.8+                    |
| Speech Recognition    | `SpeechRecognition` (Google Web Speech API) |
| Audio Capture         | `PyAudio`                       |
| GUI                   | `Tkinter` / `ttk`                |
| NLP Processing        | Custom regex-based text pipeline |

---

## ⚙️ Installation

1. **Clone or download** this project folder.

2. **Create a virtual environment** (recommended):
   ```bash
   python3 -m venv venv
   source venv/bin/activate      # macOS/Linux
   venv\Scripts\activate         # Windows
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

   > **Note on PyAudio:** PyAudio sometimes needs system-level audio
   > libraries before it will install correctly:
   > - **Windows:** `pip install pyaudio` usually works directly, or use
   >   `pip install pipwin && pipwin install pyaudio` if it fails.
   > - **macOS:** `brew install portaudio` then `pip install pyaudio`.
   > - **Linux (Debian/Ubuntu):** `sudo apt-get install portaudio19-dev` then
   >   `pip install pyaudio`.

4. **Run the application:**
   ```bash
   python app.py
   ```

---

## ▶️ Usage

1. Launch the app with `python app.py`.
2. Select your **microphone** and **language** from the dropdowns.
3. Click **Start Listening** — the status dot turns green and the app
   begins transcribing speech in real time as you talk.
4. Transcribed, NLP-cleaned text appears in the main text box with a
   timestamp for each phrase.
5. Click **Stop Listening** (same button) to pause capture.
6. Use **Save As...** to export the transcript to a `.txt` file, or
   **Clear** to reset the session.
7. Use **Refresh Mics** if you plug in a new microphone while the app is open.

---

## 🧠 How It Works

1. **Audio Capture** — `sr.Microphone()` opens a stream from the selected
   input device. `adjust_for_ambient_noise()` calibrates the energy
   threshold to the current environment before listening starts.
2. **Background Listening** — `recognizer.listen_in_background()` runs on a
   separate thread, capturing phrases as they occur without blocking the UI.
3. **Speech-to-Text** — each captured audio chunk is sent to
   `recognizer.recognize_google()`, which returns the raw transcribed text.
4. **NLP Cleanup** — `utils/nlp_processor.py` processes the raw text:
   - Strips filler words/disfluencies (um, uh, like, you know...)
   - Normalizes whitespace
   - Capitalizes sentence starts
   - Ensures terminal punctuation
5. **Thread-safe UI Updates** — recognized text is placed on a `queue.Queue`
   and drained on the main Tkinter thread every 150ms, keeping the GUI
   responsive and avoiding cross-thread widget access issues.

---

## 🚀 Possible Extensions

- Swap `recognize_google()` for an offline engine (e.g. Vosk or Whisper)
  for privacy and offline use.
- Add speaker diarization for multi-speaker transcripts.
- Add a live waveform/volume visualizer.
- Add keyword/summary extraction display using `extract_keywords()`
  (already implemented in `nlp_processor.py`).
- Package as a standalone executable with PyInstaller.

---

## 📄 License

This project is free to use and modify for personal, educational, or
portfolio purposes.
