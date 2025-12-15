import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import cv2
import numpy as np
from PIL import Image, ImageTk

# --- detection primitives ---
KERNELS = {
    "Horizontal kernel": np.array([[-1, -1, -1], [2, 2, 2], [-1, -1, -1]]),
    "Vertical kernel":   np.array([[-1, 2, -1], [-1, 2, -1], [-1, 2, -1]]),
    "Outline kernel":    np.array([[-1, -1, -1], [-1, 8, -1], [-1, -1, -1]]),
    "Emboss kernel":     np.array([[-2, -1, 0], [-1, 1, 1], [0, 1, 2]]),
}

METHOD_OPTIONS = {
    "Edge Detection with kernel": list(KERNELS.keys()),
    "Gaussian based edge detection": ["Canny", "Laplacian of Gaussian"],
    "Gradient based edge detection": ["Sobel", "Prewitt", "Roberts"],
}

def apply_detection(gray, family, method):
    if family == "Edge Detection with kernel":
        kernel = KERNELS[method]
        return cv2.filter2D(gray, -1, kernel)
    if family == "Gaussian based edge detection":
        if method == "Canny":
            return cv2.Canny(gray, 100, 200)
        blurred = cv2.GaussianBlur(gray, (3, 3), 0)
        lap = cv2.Laplacian(blurred, cv2.CV_64F)
        return np.uint8(np.absolute(lap))
    if family == "Gradient based edge detection":
        if method == "Sobel":
            sx = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=3)
            sy = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=3)
            mag = cv2.magnitude(sx, sy)
            return np.uint8(mag)
        if method == "Prewitt":
            kx = np.array([[-1, 0, 1], [-1, 0, 1], [-1, 0, 1]])
            ky = np.array([[-1, -1, -1], [0, 0, 0], [1, 1, 1]])
            px = cv2.filter2D(gray, -1, kx)
            py = cv2.filter2D(gray, -1, ky)
            mag = cv2.magnitude(px, py)
            return np.uint8(mag)
        if method == "Roberts":
            kx = np.array([[1, 0], [0, -1]])
            ky = np.array([[0, 1], [-1, 0]])
            rx = cv2.filter2D(gray, -1, kx)
            ry = cv2.filter2D(gray, -1, ky)
            mag = cv2.magnitude(rx, ry)
            return np.uint8(mag)
    raise ValueError("Unknown method")

