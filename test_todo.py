"""Unit tests for the TODO application."""

import json
import os
import tempfile
import unittest
from datetime import datetime

from todo import (
    TodoItem,
    TodoManager,
    TodoError,
    TodoNotFoundError,
    InvalidTodoError,
)


class TestTodoItem(unittest.TestCase):
    """Tests for the TodoItem class."""

    def test_create_todo_item(self):
        """Test creating a basic todo item."""
        todo = TodoItem(id=1, title="Test todo")
        self.assertEqual(todo.id, 1)
        self.assertEqual(todo.title, "Test todo")
        self.assertEqual(todo.description, "")
        self.assertEqual(todo.status, "pending")
        self.assertIsNotNone(todo.created_at)

    def test_create_todo_with_description(self):
        """Test creating a todo with description."""
        todo = TodoItem(id=1, title="Test", description="A detailed description")
        self.assertEqual(todo.description, "A detailed description")

    def test_create_todo_strips_whitespace(self):
        """Test that title and description are stripped of whitespace."""
        todo = TodoItem(id=1, title="  Test  ", description="  Desc  ")
        self.assertEqual(todo.title, "Test")
        self.assertEqual(todo.description, "Desc")

    def test_empty_title_raises_error(self):
        """Test that empty title raises InvalidTodoError."""
        with self.assertRaises(InvalidTodoError) as context:
            TodoItem(id=1, title="")
        self.assertIn("cannot be empty", str(context.exception))

    def test_whitespace_only_title_raises_error(self):
        """Test that whitespace-only title raises InvalidTodoError."""
        with self.assertRaises(InvalidTodoError):
            TodoItem(id=1, title="   ")

    def test_invalid_status_raises_error(self):
        """Test that invalid status raises InvalidTodoError."""
        with self.assertRaises(InvalidTodoError) as context:
            TodoItem(id=1, title="Test", status="invalid")
        self.assertIn("Invalid status", str(context.exception))

    def test_mark_done(self):
        """Test marking a todo as done."""
        todo = TodoItem(id=1, title="Test")
        self.assertEqual(todo.status, "pending")
        self.assertFalse(todo.is_done())
        
        todo.mark_done()
        self.assertEqual(todo.status, "done")
        self.assertTrue(todo.is_done())

    def test_to_dict(self):
        """Test converting todo to dictionary."""
        todo = TodoItem(id=1, title="Test", description="Desc")
        data = todo.to_dict()
        
        self.assertEqual(data["id"], 1)
        self.assertEqual(data["title"], "Test")
        self.assertEqual(data["description"], "Desc")
        self.assertEqual(data["status"], "pending")
        self.assertIn("created_at", data)

    def test_from_dict(self):
        """Test creating todo from dictionary."""
        data = {
            "id": 5,
            "title": "Loaded todo",
            "description": "From dict",
            "status": "done",
            "created_at": "2024-01-01T12:00:00"
        }
        todo = TodoItem.from_dict(data)
        
        self.assertEqual(todo.id, 5)
        self.assertEqual(todo.title, "Loaded todo")
        self.assertEqual(todo.description, "From dict")
        self.assertEqual(todo.status, "done")
        self.assertEqual(todo.created_at, "2024-01-01T12:00:00")

    def test_from_dict_with_minimal_data(self):
        """Test creating todo from dictionary with only required fields."""
        data = {"id": 1, "title": "Minimal"}
        todo = TodoItem.from_dict(data)
        
        self.assertEqual(todo.id, 1)
        self.assertEqual(todo.title, "Minimal")
        self.assertEqual(todo.description, "")
        self.assertEqual(todo.status, "pending")


