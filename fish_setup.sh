#!/bin/bash
set -e
cd /root/openaudio-s1-mini
export DEBIAN_FRONTEND=noninteractive

echo "=== [1/5] apt extras ==="
apt-get install -y libsm6 libxext6 libjpeg-dev zlib1g-dev protobuf-compiler cmake >/dev/null 2>&1
echo "apt extras ok"

echo "=== [2/5] criando venv ==="
python3 -m venv .venv
source .venv/bin/activate

echo "=== [3/5] pip/wheel ==="
pip install --upgrade pip wheel setuptools 2>&1 | tail -1

echo "=== [4/5] torch CUDA (cu121) ==="
pip install torch torchaudio --index-url https://download.pytorch.org/whl/cu121 2>&1 | tail -3

echo "=== [5/5] requirements do fish ==="
pip install -r requirements.txt 2>&1 | tail -10

echo "=== TESTE CUDA ==="
python -c "import torch; print('CUDA disponivel:', torch.cuda.is_available()); print('GPU:', torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'CPU')"

echo "=== INSTALACAO CONCLUIDA ==="