def start_main_window():
    """Create and run the main edge detection window."""
    window = tk.Tk()
    window.configure(bg="#000000")
    window.title("Edge Detection Playground")
    window.geometry("960x640")
    window.minsize(900, 580)

    # Style tweaks for a cleaner look
    style = ttk.Style()
    try:
        style.theme_use("clam")
    except tk.TclError:
        pass
    style.configure("TFrame", background="#000000")
    style.configure("TLabel", font=("Segoe UI", 11), background="#000000", foreground="#FFFFFF")
    style.configure("Header.TLabel", font=("Segoe UI", 14, "bold"), background="#000000", foreground="#FFFFFF")
    style.configure("TButton", padding=6)
    style.configure("Primary.TButton", padding=8, font=("Segoe UI", 11, "bold"))
    # Card styles: dark panels with white border, selected in purple
    style.configure(
        "Card.TFrame",
        background="#111827",
        bordercolor="#FFFFFF",
        borderwidth=1,
        relief="solid",
    )
    style.configure(
        "CardSelected.TFrame",
        background="#5B21B6",
        bordercolor="#FFFFFF",
        borderwidth=1,
        relief="solid",
    )
    style.configure(
        "CardTitle.TLabel",
        font=("Segoe UI", 13, "bold"),
        foreground="#FFFFFF",
        background="#111827",
    )
    style.configure(
        "CardTitleSelected.TLabel",
        font=("Segoe UI", 13, "bold"),
        foreground="#FFFFFF",
        background="#5B21B6",
    )
    style.configure(
        "CardBody.TLabel",
        font=("Segoe UI", 10),
        foreground="#E5E7EB",
        background="#111827",
    )
    style.configure(
        "CardBodySelected.TLabel",
        font=("Segoe UI", 10),
        foreground="#E5E7EB",
        background="#5B21B6",
    )

    selected_family = tk.StringVar()
    selected_method = tk.StringVar()
    selected_path = tk.StringVar()
    status_text = tk.StringVar(value="Pick a detection family to begin.")

    selection_frame = ttk.Frame(window, padding=30)
    method_frame = ttk.Frame(window, padding=20)
    preview_frame = ttk.Frame(method_frame)
    preview_label = ttk.Label(preview_frame)
    orig_preview_label = ttk.Label(preview_frame)

    family_cards = {}
    method_cards = {}

    def highlight_card(card_dict, key):
        for name, widgets in card_dict.items():
            frame, title_lbl, body_lbl = widgets
            if name == key:
                frame.configure(style="CardSelected.TFrame")
                title_lbl.configure(style="CardTitleSelected.TLabel")
                body_lbl.configure(style="CardBodySelected.TLabel")
            else:
                frame.configure(style="Card.TFrame")
                title_lbl.configure(style="CardTitle.TLabel")
                body_lbl.configure(style="CardBody.TLabel")

    def go_next():
        family = selected_family.get()
        if not family:
            messagebox.showwarning("Pick a method", "Please pick a detection family first.")
            return
        # default to first method for that family
        methods = METHOD_OPTIONS[family]
        selected_method.set(methods[0])
        selection_frame.pack_forget()
        method_frame.pack(fill="both", expand=True)
        status_text.set("Choose a specific operator and an image to run detection.")

    def go_back():
        method_frame.pack_forget()
        selection_frame.pack(fill="both", expand=True)
        status_text.set("Pick a detection family to begin.")

    def choose_file():
        path = filedialog.askopenfilename(
            title="Select an image",
            filetypes=[("Images", "*.png *.jpg *.jpeg *.bmp *.tif *.tiff"), ("All files", "*.*")]
        )
        if path:
            selected_path.set(path)
            file_label.config(text=path)
            status_text.set(f"Selected file: {path}")

    def run_detection():
        path = selected_path.get()
        family = selected_family.get()
        method = selected_method.get()
        if not path:
            messagebox.showwarning("No image", "Please choose an image file.")
            return
        try:
            gray = cv2.imread(path, cv2.IMREAD_GRAYSCALE)
            if gray is None:
                raise ValueError("Could not read the image")
            result = apply_detection(gray, family, method)
        except Exception as exc:
            messagebox.showerror("Error", f"Failed to process image:\n{exc}")
            return

        # show previews in Tk with size capped to avoid oversized images
        h, w = gray.shape[:2]
        max_w = 380
        scale = min(1.0, max_w / max(w, 1))
        new_size = (max(int(w * scale), 1), max(int(h * scale), 1))

        resized_orig = cv2.resize(gray, new_size)
        resized_result = cv2.resize(result, new_size)

        orig_rgb = cv2.cvtColor(resized_orig, cv2.COLOR_GRAY2RGB)
        result_rgb = cv2.cvtColor(resized_result, cv2.COLOR_GRAY2RGB)

        orig_photo = ImageTk.PhotoImage(Image.fromarray(orig_rgb))
        result_photo = ImageTk.PhotoImage(Image.fromarray(result_rgb))

        orig_preview_label.config(image=orig_photo, text="")
        orig_preview_label.image = orig_photo
        preview_label.config(image=result_photo, text="")
        preview_label.image = result_photo
        status_text.set(f"Done: {family} → {method}")

    # Frame 1: choose family (card layout like inspiration)
    header = ttk.Label(selection_frame, text="Select your Edge Detection Type", style="Header.TLabel")
    header.pack(pady=(0, 20))

    cards_container = ttk.Frame(selection_frame)
    cards_container.pack()

    descriptions = {
        "Edge Detection with kernel": "Use simple 3x3 kernels for vertical, horizontal,\noutline and emboss style edges.",
        "Gaussian based edge detection": "Apply Canny and Laplacian of Gaussian\nwith built‑in smoothing.",
        "Gradient based edge detection": "Use Sobel, Prewitt and Roberts operators\nfor gradient‑based edges.",
    }

    for idx, family_name in enumerate(METHOD_OPTIONS.keys()):
        card = ttk.Frame(cards_container, style="Card.TFrame", padding=20)
        card.grid(row=0, column=idx, padx=35, ipadx=30, ipady=30,pady=35)

        title_lbl = ttk.Label(card, text=family_name, style="CardTitle.TLabel", anchor="center")
        title_lbl.pack(pady=(0, 8))

        body_lbl = ttk.Label(
            card,
            text=descriptions.get(family_name, ""),
            style="CardBody.TLabel",
            justify="center"
        )
        body_lbl.pack()

        def make_on_click(name=family_name):
            def _on_click(event=None):
                selected_family.set(name)
                highlight_card(family_cards, name)
            return _on_click

        card.bind("<Button-1>", make_on_click())
        title_lbl.bind("<Button-1>", make_on_click())
        body_lbl.bind("<Button-1>", make_on_click())

        family_cards[family_name] = (card, title_lbl, body_lbl)

    ttk.Button(selection_frame, text="Next", style="Primary.TButton", command=go_next).pack(pady=24)
    selection_frame.pack(fill="both", expand=True)

    # Frame 2: choose method + file (cards for operators, controls on left)
    controls = ttk.Frame(method_frame)
    ttk.Button(controls, text="Back", command=go_back).grid(row=0, column=0, sticky="w")
    ttk.Label(controls, text="Select operator", style="Header.TLabel").grid(row=1, column=0, sticky="w", pady=(10, 6))

    # container for operator cards
    operators_container = ttk.Frame(method_frame)
    operators_container.pack(side="top", pady=(60, 0), expand=True)

    def rebuild_method_cards():
        """Rebuild operator cards when family changes."""
        # clear previous
        for child in operators_container.winfo_children():
            child.destroy()
        method_cards.clear()

        family = selected_family.get()
        if not family:
            return
        methods = METHOD_OPTIONS[family]

        for idx, method_name in enumerate(methods):
            mcard = ttk.Frame(operators_container, style="Card.TFrame", padding=16)
            mcard.grid(row=0, column=idx, padx=15, ipadx=10, ipady=6)

            mtitle = ttk.Label(mcard, text=method_name, style="CardTitle.TLabel", anchor="center")
            mtitle.pack(pady=(0, 6))

            mbody = ttk.Label(
                mcard,
                text="Click to select this operator",
                style="CardBody.TLabel",
                justify="center",
            )
            mbody.pack()

            def make_on_click(name=method_name):
                def _on_click(event=None):
                    selected_method.set(name)
                    highlight_card(method_cards, name)
                return _on_click

            mcard.bind("<Button-1>", make_on_click())
            mtitle.bind("<Button-1>", make_on_click())
            mbody.bind("<Button-1>", make_on_click())

            method_cards[method_name] = (mcard, mtitle, mbody)

    # call after Next is clicked
    def go_next_with_cards():
        go_next()
        rebuild_method_cards()

    # replace Next button command to use cards rebuild
    for child in selection_frame.winfo_children():
        if isinstance(child, ttk.Button) and child["text"] == "Next":
            child.configure(command=go_next_with_cards)

    ttk.Button(controls, text="Choose image…", command=choose_file).grid(row=2, column=0, sticky="w", pady=(20, 0))
    file_label = ttk.Label(controls, text="No file selected", wraplength=360)
    file_label.grid(row=3, column=0, sticky="w", pady=(4, 12))
    ttk.Button(controls, text="Run edge detection", style="Primary.TButton", command=run_detection).grid(row=4, column=0, sticky="w", pady=(10, 0))
    controls.columnconfigure(0, weight=1)
    controls.pack(side="left", fill="y", padx=(0, 18))

    # previews side-by-side
    ttk.Label(preview_frame, text="Original", style="Header.TLabel").pack()
    orig_preview_label.pack(pady=(4, 12))
    ttk.Separator(preview_frame, orient="horizontal").pack(fill="x", padx=10, pady=6)
    ttk.Label(preview_frame, text="Processed", style="Header.TLabel").pack()
    preview_label.pack(pady=(4, 12))
    preview_frame.pack(side="left", fill="both", expand=True)

    # status bar
    status_bar = ttk.Label(window, textvariable=status_text, anchor="w", padding=(10, 6))
    status_bar.pack(side="bottom", fill="x")

    window.mainloop()


if __name__ == "__main__":
    start_main_window()