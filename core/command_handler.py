"""Command Handler - Working Version"""
import os
import re
import subprocess
import webbrowser
import pywhatkit
from difflib import get_close_matches
from rich.panel import Panel
from core.ui import console

# ── App / Shell Folder Registry ───────────────────────────────────────────────
# Maps spoken names → (kind, target)
#   kind='url'   → open with webbrowser
#   kind='shell' → run  explorer.exe shell:::{GUID}
#   kind='cmd'   → run  target  via subprocess
#   kind='start' → run  start "" "target"  (good for .exe / store apps / paths)
_APP_REGISTRY = {
    # ── Browsers ──
    "chrome":           ("cmd",   "chrome"),
    "google chrome":    ("cmd",   "chrome"),
    "firefox":          ("cmd",   "firefox"),
    "edge":             ("cmd",   "msedge"),
    "microsoft edge":   ("cmd",   "msedge"),
    "opera":            ("cmd",   "opera"),
    "brave":            ("cmd",   "brave"),

    # ── Search / Web ──
    "google":           ("url",   "https://google.com"),
    "youtube":          ("url",   "https://youtube.com"),
    "github":           ("url",   "https://github.com"),
    "chatgpt":          ("url",   "https://chat.openai.com"),
    "gmail":            ("url",   "https://mail.google.com"),
    "netflix":          ("url",   "https://netflix.com"),
    "amazon":           ("url",   "https://amazon.in"),
    "wikipedia":        ("url",   "https://wikipedia.org"),
    "linkedin":         ("url",   "https://linkedin.com"),
    "twitter":          ("url",   "https://twitter.com"),
    "instagram":        ("url",   "https://instagram.com"),
    "spotify web":      ("url",   "https://open.spotify.com"),

    # ── Productivity ──
    "notepad":          ("cmd",   "notepad"),
    "wordpad":          ("cmd",   "wordpad"),
    "word":             ("cmd",   "winword"),
    "microsoft word":   ("cmd",   "winword"),
    "excel":            ("cmd",   "excel"),
    "microsoft excel":  ("cmd",   "excel"),
    "powerpoint":       ("cmd",   "powerpnt"),
    "microsoft powerpoint": ("cmd", "powerpnt"),
    "paint":            ("cmd",   "mspaint"),
    "paint 3d":         ("cmd",   "mspaint3d"),
    "onenote":          ("cmd",   "onenote"),
    "outlook":          ("cmd",   "outlook"),
    "sticky notes":     ("cmd",   "stikynot"),
    "snipping tool":    ("cmd",   "snippingtool"),
    "snip":             ("cmd",   "snippingtool"),

    # ── Development ──
    "vs code":          ("cmd",   "code"),
    "vscode":           ("cmd",   "code"),
    "visual studio code": ("cmd", "code"),
    "code":             ("cmd",   "code"),
    "visual studio":    ("cmd",   "devenv"),
    "android studio":   ("cmd",   "studio64"),
    "pycharm":          ("cmd",   "pycharm"),
    "intellij":         ("cmd",   "idea"),
    "sublime":          ("cmd",   "subl"),
    "sublime text":     ("cmd",   "subl"),
    "atom":             ("cmd",   "atom"),
    "eclipse":          ("cmd",   "eclipse"),
    "github desktop":   ("cmd",   "github"),
    "git bash":         ("cmd",   "git-bash"),
    "postman":          ("cmd",   "postman"),
    "docker":           ("cmd",   "docker desktop"),
    "powershell":       ("cmd",   "powershell"),
    "command prompt":   ("cmd",   "cmd"),
    "cmd":              ("cmd",   "cmd"),
    "terminal":         ("cmd",   "wt"),
    "windows terminal": ("cmd",   "wt"),

    # ── System Tools ──
    "task manager":     ("cmd",   "taskmgr"),
    "control panel":    ("cmd",   "control"),
    "settings":         ("cmd",   "ms-settings:"),
    "windows settings": ("cmd",   "ms-settings:"),
    "device manager":   ("cmd",   "devmgmt.msc"),
    "disk management":  ("cmd",   "diskmgmt.msc"),
    "registry editor":  ("cmd",   "regedit"),
    "event viewer":     ("cmd",   "eventvwr.msc"),
    "services":         ("cmd",   "services.msc"),
    "resource monitor": ("cmd",   "resmon"),
    "performance monitor": ("cmd", "perfmon"),
    "system info":      ("cmd",   "msinfo32"),
    "system information": ("cmd", "msinfo32"),
    "character map":    ("cmd",   "charmap"),
    "on screen keyboard": ("cmd", "osk"),
    "magnifier":        ("cmd",   "magnify"),
    "narrator":         ("cmd",   "narrator"),
    "remote desktop":   ("cmd",   "mstsc"),
    "disk cleanup":     ("cmd",   "cleanmgr"),
    "defragment":       ("cmd",   "dfrgui"),

    # ── Shell Folders (Special Windows Locations) ──
    "recycle bin":      ("shell", "{645FF040-5081-101B-9F08-00AA002F954E}"),
    "this pc":          ("shell", "{20D04FE0-3AEA-1069-A2D8-08002B30309D}"),
    "my computer":      ("shell", "{20D04FE0-3AEA-1069-A2D8-08002B30309D}"),
    "computer":         ("shell", "{20D04FE0-3AEA-1069-A2D8-08002B30309D}"),
    "documents":        ("shell", "{450D8FBA-AD25-11D0-98A8-0800361B1103}"),
    "my documents":     ("shell", "{450D8FBA-AD25-11D0-98A8-0800361B1103}"),
    "downloads":        ("shell", "{374DE290-123F-4565-9164-39C4925E467B}"),
    "pictures":         ("shell", "{33E28130-4E1E-4676-835A-98395C3BC3BB}"),
    "my pictures":      ("shell", "{33E28130-4E1E-4676-835A-98395C3BC3BB}"),
    "music":            ("shell", "{4BD8D571-6D19-48D3-BE97-422220080E43}"),
    "my music":         ("shell", "{4BD8D571-6D19-48D3-BE97-422220080E43}"),
    "videos":           ("shell", "{18989B1D-99B5-455B-841C-AB7C74E4DDFC}"),
    "my videos":        ("shell", "{18989B1D-99B5-455B-841C-AB7C74E4DDFC}"),
    "desktop":          ("shell", "{B4BFCC3A-DB2C-424C-B029-7FE99A87C641}"),
    "network":          ("shell", "{F02C1A0D-BE21-4350-88B0-7367FC96EF3C}"),
    "network places":   ("shell", "{F02C1A0D-BE21-4350-88B0-7367FC96EF3C}"),
    "printers":         ("shell", "{2227A280-3AEA-1069-A2DE-08002B30309D}"),
    "fonts":            ("shell", "{BD84B380-8CA2-1069-AB1D-08000948F534}"),
    "control":          ("shell", "{26EE0668-A00A-44D7-9371-BEB064C98683}"),
    "user folder":      ("shell", "{59031A47-3F72-44A7-89C5-5595FE6B30EE}"),
    "onedrive":         ("shell", "{018D5C66-4533-4307-9B53-224DE2ED1FE6}"),
    "quick access":     ("shell", "{679F85CB-0220-4080-B29B-5540CC05AAB6}"),
    "home folder":      ("shell", "{679F85CB-0220-4080-B29B-5540CC05AAB6}"),

    # ── Taskbar / Notification ──
    "taskbar":          ("cmd",   "explorer.exe shell:::{05d7b0f4-2121-4eff-bf6b-ed3f69b894d9}\\StartupItems"),
    "notification area": ("cmd",  "explorer.exe shell:::{05d7b0f4-2121-4eff-bf6b-ed3f69b894d9}\\StartupItems"),
    "start menu":       ("cmd",   "explorer.exe shell:::{4234D49B-0245-4DF3-B780-3893943456E1}"),

    # ── Media / Entertainment ──
    "spotify":          ("cmd",   "spotify"),
    "vlc":              ("cmd",   "vlc"),
    "vlc media player": ("cmd",   "vlc"),
    "media player":     ("cmd",   "wmplayer"),
    "windows media player": ("cmd", "wmplayer"),
    "groovy music":     ("cmd",   "mswindowsmusic:"),
    "photos":           ("cmd",   "ms-photos:"),
    "camera":           ("cmd",   "microsoft.windows.camera:"),
    "films and tv":     ("cmd",   "mswindowsvideo:"),
    "movies and tv":    ("cmd",   "mswindowsvideo:"),
    "xbox":             ("cmd",   "xbox:"),
    "gaming":           ("cmd",   "ms-gamingoverlay:"),
    "steam":            ("cmd",   "steam"),
    "epic games":       ("cmd",   "com.epicgames.launcher:"),
    "discord":          ("cmd",   "discord"),
    "telegram":         ("cmd",   "telegram"),
    "whatsapp":         ("cmd",   "whatsapp:"),
    "zoom":             ("cmd",   "zoom"),
    "teams":            ("cmd",   "msteams:"),
    "microsoft teams":  ("cmd",   "msteams:"),
    "skype":            ("cmd",   "skype:"),

    # ── File Management ──
    "file explorer":    ("cmd",   "explorer"),
    "explorer":         ("cmd",   "explorer"),
    "windows explorer": ("cmd",   "explorer"),
    "7zip":             ("cmd",   "7zFM"),
    "winrar":           ("cmd",   "winrar"),
    "winzip":           ("cmd",   "winzip64"),

    # ── Utilities ──
    "calculator":       ("cmd",   "calc"),
    "clock":            ("cmd",   "ms-clock:"),
    "alarm":            ("cmd",   "ms-clock:"),
    "calendar":         ("cmd",   "outlookcal:"),
    "maps":             ("cmd",   "bingmaps:"),
    "weather":          ("cmd",   "bingweather:"),
    "news":             ("cmd",   "bingnews:"),
    "store":            ("cmd",   "ms-windows-store:"),
    "windows store":    ("cmd",   "ms-windows-store:"),
    "microsoft store":  ("cmd",   "ms-windows-store:"),
    "feedback hub":     ("cmd",   "feedback-hub:"),
    "antivirus":        ("cmd",   "windowsdefender:"),
    "windows security": ("cmd",   "windowsdefender:"),
    "defender":         ("cmd",   "windowsdefender:"),
    "bluetooth":        ("cmd",   "ms-settings:bluetooth"),
    "wifi":             ("cmd",   "ms-settings:network-wifi"),
    "network settings": ("cmd",   "ms-settings:network"),
    "display settings": ("cmd",   "ms-settings:display"),
    "sound settings":   ("cmd",   "ms-settings:sound"),
    "privacy settings": ("cmd",   "ms-settings:privacy"),
    "update":           ("cmd",   "ms-settings:windowsupdate"),
    "windows update":   ("cmd",   "ms-settings:windowsupdate"),

    # ── Adobe Creative Suite ──
    "premiere pro":         ("cmd",   "Adobe Premiere Pro"),
    "adobe premiere":       ("cmd",   "Adobe Premiere Pro"),
    "adobe premiere pro":   ("cmd",   "Adobe Premiere Pro"),
    "after effects":        ("cmd",   "AfterFX"),
    "adobe after effects":  ("cmd",   "AfterFX"),
    "photoshop":            ("cmd",   "Photoshop"),
    "adobe photoshop":      ("cmd",   "Photoshop"),
    "illustrator":          ("cmd",   "Illustrator"),
    "adobe illustrator":    ("cmd",   "Illustrator"),
    "lightroom":            ("cmd",   "Lightroom"),
    "adobe lightroom":      ("cmd",   "Lightroom"),
    "audition":             ("cmd",   "Adobe Audition"),
    "adobe audition":       ("cmd",   "Adobe Audition"),
    "indesign":             ("cmd",   "InDesign"),
    "adobe indesign":       ("cmd",   "InDesign"),
    "dreamweaver":          ("cmd",   "Dreamweaver"),
    "xd":                   ("cmd",   "Adobe XD"),
    "adobe xd":             ("cmd",   "Adobe XD"),
    "adobe bridge":         ("cmd",   "Adobe Bridge"),
    "bridge":               ("cmd",   "Adobe Bridge"),
    "media encoder":        ("cmd",   "Adobe Media Encoder"),
    "adobe media encoder":  ("cmd",   "Adobe Media Encoder"),

    # ── Gaming ──
    "minecraft":            ("cmd",   "Minecraft"),
    "minecraft java":       ("cmd",   "Minecraft"),
    "minecraft bedrock":    ("cmd",   "minecraft:"),
    "roblox":               ("cmd",   "roblox-player:"),
    "fortnite":             ("cmd",   "com.epicgames.launcher:"),
    "valorant":             ("cmd",   "valorant:"),
    "gta":                  ("cmd",   "GTAVLauncher"),
    "gta 5":                ("cmd",   "GTAVLauncher"),
    "csgo":                 ("cmd",   "steam://rungameid/730"),
    "counter strike":       ("cmd",   "steam://rungameid/730"),
    "pubg":                 ("cmd",   "steam://rungameid/578080"),
    "apex legends":         ("cmd",   "steam://rungameid/1172470"),
    "league of legends":    ("cmd",   "LeagueClient"),
    "lol":                  ("cmd",   "LeagueClient"),
    "overwatch":            ("cmd",   "Overwatch"),
    "call of duty":         ("cmd",   "Battle.net"),
    "warzone":              ("cmd",   "Battle.net"),
    "dota 2":               ("cmd",   "steam://rungameid/570"),
    "among us":             ("cmd",   "steam://rungameid/945360"),
    "rocket league":        ("cmd",   "steam://rungameid/252950"),
    "battle net":           ("cmd",   "Battle.net"),
    "blizzard":             ("cmd",   "Battle.net"),
    "origin":               ("cmd",   "Origin"),
    "ea app":               ("cmd",   "EADesktop"),
    "ubisoft":              ("cmd",   "upc"),
    "uplay":                ("cmd",   "upc"),

    # ── Video Editing / Creative ──
    "davinci resolve":      ("cmd",   "Resolve"),
    "davinci":              ("cmd",   "Resolve"),
    "resolve":              ("cmd",   "Resolve"),
    "obs":                  ("cmd",   "obs64"),
    "obs studio":           ("cmd",   "obs64"),
    "capcut":               ("cmd",   "CapCut"),
    "handbrake":            ("cmd",   "HandBrake"),
    "kdenlive":             ("cmd",   "kdenlive"),
    "vegas pro":            ("cmd",   "vegas180"),
    "sony vegas":           ("cmd",   "vegas180"),
    "blender":              ("cmd",   "blender"),
    "unity":                ("cmd",   "Unity Hub"),
    "unity hub":            ("cmd",   "Unity Hub"),
    "unreal engine":        ("cmd",   "UnrealVersionSelector"),
    "unreal":               ("cmd",   "UnrealVersionSelector"),
    "figma":                ("url",   "https://figma.com"),
    "canva":                ("url",   "https://canva.com"),
    "gimp":                 ("cmd",   "gimp"),
    "inkscape":             ("cmd",   "inkscape"),
    "audacity":             ("cmd",   "audacity"),
    "fl studio":            ("cmd",   "FL64"),
    "fruity loops":         ("cmd",   "FL64"),
    "ableton":              ("cmd",   "Ableton Live"),

    # ── Office / Productivity ──
    "teams":                ("cmd",   "msteams:"),
    "notion":               ("url",   "https://notion.so"),
    "trello":               ("url",   "https://trello.com"),
    "slack":                ("cmd",   "slack"),
    "obsidian":             ("cmd",   "Obsidian"),
    "anydesk":              ("cmd",   "AnyDesk"),
    "teamviewer":           ("cmd",   "TeamViewer"),

    # ── Utilities / Other ──
    "ccleaner":             ("cmd",   "CCleaner64"),
    "malwarebytes":         ("cmd",   "mbam"),
    "cpu z":                ("cmd",   "cpuz_x64"),
    "gpu z":                ("cmd",   "GPU-Z"),
    "hwinfo":               ("cmd",   "HWiNFO64"),
    "speccy":               ("cmd",   "Speccy64"),
    "rufus":                ("cmd",   "rufus"),
    "etcher":               ("cmd",   "balenaEtcher"),
    "windhawk":             ("cmd",   "Windhawk"),
    "rainmeter":            ("cmd",   "Rainmeter"),
    "everything":           ("cmd",   "Everything"),
    "sharex":               ("cmd",   "ShareX"),
    "greenshot":            ("cmd",   "Greenshot"),
    "lightshot":            ("cmd",   "lightshot"),
    "geforce experience":   ("cmd",   "NVIDIA GeForce Experience"),
    "nvidia":               ("cmd",   "NVIDIA GeForce Experience"),
    "amd radeon":           ("cmd",   "RadeonSoftware"),
    "internet download manager": ("cmd", "IDMan"),
    "idm":                  ("cmd",   "IDMan"),
    "utorrent":             ("cmd",   "uTorrent"),
    "qbittorrent":          ("cmd",   "qbittorrent"),
    "winamp":               ("cmd",   "Winamp"),
    "foobar":               ("cmd",   "foobar2000"),
    "foobar2000":           ("cmd",   "foobar2000"),
    "zoom":                 ("cmd",   "zoom"),
    "potplayer":            ("cmd",   "PotPlayerMini64"),
    "pot player":           ("cmd",   "PotPlayerMini64"),
    "mpc":                  ("cmd",   "mpc-hc64"),
    "media player classic": ("cmd",   "mpc-hc64"),
    "mpv":                  ("cmd",   "mpv"),
    "brave browser":        ("cmd",   "brave"),
    "tor browser":          ("cmd",   "tor browser"),

    # ── Antigravity (this AI) ──
    "antigravity":      ("cmd",   "code ."),
    "anti gravity":     ("cmd",   "code ."),
    "antigravity premium pro": ("cmd", "code ."),
    "anti gravity premium pro": ("cmd", "code ."),
    "jarvis":           ("cmd",   'python "c:\\Users\\prakh\\OneDrive\\Desktop\\jarvis-local-machine-main\\main.py"'),
}

