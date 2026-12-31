import math
import random
import threading
import tkinter as tk


class JarvisHUD:
    def __init__(self, title="J.A.R.V.I.S. // ARC HUD"):
        self.root = tk.Tk()
        self.root.title(title)
        self.root.geometry("440x540")
        self.root.configure(bg="#020617")
        self.root.attributes("-topmost", True)

        self.status_var = tk.StringVar(value="INITIALIZING SYSTEMS...")
        self.color = "#00f0ff"
        self.num_bars = 56
        self.bar_heights = [0.1] * self.num_bars
        self.target_heights = [0.1] * self.num_bars
        self.angle_offset = 0.0
        self.arc_angle = 0.0
        self.is_active_pulse = False

        # Voice output toggle (default ON)
        self.voice_enabled = True
        # Tap-to-wake trigger event
        self.manual_wake_event = threading.Event()

        # Header
        tk.Label(
            self.root,
            text="J . A . R . V . I . S .",
            font=("Consolas", 17, "bold"),
            fg="#00f0ff",
            bg="#020617",
        ).pack(pady=(18, 2))

        tk.Label(
            self.root,
            text="MARK IV  //  TAP CORE TO WAKE",
            font=("Consolas", 8, "bold"),
            fg="#38bdf8",
            bg="#020617",
        ).pack(pady=(0, 6))

        # Circular Canvas
        self.size = 360
        self.cx = self.size // 2
        self.cy = self.size // 2
        self.canvas = tk.Canvas(
            self.root,
            width=self.size,
            height=self.size,
            bg="#020617",
            highlightthickness=0,
            cursor="hand2",
        )
        self.canvas.pack()

        # Subtle Crosshair lines
        self.canvas.create_line(self.cx - 165, self.cy, self.cx + 165, self.cy, fill="#0b293b", width=1)
        self.canvas.create_line(self.cx, self.cy - 165, self.cx, self.cy + 165, fill="#0b293b", width=1)

        # Outer Rotating Segmented Arcs (Stark HUD style)
        self.outer_ring = self.canvas.create_oval(
            self.cx - 155, self.cy - 155, self.cx + 155, self.cy + 155,
            outline="#0e4a61", width=1
        )
        self.arc_segments = []
        for start in (0, 90, 180, 270):
            arc = self.canvas.create_arc(
                self.cx - 144, self.cy - 144, self.cx + 144, self.cy + 144,
                start=start, extent=50, style=tk.ARC, outline="#00f0ff", width=2
            )
            self.arc_segments.append(arc)

        # Inner Counter-rotating Arcs
        self.inner_arcs = []
        for start in (30, 150, 270):
            arc = self.canvas.create_arc(
                self.cx - 64, self.cy - 64, self.cx + 64, self.cy + 64,
                start=start, extent=65, style=tk.ARC, outline="#38bdf8", width=2
            )
            self.inner_arcs.append(arc)

        # Core Glowing Rings
        self.core_ring = self.canvas.create_oval(
            self.cx - 76, self.cy - 76, self.cx + 76, self.cy + 76,
            outline=self.color, width=3
        )
        self.inner_glow = self.canvas.create_oval(
            self.cx - 48, self.cy - 48, self.cx + 48, self.cy + 48,
            fill="#062230", outline=self.color, width=2, tags="core_btn"
        )
        self.center_text = self.canvas.create_text(
            self.cx, self.cy,
            text="STANDBY",
            fill=self.color,
            font=("Consolas", 11, "bold"),
            tags="core_btn"
        )

        # Click bind on center circle + text
        self.canvas.tag_bind("core_btn", "<Button-1>", self._on_core_click)
        self.canvas.tag_bind("core_btn", "<Enter>", lambda e: self.canvas.itemconfig(self.inner_glow, fill="#0c3a52"))
        self.canvas.tag_bind("core_btn", "<Leave>", lambda e: self.canvas.itemconfig(self.inner_glow, fill="#062230"))

        # Radial Frequency Bars
        self.bars = []
        for _ in range(self.num_bars):
            line = self.canvas.create_line(
                self.cx, self.cy, self.cx, self.cy,
                fill=self.color, width=3, capstyle=tk.ROUND
            )
            self.bars.append(line)

        # Status Label
        self.status_label = tk.Label(
            self.root,
            textvariable=self.status_var,
            font=("Consolas", 10, "bold"),
            fg="#7dd3fc",
            bg="#020617",
            wraplength=400,
            justify="center",
        )
        self.status_label.pack(pady=(4, 10))

        # Voice Toggle Button
        self.voice_btn = tk.Button(
            self.root,
            text="VOICE: ON",
            command=self.toggle_voice,
            font=("Consolas", 10, "bold"),
            fg="#020617",
            bg="#22c55e",
            activebackground="#16a34a",
            relief="flat",
            padx=22,
            pady=6,
            cursor="hand2",
        )
        self.voice_btn.pack(pady=(0, 14))

        self._running = True
        self.root.protocol("WM_DELETE_WINDOW", self.close)
        self._animate()

    def _on_core_click(self, _event=None):
        """Center STANDBY circle par tap karne se manual wake trigger hoga."""
        self.manual_wake_event.set()
        self.set_status("LISTENING...", "#38bdf8")

    def toggle_voice(self):
        self.voice_enabled = not self.voice_enabled
        if self.voice_enabled:
            self.voice_btn.config(text="VOICE: ON", bg="#22c55e", fg="#020617")
        else:
            self.voice_btn.config(text="VOICE: OFF (MUTED)", bg="#ef4444", fg="#ffffff")

    def set_status(self, text: str, color: str = "#00f0ff"):
        self.color = color
        self.status_var.set(text)
        t = text.upper()
        self.is_active_pulse = any(
            k in t for k in ("SPEAKING", "LISTENING", "ONLINE", "THINKING")
        )
        short = t.split("—")[0].strip()[:10]
        self.canvas.itemconfig(self.center_text, text=short, fill=color)

    def _animate(self):
        if not self._running:
            return

        speed = 0.028 if self.is_active_pulse else 0.008
        self.angle_offset += speed
        self.arc_angle = (self.arc_angle + (2.4 if self.is_active_pulse else 0.8)) % 360

        # Outer & inner rotating sci-fi arcs
        for i, arc in enumerate(self.arc_segments):
            self.canvas.itemconfig(arc, start=(i * 90 + self.arc_angle) % 360, outline=self.color)
        for i, arc in enumerate(self.inner_arcs):
            self.canvas.itemconfig(arc, start=(i * 120 - self.arc_angle * 1.4) % 360, outline=self.color)

        self.canvas.itemconfig(self.core_ring, outline=self.color)
        self.canvas.itemconfig(self.inner_glow, outline=self.color)

        base_r = 82
        max_len = 50
        for i, line in enumerate(self.bars):
            if self.is_active_pulse:
                wave = 0.45 + 0.35 * math.sin(self.angle_offset * 6 + i * 0.42)
                noise = random.uniform(-0.15, 0.25)
                self.target_heights[i] = max(0.12, min(1.0, wave + noise))
            else:
                self.target_heights[i] = 0.14 + 0.07 * math.sin(self.angle_offset * 3 + i * 0.3)

            self.bar_heights[i] += (self.target_heights[i] - self.bar_heights[i]) * 0.28
            bar_len = self.bar_heights[i] * max_len

            angle = (2 * math.pi / self.num_bars) * i + self.angle_offset
            x0 = self.cx + math.cos(angle) * base_r
            y0 = self.cy + math.sin(angle) * base_r
            x1 = self.cx + math.cos(angle) * (base_r + bar_len)
            y1 = self.cy + math.sin(angle) * (base_r + bar_len)

            self.canvas.coords(line, x0, y0, x1, y1)
            self.canvas.itemconfig(line, fill=self.color)

        self.root.after(30, self._animate)

    def close(self):
        self._running = False
        self.root.destroy()

    def run_in_thread(self, target_fn):
        t = threading.Thread(target=target_fn, daemon=True)
        t.start()
        self.root.mainloop()