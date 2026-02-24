# Presentation Layer Refactoring Plan - Clean Architecture Alignment

## Executive Summary

The current presentation layer violates clean architecture principles by defining ports and services internal to the presentation layer (ScreenMessengerService, ErrorDisplayService). According to the refactor_plan.md, the correct approach is:

1. **Remove presentation-layer ports/services** - These belong in the application layer or shouldn't exist
2. **Create controllers** - Handle UI workflows and orchestration
3. **Create application-layer NavigatorPort** - Navigation is a use case, not a UI concern
4. **Introduce ViewModels** - Application formats data, screens just render
5. **Thin out screens** - Only handle widgets and input, delegate all logic

## Current Architecture (Anti-Pattern)

```
Screen (dumb view)
    ↓
ScreenMessengerService (presentation port) ❌ WRONG LAYER
ErrorDisplayService (presentation port) ❌ WRONG LAYER
ConfirmationHandler (presentation handler) ❌ MIXED CONCERNS
    ↓
Application Layer
```

**Problems**:
- Creates internal layer boundary where none should exist
- Screens still have too much logic
- Navigation is UI concern instead of use case
- ConfirmationHandler is a god object
- Testing presentation without touching application is unclear

## Correct Architecture (Clean)

```
Screen (render only)
    ↓
Controller (UI workflow orchestration)
    ↓
Application Layer (inbound ports/use cases)
    ├─ CreateTaskUseCase
    ├─ CompleteTaskUseCase
    ├─ PauseTaskUseCase
    └─ NavigatorPort (navigation is a use case!)
```

**Benefits**:
- Single responsibility per layer
- Screens are truly dumb (render only)
- Controllers own UI workflows (presentation-specific, not layer boundary)
- Application owns business logic
- Navigation is testable without UI
- Clear dependency direction

## Key Architectural Decisions

### 1. NavigatorPort Belongs in Application Layer

**Current (Wrong)**:
```python
# presentation/services/screen_messenger_service.py
class ScreenMessengerService:
    def navigate_to(self, screen_name, **kwargs):
        self.post_message(NavigateTo(screen_name, **kwargs))
```

**Correct**:
```python
# application/ports/navigator_port.py
class NavigatorPort(Protocol):
    """Application-owned port for navigation"""
    async def go_to_home(self) -> None: ...
    async def go_to_task_detail(self, task_id: str) -> None: ...
    async def go_to_create_task(self) -> None: ...
```

**Implementation in Presentation**:
```python
# presentation/navigation/navigator.py
class PresentationNavigator(NavigatorPort):
    def __init__(self, screen_messenger: ScreenMessenger):
        self.screen_messenger = screen_messenger
    
    async def go_to_task_detail(self, task_id: str) -> None:
        self.screen_messenger.navigate_to("task_detail", task_id=task_id)
```

**Why**:
- Navigation affects application state/workflow (which screen/task to view)
- Controllers need to navigate after use cases complete
- Should be testable without UI
- ScreenMessenger is just the implementation detail

### 2. ErrorDisplayService is Wrong Pattern

**Current (Wrong)**:
```python
# Screens request a service to show errors
error_display_service.show_error("Invalid input")
```

**Correct**:
```python
# ViewModels contain error info, screens just render it
class FormViewModel:
    errors: dict[str, str] = {}  # field_name -> error_message

# Application returns ViewModel with errors
response = await use_case.execute(request)
if response.errors:
    # Render error_display widget with response.errors
```

**Why**:
- Errors are UI state, not a service concern
- Should be in ViewModel (what to display)
- Screens render ViewModels, not call error services
- Testable without UI

### 3. ConfirmationHandler is God Object

**Current (Wrong)**:
```python
class ConfirmationHandler:
    async def confirm_pause_resume(self, ...): ...
    async def confirm_quit(self, ...): ...
    # Orchestrates: UI workflow + business logic + navigation
```

**Correct**:
```python
# In application layer
class PauseResumeUseCase(Protocol):
    async def execute(self, request: PauseResumeRequest) -> None: ...

# In presentation layer
class PauseResumeController:
    def __init__(self, navigator: NavigatorPort, pause_use_case: PauseResumeUseCase):
        self.navigator = navigator
        self.pause_use_case = pause_use_case
    
    async def request_pause_resume(self, task_id: str, is_running: bool):
        # Confirm if needed, call use case, navigate
        confirmed = await self.show_confirmation_dialog(...)
        if confirmed:
            await self.pause_use_case.execute(...)
            await self.navigator.go_to_task_detail(task_id)
```

