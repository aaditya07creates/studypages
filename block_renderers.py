"""
Block Renderers
Functions for rendering different block types in study pages
"""

import customtkinter as ctk
import webbrowser
import re
from ui_constants import COLORS, FONTS


# ============================================================================
# UTILITY FUNCTIONS
# ============================================================================

def parse_markdown(text):
    """Convert basic markdown formatting to plain text"""
    if not text:
        return ""
    text = str(text)
    text = re.sub(r'\*\*(.*?)\*\*', r'\1', text)
    text = re.sub(r'\*(.*?)\*', r'\1', text)
    text = re.sub(r'`(.*?)`', r'\1', text)
    return text


def create_card_frame(container, fg_color, border_color=None, **kwargs):
    """Create a beautiful card with proper shadow effect"""
    defaults = {
        'corner_radius': 16,
        'border_width': 1,
        'border_color': border_color or '#E5E7EB'
    }
    defaults.update(kwargs)

    card = ctk.CTkFrame(container, fg_color=fg_color, **defaults)
    return card


def create_label(container, text, font, **kwargs):
    """Create a styled label with consistent defaults and markdown parsing"""
    defaults = {'text_color': COLORS['text'], 'anchor': 'w', 'justify': 'left'}
    defaults.update(kwargs)
    return ctk.CTkLabel(container, text=parse_markdown(text), font=font, **defaults)


# ============================================================================
# TEXT & CONTENT BLOCKS
# ============================================================================

def render_text(container, block):
    """Render a paragraph of text"""
    create_label(
        container, block.get('text', ''),
        FONTS['body'], wraplength=660
    ).pack(fill='x', padx=30, pady=(20, 20))


def render_keypoints(container, block):
    """Render key points as bulleted list"""
    create_label(
        container, "🔑 Key Points",
        ('Inter', 18, 'bold')
    ).pack(fill='x', padx=30, pady=(25, 15))

    for point in block.get('points', []):
        point_frame = ctk.CTkFrame(container, fg_color='transparent')
        point_frame.pack(fill='x', padx=30, pady=5)

        create_label(point_frame, "•", FONTS['body_bold'], anchor='n').pack(
            side='left', padx=(0, 10)
        )
        create_label(
            point_frame, point,
            FONTS['body'], wraplength=600
        ).pack(side='left', fill='x', expand=True)

    ctk.CTkLabel(container, text="", height=15).pack()


def render_example(container, block):
    """Render an example with input and output"""
    card = create_card_frame(container, COLORS['hover'], COLORS['primary'], border_width=2)
    card.pack(fill='x', padx=30, pady=(15, 20))

    create_label(
        card, "📌 Example",
        ('Inter', 16, 'bold'), text_color=COLORS['primary']
    ).pack(fill='x', padx=20, pady=(20, 10))

    if input_text := block.get('input', ''):
        create_label(
            card, input_text,
            ('Inter', 14), text_color=COLORS['subtext'], wraplength=630
        ).pack(fill='x', padx=20, pady=(5, 12))

    if output_text := block.get('output', block.get('text', '')):
        create_label(
            card, "→ Result:",
            ('Inter', 14, 'bold')
        ).pack(fill='x', padx=20, pady=(5, 8))

        create_label(
            card, output_text,
            ('Inter', 14), wraplength=630
        ).pack(fill='x', padx=20, pady=(0, 20))


def render_summary(container, block):
    """Render a summary box with border"""
    card = create_card_frame(container, '#F0F9FF', '#93C5FD')
    card.pack(fill='x', padx=30, pady=(15, 20))

    create_label(
        card, "📝 Summary",
        ('Inter', 18, 'bold'), text_color=COLORS['primary']
    ).pack(fill='x', padx=20, pady=(20, 12))

    create_label(
        card, block.get('text', ''),
        FONTS['body'], wraplength=630
    ).pack(fill='x', padx=20, pady=(0, 20))


