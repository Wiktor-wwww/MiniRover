import turtle
import random
import math
import time

# ==========================
#   KONFIGURACJA ŚWIATÓW
# ==========================

SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 800
STEP_DISTANCE = 25  # długość jednego kroku

WORLD_CONFIGS = {
    "kosmiczna": {
        "name": "Wyprawa kosmiczna",
        "stone_chance": 0.15,
        "crystal_chance": 0.25,
        "sand_chance": 0.35,
        "step_energy_cost": 1,
        "desc": "Surowa powierzchnia planety, krater za kraterem."
    },
    "miejska": {
        "name": "Wyprawa miejska",
        "stone_chance": 0.25,
        "crystal_chance": 0.30,
        "sand_chance": 0.40,
        "step_energy_cost": 2,
        "desc": "Miasto pełne przeszkód, budynków i ulic."
    },
    "górska": {
        "name": "Wyprawa górska",
        "stone_chance": 0.30,
        "crystal_chance": 0.35,
        "sand_chance": 0.50,
        "step_energy_cost": 2,
        "desc": "Strome zbocza, skały i niebezpieczne przełęcze."
    }
}

# granice świata – ustawiane na podstawie world_size
WORLD_MIN = -300
WORLD_MAX = 300


# ==========================
#   KLASY
# ==========================

class Rover:
    def __init__(self, name, x, y, angle, energy):
        self.name = name
        self.x = x
        self.y = y
        self.angle = angle
        self.energy = energy
        self.steps = 0
        self.events_log = []

    def move(self, step_energy_cost):
        rad = math.radians(self.angle)
        self.x += math.cos(rad) * STEP_DISTANCE
        self.y += math.sin(rad) * STEP_DISTANCE
        self.energy -= step_energy_cost
        self.steps += 1


class World:
    def __init__(self, expedition_type, size):
        global WORLD_MIN, WORLD_MAX
        self.size = size
        WORLD_MIN = -size
        WORLD_MAX = size
        self.config = WORLD_CONFIGS[expedition_type]

    def is_inside(self, x, y):
        return WORLD_MIN <= x <= WORLD_MAX and WORLD_MIN <= y <= WORLD_MAX

    def get_tile(self):
        r = random.random()
        if r < self.config["stone_chance"]:
            return "stone"
        elif r < self.config["crystal_chance"]:
            return "crystal"
        elif r < self.config["sand_chance"]:
            return "sand"
        return "empty"


# ==========================
#   ZDARZENIA LOSOWE
# ==========================

def random_event(expedition_type):
    r = random.random()
    if expedition_type == "kosmiczna":
        if r < 0.05:
            return {"name": "Burza kosmiczna", "energy": -12}
        if r < 0.10:
            return {"name": "Odkrycie energii gwiezdnej", "energy": +12}
    elif expedition_type == "miejska":
        if r < 0.05:
            return {"name": "Korek uliczny", "energy": -8}
        if r < 0.10:
            return {"name": "Stacja ładowania", "energy": +8}
    elif expedition_type == "górska":
        if r < 0.05:
            return {"name": "Lawina", "energy": -15}
        if r < 0.10:
            return {"name": "Schronisko górskie", "energy": +10}
    return None


# ==========================
#   TURTLE – RYSOWANIE
# ==========================

def setup_turtle():
    screen = turtle.Screen()
    screen.setup(SCREEN_WIDTH, SCREEN_HEIGHT)
    screen.title("Symulator łazika – wizualizacja wyprawy")
    screen.bgcolor("black")
    screen.tracer(0)

    path_t = turtle.Turtle()
    path_t.hideturtle()
    path_t.speed(0)
    path_t.pensize(3)

    hud_t = turtle.Turtle()
    hud_t.hideturtle()
    hud_t.speed(0)
    hud_t.penup()

    return screen, path_t, hud_t


def draw_world_border(t):
    t.penup()
    t.color("white")
    t.goto(WORLD_MIN, WORLD_MIN)
    t.pendown()
    for _ in range(4):
        t.forward(WORLD_MAX - WORLD_MIN)
        t.left(90)
    t.penup()
    turtle.update()


def draw_point(t, x, y, color="green", size=10):
    t.penup()
    t.goto(x, y)
    t.dot(size, color)
    turtle.update()


def animate_move(t, x1, y1, x2, y2, color="yellow", steps=12):
    t.color(color)
    t.penup()
    t.goto(x1, y1)
    t.pendown()
    for i in range(1, steps + 1):
        nx = x1 + (x2 - x1) * i / steps
        ny = y1 + (y2 - y1) * i / steps
        t.goto(nx, ny)
        turtle.update()
        time.sleep(0.02)
    t.penup()


