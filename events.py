import random

class EventSystem:
    def __init__(self, game):
        self.game = game
        self.events_today = []

    def trigger_daily_events(self):
        self.events_today.clear()
        event_types = ["disease", "rats", "broken_farm", "pillagers"]
        num_events = random.randint(0, 2)

        for _ in range(num_events):
            event = random.choice(event_types)
            self.events_today.append(event)
            self.apply_event(event)

    def apply_event(self, event):
        village = self.game.village  
        log = getattr(self.game, "console", None)
        log_fn = log.log if log else print  

        if event == "disease":
            
            sick_candidates = [v for v in village.alive_villagers() if v.status != "sick"]
            if sick_candidates:
                sick_villager = random.choice(sick_candidates)
                sick_villager.infect()
                log_fn(f"Event: {sick_villager.name} has become sick!")

        elif event == "rats":
            lost_food = min(3, village.food)
            village.food -= lost_food
            log_fn(f"Event: Rats ate {lost_food} food! Village food left: {village.food}")

        elif event == "broken_farm":
            if village.farms > 0:
                village.farms -= 1
                log_fn(f"Event: A farm got damaged! Farms left: {village.farms}")

        elif event == "pillagers":
            lost_food = min(2, village.food)
            village.food -= lost_food
            log_fn(f"Event: Pillagers stole {lost_food} food! Village food left: {village.food}")
