// Timed actuator control for the Moonlight Maze installation.
// Set these times to the measured travel times of your actuator.
const byte IN1_PIN = 8;
const byte IN2_PIN = 9;
const unsigned long OPEN_TIME_MS = 12000;
const unsigned long CLOSE_TIME_MS = 12000;

unsigned long stopAt = 0;
bool motorRunning = false;

void stopMotor() {
  digitalWrite(IN1_PIN, LOW);
  digitalWrite(IN2_PIN, LOW);
  motorRunning = false;
}

void runMotor(bool opening, unsigned long duration) {
  if (opening) {
    digitalWrite(IN1_PIN, HIGH);
    digitalWrite(IN2_PIN, LOW);
  } else {
    digitalWrite(IN1_PIN, LOW);
    digitalWrite(IN2_PIN, HIGH);
  }
  stopAt = millis() + duration;
  motorRunning = true;
}

void setup() {
  pinMode(IN1_PIN, OUTPUT);
  pinMode(IN2_PIN, OUTPUT);
  stopMotor();
  Serial.begin(9600);
}

void loop() {
  while (Serial.available() > 0) {
    char command = Serial.read();
    if (command == 'O' || command == 'o') {
      runMotor(true, OPEN_TIME_MS);
    } else if (command == 'C' || command == 'c') {
      runMotor(false, CLOSE_TIME_MS);
    } else if (command == 'S' || command == 's') {
      stopMotor();
    }
  }

  // Signed subtraction keeps this timeout correct when millis() wraps around.
  if (motorRunning && (long)(millis() - stopAt) >= 0) {
    stopMotor();
  }
}
