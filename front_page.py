"""
Front Page Component - Simplified High-Performance Animation
Landing page with topic input and smooth loading animation
"""

import customtkinter as ctk
from tkinter import messagebox
import threading
import time
import random
from ui_constants import COLORS, FONTS, LAYOUT, ANIMATION


class GraspMasterFrontPage:
    """Modern front page UI for GraspMaster study app"""

    def __init__(self, root, on_generate, on_saved_lessons):
        self.root = root
        self.on_generate_callback = on_generate
        self.on_saved_lessons_callback = on_saved_lessons

        self.loading_active = False
        self._build_ui()

    def _build_ui(self):
        """Build the main UI components"""
        self.main_container = ctk.CTkFrame(self.root, fg_color=COLORS['bg'])
        self.main_container.pack(fill='both', expand=True)

        self.card_container = ctk.CTkFrame(self.main_container, fg_color='transparent')
        self.card_container.place(relx=0.5, rely=0.5, anchor='center')

        self.card_frame = ctk.CTkFrame(
            self.card_container,
            fg_color=COLORS['card'],
            corner_radius=24,
            width=LAYOUT['card_width'],
            height=LAYOUT['card_height'],
            border_width=1,
            border_color=COLORS['border']
        )
        self.card_frame.pack(padx=8, pady=8)
        self.card_frame.pack_propagate(False)

        self.title_label = ctk.CTkLabel(
            self.card_frame,
            text="StudyPages",
            font=FONTS['title'],
            text_color=COLORS['text_dark']
        )
        self.title_label.pack(pady=(50, 10))

        self.subtitle_label = ctk.CTkLabel(
            self.card_frame,
            text="Enter a topic and press Generate",
            font=FONTS['subtitle'],
            text_color=COLORS['text_light']
        )
        self.subtitle_label.pack(pady=(0, 35))

        self.input_container = ctk.CTkFrame(self.card_frame, fg_color='transparent')
        self.input_container.pack(fill='x', padx=70, pady=(0, 30))

        self.prompt_textbox = ctk.CTkTextbox(
            self.input_container,
            font=FONTS['body'],
            fg_color=COLORS['input_bg'],
            border_width=2,
            border_color=COLORS['border'],
            corner_radius=14,
            height=60,
            wrap='word'
        )
        self.prompt_textbox.pack(fill='x')
        self.prompt_textbox.focus_set()

        self.prompt_textbox.bind('<KeyRelease>', self._autosize_prompt)
        self.prompt_textbox.bind('<FocusIn>', self._on_focus_in)
        self.prompt_textbox.bind('<FocusOut>', self._on_focus_out)

        self.buttons_frame = ctk.CTkFrame(self.card_frame, fg_color='transparent')
        self.buttons_frame.pack(pady=(0, 50))

        self.saved_lessons_btn = ctk.CTkButton(
            self.buttons_frame,
            text="📚 Saved Lessons",
            font=FONTS['button_small'],
            fg_color=COLORS['secondary'],
            hover_color=COLORS['secondary_hover'],
            corner_radius=12,
            width=160,
            height=50,
            command=self._on_saved_lessons_clicked
        )
        self.saved_lessons_btn.pack(side='left', padx=(0, 15))

        self.generate_btn = ctk.CTkButton(
            self.buttons_frame,
            text="✨ Generate Study Page",
            font=FONTS['button'],
            fg_color=COLORS['primary'],
            hover_color=COLORS['primary_hover'],
            corner_radius=12,
            width=270,
            height=50,
            command=self._on_generate_clicked
        )
        self.generate_btn.pack(side='left')

        self._create_loading_overlay()
        self._update_generate_button_state()

    def _create_loading_overlay(self):
        """Create simplified loading overlay"""
        self.loading_overlay = ctk.CTkFrame(
            self.card_frame,
            fg_color=COLORS['card'],
            corner_radius=24
        )

        container = ctk.CTkFrame(self.loading_overlay, fg_color='transparent')
        container.pack(expand=True)

        # Simple spinner - single rotating element
        self.spinner_canvas = ctk.CTkCanvas(
            container,
            width=80,
            height=80,
            bg=COLORS['card'],
            highlightthickness=0
        )
        self.spinner_canvas.pack(pady=(0, 30))

        # Progress bar
        self.progress_container = ctk.CTkFrame(
            container,
            fg_color='#E5E7EB',
            height=8,
            corner_radius=4,
            width=350
        )
        self.progress_container.pack(pady=(0, 25))
        self.progress_container.pack_propagate(False)

        self.progress_bar = ctk.CTkFrame(
            self.progress_container,
            fg_color=COLORS['primary'],
            height=8,
            corner_radius=4,
            width=0
        )
        self.progress_bar.place(x=0, y=0)

        # Stage indicators (simplified - just text)
        self.stage_label = ctk.CTkLabel(
            container,
            text="● Analyzing  ○ Creating  ○ Structuring  ○ Polishing",
            font=('Inter', 12),
            text_color='#9CA3AF'
        )
        self.stage_label.pack(pady=(0, 20))

        # Status text
        self.loading_label = ctk.CTkLabel(
            container,
            text="Analyzing your topic",
            font=('Inter', 24, 'bold'),
            text_color=COLORS['text_dark']
        )
        self.loading_label.pack(pady=(10, 5))

        self.char_count_label = ctk.CTkLabel(
            container,
            text="",
            font=('Inter', 14),
            text_color='#4A90E2'
        )
        self.char_count_label.pack(pady=(0, 5))

        self.loading_subtext = ctk.CTkLabel(
            container,
            text="Preparing your personalized study experience...",
            font=('Inter', 13),
            text_color=COLORS['text_light']
        )
        self.loading_subtext.pack(pady=(0, 10))

        # Animation state
        self._anim_angle = 0
        self._progress_target = 0
        self._progress_current = 0

    def _autosize_prompt(self, event=None):
        content = self.prompt_textbox.get('1.0', 'end-1c')
        lines = content.count('\n') + 1
        line_height = 25
        min_height = 60
        max_height = 150
        new_height = max(min_height, min(lines * line_height, max_height))
        current_height = self.prompt_textbox.cget('height')
        if current_height != new_height:
            self.prompt_textbox.configure(height=new_height)
        self._update_generate_button_state()

    def _update_generate_button_state(self):
        content = self.prompt_textbox.get('1.0', 'end-1c').strip()
        if content:
            self.generate_btn.configure(state='normal', fg_color=COLORS['primary'])
        else:
            self.generate_btn.configure(state='disabled', fg_color=COLORS['disabled'])

    def _on_focus_in(self, event):
        self.prompt_textbox.configure(border_color=COLORS['primary'])

    def _on_focus_out(self, event):
        self.prompt_textbox.configure(border_color=COLORS['border'])

    def _on_saved_lessons_clicked(self):
        if self.on_saved_lessons_callback:
            self.on_saved_lessons_callback()

    def _on_generate_clicked(self):
        prompt = self.prompt_textbox.get('1.0', 'end-1c').strip()
        if not prompt:
            messagebox.showwarning("Empty Input", "Please enter a topic to generate a study page.")
            return
        self._show_loading()
        thread = threading.Thread(target=self._generate_in_background, args=(prompt,), daemon=True)
        thread.start()

    def _generate_in_background(self, prompt):
        """Generate content in a background thread"""
        import traceback
        from gemini_client import generate_study_page

        try:
            data = generate_study_page(prompt)
            self.root.after(0, lambda d=data: self._on_generation_complete(d))
        except Exception as ex:
            error_msg = str(ex)
            print(f"Generation error:\n{traceback.format_exc()}")
            self.root.after(0, lambda msg=error_msg: self._on_generation_error(msg))

    def _on_generation_complete(self, data):
        self._hide_loading()
        if self.on_generate_callback:
            self.on_generate_callback(data)

    def _on_generation_error(self, error_msg):
        self._hide_loading()
        messagebox.showerror(
            "Generation Error",
            f"Failed to generate study page:\n\n{error_msg}\n\n"
        )

    def _show_loading(self):
        """Start loading animation"""
        self.loading_active = True
        self._anim_start_time = time.time()
        self._progress_target = 0
        self._progress_current = 0

        self.loading_overlay.place(relx=0, rely=0, relwidth=1, relheight=1)

        self.generate_btn.configure(state='disabled')
        self.saved_lessons_btn.configure(state='disabled')
        self.prompt_textbox.configure(state='disabled')

        # Start light animation loop
        self._animate_simple()

        # Start heavy updates in background thread
        threading.Thread(target=self._background_updates, daemon=True).start()

    def _hide_loading(self):
        """Stop and hide the loading animation"""
        self.loading_active = False
        if hasattr(self, 'loading_overlay'):
            self.loading_overlay.place_forget()
        self.generate_btn.configure(state='normal')
        self.saved_lessons_btn.configure(state='normal')
        self.prompt_textbox.configure(state='normal')
        self._update_generate_button_state()

    def _animate_simple(self):
        """Lightweight animation loop - only spinner"""
        if not self.loading_active:
            return

        # Simple spinner rotation
        self._anim_angle = (self._anim_angle + 15) % 360

        # Redraw spinner
        self.spinner_canvas.delete('all')
        import math
        center_x, center_y = 40, 40
        radius = 30

        # Draw arc
        for i in range(8):
            angle = math.radians(self._anim_angle + i * 45)
            x = center_x + radius * math.cos(angle)
            y = center_y + radius * math.sin(angle)

            # Fade effect
            opacity = 255 - (i * 25)
            color = f'#{opacity:02x}{opacity//2:02x}FF'

            self.spinner_canvas.create_oval(
                x-4, y-4, x+4, y+4,
                fill=color,
                outline=''
            )

        # Smooth progress bar
        self._progress_current += (self._progress_target - self._progress_current) * 0.1
        width = int(350 * self._progress_current / 100)
        self.progress_bar.configure(width=width)

        # Continue at 60 FPS
        self.root.after(16, self._animate_simple)

    def _background_updates(self):
        """Heavy updates in background thread"""

        stage_messages = [
            ("Analyzing your topic", "🔍 Understanding key concepts", "● Analyzing  ○ Creating  ○ Structuring  ○ Polishing"),
            ("Creating content structure", "🎨 Designing learning elements", "✓ Analyzing  ● Creating  ○ Structuring  ○ Polishing"),
            ("Generating study materials", "📝 Crafting explanations", "✓ Analyzing  ✓ Creating  ● Structuring  ○ Polishing"),
            ("Polishing your study page", "✨ Final optimizations", "✓ Analyzing  ✓ Creating  ✓ Structuring  ● Polishing"),
        ]

        stage = 0
        char_count = 0
        update_counter = 0

        while self.loading_active:
            elapsed = time.time() - self._anim_start_time

            # Update stage every 8 seconds
            new_stage = min(int(elapsed / 8), 3)
            if new_stage != stage:
                stage = new_stage
                main_text, sub_text, stage_text = stage_messages[stage]
                self.root.after(0, lambda m=main_text, s=sub_text, st=stage_text: self._update_text(m, s, st))

            # Update progress (reaches 85% at 35 seconds)
            progress = min(85, (elapsed / 35) * 85)
            self._progress_target = progress

            # Update char count every 0.5 seconds
            update_counter += 1
            if update_counter % 5 == 0:
                char_count += random.randint(100, 200)
                text = f"📊 {char_count:,} characters generated"
                self.root.after(0, lambda t=text: self.char_count_label.configure(text=t))

            time.sleep(0.1)  # 10 FPS for background updates

    def _update_text(self, main, sub, stage):
        """Update text labels (called from background thread via after())"""
        try:
            self.loading_label.configure(text=main)
            self.loading_subtext.configure(text=sub)
            self.stage_label.configure(text=stage)
        except:
            pass

    def destroy(self):
        """Clean up resources"""
        self.loading_active = False
        self.main_container.destroy()