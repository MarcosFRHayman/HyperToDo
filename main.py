import audio
import consts
import repository
from configuration import Configuration
import menuManager
from util import function_queue
import util
from planner import get_mental_and_physical_budget, get_tasks_to_do, get_time_constraint
from date_util import parse_date, parse_time
from datetime import datetime

from fuzzywuzzy import fuzz
from vosk import SetLogLevel
import argparse

OPTIONS = consts.OPTIONS
ACCEPTANCE_RATIO = consts.ACCEPTANCE_RATIO
TASK_OPTIONS = consts.TASK_OPTIONS
SECONDARY_MAIN_OPTIONS = consts.SECONDARY_MAIN_OPTIONS
TASK_COLUMN_OPTIONS = consts.TASK_COLUMN_OPTIONS

configuration = Configuration(input_func=audio.audio_input, output_func=audio.cria_audio) 
menuManager.configuration = configuration
util.configuration = configuration

global_holder = {
    "exit_program": False
}

def main():
    parser = argparse.ArgumentParser(description="Hyper To Do CLI")
    parser.add_argument("--text", action="store_true", default=True, help="Start with text interface")
    args = parser.parse_args()

    start_as_text = args.text

    if start_as_text:
        set_text_interface()

    while not global_holder["exit_program"]:
        if not start_as_text:
            audio_input = configuration.input_read()
            computador_ratio = fuzz.partial_ratio('computador', audio_input)
        else:
            computador_ratio = 100
            start_as_text = False
        if (computador_ratio > ACCEPTANCE_RATIO):
            configuration.output_write('Sim')
            print('Aguardando comando')
            menuManager.createMenu("Menu Principal", options=
                {"cancelar": cancel_menu_action,
                    "pare": stop_menu_action,
                    "tarefa": tasks_menu,
                    "template": task_template_menu,
                    "agenda": schedule_menu,
                    "configurar": configuration_menu,
                    "registrar tarefa": lambda: function_queue([register_task_menu_action, tasks_menu]),
                    "listar tarefas": lambda: function_queue([list_tasks_menu_action, tasks_menu]),
                    "ver tarefa": lambda: function_queue([view_task_menu_action, tasks_menu]),
                    "editar tarefa": lambda: function_queue([edit_task_menu_action, tasks_menu]),
                    "planejar tarefas": lambda: function_queue([plan_task_menu_action, tasks_menu]),
                    "excluir tarefa": lambda: function_queue([delete_task_menu_action, tasks_menu]),
                    "concluir tarefa": lambda: function_queue([mark_task_as_completed_menu_action, tasks_menu]),
                    "iniciar tarefa": lambda: function_queue([mark_task_as_started_menu_action, tasks_menu]),
                    "criar tarefa baseada em template": lambda: function_queue([create_task_based_on_template_menu_action, tasks_menu]),
                    "configurar reconhecimento de voz":  voice_recognition_menu,
                    "configurar tipo de interface": interface_type_menu,
                    "criar template de tarefa": lambda: function_queue([create_task_template_menu, task_template_menu]),
                    "listar templates de tarefa":  lambda: function_queue([list_task_templates_menu, task_template_menu]),
                    "ver template de tarefa": lambda: function_queue([get_task_template_menu, task_template_menu]),
                    "editar template de tarefa": lambda: function_queue([edit_task_template_menu, task_template_menu]),
                    "deletar template de tarefa": lambda: function_queue([delete_task_template_menu_action, task_template_menu])
                    },
                    secondary_options=SECONDARY_MAIN_OPTIONS)

def cancel_menu_action():
    return 'Voltando ao modo de espera'

def stop_menu_action():
    configuration.output_write('Encerrando programa')
    global_holder["exit_program"] = True
    return None

