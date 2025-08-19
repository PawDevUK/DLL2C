#!/usr/bin/env python3
"""
Training Data Manager Demo
This script demonstrates how the modular training system works
"""

import os
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from training_data_manager import TrainingDataManager

def demonstrate_system():
    """Demonstrate the training data management system"""
    print("🚀 Training Data Manager Demonstration")
    print("=" * 60)
    
    # Initialize the manager
    manager = TrainingDataManager()
    
    # Show current statistics
    print("\n📊 Current Training Statistics:")
    stats = manager.get_training_stats()
    print(f"  📝 Total trained items: {stats['total_trained_items']}")
    print(f"  📚 By category: {stats['by_category']}")
    print(f"  🕒 Recent sessions: {stats['recent_sessions']}")
    print(f"  ⚡ Recent new examples: {stats['recent_new_examples']}")
    if stats['avg_training_time']:
        print(f"  ⏱️  Average training time: {stats['avg_training_time']:.2f}s")
    
    # Show available training files
    print("\n📂 Available Training Data Files:")
    training_files = manager.get_all_training_files()
    for i, file_path in enumerate(training_files, 1):
        filename = os.path.basename(file_path)
        print(f"  {i}. {filename}")
    
    # Show what content would be loaded (untrained)
    print("\n🔍 Checking for untrained content...")
    untrained_content = manager.load_all_untrained_content()
    
    if not untrained_content:
        print("  ✅ All content is up to date! No new training needed.")
    else:
        print("  🆕 Found new content to train:")
        total_new = 0
        for filename, file_content in untrained_content.items():
            print(f"    📁 {filename}:")
            for array_name, items in file_content.items():
                print(f"      📋 {array_name}: {len(items)} new items")
                total_new += len(items)
        print(f"  🎯 Total new items: {total_new}")
    
    # Show content from a specific file
    print("\n📖 Sample Content from Training Files:")
    for file_path in training_files[:2]:  # Show first 2 files
        filename = os.path.basename(file_path)
        print(f"\n  📄 From {filename}:")
        try:
            content = manager.load_training_data_from_file(file_path)
            for array_name, items in content.items():
                if items:  # Only show if there are untrained items
                    item = items[0]  # Show first item as example
                    if 'question' in item:
                        question = item['question'][:60] + "..." if len(item['question']) > 60 else item['question']
                        print(f"    ❓ Example: {question}")
                    elif 'title' in item:
                        print(f"    📚 Knowledge: {item['title']}")
                    print(f"      📊 Category: {item.get('category', 'general')}")
                    print(f"      🏷️  Tags: {item.get('tags', [])}")
                    break
        except Exception as e:
            print(f"    ⚠️  Error loading {filename}: {e}")

def interactive_demo():
    """Interactive demonstration of the system"""
    print("\n🎮 Interactive Demo Mode")
    print("-" * 30)
    
    manager = TrainingDataManager()
    
    while True:
        print("\nChoose an option:")
        print("1. 📊 Show training statistics")
        print("2. 🔍 Check for new content")
        print("3. 📁 List training data files")
        print("4. 🧪 Test smart loading")
        print("5. 🚪 Exit")
        
        choice = input("\nEnter your choice (1-5): ").strip()
        
        if choice == "1":
            stats = manager.get_training_stats()
            print(f"\n📊 Training Statistics:")
            print(f"  Total items: {stats['total_trained_items']}")
            print(f"  Categories: {stats['by_category']}")
            
        elif choice == "2":
            untrained = manager.load_all_untrained_content()
            if untrained:
                total = sum(len(items) for file_content in untrained.values() 
                           for items in file_content.values())
                print(f"  🆕 Found {total} new items to train")
            else:
                print("  ✅ All content up to date")
                
        elif choice == "3":
            files = manager.get_all_training_files()
            print(f"  📁 Found {len(files)} training data files:")
            for file_path in files:
                filename = os.path.basename(file_path)
                print(f"    • {filename}")
                
        elif choice == "4":
            print("  🧪 Testing smart loading system...")
            untrained = manager.load_all_untrained_content()
            print(f"  📊 Result: {len(untrained)} files with new content")
            
        elif choice == "5":
            print("  👋 Goodbye!")
            break
            
        else:
            print("  ❌ Invalid choice, please try again")

def main():
    """Main function to run the demonstration"""
    print("🎯 Training Data Manager Demo")
    print("Choose demo mode:")
    print("1. 📺 Automatic demonstration")
    print("2. 🎮 Interactive mode")
    print("3. 🏃 Quick stats only")
    
    choice = input("\nEnter your choice (1-3): ").strip()
    
    if choice == "1":
        demonstrate_system()
    elif choice == "2":
        interactive_demo()
    elif choice == "3":
        manager = TrainingDataManager()
        stats = manager.get_training_stats()
        print(f"\n⚡ Quick Stats:")
        print(f"   Total trained: {stats['total_trained_items']}")
        print(f"   Categories: {len(stats['by_category'])}")
        print(f"   Recent sessions: {stats['recent_sessions']}")
    else:
        print("Running automatic demo...")
        demonstrate_system()

if __name__ == "__main__":
    main()
