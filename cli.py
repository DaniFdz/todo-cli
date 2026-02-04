#!/usr/bin/env python3
"""Command-line interface for the TODO application."""

import argparse
import sys
from typing import Optional

from todo import TodoManager, TodoNotFoundError, InvalidTodoError, TodoItem


# ANSI color codes
class Colors:
    """ANSI color codes for terminal output."""
    RESET = "\033[0m"
    BOLD = "\033[1m"
    DIM = "\033[2m"
    
    RED = "\033[91m"
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    BLUE = "\033[94m"
    MAGENTA = "\033[95m"
    CYAN = "\033[96m"
    WHITE = "\033[97m"
    
    @classmethod
    def disable(cls):
        """Disable colors (for non-TTY output)."""
        cls.RESET = ""
        cls.BOLD = ""
        cls.DIM = ""
        cls.RED = ""
        cls.GREEN = ""
        cls.YELLOW = ""
        cls.BLUE = ""
        cls.MAGENTA = ""
        cls.CYAN = ""
        cls.WHITE = ""


def setup_colors():
    """Enable or disable colors based on terminal capability."""
    if not sys.stdout.isatty():
        Colors.disable()


def print_error(message: str) -> None:
    """Print an error message in red."""
    print(f"{Colors.RED}Error:{Colors.RESET} {message}", file=sys.stderr)


def print_success(message: str) -> None:
    """Print a success message in green."""
    print(f"{Colors.GREEN}✓{Colors.RESET} {message}")


def print_info(message: str) -> None:
    """Print an info message in blue."""
    print(f"{Colors.BLUE}ℹ{Colors.RESET} {message}")


def format_todo(todo: TodoItem, show_description: bool = True) -> str:
    """Format a todo item for display.
    
    Args:
        todo: The TodoItem to format.
        show_description: Whether to include the description.
        
    Returns:
        Formatted string representation.
    """
    if todo.is_done():
        status_icon = f"{Colors.GREEN}✓{Colors.RESET}"
        title_style = f"{Colors.DIM}"
    else:
        status_icon = f"{Colors.YELLOW}○{Colors.RESET}"
        title_style = f"{Colors.BOLD}"
    
    # Format the main line
    line = f"  {status_icon} {Colors.CYAN}[{todo.id}]{Colors.RESET} {title_style}{todo.title}{Colors.RESET}"
    
    # Add description if present and requested
    if show_description and todo.description:
        desc_lines = todo.description.split('\n')
        line += f"\n      {Colors.DIM}{desc_lines[0]}{Colors.RESET}"
        for desc_line in desc_lines[1:]:
            line += f"\n      {Colors.DIM}{desc_line}{Colors.RESET}"
    
    return line


def cmd_add(manager: TodoManager, args: argparse.Namespace) -> int:
    """Handle the 'add' command."""
    title = args.title
    description = args.description or ""
    
    try:
        todo = manager.add_todo(title, description)
        manager.save_to_file()
        print_success(f"Added todo #{todo.id}: {todo.title}")
        return 0
    except InvalidTodoError as e:
        print_error(str(e))
        return 1


def cmd_list(manager: TodoManager, args: argparse.Namespace) -> int:
    """Handle the 'list' command."""
    # Determine filter
    status_filter: Optional[str] = None
    if args.pending:
        status_filter = "pending"
    elif args.done:
        status_filter = "done"
    
    todos = manager.list_todos(status=status_filter)
    
    if not todos:
        if status_filter:
            print_info(f"No {status_filter} todos found.")
        else:
            print_info("No todos found. Add one with: todo add \"Your task\"")
        return 0
    
    # Print header
    filter_text = f" ({status_filter})" if status_filter else ""
    pending_count = len([t for t in manager.todos if not t.is_done()])
    done_count = len([t for t in manager.todos if t.is_done()])
    
    print(f"\n{Colors.BOLD}📋 TODO List{filter_text}{Colors.RESET}")
    print(f"   {Colors.DIM}{pending_count} pending, {done_count} completed{Colors.RESET}\n")
    
    # Group by status if showing all
    if status_filter is None:
        pending = [t for t in todos if not t.is_done()]
        done = [t for t in todos if t.is_done()]
        
        if pending:
            print(f"{Colors.YELLOW}Pending:{Colors.RESET}")
            for todo in pending:
                print(format_todo(todo))
            print()
        
        if done:
            print(f"{Colors.GREEN}Completed:{Colors.RESET}")
            for todo in done:
                print(format_todo(todo))
            print()
    else:
        for todo in todos:
            print(format_todo(todo))
        print()
    
    return 0


