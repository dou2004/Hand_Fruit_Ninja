"""
game.py
-------
Contient la classe Game, qui gère :
- la liste des objets qui tombent
- le score et les vies
- l'apparition des objets (spawn)
- l'affichage du HUD (score, vies)
- l'état "Game Over" et le redémarrage
"""

import pygame

from settings import (
    WIDTH, HEIGHT, WHITE, RED, GREEN,
    STARTING_LIVES, SPAWN_INTERVAL_MS, COLLISION_RADIUS,
)
from objects import FallingObject, Explosion, check_collision


class Game:
    def __init__(self):
        self.font_big = pygame.font.SysFont("arial", 60, bold=True)
        self.font_medium = pygame.font.SysFont("arial", 36, bold=True)
        self.font_small = pygame.font.SysFont("arial", 26)

        self.reset()

    def reset(self):
        """Réinitialise une nouvelle partie."""
        self.objects = []
        self.explosions = []
        self.score = 0
        self.lives = STARTING_LIVES
        self.game_over = False
        self.last_spawn_time = pygame.time.get_ticks()
        self.hit_text_timer = 0  # nombre de frames pendant lesquelles "HIT!" s'affiche

    def spawn_objects(self):
        """Fait apparaître un nouvel objet toutes les SPAWN_INTERVAL_MS millisecondes."""
        now = pygame.time.get_ticks()
        if now - self.last_spawn_time > SPAWN_INTERVAL_MS:
            self.objects.append(FallingObject())
            self.last_spawn_time = now

    def update(self, hand_center, is_fist):
        """Met à jour l'état du jeu à chaque frame."""
        if self.game_over:
            return

        self.spawn_objects()

        for obj in self.objects[:]:
            obj.update()

            # Objet raté : arrivé en bas de l'écran sans avoir été touché
            if obj.is_off_screen(HEIGHT):
                self.objects.remove(obj)
                self.lives -= 1
                if self.lives <= 0:
                    self.game_over = True
                continue

            # Collision : la main doit être fermée (poing) ET proche de l'objet
            if hand_center and is_fist:
                if check_collision(hand_center, obj.center(), COLLISION_RADIUS):
                    self.score += obj.points
                    self.explosions.append(Explosion(obj.x, obj.y, obj.color))
                    self.objects.remove(obj)
                    self.hit_text_timer = 10

        for exp in self.explosions[:]:
            exp.update()
            if not exp.alive:
                self.explosions.remove(exp)

        if self.hit_text_timer > 0:
            self.hit_text_timer -= 1

    def draw(self, surface, hand_center, is_fist):
        """Dessine tous les éléments du jeu sur la surface donnée."""
        for obj in self.objects:
            obj.draw(surface)

        for exp in self.explosions:
            exp.draw(surface)

        # Cercle représentant la zone de collision de la main
        if hand_center:
            color = RED if is_fist else GREEN
            pygame.draw.circle(surface, color, hand_center, COLLISION_RADIUS, width=4)

        # Texte "HIT!" temporaire au centre de l'écran
        if self.hit_text_timer > 0:
            hit_surf = self.font_medium.render("HIT!", True, RED)
            surface.blit(hit_surf, (WIDTH // 2 - hit_surf.get_width() // 2, 100))

        self.draw_hud(surface)

        if self.game_over:
            self.draw_game_over(surface)

    def draw_hud(self, surface):
        score_surf = self.font_small.render(f"SCORE: {self.score}", True, WHITE)
        surface.blit(score_surf, (20, 20))

        hearts = "❤ " * self.lives
        lives_surf = self.font_small.render(f"LIVES: {hearts}", True, WHITE)
        surface.blit(lives_surf, (20, 55))

    def draw_game_over(self, surface):
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        surface.blit(overlay, (0, 0))

        over_surf = self.font_big.render("GAME OVER", True, RED)
        surface.blit(over_surf, (WIDTH // 2 - over_surf.get_width() // 2, HEIGHT // 2 - 100))

        score_surf = self.font_medium.render(f"Score final : {self.score}", True, WHITE)
        surface.blit(score_surf, (WIDTH // 2 - score_surf.get_width() // 2, HEIGHT // 2 - 20))

        restart_surf = self.font_small.render(
            "Appuie sur R pour rejouer, ou Q pour quitter", True, WHITE
        )
        surface.blit(restart_surf, (WIDTH // 2 - restart_surf.get_width() // 2, HEIGHT // 2 + 50))