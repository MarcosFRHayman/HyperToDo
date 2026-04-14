--run command: sqlite3 hyper_todo.db < schema2.sql

CREATE TABLE objectives (
id integer constraint pk_objectives primary key autoincrement,
name string,
importance int);

CREATE TABLE functions(
id integer constraint pk_functions primary key autoincrement,
x1 integer not null default 0,
x2 integer not null default 0,
x3 integer not null default 0,
x4 integer not null default 0,
log integer not null default 0,
exp integer not null default 0,
const integer not null default 0, 
name text not null,
scale float not null default 1.0);

CREATE TABLE task_templates (id integer constraint pk_task_template primary key autoincrement, 
 name string,
 scheduled_time string,
 physical_energy_cost float,
 initial_mental_energy_cost float not null default 0.0,
 duration int not null default 0,
 initial_urgency float not null default 0.0,
 importance int not null default 0, 
 urgency_function constraint fk_task_urgency_function references functions, 
 objective_id constraint fk_task_objective  references objectives, 
 mental_energy_cost_function constraint fk_task_importance_function references functions);

CREATE TABLE tasks (
    id INTEGER CONSTRAINT pk_tasks PRIMARY KEY ASC AUTOINCREMENT,
    name TEXT NOT NULL,
    scheduled_date TEXT,
    scheduled_time TEXT, 
    physical_energy_cost float not null default 0.0, 
    initial_mental_energy_cost float not null default 0.0, 
    current_mental_energy_cost float not null default 0.0, 
    duration int not null default 0.0, 
    initial_urgency float not null default 0.0, 
    current_urgency float not null default 0.0, 
    urgency_function constraint fk_task_urgency_function references functions,
    completed_on date_time, 
    started_on date_time, 
    mental_energy_cost_function constraint fk_task_urgency_function references functions, 
    objective_id constraint fk_task_objective  references objectives, 
    importance_function constraint fk_task_importance_function references functions, 
    importance integer not null default 0, 
    created_date datetime not null default current_timestamp,
    task_template_id integer constraint fk_task_task_template references task_templates);


CREATE TABLE alarm_templates (
 id integer constraint pk_alarm_template primary key autoincrement,
 sound text not null,
 time string not null,
 repetition integer,
 task_template_id integer constraint fk_alarm_template_task_template references task_templates);

CREATE TABLE alarms (
 id integer constraint pk_alarm primary key autoincrement,
 sound text not null,
 play_time datetime not null,
 repetition integer,
 answered boolean not null default false,
 task_id integer constraint fk_alarm_task references tasks,
 alarm_template_id integer constraint fk_alarm_alarm_template references alarm_templates);

CREATE TABLE schedules (
    id integer constraint pk_schedules primary key autoincrement,
    name text not null,
    duration int not null default 1, --Duration in days
    auto_apply boolean not null default false,
    last_applied_on datetime,
    created_date datetime not null default current_timestamp
 );

 CREATE TABLE schedule_days(
    id integer constraint pk_schedule_days primary key autoincrement,
    schedule_id integer constraint fk_schedule_days_schedule references schedules,
    day integer -- null -> not scheduled to a specific day
 );

CREATE TABLE schedule_days_task_templates ( 
    id integer constraint pk_schedule_task_templates primary key autoincrement,
    schedule_day_id integer constraint fk_schedule_task_templates_schedule references schedule_days,
    task_template_id integer constraint fk_schedule_task_templates_task_template references task_templates
);

CREATE TABLE plans (
    id integer constraint pk_plans primary key autoincrement,
    created_on datetime not null default current_timestamp,
    updated_on datetime not null default current_timestamp,
    original_plan_id integer constraint fk_plans_original_plan references plans
);

CREATE TABLE plan_tasks (
    id integer constraint pk_plan_tasks primary key autoincrement,
    plan_id integer not null constraint fk_plan_tasks_plan references plans,
    task_id integer not null constraint fk_plan_tasks_task references tasks,
    unique(plan_id, task_id)
);

CREATE INDEX idx_plans_created_on ON plans(created_on);
CREATE INDEX idx_plans_original_plan_id ON plans(original_plan_id);
CREATE INDEX idx_plan_tasks_plan_id ON plan_tasks(plan_id);


