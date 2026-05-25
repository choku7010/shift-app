# シフト管理アプリ — セットアップ手順

## ディレクトリ構成
```
shift_app/
├── app.py
├── config.py
├── models.py
├── requirements.txt
├── auth/
│   ├── __init__.py   ← 空ファイル
│   ├── forms.py
│   └── routes.py
├── shifts/
│   ├── __init__.py   ← 空ファイル
│   ├── forms.py
│   └── routes.py
├── templates/
│   ├── base.html
│   ├── auth/
│   │   ├── login.html
│   │   └── register.html
│   └── shifts/
│       ├── calendar.html
│       ├── shift_admin.html
│       ├── shift_my.html
│       ├── summary.html
│       └── notification.html
└── static/
    └── css/
        └── style.css
```

## 手順

### 1. 仮想環境を作成・有効化
```bash
python -m venv venv

# Mac/Linux
source venv/bin/activate

# Windows
venv\Scripts\activate
```

### 2. パッケージをインストール
```bash
pip install -r requirements.txt
```

### 3. `auth/__init__.py` と `shifts/__init__.py` を作成
```bash
touch auth/__init__.py shifts/__init__.py
# Windowsの場合
# echo. > auth\__init__.py
# echo. > shifts\__init__.py
```

### 4. アプリ起動
```bash
python app.py
```

ブラウザで http://127.0.0.1:5000 にアクセス。

## 権限について
| 区分 | 閲覧できる画面 |
|------|---------------|
| アルバイト | 希望収集（カレンダー）、マイシフト |
| 社員 | 上記 ＋ シフト表（管理）、集計、通知文 |

## 本番運用時の注意
- `config.py` の `SECRET_KEY` を環境変数で上書きしてください。
- SQLite → PostgreSQL に変更する場合は `SQLALCHEMY_DATABASE_URI` を変更するだけです。
