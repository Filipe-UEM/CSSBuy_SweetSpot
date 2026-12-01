#!/usr/bin/env bash
# Compila o Shipping Sweet Spot Optimizer para Linux (CachyOS/Arch/Outros)
set -euo pipefail
cd "$(dirname "$0")"

PYTHON=${PYTHON:-python3}

echo "==> Instalando dependências..."
"$PYTHON" -m pip install -r requirements.txt

echo "==> Executando testes..."
"$PYTHON" -m pytest tests/ -q

echo "==> Gerando executável (PyInstaller)..."
"$PYTHON" -m PyInstaller --noconfirm --windowed \
    --name "ShippingOptimizer" \
    --icon="assets/icon.png" \
    --add-data "assets:assets" \
    --collect-all matplotlib \
    main.py

echo "==> Pronto! Binário em dist/ShippingOptimizer/ShippingOptimizer"
echo "    Para apenas rodar sem compilar: $PYTHON main.py"