def tasks_menu():
    menuManager.createMenu("O que deseja fazer com as tarefas?", options={
        'registrar': register_task_menu_action,
        'listar': list_tasks_menu_action,
        'ver': view_task_menu_action,
        'editar': edit_task_menu_action,
        'planejar': plan_task_menu_action,
        'criar baseada em template': create_task_based_on_template_menu_action,
        'excluir': delete_task_menu_action,
        'concluir': mark_task_as_completed_menu_action,
        'iniciar': mark_task_as_started_menu_action,
        'sair': lambda: configuration.output_write("Saindo")
    })
    return 'Voltando ao menu principal'

def register_task_menu_action():
    print('Criando tarefa')
    task = {}
    task['name'] = configuration.input_read('Nome da tarefa', feedback=True)
    task['scheduled_date'] = parse_date(configuration.input_read('Data Prazo', feedback=True))
    task['scheduled_time'] = parse_time(configuration.input_read('Horário Prazo', feedback=True))
    task['physical_energy_cost'] = int(configuration.input_read('Custo de energia física', feedback=True))
    task['initial_mental_energy_cost'] = int(configuration.input_read('Custo inicial de energia mental', feedback=True))
    task['duration'] = int(configuration.input_read('Duração (minutos)', feedback=True))
    task['initial_urgency'] = int(configuration.input_read('Urgência inicial', feedback=True))
    task['urgency_function'] = repository.get_function_by_name(configuration.input_read('Função de urgência', feedback=True))
    task['importance_function'] = repository.get_function_by_name(configuration.input_read('Função de importância', feedback=True))
    task['importance'] = int(configuration.input_read('Importância', feedback=True))
    task['objective_id'] = repository.get_objective_id_by_name(configuration.input_read('Nome do objetivo relacionado', feedback=True))
    print(task)
    repository.insert_task(task)
    return 'Tarefa criada'

def list_tasks_menu_action():
    print('Listando tarefas')
    tasks = repository.select_all_tasks()
    for task in tasks:
        configuration.output_write(dict(task)["name"])
    return 'Tarefas listadas'

def view_task_menu_action():
    print('Ver tarefa')
    name = configuration.input_read('Nome da tarefa', feedback=True)
    task = repository.select_task_by_name(name)
    if task is not None:
        print_task(task)
        return 'Tarefa exibida'
    else:
        configuration.output_write('Tarefa não encontrada')
        return 'Tarefa não encontrada'

def print_task(task):
    configuration.output_write(f'''Tarefa: {task['name']},
                                Data Prazo: {task['scheduled_date']},
                                Horário Prazo: {task['scheduled_time']},
                                Custo de energia física: {task['physical_energy_cost']},
                                Custo inicial de energia mental: {task['initial_mental_energy_cost']},
                                Duração: {task['duration']} minutos,
                                Urgência inicial: {task['initial_urgency']},
                                Função de urgência: {task['urgency_function']},
                                Função de importância: {task['importance_function']},
                                Importância: {task['importance']},
                                Objetivo relacionado: {repository.get_objective_name_by_id(task['objective_id'])} 
                                ''')

def print_task_template(template):
    configuration.output_write(f'''Template: {template['name']},
                                Data Prazo: {template['scheduled_date']},
                                Horário Prazo: {template['scheduled_time']},
                                Custo de energia física: {template['physical_energy_cost']},
                                Custo inicial de energia mental: {template['initial_mental_energy_cost']},
                                Duração: {template['duration']} minutos,
                                Urgência inicial: {template['initial_urgency']},
                                Função de urgência: {template['urgency_function']},
                                Função de importância: {template['importance_function']},
                                Importância: {template['importance']},
                                Objetivo relacionado: {repository.get_objective_name_by_id(template['objective_id'])} 
                                ''')


