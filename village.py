import random

class Villager:
    def __init__(self, name, role):
        self.name = name
        self.role = role  
        self.food = 3
        self.status = "idle"  
        self.alive = True
        self.on_expedition = False
        self.expedition_type = None

    def consume_food(self):
        if not self.alive:
            return
        self.food -= 1
        if self.food <= 0:
            self.alive = False
            self.status = "dead"

    def assign(self, status, expedition_type=None):
        if self.alive:
            self.status = status
            self.on_expedition = status == "exploring"
            self.expedition_type = expedition_type if self.on_expedition else None

    def reset_status(self):
        if self.alive and not self.on_expedition and self.status != "sick":
            self.status = "idle"
            self.expedition_type = None

    def feed(self):
        if self.alive and self.food < 3:
            self.food += 1
            return True
        return False

    def infect(self):
        if self.alive and self.status != "dead":
            self.status = "sick"

    def heal(self):
        if self.alive and self.status == "sick":
            self.status = "idle"
            return True
        return False


class Village:
    EXPEDITION_REQUIREMENTS = {
        "food": 3,
        "wood": 2,
        "herbs": 1
    }
    EXPEDITION_COST = 2  

    def __init__(self, log_fn=print):
        self.log = log_fn  
        self.villagers = []
        self.init_villagers()
        self.food = 20
        self.wood = 2
        self.herbs = 1
        self.farms = 0

    def init_villagers(self):
        self.villagers.extend([Villager(f"Explorer {i+1}", "explorer") for i in range(5)])
        self.villagers.extend([Villager(f"Farmer {i+1}", "farmer") for i in range(3)])
        self.villagers.append(Villager("Shaman", "shaman"))
        self.villagers.append(Villager("Chief", "chief"))

    def alive_villagers(self):
        return [v for v in self.villagers if v.alive]

    def alive_explorers(self):
        return [v for v in self.alive_villagers() if v.role == "explorer"]

    def sick_villagers(self):
        return [v for v in self.alive_villagers() if v.status == "sick"]

    def feed_villager(self, villager_name):
        villager = next((v for v in self.villagers if v.name == villager_name and v.alive), None)
        if villager is None:
            self.log(f"No alive villager named {villager_name}.")
            return False

        if villager.food >= 3:
            self.log(f"{villager.name} already has maximum food.")
            return False

        if villager.status in ["exploring", "sick"]:
            self.log(f"{villager.name} cannot be fed while {villager.status}.")
            return False

        if self.food <= 0:
            self.log("Not enough village food to feed!")
            return False

        villager.feed()
        self.food -= 1
        self.log(f"{villager.name} fed! Villager food: {villager.food}, Village food left: {self.food}")
        return True

    def heal_sick_villagers(self):
        healed_count = 0
        for v in self.sick_villagers():
            if v.heal():
                healed_count += 1
        self.log(f"Healed {healed_count} sick villager(s).")
        return healed_count

    def heal_infected_villagers(self):
        healed_count = 0
        for v in self.sick_villagers():
            if v.heal():
                healed_count += 1
                self.log(f"{v.name} has been healed from sickness!")
        if healed_count == 0:
            self.log("No sick villagers to heal.")
        return healed_count

    def build_farm(self):
        if self.wood >= 6:
            self.wood -= 6
            self.farms += 1
            self.log("Farm built!")
            return True
        self.log("Not enough wood to build farm.")
        return False

    def calculate_food_production(self):
        idle_farmers = [v for v in self.alive_villagers() if v.role == "farmer" and v.status == "idle"]
        return self.farms * len(idle_farmers)

    def create_expedition(self, expedition_type, selected_explorer_names):
        if expedition_type not in self.EXPEDITION_REQUIREMENTS:
            self.log("Invalid expedition type!")
            return False

        required_count = self.EXPEDITION_REQUIREMENTS[expedition_type]
        alive_explorers = self.alive_explorers()
        selected_explorers = [v for v in alive_explorers if v.name in selected_explorer_names]

        if len(selected_explorers) != required_count:
            self.log(f"{expedition_type.capitalize()} expedition requires {required_count} explorers.")
            return False

        if self.food < self.EXPEDITION_COST:
            self.log("Not enough food to start expedition!")
            return False

        self.food -= self.EXPEDITION_COST
        for v in selected_explorers:
            v.assign("exploring", expedition_type)
        self.log(f"{expedition_type.capitalize()} expedition started with explorers: {selected_explorer_names}")
        return True

    def end_day(self):
        
        for v in self.alive_villagers():
            v.consume_food()

        
        self.food += self.calculate_food_production()

        
        for v in [vv for vv in self.villagers if vv.role == "explorer" and vv.on_expedition and vv.alive]:
            if random.random() < 0.15:
                v.alive = False
                v.status = "dead"
                v.on_expedition = False
                self.log(f"{v.name} has died on the expedition!")
                continue

            if v.expedition_type == "food":
                gained = random.randint(1, 3)
                self.food += gained
                self.log(f"{v.name} brought back {gained} food!")
            elif v.expedition_type == "wood":
                gained = random.randint(1, 3)
                self.wood += gained
                self.log(f"{v.name} brought back {gained} wood!")
            elif v.expedition_type == "herbs":
                gained = random.randint(1, 2)
                self.herbs += gained
                self.log(f"{v.name} brought back {gained} herbs!")

            v.on_expedition = False
            v.reset_status()

        
        for v in self.villagers:
            if v.status == "sick":
                v.alive = False
                v.status = "dead"
                self.log(f"{v.name} has died due to sickness!")

        
        for v in self.villagers:
            if v.alive and v.status not in ["sick", "exploring"]:
                v.reset_status()

    def check_game_over(self):
        chief = next((v for v in self.villagers if v.role == "chief"), None)
        return chief is None or not chief.alive
