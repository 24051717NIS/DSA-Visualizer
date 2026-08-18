"""
DSA Algorithm Visualizer
-------------------------
Python + Tkinter based visual tool for Sorting & Searching algorithms.

Implemented:
    Sorting  -> Bubble Sort, Selection Sort, Insertion Sort
    Searching-> Linear Search, Binary Search

Run:
    python dsa_visualizer.py
"""

import tkinter as tk
from tkinter import ttk, messagebox
import random

# ----------------------------------------------------------------------
# CONFIG
# ----------------------------------------------------------------------
ARRAY_SIZE_DEFAULT = 30
CANVAS_WIDTH = 900
CANVAS_HEIGHT = 420
MIN_VAL, MAX_VAL = 10, 100

COLOR_DEFAULT = "#4C72B0"     # normal bar
COLOR_COMPARE = "#FFD43B"     # being compared
COLOR_SWAP = "#FF5C5C"        # being swapped / shifted
COLOR_SORTED = "#4CAF50"      # confirmed sorted position
COLOR_FOUND = "#2ECC71"       # search target found
COLOR_PIVOT = "#9B59B6"       # current key / search pointer

TIME_COMPLEXITY = {
    "Bubble Sort":    {"Best": "O(n)",     "Average": "O(n^2)",     "Worst": "O(n^2)",     "Space": "O(1)"},
    "Selection Sort": {"Best": "O(n^2)",   "Average": "O(n^2)",     "Worst": "O(n^2)",     "Space": "O(1)"},
    "Insertion Sort": {"Best": "O(n)",     "Average": "O(n^2)",     "Worst": "O(n^2)",     "Space": "O(1)"},
    "Linear Search":  {"Best": "O(1)",     "Average": "O(n)",       "Worst": "O(n)",       "Space": "O(1)"},
    "Binary Search":  {"Best": "O(1)",     "Average": "O(log n)",   "Worst": "O(log n)",   "Space": "O(1)"},
}

SEARCH_ALGOS = {"Linear Search", "Binary Search"}


# ----------------------------------------------------------------------
# ALGORITHM GENERATORS
# Each generator yields (array_snapshot, color_map, message)
# color_map: {index: color} for bars that need a special color this frame
# ----------------------------------------------------------------------

def bubble_sort_gen(arr):
    n = len(arr)
    for i in range(n):
        swapped = False
        for j in range(n - i - 1):
            yield arr, {j: COLOR_COMPARE, j + 1: COLOR_COMPARE}, f"Comparing index {j} and {j+1}"
            if arr[j] > arr[j + 1]:
                arr[j], arr[j + 1] = arr[j + 1], arr[j]
                swapped = True
                yield arr, {j: COLOR_SWAP, j + 1: COLOR_SWAP}, f"Swapping index {j} and {j+1}"
        yield arr, {n - i - 1: COLOR_SORTED}, f"Index {n-i-1} is now in its sorted position"
        if not swapped:
            break
    yield arr, {i: COLOR_SORTED for i in range(n)}, "Array is sorted!"


def selection_sort_gen(arr):
    n = len(arr)
    for i in range(n):
        min_idx = i
        yield arr, {i: COLOR_PIVOT}, f"Assuming index {i} is the minimum"
        for j in range(i + 1, n):
            yield arr, {min_idx: COLOR_PIVOT, j: COLOR_COMPARE}, f"Comparing index {j} with current minimum {min_idx}"
            if arr[j] < arr[min_idx]:
                min_idx = j
                yield arr, {min_idx: COLOR_PIVOT}, f"New minimum found at index {min_idx}"
        arr[i], arr[min_idx] = arr[min_idx], arr[i]
        yield arr, {i: COLOR_SORTED}, f"Placed correct value at index {i}"
    yield arr, {i: COLOR_SORTED for i in range(n)}, "Array is sorted!"


def insertion_sort_gen(arr):
    n = len(arr)
    for i in range(1, n):
        key = arr[i]
        j = i - 1
        yield arr, {i: COLOR_PIVOT}, f"Picking key = {key} at index {i}"
        while j >= 0 and arr[j] > key:
            arr[j + 1] = arr[j]
            yield arr, {j: COLOR_SWAP, j + 1: COLOR_SWAP}, f"Shifting index {j} to {j+1}"
            j -= 1
        arr[j + 1] = key
        yield arr, {j + 1: COLOR_SORTED}, f"Inserted key at index {j+1}"
    yield arr, {i: COLOR_SORTED for i in range(n)}, "Array is sorted!"


