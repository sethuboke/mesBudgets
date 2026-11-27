# Mon Budget

Application Django de suivi des recettes, dépenses, catégories et budgets.

## Installation

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Ouvrir ensuite <http://127.0.0.1:8000/>.

## Tests

```bash
python manage.py test
```

## Déploiement sur Alwaysdata

1. Dans Alwaysdata, [créez un site](https://help.alwaysdata.com/en/docs/web-hosting/sites/add-a-site/) depuis **Web > Sites > Ajouter un site** (type [Python WSGI](https://help.alwaysdata.com/en/docs/web-hosting/languages/python/configuration/#wsgi-deployment)) :
   - Type : **Python WSGI**
   - Adresse : votre nom de domaine (ou le sous-domaine Alwaysdata)
   - Chemin de l'application : chemin absolu vers `config/wsgi.py`
   - Répertoire de travail : chemin absolu vers le dossier du projet
   - Version Python : 3.12 ou supérieure
   - Environnement virtuel : chemin absolu vers l'environnement dédié au projet
2. Transférez le projet dans votre espace Alwaysdata (Git ou SFTP), sans le dossier `venv/`.
   Créez l'environnement et installez les dépendances depuis un terminal SSH :

   ```bash
   cd ~/mesBudgets
   python -m venv ~/envs/mesbudgets
   ~/envs/mesbudgets/bin/pip install -r requirements.txt
   ```

3. Dans les variables d'environnement du site Alwaysdata, définissez :
   - `DJANGO_DEBUG` : `False`
   - `DJANGO_SECRET_KEY` : une clé secrète générée pour la production (la commande `python -c "import secrets; print(secrets.token_urlsafe(50))"` en génère une)
   - `DJANGO_ALLOWED_HOSTS` : votre domaine, sans `https://` (plusieurs domaines séparés par des virgules)
   - `DJANGO_CSRF_TRUSTED_ORIGINS` : les origines complètes, avec `https://` (par exemple `https://monsite.example`)
   - `DJANGO_EMAIL_HOST`, `DJANGO_EMAIL_PORT`, `DJANGO_EMAIL_HOST_USER`, `DJANGO_EMAIL_HOST_PASSWORD`, `DJANGO_EMAIL_USE_TLS` et `DJANGO_DEFAULT_FROM_EMAIL` : les paramètres SMTP de votre fournisseur de courriel, nécessaires à la réinitialisation de mot de passe.
4. Activez le HTTPS et la redirection HTTP vers HTTPS dans les réglages du site Alwaysdata. La configuration Django utilise le `X-Forwarded-Proto` transmis par Alwaysdata pour détecter les connexions HTTPS.
5. Depuis le terminal SSH, exécutez les migrations et collectez les fichiers statiques :

   ```bash
   cd ~/mesBudgets
   ~/envs/mesbudgets/bin/python manage.py migrate
   ~/envs/mesbudgets/bin/python manage.py collectstatic --noinput
   ~/envs/mesbudgets/bin/python manage.py createsuperuser
   ```

   Les commandes d'administration utilisent les mêmes variables d'environnement que le site. Si Alwaysdata ne les rend pas disponibles en SSH, configurez-les dans la session SSH avant d'exécuter ces commandes.

La base SQLite est créée dans le dossier du projet lors de `migrate`. Elle n'est pas incluse dans les fichiers du projet à transférer ; prévoyez des sauvegardes régulières après la mise en ligne.
