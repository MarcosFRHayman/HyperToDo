import audio
import consts
import repository
from configuration import Configuration
import menuManager
from util import function_queue
from planner import calculate_optimal_combination_of_tasks

from fuzzywuzzy import fuzz
from vosk import SetLogLevel

OPTIONS = consts.OPTIONS
ACCEPTANCE_RATIO = consts.ACCEPTANCE_RATIO
TASK_OPTIONS = consts.TASK_OPTIONS
SECONDARY_MAIN_OPTIONS = consts.SECONDARY_MAIN_OPTIONS

configuration = Configuration(input_func=audio.audio_input, output_func=audio.cria_audio) 
menuManager.configuration = configuration

global_holder = {
    "exit_program": False
}

def main():
    set_text_interface()
    while True:
        audio_input = configuration.input_read()
        computador_ratio = fuzz.partial_ratio('computador', audio_input)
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
        'sair': lambda: configuration.output_write('Voltando ao menu principal')
    })

def register_task_menu_action():
    print('Criando tarefa')
    task = {}
    task['name'] = configuration.input_read('Nome da tarefa', feedback=True)
    task['scheduled_date'] = configuration.input_read('Data Prazo', feedback=True)
    task['scheduled_time'] = configuration.input_read('Horário Prazo', feedback=True)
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
        configuration.output_write(f"Tarefa: {task['name']}, Alarme: {'Sim' if task['alarm'] else 'Não'}, Data Prazo: {task['scheduled_date']}, Horário Prazo: {task['scheduled_time']}")
        return 'Tarefa exibida'
    else:
        configuration.output_write('Tarefa não encontrada')
        return 'Tarefa não encontrada'

def edit_task_menu_action():
    print('Editando tarefa')
    name = configuration.input_read('Nome da tarefa', feedback=True)
    task = repository.select_task_by_name(name)
    if task is not None:
        task['name'] = configuration.input_read('Novo nome da tarefa', feedback=True)
        task['alarm'] = configuration.input_read('Alarme?', feedback=True)
        task['scheduled_date'] = configuration.input_read('Data Prazo', feedback=True)
        task['scheduled_time'] = configuration.input_read('Horário Prazo', feedback=True)
        repository.update_task(task)
        return 'Tarefa editada'
    else:
        configuration.output_write('Tarefa não encontrada')
        return 'Tarefa não encontrada'

def plan_task_menu_action():
    tasks = repository.select_tasks_for_today_or_not_scheduled_with_importance()
    optimized_tasks = calculate_optimal_combination_of_tasks(tasks, 10, 10, 300)
    for task in optimized_tasks:
        print(task)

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