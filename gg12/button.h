#pragma once
#include <stddef.h>
#include <stdint.h>
#include <stdbool.h>

// MCU USB at the top. BTN0 is right (HU), BTN1 is left (T).
static const char mnb_url[] = "https://www.mnb.hu/arfolyamok";
static const char nas100_url[] = "https://terminal.portfolio.hu/tozsde-arfolyamok/nas100";
enum { IDLE, PRESS, RELEASE, RELEASE_DUE, FAILED };
enum { NO_FAULT, PRESS_TIMEOUT, RELEASE_TIMEOUT, REJECTED, BAD_TRANSFER, BAD_CHAR };
enum { LIMIT_MS = 120, GAP_MS = 2, RUN_WAIT_MS = 1000, ENTER_WAIT_MS = 100 };
typedef struct {
    unsigned sample, stable, phase, age, gap, fault;
    bool armed, run_due;
    const char *next;
} Button;
typedef bool (*Submit)(uint8_t mod, uint8_t key);

static void fail(Button *b, unsigned fault)
{
    b->fault = fault;
    b->phase = FAILED;
}

static void submit(Button *b, Submit send, uint8_t mod, uint8_t key)
{
    b->phase = key ? PRESS : RELEASE;
    b->age = 0;
    if (!send(mod, key)) fail(b, REJECTED);
}

// The timer owns all writes. Never re-arm the endpoint from its own IRQ.
static void finish(Button *b, bool ok)
{
    if (b->phase != PRESS && b->phase != RELEASE) return;
    if (!ok) fail(b, BAD_TRANSFER);
    else if (b->phase == PRESS) b->phase = RELEASE_DUE;
    else b->phase = IDLE;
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
            if (b->armed && b->phase == IDLE && !b->next && buttons != 3) {
                b->next = buttons == 1 ? mnb_url : nas100_url;
                b->run_due = true;
            }
            b->armed = false;
        }
    }
    if (b->phase == RELEASE_DUE) {
        submit(b, send, 0, 0);
        return;
    }
    if (b->phase != IDLE) {
        if (++b->age >= LIMIT_MS)
            fail(b, b->phase == PRESS ? PRESS_TIMEOUT : RELEASE_TIMEOUT);
        return;
    }
    if (b->gap && --b->gap) return;
    if (!b->next) return;
    // The delay counts down only after the all-keys-up transfer completes.
    if (b->run_due) {
        b->run_due = false;
        b->gap = RUN_WAIT_MS;
        submit(b, send, 0x08, 0x15); // Left GUI + R opens Windows Run
        return;
    }
    if (!*b->next) {
        b->next = NULL;
        submit(b, send, 0, 0x28); // Enter only after the entire URL
        return;
    }
    char c = *b->next++;
    b->gap = *b->next ? GAP_MS : ENTER_WAIT_MS;
    uint8_t mod = 0, key = 0;
    if (c >= 'A' && c <= 'Z') { mod = 2; c += 'a' - 'A'; }
    if (c >= 'a' && c <= 'z') {
        if (hu && (c == 'y' || c == 'z')) c = c == 'y' ? 'z' : 'y';
        key = 4 + c - 'a';
    } else if (c >= '1' && c <= '9') key = 0x1e + (c - '1');
    else if (c == '0') key = hu ? 0x35 : 0x27; // HU zero is left of 1
    else if (c == '-') key = hu ? 0x38 : 0x2d; // Hungarian minus is right of period
    else if (c == '.') key = 0x37;
    else if (c == ':') { mod = 2; key = hu ? 0x37 : 0x33; }
    else if (c == '/') { mod = hu ? 2 : 0; key = hu ? 0x23 : 0x38; }
    else { fail(b, BAD_CHAR); return; }
    submit(b, send, mod, key);
}