**Why**:
- Separates presentation workflow from business logic
- Controllers are presentation-specific (not layer boundary)
- Cleaner, more testable
- Reusable confirmation logic

## Refactoring Phases

### Phase 1: Foundation (Week 1)
**Create the infrastructure for clean architecture**

1. Create `application/ports/navigator_port.py`
   ```python
   class NavigatorPort(Protocol):
       async def go_to_home(self) -> None: ...
       async def go_to_task_detail(self, task_id: str) -> None: ...
       async def go_to_create_task(self) -> None: ...
       async def go_to_complete_task(self, task_id: str) -> None: ...
   ```

2. Create `presentation/controllers/` directory structure
   ```
   presentation/controllers/
   ├── __init__.py
   ├── controller_base.py  (if needed)
   ├── create_task_controller.py
   ├── complete_task_controller.py
   ├── task_detail_controller.py
   └── active_task_controller.py
   ```

3. Create `presentation/navigation/navigator.py` (implementation)
   ```python
   class PresentationNavigator(NavigatorPort):
       # Implements NavigatorPort using ScreenMessenger
   ```

4. Create ViewModel classes
   ```python
   # presentation/view_models/
   class TaskDetailViewModel:
       task_id: str
       status: str
       elapsed: str
       notes: str
   ```

### Phase 2: Refactor Screens to Controllers (Week 2-3)

**CreateTaskScreen**:
```python
# Before: Screen does everything
class CreateTaskScreen(Screen, ScreenMessenger):
    async def on_submit(self):
        await self.create_service.execute(...)
        self.navigate_to("task_list")

# After: Screen delegates to controller
class CreateTaskScreen(Screen):
    def __init__(self, controller: CreateTaskController):
        self.controller = controller
    
    async def on_submit(self):
        await self.controller.create_task(
            task_id=self.task_id_input.value,
            stage_uuid=self.stage_input.value
        )

class CreateTaskController:
    async def create_task(self, task_id, stage_uuid):
        await self.create_use_case.execute(...)
        await self.navigator.go_to_active_task()
```

**Repeat for other screens**:
- CompleteTaskScreen → CompleteTaskController
- TaskDetailScreen → TaskDetailController
- ActiveTaskScreen → ActiveTaskController

### Phase 3: Remove Presentation Anti-patterns (Week 3)

1. Remove ScreenMessengerService
   - Move logic to PresentationNavigator (in presentation/navigation/)
   
2. Remove ErrorDisplayService
   - Move errors into ViewModels
   - Screens render error fields from ViewModel

3. Remove ConfirmationHandler
   - Split into controllers (PauseResumeController, QuitController)
   - Controllers handle confirmation + navigation workflow

4. Update ScreenMessenger mixin
   - Keep it as pure message posting (no logic)
   - PresentationNavigator uses it internally

### Phase 4: Update Tests & Architecture (Week 4)

1. Update architecture tests
   ```python
   # Should NOT allow:
   class TestNoScreenMessengerService:
       def test_no_presentation_services(self):
           # Ensure ScreenMessengerService is removed
   
   # Should allow:
   class TestNavigatorInApplication:
       def test_navigator_is_application_port(self):
           # NavigatorPort is in application/ports/
   ```

2. Create controller tests
   ```python
   # tests/presentation/controllers/
   class TestCreateTaskController:
       async def test_create_calls_use_case_then_navigates(self):
           await controller.create_task(...)
           # Verify use case called
           # Verify navigation called
   ```

3. Update screen tests
   ```python
   # Screen tests only verify rendering
   class TestCreateTaskScreen:
       def test_renders_input_fields(self):
           # Only test UI rendering
       
       def test_submit_delegates_to_controller(self):
           # Only test delegation (not actual logic)
   ```

## File Structure Changes

### Before (Current)
```
presentation/
├── handlers/
│   ├── confirmation_handler.py        ❌ Remove
│   ├── form_handler.py
│   └── handler_port.py
├── services/                          ❌ Remove entirely
│   ├── screen_messenger_service.py
│   └── error_display_service.py
├── messages/
├── screens/
└── components/
```

