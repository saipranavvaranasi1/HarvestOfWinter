import pygame
from settings import SCREEN_WIDTH, SCREEN_HEIGHT, WHITE, BLACK

class GameOver:
    def __init__(self, app):
        self.app = app
        self.font_big = pygame.font.Font("assets/fonts/font.ttf", 80)
        self.font_small = pygame.font.Font("assets/fonts/font.ttf", 36)

        
        self.bg_color = (120, 0, 0)  
        self.bg_image = None
        try:
            self.bg_image = pygame.image.load("assets/images/background3.png").convert_alpha()
            self.bg_image = pygame.transform.scale(self.bg_image, (SCREEN_WIDTH, SCREEN_HEIGHT))
        except:
            self.bg_image = None

        
        self.button_rect = pygame.Rect(
            SCREEN_WIDTH // 2 - 150,
            SCREEN_HEIGHT // 2 + 100,
            300,
            80
        )
        self.button_color = (200, 50, 50)

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.button_rect.collidepoint(event.pos):
                
                self.app.change_state("main_menu")

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
                self.app.change_state("main_menu")

    def update(self):
        pass  

    def draw(self, screen):
        
        if self.bg_image:
            screen.blit(self.bg_image, (0, 0))
        else:
            screen.fill(self.bg_color)
