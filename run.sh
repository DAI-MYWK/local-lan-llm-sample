#!/bin/bash
set -e

cd "$(dirname "$0")"

echo "Ollamaの状態を確認します..."
if ! curl -s http://127.0.0.1:11434/api/tags >/dev/null; then
  echo "Ollamaに接続できません。Ollamaアプリを起動するか、別ターミナルで ollama serve を実行してください。"
  exit 1
fi

echo "起動します..."
echo "モデル名を変える場合: OLLAMA_MODEL=モデル名 ./run.sh"
python3 app.py
