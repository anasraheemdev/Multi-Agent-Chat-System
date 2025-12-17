"""
Quick Start Guide Script
Helps users set up and run the multi-agent system
"""
import os
import sys
import subprocess


def print_header(text):
    """Print a formatted header."""
    print("\n" + "=" * 70)
    print(f"  {text}")
    print("=" * 70)


def check_python_version():
    """Check if Python version is compatible."""
    version = sys.version_info
    print(f"✓ Python version: {version.major}.{version.minor}.{version.micro}")
    
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("✗ ERROR: Python 3.8 or higher is required")
        return False
    return True


def check_dependencies():
    """Check if required dependencies are installed."""
    print("\nChecking dependencies...")
    required = ['flask', 'numpy', 'sklearn']
    missing = []
    
    for package in required:
        try:
            __import__(package)
            print(f"  ✓ {package} is installed")
        except ImportError:
            print(f"  ✗ {package} is NOT installed")
            missing.append(package)
    
    return missing


def install_dependencies(missing):
    """Install missing dependencies."""
    if not missing:
        return True
    
    print(f"\nMissing packages: {', '.join(missing)}")
    response = input("Would you like to install them now? (y/n): ")
    
    if response.lower() == 'y':
        print("\nInstalling dependencies...")
        try:
            subprocess.check_call([
                sys.executable, '-m', 'pip', 'install',
                'flask', 'flask-cors', 'numpy', 'scikit-learn'
            ])
            print("✓ Dependencies installed successfully!")
            return True
        except subprocess.CalledProcessError:
            print("✗ Failed to install dependencies")
            print("Please try manually: pip install flask flask-cors numpy scikit-learn")
            return False
    else:
        print("\nPlease install dependencies manually:")
        print("  pip install flask flask-cors numpy scikit-learn")
        return False


def show_usage():
    """Show usage instructions."""
    print_header("How to Use the Multi-Agent Chat System")
    
    print("""
There are two ways to use the system:

1.  WEB INTERFACE (Recommended)
    ────────────────────────────
    Step 1: Start the backend server
        python backend/app.py
    
    Step 2: Open frontend/index.html in your browser
        - Simply double-click the file, OR
        - Use: python -m http.server 8000 --directory frontend
          Then visit: http://localhost:8000
    
    Step 3: Ask questions in the chat interface!

2. TEST SCENARIOS ONLY
   ────────────────────
    Run automated test scenarios without the web interface:
        python tests/run_scenarios.py
    
    This will:
    - Run all 5 test scenarios
    - Print detailed agent traces
    - Save outputs to outputs/ directory

EXAMPLE QUERIES:
    • "What is Python?"
    • "Compare Python and JavaScript for web development"
    • "Recommend the best cloud provider for startups"
    """)


def main():
    """Main function."""
    print_header("Multi-Agent Chat System - Quick Start")
    
    # Check Python version
    if not check_python_version():
        return
    
    # Check dependencies
    missing = check_dependencies()
    
    if missing:
        if not install_dependencies(missing):
            return
    
    # Show usage
    show_usage()
    
    print_header("Ready to Go!")
    print("\nChoose an option:")
    print("  1. Start backend server")
    print("  2. Run test scenarios")
    print("  3. Show help")
    print("  4. Exit")
    
    choice = input("\nEnter choice (1-4): ")
    
    if choice == '1':
        print("\nStarting backend server...")
        print("Press Ctrl+C to stop the server\n")
        try:
            subprocess.run([sys.executable, 'backend/app.py'])
        except KeyboardInterrupt:
            print("\n\nServer stopped.")
    
    elif choice == '2':
        print("\nRunning test scenarios...")
        subprocess.run([sys.executable, 'tests/run_scenarios.py'])
    
    elif choice == '3':
        show_usage()
    
    else:
        print("\nGoodbye!")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nExiting...")
    except Exception as e:
        print(f"\n\nError: {e}")