def cmd_done(manager: TodoManager, args: argparse.Namespace) -> int:
    """Handle the 'done' command."""
    try:
        todo_id = int(args.id)
    except ValueError:
        print_error(f"Invalid ID: '{args.id}'. ID must be a number.")
        return 1
    
    try:
        todo = manager.mark_done(todo_id)
        manager.save_to_file()
        print_success(f"Marked as done: {todo.title}")
        return 0
    except TodoNotFoundError as e:
        print_error(str(e))
        return 1


def cmd_delete(manager: TodoManager, args: argparse.Namespace) -> int:
    """Handle the 'delete' command."""
    try:
        todo_id = int(args.id)
    except ValueError:
        print_error(f"Invalid ID: '{args.id}'. ID must be a number.")
        return 1
    
    try:
        todo = manager.delete_todo(todo_id)
        manager.save_to_file()
        print_success(f"Deleted: {todo.title}")
        return 0
    except TodoNotFoundError as e:
        print_error(str(e))
        return 1


def cmd_clear(manager: TodoManager, args: argparse.Namespace) -> int:
    """Handle the 'clear' command."""
    count = manager.clear_completed()
    if count == 0:
        print_info("No completed todos to clear.")
    else:
        manager.save_to_file()
        print_success(f"Cleared {count} completed todo{'s' if count != 1 else ''}.")
    return 0


def create_parser() -> argparse.ArgumentParser:
    """Create the argument parser."""
    parser = argparse.ArgumentParser(
        prog="todo",
        description="A simple command-line TODO manager",
        epilog="Examples:\n"
               "  todo add \"Buy groceries\"\n"
               "  todo add \"Call mom\" -d \"Remember to ask about the recipe\"\n"
               "  todo list\n"
               "  todo done 1\n"
               "  todo delete 2\n"
               "  todo clear",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    parser.add_argument(
        "-f", "--file",
        default="todos.json",
        help="Path to the todos JSON file (default: todos.json)"
    )
    
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    
    # Add command
    add_parser = subparsers.add_parser("add", help="Add a new todo")
    add_parser.add_argument("title", help="Title of the todo")
    add_parser.add_argument(
        "-d", "--description",
        help="Optional description for the todo"
    )
    add_parser.set_defaults(func=cmd_add)
    
    # List command
    list_parser = subparsers.add_parser("list", help="List all todos")
    list_group = list_parser.add_mutually_exclusive_group()
    list_group.add_argument(
        "-p", "--pending",
        action="store_true",
        help="Show only pending todos"
    )
    list_group.add_argument(
        "-d", "--done",
        action="store_true",
        help="Show only completed todos"
    )
    list_parser.set_defaults(func=cmd_list)
    
    # Done command
    done_parser = subparsers.add_parser("done", help="Mark a todo as completed")
    done_parser.add_argument("id", help="ID of the todo to mark as done")
    done_parser.set_defaults(func=cmd_done)
    
    # Delete command
    delete_parser = subparsers.add_parser("delete", help="Delete a todo")
    delete_parser.add_argument("id", help="ID of the todo to delete")
    delete_parser.set_defaults(func=cmd_delete)
    
    # Clear command
    clear_parser = subparsers.add_parser("clear", help="Remove all completed todos")
    clear_parser.set_defaults(func=cmd_clear)
    
    return parser


def main(argv: Optional[list] = None) -> int:
    """Main entry point for the CLI.
    
    Args:
        argv: Command line arguments. Uses sys.argv if None.
        
    Returns:
        Exit code (0 for success, non-zero for errors).
    """
    setup_colors()
    
    parser = create_parser()
    args = parser.parse_args(argv)
    
    if not args.command:
        parser.print_help()
        return 0
    
    # Initialize manager and load existing todos
    manager = TodoManager(filepath=args.file)
    manager.load_or_create()
    
    # Execute the command
    return args.func(manager, args)


if __name__ == "__main__":
    sys.exit(main())
