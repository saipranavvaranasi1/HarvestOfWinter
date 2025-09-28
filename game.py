import pygame
from settings import SCREEN_WIDTH, SCREEN_HEIGHT, WHITE
from ui.resources_panel import ResourcesPanel
from ui.villagers_panel import VillagersPanel
from ui.expedition_panel import ExpeditionPanel
from events import EventSystem
from village import Village
import os


class GameConsole:
    def __init__(self, width=700, height=300, pos=(SCREEN_WIDTH-420, 20), font=None, max_lines=100):
        self.width = width
        self.height = height
        self.pos = pos
        self.font = font or pygame.font.Font(None, 20)
        self.max_lines = max_lines
        self.lines = []

        self.scroll_offset = 0
        self.line_height = self.font.get_height() + 2

        self.bg_surf = pygame.Surface((self.width, self.height))
        self.bg_surf.set_alpha(200)
        self.bg_surf.fill((30, 30, 30))

        
        self.scrollbar_width = 12

    def log(self, text):
        self.lines.append(text)
        if len(self.lines) > self.max_lines:
            self.lines.pop(0)
        
        self.scroll_offset = max(0, len(self.lines)*self.line_height - self.height)

    def scroll(self, amount):
        self.scroll_offset += amount
        max_scroll = max(0, len(self.lines)*self.line_height - self.height)
        self.scroll_offset = max(0, min(self.scroll_offset, max_scroll))

    def draw(self, screen):
        
        screen.blit(self.bg_surf, self.pos)

        
        y_offset = -self.scroll_offset + 5
        for line in self.lines:
            text_surf = self.font.render(line, True, (255, 255, 255))
            screen.blit(text_surf, (self.pos[0]+5, self.pos[1]+y_offset))
            y_offset += self.line_height

        
        if len(self.lines)*self.line_height > self.height:
            scrollbar_height = self.height * self.height // (len(self.lines)*self.line_height)
            scrollbar_y = self.pos[1] + (self.scroll_offset * self.height) // (len(self.lines)*self.line_height)
            pygame.draw.rect(screen, (100,100,100),
                             (self.pos[0]+self.width-self.scrollbar_width, self.pos[1], self.scrollbar_width, self.height))
            pygame.draw.rect(screen, (200,200,200),
                             (self.pos[0]+self.width-self.scrollbar_width, scrollbar_y, self.scrollbar_width, scrollbar_height))


