# -*- coding: utf-8 -*-
"""
Extrai voz LIMPA de um video/audio para clonar (essencial pra anime,
que tem musica e efeitos por cima da voz).

Passos:
  1) Baixa o audio (se for link do YouTube) OU usa um arquivo local
  2) Usa o Demucs pra separar a VOZ da musica/efeitos
  3) Converte pra .wav mono 24kHz e salva na pasta vozes/

USO:
  # de um link:
  python scripts/extrair_voz.py "https://youtube.com/watch?v=XXXX" naruto
  # de um arquivo local:
  python scripts/extrair_voz.py "C:/caminho/clipe.mp4" naruto

O segundo argumento (naruto) vira o nome do arquivo: vozes/naruto.wav
Depois disso, escolha 'naruto.wav' na interface web.

DICA: pra clonar bem, o ideal e' 30s a 2min de fala limpa do personagem,
sem musica e sem outras vozes falando junto.
"""
import os
import sys
import subprocess
import glob
import shutil

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VOZES = os.path.join(RAIZ, "vozes")
TMP = os.path.join(RAIZ, "_tmp_extracao")
PY = sys.executable


def run(cmd):
    print(">>", " ".join(cmd))
    subprocess.run(cmd, check=True)


def main():
    if len(sys.argv) < 3:
        print("USO: python scripts/extrair_voz.py <link-ou-arquivo> <nome_da_voz>")
        sys.exit(1)

    fonte = sys.argv[1]
    nome = sys.argv[2]
    os.makedirs(VOZES, exist_ok=True)
    os.makedirs(TMP, exist_ok=True)

    audio_bruto = os.path.join(TMP, "bruto.wav")

    # 1) obter o audio
    if fonte.startswith("http"):
        print("== Baixando audio do link ==")
        run([PY, "-m", "yt_dlp", "-x", "--audio-format", "wav",
             "-o", os.path.join(TMP, "bruto.%(ext)s"), fonte])
    else:
        print("== Convertendo arquivo local pra wav ==")
        run(["ffmpeg", "-y", "-i", fonte, "-ar", "44100", "-ac", "2", audio_bruto])

    # localiza o wav baixado
    wavs = glob.glob(os.path.join(TMP, "bruto*.wav"))
    if not wavs:
        print("Nao encontrei o audio extraido.")
        sys.exit(1)
    audio_bruto = wavs[0]

    # 2) separar a voz da musica/efeitos com Demucs (modelo de 2 stems)
    print("== Separando a VOZ da musica/efeitos (Demucs) ==")
    run([PY, "-m", "demucs", "--two-stems", "vocals", "-o", TMP, audio_bruto])

    # o demucs salva em _tmp_extracao/htdemucs/<nome>/vocals.wav
    vocais = glob.glob(os.path.join(TMP, "**", "vocals.wav"), recursive=True)
    if not vocais:
        print("Nao encontrei a voz separada.")
        sys.exit(1)

    # 3) converter pra mono 24kHz e salvar na pasta vozes/
    destino = os.path.join(VOZES, f"{nome}.wav")
    print(f"== Salvando voz limpa em: {destino} ==")
    run(["ffmpeg", "-y", "-i", vocais[0], "-ar", "24000", "-ac", "1", destino])

    # limpeza
    shutil.rmtree(TMP, ignore_errors=True)
    print(f"\nPRONTO! Voz salva como '{nome}.wav'. Abra a interface e selecione ela.")


if __name__ == "__main__":
    main()
