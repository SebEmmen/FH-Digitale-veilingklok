"""A small, original maze-chase game for the wardrobe-door installation."""

import random
import time

import pygame


# Change these settings to match the installation.
SERIAL_PORT = "COM3"  # Windows example; on macOS use /dev/cu.usbmodemXXXX.
BAUD_RATE = 9600
TRIGGER_SCORE = 500
GAME_END_OPEN_DELAY_SECONDS = 10
DOOR_OPENING_SECONDS = 12  # Match the actuator's measured opening time.
IDLE_RESET_SECONDS = 60

TILE_SIZE = 30
PLAYER_MOVE_SECONDS = 0.14
CHASER_MOVE_SECONDS = 0.24
LIVES = 3

MAZE = [
    "#####################",
    "#.........#.........#",
    "#.###.###.#.###.###.#",
    "#...................#",
    "#.###.#.#####.#.###.#",
    "#.....#...#...#.....#",
    "#####.#.###.#.#######",
    "#.........#.........#",
    "#.###.###.#.###.###.#",
    "#...#...........#...#",
    "###.#.#.#####.#.#.###",
    "#.....#...#...#.....#",
    "#.########.########.#",
    "#...................#",
    "#####################",
]

PLAYER_START = (1, 1)
CHASER_STARTS = [(19, 1), (1, 13), (19, 13)]

DIRECTIONS = {
    pygame.K_UP: (0, -1),
    pygame.K_DOWN: (0, 1),
    pygame.K_LEFT: (-1, 0),
    pygame.K_RIGHT: (1, 0),
}


class DoorController:
    """Send one-character door commands, or print them when serial is unavailable."""

    def __init__(self, port):
        self.connection = None
        try:
            import serial

            self.connection = serial.Serial(port, BAUD_RATE, timeout=1)
            # Opening an Uno serial port can reset the board.
            time.sleep(2)
        except Exception as error:
            print(f"Arduino unavailable ({error}); door commands will be printed.")

    def send(self, command):
        if self.connection is not None and self.connection.is_open:
            try:
                self.connection.write(command.encode("ascii"))
                self.connection.flush()
                return
            except Exception as error:
                print(f"Serial send failed ({error}); printing the command instead.")
                self.connection = None
        print(f"Door command: {command}")

    def close(self):
        if self.connection is not None:
            self.connection.close()


def new_game():
    """Return a fresh game state and the positions of all remaining pellets."""
    pellets = {
        (x, y)
        for y, row in enumerate(MAZE)
        for x, tile in enumerate(row)
        if tile != "#"
    }
    pellets.discard(PLAYER_START)
    return {
        "player": PLAYER_START,
        "direction": (0, 0),
        "chasers": CHASER_STARTS.copy(),
        "pellets": pellets,
        "score": 0,
        "lives": LIVES,
        "closed_this_game": False,
    }


def can_move(position, direction):
    """Return whether a step in direction stays inside an open maze tile."""
    x = position[0] + direction[0]
    y = position[1] + direction[1]
    return 0 <= y < len(MAZE) and 0 <= x < len(MAZE[y]) and MAZE[y][x] != "#"


def random_chaser_step(position):
    """Move a chaser one tile along a randomly chosen open corridor."""
    choices = [
        direction
        for direction in DIRECTIONS.values()
        if can_move(position, direction)
    ]
    if choices:
        direction = random.choice(choices)
        return (position[0] + direction[0], position[1] + direction[1])
    return position


