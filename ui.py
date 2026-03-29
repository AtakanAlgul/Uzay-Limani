import pygame
import math
import random
import time

class Particle3D:
    def __init__(self, x, y, z, vx, vy, vz, lifetime, color, size, shape="circle"):
        self.x = x
        self.y = y
        self.z = z
        self.vx = vx
        self.vy = vy
        self.vz = vz
        self.lifetime = lifetime
        self.max_lifetime = lifetime
        self.color = color
        self.size = size
        self.shape = shape # "circle" or "rect"

    def update(self, dt):
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.z += self.vz * dt
        
        # gravity for debris
        if self.shape == "rect":
            g = 3.2 if self.y >= 4900 else 19.6
            self.vy -= g * dt
        
        # bounce or stop if hit ground (y <= 0 or y <= 5000 for moon)
        floor_y = 5000.0 if self.y > 4900.0 else 0.0
        if self.y < floor_y:
            self.y = floor_y
            self.vy = abs(self.vy) * 0.3 # bounce
            self.vx *= 0.5 # friction
            self.vz *= 0.5
            
        self.lifetime -= dt
        # air resistance (less in space, but we'll apply it anyway)
        self.vx *= 0.98
        self.vz *= 0.98

    def is_dead(self):
        return self.lifetime <= 0

class Star3D:
    def __init__(self, x, base_y, z, brightness, twinkle_speed):
        self.x = x
        self.y = base_y
        self.base_y = base_y
        self.z = z
        self.brightness = brightness
        self.twinkle_speed = twinkle_speed
        self.phase = random.uniform(0, math.pi * 2)

