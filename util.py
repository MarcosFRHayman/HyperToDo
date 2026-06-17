from typing import Callable
from fuzzywuzzy import fuzz
from consts import ACCEPTANCE_RATIO

from configuration import Configuration

configuration : Configuration = None

def function_queue(list: list[Callable]):
    for func in list:
        returned = func()
    return returned


def select_from_options(options: list[str], secondary_options: dict[str, str] = None):
    while True:
        command = configuration.input_read(feedback=False)
        # Erros de interpretação comuns são mapeados para as opções corretas
        if (secondary_options is not None and command in secondary_options.keys()):
            command = secondary_options[command]
        # Utiliza fuzzy matching para selecionar a opção mais provável
        options_ratios = [fuzz.partial_ratio(option, command) for option in options]
        print(options_ratios)
        max_ratio = max(options_ratios)
        if max_ratio > ACCEPTANCE_RATIO:
            selected_option = options[options_ratios.index(max_ratio)]
            configuration.output_write(selected_option)
            return selected_option
        print('Comando não reconhecido')
        configuration.output_write('Comando não reconhecido')

def sqliteRow_to_dict(row):
    """Converts a sqlite3.Row to a regular dictionary."""
    return dict(row)