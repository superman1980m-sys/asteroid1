"""Игра «Астероиды» — точка входа, отрисовка и главный цикл (pygame)."""
import os

import pygame

from src import settings as cfg
from src.world import World


def load_image(name):
    """Загрузить изображение из папки ресурсов с прозрачностью."""
    path = os.path.join(cfg.ASSETS_DIR, name)
    return pygame.image.load(path).convert_alpha()


class Game:
    """Окно игры: обработка ввода, отрисовка и главный цикл."""

    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((cfg.WIDTH, cfg.HEIGHT))
        pygame.display.set_caption(cfg.TITLE)
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("dejavusans,arial", 24, bold=True)
        self.world = World()
        self.load_resources()
        self.debris_x = 0.0      # смещение движущегося фона
        self.running = True

    def load_resources(self):
        """Загрузить все изображения."""
        self.bg = load_image("background.png")
        self.debris = load_image("debris.png")
        self.ship_img = load_image("ship.png")
        self.ship_thrust_img = load_image("ship_thrust.png")
        self.asteroid_img = load_image("asteroid.png")
        self.missile_img = load_image("missile.png")
        self.life_img = load_image("life.png")
        self.splash = load_image("splash.png")
        sheet = load_image("explosion.png")
        size = cfg.EXPLOSION_FRAME_SIZE
        # «тайловая» анимация: режем спрайт-лист на кадры
        self.explosion_frames = [
            sheet.subsurface((i * size, 0, size, size))
            for i in range(cfg.EXPLOSION_FRAMES)]
        self.splash_rect = self.splash.get_rect(
            center=(cfg.WIDTH // 2, cfg.HEIGHT // 2))

    # ------------------------------------------------------------ ввод
    def handle_events(self):
        """Обработать события окна, мыши и клавиатуры."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                # игра стартует только при щелчке по прямоугольнику заставки
                if (self.world.state == cfg.STATE_SPLASH
                        and self.splash_rect.collidepoint(event.pos)):
                    self.world.start()
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                self.world.shoot()
        keys = pygame.key.get_pressed()
        ship = self.world.ship
        ship.turn = int(keys[pygame.K_RIGHT]) - int(keys[pygame.K_LEFT])
        ship.thrusting = bool(keys[pygame.K_UP])

    # ------------------------------------------------------------ рисование
    def draw_sprite(self, image, x, y, angle):
        """Нарисовать изображение по центру (x, y), повернув на angle град.

        На краях поля спрайт рисуется дважды, чтобы он плавно «перетекал»
        через границу (тороидальная геометрия).
        """
        rotated = pygame.transform.rotate(image, -angle)
        rect = rotated.get_rect(center=(x, y))
        for dx in (-cfg.WIDTH, 0, cfg.WIDTH):
            for dy in (-cfg.HEIGHT, 0, cfg.HEIGHT):
                self.screen.blit(rotated, rect.move(dx, dy))

    def draw_background(self, dt):
        """Неподвижный фон и полупрозрачные астероиды, плывущие влево."""
        self.screen.blit(self.bg, (0, 0))
        self.debris_x = (self.debris_x - cfg.DEBRIS_SPEED * dt) % cfg.WIDTH
        x = int(self.debris_x)
        self.screen.blit(self.debris, (x - cfg.WIDTH, 0))
        self.screen.blit(self.debris, (x, 0))

    def draw_hud(self):
        """Жизни (слева сверху) и очки (справа сверху)."""
        lives = self.font.render("Жизни: ", True, (255, 255, 255))
        self.screen.blit(lives, (15, 12))
        for i in range(self.world.lives):
            self.screen.blit(self.life_img,
                             (15 + lives.get_width() + i * 28, 14))
        score = self.font.render(f"Очки: {self.world.score}", True,
                                 (255, 255, 255))
        self.screen.blit(score, (cfg.WIDTH - score.get_width() - 15, 12))

    def draw_world(self):
        """Нарисовать игровые объекты (только во время игры)."""
        w = self.world
        for a in w.asteroids:
            self.draw_sprite(self.asteroid_img, a.x, a.y, a.angle)
        for m in w.missiles:
            self.draw_sprite(self.missile_img, m.x, m.y, m.angle)
        # во время неуязвимости корабль мигает
        blink_off = w.ship.invuln > 0 and int(w.ship.invuln * 10) % 2 == 0
        if not blink_off:
            img = self.ship_thrust_img if w.ship.thrusting else self.ship_img
            self.draw_sprite(img, w.ship.x, w.ship.y, w.ship.angle)
        for e in w.explosions:
            last = cfg.EXPLOSION_FRAMES - 1
            frame = self.explosion_frames[min(e.frame, last)]
            self.draw_sprite(frame, e.x, e.y, 0)

    def draw(self, dt):
        """Нарисовать весь кадр."""
        self.draw_background(dt)
        if self.world.state == cfg.STATE_PLAYING:
            self.draw_world()
        else:
            self.screen.blit(self.splash, self.splash_rect)
        self.draw_hud()
        pygame.display.flip()

    # ------------------------------------------------------------ цикл
    def run(self):
        """Главный цикл игры."""
        while self.running:
            dt = min(self.clock.tick(cfg.FPS) / 1000.0, 0.05)
            self.handle_events()
            self.world.update(dt)
            self.draw(dt)
        pygame.quit()


if __name__ == "__main__":
    Game().run()
