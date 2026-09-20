"""
settings.py
-----------
Toutes les constantes du jeu : dimensions, couleurs, vitesses, etc.
Centraliser les réglages ici permet de modifier facilement le jeu
sans toucher au reste du code.
"""

# --- Fenêtre du jeu ---
WIDTH = 900
HEIGHT = 650
FPS = 30

# --- Webcam ---
CAM_INDEX = 0  # 0 = webcam par défaut. Change en 1 ou 2 si tu as plusieurs caméras.

# --- Couleurs (R, G, B) ---
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (220, 30, 30)
GREEN = (30, 200, 80)
YELLOW = (240, 200, 30)
BLUE = (40, 120, 220)
ORANGE = (255, 140, 0)

# --- Règles du jeu ---
STARTING_LIVES = 3
COLLISION_RADIUS = 60          # rayon du cercle de collision autour de la main
SPAWN_INTERVAL_MS = 900        # un nouvel objet apparaît toutes les X millisecondes
MIN_FALL_SPEED = 4
MAX_FALL_SPEED = 9

# --- Détection du poing ---
# Nombre minimum de doigts repliés (sur 4 : index, majeur, annulaire, auriculaire)
# pour considérer que la main forme un poing.
FOLDED_FINGERS_FOR_FIST = 3