import tkinter as tk
from tkinter import ttk
from tkinter import messagebox
import tkinter.font as tkfont
from datetime import datetime
import service

# --- Direct Integration with Existing CLI Backend ---
try:
    import repository
    import planner
    from date_util import parse_date, parse_time
    BACKEND_AVAILABLE = True
except ImportError as e:
    BACKEND_AVAILABLE = False
    print(f"Warning: Could not load backend modules ({e}). Running in UI-only mode.")

class NotImplException(NotImplementedError):
    pass

def trigger_not_implemented(*args, **kwargs):
    raise NotImplException("CRUD operation is not implemented yet.")


class ScrollableFrame(ttk.Frame):
    """An enhanced frame wrapper supporting high-speed vertical and horizontal mouse wheel scrolling."""
    def __init__(self, container, scroll_speed=3, *args, **kwargs):
        super().__init__(container, *args, **kwargs)
        self.scroll_speed = scroll_speed
        
        self.canvas = tk.Canvas(self, highlightthickness=0)
        self.scrollbar_y = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.scrollbar_x = ttk.Scrollbar(self, orient="horizontal", command=self.canvas.xview)
        
        self.inner_frame = ttk.Frame(self.canvas)
        self.inner_frame_id = self.canvas.create_window((0, 0), window=self.inner_frame, anchor="nw")
        
        self.inner_frame.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.bind("<Configure>", lambda e: self.canvas.itemconfig(self.inner_frame_id, width=max(e.width, self.inner_frame.winfo_reqwidth())))
        
        self.canvas.configure(yscrollcommand=self.scrollbar_y.set, xscrollcommand=self.scrollbar_x.set)
        
        self.scrollbar_y.pack(side="right", fill="y")
        self.scrollbar_x.pack(side="bottom", fill="x")
        self.canvas.pack(side="left", fill="both", expand=True)

        self.canvas.bind("<Enter>", self._bind_mousewheel)
        self.canvas.bind("<Leave>", self._unbind_mousewheel)

    def _bind_mousewheel(self, event):
        self.canvas.bind_all("<MouseWheel>", self._on_vertical_scroll)
        self.canvas.bind_all("<Button-4>", self._on_vertical_scroll)
        self.canvas.bind_all("<Button-5>", self._on_vertical_scroll)
        self.canvas.bind_all("<Shift-MouseWheel>", self._on_horizontal_scroll)
        self.canvas.bind_all("<Shift-Button-4>", self._on_horizontal_scroll)
        self.canvas.bind_all("<Shift-Button-5>", self._on_horizontal_scroll)

    def _unbind_mousewheel(self, event):
        self.canvas.unbind_all("<MouseWheel>")
        self.canvas.unbind_all("<Button-4>")
        self.canvas.unbind_all("<Button-5>")
        self.canvas.unbind_all("<Shift-MouseWheel>")
        self.canvas.unbind_all("<Shift-Button-4>")
        self.canvas.unbind_all("<Shift-Button-5>")

    def _on_vertical_scroll(self, event):
        if event.delta:
            self.canvas.yview_scroll(int(-1 * (event.delta / 120) * self.scroll_speed), "units")
        else:
            if event.num == 4: self.canvas.yview_scroll(-1 * self.scroll_speed, "units")
            elif event.num == 5: self.canvas.yview_scroll(1 * self.scroll_speed, "units")

    def _on_horizontal_scroll(self, event):
        if event.delta:
            self.canvas.xview_scroll(int(-1 * (event.delta / 120) * self.scroll_speed), "units")
        else:
            if event.num == 4: self.canvas.xview_scroll(-1 * self.scroll_speed, "units")
            elif event.num == 5: self.canvas.xview_scroll(1 * self.scroll_speed, "units")


