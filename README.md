# Shortly — Django URL Shortener (Advanced)

A polished Bitly-style URL shortener built with Django. Features:
- Shorten links with custom aliases
- Redirects with click counting
- Password-protected links
- Expiry dates
- User accounts + Dashboard
- Analytics (clicks over time)
- QR code per link

## Quickstart

### 1) Clone & enter project
```bash
unzip shortly.zip && cd shortly
```

### 2) Create and activate a virtualenv
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate
```

### 3) Install dependencies
```bash
pip install -r requirements.txt
```

### 4) Migrate database
```bash
python manage.py makemigrations
python manage.py migrate
```

### 5) Run the server
```bash
python manage.py runserver
```
Visit http://127.0.0.1:8000/


