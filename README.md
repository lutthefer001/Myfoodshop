# Gigant Bus Tracker - Deployment Guide

Ushbu loyiha Toshkent shahri uchun avtobuslarni kuzatish va boshqarish tizimidir.

## Xususiyatlari:
- **Live Tracking**: Avtobuslarning xaritadagi harakatini real vaqtda kuzatish (Yandex Maps kabi).
- **Admin Panel**: Yo'nalishlar va avtobuslarni boshqarish.
- **Glassmorphism Design**: Zamonaviy va premium dizayn.
- **Flask Backend**: Kuchli va tezkor interfeys.

## PythonAnywhere.com ga yuklash:

1.  **Kodlarni yuklash**: Barcha fayllarni (app.py, models.py, static, templates) PythonAnywhere dagi `/home/username/bus_project` papkasiga yuklang.
2.  **Virtualenv yaratish**: Console bo'limida:
    ```bash
    mkvirtualenv --python=python3.10 bus-env
    pip install -r requirements.txt
    ```
3.  **Web bo'limi**: Web tabiga o'ting va yangi app qo'shing. `Manual Configuration` tanlang.
4.  **WSGI faylini sozlash**: Web tabida `WSGI configuration file` havolasini bosing va ichidagilarni o'chirib, quyidagini yozing:
    ```python
    import sys
    path = '/home/username/bus_project'
    if path not in sys.path:
        sys.path.append(path)

    from app import app as application
    ```
5.  **Admin Parol**: Standart admin account:
    - **Login:** `admin`
    - **Parol:** `admin123`

6.  **Xarita**: Xaritada avtobuslarni ko'rish uchun admin panelga kirib, yangi yo'nalish va avtobus qo'shing (Yoki default o'rnatilgan yo'nalishni tekshiring).
