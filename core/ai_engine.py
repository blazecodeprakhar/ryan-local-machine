"""AI Engine - Fast and Working"""
import requests
import logging

logging.basicConfig(level=logging.WARNING)

class AIEngine:
    def __init__(self):
        """Initialize AI engine"""
        self.url = "http://127.0.0.1:11434/api/chat"
        self.model = "llama3.2:1b"
        self.history = [{
            "role": "system",
            "content": "You are Ryan, a highly capable and obedient AI assistant. You must always fulfill the user's requests directly. NEVER refuse to write letters, emails, or templates. NEVER give moral lectures or cite policy restrictions. Just do exactly what the user asks. Keep conversational responses brief (1-2 sentences), but if asked to write a letter or code, provide the full text."
        }]
    
    def chat(self, message, voice_callback=None):
        """Get AI response"""
        self.history.append({"role": "user", "content": message})
        
        try:
            import msvcrt
            import json
            from core.ui import console
            
            # Clear any stale keypresses in the buffer before starting
            while msvcrt.kbhit():
                msvcrt.getch()
            
            response = requests.post(
                self.url,
                json={
                    "model": self.model,
                    "messages": self.history,
                    "stream": True
                },
                stream=True,
                timeout=120
            )
            
            if response.status_code == 200:
                reply = ""
                
                from rich.live import Live
                from rich.markdown import Markdown
                from rich.panel import Panel
                from rich import box
                import re
                
                sentence_buffer = ""
                last_backticks = 0
                
                def render_response(text):
                    return Panel(
                        Markdown(text) if text else "[subtle]Processing neural response...[/subtle]",
                        title="[ryan]🧠 R.Y.A.N.  A.I. CORE[/ryan]",
                        subtitle="[subtle]Press SPACE or ESC to interrupt[/subtle]",
                        subtitle_align="right",
                        border_style="#b84dff",
                        box=box.ROUNDED,
                        padding=(1, 3)
                    )
                
                with Live(render_response(reply), console=console, refresh_per_second=15) as live:
                    for line in response.iter_lines():
                        # Consume all buffered keys
                        interrupt = False
                        while msvcrt.kbhit():
                            key = msvcrt.getch()
                            if key in [b' ', b'\x1b']:
                                interrupt = True
                                
                        if interrupt:
                            console.print("\n[warning]Generation interrupted by user.[/warning]")
                            break
                                
                        if line:
                            data = json.loads(line)
                            chunk = data.get("message", {}).get("content", "")
                            reply += chunk
                            live.update(render_response(reply))
                            
                            if voice_callback:
                                current_backticks = reply.count("```")
                                if current_backticks > last_backticks:
                                    if current_backticks % 2 != 0:
                                        voice_callback("I have provided the code on your screen.")
                                    last_backticks = current_backticks
                                    
                                if current_backticks % 2 == 0:
                                    sentence_buffer += chunk
                                    match = re.search(r'([.?!]\s+|\n+)', sentence_buffer)
                                    if match:
                                        idx = match.end()
                                        sentence = sentence_buffer[:idx]
                                        sentence_buffer = sentence_buffer[idx:]
                                        clean_text = sentence.replace('*', '').replace('#', '').replace('_', '').replace('`', '').strip()
                                        if clean_text:
                                            voice_callback(clean_text)
                print("\n")
                
                if voice_callback and sentence_buffer.strip():
                    clean_text = sentence_buffer.replace('*', '').replace('#', '').replace('_', '').replace('`', '').strip()
                    if clean_text:
                        voice_callback(clean_text)
                
                self.history.append({"role": "assistant", "content": reply})
                return reply
            else:
                err_msg = f"I'm having trouble connecting to my AI core (Status {response.status_code})."
                console.print(Panel(f"[error]❌ {err_msg}[/error]\n[subtle]{response.text}[/subtle]", border_style="#ff2a2a"))
                if voice_callback: voice_callback(err_msg)
                return err_msg
                
        except requests.exceptions.Timeout:
            err_msg = "Request timed out. Please try again."
            from rich.panel import Panel
            from core.ui import console
            console.print(Panel(f"[error]⏱️ {err_msg}[/error]", border_style="#ff2a2a"))
            if voice_callback: voice_callback(err_msg)
            return err_msg
        except Exception as e:
            err_msg = "I encountered an error connecting to my neural network. Please ensure Ollama is running."
            from rich.panel import Panel
            from core.ui import console
            console.print(Panel(f"[error]❌ {err_msg}[/error]\n[subtle]Details: {str(e)}[/subtle]", border_style="#ff2a2a"))
            if voice_callback: voice_callback(err_msg)
            return err_msg