class TaskForm(tk.Toplevel):
    def __init__(self, parent, title="Task Form", refresh_callback=None, instance_data=None):
        super().__init__(parent)
        self.title(title)
        self.geometry("500x500")
        self.refresh_callback = refresh_callback
        self.instance_data = instance_data
        
        self.scroll_frame = ScrollableFrame(self, scroll_speed=3)
        self.scroll_frame.pack(fill=tk.BOTH, expand=True)
        form_container = self.scroll_frame.inner_frame

        fields = [
            ("Name (str)", tk.Entry, "name"),
            ("Physical Energy Cost (0-100)", tk.Spinbox, "physical_energy_cost", {'from_': 0, 'to': 100}),
            ("Initial Mental Energy Cost (0-100)", tk.Spinbox, "initial_mental_energy_cost", {'from_': 0, 'to': 100}),
            ("Duration (minutes)", tk.Entry, "duration"),
            ("Initial Urgency", tk.Entry, "initial_urgency"),
            ("Importance (0-100)", tk.Spinbox, "importance", {'from_': 0, 'to': 100}),
            ("Urgency Function", ttk.Combobox, "urgency_function"),
            ("Objective ID", ttk.Combobox, "objective_id"),
            ("Mental Energy Cost Function", ttk.Combobox, "importance_function"),
            ("Earliest Start Date (dd/MM/YYYY)", tk.Entry, "earliest_start_date"),
            ("Earliest Start Time (HH:mm:ss)", tk.Entry, "earliest_start_time"),
            ("Deadline Date (dd/MM/YYYY)", tk.Entry, "scheduled_date"),
            ("Deadline Time (HH:mm:ss)", tk.Entry, "scheduled_time"),
            ("Completed On (dd/MM/YYYY)", tk.Entry, "completed_on"),
            ("Started On (HH:mm:ss)", tk.Entry, "started_on"),
        ]

        self.widgets = {}
        for idx, (label_text, widget_class, field_key, *kwargs) in enumerate(fields):
            ttk.Label(form_container, text=label_text).grid(row=idx, column=0, sticky=tk.W, pady=5, padx=5)
            widget = widget_class(form_container, **kwargs[0]) if kwargs else widget_class(form_container)
            widget.grid(row=idx, column=1, sticky=tk.EW, pady=5, padx=5)
            self.widgets[field_key] = widget
            form_container.columnconfigure(1, weight=1)

            # Pre-populate data if editing an existing task record
            if self.instance_data and field_key in self.instance_data:
                val = self.instance_data[field_key]
                if val is not None:
                    if isinstance(widget, (tk.Entry, tk.Spinbox)):
                        widget.insert(0, str(val))
                    elif isinstance(widget, ttk.Combobox):
                        widget.set(str(val))

        btn_text = "Update Task" if self.instance_data else "Save Task"
        ttk.Button(form_container, text=btn_text, command=self.save_task).grid(row=len(fields), column=0, columnspan=2, pady=15)

def save_task(self):
    if not BACKEND_AVAILABLE: return trigger_not_implemented()
    task = dict(self.instance_data) if self.instance_data else {}
    task.update({
        'name': self.widgets["name"].get(),
        'scheduled_date': self.widgets["scheduled_date"].get(),
        'scheduled_time': self.widgets["scheduled_time"].get(),
        'physical_energy_cost': int(self.widgets["physical_energy_cost"].get() or 0),
        'initial_mental_energy_cost': int(self.widgets["initial_mental_energy_cost"].get() or 0),
        'duration': int(self.widgets["duration"].get() or 0),
        'initial_urgency': int(self.widgets["initial_urgency"].get() or 0),
        'importance': int(self.widgets["importance"].get() or 0),
        'urgency_function': self.widgets["urgency_function"].get(),
        'importance_function': self.widgets["importance_function"].get(),
        'objective_id': self.widgets["objective_id"].get()
    })
    try:
        service.save_task(task, is_update=bool(self.instance_data))
        messagebox.showinfo("Success", "Task Saved!")
        if self.refresh_callback: self.refresh_callback()
        self.destroy()
    except Exception as e:
        messagebox.showerror("Database Error", str(e))


