import pygame
from settings import SCREEN_WIDTH, SCREEN_HEIGHT, WHITE
from snowflake import Snowflake

class MainMenu:
    def __init__(self, game):
        self.game = game

        
        self.play_img = pygame.image.load("assets/images/play_button.png").convert_alpha()
        self.quit_img = pygame.image.load("assets/images/quit_button.png").convert_alpha()
        self.background_img = pygame.image.load("assets/images/background.png").convert_alpha()
        self.background_img = pygame.transform.scale(self.background_img, (SCREEN_WIDTH, SCREEN_HEIGHT))
        

        
        self.buttons = [
            {"img": self.play_img, "center": (SCREEN_WIDTH//2, SCREEN_HEIGHT//2 + 120), "action": "play"},
            {"img": self.quit_img, "center": (SCREEN_WIDTH//2, SCREEN_HEIGHT//2 + 240), "action": lambda: setattr(self.game, "running", False)},
        ]
    
        for button in self.buttons:
            button["img"] = pygame.transform.scale(button["img"], (300, 80))
            button["rect"] = button["img"].get_rect(center=button["center"])
            button["hover"] = False

        self.timer = 0
        self.snowflakes = [Snowflake() for _ in range(50)]

        
        self.gray_overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.gray_overlay.set_alpha(100)
        self.gray_overlay.fill((50, 50, 50))

        
        self.transitioning = False
        self.transition_radius = max(SCREEN_WIDTH, SCREEN_HEIGHT)
        self.transition_speed = 40
        self.transition_center = self.buttons[0]["center"]

    def update(self):
        self.timer += 1
        mouse_pos = pygame.mouse.get_pos()
        mouse_click = pygame.mouse.get_pressed()[0]

        for button in self.buttons:
            if button["rect"].collidepoint(mouse_pos):
                button["hover"] = True
                if mouse_click and self.timer > 10:
                    if button.get("action") == "play":
                        self.transitioning = True
                        self.transition_radius = max(SCREEN_WIDTH, SCREEN_HEIGHT)
                    else:
                        button["action"]()
                    pygame.time.wait(150)
                    self.timer = 0
            else:
                button["hover"] = False

        for snowflake in self.snowflakes:
            snowflake.update()

        if self.transitioning:
            self.transition_radius -= self.transition_speed
            if self.transition_radius <= 0:
                
                self.transitioning = False
                self.game.states["game"].start_transition(self.transition_center)
                self.game.change_state("game")

    def draw(self, screen):
        
        screen.blit(self.background_img, (0, 0))

        
        for snowflake in self.snowflakes:
            snowflake.draw(screen)


        
        for button in self.buttons:
            img = button["img"]
            rect = button["rect"]
            if button["hover"]:
                scaled_img = pygame.transform.scale(img, (int(rect.width*1.1), int(rect.height*1.1)))
                scaled_rect = scaled_img.get_rect(center=rect.center)
                screen.blit(scaled_img, scaled_rect)
            else:
                screen.blit(img, rect)

        
        if self.transitioning:
            mask = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            mask.fill((0, 0, 0, 255))
            pygame.draw.circle(mask, (0, 0, 0, 0), self.transition_center, int(self.transition_radius))
            screen.blit(mask, (0, 0))
