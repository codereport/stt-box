# STT - Speech to Text

A simple, fast speech-to-text GUI application using OpenAI Whisper. Perfect for quickly converting voice notes to text for coding, note-taking, or any text input needs.

## Features

- 🎙️ **One-click recording** - Press Enter to start/stop
- 📋 **Auto-clipboard copy** - Text automatically copied for easy pasting
- 🎨 **Dark theme UI** - Easy on the eyes
- 📝 **Transcript history** - View all your recordings with timestamps
- ⚡ **Fast processing** - Uses OpenAI Whisper base model for quick results
- 🔄 **Visual feedback** - Clear status indicators and progress updates

## Requirements

- Python 3.10+
- uv (Python package manager)
- System audio capabilities (microphone)
- tkinter support (usually included with Python)

## Installation

1. **Clone or download** this repository
2. **Install system dependencies** (Ubuntu/Debian):
   ```bash
   sudo apt update
   sudo apt install -y python3-tk portaudio19-dev python3-pyaudio
   ```
3. **Install uv** if you haven't already:
   ```bash
   curl -LsSf https://astral.sh/uv/install.sh | sh
   ```

## Usage

### Quick Start

Run the application:
```bash
uv run --python /usr/bin/python3 --with-requirements requirements.txt stt.py
```

### Recommended: Create an Alias

Add this line to your `~/.bashrc` file for easy access:
```bash
alias stt='cd /path/to/stt-box && uv run --python /usr/bin/python3 --with-requirements requirements.txt stt.py'
```

Replace `/path/to/stt-box` with the actual path to this directory.

After adding the alias, reload your shell:
```bash
source ~/.bashrc
```

Now you can simply run:
```bash
stt
```

## How to Use

1. **Launch the application** using the command above
2. **Wait for model loading** - "Ready! Press Enter to start recording" will appear
3. **Press Enter** to start recording (button turns red)
4. **Speak clearly** into your microphone
5. **Press Enter again** to stop recording
6. **Wait for processing** - Text will appear in the main window
7. **Text is automatically copied** to clipboard (green status indicator)
8. **Paste anywhere** with Ctrl+V

## Keyboard Shortcuts

- **Enter** - Start/stop recording
- **Ctrl+Q** - Quit application
- **Ctrl+C** - Quit application  
- **Ctrl+W** - Quit application
- **Focus** - Click on the window to ensure keyboard shortcuts work

## Interface

```
🎙️ STT - Speech to Text
═══════════════════════════════════

Ready! Press Enter to start recording

┌─────────────────────────────────┐
│   🎤 Press Enter to Record      │
└─────────────────────────────────┘

Press Enter to start/stop recording
Transcribed text will appear below and be copied to clipboard

┌─────────────────────────────────┐
│                                 │
│ [14:32:15] Create a function    │
│ that validates email addresses  │
│ ────────────────────────────────│
│                                 │
│ [14:32:45] Add error handling   │
│ to the user login process       │
│ ────────────────────────────────│
│                                 │
└─────────────────────────────────┘
                        [Clear Text]
```

## File Structure

```
stt-box/
├── stt.py              # Main application (everything in one file)
├── requirements.txt    # Python dependencies
├── uv.lock            # Dependency lock file
└── README.md          # This file
```

## Troubleshooting

### Audio Issues
If you see ALSA/JACK warnings in the terminal, these are usually harmless and don't affect functionality. The application will still work properly.

### Model Loading
First run may take longer as Whisper downloads the base model (~150MB). Subsequent runs will be much faster.

### Microphone Permissions
Ensure your microphone is working and the application has permission to access it.

### tkinter Issues
If you get tkinter-related errors, install the system tkinter package:
```bash
sudo apt install python3-tk
```

## Dependencies

- `openai-whisper` - Speech recognition
- `pyaudio` - Audio recording
- `tkinter` - GUI framework (system package)

## Technical Details

- **Model**: OpenAI Whisper base model (good balance of speed/accuracy)
- **Audio Format**: 16kHz, 16-bit, mono WAV
- **Processing**: Local processing, no internet required after initial setup
- **Platform**: Linux (tested on Ubuntu 24.04)

## Performance

- **Model Loading**: ~3-5 seconds (one-time per session)
- **Recording**: Real-time audio capture
- **Transcription**: ~2-5 seconds for typical voice clips
- **Memory Usage**: ~500MB RAM when loaded

## License

This project uses OpenAI Whisper which is MIT licensed. See individual dependencies for their licenses.

## Contributing

This is a simple utility script. Feel free to fork and modify for your needs!

---

**Quick Start Reminder:**
```bash
# Add to ~/.bashrc
alias stt='cd /home/cph/stt-box && uv run --python /usr/bin/python3 --with-requirements requirements.txt stt.py'

# Then just run:
stt
```