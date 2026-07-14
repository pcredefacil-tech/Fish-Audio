# -*- coding: utf-8 -*-
"""
Interface web estilo Fish Audio, usando XTTS v2 (clonagem de voz zero-shot).
Escolha uma voz da pasta 'vozes/', ou envie um audio e corte o inicio/fim,
digite o texto, clique em Gerar.

Roda em: http://127.0.0.1:7860
"""
import os
os.environ["COQUI_TOS_AGREED"] = "1"  # aceita a licenca do modelo automaticamente

import glob
import shutil
import subprocess
import torch
import soundfile as sf
import gradio as gr
from TTS.api import TTS

DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
VOZES_DIR = os.path.join(os.path.dirname(__file__), "vozes")
SAIDA_DIR = os.path.join(os.path.dirname(__file__), "saida")
os.makedirs(VOZES_DIR, exist_ok=True)
os.makedirs(SAIDA_DIR, exist_ok=True)


def _achar_ffmpeg():
    exe = shutil.which("ffmpeg")
    if exe:
        return exe
    padroes = [
        os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Links\ffmpeg.exe"),
        os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Packages\*FFmpeg*\**\ffmpeg.exe"),
    ]
    for p in padroes:
        achados = glob.glob(p, recursive=True)
        if achados:
            return achados[0]
    return "ffmpeg"


FFMPEG = _achar_ffmpeg()


def para_wav(caminho, sufixo="_ref"):
    """Converte qualquer audio (m4a, mp3, ogg, opus...) pra WAV mono 24kHz.
    O XTTS so le WAV/FLAC/OGG, entao isso garante compatibilidade."""
    if not caminho:
        return caminho
    if str(caminho).lower().endswith((".wav", ".flac")):
        return caminho
    saida = os.path.join(SAIDA_DIR, f"{sufixo}.wav")
    try:
        subprocess.run(
            [FFMPEG, "-y", "-i", caminho, "-ar", "24000", "-ac", "1", saida],
            check=True, capture_output=True,
        )
    except (subprocess.CalledProcessError, FileNotFoundError) as e:
        raise gr.Error(
            "Nao consegui converter o audio pra WAV. Verifique se o ffmpeg esta "
            "instalado (rode setup.ps1) ou use um arquivo .wav. Detalhe: " + str(e)[:200]
        )
    return saida

print(f"==> Carregando XTTS v2 no dispositivo: {DEVICE.upper()}")
print("    (na primeira vez baixa ~1.8 GB do modelo, aguarde)")
tts = TTS("tts_models/multilingual/multi-dataset/xtts_v2").to(DEVICE)
print("==> Modelo pronto!")

IDIOMAS = {
    "Portugues (BR)": "pt",
    "Ingles": "en",
    "Japones": "ja",
    "Espanhol": "es",
    "Frances": "fr",
    "Italiano": "it",
    "Alemao": "de",
}


def listar_vozes():
    arquivos = glob.glob(os.path.join(VOZES_DIR, "*.wav")) + \
               glob.glob(os.path.join(VOZES_DIR, "*.mp3"))
    return sorted([os.path.basename(a) for a in arquivos])


def duracao(caminho):
    if not caminho:
        return 0.0
    try:
        info = sf.info(caminho)
        return round(info.frames / info.samplerate, 2)
    except Exception:
        return 0.0


def ao_enviar_audio(caminho):
    """Ao enviar audio: converte pra WAV (pra onda/corte visual funcionar e ser
    compativel com o XTTS) e preenche o 'fim' com a duracao total."""
    if not caminho:
        return None, gr.update(value=0.0, maximum=0.1), gr.update(value=0.0, maximum=0.1)
    wav = para_wav(caminho, sufixo="_ref_upload")
    dur = duracao(wav)
    return wav, gr.update(value=0.0, maximum=max(dur, 0.1)), \
           gr.update(value=dur, maximum=max(dur, 0.1))


def cortar(voz_upload, inicio, fim):
    """Corta o audio do inicio ao fim (em segundos) e salva um preview."""
    if not voz_upload:
        raise gr.Error("Envie um audio primeiro (no campo de referencia).")
    voz_upload = para_wav(voz_upload, sufixo="_ref_corte")
    data, sr = sf.read(voz_upload)
    dur = len(data) / sr
    ini = max(0.0, float(inicio or 0))
    fim_v = float(fim) if fim and float(fim) > 0 else dur
    fim_v = min(fim_v, dur)
    if fim_v <= ini:
        raise gr.Error("O 'fim' precisa ser maior que o 'inicio'.")
    trecho = data[int(ini * sr): int(fim_v * sr)]
    saida = os.path.join(SAIDA_DIR, "voz_cortada.wav")
    sf.write(saida, trecho, sr)
    return saida