class TemplateForm(tk.Toplevel):
    def __init__(self, parent, title="Task Template Form", refresh_callback=None, instance_data=None):
        super().__init__(parent)
        self.title(title)
        self.geometry("500x450")
        self.refresh_callback = refresh_callback
        self.instance_data = instance_data
        
        self.scroll_frame = ScrollableFrame(self, scroll_speed=3)
        self.scroll_frame.pack(fill=tk.BOTH, expand=True)
        form_container = self.scroll_frame.inner_frame

        fields = [
            ("Name (str)", tk.Entry, "name"),
            ("Physical Energy Cost (0-100)", tk.Spinbox, "physical_energy_cost", {'from_': 0, 'to': 100}),
            ("Initial Mental Energy Cost (0-100)", tk.Spinbox, "initial_mental_energy_cost", {'from_': 0, 'to': 100}),
            ("Duration (minutes)", tk.Entry, "duration"),
            ("Initial Urgency", tk.Entry, "initial_urgency"),
            ("Importance (0-100)", tk.Spinbox, "importance", {'from_': 0, 'to': 100}),
            ("Urgency Function", ttk.Combobox, "urgency_function"),
            ("Objective ID", ttk.Combobox, "objective_id"),
            ("Mental Energy Cost Function", ttk.Combobox, "importance_function"),
            ("Reapply After (int)", tk.Entry, "reapply_after"),
            ("Deadline Time (HH:mm:ss)", tk.Entry, "scheduled_time"),
        ]

        self.widgets = {}
        for idx, (label_text, widget_class, field_key, *kwargs) in enumerate(fields):
            ttk.Label(form_container, text=label_text).grid(row=idx, column=0, sticky=tk.W, pady=5, padx=5)
            widget = widget_class(form_container, **kwargs[0]) if kwargs else widget_class(form_container)
            widget.grid(row=idx, column=1, sticky=tk.EW, pady=5, padx=5)
            self.widgets[field_key] = widget
            form_container.columnconfigure(1, weight=1)

            if self.instance_data and field_key in self.instance_data:
                val = self.instance_data[field_key]
                if val is not None:
                    if isinstance(widget, (tk.Entry, tk.Spinbox)):
                        widget.insert(0, str(val))
                    elif isinstance(widget, ttk.Combobox):
                        widget.set(str(val))

        btn_text = "Update Template" if self.instance_data else "Save Template"
        ttk.Button(form_container, text=btn_text, command=self.save_template).grid(row=len(fields), column=0, columnspan=2, pady=15)

    def save_template(self):
        if not BACKEND_AVAILABLE: return trigger_not_implemented()
        
        template = dict(self.instance_data) if self.instance_data else {}
        template.update({
            'name': self.widgets["name"].get(),
            'scheduled_time': self.widgets["scheduled_time"].get(),
            'physical_energy_cost': int(self.widgets["physical_energy_cost"].get() or 0),
            'initial_mental_energy_cost': int(self.widgets["initial_mental_energy_cost"].get() or 0),
            'duration': int(self.widgets["duration"].get() or 0),
            'initial_urgency': int(self.widgets["initial_urgency"].get() or 0),
            'importance': int(self.widgets["importance"].get() or 0),
            'urgency_function': self.widgets["urgency_function"].get(),
            'importance_function': self.widgets["importance_function"].get(),
            'objective_id': self.widgets["objective_id"].get()
        })
        
        try:
            service.save_template(template, is_update=bool(self.instance_data))
            messagebox.showinfo("Success", "Template Saved!")
            if self.refresh_callback: self.refresh_callback()
            self.destroy()
        except Exception as e:
            messagebox.showerror("Database Error", str(e))

