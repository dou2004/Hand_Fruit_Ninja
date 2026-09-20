"""
main.py
-------
Point d'entrée du jeu.
Ouvre la webcam, lance la détection de main (MediaPipe), et fait tourner
la boucle principale du jeu (Pygame).

Lancer avec :
    python main.py
"""

import sys

import cv2
import numpy as np
import pygame

from settings import WIDTH, HEIGHT, FPS, CAM_INDEX
from hand_tracker import HandTracker
from game import Game


def open_webcam():
    """Ouvre la webcam et vérifie qu'elle fonctionne bien."""
    cap = cv2.VideoCapture(CAM_INDEX)
    if not cap.isOpened():
        print("ERREUR : impossible d'ouvrir la webcam.")
        print("Vérifie que :")
        print("  - aucune autre application n'utilise déjà la webcam")
        print("  - CAM_INDEX dans settings.py correspond bien à ta caméra (0, 1, 2...)")
        sys.exit(1)
    return cap


def cv2_frame_to_pygame_surface(frame_bgr):
    """Convertit une image OpenCV (BGR) en surface Pygame affichable."""
    frame_rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
    frame_rgb = np.rot90(frame_rgb)  # Pygame attend un tableau (largeur, hauteur, ...)
    surface = pygame.surfarray.make_surface(frame_rgb)
    surface = pygame.transform.flip(surface, True, False)
    return surface


def main():
    # --- Initialisation ---
    cap = open_webcam()
    tracker = HandTracker()

    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Hand Fruit Ninja")
    clock = pygame.time.Clock()

    game = Game()

    running = True
    while running:
        # --- Gestion des événements Pygame ---
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_q:
                    running = False
                elif event.key == pygame.K_r and game.game_over:
                    game.reset()

        # --- Lecture de la webcam ---
        success, frame = cap.read()
        if not success:
            print("ERREUR : impossible de lire une image depuis la webcam.")
            break

        frame = cv2.flip(frame, 1)  # effet miroir : plus naturel pour jouer
        frame = cv2.resize(frame, (WIDTH, HEIGHT))

        # --- Détection de la main ---
        hand_landmarks = tracker.process(frame)
        hand_center = None
        fist = False

        if hand_landmarks:
            hand_center = tracker.get_hand_center(hand_landmarks, WIDTH, HEIGHT)
            fist = tracker.is_fist(hand_landmarks)
            tracker.draw_landmarks(frame, hand_landmarks)

        # --- Mise à jour du jeu ---
        game.update(hand_center, fist)

        # --- Affichage ---
        webcam_surface = cv2_frame_to_pygame_surface(frame)
        screen.blit(webcam_surface, (0, 0))
        game.draw(screen, hand_center, fist)

        pygame.display.flip()
        clock.tick(FPS)

    # --- Nettoyage ---
    cap.release()
    tracker.close()
    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()