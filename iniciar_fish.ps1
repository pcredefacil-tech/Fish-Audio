# Sobe a interface do Fish-Speech (OpenAudio S1-mini) rodando no WSL2.
# Abra no navegador: http://127.0.0.1:7861
# OBS: feche o XTTS antes (.\iniciar.ps1) - so cabe um modelo por vez nos 6GB.
Write-Host "Subindo o Fish-Speech... aguarde o modelo carregar (~1 min)." -ForegroundColor Cyan
Write-Host "Quando aparecer 'launching the web UI', abra: http://127.0.0.1:7861" -ForegroundColor Green
wsl -d Ubuntu-24.04 -u root -- bash -lc "cd /root/openaudio-s1-mini && source .venv/bin/activate && export HF_HUB_DISABLE_XET=1 GRADIO_SERVER_NAME=0.0.0.0 GRADIO_SERVER_PORT=7861 && python -m tools.run_webui --llama-checkpoint-path checkpoints/openaudio-s1-mini --decoder-checkpoint-path checkpoints/openaudio-s1-mini/codec.pth --decoder-config-name modded_dac_vq --half"