class PlanForm(tk.Toplevel):
    """Bridges planner generation logic directly with automated view rendering and persistence commands."""
    def __init__(self, parent, title="Optimized Daily Planner", refresh_callback=None):
        super().__init__(parent)
        self.title(title)
        self.geometry("550x450")
        self.refresh_callback = refresh_callback
        
        self.scroll_frame = ScrollableFrame(self, scroll_speed=3)
        self.scroll_frame.pack(fill=tk.BOTH, expand=True)
        form_container = self.scroll_frame.inner_frame

        ttk.Label(form_container, text="Review Optimized Generated Today Tasks Below:", font=("Arial", 11, "bold")).pack(anchor=tk.W, pady=5, padx=5)
        
        list_frame = ttk.Frame(form_container)
        list_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        list_scroll_y = ttk.Scrollbar(list_frame, orient=tk.VERTICAL)
        list_scroll_x = ttk.Scrollbar(list_frame, orient=tk.HORIZONTAL)
        
        self.task_listbox = tk.Listbox(
            list_frame, selectmode=tk.MULTIPLE, height=12, width=60,
            yscrollcommand=list_scroll_y.set, xscrollcommand=list_scroll_x.set
        )
        list_scroll_y.config(command=self.task_listbox.yview)
        list_scroll_x.config(command=self.task_listbox.xview)
        
        list_scroll_y.pack(side=tk.RIGHT, fill=tk.Y)
        list_scroll_x.pack(side=tk.BOTTOM, fill=tk.X)
        self.task_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        self.load_planned_tasks()

        btn_frame = ttk.Frame(form_container)
        btn_frame.pack(fill=tk.X, pady=15, padx=5)
        
        ttk.Button(btn_frame, text="💾 Persist Plan to Database", command=self.save_plan).pack(side=tk.RIGHT, padx=5)
        ttk.Button(btn_frame, text="Cancel", command=self.destroy).pack(side=tk.RIGHT, padx=5)

    def load_planned_tasks(self):
        if not BACKEND_AVAILABLE: return
        try:
            optimized_tasks, _ = service.generate_daily_plan()
            self.task_ids = [item["task"]['id'] for item in optimized_tasks]
            for item in optimized_tasks:
                task = item["task"]
                self.task_listbox.insert(tk.END, f"★ {task['name']} | Priority: {item.get('priority', 'N/A')} | Duration: {task['duration']}m")
        except Exception as e:
                messagebox.showerror("Planner Error", str(e))

    def save_plan(self):
        if not BACKEND_AVAILABLE: return trigger_not_implemented()
        try:
            plan_id = service.persist_plan(self.task_ids)
            messagebox.showinfo("Success", f"Plan saved successfully with ID: {plan_id}")
            if self.refresh_callback: self.refresh_callback()
            self.destroy()
        except Exception as e:
            messagebox.showerror("Database Error", str(e))


class WeeklyPlanForm(tk.Toplevel):
    """Bridges weekly planner logic with a tabbed interface for daily review."""
    def __init__(self, parent, title="Optimized Weekly Planner", refresh_callback=None):
        super().__init__(parent)
        self.title(title)
        self.geometry("600x500")
        self.refresh_callback = refresh_callback
        
        self.scroll_frame = ScrollableFrame(self, scroll_speed=3)
        self.scroll_frame.pack(fill=tk.BOTH, expand=True)
        form_container = self.scroll_frame.inner_frame

        ttk.Label(form_container, text="Review Optimized Generated Weekly Tasks Below:", font=("Arial", 11, "bold")).pack(anchor=tk.W, pady=5, padx=5)
        
        # Use a Notebook (tabs) to separate the days of the week visually
        self.notebook = ttk.Notebook(form_container)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        self.task_ids = []
        self.load_planned_tasks()

        btn_frame = ttk.Frame(form_container)
        btn_frame.pack(fill=tk.X, pady=15, padx=5)
        
        ttk.Button(btn_frame, text="💾 Persist Weekly Plan", command=self.save_plan).pack(side=tk.RIGHT, padx=5)
        ttk.Button(btn_frame, text="Cancel", command=self.destroy).pack(side=tk.RIGHT, padx=5)

    def load_planned_tasks(self):
        if not BACKEND_AVAILABLE: return
        try:
            weekly_plan = service.generate_weekly_plan()
            days_of_week = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
            
            for day_int, task_data in weekly_plan.items():
                day_name = days_of_week[int(day_int)] if 0 <= int(day_int) <= 6 else f"Day {day_int}"
                
                frame = ttk.Frame(self.notebook)
                self.notebook.add(frame, text=day_name)
                
                list_scroll_y = ttk.Scrollbar(frame, orient=tk.VERTICAL)
                listbox = tk.Listbox(frame, selectmode=tk.MULTIPLE, height=10, width=60, yscrollcommand=list_scroll_y.set)
                list_scroll_y.config(command=listbox.yview)
                list_scroll_y.pack(side=tk.RIGHT, fill=tk.Y)
                listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
                
                # Robustly handle both single tasks and lists of tasks per day
                tasks = task_data if isinstance(task_data, list) else [task_data]
                
                for t in tasks:
                    self.task_ids.append(t['id'])
                    listbox.insert(tk.END, f"★ {t['name']} | Deadline: {t.get('deadline_date', '')} {t.get('deadline_time', '')}")
        except Exception as e:
             messagebox.showerror("Weekly Planner Error", str(e))

    def save_plan(self):
        if not BACKEND_AVAILABLE: return trigger_not_implemented()
        try:
            # Assuming persist_plan processes a batch of task IDs for the week
            plan_id = service.persist_plan(self.task_ids)
            messagebox.showinfo("Success", f"Weekly Plan saved successfully with ID: {plan_id}")
            if self.refresh_callback: self.refresh_callback()
            self.destroy()
        except Exception as e:
            messagebox.showerror("Database Error", str(e))

