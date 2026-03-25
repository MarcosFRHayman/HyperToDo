from configuration import Configuration
import consts

from fuzzywuzzy import fuzz
from typing import Callable
from traceback import print_exc


ACCEPTANCE_RATIO = consts.ACCEPTANCE_RATIO
configuration : Configuration = None

# The function given to the options should return a string with an operation notification, or empty if you want the loop to break
def createMenu(introduction: str | Callable, options: dict, prologue="", intro_arg=None, option_arg=None, option_func_arg=None, secondary_options: dict[str, str] = None):
    loop = True
    notification = ""
    while loop:
        if isinstance(introduction, Callable):
            intro_text = introduction() if intro_arg is None else introduction(intro_arg)
        else:
            intro_text = introduction
        if notification != "":
            print("\n** " + notification + "\n")
        print(intro_text + "\n")
        keys = list(options.keys())
        for i, option in enumerate(keys):
            if isinstance(option, Callable):
                print(f"{i+1}. {option() if option_arg is None else option(option_arg)}")
            else:
                print(f"{i+1}. {option}")
        number_selection = [str(i) for i in range(1, len(keys)+1)]
        options_keys = keys + number_selection
        selection = select_from_options(options_keys, secondary_options=secondary_options)
        if selection in keys:
            notification = options[selection]()
            loop = notification != None and notification != ""
        else:
            try:
                int_sel = int(selection.strip())
                notification = options[keys[int_sel-1]]() if option_func_arg is None else options[keys[int_sel-1]](option_func_arg)
                loop = notification != None and notification != ""
            except Exception as e:
                print_exc()
                configuration.output_write("Couldn't find option, try again")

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