def render_quote(container, block):
    """Render a quote with optional author attribution"""
    card = create_card_frame(container, '#FAFAFA', border_width=0)
    card.pack(fill='x', padx=30, pady=(10, 15))

    ctk.CTkFrame(card, fg_color=COLORS['primary'], width=4).pack(side='left', fill='y')

    content = ctk.CTkFrame(card, fg_color='transparent')
    content.pack(side='left', fill='both', expand=True, padx=15, pady=15)

    create_label(
        content, f'"{block.get("text", "")}"',
        FONTS['body'], wraplength=620
    ).pack(fill='x')

    if author := block.get('author', ''):
        create_label(
            content, f"— {author}",
            FONTS['small'], text_color=COLORS['subtext'], anchor='e'
        ).pack(fill='x', pady=(5, 0))


def render_callout(container, block):
    """Render a highlighted callout box with icon"""
    themes = {
        'info': {'bg': '#EFF6FF', 'border': '#93C5FD', 'icon': 'ℹ️', 'text': '#1E40AF'},
        'warning': {'bg': '#FEF3C7', 'border': '#FCD34D', 'icon': '⚠️', 'text': '#92400E'},
        'success': {'bg': '#D1FAE5', 'border': '#6EE7B7', 'icon': '✅', 'text': '#065F46'},
        'tip': {'bg': '#F3E8FF', 'border': '#C084FC', 'icon': '💡', 'text': '#6B21A8'}
    }
    theme = themes.get(block.get('callout_type', 'info'), themes['info'])

    card = create_card_frame(container, theme['bg'], theme['border'], border_width=2)
    card.pack(fill='x', padx=30, pady=(15, 20))

    content = ctk.CTkFrame(card, fg_color='transparent')
    content.pack(fill='x', padx=20, pady=15)

    create_label(content, theme['icon'], ('Inter', 24), width=40).pack(side='left', padx=(0, 10))
    create_label(
        content, block.get('text', ''),
        ('Inter', 14), text_color=theme['text'], wraplength=580
    ).pack(side='left', fill='x', expand=True)


def render_code(container, block):
    """Render a code block with syntax highlighting theme"""
    card = create_card_frame(container, '#1F2937', '#374151')
    card.pack(fill='x', padx=30, pady=(15, 20))

    header = ctk.CTkFrame(card, fg_color='#374151', corner_radius=0)
    header.pack(fill='x')

    create_label(
        header, f"💻 {block.get('language', 'python')}",
        ('Courier', 12, 'bold'), text_color='#9CA3AF'
    ).pack(padx=15, pady=8)

    code = block.get('code', '')
    code_text = ctk.CTkTextbox(
        card, font=FONTS['code'], fg_color='#1F2937',
        text_color='#E5E7EB', corner_radius=0,
        height=min(len(code.split('\n')) * 22 + 20, 300), wrap='none'
    )
    code_text.pack(fill='both', padx=15, pady=(0, 15))
    code_text.insert('1.0', code)
    code_text.configure(state='disabled')


# ============================================================================
# INTERACTIVE BLOCKS
# ============================================================================