class GenericListTab(ttk.Frame):
    """A list page module that automatically loads entries directly from the backend."""
    def __init__(self, parent, entity_name, columns, form_class, fetch_func=None, map_func=None, has_completion=False, scroll_speed=3, db_select_by_name_func=None, tasks_tab=None):
        super().__init__(parent)
        self.entity_name = entity_name
        self.form_class = form_class
        self.has_completion = has_completion
        self.scroll_speed = scroll_speed
        self.fetch_func = fetch_func
        self.map_func = map_func
        self.db_select_by_name_func = db_select_by_name_func
        self.tasks_tab = tasks_tab
        self.pack(fill=tk.BOTH, expand=True)
        
        default_font = tkfont.nametofont("TkDefaultFont")
        self.strike_font = default_font.copy()
        self.strike_font.configure(overstrike=True)
        
        # Toolbar
        self.toolbar = ttk.Frame(self)
        self.toolbar.pack(fill=tk.X, padx=5, pady=5)
        
        ttk.Button(self.toolbar, text=f"+ Add {entity_name}", command=self.open_add_form).pack(side=tk.LEFT, padx=2)
        ttk.Button(self.toolbar, text="✎ Edit Selected", command=self.open_edit_form).pack(side=tk.LEFT, padx=2)
        ttk.Button(self.toolbar, text="🗑 Delete Selected", command=self.delete_record).pack(side=tk.LEFT, padx=2)
        
        if self.has_completion:
            ttk.Button(self.toolbar, text="✓ Mark Completed", command=self.mark_completed).pack(side=tk.LEFT, padx=15)
        
        # Treeview
        self.tree_frame = ttk.Frame(self)
        self.tree_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        self.tree = ttk.Treeview(self.tree_frame, columns=columns, show='headings')
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=120, minwidth=100)
            
        self.scrollbar_y = ttk.Scrollbar(self.tree_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.scrollbar_x = ttk.Scrollbar(self.tree_frame, orient=tk.HORIZONTAL, command=self.tree.xview)
        self.tree.configure(yscrollcommand=self.scrollbar_y.set, xscrollcommand=self.scrollbar_x.set)
        
        self.scrollbar_y.pack(side=tk.RIGHT, fill=tk.Y)
        self.scrollbar_x.pack(side=tk.BOTTOM, fill=tk.X)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        self.tree.tag_configure('completed', foreground='gray', font=self.strike_font)

        if self.entity_name == "Plan":
            ttk.Button(self.toolbar, text="👁 View/Complete Tasks", command=self.view_child_tasks).pack(side=tk.RIGHT, padx=5)
            ttk.Button(self.toolbar, text="⚡ Plan Today's Tasks", command=self.trigger_today_planning).pack(side=tk.RIGHT, padx=5)
        elif self.entity_name == "Weekly Plan":
            ttk.Button(self.toolbar, text="👁 View/Complete Tasks", command=self.view_child_tasks).pack(side=tk.RIGHT, padx=5)
            ttk.Button(self.toolbar, text="📅 Plan This Week's Tasks", command=self.trigger_weekly_planning).pack(side=tk.RIGHT, padx=5)
        elif self.entity_name == "Schedule":
            ttk.Button(self.toolbar, text="👁 View Tasks", command=self.view_child_tasks).pack(side=tk.RIGHT, padx=5)
            ttk.Button(self.toolbar, text="🗓 Apply Selected Routine", command=self.apply_routine).pack(side=tk.RIGHT, padx=5)

        # High-speed scrolling bindings
        self.tree.bind("<MouseWheel>", self._on_tree_vertical_scroll)
        self.tree.bind("<Button-4>", self._on_tree_vertical_scroll)
        self.tree.bind("<Button-5>", self._on_tree_vertical_scroll)
        self.tree.bind("<Shift-MouseWheel>", self._on_tree_horizontal_scroll)
        self.tree.bind("<Shift-Button-4>", self._on_tree_horizontal_scroll)
        self.tree.bind("<Shift-Button-5>", self._on_tree_horizontal_scroll)

        self.refresh_table_data()

    def refresh_table_data(self):
        """Clears the table layout and re-queries live database data using fetch callbacks."""
        for row in self.tree.get_children():
            self.tree.delete(row)
            
        if BACKEND_AVAILABLE and self.fetch_func and self.map_func:
            try:
                records = self.fetch_func()
                if records:
                    for item in records:
                        row_values = self.map_func(dict(item))
                        tags = ()
                        if self.has_completion and len(row_values) > 13 and str(row_values[13]).strip() != "None":
                            tags = ('completed',)
                        self.tree.insert("", tk.END, values=row_values, tags=tags)
            except Exception as e:
                print(f"Error updating table metrics for {self.entity_name}: {e}")

    def _on_tree_vertical_scroll(self, event):
        if event.delta:
            self.tree.yview_scroll(int(-1 * (event.delta / 120) * self.scroll_speed), "units")
        else:
            if event.num == 4: self.tree.yview_scroll(-1 * self.scroll_speed, "units")
            elif event.num == 5: self.tree.yview_scroll(1 * self.scroll_speed, "units")
        return "break"

    def _on_tree_horizontal_scroll(self, event):
        if event.delta:
            self.tree.xview_scroll(int(-1 * (event.delta / 120) * self.scroll_speed), "units")
        else:
            if event.num == 4: self.tree.xview_scroll(-1 * self.scroll_speed, "units")
            elif event.num == 5: self.tree.xview_scroll(1 * self.scroll_speed, "units")
        return "break"

    def open_add_form(self):
        if self.form_class:
            self.form_class(self, title=f"Create {self.entity_name}", refresh_callback=self.refresh_table_data)

    def open_edit_form(self):
        if not BACKEND_AVAILABLE: return trigger_not_implemented()
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Selection Required", "Please select a row to edit.")
            return

        values = self.tree.item(selected[0], 'values')
        name_or_id = values[0] # The primary identifier column

        if self.db_select_by_name_func:
            try:
                full_data = self.db_select_by_name_func(name_or_id)
                if full_data:
                    self.form_class(self, title=f"Edit {self.entity_name}", refresh_callback=self.refresh_table_data, instance_data=dict(full_data))
                else:
                    messagebox.showerror("Not Found", "Could not locate full record details from database.")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to retrieve record details: {e}")
        else:
            messagebox.showinfo("WIP", "Editing capability is not mapped for this type of record.")

    def trigger_today_planning(self):
        PlanForm(self, refresh_callback=self.refresh_table_data)
    
    def trigger_weekly_planning(self):
        WeeklyPlanForm(self, refresh_callback=self.refresh_table_data)

    def apply_routine(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Selection Required", "Please select a routine row to apply.")
            return
        
        values = self.tree.item(selected[0], 'values')
        routine_id = values[0]
        
        # Simple modal window for day modifier input (mimicking CLI behavior)
        dialog = tk.Toplevel(self)
        dialog.title("Apply Routine Modifier")
        dialog.geometry("350x150")
        
        ttk.Label(dialog, text="Days from today to apply (e.g., 0 for today, 1 for tomorrow):").pack(pady=10, padx=10)
        entry = ttk.Entry(dialog)
        entry.insert(0, "0")
        entry.pack(pady=5)
        
        def confirm():
            try:
                days = int(entry.get() or 0)
                success = repository.apply_schedule(routine_id, day_modifier=days)
                if success:
                    messagebox.showinfo("Success", "Routine schedule applied successfully!")
                    self.tasks_tab.refresh_table_data()
                dialog.destroy()
            except Exception as e:
                messagebox.showerror("Error", str(e))
                
        ttk.Button(dialog, text="Apply", command=confirm).pack(pady=10)

    def delete_record(self):
        if not BACKEND_AVAILABLE: return trigger_not_implemented()
        selected = self.tree.selection()
        if not selected: return

        for item in selected:
            values = self.tree.item(item, 'values')
            name = values[0]
            try:
                if self.entity_name == "Task":
                    repository.delete_task_by_name(name)
                elif self.entity_name == "Task Template":
                    repository.delete_task_template_by_name(name)
                self.tree.delete(item)
            except Exception as e:
                messagebox.showerror("Error", f"Failed to delete '{name}': {e}")

    def mark_completed(self):
        if not BACKEND_AVAILABLE: return trigger_not_implemented()
        selected = self.tree.selection()
        for item in selected:
            values = self.tree.item(item, 'values')
            name = values[0]
            try:
                task = repository.select_task_by_name_for_today_or_not_scheduled(name)
                if task:
                    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                    repository.mark_task_as_completed(task['id'], timestamp)
                    self.refresh_table_data()
                else:
                    messagebox.showwarning("Not Found", f"Task '{name}' could not be evaluated.")
            except Exception as e:
                messagebox.showerror("Error", str(e))

    def view_child_tasks(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Selection Required", "Please select a row first.")
            return
            
        values = self.tree.item(selected[0], 'values')
        entity_id = values[0]
        
        dialog = tk.Toplevel(self)
        dialog.title(f"Tasks for {self.entity_name} {entity_id}")
        dialog.geometry("400x300")
        
        listbox = tk.Listbox(dialog, width=50, height=12)
        listbox.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        tasks = []
        if self.entity_name == "Plan":
            tasks = service.get_tasks_for_plan(entity_id)
        elif self.entity_name == "Schedule":
            tasks = service.get_tasks_for_schedule(entity_id)
            
        for t in tasks:
            status = "✓ " if t['completed_on'] else "☐ "
            listbox.insert(tk.END, f"{status} {t['name']} ({t['duration']}m)")
            
        # Only add the "Mark Complete" button if it's a Plan
        if self.entity_name == "Plan":
            def mark_selected():
                sel_idx = listbox.curselection()
                if not sel_idx: return
                task_name = tasks[sel_idx[0]]['name']
                success, _ = service.mark_task_as_completed_by_name(task_name)
                if success:
                    # Visually update the listbox item
                    current_text = listbox.get(sel_idx[0])
                    listbox.delete(sel_idx[0])
                    listbox.insert(sel_idx[0], current_text.replace("☐", "✓", 1))
                    if self.has_completion: self.refresh_table_data() # Update main UI if needed
            
            ttk.Button(dialog, text="Mark Selected as Completed", command=mark_selected).pack(pady=5)


class TodoApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("TODO & Planning App (Live Connected)")
        self.geometry("1150x650")
        
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # --- Data Translation Mappers ---
        def parse_task_row(t):
            return (
                t.get('name', ''), t.get('physical_energy_cost', ''), t.get('initial_mental_energy_cost', ''),
                t.get('duration', ''), t.get('initial_urgency', ''), t.get('importance', ''),
                t.get('urgency_function', ''), t.get('objective_id', ''), t.get('importance_function', ''),
                t.get('earliest_start_date', ''), t.get('earliest_start_time', ''),
                t.get('deadline_date', ''), t.get('deadline_time', ''),
                t.get('completed_on', ''), t.get('started_on', '')
            )

        def parse_template_row(t):
            return (
                t.get('name', ''), t.get('physical_energy_cost', ''), t.get('initial_mental_energy_cost', ''),
                t.get('duration', ''), t.get('initial_urgency', ''), t.get('importance', ''),
                t.get('urgency_function', ''), t.get('objective_id', ''), t.get('importance_function', ''),
                t.get('reapply_after', ''), t.get('scheduled_time', '')
            )

        def parse_plan_row(p):
            return (p.get('id', p.get('plan_id', 'Unknown ID')), p.get('name', p.get('duration', 'Daily Plan Snapshot')))

        def parse_schedule_row(s):
            return (s.get('id', ''), s.get('name', ''), f"{s.get('duration', '')} Days")

        # --- Tasks Tab ---
        task_cols = ("Name", "Phys. Energy", "Mental Energy", "Duration", "Urgency", "Importance", "Urgency Func", "Objective ID", "Mental Func", "Start Date", "Start Time", "Deadline Date", "Deadline Time", "Completed On", "Started On")
        self.tasks_tab = GenericListTab(
            self.notebook, "Task", task_cols, TaskForm, 
            fetch_func=getattr(repository, 'select_all_tasks', None) if BACKEND_AVAILABLE else None,
            map_func=parse_task_row, has_completion=True,
            db_select_by_name_func=getattr(repository, 'select_task_by_name', None) if BACKEND_AVAILABLE else None
        )
        self.notebook.add(self.tasks_tab, text="Tasks")
        
        # --- Templates Tab ---
        template_cols = ("Name", "Phys. Energy", "Mental Energy", "Duration", "Urgency", "Importance", "Urgency Func", "Objective ID", "Mental Func", "Reapply After", "Deadline Time")
        self.templates_tab = GenericListTab(
            self.notebook, "Task Template", template_cols, TemplateForm,
            fetch_func=getattr(repository, 'select_all_task_templates', None) if BACKEND_AVAILABLE else None,
            map_func=parse_template_row,
            db_select_by_name_func=getattr(repository, 'get_task_template_by_name', None) if BACKEND_AVAILABLE else None
        )
        self.notebook.add(self.templates_tab, text="Task Templates")
        
        # --- Separate Plans Tab ---
        plan_cols = ("Plan ID", "Overview Metric")
        self.plans_tab = GenericListTab(
            self.notebook, "Plan", plan_cols, None,
            fetch_func=getattr(repository, 'select_all_plans', None) if BACKEND_AVAILABLE else None,
            map_func=parse_plan_row
        )
        self.notebook.add(self.plans_tab, text="Plans")

        # --- Separate Weekly Plans Tab ---
        weekly_plan_cols = ("Weekly Plan ID", "Overview Metric")
        self.weekly_plans_tab = GenericListTab(
            self.notebook, "Weekly Plan", weekly_plan_cols, None,
            fetch_func=None, # Update with your DB fetch method if weekly plans are stored in a specific table
            map_func=parse_plan_row
        )
        self.notebook.add(self.weekly_plans_tab, text="Weekly Plans")

        # --- Separate Schedules/Routines Tab ---
        schedule_cols = ("Routine ID", "Routine Name", "Cycle Duration")
        self.schedules_tab = GenericListTab(
            self.notebook, "Schedule", schedule_cols, None,
            fetch_func=getattr(repository, 'list_schedules', None) if BACKEND_AVAILABLE else None,
            map_func=parse_schedule_row
        )
        self.notebook.add(self.schedules_tab, text="Routines & Schedules")

        self.report_callback_exception = self.handle_exception

    def handle_exception(self, exc_type, exc_value, exc_traceback):
        if issubclass(exc_type, NotImplException):
            messagebox.showerror("Not Implemented", str(exc_value))
        else:
            import traceback
            traceback.print_exception(exc_type, exc_value, exc_traceback)

if __name__ == "__main__":
    app = TodoApp()
    app.mainloop()