from tkinter import ttk


def apply_dark_theme(root):
    # Simple dark theme using ttk styles (no external frameworks)

    bg = "#1e1e1e"
    panel = "#252526"
    fg = "#e6e6e6"
    muted = "#b8b8b8"
    accent = "#3a86ff"

    root.configure(bg=bg)

    style = ttk.Style(root)
    try:
        style.theme_use("clam")
    except Exception:
        pass

    style.configure("TFrame", background=bg)
    style.configure("TLabel", background=bg, foreground=fg, font=("Segoe UI", 10))
    style.configure("Title.TLabel", background=bg, foreground=fg, font=("Segoe UI", 18, "bold"))
    style.configure("SubTitle.TLabel", background=bg, foreground=muted, font=("Segoe UI", 10))

    style.configure("TLabelframe", background=bg, foreground=fg)
    style.configure("TLabelframe.Label", background=bg, foreground=fg, font=("Segoe UI", 10, "bold"))

    style.configure("TButton", padding=(10, 6), background=panel, foreground=fg)
    style.map("TButton",
              background=[("active", "#2d2d2d"), ("pressed", "#333333")],
              foreground=[("disabled", "#777777")])

    style.configure("TNotebook", background=bg, borderwidth=0)
    style.configure("TNotebook.Tab", background=panel, foreground=fg, padding=(12, 6))
    style.map("TNotebook.Tab",
              background=[("selected", "#333333"), ("active", "#2d2d2d")],
              foreground=[("selected", accent)])

    style.configure("Treeview",
                    background=panel,
                    fieldbackground=panel,
                    foreground=fg,
                    rowheight=24,
                    bordercolor=bg,
                    lightcolor=bg,
                    darkcolor=bg)

    style.map("Treeview",
              background=[("selected", "#2a5ea8")],
              foreground=[("selected", "#ffffff")])

    style.configure("Treeview.Heading",
                    background="#2b2b2b",
                    foreground=fg,
                    relief="flat",
                    font=("Segoe UI", 10, "bold"))

    style.map("Treeview.Heading",
              background=[("active", "#3a3a3a")])

    return {"bg": bg, "panel": panel, "fg": fg, "muted": muted, "accent": accent}