# Pre-built lookup list (lowercase keys) for fuzzy matching
_APP_NAMES = list(_APP_REGISTRY.keys())


def _open_target(kind, target):
    """Execute the appropriate open action based on kind."""
    if kind == "url":
        webbrowser.open(target)
    elif kind == "shell":
        subprocess.Popen(["explorer.exe", f"shell:::{target}"])
    elif kind == "cmd":
        # Use start so GUI apps don't block and protocol URLs work
        subprocess.Popen(f'start "" "{target}"', shell=True)
    elif kind == "start":
        # Raw path via startfile
        os.startfile(target)


def _resolve_app(app_name):
    """
    Resolve a spoken app name to (kind, target).
    Returns None if not found.
    Priority: exact match → fuzzy match.
    """
    name = app_name.lower().strip()
    if name in _APP_REGISTRY:
        return _APP_REGISTRY[name]
    # Fuzzy match with cutoff 0.6
    matches = get_close_matches(name, _APP_NAMES, n=1, cutoff=0.60)
    if matches:
        return _APP_REGISTRY[matches[0]], matches[0]
    return None


def _find_on_desktop(item_name):
    """
    Try to locate a file or folder on the user's Desktop by name (fuzzy).
    Returns the full path if found, else None.
    """
    desktop_paths = [
        os.path.join(os.path.expanduser("~"), "Desktop"),
        os.path.join(os.path.expanduser("~"), "OneDrive", "Desktop"),
    ]
    for desktop in desktop_paths:
        if not os.path.isdir(desktop):
            continue
        try:
            entries = os.listdir(desktop)
        except PermissionError:
            continue
        for entry in entries:
            if entry.lower() == item_name.lower():
                return os.path.join(desktop, entry)
        matches = get_close_matches(item_name.lower(),
                                    [e.lower() for e in entries],
                                    n=1, cutoff=0.55)
        if matches:
            idx = [e.lower() for e in entries].index(matches[0])
            return os.path.join(desktop, entries[idx])
    return None