def render_mcq(container, block):
    """Render a multiple choice question with feedback"""
    question = block.get('question', '')
    options = block.get('options', [])
    correct_index = block.get('answer', 0)
    explanation = block.get('explanation', '')

    create_label(
        container, f"❓ {question}",
        ('Inter', 17, 'bold'), wraplength=660
    ).pack(fill='x', padx=30, pady=(25, 15))

    options_frame = ctk.CTkFrame(container, fg_color='transparent')
    options_frame.pack(fill='x', padx=30, pady=(0, 10))

    feedback_frame = ctk.CTkFrame(container, fg_color='transparent')
    feedback_frame.pack(fill='x', padx=30, pady=(0, 25))

    answered = {'value': False}
    option_buttons = []

    def on_option_click(selected_index):
        if answered['value']:
            return
        answered['value'] = True
        is_correct = (selected_index == correct_index)

        # Update button states
        for idx, btn in enumerate(option_buttons):
            if idx == correct_index:
                btn.configure(fg_color=COLORS['success'], hover_color=COLORS['success'],
                            text_color='white', border_color=COLORS['success'])
            elif idx == selected_index:
                btn.configure(fg_color=COLORS['error'], hover_color=COLORS['error'],
                            text_color='white', border_color=COLORS['error'])
            else:
                btn.configure(state='disabled', fg_color=COLORS['input_bg'],
                            text_color=COLORS['subtext'])

        # Show feedback
        feedback_text = "✅ Correct!" if is_correct else f"❌ Incorrect. Correct answer: {parse_markdown(options[correct_index])}"
        create_label(
            feedback_frame, feedback_text,
            ('Inter', 16, 'bold'),
            text_color=COLORS['success'] if is_correct else COLORS['error']
        ).pack(anchor='w', pady=(10, 5))

        # Show explanation
        if explanation:
            exp_card = create_card_frame(feedback_frame, '#EFF6FF', '#93C5FD')
            exp_card.pack(fill='x', pady=(8, 0))

            create_label(
                exp_card, "💡 Explanation",
                ('Inter', 14, 'bold'), text_color=COLORS['primary']
            ).pack(fill='x', padx=15, pady=(12, 6))

            create_label(
                exp_card, explanation,
                FONTS['body'], wraplength=600
            ).pack(fill='x', padx=15, pady=(0, 15))

    # Create option buttons
    for idx, option in enumerate(options):
        btn = ctk.CTkButton(
            options_frame, text=parse_markdown(option), font=FONTS['body'],
            fg_color='white', text_color=COLORS['text'], border_width=2,
            border_color=COLORS['border'], hover_color=COLORS['hover'],
            corner_radius=12, height=50, anchor='w',
            command=lambda i=idx: on_option_click(i)
        )
        btn.pack(fill='x', pady=6)
        option_buttons.append(btn)


# ============================================================================
# MEDIA & LINKS
# ============================================================================

def render_youtube(container, block):
    """Render a YouTube video with thumbnail preview"""
    from helpers import youtube_thumbnail, fetch_image_pil
    from customtkinter import CTkImage

    url = block.get('url', '')
    label_text = block.get('label', 'Watch Video')

    card = create_card_frame(container, COLORS['card'], COLORS['border'])
    card.pack(fill='x', padx=30, pady=(15, 20))

    # Thumbnail preview
    if thumb_url := youtube_thumbnail(url):
        try:
            if img := fetch_image_pil(thumb_url, max_width=660):
                tk_img = CTkImage(light_image=img, dark_image=img, size=(660, 371))
                img_label = ctk.CTkLabel(card, image=tk_img, text="", cursor="hand2")
                img_label.image = tk_img
                img_label.pack(pady=(15, 10))
                img_label.bind("<Button-1>", lambda e: webbrowser.open(url))
        except Exception as e:
            print(f"Error loading YouTube thumbnail: {e}")

    create_label(
        card, label_text,
        ('Inter', 16, 'bold')
    ).pack(pady=(0, 10), padx=20)

    ctk.CTkButton(
        card, text="▶️  Watch on YouTube", font=FONTS['body_bold'],
        fg_color='#FF0000', hover_color='#CC0000',
        corner_radius=12, height=45, command=lambda: webbrowser.open(url)
    ).pack(pady=(0, 20), padx=30, fill='x')


def render_link(container, block):
    """Render a clickable website link card"""
    url = block.get('url', '')
    label_text = block.get('label', url)

    card = create_card_frame(container, COLORS['hover'], COLORS['border'])
    card.pack(fill='x', padx=30, pady=(15, 20))

    create_label(card, "🔗", ('Inter', 32)).pack(pady=(20, 10))

    link_label = create_label(
        card, label_text,
        ('Inter', 15), text_color=COLORS['primary'], cursor="hand2"
    )
    link_label.pack(pady=(0, 10), padx=20)
    link_label.bind("<Button-1>", lambda e: webbrowser.open(url))

    url_display = url if len(url) < 60 else url[:57] + "..."
    create_label(
        card, url_display,
        FONTS['small'], text_color=COLORS['subtext']
    ).pack(pady=(0, 20), padx=20)


