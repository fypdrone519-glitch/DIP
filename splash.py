import tkinter as tk
from tkinter import ttk

from PIL import Image, ImageTk


WINDOW_WIDTH = 900
WINDOW_HEIGHT = 500
BG_COLOR = "#000000"
TEXT_COLOR = "#ffffff"
IMAGE_PATH = "/Users/fawadnaveed/Desktop/University/DIP_project/EdgeDetection-DigitalImageProcessing/welcome_screen.jpg"


def center_window(window, width, height):
    window.update_idletasks()
    screen_w = window.winfo_screenwidth()
    screen_h = window.winfo_screenheight()
    x = int((screen_w - width) / 2)
    y = int((screen_h - height) / 2)
    window.geometry(f"{width}x{height}+{x}+{y}")


def main():
    root = tk.Tk()
    root.title("Digital Image Processing - Loading")
    root.configure(background=BG_COLOR)
    root.resizable(False, False)
    center_window(root, WINDOW_WIDTH, WINDOW_HEIGHT)

    # Top title
    title_label = ttk.Label(
        root,
        text="Digital Image Processing",
        font=("Segoe UI", 18, "bold"),
        foreground=TEXT_COLOR,
        background=BG_COLOR,
    )
    title_label.pack(pady=(24, 12))

    # Image area
    image_frame = ttk.Frame(root)
    image_frame.pack(expand=True)

    try:
        img = Image.open(IMAGE_PATH)
        # Scale image to fit nicely in the splash
        img.thumbnail((WINDOW_WIDTH - 200, WINDOW_HEIGHT - 220))
        photo = ImageTk.PhotoImage(img)

        image_label = ttk.Label(image_frame, image=photo, background=BG_COLOR)
        image_label.image = photo  # keep reference
        image_label.pack()
    except Exception:
        fallback = ttk.Label(
            image_frame,
            text="Welcome to the Edge Detection App",
            font=("Segoe UI", 14),
            foreground=TEXT_COLOR,
            background=BG_COLOR,
        )
        fallback.pack()

    # Progress text + bar
    progress_text = ttk.Label(
        root,
        text="Loading…",
        font=("Segoe UI", 12),
        foreground=TEXT_COLOR,
        background=BG_COLOR,
    )
    progress_text.pack(pady=(8, 4))

    style = ttk.Style()
    try:
        style.theme_use("clam")
    except tk.TclError:
        pass
    style.configure(
        "Splash.Horizontal.TProgressbar",
        troughcolor="#1E443D",
        background="#108cff",
        bordercolor="#1E443D",
        lightcolor="#108cff",
        darkcolor="#108cff",
    )

    progress_var = tk.IntVar(value=0)
    progress = ttk.Progressbar(
        root,
        orient="horizontal",
        length=400,
        mode="determinate",
        style="Splash.Horizontal.TProgressbar",
        maximum=100,
        variable=progress_var,
    )
    progress.pack(pady=(0, 24))

    def step_progress():
        value = progress_var.get()
        if value < 100:
            progress_var.set(value + 2)
            root.after(40, step_progress)
        else:
            progress_text.config(text="Ready!")
            # After a short delay, close splash and open the main app
            def launch_main():
                root.destroy()
                import tk_edge

                tk_edge.start_main_window()

            root.after(600, launch_main)

    root.after(200, step_progress)
    root.mainloop()


if __name__ == "__main__":
    main()