def draw_hud(hud_t, rover, expedition_type, step, extra_msg=""):
    hud_t.clear()
    hud_t.goto(-480, 320)
    hud_t.color("#222222")
    hud_t.begin_fill()
    for _ in range(2):
        hud_t.pendown()
        hud_t.forward(960)
        hud_t.left(90)
        hud_t.forward(80)
        hud_t.left(90)
    hud_t.end_fill()
    hud_t.penup()

    hud_t.color("white")
    hud_t.goto(-460, 340)
    hud_t.write(
        f"Wyprawa: {WORLD_CONFIGS[expedition_type]['name']}  |  Łazik: {rover.name}",
        font=("Consolas", 14, "bold")
    )
    hud_t.goto(-460, 315)
    hud_t.write(
        f"Krok: {step}   Energia: {rover.energy}   Pozycja: ({rover.x:.1f}, {rover.y:.1f})",
        font=("Consolas", 12, "normal")
    )
    if extra_msg:
        hud_t.goto(-460, 292)
        hud_t.color("yellow")
        hud_t.write(extra_msg, font=("Consolas", 11, "normal"))
    turtle.update()


def show_end_message(hud_t, reason):
    hud_t.goto(-220, 0)
    hud_t.color("red")
    hud_t.write("KONIEC WYPRAWY", font=("Consolas", 24, "bold"))
    hud_t.goto(-260, -40)
    hud_t.write(f"Powód: {reason}", font=("Consolas", 16, "normal"))
    turtle.update()


# ==========================
#   MENU I INSTRUKCJA
# ==========================

def show_menu():
    print("===================================")
    print("        SYMULATOR ŁAZIKA 2D")
    print("===================================")
    print("1. Rozpocznij nową wyprawę")
    print("2. Instrukcja (co wpisać i o co chodzi)")
    print("3. Zakończ")
    print("===================================")

    while True:
        choice = input("Wybierz opcję (1/2/3): ")
        if choice in ["1", "2", "3"]:
            return choice
        print("Niepoprawny wybór, spróbuj ponownie.")


def show_instruction():
    print("\n--- INSTRUKCJA ---")
    print("Ten program symuluje wyprawę łazika po dwuwymiarowym świecie.")
    print("")
    print("KROK 1 – WYBÓR TYPU WYPRAWY:")
    print("  kosmiczna – powierzchnia planety, umiarkowane ryzyko.")
    print("  miejska   – dużo przeszkód, większe zużycie energii.")
    print("  górska    – trudny teren, duże ryzyko utraty energii.")
    print("")
    print("KROK 2 – PARAMETRY STARTOWE:")
    print("  Pozycja X, Y – najlepiej w okolicach 0, np. X=0, Y=0.")
    print("  Kąt – kierunek ruchu w stopniach (0–359).")
    print("        0° – w prawo, 90° – w górę, 180° – w lewo, 270° – w dół.")
    print("  Energia – ile „paliwa” ma łazik (np. 50–100).")
    print("  Rozmiar świata – im większy, tym większa mapa (np. 300).")
    print("  Limit kroków – maksymalna liczba ruchów (np. 50).")
    print("")
    print("W KAŻDYM KROKU:")
    print("  - łazik przesuwa się o stałą odległość,")
    print("  - zużywa energię za ruch,")
    print("  - trafia na pole: kamień / kryształ / piasek / puste,")
    print("  - może wystąpić zdarzenie losowe (burza, lawina, stacja ładowania itd.).")
    print("")
    print("WYPRAWA KOŃCZY SIĘ, GDY:")
    print("  - łazik wyjdzie poza granice świata,")
    print("  - skończy się energia,")
    print("  - osiągnięty zostanie limit kroków.")
    print("")
    print("WYNIK:")
    print("  - w konsoli widzisz każdy krok, energię, zdarzenia,")
    print("  - w oknie turtle widzisz animowaną trasę łazika,")
    print("  - na końcu dostajesz raport końcowy.")
    print("-------------------\n")


# ==========================
#   GŁÓWNA SYMULACJA
# ==========================

