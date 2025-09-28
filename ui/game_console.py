import pygame
from settings import SCREEN_WIDTH

class GameConsole:
    def __init__(self, width=400, height=300, pos=(SCREEN_WIDTH-420, 20), font=None, max_lines=15):
        self.width = width
        self.height = height
        self.pos = pos
        self.font = font or pygame.font.Font(None, 20)
        self.max_lines = max_lines
        self.lines = []

        
        self.bg_surf = pygame.Surface((self.width, self.height))
        self.bg_surf.set_alpha(200)  
        self.bg_surf.fill((30, 30, 30))

    def log(self, text):
        self.lines.append(text)
        if len(self.lines) > self.max_lines:
            self.lines.pop(0)

    def draw(self, screen):
        
        screen.blit(self.bg_surf, self.pos)

        
        y_offset = 5
        for line in self.lines:
            text_surf = self.font.render(line, True, (255, 255, 255))
            screen.blit(text_surf, (self.pos[0]+5, self.pos[1]+y_offset))
            y_offset += self.font.get_height() + 2
