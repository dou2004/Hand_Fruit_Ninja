"""
hand_tracker.py
---------------
Détecte une main dans l'image de la webcam, détermine si elle est
ouverte ou fermée (poing), et calcule son centre à l'écran.

IMPORTANT : les versions récentes de MediaPipe (0.10.x et 1.x) ont
complètement supprimé l'ancienne API `mp.solutions.hands`. On utilise
donc ici la nouvelle API "Tasks" (`HandLandmarker`), qui est la façon
officielle et à jour de faire de la détection de main.

Cette API a besoin d'un petit fichier modèle (hand_landmarker.task,
~ 8 Mo). Il est téléchargé automatiquement au premier lancement et
mis en cache à côté de ce fichier.
"""

import os
import urllib.request

import cv2
import mediapipe as mp
from mediapipe.tasks import python as mp_python
from mediapipe.tasks.python import vision as mp_vision

from settings import FOLDED_FINGERS_FOR_FIST

# Index des landmarks pour le bout et l'articulation du milieu de chaque
# doigt (le pouce n'est pas utilisé, pour garder la détection simple).
FINGER_TIPS = [8, 12, 16, 20]   # index, majeur, annulaire, auriculaire
FINGER_PIPS = [6, 10, 14, 18]

# Connexions standard entre les 21 points d'une main (pour le dessin).
HAND_CONNECTIONS = [
    (0, 1), (1, 2), (2, 3), (3, 4),          # pouce
    (0, 5), (5, 6), (6, 7), (7, 8),          # index
    (5, 9), (9, 10), (10, 11), (11, 12),     # majeur
    (9, 13), (13, 14), (14, 15), (15, 16),   # annulaire
    (13, 17), (17, 18), (18, 19), (19, 20),  # auriculaire
    (0, 17),
]

MODEL_FILENAME = "hand_landmarker.task"
MODEL_URL = (
    "https://storage.googleapis.com/mediapipe-models/hand_landmarker/"
    "hand_landmarker/float16/1/hand_landmarker.task"
)


def ensure_model_downloaded():
    """Télécharge le modèle hand_landmarker.task s'il n'est pas déjà présent."""
    folder = os.path.dirname(os.path.abspath(__file__))
    model_path = os.path.join(folder, MODEL_FILENAME)

    if not os.path.exists(model_path):
        print("Téléchargement du modèle MediaPipe (une seule fois, ~8 Mo)...")
        try:
            urllib.request.urlretrieve(MODEL_URL, model_path)
            print("Modèle téléchargé :", model_path)
        except Exception as error:
            print("ERREUR : impossible de télécharger le modèle MediaPipe.")
            print("Vérifie ta connexion internet, ou télécharge-le manuellement ici :")
            print(MODEL_URL)
            print(f"puis place le fichier à côté de main.py sous le nom '{MODEL_FILENAME}'.")
            raise error

    return model_path


class HandTracker:
    def __init__(self, max_hands=1, detection_confidence=0.6):
        model_path = ensure_model_downloaded()

        base_options = mp_python.BaseOptions(model_asset_path=model_path)
        options = mp_vision.HandLandmarkerOptions(
            base_options=base_options,
            running_mode=mp_vision.RunningMode.VIDEO,
            num_hands=max_hands,
            min_hand_detection_confidence=detection_confidence,
            min_tracking_confidence=0.5,
        )
        self.detector = mp_vision.HandLandmarker.create_from_options(options)
        self._frame_index = 0

    def process(self, frame_bgr):
        """
        Traite une image OpenCV (format BGR) et retourne la liste des
        21 landmarks (chacun avec .x, .y, .z normalisés entre 0 et 1)
        de la première main détectée, ou None si aucune main n'est visible.
        """
        frame_rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=frame_rgb)

        # Le mode VIDEO de MediaPipe a besoin d'un timestamp croissant.
        timestamp_ms = self._frame_index * 33  # ~30 images par seconde
        self._frame_index += 1

        result = self.detector.detect_for_video(mp_image, timestamp_ms)

        if result.hand_landmarks:
            return result.hand_landmarks[0]
        return None

    def draw_landmarks(self, frame_bgr, landmarks):
        """Dessine les points et les connexions de la main sur l'image (debug/visuel)."""
        h, w = frame_bgr.shape[:2]
        points = [(int(lm.x * w), int(lm.y * h)) for lm in landmarks]

        for start_idx, end_idx in HAND_CONNECTIONS:
            cv2.line(frame_bgr, points[start_idx], points[end_idx], (0, 255, 0), 2)

        for point in points:
            cv2.circle(frame_bgr, point, 4, (0, 0, 255), -1)

    def is_fist(self, landmarks):
        """
        Retourne True si la main est considérée comme un poing fermé.

        Principe simple : pour index/majeur/annulaire/auriculaire, un doigt
        est "replié" si le bout du doigt (tip) est plus bas (y plus grand)
        que son articulation du milieu (pip). Si suffisamment de doigts
        sont repliés, on considère que c'est un poing.
        """
        folded_count = 0
        for tip_id, pip_id in zip(FINGER_TIPS, FINGER_PIPS):
            if landmarks[tip_id].y > landmarks[pip_id].y:
                folded_count += 1
        return folded_count >= FOLDED_FINGERS_FOR_FIST

    def get_hand_center(self, landmarks, frame_width, frame_height):
        """Centre approximatif de la main, en pixels (moyenne de tous ses points)."""
        avg_x = sum(lm.x for lm in landmarks) / len(landmarks)
        avg_y = sum(lm.y for lm in landmarks) / len(landmarks)
        return int(avg_x * frame_width), int(avg_y * frame_height)

    def close(self):
        self.detector.close()