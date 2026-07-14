"""
UI Constants and Configuration
Shared colors, fonts, and settings across all UI components
"""

# Light mode color scheme
COLORS = {
    'bg': '#F8F9FA',
    'card': '#FFFFFF',
    'input_bg': '#F3F4F6',
    'primary': '#4A90E2',
    'primary_hover': '#3A7BC8',
    'secondary': '#6B7280',
    'secondary_hover': '#4B5563',
    'text_dark': '#1F2937',
    'text_light': '#6B7280',
    'disabled': '#D1D5DB',
    'success': '#5CB85C',
    'error': '#D9534F',
    'text': '#1F2937',
    'subtext': '#6B7280',
    'hover': '#F0F7FF',
    'border': '#E5E7EB'
}

# Dark mode color scheme
COLORS_DARK = {
    'bg': '#0F172A',
    'card': '#1E293B',
    'input_bg': '#334155',
    'primary': '#60A5FA',
    'primary_hover': '#3B82F6',
    'secondary': '#64748B',
    'secondary_hover': '#475569',
    'text_dark': '#F1F5F9',
    'text_light': '#94A3B8',
    'disabled': '#475569',
    'success': '#34D399',
    'error': '#F87171',
    'text': '#F1F5F9',
    'subtext': '#94A3B8',
    'hover': '#1E3A5F',
    'border': '#334155'
}

# Font configurations
FONTS = {
    'title': ('Inter', 48, 'bold'),
    'subtitle': ('Inter', 16),
    'heading': ('Inter', 44, 'bold'),
    'subheading': ('Inter', 24, 'bold'),
    'button': ('Inter', 16, 'bold'),
    'button_small': ('Inter', 14, 'bold'),
    'body': ('Inter', 15),
    'body_bold': ('Inter', 15, 'bold'),
    'small': ('Inter', 13),
    'small_italic': ('Inter', 13, 'italic'),
    'code': ('Courier', 13),
    'dialog_title': ('Inter', 20, 'bold'),
    'dialog_input': ('Inter', 14)
}

# Animation settings
ANIMATION = {
    'card_delay': 60,  # ms between card animations
    'loading_update': 50,  # ms between loading animation frames (20fps for smooth motion)
    'progress_update': 16,  # ms between progress bar updates (~60fps)
    'loading_text_cycle': 40  # frames between loading text updates (2 seconds at 50ms)
}

# Layout settings
LAYOUT = {
    'window_default': '1000x700',
    'window_min': (800, 600),
    'dialog_save': '450x200',
    'dialog_lessons': '600x500',
    'card_width': 820,
    'card_height': 460,
    'content_max_width': 800,
    'min_padding': 50,
    'responsive_threshold': 900
}

# Scroll settings
SCROLL = {
    'speed_multiplier': 10,  # Scroll speed (units per wheel event)
    'progress_easing': 0.2   # Progress bar easing factor (0-1)
}