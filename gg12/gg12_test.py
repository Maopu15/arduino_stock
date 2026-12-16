"""Focused GG12 keyboard test. Run with py gg12_test.py on Windows."""
import sys
import time

RIGHT = "wwwttt"
LEFT = "https://www.portfolio.hu/arfolyam/TSLA.CUS/Tesla"


class Sample:
    def __init__(self, expected):
        self.expected = expected
        self.text = ""
        self.held = {}
        self.down = self.up = self.repeats = self.unmatched = 0
        self.times = []
        self.modifiers = set()

    def key(self, pressed, code, name, char, ms):
        if name in ("Shift_L", "Shift_R", "Shift"):
            if pressed:
                self.modifiers.add(code)
            else:
                self.modifiers.discard(code)
            return
        if pressed:
            self.down += 1
            if code in self.held:
                self.repeats += 1
            self.held[code] = name
            self.times.append(ms)
            self.text += char if char and char.isprintable() else f"<{name}>"
        else:
            self.up += 1
            if self.held.pop(code, None) is None:
                self.unmatched += 1

    def summary(self, reason):
        pending = list(self.held.values()) + ["Shift"] * len(self.modifiers)
        passed = (reason == "idle" and self.text == self.expected and
                  self.down == self.up == len(self.expected) and
                  not (pending or self.repeats or self.unmatched))
        if reason == "idle":
            reason = "check text and key releases"
        result = "PASS" if passed else f"CHECK ({reason})"
        diff = ""
        if self.text != self.expected:
            pos = next((i for i, (a, b) in enumerate(zip(self.text, self.expected))
                        if a != b), min(len(self.text), len(self.expected)))
            diff = (f"\nFirst difference at character {pos + 1}  "
                    f"expected {self.expected[pos:pos+1] or '<end>'!r}, "
                    f"received {self.text[pos:pos+1] or '<end>'!r}")
        gaps = [b - a for a, b in zip(self.times, self.times[1:])]
        timing = (f"{sum(gaps)} ms from first to last press, "
                  f"longest gap {max(gaps)} ms") if gaps else "Too few presses for timing"
        return (f"{result}    {len(self.text)}/{len(self.expected)} characters\n"
                f"Expected   {self.expected}\nReceived   {self.text!r}{diff}\n"
                f"Down {self.down}    Up {self.up}    Repeats {self.repeats}    "
                f"Unmatched releases {self.unmatched}\n"
                f"Still down   {', '.join(pending) or 'none'}\n{timing}")


class Tester:
    def __init__(self, root):
        import tkinter as tk
        from tkinter import ttk
        self.root = root
        self.sample = self.timer = None
        root.title("GG12  |  Keyboard test")
        panel = ttk.Frame(root, padding=18)
        panel.pack(fill="both", expand=True)
        ttk.Label(panel, text="GG12 keyboard test", font=("Segoe UI", 16, "bold")).pack(anchor="w")
        ttk.Label(panel, text="Use text-only firmware. Turn Caps Lock off. Click a test, then tap the board once.\n"
                  "If a key repeats, unplug MCU USB immediately.").pack(anchor="w", pady=10)
        row = ttk.Frame(panel)
        row.pack(fill="x")
        for label, target in (("1. Right HU  /  wwwttt", RIGHT), ("2. Left T  /  Tesla URL", LEFT)):
            ttk.Button(row, text=label, command=lambda t=target: self.arm(t)).pack(side="left", padx=3)
        self.copy = ttk.Button(row, text="Copy result", command=self.copy_result, state="disabled")
        self.copy.pack(side="right")
        self.area = tk.Label(panel, font=("Consolas", 11), bg="#eef3f8", fg="#19304a",
                             anchor="nw", justify="left", padx=12, pady=12, width=72, height=9,
                             text="Choose the right button test first.")
        self.area.pack(fill="both", expand=True, pady=12)
        ttk.Label(panel, text="Only this panel captures keys while armed. It sees all keyboards. "
                  "Click outside it to stop.").pack(anchor="w")
        self.area.bind("<KeyPress>", lambda e: self.event(e, True))
        self.area.bind("<KeyRelease>", lambda e: self.event(e, False))
        self.area.bind("<FocusOut>", lambda e: self.stop("lost focus"))
        root.bind("<Button-1>", self.click)

    def click(self, event):
        if event.widget is not self.area:
            self.stop("cancelled")

    def arm(self, target):
        self.stop("cancelled")
        self.copy.config(state="disabled")
        self.area.focus_set()
        self.sample = Sample(target)
        side = "RIGHT (HU)" if target == RIGHT else "LEFT (T)"
        self.area.config(text=f"Waiting for {side} for 15 seconds...", bg="#fff3cd")
        self.timer = self.root.after(15000, self.stop, "no input")

    def event(self, event, pressed):
        if self.sample is not None:
            s = self.sample
            s.key(pressed, event.keycode, event.keysym, event.char, time.monotonic_ns() // 1000000)
            if s.repeats:
                self.stop("repeated key, unplug MCU USB")
            elif s.down > len(s.expected) + 4:
                self.stop("too many keys")
            else:
                self.area.config(text=f"Receiving   {s.text}")
                self.root.after_cancel(self.timer)
                self.timer = self.root.after(1000, self.stop, "idle")
        return "break"

    def stop(self, reason):
        if self.sample is None:
            return
        self.root.after_cancel(self.timer)
        result = self.sample.summary(reason)
        self.sample = None
        self.area.config(text=result, bg="#def5e6" if result.startswith("PASS") else "#ffe3df")
        self.copy.config(state="normal")

    def copy_result(self):
        self.root.clipboard_clear()
        self.root.clipboard_append(self.area.cget("text"))


def self_test():
    for target in (RIGHT, LEFT):
        sample = Sample(target)
        for i, char in enumerate(target):
            sample.key(True, char, char, char, 20*i)
            sample.key(False, char, char, "", 20*i+8)
        assert sample.summary("idle").startswith("PASS")
        assert "longest gap 20 ms" in sample.summary("idle")
    sample = Sample(RIGHT)
    for char in "wwwtt":
        sample.key(True, char, char, char, 0)
        sample.key(False, char, char, "", 1)
    assert "character 6" in sample.summary("idle")
    sample.key(True, "t", "t", "t", 2)
    assert "Still down   t" in sample.summary("idle")
    sample.key(True, "t", "t", "t", 3)
    assert sample.repeats == 1
    sample = Sample(LEFT)
    for char in "https:/":
        sample.key(True, char, char, char, 0)
        sample.key(False, char, char, "", 1)
    assert "character 8" in sample.summary("idle")
    sample.key(True, 16, "Shift_L", "", 2)
    assert "Still down   Shift" in sample.summary("idle")
    assert sample.down == sample.up == 7
    print("GG12 tester checks passed")


if __name__ == "__main__":
    if "--self-test" in sys.argv:
        self_test()
    else:
        import tkinter as tk
        window = tk.Tk()
        Tester(window)
        window.mainloop()