### After (Clean Architecture)
```
application/
├── ports/
│   ├── inbound/
│   │   ├── create_task_use_case.py
│   │   ├── complete_task_use_case.py
│   │   ├── pause_resume_use_case.py
│   │   └── navigator_port.py          ✅ NEW - navigation is a use case
│   └── outbound/
│       └── task_repository.py

presentation/
├── screens/                           (only rendering)
│   ├── create_task_screen.py
│   └── ...
├── controllers/                       ✅ NEW (UI workflow logic)
│   ├── create_task_controller.py
│   ├── complete_task_controller.py
│   └── ...
├── navigation/                        ✅ NEW (NavigatorPort implementation)
│   └── navigator.py
├── view_models/                       ✅ NEW (what to display)
│   ├── task_detail_view_model.py
│   └── ...
├── messages/
├── handlers/
│   ├── form_handler.py                (keep, refactor to not use services)
│   └── handler_port.py
└── components/
```

## Architectural Rules (Updated)

### Current Rules (❌ Some violate clean architecture)
1. ✅ Unidirectional dependency direction
2. ✅ No multiple inheritance
3. ✅ Explicit dependency injection
4. ✅ Protocol-based design
5. ✅ Generic types
6. ✅ Immutable models
7. ✅ Message package organization
8. ❌ No presentation-layer ports/services (NEW - currently violated)

### New Rules to Enforce
1. ✅ **No presentation-layer ports**: Only app layer owns ports
2. ✅ **Screens are dumb views**: Only render, handle input, delegate to controller
3. ✅ **Controllers own UI workflows**: Navigate, show confirmation, orchestrate UI
4. ✅ **Navigation is application concern**: NavigatorPort in application layer
5. ✅ **ViewModels hide domain**: Application returns formatted data
6. ✅ **No service injection to screens**: Inject controller instead
7. ✅ **One screen per screen file**: No split responsibilities

## Testing Strategy After Refactor

### Screen Tests (lightweight, no dependencies)
```python
def test_on_submit_delegates_to_controller():
    mock_controller = Mock(spec=CreateTaskController)
    screen = CreateTaskScreen(controller=mock_controller)
    
    screen.task_id_input.value = "task-123"
    screen.on_submit()  # Simulate button press
    
    mock_controller.create_task.assert_called_once_with("task-123", ...)
```

### Controller Tests (business logic, no UI)
```python
@pytest.mark.asyncio
async def test_create_task_controller_calls_use_case_and_navigates():
    mock_use_case = AsyncMock(spec=CreateTaskUseCase)
    mock_navigator = AsyncMock(spec=NavigatorPort)
    controller = CreateTaskController(
        create_use_case=mock_use_case,
        navigator=mock_navigator
    )
    
    await controller.create_task("task-123", "stage-456")
    
    mock_use_case.execute.assert_called_once()
    mock_navigator.go_to_active_task.assert_called_once()
```

### Architecture Tests (enforce rules)
```python
def test_no_presentation_services():
    # NavigatorPort should NOT be in presentation
    assert "presentation.services" not in sys.modules
    assert "presentation.services" not in dir(presentation)

def test_navigator_in_application():
    # NavigatorPort should be in application.ports
    from application.ports import NavigatorPort
    assert NavigatorPort is not None
```

## Benefits of Refactor

| Aspect | Before | After |
|--------|--------|-------|
| Presentation layer deps | Services + Ports (wrong) | Controllers only |
| Screen responsibility | Rendering + logic + navigation | Rendering only |
| Navigation testability | Requires UI context | Testable in application tests |
| Screen complexity | High (god objects) | Low (dumb views) |
| Code duplication | High (e.g., confirmation logic) | Low (controllers reuse) |
| Layer boundaries | Blurred (presentation internal) | Clear (application → presentation) |
| Application knowledge | Screens know use cases | Controllers know use cases |

## Implementation Checkpoints

- [ ] Phase 1: Create NavigatorPort in application
- [ ] Phase 1: Create controller infrastructure
- [ ] Phase 1: Create ViewModels
- [ ] Phase 2: Refactor CreateTaskScreen → CreateTaskController
- [ ] Phase 2: Refactor CompleteTaskScreen → CompleteTaskController
- [ ] Phase 2: Refactor TaskDetailScreen → TaskDetailController
- [ ] Phase 2: Refactor ActiveTaskScreen → ActiveTaskController
- [ ] Phase 3: Remove ScreenMessengerService
- [ ] Phase 3: Remove ErrorDisplayService
- [ ] Phase 3: Remove ConfirmationHandler
- [ ] Phase 4: Update architecture tests
- [ ] Phase 4: Create controller tests
- [ ] Phase 4: Update screen tests

## Next Step

Choose refactoring approach:
1. **Big-bang**: Remove all presentation services at once, refactor all screens
2. **Incremental**: One screen at a time, keep old services until all screens migrated
3. **Parallel**: Both old and new coexist, screens gradually migrate

**Recommendation**: Incremental (one screen at a time) with comprehensive tests.