class TestTodoManager(unittest.TestCase):
    """Tests for the TodoManager class."""

    def setUp(self):
        """Set up test fixtures."""
        self.manager = TodoManager()

    def test_add_todo(self):
        """Test adding a todo."""
        todo = self.manager.add_todo("New task")
        
        self.assertEqual(todo.id, 1)
        self.assertEqual(todo.title, "New task")
        self.assertEqual(len(self.manager.todos), 1)

    def test_add_todo_with_description(self):
        """Test adding a todo with description."""
        todo = self.manager.add_todo("Task", description="Details here")
        self.assertEqual(todo.description, "Details here")

    def test_add_multiple_todos_increments_id(self):
        """Test that adding multiple todos increments IDs."""
        todo1 = self.manager.add_todo("First")
        todo2 = self.manager.add_todo("Second")
        todo3 = self.manager.add_todo("Third")
        
        self.assertEqual(todo1.id, 1)
        self.assertEqual(todo2.id, 2)
        self.assertEqual(todo3.id, 3)

    def test_add_todo_empty_title_raises_error(self):
        """Test that adding todo with empty title raises error."""
        with self.assertRaises(InvalidTodoError):
            self.manager.add_todo("")

    def test_list_todos_empty(self):
        """Test listing todos when empty."""
        todos = self.manager.list_todos()
        self.assertEqual(todos, [])

    def test_list_todos_returns_copy(self):
        """Test that list_todos returns a copy."""
        self.manager.add_todo("Test")
        todos = self.manager.list_todos()
        todos.clear()
        self.assertEqual(len(self.manager.todos), 1)

    def test_list_todos_filter_pending(self):
        """Test filtering pending todos."""
        self.manager.add_todo("Pending 1")
        self.manager.add_todo("Pending 2")
        todo3 = self.manager.add_todo("Done")
        todo3.mark_done()
        
        pending = self.manager.list_todos(status="pending")
        self.assertEqual(len(pending), 2)
        self.assertTrue(all(t.status == "pending" for t in pending))

    def test_list_todos_filter_done(self):
        """Test filtering completed todos."""
        self.manager.add_todo("Pending")
        todo2 = self.manager.add_todo("Done 1")
        todo3 = self.manager.add_todo("Done 2")
        todo2.mark_done()
        todo3.mark_done()
        
        done = self.manager.list_todos(status="done")
        self.assertEqual(len(done), 2)
        self.assertTrue(all(t.status == "done" for t in done))

    def test_get_todo(self):
        """Test getting a todo by ID."""
        self.manager.add_todo("First")
        todo2 = self.manager.add_todo("Second")
        
        found = self.manager.get_todo(2)
        self.assertEqual(found.id, todo2.id)
        self.assertEqual(found.title, "Second")

    def test_get_todo_not_found(self):
        """Test getting a non-existent todo raises error."""
        self.manager.add_todo("Test")
        
        with self.assertRaises(TodoNotFoundError) as context:
            self.manager.get_todo(999)
        self.assertIn("999", str(context.exception))

    def test_mark_done(self):
        """Test marking a todo as done via manager."""
        todo = self.manager.add_todo("Task")
        self.assertEqual(todo.status, "pending")
        
        result = self.manager.mark_done(1)
        self.assertEqual(result.status, "done")
        self.assertTrue(todo.is_done())

    def test_mark_done_not_found(self):
        """Test marking non-existent todo raises error."""
        with self.assertRaises(TodoNotFoundError):
            self.manager.mark_done(999)

    def test_delete_todo(self):
        """Test deleting a todo."""
        self.manager.add_todo("To delete")
        self.manager.add_todo("To keep")
        
        deleted = self.manager.delete_todo(1)
        self.assertEqual(deleted.title, "To delete")
        self.assertEqual(len(self.manager.todos), 1)
        self.assertEqual(self.manager.todos[0].title, "To keep")

    def test_delete_todo_not_found(self):
        """Test deleting non-existent todo raises error."""
        with self.assertRaises(TodoNotFoundError):
            self.manager.delete_todo(999)

    def test_clear_completed(self):
        """Test clearing completed todos."""
        self.manager.add_todo("Pending 1")
        todo2 = self.manager.add_todo("Done 1")
        self.manager.add_todo("Pending 2")
        todo4 = self.manager.add_todo("Done 2")
        todo2.mark_done()
        todo4.mark_done()
        
        count = self.manager.clear_completed()
        
        self.assertEqual(count, 2)
        self.assertEqual(len(self.manager.todos), 2)
        self.assertTrue(all(not t.is_done() for t in self.manager.todos))

    def test_clear_completed_none_completed(self):
        """Test clearing when no todos are completed."""
        self.manager.add_todo("Pending")
        count = self.manager.clear_completed()
        
        self.assertEqual(count, 0)
        self.assertEqual(len(self.manager.todos), 1)


