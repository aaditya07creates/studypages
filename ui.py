"""
GraspMaster UI - Main Entry Point
Modular study page generation application
"""

import customtkinter as ctk
from tkinter import messagebox
import os

from ui_constants import COLORS, LAYOUT
from front_page import GraspMasterFrontPage
from study_page import StudyPageUI
from dialogs import SavedLessonsDialog


class GraspMasterApp:
    """Main application controller"""

    def __init__(self):
        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("blue")

        self.root = ctk.CTk()
        self.root.title("StudyPages")
        self.root.geometry(LAYOUT['window_default'])
        self.root.minsize(*LAYOUT['window_min'])

        self.container = ctk.CTkFrame(self.root, fg_color=COLORS['bg'])
        self.container.pack(fill='both', expand=True)

        # Bind resize event for responsive layout
        self.root.bind('<Configure>', self._on_window_resize)

        self.dark_mode = False

        self.front_page = None
        self.study_page = None

        self.show_front_page()

    def _on_window_resize(self, event):
        """Handle window resize events for responsive layout"""
        try:
            if event.widget == self.root:
                if self.study_page and hasattr(self.study_page, '_update_progress_bar'):
                    self.study_page._update_progress_bar()
        except:
            pass

    def show_front_page(self):
        """Display the front page (landing page)"""
        for widget in self.container.winfo_children():
            widget.destroy()

        self.front_page = GraspMasterFrontPage(
            self.container,
            on_generate=self.show_study_page,
            on_saved_lessons=self.show_saved_lessons
        )

    def show_study_page(self, data):
        """Display the study page with generated content"""
        for widget in self.container.winfo_children():
            widget.destroy()

        self.study_page = StudyPageUI(
            self.container,
            on_back=self.show_front_page,
            on_save=self.save_lesson
        )
        self.study_page.build_study_page(data)

    def show_saved_lessons(self):
        """Open the saved lessons dialog"""
        SavedLessonsDialog(self.root, on_load_callback=self.show_study_page)

    def save_lesson(self, data, filename):
        """Save a lesson to disk"""
        try:
            from storage import save_lesson_in_folder
            path = save_lesson_in_folder(data, filename)
            messagebox.showinfo(
                "Success",
                f"Lesson saved successfully!\n\n{os.path.basename(path)}"
            )
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save lesson:\n{str(e)}")

    def run(self):
        """Start the application main loop"""
        self.root.mainloop()


# Main entry point
if __name__ == "__main__":
    app = GraspMasterApp()
    app.run()