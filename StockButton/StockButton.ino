// Arduino Nano Matter. For an external normally open switch use D2 to GND
// and replace BTN_BUILTIN with D2.
constexpr int buttonPin = BTN_BUILTIN;
constexpr unsigned long debounceMs = 30;
bool samplePressed;
bool stablePressed;
unsigned long changedAt;

void setup() {
  Serial.begin(115200);
  pinMode(buttonPin, INPUT_PULLUP);
  samplePressed = stablePressed = digitalRead(buttonPin) == LOW;
  changedAt = millis();
}

void loop() {
  const bool pressed = digitalRead(buttonPin) == LOW;
  const unsigned long now = millis();
  if (pressed != samplePressed) {
    samplePressed = pressed;
    changedAt = now;
  }
  if (samplePressed != stablePressed && now - changedAt >= debounceMs) {
    stablePressed = samplePressed;
    if (stablePressed) Serial.println("STOCK_BUTTON");
  }
  delay(1);
}
