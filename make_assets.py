"""Генератор графических ресурсов игры «Астероиды».

Запускается один раз: python make_assets.py
Создаёт в папке assets/ все изображения, которые нужны игре.
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter

ASSETS_DIR = "assets"
random.seed(7)


def save(img, name):
    """Сохранить изображение в папку assets."""
    img.save(os.path.join(ASSETS_DIR, name))


def make_background(w=900, h=600):
    """Неподвижный фон: тёмный космос со звёздами и туманностью."""
    img = Image.new("RGB", (w, h), (4, 6, 18))
    d = ImageDraw.Draw(img)
    nebula = Image.new("RGB", (w, h), (0, 0, 0))
    nd = ImageDraw.Draw(nebula)
    for _ in range(14):
        x, y = random.randint(0, w), random.randint(0, h)
        r = random.randint(80, 200)
        col = random.choice([(40, 20, 80), (15, 40, 90), (60, 20, 60)])
        nd.ellipse((x - r, y - r, x + r, y + r), fill=col)
    nebula = nebula.filter(ImageFilter.GaussianBlur(70))
    img = Image.blend(img, nebula, 0.6)
    d = ImageDraw.Draw(img)
    for _ in range(260):
        x, y = random.randint(0, w - 1), random.randint(0, h - 1)
        b = random.randint(110, 255)
        d.point((x, y), fill=(b, b, min(255, b + 20)))
    save(img, "background.png")


def make_debris(w=900, h=600):
    """Динамический фон: полупрозрачные астероиды, бесшовный по горизонтали."""
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for _ in range(18):
        cx, cy = random.randint(0, w), random.randint(0, h)
        r = random.randint(14, 40)
        for dx in (-w, 0, w):  # дублируем для бесшовной склейки
            pts = []
            for k in range(11):
                a = 2 * math.pi * k / 11
                rr = r * random.uniform(0.7, 1.1)
                pts.append((cx + dx + rr * math.cos(a), cy + rr * math.sin(a)))
            d.polygon(pts, fill=(170, 170, 190, 70),
                      outline=(210, 210, 230, 110))
    save(img, "debris.png")


def make_asteroid(size=80):
    """Спрайт астероида."""
    s = size * 4
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    c = s / 2
    pts = []
    n = 14
    for k in range(n):
        a = 2 * math.pi * k / n
        r = c * random.uniform(0.78, 0.97)
        pts.append((c + r * math.cos(a), c + r * math.sin(a)))
    d.polygon(pts, fill=(110, 95, 82, 255), outline=(60, 50, 44, 255))
    for _ in range(7):
        x = random.uniform(c * 0.5, c * 1.5)
        y = random.uniform(c * 0.5, c * 1.5)
        r = random.uniform(s * 0.05, s * 0.11)
        d.ellipse((x - r, y - r, x + r, y + r), fill=(80, 68, 58, 255),
                  outline=(140, 125, 110, 255), width=3)
    img = img.resize((size, size), Image.LANCZOS)
    save(img, "asteroid.png")


def ship_image(thrust, size=64):
    """Нарисовать корабль (нос смотрит ВПРАВО, угол 0 градусов)."""
    k = 4
    s = size * k
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    c = s / 2
    if thrust:
        d.polygon([(c - 0.30 * s, c - 0.09 * s), (c - 0.48 * s, c),
                   (c - 0.30 * s, c + 0.09 * s)], fill=(255, 150, 30, 255))
        d.polygon([(c - 0.30 * s, c - 0.05 * s), (c - 0.40 * s, c),
                   (c - 0.30 * s, c + 0.05 * s)], fill=(255, 245, 160, 255))
    body = [(c + 0.42 * s, c), (c - 0.30 * s, c - 0.26 * s),
            (c - 0.18 * s, c), (c - 0.30 * s, c + 0.26 * s)]
    d.polygon(body, fill=(190, 200, 225, 255), outline=(60, 80, 130, 255))
    d.line(body + [body[0]], fill=(60, 80, 130, 255), width=5)
    d.ellipse((c + 0.02 * s, c - 0.07 * s, c + 0.2 * s, c + 0.07 * s),
              fill=(60, 160, 255, 255))
    img = img.resize((size, size), Image.LANCZOS)
    save(img, "ship_thrust.png" if thrust else "ship.png")


def make_missile(w=22, h=8):
    """Ракета (нос вправо)."""
    k = 6
    img = Image.new("RGBA", (w * k, h * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    W, H = w * k, h * k
    d.polygon([(W, H / 2), (W * 0.7, 0), (0, H * 0.15), (0, H * 0.85),
               (W * 0.7, H)], fill=(255, 90, 70, 255),
              outline=(255, 220, 200, 255))
    img = img.resize((w, h), Image.LANCZOS)
    save(img, "missile.png")


def make_explosion(frame=96, frames=12):
    """Спрайт-лист взрыва: frames кадров в одной строке."""
    sheet = Image.new("RGBA", (frame * frames, frame), (0, 0, 0, 0))
    rnd = random.Random(3)
    for i in range(frames):
        t = i / (frames - 1)
        fr = Image.new("RGBA", (frame, frame), (0, 0, 0, 0))
        d = ImageDraw.Draw(fr)
        c = frame / 2
        r = frame * (0.12 + 0.36 * t)
        alpha = int(255 * (1 - t) ** 0.7)
        d.ellipse((c - r, c - r, c + r, c + r), fill=(255, 140, 30, alpha))
        r2 = r * 0.6
        d.ellipse((c - r2, c - r2, c + r2, c + r2),
                  fill=(255, 235, 150, alpha))
        for _ in range(10):
            a = rnd.uniform(0, 2 * math.pi)
            rr = r * rnd.uniform(1.0, 1.35)
            x, y = c + rr * math.cos(a), c + rr * math.sin(a)
            q = 2 + 3 * (1 - t)
            d.ellipse((x - q, y - q, x + q, y + q), fill=(255, 200, 80, alpha))
        sheet.paste(fr, (i * frame, 0))
    save(sheet, "explosion.png")


def make_splash(w=420, h=220):
    """Заставка игры."""
    img = Image.new("RGBA", (w, h), (10, 14, 40, 235))
    d = ImageDraw.Draw(img)
    d.rectangle((3, 3, w - 4, h - 4), outline=(120, 170, 255, 255), width=3)
    from PIL import ImageFont
    try:
        big = ImageFont.truetype("DejaVuSans-Bold.ttf", 48)
        small = ImageFont.truetype("DejaVuSans.ttf", 18)
    except OSError:
        big = small = ImageFont.load_default()
    d.text((w / 2, 70), "АСТЕРОИДЫ", font=big, fill=(255, 255, 255, 255),
           anchor="mm")
    d.text((w / 2, 135), "Щёлкните мышью, чтобы начать", font=small,
           fill=(170, 200, 255, 255), anchor="mm")
    d.text((w / 2, 175), "← → вращение   ↑ тяга   Пробел — огонь", font=small,
           fill=(140, 160, 200, 255), anchor="mm")
    save(img, "splash.png")


def make_life_icon(size=24):
    """Иконка жизни (маленький корабль)."""
    img = Image.open(os.path.join(ASSETS_DIR, "ship.png")).resize((size, size))
    img = img.rotate(90)
    save(img, "life.png")


if __name__ == "__main__":
    os.makedirs(ASSETS_DIR, exist_ok=True)
    make_background()
    make_debris()
    make_asteroid()
    ship_image(False)
    ship_image(True)
    make_missile()
    make_explosion()
    make_splash()
    make_life_icon()
    print("Ресурсы созданы в", ASSETS_DIR)
