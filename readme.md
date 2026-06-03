# PDF Studio

Application desktop pour **découper**, **fusionner** et **compresser** des fichiers PDF. Interface graphique avec CustomTkinter, thème naturel (olive / sauge / beige / crème).

---

## Fonctionnalités

### Découper
- **Mode simple** : coupe un PDF en **2 fichiers**
  - PDF 1 : du début jusqu’à la page avant la coupure
  - PDF 2 : de la page de coupure jusqu’à la fin
- **Mode avancé** :
  - **Nombre de fichiers** (obligatoire) → répartition équitable des pages
  - **Pages par fichier** (optionnel) → découpe par blocs de X pages ; si renseigné, ce réglage prime sur le nombre de fichiers
- Préfixe personnalisable et dossier de sortie optionnel

### Fusionner & compresser
- Fusion de **plusieurs PDF** dans l’ordre choisi (ajout, suppression, monter / descendre)
- **3 niveaux de compression** (PyMuPDF) :
  - **Légère** — fusion rapide
  - **Équilibrée** — recompression des images
  - **Maximum** — taille minimale (qualité image réduite)
- Affichage de la taille avant / après fusion

---

## Prérequis

- **Python 3.10+** (testé avec 3.11)
- Windows, macOS ou Linux (interface tkinter)

---

## Installation

### 1. Cloner ou télécharger le projet

```bash
git clone https://github.com/adalys2007/pdf-splitter-gui.git
cd pdf-splitter-gui
```

*(Adaptez le chemin si votre dossier s’appelle autrement, ex. `pdf slider`.)*

### 2. Créer un environnement virtuel (recommandé)

**Windows (PowerShell) :**

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

**macOS / Linux :**

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 3. Lancer l’application

**Windows :**

```powershell
.\venv\Scripts\python.exe slide.py
```

**macOS / Linux :**

```bash
python slide.py
```

> **Important :** utilisez le Python du **venv** après `pip install -r requirements.txt`.  
> Lancer avec le Python système (`python slide.py` sans venv) peut provoquer l’erreur *PyMuPDF introuvable* pour la fusion. L’app tente de charger le venv local automatiquement, mais l’installation dans le venv reste la méthode fiable.

---

## Dépendances

| Paquet        | Rôle                                      |
|---------------|-------------------------------------------|
| `customtkinter` | Interface graphique moderne            |
| `PyPDF2`      | Découpage PDF                             |
| `pymupdf`     | Fusion et compression (import `fitz`)   |

Liste figée dans [`requirements.txt`](requirements.txt).

---

## Utilisation rapide

### Découper
1. Onglet **Découper** → **Parcourir** pour choisir un PDF.
2. **Mode simple** : réglez la page de coupure (le 2ᵉ PDF commence à cette page).
3. **Mode avancé** : activez le switch, indiquez le nombre de fichiers et éventuellement les pages par fichier.
4. **Découper le PDF** → fichiers dans le dossier de sortie (par défaut `output` à côté du PDF).

### Fusionner
1. Onglet **Fusionner** → **+ Ajouter** pour sélectionner plusieurs PDF.
2. Réordonnez si besoin (**Monter** / **Descendre**).
3. **Enregistrer sous** pour le fichier de sortie.
4. Choisissez le niveau de **compression**.
5. **Fusionner & compresser**.

---

## Exécutable Windows (optionnel)

Un fichier `slide.spec` est fourni pour PyInstaller :

```powershell
pip install pyinstaller
.\venv\Scripts\pyinstaller.exe slide.spec
```

L’exécutable se trouve dans `dist\slide.exe`.

---

## Structure du projet

```
pdf slider/
├── slide.py           # Application principale
├── requirements.txt   # Dépendances pip
├── README.md          # Documentation
├── slide.spec         # Config PyInstaller (optionnel)
└── venv/              # Environnement virtuel (local, non versionné conseillé)
```

---

## Dépannage

| Problème | Solution |
|----------|----------|
| `PyMuPDF introuvable` / fusion impossible | `pip install pymupdf` dans le venv, puis `.\venv\Scripts\python.exe slide.py` |
| `ModuleNotFoundError: customtkinter` | `pip install -r requirements.txt` |
| Coupure simple : « page invalide » | Choisir une page entre **2** et le nombre total de pages |
| Fusion : taille peu réduite | Passer en compression **Maximum** (PDF surtout texte = peu de gain) |

---

## Licence

Projet personnel / éducatif. Vérifiez les licences de PyPDF2 et PyMuPDF pour un usage commercial.
