#include "button.h"
#include <assert.h>
#include <stdio.h>
#include <string.h>

static bool hu, pressed;
static unsigned count, attempts, now, last, last_key;
static char typed[256];

static bool capture(uint8_t mod, uint8_t key)
{
    if (++attempts % 5 == 0) return false; // Endpoint still busy.
    if (!key) {
        assert(pressed && !mod);
        assert(now - last >= 40);
        last = now;
        pressed = false;
        return true;
    }
    assert(!pressed);
    if (count) {
        unsigned gap = last_key == 0x15 && typed[count-1] == '[' ? 1700 : key == 0x28 ? 350 : 35;
        assert(now - last >= gap);
    }
    last = now;
    last_key = key;
    pressed = true;
    char c = 0;
    if (mod == 8 && key == 0x15) c = '[';
    else if (!mod && key == 0x28) c = ']';
    else if (key >= 4 && key <= 29 && (mod == 0 || mod == 2)) {
        c = (mod ? 'A' : 'a') + key - 4;
        if (hu && c == 'z') c = 'y';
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
    while (ms--) { ++now; tick(b, input, hu, capture); }
}

int main(void)
{
    for (int layout = 0; layout < 2; ++layout) {
        hu = layout;
        Button b = {0};
        count = 0;
        run(&b, 1, 2000); // Held at boot.
        run(&b, 0, 100);
        run(&b, 3, 80);
        run(&b, 0, 80);
        run(&b, 1, 8);
        run(&b, 0, 9);
        assert(!count);
        run(&b, 2, 8500);
        const char launch[] = "[https://www.portfolio.hu/arfolyam/TSLA.CUS/Tesla]";
        assert(!pressed && !strcmp(typed, launch));
        count = 0;
        run(&b, 0, 80);
        run(&b, 1, 100);
        run(&b, 0, 100);
        run(&b, 2, 5500); // Ignore a new press while typing.
        assert(!pressed && !strcmp(typed, "https://www.portfolio.hu/arfolyam/TSLA.CUS/Tesla"));
        count = 0;
        run(&b, 0, 100);
        run(&b, 2, 50);
        run(&b, 0, 8000);
        assert(!pressed && !strcmp(typed, launch));
        puts(hu ? "HU passed" : "US passed");
    }
}
