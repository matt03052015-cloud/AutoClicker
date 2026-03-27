import customtkinter as ctk
import threading
import time
from pynput import keyboard
from pynput.mouse import Controller, Button
import tkinter as tk
import math

# UI setup
ctk.set_appearance_mode("dark")
# comment this out to reduce strong theme colors
# ctk.set_default_color_theme("blue")

# Variables
clicking = False
running = True
cps = 10
toggle_key = keyboard.Key.f6

mouse = Controller()

def get_delay():
    return 1 / cps if cps > 0 else 0.1

# CLICK ENGINE
def clicker():
    global clicking, running
    while running:
        if clicking:
            start = time.time()

            if left_checkbox.get():
                mouse.click(Button.left)

            if right_checkbox.get():
                mouse.click(Button.right)

            elapsed = time.time() - start
            time.sleep(max(0, get_delay() - elapsed))
        else:
            time.sleep(0.01)

# Toggle
def toggle_click():
    global clicking
    clicking = not clicking
    status_label.configure(text=f"Status: {'ON' if clicking else 'OFF'}")

# CPS
def update_cps(value):
    global cps
    cps = int(value)
    cps_label.configure(text=f"CPS: {cps}")

# Keybind picker
def set_key():
    key_label.configure(text="Waiting for key...")
    key_btn.configure(state="disabled")
    app.update()

    def on_press(key):
        global toggle_key
        toggle_key = key

        try:
            key_name = key.char.upper()
        except:
            key_name = str(key).replace("Key.", "").upper()

        key_label.configure(text=f"Toggle Key: {key_name}")
        key_btn.configure(state="normal")
        return False

    threading.Thread(
        target=lambda: keyboard.Listener(on_press=on_press).run(),
        daemon=True
    ).start()

def on_key_press(key):
    if key == toggle_key:
        toggle_click()

def stop_app():
    global running
    running = False
    app.destroy()

# TOPOGRAPHIC BACKGROUND
def draw_topographic(canvas):
    w, h = 330, 420
    for y in range(0, h, 8):
        points = []
        for x in range(0, w, 8):
            offset = int(8 * math.sin(x * 0.06) + 8 * math.cos(y * 0.06))
            points.append((x, y + offset))

        for i in range(len(points)-1):
            canvas.create_line(
                points[i][0], points[i][1],
                points[i+1][0], points[i+1][1],
                fill="#5a5a5a"  # brighter lines
            )

# Threads
threading.Thread(target=clicker, daemon=True).start()
keyboard.Listener(on_press=on_key_press).start()

# APP
app = ctk.CTk()
app.title("🔥 Auto Clicker By @MENanimations")
app.geometry("330x420")

# Background canvas (VISIBLE)
canvas = tk.Canvas(app, width=330, height=420, bg="#0f0f0f", highlightthickness=0)
canvas.place(x=0, y=0)
draw_topographic(canvas)

# Transparent UI layer
frame = ctk.CTkFrame(app, fg_color="transparent")
frame.place(relwidth=1, relheight=1)

# UI
title = ctk.CTkLabel(frame, text="Auto Clicker", font=("Arial", 22))
title.pack(pady=10)

status_label = ctk.CTkLabel(frame, text="Status: OFF")
status_label.pack(pady=5)

toggle_btn = ctk.CTkButton(frame, text="Start / Stop", command=toggle_click)
toggle_btn.pack(pady=10)

# CPS
cps_label = ctk.CTkLabel(frame, text="CPS: 10")
cps_label.pack(pady=5)

cps_slider = ctk.CTkSlider(frame, from_=1, to=200, command=update_cps)
cps_slider.set(10)
cps_slider.pack(pady=10)

# Click checkboxes
left_checkbox = ctk.CTkCheckBox(frame, text="Left Click")
left_checkbox.select()
left_checkbox.pack(pady=5)

right_checkbox = ctk.CTkCheckBox(frame, text="Right Click")
right_checkbox.pack(pady=5)

# Keybind
key_btn = ctk.CTkButton(frame, text="Set Toggle Key", command=set_key)
key_btn.pack(pady=10)

key_label = ctk.CTkLabel(frame, text="Toggle Key: F6")
key_label.pack(pady=5)

# Exit
exit_btn = ctk.CTkButton(frame, text="Exit", fg_color="red", command=stop_app)
exit_btn.pack(pady=15)

app.mainloop()