import pygame
from settings import WHITE, GRAY
import os

class VillagersPanel:
    def __init__(self, villagers, width=600, row_height=60, pos=(20, 20),
                 bg_color=GRAY, bg_image_path="assets/images/panel.png",
                 row_margin=5, height=None, show_feed_buttons=True, font=None):
        self.villagers = villagers
        self.width = width
        self.row_height = row_height
        self.pos = pos
        self.row_margin = row_margin
        self.fixed_height = height
        self.bg_color = bg_color
        self.border_color = WHITE
        self.border_thickness = 3
        self.show_feed_buttons = show_feed_buttons

        
        if font:
            self.font = font
        else:
            try:
                self.font = pygame.font.Font("assets/fonts/font.ttf", 18)
            except Exception:
                self.font = pygame.font.SysFont("arial", 28, bold=False)

        self.icon_space = 40
        self.text_padding = 10

        
        self.button_width = 100
        self.button_height = 32
        self.button_color = (50, 160, 50)
        self.button_hover_color = (70, 200, 70)
        self.button_text_color = WHITE

        
        self.feed_buttons = {}

        self.bg_image_path = bg_image_path
        self.bg_image = None
        self.bg_rect = None
        self._update_bg_rect()

    def _calculate_panel_height(self):
        if self.fixed_height:
            return self.fixed_height
        return (self.row_height + self.row_margin) * max(1, len(self.villagers)) + 56  

    def _update_bg_rect(self):
        panel_height = self._calculate_panel_height()
        self.bg_rect = pygame.Rect(self.pos[0], self.pos[1], self.width, panel_height)

        if self.bg_image_path and os.path.exists(self.bg_image_path):
            try:
                self.bg_image = pygame.image.load(self.bg_image_path).convert_alpha()
                self.bg_image = pygame.transform.scale(self.bg_image, (self.width, panel_height))
            except Exception:
                self.bg_image = None
        else:
            self.bg_image = None

    def update(self, villagers):
        self.villagers = villagers
        self._update_bg_rect()

    def draw(self, screen, role_icons=None):
        
        if self.bg_image:
            screen.blit(self.bg_image, self.bg_rect.topleft)
        else:
            pygame.draw.rect(screen, self.bg_color, self.bg_rect, border_radius=12)
            pygame.draw.rect(screen, self.border_color, self.bg_rect, self.border_thickness, border_radius=12)

        
        try:
            title_font = pygame.font.Font("assets/fonts/font.ttf", 20)
        except Exception:
            title_font = pygame.font.SysFont("arial", 30, bold=True)

        y_offset = self.pos[1] + 56
        self.feed_buttons.clear()

        for villager in self.villagers:
            row_x = self.pos[0] + 50    

            
            if role_icons and villager.role in role_icons:
                icon = role_icons[villager.role]
                screen.blit(icon, (row_x, y_offset + 4))
                row_x += icon.get_width() + self.text_padding
            else:
                row_x += 50

            
            color = WHITE if villager.alive else (160, 160, 160)
            text = f"{villager.name} | {villager.role.capitalize()} | {villager.status.capitalize()} | Food: {villager.food}"
            text_surface = self.font.render(text, True, color)
            screen.blit(text_surface, (row_x, y_offset + 6))

            
            if self.show_feed_buttons and villager.alive:
                btn_x = self.pos[0] + self.width - self.button_width - 150
                btn_rect = pygame.Rect(btn_x, y_offset + (self.row_height - self.button_height)//2,
                                       self.button_width, self.button_height)

                
                mouse_pos = pygame.mouse.get_pos()
                color_btn = self.button_hover_color if btn_rect.collidepoint(mouse_pos) else self.button_color
                pygame.draw.rect(screen, color_btn, btn_rect, border_radius=6)
                btn_text = self.font.render("Feed", True, self.button_text_color)
                screen.blit(btn_text, btn_text.get_rect(center=btn_rect.center))

                
                self.feed_buttons[villager.name] = btn_rect

            y_offset += self.row_height + self.row_margin

    def handle_click(self, pos):
        if not self.show_feed_buttons:
            return None
        for name, rect in self.feed_buttons.items():
            if rect.collidepoint(pos):
                return name
        return None
