"""Colors that config.toml cannot express: card fills and rank accents."""

THEMES = {
    "light": {
        "page": "#f6fbf8",
        "card": "#ffffff",
        "table_header": "#e9f4ed",
        "border": "#c2d6ca",
        "text": "#0b0d0c",
        "text_secondary": "#424845",
        "ranks": ("#00663a", "#00894a", "#12a862"),
        "top_card_fill": "#ffffff",
        "top_card_border": "#00663a",
    },
    "dark": {
        "page": "#0a0b0b",
        "card": "#191b1b",
        "table_header": "#262929",
        "border": "#3d4240",
        "text": "#f5f7f6",
        "text_secondary": "#adb4b1",
        "ranks": ("#2eff94", "#12c96f", "#0b9152"),
        "top_card_fill": "#0c4027",
        "top_card_border": "#2eff94",
    },
}
