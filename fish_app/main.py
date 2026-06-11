"""Procedural fish generator app.

Left: live fish canvas. Right: scrollable control panel generated from
`FishParams` field metadata — presets, a randomize button, and grouped
sliders/option selectors. Any control change rebuilds the fish immediately.

Run from inside fish_app/:  ../.venv/bin/python main.py
"""

import pygame

import renderer
import ui
from colors import CANVAS_BG
from fish_model import build_fish, layout_fish
from fish_params import FishParams
from presets import PRESETS

WINDOW_SIZE = (1280, 800)
PANEL_WIDTH = 470
CANVAS_RECT = (20, 20, WINDOW_SIZE[0] - PANEL_WIDTH - 40, WINDOW_SIZE[1] - 40)
WIDGET_WIDTH = PANEL_WIDTH - 2 * ui.ScrollablePanel.MARGIN - 18
DEFAULT_PRESET = "Perch"


def build_panel(params: FishParams, state: dict) -> ui.ScrollablePanel:
    """Creates the control panel and binds every widget to `params`."""
    panel = ui.ScrollablePanel((WINDOW_SIZE[0] - PANEL_WIDTH, 0,
                                PANEL_WIDTH, WINDOW_SIZE[1]))
    value_widgets = {}

    def mark_dirty():
        state["dirty"] = True

    def sync_widgets():
        for name, widget in value_widgets.items():
            widget.set_value(getattr(params, name))

    def apply_preset(name):
        params.apply(PRESETS[name])
        sync_widgets()
        mark_dirty()

    def randomize():
        params.randomize()
        sync_widgets()
        mark_dirty()

    panel.add(ui.UI_SectionHeader("Presets", width=WIDGET_WIDTH))
    panel.add(ui.UI_OptionSelector("Preset", list(PRESETS.keys()), DEFAULT_PRESET,
                                   width=WIDGET_WIDTH, on_change=apply_preset))
    panel.add(ui.UI_Button("Randomize", randomize, width=WIDGET_WIDTH))

    def on_change(name, value):
        setattr(params, name, value)
        mark_dirty()

    group = None
    for field in FishParams.ui_fields():
        meta = field.metadata
        if meta["group"] != group:
            group = meta["group"]
            panel.add(ui.UI_SectionHeader(group, width=WIDGET_WIDTH))
        if meta["kind"] == "slider":
            widget = ui.UI_Slider(
                meta["label"], meta["min"], meta["max"], getattr(params, field.name),
                width=WIDGET_WIDTH,
                on_change=lambda value, name=field.name: on_change(name, value))
        else:
            widget = ui.UI_OptionSelector(
                meta["label"], list(meta["options"]), getattr(params, field.name),
                width=WIDGET_WIDTH,
                on_change=lambda value, name=field.name: on_change(name, value))
        value_widgets[field.name] = widget
        panel.add(widget)

    return panel


def main() -> None:
    pygame.init()
    screen = pygame.display.set_mode(WINDOW_SIZE)
    pygame.display.set_caption("Procedural Fish Generator")
    clock = pygame.time.Clock()

    params = FishParams()
    params.apply(PRESETS[DEFAULT_PRESET])
    state = {"dirty": True}
    fish = None
    panel = build_panel(params, state)

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            panel.handle_event(event)

        if state["dirty"]:
            origin, scale = layout_fish(params, CANVAS_RECT)
            fish = build_fish(params, origin, scale)
            state["dirty"] = False

        screen.fill(CANVAS_BG)
        for obj, kwargs in fish.render_list:
            renderer.draw(screen, obj, **kwargs)
        panel.draw(screen)
        pygame.display.flip()
        clock.tick(60)

    pygame.quit()


if __name__ == "__main__":
    main()