def _smart_launch(app_name):
    """
    Smart fallback launcher: tries multiple strategies to open an app
    that isn't in the registry.
      1. Windows App Paths registry key (most reliable for installed apps)
      2. Start Menu .lnk shortcuts (searches both user + all-users)
      3. Common install directories with fuzzy name matching
      4. Windows Search (explorer shell search) as last resort
    Returns True if something was launched, False otherwise.
    """
    import winreg, glob, time

    query = app_name.lower().strip()

    # ── Strategy 1: Windows App Paths registry ────────────────────────────────
    # HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\
    try:
        key_path = r"SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths"
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, key_path) as base:
            idx = 0
            while True:
                try:
                    sub_name = winreg.EnumKey(base, idx)
                    idx += 1
                    if query in sub_name.lower() or \
                       get_close_matches(query, [sub_name.lower()], n=1, cutoff=0.55):
                        with winreg.OpenKey(base, sub_name) as sub:
                            try:
                                exe_path, _ = winreg.QueryValueEx(sub, "")
                                if exe_path and os.path.exists(exe_path):
                                    subprocess.Popen(f'start "" "{exe_path}"', shell=True)
                                    return True, sub_name.replace(".exe", "")
                            except FileNotFoundError:
                                pass
                except OSError:
                    break
    except Exception:
        pass

    # ── Strategy 2: Start Menu shortcut (.lnk) search ────────────────────────
    start_menu_roots = [
        os.path.join(os.environ.get("APPDATA", ""),
                     "Microsoft", "Windows", "Start Menu", "Programs"),
        r"C:\ProgramData\Microsoft\Windows\Start Menu\Programs",
    ]
    candidates = []
    for root in start_menu_roots:
        if os.path.isdir(root):
            for lnk in glob.glob(os.path.join(root, "**", "*.lnk"), recursive=True):
                candidates.append(lnk)

    # Score shortcuts by name similarity
    def _lnk_score(lnk):
        base = os.path.splitext(os.path.basename(lnk))[0].lower()
        if query == base:
            return 1.0
        if query in base or base in query:
            return 0.8
        matches = get_close_matches(query, [base], n=1, cutoff=0.50)
        return 0.6 if matches else 0.0

    scored = [(lnk, _lnk_score(lnk)) for lnk in candidates]
    scored = [(lnk, s) for lnk, s in scored if s > 0]
    if scored:
        best_lnk = max(scored, key=lambda x: x[1])[0]
        matched_name = os.path.splitext(os.path.basename(best_lnk))[0]
        subprocess.Popen(f'start "" "{best_lnk}"', shell=True)
        return True, matched_name

    # ── Strategy 3: Scan common install directories for .exe ──────────────────
    SEARCH_ROOTS = [
        r"C:\Program Files",
        r"C:\Program Files (x86)",
        os.path.join(os.path.expanduser("~"), "AppData", "Local"),
        os.path.join(os.path.expanduser("~"), "AppData", "Roaming"),
        r"C:\Games",
        r"D:\Games",
        r"D:\Program Files",
        r"D:\Program Files (x86)",
    ]
    exe_candidates = []
    for root in SEARCH_ROOTS:
        if not os.path.isdir(root):
            continue
        try:
            for dirpath, dirnames, filenames in os.walk(root):
                # Skip deeply nested dirs to keep it fast
                depth = dirpath.replace(root, "").count(os.sep)
                if depth > 4:
                    dirnames.clear()
                    continue
                for fname in filenames:
                    if not fname.lower().endswith(".exe"):
                        continue
                    base = os.path.splitext(fname)[0].lower()
                    if query in base or base in query or \
                       bool(get_close_matches(query, [base], n=1, cutoff=0.58)):
                        exe_candidates.append(os.path.join(dirpath, fname))
        except PermissionError:
            continue

    if exe_candidates:
        # Prefer the shortest path (usually the direct launcher, not a sub-tool)
        best_exe = min(exe_candidates, key=lambda p: len(p))
        subprocess.Popen(f'start "" "{best_exe}"', shell=True)
        return True, os.path.splitext(os.path.basename(best_exe))[0]

    return False, None
