"""
Simple Test - Verify Project Structure
Tests the system without requiring external dependencies
"""
import os
import sys

def check_project_structure():
    """Verify all required files and directories exist."""
    print("=" * 70)
    print("  Multi-Agent Chat System - Structure Verification")
    print("=" * 70)
    
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    
    required_structure = {
        'Directories': [
            'agents',
            'memory',
            'backend',
            'frontend',
            'tests',
            'outputs'
        ],
        'Agent Files': [
            'agents/coordinator.py',
            'agents/research_agent.py',
            'agents/analysis_agent.py',
            'agents/memory_agent.py'
        ],
        'Memory Files': [
            'memory/vector_store.py',
            'memory/metadata_store.py'
        ],
        'Backend Files': [
            'backend/app.py'
        ],
        'Frontend Files': [
            'frontend/index.html',
            'frontend/style.css',
            'frontend/script.js'
        ],
        'Test Files': [
            'tests/run_scenarios.py'
        ],
        'Documentation': [
            'README.md',
            'requirements.txt'
        ]
    }
    
    all_good = True
    
    for category, paths in required_structure.items():
        print(f"\n{category}:")
        for path in paths:
            full_path = os.path.join(base_dir, path)
            exists = os.path.exists(full_path)
            status = "✓" if exists else "✗"
            print(f"  {status} {path}")
            if not exists:
                all_good = False
    
    print("\n" + "=" * 70)
    if all_good:
        print("✓ All files and directories present!")
        print("=" * 70)
        print("\nProject structure is valid. Ready to install dependencies and run!")
        print("\nNext steps:")
        print("  1. Install dependencies: pip install -r requirements.txt")
        print("  2. Run tests: python tests/run_scenarios.py")
        print("  3. Or use quick start: python quick_start.py")
        return True
    else:
        print("✗ Some files or directories are missing!")
        print("=" * 70)
        return False


if __name__ == "__main__":
    check_project_structure()