-- OBJECTIVES
INSERT INTO objectives (name, importance) VALUES
('dedicação à Deus', 12),
('Bianca', 11),
('Saúde', 10),
('Estudos', 9),
('Trabalho', 8),
('Financiamento', 7),
('Família', 6),
('Alimentação', 5),
('Higiene', 4),
('Auto-melhoria', 3),
('Financeiro', 2),
('Amizades', 1);

-- FUNCTIONS
INSERT INTO functions (x1, x2, x3, x4, log, exp, const, name, scale) VALUES
(1,0,0,0,0,0,0,'linear',0.016),
(0,1,0,0,0,0,0,'quadratic',0.016),
(0,0,1,0,0,0,0,'cubic',0.016),
(0,0,0,0,1,0,0,'logarithmic',0.016),
(0,0,0,0,0,1,0,'exponential',0.016),
(0,0,0,0,0,0,1,'constant',0.016);

--TASK TEMPLATES
INSERT INTO task_templates (
    name, scheduled_time, physical_energy_cost,
    initial_mental_energy_cost, duration, initial_urgency,
    importance, urgency_function, objective_id, mental_energy_cost_function)
    VALUES
    ('trabalho manhã','7:00:00',0.0, --1
    2.0,120,5.0,
    0,2,5,1),
    ('trabalho segunda','11:00:00',0.0, --2
    6.0,360,5.0,
    0,3,5,1),
    ('trabalho quarta','11:00:00',0.0, --3
    6.0,360,5.0,
    0,3,5,1),
    ('trabalho terça','14:00:00',0.0, --4
    5.0,300,5.0,
    0,3,5,1),
    ('trabalho quinta','14:00:00',0.0, --5
    5.0,300,5.0,
    0,3,5,1),
    ('trabalho sexta manhã','7:00:00',0.0, --6
    5.0,300,5.0,
    0,3,5,1),
    ('trabalho sexta tarde','13:00:00',0.0, --7
    5.0,300,5.0,
    0,2,5,1),
    ('Taekwondo','19:00:00',12.0, --8
    0.0,150,2.0,
    0,1,3,1),
    ('Terapia','10:30:00',3.0, --9
    2.0,60,7.0,
    0,2,3,1),
    ('Aula Compiladores','9:00:00',3.0, --10
    4.0,120,7.0,
    0,2,4,3),
    ('Aula Pesquisa Operacional','9:00:00',3.0, --11
    4.0,120,7.0,
    0,2,4,3),
    ('Aula Programação Científica','11:00:00',3.0, --12
    4.0,120,7.0,
    0,2,4,3),
    ('Rezar o terço','21:00:00', 1.0, --13
    2.0, 30, 5.0,
    0, 6, 1, 1),
    ('Fazer leitura litúrgica', '7:00:00', 0.0, --14
    1.0, 30, 5.0,
    0, 6, 1, 1),
    ('Varrer a casa', '20:30:00', 5.5, --15
    1.0, 30, 2.0,
    0, 1, 9, 2),
    ('Lavar a louça do café da manhã', '7:00:00', 1.0, --16
    1.0, 15, 4.0,
    0, 2, 9, 1),
    ('Lavar a louça do almoço', '14:00:00', 1.0, --17
    1.0, 15, 4.0,
    0, 2, 9, 1),
    ('Lavar a louça do jantar', '21:30:00', 1.0, --18
    1.0, 15, 4.0,
    0, 2, 9, 1),
    ('Tomar café da manhã', '7:00:00', 0.0, --19
    0.0, 30, 5.0,
    0, 2, 8, 1),
    ('Almoçar', '13:00:00', 0.0, --20
    0.0, 30, 5.0,
    0, 2, 8, 1),
    ('Lanchar', '16:00:00', 0.0, --21
    0.0, 30, 5.0,
    0, 2, 8, 1),
    ('Jantar', '21:30:00', 0.0, --22
    0.0, 30, 5.0,
    0, 2, 8, 1),
    ('Faxinar', '20:00:00', 10.0, --23
    2.0, 60, 3.0,
    0, 1, 9, 1),
    --('Limpar o banheiro', '20:00:00', 8.0, --24
    --2.0, 60, 3.0,
    --0, 1, 9, 1),
    ('Limpar o vaso sanitário', '20:00:00', 8.0, --24
    2.0, 20, 3.0,
    0, 1, 9, 1),
    ('Limpar o boxe', '20:00:00', 8.0, --25
    2.0, 40, 3.0,
    0, 1, 9, 1),
    ('Limpar a pia', '20:00:00', 8.0, --25
    2.0, 30, 3.0,
    0, 1, 9, 1),
    ('Limpar a cozinha', '20:00:00', 8.0, --25
    2.0, 60, 3.0,
    0, 1, 9, 1),
    ('Ir ao hortifruti', '08:00:00', 5.0, --26
    2.0, 70, 3.0,
    0, 1, 8, 1),
    ('Cozinhar', '20:00:00', 7.0, --27
    5.0, 120, 5.0,
    0, 3, 8, 2),
    ('Tomar banho', '20:00:00', 4.0, --28
    1.0, 30, 5.0,
    0, 2, 9, 1);


    --name, scheduled_time, physical_energy_cost,
    --initial_mental_energy_cost, duration, initial_urgency,
    --importance, urgency_function, objective_id, mental_energy_cost_function

    -- INSERT SCHEDULES 
    INSERT INTO schedules (name, duration, auto_apply) VALUES
    ('Rotina Diária', 1, true),
    ('Rotina Semanal', 7, true),
    ('Rotina Mensal', 30, true);

    -- INSERT SCHEDULE_DAYS and SCHEDULE_DAYS_TASK_TEMPLATES

    --Rotina Diária
    INSERT INTO schedule_days (schedule_id, day) VALUES
    (1, 0);

    INSERT INTO schedule_days_task_templates (schedule_day_id, task_template_id) VALUES
    (1, 13), -- Rezar o terço
    (1, 14), -- Fazer leitura litúrgica
    (1, 15), -- Varrer a casa
    (1, 16), -- Lavar a louça do café da manhã
    (1, 17), -- Lavar a louça do almoço
    (1, 18), -- Lavar a louça do jantar
    (1, 19), -- Tomar café da manhã
    (1, 20), -- Almoçar
    (1, 21), -- Lanchar
    (1, 22); -- Jantar

    --Rotina Semanal
    INSERT INTO schedule_days (schedule_id, day) VALUES
    (2, 0), -- Monday
    (2, 1), -- Tuesday
    (2, 2), -- Wednesday
    (2, 3), -- Thursday
    (2, 4), -- Friday
    (2, 5), -- Saturday
    (2, 6), -- Sunday
    (2, null); -- For tasks not scheduled to a specific day

    INSERT INTO schedule_days_task_templates (schedule_day_id, task_template_id) VALUES
    --Segunda-feira
    (2, 1), -- trabalho manhã
    (2, 2), -- trabalho segunda
    (2, 10), -- Aula Compiladores
    --Terça-feira
    (3, 1), -- trabalho manhã
    (3, 4), -- trabalho terça
    (3, 11), -- Aula Pesquisa Operacional
    (3, 12), -- Aula Programação Científica
    (3, 8), -- Taekwondo
    --Quarta-feira
    (4, 1), -- trabalho manhã
    (4, 3), -- trabalho quarta
    (4, 10), -- Aula Compiladores
    --Quinta-feira
    (5, 1), -- trabalho manhã
    (5, 5), -- trabalho quinta
    (5, 11), -- Aula Pesquisa Operacional
    (5, 12), -- Aula Programação Científica
    --Sexta-feira
    (6, 6), -- trabalho sexta manhã
    (6, 7), -- trabalho sexta tarde
    (6, 8), -- Taekwondo
    (6, 9), -- Terapia
    -- Sem data específica
    (9, 23), -- Faxinar
    (9, 24), -- Limpar o banheiro
    (9, 25), -- Limpar a cozinha
    (9, 26), -- Ir ao hortifruti
    (9, 27);  -- Cozinhar

-- Selects para verificar os dados inseridos
SELECT s.name AS schedule_name, sd.day, tt.name AS task_name
FROM schedules s
JOIN schedule_days sd ON s.id = sd.schedule_id
JOIN schedule_days_task_templates sdt ON sd.id = sdt.schedule_day_id
JOIN task_templates tt ON sdt.task_template_id = tt.id
WHERE s.id = 2 -- Rotina Semanal
    and sd.day = 0 -- Segunda-feira
ORDER BY s.id, sd.day, tt.id;