def render_image(container, block):
    """Images are currently disabled - skips rendering"""
    return


# ============================================================================
# DATA VISUALIZATION
# ============================================================================

def render_table(container, block):
    """Render a data table with headers and rows"""
    headers = block.get('headers', [])
    rows = block.get('rows', [])

    card = create_card_frame(container, '#F9FAFB', COLORS['border'])
    card.pack(fill='x', padx=30, pady=(15, 20))

    create_label(
        card, "📊 " + block.get('title', 'Data Table'),
        ('Inter', 16, 'bold')
    ).pack(fill='x', padx=20, pady=(20, 15))

    # Headers
    if headers:
        header_frame = ctk.CTkFrame(card, fg_color=COLORS['border'], corner_radius=8)
        header_frame.pack(fill='x', padx=20, pady=(0, 5))

        header_container = ctk.CTkFrame(header_frame, fg_color='transparent')
        header_container.pack(fill='x', padx=10, pady=10)

        col_width = 660 // max(len(headers), 1)
        for i, header in enumerate(headers):
            create_label(
                header_container, header,
                ('Inter', 14, 'bold'), width=col_width
            ).grid(row=0, column=i, padx=5, sticky='w')

    # Rows
    for row in rows:
        row_frame = ctk.CTkFrame(card, fg_color='white', corner_radius=6)
        row_frame.pack(fill='x', padx=20, pady=2)

        row_container = ctk.CTkFrame(row_frame, fg_color='transparent')
        row_container.pack(fill='x', padx=10, pady=8)

        col_width = 660 // max(len(row), 1)
        for col_idx, cell in enumerate(row):
            create_label(
                row_container, str(cell),
                FONTS['small'], width=col_width, wraplength=col_width-10
            ).grid(row=0, column=col_idx, padx=5, sticky='w')

    ctk.CTkLabel(card, text="", height=10).pack()


def render_chart(container, block):
    """Render a horizontal bar chart"""
    data = block.get('data', [])
    if not data:
        return

    card = create_card_frame(container, '#F0F9FF', '#BFDBFE')
    card.pack(fill='x', padx=30, pady=(15, 20))

    create_label(
        card, f"📈 {block.get('title', 'Chart')}",
        ('Inter', 16, 'bold'), text_color=COLORS['primary']
    ).pack(fill='x', padx=20, pady=(20, 15))

    max_value = max([item.get('value', 0) for item in data], default=1)

    for item in data:
        item_frame = ctk.CTkFrame(card, fg_color='transparent')
        item_frame.pack(fill='x', padx=20, pady=5)

        create_label(
            item_frame, item.get('label', ''),
            FONTS['small'], width=100
        ).pack(side='left')

        bar_width = int((item.get('value', 0) / max_value) * 400) if max_value > 0 else 0
        ctk.CTkFrame(
            item_frame, fg_color=COLORS['primary'],
            height=24, width=bar_width, corner_radius=4
        ).pack(side='left', padx=(10, 10))

        create_label(
            item_frame, str(item.get('value', 0)),
            FONTS['small']
        ).pack(side='left')

    ctk.CTkLabel(card, text="", height=15).pack()