class StartMenuUI:
    def __init__(self, screen_width=1400, screen_height=900):
        self.width = screen_width
        self.height = screen_height
        self.screen = pygame.display.set_mode((self.width, self.height))
        
        self.C_BG = (10, 15, 25)
        self.C_CYAN = (6, 182, 212)
        self.C_GREEN = (16, 185, 129)
        self.C_WHITE = (248, 250, 252)
        self.C_RED = (244, 63, 94)
        
        pygame.font.init()
        self.font_huge = pygame.font.SysFont("consolas", 80, bold=True)
        self.font_subtitle = pygame.font.SysFont("consolas", 24)
        self.font_btn = pygame.font.SysFont("consolas", 24, bold=True)
        
        cx = self.width // 2
        cy = self.height // 2
        self.btn_start = pygame.Rect(cx - 150, cy + 50, 300, 60)
        self.btn_exit = pygame.Rect(cx - 150, cy + 140, 300, 60)
        
        self.anim_time = 0.0
        self.stars = []
        for _ in range(200):
            self.stars.append([random.randint(0, self.width), random.randint(0, self.height), random.uniform(1, 4)])
            
        self.scanline_surf = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        for y in range(0, self.height, 3):
            pygame.draw.line(self.scanline_surf, (0, 0, 0, 20), (0, y), (self.width, y))

    def draw_text(self, text, font, color, x, y, anchor="topleft"):
        surf = font.render(str(text), True, color)
        rect = surf.get_rect()
        if anchor == "center": rect.center = (x, y)
        elif anchor == "topright": rect.topright = (x, y)
        else: rect.topleft = (x, y)
        self.screen.blit(surf, rect)
        return rect
        
    def render(self, dt):
        self.anim_time += dt
        self.screen.fill(self.C_BG)
        
        # Draw moving stars
        for star in self.stars:
            star[1] += star[2] * dt * 20
            if star[1] > self.height:
                star[1] = 0
                star[0] = random.randint(0, self.width)
            pygame.draw.circle(self.screen, (100, 150, 255), (int(star[0]), int(star[1])), int(star[2]/2) or 1)
            
        cx = self.width // 2
        
        pulse = int(180 + math.sin(self.anim_time * 3) * 75)
        self.draw_text("ERROR 404", self.font_huge, (*self.C_CYAN[:3], pulse), cx, self.height // 2 - 120, "center")
        self.draw_text("UZAY LİMANI LOJİSTİK SİMÜLATÖRÜ", self.font_subtitle, self.C_WHITE, cx, self.height // 2 - 40, "center")
        
        m_pos = pygame.mouse.get_pos()
        
        # Start btn
        start_hover = self.btn_start.collidepoint(m_pos)
        pygame.draw.rect(self.screen, (20, 30, 40), self.btn_start)
        pygame.draw.rect(self.screen, self.C_GREEN if start_hover else self.C_CYAN, self.btn_start, 2, 4)
        self.draw_text("GÖREV BAŞLAT", self.font_btn, self.C_GREEN if start_hover else self.C_CYAN, self.btn_start.centerx, self.btn_start.centery, "center")
        
        # Exit btn
        exit_hover = self.btn_exit.collidepoint(m_pos)
        pygame.draw.rect(self.screen, (20, 30, 40), self.btn_exit)
        pygame.draw.rect(self.screen, self.C_RED if exit_hover else self.C_CYAN, self.btn_exit, 2, 4)
        self.draw_text("SİSTEMDEN ÇIK", self.font_btn, self.C_RED if exit_hover else self.C_CYAN, self.btn_exit.centerx, self.btn_exit.centery, "center")
        
        self.screen.blit(self.scanline_surf, (0, 0))
        pygame.display.flip()
        
    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            pos = event.pos
            if self.btn_start.collidepoint(pos):
                return "START"
            if self.btn_exit.collidepoint(pos):
                return "EXIT"
        return None

class MenuUI:
    def __init__(self, screen_width=1400, screen_height=900):
        self.width = screen_width
        self.height = screen_height
        self.screen = pygame.display.set_mode((self.width, self.height))
        
        self.C_BG = (15, 23, 42) # Slate-900
        self.C_CYAN = (6, 182, 212) # Cyan-500
        self.C_CYAN_DIM = (22, 78, 99) # Cyan-900
        self.C_CYAN_DARK = (8, 51, 68) 
        self.C_GREEN = (16, 185, 129) # Emerald-500
        self.C_GRAY = (148, 163, 184) # Slate-400
        self.C_DARK_GRAY = (30, 41, 59) # Slate-800
        self.C_ORANGE = (249, 115, 22) # Orange-500
        self.C_WHITE = (248, 250, 252) # Slate-50
        self.C_RED = (244, 63, 94) # Rose-500
        self.C_YELLOW = (245, 158, 11) # Amber-500
        self.C_PANEL_BORDER = (15, 118, 110) # Teal-600
        
        pygame.font.init()
        self.font_title = pygame.font.SysFont("consolas", 28, bold=True)
        self.font_medium = pygame.font.SysFont("consolas", 18, bold=True)
        self.font_small = pygame.font.SysFont("consolas", 14)
        self.font_label = pygame.font.SysFont("consolas", 14)
        self.font_value = pygame.font.SysFont("consolas", 18, bold=True)
        self.font_panel = pygame.font.SysFont("consolas", 15, bold=True)
        
        # Lokasyonlar
        raw_locations = [
            {"name": "Kennedy Space Center (ABD)", "lat": 28.57, "lon": -80.64},
            {"name": "Vandenberg Space Force Base (ABD)", "lat": 34.74, "lon": -120.57},
            {"name": "Starbase / Boca Chica (ABD)", "lat": 25.99, "lon": -97.15},
            {"name": "Wallops Flight Facility (ABD)", "lat": 37.94, "lon": -75.46},
            {"name": "Spaceport America (ABD)", "lat": 32.99, "lon": -106.96},
            {"name": "Pacific Spaceport (Alaska)", "lat": 57.43, "lon": -152.33},
            {"name": "Huntsville Intl (ABD)", "lat": 34.64, "lon": -86.77},
            {"name": "Guiana Space Centre (Fransa)", "lat": 5.23, "lon": -52.76},
            {"name": "Andøya Space Center (Norveç)", "lat": 69.29, "lon": 16.02},
            {"name": "Esrange Space Center (İsveç)", "lat": 67.89, "lon": 21.10},
            {"name": "SaxaVord Spaceport (BK)", "lat": 60.81, "lon": -0.77},
            {"name": "Santa Maria (Portekiz)", "lat": 36.99, "lon": -25.01},
            {"name": "Jiuquan Uzay Merkezi (Çin)", "lat": 40.95, "lon": 100.29},
            {"name": "Xichang Uzay Merkezi (Çin)", "lat": 28.24, "lon": 102.02},
            {"name": "Wenchang Uzay Merkezi (Çin)", "lat": 19.61, "lon": 110.95},
            {"name": "Baykonur Uzay Üssü (Kzk/Rus)", "lat": 45.96, "lon": 63.30},
            {"name": "Vostoçni Uzay Üssü (Rusya)", "lat": 51.88, "lon": 128.33},
            {"name": "Satish Dhawan (Hindistan)", "lat": 13.73, "lon": 80.23},
            {"name": "Tanegashima (Japonya)", "lat": 30.40, "lon": 130.97},
            {"name": "Naro Space Center (G. Kore)", "lat": 34.43, "lon": 127.53},
            {"name": "Mahia LC-1 (Yeni Zelanda)", "lat": -39.26, "lon": 177.86},
            {"name": "Koonibba (Avustralya)", "lat": -31.95, "lon": 133.40},
            {"name": "Alcantara Launch Center (Brezilya)", "lat": -2.31, "lon": -44.36},
            {"name": "Somali Uzay Limanı (Türkiye)", "lat": 2.04, "lon": 45.34},
            {"name": "Etlaq Spaceport (Umman)", "lat": 19.86, "lon": 57.76},
            {"name": "Omega Spaceport (Kenya)", "lat": -2.99, "lon": 40.11},
            {"name": "Matagorda (ABD/Teksas)", "lat": 28.69, "lon": -95.97}
        ]
        
        self.locations = []
        for loc in raw_locations:
            loc["x"] = (loc["lon"] + 180.0) / 360.0
            loc["y"] = 0.5 - (loc["lat"] / 180.0)
            self.locations.append(loc)
            
        self.sel_loc = 0 
        
        self.rockets = [
            {"name": "Saturn V (Ay Görevi - NASA)", "dry": 130000.0, "fuel": 2800000.0, "thrust": 34500000.0, "isp": 304},
            {"name": "SLS Block 1 (Artemis - NASA)", "dry": 97000.0, "fuel": 2500000.0, "thrust": 39500000.0, "isp": 360},
            {"name": "Soyuz-2 (İnsanlı Uçuş - Roscosmos)", "dry": 24000.0, "fuel": 280000.0, "thrust": 4150000.0, "isp": 320}
        ]
        self.sel_roc = 0
        
        self.dates = ["ŞİMDİ"] + [f"+{i} SAAT SONRA" for i in range(1, 73)]
        self.sel_date = 0
        
        self.map_rect = pygame.Rect(40, 80, 850, 600)
        try:
            raw_map = pygame.image.load("world_map_neon.png").convert_alpha()
            self.bg_map = pygame.transform.scale(raw_map, (self.map_rect.width, self.map_rect.height))
        except:
            self.bg_map = None
        
        rx = 940
        self.right_panel_x = rx
        self.btn_loc_prev = pygame.Rect(rx + 20, 150, 40, 30)
        self.btn_loc_next = pygame.Rect(rx + 360, 150, 40, 30)
        self.btn_roc_prev = pygame.Rect(rx + 20, 230, 40, 30)
        self.btn_roc_next = pygame.Rect(rx + 360, 230, 40, 30)
        self.btn_dat_prev = pygame.Rect(rx + 20, 310, 40, 30)
        self.btn_dat_next = pygame.Rect(rx + 360, 310, 40, 30)
        
        self.btn_launch_rect = pygame.Rect(rx, 750, 420, 70)
        
        self.current_weather = None
        self.anim_time = 0.0

        self.scanline_surf = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        for y in range(0, self.height, 3):
            pygame.draw.line(self.scanline_surf, (0, 0, 0, 20), (0, y), (self.width, y))

    def draw_text(self, text, font, color, x, y, anchor="topleft"):
        surf = font.render(str(text), True, color)
        rect = surf.get_rect()
        if anchor == "center": rect.center = (x, y)
        elif anchor == "topright": rect.topright = (x, y)
        else: rect.topleft = (x, y)
        self.screen.blit(surf, rect)
        return rect

    def draw_panel(self, x, y, w, h, title="", border_color=None, glow=False):
        bc = border_color or self.C_PANEL_BORDER
        panel = pygame.Surface((w, h), pygame.SRCALPHA)
        panel.fill((6, 6, 12, 220))
        self.screen.blit(panel, (x, y))
        if glow:
            glow_surf = pygame.Surface((w + 8, h + 8), pygame.SRCALPHA)
            pygame.draw.rect(glow_surf, (*bc[:3], 25), (0, 0, w + 8, h + 8), border_radius=6)
            self.screen.blit(glow_surf, (x - 4, y - 4))
        pygame.draw.rect(self.screen, bc, (x, y, w, h), 1, border_radius=4)
        pygame.draw.line(self.screen, bc, (x + 1, y), (x + w - 1, y), 2)
        if title:
            title_bg = pygame.Surface((w - 2, 22), pygame.SRCALPHA)
            title_bg.fill((*bc[:3], 40))
            self.screen.blit(title_bg, (x + 1, y + 1))
            self.draw_text(f"  ◆ {title}", self.font_panel, bc, x + 8, y + 4)
            pygame.draw.line(self.screen, (*bc[:3], 60) if len(bc) == 3 else bc, (x + 1, y + 23), (x + w - 1, y + 23), 1)
        return y + 28 

    def draw_data_row(self, label, value, unit, x, y, label_color=None, value_color=None, bar_pct=None, bar_color=None, bar_w=240):
        lc = label_color or self.C_GRAY
        vc = value_color or self.C_CYAN
        self.draw_text(label, self.font_label, lc, x, y)
        r = self.draw_text(f"{value}", self.font_value, vc, x + 160, y - 2)
        self.draw_text(unit, self.font_small, self.C_GRAY, r.right + 4, y + 4)
        if bar_pct is not None:
            bc = bar_color or self.C_CYAN
            bar_x, bar_y, bar_h = x, y + 22, 4
            pygame.draw.rect(self.screen, self.C_DARK_GRAY, (bar_x, bar_y, bar_w, bar_h), border_radius=2)
            fill_w = max(0, min(bar_w, int(bar_w * bar_pct)))
            if fill_w > 0:
                pygame.draw.rect(self.screen, bc, (bar_x, bar_y, fill_w, bar_h), border_radius=2)
                glow = pygame.Surface((fill_w, bar_h + 6), pygame.SRCALPHA)
                glow.fill((*bc[:3], 30))
                self.screen.blit(glow, (bar_x, bar_y - 3))
        return y + 30

    def draw_button(self, rect, text, is_active=False, alert=False, disabled=False):
        color = self.C_CYAN if not is_active else self.C_ORANGE
        if alert: color = self.C_RED
        if disabled: color = self.C_GRAY
        pygame.draw.rect(self.screen, (10, 20, 30), rect)
        pygame.draw.rect(self.screen, color, rect, 2, border_radius=4)
        if alert and not disabled:
            pulse = int(abs(math.sin(self.anim_time * 8)) * 100)
            s = pygame.Surface(rect.size, pygame.SRCALPHA)
            s.fill((*self.C_RED[:3], pulse))
            self.screen.blit(s, rect.topleft)
        self.draw_text(text, self.font_medium, color, rect.centerx, rect.centery, "center")

    def draw_world_map(self):
        map_x, map_y, map_w, map_h = self.map_rect.x, self.map_rect.y, self.map_rect.width, self.map_rect.height
        
        if hasattr(self, "bg_map") and self.bg_map:
            self.screen.blit(self.bg_map, (map_x, map_y))
        else:
            pygame.draw.rect(self.screen, self.C_CYAN_DIM, (map_x, map_y, map_w, map_h), 1)
            for i in range(1, 8):
                py = map_y + int(i * map_h / 8)
                pygame.draw.line(self.screen, (0, 30, 30), (map_x, py), (map_x+map_w, py))
            for i in range(1, 16):
                px = map_x + int(i * map_w / 16)
                pygame.draw.line(self.screen, (0, 30, 30), (px, map_y), (px, map_y+map_h))
                
            random.seed(404)
            for _ in range(800):
                bx = random.randint(map_x, map_x+map_w)
                by = random.randint(map_y, map_y+map_h)
                if random.random() < 0.2:
                     self.screen.set_at((bx, by), (0, 60, 60))
        
        m_pos = pygame.mouse.get_pos()
        for i, loc in enumerate(self.locations):
            px = map_x + int(loc["x"] * map_w)
            py = map_y + int(loc["y"] * map_h)
            
            dist = math.hypot(m_pos[0] - px, m_pos[1] - py)
            is_hover = dist < 12
            
            color = self.C_GREEN if i == self.sel_loc else (self.C_CYAN if is_hover else self.C_ORANGE)
            
            if i != self.sel_loc:
                r = 6 if is_hover else 4
                pygame.draw.circle(self.screen, self.C_BG, (px, py), r + 2)
                pygame.draw.circle(self.screen, color, (px, py), r)
                if is_hover:
                    # Hover animasyon yazısı
                    self.draw_text(loc['name'], self.font_small, self.C_WHITE, px + 10, py - 10)
            
            if i == self.sel_loc:
                pulse = abs(math.sin(self.anim_time * 5)) * 6 + 6
                pygame.draw.circle(self.screen, self.C_BG, (px, py), pulse + 2, 4)
                pygame.draw.circle(self.screen, color, (px, py), pulse, 2)
                pygame.draw.circle(self.screen, self.C_WHITE, (px, py), 4)
                
                # Çizgisel rehber ok ve isim
                pygame.draw.line(self.screen, self.C_GREEN, (px, py), (px + 30, py - 30), 1)
                pygame.draw.line(self.screen, self.C_GREEN, (px + 30, py - 30), (px + 150, py - 30), 1)
                self.draw_text(f"HEDEF: {loc['name']}", self.font_small, self.C_CYAN, px + 35, py - 46, "topleft")
                self.draw_text(f"LAT: {loc['lat']:.2f} LON: {loc['lon']:.2f}", self.font_small, self.C_GREEN, px + 35, py - 28, "topleft")

    def draw_rocket_preview(self, x, y, sel_roc):
        w = 260
        h = 420
        self.draw_panel(x, y, w, h, "YAPISAL ÖNİZLEME (HOLOGRAM)", self.C_CYAN, glow=True)
        
        # Shader/Scanner effect
        scan_y = (self.anim_time * 150) % h
        scanner_surf = pygame.Surface((w, 2), pygame.SRCALPHA)
        scanner_surf.fill((0, 255, 255, 100))
        self.screen.blit(scanner_surf, (x, y + scan_y))
        
        surf = pygame.Surface((w, h), pygame.SRCALPHA)
        sx = w // 2
        sy_base = h - 30

        if sel_roc == 0: # Saturn V
            w_r = 40
            h_r = 300
            pygame.draw.rect(surf, (240, 240, 240), (sx - w_r//2, sy_base - h_r, w_r, h_r)) 
            pygame.draw.rect(surf, (20, 20, 20), (sx - w_r//2, sy_base - 80, 10, 40))
            pygame.draw.rect(surf, (20, 20, 20), (sx + w_r//2 - 10, sy_base - 80, 10, 40))
            pygame.draw.rect(surf, (20, 20, 20), (sx - w_r//2, sy_base - 200, 10, 40))
            pygame.draw.rect(surf, (20, 20, 20), (sx + w_r//2 - 10, sy_base - 200, 10, 40))
            pygame.draw.rect(surf, (20, 20, 20), (sx - w_r//2, sy_base - 250, w_r, 10))
            pygame.draw.rect(surf, (200, 200, 200), (sx - 10, sy_base - h_r - 30, 20, 30))
            pygame.draw.polygon(surf, (240, 240, 240), [(sx - 10, sy_base - h_r - 30), (sx + 10, sy_base - h_r - 30), (sx, sy_base - h_r - 50)])
            pygame.draw.line(surf, (240, 240, 240), (sx, sy_base - h_r - 50), (sx, sy_base - h_r - 70), 2)
            pygame.draw.rect(surf, (30, 30, 30), (sx - 18, sy_base, 36, 15)) 

        elif sel_roc == 1: # SLS
            w_r = 30
            h_r = 280
            pygame.draw.rect(surf, (200, 100, 30), (sx - w_r//2, sy_base - h_r, w_r, h_r))
            pygame.draw.rect(surf, (240, 240, 240), (sx - w_r//2 - 12, sy_base - h_r + 40, 12, h_r - 20))
            pygame.draw.rect(surf, (240, 240, 240), (sx + w_r//2, sy_base - h_r + 40, 12, h_r - 20))
            pygame.draw.polygon(surf, (240, 240, 240), [(sx - w_r//2 - 12, sy_base - h_r + 40), (sx - w_r//2, sy_base - h_r + 40), (sx - w_r//2 - 6, sy_base - h_r + 20)])
            pygame.draw.polygon(surf, (240, 240, 240), [(sx + w_r//2, sy_base - h_r + 40), (sx + w_r//2 + 12, sy_base - h_r + 40), (sx + w_r//2 + 6, sy_base - h_r + 20)])
            pygame.draw.rect(surf, (200, 200, 200), (sx - 10, sy_base - h_r - 20, 20, 20))
            pygame.draw.polygon(surf, (240, 240, 240), [(sx - 10, sy_base - h_r - 20), (sx + 10, sy_base - h_r - 20), (sx, sy_base - h_r - 40)])
            pygame.draw.line(surf, (240, 240, 240), (sx, sy_base - h_r - 40), (sx, sy_base - h_r - 60), 2)
            pygame.draw.rect(surf, (30, 30, 30), (sx - 12, sy_base, 24, 12))

        elif sel_roc == 2: # Soyuz 2
            w_r = 20
            h_r = 180
            pygame.draw.rect(surf, (200, 200, 200), (sx - w_r//2, sy_base - h_r, w_r, h_r))
            pygame.draw.polygon(surf, (160, 160, 160), [(sx - w_r//2, sy_base - 100), (sx - w_r//2 - 15, sy_base), (sx - w_r//2, sy_base)])
            pygame.draw.polygon(surf, (160, 160, 160), [(sx + w_r//2, sy_base - 100), (sx + w_r//2 + 15, sy_base), (sx + w_r//2, sy_base)])
            pygame.draw.polygon(surf, (240, 90, 40), [(sx - w_r//2, sy_base - 10), (sx - w_r//2 - 15, sy_base), (sx - w_r//2, sy_base)])
            pygame.draw.polygon(surf, (240, 90, 40), [(sx + w_r//2, sy_base - 10), (sx + w_r//2 + 15, sy_base), (sx + w_r//2, sy_base)])
            pygame.draw.polygon(surf, (180, 180, 180), [(sx - w_r//2, sy_base - h_r), (sx + w_r//2, sy_base - h_r), (sx, sy_base - h_r - 30)])
            pygame.draw.line(surf, (180, 180, 180), (sx, sy_base - h_r - 30), (sx, sy_base - h_r - 50), 2)
            pygame.draw.rect(surf, (30, 30, 30), (sx - 8, sy_base, 16, 10))

        self.screen.blit(surf, (x, y))

    def render(self, dt):
        self.anim_time += dt
        self.screen.fill(self.C_BG)
        
        self.draw_text("error404 Protokolü: ERROR 4 GÖREV HAZIRLIK VE SENSÖR AĞI [AĞA BAĞLI]", self.font_title, self.C_CYAN, 40, 20, "topleft")
        
        self.draw_world_map()
        self.draw_rocket_preview(60, 260, self.sel_roc)
        
        rx = self.right_panel_x
        rw = 420
        cy = 80
        
        # PARAMETRE PANELİ
        cy = self.draw_panel(rx, cy, rw, 310, "GÖREV PARAMETRELERİ", self.C_CYAN, glow=True)
        cx = rx + rw // 2
        
        # Lokasyon
        str_y = cy + 15
        self.draw_text("FIRLATMA İSTASYONU (BAZ)", self.font_small, self.C_GRAY, cx, str_y, "center")
        self.draw_button(self.btn_loc_prev, "<")
        self.draw_text(self.locations[self.sel_loc]["name"], self.font_medium, self.C_GREEN, cx, str_y+30, "center")
        self.draw_button(self.btn_loc_next, ">")
        
        # Roket
        str_y += 80
        self.draw_text("ROKET / YÜK SINIFI", self.font_small, self.C_GRAY, cx, str_y, "center")
        self.draw_button(self.btn_roc_prev, "<")
        self.draw_text(self.rockets[self.sel_roc]["name"], self.font_medium, self.C_CYAN, cx, str_y+30, "center")
        self.draw_button(self.btn_roc_next, ">")
        
        # Tarih
        str_y += 80
        self.draw_text("HEDEFLENEN FIRLATMA PLANI", self.font_small, self.C_GRAY, cx, str_y, "center")
        self.draw_button(self.btn_dat_prev, "<")
        self.draw_text(self.dates[self.sel_date], self.font_medium, self.C_CYAN, cx, str_y+30, "center")
        self.draw_button(self.btn_dat_next, ">")
        
        # RİSK PANELİ
        cy = 420
        cy = self.draw_panel(rx, cy, rw, 310, "CANLI METEOROLOJİ & RİSK ANALİZİ", self.C_CYAN, glow=True)
        
        if self.current_weather is None:
            pulse = int(abs(math.sin(self.anim_time * 6)) * 255)
            self.draw_text("SENSÖRLER TARANIYOR...", self.font_medium, (pulse, pulse, pulse), cx, cy + 50, "center")
            self.draw_button(self.btn_launch_rect, "BAĞLANTI BEKLENİYOR", False, disabled=True)
        else:
            wind = self.current_weather.get("wind_speed", 0)
            temp = self.current_weather.get("temperature", 20)
            weather = self.current_weather.get("weather", "CLEAR")
             
            # Risk Algoritması
            risk_pct = 3.2 + (wind * 1.62)
            if weather == "RAIN": risk_pct += 22.8
            elif weather == "CLOUDY": risk_pct += 7.4
            elif weather == "THUNDERSTORM": risk_pct += 78.5
            if temp < 8: risk_pct += (8 - temp) * 1.3
            elif temp > 35: risk_pct += (temp - 35) * 1.5
            
            risk_pct = min(100.0, max(0.0, risk_pct))
            
            cy_data = cy + 20
            wx_tr = {"CLEAR": "AÇIK HAVA", "CLOUDY": "BULUTLU", "RAIN": "YAĞMURLU", "THUNDERSTORM": "FIRTINA / ŞİMŞEK"}
            v_color = self.C_RED if weather == "THUNDERSTORM" else self.C_CYAN
            cy_data = self.draw_data_row("Atmosfer", wx_tr.get(weather, weather), "", rx + 20, cy_data, value_color=v_color, bar_w=200)
            
            w_color = self.C_RED if wind > 60 else (self.C_YELLOW if wind > 30 else self.C_CYAN)
            cy_data = self.draw_data_row("Rüzgar Şiddeti", f"{wind:.1f}", "km/h", rx + 20, cy_data, value_color=w_color, bar_pct=wind/120.0, bar_color=w_color, bar_w=200)
            
            cy_data = self.draw_data_row("Yüzey Isısı", f"{temp:+.1f}", "°C", rx + 20, cy_data, bar_w=200)
            
            cy_data += 20
            r_color = self.C_RED if risk_pct > 75 else (self.C_YELLOW if risk_pct > 30 else self.C_GREEN)
            self.draw_text("SEÇILI ROKET İÇIN SİMÜLE EDİLEN KAZA RİSKİ", self.font_medium, self.C_WHITE, cx, cy_data, "center")
            
            cy_data += 20
            bar_w = 340
            bar_x = rx + (rw - bar_w)//2
            pygame.draw.rect(self.screen, self.C_DARK_GRAY, (bar_x, cy_data, bar_w, 24), border_radius=4)
            fill_w = int(bar_w * (risk_pct / 100))
            if fill_w > 0:
                 pygame.draw.rect(self.screen, r_color, (bar_x, cy_data, fill_w, 24), border_radius=4)
                 glow_s = pygame.Surface((fill_w, 30), pygame.SRCALPHA)
                 glow_s.fill((*r_color[:3], 40))
                 self.screen.blit(glow_s, (bar_x, cy_data - 3))
                 
            self.draw_text(f"%{int(risk_pct)}", self.font_title, self.C_WHITE, bar_x + bar_w//2, cy_data - 2, "center")
            
            cy_data += 45
            if risk_pct > 75:
                 self.draw_text("⚠ KRİTİK RİSK - HAVA ŞARTLARI FIRLATMA İÇİN ÇOK TEHLİKELİ", self.font_medium, self.C_RED, cx, cy_data, "center")
                 self.draw_button(self.btn_launch_rect, "SİSTEMİ YİNE DE ZORLA (TEHLİKELİ)", True, alert=True)
            elif risk_pct > 30:
                 self.draw_text("⚠ UYARI: ORTA SEVİYE RİSK", self.font_medium, self.C_YELLOW, cx, cy_data, "center")
                 self.draw_button(self.btn_launch_rect, "DİKKATLİ FIRLAT (BAŞLAT)", False)
            else:
                 self.draw_text("✓ UÇUŞA UYGUN VE GÜVENLİ", self.font_medium, self.C_GREEN, cx, cy_data, "center")
                 self.draw_button(self.btn_launch_rect, "GÖREVİ BAŞLAT", False)

        self.screen.blit(self.scanline_surf, (0, 0))
        pygame.display.flip()

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            pos = event.pos
            
            # Tıklanabilir Harita İnteraksiyonu
            if self.map_rect.collidepoint(pos):
                map_x, map_y, map_w, map_h = self.map_rect.x, self.map_rect.y, self.map_rect.width, self.map_rect.height
                for i, loc in enumerate(self.locations):
                    px = map_x + int(loc["x"] * map_w)
                    py = map_y + int(loc["y"] * map_h)
                    if math.hypot(pos[0] - px, pos[1] - py) < 15:
                        self.sel_loc = i
                        break

            # Arayüz Butonları
            if self.btn_loc_prev.collidepoint(pos): self.sel_loc = (self.sel_loc - 1) % len(self.locations)
            elif self.btn_loc_next.collidepoint(pos): self.sel_loc = (self.sel_loc + 1) % len(self.locations)
            elif self.btn_roc_prev.collidepoint(pos): self.sel_roc = (self.sel_roc - 1) % len(self.rockets)
            elif self.btn_roc_next.collidepoint(pos): self.sel_roc = (self.sel_roc + 1) % len(self.rockets)
            elif self.btn_dat_prev.collidepoint(pos): self.sel_date = (self.sel_date - 1) % len(self.dates)
            elif self.btn_dat_next.collidepoint(pos): self.sel_date = (self.sel_date + 1) % len(self.dates)
            elif self.btn_launch_rect.collidepoint(pos):
                if self.current_weather is not None:
                    return "LAUNCH"
        return None

    def get_selections(self):
        risk_pct = 5
        if self.current_weather is not None:
            wind = self.current_weather.get("wind_speed", 0)
            weather = self.current_weather.get("weather", "CLEAR")
            temp = self.current_weather.get("temperature", 20)
            
            risk_pct = 3.2 + (wind * 1.62)
            if weather == "RAIN": risk_pct += 22.8
            elif weather == "CLOUDY": risk_pct += 7.4
            elif weather == "THUNDERSTORM": risk_pct += 78.5
            if temp < 8: risk_pct += (8 - temp) * 1.3
            elif temp > 35: risk_pct += (temp - 35) * 1.5
            
            risk_pct = min(100.0, max(0.0, risk_pct))
            
        return {
            "location": self.locations[self.sel_loc],
            "rocket": self.rockets[self.sel_roc],
            "date_offset_hours": self.sel_date,
            "risk_pct": risk_pct,
            "full_weather_data": getattr(self, "full_weather_data", None)
        }

class SimulatorUI:
    def __init__(self, screen_width=1400, screen_height=900):
        self.width = screen_width
        self.height = screen_height
        self.screen = pygame.display.set_mode((self.width, self.height))
        pygame.display.set_caption("ERROR 4 — 2.5D İzometrik Lojistik Simülatörü")

        self.C_BG_SKY = (30, 58, 138) # Blue-900
        self.C_CYAN = (6, 182, 212) # Cyan-500
        self.C_CYAN_DIM = (22, 78, 99) # Cyan-900
        self.C_CYAN_DARK = (8, 51, 68) 
        self.C_ORANGE = (249, 115, 22) # Orange-500
        self.C_WHITE = (248, 250, 252) # Slate-50
        self.C_GRAY = (148, 163, 184) # Slate-400
        self.C_DARK_GRAY = (30, 41, 59) # Slate-800
        self.C_GREEN = (16, 185, 129) # Emerald-500
        self.C_RED = (244, 63, 94) # Rose-500
        self.C_YELLOW = (245, 158, 11) # Amber-500
        self.C_PANEL_BORDER = (15, 118, 110) # Teal-600

        pygame.font.init()
        self.font_title = pygame.font.SysFont("consolas", 14, bold=True)
        self.font_value = pygame.font.SysFont("consolas", 18, bold=True)
        self.font_label = pygame.font.SysFont("consolas", 13)
        self.font_small = pygame.font.SysFont("consolas", 11)
        self.font_key = pygame.font.SysFont("consolas", 12, bold=True)

        self.stars = []
        for _ in range(500):
            # Distribute stars in a large distant sphere/dome
            self.stars.append(Star3D(
                random.randint(-4000, 4000),
                random.randint(15000, 50000), # Very high up
                random.randint(-4000, 4000),
                random.uniform(0.2, 1.0),
                random.uniform(0.5, 3.0)
            ))
        
        self.clouds3d = []
        for _ in range(40):
            cx = random.randint(-2000, 2000)
            cz = random.randint(-2000, 2000)
            cy = random.randint(1000, 6000)
            cr = random.randint(80, 400)
            self.clouds3d.append({"x": cx, "y": cy, "z": cz, "radius": cr})

        self.particles3d = []
        self.alt_history = []
        self.vel_history = []
        self.max_history = 300
        self.anim_time = 0.0

        self.scanline_surf = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        for y in range(0, self.height, 3):
            pygame.draw.line(self.scanline_surf, (0, 0, 0, 18), (0, y), (self.width, y))

        self.camera_px_x = self.width // 2
        # Camera starts looking a bit down so we see the pad
        self.camera_px_y = self.height - 200
        
        self.explosion_triggered = False
        self.lightning_timer = 0.0
        
        self.event_feed = []
        self.event_flags = {
            "liftoff": False,
            "max_q": False,
            "space": False,
            "crash": False
        }

        # Iso Scale: converting physics meters to visual units
        self.V_SCALE = 1.5
        
        self.btn_report = pygame.Rect(0, 0, 260, 36)
        self.report_generated = False
        self.full_weather_data = None
        self.loc_name = "BILINMEYEN"
        self.rocket_name = "BILINMEYEN"
        self.sel_date_hours = 0
        self.risk_pct = 0

    def iso_project(self, x, y, z):
        """
        Convert 3D World (x, y, z) to 2D Screen (sx, sy).
        y is altitude (up). x and z are ground plane.
        Using 2:1 isometric projection.
        """
        # We apply scale before projection
        x *= self.V_SCALE
        y *= self.V_SCALE
        z *= self.V_SCALE

        sx = (x - z) * 0.866
        sy = (x + z) * 0.5 - y
        
        return sx, sy

    def get_screen_pos(self, x, y, z):
        """
        Get absolute screen pixel, offset by camera.
        Camera centers on rocket.
        """
        sx, sy = self.iso_project(x, y, z)
        # Assuming camera_px_x/y is where World 0,0,0 is drawn.
        # But we want camera to FOLLOW the rocket.
        # If camera_target is rocket, then we shift the world.
        return self.camera_px_x + sx, self.camera_px_y + sy

    def trigger_explosion(self, rx, ry, rz):
        if self.explosion_triggered: return
        self.explosion_triggered = True
        for _ in range(400):
            theta = random.uniform(0, math.pi * 2)
            phi = random.uniform(0, math.pi)
            speed = random.uniform(50, 600)
            
            # spherical explosion
            vx = math.sin(phi) * math.cos(theta) * speed
            vz = math.sin(phi) * math.sin(theta) * speed
            vy = math.cos(phi) * speed

            lifetime = random.uniform(1.0, 4.0)
            
            t = random.random()
            if t < 0.1:
                color = (255, 255, 200) 
            elif t < 0.4:
                color = (255, random.randint(100, 200), 0) 
            elif t < 0.6:
                color = (200, 0, 0)
            else:
                c = random.randint(30, 80)
                color = (c, c, c) 
                lifetime += 2.0 
                
            shape = "circle" if t < 0.9 else "rect" # Some debris rectangles
            size = random.uniform(4, 15) if shape == "circle" else random.uniform(2, 6)
            self.particles3d.append(Particle3D(rx, ry, rz, vx, vy, vz, lifetime, color, size, shape))

    def draw_text(self, text, font, color, x, y, anchor="topleft"):
        surface = font.render(str(text), True, color)
        rect = surface.get_rect()
        if anchor == "topleft": rect.topleft = (x, y)
        elif anchor == "topright": rect.topright = (x, y)
        elif anchor == "center": rect.center = (x, y)
        self.screen.blit(surface, rect)
        return rect

    def draw_panel(self, x, y, w, h, title="", border_color=None, glow=False):
        bc = border_color or self.C_PANEL_BORDER
        panel = pygame.Surface((w, h), pygame.SRCALPHA)
        panel.fill((6, 6, 12, 220))
        self.screen.blit(panel, (x, y))
        if glow:
            glow_surf = pygame.Surface((w + 8, h + 8), pygame.SRCALPHA)
            pygame.draw.rect(glow_surf, (*bc[:3], 25), (0, 0, w + 8, h + 8), border_radius=6)
            self.screen.blit(glow_surf, (x - 4, y - 4))
        pygame.draw.rect(self.screen, bc, (x, y, w, h), 1, border_radius=4)
        pygame.draw.line(self.screen, bc, (x + 1, y), (x + w - 1, y), 2)
        if title:
            title_bg = pygame.Surface((w - 2, 22), pygame.SRCALPHA)
            title_bg.fill((*bc[:3], 40))
            self.screen.blit(title_bg, (x + 1, y + 1))
            self.draw_text(f"  ◆ {title}", self.font_title, bc, x + 8, y + 4)
            pygame.draw.line(self.screen, (*bc[:3], 60) if len(bc) == 3 else bc, (x + 1, y + 23), (x + w - 1, y + 23), 1)
        return y + 28 

    def draw_data_row(self, label, value, unit, x, y, label_color=None, value_color=None, bar_pct=None, bar_color=None):
        lc = label_color or self.C_GRAY
        vc = value_color or self.C_CYAN
        self.draw_text(label, self.font_label, lc, x, y)
        r = self.draw_text(f"{value}", self.font_value, vc, x + 160, y - 2)
        self.draw_text(unit, self.font_small, self.C_GRAY, r.right + 4, y + 4)
        if bar_pct is not None:
            bc = bar_color or self.C_CYAN
            bar_x, bar_y, bar_w, bar_h = x, y + 22, 240, 4
            pygame.draw.rect(self.screen, self.C_DARK_GRAY, (bar_x, bar_y, bar_w, bar_h), border_radius=2)
            fill_w = max(0, min(bar_w, int(bar_w * bar_pct)))
            if fill_w > 0:
                pygame.draw.rect(self.screen, bc, (bar_x, bar_y, fill_w, bar_h), border_radius=2)
                glow = pygame.Surface((fill_w, bar_h + 6), pygame.SRCALPHA)
                glow.fill((*bc[:3], 30))
                self.screen.blit(glow, (bar_x, bar_y - 3))
        return y + 30

    def draw_indicator(self, label, status_ok, x, y, ok_text="UYGUN", fail_text="RİSKLİ", force_color=None):
        color = force_color if force_color else (self.C_GREEN if status_ok else self.C_RED)
        text = ok_text if status_ok else fail_text
        self.draw_text(label, self.font_label, self.C_GRAY, x, y)
        pygame.draw.circle(self.screen, color, (x + 160, y + 7), 5)
        if not status_ok and not force_color:
            pulse = abs(math.sin(self.anim_time * 4)) * 0.6 + 0.3
            glow_surf = pygame.Surface((20, 20), pygame.SRCALPHA)
            pygame.draw.circle(glow_surf, (*color[:3], int(60 * pulse)), (10, 10), 10)
            self.screen.blit(glow_surf, (x + 150, y - 3))
        self.draw_text(text, self.font_label, color, x + 175, y)
        return y + 20

    def draw_environment(self, rocket, environment, dt):
        alt = max(0, rocket.altitude)
        space_start = 1000.0  
        ratio = min(1.0, alt / space_start)
        
        weather = environment.get("weather", "CLEAR")
        
        # 1. Background Fill
        if weather in ["RAIN", "THUNDERSTORM"] and alt < 10000:
            r, g, b = 15, 20, 30 
        elif weather == "CLOUDY" and alt < 10000:
            r, g, b = 30, 41, 59
        else:
            # Atmosferden çıkarken giderek artan non-linear bir renk solması
            blend = min(1.0, ratio**1.5)
            r = int(self.C_BG_SKY[0] * (1 - blend))
            g = int(self.C_BG_SKY[1] * (1 - blend))
            b = int(self.C_BG_SKY[2] * (1 - blend))
        self.screen.fill((r, g, b))

        # 2. Stars
        if ratio > 0.05:
            for star in self.stars:
                sx, sy = self.get_screen_pos(star.x, star.y, star.z)
                if 0 < sx < self.width and 0 < sy < self.height: 
                    twinkle = abs(math.sin(self.anim_time * star.twinkle_speed + star.phase))
                    bright = int(star.brightness * twinkle * 180 * ratio) + int(50 * ratio)
                    bright = min(255, max(0, bright))
                    self.screen.set_at((int(sx), int(sy)), (bright, bright, int(bright * 0.95)))

        # 3. 2.5D Ground Grid (Launch Pad & Area)
        # We draw a grid around the center (0,0)
        grid_step = 100
        grid_radius = 2000
        
        # Only draw ground if it's visible (alt isn't super high, or it just shrinks to dot)
        if alt < 30000:
            grid_alpha = int(255 * (1 - ratio))
            if grid_alpha > 5:
                # Horizon fade approach:
                surf = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
                grid_color = (0, 80, 80, max(10, grid_alpha // 3))
                thick_color = (0, 150, 150, max(20, grid_alpha // 2))

                # Kinetik hareket: Roket yükseldikçe ızgara aşağı/kendine doğru akar
                offset = (rocket.altitude * 2.5) % grid_step

                for i in range(-grid_radius, grid_radius + 1, grid_step):
                    # X eksenindeki çizgiler (Z'ye doğru)
                    x = i + offset
                    px1, py1 = self.get_screen_pos(x, 0, -grid_radius)
                    px2, py2 = self.get_screen_pos(x, 0, grid_radius)
                    pygame.draw.line(surf, grid_color, (px1, py1), (px2, py2), 1)

                    # Z eksenindeki çizgiler (X'e doğru)
                    z = i + offset
                    px1, py1 = self.get_screen_pos(-grid_radius, 0, z)
                    px2, py2 = self.get_screen_pos(grid_radius, 0, z)
                    pygame.draw.line(surf, grid_color, (px1, py1), (px2, py2), 1)

                # Pad Polygon
                pad_points = [
                    self.get_screen_pos(-20, 0, -20),
                    self.get_screen_pos(20, 0, -20),
                    self.get_screen_pos(20, 0, 20),
                    self.get_screen_pos(-20, 0, 20)
                ]
                pygame.draw.polygon(surf, (150, 150, 150, grid_alpha), pad_points)
                # Outer ring
                pygame.draw.polygon(surf, (0, 255, 255, grid_alpha), pad_points, 2)

                self.screen.blit(surf, (0,0))
                px, py = self.get_screen_pos(0, 0, 0)
                self.draw_text("MARMARİS UZAY LİMANI", self.font_small, (150,150,150,grid_alpha), px+20, py+10)

        # 4. Earth Curvature / Globe when high up using a giant circle below the ground
        if alt > 500:
            globe_y = -2000 # The globe center drops in altitude offset
            gx, gy = self.get_screen_pos(0, globe_y, 0)
            radius = int(2000 * self.V_SCALE * 0.5)
            
            if gy - radius < self.height: # If top of globe is visible
                globe_rect = pygame.Rect(gx - radius, gy - radius, radius*2, radius*2)
                # To prevent pygame error for too large arcs, clip
                if globe_rect.width < 10000:
                    earth_surf = pygame.Surface((radius*2, radius*2), pygame.SRCALPHA)
                    pygame.draw.circle(earth_surf, (0, 30, 80, min(200, int(ratio*200))), (radius, radius), radius)
                    # Edge glow (Atmosphere)
                    pygame.draw.circle(earth_surf, (0, 150, 255, min(100, int(ratio*100))), (radius, radius), radius, 10 + int(ratio*20))
                    self.screen.blit(earth_surf, (gx - radius, gy - radius))

        # 5. Clouds 3D
        for c in self.clouds3d:
            cx, cy = self.get_screen_pos(c["x"], c["y"], c["z"])
            if 0 < cx < self.width and 0 < cy < self.height:
                cloud_alpha = int(255 * (1 - ratio)) 
                if weather in ["RAIN", "THUNDERSTORM"]: c_color = (80, 80, 90, cloud_alpha // 2)
                else: c_color = (240, 240, 250, cloud_alpha // 2)
                
                if cloud_alpha > 5:
                    rad = int(c["radius"] * self.V_SCALE * 0.5) # Ellipse scale
                    if rad > 0:
                        cloud_surf = pygame.Surface((rad*2, rad), pygame.SRCALPHA)
                        pygame.draw.ellipse(cloud_surf, c_color, (0, 0, rad*2, rad))
                        self.screen.blit(cloud_surf, (int(cx) - rad, int(cy) - rad//2))

        # 6. Weather Effects (Rain & Lightning)
        if alt < 12000:
            if weather in ["RAIN", "THUNDERSTORM"]:
                for _ in range(40):
                    rx = random.randint(0, self.width)
                    ry = random.randint(0, self.height)
                    length = random.randint(15, 30)
                    pygame.draw.line(self.screen, (150, 150, 180, 100), (rx, ry), (rx-10, ry+length), 1)

            if weather == "THUNDERSTORM":
                self.lightning_timer -= dt
                if self.lightning_timer <= 0:
                    if random.random() < 0.05:
                        flash = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
                        flash.fill((255, 255, 255, 80))
                        self.screen.blit(flash, (0,0))
                        self.lightning_timer = random.uniform(0.5, 3.0)

        # 7. Lunar Globe & Surface Grid (When close to Moon)
        D_moon = rocket.physics.D_moon
        if alt > D_moon * 0.1:  # start showing at 10% of way
            moon_dist = max(0, D_moon - alt)
            # Yüksekliğe bağlı şeffaflık
            moon_alpha = min(255, max(0, int(255 - (moon_dist / (D_moon * 0.9) * 255))))
            m_color = (180, 180, 190, moon_alpha)
            thick_m = (230, 230, 250, moon_alpha)
            
            # 7.a Draw Massive Lunar Sphere
            if alt > D_moon * 0.1:
                moon_globe_y = D_moon + 12000 # Center of moon is 12km below the surface pad
                mx, my = self.get_screen_pos(0, moon_globe_y, 0)
                radius_m = int(12000 * self.V_SCALE * 0.5)
                
                if my - radius_m < self.height and my + radius_m > 0:
                    # Draw directly to screen to avoid huge Surface allocations -> massive moon
                    if moon_alpha > 5:
                        pygame.draw.circle(self.screen, (18, 19, 23), (int(mx), int(my)), radius_m)
                        pygame.draw.circle(self.screen, (70, 75, 80), (int(mx), int(my)), radius_m, max(2, radius_m//300))
                        
                        # Craters (Deterministic)
                        crater_rnd = random.Random(42)
                        for _ in range(80):
                            cx = crater_rnd.randint(-radius_m, radius_m)
                            cy = crater_rnd.randint(0, radius_m) # bottom hemisphere
                            cr = crater_rnd.randint(max(20, radius_m//40), max(30, radius_m//8))
                            if cx**2 + cy**2 < (radius_m - cr)**2:
                                pygame.draw.circle(self.screen, (12, 13, 16), (int(mx + cx), int(my + cy)), cr)
                                pygame.draw.circle(self.screen, (9, 10, 12), (int(mx + cx), int(my + cy)), cr, max(1, cr//10))

            # 7.b Lunar Surface Grid
            moon_surf = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
            target_y = D_moon
            offset_m = (alt * 2.5) % grid_step
            
            for i in range(-grid_radius*2, grid_radius*2 + 1, grid_step):
                x = i + offset_m
                px1, py1 = self.get_screen_pos(x, target_y, -grid_radius*2)
                px2, py2 = self.get_screen_pos(x, target_y, grid_radius*2)
                pygame.draw.line(moon_surf, m_color, (px1, py1), (px2, py2), 1)
                
                z = i + offset_m
                px1, py1 = self.get_screen_pos(-grid_radius*2, target_y, z)
                px2, py2 = self.get_screen_pos(grid_radius*2, target_y, z)
                pygame.draw.line(moon_surf, m_color, (px1, py1), (px2, py2), 1)
                
            # Lunar Landing Pad
            moon_pad = [
                self.get_screen_pos(-40, target_y, -40),
                self.get_screen_pos(40, target_y, -40),
                self.get_screen_pos(40, target_y, 40),
                self.get_screen_pos(-40, target_y, 40)
            ]
            pygame.draw.polygon(moon_surf, (80, 80, 90, moon_alpha), moon_pad)
            pygame.draw.polygon(moon_surf, thick_m, moon_pad, 2)
                
            self.screen.blit(moon_surf, (0,0))
            px, py = self.get_screen_pos(0, target_y, 0)
            self.draw_text("TRANQUILITY BASE (AY ÜSSÜ)", self.font_small, thick_m, px+20, py-10)

    def draw_detailed_rocket_3d(self, rocket, dt):
        """Draw 2.5D Isometric Rocket and Particles."""
        rx, ry, rz = 0.0, rocket.altitude, 0.0

        if rocket.is_destroyed:
            self.trigger_explosion(rx, ry, rz)
        else:
            self.explosion_triggered = False

        # --- Solid Landing Animation (Burst of particles upon touchdown) ---
        if getattr(rocket, "is_landed_moon", False) and not getattr(self, "moon_landed_dust_triggered", False):
            self.moon_landed_dust_triggered = True
            for _ in range(300): # Solid moon landing dust & debris
                angle = random.uniform(0, math.pi * 2)
                speed = random.uniform(10, 120)
                phi = random.uniform(0, math.pi / 2.5)
                vx = math.cos(angle) * speed * math.cos(phi)
                vz = math.sin(angle) * speed * math.cos(phi)
                vy = math.sin(phi) * speed * 2.0
                c_val = random.randint(150, 200)
                color = (c_val, c_val, c_val + 10)
                size = random.uniform(4, 15)
                shape = "rect" if random.random() < 0.2 else "circle"
                self.particles3d.append(Particle3D(rx, rocket.physics.D_moon, rz, vx, vy, vz, random.uniform(2.0, 5.0), color, size, shape=shape))

        if getattr(rocket, "is_landed", False) and getattr(rocket, "sim_time", 0) > 5.0 and not rocket.crash and not getattr(rocket, "is_destroyed", False):
            if not getattr(self, "earth_landed_dust_triggered", False):
                self.earth_landed_dust_triggered = True
                for _ in range(300):
                    angle = random.uniform(0, math.pi * 2)
                    speed = random.uniform(10, 100)
                    phi = random.uniform(0, math.pi / 2.5)
                    vx = math.cos(angle) * speed * math.cos(phi)
                    vz = math.sin(angle) * speed * math.cos(phi)
                    vy = math.sin(phi) * speed * 1.5
                    c_val = random.randint(100, 150)
                    color = (c_val + 50, c_val + 30, c_val)
                    size = random.uniform(4, 15)
                    self.particles3d.append(Particle3D(rx, 0.0, rz, vx, vy, vz, random.uniform(2.0, 5.0), color, size, shape="circle"))

        # Add flame particles in 3D (Methane Blue Core + Orange Outer)
        if rocket.throttle_pct > 0 and not rocket.is_destroyed:
            count = int(rocket.throttle_pct * 30 * dt * 60)
            for _ in range(count):
                angle = random.uniform(0, math.pi * 2)
                radius = random.uniform(0, 2.5)
                p_x = rx + math.cos(angle) * radius
                p_z = rz + math.sin(angle) * radius
                p_y = ry - 2 
                
                speed = random.uniform(15, 60) * rocket.throttle_pct
                
                # 1. Underexpanded Plume (İrtifa Bazlı Egzoz Fanı)
                # Karman uzay sınırında (vakum) alev dışarı saçar
                expansion_factor = min(1.0, rocket.altitude / 45000.0)
                spread_mult = 0.4 + (expansion_factor * 3.5)
                v_y_mult = 6.0 - (expansion_factor * 2.0)
                
                v_x = math.cos(angle) * speed * spread_mult
                v_z = math.sin(angle) * speed * spread_mult
                v_y = -speed * v_y_mult 

                lifetime = random.uniform(0.1, 0.6)
                t = random.random()
                
                # Çift Parçacık Modeli: İç mavi neon çekirdek, dış turuncu difüzyon
                if radius < 0.8: 
                    if t < 0.5: color = (100, 220, 255) # Mavi Neon Şok Halkası
                    else: color = (50, 150, 255)
                else: 
                    if t < 0.3: color = (255, 180, 50) # Sıcak Turuncu
                    elif t < 0.7: color = (255, 100, 0)
                    else: color = (180, 50, 50) # Soğuyan kırmızı dış çeper

                size = random.uniform(2, 6) * rocket.throttle_pct
                self.particles3d.append(Particle3D(p_x, p_y, p_z, v_x, v_y, v_z, lifetime, color, size))

        # 2. Re-Entry Plazma (Heat Shield Ionization)
        if rocket.vel_y < -300 and rocket.altitude < 100000 and not rocket.is_destroyed:
            plasma_intensity = min(1.0, (abs(rocket.vel_y) - 300) / 1200.0)
            if plasma_intensity > 0:
                count_plasma = int(plasma_intensity * 80 * dt * 60)
                for _ in range(count_plasma):
                    angle = random.uniform(0, math.pi * 2)
                    r_p = random.uniform(4, 12) 
                    px = rx + math.cos(angle) * r_p
                    pz = rz + math.sin(angle) * r_p
                    py = ry - random.uniform(-10, 30) # Roketin çarpma (alt) bölgesi 
                    
                    vx = math.cos(angle) * random.uniform(5, 30)
                    vz = math.sin(angle) * random.uniform(5, 30)
                    vy = abs(rocket.vel_y) * 1.2 + random.uniform(50, 150) # Şok dalgası yukarı sıçrar
                    
                    # Starship Mor/Pembe (Titan-Class) plazması
                    t = random.random()
                    if t < 0.35: color = (236, 72, 153)   # Hot Pink/Magenta
                    elif t < 0.75: color = (244, 63, 94)  # Rose/Red
                    elif t < 0.90: color = (251, 146, 60) # Orange
                    else: color = (255, 255, 255)         # Plasma White
                    
                    self.particles3d.append(Particle3D(px, py, pz, vx, vy, vz, random.uniform(0.1, 0.35), color, random.uniform(4, 12)))

        # 3. Ground Dust Effect (Otonom İniş Tozu)
        if rocket.altitude < 180 and rocket.throttle_pct > 0 and not rocket.is_destroyed:
            dust_intensity = min(1.0, (180 - rocket.altitude) / 180.0) * rocket.throttle_pct
            count_dust = int(dust_intensity * 30 * dt * 60)
            for _ in range(count_dust):
                angle = random.uniform(0, math.pi * 2)
                rad = random.uniform(10, 50)
                px = rx + math.cos(angle) * rad
                pz = rz + math.sin(angle) * rad
                py = 0.1 # Yerden sıçrayış
                
                dv = random.uniform(30, 100)
                vx = math.cos(angle) * dv
                vz = math.sin(angle) * dv
                vy = random.uniform(10, 40)
                
                shade = random.randint(110, 160)
                color = (shade, shade - 15, shade - 30) # Kurak zemin rengi
                self.particles3d.append(Particle3D(px, py, pz, vx, vy, vz, random.uniform(1.0, 4.0), color, random.uniform(8, 25)))

        # Sort particles by Z-depth for correct pseudo-3D rendering (Z-sorting)
        # Using isometric depth formula roughly: depth = (x + y + z)
        # However, for pure isometric with Y up, depth = z - x. Actually, farther elements have smaller Y on screen but it's mixed.
        # We can just use the Y screen coordinate for sorting (lower screen Y = farther away in 2.5D if looking top-down).
        # Actually in standard isometric: depth = z + x (or z - x depending on quadrant). 
        # Standard: sx = (x-z), sy = (x+z)/2 - y.
        # Screen Y works decently for ground sorting, but Since height matters, true depth from camera:
        # Distance from viewer ~ (z + x). Higher (z+x) means farther away if we view from negative quadrant.
        self.particles3d.sort(key=lambda p: (p.z + p.x))

        for p in self.particles3d:
            p.update(dt)
            if p.is_dead(): continue
            alpha = p.lifetime / p.max_lifetime
            
            px, py = self.get_screen_pos(p.x, p.y, p.z)
            if 0 < px < self.width and 0 < py < self.height:
                if p.shape == "circle":
                    size = max(1, int(p.size * self.V_SCALE * alpha))
                    c = (*p.color, int(255 * alpha))
                    surf = pygame.Surface((size*2, size*2), pygame.SRCALPHA)
                    pygame.draw.circle(surf, c, (size, size), size)
                    self.screen.blit(surf, (int(px) - size, int(py) - size))
                else:
                    # Debris rect
                    size = max(2, int(p.size * self.V_SCALE))
                    c = (*p.color, int(255 * alpha))
                    surf = pygame.Surface((size*2, size*2), pygame.SRCALPHA)
                    pygame.draw.rect(surf, c, (0,0, size, size))
                    # Spin debris
                    rotated = pygame.transform.rotate(surf, p.x * 50)
                    self.screen.blit(rotated, (int(px), int(py)))
        
        self.particles3d = [p for p in self.particles3d if not p.is_dead()]

        # Draw Rocket 3D Model
        if not rocket.is_destroyed:
            # We draw a cylinder by drawing stacked ellipses or vertical lines.
            cyl_radius = 4 
            cyl_height = 40
            
            # Use `get_screen_pos` for bottom and top to scale it
            bx, by = self.get_screen_pos(rx, ry, rz)
            tx, ty = self.get_screen_pos(rx, ry + cyl_height, rz)
            
            r_scale_x = int(cyl_radius * self.V_SCALE * 0.866 * 2)
            r_scale_y = int(cyl_radius * self.V_SCALE * 0.5 * 2)

            if bx > -100 and bx < self.width + 100:
                # To draw isometric cylinder:
                # 1. Back/main body (polygon)
                # 2. Top ellipse
                # 3. Bottom ellipse
                
                w = r_scale_x
                h_diff = by - ty
                
                rocket_surf = pygame.Surface((w + 20, abs(h_diff) + r_scale_y + 20), pygame.SRCALPHA)
                
                # Offset in surface
                sx = 10 + w//2
                sy_top = 10 + r_scale_y//2
                sy_bot = sy_top + h_diff

                if "Saturn" in rocket.name:
                    pygame.draw.rect(rocket_surf, (240, 240, 240), (sx - w//2, sy_bot - h_diff, w, h_diff))
                    pygame.draw.rect(rocket_surf, (20, 20, 20), (sx - w//2, sy_bot - int(h_diff*0.25), w//4, int(h_diff*0.15)))
                    pygame.draw.rect(rocket_surf, (20, 20, 20), (sx + w//4, sy_bot - int(h_diff*0.25), w//4, int(h_diff*0.15)))
                    pygame.draw.rect(rocket_surf, (20, 20, 20), (sx - w//2, sy_bot - int(h_diff*0.65), w//4, int(h_diff*0.15)))
                    pygame.draw.rect(rocket_surf, (20, 20, 20), (sx + w//4, sy_bot - int(h_diff*0.65), w//4, int(h_diff*0.15)))
                    pygame.draw.rect(rocket_surf, (20, 20, 20), (sx - w//2, sy_bot - int(h_diff*0.8), w, int(h_diff*0.05)))
                    pygame.draw.rect(rocket_surf, (200, 200, 200), (sx - w//4, sy_top - int(h_diff*0.1), w//2, int(h_diff*0.1)))
                    pygame.draw.polygon(rocket_surf, (240, 240, 240), [(sx - w//4, sy_top - int(h_diff*0.1)), (sx + w//4, sy_top - int(h_diff*0.1)), (sx, sy_top - int(h_diff*0.2))])
                    pygame.draw.line(rocket_surf, (240, 240, 240), (sx, sy_top - int(h_diff*0.2)), (sx, sy_top - int(h_diff*0.3)), max(1, w//8))
                    pygame.draw.rect(rocket_surf, (30, 30, 30), (sx - w//2, sy_bot, w, int(h_diff*0.05))) 
                elif "SLS" in rocket.name:
                    pygame.draw.rect(rocket_surf, (200, 100, 30), (sx - w//2, sy_bot - h_diff, w, h_diff))
                    srb_w = max(2, w//3)
                    pygame.draw.rect(rocket_surf, (240, 240, 240), (sx - w//2 - srb_w, sy_bot - int(h_diff*0.85), srb_w, int(h_diff*0.9)))
                    pygame.draw.rect(rocket_surf, (240, 240, 240), (sx + w//2, sy_bot - int(h_diff*0.85), srb_w, int(h_diff*0.9)))
                    pygame.draw.polygon(rocket_surf, (240, 240, 240), [(sx - w//2 - srb_w, sy_bot - int(h_diff*0.85)), (sx - w//2, sy_bot - int(h_diff*0.85)), (sx - w//2 - srb_w//2, sy_bot - int(h_diff*0.95))])
                    pygame.draw.polygon(rocket_surf, (240, 240, 240), [(sx + w//2, sy_bot - int(h_diff*0.85)), (sx + w//2 + srb_w, sy_bot - int(h_diff*0.85)), (sx + w//2 + srb_w//2, sy_bot - int(h_diff*0.95))])
                    pygame.draw.rect(rocket_surf, (200, 200, 200), (sx - w//4, sy_top - int(h_diff*0.1), w//2, int(h_diff*0.1)))
                    pygame.draw.polygon(rocket_surf, (240, 240, 240), [(sx - w//4, sy_top - int(h_diff*0.1)), (sx + w//4, sy_top - int(h_diff*0.1)), (sx, sy_top - int(h_diff*0.2))])
                    pygame.draw.line(rocket_surf, (240, 240, 240), (sx, sy_top - int(h_diff*0.2)), (sx, sy_top - int(h_diff*0.3)), max(1, w//8))
                    pygame.draw.rect(rocket_surf, (30, 30, 30), (sx - w//3, sy_bot, int(w*0.66), int(h_diff*0.05)))
                elif "Soyuz" in rocket.name:
                    pygame.draw.rect(rocket_surf, (200, 200, 200), (sx - w//2, sy_bot - h_diff, w, h_diff))
                    srb_w = max(2, w//2)
                    pygame.draw.polygon(rocket_surf, (160, 160, 160), [(sx - w//2, sy_bot - int(h_diff*0.6)), (sx - w//2 - srb_w, sy_bot), (sx - w//2, sy_bot)])
                    pygame.draw.polygon(rocket_surf, (160, 160, 160), [(sx + w//2, sy_bot - int(h_diff*0.6)), (sx + w//2 + srb_w, sy_bot), (sx + w//2, sy_bot)])
                    pygame.draw.polygon(rocket_surf, (240, 90, 40), [(sx - w//2, sy_bot - int(h_diff*0.1)), (sx - w//2 - srb_w, sy_bot), (sx - w//2, sy_bot)])
                    pygame.draw.polygon(rocket_surf, (240, 90, 40), [(sx + w//2, sy_bot - int(h_diff*0.1)), (sx + w//2 + srb_w, sy_bot), (sx + w//2, sy_bot)])
                    pygame.draw.polygon(rocket_surf, (180, 180, 180), [(sx - w//2, sy_top), (sx + w//2, sy_top), (sx, sy_top - int(h_diff*0.15))])
                    pygame.draw.line(rocket_surf, (180, 180, 180), (sx, sy_top - int(h_diff*0.15)), (sx, sy_top - int(h_diff*0.3)), max(1, w//8))
                    pygame.draw.rect(rocket_surf, (30, 30, 30), (sx - w//4, sy_bot, w//2, int(h_diff*0.05)))
                else:
                    for i in range(-w//2, w//2):
                        norm = i / (w//2)
                        shade = int(240 - abs(norm)*100)
                        pygame.draw.line(rocket_surf, (shade, shade, shade+10), 
                                         (sx + i, sy_top), (sx + i, sy_bot))
                    pygame.draw.rect(rocket_surf, (30,30,30), (sx - w//2, sy_bot - 10, w, 6))
                    pygame.draw.polygon(rocket_surf, (220, 220, 230), [(sx, sy_top - int(15 * self.V_SCALE)), (sx - w//2, sy_top), (sx + w//2, sy_top)])
                    pygame.draw.line(rocket_surf, (50,50,50), (sx - w//2 - 4, sy_top + 5), (sx - w//2, sy_top + 5), 3)
                    pygame.draw.line(rocket_surf, (50,50,50), (sx + w//2, sy_top + 5), (sx + w//2 + 4, sy_top + 5), 3)
                    pygame.draw.polygon(rocket_surf, (30, 30, 35), [(sx - w//2 + 2, sy_bot), (sx + w//2 - 2, sy_bot), (sx + w//2 + 2, sy_bot + 6), (sx - w//2 - 2, sy_bot + 6)])

                visual_angle = rocket.pitch_deg - 90.0
                if rocket.is_destroyed:
                    visual_angle = rocket.rotation_angle

                if visual_angle != 0:
                    rotated = pygame.transform.rotate(rocket_surf, visual_angle)
                    new_rect = rotated.get_rect(center=(int(bx), int(by - h_diff//2)))
                    self.screen.blit(rotated, new_rect.topleft)
                else:
                    self.screen.blit(rocket_surf, (int(bx) - sx, int(by) - sy_bot))

    def update_events(self, rocket):
        def add_event(msg, alert=False):
            mins, secs = int(self.anim_time)//60, int(self.anim_time)%60
            color = self.C_RED if alert else self.C_CYAN
            self.event_feed.insert(0, (f"[{mins:02d}:{secs:02d}] {msg}", color))
            if len(self.event_feed) > 6:
                self.event_feed.pop()
                
        if rocket.altitude > 10 and not self.event_flags["liftoff"]:
            self.event_flags["liftoff"] = True
            add_event("Kalkış Doğrulandı! L+0")
            
        if 300 < rocket.velocity < 800 and not self.event_flags["max_q"]:
            self.event_flags["max_q"] = True
            add_event("Max-Q Bölgesine Girildi")
            
        if rocket.altitude > 100000 and not self.event_flags["space"]:
            self.event_flags["space"] = True
            add_event("Kármán Çizgisi Aşıldı (Uzay)")
            
        if rocket.is_destroyed and not self.event_flags["crash"]:
            self.event_flags["crash"] = True
            add_event("KATASTROFİK ARIZA!", alert=True)

    def render(self, rocket, environment, dt, time_warp):
        ui_dt = min(dt, 0.1) 
        self.anim_time += ui_dt
        self.update_events(rocket)

        # Y ekseninde takip
        target_cam_y = self.height - 250 + (rocket.altitude * self.V_SCALE)
        self.camera_px_y += (target_cam_y - self.camera_px_y) * 8 * ui_dt

        # Kamera Sarsıntısı (G-Force / Thrust)
        shake = 0.0
        if rocket.throttle_pct > 0.1 and not rocket.is_landed and not rocket.is_destroyed:
            shake = rocket.throttle_pct * 4.0
            if 300 < rocket.velocity < 800: # Max-Q area
                shake += 6.0
                
        # Re-Entry Plasma Shake (Atmosfere şiddetli yeniden giriş)
        if rocket.vel_y < -300 and rocket.altitude < 100000:
            shake += min(18.0, (abs(rocket.vel_y) - 300) / 40.0)
            
        if rocket.is_destroyed:
            shake = 18.0

        sx = random.uniform(-shake, shake)
        sy = random.uniform(-shake, shake)
        self.camera_px_x += sx
        self.camera_px_y += sy

        self.draw_environment(rocket, environment, ui_dt)
        self.draw_detailed_rocket_3d(rocket, ui_dt)
        
        self.camera_px_x -= sx
        self.camera_px_y -= sy

        if len(self.alt_history) == 0 or rocket.altitude != self.alt_history[-1]:
            self.alt_history.append(rocket.altitude)
            self.vel_history.append(rocket.velocity)
            if len(self.alt_history) > self.max_history:
                self.alt_history.pop(0)
                self.vel_history.pop(0)

        # ── STATUS HUD (Flat 2D over 2.5D) ──
        self.draw_hud(rocket, environment, time_warp)
        
        self.screen.blit(self.scanline_surf, (0, 0))
        pygame.display.flip()

    def draw_hud(self, rocket, environment, time_warp):
        bar_h = 32
        bar_surf = pygame.Surface((self.width, bar_h), pygame.SRCALPHA)
        bar_surf.fill((0, 8, 12, 180)) 
        self.screen.blit(bar_surf, (0, 0))
        pygame.draw.line(self.screen, self.C_CYAN_DARK, (0, bar_h), (self.width, bar_h), 1)

        self.draw_text("◆ ERROR 4", self.font_title, self.C_CYAN, 12, 8)
        self.draw_text("UZAY LİMANI SİMÜLATÖRÜ [2.5D ISO]", self.font_label, self.C_GRAY, 140, 10)

        mins = int(self.anim_time) // 60
        secs = int(self.anim_time) % 60
        warp_txt = f"[{time_warp}X WARP]" if time_warp > 1 else ""
        self.draw_text(f"T+ {mins:02d}:{secs:02d} {warp_txt}", self.font_value, 
                       self.C_CYAN if time_warp == 1 else self.C_YELLOW, self.width // 2, 5, anchor="center")

        if rocket.is_destroyed:
            status_text = "● KRİTİK ARIZA (İNFAİL)"
            status_color = self.C_RED
        elif rocket.crash:
            status_text = "● ÇAKILDI"
            status_color = self.C_RED
        else:
            status_text = "● YER ÜZERİNDE" if rocket.is_landed else "● UÇUŞTA (UZAY)" if rocket.altitude > 100000 else "● UÇUŞTA (ATMOSFER)"
            status_color = self.C_GREEN if rocket.is_landed else self.C_ORANGE
            
        self.draw_text(status_text, self.font_title, status_color, self.width - 15, 8, anchor="topright")

        # Sol Panel (Lojistik & Yapısal)
        col_x = 20
        col_w = 340
        cy = 55
        
        cy = self.draw_panel(col_x, cy, col_w, 190, "PROPULSION & DYNAMICS", self.C_CYAN, glow=True)
        fuel_pct = rocket.mass_fuel / 400000.0
        fuel_color = self.C_GREEN if fuel_pct > 0.3 else (self.C_YELLOW if fuel_pct > 0.1 else self.C_RED)
        cy = self.draw_data_row("Yakıt Entegresi", f"{rocket.mass_fuel / 1000:9.1f}", "ton", col_x + 10, cy + 5, value_color=fuel_color, bar_pct=fuel_pct, bar_color=fuel_color)
        cy = self.draw_data_row("İtki (Throttle)", f"{rocket.throttle_pct * 100:9.1f}", "%", col_x + 10, cy + 5, value_color=self.C_ORANGE if rocket.throttle_pct > 0.8 else self.C_CYAN, bar_pct=rocket.throttle_pct, bar_color=self.C_ORANGE)
        thrust_kn = rocket.thrust_n() / 1000
        cy = self.draw_data_row("Aktif İtki Gücü", f"{thrust_kn:9.1f}", "kN", col_x + 10, cy + 5)
        
        twr = rocket.thrust_n() / (rocket.total_mass() * 9.80665) if rocket.total_mass() > 0 else 0
        twr_color = self.C_GREEN if twr >= 1.0 else self.C_RED
        cy = self.draw_data_row("TWR (İtki/Ağırlık)", f"{twr:9.2f}", "", col_x + 10, cy + 5, value_color=twr_color)
        
        cy += 10
        cy = self.draw_panel(col_x, cy, col_w, 160, "KOMUTA KONTROLLERİ", self.C_CYAN)
        controls = [
            ("[SPACE] Manuel Gövde", "[L] Otonom Fırlatma"),
            ("[P] Ticari Yük Ekle ", "[R] Acil Sıfırlama"),
            ("[T] Time Warp (+X)  ", "[W] Rüzgar Regülatörü"),
            ("[A]/[D] PITCH Yönelim", "[X] FTS ABORT (KORUYUCU)")
        ]
        for c1, c2 in controls:
            self.draw_text(c1, self.font_label, self.C_WHITE, col_x + 15, cy + 5)
            self.draw_text(c2, self.font_label, self.C_WHITE, col_x + 180, cy + 5)
            cy += 20
        
        cy += 10
        self.btn_report.x = col_x + (col_w - 260) // 2
        self.btn_report.y = cy
        
        m_pos = pygame.mouse.get_pos()
        hover = self.btn_report.collidepoint(m_pos)
        r_color = self.C_GREEN if self.report_generated else (self.C_WHITE if hover else self.C_CYAN)
        b_color = (20, 40, 30) if self.report_generated else (30, 40, 50)
        
        pygame.draw.rect(self.screen, b_color, self.btn_report, border_radius=4)
        pygame.draw.rect(self.screen, r_color, self.btn_report, 1, border_radius=4)
        
        btn_txt = "RAPOR İNDİRİLDİ (PDF)" if self.report_generated else "GÖREV RAPORU OLUŞTUR"
        self.draw_text(btn_txt, self.font_key, r_color, self.btn_report.centerx, self.btn_report.centery, "center")
            
        cy += 50
        cy_feed = self.draw_panel(col_x, cy, col_w, 130, "GÖREV GÜNLÜĞÜ (EVENT FEED)", self.C_CYAN)
        for msg, color in self.event_feed[-7:]:
            self.draw_text(msg, self.font_small, color, col_x + 10, cy_feed + 5)
            cy_feed += 16
            
        if rocket.is_destroyed:
            pulse_alpha = int(abs(math.sin(self.anim_time * 5)) * 180) + 50
            crash_surf = pygame.Surface((col_w, 30), pygame.SRCALPHA)
            crash_surf.fill((*self.C_RED[:3], min(pulse_alpha, 120)))
            self.screen.blit(crash_surf, (col_x, cy_feed + 8))
            self.draw_text("⚠ KATASROFİK ARIZA — [R]", self.font_small, self.C_WHITE, col_x + 8, cy_feed + 14)

        # Sağ Panel (Telemetri & Altimetre)
        rx = self.width - 360
        rw = 340
        ry = 55
        
        ry = self.draw_panel(rx, ry, rw, 220, "HÜCRESEL TELEMETRİ GRAFİĞİ", self.C_CYAN)
        self.draw_telemetry_graph(rx, ry, rw, 180)
        
        # Altimetre Kasetleri
        if rocket.altitude > rocket.physics.D_moon * 0.8:
            moon_dist = rocket.physics.D_moon - rocket.altitude
            self.draw_tape("AY'A UZAKLIK (m)", moon_dist, rx, ry + 210, rw//2 - 10, 320, self.C_YELLOW)
        else:
            self.draw_tape("İRTİFA (m)", rocket.altitude, rx, ry + 210, rw//2 - 10, 320, self.C_CYAN)
            
        self.draw_tape("HIZ (m/s)", rocket.velocity, rx + rw//2 + 10, ry + 210, rw//2 - 10, 320, self.C_ORANGE)

        # NavBall (Suni Ufuk) ve Dinamik Basınç (Max-Q)
        self.draw_navball(rocket.pitch_deg, rx, ry + 540, rw)
        self.draw_maxq(rocket.q, rx, ry + 730, rw)
        
        # FMEA Görselleri ve Zafiyet Uyarıları
        if getattr(rocket, "engine_failure", False) and not rocket.is_destroyed:
            pulse_alpha = int(abs(math.sin(self.anim_time * 8)) * 200) + 55
            fmea_surf = pygame.Surface((self.width, 100), pygame.SRCALPHA)
            fmea_surf.fill((*self.C_RED[:3], pulse_alpha))
            self.screen.blit(fmea_surf, (0, self.height // 2 - 200))
            self.draw_text("!!! KRITIK MOTOR ARIZASI TESPIT EDILDI !!!", self.font_title, self.C_WHITE, self.width//2, self.height//2 - 180, "center")
            self.draw_text("SİSTEM KONTROL DIŞI. UÇUŞU SONLANDIRMAK İÇİN [X]'E BASIN.", self.font_value, self.C_WHITE, self.width//2, self.height//2 - 140, "center")
            
        if getattr(rocket, "is_landed_moon", False):
            # Animasyonlu İniş: Toz Bulutu Şok Dalgaları (2.5D Ellipse)
            for i in range(4):
                sw_rad = int(((self.anim_time * 600) + i*150) % 800)
                sw_alpha = max(0, 180 - int(sw_rad / 800.0 * 180))
                if sw_alpha > 5:
                    s_color = (150, 160, 170, sw_alpha)
                    sx, sy = self.get_screen_pos(0, rocket.physics.D_moon, 0)
                    rect_w = sw_rad * 2
                    rect_h = sw_rad * 0.5
                    if rect_w > 0 and rect_h > 0:
                        dust_surf = pygame.Surface((int(rect_w), int(rect_h)), pygame.SRCALPHA)
                        pygame.draw.ellipse(dust_surf, s_color, (0, 0, int(rect_w), int(rect_h)), max(1, int(sw_rad//6)))
                        self.screen.blit(dust_surf, (sx - rect_w/2, sy - rect_h/2))
            
            win_surf = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
            win_surf.fill((15, 15, 20, 200))
            self.screen.blit(win_surf, (0,0))
            
            text_alpha = int(abs(math.sin(self.anim_time * 2)) * 100) + 155
            self.draw_text("TRANQUILITY BASE BURADA. KARTAL İNDİ.", pygame.font.SysFont("consolas", 46, bold=True), (255, 220, 0, text_alpha), self.width//2, self.height//2 - 50, "center")
            self.draw_text(f"Hedef Mesafe: {rocket.physics.D_moon/1000:.1f} KM | Yüzey Çarpması: {-rocket.vel_y:.1f} m/s", self.font_title, self.C_WHITE, self.width//2, self.height//2 + 30, "center")
            self.draw_text("Tebrikler Komutan. İnsanlık için Dev Bir Adım. [R] menüye dön.", self.font_value, self.C_CYAN, self.width//2, self.height//2 + 80, "center")
            
        elif getattr(rocket, "is_landed", False) and self.event_flags.get("liftoff", False) and not rocket.crash and not getattr(rocket, "is_destroyed", False):
            # Animasyonlu İniş: Toz Bulutu Şok Dalgaları
            for i in range(4):
                sw_rad = int(((self.anim_time * 600) + i*150) % 800)
                sw_alpha = max(0, 180 - int(sw_rad / 800.0 * 180))
                if sw_alpha > 5:
                    s_color = (200, 180, 150, sw_alpha) # Kum / Toprak rengi şok dalgası
                    sx, sy = self.get_screen_pos(0, 0, 0)
                    rect_w = sw_rad * 2
                    rect_h = sw_rad * 0.5
                    if rect_w > 0 and rect_h > 0:
                        dust_surf = pygame.Surface((int(rect_w), int(rect_h)), pygame.SRCALPHA)
                        pygame.draw.ellipse(dust_surf, s_color, (0, 0, int(rect_w), int(rect_h)), max(1, int(sw_rad//6)))
                        self.screen.blit(dust_surf, (sx - rect_w/2, sy - rect_h/2))
            
            win_surf = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
            win_surf.fill((10, 15, 20, 200)) # Hafif mavi / karanlık filtre
            self.screen.blit(win_surf, (0,0))
            
            text_alpha = int(abs(math.sin(self.anim_time * 2)) * 100) + 155
            self.draw_text("DÜNYA'YA BAŞARILI İNİŞ. KARTAL YUVADA.", pygame.font.SysFont("consolas", 46, bold=True), (self.C_GREEN[0], self.C_GREEN[1], self.C_GREEN[2], text_alpha), self.width//2, self.height//2 - 50, "center")
            self.draw_text(f"Yüzey Çarpması: {-rocket.vel_y:.1f} m/s | Gövde Durumu: %100", self.font_title, self.C_WHITE, self.width//2, self.height//2 + 30, "center")
            self.draw_text("Tebrikler Komutan. Operasyon Tamamlandı. [R] menüye dön.", self.font_value, self.C_CYAN, self.width//2, self.height//2 + 80, "center")
            
        elif getattr(rocket, "orbit_achieved", False):
            win_surf = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
            win_surf.fill((10, 20, 15, 200)) # Dark green tint
            self.screen.blit(win_surf, (0,0))
            self.draw_text("YÖRÜNGEYE OTURDU", pygame.font.SysFont("consolas", 64, bold=True), self.C_GREEN, self.width//2, self.height//2 - 50, "center")
            self.draw_text(f"V_Yatay: {abs(rocket.vel_x):.1f} m/s | İrtifa: {rocket.pos_y/1000:.1f} km", self.font_title, self.C_WHITE, self.width//2, self.height//2 + 30, "center")
            self.draw_text(f"Tebrikler Komutan. Görev Başarılı. [R] menüye dön.", self.font_value, self.C_CYAN, self.width//2, self.height//2 + 80, "center")

    def draw_navball(self, pitch_deg, x, y, w):
        # Professional Artificial Horizon / NavBall Component
        h = 170
        mid_x = x + w // 2
        mid_y = y + h // 2
        radius = 70
        
        self.draw_panel(x, y, w, h, "ATTITUDE INDICATOR", self.C_CYAN)
        
        # NavBall Background
        pygame.draw.circle(self.screen, (15, 20, 30), (mid_x, mid_y), radius)
        pygame.draw.circle(self.screen, self.C_CYAN, (mid_x, mid_y), radius, 2)
        
        # Calculate pitch lines
        pitch_rad = math.radians(pitch_deg)
        pitch_offset = (pitch_deg - 90.0) % 360
        # If rocket is pointing straight up (90), it should be centered.
        
        # Clip area to circle using simple lines or rects (pygame clip relies on rect, so we just draw lines inside limits manually)
        self.screen.set_clip((mid_x - radius, mid_y - radius, radius*2, radius*2))
        
        sky_rect = pygame.Rect(mid_x - radius, mid_y - radius, radius*2, radius*2)
        pygame.draw.rect(self.screen, (30, 80, 150), sky_rect) # blue sky
        
        # Ground polygon (dark orange)
        ground_poly = []
        for a in range(-radius, radius + 10, 10):
             py = mid_y + math.tan(math.radians(-pitch_offset)) * a  # Horizon projection simplified
             # A real 3D navball is complex, we render a linear horizon shift based on pitch from 90
             pass
        
        # Linear Pitch Shifting (2D approach)
        # 90 degrees = Only Sky
        # 0 degrees = Half Sky Half Ground
        # -90 degrees = Only Ground
        
        # Calculate Horizon Line Y-Offset
        horizon_y = mid_y + (pitch_deg - 90) * 1.5 
        
        ground_rect = pygame.Rect(mid_x - radius, horizon_y, radius*2, radius*2 + 200)
        pygame.draw.rect(self.screen, (150, 70, 30), ground_rect)
        pygame.draw.line(self.screen, self.C_WHITE, (mid_x - radius, horizon_y), (mid_x + radius, horizon_y), 3)
        
        # Pitch marker ticks
        for p in range(-180, 180, 15):
             py = mid_y + (pitch_deg - p) * 1.5
             if mid_y - radius < py < mid_y + radius:
                 pygame.draw.line(self.screen, self.C_WHITE, (mid_x - 15, py), (mid_x + 15, py), 1)
                 if p % 30 == 0:
                     self.draw_text(str(p), self.font_small, self.C_WHITE, mid_x + 20, py - 5)
                     
        self.screen.set_clip(None)
        
        # Fixed Yellow Crosshair
        pygame.draw.line(self.screen, self.C_YELLOW, (mid_x - 15, mid_y), (mid_x - 5, mid_y), 3)
        pygame.draw.line(self.screen, self.C_YELLOW, (mid_x + 5, mid_y), (mid_x + 15, mid_y), 3)
        pygame.draw.circle(self.screen, self.C_YELLOW, (mid_x, mid_y), 3)
        
        self.draw_text(f"PITCH: {pitch_deg:05.1f}°", self.font_value, self.C_ORANGE, mid_x, y + h - 20, "center")

    def draw_maxq(self, q_pascals, x, y, w):
        h = 50
        self.draw_panel(x, y, w, h, "DİNAMİK BASINÇ (Max-Q)", self.C_CYAN)
        
        bar_w = w - 40
        bar_x = x + 20
        bar_y = y + 25
        
        pygame.draw.rect(self.screen, (20,30,40), (bar_x, bar_y, bar_w, 15), border_radius=4)
        
        # Convert Q to ratio (max scale around 50,000 Pa)
        q_max = 50000.0
        pct = min(1.0, q_pascals / q_max)
        
        # Color gradient based on stress
        fill_color = self.C_GREEN
        if pct > 0.6: fill_color = self.C_YELLOW
        if pct > 0.8: fill_color = self.C_RED
        
        fill_w = int(pct * bar_w)
        if fill_w > 0:
            pygame.draw.rect(self.screen, fill_color, (bar_x, bar_y, fill_w, 15), border_radius=4)
            
        pygame.draw.rect(self.screen, self.C_CYAN, (bar_x, bar_y, bar_w, 15), 1, border_radius=4)
        
        self.draw_text(f"{q_pascals / 1000:.1f} kPa", self.font_value, self.C_WHITE, x + w - 20, bar_y - 12, "topright")

    def draw_tape(self, title, value, x, y, w, h, color):
        pygame.draw.rect(self.screen, (8, 12, 18), (x, y, w, h))
        pygame.draw.rect(self.screen, color, (x, y, w, h), 1, border_radius=3)
        
        self.screen.set_clip((x, y, w, h))
        mid_y = y + h//2
        
        step = 50 if "İRTİFA" in title else 20
        start_val = int(value // step) * step - (step * 8)
        end_val = int(value // step) * step + (step * 8)
        
        for v in range(int(start_val), int(end_val) + step, step):
            diff = value - v
            py = mid_y + (diff / step) * 20
            if y < py < y + h:
                pygame.draw.line(self.screen, color, (x, py), (x + 15, py), 2 if v % (step*2) == 0 else 1)
                if v % (step*2) == 0:
                    self.draw_text(str(int(v)), self.font_label, self.C_WHITE, x + 20, py - 6)
        
        self.screen.set_clip(None)
        
        # Merkez Ok ve Kutu
        pygame.draw.polygon(self.screen, (255,255,255), [(x, mid_y), (x + 12, mid_y - 6), (x + 12, mid_y + 6)])
        val_surf = pygame.Surface((w - 20, 24), pygame.SRCALPHA)
        val_surf.fill((*self.C_DARK_GRAY[:3], 230))
        self.screen.blit(val_surf, (x + 14, mid_y - 12))
        pygame.draw.rect(self.screen, color, (x + 14, mid_y - 12, w - 20, 24), 1)
        self.draw_text(f"{value:.1f}", self.font_value, color, x + 20, mid_y - 11)
        
        title_surf = pygame.Surface((w, 24), pygame.SRCALPHA)
        title_surf.fill((*color[:3], 40))
        self.screen.blit(title_surf, (x, y))
        self.draw_text(title, self.font_label, color, x + w//2, y + 4, anchor="center")

    def draw_telemetry_graph(self, x, y, w, h):
        graph_bg = pygame.Surface((w, h), pygame.SRCALPHA)
        graph_bg.fill((0, 0, 0, 150))
        self.screen.blit(graph_bg, (x, y))
        pygame.draw.rect(self.screen, self.C_CYAN_DARK, (x, y, w, h), 1, border_radius=2)
        
        for i in range(1, 4):
            pygame.draw.line(self.screen, (30,40,50), (x, y + i*(h//4)), (x+w, y + i*(h//4)))
            pygame.draw.line(self.screen, (30,40,50), (x + i*(w//4), y), (x + i*(w//4), y+h))
        
        if not self.alt_history: return

        max_alt = max(max(self.alt_history), 1.0)
        points_alt = [(x, y+h)]
        for i, val in enumerate(self.alt_history):
            px = x + int(i * w / self.max_history)
            py = y + h - int((val / max_alt) * (h - 10)) - 5
            points_alt.append((px, py))
        
        if len(self.alt_history) >= 2:
            poly_points = points_alt + [(points_alt[-1][0], y+h), (x, y+h)]
            poly_surf = pygame.Surface((w, h), pygame.SRCALPHA)
            local_poly = [(px - x, py - y) for px, py in poly_points]
            pygame.draw.polygon(poly_surf, (0, 255, 255, 40), local_poly)
            self.screen.blit(poly_surf, (x, y))
            pygame.draw.lines(self.screen, self.C_CYAN, False, points_alt[1:], 2)

        if self.vel_history:
             max_vel = max(max(abs(v) for v in self.vel_history), 1.0)
             points_vel = []
             mid_y = y + h // 2
             for i, val in enumerate(self.vel_history):
                 px = x + int(i * w / self.max_history)
                 py = mid_y - int((val / max_vel) * (h // 2 - 10))
                 points_vel.append((px, py))
             if len(points_vel) >= 2:
                 pygame.draw.lines(self.screen, self.C_ORANGE, False, points_vel, 2)

        self.draw_text("━ İrtifa Eğrisi", self.font_small, self.C_CYAN, x + 5, y + 3)
        self.draw_text("━ Hız Vektörü", self.font_small, self.C_ORANGE, x + 110, y + 3)

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if hasattr(self, 'btn_report') and self.btn_report.collidepoint(event.pos):
                if not getattr(self, 'report_generated', False):
                    return "REPORT"
        return None
