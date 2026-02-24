# Presentation Layer Refactor Plan (Textual App)

## Goal

Refactor the Presentation layer so that:

- Screens only handle UI rendering and user input
- Application layer owns business orchestration
- Navigation and workflow are extracted into Controllers
- Complexity is reduced and responsibilities are clear
- Architecture follows Clean / Hexagonal principles

---

## Current Problems

Your current Screens and Handlers mix:

- UI rendering
- Navigation and routing
- Business workflow orchestration
- Multiple use case calls
- Confirmation logic
- Domain formatting

This causes:

- God Screens
- Tight coupling between UI and business
- Hard testing
- Rigid navigation flows
- Growing complexity

---

## Target Architecture

```
Presentation (Textual)
   |
   v
Controllers (Presentation)
   |
   v
Application (Use Cases / Inbound Ports)
   |
   v
Domain
```

### Responsibility Split

#### Presentation (Screens)

Owns:
- Widgets and layout
- Keyboard bindings
- Input gathering
- Displaying ViewModels
- UI state only

Must NOT:
- Orchestrate multiple use cases
- Perform business logic
- Decide workflows
- Handle domain rules

#### Controllers (Presentation)

Owns:
- UI workflows
- Navigation decisions
- Confirmation flows
- Calling application use cases
- Mapping UI input to commands

#### Application Layer

Owns:
- Inbound ports (use cases)
- Business orchestration
- Domain coordination
- Validation
- Transactions

#### Domain

Owns:
- Business rules
- Entities
- Value Objects

---

## Refactor Strategy (Incremental)

### Step 1 — Introduce Controllers

Create:

```
presentation/controllers/
    create_task_controller.py
    complete_task_controller.py
    task_detail_controller.py
    active_task_controller.py
```

Controllers call use cases and handle navigation.

Screens delegate to controllers.

---

### Step 2 — Extract Navigation into Navigator

Create a Navigator port:

```python
class NavigatorPort(Protocol):
    def go_home(self): ...
    def go_to_task_detail(self, task_id: str): ...
    def go_to_complete_task(self, task_id: str): ...
```

Implement in presentation using ScreenMessenger.

Screens never call navigate_to directly anymore.

---

### Step 3 — Remove Workflow Logic from Screens

Bad (current):

```python
if notes:
    await update_task_notes()
await complete_task()
self.navigate_to("task_detail")
```

Good (after):

```python
await controller.complete_task(task_id, notes)
```

---

### Step 4 — Introduce ViewModels

Instead of screens formatting domain entities:

```python
task.timer.format_elapsed()
task.is_completed()
```

Use:

```python
TaskDetailViewModel(
    task_id: str,
    status: str,
    elapsed: str,
    notes: str
)
```

Application returns ViewModels.
Screens render strings only.

---

### Step 5 — Kill ConfirmationHandler God Object

Split into:

- ConfirmQuitController
- ConfirmPauseController

Or move logic into application use cases.

Screens should only call:

```python
await controller.request_pause_resume()
```

---

## Rules (Architectural Constraints)

1. Screens never orchestrate more than one use case
2. Screens never contain business if/else
3. Screens never talk to repositories
4. Screens never format domain entities
5. Controllers own flow
6. Application owns business logic
7. Presentation owns rendering

---

## Folder Structure Proposal

```
domain/
application/
  ports/
    inbound/
    outbound/
  services/
presentation/
  screens/
  controllers/
  presenters/
  navigation/
infrastructure/
```

---

## Refactor Order

Refactor one screen at a time:

1. CreateTaskScreen
2. CompleteTaskScreen
3. TaskDetailScreen
4. ActiveTaskScreen
5. Remove ConfirmationHandler
6. Add Navigator
7. Add ViewModels

Avoid big-bang rewrites.

---

## Outcome

After refactor:

- Screens become thin and boring
- Business logic is testable without UI
- Navigation is centralized
- Code is maintainable
- Architecture aligns with Clean + Hexagonal
- Feature growth becomes safe

---

## Guiding Principle

If a class:

- Knows business rules → Application layer
- Knows UI widgets → Presentation layer
- Knows workflow → Controller
- Knows navigation → Navigator

Never mix them.

