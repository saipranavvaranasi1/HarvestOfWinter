import pygame
from settings import WHITE, GRAY, SCREEN_HEIGHT
import os

class ResourcesPanel:
    def __init__(self, village, resources, width=1000, height_per_row=70, pos=(600, SCREEN_HEIGHT - 20),
                 bg_image_path=None, row_margin=3, text_offset_x=120):
        self.village = village  
        self.resources = resources
        self.width = width
        self.height_per_row = height_per_row
        self.pos = pos
        self.row_margin = row_margin
        self.font = pygame.font.Font("assets/fonts/font.ttf", 25)
        self.bg_color = GRAY
        self.border_color = WHITE
        self.border_thickness = 3
        self.icon_space = 50
        self.text_offset_x = text_offset_x

        
        self.button_width = 180
        self.button_height = 50
        self.button_color = (50, 160, 50)
        self.button_hover_color = (70, 200, 70)
        self.button_text_color = WHITE
        self.buttons = {}  

        
        self.show_sick_list = False
        self.sick_villagers = []

        
        self.bg_image_path = bg_image_path
        self.bg_image = None
        self._update_bg_image()

    def _calculate_panel_height(self):
        return len(self.resources) * (self.height_per_row + self.row_margin)

    def _update_bg_image(self):
        panel_height = self._calculate_panel_height()
        if self.bg_image_path and os.path.exists(self.bg_image_path):
            self.bg_image = pygame.image.load(self.bg_image_path).convert_alpha()
            self.bg_image = pygame.transform.scale(self.bg_image, (self.width, panel_height))
        else:
            self.bg_image = None

    def update(self, resources):
        self.resources = resources
        self._update_bg_image()

    def draw(self, screen, icons=None):
        panel_height = self._calculate_panel_height()
        panel_rect = pygame.Rect(self.pos[0], self.pos[1] - panel_height, self.width, panel_height)

        
        if self.bg_image:
            screen.blit(self.bg_image, (self.pos[0], self.pos[1] - panel_height))
        else:
            pygame.draw.rect(screen, self.bg_color, panel_rect, border_radius=12)
            pygame.draw.rect(screen, self.border_color, panel_rect, self.border_thickness, border_radius=12)

        
        y_offset = self.pos[1] - panel_height + 10
        self.buttons.clear()

        for name, value in self.resources.items():
            
            if icons and name in icons:
                icon_surface = icons[name]
                icon_pos = (self.pos[0] + 50, y_offset + (self.height_per_row - icon_surface.get_height()) // 2)
                screen.blit(icon_surface, icon_pos)

            
            text = f"{name}: {value}"
            text_surface = self.font.render(text, True, WHITE)
            screen.blit(
                text_surface,
                (self.pos[0] + self.text_offset_x, y_offset + (self.height_per_row - text_surface.get_height()) // 2)
            )

            
            if name == "Farms":
                btn_x = self.pos[0] + self.width - self.button_width - 30
                btn_y = y_offset + (self.height_per_row - self.button_height) // 2
                btn_rect = pygame.Rect(btn_x, btn_y, self.button_width, self.button_height)
                mouse_pos = pygame.mouse.get_pos()
                color_btn = self.button_hover_color if btn_rect.collidepoint(mouse_pos) else self.button_color
                pygame.draw.rect(screen, color_btn, btn_rect, border_radius=8)
                text_surf = self.font.render("Build Farm", True, self.button_text_color)
                screen.blit(text_surf, text_surf.get_rect(center=btn_rect.center))
                self.buttons["Farms"] = btn_rect

            y_offset += self.height_per_row + self.row_margin

        
        shaman_alive = any(v.role == "shaman" and v.alive for v in self.village.villagers)
        sick_villagers = self.village.sick_villagers()
        if shaman_alive and sick_villagers:
            btn_x = self.pos[0] + self.width - self.button_width - 30
            btn_y = y_offset + (self.height_per_row - self.button_height) // 2
            btn_rect = pygame.Rect(btn_x, btn_y, self.button_width, self.button_height)
            mouse_pos = pygame.mouse.get_pos()
            color_btn = self.button_hover_color if btn_rect.collidepoint(mouse_pos) else self.button_color
            pygame.draw.rect(screen, color_btn, btn_rect, border_radius=8)
            text_surf = self.font.render("Heal Villagers", True, self.button_text_color)
            screen.blit(text_surf, text_surf.get_rect(center=btn_rect.center))
            self.buttons["Heal Villagers"] = btn_rect
            y_offset += self.height_per_row + self.row_margin

        
        if self.show_sick_list and self.sick_villagers:
            y_list = panel_rect.bottom + 10
            for v in self.sick_villagers:
                text_surf = self.font.render(f"Sick: {v.name}", True, (255, 50, 50))
                screen.blit(text_surf, (self.pos[0] + 20, y_list))
                y_list += self.height_per_row // 1.5

    def handle_click(self, pos):
        for key, rect in self.buttons.items():
            if rect.collidepoint(pos):
                if key == "Heal Villagers":
                    
                    shaman_alive = any(v.role == "shaman" and v.alive for v in self.village.villagers)
                    if shaman_alive:
                        self.sick_villagers = self.village.sick_villagers()
                        if self.sick_villagers:
                            self.show_sick_list = True
                            self.village.heal_infected_villagers()  
                return key
        return None
