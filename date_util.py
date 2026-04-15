from datetime import datetime, timedelta
import locale

DATE_SHORTCUTS = {
    "hoje": datetime.today(),
    "agora": datetime.now()
}

def parse_date(date_str: str) -> datetime.date:
    if date_str == '' or date_str == 'null':
        return None
    date = DATE_SHORTCUTS.get(date_str, None)
    if date is not None:
        return date.date().strftime("%d/%m/%Y")
    try:
        date = datetime.strptime(date_str, '%d/%m/%Y')
        if date is not None:
            return date
    except ValueError:
        print('Not pre-processed date, trying literal translation')
    try:
        date_str = substitute_month_name(date_str)
        locale.setlocale(locale.LC_TIME, 'pt_BR.UTF-8')
        date_numbers = date_str.split('de')
        for number in date_numbers:
            date_str = date_str.replace(number, str(str_to_number(number.strip())))
        return datetime.strptime(date_str, '%dde%mde%Y').date().strftime("%d/%m/%Y")
    except ValueError:
        print(f"Data inválida: {date_str}. Use o formato YYYY-MM-DD.")
        return None

def substitute_month_name(date_str: str) -> str:
    date_tokens = date_str.split()
    for i, token in enumerate(date_tokens):
        if token in MONTH_TO_NUMBER:
            date_tokens[i] = MONTH_TO_NUMBER[token]
            return ' '.join(date_tokens)
    return ' '.join(date_tokens)


def str_to_number(s: str) -> int | None:
    '''
    Converts a Portuguese number name string to an integer.
    works for integers from 0 to 999.999 
    '''
    try:
        nums = s.split(' e ')
        total = 0
        current = 0
        for num in nums:
            num = num.strip()
            try:                
                value = int(num)
            except ValueError:
                if num in NAME_TO_NUMBER.keys():
                    value = NAME_TO_NUMBER[num]
            if value is not None:
                if value == 1000:
                    if current == 0:
                        current = 1
                    current *= value
                else:
                    current += value
        total += current
        return total
    except ValueError:
        print(f"Valor inválido: {s}. Use um número inteiro.")
        return None

MONTH_TO_NUMBER = {
    'janeiro': '01',
    'fevereiro': '02',
    'março': '03',
    'abril': '04',
    'maio': '05',
    'junho': '06',
    'julho': '07',
    'agosto': '08',
    'setembro': '09',
    'outubro': '10',
    'novembro': '11',
    'dezembro': '12'
}

NAME_TO_NUMBER = {
    'zero': 0,
    'um': 1,
    'uma': 1,
    'dois': 2,
    'duas': 2,
    'três': 3,
    'quatro': 4,
    'cinco': 5,
    'seis': 6,
    'sete': 7,
    'oito': 8,
    'nove': 9,
    'dez': 10,
    'onze': 11,
    'doze': 12,
    'treze': 13,
    'quatorze': 14,
    'quinze': 15,
    'dezesseis': 16,
    'dezessete': 17,
    'dezoito': 18,
    'dezenove': 19,
    'vinte': 20,
    'trinta': 30,
    'quarenta': 40,
    'cinquenta': 50,
    'sessenta': 60,
    'setenta': 70,
    'oitenta': 80,
    'noventa': 90,
    'cem': 100,
    'cento': 100,
    'duzentos': 200,
    'trezentos': 300,
    'quatrocentos': 400,
    'quinhentos': 500,
    'seiscentos': 600,
    'setecentos': 700,
    'oitocentos': 800,
    'novecentos': 900,
    'mil': 1000
}

def parse_time(time_str: str) -> datetime.time:
    """
    Parses a time string into a datetime.time object. Supports formatted times (e.g., '14:30'),
    natural language shortcuts (e.g., 'agora'), and Portuguese natural language (e.g., 'vinte e dois e trinta').
    """
    if time_str == '' or time_str == 'null':
        return None

    if time_str.lower() == 'agora':
        return datetime.now().time()

    try:
        # Try parsing formatted time (e.g., '14:30')
        return datetime.strptime(time_str, '%H:%M').time()
    except ValueError:
        pass

    try:
        # Handle Portuguese natural language (e.g., 'vinte e dois e trinta')
        time_parts = time_str.split(' e ')
        hours = None
        minutes = None

        for part in time_parts:
            number = str_to_number(part.strip())
            if number is not None:
                if hours is None:
                    hours = number
                elif hours == 20 and number <= 9:  # Handle 'vinte e um', 'vinte e dois', etc.
                    hours += number
                else:
                    minutes = number

        if hours is not None and minutes is None:
            minutes = 0

        if hours is not None and minutes is not None:
            return datetime.strptime(f"{hours:02}:{minutes:02}", '%H:%M').time()
    except ValueError:
        pass

    print(f"Invalid time format: {time_str}. Use the format HH:MM or natural language like 'vinte e dois e trinta'.")
    return None

if __name__ == "__main__":
    print(parse_date("20 de agosto de 2024"))
    print(str_to_number("duzentos e cinquenta e seis"))
    print(parse_time("vinte e dois e trinta"))