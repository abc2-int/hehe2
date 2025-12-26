import pygame
import random
import math
import os

pygame.init()

WIDTH, HEIGHT = 1000, 750
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Karanlık Koridor - Dark Corridor")

# Colors
SIYAH = (0, 0, 0)
KOYU_KIRMIZI = (80, 0, 0)
KIRMIZI = (200, 0, 0)
PARLAK_KIRMIZI = (255, 50, 50)
KOYU_GRI = (25, 25, 30)
BEYAZ = (255, 255, 255)
YESIL = (0, 255, 0)
MOR = (100, 0, 100)
ACIK_KIRMIZI = (255, 100, 100)
SARI = (255, 255, 0)
TURUNCU = (255, 140, 0)
LACIVERT = (10, 10, 30)

clock = pygame.time.Clock()
FPS = 60

font_buyuk = pygame.font.Font(None, 60)
font_orta = pygame.font.Font(None, 36)
font_kucuk = pygame.font.Font(None, 24)

# Try to load a spritesheet named 'sprites.jpg' in the same folder as the script.
# If not found, `SPRITES_SHEET` will be None and code will fall back to procedural drawing.
SPRITES_SHEET = None
try:
    try:
        sheet_path = os.path.join(os.path.dirname(__file__), "sprites.jpg")
    except NameError:
        sheet_path = "sprites.jpg"
    if os.path.exists(sheet_path):
        SPRITES_SHEET = pygame.image.load(sheet_path).convert_alpha()
    else:
        # try relative path as fallback
        SPRITES_SHEET = pygame.image.load("sprites.jpg").convert_alpha()
except Exception:
    SPRITES_SHEET = None

def get_texture_for_type(tip):
    # First try to load a pre-cropped texture from textures/<tip>.png
    tex_path = os.path.join(os.path.dirname(__file__) if '__file__' in globals() else '.', 'textures', f"{tip}.png")
    try:
        if os.path.exists(tex_path):
            return pygame.image.load(tex_path).convert_alpha()
    except Exception:
        pass

    # Fallback: try to extract from the spritesheet if available
    if not SPRITES_SHEET:
        return None
    sw, sh = SPRITES_SHEET.get_size()
    # Attempt to extract larger portrait regions by splitting the image into 4 rows
    tex_w, tex_h = sw // 2, sh // 4
    mapping = {
        'seytan': (0, 0),
        'karanlik': (0, tex_h),
        'dehset': (0, tex_h * 2),
        'kara_golge': (0, tex_h * 3)
    }
    if tip in mapping:
        x, y = mapping[tip]
    else:
        x = random.randint(0, max(0, sw - tex_w))
        y = random.randint(0, max(0, sh - tex_h))
    try:
        tex = SPRITES_SHEET.subsurface(pygame.Rect(x, y, tex_w, tex_h)).copy()
        return tex
    except Exception:
        return None

