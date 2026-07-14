# -*- coding: utf-8 -*-
"""
(OPCIONAL - so pra quem quer TREINAR/fine-tuning, nao precisa pra clonar)

Prepara um dataset a partir de um audio longo e limpo da voz:
  1) Transcreve com Whisper (faster-whisper) e corta em frases
  2) Gera dataset/wavs/*.wav + dataset/metadata.csv (formato LJSpeech)

USO:
  python scripts/preparar_dataset.py vozes/naruto.wav pt

OBS sobre sua GPU (RTX 4050, 6GB): o fine-tuning do XTTS e' pesado e pode
dar 'out of memory'. Recomendo comecar pela clonagem zero-shot (app.py),
que ja da otimo resultado. Use isto so se quiser experimentar treino.
"""
import os
import sys
import csv

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATASET = os.path.join(RAIZ, "dataset")
WAVS = os.path.join(DATASET, "wavs")


def main():
    if len(sys.argv) < 2:
        print("USO: python scripts/preparar_dataset.py <audio.wav> [idioma=pt]")
        sys.exit(1)

    audio = sys.argv[1]
    idioma = sys.argv[2] if len(sys.argv) > 2 else "pt"
    os.makedirs(WAVS, exist_ok=True)

    import torch
    import torchaudio
    from faster_whisper import WhisperModel

    device = "cuda" if torch.cuda.is_available() else "cpu"
    compute = "float16" if device == "cuda" else "int8"
    print(f"== Transcrevendo com Whisper ({device}) ==")
    modelo = WhisperModel("large-v3", device=device, compute_type=compute)
    segmentos, _ = modelo.transcribe(audio, language=idioma, word_timestamps=False)

    wav, sr = torchaudio.load(audio)
    if wav.shape[0] > 1:
        wav = wav.mean(0, keepdim=True)  # mono
    alvo_sr = 24000
    if sr != alvo_sr:
        wav = torchaudio.functional.resample(wav, sr, alvo_sr)
        sr = alvo_sr

    linhas = []
    for i, seg in enumerate(segmentos):
        texto = seg.text.strip()
        if len(texto) < 2:
            continue
        ini = int(seg.start * sr)
        fim = int(seg.end * sr)
        trecho = wav[:, ini:fim]
        nome = f"seg_{i:04d}.wav"
        torchaudio.save(os.path.join(WAVS, nome), trecho, sr)
        linhas.append((f"wavs/{nome}", texto))
        print(f"  [{i:04d}] {texto[:60]}")

    meta = os.path.join(DATASET, "metadata.csv")
    with open(meta, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="|")
        for caminho, texto in linhas:
            w.writerow([caminho, texto, texto])

    print(f"\nPRONTO! {len(linhas)} trechos em {WAVS}")
    print(f"Metadata: {meta}")
    print("\nPara treinar de fato, o caminho mais facil (com interface web) e' o projeto")
    print("  https://github.com/daswer123/xtts-finetune-webui")
    print("Mas lembre: fine-tuning em 6GB de VRAM e' apertado. Veja o README.")


if __name__ == "__main__":
    main()
