# withu-daily

WithU MOBILE(NiziU OFFICIAL FANCLUB)の毎日ポイント獲得を自動化する個人用スクリプトです。

- ログイン
- トップの「POINT GET」を押す
- ミニゲーム(神経衰弱)を自動でクリアする
- マイページのスクリーンショットを保存する

> ⚠️ **免責事項**
> 非公式の個人用ツールです。サイトの利用規約で自動操作が禁止されている場合があります。
> 利用は自己責任でお願いします。本ツールの利用によるアカウント停止などの不利益について、作者は責任を負いません。
> サイトの仕様変更により、予告なく動かなくなることがあります。

## 動作環境

- Python 3.9 以上
- macOS / Windows / Linux
- [Playwright](https://playwright.dev/python/)(Chromium)

## セットアップ

```bash
git clone https://github.com/<ユーザー名>/withu-daily.git
cd withu-daily

python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
python -m playwright install chromium
```

## 使い方

ログイン情報は、コードに書かず**環境変数**で渡します。

```bash
export WITHU_ID="登録したメールアドレス"
export WITHU_PW="パスワード"
python withu_daily.py
```

Windows (PowerShell) の場合:

```powershell
$env:WITHU_ID="登録したメールアドレス"
$env:WITHU_PW="パスワード"
python withu_daily.py
```

「完了」と表示されれば成功です。実行後、同じフォルダに次のファイルが作られます。

| ファイル | 内容 |
| --- | --- |
| `point_result.png` | POINT GET の結果画面 |
| `game_result.png` | ゲームクリア画面 |
| `mypage.png` | マイページ(ポイント確認用) |
| `withu_daily.log` | 実行ログ |
| `error.png` など | 失敗時の画面 |

## 毎日12時に自動実行する

### macOS / Linux (cron)

1. 実行用のシェルスクリプト `run.sh` を作ります(**このファイルはGitHubに上げないでください**)。

   ```bash
   #!/bin/bash
   export WITHU_ID="メールアドレス"
   export WITHU_PW="パスワード"
   cd ~/withu-daily && ~/withu-daily/venv/bin/python withu_daily.py
   ```

   ```bash
   chmod 700 run.sh
   ```

2. `crontab -e` で次の1行を追加します(パスは自分の環境に合わせます)。

   ```
   0 12 * * * /Users/<ユーザー名>/withu-daily/run.sh
   ```

3. Mac がスリープ中は実行されません。必要に応じて次のコマンドで11:55に自動で起こせます。

   ```bash
   sudo pmset repeat wakeorpoweron MTWRFSU 11:55:00
   ```

### Windows (タスクスケジューラ)

1. `setx WITHU_ID "メールアドレス"` と `setx WITHU_PW "パスワード"` を実行します。
2. タスクスケジューラで「基本タスクの作成」を選び、トリガーを「毎日 12:00」にします。
3. 操作は「プログラムの開始」で、プログラムに `python`、引数に `withu_daily.py` のフルパス、開始のフォルダにスクリプトのあるフォルダを指定します。

## トラブルシューティング

| 症状 | 対処 |
| --- | --- |
| `Executable doesn't exist ...` | `python -m playwright install chromium` を、仮想環境の中で実行してください |
| ログインに失敗する | `login_failed.png` と `withu_daily.log` を確認。IDとパスワードを手動ログインで確認してください |
| ゲームが開始されない | その日すでにプレイ済みの可能性があります(`game_unavailable.png` を確認) |

## 注意

- `run.sh`、スクリーンショット(`*.png`)、ログ(`*.log`)には個人情報が含まれます。`.gitignore` で除外しているため、そのまま `git add .` しても上がりませんが、念のため確認してください。
- パスワードを誤ってコミットした場合は、必ずパスワードを変更してください(履歴から消しても、一度公開されたものは取り消せません)。
