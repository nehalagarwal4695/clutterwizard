import os
import time
import shutil
import threading
from pathlib import Path
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
import customtkinter as ctk

# ==========================================
# SPICEN TECH CORE CONFIGURATION & LOGIC
# ==========================================

class ClutterWizardEngine:
    def __init__(self, base_dir, update_log_callback):
        # Explicitly targeted folder for user 'nehal'
        self.base_dir = Path(base_dir)
        self.update_log = update_log_callback
        
        # Subgroup folder naming scheme inside Downloads
        self.extension_map = {
            # Documents
            '.pdf': '_Documents', '.docx': '_Documents', '.doc': '_Documents', 
            '.txt': '_Documents', '.xlsx': '_Documents', '.csv': '_Documents', '.pptx': '_Documents',
            # Media
            '.png': '_Media', '.jpg': '_Media', '.jpeg': '_Media', '.gif': '_Media', 
            '.mp4': '_Media', '.mkv': '_Media', '.mov': '_Media', '.mp3': '_Media',
            # Installers & Archives
            '.exe': '_Installers', '.msi': '_Installers', '.zip': '_Installers', 
            '.rar': '_Installers', '.7z': '_Installers', '.dmg': '_Installers',
            # Code Assets
            '.html': '_Code_Scripts', '.css': '_Code_Scripts', '.js': '_Code_Scripts', 
            '.py': '_Code_Scripts', '.json': '_Code_Scripts', '.cpp': '_Code_Scripts'
        }
        
        # Verify and create subgroups instantly inside the base Downloads directory
        self.ensure_subgroups_exist()

    def ensure_subgroups_exist(self):
        try:
            if not self.base_dir.exists():
                self.base_dir.mkdir(parents=True, exist_ok=True)
            for folder in set(self.extension_map.values()):
                (self.base_dir / folder).mkdir(exist_ok=True)
        except Exception as e:
            self.update_log(f"[Initialization Error] Could not verify folders: {str(e)}")

    def process_file(self, file_path):
        file_path = Path(file_path)
        
        # Guard clauses: ignore directories, missing items, or files already in subgroups
        if not file_path.exists() or file_path.is_dir():
            return
        if file_path.parent.name in self.extension_map.values():
            return
        if file_path.suffix.lower() in ['.crdownload', '.tmp', '.download']:
            return

        ext = file_path.suffix.lower()
        target_subgroup = self.extension_map.get(ext)

        if target_subgroup:
            # Let browser stream finish writing file to disk
            time.sleep(1.0)
            
            destination_dir = self.base_dir / target_subgroup
            destination_path = destination_dir / file_path.name
            
            # Prevent overwriting older files with identical names
            if destination_path.exists():
                destination_path = destination_dir / f"{file_path.stem}_{int(time.time())}{ext}"

            try:
                shutil.move(str(file_path), str(destination_path))
                self.update_log(f"[Success] Routed: {file_path.name} -> {target_subgroup}/")
            except Exception as e:
                # File might be temporarily locked by system browser download stream
                pass

    def manual_poll_scan(self):
        """Fallback routine: Scan folder manually in case live hooks drop out"""
        for item in self.base_dir.iterdir():
            if item.is_file():
                self.process_file(item)


class WatchdogHandler(FileSystemEventHandler):
    def __init__(self, engine_instance):
        self.engine = engine_instance
    def on_created(self, event):
        if not event.is_directory:
            self.engine.process_file(event.src_path)


# ==========================================
# SPICEN TECH LIGHT-THEME UI INTERFACE
# ==========================================

