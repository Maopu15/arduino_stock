#include <cassert>
#include <cstring>
constexpr int BTN_BUILTIN = 25, INPUT_PULLUP = 2, LOW = 0;
unsigned long clockMs = 0;
bool held = true;
int events = 0;
struct {
  void begin(int baud) { assert(baud == 115200); }
  void println(const char* line) {
    assert(!strcmp(line, "STOCK_BUTTON"));
    ++events;
  }
} Serial;
void pinMode(int, int) {}
int digitalRead(int) { return !held; }
unsigned long millis() { return clockMs; }
void delay(int ms) { clockMs += ms; }
#include "../StockButton/StockButton.ino"
void run(bool down, int ms) {
  held = down;
  while (ms--) loop();
}
int main() {
  setup();
  run(true, 100);
  run(false, 100);
  run(true, 10);
  run(false, 10);
  assert(events == 0);
  run(true, 3000);
  run(false, 8);
  run(true, 50);
  assert(events == 1);
  run(false, 60);
  run(true, 60);
  assert(events == 2);
}