def gerar(voz_selecionada, voz_upload, voz_cortada, idioma_nome, texto, velocidade):
    if not texto or not texto.strip():
        raise gr.Error("Digite algum texto para gerar a fala.")

    # prioridade: audio cortado > audio enviado > voz da pasta
    if voz_cortada:
        speaker_wav = voz_cortada
    elif voz_upload:
        speaker_wav = voz_upload
    elif voz_selecionada:
        speaker_wav = os.path.join(VOZES_DIR, voz_selecionada)
    else:
        raise gr.Error("Selecione uma voz da lista ou envie um audio de referencia.")

    speaker_wav = para_wav(speaker_wav)  # garante WAV (converte m4a/mp3/etc.)
    idioma = IDIOMAS.get(idioma_nome, "pt")
    saida = os.path.join(SAIDA_DIR, "resultado.wav")

    tts.tts_to_file(
        text=texto.strip(),
        speaker_wav=speaker_wav,
        language=idioma,
        file_path=saida,
        speed=float(velocidade),
    )
    return saida


def salvar_voz(voz_cortada, voz_upload, nome):
    """Salva o audio (cortado, se houver) na pasta vozes/ pra reusar depois."""
    origem = voz_cortada or voz_upload
    if not origem:
        raise gr.Error("Nao ha audio pra salvar.")
    if not nome or not nome.strip():
        raise gr.Error("Digite um nome para a voz (ex: naruto).")
    nome_limpo = "".join(c for c in nome.strip() if c.isalnum() or c in "-_")
    origem = para_wav(origem, sufixo="_ref_salvar")
    data, sr = sf.read(origem)
    destino = os.path.join(VOZES_DIR, f"{nome_limpo}.wav")
    sf.write(destino, data, sr)
    return gr.update(choices=listar_vozes(), value=f"{nome_limpo}.wav"), \
           f"Salvo como {nome_limpo}.wav!"


def atualizar_lista():
    return gr.update(choices=listar_vozes())


with gr.Blocks(title="Clonagem de Voz - XTTS") as demo:
    gr.Markdown("# 🎙️ Clonagem de Voz (XTTS v2)\n"
                "Escolha uma voz, ou envie um audio e **corte o inicio/fim**, "
                "digite o texto e gere.")
    with gr.Row():
        with gr.Column(scale=1):
            voz = gr.Dropdown(choices=listar_vozes(), label="Voz salva (pasta vozes/)")
            atualizar = gr.Button("🔄 Atualizar lista de vozes")

            gr.Markdown("### 📤 Ou envie um audio de referencia")
            voz_up = gr.Audio(label="Audio de referencia", type="filepath")
            gr.Markdown(
                "**✂️ Para cortar (estilo Clipchamp):** passe o mouse na forma de "
                "onda e **arraste** pra selecionar o trecho (aparecem as alças nas "
                "pontas) → clique na **tesoura** ✂️ do player. O corte vale na geração."
            )

            with gr.Accordion("✂️ Corte preciso por segundos (opcional)", open=False):
                with gr.Row():
                    inicio = gr.Number(label="Inicio (s)", value=0.0, minimum=0.0, step=0.1)
                    fim = gr.Number(label="Fim (s)", value=0.0, minimum=0.0, step=0.1)
                botao_cortar = gr.Button("✂️ Cortar e ouvir o trecho")
                voz_cortada = gr.Audio(label="Trecho cortado (sera usado na geracao)",
                                       type="filepath")
            with gr.Row():
                nome_salvar = gr.Textbox(label="Salvar como", placeholder="ex: naruto",
                                         scale=2)
                botao_salvar = gr.Button("💾 Salvar voz", scale=1)
            status_salvar = gr.Markdown("")

            idioma = gr.Dropdown(choices=list(IDIOMAS.keys()),
                                 value="Portugues (BR)", label="Idioma da fala")
            velocidade = gr.Slider(0.5, 1.5, value=1.0, step=0.05, label="Velocidade")
        with gr.Column(scale=2):
            texto = gr.Textbox(label="Texto", lines=8,
                               placeholder="Digite aqui o que a voz vai falar...")
            botao = gr.Button("▶️ Gerar e reproduzir", variant="primary")
            audio_out = gr.Audio(label="Resultado", type="filepath", autoplay=True)

    atualizar.click(atualizar_lista, outputs=voz)
    voz_up.change(ao_enviar_audio, inputs=voz_up, outputs=[voz_up, inicio, fim])
    botao_cortar.click(cortar, inputs=[voz_up, inicio, fim], outputs=voz_cortada)
    botao_salvar.click(salvar_voz, inputs=[voz_cortada, voz_up, nome_salvar],
                       outputs=[voz, status_salvar])
    botao.click(gerar, inputs=[voz, voz_up, voz_cortada, idioma, texto, velocidade],
                outputs=audio_out)

if __name__ == "__main__":
    demo.launch(server_name="127.0.0.1", server_port=7860, inbrowser=True)
