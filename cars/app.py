"""
AutoMatch — Car Recommendation Desktop App
Sidebar-driven wizard layout with 2-column option grid.
"""

import tkinter as tk
from tkinter import font as tkfont
import sys, os

try:
    from ctypes import windll
    windll.shcore.SetProcessDpiAwareness(1)
except Exception:
    pass

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from recommender import recommend

# ── Palette ──────────────────────────────────────────────────────────────────

C = {
    "bg":       "#101014", "panel":    "#17171c", "card":     "#1c1c22",
    "card_h":   "#24242c", "border":   "#27272f", "accent":   "#7b7bf0",
    "accent_h": "#9191f5", "text":     "#dfdfe6", "text_2":   "#8a8a96",
    "text_3":   "#53535c", "high":     "#5aab7c", "high_bg":  "#14281e",
    "mid":      "#c4a24e", "mid_bg":   "#282210", "low":      "#c45a5a",
    "low_bg":   "#281414",
}

WIN_W, WIN_H = 940, 700
SIDEBAR_W = 210

QUESTIONS = [
    {"key": "budget",       "title": "What's your budget?",
     "sub": "Select a price range in Indian Lakhs",
     "opts": ["Under 5L", "5–10L", "10–20L", "20–50L", "50L+"]},
    {"key": "fuel_type",    "title": "Preferred fuel type?",
     "sub": "Choose the powertrain that works for you",
     "opts": ["Petrol", "Diesel", "Electric", "No preference"]},
    {"key": "transmission", "title": "Transmission preference?",
     "sub": "Manual for control, automatic for comfort",
     "opts": ["Manual", "Automatic", "No preference"]},
    {"key": "body_type",    "title": "Body type?",
     "sub": "What form factor fits your needs",
     "opts": ["Hatchback", "Sedan", "SUV", "MUV", "No preference"]},
    {"key": "use_case",     "title": "Primary use case?",
     "sub": "Helps us prioritize what matters most",
     "opts": ["Daily Commute", "Family", "Off-road", "Luxury", "Sports"]},
    {"key": "seating",      "title": "Seating capacity?",
     "sub": "How many people will typically ride along",
     "opts": ["2", "5", "7", "8+"]},
]

STEP_LABELS = ["Budget", "Fuel type", "Transmission", "Body type", "Use case", "Seating"]


# ── Application ──────────────────────────────────────────────────────────────

class AutoMatchApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("AutoMatch")
        self.root.geometry(f"{WIN_W}x{WIN_H}")
        self.root.minsize(WIN_W, WIN_H)
        self.root.configure(bg=C["bg"])

        # Center on screen
        self.root.update_idletasks()
        sx = (self.root.winfo_screenwidth() - WIN_W) // 2
        sy = (self.root.winfo_screenheight() - WIN_H) // 2
        self.root.geometry(f"+{sx}+{sy}")

        # Fonts
        ff = self._pick_font()
        self.F = {
            "hero": (ff, 28, "bold"), "h1": (ff, 22, "bold"), "h2": (ff, 16, "bold"),
            "body": (ff, 13), "body_b": (ff, 13, "bold"),
            "sm": (ff, 11), "sm_b": (ff, 11, "bold"),
            "xs": (ff, 10), "xs_b": (ff, 10, "bold"),
            "opt": (ff, 13), "logo": (ff, 13, "bold"),
            "stat": (ff, 20, "bold"), "badge": (ff, 12, "bold"),
            "spec_l": (ff, 9), "spec_v": (ff, 12, "bold"),
        }

        self.cur = 0
        self.ans = {}
        self.frame = tk.Frame(root, bg=C["bg"])
        self.frame.pack(fill="both", expand=True)
        self.show_welcome()

    @staticmethod
    def _pick_font():
        for n in ["Segoe UI", "SF Pro Display", "Helvetica Neue", "Helvetica"]:
            if n in tkfont.families():
                return n
        return "TkDefaultFont"

    def _clear(self):
        for w in self.frame.winfo_children():
            w.destroy()

    # ── Topbar (shared) ─────────────────────────────────────────────────

    def _topbar(self, right_fn=None):
        bar = tk.Frame(self.frame, bg=C["panel"])
        bar.pack(fill="x")
        inn = tk.Frame(bar, bg=C["panel"])
        inn.pack(fill="x", padx=24, pady=12)
        tk.Label(inn, text="▪  AutoMatch", font=self.F["logo"],
                 bg=C["panel"], fg=C["text"]).pack(side="left")
        if right_fn:
            right_fn(inn)
        tk.Frame(self.frame, bg=C["border"], height=1).pack(fill="x")

    # ── WELCOME SCREEN ──────────────────────────────────────────────────

    def show_welcome(self):
        self._clear()
        self.cur = 0
        self.ans = {}
        self._topbar()

        body = tk.Frame(self.frame, bg=C["bg"])
        body.pack(fill="both", expand=True)

        ctr = tk.Frame(body, bg=C["bg"])
        ctr.place(relx=0.5, rely=0.46, anchor="center")

        # Card container
        card = tk.Frame(ctr, bg=C["card"], padx=56, pady=44,
                        highlightbackground=C["border"], highlightthickness=1)
        card.pack()

        tk.Label(card, text="AutoMatch", font=self.F["hero"],
                 bg=C["card"], fg=C["text"]).pack()
        tk.Label(card, text="Your car, matched.", font=self.F["body"],
                 bg=C["card"], fg=C["text_2"]).pack(pady=(2, 0))
        tk.Label(card, text="Answer six quick questions and we'll find\nthe best cars for you from our database.",
                 font=self.F["sm"], bg=C["card"], fg=C["text_3"],
                 justify="center").pack(pady=(14, 28))

        # CTA
        btn = tk.Label(card, text="Get started", font=self.F["sm_b"],
                       bg=C["accent"], fg="#0e0e12", padx=28, pady=10, cursor="hand2")
        btn.pack()
        btn.bind("<Button-1>", lambda e: self.show_question())
        btn.bind("<Enter>", lambda e: btn.config(bg=C["accent_h"]))
        btn.bind("<Leave>", lambda e: btn.config(bg=C["accent"]))

        # Stats row
        st = tk.Frame(card, bg=C["card"])
        st.pack(pady=(28, 0))
        for i, (v, l) in enumerate([("300+", "cars"), ("6", "questions"), ("<1", "minute")]):
            if i:
                tk.Label(st, text="·", font=self.F["sm"],
                         bg=C["card"], fg=C["text_3"]).pack(side="left", padx=14)
            g = tk.Frame(st, bg=C["card"])
            g.pack(side="left")
            tk.Label(g, text=v, font=self.F["stat"], bg=C["card"], fg=C["text"]).pack(side="left")
            tk.Label(g, text=f" {l}", font=self.F["sm"], bg=C["card"], fg=C["text_3"]).pack(side="left")

    # ── QUESTION SCREEN ─────────────────────────────────────────────────

    def show_question(self):
        self._clear()
        q = QUESTIONS[self.cur]
        total = len(QUESTIONS)

        self._topbar(lambda bar: tk.Label(
            bar, text=f"Step {self.cur+1} of {total}",
            font=self.F["xs"], bg=C["panel"], fg=C["text_3"]).pack(side="right"))

        body = tk.Frame(self.frame, bg=C["bg"])
        body.pack(fill="both", expand=True)

        # ── Sidebar ──
        sb = tk.Frame(body, bg=C["panel"], width=SIDEBAR_W)
        sb.pack(side="left", fill="y")
        sb.pack_propagate(False)

        sb_inner = tk.Frame(sb, bg=C["panel"])
        sb_inner.pack(fill="both", padx=20, pady=24)

        tk.Label(sb_inner, text="STEPS", font=self.F["xs"],
                 bg=C["panel"], fg=C["text_3"]).pack(anchor="w", pady=(0, 14))

        for i in range(total):
            sf = tk.Frame(sb_inner, bg=C["panel"])
            sf.pack(fill="x", pady=2)

            if i < self.cur:
                nt, nf, lf, lfont = "✓", C["accent"], C["text_2"], self.F["sm"]
            elif i == self.cur:
                nt, nf, lf, lfont = str(i+1), C["text"], C["text"], self.F["sm_b"]
            else:
                nt, nf, lf, lfont = str(i+1), C["text_3"], C["text_3"], self.F["sm"]

            tk.Label(sf, text=nt, font=self.F["xs_b"], bg=C["panel"],
                     fg=nf, width=3, anchor="w").pack(side="left")
            tk.Label(sf, text=STEP_LABELS[i], font=lfont, bg=C["panel"],
                     fg=lf).pack(side="left")

            # Show saved answer
            key = QUESTIONS[i]["key"]
            if key in self.ans:
                af = tk.Frame(sb_inner, bg=C["panel"])
                af.pack(fill="x")
                tk.Label(af, text=self.ans[key], font=self.F["xs"],
                         bg=C["panel"], fg=C["text_3"]).pack(anchor="w", padx=(24, 0))

        tk.Frame(body, bg=C["border"], width=1).pack(side="left", fill="y")

        # ── Content area ──
        content = tk.Frame(body, bg=C["bg"])
        content.pack(side="left", fill="both", expand=True)

        ci = tk.Frame(content, bg=C["bg"])
        ci.pack(fill="both", expand=True, padx=44, pady=36)

        tk.Label(ci, text=q["title"], font=self.F["h1"],
                 bg=C["bg"], fg=C["text"], anchor="w").pack(anchor="w")
        tk.Label(ci, text=q["sub"], font=self.F["sm"],
                 bg=C["bg"], fg=C["text_3"]).pack(anchor="w", pady=(4, 28))

        # 2-column option grid
        grid = tk.Frame(ci, bg=C["bg"])
        grid.pack(fill="x")
        grid.columnconfigure(0, weight=1, uniform="o")
        grid.columnconfigure(1, weight=1, uniform="o")

        for i, opt in enumerate(q["opts"]):
            self._opt_card(grid, opt, q["key"], i // 2, i % 2)

        # Back
        if self.cur > 0:
            bk = tk.Label(ci, text="← Back", font=self.F["sm"],
                          bg=C["bg"], fg=C["text_3"], cursor="hand2")
            bk.pack(anchor="w", pady=(20, 0))
            bk.bind("<Button-1>", lambda e: self._back())
            bk.bind("<Enter>", lambda e: bk.config(fg=C["text"]))
            bk.bind("<Leave>", lambda e: bk.config(fg=C["text_3"]))

    def _opt_card(self, grid, text, key, row, col):
        def select():
            self.ans[key] = text
            self.cur += 1
            (self.show_question if self.cur < len(QUESTIONS) else self.show_results)()

        outer = tk.Frame(grid, bg=C["card"],
                         highlightbackground=C["border"], highlightthickness=1,
                         cursor="hand2")
        outer.grid(row=row, column=col, padx=4, pady=4, sticky="nsew")

        lbl = tk.Label(outer, text=text, font=self.F["opt"],
                       bg=C["card"], fg=C["text"], padx=18, pady=14,
                       anchor="w", cursor="hand2")
        lbl.pack(fill="both", expand=True)

        def enter(_):
            outer.config(bg=C["card_h"], highlightbackground=C["accent"])
            lbl.config(bg=C["card_h"])

        def leave(_):
            x, y = outer.winfo_pointerxy()
            w = outer.winfo_containing(x, y)
            if w and (w is outer or w is lbl):
                return
            outer.config(bg=C["card"], highlightbackground=C["border"])
            lbl.config(bg=C["card"])

        for w in (outer, lbl):
            w.bind("<Enter>", enter)
            w.bind("<Leave>", leave)
            w.bind("<Button-1>", lambda e: select())

    # ── RESULTS SCREEN ───────────────────────────────────────────────────

    def show_results(self):
        self._clear()
        results = recommend(self.ans, top_n=5)

        def _add_restart(bar):
            rb = tk.Label(bar, text="Start over", font=self.F["xs_b"],
                          bg=C["accent"], fg="#0e0e12", padx=14, pady=5, cursor="hand2")
            rb.pack(side="right")
            rb.bind("<Button-1>", lambda e: self.show_welcome())
            rb.bind("<Enter>", lambda e: rb.config(bg=C["accent_h"]))
            rb.bind("<Leave>", lambda e: rb.config(bg=C["accent"]))

        self._topbar(_add_restart)

        # Header
        hdr = tk.Frame(self.frame, bg=C["bg"])
        hdr.pack(fill="x", padx=44, pady=(24, 0))

        tk.Label(hdr, text="Your matches", font=self.F["h1"],
                 bg=C["bg"], fg=C["text"]).pack(anchor="w")

        # Preference tags
        tags = tk.Frame(hdr, bg=C["bg"])
        tags.pack(anchor="w", pady=(6, 0))
        for v in self.ans.values():
            tk.Label(tags, text=v, font=self.F["xs"],
                     bg=C["card"], fg=C["text_2"], padx=8, pady=3).pack(side="left", padx=(0, 6))

        tk.Frame(hdr, bg=C["border"], height=1).pack(fill="x", pady=(16, 0))

        if not results:
            empty = tk.Frame(self.frame, bg=C["bg"])
            empty.pack(fill="both", expand=True)
            tk.Label(empty, text="No matches found", font=self.F["body_b"],
                     bg=C["bg"], fg=C["text_2"]).pack(pady=(60, 4))
            tk.Label(empty, text="Try broader preferences for more results.",
                     font=self.F["sm"], bg=C["bg"], fg=C["text_3"]).pack()
            return

        # Scrollable results
        sw = tk.Frame(self.frame, bg=C["bg"])
        sw.pack(fill="both", expand=True)

        canvas = tk.Canvas(sw, bg=C["bg"], highlightthickness=0, bd=0)
        vsb = tk.Scrollbar(sw, orient="vertical", command=canvas.yview)
        inner = tk.Frame(canvas, bg=C["bg"])
        inner.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        cw = canvas.create_window((0, 0), window=inner, anchor="nw")
        canvas.configure(yscrollcommand=vsb.set)
        canvas.bind("<Configure>", lambda e: canvas.itemconfig(cw, width=e.width))
        canvas.pack(side="left", fill="both", expand=True)
        vsb.pack(side="right", fill="y")
        canvas.bind_all("<MouseWheel>", lambda e: canvas.yview_scroll(int(-1*(e.delta/120)), "units"))

        for i, car in enumerate(results):
            self._result_card(inner, car, i)

        # Bottom spacer
        tk.Frame(inner, bg=C["bg"], height=20).pack()

    def _result_card(self, parent, car, idx):
        score = car["match_score"]
        sc = C["high"] if score >= 80 else C["mid"] if score >= 60 else C["low"]

        # Outer with colored left bar
        outer = tk.Frame(parent, bg=sc)
        outer.pack(fill="x", padx=44, pady=(10, 0) if idx == 0 else (4, 0))

        inner = tk.Frame(outer, bg=C["card"], padx=20, pady=14)
        inner.pack(fill="both", expand=True, padx=(3, 0))  # 3px left accent bar

        # Row 1: name + year | badge + price
        r1 = tk.Frame(inner, bg=C["card"])
        r1.pack(fill="x")

        tk.Label(r1, text=f"{car['brand']} {car['model']}", font=self.F["body_b"],
                 bg=C["card"], fg=C["text"]).pack(side="left")
        tk.Label(r1, text=str(car["year"]), font=self.F["xs"],
                 bg=C["card"], fg=C["text_3"]).pack(side="left", padx=(8, 0))

        tk.Label(r1, text=f"₹{car['price_inr']:.1f}L", font=self.F["body_b"],
                 bg=C["card"], fg=C["accent"]).pack(side="right")

        badge_bg = C["high_bg"] if score >= 80 else C["mid_bg"] if score >= 60 else C["low_bg"]
        tk.Label(r1, text=f"{score:.0f}%", font=self.F["badge"],
                 bg=badge_bg, fg=sc, padx=8, pady=1).pack(side="right", padx=(0, 12))

        # Row 2: inline specs
        is_ev = car["fuel_type"] == "Electric"
        mu = "km range" if is_ev else "km/l"
        safety = "●" * car["safety_rating"] + "○" * (5 - car["safety_rating"])
        specs = (f"{car['fuel_type']}  ·  {car['transmission']}  ·  {car['body_type']}  ·  "
                 f"{car['mileage_kmpl']} {mu}  ·  {car['seating_capacity']} seats  ·  {safety}")

        tk.Label(inner, text=specs, font=self.F["sm"],
                 bg=C["card"], fg=C["text_2"], anchor="w").pack(anchor="w", pady=(6, 0))

        # Row 3: use case tag
        tk.Label(inner, text=car["use_case"], font=self.F["xs"],
                 bg=C["panel"], fg=C["text_3"], padx=6, pady=1).pack(anchor="w", pady=(6, 0))

    # ── Navigation ───────────────────────────────────────────────────────

    def _back(self):
        if self.cur > 0:
            self.cur -= 1
            self.ans.pop(QUESTIONS[self.cur]["key"], None)
            self.show_question()


if __name__ == "__main__":
    root = tk.Tk()
    AutoMatchApp(root)
    root.mainloop()
