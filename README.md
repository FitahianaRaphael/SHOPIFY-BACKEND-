# 🛍️ Shopify FastAPI Backend

Backend REST API complet pour un site e-commerce de type Shopify, développé avec **FastAPI**, **PostgreSQL**, **SQLAlchemy 2.0**, **Alembic**, **Stripe** et **Redis**.

---

## 🏗️ Stack Technique

| Technologie | Rôle |
|-------------|------|
| FastAPI | Framework API REST |
| PostgreSQL | Base de données relationnelle |
| SQLAlchemy 2.0 | ORM |
| Alembic | Migrations BDD |
| Stripe | Paiements |
| Redis | Cache & sessions |
| JWT | Authentification |
| AWS S3 | Stockage médias |
| Docker | Containerisation |

---

## 📁 Structure du Projet

```
shopify-backend/
├── .env                    # Variables d'environnement
├── .gitignore
├── README.md
├── requirements.txt
├── alembic.ini             # Config migrations
├── Dockerfile
├── docker-compose.yml
├── alembic/
│   ├── env.py
│   └── versions/           # Fichiers de migration
└── app/
    ├── main.py             # Point d'entrée FastAPI
    ├── config.py           # Settings Pydantic
    ├── database.py         # Connexion SQLAlchemy
    ├── dependencies.py     # Dépendances globales
    ├── models/             # Modèles SQLAlchemy (tables)
    ├── schemas/            # Schémas Pydantic (validation)
    ├── routers/            # Routes API
    ├── services/           # Logique métier
    └── utils/              # Utilitaires
```

---

## 🚀 Installation & Démarrage

### 1. Cloner et configurer

```bash
git clone <repo>
cd shopify-backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env      # Modifier les valeurs
```

### 2. Base de données

```bash
# Créer la BDD PostgreSQL
createdb shopify_db

# Initialiser Alembic
alembic init alembic

# Créer une migration
alembic revision --autogenerate -m "init"

# Appliquer les migrations
alembic upgrade head
```

### 3. Démarrer le serveur

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 4. Avec Docker

```bash
docker-compose up --build
```

---

## 📖 Documentation API

Après démarrage, accédez à :
- **Swagger UI** : http://localhost:8000/docs
- **ReDoc** : http://localhost:8000/redoc

---

## 🔐 Authentification

L'API utilise **JWT Bearer Tokens**.

```http
POST /api/v1/auth/register   # Inscription
POST /api/v1/auth/login      # Connexion → retourne access_token
POST /api/v1/auth/refresh    # Renouveler le token
POST /api/v1/auth/logout     # Déconnexion
```

Header d'autorisation :
```
Authorization: Bearer <access_token>
```

---

## 📦 Endpoints Principaux

| Ressource | Méthode | Endpoint |
|-----------|---------|----------|
| Produits | GET | /api/v1/products |
| Produit | GET | /api/v1/products/{id} |
| Créer produit | POST | /api/v1/products (Admin) |
| Catégories | GET | /api/v1/categories |
| Panier | GET | /api/v1/cart |
| Ajouter au panier | POST | /api/v1/cart/items |
| Commandes | GET | /api/v1/orders |
| Créer commande | POST | /api/v1/orders |
| Paiement | POST | /api/v1/payments/checkout |
| Avis | GET | /api/v1/reviews/{product_id} |
| Discounts | POST | /api/v1/discounts/apply |

---

## 🧪 Tests

```bash
pytest tests/ -v
```

---

## ⚙️ Variables d'environnement

Voir `.env` pour la liste complète. Les variables requises sont :
- `DATABASE_URL`
- `SECRET_KEY`
- `STRIPE_SECRET_KEY`
- `STRIPE_WEBHOOK_SECRET`

---

## 📜 Licence

MIT

# Create .env file and copie / past this 
"""
# ─── Database ───────────────────────────────────────
DATABASE_URL=databsae_URL

# ─── JWT ─────────────────────────────────────────────
SECRET_KEY=
ALGORITHM=
ACCESS_TOKEN_EXPIRE_MINUTES=
REFRESH_TOKEN_EXPIRE_DAYS=

# ─── Stripe ──────────────────────────────────────────
STRIPE_SECRET_KEY=
STRIPE_PUBLISHABLE_KEY=
STRIPE_WEBHOOK_SECRET=

# ─── Redis ───────────────────────────────────────────
REDIS_URL=redis://localhost:6379/0

# ─── Email (SMTP) ────────────────────────────────────
SMTP_HOST=
SMTP_PORT=
SMTP_USER=
SMTP_PASSWORD=
EMAILS_FROM_NAME=
EMAILS_FROM_EMAIL=

# ─── App ─────────────────────────────────────────────
APP_NAME=
FRONTEND_URL=
DEBUG=True
ALLOWED_ORIGINS=http://localhost:3000,http://localhost:8000

# ─── AWS S3 (Media Storage) ──────────────────────────
AWS_ACCESS_KEY_ID=your_aws_key
AWS_SECRET_ACCESS_KEY=your_aws_secret
AWS_BUCKET_NAME=my-shopify-bucket
AWS_REGION=us-east-1

# ─── Shopify (si intégration Shopify native) ─────────
SHOPIFY_API_KEY=your_shopify_api_key
SHOPIFY_API_SECRET=your_shopify_api_secret
SHOPIFY_STORE_URL=

"""