def edit_task_menu_action():
    name = configuration.input_read('Nome da tarefa', feedback=True)
    bd_task = repository.select_task_by_name(name)
    print_task(bd_task)
    print(bd_task["objective_id"])
    task = dict(bd_task)
    #task["objective_id"] = int(bd_task["objective_id"]) if bd_task["objective_id"] is not None else None
    if task is not None:
        print_task(task)
        column_name = configuration.input_read('Coluna a editar', feedback=True)
        at_least_one_column_ratio = False
        for column in TASK_COLUMN_OPTIONS:
            column_ratio = fuzz.partial_ratio(column, column_name)
            if column_ratio > ACCEPTANCE_RATIO:
                at_least_one_column_ratio = True
                return edit_task_column(task, column)
        
        if at_least_one_column_ratio == False:
            confirmation = configuration.input_read('Coluna não reconhecida, deseja editar todas as colunas? (sim/não)', feedback=True)
            if confirmation.lower() == 'sim':
                task['name'] = configuration.input_read('Novo nome da tarefa', feedback=True)
                task['scheduled_date'] = parse_date(configuration.input_read('Data Prazo', feedback=True))
                task['scheduled_time'] = parse_time(configuration.input_read('Horário Prazo', feedback=True))
                task['physical_energy_cost'] = int(configuration.input_read('Custo de energia física', feedback=True))
                task['initial_mental_energy_cost'] = int(configuration.input_read('Custo inicial de energia mental', feedback=True))
                task['duration'] = int(configuration.input_read('Duração (minutos)', feedback=True))
                task['initial_urgency'] = int(configuration.input_read('Urgência inicial', feedback=True))
                task['urgency_function'] = repository.get_function_by_name(configuration.input_read('Função de urgência', feedback=True))
                task['importance_function'] = repository.get_function_by_name(configuration.input_read('Função de importância', feedback=True))
                task['importance'] = int(configuration.input_read('Importância', feedback=True))
                task['objective_id'] = repository.get_objective_id_by_name(configuration.input_read('Nome do objetivo relacionado', feedback=True))
        repository.update_task(task)
        return 'Tarefa editada'
    else:
        configuration.output_write('Tarefa não encontrada')
        return 'Tarefa não encontrada'

INT_CONVERTION_TASK_COLUMNS = ['custo de energia física', 'custo inicial de energia mental', 'duração', 'urgência inicial', 'importância']
FUNCTION_TASK_COLUMNS = ['função de urgência', 'função de importância']
TASK_COLUMN_NAME_TRANSLATION_MAP = {
    'nome': 'name',
    'data de prazo': 'scheduled_date',
    'horário de prazo': 'scheduled_time',
    'custo de energia física': 'physical_energy_cost',
    'custo inicial de energia mental': 'initial_mental_energy_cost',
    'duração': 'duration',
    'urgência inicial': 'initial_urgency',
    'função de urgência': 'urgency_function',
    'função de importância': 'importance_function',
    'importância': 'importance',
    'objetivo relacionado': 'objective_id'
}

def edit_task_column(task, column):
    if column == 'nome':
        task['name'] = configuration.input_read('Novo nome da tarefa', feedback=True)
    if column in INT_CONVERTION_TASK_COLUMNS:
        value = configuration.input_read(f'Novo valor para {column}', feedback=True)
        while not value.isdigit():
            configuration.output_write('Valor inválido, por favor insira um número inteiro')
            value = configuration.input_read(f'Novo valor para {column}', feedback=True)
        task[TASK_COLUMN_NAME_TRANSLATION_MAP[column]] = int(value)
    elif column in FUNCTION_TASK_COLUMNS:
        task[TASK_COLUMN_NAME_TRANSLATION_MAP[column]] = repository.get_function_by_name(configuration.input_read(f'Função para {column}', feedback=True))
    elif column == 'data de prazo':
        task['scheduled_date'] = parse_date(configuration.input_read('Data Prazo', feedback=True))
    elif column == 'horário de prazo':
        task['scheduled_time'] = parse_time(configuration.input_read('Horário Prazo', feedback=True))
    elif column == 'objetivo relacionado':
        task['objective_id'] = repository.get_objective_id_by_name(configuration.input_read('Nome do objetivo relacionado', feedback=True))
    repository.update_task(task)
    return 'Tarefa editada'

