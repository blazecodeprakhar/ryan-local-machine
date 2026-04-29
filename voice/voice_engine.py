"""Voice Engine - Ryan (Deep British Male) - WORKING VERSION"""
import asyncio
import edge_tts
import pygame
import os
import tempfile
import speech_recognition as sr
import logging
from core.ui import console

logging.basicConfig(level=logging.WARNING)

class VoiceEngine:
    def __init__(self):
        """Initialize with Ryan voice"""
        # Ryan - Deep British Male
        self.voice = 'en-GB-RyanNeural'
        self.rate = '+15%'
        
        import queue
        import threading
        self.text_queue = queue.Queue()
        self.audio_queue = queue.Queue()
        
        self.generator_thread = threading.Thread(target=self._generator_worker, daemon=True)
        self.player_thread = threading.Thread(target=self._player_worker, daemon=True)
        self.generator_thread.start()
        self.player_thread.start()
        
        # Initialize pygame
        pygame.mixer.init(frequency=24000, size=-16, channels=2, buffer=512)
        
        # Speech recognition
        self.recognizer = sr.Recognizer()
        self.mic = sr.Microphone()
        
        # Calibrate
        with console.status("[info]Calibrating audio interface...[/info]", spinner="aesthetic"):
            with self.mic as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
        
        self.recognizer.pause_threshold = 0.7
        self.recognizer.energy_threshold = 300
        
        from rich.panel import Panel
        from rich import box
        console.print(Panel("[success]◆ VOICE ENGINE ONLINE (Ryan - Deep British) ◆[/success]", border_style="#00ff66", box=box.ROUNDED, padding=(0, 2), expand=False))
    
    def speak_async(self, text):
        if text:
            self.text_queue.put(text)
            
    def wait_until_done(self):
        self.text_queue.join()
        self.audio_queue.join()
        
    def _generator_worker(self):
        import asyncio
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        while True:
            text = self.text_queue.get()
            if text is None: break
            
            temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.mp3')
            temp_path = temp_file.name
            temp_file.close()
            
            try:
                communicate = edge_tts.Communicate(text, self.voice, rate=self.rate)
                loop.run_until_complete(communicate.save(temp_path))
                
                if os.path.exists(temp_path) and os.path.getsize(temp_path) > 0:
                    self.audio_queue.put(temp_path)
                else:
                    try: os.unlink(temp_path)
                    except: pass
            except:
                try: os.unlink(temp_path)
                except: pass
                
            self.text_queue.task_done()
            
    def _player_worker(self):
        import msvcrt
        while True:
            mp3_path = self.audio_queue.get()
            if mp3_path is None: break
            
            try:
                pygame.mixer.music.load(mp3_path)
                pygame.mixer.music.play()
                
                while pygame.mixer.music.get_busy():
                    interrupt = False
                    while msvcrt.kbhit():
                        key = msvcrt.getch()
                        if key in [b' ', b'\x1b']:
                            interrupt = True
                            
                    if interrupt:
                        pygame.mixer.music.stop()
                        console.print("\n[warning]⚠ Speech interrupted by user[/warning]")
                        
                        # Clear both queues
                        while not self.text_queue.empty():
                            try: 
                                self.text_queue.get_nowait()
                                self.text_queue.task_done()
                            except: break
                        while not self.audio_queue.empty():
                            try:
                                p = self.audio_queue.get_nowait()
                                try: os.unlink(p)
                                except: pass
                                self.audio_queue.task_done()
                            except: break
                        break
                        
                    pygame.time.Clock().tick(10)
                
                pygame.mixer.music.unload()
            except Exception as e:
                pass
            finally:
                try: os.unlink(mp3_path)
                except: pass
                
            self.audio_queue.task_done()
            
    def speak(self, text):
        """Speak synchronously (legacy support)"""
        self.speak_async(text)
        self.wait_until_done()
        return True
    
    def listen(self, timeout=None, phrase_limit=None):
        """Listen for speech"""
        try:
            with self.mic as source:
                audio = self.recognizer.listen(
                    source,
                    timeout=timeout,
                    phrase_time_limit=phrase_limit
                )
            
            text = self.recognizer.recognize_google(audio)
            return text.lower()
            
        except sr.WaitTimeoutError:
            return None
        except sr.UnknownValueError:
            return None
        except Exception as e:
            return None
