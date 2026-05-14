--BACKUP Schema

CREATE TABLE tasks (
    id INTEGER CONSTRAINT pk_tasks PRIMARY KEY ASC AUTOINCREMENT,
    name TEXT NOT NULL,
    scheduled_date DATE,
    scheduled_time TEXT, 
    physical_energy_cost float not null default 0.0, 
    initial_mental_energy_cost float not null default 0.0, 
    current_mental_energy_cost float not null default 0.0, 
    duration int not null default 0.0, 
    initial_urgency float not null default 0.0, 
    current_urgency float not null default 0.0, 
    completed_on date_time, 
    started_on date_time, 
    urgency_function constraint fk_task_urgency_function references functions, 
    objective_id constraint fk_task_objective  references objectives, 
    importance_function constraint fk_task_importance_function references functions, 
    importance integer not null default 0, datetime created_date);

CREATE TABLE sqlite_sequence(name,seq);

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
name text not null);

CREATE TABLE alarms (
 id integer constraint pk_alarm primary key autoincrement,
 sound text not null,
 date string not null,
 time string not null,
 repetition integer);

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
INSERT INTO functions (x1, x2, x3, x4, log, exp, const, name) VALUES
(1,0,0,0,0,0,0,'linear'),
(0,1,0,0,0,0,0,'quadratic'),
(0,0,1,0,0,0,0,'cubic'),
(0,0,0,0,1,0,0,'logarithmic'),
(0,0,0,0,0,1,0,'exponential');

--TASK TEMPLATES
INSERT INTO task_templates (name, scheduled_time, physical_energy_cost, initial_mental_energy_cost, duration, initial_urgency, importance, urgency_function, objective_id, mental_energy_cost_function) VALUES
('trabalho manhã','7:00:00',0.0,2.0,120,5.0,0,2,5,1),
('trabalho segunda','11:00:00',0.0,6.0,360,5.0,0,3,5,1),
('trabalho quarta','11:00:00',0.0,6.0,360,5.0,0,3,5,1),
('trabalho terça','14:00:00',0.0,5.0,300,5.0,0,3,5,1),
('trabalho quinta','14:00:00',0.0,5.0,300,5.0,0,3,5,1),
('trabalho sexta manhã','7:00:00',0.0,5.0,300,5.0,0,3,5,1),
('trabalho sexta tarde','13:00:00',0.0,5.0,300,5.0,0,2,5,1),
('Taekwondo','19:00:00',12.0,0.0,150,2.0,0,1,3,1),
('Terapia','10:30:00',3.0,2.0,60,7.0,0,2,3,1),
('Aula Compiladores','9:00:00',3.0,4.0,120,7.0,0,2,4,3),
('Aula Pesquisa Operacional','9:00:00',3.0,4.0,120,7.0,0,2,4,3),
('Aula Programação Científica','11:00:00',3.0,4.0,120,7.0,0,2,4,3);
