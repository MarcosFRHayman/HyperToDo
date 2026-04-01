import audio
import consts
import repository
from configuration import Configuration
import menuManager
from util import function_queue
import util
from planner import get_tasks_to_do
from date_util import parse_date

from fuzzywuzzy import fuzz
from vosk import SetLogLevel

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

available_time = 960 # 8 hours
available_physical_energy = 30
available_mental_energy = 30

def main():
    start_as_text = True
    if start_as_text:
        set_text_interface()
    while True:
        if not start_as_text:
            audio_input = configuration.input_read()
            computador_ratio = fuzz.partial_ratio('computador', audio_input)
        else:
            computador_ratio = 100
            start_as_text = False
        if (computador_ratio > ACCEPTANCE_RATIO):
            configuration.output_write('Sim')
            while not global_holder["exit_program"]:
                print('Aguardando comando')
                menuManager.createMenu("Menu Principal", options=
                    {"cancelar": cancel_menu_action,
                      "pare": stop_menu_action,
                      "tarefa": tasks_menu,
                      "configurar": configuration_menu,
                      "registrar tarefa": lambda: function_queue([register_task_menu_action, tasks_menu]),
                      "listar tarefas": lambda: function_queue([list_tasks_menu_action, tasks_menu]),
                      "ver tarefa": lambda: function_queue([view_task_menu_action, tasks_menu]),
                      "editar tarefa": lambda: function_queue([edit_task_menu_action, tasks_menu]),
                      "planejar tarefas": lambda: function_queue([plan_task_menu_action, tasks_menu]),
                      "criar tarefa baseada em template": lambda: function_queue([create_task_based_on_template_menu_action, tasks_menu]),
                      "configurar reconhecimento de voz":  voice_recognition_menu,
                      "configurar tipo de interface": interface_type_menu,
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
        'sair': lambda: configuration.output_write('Voltando ao menu principal')
    })

def register_task_menu_action():
    print('Criando tarefa')
    task = {}
    task['name'] = configuration.input_read('Nome da tarefa', feedback=True)
    task['scheduled_date'] = parse_date(configuration.input_read('Data Prazo', feedback=True))
    task['scheduled_time'] = configuration.input_read('Horário Prazo', feedback=True)
    task['physical_energy_cost'] = int(configuration.input_read('Custo de energia física', feedback=True))
    task['initial_mental_energy_cost'] = int(configuration.input_read('Custo inicial de energia mental', feedback=True))
    task['duration'] = int(configuration.input_read('Duração (minutos)', feedback=True))
    task['initial_urgency'] = int(configuration.input_read('Urgência inicial', feedback=True))
    task['urgency_function'] = repository.get_function_by_name(configuration.input_read('Função de urgência', feedback=True))
    task['importance_function'] = repository.get_function_by_name(configuration.input_read('Função de importância', feedback=True))
    task['importance'] = int(configuration.input_read('Importância', feedback=True))
    task['objective_id'] = repository.get_objective_id_by_name(configuration.input_read('Nome do objetivo relacionado', feedback=True))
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


def edit_task_menu_action():
    name = configuration.input_read('Nome da tarefa', feedback=True)
    task = repository.select_task_by_name(name)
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
                task['scheduled_time'] = configuration.input_read('Horário Prazo', feedback=True)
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

def edit_task_column(task, column):
    if column == 'nome':
        task['name'] = configuration.input_read('Novo nome da tarefa', feedback=True)
    elif column == 'data de prazo':
        task['scheduled_date'] = parse_date(configuration.input_read('Data Prazo', feedback=True))
    elif column == 'horário de prazo':
        task['scheduled_time'] = configuration.input_read('Horário Prazo', feedback=True)
    elif column == 'custo de energia física':
        task['physical_energy_cost'] = int(configuration.input_read('Custo de energia física', feedback=True))
    elif column == 'custo inicial de energia mental':
        task['initial_mental_energy_cost'] = int(configuration.input_read('Custo inicial de energia mental', feedback=True))
    elif column == 'duração':
        task['duration'] = int(configuration.input_read('Duração (minutos)', feedback=True))
    elif column == 'urgência inicial':
        task['initial_urgency'] = int(configuration.input_read('Urgência inicial', feedback=True))
    elif column == 'função de urgência':
        task['urgency_function'] = repository.get_function_by_name(configuration.input_read('Função de urgência', feedback=True))
    elif column == 'função de importância':
        task['importance_function'] = repository.get_function_by_name(configuration.input_read('Função de importância', feedback=True))
    elif column == 'importância':
        task['importance'] = int(configuration.input_read('Importância', feedback=True))
    elif column == 'objetivo relacionado':
        task['objective_id'] = repository.get_objective_id_by_name(configuration.input_read('Nome do objetivo relacionado', feedback=True))
    return 'Tarefa editada'

def plan_task_menu_action():
    tasks = repository.select_tasks_for_today_or_not_scheduled_with_importance()
    for task in tasks:
        configuration.output_write(f"Tarefa: {task['name']}, duração: {task['duration']} min, físico: {task['physical_energy_cost']}, mental: {task['initial_mental_energy_cost']}")
    optimized_tasks = get_tasks_to_do(tasks, available_mental_energy, available_physical_energy, available_time)
    for optimized_task in optimized_tasks:
        task = optimized_task["task"]
        configuration.output_write(f"Tarefa: {task['name']}, prioridade: {optimized_task['priority']}, duração: {task['duration']} min, físico: {task['physical_energy_cost']}, mental: {task['initial_mental_energy_cost']}")

def create_task_based_on_template_menu_action():
    name = configuration.input_read('Nome do template\n', feedback=True)
    template = repository.get_task_template_by_name(name)
    if template:
        success = repository.generate_task_based_on_template(template['id'])
        if success:
            configuration.output_write('Tarefa criada com base no template')
        else:
            configuration.output_write('Erro ao criar tarefa com base no template')
    else:
        configuration.output_write('Template não encontrado')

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

if __name__ == "__main__":
    SetLogLevel(-1)
    main()