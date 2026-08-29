# Heaven's Touch — Site vitrine & réservation

Site vitrine responsive pour le restaurant **Heaven's Touch** : présentation
du menu et des recettes, comptes clients, réservation de table en ligne
avec gestion de capacité (40 tables / 120 places), et confirmation par
email. Backend Flask, frontend HTML/CSS/JS vanilla, contenu éditorial
géré via des fichiers Excel versionnés dans Git, comptes et réservations
stockés dans une base Postgres hébergée (Neon). Déploiement automatique
sur **Vercel**, connecté au dépôt **GitHub**.

---

## 1. Stack technique

| Couche | Techno |
|---|---|
| Frontend | HTML5 / CSS3 / JS vanilla (mobile-first, thème rouge) |
| Backend | Python 3 / Flask (`app.py` à la racine) |
| Contenu éditable | Fichiers `.xlsx` via `openpyxl`, versionnés dans Git |
| Comptes & réservations | Postgres hébergé (Neon) via `DATABASE_URL` |
| Auth | Flask-Login + bcrypt |
| Emails | `smtplib` (SMTP Gmail) |
| Hébergement | Vercel, connecté à GitHub (déploiement auto à chaque `git push`) |

---

## 2. Arborescence du projet

```
heavens-touch/
│
├── app.py                     # Point d'entrée Flask — détecté nativement par Vercel
├── config.py                  # Constantes: chemins Excel, capacité resto, lecture des variables d'env
├── requirements.txt           # Dépendances Python
├── vercel.json                # Configuration Vercel (maxDuration de la fonction)
├── .env.example                # Modèle des variables d'environnement (jamais le vrai .env)
├── .gitignore
├── .vercelignore
├── README.md                  # Ce fichier
│
├── database/
│   ├── init_content.py        # Génère les .xlsx (en-têtes + données de démo) — exécuté en local
│   ├── init_schema.py         # Crée les tables Postgres (accounts, bookings) — exécuté une seule fois
│   ├── recipes.xlsx            # Colonnes: name, description, ingredients, image
│   ├── plates.xlsx             # Colonnes: name, description, image
│   ├── schedules.xlsx          # Colonnes: day, opening_hour, closing_hour, note
│   └── contact.xlsx            # Colonnes: label, value
│
├── models/
│   ├── db.py                    # Connexion Postgres partagée (utilitaire interne)
│   ├── excel_store.py          # Lecture générique des .xlsx (lecture seule en prod)
│   ├── accounts_model.py       # CRUD comptes (Postgres), hash/verify bcrypt, classe User (Flask-Login)
│   └── booking_model.py        # Créneaux, capacité 40 tables/120 places, création/annulation
│
├── routes/
│   ├── main_routes.py          # / (accueil), /recettes, /plats
│   ├── auth_routes.py          # /register, /login, /logout
│   ├── booking_routes.py       # /booking, /mes-reservations, /booking/<id>/cancel
│   └── api_routes.py           # /api/slots — disponibilité des créneaux en AJAX
│
├── services/
│   └── mailer.py               # Envoi email de confirmation/annulation (smtplib)
│
├── templates/                  # Jinja2 : base.html, index.html, recipes.html, plates.html,
│   │                            # booking.html, my_bookings.html, login.html, register.html
│   └── partials/
│       ├── navbar.html
│       └── footer.html
│
└── static/
    ├── css/ (variables, base, components, pages/home|booking|auth)
    ├── js/  (booking.js, auth.js, ui.js)
    └── images/ (placeholders/, plates/, recipes/, README_IMAGES.txt)
```

> Note : `models/db.py` est un petit utilitaire interne (connexion Postgres
> partagée entre `accounts_model.py` et `booking_model.py`), ajouté pour
> éviter la duplication de code — il ne fait pas partie du plan initial
> mais reste dans l'esprit de l'arborescence prévue.

---

## 3. Installation et lancement en local

### 3.1 Prérequis