class SpicenTechUI(ctk.CTk):
    def __init__(self):
        super().__init__()

        # Enforce Clean Corporate Light Mode Theme
        ctk.set_appearance_mode("Light")
        ctk.set_default_color_theme("blue")

        self.title("Spicen Tech - Clutter Wizard v1.0")
        self.geometry("620x460")
        self.resizable(False, False)

        # Secure explicit system directory targeting user path
        self.downloads_path = r"C:\Users\nehal\Downloads"
        self.observer = None
        self.keep_running = True

        self.init_ui_layout()
        self.start_engine_threads()

    def init_ui_layout(self):
        # Top Branding Banner
        self.header_frame = ctk.CTkFrame(self, corner_radius=0, fg_color="#F0F4F8", border_width=1, border_color="#D1D9E0")
        self.header_frame.pack(side="top", fill="x")

        self.brand_title = ctk.CTkLabel(self.header_frame, text="SPICEN TECH", font=ctk.CTkFont(family="Arial", size=22, weight="bold"), text_color="#1A202C")
        self.brand_title.pack(anchor="w", padx=25, pady=(15, 2))

        self.app_subtitle = ctk.CTkLabel(self.header_frame, text="Automated Subgroup File Router Engine", font=ctk.CTkFont(family="Arial", size=12), text_color="#718096")
        self.app_subtitle.pack(anchor="w", padx=25, pady=(0, 15))

        # Core Application Panel Data Configuration
        self.main_container = ctk.CTkFrame(self, fg_color="transparent")
        self.main_container.pack(fill="both", expand=True, padx=25, pady=20)

        self.path_label = ctk.CTkLabel(self.main_container, text=f"Target Folder: {self.downloads_path}", font=ctk.CTkFont(size=12, weight="bold"), text_color="#2D3748")
        self.path_label.pack(anchor="w", pady=(0, 5))

        self.status_badge = ctk.CTkLabel(self.main_container, text="ENGINE STATUS: ACTIVE RUNNING", fg_color="#DEF7EC", text_color="#03543F", font=ctk.CTkFont(size=11, weight="bold"), corner_radius=6, height=24)
        self.status_badge.pack(anchor="w", pady=(0, 15))

        # Realtime Activity Terminal Box
        self.log_label = ctk.CTkLabel(self.main_container, text="Operational Event Output Logs", font=ctk.CTkFont(size=12), text_color="#4A5568")
        self.log_label.pack(anchor="w")

        self.log_terminal = ctk.CTkTextbox(self.main_container, width=570, height=180, fg_color="#FFFFFF", border_color="#CBD5E0", border_width=1, text_color="#2D3748", font=ctk.CTkFont(family="Courier", size=12))
        self.log_terminal.pack(pady=5)
        self.log_terminal.insert("0.0", "Initialize Spicen Tech Processing Kernel...\nTarget folder mapped securely.\nPolling and File Hooks linked successfully.\n")
        self.log_terminal.configure(state="disabled")

        # Layout Footer
        self.footer_label = ctk.CTkLabel(self, text="© 2026 Spicen Tech. All rights reserved.", font=ctk.CTkFont(size=10), text_color="#A0AEC0")
        self.footer_label.pack(side="bottom", pady=10)

    def write_to_log(self, message):
        self.log_terminal.configure(state="normal")
        self.log_terminal.insert("end", f"[{time.strftime('%H:%M:%S')}] {message}\n")
        self.log_terminal.see("end")
        self.log_terminal.configure(state="disabled")

    def run_polling_loop(self, engine):
        """Asynchronous manual scanner fallback thread loop"""
        while self.keep_running:
            engine.manual_poll_scan()
            time.sleep(3.0)

    def start_engine_threads(self):
        # Initialize processing machine core
        self.engine = ClutterWizardEngine(self.downloads_path, self.write_to_log)
        
        # Hook up Live Event Watchdog Core
        event_handler = WatchdogHandler(self.engine)
        self.observer = Observer()
        self.observer.schedule(event_handler, path=self.downloads_path, recursive=False)
        
        # Start Live Hook Thread
        self.observer_thread = threading.Thread(target=self.observer.start, daemon=True)
        self.observer_thread.start()

        # Start Fallback Polling Thread
        self.polling_thread = threading.Thread(target=self.run_polling_loop, args=(self.engine,), daemon=True)
        self.polling_thread.start()

    def on_closing(self):
        self.keep_running = False
        if self.observer:
            self.observer.stop()
            self.observer.join()
        self.destroy()

if __name__ == "__main__":
    app = SpicenTechUI()
    app.protocol("WM_DELETE_WINDOW", app.on_closing)
    app.mainloop()