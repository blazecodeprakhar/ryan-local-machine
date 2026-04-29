# JARVIS AI Assistant

Personal AI assistant with Ryan voice (Deep British Male)

## Quick Start

```bash
python main.py
```

## Requirements

```bash
pip install -r requirements.txt
```

Make sure Ollama is running with llama3:
```bash
ollama serve
ollama pull llama3
```

## Voice Commands

- **"Jarvis"** - Wake from standby
- **"Bye"** - Enter standby mode
- **"Open [app]"** - Open application (Chrome, YouTube, etc.)
- **"Close [app]"** - Close application
- **"Play [song]"** - Play on YouTube
- **"Shutdown system"** - Shutdown computer
- **Ask anything** - AI will respond

## Voice

Ryan - Deep British Male (Realistic Neural TTS)

## Project Structure

```
Jarvis/
├── main.py              # Main application
├── run.bat              # Quick launcher
├── requirements.txt     # Dependencies
├── core/
│   ├── ai_engine.py
│   └── command_handler.py
└── voice/
    └── voice_engine.py
```