def render_line_chart(container, block):
    """Render a line chart with axes and grid"""
    points = block.get('data', [])
    if not points:
        return

    card = create_card_frame(container, '#F0F9FF', '#93C5FD')
    card.pack(fill='x', padx=30, pady=(15, 20))

    create_label(
        card, f"📈 {block.get('title', 'Line Chart')}",
        ('Inter', 16, 'bold'), text_color=COLORS['primary']
    ).pack(fill='x', padx=20, pady=(20, 10))

    WIDTH, HEIGHT = 660, 260
    PADDING = {'left': 50, 'bottom': 35, 'top': 20, 'right': 20}

    canvas = ctk.CTkCanvas(card, width=WIDTH, height=HEIGHT, bg='#F0F9FF', highlightthickness=0)
    canvas.pack(fill='x', padx=20, pady=(5, 20))

    # Calculate scaling
    max_val = max([p['value'] for p in points])
    min_val = min([p['value'] for p in points])
    span = max_val - min_val if max_val != min_val else 1

    def value_to_y(v):
        usable_h = HEIGHT - PADDING['top'] - PADDING['bottom']
        return PADDING['top'] + (max_val - v) / span * usable_h

    usable_w = WIDTH - PADDING['left'] - PADDING['right']
    x_spacing = usable_w / max(len(points)-1, 1)

    def index_to_x(i):
        return PADDING['left'] + i * x_spacing

    # Draw axes
    canvas.create_line(PADDING['left'], PADDING['top'], PADDING['left'],
                      HEIGHT - PADDING['bottom'], width=2, fill="#94A3B8")
    canvas.create_line(PADDING['left'], HEIGHT - PADDING['bottom'],
                      WIDTH - PADDING['right'], HEIGHT - PADDING['bottom'], width=2, fill="#94A3B8")

    # Draw grid and Y labels
    for i in range(6):
        y_value = min_val + (span / 5) * i
        y = value_to_y(y_value)
        canvas.create_line(PADDING['left'], y, WIDTH - PADDING['right'], y, fill="#E2E8F0")
        canvas.create_text(PADDING['left'] - 10, y, text=str(round(y_value, 2)),
                          font=("Inter", 10), fill="#475569", anchor='e')

    # Draw line and points
    coords = [(index_to_x(i), value_to_y(p['value'])) for i, p in enumerate(points)]
    for i in range(len(coords) - 1):
        canvas.create_line(coords[i][0], coords[i][1], coords[i+1][0], coords[i+1][1],
                          width=3, fill=COLORS['primary'], smooth=True)
    for x, y in coords:
        canvas.create_oval(x - 4, y - 4, x + 4, y + 4, fill=COLORS['primary'], outline="")

    # X labels
    for i, p in enumerate(points):
        canvas.create_text(index_to_x(i), HEIGHT - PADDING['bottom'] + 18,
                          text=str(p['label']), font=("Inter", 10), fill="#475569")


def render_pie_chart(container, block):
    """Render a pie chart with legend"""
    data = block.get('data', [])
    if not data:
        return

    total = sum([item['value'] for item in data])
    if total == 0:
        return

    card = create_card_frame(container, '#FDF2F8', '#FBCFE8')
    card.pack(fill='x', padx=30, pady=(15, 20))

    create_label(
        card, f"🧁 {block.get('title', 'Pie Chart')}",
        ('Inter', 16, 'bold'), text_color='#BE185D'
    ).pack(padx=20, pady=(20, 10))

    canvas = ctk.CTkCanvas(card, width=300, height=300, bg='#FDF2F8', highlightthickness=0)
    canvas.pack(pady=10)

    colors = ["#F87171", "#FBBF24", "#34D399", "#60A5FA", "#A78BFA", "#F472B6"]
    start_angle = 0

    for i, item in enumerate(data):
        extent = (item['value'] / total) * 360
        canvas.create_arc(10, 10, 290, 290, start=start_angle, extent=extent,
                         fill=colors[i % len(colors)], outline="")
        start_angle += extent

    # Legend
    for i, item in enumerate(data):
        create_label(
            card, f"● {item['label']} ({item['value']})",
            ('Inter', 13), text_color=colors[i % len(colors)]
        ).pack(anchor='w', padx=20)


# ============================================================================
# COMPLEX LAYOUTS
# ============================================================================

