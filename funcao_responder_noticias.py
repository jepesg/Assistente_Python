import asyncio
import os
import feedparser
from datetime import datetime, timedelta
from playsound import playsound
import edge_tts
from funcao_gatilho import *

# --- config de voz ---
async def falar_bot(texto):
    VOICE = "pt-BR-ThalitaNeural" 
    OUTPUT_FILE = "bot_voz.mp3"
    
    try:
        communicate = edge_tts.Communicate(texto, VOICE, rate="+10%", pitch="+40Hz")
        await communicate.save(OUTPUT_FILE)
        
        print(f"Bot: {texto}")
        playsound(OUTPUT_FILE)
        
    except Exception as e:
        print(f"Erro na voz: {e}")
    finally:
        if os.path.exists(OUTPUT_FILE):
            try:
                os.remove(OUTPUT_FILE)
            except:
                pass

# --- categorias ---
def escolher_url(texto_falado):
    mapeamento = {
        "economia": "https://g1.globo.com/rss/g1/economia/",
        "tecnologia": "https://g1.globo.com/rss/g1/tecnologia/",
        "mundo": "https://g1.globo.com/rss/g1/mundo/",
        "esportes": "https://ge.globo.com/rss/ge"
    }

    # se não houver texto
    if not texto_falado:
        return "https://g1.globo.com/rss/g1/"

    texto_minusc = texto_falado.lower()

    # percorre o dicionário procurando a palavra-chave
    for chave, url in mapeamento.items():
        if chave in texto_minusc:
            print(f"[DEBUG] URL Encontrada para: {chave}")
            return url 
    
    # em caso de nenhum item mapeado
    return "https://g1.globo.com/rss/g1/"

# --- logica de noticias ---
def obter_e_filtrar_noticias(url_alvo):
    feed = feedparser.parse(url_alvo)
    agora = datetime.now()
    limite_24h = agora - timedelta(days=1)
    
    titulos_filtrados = []
    
    for entrada in feed.entries:
        if hasattr(entrada, 'published_parsed'):
            # Usando [:6] para pegar até os segundos
            data_noticia = datetime(*entrada.published_parsed[:6])
            if data_noticia > limite_24h:
                titulos_filtrados.append(entrada.title)
                
    return titulos_filtrados

# --- principal ---
async def main():
    print("\n[SISTEMA PRONTO] Aguardando comando...")
    
    # captura o que você falou e reconhece o texto
    texto_vocal = capturar_e_reconhecer()
    
    # verificamos se o retorno é uma string válida
    if isinstance(texto_vocal, str):
        # bot analisa o texto e decide o link
        url_alvo = escolher_url(texto_vocal)
        
        await falar_bot("Entendido! Verificando as últimas informações agora.")
        
        # busca na URL específica
        noticias = obter_e_filtrar_noticias(url_alvo)
        
        if noticias:
            await falar_bot(f"Encontrei {len(noticias)} atualizações. Vou ler as principais.")
            for i, titulo in enumerate(noticias[:5], 1):
                print(f"{i}. {titulo}")
                await falar_bot(titulo)
        else:
            await falar_bot("Não encontrei notícias recentes sobre este tema.")
    else:
        print("[AVISO] Silêncio detectado ou comando inválido.")

if __name__ == "__main__":
    asyncio.run(main())

# --- execução ---
if __name__ == "__main__":
    asyncio.run(main())