class Game:
    def __init__(self, app):
        self.app = app
        self.font = pygame.font.Font("assets/fonts/font.ttf", 15)
        self.margin = 20

        
        self.console = GameConsole(width=700, height=300, pos=(SCREEN_WIDTH-600, 0), font=self.font)

        
        self.end_day_button_rect = pygame.Rect(
            SCREEN_WIDTH - 250 - self.margin,
            SCREEN_HEIGHT - 80 - self.margin,
            230,
            70
        )
        self.end_day_button_color = (200, 50, 50)
        self.end_day_button_text = pygame.font.Font("assets/fonts/font.ttf", 32).render("End Day", True, WHITE)

        
        self.transitioning = False
        self.transition_radius = 0
        self.transition_speed = 40
        self.transition_center = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)

        
        self.village = Village(log_fn=self.console.log)
        self.day = 1
        self.daily_actions = 3

        
        self.events = EventSystem(self)

        
        bg_path = "assets/images/background2.png"
        if os.path.exists(bg_path):
            self.bg_image = pygame.image.load(bg_path).convert_alpha()
            self.bg_image = pygame.transform.scale(self.bg_image, (SCREEN_WIDTH, SCREEN_HEIGHT))
        else:
            self.bg_image = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            self.bg_image.fill((0, 100, 0))

        
        self.icons = {}
        icon_files = {
            "Food": "food.png",
            "Wood": "wood.png",
            "Herbs": "herbs.png",
            "Farms": "farm.png",
            "Villagers": "villager.png",
        }
        icon_size = 80
        for key, file_name in icon_files.items():
            path = os.path.join("assets/images", file_name)
            if os.path.exists(path):
                img = pygame.image.load(path).convert_alpha()
                self.icons[key] = pygame.transform.scale(img, (icon_size, icon_size))
            else:
                surf = pygame.Surface((icon_size, icon_size))
                surf.fill((100, 100, 100))
                self.icons[key] = surf

        
        role_icons_files = {
            "explorer": "explorer.png",
            "farmer": "farmer.png",
            "shaman": "shaman.png",
            "chief": "chief.png"
        }
        self.villager_role_icons = {}
        for role, file_name in role_icons_files.items():
            path = os.path.join("assets/images", file_name)
            if os.path.exists(path):
                img = pygame.image.load(path).convert_alpha()
                self.villager_role_icons[role] = pygame.transform.scale(img, (40, 40))
            else:
                surf = pygame.Surface((40, 40))
                surf.fill((150, 150, 150))
                self.villager_role_icons[role] = surf

        
        self.resources_panel = ResourcesPanel(
            village=self.village,
            resources=self.get_resource_dict(),
            width=600,
            height_per_row=100,
            pos=(self.margin, SCREEN_HEIGHT - self.margin),
            bg_image_path="assets/images/storage_panel.png",
            row_margin=4,
            text_offset_x=180
        )

        
        self.villagers_panel = VillagersPanel(
            villagers=self.village.alive_villagers(),
            width=800,
            row_height=35,
            row_margin=4,
            height=500,
            pos=(self.margin, self.margin),
            bg_color=(50, 50, 50),
            bg_image_path="assets/images/panel.png",
            show_feed_buttons=True,
            font=self.font
        )

        
        exp_width = SCREEN_WIDTH - 1400
        self.expedition_panel = ExpeditionPanel(
            village=self.village,
            screen_size=(SCREEN_WIDTH, SCREEN_HEIGHT),
            width=exp_width,
            row_height=50,
            bg_color=(70, 70, 70),
            bg_image_path="assets/images/panel.png"
        )

    
    def get_resource_dict(self):
        return {
            "Food": self.village.food,
            "Wood": self.village.wood,
            "Herbs": self.village.herbs,
            "Farms": self.village.farms,
            "Villagers": len(self.village.alive_villagers())
        }

    
    def start_transition(self, center):
        self.transitioning = True
        self.transition_center = center
        self.transition_radius = 0

    
    def handle_click(self, pos):
        
        if self.end_day_button_rect.collidepoint(pos):
            self.next_day()

        
        clicked_btn = self.resources_panel.handle_click(pos)
        if clicked_btn == "Farms":
            self.build_farm()
        elif clicked_btn == "Herbs":
            self.village.heal_infected_villagers()

        
        feed_clicked = self.villagers_panel.handle_click(pos)
        if feed_clicked:
            self.village.feed_villager(feed_clicked)

        
        self.expedition_panel.handle_click(pos)

    
    def build_farm(self):
        if self.village.build_farm():
            self.console.log("Farm built!")
        else:
            self.console.log("Not enough wood to build farm.")

    
    def next_day(self):
        self.day += 1
        self.village.end_day()
        self.events.trigger_daily_events()
        self.daily_actions = 3

        if self.village.check_game_over():
            self.console.log("Game Over! The Chief has died.")
            self.app.change_state("game_over")

        self.console.log(f"Day {self.day} begins! Food: {self.village.food}, Wood: {self.village.wood}, Herbs: {self.village.herbs}")

    
    def update(self):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_ESCAPE]:
            self.app.change_state("main_menu")
        if keys[pygame.K_n]:
            self.next_day()

        
        if keys[pygame.K_UP]:
            self.console.scroll(-5)
        if keys[pygame.K_DOWN]:
            self.console.scroll(5)

        
        self.villagers_panel.update(self.village.alive_villagers())
        self.expedition_panel.update()

        if self.transitioning:
            self.transition_radius += self.transition_speed
            if self.transition_radius >= max(SCREEN_WIDTH, SCREEN_HEIGHT):
                self.transitioning = False

    
    def draw(self, screen):
        screen.blit(self.bg_image, (0, 0))

        
        day_font = pygame.font.Font("assets/fonts/font.ttf", 50)
        day_text = day_font.render(f"Day: {self.day}", True, WHITE)
        day_x = self.end_day_button_rect.centerx - day_text.get_width() // 2
        day_y = self.end_day_button_rect.top - day_text.get_height() - 10
        screen.blit(day_text, (day_x, day_y))

        
        self.resources_panel.update(self.get_resource_dict())
        self.resources_panel.draw(screen, icons=self.icons)
        self.villagers_panel.draw(screen, role_icons=self.villager_role_icons)
        self.expedition_panel.draw(screen)

        
        pygame.draw.rect(screen, self.end_day_button_color, self.end_day_button_rect, border_radius=8)
        text_rect = self.end_day_button_text.get_rect(center=self.end_day_button_rect.center)
        screen.blit(self.end_day_button_text, text_rect)

        
        if self.transitioning:
            mask = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            mask.fill((0, 0, 0, 255))
            pygame.draw.circle(mask, (0, 0, 0, 0), self.transition_center, int(self.transition_radius))
            screen.blit(mask, (0, 0))

        
        self.console.draw(screen)

    
    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            self.handle_click(event.pos)
