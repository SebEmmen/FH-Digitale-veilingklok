# Moonlight Maze installation

Moonlight Maze is a small, original maze-chase game that can control a
wardrobe door through an Arduino Uno. It can also run without an Arduino; in
that case it prints the door commands in the terminal.

## What you need

- Python 3
- Pygame and pyserial
- Arduino Uno, L298N motor driver, and a 12 V linear actuator
- A 12 V supply suitable for the actuator
- Optional USB joystick

The L298N must be rated for the actuator's current, including its startup and
stall current. Many actuators draw more current than an L298N can safely
handle. Use a correctly rated driver and supply, a fuse, secure mounting, and
physical travel limits. Keep people clear of the moving door, and test with
the actuator disconnected from the door first. Do not power the actuator from
the Arduino.

## Wiring

- L298N `IN1` to Uno digital pin 8; `IN2` to pin 9.
- Leave the L298N `ENA` jumper installed.
- Actuator wires to L298N `OUT1` and `OUT2`.
- The 12 V supply goes to the L298N motor-power input.
- Connect supply ground, L298N ground, and Arduino ground together.
- Connect the Uno to the computer by USB.

If `C` moves the door in the wrong direction, turn off motor power and swap
the actuator wires at `OUT1` and `OUT2`.

## Setup on Windows

1. Install Python 3 from [python.org](https://www.python.org/downloads/). Select
   the option to add Python to `PATH`.
2. Open Command Prompt or PowerShell and install the Python packages:

   ```text
   py -m pip install pygame pyserial
   ```

3. Upload `arduino/door_controller.ino` to the Uno using the Arduino IDE.
   Select the Uno board and the correct COM port in the IDE.
4. Close the Arduino IDE's Serial Monitor, then edit `SERIAL_PORT` near the
   top of `game.py` to that COM port, for example `"COM3"`.
5. In Command Prompt or PowerShell, run:

   ```text
   cd path\to\MazeChase
   py game.py
   ```

## Setup on macOS

1. Install Python 3 from [python.org](https://www.python.org/downloads/) or
   with your usual package manager.
2. In Terminal, install the Python packages:

   ```text
   python3 -m pip install pygame pyserial
   ```

3. Upload `arduino/door_controller.ino` to the Uno using the Arduino IDE.
   Select the Uno board and the correct USB port in the IDE.
4. Close the Arduino IDE's Serial Monitor, then edit `SERIAL_PORT` near the
   top of `game.py` to the Uno's port, for example
   `"/dev/cu.usbmodem1101"` (the exact name varies).
5. In Terminal, run:

   ```text
   cd /path/to/MazeChase
   python3 game.py
   ```

## Settings and controls

At the top of `game.py`, set `SERIAL_PORT`, `TRIGGER_SCORE`,
`GAME_END_OPEN_DELAY_SECONDS`, `DOOR_OPENING_SECONDS`, and
`IDLE_RESET_SECONDS`. In the Arduino sketch, set `OPEN_TIME_MS` and
`CLOSE_TIME_MS` to safe, measured actuator travel times. The maze awards 10
points per pellet, so a trigger score of 500 means 50 pellets.

The door is sent `O` at startup and the game waits for its opening time before
allowing a start. The first time the score reaches the trigger, the door gets
one `C` command for that game. At game end, the game waits 10 seconds, sends
`O`, then keeps the start screen locked until the opening time has elapsed.
The actuator stops automatically after its configured travel time. Esc quits
and sends `S`.

Use the arrow keys or a USB joystick to move. Any key or joystick button
starts a game. There are three lives and three randomly moving chasers. The
game resets to its start screen after 60 seconds without input; an active game
also ends safely through the normal door reopening sequence.

## Test each part

1. **Check the game without hardware:** set `SERIAL_PORT` to a port that is not
   in use, run the game, and confirm the terminal prints `O` at startup and
   `S` when you quit. No Arduino is needed.
2. **Check Arduino commands without the actuator:** upload the sketch and use
   the IDE Serial Monitor at 9600 baud to send `O`, `C`, and `S` individually.
   The outputs on pins 8 and 9 should change direction for `O` and `C`, and
   both go LOW for `S`. Close the Serial Monitor before running the game.
3. **Check the actuator off the door:** secure the actuator, keep hands clear,
   use its rated supply, and run short opening/closing tests. Verify direction
   and adjust the Arduino travel-time settings before attaching the door.
4. **Check the installation:** start a game, collect 50 pellets, and verify
   that the door receives just one close command. End a game and confirm it
   waits 10 seconds, opens, then accepts a new game only after the opening
   time. Also test Esc and the 60-second idle timeout.
