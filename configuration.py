class Configuration:
    def __init__(self, input_func, output_func):
        self.input_func = input_func
        self.output_func = output_func
    
    def input_read(self, prompt: str = "", feedback : bool = True, confirmation: bool = False) -> str:
        try:
            return self.input_func(prompt, feedback=feedback, confirmation=confirmation)
        except Exception as e:
            return self.input_func(prompt)

    def output_write(self, message: str):
        self.output_func(message)