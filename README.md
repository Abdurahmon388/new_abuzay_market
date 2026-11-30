# Abuzay Market — Full-Stack E-Commerce Platforma (Django + DRF)

**Abuzay Market** — zamonaviy onlayn savdo platformasi (UZ / RU / EN).

## Asosiy imkoniyatlar:
- **O'zbek tili sukut bo'yicha (Default UZ) + Tillarni almashtirish:** Saytga kirganda avtomatik O'zbek tilida ochiladi va yuqori paneldan `UZ` / `RU` / `EN` tillariga bir bosishda o'tiladi.
- **24/7 Support AI Yordamchi:** Pastki o'ng burchakdagi aqlli AI yordamchi mijozlarning yetkazib berish, promokod (`ABUZAY10`), qaytarish qoidalari, to'lov turlari va buyurtma holati (`ABZ-XXXXXX`) bo'yicha savollariga darhol javob beradi.
- **Animatsiyali Buyurtma Tanlash:** Mahsulot kartochkasi yoki sahifasidan buyurtma tanlanganda sahifa yangilanmasdan (AJAX) silliq animatsiyali xabarnoma chiqadi va savatcha belgisi jonlanadi.
- **Rasmiy Qoidalar va Kafolat (`/rules/`):** O'zbekiston iste'molchilar huquqlarini himoya qilish qonuniga mos 10 kunlik qaytarish, kafolat va maxfiylik qoidalari.
- **Serverga joylash (Production Ready):** WhiteNoise, Gunicorn, PostgreSQL (`DATABASE_URL`), `CSRF_TRUSTED_ORIGINS`, `render.yaml` va `build.sh`.

## Lokal ishga tushirish:
```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python manage.py makemigrations accounts store orders
python manage.py migrate
python manage.py seed_data
python manage.py runserver
```
"# new_abuzay_market" 
