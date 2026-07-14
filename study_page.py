"""
Study Page Component
Main study page renderer with smooth scrolling, accurate progress tracking, and optimized rendering
"""

import customtkinter as ctk
from tkinter import messagebox
import os
from ui_constants import COLORS, FONTS, ANIMATION, SCROLL
from block_renderers import BLOCK_RENDERERS


class StudyPageUI:
    """Main class for rendering study page content with optimized performance"""

    def __init__(self, parent_frame, on_back=None, on_save=None):
        self.parent = parent_frame
        self.on_back_callback = on_back
        self.on_save_callback = on_save
        self.current_data = None

        # Animation state
        self.animation_active = False
        self.progress_animation_id = None

        # Progress tracking
        self.target_progress_width = 0
        self.current_progress_width = 0

    def build_study_page(self, data):
        """Build and render the complete study page"""
        self.current_data = data
        self._clear_page()

        # Main container
        self.main_container = ctk.CTkFrame(self.parent, fg_color=COLORS['bg'])
        self.main_container.pack(fill='both', expand=True)

        self._create_top_bar()
        self._create_progress_bar()
        self._create_scrollable_content()

        # Render content
        self._render_blocks(data.get('blocks', []))

        # Critical: Force geometry update BEFORE initializing scroll
        self.main_container.update_idletasks()
        self._adjust_responsive_padding()

        # Initialize scrolling system
        self._initialize_scroll_system()

    def _create_top_bar(self):
        """Create the top navigation bar"""
        top_bar = ctk.CTkFrame(self.main_container, fg_color='transparent', height=60)
        top_bar.pack(fill='x', padx=20, pady=(15, 0))
        top_bar.pack_propagate(False)

        ctk.CTkButton(
            top_bar, text="← Back", font=FONTS['button_small'],
            fg_color=COLORS['primary'], hover_color=COLORS['primary_hover'],
            corner_radius=12, width=100, height=45,
            command=self._on_back_clicked
        ).pack(side='left')

        ctk.CTkButton(
            top_bar, text="💾 Save Lesson", font=FONTS['button_small'],
            fg_color='#10B981', hover_color='#059669',
            corner_radius=12, width=140, height=45,
            command=self._on_save_clicked
        ).pack(side='left', padx=(10, 0))

    def _create_progress_bar(self):
        """Create the scroll progress indicator"""
        self.progress_container = ctk.CTkFrame(
            self.main_container,
            fg_color=COLORS['border'],
            height=6,
            corner_radius=3
        )
        self.progress_container.pack(fill='x', padx=20, pady=(10, 10))

        self.progress_bar = ctk.CTkFrame(
            self.progress_container,
            fg_color=COLORS['primary'],
            height=6,
            corner_radius=3,
            width=0
        )
        self.progress_bar.place(x=0, y=0)

    def _create_scrollable_content(self):
        """Create scrollable container with custom scrollbar color"""
        self.scroll_container = ctk.CTkScrollableFrame(
            self.main_container,
            fg_color=COLORS['bg'],
            corner_radius=0,
            scrollbar_button_color=COLORS['border'],
            scrollbar_button_hover_color=COLORS['border']
        )
        self.scroll_container.pack(fill='both', expand=True, pady=(0, 20))

        # Outer wrapper for centering
        self.center_wrapper = ctk.CTkFrame(self.scroll_container, fg_color='transparent')
        self.center_wrapper.pack(fill='both', expand=True)

        # Content frame - centered with max width
        self.content_frame = ctk.CTkFrame(self.center_wrapper, fg_color='transparent')
        self.content_frame.pack(fill='both', expand=True, padx=40)

    def _render_blocks(self, blocks):
        """Render all content blocks efficiently"""
        current_section = None

        for block in blocks:
            block_type = block.get('type', 'paragraph')

            if block_type == 'heading':
                current_section = ctk.CTkFrame(self.content_frame, fg_color='transparent')
                current_section.pack(fill='x', pady=(40, 20))
                self._render_heading(current_section, block)

            elif block_type == 'subheading':
                target = current_section if current_section else self.content_frame
                self._render_subheading(target, block)

            else:
                target = current_section if current_section else self.content_frame
                self._render_content_block(target, block)

    def _render_heading(self, parent, block):
        """Render main heading with proper wrapping"""
        ctk.CTkLabel(
            parent, text=block.get('text', ''),
            font=FONTS['heading'], text_color=COLORS['text'],
            anchor='center', justify='center', wraplength=800
        ).pack(fill='x', pady=(30, 40))

    def _render_subheading(self, parent, block):
        """Render subheading between content sections"""
        ctk.CTkLabel(
            parent, text=block.get('text', ''),
            font=FONTS['subheading'], text_color=COLORS['text'],
            anchor='w', justify='left'
        ).pack(fill='x', pady=(50, 25), padx=30)

    def _render_content_block(self, parent, block):
        """Render a single content block using appropriate renderer"""
        block_type = block.get('type', 'paragraph')

        # Skip heading/subheading in content blocks
        if block_type in ['heading', 'subheading']:
            return

        # Handle YouTube links specially
        if block_type == 'link':
            url = block.get('url', '')
            if 'youtube.com' in url or 'youtu.be' in url:
                BLOCK_RENDERERS['youtube'](parent, block)
                return

        # Handle chart type routing
        if block_type == 'chart':
            chart_type = block.get('chart_type', 'bar').lower()
            if chart_type == 'pie':
                BLOCK_RENDERERS['pie_chart'](parent, block)
                return
            elif chart_type == 'line':
                BLOCK_RENDERERS['line_chart'](parent, block)
                return

        # Use appropriate renderer or fallback to paragraph
        renderer = BLOCK_RENDERERS.get(block_type, BLOCK_RENDERERS['paragraph'])
        renderer(parent, block)

    def _adjust_responsive_padding(self, event=None):
        """Adjust side padding and centering based on window width"""
        try:
            window_width = self.parent.winfo_width()

            # Calculate padding for centering
            if window_width > 1200:
                side_padding = int((window_width - 1000) / 2)
            elif window_width > 800:
                side_padding = int((window_width - 760) / 2)
            else:
                side_padding = 40

            # Update padding
            self.content_frame.pack_configure(padx=side_padding)

            # Force scroll region update
            if hasattr(self, 'scroll_container'):
                canvas = self.scroll_container._parent_canvas
                canvas.update_idletasks()
                canvas.configure(scrollregion=canvas.bbox("all"))
        except:
            pass

    def _initialize_scroll_system(self):
        """Initialize scroll tracking and bindings"""
        self.animation_active = True

        # Initialize progress tracking
        self.target_progress_width = 0
        self.current_progress_width = 0

        try:
            canvas = self.scroll_container._parent_canvas

            # Force initial update to get correct dimensions
            canvas.update_idletasks()
            canvas.configure(scrollregion=canvas.bbox("all"))

            # Bind resize events
            self.scroll_container.bind('<Configure>', self._on_scroll_configure)
            self.parent.bind('<Configure>', self._on_window_resize)

            # Mouse wheel scrolling - bind to canvas and scroll container
            canvas.bind('<MouseWheel>', self._on_mousewheel, add='+')
            canvas.bind('<Button-4>', self._on_mousewheel, add='+')
            canvas.bind('<Button-5>', self._on_mousewheel, add='+')

            # Also bind to scroll container for better coverage
            self.scroll_container.bind('<MouseWheel>', self._on_mousewheel, add='+')
            self.scroll_container.bind('<Button-4>', self._on_mousewheel, add='+')
            self.scroll_container.bind('<Button-5>', self._on_mousewheel, add='+')

            # Start progress bar animation
            self._update_progress_bar()
            self._animate_progress_bar()

        except Exception as e:
            print(f"Error initializing scroll: {e}")

    def _on_window_resize(self, event):
        """Handle window resize - only for parent window"""
        if event.widget != self.parent:
            return

        # Use after to debounce resize events and prevent flicker
        if hasattr(self, '_resize_job'):
            self.parent.after_cancel(self._resize_job)

        self._resize_job = self.parent.after(50, self._do_resize)

    def _do_resize(self):
        """Actually perform the resize adjustments"""
        self._adjust_responsive_padding()
        self._update_progress_bar()

    def _on_scroll_configure(self, event=None):
        """Handle scroll container configuration changes"""
        try:
            canvas = self.scroll_container._parent_canvas
            canvas.configure(scrollregion=canvas.bbox("all"))
            self._update_progress_bar()
        except:
            pass

    def _on_mousewheel(self, event):
        """Handle mousewheel scrolling"""
        try:
            canvas = self.scroll_container._parent_canvas
            speed = SCROLL.get('speed_multiplier', 3)

            # Handle different platforms
            if event.num == 4 or event.delta > 0:
                canvas.yview_scroll(-speed, "units")
            elif event.num == 5 or event.delta < 0:
                canvas.yview_scroll(speed, "units")
            else:
                canvas.yview_scroll(int(-1 * (event.delta / 120) * speed), "units")

            # Update progress after scroll
            self._update_progress_bar()
            return "break"
        except:
            pass

    def _update_progress_bar(self, event=None):
        """Calculate target progress width - fixed jump at end"""
        try:
            canvas = self.scroll_container._parent_canvas

            # Get scroll info
            bbox = canvas.bbox("all")
            if not bbox:
                return

            canvas_height = canvas.winfo_height()
            content_height = bbox[3] - bbox[1]

            # Get current view position
            yview = canvas.yview()
            visible_start = yview[0]
            visible_end = yview[1]

            # Calculate progress (0 to 1)
            if content_height <= canvas_height:
                # Content fits entirely
                progress = 1.0
            else:
                # Calculate scrollable range
                scrollable_height = content_height - canvas_height
                current_scroll = visible_start * content_height

                # Progress based on scrollable distance
                progress = min(current_scroll / scrollable_height, 1.0)

            # Calculate target width
            container_width = self.progress_container.winfo_width()
            if container_width > 0:
                self.target_progress_width = progress * container_width

        except:
            pass

    def _animate_progress_bar(self):
        """Smooth easing animation for progress bar - reduces tearing"""
        if not self.animation_active:
            return

        try:
            # Smooth easing
            diff = self.target_progress_width - self.current_progress_width

            if abs(diff) > 0.5:
                self.current_progress_width += diff * SCROLL.get('progress_easing', 0.15)
            else:
                self.current_progress_width = self.target_progress_width

            # Update width - configure is less flickery than place
            new_width = max(0, int(self.current_progress_width))
            self.progress_bar.configure(width=new_width)

            # Schedule next frame
            if hasattr(self, 'main_container') and self.main_container.winfo_exists():
                self.progress_animation_id = self.main_container.after(
                    ANIMATION.get('progress_update', 16),
                    self._animate_progress_bar
                )
        except:
            pass

    def _on_back_clicked(self):
        """Handle back button with proper cleanup"""
        self._cleanup_bindings()
        if self.on_back_callback:
            self.on_back_callback()

    def _on_save_clicked(self):
        """Handle save button with dialog"""
        if not self.current_data:
            return

        from dialogs import CustomDialog
        dialog = CustomDialog(self.parent, "Save Lesson", "Enter lesson name...")
        filename = dialog.get_input()

        if filename:
            if self.on_save_callback:
                self.on_save_callback(self.current_data, filename)
            else:
                self._save_lesson_default(filename)

    def _save_lesson_default(self, filename):
        """Default save implementation"""
        try:
            from storage import save_lesson_in_folder
            path = save_lesson_in_folder(self.current_data, filename)
            messagebox.showinfo(
                "Success",
                f"Lesson saved successfully!\n{os.path.basename(path)}"
            )
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save lesson:\n{str(e)}")

    def _cleanup_bindings(self):
        """Remove all event bindings to prevent memory leaks"""
        try:
            self.animation_active = False

            if hasattr(self, '_resize_job'):
                self.parent.after_cancel(self._resize_job)

            if self.progress_animation_id:
                self.main_container.after_cancel(self.progress_animation_id)

            # Unbind all events
            if hasattr(self, 'scroll_container'):
                canvas = self.scroll_container._parent_canvas
                canvas.unbind('<MouseWheel>')
                canvas.unbind('<Button-4>')
                canvas.unbind('<Button-5>')

                self.scroll_container.unbind('<Configure>')
                self.scroll_container.unbind('<MouseWheel>')
                self.scroll_container.unbind('<Button-4>')
                self.scroll_container.unbind('<Button-5>')

            if hasattr(self, 'parent'):
                self.parent.unbind('<Configure>')

        except:
            pass

    def _clear_page(self):
        """Clear all widgets from parent frame"""
        for widget in self.parent.winfo_children():
            widget.destroy()

    def destroy(self):
        """Clean up and destroy the study page"""
        self._cleanup_bindings()
        if hasattr(self, 'main_container'):
            self.main_container.destroy()