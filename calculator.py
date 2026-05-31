"""
Simple popup calculator — good for recalling Python basics:
  - variables, functions, if/else
  - event handlers (button + keyboard)
  - tkinter GUI (labels, buttons, grid layout)
  - threading for non-blocking sounds
"""

import sys
import threading
import tkinter as tk

if sys.platform == "win32":
    import winsound
else:
    winsound = None


# --- Theme colours ---
COLORS = {
    "bg": "#1e1e2e",           # deep navy background
    "display_bg": "#11111b",   # darker display panel
    "display_fg": "#cdd6f4",   # soft white text
    "digit_bg": "#313244",     # number keys
    "digit_fg": "#cdd6f4",
    "digit_active": "#45475a",
    "operator_bg": "#fab387",  # warm peach
    "operator_fg": "#1e1e2e",
    "operator_active": "#f9c49a",
    "action_bg": "#f38ba8",    # pink — clear / backspace
    "action_fg": "#1e1e2e",
    "action_active": "#f5a0b8",
    "equals_bg": "#a6e3a1",    # mint green
    "equals_fg": "#1e1e2e",
    "equals_active": "#b8f0b4",
}

# Unique tone per key: (frequency Hz, duration ms)
SOUNDS = {
    "0": (262, 60), "1": (294, 60), "2": (330, 60), "3": (349, 60),
    "4": (392, 60), "5": (440, 60), "6": (494, 60), "7": (523, 60),
    "8": (587, 60), "9": (659, 60),
    ".": (698, 50),
    "+": (784, 80), "-": (740, 80), "*": (880, 80), "/": (830, 80),
    "C": (220, 120), "⌫": (330, 70),
    "=": (1047, 150),
    "error": (150, 200),
}

# Special keys (keysym name → calculator action)
KEYSYM_MAP = {
    "Return": "=", "KP_Enter": "=",
    "Escape": "C", "Delete": "C",
    "BackSpace": "⌫",
    "KP_Add": "+", "KP_Subtract": "-", "KP_Multiply": "*", "KP_Divide": "/",
    "KP_Decimal": ".",
    "KP_0": "0", "KP_1": "1", "KP_2": "2", "KP_3": "3", "KP_4": "4",
    "KP_5": "5", "KP_6": "6", "KP_7": "7", "KP_8": "8", "KP_9": "9",
}

VALID_CHARS = set("0123456789+-*/.")


class Calculator:
    def __init__(self, root):
        self.root = root
        self.root.title("Calculator")
        self.root.resizable(False, False)
        self.root.configure(bg=COLORS["bg"])

        self.expression = ""

        self.frame = tk.Frame(root, bg=COLORS["bg"], padx=12, pady=12)
        self.frame.pack()

        self.display = tk.Entry(
            self.frame,
            font=("Consolas", 28),
            justify="right",
            bd=0,
            relief="flat",
            bg=COLORS["display_bg"],
            fg=COLORS["display_fg"],
            insertbackground=COLORS["display_fg"],
            readonlybackground=COLORS["display_bg"],
        )
        self.display.grid(row=0, column=0, columnspan=4, padx=4, pady=(0, 12), ipady=14, sticky="nsew")

        buttons = [
            ("C", 1, 0, "action"), ("⌫", 1, 1, "action"), ("/", 1, 2, "operator"), ("*", 1, 3, "operator"),
            ("7", 2, 0, "digit"), ("8", 2, 1, "digit"), ("9", 2, 2, "digit"), ("-", 2, 3, "operator"),
            ("4", 3, 0, "digit"), ("5", 3, 1, "digit"), ("6", 3, 2, "digit"), ("+", 3, 3, "operator"),
            ("1", 4, 0, "digit"), ("2", 4, 1, "digit"), ("3", 4, 2, "digit"), ("=", 4, 3, "equals"),
            ("0", 5, 0, "digit"), (".", 5, 1, "digit"),
        ]

        for text, row, col, kind in buttons:
            colspan = 2 if text == "0" else 1
            btn = self._make_button(text, kind)
            btn.grid(row=row, column=col, columnspan=colspan, padx=3, pady=3, sticky="nsew")

        self._bind_keyboard()

    def _make_button(self, text, kind):
        """Build a styled button for the given key type."""
        styles = {
            "digit": (COLORS["digit_bg"], COLORS["digit_fg"], COLORS["digit_active"]),
            "operator": (COLORS["operator_bg"], COLORS["operator_fg"], COLORS["operator_active"]),
            "action": (COLORS["action_bg"], COLORS["action_fg"], COLORS["action_active"]),
            "equals": (COLORS["equals_bg"], COLORS["equals_fg"], COLORS["equals_active"]),
        }
        bg, fg, active = styles[kind]

        return tk.Button(
            self.frame,
            text=text,
            font=("Segoe UI", 16, "bold"),
            width=4 if text != "0" else 9,
            height=1,
            bg=bg,
            fg=fg,
            activebackground=active,
            activeforeground=fg,
            relief="flat",
            bd=0,
            highlightthickness=0,
            cursor="hand2",
            command=lambda t=text: self.on_press(t),
        )

    def _bind_keyboard(self):
        """Map physical keys to calculator actions."""
        self.root.bind("<Key>", self._on_key)

    def _on_key(self, event):
        """Translate a keyboard event into a calculator press."""
        if event.keysym in KEYSYM_MAP:
            self.on_press(KEYSYM_MAP[event.keysym])
            return

        char = event.char
        if char == ",":
            char = "."
        if char in VALID_CHARS:
            self.on_press(char)

    def _play_sound(self, char):
        """Play a unique tone in the background so the UI never freezes."""
        sound_key = "error" if char == "error" else char
        freq, duration = SOUNDS.get(sound_key, (440, 60))

        if winsound:
            threading.Thread(
                target=winsound.Beep,
                args=(freq, duration),
                daemon=True,
            ).start()

    def on_press(self, char):
        """Handle button clicks and keyboard input."""
        if char == "C":
            self.expression = ""
        elif char == "⌫":
            self.expression = self.expression[:-1]
        elif char == "=":
            self.calculate()
            return
        else:
            self.expression += char

        self._play_sound(char)
        self.update_display()

    def calculate(self):
        """Evaluate the expression and show the result."""
        try:
            result = eval(self.expression)
            self.expression = str(result)
            self._play_sound("=")
        except (SyntaxError, ZeroDivisionError, Exception):
            self.expression = "Error"
            self._play_sound("error")

        self.update_display()

    def update_display(self):
        """Refresh the screen with the current expression."""
        self.display.config(state="normal")
        self.display.delete(0, tk.END)
        self.display.insert(0, self.expression)
        self.display.config(state="readonly")


def main():
    root = tk.Tk()
    Calculator(root)
    root.mainloop()


if __name__ == "__main__":
    main()