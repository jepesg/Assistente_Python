import speech_recognition as sr
import sounddevice as sd
from scipy.io.wavfile import write
import numpy as np
import os

def capturar_e_reconhecer():
    recognizer = sr.Recognizer()
    fs = 44100
    segundos = 5 
    
    # gatilhos para ativar a função de notícias
    gatilhos = ["notícias", "noticias", "esportes", "economia","tecnologia", "mundo"]

    diretorio = os.path.dirname(os.path.abspath(__file__))
    caminho_audio = os.path.join(diretorio, "temp_audio.wav")

    print(f"Ouvindo... (Diga um dos gatilhos: {', '.join(gatilhos)})")
    
    # gravação
    gravacao = sd.rec(int(segundos * fs), samplerate=fs, channels=1)
    sd.wait()
    audio_int16 = (gravacao * 32767).astype(np.int16)
    write(caminho_audio, fs, audio_int16)

    texto_final = None

    if os.path.exists(caminho_audio):
        try:
            with sr.AudioFile(caminho_audio) as source:
                audio_data = recognizer.record(source)
            
            print("Processando sua voz...")
            texto = recognizer.recognize_google(audio_data, language="pt-BR")
            texto_final = texto.lower()
            print(f"Você disse: {texto_final}")

            # verifica se qualquer palavra da lista está no texto
            if any(palavra in texto_final for palavra in gatilhos):
                print(">>> GATILHO ATIVADO: ")
                return texto_final
            else:
                print("Comando não reconhecido.")
        
        except sr.UnknownValueError:
            print("Não entendi nada.")
        except Exception as e:
            print(f"Erro: {e}")
        finally:
            if os.path.exists(caminho_audio):
                try:
                    os.remove(caminho_audio)
                except:
                    pass 

    return None

if __name__ == "__main__":
    capturar_e_reconhecer()