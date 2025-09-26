"""
Final OpenRouter Dashboard Test
Run this to see the enhanced dashboard with OpenRouter AI results
"""
import streamlit as st
import sys
import os
from pathlib import Path

# Add src to path for imports
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

# Import the enhanced dashboard
try:
    from dashboard import main
    
    if __name__ == "__main__":
        print("🚀 Starting Enhanced Dashboard with OpenRouter AI...")
        print("🌐 Open your browser to: http://localhost:8501")
        print("✨ Features:")
        print("   • OpenRouter AI analysis with multiple models")
        print("   • Intelligent exclusion detection")
        print("   • Advanced confidence scoring")
        print("   • Detailed AI reasoning and recommendations")
        print("   • Performance monitoring and fallback models")
        print("\n🎯 Upload some test documents to see OpenRouter AI in action!")
        
        # Run the dashboard
        main()
        
except ImportError as e:
    print(f"❌ Import error: {e}")
    print("Make sure you're in the correct directory and all dependencies are installed")