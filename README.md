# Intrusion Detection

Gestion de la détection d'une intrusion sur un réseau local.
ENSAK, cycle ingénieur S5, Équipe 3. Module « Systèmes d'information et technologies des bases de données ».

Application **Streamlit + MySQL (XAMPP)**. Un événement est enregistré, comparé aux règles de détection, transformé en alerte, puis traité jusqu'à la clôture. Les données de démonstration sont fictives et déjà dans le script SQL.

## Structure

```
Home.py                       point d'entrée : connexion + menu selon le rôle
core/                         code commun
  db.py                       connexion MySQL (fonctions lire / ecrire)
  auth.py                     connexion, hachage des mots de passe, rôles
  detection.py                règles, seuil, création des alertes
  ui.py                       style et composants d'affichage
pages/                        un fichier = un écran (9 écrans)
sql/intrusion_detection.sql   tables + données complètes (à importer)
.streamlit/config.toml        télémétrie désactivée + thème
requirements.txt              liste imposée par la professeure (ne pas modifier)
```

## Installation

Dépôt : https://github.com/mohamed-barouch/projet_intrusion_detection.git

> Copier **seulement les commandes** (les blocs gris), jamais le début de ligne `PS C:\...>` ni `(venv)`. Chaque bloc se colle d'un coup dans le terminal de VS Code (PowerShell). Faire les étapes **dans l'ordre**.

### Avant de commencer : outils à installer une seule fois

- **Git**, **XAMPP** (MySQL + phpMyAdmin) et **Python 3.12**.
- Python 3.12 est obligatoire : `requirements.txt` impose `numpy<2.0`, qui n'existe pas pour Python 3.13 ni 3.14.

### Étape 1 : installer Python 3.12 (seulement s'il manque)

Vérifier d'abord :
```
py -3.12 --version
```
Si la réponse n'est pas `Python 3.12.x` :
```
winget install Python.Python.3.12 --source winget
```
Puis **fermer complètement VS Code et le rouvrir**, et refaire la vérification. (Sans winget : installateur Windows 64 bits sur python.org, en cochant « Add python.exe to PATH ».)

### Étape 2 : récupérer le projet

```
git clone https://github.com/mohamed-barouch/projet_intrusion_detection.git
cd projet_intrusion_detection
dir
```
`dir` doit montrer `Home.py`. Sinon, on n'est pas dans le bon dossier.

### Étape 3 : environnement Python et bibliothèques

```
py -3.12 -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
pip install pyarrow==20.0.0
```
- `(venv)` doit apparaître au début de la ligne après la deuxième commande.
- La quatrième commande évite l'erreur `pyarrow requires NumPy 2.0 or newer` (Streamlit installe un pyarrow trop récent pour `numpy<2.0`). Ne pas modifier `requirements.txt`.
- Si PowerShell refuse l'activation (scripts désactivés) : `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`, puis refaire la deuxième commande.

### Étape 4 : base de données (XAMPP)

1. Dans XAMPP, bouton **Start** sur **MySQL** (arrêter avant tout autre MySQL qui utilise le port 3306, par exemple MySQL80 ou WAMP).
2. Importer la base, par l'une de ces deux méthodes :
   - **phpMyAdmin** : http://localhost/phpmyadmin, onglet **Importer**, choisir `sql/intrusion_detection.sql`, **Exécuter**.
   - **Terminal** (XAMPP dans son dossier par défaut), depuis le dossier du projet :
```
C:\xampp\mysql\bin\mysql.exe -u root --default-character-set=utf8mb4 -e "source sql/intrusion_detection.sql"
```

Le script supprime et recrée la base `intrusion_detection`, crée les 10 tables et insère les données : on peut le rejouer à volonté (remise à zéro de la démo). Vérification dans l'onglet SQL de phpMyAdmin : 189 événements, 18 alertes, 32 équipements, 15 utilisateurs.

### Étape 5 : lancer l'application

```
python -m streamlit run Home.py
```
Si Streamlit demande une adresse e-mail au premier lancement : laisser vide et appuyer sur Entrée. Le navigateur s'ouvre sur la connexion (si le port 8501 est occupé, Streamlit ouvre 8502 : c'est normal).

## Lancements suivants

MySQL démarré dans XAMPP, puis :
```
cd projet_intrusion_detection
venv\Scripts\activate
python -m streamlit run Home.py
```

## Comptes de démonstration

| Identifiant | Mot de passe | Rôle |
|---|---|---|
| admin | admin123 | administrateur : tout |
| analyste | analyste123 | analyste : supervision, traitement des alertes, simulation |
| lecteur | lecteur123 | lecteur : consultation seulement |

Comptes personnels des membres : mot de passe `demo1234`.

## Test rapide (ce qu'il faut voir fonctionner)

1. Connexion `admin` / `admin123` : le tableau de bord s'affiche.
2. Menu **Simulation** : choisir un scénario et un équipement, lancer.
3. Menu **Alertes** : une alerte « ouverte » apparaît, avec sa fiche et la règle déclenchée.
4. **Ajouter une action** : l'alerte passe en « en cours ».
5. **Clôturer l'alerte** avec un commentaire : elle passe en « clôturée ».

## Connexion à MySQL

Les paramètres sont dans `core/db.py` : hôte `localhost`, port `3306`, utilisateur `root`, mot de passe vide, base `intrusion_detection`. C'est la configuration par défaut de XAMPP au laboratoire. **Ne jamais écrire un vrai mot de passe MySQL dans le code ni sur GitHub.**

## Problèmes fréquents

| Message ou symptôme | Cause | Solution |
|---|---|---|
| `No suitable Python runtime found` | Python 3.12 n'est pas installé | installer Python 3.12, fermer et rouvrir le terminal |
| `numpy ... requires GCC >= 8.4` pendant `pip install` | environnement en Python 3.13 ou 3.14 | refaire l'environnement avec `py -3.12 -m venv venv` |
| `No module named streamlit` | l'environnement n'est pas activé, ou les bibliothèques sont dans un autre Python | `venv\Scripts\activate`, vérifier `(venv)`, puis `pip install -r requirements.txt` |
| `ImportError: pyarrow requires NumPy 2.0 or newer` | pyarrow trop récent | `pip install pyarrow==20.0.0` (étape 3) |
| `requirements.txt` introuvable | mauvais dossier | `cd projet_intrusion_detection`, puis `dir` doit montrer `Home.py` |
| erreur de connexion MySQL | MySQL non démarré dans XAMPP, ou base non importée | démarrer MySQL, puis importer `sql/intrusion_detection.sql` |
| `venv\Scripts\activate` refusé | exécution de scripts désactivée dans PowerShell | `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` |
| le port 8501 est occupé | une autre instance tourne | Streamlit ouvre 8502 : c'est normal |