def linear_search_gen(arr, target):
    n = len(arr)
    for i in range(n):
        yield arr, {i: COLOR_COMPARE}, f"Checking index {i} (value={arr[i]})"
        if arr[i] == target:
            yield arr, {i: COLOR_FOUND}, f"Found {target} at index {i}!"
            return
    yield arr, {}, f"{target} not found in the array."


def binary_search_gen(arr, target):
    lo, hi = 0, len(arr) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        colors = {mid: COLOR_PIVOT}
        for k in range(lo, hi + 1):
            colors.setdefault(k, COLOR_COMPARE)
        yield arr, colors, f"Checking mid index {mid} (value={arr[mid]})"
        if arr[mid] == target:
            yield arr, {mid: COLOR_FOUND}, f"Found {target} at index {mid}!"
            return
        elif arr[mid] < target:
            lo = mid + 1
            yield arr, {}, f"{target} > {arr[mid]} -> searching right half"
        else:
            hi = mid - 1
            yield arr, {}, f"{target} < {arr[mid]} -> searching left half"
    yield arr, {}, f"{target} not found in the array."


ALGORITHMS = {
    "Bubble Sort": bubble_sort_gen,
    "Selection Sort": selection_sort_gen,
    "Insertion Sort": insertion_sort_gen,
    "Linear Search": linear_search_gen,
    "Binary Search": binary_search_gen,
}


