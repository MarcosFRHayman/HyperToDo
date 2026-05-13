-- Adds the urgency window fields used to calculate urgency from earliest start to deadline.

PRAGMA foreign_keys = OFF;

BEGIN TRANSACTION;

ALTER TABLE tasks ADD COLUMN earliest_start_date TEXT;
ALTER TABLE tasks ADD COLUMN earliest_start_time TEXT;
ALTER TABLE tasks ADD COLUMN deadline_date TEXT;
ALTER TABLE tasks ADD COLUMN deadline_time TEXT;

ALTER TABLE task_templates ADD COLUMN deadline_date TEXT;
ALTER TABLE task_templates ADD COLUMN deadline_time TEXT;

UPDATE tasks
SET deadline_date = COALESCE(deadline_date, scheduled_date),
    deadline_time = COALESCE(deadline_time, scheduled_time)
WHERE deadline_date IS NULL
   OR deadline_time IS NULL;

UPDATE task_templates
SET deadline_time = COALESCE(deadline_time, scheduled_time)
WHERE deadline_time IS NULL;

COMMIT;

PRAGMA foreign_keys = ON;