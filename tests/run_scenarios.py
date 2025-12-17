"""
Test Scenarios for Multi-Agent Chat System
Runs all 5 required test cases and saves outputs
"""
import sys
import os

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agents.coordinator import CoordinatorAgent
from datetime import datetime


def print_separator(title=""):
    """Print a visual separator."""
    print("\n" + "=" * 80)
    if title:
        print(f" {title}")
        print("=" * 80)


def print_trace(trace):
    """Print formatted trace."""
    print("\n--- Agent Collaboration Trace ---")
    for entry in trace:
        timestamp = entry['timestamp'].split('T')[1][:8]
        level_symbol = "✓" if entry['level'] == "INFO" else "⚠" if entry['level'] == "WARNING" else "✗"
        print(f"[{timestamp}] {level_symbol} {entry['agent']}: {entry['message']}")


def run_test_scenario(scenario_name, query, output_file):
    """Run a single test scenario."""
    print_separator(f"TEST: {scenario_name}")
    print(f"Query: {query}")
    print(f"Output file: {output_file}")
    
    # Initialize coordinator
    coordinator = CoordinatorAgent()
    
    # Process query
    result = coordinator.process_query(query)
    
    # Print results to console
    print_trace(result['trace'])
    print(f"\n--- Final Response ---")
    print(f"Success: {result['success']}")
    print(f"Confidence: {result['confidence']:.2f}")
    print(f"Agents Used: {', '.join(result['agents_used'])}")
    print(f"\nResponse:\n{result['response']}")
    
    # Save to file
    output_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'outputs')
    os.makedirs(output_dir, exist_ok=True)
    
    output_path = os.path.join(output_dir, output_file)
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(f"Multi-Agent Chat System - Test Output\n")
        f.write(f"=" * 80 + "\n")
        f.write(f"Test: {scenario_name}\n")
        f.write(f"Query: {query}\n")
        f.write(f"Timestamp: {datetime.now().isoformat()}\n")
        f.write(f"=" * 80 + "\n\n")
        
        f.write("AGENT COLLABORATION TRACE\n")
        f.write("-" * 80 + "\n")
        for entry in result['trace']:
            timestamp = entry['timestamp'].split('T')[1][:8]
            f.write(f"[{timestamp}] {entry['agent']}: {entry['message']}\n")
        
        f.write("\n" + "=" * 80 + "\n")
        f.write("FINAL RESPONSE\n")
        f.write("=" * 80 + "\n")
        f.write(f"Success: {result['success']}\n")
        f.write(f"Confidence: {result['confidence']:.2f}\n")
        f.write(f"Agents Used: {', '.join(result['agents_used'])}\n")
        f.write(f"\nResponse:\n{result['response']}\n")
    
    print(f"\n✓ Output saved to: {output_path}")
    return result


def main():
    """Run all test scenarios."""
    print_separator("Multi-Agent Chat System - Test Suite")
    print(f"Starting test execution at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Test 1: Simple Query
    run_test_scenario(
        scenario_name="Simple Query",
        query="What is Python?",
        output_file="simple_query.txt"
    )
    
    # Test 2: Complex Research + Analysis
    run_test_scenario(
        scenario_name="Complex Research + Analysis",
        query="Compare Python and JavaScript for web development",
        output_file="complex_query.txt"
    )
    
    # Test 3: Memory Recall
    print_separator("Memory Recall Test - Part 1")
    coordinator = CoordinatorAgent()
    
    # First, ask a question to store in memory
    print("First query (to populate memory):")
    result1 = coordinator.process_query("What is machine learning?")
    print(f"Response: {result1['response'][:100]}...")
    
    # Then ask about the previous conversation
    print_separator("Memory Recall Test - Part 2")
    print("Second query (recalling previous conversation):")
    run_test_scenario(
        scenario_name="Memory Recall",
        query="What did we discuss before?",
        output_file="memory_test.txt"
    )
    
    # Test 4: Multi-Step Task
    run_test_scenario(
        scenario_name="Multi-Step Task",
        query="Research AI trends and analyze which one is most promising",
        output_file="multi_step.txt"
    )
    
    # Test 5: Collaborative Comparison & Recommendation
    run_test_scenario(
        scenario_name="Collaborative Comparison & Recommendation",
        query="Compare cloud providers AWS, Azure, and GCP, and recommend the best for startups",
        output_file="collaborative.txt"
    )
    
    print_separator("Test Suite Complete")
    print("All scenarios executed successfully!")
    print("\nOutput files created in outputs/ directory:")
    print("  - simple_query.txt")
    print("  - complex_query.txt")
    print("  - memory_test.txt")
    print("  - multi_step.txt")
    print("  - collaborative.txt")


if __name__ == "__main__":
    main()
