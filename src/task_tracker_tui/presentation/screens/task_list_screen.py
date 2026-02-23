from textual.screen import Screen
from textual.binding import Binding
from textual.widgets import Header, Footer, Static, DataTable
from textual.containers import Container

from ..components.common_confirm import CommonConfirm
from ..router import ScreenName

class TaskListScreen(Screen):
    """Screen showing all tasks."""

    BINDINGS = [
        Binding("j", "cursor_down", "Down", show=False),
        Binding("k", "cursor_up", "Up", show=False),
        Binding("b", "back", "Back [b]"),
        Binding("escape", "back", "Back [esc]", show=True),
        Binding("enter", "select", "View Details [enter]"),
        Binding("q", "quit", "Quit [q]"),
    ]

    def compose(self):
        yield Header()
        yield Container(
            Static("[bold]\U0001f4cb Task List[/bold]\n"),
            DataTable(id="tasks_table"),
            id="list-container"
        )
        yield Footer()

    async def on_mount(self):
        table = self.query_one("#tasks_table", DataTable)
        table.cursor_type = "row"
        table.zebra_stripes = True
        table.add_columns("#", "Task ID", "Status", "Time (min)", "Created")
        response = await self.app.get_all_tasks_service.execute()
        tasks = response.tasks
        if not tasks:
            table.add_row("", "No tasks found", "", "", "")
        else:
            for i, task in enumerate(tasks):
                status = "\u2713 Done" if task.is_completed() else (
                    "\u23f8 Paused" if not task.timer.is_running else "\u25b6 Active"
                )
                table.add_row(
                    str(i + 1),
                    task.task_id[:40],
                    status,
                    task.timer.format_elapsed(),
                    task.created_at.strftime("%Y-%m-%d %H:%M"),
                )
        self.tasks = tasks
        table.focus()
        self.set_focus(table)

    def action_cursor_down(self):
        table = self.query_one("#tasks_table", DataTable)
        table.action_cursor_down()

    def action_cursor_up(self):
        table = self.query_one("#tasks_table", DataTable)
        table.action_cursor_up()

    def on_key(self, event):
        if event.key == "enter":
            event.stop()
            self.action_select()

    def action_select(self):
        if not hasattr(self, 'tasks') or not self.tasks:
            return
        table = self.query_one("#tasks_table", DataTable)
        if table.cursor_row >= 0 and table.cursor_row < len(self.tasks):
            task = self.tasks[table.cursor_row]
            # Use router to navigate instead of directly importing/creating screen
            if self.app.router:
                self.app.router.push_screen(ScreenName.TASK_DETAIL, task_id=task.task_id)
            else:
                # Fallback for when router is not initialized (shouldn't happen in normal flow)
                from .task_detail_screen import TaskDetailScreen
                self.app.push_screen(TaskDetailScreen(task.task_id))

    def action_back(self):
        self.app.pop_screen()

    def on_key(self, event):
        if event.key == "b":
            event.stop()
            self.action_back()
        elif event.key == "enter":
            event.stop()
            self.action_select()

    def action_quit(self):
        def on_confirm():
            self.app.pop_screen()
        
        self.app.push_screen(
            CommonConfirm("Are you sure you want to quit?", on_confirm=on_confirm)
        )

