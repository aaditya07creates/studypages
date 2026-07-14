"""
GraspMaster - Main application entry point
"""
import ui
import __init__
import customtkinter as ctk
import gemini_client
import app
import storage
import helpers
import front_page
import block_renderers
import ui_constants
import dialogs
from ui import GraspMasterApp


def main():
    """Start the GraspMaster application"""
    try:
        app = GraspMasterApp()
        app.run()
    except KeyboardInterrupt:
        print("\n👋 GraspMaster closed by user")
    except Exception as e:
        print(f"❌ Fatal error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()