def plan_task_menu_action():
    tasks = repository.select_tasks_for_today_or_not_scheduled_with_importance()
    for task in tasks:
        configuration.output_write(f"Tarefa: {task['name']}, duração: {task['duration']} min, físico: {task['physical_energy_cost']}, mental: {task['initial_mental_energy_cost']}")
    available_time = get_time_constraint()
    available_mental_energy, available_physical_energy = get_mental_and_physical_budget()
    (optimized_tasks, discarded_tasks) = get_tasks_to_do(tasks, available_mental_energy, available_physical_energy, available_time)
    for optimized_task in optimized_tasks:
        task = optimized_task["task"]
        configuration.output_write(f"Tarefa: {task['name']}, prioridade: {optimized_task['priority']}, duração: {task['duration']} min, físico: {task['physical_energy_cost']}, mental: {task['initial_mental_energy_cost']}")
    print("\n\nTarefas descartadas:\n")
    for discarded_task in discarded_tasks:
        task = discarded_task["task"]
        configuration.output_write(f"Tarefa: {task['name']}, prioridade: {optimized_task['priority']}, duração: {task['duration']} min, físico: {task['physical_energy_cost']}, mental: {task['initial_mental_energy_cost']}")
    task_ids = [optimized_task['task']['id'] for optimized_task in optimized_tasks]
    plan_id = repository.persist_daily_plan(task_ids)
    if plan_id is not None:
        configuration.output_write(f"Plano salvo com id: {plan_id}")
    else:
        configuration.output_write('Erro ao salvar plano')
    return 'Tarefas planejadas'

def create_task_based_on_template_menu_action():
    name = configuration.input_read('Nome do template\n', feedback=True)
    template = repository.get_task_template_by_name(name)
    if template:
        success = repository.generate_task_based_on_template(template['id'])
        if success:
            return 'Tarefa criada com base no template'
        else:
            return 'Erro ao criar tarefa com base no template'
    else:
        return 'Template não encontrado'

def delete_task_menu_action():
    name = configuration.input_read('Nome da tarefa a ser excluída\n', feedback=True)
    success = repository.delete_task_by_name(name)
    if success:
        return 'Tarefa excluída com sucesso'
    else:
        return 'Erro ao excluir tarefa'

def mark_task_as_completed_menu_action():
    name = configuration.input_read('Nome da tarefa a ser marcada como feita\n', feedback=True)
    task = repository.select_task_by_name_for_today_or_not_scheduled(name)
    if task:
        time_input = configuration.input_read('Quando a tarefa foi concluída? (formato HH:MM ou natural)\n', feedback=True)
        completed_time = parse_time(time_input) or datetime.now().time()
        timestamp = datetime.combine(datetime.now().date(), completed_time).strftime('%Y-%m-%d %H:%M:%S')
        success = repository.mark_task_as_completed(task['id'], timestamp)
        if success:
            return 'Tarefa marcada como feita'
    else:
        return 'Tarefa não encontrada'

def mark_task_as_started_menu_action():
    name = configuration.input_read('Nome da tarefa a ser marcada como em andamento\n', feedback=True)
    task = repository.select_task_by_name_for_today_or_not_scheduled(name)
    if task:
        time_input = configuration.input_read('Quando a tarefa foi iniciada? (formato HH:MM ou natural)\n', feedback=True)
        started_time = parse_time(time_input) or datetime.now().time()
        timestamp = datetime.combine(datetime.now().date(), started_time).strftime('%Y-%m-%d %H:%M:%S')
        success = repository.mark_task_as_started(task['id'], timestamp)
        if success:
            return 'Tarefa marcada como em andamento'
    else:
        return 'Tarefa não encontrada'

def configuration_menu():
    menuManager.createMenu("Configurações", options={
        "Reconhecimento de voz": voice_recognition_menu,
        "Tipo de interface": interface_type_menu
    })

def voice_recognition_menu():
    menuManager.createMenu("Configurações de reconhecimento de voz", options={
        "Vosk": set_audio_as_vosk,
        "Google": set_audio_as_google
    })

