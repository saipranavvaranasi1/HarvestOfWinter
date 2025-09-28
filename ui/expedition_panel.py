import pygame
from settings import WHITE, GRAY
import os

class ExpeditionPanel:
    EXPEDITION_REQUIREMENTS = {"food": 3, "wood": 2, "herbs": 1}
    EXPEDITION_COST = 2  

    def __init__(self, village, screen_size, width=300, row_height=42,
                 bg_color=GRAY, bg_image_path="assets/images/panel.png"):
        self.village = village
        self.width = width
        self.row_height = row_height
        self.bg_color = bg_color
        self.bg_image_path = bg_image_path
        self.bg_image = None

        
        self.padding_top = 50
        self.padding_bottom = 50           
        self.padding_side = 50       
        self.padding_between_rows = 4

        
        self.pos = self._calculate_position(screen_size)

        
        try:
            self.title_font = pygame.font.Font("assets/fonts/font.ttf", 24)
            self.font = pygame.font.Font("assets/fonts/font.ttf", 16)
            self.small_font = pygame.font.Font("assets/fonts/font.ttf", 13)
        except Exception:
            self.title_font = pygame.font.SysFont("arial", 20, bold=True)
            self.font = pygame.font.SysFont("arial", 14)
            self.small_font = pygame.font.SysFont("arial", 12)

        
        self.selected_type = None
        self.selected_explorers = set()
        self.explorer_rects = {}
        self.type_rects = {}

        self._update_bg()

        
        self.send_button_rect = pygame.Rect(
            self.pos[0] + self.padding_side,
            self.bg_rect.bottom - self.padding_bottom - 36,
            self.width - 2 * self.padding_side, 32
        )

    def _calculate_panel_height(self):
        explorers_count = len([v for v in self.village.villagers if v.role == "explorer"])
        list_height = explorers_count * (self.row_height + self.padding_between_rows)
        return self.padding_top + 100 + list_height + 70 + self.padding_bottom  

    def _calculate_position(self, screen_size):
        panel_height = self._calculate_panel_height()
        x = screen_size[0] - self.width - 20
        y = screen_size[1] // 2 - panel_height // 2 + 80
        return (x, y)

    def _update_bg(self):
        height = self._calculate_panel_height()
        self.bg_rect = pygame.Rect(self.pos[0], self.pos[1], self.width, height)
        if self.bg_image_path and os.path.exists(self.bg_image_path):
            try:
                self.bg_image = pygame.image.load(self.bg_image_path).convert_alpha()
                self.bg_image = pygame.transform.scale(self.bg_image, (self.width, height))
            except Exception:
                self.bg_image = None
        else:
            self.bg_image = None

    def update(self):
        self._update_bg()

        
        y = self.pos[1] + self.padding_top + 100
        self.explorer_rects.clear()
        for v in self.village.villagers:
            if v.role != "explorer":
                continue
            rect = pygame.Rect(
                self.pos[0] + self.padding_side, y,
                self.width - 2 * self.padding_side, self.row_height
            )
            self.explorer_rects[v.name] = rect
            y += self.row_height + self.padding_between_rows

        
        self.type_rects.clear()
        x_start = self.pos[0] + self.padding_side
        for i, t in enumerate(self.EXPEDITION_REQUIREMENTS.keys()):
            self.type_rects[t] = pygame.Rect(x_start + i * 90, self.pos[1] + self.padding_top + 20, 82, 30)

        
        self.send_button_rect = pygame.Rect(
            self.pos[0] + self.padding_side,
            self.bg_rect.bottom - self.padding_bottom - 36,
            self.width - 2 * self.padding_side, 32
        )

    def draw(self, screen):
        
        if self.bg_image:
            screen.blit(self.bg_image, self.bg_rect.topleft)
        else:
            pygame.draw.rect(screen, self.bg_color, self.bg_rect, border_radius=10)
            pygame.draw.rect(screen, (200, 200, 200), self.bg_rect, 2, border_radius=10)

        
        title = self.title_font.render("Expeditions", True, WHITE)
        screen.blit(title, (self.pos[0] + self.padding_side, self.pos[1] + self.padding_top))

        
        cost_text = self.small_font.render(f"Cost: {self.EXPEDITION_COST} food", True, WHITE)
        screen.blit(cost_text, (self.pos[0] + self.padding_side, self.pos[1] + self.padding_top + 28))

        
        for t, rect in self.type_rects.items():
            disabled = self.village.food < self.EXPEDITION_COST
            color = (70, 140, 70) if t == self.selected_type else (180, 140, 60)
            if disabled: color = (100, 100, 100)
            pygame.draw.rect(screen, color, rect, border_radius=6)
            lbl = self.small_font.render(f"{t.capitalize()} ({self.EXPEDITION_REQUIREMENTS[t]})", True, (0, 0, 0))
            screen.blit(lbl, lbl.get_rect(center=rect.center))

        
        available = len([v for v in self.village.villagers if v.role == "explorer" and v.alive and not v.on_expedition])
        avail_txt = self.font.render(f"Available: {available}", True, WHITE)
        screen.blit(avail_txt, (self.pos[0] + self.padding_side, self.pos[1] + self.padding_top + 72))

        
        for name, rect in self.explorer_rects.items():
            v = next((x for x in self.village.villagers if x.name == name), None)
            if not v: continue

            pygame.draw.rect(screen, (50, 50, 50), rect, border_radius=6)

            dead = not v.alive
            busy = v.on_expedition
            selected = name in self.selected_explorers

            
            box = pygame.Rect(rect.x + 6, rect.y + 6, 24, rect.h - 12)
            if dead: pygame.draw.rect(screen, (90, 90, 90), box, border_radius=4)
            elif busy: pygame.draw.rect(screen, (120, 120, 120), box, border_radius=4)
            elif selected: pygame.draw.rect(screen, (40, 180, 40), box, border_radius=4)
            else: pygame.draw.rect(screen, (200, 200, 200), box, 2, border_radius=4)

            
            text_color = (220, 220, 220) if not (dead or busy) else (160, 160, 160)
            name_text = self.font.render(v.name, True, text_color)
            status_text = self.small_font.render(
                f"Food:{v.food} • {('On expedition' if busy else v.status)}", True, text_color
            )
            screen.blit(name_text, (rect.x + 36, rect.y + 6))
            screen.blit(status_text, (rect.x + 36, rect.y + 22))

            
            if dead or busy:
                s = pygame.Surface((rect.w, rect.h), pygame.SRCALPHA)
                s.fill((0, 0, 0, 150 if dead else 90))
                screen.blit(s, rect.topleft)

        
        req = self.EXPEDITION_REQUIREMENTS.get(self.selected_type, 0) if self.selected_type else 0
        summary = f"Selected: {len(self.selected_explorers)} / {req}" if self.selected_type else "Select expedition type"
        summary_txt = self.font.render(summary, True, WHITE)
        screen.blit(summary_txt, (self.pos[0] + self.padding_side, self.bg_rect.bottom - 70))

        
        send_enabled = (self.selected_type and len(self.selected_explorers) == req and self.village.food >= self.EXPEDITION_COST)
        send_color = (40, 160, 40) if send_enabled else (120, 120, 120)
        pygame.draw.rect(screen, send_color, self.send_button_rect, border_radius=8)
        btn_txt = self.font.render("Send Expedition", True, (0, 0, 0))
        screen.blit(btn_txt, btn_txt.get_rect(center=self.send_button_rect.center))

    def handle_click(self, pos):
        
        for t, rect in self.type_rects.items():
            if rect.collidepoint(pos) and self.village.food >= self.EXPEDITION_COST:
                self.selected_type = t
                self.selected_explorers.clear()
                return

        
        for name, rect in self.explorer_rects.items():
            if rect.collidepoint(pos):
                v = next((x for x in self.village.villagers if x.name == name), None)
                if not v or not v.alive or v.on_expedition:
                    return
                if name in self.selected_explorers:
                    self.selected_explorers.remove(name)
                else:
                    self.selected_explorers.add(name)
                return

        
        if self.send_button_rect and self.send_button_rect.collidepoint(pos):
            if not self.selected_type:
                return
            req = self.EXPEDITION_REQUIREMENTS.get(self.selected_type, 0)
            if len(self.selected_explorers) == req and self.village.food >= self.EXPEDITION_COST:
                self.village.create_expedition(self.selected_type, list(self.selected_explorers))
                self.selected_explorers.clear()
                self.selected_type = None
