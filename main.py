"""RYAN - AI Assistant - WORKING VERSION"""
import os
import time
from rich.panel import Panel
from core.ui import console

console.clear()

from rich.align import Align
from rich import box

header = """
[info]
      ██████╗ ██╗   ██╗ █████╗ ███╗   ██╗
      ██╔══██╗╚██╗ ██╔╝██╔══██╗████╗  ██║
      ██████╔╝ ╚████╔╝ ███████║██╔██╗ ██║
      ██╔══██╗  ╚██╔╝  ██╔══██║██║╚██╗██║
      ██║  ██║   ██║   ██║  ██║██║ ╚████║
      ╚═╝  ╚═╝   ╚═╝   ╚═╝  ╚═╝╚═╝  ╚═══╝
[/info]
[user]      Advanced Voice-Interactive Local AI Core[/user]
"""

console.print(Panel(Align.center(header), border_style="#00d2ff", box=box.DOUBLE_EDGE, padding=(1, 4)))

# Import modules
with console.status("[bold cyan]Initializing core systems...", spinner="bouncingBar"):
    import requests
    import subprocess
    try:
        requests.get("http://127.0.0.1:11434/", timeout=1)
    except:
        console.print("[warning]Ollama is not running. Starting Ollama silently...[/warning]")
        try:
            app_path = os.path.join(os.environ.get("LOCALAPPDATA", ""), "Programs", "Ollama", "ollama app.exe")
            if os.path.exists(app_path):
                subprocess.Popen(f'start "" "{app_path}"', shell=True)
            else:
                subprocess.Popen('start "" ollama serve', shell=True)
            time.sleep(3) # Give it a moment to initialize
        except Exception:
            pass

    from voice.voice_engine import VoiceEngine
    from core.ai_engine import AIEngine
    from core.command_handler import CommandHandler
    
    voice = VoiceEngine()
    ai = AIEngine()
    handler = CommandHandler(voice, ai)

from rich.table import Table

table = Table(show_header=False, box=box.SIMPLE, padding=(0, 3))
table.add_column(style="success", justify="right")
table.add_column(style="highlight", justify="left")
table.add_row("🎙️  'Ryan'", "Wake from standby mode")
table.add_row("🌙  'Go to Sleep'", "Enter standby mode")
table.add_row("☠️  'Terminate'", "Completely shut down Ryan")
table.add_row("💬  Anything else", "Ryan will answer intelligently")
table.add_row("🛑  SPACE / ESC", "Interrupt speaking or generating")

welcome_panel = Panel(
    Align.center(table),
    title="[success]◆ SYSTEM ONLINE ◆[/success]",
    title_align="center",
    border_style="#00ff66",
    box=box.HEAVY_EDGE,
    padding=(1, 4)
)
console.print(welcome_panel)

# Test voice
voice.speak("All systems online. Ryan ready.")

# Main loop
is_active = True

while True:
    try:
        # Set listening parameters
        if is_active:
            with console.status("[success]Listening (Active Mode)...[/success]", spinner="aesthetic"):
                user_input = voice.listen(timeout=None, phrase_limit=10)
        else:
            with console.status("[warning]Standby (Say 'Ryan' to wake)...[/warning]", spinner="dots12"):
                user_input = voice.listen(timeout=None, phrase_limit=5)
        
        if not user_input:
            continue
        
        # Handle wake word in standby
        if not is_active:
            if any(w in user_input for w in ["ryan", "rion", "rayan", "brian", "wake up", "activate system"]):
                is_active = True
                console.print(Panel("[success]◆ SYSTEM ACTIVATED ◆[/success]", border_style="#00ff66", box=box.HEAVY_EDGE, padding=(0, 2)))
                voice.speak("Yes sir?")
            continue
        
        # Process command
        action = handler.process(user_input)
        
        if action == 'sleep':
            is_active = False
            console.print(Panel("[warning]◆ ENTERING STANDBY MODE ◆[/warning]", border_style="#ffb800", box=box.ROUNDED, padding=(0, 2), expand=False))
        elif action == 'terminate':
            break
    
    except KeyboardInterrupt:
        console.print("\n[error]Shutting down...[/error]")
        voice.speak("Goodbye sir.")
        break
    
    except Exception as e:
        console.print(f"[error]Error: {e}[/error]")
        continue

console.print()
console.print(Panel("[error]◆ RYAN OFFLINE ◆[/error]", border_style="#ff2a2a", box=box.HEAVY_EDGE, title="System Terminated"))
