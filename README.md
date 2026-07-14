# 🎙️ Sistema de Clonagem de Voz (estilo Fish Audio)

Clona vozes (inclusive de personagens de anime, tipo Naruto) e faz elas
falarem **português** — parecido com a aba "Clonagem de voz" do fish.audio.
Usa o **XTTS v2**, roda **local** na sua GPU NVIDIA.

---

## ⚡ Começo rápido (3 passos)

### 1. Instalar (só uma vez)
Clique com o botão direito em `setup.ps1` → **Executar com PowerShell**.
Ou no terminal PowerShell, dentro desta pasta:
```powershell
powershell -ExecutionPolicy Bypass -File setup.ps1
```
Isso baixa uns ~5 GB (PyTorch, XTTS, etc.). Demora alguns minutos.

### 2. Conseguir a voz do personagem
Você precisa de um áudio limpo (só a voz, sem música/efeitos). O script faz
isso automático a partir de um link do YouTube ou de um arquivo de vídeo:
```powershell
.\.venv\Scripts\python.exe scripts\extrair_voz.py "LINK_OU_ARQUIVO" naruto
```
Ele baixa, **separa a voz da música/efeitos** (Demucs) e salva em `vozes\naruto.wav`.

> 💡 Ideal: 30s a 2min de fala limpa do personagem. Quanto mais limpo, melhor a clonagem.

### 3. Gerar a fala
```powershell
.\iniciar.ps1
```
Abre a interface no navegador (`http://127.0.0.1:7860`). Escolha `naruto.wav`,
digite o texto em português, clique em **Gerar**. Pronto! 🎉

---

## 📁 O que é cada arquivo

| Arquivo | Pra quê |
|---|---|
| `setup.ps1` | Instala tudo (rode uma vez) |
| `iniciar.ps1` | Abre a interface web |
| `app.py` | A interface web de clonagem |
| `scripts/extrair_voz.py` | Baixa e limpa a voz de vídeos/YouTube |
| `scripts/preparar_dataset.py` | (opcional) prepara dados pra treino |
| `vozes/` | Coloque aqui os `.wav` das vozes de referência |
| `saida/` | Onde ficam os áudios gerados |

---

## 🧠 Clonagem (zero-shot) vs. Treino (fine-tuning)

**Você quase certamente quer só a clonagem** — ela já dá ótimo resultado e é o
que este projeto usa por padrão. Não precisa "treinar" horas.

| | Clonagem (zero-shot) | Treino (fine-tuning) |
|---|---|---|
| Como funciona | Dá 6–120s de áudio → clona na hora | Treina o modelo por horas com um dataset |
| VRAM | ~4 GB ✅ roda na sua RTX 4050 | ~11 GB ⚠️ **aperta muito** nos seus 6 GB |
| Resultado | Muito bom | Um pouco melhor/estável, mas custa caro |

### E se eu quiser mesmo treinar?
Sua GPU tem 6 GB, então o fine-tuning do XTTS é arriscado (pode dar *out of
memory*). Se quiser tentar:
1. Rode `scripts/preparar_dataset.py` pra gerar o dataset transcrito.
2. Use a interface de treino: https://github.com/daswer123/xtts-finetune-webui
3. Baixe o `batch_size` pra 2 e ative gradiente acumulado pra caber na VRAM.

Se der OOM, o caminho garantido continua sendo a clonagem zero-shot.

---

## ❗ Uso responsável
Clonar voz de pessoas reais sem permissão pode ser ilegal e é antiético.
Vozes de personagens de anime têm direitos autorais — use para estudo, fãs e
projetos pessoais, não para enganar ninguém nem fingir ser outra pessoa.

---

## 🩹 Problemas comuns
- **"CUDA disponivel: False"** → reinstale o PyTorch: veja `setup.ps1` passo [3].
- **`ffmpeg` não encontrado** → instale com `winget install Gyan.FFmpeg` e reabra o terminal.
- **Out of memory ao gerar** → feche jogos/Chrome pesado; a VRAM de 6 GB é justa.
- **Voz saiu robótica** → o áudio de referência tem música/ruído. Use `extrair_voz.py` pra limpar.
