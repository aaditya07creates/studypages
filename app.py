"""
GraspMaster - Main application entry point with splash screen and single instance check
"""

import customtkinter as ctk
import sys
import os
import threading
import time


class SplashScreen(ctk.CTk):
    """Loading splash screen shown during app initialization"""

    def __init__(self):
        super().__init__()

        # Window configuration
        self.title("GraspMaster")
        self.geometry("400x300")
        self.resizable(False, False)

        # Remove window decorations for clean look
        self.overrideredirect(True)

        # Center the window
        self.update_idletasks()
        x = (self.winfo_screenwidth() // 2) - (400 // 2)
        y = (self.winfo_screenheight() // 2) - (300 // 2)
        self.geometry(f"400x300+{x}+{y}")

        # Main frame with rounded corners effect
        main_frame = ctk.CTkFrame(
            self,
            fg_color='#FFFFFF',
            corner_radius=20,
            border_width=2,
            border_color='#E5E7EB'
        )
        main_frame.pack(fill='both', expand=True, padx=2, pady=2)

        # App icon/logo (text-based for now)
        icon_label = ctk.CTkLabel(
            main_frame,
            text="📚",
            font=('Inter', 64)
        )
        icon_label.pack(pady=(60, 20))

        # App name
        title_label = ctk.CTkLabel(
            main_frame,
            text="GraspMaster",
            font=('Inter', 32, 'bold'),
            text_color='#1F2937'
        )
        title_label.pack(pady=(0, 10))

        # Loading text
        self.loading_label = ctk.CTkLabel(
            main_frame,
            text="Loading...",
            font=('Inter', 14),
            text_color='#6B7280'
        )
        self.loading_label.pack(pady=(20, 30))

        # Progress bar
        self.progress_bar = ctk.CTkProgressBar(
            main_frame,
            width=300,
            height=8,
            corner_radius=4,
            fg_color='#E5E7EB',
            progress_color='#4A90E2'
        )
        self.progress_bar.pack(pady=(0, 40))
        self.progress_bar.set(0)

        # Animation state
        self.loading_dots = 0
        self.animate_loading()

    def animate_loading(self):
        """Animate loading text with dots"""
        if self.winfo_exists():
            dots = '.' * (self.loading_dots % 4)
            self.loading_label.configure(text=f"Loading{dots}")
            self.loading_dots += 1
            self.after(400, self.animate_loading)

    def update_progress(self, value, text=None):
        """Update progress bar and optional text"""
        if self.winfo_exists():
            self.progress_bar.set(value)
            if text:
                self.loading_label.configure(text=text)
            self.update()


class SingleInstanceChecker:
    """Check if another instance of the app is already running"""

    def __init__(self, app_name="GraspMaster"):
        self.app_name = app_name
        self.lock_file = None

        # Use temp directory for lock file
        if sys.platform == 'win32':
            lock_dir = os.path.join(os.environ.get('TEMP', ''), app_name)
        else:
            lock_dir = os.path.join('/tmp', app_name)

        os.makedirs(lock_dir, exist_ok=True)
        self.lock_path = os.path.join(lock_dir, f'{app_name}.lock')

    def is_already_running(self):
        """Check if app is already running"""
        try:
            # Try to create/open lock file exclusively
            if os.path.exists(self.lock_path):
                # Check if the process that created the lock is still running
                try:
                    with open(self.lock_path, 'r') as f:
                        pid = int(f.read().strip())

                    # Check if process exists
                    if sys.platform == 'win32':
                        import ctypes
                        kernel32 = ctypes.windll.kernel32
                        PROCESS_QUERY_INFORMATION = 0x0400
                        handle = kernel32.OpenProcess(PROCESS_QUERY_INFORMATION, 0, pid)
                        if handle:
                            kernel32.CloseHandle(handle)
                            return True  # Process exists
                        else:
                            # Process doesn't exist, remove stale lock
                            os.remove(self.lock_path)
                    else:
                        # Unix-like systems
                        os.kill(pid, 0)  # This will raise error if process doesn't exist
                        return True  # Process exists
                except (ValueError, ProcessLookupError, OSError):
                    # Stale lock file, remove it
                    try:
                        os.remove(self.lock_path)
                    except:
                        pass

            # Create new lock file with current PID
            with open(self.lock_path, 'w') as f:
                f.write(str(os.getpid()))

            self.lock_file = self.lock_path
            return False

        except Exception as e:
            print(f"Error checking instance: {e}")
            return False

    def cleanup(self):
        """Remove lock file on exit"""
        try:
            if self.lock_file and os.path.exists(self.lock_file):
                os.remove(self.lock_file)
        except:
            pass


def load_app_with_progress(splash):
    """Load the main application with progress updates"""
    try:
        # Simulate loading steps with progress
        splash.update_progress(0.1, "Initializing...")
        time.sleep(0.3)

        splash.update_progress(0.3, "Loading UI components...")
        from ui import GraspMasterApp
        time.sleep(0.2)

        splash.update_progress(0.5, "Loading API client...")
        from gemini_client import client
        time.sleep(0.2)

        splash.update_progress(0.7, "Loading storage...")
        from storage import LESSONS_DIR
        time.sleep(0.2)

        splash.update_progress(0.9, "Almost ready...")
        time.sleep(0.3)

        splash.update_progress(1.0, "Launching...")
        time.sleep(0.2)

        # Close splash and start main app
        splash.destroy()

        # Create and run main app
        app = GraspMasterApp()
        app.run()

    except Exception as e:
        splash.destroy()
        # Show error message
        error_window = ctk.CTk()
        error_window.title("Error")
        error_window.geometry("400x200")

        ctk.CTkLabel(
            error_window,
            text="Failed to start GraspMaster",
            font=('Inter', 16, 'bold'),
            text_color='#EF4444'
        ).pack(pady=(30, 10))

        ctk.CTkLabel(
            error_window,
            text=str(e),
            font=('Inter', 12),
            wraplength=350
        ).pack(pady=(0, 20))

        ctk.CTkButton(
            error_window,
            text="Close",
            command=error_window.destroy
        ).pack(pady=(0, 20))

        error_window.mainloop()


def show_already_running_dialog():
    """Show dialog when app is already running"""
    dialog = ctk.CTk()
    dialog.title("GraspMaster")
    dialog.geometry("400x180")
    dialog.resizable(False, False)

    # Center window
    dialog.update_idletasks()
    x = (dialog.winfo_screenwidth() // 2) - (400 // 2)
    y = (dialog.winfo_screenheight() // 2) - (180 // 2)
    dialog.geometry(f"400x180+{x}+{y}")

    ctk.CTkLabel(
        dialog,
        text="⚠️",
        font=('Inter', 48)
    ).pack(pady=(20, 10))

    ctk.CTkLabel(
        dialog,
        text="GraspMaster is already running",
        font=('Inter', 16, 'bold'),
        text_color='#1F2937'
    ).pack(pady=(0, 10))

    ctk.CTkLabel(
        dialog,
        text="Please check your taskbar or system tray",
        font=('Inter', 12),
        text_color='#6B7280'
    ).pack(pady=(0, 20))

    ctk.CTkButton(
        dialog,
        text="OK",
        command=dialog.destroy,
        width=100
    ).pack(pady=(0, 20))

    dialog.mainloop()


def main():
    """Main entry point with splash screen and single instance check"""

    # Check for single instance
    instance_checker = SingleInstanceChecker("GraspMaster")

    if instance_checker.is_already_running():
        # Show dialog and exit
        show_already_running_dialog()
        sys.exit(0)

    try:
        # Show splash screen
        splash = SplashScreen()

        # Load app in background thread
        threading.Thread(
            target=load_app_with_progress,
            args=(splash,),
            daemon=True
        ).start()

        # Run splash screen event loop
        splash.mainloop()

    except KeyboardInterrupt:
        print("\n👋 GraspMaster closed by user")
    except Exception as e:
        print(f"❌ Fatal error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        # Cleanup lock file
        instance_checker.cleanup()

'''
if __name__ == "__main__":
    main()
'''