class TestFilePersistence(unittest.TestCase):
    """Tests for file persistence functionality."""

    def setUp(self):
        """Set up test fixtures with temporary file."""
        self.temp_file = tempfile.NamedTemporaryFile(
            mode='w', suffix='.json', delete=False
        )
        self.temp_file.close()
        self.manager = TodoManager(filepath=self.temp_file.name)

    def tearDown(self):
        """Clean up temporary file."""
        if os.path.exists(self.temp_file.name):
            os.unlink(self.temp_file.name)

    def test_save_to_file(self):
        """Test saving todos to file."""
        self.manager.add_todo("Task 1", description="Desc 1")
        self.manager.add_todo("Task 2")
        
        self.manager.save_to_file()
        
        self.assertTrue(os.path.exists(self.temp_file.name))
        with open(self.temp_file.name, 'r') as f:
            data = json.load(f)
        
        self.assertEqual(len(data["todos"]), 2)
        self.assertEqual(data["todos"][0]["title"], "Task 1")

    def test_load_from_file(self):
        """Test loading todos from file."""
        # Prepare test data
        data = {
            "next_id": 5,
            "todos": [
                {"id": 1, "title": "Loaded 1", "description": "", "status": "pending", "created_at": "2024-01-01T00:00:00"},
                {"id": 3, "title": "Loaded 2", "description": "Desc", "status": "done", "created_at": "2024-01-02T00:00:00"},
            ]
        }
        with open(self.temp_file.name, 'w') as f:
            json.dump(data, f)
        
        self.manager.load_from_file()
        
        self.assertEqual(len(self.manager.todos), 2)
        self.assertEqual(self.manager.todos[0].title, "Loaded 1")
        self.assertEqual(self.manager.todos[1].status, "done")
        self.assertEqual(self.manager._next_id, 5)

    def test_load_from_nonexistent_file(self):
        """Test loading from non-existent file raises error."""
        manager = TodoManager(filepath="/nonexistent/path/todos.json")
        
        with self.assertRaises(FileNotFoundError):
            manager.load_from_file()

    def test_load_or_create_existing(self):
        """Test load_or_create with existing file."""
        data = {"next_id": 2, "todos": [{"id": 1, "title": "Existing", "description": "", "status": "pending", "created_at": "2024-01-01T00:00:00"}]}
        with open(self.temp_file.name, 'w') as f:
            json.dump(data, f)
        
        result = self.manager.load_or_create()
        
        self.assertTrue(result)
        self.assertEqual(len(self.manager.todos), 1)

    def test_load_or_create_new(self):
        """Test load_or_create with non-existent file."""
        os.unlink(self.temp_file.name)
        
        result = self.manager.load_or_create()
        
        self.assertFalse(result)
        self.assertEqual(len(self.manager.todos), 0)

    def test_save_and_load_roundtrip(self):
        """Test that save and load preserve data correctly."""
        # Add some todos
        self.manager.add_todo("Task 1", "Description 1")
        todo2 = self.manager.add_todo("Task 2")
        todo2.mark_done()
        self.manager.add_todo("Task 3")
        
        # Save
        self.manager.save_to_file()
        
        # Load into new manager
        new_manager = TodoManager(filepath=self.temp_file.name)
        new_manager.load_from_file()
        
        # Verify
        self.assertEqual(len(new_manager.todos), 3)
        self.assertEqual(new_manager.todos[0].title, "Task 1")
        self.assertEqual(new_manager.todos[0].description, "Description 1")
        self.assertEqual(new_manager.todos[1].status, "done")
        
        # Verify next_id is preserved
        new_todo = new_manager.add_todo("Task 4")
        self.assertEqual(new_todo.id, 4)

    def test_save_to_custom_path(self):
        """Test saving to a custom path."""
        custom_file = tempfile.NamedTemporaryFile(
            mode='w', suffix='.json', delete=False
        )
        custom_file.close()
        
        try:
            self.manager.add_todo("Custom")
            self.manager.save_to_file(custom_file.name)
            
            self.assertTrue(os.path.exists(custom_file.name))
            with open(custom_file.name, 'r') as f:
                data = json.load(f)
            self.assertEqual(data["todos"][0]["title"], "Custom")
        finally:
            os.unlink(custom_file.name)


class TestIdGeneration(unittest.TestCase):
    """Tests for ID generation after loading."""

    def test_id_continues_after_load(self):
        """Test that IDs continue from max after loading."""
        temp_file = tempfile.NamedTemporaryFile(
            mode='w', suffix='.json', delete=False
        )
        temp_file.close()
        
        try:
            # Create manager and add todos
            manager1 = TodoManager(filepath=temp_file.name)
            manager1.add_todo("One")  # ID 1
            manager1.add_todo("Two")  # ID 2
            manager1.delete_todo(2)   # Delete ID 2
            manager1.save_to_file()
            
            # Load into new manager
            manager2 = TodoManager(filepath=temp_file.name)
            manager2.load_from_file()
            
            # Add new todo - should get ID 3, not 2
            new_todo = manager2.add_todo("Three")
            self.assertEqual(new_todo.id, 3)
        finally:
            os.unlink(temp_file.name)


if __name__ == "__main__":
    unittest.main()