- Python 3.11+
- Une base Postgres accessible (ex: [Neon](https://neon.tech), offre gratuite suffisante)
- Un compte Gmail avec un **mot de passe d'application** pour l'envoi d'emails

### 3.2 Étapes

```bash
# 1. Cloner le dépôt et se placer dedans
git clone <url-du-depot> heavens-touch
cd heavens-touch

# 2. Créer un environnement virtuel (recommandé)
python3 -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate

# 3. Installer les dépendances
pip install -r requirements.txt

# 4. Configurer les variables d'environnement
cp .env.example .env
# Puis éditer .env avec vos vraies valeurs :
#   DATABASE_URL, SMTP_USER, SMTP_PASSWORD, SECRET_KEY

# 5. Générer le contenu Excel de démo (déjà fait dans ce dépôt — à relancer
#    uniquement si vous voulez régénérer des données de démonstration fraîches)
python database/init_content.py

# 6. Créer les tables Postgres (une seule fois, contre la base distante)
python database/init_schema.py

# 7. Lancer le site en local
python app.py

# 8. Ouvrir dans le navigateur
http://127.0.0.1:5000
```

---

## 4. Édition du contenu (menu, recettes, horaires, contact)

Le contenu éditorial n'est **pas** géré depuis une interface d'admin web :
il vit dans les fichiers `.xlsx` du dossier `database/`, ouverts et
modifiés directement dans Excel / LibreOffice / Google Sheets (export
`.xlsx`), puis republiés par Git.

1. Ouvrez `database/plates.xlsx` (ou `recipes.xlsx`, `schedules.xlsx`, `contact.xlsx`).
2. Modifiez les lignes (ajout, suppression, édition de texte, chemin d'image).
3. Enregistrez le fichier.
4. Publiez la mise à jour :
   ```bash
   git add .
   git commit -m "maj menu / horaires / contact"
   git push
   ```
5. Vercel redéploie automatiquement la branche principale.

Pour remplacer les images placeholder, voir `static/images/README_IMAGES.txt`.

> **Important** : ces fichiers ne sont éditables qu'en local. Le
> filesystem de déploiement Vercel est en lecture seule (hors `/tmp`,
> éphémère) — aucune route Flask ne peut donc écrire dans les `.xlsx` en
> production. Seuls les comptes et réservations (Postgres) sont modifiés
> en production, via les routes de l'application.

---

## 5. Déploiement sur Vercel

### 5.1 Principe

Vercel détecte automatiquement une app Flask via `requirements.txt` et
`app.py` à la racine : aucune configuration de routing supplémentaire
n'est nécessaire, l'app devient une unique Vercel Function.

### 5.2 Mise en place (une seule fois)

1. Poussez ce dépôt sur GitHub.
2. Sur [vercel.com](https://vercel.com), créez un nouveau projet et
   importez le dépôt GitHub.
3. Dans **Project → Settings → Environment Variables**, ajoutez :
   ```
   DATABASE_URL=postgresql://user:pass@host/dbname
   SMTP_USER=mrtes@gmail.com
   SMTP_PASSWORD=votre-mot-de-passe-application-gmail
   SECRET_KEY=une-chaine-aleatoire-longue-et-unique
   ```
4. Déployez. Vercel construit et publie automatiquement l'app.

### 5.3 Mises à jour suivantes

Chaque `git push` sur la branche principale redéploie automatiquement la
production ; un push sur une autre branche crée un déploiement de
prévisualisation (preview).

### 5.4 Limites à connaître

- Pas de processus persistant ni de tâche de fond : chaque requête est
  traitée par une fonction serverless stateless.
- Timeout d'exécution strict (10 s plan gratuit, 60 s plan Pro) — l'envoi
  SMTP doit rester rapide.
- Filesystem du déploiement en lecture seule (hors `/tmp`, éphémère) : les
  `.xlsx` ne peuvent être modifiés qu'en local puis republiés par Git.

---

## 6. Règle de capacité du restaurant

Chaque créneau de réservation (généré toutes les 30 minutes à partir des
horaires définis dans `schedules.xlsx`) est plafonné à :

- **120 places** au total (somme des convives des réservations confirmées) ;
- **40 tables** utilisées au maximum.

La logique complète est dans `models/booking_model.py`
(`can_book`, `create_booking`, `cancel_booking`).

---

## 7. Ce qui reste en placeholder / à personnaliser

- Toutes les images (`static/images/`) — voir `README_IMAGES.txt`.
- Le texte de présentation du restaurant (`templates/index.html`, sections
  hero et ambition).
- Adresse, téléphone, email publics (`database/contact.xlsx`) — seul
  `sender_email_bookings = mrtes@gmail.com` est une donnée réelle,
  utilisée comme expéditeur des emails de confirmation.
- Nuances précises des couleurs secondaires (bleu/or) — modifiables dans
  `static/css/variables.css`.
- Fournisseur Postgres définitif (Neon proposé par défaut).