def get_animation_frames(tip, target_size=None):
    # 1) Look for a directory textures/<tip>_frames with numbered frames
    frames_dir = os.path.join(os.path.dirname(__file__) if '__file__' in globals() else '.', 'textures', f"{tip}_frames")
    frames = []
    if os.path.isdir(frames_dir):
        files = sorted([f for f in os.listdir(frames_dir) if f.lower().endswith(('.png', '.jpg', '.jpeg'))])
        for f in files:
            try:
                surf = pygame.image.load(os.path.join(frames_dir, f)).convert_alpha()
                if target_size:
                    surf = pygame.transform.smoothscale(surf, target_size)
                frames.append(surf)
            except Exception:
                continue
        if frames:
            return frames

    # 2) If a single texture exists (textures/<tip>.png), use it as single-frame animation
    tex_path = os.path.join(os.path.dirname(__file__) if '__file__' in globals() else '.', 'textures', f"{tip}.png")
    try:
        if os.path.exists(tex_path):
            surf = pygame.image.load(tex_path).convert_alpha()
            if target_size:
                surf = pygame.transform.smoothscale(surf, target_size)
            return [surf]
    except Exception:
        pass

    # 3) Fallback: slice frames from the right-half of the spritesheet rows
    if not SPRITES_SHEET:
        return []
    sw, sh = SPRITES_SHEET.get_size()
    left_w = sw // 2
    row_h = sh // 4
    # frames area is the right half of the image for the given row
    mapping = {
        'seytan': 0,
        'karanlik': 1,
        'dehset': 2,
        'kara_golge': 3
    }
    row = mapping.get(tip, 0)
    y = row * row_h
    area_w = sw - left_w
    if area_w <= 0 or row_h <= 0:
        return []
    # prefer square frames with width=row_h
    frame_w = row_h
    frame_count = max(1, area_w // frame_w)
    for i in range(frame_count):
        x = left_w + i * frame_w
        try:
            rect = pygame.Rect(x, y, frame_w, row_h)
            surf = SPRITES_SHEET.subsurface(rect).copy()
            if target_size:
                surf = pygame.transform.smoothscale(surf, target_size)
            frames.append(surf)
        except Exception:
            continue
    return frames

class Parcacik:
    def __init__(self, x, y, renk, hiz_x=None, hiz_y=None):
        self.x = x
        self.y = y
        self.renk = renk
        self.vx = hiz_x if hiz_x else random.uniform(-3, 3)
        self.vy = hiz_y if hiz_y else random.uniform(-3, 3)
        self.yaricap = random.randint(2, 5)
        self.omur = random.randint(20, 60)
        self.baslangic_omur = self.omur
        
    def guncelle(self):
        self.x += self.vx
        self.y += self.vy
        self.vy += 0.2
        self.omur -= 1
        return self.omur > 0
        
    def ciz(self, ekran):
        alfa = int(255 * (self.omur / self.baslangic_omur))
        yaricap = int(self.yaricap * (self.omur / self.baslangic_omur))
        if yaricap > 0:
            s = pygame.Surface((yaricap * 4, yaricap * 4), pygame.SRCALPHA)
            r, g, b = self.renk
            pygame.draw.circle(s, (r, g, b, alfa), (yaricap * 2, yaricap * 2), yaricap)
            ekran.blit(s, (int(self.x - yaricap * 2), int(self.y - yaricap * 2)))

class Oyuncu:
    def __init__(self):
        self.x = WIDTH // 2
        self.y = HEIGHT // 2
        self.yaricap = 20
        self.hiz = 4
        self.can = 100
        self.maks_can = 100
        self.mermi_sayisi = 30
        self.el_feneri_batarya = 100
        self.el_feneri_acik = True
        self.yon = 0
        self.animasyon_sayaci = 0
        
    def hareket_et(self, tuslar, duvarlar):
        eski_x, eski_y = self.x, self.y
        
        hareket_var = False
        if tuslar[pygame.K_LEFT] or tuslar[pygame.K_a]:
            self.x -= self.hiz
            hareket_var = True
        if tuslar[pygame.K_RIGHT] or tuslar[pygame.K_d]:
            self.x += self.hiz
            hareket_var = True
        if tuslar[pygame.K_UP] or tuslar[pygame.K_w]:
            self.y -= self.hiz
            hareket_var = True
        if tuslar[pygame.K_DOWN] or tuslar[pygame.K_s]:
            self.y += self.hiz
            hareket_var = True
            
        if hareket_var:
            self.animasyon_sayaci += 1
        
        for duvar in duvarlar:
            if self.carpisma_kontrolu(duvar):
                self.x, self.y = eski_x, eski_y
                break
        
        self.x = max(self.yaricap, min(WIDTH - self.yaricap, self.x))
        self.y = max(self.yaricap, min(HEIGHT - self.yaricap, self.y))
        
        fare_x, fare_y = pygame.mouse.get_pos()
        self.yon = math.atan2(fare_y - self.y, fare_x - self.x)
        
        if self.el_feneri_acik and self.el_feneri_batarya > 0:
            self.el_feneri_batarya -= 0.05
            
    def carpisma_kontrolu(self, duvar):
        return (self.x + self.yaricap > duvar.x and 
                self.x - self.yaricap < duvar.x + duvar.genislik and
                self.y + self.yaricap > duvar.y and 
                self.y - self.yaricap < duvar.y + duvar.yukseklik)
        
    def ciz(self, ekran):
        shadow = pygame.Surface((self.yaricap * 3, self.yaricap * 3), pygame.SRCALPHA)
        pygame.draw.circle(shadow, (0, 0, 0, 60), (self.yaricap * 1.5, self.yaricap * 1.5), self.yaricap + 5)
        ekran.blit(shadow, (int(self.x - self.yaricap * 1.5), int(self.y - self.yaricap * 1.5 + 5)))
        
        for i in range(self.yaricap, 0, -2):
            color_val = 100 + i * 4
            pygame.draw.circle(ekran, (color_val, color_val, color_val), (int(self.x), int(self.y)), i)
        
        pygame.draw.circle(ekran, (220, 200, 180), (int(self.x), int(self.y - 5)), 8)
        
        gun_length = 25
        gun_x = self.x + math.cos(self.yon) * gun_length
        gun_y = self.y + math.sin(self.yon) * gun_length
        pygame.draw.line(ekran, (80, 80, 80), (self.x, self.y), (gun_x, gun_y), 5)
        pygame.draw.circle(ekran, (100, 100, 100), (int(gun_x), int(gun_y)), 4)
        
        if self.el_feneri_acik and self.el_feneri_batarya > 0:
            self.ciz_el_feneri(ekran)

    def ciz_el_feneri(self, ekran):
        fare_x, fare_y = pygame.mouse.get_pos()
        
        dx = fare_x - self.x
        dy = fare_y - self.y
        mesafe = math.sqrt(dx**2 + dy**2)
        
        if mesafe > 0:
            yon = math.atan2(dy, dx)
            beam_genislik = 0.6
            
            for i in range(5, 0, -1):
                intensity = int((self.el_feneri_batarya / 100) * 50 * (i / 5))
                s = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
                
                points = [
                    (self.x, self.y),
                    (self.x + math.cos(yon - beam_genislik * i/5) * min(mesafe * 1.5, 400),
                     self.y + math.sin(yon - beam_genislik * i/5) * min(mesafe * 1.5, 400)),
                    (self.x + math.cos(yon + beam_genislik * i/5) * min(mesafe * 1.5, 400),
                     self.y + math.sin(yon + beam_genislik * i/5) * min(mesafe * 1.5, 400))
                ]
                
                pygame.draw.polygon(s, (255, 255, 200, intensity), points)
                ekran.blit(s, (0, 0))

class Mermi:
    def __init__(self, x, y, hedef_x, hedef_y):
        self.x = x
        self.y = y
        self.yaricap = 5
        self.hiz = 15
        self.iz = []
        
        dx = hedef_x - x
        dy = hedef_y - y
        mesafe = math.sqrt(dx**2 + dy**2)
        if mesafe > 0:
            self.vx = (dx / mesafe) * self.hiz
            self.vy = (dy / mesafe) * self.hiz
        else:
            self.vx = 0
            self.vy = 0
            
    def hareket_et(self):
        self.iz.append((self.x, self.y))
        if len(self.iz) > 8:
            self.iz.pop(0)
        
        self.x += self.vx
        self.y += self.vy
        
    def ekranda_mi(self):
        return 0 <= self.x <= WIDTH and 0 <= self.y <= HEIGHT
        
    def ciz(self, ekran):
        for i, (tx, ty) in enumerate(self.iz):
            alpha = int(255 * (i / len(self.iz)))
            s = pygame.Surface((10, 10), pygame.SRCALPHA)
            pygame.draw.circle(s, (255, 255, 100, alpha), (5, 5), 3)
            ekran.blit(s, (int(tx - 5), int(ty - 5)))
        
        for i in range(10, 0, -2):
            alpha = int(100 * (i / 10))
            s = pygame.Surface((i * 2, i * 2), pygame.SRCALPHA)
            pygame.draw.circle(s, (255, 255, 150, alpha), (i, i), i)
            ekran.blit(s, (int(self.x - i), int(self.y - i)))

class Canavar:
    def __init__(self, x, y, tip=None):
        self.x = x
        self.y = y
        self.yaricap = 25
        self.animasyon = 0
        self.yanip_sonme_sayaci = 0
        self.saldiri_bekleme = 0
        
        # Monster types based on concept art
        tipler = ["seytan", "karanlik", "dehset", "kara_golge"]
        self.tip = tip if tip else random.choice(tipler)
        
        if self.tip == "seytan":  # Devil - Fast, medium health
            self.isim = "Şeytan"
            self.hiz = 2.5
            self.can = 60
            self.maks_can = 60
            self.hasar = 15
            self.saldiri_mesafesi = 60
            self.yaricap = 30
            self.renk_ana = (200, 0, 0)
            self.renk_goz = (255, 200, 0)
            
        elif self.tip == "karanlik":  # Darkness - Slow, high health
            self.isim = "Karanlık"
            self.hiz = 1.2
            self.can = 100
            self.maks_can = 100
            self.hasar = 20
            self.saldiri_mesafesi = 70
            self.yaricap = 28
            self.renk_ana = (20, 20, 30)
            self.renk_goz = (200, 200, 255)
            
        elif self.tip == "dehset":  # Terror - Balanced
            self.isim = "Dehşet"
            self.hiz = 2.0
            self.can = 75
            self.maks_can = 75
            self.hasar = 18
            self.saldiri_mesafesi = 65
            self.yaricap = 27
            self.renk_ana = (150, 80, 60)
            self.renk_goz = (255, 0, 0)
            
        else:  # kara_golge - Black Shadow - Very fast, low health
            self.isim = "Kara Gölge"
            self.hiz = 3.2
            self.can = 40
            self.maks_can = 40
            self.hasar = 12
            self.saldiri_mesafesi = 55
            self.yaricap = 23
            self.renk_ana = (40, 40, 50)
            self.renk_goz = (150, 150, 200)
        # Load animation frames (textures/<tip>_frames/ or textures/<tip>.png or from spritesheet)
        desired = (int(self.yaricap * 2), int(self.yaricap * 2))
        self.frames = get_animation_frames(self.tip, target_size=desired)
        self.frame_idx = 0
        
    def hareket_et(self, hedef_x, hedef_y, duvarlar):
        dx = hedef_x - self.x
        dy = hedef_y - self.y
        mesafe = math.sqrt(dx**2 + dy**2)
        
        if mesafe > 5:
            eski_x, eski_y = self.x, self.y
            
            # Different movement patterns
            if self.tip == "kara_golge":  # Zigzag movement
                self.x += (dx / mesafe) * self.hiz + math.sin(self.animasyon) * 2
                self.y += (dy / mesafe) * self.hiz
            elif self.tip == "seytan":  # Circular strafing
                self.x += (dx / mesafe) * self.hiz + math.cos(self.animasyon * 2) * 1.5
                self.y += (dy / mesafe) * self.hiz + math.sin(self.animasyon * 2) * 1.5
            else:  # Direct movement
                self.x += (dx / mesafe) * self.hiz
                self.y += (dy / mesafe) * self.hiz
            
            for duvar in duvarlar:
                if self.carpisma_kontrolu(duvar):
                    self.x, self.y = eski_x, eski_y
                    self.x += random.choice([-self.hiz, self.hiz])
                    break
        
        self.saldiri_bekleme = max(0, self.saldiri_bekleme - 1)
        self.yanip_sonme_sayaci += 1
        self.animasyon += 0.1
        # Advance animation frame index based on animasyon
        if hasattr(self, 'frames') and self.frames:
            # speed multiplier controls animation speed
            speed = 3
            self.frame_idx = int(self.animasyon * speed) % max(1, len(self.frames))
        
    def carpisma_kontrolu(self, duvar):
        return (self.x + self.yaricap > duvar.x and 
                self.x - self.yaricap < duvar.x + duvar.genislik and
                self.y + self.yaricap > duvar.y and 
                self.y - self.yaricap < duvar.y + duvar.yukseklik)
        
    def saldiri(self, oyuncu):
        dx = oyuncu.x - self.x
        dy = oyuncu.y - self.y
        mesafe = math.sqrt(dx**2 + dy**2)
        
        if mesafe < self.saldiri_mesafesi and self.saldiri_bekleme == 0:
            self.saldiri_bekleme = 60
            return self.hasar
        return 0
        
    def ciz(self, ekran, el_feneri_x, el_feneri_y, el_feneri_acik, batarya):
        mesafe = math.sqrt((self.x - el_feneri_x)**2 + (self.y - el_feneri_y)**2)
        
        if el_feneri_acik and batarya > 0 and mesafe < 400:
            gorunurluk = max(0, min(255, int(255 * (1 - mesafe / 400))))
            pulse = abs(math.sin(self.animasyon)) * 10
            
            # Monster-specific rendering
            if self.tip == "seytan":
                self._ciz_seytan(ekran, gorunurluk, pulse)
            elif self.tip == "karanlik":
                self._ciz_karanlik(ekran, gorunurluk, pulse)
            elif self.tip == "dehset":
                self._ciz_dehset(ekran, gorunurluk, pulse)
            else:
                self._ciz_kara_golge(ekran, gorunurluk, pulse)
                
            # Health bar
            # Overlay animated texture if available
            if hasattr(self, 'frames') and self.frames:
                try:
                    frame = self.frames[self.frame_idx % len(self.frames)]
                    # Ensure frame is scaled to the monster size
                    if frame.get_width() != int(self.yaricap * 2) or frame.get_height() != int(self.yaricap * 2):
                        frame = pygame.transform.smoothscale(frame, (int(self.yaricap * 2), int(self.yaricap * 2)))
                    frame.set_alpha(min(255, gorunurluk))
                    ekran.blit(frame, (int(self.x - self.yaricap), int(self.y - self.yaricap)))
                except Exception:
                    pass

            # Health bar
            self._ciz_can_cubugu(ekran)
        else:
            # Faint shadow
            s = pygame.Surface((self.yaricap * 3, self.yaricap * 3), pygame.SRCALPHA)
            pygame.draw.circle(s, (*self.renk_ana, 40), (self.yaricap * 1.5, self.yaricap * 1.5), self.yaricap)
            ekran.blit(s, (int(self.x - self.yaricap * 1.5), int(self.y - self.yaricap * 1.5)))
    
    def _ciz_seytan(self, ekran, gorunurluk, pulse):
        """Draw Devil - Red demon with horns and wings"""
        # Dark aura
        for i in range(3):
            s = pygame.Surface((self.yaricap * 6, self.yaricap * 6), pygame.SRCALPHA)
            radius = self.yaricap + 20 - i * 8 + pulse
            pygame.draw.circle(s, (*self.renk_ana, int(gorunurluk * 0.3)), (self.yaricap * 3, self.yaricap * 3), int(radius))
            ekran.blit(s, (int(self.x - self.yaricap * 3), int(self.y - self.yaricap * 3)))
        
        if self.yanip_sonme_sayaci % 10 < 7:
            # Body
            for i in range(self.yaricap, 0, -3):
                s = pygame.Surface((i * 4, i * 4), pygame.SRCALPHA)
                pygame.draw.circle(s, (*self.renk_ana, gorunurluk), (i * 2, i * 2), i)
                ekran.blit(s, (int(self.x - i * 2), int(self.y - i * 2)))
            
            # Horns
            horn_points_left = [
                (int(self.x - 15), int(self.y - 20)),
                (int(self.x - 20), int(self.y - 35)),
                (int(self.x - 12), int(self.y - 22))
            ]
            horn_points_right = [
                (int(self.x + 15), int(self.y - 20)),
                (int(self.x + 20), int(self.y - 35)),
                (int(self.x + 12), int(self.y - 22))
            ]
            pygame.draw.polygon(ekran, (100, 0, 0), horn_points_left)
            pygame.draw.polygon(ekran, (100, 0, 0), horn_points_right)
            
            # Wings (simplified)
            wing_left = [
                (int(self.x - 15), int(self.y)),
                (int(self.x - 35), int(self.y - 10)),
                (int(self.x - 30), int(self.y + 10))
            ]
            wing_right = [
                (int(self.x + 15), int(self.y)),
                (int(self.x + 35), int(self.y - 10)),
                (int(self.x + 30), int(self.y + 10))
            ]
            s = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            pygame.draw.polygon(s, (80, 0, 0, int(gorunurluk * 0.7)), wing_left)
            pygame.draw.polygon(s, (80, 0, 0, int(gorunurluk * 0.7)), wing_right)
            ekran.blit(s, (0, 0))
            
            # Eyes
            self._ciz_gozler(ekran, gorunurluk)
    
    def _ciz_karanlik(self, ekran, gorunurluk, pulse):
        """Draw Darkness - Shadow creature with glowing eyes"""
        # Smoky tendrils
        for i in range(5):
            angle = (self.animasyon + i * 0.7) * 2
            length = 30 + pulse + i * 5
            end_x = self.x + math.cos(angle) * length
            end_y = self.y + math.sin(angle) * length
            
            s = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            for j in range(5):
                alpha = int(gorunurluk * 0.4 * (1 - j/5))
                pygame.draw.line(s, (*self.renk_ana, alpha), 
                               (self.x, self.y), (end_x, end_y), 8 - j)
            ekran.blit(s, (0, 0))
        
        # Main body - very dark
        if self.yanip_sonme_sayaci % 10 < 8:
            for i in range(self.yaricap, 0, -2):
                s = pygame.Surface((i * 4, i * 4), pygame.SRCALPHA)
                pygame.draw.circle(s, (*self.renk_ana, gorunurluk), (i * 2, i * 2), i)
                ekran.blit(s, (int(self.x - i * 2), int(self.y - i * 2)))
            
            # Bright glowing eyes
            for eye_x in [-10, 10]:
                for i in range(4, 0, -1):
                    s = pygame.Surface((i * 8, i * 8), pygame.SRCALPHA)
                    pygame.draw.circle(s, (*self.renk_goz, gorunurluk // (5-i)), (i * 4, i * 4), i * 3)
                    ekran.blit(s, (int(self.x + eye_x - i * 4), int(self.y - 8 - i * 4)))
                
                pygame.draw.circle(ekran, self.renk_goz, (int(self.x + eye_x), int(self.y - 8)), 5)
    
    def _ciz_dehset(self, ekran, gorunurluk, pulse):
        """Draw Terror - Muscular horror creature"""
        # Dark aura
        for i in range(2):
            s = pygame.Surface((self.yaricap * 5, self.yaricap * 5), pygame.SRCALPHA)
            radius = self.yaricap + 15 - i * 7 + pulse
            pygame.draw.circle(s, (*self.renk_ana, int(gorunurluk * 0.25)), (self.yaricap * 2.5, self.yaricap * 2.5), int(radius))
            ekran.blit(s, (int(self.x - self.yaricap * 2.5), int(self.y - self.yaricap * 2.5)))
        
        if self.yanip_sonme_sayaci % 10 < 8:
            # Muscular body
            for i in range(self.yaricap, 0, -3):
                intensity = 150 - i * 2
                s = pygame.Surface((i * 4, i * 4), pygame.SRCALPHA)
                pygame.draw.circle(s, (intensity, intensity // 3, intensity // 4, gorunurluk), (i * 2, i * 2), i)
                ekran.blit(s, (int(self.x - i * 2), int(self.y - i * 2)))
            
            # Multiple red eyes
            eye_positions = [(-12, -10), (12, -10), (-8, -5), (8, -5)]
            for eye_x, eye_y in eye_positions:
                for i in range(2, 0, -1):
                    s = pygame.Surface((i * 6, i * 6), pygame.SRCALPHA)
                    pygame.draw.circle(s, (255, 0, 0, gorunurluk // i), (i * 3, i * 3), i * 2)
                    ekran.blit(s, (int(self.x + eye_x - i * 3), int(self.y + eye_y - i * 3)))
                
                pygame.draw.circle(ekran, (255, 50, 50), (int(self.x + eye_x), int(self.y + eye_y)), 3)
            
            # Large fangs
            pygame.draw.polygon(ekran, (200, 200, 180), [
                (int(self.x - 8), int(self.y + 5)),
                (int(self.x - 5), int(self.y + 15)),
                (int(self.x - 10), int(self.y + 5))
            ])
            pygame.draw.polygon(ekran, (200, 200, 180), [
                (int(self.x + 8), int(self.y + 5)),
                (int(self.x + 5), int(self.y + 15)),
                (int(self.x + 10), int(self.y + 5))
            ])
    
    def _ciz_kara_golge(self, ekran, gorunurluk, pulse):
        """Draw Black Shadow - Fast shadowy figure"""
        # Motion blur trail
        for i in range(3):
            trail_x = self.x - math.cos(self.animasyon) * (i + 1) * 8
            trail_y = self.y - math.sin(self.animasyon) * (i + 1) * 8
            s = pygame.Surface((self.yaricap * 4, self.yaricap * 4), pygame.SRCALPHA)
            alpha = int(gorunurluk * 0.3 * (1 - i/3))
            pygame.draw.circle(s, (*self.renk_ana, alpha), (self.yaricap * 2, self.yaricap * 2), self.yaricap - i * 3)
            ekran.blit(s, (int(trail_x - self.yaricap * 2), int(trail_y - self.yaricap * 2)))
        
        if self.yanip_sonme_sayaci % 8 < 6:  # Flickers more
            # Main shadowy body
            for i in range(self.yaricap, 0, -2):
                s = pygame.Surface((i * 4, i * 4), pygame.SRCALPHA)
                pygame.draw.circle(s, (*self.renk_ana, gorunurluk), (i * 2, i * 2), i)
                ekran.blit(s, (int(self.x - i * 2), int(self.y - i * 2)))
            
            # Wispy edges
            for i in range(4):
                angle = self.animasyon * 3 + i * math.pi / 2
                wisp_x = self.x + math.cos(angle) * (self.yaricap + 10)
                wisp_y = self.y + math.sin(angle) * (self.yaricap + 10)
                s = pygame.Surface((15, 15), pygame.SRCALPHA)
                pygame.draw.circle(s, (*self.renk_ana, int(gorunurluk * 0.5)), (7, 7), 7)
                ekran.blit(s, (int(wisp_x - 7), int(wisp_y - 7)))
            
            # Pale glowing eyes
            self._ciz_gozler(ekran, gorunurluk)
    
    def _ciz_gozler(self, ekran, gorunurluk):
        """Draw glowing eyes"""
        eye_glow = abs(math.sin(self.animasyon * 2)) * 30 + 200
        for eye_x in [-10, 10]:
            for i in range(3, 0, -1):
                s = pygame.Surface((i * 6, i * 6), pygame.SRCALPHA)
                r, g, b = self.renk_goz
                pygame.draw.circle(s, (int(r * eye_glow/255), int(g * eye_glow/255), int(b * eye_glow/255), gorunurluk // (4-i)), 
                                 (i * 3, i * 3), i * 2)
                ekran.blit(s, (int(self.x + eye_x - i * 3), int(self.y - 8 - i * 3)))
            
            pygame.draw.circle(ekran, self.renk_goz, (int(self.x + eye_x), int(self.y - 8)), 6)
            pygame.draw.circle(ekran, (255, 255, 200), (int(self.x + eye_x), int(self.y - 8)), 3)
    
    def _ciz_can_cubugu(self, ekran):
        """Draw health bar"""
        bar_y = self.y - self.yaricap - 15
        bar_genislik = 40
        bar_yukseklik = 5
        
        pygame.draw.rect(ekran, (50, 0, 0), (self.x - bar_genislik//2, bar_y, bar_genislik, bar_yukseklik))
        can_orani = self.can / self.maks_can
        pygame.draw.rect(ekran, (200, 0, 0), (self.x - bar_genislik//2, bar_y, bar_genislik * can_orani, bar_yukseklik))

class Duvar:
    def __init__(self, x, y, genislik, yukseklik):
        self.x = x
        self.y = y
        self.genislik = genislik
        self.yukseklik = yukseklik
        self.renk = KOYU_GRI
        self.doku = []
        for _ in range(10):
            self.doku.append((random.randint(x, x + genislik - 1),
                            random.randint(y, y + yukseklik - 1)))
        
    def ciz(self, ekran):
        pygame.draw.rect(ekran, self.renk, (self.x, self.y, self.genislik, self.yukseklik))
        
        for dx, dy in self.doku:
            pygame.draw.circle(ekran, (40, 40, 45), (dx, dy), 2)
        
        pygame.draw.rect(ekran, (80, 0, 0), (self.x, self.y, self.genislik, self.yukseklik), 3)
        pygame.draw.rect(ekran, (40, 0, 0), (self.x + 2, self.y + 2, self.genislik - 4, self.yukseklik - 4), 1)

class MermiKutusu:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.genislik = 30
        self.yukseklik = 20
        self.miktar = 15
        self.toplandi = False
        self.animasyon = 0
        
    def ciz(self, ekran):
        if not self.toplandi:
            self.animasyon += 0.1
            offset = math.sin(self.animasyon) * 3
            
            for i in range(3, 0, -1):
                s = pygame.Surface((self.genislik + i * 10, self.yukseklik + i * 10), pygame.SRCALPHA)
                pygame.draw.rect(s, (200, 150, 0, 50 * i), 
                               (0, 0, self.genislik + i * 10, self.yukseklik + i * 10), border_radius=5)
                ekran.blit(s, (int(self.x - i * 5), int(self.y - i * 5 + offset)))
            
            pygame.draw.rect(ekran, (180, 130, 0), 
                           (self.x, int(self.y + offset), self.genislik, self.yukseklik), border_radius=3)
            pygame.draw.rect(ekran, (220, 180, 0), 
                           (self.x, int(self.y + offset), self.genislik, self.yukseklik), 2, border_radius=3)
            
            pygame.draw.circle(ekran, (255, 200, 0), 
                             (int(self.x + self.genislik//2), int(self.y + self.yukseklik//2 + offset)), 5)

def labirent_olustur():
    duvarlar = []
    
    duvarlar.append(Duvar(0, 0, WIDTH, 20))
    duvarlar.append(Duvar(0, 0, 20, HEIGHT))
    duvarlar.append(Duvar(0, HEIGHT - 20, WIDTH, 20))
    duvarlar.append(Duvar(WIDTH - 20, 0, 20, HEIGHT))
    
    duvarlar.append(Duvar(200, 100, 20, 350))
    duvarlar.append(Duvar(450, 200, 20, 450))
    duvarlar.append(Duvar(700, 50, 20, 400))
    duvarlar.append(Duvar(300, 500, 450, 20))
    duvarlar.append(Duvar(100, 280, 350, 20))
    duvarlar.append(Duvar(550, 100, 200, 20))
    
    return duvarlar

def vignette_ciz(ekran, oyuncu_can, maks_can):
    vignette = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    karanlik = int(200 - (oyuncu_can / maks_can) * 100)
    
    for i in range(min(WIDTH, HEIGHT) // 2):
        alpha = int((i / (min(WIDTH, HEIGHT) // 2)) * karanlik)
        pygame.draw.rect(vignette, (0, 0, 0, min(alpha, 255)), 
                        (i, i, WIDTH - i * 2, HEIGHT - i * 2), 2)
    
    ekran.blit(vignette, (0, 0))

def oyun_dongusu():
    oyuncu = Oyuncu()
    duvarlar = labirent_olustur()
    canavarlar = []
    mermiler = []
    parcaciklar = []
    mermi_kutulari = [
        MermiKutusu(750, 150),
        MermiKutusu(250, 600),
        MermiKutusu(550, 380),
        MermiKutusu(850, 500)
    ]
    
    skor = 0
    canavar_olusturma_sayaci = 0
    oyun_aktif = True
    mesaj = ""
    mesaj_suresi = 0
    ekran_titresi_x = 0
    ekran_titresi_y = 0
    
    # Spawn initial monsters of different types
    for tip in ["seytan", "karanlik", "dehset", "kara_golge"]:
        x = random.randint(100, WIDTH - 100)
        y = random.randint(100, HEIGHT - 100)
        canavarlar.append(Canavar(x, y, tip))
    
    while True:
        clock.tick(FPS)
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
                
            if event.type == pygame.MOUSEBUTTONDOWN and oyun_aktif:
                if event.button == 1 and oyuncu.mermi_sayisi > 0:
                    fare_x, fare_y = pygame.mouse.get_pos()
                    mermiler.append(Mermi(oyuncu.x, oyuncu.y, fare_x, fare_y))
                    oyuncu.mermi_sayisi -= 1
                    for _ in range(5):
                        parcaciklar.append(Parcacik(oyuncu.x, oyuncu.y, TURUNCU))
                    
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_f:
                    oyuncu.el_feneri_acik = not oyuncu.el_feneri_acik
                if event.key == pygame.K_r and not oyun_aktif:
                    return True
                    
        if oyun_aktif:
            tuslar = pygame.key.get_pressed()
            oyuncu.hareket_et(tuslar, duvarlar)
            
            canavar_olusturma_sayaci += 1
            # Spawn monsters continuously (no upper cap) until player dies
            if canavar_olusturma_sayaci > 250:
                while True:
                    x = random.randint(100, WIDTH - 100)
                    y = random.randint(100, HEIGHT - 100)
                    if math.sqrt((x - oyuncu.x)**2 + (y - oyuncu.y)**2) > 300:
                        canavarlar.append(Canavar(x, y))
                        break
                canavar_olusturma_sayaci = 0
                
            for canavar in canavarlar[:]:
                canavar.hareket_et(oyuncu.x, oyuncu.y, duvarlar)
                hasar = canavar.saldiri(oyuncu)
                if hasar > 0:
                    oyuncu.can -= hasar
                    ekran_titresi_x = random.randint(-10, 10)
                    ekran_titresi_y = random.randint(-10, 10)
                    for _ in range(10):
                        parcaciklar.append(Parcacik(oyuncu.x, oyuncu.y, KIRMIZI))
                    if oyuncu.can <= 0:
                        oyun_aktif = False
                        mesaj = "ÖLDÜN! Skor: " + str(skor)
                        
            for mermi in mermiler[:]:
                mermi.hareket_et()
                if not mermi.ekranda_mi():
                    mermiler.remove(mermi)
                    continue
                    
                for canavar in canavarlar[:]:
                    dx = mermi.x - canavar.x
                    dy = mermi.y - canavar.y
                    if math.sqrt(dx**2 + dy**2) < canavar.yaricap:
                        canavar.can -= 25
                        for _ in range(15):
                            parcaciklar.append(Parcacik(canavar.x, canavar.y, KOYU_KIRMIZI))
                        if mermi in mermiler:
                            mermiler.remove(mermi)
                        if canavar.can <= 0:
                            for _ in range(30):
                                parcaciklar.append(Parcacik(canavar.x, canavar.y, 
                                                          random.choice([KOYU_KIRMIZI, KIRMIZI, SIYAH])))
                            canavarlar.remove(canavar)
                            
                            # Score varies by monster type (ammo + battery rewards)
                            ammo_reward = 0
                            batarya_reward = 0
                            if canavar.tip == "karanlik":
                                skor += 150  # High health = more points
                                ammo_reward = 3
                                batarya_reward = 10
                            elif canavar.tip == "kara_golge":
                                skor += 120  # Fast = more points
                                ammo_reward = 1
                                batarya_reward = 3
                            elif canavar.tip == "seytan":
                                skor += 100
                                ammo_reward = 2
                                batarya_reward = 5
                            else:
                                skor += 110
                                ammo_reward = 2
                                batarya_reward = 7
                                
                            # Give the player ammo and battery (cap battery at 100)
                            oyuncu.mermi_sayisi += ammo_reward
                            oyuncu.el_feneri_batarya = min(100, oyuncu.el_feneri_batarya + batarya_reward)

                            # Particle feedback for pickups
                            if batarya_reward > 0:
                                for _ in range(12):
                                    parcaciklar.append(Parcacik(canavar.x, canavar.y, SARI))
                            if ammo_reward > 0:
                                for _ in range(8):
                                    parcaciklar.append(Parcacik(canavar.x, canavar.y, TURUNCU))

                            # Build message showing rewards
                            parts = []
                            if ammo_reward > 0:
                                parts.append(f"+{ammo_reward} Mermi")
                            if batarya_reward > 0:
                                parts.append(f"+{batarya_reward}% Pil")
                            mesaj = f"{canavar.isim} yok edildi! {' '.join(parts)}"
                            mesaj_suresi = 60
                        break
                        
            for kutu in mermi_kutulari:
                if not kutu.toplandi:
                    dx = oyuncu.x - (kutu.x + kutu.genislik // 2)
                    dy = oyuncu.y - (kutu.y + kutu.yukseklik // 2)
                    if math.sqrt(dx**2 + dy**2) < 40:
                        oyuncu.mermi_sayisi += kutu.miktar
                        kutu.toplandi = True
                        mesaj = f"+{kutu.miktar} Mermi!"
                        mesaj_suresi = 60
                        for _ in range(20):
                            parcaciklar.append(Parcacik(kutu.x + kutu.genislik//2, 
                                                       kutu.y + kutu.yukseklik//2, SARI))
                        
            parcaciklar = [p for p in parcaciklar if p.guncelle()]
            
            if mesaj_suresi > 0:
                mesaj_suresi -= 1
                
            ekran_titresi_x *= 0.8
            ekran_titresi_y *= 0.8
        
        # Drawing
        screen.fill(LACIVERT)
        
        if abs(ekran_titresi_x) > 0.5 or abs(ekran_titresi_y) > 0.5:
            cizim_yuzey = pygame.Surface((WIDTH, HEIGHT))
            cizim_yuzey.fill(LACIVERT)
        else:
            cizim_yuzey = screen
            ekran_titresi_x = ekran_titresi_y = 0
        
        for duvar in duvarlar:
            duvar.ciz(cizim_yuzey)
            
        for kutu in mermi_kutulari:
            kutu.ciz(cizim_yuzey)
            
        for canavar in canavarlar:
            canavar.ciz(cizim_yuzey, oyuncu.x, oyuncu.y, oyuncu.el_feneri_acik, oyuncu.el_feneri_batarya)
            
        for mermi in mermiler:
            mermi.ciz(cizim_yuzey)
            
        for parcacik in parcaciklar:
            parcacik.ciz(cizim_yuzey)
            
        oyuncu.ciz(cizim_yuzey)
        vignette_ciz(cizim_yuzey, oyuncu.can, oyuncu.maks_can)
        
        if cizim_yuzey != screen:
            screen.blit(cizim_yuzey, (int(ekran_titresi_x), int(ekran_titresi_y)))
        
        def ciz_metinli_golge(metin, font, x, y, renk):
            shadow = font.render(metin, True, SIYAH)
            text = font.render(metin, True, renk)
            screen.blit(shadow, (x + 2, y + 2))
            screen.blit(text, (x, y))
        
        ciz_metinli_golge(f"CAN: {int(oyuncu.can)}/{oyuncu.maks_can}", font_kucuk, 10, 10, ACIK_KIRMIZI)
        ciz_metinli_golge(f"MERMİ: {oyuncu.mermi_sayisi}", font_kucuk, 10, 40, SARI)
        ciz_metinli_golge(f"PİL: {int(oyuncu.el_feneri_batarya)}%", font_kucuk, 10, 70, 
                         YESIL if oyuncu.el_feneri_batarya > 30 else KIRMIZI)
        ciz_metinli_golge(f"SKOR: {skor}", font_orta, WIDTH - 200, 10, BEYAZ)
        ciz_metinli_golge(f"CANAVAR: {len(canavarlar)}", font_kucuk, WIDTH - 200, 60, KIRMIZI)
        
        if mesaj_suresi > 0:
            alpha = int(255 * (mesaj_suresi / 60))
            s = pygame.Surface((WIDTH, 50), pygame.SRCALPHA)
            mesaj_yazi = font_orta.render(mesaj, True, (255, 255, 0, alpha))
            s.blit(mesaj_yazi, (WIDTH//2 - mesaj_yazi.get_width()//2, 10))
            screen.blit(s, (0, HEIGHT - 120))
            
        ciz_metinli_golge("WASD: Hareket | FARE: Ateş | F: El Feneri", font_kucuk, 
                         WIDTH//2 - 180, HEIGHT - 30, BEYAZ)
        
        if not oyun_aktif:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 180))
            screen.blit(overlay, (0, 0))
            
            ciz_metinli_golge(mesaj, font_buyuk, WIDTH//2 - 250, HEIGHT//2 - 50, PARLAK_KIRMIZI)
            ciz_metinli_golge("R tuşuna bas - Tekrar oyna", font_orta, WIDTH//2 - 180, HEIGHT//2 + 50, BEYAZ)
        
        pygame.display.flip()

def main():
    while True:
        tekrar = oyun_dongusu()
        if not tekrar:
            break
            
    pygame.quit()

if __name__ == "__main__":
    main()