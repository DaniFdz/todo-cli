"""Core TODO functionality with TodoItem and TodoManager classes."""

import json
import os
from datetime import datetime
from dataclasses import dataclass, field, asdict
from typing import List, Optional


class TodoError(Exception):
    """Base exception for TODO operations."""
    pass


class TodoNotFoundError(TodoError):
    """Raised when a todo item is not found."""
    pass


class InvalidTodoError(TodoError):
    """Raised when todo data is invalid."""
    pass


@dataclass
class TodoItem:
    """Represents a single TODO item."""
    id: int
    title: str
    description: str = ""
    status: str = "pending"
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())

    def __post_init__(self):
        """Validate todo item after initialization."""
        if not self.title or not self.title.strip():
            raise InvalidTodoError("Todo title cannot be empty")
        self.title = self.title.strip()
        self.description = self.description.strip() if self.description else ""
        if self.status not in ("pending", "done"):
            raise InvalidTodoError(f"Invalid status: {self.status}. Must be 'pending' or 'done'")

    def mark_done(self) -> None:
        """Mark this todo as completed."""
        self.status = "done"

    def is_done(self) -> bool:
        """Check if this todo is completed."""
        return self.status == "done"

    def to_dict(self) -> dict:
        """Convert todo item to dictionary."""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "TodoItem":
        """Create a TodoItem from a dictionary."""
        return cls(
            id=data["id"],
            title=data["title"],
            description=data.get("description", ""),
            status=data.get("status", "pending"),
            created_at=data.get("created_at", datetime.now().isoformat())
        )


class TodoManager:
    """Manages a collection of TODO items with persistence."""

    DEFAULT_FILE = "todos.json"

    def __init__(self, filepath: Optional[str] = None):
        """Initialize the TodoManager.
        
        Args:
            filepath: Path to the JSON file for persistence. Defaults to todos.json.
        """
        self.filepath = filepath or self.DEFAULT_FILE
        self.todos: List[TodoItem] = []
        self._next_id = 1

    def _get_next_id(self) -> int:
        """Generate the next unique ID."""
        if self.todos:
            max_id = max(todo.id for todo in self.todos)
            self._next_id = max(self._next_id, max_id + 1)
        current_id = self._next_id
        self._next_id += 1
        return current_id

    def add_todo(self, title: str, description: str = "") -> TodoItem:
        """Add a new todo item.
        
        Args:
            title: The title of the todo (required, non-empty).
            description: Optional description.
            
        Returns:
            The created TodoItem.
            
        Raises:
            InvalidTodoError: If the title is empty.
        """
        todo = TodoItem(
            id=self._get_next_id(),
            title=title,
            description=description
        )
        self.todos.append(todo)
        return todo

    def list_todos(self, status: Optional[str] = None) -> List[TodoItem]:
        """List all todos, optionally filtered by status.
        
        Args:
            status: Filter by 'pending' or 'done'. None returns all.
            
        Returns:
            List of TodoItem objects.
        """
        if status is None:
            return self.todos.copy()
        return [todo for todo in self.todos if todo.status == status]

    def get_todo(self, todo_id: int) -> TodoItem:
        """Get a todo by ID.
        
        Args:
            todo_id: The ID of the todo to retrieve.
            
        Returns:
            The TodoItem with the given ID.
            
        Raises:
            TodoNotFoundError: If no todo with the given ID exists.
        """
        for todo in self.todos:
            if todo.id == todo_id:
                return todo
        raise TodoNotFoundError(f"Todo with ID {todo_id} not found")

    def mark_done(self, todo_id: int) -> TodoItem:
        """Mark a todo as completed.
        
        Args:
            todo_id: The ID of the todo to mark as done.
            
        Returns:
            The updated TodoItem.
            
        Raises:
            TodoNotFoundError: If no todo with the given ID exists.
        """
        todo = self.get_todo(todo_id)
        todo.mark_done()
        return todo

    def delete_todo(self, todo_id: int) -> TodoItem:
        """Delete a todo by ID.
        
        Args:
            todo_id: The ID of the todo to delete.
            
        Returns:
            The deleted TodoItem.
            
        Raises:
            TodoNotFoundError: If no todo with the given ID exists.
        """
        todo = self.get_todo(todo_id)
        self.todos.remove(todo)
        return todo

    def clear_completed(self) -> int:
        """Remove all completed todos.
        
        Returns:
            Number of todos removed.
        """
        original_count = len(self.todos)
        self.todos = [todo for todo in self.todos if not todo.is_done()]
        return original_count - len(self.todos)

    def save_to_file(self, filepath: Optional[str] = None) -> None:
        """Save todos to a JSON file.
        
        Args:
            filepath: Path to save to. Uses instance filepath if not provided.
        """
        filepath = filepath or self.filepath
        data = {
            "next_id": self._next_id,
            "todos": [todo.to_dict() for todo in self.todos]
        }
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    def load_from_file(self, filepath: Optional[str] = None) -> None:
        """Load todos from a JSON file.
        
        Args:
            filepath: Path to load from. Uses instance filepath if not provided.
            
        Raises:
            FileNotFoundError: If the file doesn't exist.
            json.JSONDecodeError: If the file contains invalid JSON.
        """
        filepath = filepath or self.filepath
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"Todo file not found: {filepath}")
        
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
        
        self.todos = [TodoItem.from_dict(item) for item in data.get("todos", [])]
        self._next_id = data.get("next_id", 1)

    def load_or_create(self, filepath: Optional[str] = None) -> bool:
        """Load todos from file, or start fresh if file doesn't exist.
        
        Args:
            filepath: Path to load from. Uses instance filepath if not provided.
            
        Returns:
            True if loaded from existing file, False if starting fresh.
        """
        filepath = filepath or self.filepath
        try:
            self.load_from_file(filepath)
            return True
        except FileNotFoundError:
            self.todos = []
            self._next_id = 1
            return False
