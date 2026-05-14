# Agent Guide for Hyper To Do

## Project Shape
- This is a Python CLI for task management with two interaction modes: text and voice.
- `main.py` is the entrypoint and wires together `audio.py`, `menuManager.py`, `util.py`, `planner.py`, and `repository.py`.
- The runtime loop listens for the wake word `computador` in voice mode, or starts directly in text mode via `--text`.

## Core Flow
- `main.py` builds a shared `Configuration` and assigns it to `menuManager.configuration` and `util.configuration`.
- Menus are driven by `menuManager.createMenu(...)`; handlers usually return a status string that becomes the next notification.
- Fuzzy command matching is centralized in `util.select_from_options()` and uses `consts.ACCEPTANCE_RATIO`.

## Data Layer
- Persistence is plain SQLite in `repository.py`, using a local `todolist.db` file and `sqlite3.Row` results.
- Main tables used by the app: `tasks`, `task_templates`, `objectives`, `functions`, `plans`, `plan_tasks`, `schedules`, and schedule join tables.
- Task/template CRUD expects dict-like payloads with parsed dates/times from `date_util.parse_date()` and `date_util.parse_time()`.

## SQL Migrations
- The database schema is split into `migrations/base_schema.sql` for bootstrap and `migrations/migration.sql` for incremental changes.
- `base_schema.sql` contains the full table layout plus seed data for `objectives`, `functions`, `task_templates`, and `schedules`; use it as the source of truth for a fresh database.
- `migration.sql` is a one-off SQLite migration that adds `earliest_start_date`, `earliest_start_time`, `deadline_date`, and `deadline_time` to `tasks`, plus `deadline_date` and `deadline_time` to `task_templates`.
- That migration disables foreign keys, wraps the `ALTER TABLE` steps in a transaction, then backfills deadline fields from the existing scheduled date/time values before re-enabling foreign keys.
- `repository.py` already reads and writes the new urgency-window columns in `insert_task()`, `update_task()`, and `select_tasks_for_today_or_not_scheduled_with_importance()`.
- If you change task timing semantics, update the SQL files, the repository helpers, and the Portuguese prompts in `main.py` together.

## Planning Logic
- `planner.py` computes the daily plan from today-or-unscheduled tasks, current time, and the energy budgets already spent today.
- The planner has a hard end-of-day cutoff at 22:00 and uses task priority derived from urgency plus importance.

## Audio and Voice
- `audio.py` wraps `SpeechRecognition`, `pyttsx3`, and Vosk/Google recognition backends.
- `set_audio_as_vosk()` and `set_audio_as_google()` swap the recognition backend by replacing `audio.recognize_configuration`.
- `set_audio_interface()` and `set_text_interface()` switch the input/output functions used by `Configuration`.

## Conventions To Preserve
- Keep prompts, menu labels, and user-facing feedback in Portuguese, matching the existing UI.
- Prefer small repository helpers over duplicating SQL in menu code.
- Maintain the current dict-based task/template shape when adding fields or menu actions.
- When editing task columns, keep the fuzzy-matched column names in `consts.TASK_COLUMN_OPTIONS` and the translation map in `main.py` aligned.

## Useful Entry Points
- Run the app with `python main.py --text` for the text UI.
- Use `repository.py` to inspect persistence behavior before changing menu actions.
- Use `planner.py` when changing prioritization, scheduling, or daily plan generation.