def draw_centered(screen, font, text, color, y):
    image = font.render(text, True, color)
    screen.blit(image, image.get_rect(center=(screen.get_width() // 2, y)))


def draw_game(screen, font, state):
    """Draw the maze, pellets, characters, score, and lives."""
    screen.fill((7, 7, 24))
    board_width = len(MAZE[0]) * TILE_SIZE
    board_height = len(MAZE) * TILE_SIZE
    left = (screen.get_width() - board_width) // 2
    top = max(55, (screen.get_height() - board_height) // 2)

    for y, row in enumerate(MAZE):
        for x, tile in enumerate(row):
            rect = pygame.Rect(left + x * TILE_SIZE, top + y * TILE_SIZE,
                               TILE_SIZE, TILE_SIZE)
            if tile == "#":
                pygame.draw.rect(screen, (27, 49, 145), rect)
            elif (x, y) in state["pellets"]:
                pygame.draw.circle(screen, (255, 220, 150), rect.center, 3)

    player_center = (
        left + state["player"][0] * TILE_SIZE + TILE_SIZE // 2,
        top + state["player"][1] * TILE_SIZE + TILE_SIZE // 2,
    )
    pygame.draw.circle(screen, (255, 218, 48), player_center, TILE_SIZE // 3)

    chaser_colors = [(245, 72, 92), (70, 220, 230), (230, 120, 245)]
    for position, color in zip(state["chasers"], chaser_colors):
        center = (
            left + position[0] * TILE_SIZE + TILE_SIZE // 2,
            top + position[1] * TILE_SIZE + TILE_SIZE // 2,
        )
        pygame.draw.circle(screen, color, center, TILE_SIZE // 3)

    status = f"Score: {state['score']}     Lives: {state['lives']}"
    screen.blit(font.render(status, True, (255, 255, 255)), (20, 15))


def run_game(door):
    pygame.init()
    pygame.joystick.init()
    screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
    pygame.display.set_caption("Moonlight Maze")
    clock = pygame.time.Clock()
    font = pygame.font.Font(None, 42)
    small_font = pygame.font.Font(None, 30)

    joysticks = []
    for index in range(pygame.joystick.get_count()):
        joystick = pygame.joystick.Joystick(index)
        joystick.init()
        joysticks.append(joystick)

    # Ask the door to open at startup and do not allow play until it has time.
    door.send("O")
    door_ready_at = time.monotonic() + DOOR_OPENING_SECONDS
    state_name = "start"
    game = new_game()
    last_input_at = time.monotonic()
    next_player_move = last_input_at
    next_chaser_move = last_input_at
    open_at = None
    reopening = False
    running = True

    def end_game():
        nonlocal state_name, open_at, reopening
        state_name = "game_over"
        open_at = time.monotonic() + GAME_END_OPEN_DELAY_SECONDS
        reopening = False

    try:
        while running:
            now = time.monotonic()
            start_requested = False

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    last_input_at = now
                    if event.key == pygame.K_ESCAPE:
                        running = False
                    elif event.key in DIRECTIONS and state_name == "playing":
                        game["direction"] = DIRECTIONS[event.key]
                    else:
                        start_requested = True
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    last_input_at = now
                    start_requested = True
                elif event.type in (pygame.JOYBUTTONDOWN, pygame.JOYHATMOTION):
                    last_input_at = now
                    start_requested = True
                    if event.type == pygame.JOYHATMOTION and state_name == "playing":
                        x_axis, y_axis = event.value
                        game["direction"] = (x_axis, -y_axis)
                elif event.type == pygame.JOYAXISMOTION and abs(event.value) > 0.5:
                    last_input_at = now
                    start_requested = True
                    if state_name == "playing":
                        if event.axis == 0:
                            game["direction"] = (1 if event.value > 0 else -1, 0)
                        elif event.axis == 1:
                            game["direction"] = (0, 1 if event.value > 0 else -1)

            if state_name == "playing" and now - last_input_at >= IDLE_RESET_SECONDS:
                end_game()

            if state_name == "start" and now >= door_ready_at and start_requested:
                game = new_game()
                state_name = "playing"
                last_input_at = now
                next_player_move = now
                next_chaser_move = now

            if state_name == "playing":
                if now >= next_player_move:
                    if can_move(game["player"], game["direction"]):
                        game["player"] = (
                            game["player"][0] + game["direction"][0],
                            game["player"][1] + game["direction"][1],
                        )
                    if game["player"] in game["pellets"]:
                        game["pellets"].remove(game["player"])
                        game["score"] += 10
                    next_player_move = now + PLAYER_MOVE_SECONDS

                if now >= next_chaser_move:
                    game["chasers"] = [
                        random_chaser_step(position) for position in game["chasers"]
                    ]
                    next_chaser_move = now + CHASER_MOVE_SECONDS

                if game["player"] in game["chasers"]:
                    game["lives"] -= 1
                    if game["lives"] <= 0:
                        end_game()
                    else:
                        game["player"] = PLAYER_START
                        game["chasers"] = CHASER_STARTS.copy()

                if game["score"] >= TRIGGER_SCORE and not game["closed_this_game"]:
                    door.send("C")
                    game["closed_this_game"] = True

                if not game["pellets"]:
                    end_game()

            if state_name == "game_over" and now >= open_at and not reopening:
                door.send("O")
                door_ready_at = now + DOOR_OPENING_SECONDS
                reopening = True
            elif state_name == "game_over" and reopening and now >= door_ready_at:
                state_name = "start"

            if state_name == "playing":
                draw_game(screen, small_font, game)
            elif state_name == "game_over":
                screen.fill((7, 7, 24))
                draw_centered(screen, font, "Game over", (255, 220, 80),
                              screen.get_height() // 2 - 60)
                draw_centered(screen, small_font, f"Final score: {game['score']}",
                              (255, 255, 255), screen.get_height() // 2)
                if reopening:
                    message = "Opening the door; please wait..."
                else:
                    message = "Door opens shortly."
                draw_centered(screen, small_font, message, (190, 210, 255),
                              screen.get_height() // 2 + 45)
            else:
                screen.fill((7, 7, 24))
                draw_centered(screen, font, "Moonlight Maze", (255, 220, 80),
                              screen.get_height() // 2 - 70)
                if now < door_ready_at:
                    message = "Please wait for the door to open..."
                else:
                    message = "Press any key or joystick button to start"
                draw_centered(screen, small_font, message, (255, 255, 255),
                              screen.get_height() // 2)
                draw_centered(screen, small_font, "Arrow keys or joystick to move  |  Esc to quit",
                              (190, 210, 255), screen.get_height() // 2 + 48)

            pygame.display.flip()
            clock.tick(60)
    finally:
        pygame.quit()


if __name__ == "__main__":
    controller = DoorController(SERIAL_PORT)
    try:
        run_game(controller)
    except Exception as error:
        print(f"Game stopped: {error}")
    finally:
        controller.send("S")
        controller.close()
