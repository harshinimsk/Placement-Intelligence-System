from tkinter import ttk

# ── Soft Navy / White Theme ───────────────────────────────────────────────
COLORS = {
    "bg":          "#f4f7fb",
    "card":        "#ffffff",
    "card2":       "#eaf0f8",
    "panel":       "#0f2747",
    "fg":          "#17324d",
    "muted":       "#5f7690",
    "primary":     "#274c77",
    "primary_dim": "#1d3b5c",
    "accent":      "#0f2747",
    "success":     "#2e6f95",
    "danger":      "#c15c5c",
    "warning":     "#d19a3d",
    "cyan":        "#5d7fa3",
    "purple":      "#6989b1",
    "border":      "#cfd9e6",
    "glow":        "#4f6f94",
    "input_bg":    "#f8fbff",
    "sidebar":     "#0f2747",
    "info_bg":     "#f7fafe",
}


def apply_theme(root):
    C = COLORS
    root.configure(bg=C["bg"])

    style = ttk.Style(root)
    try:
        style.theme_use("clam")
    except Exception:
        pass

    style.configure("TFrame", background=C["bg"])
    style.configure("Card.TFrame", background=C["card"])

    style.configure("TLabel", background=C["bg"], foreground=C["fg"],
                    font=("Segoe UI", 10))

    style.configure("TLabelframe", background=C["card"],
                    bordercolor=C["border"], lightcolor=C["border"],
                    darkcolor=C["border"])
    style.configure("TLabelframe.Label", background=C["card"],
                    foreground=C["accent"], font=("Segoe UI", 10, "bold"))

    style.configure("TButton", padding=(16, 8), font=("Segoe UI", 10, "bold"),
                    background=C["primary"], foreground="#ffffff",
                    borderwidth=0, focuscolor=C["primary"])
    style.map("TButton",
              background=[("active", "#335d8f"), ("pressed", C["primary_dim"]),
                          ("disabled", "#d6deea")],
              foreground=[("disabled", "#8ea0b5")])

    style.configure("Success.TButton", padding=(16, 8),
                    font=("Segoe UI", 10, "bold"),
                    background=C["success"], foreground="#ffffff", borderwidth=0)
    style.map("Success.TButton",
              background=[("active", "#3c82ac"), ("pressed", "#235a77")])

    style.configure("Danger.TButton", padding=(16, 8),
                    font=("Segoe UI", 10, "bold"),
                    background=C["danger"], foreground="#ffffff", borderwidth=0)
    style.map("Danger.TButton",
              background=[("active", "#d87474"), ("pressed", "#a94c4c")])

    style.configure("Purple.TButton", padding=(16, 8),
                    font=("Segoe UI", 10, "bold"),
                    background=C["cyan"], foreground="#ffffff", borderwidth=0)
    style.map("Purple.TButton",
              background=[("active", "#7697b9"), ("pressed", "#4f6f94")])

    style.configure("TCombobox", fieldbackground=C["input_bg"],
                    background=C["input_bg"], foreground=C["fg"],
                    selectbackground=C["card2"], selectforeground=C["fg"],
                    bordercolor=C["border"], lightcolor=C["border"],
                    darkcolor=C["border"], arrowcolor=C["accent"])
    style.map("TCombobox",
              fieldbackground=[("readonly", C["input_bg"])],
              foreground=[("readonly", C["fg"])])

    style.configure("TEntry", fieldbackground=C["input_bg"], foreground=C["fg"],
                    insertcolor=C["accent"], bordercolor=C["border"],
                    lightcolor=C["border"], darkcolor=C["border"])

    style.configure("TScrollbar", background=C["card2"], troughcolor=C["bg"],
                    bordercolor=C["bg"], arrowcolor=C["muted"])

    style.configure("Treeview",
                    background=C["card"],
                    fieldbackground=C["card"],
                    foreground=C["fg"],
                    rowheight=26,
                    bordercolor=C["border"],
                    font=("Segoe UI", 9))
    style.map("Treeview",
              background=[("selected", C["primary"])],
              foreground=[("selected", "#ffffff")])

    style.configure("Treeview.Heading",
                    background=C["card2"],
                    foreground=C["accent"],
                    relief="flat",
                    font=("Segoe UI", 10, "bold"),
                    bordercolor=C["border"])
    style.map("Treeview.Heading",
              background=[("active", "#dfe8f3")])

    style.configure("TPanedwindow", background=C["bg"])

    return COLORS
