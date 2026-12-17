# 画像スクリーンセーバー

好きな写真を全画面で8秒ごとに切り替えて表示します。PCで写真を流しておきたいときに使えます。

## 起動

`main.py` と同じ場所に `pictures` フォルダを作り、表示したい画像を入れます。Python 3.11で次を実行してください。

```sh
python -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python main.py
```

Windowsでは `.venv/bin/python` の代わりに `.venv\Scripts\python.exe` を使います。

単体で起動するアプリです。OSのスクリーンセーバー設定への登録はまだできません。
