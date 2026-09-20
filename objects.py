"""
objects.py
----------
Définit les objets qui tombent (pomme, orange, pièce, balle),
l'effet visuel d'explosion, et la fonction de détection de collision.
"""

import random
import pygame

from settings import WIDTH, RED, ORANGE, YELLOW, BLUE, MIN_FALL_SPEED, MAX_FALL_SPEED

# Chaque type d'objet : (nom, couleur, rayon, points)
OBJECT_TYPES = [
    ("apple", RED, 28, 10),
    ("orange", ORANGE, 26, 10),
    ("coin", YELLOW, 18, 25),
    ("ball", BLUE, 22, 10),
]


class FallingObject:
    """Un objet qui tombe du haut de l'écran vers le bas."""

    def __init__(self):
        obj_type, color, radius, points = random.choice(OBJECT_TYPES)
        self.type = obj_type
        self.color = color
        self.radius = radius
        self.points = points

        self.x = random.randint(self.radius, WIDTH - self.radius)
        self.y = -self.radius
        self.speed = random.uniform(MIN_FALL_SPEED, MAX_FALL_SPEED)

    def update(self):
        """Fait avancer l'objet vers le bas."""
        self.y += self.speed

    def draw(self, surface):
        pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), self.radius)
        # petit reflet blanc pour donner un peu de volume
        pygame.draw.circle(
            surface,
            (255, 255, 255),
            (int(self.x - self.radius * 0.3), int(self.y - self.radius * 0.3)),
            max(2, self.radius // 5),
        )

    def is_off_screen(self, height):
        return self.y - self.radius > height

    def center(self):
        return (self.x, self.y)


def check_collision(hand_position, object_position, radius):
    """
    Retourne True si la distance entre la main et l'objet
    est inférieure au rayon de collision donné.
    """
    hx, hy = hand_position
    ox, oy = object_position
    distance = ((hx - ox) ** 2 + (hy - oy) ** 2) ** 0.5
    return distance < radius


class Explosion:
    """Petit effet visuel temporaire affiché quand un objet est détruit."""

    def __init__(self, x, y, color):
        self.x = x
        self.y = y
        self.color = color
        self.radius = 10
        self.max_radius = 45
        self.alive = True

    def update(self):
        self.radius += 4
        if self.radius >= self.max_radius:
            self.alive = False

    def draw(self, surface):
        if not self.alive:
            return
        alpha_surface = pygame.Surface(
            (self.max_radius * 2, self.max_radius * 2), pygame.SRCALPHA
        )
        pygame.draw.circle(
            alpha_surface,
            (*self.color, 160),
            (self.max_radius, self.max_radius),
            self.radius,
            width=4,
        )
        surface.blit(alpha_surface, (self.x - self.max_radius, self.y - self.max_radius))