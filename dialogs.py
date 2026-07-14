"""
Dialog Components
Custom dialogs for user input and saved lessons management
"""

import customtkinter as ctk
from tkinter import messagebox
import os
from ui_constants import COLORS, FONTS, LAYOUT


class CustomDialog(ctk.CTkToplevel):
    """Custom styled dialog for saving lessons"""

    def __init__(self, parent, title, prompt):
        super().__init__(parent)
        self.result = None

        self.title(title)
        self.geometry(LAYOUT['dialog_save'])
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()

        # Center the dialog
        self.update_idletasks()
        x = (self.winfo_screenwidth() // 2) - (450 // 2)
        y = (self.winfo_screenheight() // 2) - (200 // 2)
        self.geometry(f"450x200+{x}+{y}")

        self._build_ui(title, prompt)

    def _build_ui(self, title, prompt):
        # Main container
        main_frame = ctk.CTkFrame(self, fg_color=COLORS['bg'])
        main_frame.pack(fill='both', expand=True, padx=20, pady=20)

        # Title
        title_label = ctk.CTkLabel(
            main_frame,
            text=title,
            font=FONTS['dialog_title'],
            text_color=COLORS['text_dark']
        )
        title_label.pack(pady=(10, 20))

        # Input
        self.entry = ctk.CTkEntry(
            main_frame,
            font=FONTS['dialog_input'],
            fg_color=COLORS['card'],
            border_width=2,
            border_color=COLORS['border'],
            corner_radius=10,
            height=45,
            placeholder_text=prompt
        )
        self.entry.pack(fill='x', padx=10, pady=(0, 20))
        self.entry.focus_set()
        self.entry.bind('<Return>', lambda e: self._on_ok())
        self.entry.bind('<Escape>', lambda e: self._on_cancel())

        # Buttons
        buttons_frame = ctk.CTkFrame(main_frame, fg_color='transparent')
        buttons_frame.pack(pady=(0, 10))

        cancel_btn = ctk.CTkButton(
            buttons_frame,
            text="Cancel",
            font=FONTS['button_small'],
            fg_color=COLORS['secondary'],
            hover_color=COLORS['secondary_hover'],
            corner_radius=10,
            width=100,
            height=40,
            command=self._on_cancel
        )
        cancel_btn.pack(side='left', padx=(0, 10))

        ok_btn = ctk.CTkButton(
            buttons_frame,
            text="Save",
            font=FONTS['button_small'],
            fg_color='#10B981',
            hover_color='#059669',
            corner_radius=10,
            width=100,
            height=40,
            command=self._on_ok
        )
        ok_btn.pack(side='left')

    def _on_ok(self):
        self.result = self.entry.get().strip()
        self.destroy()

    def _on_cancel(self):
        self.result = None
        self.destroy()

    def get_input(self):
        self.wait_window()
        return self.result


class SavedLessonsDialog(ctk.CTkToplevel):
    """Custom dialog for browsing and loading saved lessons"""

    def __init__(self, parent, on_load_callback):
        super().__init__(parent)
        self.on_load_callback = on_load_callback
        self.selected_lesson = None

        self.title("Saved Lessons")
        self.geometry(LAYOUT['dialog_lessons'])
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()

        # Center dialog
        self.update_idletasks()
        x = (self.winfo_screenwidth() // 2) - (600 // 2)
        y = (self.winfo_screenheight() // 2) - (500 // 2)
        self.geometry(f"600x500+{x}+{y}")

        self._build_ui()
        self._load_lessons()

    def _build_ui(self):
        title_label = ctk.CTkLabel(
            self, text="📚 Your Saved Lessons",
            font=('Inter', 24, 'bold'), text_color=COLORS['text_dark']
        )
        title_label.pack(pady=(30, 20))

        self.lessons_frame = ctk.CTkScrollableFrame(
            self, fg_color=COLORS['input_bg'], corner_radius=12
        )
        self.lessons_frame.pack(fill='both', expand=True, padx=30, pady=(0, 20))

        buttons_frame = ctk.CTkFrame(self, fg_color='transparent')
        buttons_frame.pack(pady=(0, 25))

        self.load_btn = ctk.CTkButton(
            buttons_frame, text="Open Lesson", font=FONTS['button_small'],
            fg_color=COLORS['primary'], hover_color=COLORS['primary_hover'],
            corner_radius=10, width=140, height=45,
            state='disabled', command=self._on_load_clicked
        )
        self.load_btn.pack(side='left', padx=(0, 10))

        self.delete_btn = ctk.CTkButton(
            buttons_frame, text="Delete", font=FONTS['button_small'],
            fg_color='#EF4444', hover_color='#DC2626',
            corner_radius=10, width=100, height=45,
            state='disabled', command=self._on_delete_clicked
        )
        self.delete_btn.pack(side='left', padx=(0, 10))

        cancel_btn = ctk.CTkButton(
            buttons_frame, text="Cancel", font=FONTS['button_small'],
            fg_color=COLORS['secondary'], hover_color=COLORS['secondary_hover'],
            corner_radius=10, width=100, height=45,
            command=self.destroy
        )
        cancel_btn.pack(side='left')

    def _load_lessons(self):
        try:
            from storage import LESSONS_DIR
            if not os.path.exists(LESSONS_DIR):
                self._show_empty_state()
                return

            lesson_files = [f for f in os.listdir(LESSONS_DIR) if f.endswith('.json')]
            if not lesson_files:
                self._show_empty_state()
                return

            lesson_files.sort(
                key=lambda f: os.path.getmtime(os.path.join(LESSONS_DIR, f)),
                reverse=True
            )

            for filename in lesson_files:
                self._create_lesson_item(filename)
        except Exception as e:
            print(f"Error loading lessons: {e}")
            self._show_empty_state()

    def _show_empty_state(self):
        empty_label = ctk.CTkLabel(
            self.lessons_frame,
            text="No saved lessons yet.\nGenerate and save a lesson to see it here!",
            font=FONTS['subtitle'], text_color=COLORS['text_light']
        )
        empty_label.pack(expand=True, pady=50)

    def _create_lesson_item(self, filename):
        from storage import LESSONS_DIR, load_lesson
        from datetime import datetime

        filepath = os.path.join(LESSONS_DIR, filename)
        mod_time = os.path.getmtime(filepath)
        mod_date = datetime.fromtimestamp(mod_time).strftime("%b %d, %Y at %I:%M %p")

        try:
            data = load_lesson(filepath)
            blocks = data.get('blocks', [])
            title = "Untitled Lesson"
            for block in blocks:
                if block.get('type') == 'heading':
                    title = block.get('text', 'Untitled Lesson')
                    break
        except:
            title = filename.replace('.json', '')

        lesson_card = ctk.CTkFrame(
            self.lessons_frame, fg_color=COLORS['card'],
            corner_radius=12, border_width=2,
            border_color=COLORS['border'], cursor='hand2'
        )
        lesson_card.pack(fill='x', pady=8, padx=10)

        title_label = ctk.CTkLabel(
            lesson_card,
            text=title[:60] + ('...' if len(title) > 60 else ''),
            font=('Inter', 16, 'bold'), text_color=COLORS['text_dark'], anchor='w'
        )
        title_label.pack(fill='x', padx=20, pady=(15, 5))

        meta_label = ctk.CTkLabel(
            lesson_card,
            text=f"📅 {mod_date}  •  📄 {filename}",
            font=('Inter', 12), text_color=COLORS['text_light'], anchor='w'
        )
        meta_label.pack(fill='x', padx=20, pady=(0, 15))

        def on_click(e):
            self._select_lesson(filepath, lesson_card)

        lesson_card.bind('<Button-1>', on_click)
        title_label.bind('<Button-1>', on_click)
        meta_label.bind('<Button-1>', on_click)
        lesson_card._filepath = filepath

    def _select_lesson(self, filepath, card):
        for widget in self.lessons_frame.winfo_children():
            if isinstance(widget, ctk.CTkFrame) and hasattr(widget, '_filepath'):
                widget.configure(border_color=COLORS['border'])

        card.configure(border_color=COLORS['primary'])
        self.selected_lesson = filepath
        self.load_btn.configure(state='normal')
        self.delete_btn.configure(state='normal')

    def _on_load_clicked(self):
        if not self.selected_lesson:
            return
        try:
            from storage import load_lesson
            data = load_lesson(self.selected_lesson)
            if self.on_load_callback:
                self.on_load_callback(data)
            self.destroy()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load lesson:\n{str(e)}", parent=self)

    def _on_delete_clicked(self):
        if not self.selected_lesson:
            return

        result = messagebox.askyesno(
            "Confirm Delete",
            "Are you sure you want to delete this lesson?\nThis action cannot be undone.",
            parent=self
        )

        if result:
            try:
                os.remove(self.selected_lesson)
                for widget in self.lessons_frame.winfo_children():
                    widget.destroy()
                self.selected_lesson = None
                self.load_btn.configure(state='disabled')
                self.delete_btn.configure(state='disabled')
                self._load_lessons()
            except Exception as e:
                messagebox.showerror("Error", f"Failed to delete lesson:\n{str(e)}", parent=self)