# Mac mini Ollama Sample App

Mac mini上で動かし、同じ有線LAN上のMacBookからブラウザでアクセスするための最小サンプルアプリです。

## 目的

- Mac miniを庁内LAN上の小型サーバーとして扱う
- MacBookから `http://Mac miniのIP:8000` でアクセスする
- WebアプリからMac mini内のOllama/Gemma4を呼び出す
- Ollama API自体はLANに公開せず、Mac mini内部の `127.0.0.1:11434` を呼ぶ

## 起動手順

Mac mini上で、このフォルダに移動して実行します。

```bash
chmod +x run.sh
./run.sh
```

または直接実行します。

```bash
python3 app.py
```

モデル名が `gemma4` ではない場合は、まず確認します。

```bash
ollama list
```

表示されたモデル名に合わせて、以下のように起動します。

```bash
OLLAMA_MODEL=実際のモデル名 python3 app.py
```

例:

```bash
OLLAMA_MODEL=gemma4:latest python3 app.py
```

## Mac miniのIPアドレス確認

有線LANの場合、以下で確認できることがあります。

```bash
ipconfig getifaddr en0
ipconfig getifaddr en1
```

または、システム設定 → ネットワーク → 接続中のEthernet で確認します。

## MacBookからアクセス

Mac miniのIPが `192.168.10.50` の場合:

```text
http://192.168.10.50:8000
```

## 注意

- このサンプルアプリは検証用です。
- 本番利用ではHTTPS、認証、ログ管理、アクセス制限を追加してください。
- Ollama APIの `11434` 番を直接LAN公開するのではなく、このWebアプリだけを公開する方が安全です。
