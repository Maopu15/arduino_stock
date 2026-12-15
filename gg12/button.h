#pragma once
#include <stdint.h>
#include <stdbool.h>

// One call per USB frame (1 ms). Only accept a fresh press after a stable release.
static const char url[] = "https://www.portfolio.hu/arfolyam/TSLA.CUS/Tesla";
typedef struct {
    unsigned sample, stable_ms, step, wait;
    bool armed, running, down, preview;
} Button;

typedef bool (*SendKey)(uint8_t modifier, uint8_t usage);

static void tick(Button *b, unsigned buttons, bool hu, SendKey send)
{
    if (b->sample != buttons) {
        b->sample = buttons;
        b->stable_ms = 0;
    }
    if (b->stable_ms < 30 && ++b->stable_ms == 30) {
        if (!buttons) b->armed = true;
        else {
            if (b->armed && !b->running && buttons != 3) {
                b->preview = buttons == 2;
                b->step = b->preview ? 1 : 0;
                b->running = true;
            }
            b->armed = false;
        }
    }
    if (!b->running) return;
    if (b->wait && --b->wait) return;

    if (b->down) {
        if (!send(0, 0)) return;
        b->down = false;
        b->wait = b->step == 0 ? 900 : 15;
        if (++b->step > sizeof(url) || (b->preview && b->step == sizeof(url))) {
            b->running = false;
            b->wait = 0;
        }
        return;
    }
    uint8_t mod = 0, key = 0;
    if (b->step == 0) { mod = 8; key = 0x15; } // Windows + R
    else if (b->step == sizeof(url)) key = 0x28; // Enter
    else {
        char c = url[b->step - 1];
        if (c >= 'A' && c <= 'Z') { mod = 2; c += 'a' - 'A'; }
        if (c >= 'a' && c <= 'z') {
            if (hu && (c == 'y' || c == 'z')) c = c == 'y' ? 'z' : 'y';
            key = 4 + c - 'a';
        } else if (c == '.') key = 0x37;
        else if (c == ':') { mod = 2; key = hu ? 0x37 : 0x33; }
        else if (c == '/') { mod = hu ? 2 : 0; key = hu ? 0x23 : 0x38; }
        else { b->running = false; return; }
    }
    if (send(mod, key)) {
        b->down = true;
        b->wait = b->step == 0 ? 50 : 15;
    }
}
