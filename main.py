import pygame
from settings import SCREEN_WIDTH, SCREEN_HEIGHT, FPS
from states.main_menu import MainMenu
from game import Game
from states.game_over import GameOver  

class App:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Famine Village")
        self.clock = pygame.time.Clock()
        self.running = True

        
        self.game_state = Game(self)
        self.states = {
            "main_menu": MainMenu(self),
            "game": self.game_state,
            "game_over": GameOver(self),  
        }
        self.current_state = self.states["main_menu"]

    
    def change_state(self, state_name):
        if state_name in self.states:
            self.current_state = self.states[state_name]

    
    def next_day(self):
        if hasattr(self.current_state, "next_day"):
            self.current_state.next_day()

    
    def run(self):
        while self.running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False

                
                if hasattr(self.current_state, "handle_event"):
                    self.current_state.handle_event(event)

            
            if hasattr(self.current_state, "update"):
                self.current_state.update()

            
            if hasattr(self.current_state, "draw"):
                self.current_state.draw(self.screen)

            pygame.display.flip()
            self.clock.tick(FPS)

        pygame.quit()


if __name__ == "__main__":
    App().run()
