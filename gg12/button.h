#pragma once
#include <stddef.h>
#include <stdint.h>
#include <stdbool.h>

// Diagnostic build: printable text only, never Run or Enter.
static const char url[] = "https://www.portfolio.hu/arfolyam/TSLA.CUS/Tesla";
enum { IDLE, PRESS, RELEASE, FAILED };
enum { LIMIT_MS = 120, GAP_MS = 10 };
typedef struct {
    unsigned sample, stable, phase, age, gap;
    bool armed;
    const char *next;
} Button;
typedef bool (*Submit)(uint8_t mod, uint8_t key);

static void submit(Button *b, Submit send, uint8_t mod, uint8_t key)
{
    b->phase = key ? PRESS : RELEASE;
    b->age = 0;
    if (!send(mod, key)) b->phase = FAILED;
}

// Called from USB transfer completion, independently of the button timer.
static void finish(Button *b, Submit send, bool ok)
{
    if (b->phase == IDLE || b->phase == FAILED) return;
    if (!ok) b->phase = FAILED;
    else if (b->phase == PRESS) submit(b, send, 0, 0);
    else {
        b->phase = IDLE;
        b->gap = GAP_MS;
    }
}

static void tick(Button *b, unsigned buttons, bool hu, Submit send)
{
    if (b->phase == FAILED) return;
    if (b->sample != buttons) {
        b->sample = buttons;
        b->stable = 0;
    }
    if (b->stable < 30 && ++b->stable == 30) {
        if (!buttons) b->armed = true;
        else {
            if (b->armed && b->phase == IDLE && !b->next && buttons != 3)
                b->next = buttons == 1 ? "wwwttt" : url;
            b->armed = false;
        }
    }
    if (b->phase != IDLE) {
        if (++b->age >= LIMIT_MS) b->phase = FAILED;
        return;
    }
    if (b->gap && --b->gap) return;
    if (!b->next) return;
    char c = *b->next++;
    if (!*b->next) b->next = NULL;
    uint8_t mod = 0, key = 0;
    if (c >= 'A' && c <= 'Z') { mod = 2; c += 'a' - 'A'; }
    if (c >= 'a' && c <= 'z') {
        if (hu && (c == 'y' || c == 'z')) c = c == 'y' ? 'z' : 'y';
        key = 4 + c - 'a';
    } else if (c == '.') key = 0x37;
    else if (c == ':') { mod = 2; key = hu ? 0x37 : 0x33; }
    else if (c == '/') { mod = hu ? 2 : 0; key = hu ? 0x23 : 0x38; }
    else { b->phase = FAILED; return; }
    submit(b, send, mod, key);
}
