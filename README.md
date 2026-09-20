# Hand Fruit Ninja 🖐️🍎

Jeu type *Fruit Ninja* contrôlé par la webcam : tu fermes le poing devant ta
caméra pour "frapper" les objets qui tombent.

## Structure du projet

```
hand_game/
│
├── main.py            → Point d'entrée. Boucle principale : webcam, jeu, affichage.
├── hand_tracker.py     → Détection de la main avec MediaPipe (poing / main ouverte).
├── game.py             → Logique du jeu : score, vies, spawn, HUD, game over.
├── objects.py          → Les objets qui tombent + collision + effet d'explosion.
├── settings.py         → Toutes les constantes (couleurs, vitesses, tailles...).
├── requirements.txt    → Liste des bibliothèques Python nécessaires.
└── README.md           → Ce fichier.
```

## Installation

### 1. Créer un environnement virtuel

```bash
python -m venv venv
```

Activation :

- **Windows** :
  ```bash
  venv\Scripts\activate
  ```
- **macOS / Linux** :
  ```bash
  source venv/bin/activate
  ```

### 2. Installer les dépendances

```bash
pip install -r requirements.txt
```

ou directement :

```bash
pip install opencv-python mediapipe pygame numpy
```

### 3. Lancer le jeu

```bash
python main.py
```

## ⚠️ Compatibilité MediaPipe

Les versions récentes de `mediapipe` (0.10.x et 1.x) ont **supprimé**
l'ancienne API `mp.solutions.hands` (erreur `AttributeError: module
'mediapipe' has no attribute 'solutions'`). Ce projet utilise donc la
nouvelle API officielle **MediaPipe Tasks** (`HandLandmarker`), qui reste
compatible avec les versions actuelles de Python, y compris 3.13.

Cette nouvelle API a besoin d'un petit fichier modèle
(`hand_landmarker.task`, ~8 Mo). `hand_tracker.py` le télécharge
**automatiquement** au tout premier lancement (il faut donc une connexion
internet la première fois) et le garde dans le dossier du projet pour les
lancements suivants.

Si le téléchargement automatique échoue (pare-feu, proxy...), télécharge
le fichier manuellement puis place-le à côté de `main.py` :

```
https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task
```

Si `pip install mediapipe` échoue carrément sur ta version de Python,
vérifie ta version avec `python --version` et installe si besoin Python
3.10, 3.11 ou 3.12 dans un nouvel environnement virtuel.

## Comment jouer

- Place ta main devant la webcam.
- Un cercle **vert** apparaît autour de ta main quand elle est ouverte.
- Ferme le poing (👊) : le cercle devient **rouge**.
- Déplace ta main (poing fermé) sur un objet qui tombe pour le détruire.
- Tu as 3 vies : chaque objet raté (qui touche le bas de l'écran) t'en fait
  perdre une.
- Quand tu n'as plus de vies : écran **Game Over**.
  - **R** : rejouer
  - **Q** : quitter

## Détails techniques utiles

- `is_fist()` (dans `hand_tracker.py`) compte combien de doigts (index,
  majeur, annulaire, auriculaire) sont repliés en comparant la position du
  bout du doigt à celle de son articulation du milieu. Si au moins 3 doigts
  sur 4 sont repliés → poing détecté.
- `get_hand_center()` calcule le centre de la main en faisant la moyenne de
  tous les points détectés par MediaPipe.
- `check_collision()` (dans `objects.py`) calcule la distance entre le
  centre de la main et le centre de l'objet ; si elle est inférieure au
  rayon de collision (`COLLISION_RADIUS` dans `settings.py`), il y a
  destruction.

## Pistes d'amélioration (optionnel)

- Ajouter des sons (`pygame.mixer`) pour le coup et l'explosion.
- Ajouter une bombe 💣 qui fait perdre une vie si on la touche.
- Ajouter un niveau de difficulté qui augmente avec le score.
