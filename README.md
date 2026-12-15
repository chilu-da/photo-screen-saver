# 画像スクリーンセーバー

指定した画像を画面全体に順番に表示するPySide6のデスクトップアプリです。複数のモニターを管理します。

## 制作状況

開発版。画像の切り替えとモニター単位のウィンドウが実装されています。

## 動作環境

Python 3.11。Windowsは仮想環境内の `python`、macOS/Linuxは同じく `python` で起動します。 PySide6とデスクトップ環境。

## 実行方法

リポジトリ直下で実行します。Windowsではコマンド内の `.venv/bin/python` を `.venv\Scripts\python.exe` に読み替えてください。

```sh
python -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python main.py
```
起動前に同じフォルダに `pictures` を作り、表示したい画像を入れます。

## 制約と残作業

OSのスクリーンセーバー設定への登録と、複数モニターでの実機確認が残っています。
