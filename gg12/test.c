#include "button.h"
#include <assert.h>
#include <stdio.h>
#include <string.h>

static bool hu, pressed;
static unsigned count, pending, poll_ms, now, released;
static char typed[256];

static bool capture(uint8_t mod, uint8_t key)
{
    assert(!pending);
    pending = poll_ms;
    if (!key) {
        assert(pressed && !mod);
        pressed = false;
        return true;
    }
    assert(!pressed);
    pressed = true;
    char c = 0;
    if (count == 1) assert(now - released >= RUN_WAIT_MS - 1);
    if (key == 0x15 && mod == 8) c = '#'; // Win+R
    else if (key == 0x28 && !mod) {
        assert(now - released >= ENTER_WAIT_MS - 1);
        c = '\n';
    } else if (key >= 0x1e && key <= 0x26 && !mod) c = '1' + (key - 0x1e);
    else if (key == (hu ? 0x38 : 0x2d) && !mod) c = '-';
    else if (key == (hu ? 0x35 : 0x27) && !mod) c = '0';
    else if (key >= 4 && key <= 29 && (mod == 0 || mod == 2)) {
        c = (mod ? 'A' : 'a') + key - 4;
        if (hu && c == 'z') c = 'y';
        else if (hu && c == 'y') c = 'z';
    } else if (key == 0x37 && !mod) c = '.';
    else if (key == (hu ? 0x37 : 0x33) && mod == 2) c = ':';
    else if (key == (hu ? 0x23 : 0x38) && mod == (hu ? 2 : 0)) c = '/';
    assert(c && count + 1 < sizeof(typed));
    typed[count++] = c;
    typed[count] = 0;
    return true;
}

static void run(Button *b, unsigned input, int ms)
{
    while (ms--) {
        ++now;
        if (pending && !--pending) {
            if (!pressed) released = now;
            finish(b, true);
        }
        tick(b, input, hu, capture);
    }
}

static bool reject(uint8_t mod, uint8_t key)
{
    (void)mod; (void)key;
    return false;
}

int main(void)
{
    for (int i = 0; i < 6; ++i) {
        hu = i % 2;
        poll_ms = i < 2 ? 8 : i < 4 ? 1 : 16;
        Button b = {0};
        count = 0;
        run(&b, 1, 2000);
        run(&b, 0, 100);
        run(&b, 3, 80);
        run(&b, 0, 80);
        run(&b, 1, 8);
        run(&b, 0, 9);
        assert(!count);
        run(&b, 1, 3000);
        assert(!pressed && !pending && !strcmp(typed, "#https://www.mnb.hu/arfolyamok\n"));
        count = 0;
        run(&b, 0, 100);
        run(&b, 2, 50);
        run(&b, 0, 50);
        run(&b, 1, 3500);
        assert(!pressed && !pending && !strcmp(typed,"#https://terminal.portfolio.hu/tozsde-arfolyamok/nas100\n"));
        printf("%s passed at %u ms\n", hu ? "HU" : "US", poll_ms);
    }
    // Lose the release of the final character. No Enter may follow.
    Button stalled = {0};
    count = 0;
    poll_ms = 8;
    run(&stalled, 0, 50);
    run(&stalled, 1, 50);
    for (int i = 0; i < 2500; ++i) {
        if (stalled.phase == RELEASE && stalled.next && !*stalled.next) break;
        run(&stalled, 0, 1);
    }
    assert(pending && !strcmp(typed, "#https://www.mnb.hu/arfolyamok"));
    pending = 0;
    run(&stalled, 0, 2000);
    assert(stalled.fault == RELEASE_TIMEOUT && !strchr(typed, '\n'));
    for (unsigned phase = PRESS; phase <= RELEASE; phase++) {
        Button b = {.phase=phase};
        run(&b, 0, LIMIT_MS-1);
        assert(b.phase==phase);
        run(&b, 0, 1);
        assert(b.phase==FAILED);
        assert(b.fault == (phase == PRESS ? PRESS_TIMEOUT : RELEASE_TIMEOUT));
        finish(&b, true);
        run(&b, 2, 2000);
        assert(b.phase==FAILED && !pending);
    }
    Button b = {.phase=PRESS};
    finish(&b, true);
    assert(b.phase == RELEASE_DUE && !pending);
    tick(&b, 0, false, reject);
    assert(b.phase == FAILED && b.fault == REJECTED);
    b = (Button){.phase=PRESS};
    finish(&b, false);
    assert(b.phase == FAILED && b.fault == BAD_TRANSFER && !pending);
    puts("Lost completion, failed transfer and rejected key release passed");
}
