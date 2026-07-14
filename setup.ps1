# ============================================================
#  Setup do sistema de clonagem de voz (XTTS v2)
#  Roda uma vez. Instala tudo dentro de .venv (isolado).
#  Uso:  clique direito > "Executar com PowerShell"
#        ou no terminal:  powershell -ExecutionPolicy Bypass -File setup.ps1
# ============================================================
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

Write-Host "`n=== [1/6] Criando ambiente virtual (.venv) ===" -ForegroundColor Cyan
if (-not (Test-Path ".venv")) { python -m venv .venv }
$py = ".\.venv\Scripts\python.exe"

Write-Host "`n=== [2/6] Atualizando pip/wheel/setuptools ===" -ForegroundColor Cyan
& $py -m pip install --upgrade pip wheel setuptools

Write-Host "`n=== [3/6] Instalando PyTorch com CUDA 12.1 (usa sua GPU NVIDIA) ===" -ForegroundColor Cyan
& $py -m pip install torch torchaudio --index-url https://download.pytorch.org/whl/cu121

Write-Host "`n=== [4/6] Instalando XTTS, interface web e ferramentas de audio ===" -ForegroundColor Cyan
# coqui-tts = fork mantido do Coqui TTS (funciona em Python 3.11)
# IMPORTANTE: transformers<5 e gradio<6 sao obrigatorios -- versoes mais novas
# quebram o XTTS (transformers 5.x removeu 'isin_mps_friendly' e gera conflito de
# huggingface-hub com o gradio 6). Nao remova esses limites de versao.
& $py -m pip install "coqui-tts" "transformers>=4.57,<5.0" "gradio>=5,<6" faster-whisper demucs yt-dlp soundfile

Write-Host "`n=== [5/6] Instalando ffmpeg (necessario pra audio/video) ===" -ForegroundColor Cyan
$hasFfmpeg = Get-Command ffmpeg -ErrorAction SilentlyContinue
if (-not $hasFfmpeg) {
    try {
        winget install --id Gyan.FFmpeg -e --accept-source-agreements --accept-package-agreements
        Write-Host "ffmpeg instalado via winget. Pode ser preciso reabrir o terminal." -ForegroundColor Yellow
    } catch {
        Write-Host "Nao consegui instalar ffmpeg pelo winget." -ForegroundColor Yellow
        Write-Host "Baixe o zip em https://www.gyan.dev/ffmpeg/builds/ e adicione a pasta bin ao PATH." -ForegroundColor Yellow
    }
} else {
    Write-Host "ffmpeg ja esta instalado." -ForegroundColor Green
}

Write-Host "`n=== [6/6] Testando a GPU no PyTorch ===" -ForegroundColor Cyan
& $py -c "import torch; print('CUDA disponivel:', torch.cuda.is_available()); print('GPU:', torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'CPU only')"

Write-Host "`n============================================================" -ForegroundColor Green
Write-Host " PRONTO! Agora rode:  .\iniciar.ps1" -ForegroundColor Green
Write-Host "============================================================`n" -ForegroundColor Green
