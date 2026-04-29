from rich.console import Console
from rich.theme import Theme
import sys

# Professional UI Theme with Hex Colors
custom_theme = Theme({
    "info": "#00d2ff",          # Vibrant cyan
    "warning": "#ffb800",       # Alert yellow/orange
    "error": "#ff2a2a",         # Bright crimson
    "success": "bold #00ff66",  # Neon green
    "user": "bold #4da6ff",     # Soft futuristic blue
    "ryan": "bold #b84dff",     # Deep neon purple
    "system": "bold #ffd700",   # Gold
    "subtle": "#808080",        # Dim grey
    "highlight": "bold #ffffff" # Pure white
})

# Force utf-8 encoding for Windows terminals
if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')
    
console = Console(theme=custom_theme)
