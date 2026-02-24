# Transcript Review Task Tracker

A professional TUI (Terminal User Interface) application for tracking time spent on transcript review tasks. Built with clean architecture principles following SOLID design patterns and the Textual framework.

## Features

- ⏱️  **Precise Time Tracking**: Track time in `1234.5678` minute format with live updates
- 🎯 **Task Management**: Create, pause, resume, and complete tasks
- 📋 **Task History**: Browse and review all past tasks
- 💾 **Persistent Storage**: JSON file-based storage with timer state
- 🎨 **Beautiful TUI**: Modern terminal interface built with Textual
- 🎮 **Vim-style Navigation**: Full hjkl support
- 🧪 **Fully Tested**: Comprehensive unit test coverage
- 🔄 **Live Timer Updates**: Real-time timer display (4 updates per second)
- 💪 **Robust Timer**: Persists running state across app restarts

## Timer Implementation

The timer uses a sophisticated approach to track time accurately:

1. **Active Tracking**: When running, stores `started_at` timestamp
2. **Accumulated Time**: When paused, adds elapsed time to `elapsed_minutes`
3. **Persistence**: Saves both `elapsed_minutes` and `started_at` to JSON
4. **Restoration**: On reload, restores timer state and continues counting
5. **Live Updates**: UI refreshes 4 times per second for smooth display

This means:
- Timer continues running even if you close the app
- When you reopen, it picks up where it left off
- Paused tasks stay paused with exact accumulated time
- Completed tasks show final elapsed time

## Architecture

This application follows **SOLID principles** with clear separation of concerns:

### Domain Layer (`models.py`)
- **Task**: Domain entity representing a transcript review task
- **TaskTimer**: Value object handling timer logic
- Encapsulates business rules and state

## Usage with justfile

This project uses a `justfile` for common development commands:

- `just run` — Run the TUI application
- `just test` — Run all tests with coverage for all files
- `just unit-test` — Run only unit tests (models) with coverage
- `just integration-test` — Run integration tests (service/repository) with coverage
- `just e2e-test` — Run end-to-end (UI) tests with coverage

Example:
```sh
just test
```

See the `justfile` for more commands and details.

### Repository Layer (`repository.py`)
- **TaskRepository**: Abstract interface (Dependency Inversion)
- **JsonTaskRepository**: Concrete JSON file implementation
- Handles persistence without coupling to business logic

### Service Layer (`service.py`)
- **TaskService**: Orchestrates business operations
- Single Responsibility: Task management coordination
- Depends on abstractions, not concretions

### Presentation Layer (`ui_textual.py`)
- Built with **Textual** framework for robust TUI
- Screen-based navigation with proper event handling
- Live timer updates without blocking
- Graceful handling of invalid key presses

### Entry Point (`main.py`)
- Dependency injection setup
- Clean separation of initialization from logic

## Installation

```bash
# Install dependencies
pip install -r requirements.txt --break-system-packages
```

## Usage

```bash
# Run the application
python3 main.py

# Run tests
python3 -m pytest test_tracker.py -v
# Or with unittest
python3 test_tracker.py
```

## Navigation

The application uses **vim-style navigation**:

- `j` / `k` - Move down / up in lists
- `t` - Create new task or resume the active one
- `l` - List all tasks
- `p` - Pause / Resume timer (active task screen only)
- `c` - Complete task (active task screen only)
- `b` - Go back (all screens except home)
- `q` - Quit application (home screen only)

## Workflow

### Starting or Resuming a Task

1. From home screen, press `t`
2. If no active task exists, enter **Task ID** and **Stage UUID** — timer starts automatically
3. If an active task already exists, you are taken directly to it

### Managing Active Task

- Press `p` to pause/resume the timer (no confirmation)
- Press `c` to complete the task and optionally add notes
- Press `b` to go back (task is automatically paused when leaving)
- On return, the task resumes automatically

### Browsing Tasks

1. From home screen, press `l` to list tasks
2. Use `j`/`k` to navigate
3. Press `Enter` to view task details (completed tasks) or resume an active task
4. Press `b` to go back

## Data Storage

Tasks are stored in `tasks.json` with the following structure:

```json
[
  {
    "task_id": "bb70ba41-250a-4bd5-9fbb-d7fb56346f64",
    "stage_uuid": "531d37f4-26f4-4dfc-97e2-bae6f52d920e",
    "created_at": "2026-02-04T10:30:00",
    "completed_at": "2026-02-04T11:45:30",
    "elapsed_minutes": 75.5234,
    "is_running": false,
    "notes": ""
  }
]
```

## Testing

The application includes comprehensive unit tests covering:

- **TaskTimer**: Timer logic and state management
- **Task**: Entity behavior and serialization
- **JsonTaskRepository**: Persistence operations
- **TaskService**: Business logic orchestration

```bash
# Run all tests
python3 test_tracker.py

# Run with verbose output
python3 test_tracker.py -v
```

## Design Principles Applied

### Single Responsibility Principle (SRP)
- Each class has one reason to change
- `TaskTimer` handles only timer logic
- `TaskRepository` handles only persistence
- `TaskService` handles only business operations

### Open/Closed Principle (OCP)
- Abstract `TaskRepository` interface
- Easy to add new storage implementations (SQL, MongoDB, etc.)
- No modification needed to existing code

### Liskov Substitution Principle (LSP)
- Any `TaskRepository` implementation can replace another
- Polymorphic behavior guaranteed

### Interface Segregation Principle (ISP)
- Repository interface has focused, cohesive methods
- No bloated interfaces

### Dependency Inversion Principle (DIP)
- High-level modules depend on abstractions
- `TaskService` depends on `TaskRepository` interface
- Concrete implementations injected at runtime

## Project Structure

```
task-tracker-tui/
├── src/
│   └── task_tracker_tui/
│       ├── models/           # Domain entities (Task, TaskTimer)
│       ├── repository.py     # Data persistence abstraction
│       ├── service.py        # Business logic orchestration
│       ├── ui/               # Textual TUI screens and components
│       └── __init__.py       # Package entry point
├── tests/                    # Comprehensive test suite
├── pyproject.toml           # Project metadata and dependencies
├── requirements.txt         # Python dependencies
├── tasks.json              # Data storage (auto-created)
├── justfile                # Development commands
└── README.md               # This file
```

## Future Enhancements

- Export tasks to CSV/Excel
- Search and filter capabilities
- Task categories/tags
- Statistics dashboard
- Database backend option
- Multi-user support

## License

MIT

---

Built with ❤️ following clean architecture principles
