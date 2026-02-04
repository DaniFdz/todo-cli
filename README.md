# TODO CLI

A simple, production-ready command-line TODO manager written in Python.

## Features

- ✅ Add todos with titles and optional descriptions
- 📋 List all todos with pretty, colorized output
- ✓ Mark todos as completed
- 🗑️ Delete individual todos
- 🧹 Clear all completed todos at once
- 💾 Automatic JSON persistence
- 🎨 Colorized terminal output (when supported)

## Installation

No external dependencies required! This application uses only Python standard library.

```bash
# Clone or download the files
# Make sure you have Python 3.7+

# Optional: Make cli.py executable
chmod +x cli.py
```

## Usage

### Add a new todo

```bash
# Simple todo
python cli.py add "Buy groceries"

# Todo with description
python cli.py add "Call mom" -d "Remember to ask about the birthday party"
python cli.py add "Finish report" --description "Include Q4 metrics"
```

### List todos

```bash
# List all todos
python cli.py list

# List only pending todos
python cli.py list --pending
python cli.py list -p

# List only completed todos
python cli.py list --done
python cli.py list -d
```

### Mark a todo as done

```bash
python cli.py done 1
python cli.py done 3
```

### Delete a todo

```bash
python cli.py delete 2
```

### Clear all completed todos

```bash
python cli.py clear
```

### Using a custom file

```bash
# Use a different file for storage
python cli.py -f work-todos.json add "Finish presentation"
python cli.py -f work-todos.json list
```

## Examples

### Complete workflow example

```bash
$ python cli.py add "Learn Python"
✓ Added todo #1: Learn Python

$ python cli.py add "Build a TODO app" -d "With CLI interface"
✓ Added todo #2: Build a TODO app

$ python cli.py add "Write documentation"
✓ Added todo #3: Write documentation

$ python cli.py list

📋 TODO List
   3 pending, 0 completed

Pending:
  ○ [1] Learn Python
  ○ [2] Build a TODO app
      With CLI interface
  ○ [3] Write documentation

$ python cli.py done 1
✓ Marked as done: Learn Python

$ python cli.py done 2
✓ Marked as done: Build a TODO app

$ python cli.py list

📋 TODO List
   1 pending, 2 completed

Pending:
  ○ [3] Write documentation

Completed:
  ✓ [1] Learn Python
  ✓ [2] Build a TODO app
      With CLI interface

$ python cli.py clear
✓ Cleared 2 completed todos.

$ python cli.py list

📋 TODO List
   1 pending, 0 completed

Pending:
  ○ [3] Write documentation
```

## Data Storage

Todos are stored in a JSON file (`todos.json` by default) in the current directory. The file format is:

```json
{
  "next_id": 4,
  "todos": [
    {
      "id": 1,
      "title": "Example todo",
      "description": "Optional description",
      "status": "pending",
      "created_at": "2024-01-15T10:30:00.123456"
    }
  ]
}
```

## Error Handling

The application handles common errors gracefully:

- **Empty title**: Shows an error message when trying to add a todo without a title
- **Invalid ID**: Shows an error when the specified todo ID doesn't exist
- **Non-numeric ID**: Shows an error when the ID isn't a valid number
- **Missing file**: Automatically creates a new todo list if the file doesn't exist

## Running Tests

```bash
# Run all tests
python -m pytest test_todo.py -v

# Or with unittest
python -m unittest test_todo -v

# Run with coverage (requires pytest-cov)
python -m pytest test_todo.py --cov=todo --cov-report=term-missing
```

## Project Structure

```
todo-cli/
├── todo.py          # Core classes (TodoItem, TodoManager)
├── cli.py           # Command-line interface
├── test_todo.py     # Unit tests
├── README.md        # This file
├── requirements.txt # Dependencies (empty - stdlib only)
└── todos.json       # Data file (created on first use)
```

## API Usage

You can also use the core classes directly in your Python code:

```python
from todo import TodoManager, TodoItem

# Create a manager
manager = TodoManager(filepath="my-todos.json")
manager.load_or_create()

# Add todos
todo = manager.add_todo("My task", description="Details here")
print(f"Created todo #{todo.id}")

# List todos
for todo in manager.list_todos(status="pending"):
    print(f"- {todo.title}")

# Mark as done
manager.mark_done(1)

# Save changes
manager.save_to_file()
```

## License

MIT License - Feel free to use and modify as needed.