def render_timeline(container, block):
    """Render a vertical timeline of events"""
    events = block.get('events', [])

    timeline_frame = ctk.CTkFrame(container, fg_color='transparent')
    timeline_frame.pack(fill='x', padx=30, pady=(10, 15))

    create_label(
        timeline_frame, "🕐 " + block.get('title', 'Timeline'),
        FONTS['subheading']
    ).pack(fill='x', pady=(5, 15))

    for idx, event in enumerate(events):
        event_frame = ctk.CTkFrame(timeline_frame, fg_color='transparent')
        event_frame.pack(fill='x', pady=4)

        left_frame = ctk.CTkFrame(event_frame, fg_color='transparent', width=50)
        left_frame.pack(side='left', fill='y')
        left_frame.pack_propagate(False)

        ctk.CTkFrame(left_frame, fg_color=COLORS['primary'],
                    width=12, height=12, corner_radius=6).place(relx=0.5, y=8, anchor='center')

        if idx < len(events) - 1:
            ctk.CTkFrame(left_frame, fg_color=COLORS['disabled'],
                        width=2, height=40).place(relx=0.5, y=12, anchor='n')

        content_card = create_card_frame(event_frame, 'white', COLORS['border'], corner_radius=10)
        content_card.pack(side='left', fill='x', expand=True, padx=(8, 0))

        create_label(
            content_card, event.get('year', ''),
            ('Inter', 14, 'bold'), text_color=COLORS['primary']
        ).pack(fill='x', padx=10, pady=(8, 4))

        create_label(
            content_card, event.get('event', ''),
            FONTS['small'], wraplength=500
        ).pack(fill='x', padx=10, pady=(0, 8))


def render_comparison(container, block):
    """Render a two-column comparison layout"""
    left = block.get('left', {})
    right = block.get('right', {})

    comp_frame = ctk.CTkFrame(container, fg_color='transparent')
    comp_frame.pack(fill='x', padx=30, pady=(15, 20))

    create_label(
        comp_frame, "⚖️ Comparison",
        FONTS['subheading'], anchor='center'
    ).pack(pady=(10, 20))

    columns_frame = ctk.CTkFrame(comp_frame, fg_color='transparent')
    columns_frame.pack(fill='x')

    # Left column
    left_card = create_card_frame(columns_frame, '#FEF3C7', '#FCD34D')
    left_card.pack(side='left', fill='both', expand=True, padx=(0, 10))

    create_label(
        left_card, left.get('title', 'Option A'),
        ('Inter', 16, 'bold'), text_color='#92400E', anchor='center'
    ).pack(pady=(15, 10))

    for point in left.get('points', []):
        create_label(
            left_card, f"✓ {point}",
            FONTS['small'], text_color='#78350F', wraplength=280
        ).pack(fill='x', padx=15, pady=3)

    ctk.CTkLabel(left_card, text="", height=10).pack()

    # Right column
    right_card = create_card_frame(columns_frame, '#DBEAFE', '#93C5FD')
    right_card.pack(side='left', fill='both', expand=True, padx=(10, 0))

    create_label(
        right_card, right.get('title', 'Option B'),
        ('Inter', 16, 'bold'), text_color='#1E3A8A', anchor='center'
    ).pack(pady=(15, 10))

    for point in right.get('points', []):
        create_label(
            right_card, f"✓ {point}",
            FONTS['small'], text_color='#1E40AF', wraplength=280
        ).pack(fill='x', padx=15, pady=3)

    ctk.CTkLabel(right_card, text="", height=10).pack()


# ============================================================================
# BLOCK RENDERER MAPPING
# ============================================================================

BLOCK_RENDERERS = {
    'paragraph': render_text,
    'keypoints': render_keypoints,
    'example': render_example,
    'mcq': render_mcq,
    'link': render_link,
    'youtube': render_youtube,
    'summary': render_summary,
    'image': render_image,
    'table': render_table,
    'chart': render_chart,
    'line_chart': render_line_chart,
    'pie_chart': render_pie_chart,
    'timeline': render_timeline,
    'comparison': render_comparison,
    'callout': render_callout,
    'code': render_code,
    'quote': render_quote
}