def run_simulation():
    print("\n=== NOWA WYPRAWA ŁAZIKA ===")
    print("Dostępne typy wypraw:")
    for key, cfg in WORLD_CONFIGS.items():
        print(f" - {key}: {cfg['desc']}")
    expedition_type = input("Wybierz typ wyprawy (kosmiczna/miejska/górska): ").lower()
    if expedition_type not in WORLD_CONFIGS:
        print("Niepoprawny typ – ustawiono domyślny: kosmiczna")
        expedition_type = "kosmiczna"

    name = input("Nazwa łazika / wyprawy (np. MiniRover): ")
    if not name.strip():
        name = "MiniRover"

    def safe_float(prompt, default):
        try:
            return float(input(prompt))
        except:
            print(f"Błędna wartość – ustawiono {default}")
            return default

    def safe_int(prompt, default):
        try:
            return int(input(prompt))
        except:
            print(f"Błędna wartość – ustawiono {default}")
            return default

    print("\nPodaj parametry startowe (jeśli nie wiesz, wpisz sugerowane wartości w nawiasach):")
    x = safe_float("Pozycja startowa X (np. 0): ", 0.0)
    y = safe_float("Pozycja startowa Y (np. 0): ", 0.0)
    angle = safe_float("Kąt startowy (0–359, np. 0): ", 0.0)
    energy = safe_int("Początkowa energia (np. 80): ", 80)
    world_size = safe_int("Rozmiar świata (np. 300): ", 300)
    max_steps = safe_int("Limit kroków (np. 60): ", 60)

    rover = Rover(name, x, y, angle, energy)
    world = World(expedition_type, world_size)

    screen, path_t, hud_t = setup_turtle()
    draw_world_border(path_t)
    draw_point(path_t, rover.x, rover.y, color="green", size=10)

    print("\n--- START WYPRAWY ---")
    print(f"Nazwa wyprawy: {rover.name}")
    print(f"Typ wyprawy: {WORLD_CONFIGS[expedition_type]['name']}")
    print(f"Pozycja startowa: ({rover.x}, {rover.y})")
    print(f"Kąt startowy: {rover.angle}")
    print(f"Początkowa energia: {rover.energy}")
    print(f"Granice świata: {WORLD_MIN} do {WORLD_MAX}")
    print(f"Warunek zakończenia: brak energii / limit kroków / wyjście poza świat")
    print("----------------------------------------\n")

    reason = ""
    step = 0

    while True:
        step += 1
        before_pos = (rover.x, rover.y)
        before_energy = rover.energy

        old_x, old_y = rover.x, rover.y
        rover.move(world.config["step_energy_cost"])
        new_x, new_y = rover.x, rover.y

        animate_move(path_t, old_x, old_y, new_x, new_y, color="yellow", steps=12)

        print(f"\nKROK {step}")
        print(f"Pozycja: {before_pos} → ({rover.x:.1f}, {rover.y:.1f})")
        print(f"Energia: {before_energy} → {rover.energy}")

        if not world.is_inside(rover.x, rover.y):
            print("Łazik opuścił granice świata!")
            reason = "Wyjście poza świat"
            draw_hud(hud_t, rover, expedition_type, step, "Wyjście poza granice świata.")
            break

        tile = world.get_tile()
        tile_effect_desc = ""
        if tile == "stone":
            rover.energy -= 5
            tile_effect_desc = "Kamień – trudny teren, energia -5."
        elif tile == "crystal":
            rover.energy += 5
            tile_effect_desc = "Kryształ – znaleziono zasób, energia +5."
        elif tile == "sand":
            rover.energy -= 2
            tile_effect_desc = "Piasek – ciężko się jedzie, energia -2."
        else:
            tile_effect_desc = "Puste pole – brak dodatkowego efektu."

        print(f"Pole świata: {tile} ({tile_effect_desc})")

        event = random_event(expedition_type)
        extra_msg = tile_effect_desc
        if event:
            rover.energy += event["energy"]
            rover.events_log.append(event["name"])
            event_desc = f"Zdarzenie losowe: {event['name']} (energia {event['energy']})"
            print(event_desc)
            extra_msg += " | " + event_desc

        if rover.energy <= 0:
            print("Energia wyczerpana!")
            reason = "Brak energii"
            draw_hud(hud_t, rover, expedition_type, step, "Energia wyczerpana – łazik nie może kontynuować.")
            break

        if step >= max_steps:
            print("Osiągnięto limit kroków.")
            reason = "Limit kroków"
            draw_hud(hud_t, rover, expedition_type, step, "Osiągnięto limit kroków wyprawy.")
            break

        draw_hud(hud_t, rover, expedition_type, step, extra_msg)

    draw_point(path_t, rover.x, rover.y, color="red", size=10)
    show_end_message(hud_t, reason)

    print("\n=== RAPORT KOŃCOWY ===")
    print(f"Nazwa wyprawy: {rover.name}")
    print(f"Typ wyprawy: {WORLD_CONFIGS[expedition_type]['name']}")
    print(f"Początkowa pozycja: ({x}, {y})")
    print(f"Końcowa pozycja: ({rover.x:.1f}, {rover.y:.1f})")
    print(f"Liczba kroków: {step}")
    print(f"Pozostała energia: {rover.energy}")
    print(f"Najważniejsze zdarzenia: {rover.events_log}")
    print(f"Przyczyna zakończenia wyprawy: {reason}")
    print("========================================\n")

    turtle.done()


# ==========================
#   PĘTLA GŁÓWNA
# ==========================

if __name__ == "__main__":
    while True:
        choice = show_menu()
        if choice == "1":
            run_simulation()
        elif choice == "2":
            show_instruction()
        elif choice == "3":
            print("Zakończono program.")
            break