# ----------------------------------------------------------------------
# MAIN APPLICATION
# ----------------------------------------------------------------------
class DSAVisualizer(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("DSA Algorithm Visualizer")
        self.geometry("980x680")
        self.configure(bg="#1e1e2e")
        self.resizable(False, False)

        self.array = []
        self.gen = None
        self.running = False
        self.array_size = ARRAY_SIZE_DEFAULT
        self.delay_ms = tk.IntVar(value=120)
        self.complexity_var = tk.StringVar()

        self._build_header()
        self._build_controls()
        self._build_canvas()
        self._build_footer()

        self.generate_array()

    # ---------------- UI BUILD ----------------
    def _build_header(self):
        title = tk.Label(
            self, text="DSA ALGORITHM VISUALIZER",
            font=("Segoe UI", 20, "bold"), fg="#f5f5f5", bg="#1e1e2e"
        )
        title.pack(pady=(15, 5))

    def _build_controls(self):
        frame = tk.Frame(self, bg="#1e1e2e")
        frame.pack(pady=5)

        tk.Label(frame, text="Algorithm:", font=("Segoe UI", 11),
                  fg="#f5f5f5", bg="#1e1e2e").grid(row=0, column=0, padx=5)

        self.algo_var = tk.StringVar(value="Bubble Sort")
        self.algo_menu = ttk.Combobox(
            frame, textvariable=self.algo_var, values=list(ALGORITHMS.keys()),
            state="readonly", width=18, font=("Segoe UI", 10)
        )
        self.algo_menu.grid(row=0, column=1, padx=5)
        self.algo_menu.bind("<<ComboboxSelected>>", self.on_algo_change)

        self.search_label = tk.Label(frame, text="Search Value:", font=("Segoe UI", 11),
                                      fg="#f5f5f5", bg="#1e1e2e")
        self.search_entry = tk.Entry(frame, width=8, font=("Segoe UI", 10))

        tk.Label(frame, text="Speed:", font=("Segoe UI", 11),
                  fg="#f5f5f5", bg="#1e1e2e").grid(row=0, column=4, padx=(20, 5))
        speed_scale = tk.Scale(
            frame, from_=300, to=10, orient="horizontal", variable=self.delay_ms,
            showvalue=False, length=120, bg="#1e1e2e", fg="#f5f5f5",
            troughcolor="#3a3a55", highlightthickness=0
        )
        speed_scale.grid(row=0, column=5, padx=5)

        tk.Label(frame, text="Array Size:", font=("Segoe UI", 11),
                  fg="#f5f5f5", bg="#1e1e2e").grid(row=0, column=6, padx=(20, 5))
        self.size_var = tk.IntVar(value=ARRAY_SIZE_DEFAULT)
        size_scale = tk.Scale(
            frame, from_=5, to=60, orient="horizontal", variable=self.size_var,
            showvalue=True, length=120, bg="#1e1e2e", fg="#f5f5f5",
            troughcolor="#3a3a55", highlightthickness=0,
            command=lambda e: self.generate_array()
        )
        size_scale.grid(row=0, column=7, padx=5)

        btn_frame = tk.Frame(self, bg="#1e1e2e")
        btn_frame.pack(pady=8)

        self.start_btn = tk.Button(
            btn_frame, text="▶ START", font=("Segoe UI", 11, "bold"),
            bg="#4CAF50", fg="white", width=12, relief="flat",
            command=self.start_animation
        )
        self.start_btn.grid(row=0, column=0, padx=8)

        self.reset_btn = tk.Button(
            btn_frame, text="⟲ RESET", font=("Segoe UI", 11, "bold"),
            bg="#FF5C5C", fg="white", width=12, relief="flat",
            command=self.reset
        )
        self.reset_btn.grid(row=0, column=1, padx=8)

        self.on_algo_change()

    def _build_canvas(self):
        self.canvas = tk.Canvas(
            self, width=CANVAS_WIDTH, height=CANVAS_HEIGHT,
            bg="#282a3a", highlightthickness=0
        )
        self.canvas.pack(pady=10)

        self.status_var = tk.StringVar(value="Ready.")
        tk.Label(
            self, textvariable=self.status_var, font=("Segoe UI", 10, "italic"),
            fg="#cfcfe0", bg="#1e1e2e"
        ).pack()

    def _build_footer(self):
        
        tk.Label(
            self, textvariable=self.complexity_var, font=("Consolas", 11),
            fg="#8be9fd", bg="#1e1e2e", justify="left"
        ).pack(pady=(10, 15))
        self.update_complexity_label()

    # ---------------- LOGIC ----------------
    def on_algo_change(self, event=None):
        algo = self.algo_var.get()
        if algo in SEARCH_ALGOS:
            self.search_label.grid(row=0, column=2, padx=(20, 5))
            self.search_entry.grid(row=0, column=3, padx=5)
        else:
            self.search_label.grid_forget()
            self.search_entry.grid_forget()
        self.update_complexity_label()

    def update_complexity_label(self):
        algo = self.algo_var.get()
        c = TIME_COMPLEXITY[algo]
        self.complexity_var.set(
            f"[{algo}]   Best: {c['Best']}   |   Average: {c['Average']}   |   "
            f"Worst: {c['Worst']}   |   Space: {c['Space']}"
        )

    def generate_array(self):
        if self.running:
            return
        size = self.size_var.get()
        self.array = [random.randint(MIN_VAL, MAX_VAL) for _ in range(size)]
        self.draw_bars(self.array, {})
        self.status_var.set("New array generated. Ready.")

    def reset(self):
        self.running = False
        self.gen = None
        self.start_btn.config(state="normal")
        self.generate_array()

    def draw_bars(self, arr, color_map, message=None):
        self.canvas.delete("all")
        n = len(arr)
        if n == 0:
            return
        gap = 2
        bar_width = max((CANVAS_WIDTH - gap * (n + 1)) / n, 2)
        max_val = max(arr) if arr else 1

        x = gap
        for i, val in enumerate(arr):
            bar_height = (val / max_val) * (CANVAS_HEIGHT - 40)
            y0 = CANVAS_HEIGHT - bar_height
            y1 = CANVAS_HEIGHT
            color = color_map.get(i, COLOR_DEFAULT)
            self.canvas.create_rectangle(x, y0, x + bar_width, y1, fill=color, outline="")
            if bar_width > 18:
                self.canvas.create_text(
                    x + bar_width / 2, y0 - 10, text=str(val),
                    fill="#f5f5f5", font=("Segoe UI", 8)
                )
            x += bar_width + gap

        if message:
            self.status_var.set(message)

    def start_animation(self):
        if self.running:
            return
        algo = self.algo_var.get()

        if algo in SEARCH_ALGOS:
            raw = self.search_entry.get().strip()
            if not raw.lstrip("-").isdigit():
                messagebox.showwarning("Input needed", "Please enter a numeric search value.")
                return
            target = int(raw)

            if algo == "Binary Search":
                # Binary search needs a sorted array; sort it first (visually simple, instant)
                self.array.sort()
                self.draw_bars(self.array, {})
                self.status_var.set("Array sorted first (required for Binary Search). Starting search...")

            self.gen = ALGORITHMS[algo](self.array[:], target)
        else:
            self.gen = ALGORITHMS[algo](self.array[:])

        self.running = True
        self.start_btn.config(state="disabled")
        self.reset_btn.config(state="normal")
        self.step()

    def step(self):
        if not self.running:
            return
        try:
            arr, color_map, message = next(self.gen)
            self.array = arr
            self.draw_bars(arr, color_map, message)
            self.after(self.delay_ms.get(), self.step)
        except StopIteration:
            self.running = False
            self.start_btn.config(state="normal")
            self.status_var.set(self.status_var.get() + "  ✔ Done.")


if __name__ == "__main__":
    app = DSAVisualizer()
    app.mainloop()