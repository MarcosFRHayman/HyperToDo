import speech_recognition as sr
import pyttsx3


recognize_configuration = lambda microphone, audio: microphone.recognize_vosk(audio)

#for index, name in enumerate(sr.Microphone.list_microphone_names()):
#    print(f"{index} \"{name}\"")
#mic_index = int(input("Enter microphone index: "))
mic_index = 0

def cria_audio(audio: str):
  print(audio)
  engine = pyttsx3.init()
  engine.setProperty('language', 'pt-br')
  engine.setProperty('volume', 10) 
  engine.say(audio) 
  engine.runAndWait()
  engine.stop()

def ouvir_microfone() -> str:
  microfone = sr.Recognizer()
  recognized = False
  with sr.Microphone(device_index=mic_index) as source:
    #microfone.adjust_for_ambient_noise(source)
    while not recognized:
      print("Diga alguma coisa:")
      try:
        audio = microfone.listen(source, timeout=30)
        try:
          frase: str = recognize_configuration(microfone, audio)
          print(f"frase: {frase}")
          if frase is not None and frase.strip() != "" and frase.replace(" ", "") != "":
            print("recognized")
            recognized = True
        except sr.UnknownValueError:
          print("Não entendi")
      except sr.WaitTimeoutError:
        print("Tempo esgotado, tente novamente")
    return frase.lower()

def audio_input(prompt: str|None = None, feedback: bool = False, confirmation: bool = False) -> str:
  print(prompt)
  if prompt is not None:
    cria_audio(prompt)
  frase = ouvir_microfone()
  if feedback:
    cria_audio(frase)
  if confirmation:
    cria_audio(f"Você disse: {frase}. Está correto?")
    confirmation_response = ouvir_microfone()
    if 'sim' in confirmation_response:
      return frase
    else:
      return audio_input(prompt, feedback, confirmation)
  return frase

