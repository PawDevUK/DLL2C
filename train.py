"""
Simple AI Training Script with Modular Data Management
Run this to train your AI with examples from separate topic files
"""

import sys
import os
from pathlib import Path
import time
import uuid

# Add the project root to Python path  
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(project_root / "src"))

# Change to project directory
os.chdir(project_root)

# Import the training data manager
from training_data_manager import TrainingDataManager

try:
    from src.core.training import AssistantTrainingInterface
    from src.core.knowledge_base import VectorKnowledgeBase
    print("✅ Successfully imported training modules")
except ImportError as e:
    print(f"❌ Import error: {e}")
    print("Creating basic training system...")
    
    # Create a simple training interface if imports fail
    import sqlite3
    import json
    from datetime import datetime
    
    class SimpleTrainer:
        def __init__(self):
            self.db_path = "data/training/simple_training.db"
            os.makedirs("data/training", exist_ok=True)
            self.init_db()
        
        def init_db(self):
            with sqlite3.connect(self.db_path) as conn:
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS training_data (
                        id INTEGER PRIMARY KEY,
                        question TEXT,
                        answer TEXT,
                        category TEXT,
                        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
                    )
                """)
        
        def add_example(self, question, answer, category="general"):
            with sqlite3.connect(self.db_path) as conn:
                conn.execute(
                    "INSERT INTO training_data (question, answer, category) VALUES (?, ?, ?)",
                    (question, answer, category)
                )
            print(f"✅ Added: {question[:50]}...")
        
        def get_stats(self):
            with sqlite3.connect(self.db_path) as conn:
                count = conn.execute("SELECT COUNT(*) FROM training_data").fetchone()[0]
            return f"Total training examples: {count}"

def train_with_examples():
    """Add training examples to the AI"""
    print("\n🎓 Starting AI Training Session...")
    print("=" * 50)
    
    try:
        # Try to use the full training system
        trainer = AssistantTrainingInterface()
        trainer.start_training_session("user_training", "Basic Setup")
        print("✅ Using full training system")
        
        # Add training examples - Core AI capabilities
        examples = [
            {
                "question": "What are you?",
                "answer": "I'm a local AI assistant with training capabilities. I can learn from conversations, search the internet for real-time information, and maintain a knowledge base. I'm designed to be trained by AI assistants and users to become more helpful over time.",
                "category": "identity"
            },
            {
                "question": "How do you learn?",
                "answer": "I learn through multiple methods: 1) Training examples like this conversation, 2) Feedback on my responses, 3) Real-time information from the internet, 4) Knowledge snippets added to my database. Every interaction helps me improve.",
                "category": "learning"
            },
            {
                "question": "What can you do?",
                "answer": "I can: chat and answer questions, search the web for current information, learn from training examples, maintain a knowledge base, process multiple AI models (Ollama, HuggingFace, OpenAI), provide a web interface for interaction, and continuously improve through feedback.",
                "category": "capabilities"
            },
            {
                "question": "How do I train you?",
                "answer": "You can train me by: 1) Using the web interface to chat and provide feedback, 2) Running training scripts to add examples, 3) Adding knowledge snippets through the API, 4) Providing question-answer pairs, 5) Rating my responses to improve quality.",
                "category": "training"
            },
            {
                "question": "Can you access the internet?",
                "answer": "Yes! I have internet access capabilities including web scraping, RSS feed monitoring, API integrations, and real-time information retrieval. I can search for current information, news, weather, and other online data to provide up-to-date responses.",
                "category": "internet"
            }
        ]
        
        # Add comprehensive Python training examples
        python_examples = [
            # Python Basics
            {
                "question": "What is Python?",
                "answer": "Python is a high-level, interpreted programming language created by Guido van Rossum in 1991. It's known for its simple, readable syntax and 'batteries included' philosophy. Python is dynamically typed, supports multiple programming paradigms (procedural, object-oriented, functional), and has a vast ecosystem of libraries.",
                "category": "python_basics"
            },
            {
                "question": "How do I create a variable in Python?",
                "answer": "In Python, you create variables by simply assigning values: `x = 5` (integer), `name = 'John'` (string), `pi = 3.14` (float), `is_active = True` (boolean). Python is dynamically typed, so you don't need to declare variable types explicitly.",
                "category": "python_basics"
            },
            {
                "question": "What are Python data types?",
                "answer": "Python has several built-in data types: int (integers), float (decimals), str (strings), bool (True/False), list (ordered, mutable), tuple (ordered, immutable), dict (key-value pairs), set (unique elements), and None (null value). Example: `numbers = [1, 2, 3]` (list), `point = (10, 20)` (tuple), `person = {'name': 'Alice', 'age': 30}` (dict).",
                "category": "python_basics"
            },
            {
                "question": "How do I write a function in Python?",
                "answer": "Use the `def` keyword: ```python\ndef greet(name, age=25):\n    '''This function greets a person'''\n    return f'Hello {name}, you are {age} years old'\n\n# Call the function\nresult = greet('Alice', 30)\nprint(result)  # Hello Alice, you are 30 years old```",
                "category": "python_functions"
            },
            {
                "question": "What are Python lists and how do I use them?",
                "answer": "Lists are ordered, mutable collections: `fruits = ['apple', 'banana', 'orange']`. Common operations: `fruits.append('grape')` (add), `fruits[0]` (access), `fruits[1:3]` (slice), `len(fruits)` (length), `'apple' in fruits` (check membership), `fruits.remove('banana')` (remove), `fruits.sort()` (sort in place).",
                "category": "python_data_structures"
            },
            {
                "question": "How do dictionaries work in Python?",
                "answer": "Dictionaries store key-value pairs: `student = {'name': 'John', 'age': 20, 'grades': [85, 90, 78]}`. Access: `student['name']`, add: `student['email'] = 'john@email.com'`, methods: `student.keys()`, `student.values()`, `student.items()`, `student.get('phone', 'Not found')` (safe access).",
                "category": "python_data_structures"
            },
            {
                "question": "What are Python loops?",
                "answer": "Python has for and while loops. For loop: `for i in range(5): print(i)` or `for item in [1,2,3]: print(item)`. While loop: `count = 0; while count < 5: print(count); count += 1`. Use `break` to exit early, `continue` to skip iteration, `else` clause runs if loop completes normally.",
                "category": "python_control_flow"
            },
            {
                "question": "How do if statements work in Python?",
                "answer": "If statements: ```python\nage = 18\nif age >= 18:\n    print('Adult')\nelif age >= 13:\n    print('Teenager')\nelse:\n    print('Child')```\nComparison operators: `==, !=, <, >, <=, >=`. Logical operators: `and, or, not`. Membership: `in, not in`.",
                "category": "python_control_flow"
            },
            # Python Advanced Concepts
            {
                "question": "What are Python classes and objects?",
                "answer": "Classes define blueprints for objects: ```python\nclass Person:\n    def __init__(self, name, age):\n        self.name = name\n        self.age = age\n    \n    def greet(self):\n        return f'Hi, I am {self.name}'\n\n# Create object\np = Person('Alice', 30)\nprint(p.greet())  # Hi, I am Alice```",
                "category": "python_oop"
            },
            {
                "question": "What is inheritance in Python?",
                "answer": "Inheritance allows classes to inherit from other classes: ```python\nclass Animal:\n    def __init__(self, name):\n        self.name = name\n    def speak(self):\n        pass\n\nclass Dog(Animal):\n    def speak(self):\n        return f'{self.name} says Woof!'\n\ndog = Dog('Buddy')\nprint(dog.speak())  # Buddy says Woof!```",
                "category": "python_oop"
            },
            {
                "question": "What are Python list comprehensions?",
                "answer": "List comprehensions create lists concisely: `squares = [x**2 for x in range(10)]` creates `[0, 1, 4, 9, 16, 25, 36, 49, 64, 81]`. With condition: `evens = [x for x in range(20) if x % 2 == 0]`. Nested: `matrix = [[i*j for j in range(3)] for i in range(3)]`.",
                "category": "python_advanced"
            },
            {
                "question": "How do I handle exceptions in Python?",
                "answer": "Use try-except blocks: ```python\ntry:\n    result = 10 / 0\nexcept ZeroDivisionError as e:\n    print(f'Error: {e}')\nexcept Exception as e:\n    print(f'Unexpected error: {e}')\nelse:\n    print('Success!')\nfinally:\n    print('Always executes')```",
                "category": "python_error_handling"
            },
            {
                "question": "What are Python decorators?",
                "answer": "Decorators modify or extend functions: ```python\ndef timer(func):\n    import time\n    def wrapper(*args, **kwargs):\n        start = time.time()\n        result = func(*args, **kwargs)\n        print(f'Took {time.time() - start:.2f}s')\n        return result\n    return wrapper\n\n@timer\ndef slow_function():\n    time.sleep(1)```",
                "category": "python_advanced"
            },
            {
                "question": "How do I work with files in Python?",
                "answer": "Use context managers for safe file handling: ```python\n# Write file\nwith open('data.txt', 'w') as f:\n    f.write('Hello World')\n\n# Read file\nwith open('data.txt', 'r') as f:\n    content = f.read()\n    \n# Read lines\nwith open('data.txt', 'r') as f:\n    lines = f.readlines()```",
                "category": "python_file_io"
            },
            # Python Libraries and Frameworks
            {
                "question": "What is NumPy and how do I use it?",
                "answer": "NumPy is for numerical computing with arrays: ```python\nimport numpy as np\n\narr = np.array([1, 2, 3, 4, 5])\nmatrix = np.array([[1, 2], [3, 4]])\nzeros = np.zeros((3, 3))\nones = np.ones((2, 4))\nresult = arr * 2  # Element-wise operations\nprint(arr.mean(), arr.sum(), arr.shape)```",
                "category": "python_libraries"
            },
            {
                "question": "How do I use pandas for data analysis?",
                "answer": "Pandas handles structured data: ```python\nimport pandas as pd\n\n# Create DataFrame\ndf = pd.DataFrame({'name': ['Alice', 'Bob'], 'age': [25, 30]})\n\n# Read CSV\ndf = pd.read_csv('data.csv')\n\n# Basic operations\nprint(df.head(), df.info(), df.describe())\nfiltered = df[df['age'] > 25]\ngrouped = df.groupby('category').mean()```",
                "category": "python_libraries"
            },
            {
                "question": "What is requests library in Python?",
                "answer": "Requests makes HTTP requests easy: ```python\nimport requests\n\n# GET request\nresponse = requests.get('https://api.github.com/users/octocat')\ndata = response.json()\n\n# POST request\nresponse = requests.post('https://api.example.com/data', \n                        json={'key': 'value'},\n                        headers={'Authorization': 'Bearer token'})```",
                "category": "python_libraries"
            },
            {
                "question": "How do I create a web API with Flask?",
                "answer": "Flask creates simple web APIs: ```python\nfrom flask import Flask, jsonify, request\n\napp = Flask(__name__)\n\n@app.route('/api/users', methods=['GET'])\ndef get_users():\n    return jsonify([{'id': 1, 'name': 'Alice'}])\n\n@app.route('/api/users', methods=['POST'])\ndef create_user():\n    data = request.json\n    return jsonify({'status': 'created', 'user': data})\n\nif __name__ == '__main__':\n    app.run(debug=True)```",
                "category": "python_web"
            },
            {
                "question": "What is FastAPI and how is it different from Flask?",
                "answer": "FastAPI is a modern, fast web framework with automatic API documentation: ```python\nfrom fastapi import FastAPI\nfrom pydantic import BaseModel\n\napp = FastAPI()\n\nclass User(BaseModel):\n    name: str\n    age: int\n\n@app.get('/users/{user_id}')\nasync def get_user(user_id: int):\n    return {'id': user_id, 'name': 'Alice'}\n\n@app.post('/users')\nasync def create_user(user: User):\n    return {'status': 'created', 'user': user}```\nFastAPI offers type hints, automatic validation, async support, and auto-generated docs.",
                "category": "python_web"
            },
            # Python Best Practices
            {
                "question": "What are Python coding best practices?",
                "answer": "Follow PEP 8 style guide: use 4 spaces for indentation, lowercase_with_underscores for variables/functions, CapitalCase for classes. Write docstrings, use meaningful names, keep functions small, handle exceptions properly, use list comprehensions when readable, avoid global variables, and use virtual environments for projects.",
                "category": "python_best_practices"
            },
            {
                "question": "How do I debug Python code?",
                "answer": "Debugging techniques: 1) Use `print()` statements, 2) Python debugger: `import pdb; pdb.set_trace()`, 3) IDE debuggers, 4) Logging: `import logging; logging.debug('message')`, 5) Unit tests with `unittest` or `pytest`, 6) Static analysis with `pylint` or `flake8`, 7) Type checking with `mypy`.",
                "category": "python_debugging"
            },
            {
                "question": "What are virtual environments in Python?",
                "answer": "Virtual environments isolate project dependencies: ```bash\n# Create virtual environment\npython -m venv myenv\n\n# Activate\n# Windows:\nmyenv\\Scripts\\activate\n# Linux/Mac:\nsource myenv/bin/activate\n\n# Install packages\npip install requests\n\n# Save dependencies\npip freeze > requirements.txt\n\n# Install from requirements\npip install -r requirements.txt```",
                "category": "python_environment"
            },
            {
                "question": "How do I work with JSON in Python?",
                "answer": "Use the json module: ```python\nimport json\n\n# Python to JSON\ndata = {'name': 'Alice', 'age': 30}\njson_string = json.dumps(data)\n\n# JSON to Python\nparsed_data = json.loads(json_string)\n\n# File operations\nwith open('data.json', 'w') as f:\n    json.dump(data, f, indent=2)\n\nwith open('data.json', 'r') as f:\n    loaded_data = json.load(f)```",
                "category": "python_data_formats"
            },
            {
                "question": "What are Python generators?",
                "answer": "Generators create iterators efficiently: ```python\n# Generator function\ndef countdown(n):\n    while n > 0:\n        yield n\n        n -= 1\n\n# Generator expression\nsquares = (x**2 for x in range(10))\n\n# Usage\nfor num in countdown(5):\n    print(num)  # 5, 4, 3, 2, 1\n\n# Memory efficient for large datasets\nsum_squares = sum(x**2 for x in range(1000000))```",
                "category": "python_advanced"
            },
            {
                "question": "How do I work with dates and times in Python?",
                "answer": "Use datetime module: ```python\nfrom datetime import datetime, date, timedelta\n\n# Current time\nnow = datetime.now()\ntoday = date.today()\n\n# Create specific date\nbirthday = datetime(1990, 5, 15, 14, 30)\n\n# Formatting\nformatted = now.strftime('%Y-%m-%d %H:%M:%S')\n\n# Parsing\nparsed = datetime.strptime('2023-12-25', '%Y-%m-%d')\n\n# Arithmetic\ntomorrow = today + timedelta(days=1)```",
                "category": "python_datetime"
            }
        ]
        
        # Combine all examples
        all_examples = examples + python_examples
        
        for example in all_examples:
            trainer.provide_example(
                user_question=example["question"],
                expected_answer=example["answer"],
                tags=[example["category"], "basic_training"]
            )
        
        # Add knowledge snippets
        knowledge_items = [
            {
                "title": "AI Training Process",
                "content": "This AI learns through conversational training, feedback loops, and real-time web data integration. It maintains a SQLite database of training examples and uses vector embeddings for semantic search.",
                "category": "system"
            },
            {
                "title": "Local AI Models",
                "content": "The system supports multiple AI models including Ollama for local inference, HuggingFace transformers, OpenAI GPT models, and Anthropic Claude. Models can be switched dynamically based on availability.",
                "category": "technology"
            },
            {
                "title": "Python Programming Language Overview",
                "content": "Python is a high-level, interpreted programming language created by Guido van Rossum in 1991. It emphasizes code readability with significant whitespace, supports multiple programming paradigms, and has a comprehensive standard library. Python is widely used in web development, data science, AI, automation, and scientific computing.",
                "category": "programming"
            },
            {
                "title": "Python Data Structures Deep Dive",
                "content": "Python's built-in data structures: Lists (mutable, ordered), Tuples (immutable, ordered), Dictionaries (key-value pairs, O(1) lookup), Sets (unique elements, fast membership testing). Advanced: Collections module provides namedtuple, defaultdict, Counter, deque. Time complexities: list append O(1), dict access O(1), set operations O(1) average.",
                "category": "python_advanced"
            },
            {
                "title": "Python Object-Oriented Programming",
                "content": "Python OOP features: Classes define object blueprints, __init__ constructor, self parameter for instance methods, inheritance with super(), multiple inheritance, method resolution order (MRO), special methods (__str__, __repr__, __len__), properties with @property decorator, class methods with @classmethod, static methods with @staticmethod.",
                "category": "python_oop"
            },
            {
                "title": "Python Standard Library Essentials",
                "content": "Key standard library modules: os (operating system interface), sys (system parameters), pathlib (object-oriented paths), json (JSON encoder/decoder), datetime (date/time handling), re (regular expressions), collections (specialized containers), itertools (iterator functions), functools (higher-order functions), urllib (URL handling).",
                "category": "python_stdlib"
            },
            {
                "title": "Python Web Development Frameworks",
                "content": "Major Python web frameworks: Django (full-featured, batteries included, ORM, admin panel), Flask (lightweight, flexible, micro-framework), FastAPI (modern, fast, automatic API docs, type hints), Pyramid (flexible, good for large apps), Tornado (asynchronous networking), Bottle (single-file micro-framework).",
                "category": "python_web"
            },
            {
                "title": "Python Data Science Stack",
                "content": "Essential data science libraries: NumPy (numerical computing, N-dimensional arrays), Pandas (data manipulation, DataFrames), Matplotlib (plotting, visualization), Seaborn (statistical visualization), Scikit-learn (machine learning), Jupyter (interactive notebooks), SciPy (scientific computing), Plotly (interactive plots).",
                "category": "python_datascience"
            },
            {
                "title": "Python Machine Learning Libraries",
                "content": "ML/AI libraries: TensorFlow (deep learning by Google), PyTorch (dynamic neural networks by Facebook), Keras (high-level neural networks API), Scikit-learn (traditional ML algorithms), XGBoost (gradient boosting), NLTK/spaCy (natural language processing), OpenCV (computer vision), Hugging Face Transformers (pre-trained models).",
                "category": "python_ml"
            },
            {
                "title": "Python Performance Optimization",
                "content": "Performance techniques: Use built-in functions and libraries, list comprehensions over loops, generators for memory efficiency, cProfile for profiling, NumPy for numerical operations, Cython for C extensions, multiprocessing for CPU-bound tasks, asyncio for I/O-bound tasks, proper algorithm selection (O(n) vs O(n²)).",
                "category": "python_performance"
            },
            {
                "title": "Python Testing and Quality Assurance",
                "content": "Testing frameworks: unittest (built-in testing), pytest (feature-rich testing), doctest (documentation testing), coverage (test coverage measurement). Quality tools: pylint (static analysis), flake8 (style guide enforcement), black (code formatting), mypy (static type checking), pre-commit (git hooks).",
                "category": "python_testing"
            },
            {
                "title": "Python Design Patterns",
                "content": "Common design patterns in Python: Singleton (single instance), Factory (object creation), Observer (event handling), Decorator (behavior modification), Strategy (algorithm selection), Command (encapsulate requests), MVC (Model-View-Controller), Repository (data access abstraction), Context Manager (resource management with 'with' statement).",
                "category": "python_patterns"
            }
        ]
        
        for item in knowledge_items:
            trainer.provide_knowledge(
                title=item["title"],
                content=item["content"],
                category=item["category"],
                importance=3
            )
        
        # Show training progress
        progress = trainer.get_training_progress()
        print(f"\n📊 Training Complete!")
        print(f"📝 Total Examples: {progress['total_examples']}")
        print(f"💬 Total Conversations: {progress['total_conversations']}")
        print(f"📚 Total Knowledge: {progress['total_knowledge']}")
        
    except Exception as e:
        print(f"⚠️  Full system not available, using simple trainer: {e}")
        
        # Fallback to simple trainer
        trainer = SimpleTrainer()
        
        examples = [
            ("What are you?", "I'm a local AI assistant that can learn and access the internet.", "identity"),
            ("How do you work?", "I use AI models to understand questions and provide helpful answers.", "general"),
            ("Can you learn?", "Yes, I can learn from examples and feedback to improve over time.", "learning"),
            ("What is Python?", "Python is a high-level programming language known for its simplicity and readability. It's used for web development, data science, AI, and automation.", "python"),
            ("How do I create a variable in Python?", "In Python, create variables by assignment: x = 5, name = 'John', is_active = True. Python is dynamically typed.", "python"),
            ("What are Python lists?", "Lists are ordered, mutable collections: fruits = ['apple', 'banana']. Use append(), remove(), and indexing like fruits[0].", "python"),
            ("How do Python functions work?", "Define functions with 'def': def greet(name): return f'Hello {name}'. Call with greet('Alice').", "python"),
            ("What are Python classes?", "Classes define object blueprints: class Person: def __init__(self, name): self.name = name. Create with p = Person('Alice').", "python")
        ]
        
        for question, answer, category in examples:
            trainer.add_example(question, answer, category)
        
        print(f"\n📊 {trainer.get_stats()}")

def interactive_training():
    """Interactive training session"""
    print("\n🤖 Interactive Training Mode")
    print("Enter question-answer pairs to train the AI")
    print("Type 'quit' to exit\n")
    
    try:
        trainer = AssistantTrainingInterface()
        trainer.start_training_session("interactive", "User Training")
        
        while True:
            question = input("Question: ").strip()
            if question.lower() in ['quit', 'exit', 'q']:
                break
            
            answer = input("Answer: ").strip()
            if answer.lower() in ['quit', 'exit', 'q']:
                break
            
            category = input("Category (optional): ").strip() or "user_provided"
            
            trainer.provide_example(question, answer, tags=[category])
            print("✅ Training example added!\n")
        
        progress = trainer.get_training_progress()
        print(f"\n📊 Session Complete! Added examples to total of {progress['total_examples']}")
        
    except Exception as e:
        print(f"❌ Error in interactive training: {e}")

if __name__ == "__main__":
    print("🤖 AI Training System")
    print("=" * 30)
    
    print("\nOptions:")
    print("1. Train with example data")
    print("2. Interactive training")
    print("3. Both")
    
def train_with_modular_data():
    """Enhanced training function using modular training data files"""
    print("🚀 Starting Smart Modular Training...")
    
    # Initialize the training data manager
    data_manager = TrainingDataManager()
    
    # Load all untrained content from topic files
    untrained_content = data_manager.load_all_untrained_content()
    
    if not untrained_content:
        print("📚 All training data is up to date! No new content to train.")
        stats = data_manager.get_training_stats()
        print(f"📊 Training Statistics:")
        print(f"  Total trained items: {stats['total_trained_items']}")
        print(f"  By category: {stats['by_category']}")
        return
    
    # Start training session
    session_id = str(uuid.uuid4())
    start_time = time.time()
    total_new_examples = 0
    
    print(f"📊 Found new training content:")
    for filename, file_content in untrained_content.items():
        print(f"  {filename}:")
        for array_name, items in file_content.items():
            print(f"    {array_name}: {len(items)} new items")
            total_new_examples += len(items)
    
    print(f"\n🎯 Training {total_new_examples} new items...")
    
    try:
        # Try to use the advanced training interface
        trainer = AssistantTrainingInterface()
        
        examples_trained = 0
        knowledge_trained = 0
        
        # Process each training file
        for filename, file_content in untrained_content.items():
            print(f"\n📖 Processing {filename}...")
            
            for array_name, items in file_content.items():
                if not items:  # Skip empty arrays
                    continue
                    
                print(f"  Training {len(items)} items from {array_name}...")
                
                for item in items:
                    try:
                        if 'question' in item and 'answer' in item:
                            # This is an example
                            trainer.provide_example(
                                user_question=item["question"],
                                expected_answer=item["answer"],
                                tags=[item.get("category", "general"), "modular_training"]
                            )
                            
                            # Mark as trained
                            data_manager.mark_content_trained(
                                item, "example", 
                                item.get("category", "general"), 
                                filename
                            )
                            examples_trained += 1
                            
                        elif 'title' in item and 'content' in item:
                            # This is knowledge
                            trainer.provide_knowledge(
                                title=item["title"],
                                content=item["content"],
                                category=item.get("category", "general"),
                                importance=item.get("importance", 3)
                            )
                            
                            # Mark as trained
                            data_manager.mark_content_trained(
                                item, "knowledge", 
                                item.get("category", "general"), 
                                filename
                            )
                            knowledge_trained += 1
                            
                    except Exception as e:
                        print(f"    ⚠️  Error training item: {e}")
                        continue
        
        # Record training session metrics
        training_time = time.time() - start_time
        data_manager.record_training_session(
            session_id, total_new_examples, 
            examples_trained + knowledge_trained, training_time
        )
        
        # Show training progress
        progress = trainer.get_training_progress()
        print(f"\n✅ Modular Training Complete!")
        print(f"📝 New Examples Trained: {examples_trained}")
        print(f"📚 New Knowledge Trained: {knowledge_trained}")
        print(f"⏱️  Training Time: {training_time:.2f} seconds")
        print(f"📊 Total System Stats:")
        print(f"  Total Examples: {progress.get('total_examples', 0)}")
        print(f"  Total Conversations: {progress.get('total_conversations', 0)}")
        print(f"  Total Knowledge: {progress.get('total_knowledge', 0)}")
        
    except Exception as e:
        print(f"⚠️  Advanced training system not available: {e}")
        print("📚 Using fallback training system...")
        
        # Fallback training with simple system
        trainer = SimpleTrainer()
        
        for filename, file_content in untrained_content.items():
            for array_name, items in file_content.items():
                for item in items:
                    if 'question' in item and 'answer' in item:
                        trainer.add_example(
                            item["question"], 
                            item["answer"], 
                            item.get("category", "general")
                        )
                        
                        # Mark as trained
                        data_manager.mark_content_trained(
                            item, "example", 
                            item.get("category", "general"), 
                            filename
                        )
        
        print(f"✅ Fallback training complete!")

def legacy_training():
    """Original training function - kept for backward compatibility"""
    print("🎓 Running Legacy Training Menu...")
    
    print("\n🎯 Choose training mode:")
    print("1. 📚 Train with comprehensive examples")
    print("2. 💬 Interactive training mode")
    print("3. 🚀 Both modes")
    
    choice = input("\nChoose (1-3): ").strip()
    
    if choice == "1":
        train_with_examples()
    elif choice == "2":
        interactive_training()
    elif choice == "3":
        train_with_examples()
        print("\n" + "="*50)
        interactive_training()
    else:
        print("Running default training...")
        train_with_examples()

def main():
    """Main training function with smart modular training"""
    import sys
    
    print("🤖 AI Training System")
    print("="*50)
    
    # Check command line arguments
    if len(sys.argv) > 1:
        if sys.argv[1] == "--legacy":
            print("🔄 Using legacy training system...")
            legacy_training()
            return
        elif sys.argv[1] == "--smart":
            print("🧠 Using smart modular training...")
            train_with_modular_data()
            return
    
    # Default: Try smart training first, fall back to legacy if needed
    print("🎯 Choose training mode:")
    print("1. 🧠 Smart Modular Training (recommended)")
    print("2. 🎓 Legacy Training System")
    print("3. 📊 Show Training Statistics")
    
    choice = input("\nChoose (1-3): ").strip()
    
    if choice == "1" or choice == "":
        try:
            train_with_modular_data()
        except Exception as e:
            print(f"⚠️  Modular training failed: {e}")
            print("🔄 Falling back to legacy training...")
            legacy_training()
    elif choice == "2":
        legacy_training()
    elif choice == "3":
        # Show training statistics
        try:
            data_manager = TrainingDataManager()
            stats = data_manager.get_training_stats()
            print("\n📊 Training Statistics:")
            print(f"  Total trained items: {stats['total_trained_items']}")
            print(f"  By category: {stats['by_category']}")
            print(f"  Recent sessions: {stats['recent_sessions']}")
            print(f"  Recent new examples: {stats['recent_new_examples']}")
            if stats['avg_training_time']:
                print(f"  Average training time: {stats['avg_training_time']:.2f}s")
        except Exception as e:
            print(f"⚠️  Could not load statistics: {e}")
    else:
        print("Invalid choice. Using smart modular training...")
        train_with_modular_data()
    
    choice = input("\nChoose (1-3): ").strip()
    
    if choice == "1":
        train_with_examples()
    elif choice == "2":
        interactive_training()
    elif choice == "3":
        train_with_examples()
        print("\n" + "="*50)
        interactive_training()
    else:
        print("Running default training...")
        train_with_examples()
    
    print("\n🎉 Training session complete!")
    print("💡 Next steps:")
    print("   - Run 'python start.py' to test your trained AI")
    print("   - Use the web interface to chat and provide feedback")
    print("   - Add more training examples as needed")

if __name__ == "__main__":
    main()