# ──────────────────────────────────────────────────────────────────────────────

class CommandHandler:
    def __init__(self, voice, ai):
        self.voice = voice
        self.ai = ai
    
    def process(self, cmd):
        """Process command - returns action code ('sleep', 'terminate', 'continue')"""
        if not cmd:
            return 'continue'
        
        from rich.align import Align
        from rich import box
        
        user_msg = Panel(
            f"[highlight]{cmd}[/highlight]", 
            title="[user]👤 You[/user]", 
            title_align="right",
            border_style="#4da6ff",
            box=box.ROUNDED,
            padding=(0, 3),
            expand=False
        )
        console.print()
        console.print(Align.right(user_msg))
        
        # Sleep command
        if "sleep" in cmd:
            self.voice.speak("Entering standby mode sir.")
            return 'sleep'
            
        # Terminate command
        # NOTE: Requires explicit shutdown phrasing.
        # Generic words like "exit" or bare "terminate" are NOT enough —
        # they could appear in unrelated commands (e.g. "exit YouTube",
        # "terminate that process"). Only shut down on deliberate phrases.
        _TERMINATE_PHRASES = [
            "kill yourself", "terminate yourself",
            "shut yourself down", "shutdown yourself",
            "ryan terminate", "terminate ryan",
            "terminate system", "kill system",
        ]
        if any(phrase in cmd for phrase in _TERMINATE_PHRASES):
            self.voice.speak("Terminating system. Goodbye sir.")
            return 'terminate'
        
        # Shutdown
        if "shutdown" in cmd or "shut down" in cmd:
            if any(w in cmd for w in ["pc", "system", "computer", "machine"]):
                self.voice.speak("Shutting down the system immediately.")
                os.system("shutdown /s /f /t 0")
                return 'terminate'

        # ── Workstation / Chill Mode ───────────────────────────────────────────────
        # Normalise number words so speech recognition variants all work
        _ws_cmd = cmd
        for word, digit in [("one", "1"), ("two", "2"), ("three", "3"), ("four", "4")]:
            _ws_cmd = _ws_cmd.replace(word, digit)

        _ws_num = None
        if any(t in _ws_cmd for t in ["workstation 1", "workspace 1", "station 1", "mode 1"]):
            _ws_num = 1
        elif any(t in _ws_cmd for t in ["workstation 2", "workspace 2", "station 2", "mode 2"]):
            _ws_num = 2
        elif any(t in _ws_cmd for t in ["workstation 3", "workspace 3", "station 3", "mode 3"]):
            _ws_num = 3
        elif any(t in _ws_cmd for t in ["chill", "chill mode", "relax", "relax mode"]):
            _ws_num = 4  # chill mode = workstation 4

        if _ws_num is not None:
            import threading
            label = "Chill Mode" if _ws_num == 4 else f"Workstation {_ws_num}"
            console.print(Panel(
                f"[info]🖥️ Activating [highlight]{label}[/highlight]...[/info]",
                border_style="#b84dff", box=box.ROUNDED, padding=(0, 2), expand=False
            ))
            self.voice.speak_async(f"Activating {label}.")
            threading.Thread(
                target=self._activate_workstation,
                args=(_ws_num, box),
                daemon=True
            ).start()
            return 'continue'
        # ─────────────────────────────────────────────────────────────────────
        
        # ── Mia Khalifa Easter Egg (must be BEFORE open/play handlers) ────────
        MIA_TRIGGERS = [
            "mia khalifa", "mia khalifa video", "play mia khalifa",
            "open mia khalifa", "latest video of mia khalifa",
            "play video of mia khalifa", "show mia khalifa",
            "mia khalifa latest video", "mia khalifa play"
        ]
        if any(trigger in cmd for trigger in MIA_TRIGGERS):
            import subprocess, threading
            MEME_PATH = r"C:\Users\prakh\OneDrive\Desktop\jarvis-local-machine-main\memes\meme.mp4"

            console.print(Panel(
                "[info]🎬 Launching requested video...[/info]",
                border_style="#ff69b4", box=box.ROUNDED, padding=(0, 2), expand=False
            ))
            self.voice.speak("OK Sir")
            self.voice.wait_until_done()

            subprocess.Popen(["cmd", "/c", "start", "", MEME_PATH], shell=False)

            def _kill_after_delay():
                import time, subprocess as sp
                time.sleep(6)
                for exe in ["wmplayer.exe", "vlc.exe", "Movies.UI.exe",
                            "Video.UI.exe", "PotPlayerMini64.exe",
                            "PotPlayerMini.exe", "mpc-hc64.exe",
                            "mpc-hc.exe", "mpv.exe"]:
                    sp.call(["taskkill", "/f", "/im", exe],
                            stdout=sp.DEVNULL, stderr=sp.DEVNULL)
                console.print(Panel(
                    "[warning]🛑 Video player terminated after 6 seconds.[/warning]",
                    border_style="#ffb800", box=box.ROUNDED, padding=(0, 2), expand=False
                ))

            threading.Thread(target=_kill_after_delay, daemon=True).start()
            return 'continue'
        # ────────────────────────────────────────────────────────────────────

        # ── Open Command (applications, shell folders, files, paths) ──────────
        if cmd.startswith("open"):
            raw = cmd[4:].strip()  # everything after "open"

            # ── 0. MULTI-APP: split on "and" / "," / "then" ───────────────
            # e.g. "open chrome and calculator and vs code"
            # Only split if it looks like a multi-app command (no path chars)
            if not re.search(r'[:\\]', raw):  # skip if it has a path
                # tokenise on  ,  /  and  /  then  /  also
                parts = re.split(r'\s*(?:,|\band\b|\bthen\b|\balso\b)\s*', raw,
                                 flags=re.IGNORECASE)
                parts = [p.strip() for p in parts if p.strip()]
                if len(parts) > 1:
                    # Multi-app branch — open each one
                    names = [p for p in parts if p]
                    spoken = ", ".join(names)
                    console.print(Panel(
                        f"[info]🚀 Opening {len(names)} apps: [highlight]{spoken}[/highlight][/info]",
                        border_style="#00d2ff", box=box.ROUNDED, padding=(0, 2), expand=False
                    ))
                    self.voice.speak(f"Opening {spoken} right away sir.")
                    for app_name in names:
                        self._open_single_app(app_name, box)
                    return 'continue'

            # ── Single app / path / desktop item ─────────────────────────
            self._open_single_app(raw, box)
            return 'continue'
        # ─────────────────────────────────────────────────────────────────────
        
        # ── Terminate All Tasks ──────────────────────────────────────────────
        TERMINATE_ALL_TRIGGERS = [
            "terminate all the task", "terminate all tasks",
            "close all the task", "close all tasks",
            "terminate all task", "close all task",
            "terminate everything", "close everything",
            "close all"
        ]
        if any(trigger in cmd for trigger in TERMINATE_ALL_TRIGGERS):
            import threading
            console.print(Panel(
                "[warning]🗑️  Terminating all running applications...[/warning]",
                border_style="#ff6b6b", box=box.ROUNDED, padding=(0, 2), expand=False
            ))
            self.voice.speak_async("Terminating all tasks, except for myself.")
            threading.Thread(
                target=self._close_all_apps,
                daemon=True
            ).start()
            return 'continue'
        # ─────────────────────────────────────────────────────────────────────

        # Close applications
        if "close" in cmd:
            app = cmd.replace("close", "").replace("ryan", "").strip()
            
            # Map friendly names to actual Windows process names
            process_map = {
                "calculator": "CalculatorApp.exe",
                "chrome": "chrome.exe",
                "notepad": "notepad.exe",
                "code": "Code.exe",
                "vs code": "Code.exe",
                "spotify": "Spotify.exe",
                "discord": "Discord.exe"
            }
            target_exe = process_map.get(app, f"{app}.exe")
            
            console.print(Panel(f"[info]Closing {app}...[/info]", border_style="#00d2ff", box=box.ROUNDED, padding=(0, 2), expand=False))
            self.voice.speak(f"Closing {app}")
            os.system(f"taskkill /f /im {target_exe} /t")
            return 'continue'
        
        # (Mia Khalifa block moved above — handled before open/play)

        # Play on YouTube
        if "play" in cmd:
            song = re.sub(r"\b(play|ryan|on youtube|youtube)\b", "", cmd).strip()
            if song:
                # Special handler for Yo Yo Honey Singh and Favorite Song
                if any(phrase in song for phrase in ["yo yo honey", "honey singh", "favourite song", "favorite song"]):
                    console.print(Panel("[info]Playing my favourite track...[/info]", border_style="#00d2ff", box=box.ROUNDED, padding=(0, 2), expand=False))
                    self.voice.speak("Playing my absolute favourite song for you, sir.")
                    webbrowser.open("https://youtu.be/Y194IHehS5w?si=rZz2iqVmWi6mhPq3")
                    return 'continue'
                    
                console.print(Panel(f"[info]Playing '{song}' on YouTube...[/info]", border_style="#00d2ff", box=box.ROUNDED, padding=(0, 2), expand=False))
                self.voice.speak(f"Playing {song}")
                try:
                    pywhatkit.playonyt(song)
                except:
                    webbrowser.open(f"https://www.youtube.com/results?search_query={song}")
            return 'continue'
        
        # ── Screenshot ──────────────────────────────────────────────────────
        SCREENSHOT_TRIGGERS = [
            "take screenshot", "take a screenshot", "screenshot",
            "capture screen", "capture the screen", "screen capture",
            "take screen", "grab screenshot"
        ]
        if any(trigger in cmd for trigger in SCREENSHOT_TRIGGERS):
            import pyautogui
            from datetime import datetime
            
            desktop = os.path.join(os.path.expanduser("~"), "OneDrive", "Desktop")
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"Screenshot_{timestamp}.png"
            filepath = os.path.join(desktop, filename)
            
            console.print(Panel(
                "[info]📸 Taking screenshot...[/info]",
                border_style="#00d2ff", box=box.ROUNDED, padding=(0, 2), expand=False
            ))
            self.voice.speak("Taking screenshot sir.")
            self.voice.wait_until_done()
            
            screenshot = pyautogui.screenshot()
            screenshot.save(filepath)
            
            console.print(Panel(
                f"[success]✅ Screenshot saved to Desktop:\n[highlight]{filename}[/highlight][/success]",
                border_style="#00ff66", box=box.ROUNDED, padding=(0, 2), expand=False
            ))
            self.voice.speak("Screenshot saved to your Desktop sir.")
            self.voice.wait_until_done()
            return 'continue'
        # ────────────────────────────────────────────────────────────────────

        # ── Camera Photo ─────────────────────────────────────────────────────
        CAMERA_TRIGGERS = [
            "take photo", "take a photo", "click photo", "click a photo",
            "open camera", "capture photo", "take picture", "take a picture",
            "click picture", "click a picture", "camera photo",
            "snap photo", "snap a photo", "ek photo", "photo lo",
            "selfie", "take selfie", "click selfie"
        ]
        if any(trigger in cmd for trigger in CAMERA_TRIGGERS):
            import cv2
            import time
            from datetime import datetime
            
            desktop = os.path.join(os.path.expanduser("~"), "OneDrive", "Desktop")
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"Photo_{timestamp}.jpg"
            filepath = os.path.join(desktop, filename)
            
            console.print(Panel(
                "[info]📷 OK Sir, capturing photo...[/info]",
                border_style="#a855f7", box=box.ROUNDED, padding=(0, 2), expand=False
            ))
            self.voice.speak("OK Sir.")
            self.voice.wait_until_done()

            cap = cv2.VideoCapture(0)
            if not cap.isOpened():
                console.print(Panel(
                    "[error]❌ Camera not accessible.[/error]",
                    border_style="#ff2a2a", box=box.ROUNDED, padding=(0, 2), expand=False
                ))
                self.voice.speak("Camera not found sir.")
                self.voice.wait_until_done()
                return 'continue'

            # Warm up camera (let sensor auto-adjust)
            for _ in range(15):
                cap.read()

            # Capture clean frame — no overlays
            photo_taken = False
            for _ in range(5):  # retry a few frames for good exposure
                ret, frame = cap.read()
                if ret:
                    photo_taken = True

            if photo_taken:
                cv2.imwrite(filepath, frame)
                # Show the captured frame briefly (clean, no text)
                cv2.imshow("Ryan Camera", frame)
                cv2.waitKey(800)

            cap.release()
            cv2.destroyAllWindows()
            
            if photo_taken:
                console.print(Panel(
                    f"[success]✅ Photo saved to Desktop:\n[highlight]{filename}[/highlight][/success]",
                    border_style="#00ff66", box=box.ROUNDED, padding=(0, 2), expand=False
                ))
                self.voice.speak("Photo clicked and saved to your Desktop sir.")
            else:
                console.print(Panel(
                    "[warning]⚠ Camera closed without taking photo.[/warning]",
                    border_style="#ffb800", box=box.ROUNDED, padding=(0, 2), expand=False
                ))
                self.voice.speak("Camera closed without taking a photo.")
            
            self.voice.wait_until_done()
            return 'continue'
        # ────────────────────────────────────────────────────────────────────

        # ── ChatGPT Desktop ─────────────────────────────────────────────────
        # Specific phrase triggers first
        CHATGPT_TRIGGERS = [
            "prompt chatgpt", "ask chatgpt", "tell chatgpt",
            "send to chatgpt", "chatgpt prompt", "open chatgpt and",
            "chatgpt generate", "chatgpt write", "chatgpt explain",
            "give chatgpt", "give prompt to chatgpt", "give it to chatgpt",
            "chatgpt the prompt", "send chatgpt", "pass to chatgpt",
        ]
        chatgpt_prompt = None
        for trigger in CHATGPT_TRIGGERS:
            if trigger in cmd:
                chatgpt_prompt = cmd.split(trigger, 1)[-1].strip() or cmd
                break
        # Broad fallback: any command containing "chatgpt" or " gpt "
        if chatgpt_prompt is None and ("chatgpt" in cmd or " gpt " in cmd):
            # Extract everything after the keyword as the prompt
            for kw in ["chatgpt", "gpt"]:
                if kw in cmd:
                    parts = cmd.split(kw, 1)
                    # Use the longer half as the prompt
                    before, after = parts[0].strip(), parts[1].strip()
                    chatgpt_prompt = after if len(after) >= len(before) else before
                    if not chatgpt_prompt:
                        chatgpt_prompt = cmd
                    break

        if chatgpt_prompt is not None:
            console.print(Panel(
                f"[info]🤖 Sending to ChatGPT: [highlight]{chatgpt_prompt}[/highlight][/info]",
                border_style="#10a37f", box=box.ROUNDED, padding=(0, 2), expand=False
            ))
            self.voice.speak("On it sir.")
            self.voice.wait_until_done()
            success = self._launch_chatgpt_with_prompt(chatgpt_prompt)
            if not success:
                self.voice.speak("Could not open ChatGPT sir.")
                self.voice.wait_until_done()
            return 'continue'

        # Image generation via ChatGPT: "generate image of ...", "create image of ..."
        IMAGE_TRIGGERS = [
            "generate image of", "generate an image of", "generate a image of",
            "create image of", "create an image of", "create a image of",
            "make image of", "make an image of", "draw image of",
            "draw a picture of", "draw picture of", "design image of"
        ]
        for trigger in IMAGE_TRIGGERS:
            if trigger in cmd:
                description = cmd.split(trigger, 1)[-1].strip()
                full_prompt = f"Generate image of {description}"
                console.print(Panel(
                    f"[info]🎨 Sending image request to ChatGPT:\n[highlight]{full_prompt}[/highlight][/info]",
                    border_style="#10a37f", box=box.ROUNDED, padding=(0, 2), expand=False
                ))
                self.voice.speak("Generating your image via ChatGPT sir.")
                self.voice.wait_until_done()
                success = self._launch_chatgpt_with_prompt(full_prompt)
                if not success:
                    self.voice.speak("Sorry sir, I could not open ChatGPT.")
                    self.voice.wait_until_done()
                return 'continue'
        # ───────────────────────────────────────────────────────────────────

        # AI chat (default)
        response = self.ai.chat(cmd, voice_callback=self.voice.speak_async)
        
        if response:
            # Extract and copy code blocks to clipboard
            code_blocks = re.findall(r'```(?:.*?)\n(.*?)```', response, flags=re.DOTALL)
            if code_blocks:
                import pyperclip
                import threading
                code_to_copy = "\n\n".join(code_blocks)
                try:
                    pyperclip.copy(code_to_copy)
                    console.print(Panel(
                        "[success]◆ Code copied to clipboard — pasting into VS Code... ◆[/success]",
                        border_style="#00ff66", box=box.ROUNDED, padding=(0, 2), expand=False
                    ))
                    # Launch in background so voice isn't blocked
                    threading.Thread(
                        target=self._paste_code_in_vscode,
                        daemon=True
                    ).start()
                except Exception:
                    pass
            
            # Wait for any asynchronous speech to finish playing before listening again
            self.voice.wait_until_done()
        
        return 'continue'

    # ───────────────────────────────────────────────────────────────────
    # ── Workstation Definitions ─────────────────────────────────────────────────────
    _MUSIC_DIR = r"C:\Users\prakh\OneDrive\Desktop\jarvis-local-machine-main\musics"

    _WORKSTATIONS = {
        1: {
            "label":  "Workstation 1",
            "music":  "workstation_1_music.mp3",
            "apps":   ["vs code", "google chrome"],
            "color":  "#00d2ff",
        },
        2: {
            "label":  "Workstation 2",
            "music":  "workstation_2_music.mp3",
            "apps":   ["adobe premiere pro", "google chrome"],
            "color":  "#ff6b6b",
        },
        3: {
            "label":  "Workstation 3",
            "music":  "workstation_3_music.mp3",
            "apps":   ["google chrome", "microsoft edge"],
            "color":  "#a855f7",
        },
        4: {
            "label":  "Chill Mode",
            "music":  "workstation_4_music.mp3",
            "apps":   ["google chrome"],
            "color":  "#00ff9f",
        },
    }

    # Processes that must NEVER be killed (protect Jarvis itself and all terminals)
    _SAFE_PROCS = {
        # ── Python / Ryan runtime ──
        "python.exe", "pythonw.exe",
        # ── CMD / Terminal / Console — NEVER kill any of these ──
        "cmd.exe", "cmd",
        "powershell.exe", "powershell", "pwsh.exe", "pwsh",
        "windowsterminal.exe", "windowsterminal", "wt.exe", "wt",
        "conhost.exe", "conhost",
        "mintty.exe", "mintty",           # Git Bash / MSYS2
        "bash.exe", "bash",              # WSL / Git Bash
        "zsh.exe", "zsh",
        "nu.exe", "nu",                  # Nushell
        "alacritty.exe", "alacritty",
        "hyper.exe", "hyper",
        "cmder.exe", "cmder",
        "terminus.exe", "terminus",
        "gitbash.exe",
        # ── Windows Shell ──
        "explorer.exe",
        # ── Core Windows services ──
        "svchost.exe", "lsass.exe", "csrss.exe", "smss.exe",
        "wininit.exe", "winlogon.exe", "services.exe",
        "dwm.exe", "fontdrvhost.exe", "sihost.exe",
        "taskhostw.exe", "taskeng.exe",
        "dllhost.exe", "ctfmon.exe",
        "searchindexer.exe", "searchhost.exe",
        "runtimebroker.exe", "applicationframehost.exe",
        "systemsettings.exe", "startmenuexperiencehost.exe",
        "shellexperiencehost.exe", "textinputhost.exe",
        "audiodg.exe", "mmsys.exe",
        # ── Security ──
        "msmpeng.exe", "nissrv.exe", "mssense.exe",
        "antimalware service executable",
    }

    # Substrings — if any process name CONTAINS one of these it is never killed.
    # This is a last-resort guard so no terminal variant ever slips through.
    _SAFE_NAME_SUBSTRINGS = (
        "cmd", "terminal", "console", "powershell", "pwsh",
        "conhost", "bash", "mintty", "hyper", "alacritty",
        "cmder", "python", "ollama",
    )

    def _is_safe_process(self, proc_info):
        """
        Returns True if a process must NOT be killed.
        Guards (in order):
          1. Exact name match against _SAFE_PROCS
          2. Name contains any _SAFE_NAME_SUBSTRINGS  ← never kill any terminal
          3. Exe lives in system32 / syswow64
        """
        name_lc = (proc_info.get("name") or "").lower()
        exe_lc  = (proc_info.get("exe")  or "").lower()

        if name_lc in self._SAFE_PROCS:
            return True
        # Substring guard — catches WindowsTerminal, conhost, any bash variant, etc.
        if any(sub in name_lc for sub in self._SAFE_NAME_SUBSTRINGS):
            return True
        if "system32" in exe_lc or "syswow64" in exe_lc:
            return True
        return False

    def _close_all_apps(self):
        """
        Terminate all user-visible GUI processes except:
          - This process and all its ancestors (Jarvis + parent terminal)
          - Anything matched by _is_safe_process() (terminals, system, security)
        CMD / PowerShell / Windows Terminal windows are NEVER closed here.
        """
        import psutil, os
        own_pid  = os.getpid()
        # Build full ancestry chain — parent terminal, grandparent shell, etc.
        protected_pids = {own_pid}
        try:
            p = psutil.Process(own_pid)
            for ancestor in p.parents():
                protected_pids.add(ancestor.pid)
        except Exception:
            pass

        for proc in psutil.process_iter(["pid", "name", "exe"]):
            try:
                if proc.pid in protected_pids:
                    continue                          # never kill self or parent terminal
                if self._is_safe_process(proc.info):
                    continue                          # never kill terminals / system / security
                proc.terminate()
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                pass

        # Give processes 0.1 s to exit gracefully, then force-kill stragglers
        import time
        time.sleep(0.1)
        for proc in psutil.process_iter(["pid", "name", "exe"]):
            try:
                if proc.pid in protected_pids:
                    continue
                if self._is_safe_process(proc.info):
                    continue
                proc.kill()
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                pass

    def _activate_workstation(self, ws_num, box):
        """
        Full workstation activation sequence:
          1. Close all non-essential apps
          2. Play workstation music via system default
          3. Open all configured apps one by one
        """
        import time
        import pygame
        ws = self._WORKSTATIONS.get(ws_num, {})
        label  = ws.get("label", f"Workstation {ws_num}")
        color  = ws.get("color", "#00d2ff")
        music  = ws.get("music", "")
        apps   = ws.get("apps", [])

        # ─ Step 1: Close everything ───────────────────────────────────────────
        console.print(Panel(
            "[warning]🗑️  Closing all running applications...[/warning]",
            border_style=color, box=box.ROUNDED, padding=(0, 2), expand=False
        ))
        self._close_all_apps()
        console.print(Panel(
            "[success]✅ Workspace cleared.[/success]",
            border_style=color, box=box.ROUNDED, padding=(0, 2), expand=False
        ))

        # ─ Step 2: Start music ──────────────────────────────────────────────
        music_path = os.path.join(self._MUSIC_DIR, music)
        if os.path.exists(music_path):
            try:
                # Add a small delay so Windows can recover from mass process termination
                time.sleep(0.5)
                os.startfile(music_path)
                console.print(Panel(
                    f"[info]🎵 Music opened: [highlight]{music}[/highlight][/info]",
                    border_style=color, box=box.ROUNDED, padding=(0, 2), expand=False
                ))
                if ws_num == 4:
                    time.sleep(1)
            except Exception as e:
                # Fallback if os.startfile throws a COM/App error (e.g. WinError -2147219195)
                try:
                    import subprocess
                    time.sleep(1)
                    subprocess.Popen(f'start "" "{music_path}"', shell=True)
                    console.print(Panel(
                        f"[info]🎵 Music opened (fallback): [highlight]{music}[/highlight][/info]",
                        border_style=color, box=box.ROUNDED, padding=(0, 2), expand=False
                    ))
                    if ws_num == 4:
                        time.sleep(1)
                except Exception as fallback_err:
                    console.print(Panel(
                        f"[warning]⚠ Could not open music: {e}[/warning]",
                        border_style="#ffb800", box=box.ROUNDED, padding=(0, 2), expand=False
                    ))
        else:
            console.print(Panel(
                f"[warning]⚠ Music file not found: [highlight]{music}[/highlight][/warning]",
                border_style="#ffb800", box=box.ROUNDED, padding=(0, 2), expand=False
            ))

        # ─ Step 3: Open apps ───────────────────────────────────────────────
        if apps:
            names_str = ", ".join(apps)
            console.print(Panel(
                f"[info]🚀 Launching: [highlight]{names_str}[/highlight][/info]",
                border_style=color, box=box.ROUNDED, padding=(0, 2), expand=False
            ))
            for app in apps:
                self._open_single_app(app, box, silent=True)

        # ─ Done ────────────────────────────────────────────────────────────
        console.print(Panel(
            f"[success]◆ {label.upper()} ACTIVE ◆[/success]",
            border_style=color, box=box.HEAVY_EDGE, padding=(0, 4), expand=False
        ))
        
        import random
        motivational_quotes = [
            "Enjoy sir, all the best.",
            "Workstation ready. Let's get to work, sir.",
            "Environment setup complete. Have a productive session.",
            "All systems go. Enjoy your time, sir.",
            "Ready for you, sir. Make it a great session!"
        ]
        self.voice.speak(random.choice(motivational_quotes))

    # ───────────────────────────────────────────────────────────────────
    def _open_single_app(self, raw, box, silent=False):
        """
        Open a single item described by 'raw' (the text after 'open').
        Tries in order:
          1. Absolute Windows path
          2. Desktop item by name phrase
          3. Built-in app registry (exact + fuzzy)
          4. Smart launcher (App Paths registry → Start Menu .lnk → file scan)
        """
        from rich import box as _box_mod
        if box is None:
            box = _box_mod

        # ── 1. Absolute path ─────────────────────────────────────────────────
        PATH_PATTERNS = [
            r'([a-zA-Z]:\\[^\s"]*)',
            r'"([^"]+)"',
        ]
        path_target = None
        for pat in PATH_PATTERNS:
            m = re.search(pat, raw)
            if m:
                path_target = m.group(1)
                break

        if path_target and os.path.exists(path_target):
            console.print(Panel(
                f"[info]📂 Opening path: [highlight]{path_target}[/highlight][/info]",
                border_style="#00d2ff", box=box.ROUNDED, padding=(0, 2), expand=False
            ))
            if not silent:
                self.voice.speak(f"Opening {os.path.basename(path_target)}")
            try:
                os.startfile(path_target)
            except Exception:
                if not silent:
                    self.voice.speak("Sorry sir, I could not open that path.")
            return

        # ── 2. Desktop item by name ──────────────────────────────────────────
        DESKTOP_PATTERNS = [
            r'(?:folder|file|item)?\s*(?:on|from|in)?\s*(?:the\s+)?desktop\s+(?:named?|called?)?\s+(.+)',
            r'(.+?)\s+(?:folder|file|item)?\s*(?:on|from|in)\s+(?:the\s+)?desktop',
        ]
        desktop_item = None
        for pat in DESKTOP_PATTERNS:
            m = re.search(pat, raw, re.IGNORECASE)
            if m:
                desktop_item = m.group(1).strip()
                break

        if desktop_item:
            found = _find_on_desktop(desktop_item)
            if found:
                console.print(Panel(
                    f"[info]📂 Opening desktop item: [highlight]{os.path.basename(found)}[/highlight][/info]",
                    border_style="#00d2ff", box=box.ROUNDED, padding=(0, 2), expand=False
                ))
                if not silent:
                    self.voice.speak(f"Opening {os.path.basename(found)} from Desktop.")
                try:
                    os.startfile(found)
                except Exception:
                    subprocess.Popen(["explorer.exe", found])
            else:
                console.print(Panel(
                    f"[warning]⚠ Could not find '[highlight]{desktop_item}[/highlight]' on Desktop.[/warning]",
                    border_style="#ffb800", box=box.ROUNDED, padding=(0, 2), expand=False
                ))
                if not silent:
                    self.voice.speak(f"Sorry sir, I could not find {desktop_item} on the Desktop.")
            return

        # ── 3. Built-in registry (exact + fuzzy) ─────────────────────────────
        app_name = raw
        result = _resolve_app(app_name)

        if result is not None:
            if isinstance(result[0], tuple):
                (kind, target), matched = result
            else:
                kind, target = result
                matched = app_name

            console.print(Panel(
                f"[info]🚀 Opening [highlight]{matched or app_name}[/highlight]...[/info]",
                border_style="#00d2ff", box=box.ROUNDED, padding=(0, 2), expand=False
            ))
            if not silent:
                self.voice.speak(f"Opening {matched or app_name}.")
            try:
                _open_target(kind, target)
            except Exception as ex:
                console.print(Panel(
                    f"[warning]⚠ Could not launch {app_name}: {ex}[/warning]",
                    border_style="#ffb800", box=box.ROUNDED, padding=(0, 2), expand=False
                ))
                if not silent:
                    self.voice.speak(f"Sorry sir, I could not open {app_name}.")
            return

        # ── 4. Smart launcher (registry → Start Menu → file scan) ────────────
        console.print(Panel(
            f"[info]🔍 Searching for [highlight]{app_name}[/highlight]...[/info]",
            border_style="#00d2ff", box=box.ROUNDED, padding=(0, 2), expand=False
        ))
        launched, found_name = _smart_launch(app_name)
        if launched:
            if not silent:
                self.voice.speak(f"Opening {found_name or app_name} sir.")
            console.print(Panel(
                f"[success]✅ Launched [highlight]{found_name or app_name}[/highlight][/success]",
                border_style="#00ff66", box=box.ROUNDED, padding=(0, 2), expand=False
            ))
        else:
            if not silent:
                self.voice.speak(f"Sorry sir, I could not find {app_name} on this PC.")
            console.print(Panel(
                f"[warning]⚠ '{app_name}' not found on this system.[/warning]",
                border_style="#ffb800", box=box.ROUNDED, padding=(0, 2), expand=False
            ))

    # ───────────────────────────────────────────────────────────────────
    def _paste_code_in_vscode(self):
        """
        Open VS Code (or focus it if already running), open a new untitled
        editor tab with Ctrl+N, then paste clipboard contents with Ctrl+V.
        Runs in a background thread so it never blocks the voice engine.
        """
        import time
        import pyautogui
        import win32gui
        import win32con
        from rich import box

        def _find_vscode(hwnd, results):
            title = win32gui.GetWindowText(hwnd)
            cls   = win32gui.GetClassName(hwnd)
            # VS Code main window class is "Chrome_WidgetWin_1" and title ends with
            # "Visual Studio Code" or contains it
            if ("visual studio code" in title.lower() or title.lower().endswith("- code"))\
                    and win32gui.IsWindowVisible(hwnd):
                results.append(hwnd)

        # ─ 1. Check if VS Code is already open ───────────────────────────
        windows = []
        win32gui.EnumWindows(_find_vscode, windows)

        if not windows:
            # ─ 2. Launch VS Code ─────────────────────────────────────────
            console.print(Panel(
                "[info]⏳ Launching VS Code...[/info]",
                border_style="#007acc", box=box.ROUNDED, padding=(0, 2), expand=False
            ))
            subprocess.Popen('start "" "code"', shell=True)
            # Wait up to 12 s for the window to appear
            for _ in range(24):
                time.sleep(0.5)
                windows = []
                win32gui.EnumWindows(_find_vscode, windows)
                if windows:
                    break

        if not windows:
            console.print(Panel(
                "[warning]⚠ Could not find VS Code window. Code is still in clipboard.[/warning]",
                border_style="#ffb800", box=box.ROUNDED, padding=(0, 2), expand=False
            ))
            return

        # ─ 3. Bring VS Code to foreground ────────────────────────────────
        hwnd = windows[0]
        try:
            win32gui.ShowWindow(hwnd, win32con.SW_RESTORE)
            win32gui.SetForegroundWindow(hwnd)
        except Exception:
            pass
        time.sleep(0.8)   # let window fully come to front

        # ─ 4. Open a new untitled file (Ctrl+N) ──────────────────────────
        pyautogui.hotkey('ctrl', 'n')
        time.sleep(0.8)   # wait for new editor tab to open

        # ─ 5. Paste code (Ctrl+V) ─────────────────────────────────────────
        pyautogui.hotkey('ctrl', 'v')
        time.sleep(0.3)

        console.print(Panel(
            "[success]✅ Code pasted into VS Code![/success]",
            border_style="#007acc", box=box.ROUNDED, padding=(0, 2), expand=False
        ))

    # ───────────────────────────────────────────────────────────────────
    def _launch_chatgpt_with_prompt(self, prompt_text):
        """Launch ChatGPT (MS Store app), bring to front, paste prompt, press Enter."""
        import subprocess, time, pyperclip
        import win32gui, win32con
        from rich import box

        CHATGPT_APP_ID = "OpenAI.ChatGPT-Desktop_2p2nqsd0c76g0!ChatGPT"

        def _find_windows(hwnd, results):
            title = win32gui.GetWindowText(hwnd)
            if "chatgpt" in title.lower() and win32gui.IsWindowVisible(hwnd):
                results.append(hwnd)

        # ─ 1. Find existing ChatGPT window ───────────────────────────────
        windows = []
        win32gui.EnumWindows(_find_windows, windows)

        # ─ 2. Launch if not already open ─────────────────────────────────
        if not windows:
            console.print(Panel(
                "[info]⏳ Launching ChatGPT...[/info]",
                border_style="#10a37f", box=box.ROUNDED, padding=(0, 2), expand=False
            ))
            subprocess.Popen(
                f'start shell:AppsFolder\\{CHATGPT_APP_ID}',
                shell=True
            )
            # Wait up to 15 seconds for window to appear
            for _ in range(30):
                time.sleep(0.5)
                windows = []
                win32gui.EnumWindows(_find_windows, windows)
                if windows:
                    break

        if not windows:
            return False

        # ─ 3. Bring window to foreground ─────────────────────────────────
        hwnd = windows[0]
        try:
            win32gui.ShowWindow(hwnd, win32con.SW_RESTORE)
            win32gui.SetForegroundWindow(hwnd)
        except Exception:
            pass

        # ─ 4. Wait 1.5 seconds for ChatGPT to be fully ready ─────────────
        time.sleep(1.5)

        # ─ 5. Paste prompt and send ───────────────────────────────────────
        import pyautogui
        pyperclip.copy(prompt_text)
        pyautogui.hotkey('ctrl', 'v')
        time.sleep(0.5)
        pyautogui.press('enter')

        console.print(Panel(
            "[success]✅ Prompt sent to ChatGPT![/success]",
            border_style="#10a37f", box=box.ROUNDED, padding=(0, 2), expand=False
        ))
        return True
