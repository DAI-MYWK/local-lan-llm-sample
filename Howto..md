Mac miniでの起動手順
1. ZIPをMac miniに置く

ダウンロードしたZIPをMac miniにコピーして、たとえばデスクトップに置く。

2. 展開する

Mac miniのターミナルで。

cd ~/Desktop
unzip macmini_ollama_sample_app.zip
cd macmini_ollama_sample_app
3. Ollamaが動いているか確認
curl http://127.0.0.1:11434/api/tags

何かJSONが返ってきたらOK。

もしダメなら、Ollamaアプリを起動するか、別ターミナルでこれ。

ollama serve
4. モデル名を確認
ollama list

ここで表示されたモデル名を使う。
Ollamaのモデル名は model:tag 形式で、タグ省略時は latest 扱いになる仕様や。

たとえば表示がこうなら、

gemma4:latest

起動時はこう。

OLLAMA_MODEL=gemma4:latest ./run.sh

gemma4 だけで動くなら、これでOK。

./run.sh
5. Mac miniのIPアドレスを確認

有線LANなら、まずこれを試して。

ipconfig getifaddr en0
ipconfig getifaddr en1

どちらかで、たとえばこう出る。

192.168.10.50
6. MacBookからアクセス

MacBookのブラウザで開く。

http://192.168.10.50:8000

これで画面が出たら成功や。

うまくいかない時
Web画面が開かない

Mac mini側でアプリが起動しているか確認。

./run.sh

ファイアウォールがONなら、Pythonまたはターミナルの受信接続を許可してな。

Ollama接続NGと出る

Mac miniでこれ。

curl http://127.0.0.1:11434/api/tags

ダメならOllamaが起動してへん。

ollama serve
モデルが見つからない
ollama list

で実際のモデル名を見て、こう起動。

OLLAMA_MODEL=実際のモデル名 ./run.sh

まずはこれで、MacBook → 有線LAN → Mac mini上のWebアプリ → Mac mini内のGemma4 まで動作確認できる