def task_template_menu():
    menuManager.createMenu("Templates de Tarefas", options={
        "registrar": create_task_template_menu,
        "listar": list_task_templates_menu,
        "ver": get_task_template_menu,
        "editar": edit_task_template_menu,
        "deletar": delete_task_template_menu_action
    })

def create_task_template_menu():
    print('Criando template de tarefa')
    template = {}
    template['name'] = configuration.input_read('Nome do template', feedback=True)
    template['scheduled_date'] = parse_date(configuration.input_read('Data Prazo', feedback=True))
    template['scheduled_time'] = parse_time(configuration.input_read('Horário Prazo', feedback=True))
    template['physical_energy_cost'] = int(configuration.input_read('Custo de energia física', feedback=True))
    template['initial_mental_energy_cost'] = int(configuration.input_read('Custo inicial de energia mental', feedback=True))
    template['duration'] = int(configuration.input_read('Duração (minutos)', feedback=True))
    template['initial_urgency'] = int(configuration.input_read('Urgência inicial', feedback=True))
    template['urgency_function'] = repository.get_function_by_name(configuration.input_read('Função de urgência', feedback=True))
    template['importance_function'] = repository.get_function_by_name(configuration.input_read('Função de importância', feedback=True))
    template['importance'] = int(configuration.input_read('Importância', feedback=True))
    template['objective_id'] = repository.get_objective_id_by_name(configuration.input_read('Nome do objetivo relacionado', feedback=True))
    repository.insert_task_template(template)
    return 'Template criado'

def list_task_templates_menu():
    print('Listando templates de tarefas')
    templates = repository.select_all_task_templates()
    for template in templates:
        configuration.output_write(f"Template: {template['name']}")
    return 'Templates listados'

def get_task_template_menu():
    name = configuration.input_read('Nome do template', feedback=True)
    template = repository.get_task_template_by_name(name)
    if template is not None:
        configuration.output_write(f'''Template: {template['name']},
                                    Data Prazo: {template['scheduled_date']},
                                    Horário Prazo: {template['scheduled_time']},
                                    Custo de energia física: {template['physical_energy_cost']},
                                    Custo inicial de energia mental: {template['initial_mental_energy_cost']},
                                    Duração: {template['duration']} minutos,
                                    Urgência inicial: {template['initial_urgency']},
                                    Função de urgência: {template['urgency_function']},
                                    Função de importância: {template['importance_function']},
                                    Importância: {template['importance']},
                                    Objetivo relacionado: {repository.get_objective_name_by_id(template['objective_id'])} 
                                    ''')
        return 'Template exibido'
    else:
        configuration.output_write('Template não encontrado')
        return 'Template não encontrado'

def edit_task_template_menu():
    name = configuration.input_read('Nome do template', feedback=True)
    template = repository.get_task_template_by_name(name)
    template = dict(template)
    if template is not None:
        print_task_template(template)
        column_name = configuration.input_read('Coluna a editar', feedback=True)
        at_least_one_column_ratio = False
        for column in TASK_COLUMN_OPTIONS:
            column_ratio = fuzz.partial_ratio(column, column_name)
            if column_ratio > ACCEPTANCE_RATIO:
                at_least_one_column_ratio = True
                return edit_task_template_column(template, column)
        
        if at_least_one_column_ratio == False:
            confirmation = configuration.input_read('Coluna não reconhecida, deseja editar todas as colunas? (sim/não)', feedback=True)
            if confirmation.lower() == 'sim':
                template['name'] = configuration.input_read('Novo nome do template', feedback=True)
                template['scheduled_date'] = parse_date(configuration.input_read('Data Prazo', feedback=True))
                template['scheduled_time'] = parse_time(configuration.input_read('Horário Prazo', feedback=True))
                template['physical_energy_cost'] = int(configuration.input_read('Custo de energia física', feedback=True))
                template['initial_mental_energy_cost'] = int(configuration.input_read('Custo inicial de energia mental', feedback=True))
                template['duration'] = int(configuration.input_read('Duração (minutos)', feedback=True))
                template['initial_urgency'] = int(configuration.input_read('Urgência inicial', feedback=True))
                template['urgency_function'] = repository.get_function_by_name(configuration.input_read('Função de urgência', feedback=True))
                template['importance_function'] = repository.get_function_by_name(configuration.input_read('Função de importância', feedback=True))
                template['importance'] = int(configuration.input_read('Importância', feedback=True))
                template['objective_id'] = repository.get_objective_id_by_name(configuration.input_read('Nome do objetivo relacionado', feedback=True))
        repository.update_task_template(template)
        return 'Template editado'
    else:
        configuration.output_write('Template não encontrado')
        return 'Template não encontrado'

