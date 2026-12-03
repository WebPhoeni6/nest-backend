# Nest Backend

Django REST API for an online shop: authentication (JWT, email verification, password reset), products and cart.

## Run locally
```bash
python -m venv env && source env/bin/activate
pip install -r requirements.txt
pip install djangorestframework-simplejwt drf-spectacular   # used by the app, not yet in requirements.txt
```

Create a `.env` file:

```
SECRET_KEY=change-me
DEBUG=True
EMAIL_HOST_USER=you@example.com
```

```bash
python manage.py migrate
python manage.py runserver
```

## Routes
- `/auth/`: register, login, token refresh, logout, verify email, password reset
- `/products/`: list, detail, categories, brands, featured, new
- `/cart/`: view, add, update, remove, clear
- `/doc/swagger-ui/` and `/doc/redoc/`: API docs