def edit_task_template_column(template, column):
    if column == 'nome':
        template['name'] = configuration.input_read('Novo nome do template', feedback=True)
    if column in INT_CONVERTION_TASK_COLUMNS:
        value = configuration.input_read(f'Novo valor para {column}', feedback=True)
        while not value.isdigit():
            configuration.output_write('Valor inválido, por favor insira um número inteiro')
            value = configuration.input_read(f'Novo valor para {column}', feedback=True)
        template[TASK_COLUMN_NAME_TRANSLATION_MAP[column]] = int(value)
    elif column in FUNCTION_TASK_COLUMNS:
        template[TASK_COLUMN_NAME_TRANSLATION_MAP[column]] = repository.get_function_by_name(configuration.input_read(f'Função para {column}', feedback=True))
    elif column == 'horário de prazo':
        template['scheduled_time'] = parse_time(configuration.input_read('Horário Prazo', feedback=True))
    elif column == 'objetivo relacionado':
        template['objective_id'] = repository.get_objective_id_by_name(configuration.input_read('Nome do objetivo relacionado', feedback=True))
    return 'Template editado'

def delete_task_template_menu_action():
    name = configuration.input_read('Nome do template a ser excluído\n', feedback=True)
    success = repository.delete_task_template_by_name(name)
    if success:
        return 'Template excluído com sucesso'
    else:
        return 'Erro ao excluir template'

def set_audio_as_vosk():
    audio.recognize_configuration = lambda microphone, audio: microphone.recognize_vosk(audio)

def set_audio_as_google():
    audio.recognize_configuration = lambda microphone, audio: microphone.recognize_google(audio, language='pt-BR')

def interface_type_menu():
    menuManager.createMenu("Configurações de interface", options={
        "áudio": set_audio_interface,
        "escrita": set_text_interface
    })

def set_audio_interface():
    setattr(configuration, 'output_func', audio.cria_audio)
    setattr(configuration, 'input_func', audio.audio_input)

def set_text_interface():
    setattr(configuration, 'output_func', print)
    setattr(configuration, 'input_func', lambda prompt, feedback=True: input(prompt))

def schedule_menu():
    menuManager.createMenu("Agenda", options={
        "Listar rotinas": list_schedules_menu_action,
        "Aplicar rotina": apply_schedule_menu_action,
        "Sair": lambda: configuration.output_write('Saindo')
    })
    return 'Voltando ao menu principal'

def list_schedules_menu_action():
    schedules = repository.list_schedules()
    for schedule in schedules:
        configuration.output_write(f"Id: {schedule['id']}, Nome: {schedule['name']}, duração: {schedule['duration']} dias")
    return 'Rotinas listadas'

def apply_schedule_menu_action():
    schedule_id = configuration.input_read('Id da rotina a ser aplicada\n', feedback=True)
    day_modifier = configuration.input_read('Quantos dias a partir de hoje deseja aplicar a rotina? (0 para hoje, 1 para amanhã, etc)\n', feedback=True)
    success = repository.apply_schedule(schedule_id, day_modifier=int(day_modifier))
    if success:
        return 'Rotina aplicada com sucesso'
    else:
        return 'Erro ao aplicar rotina'

if __name__ == "__main__":
    SetLogLevel(-1)
    main()