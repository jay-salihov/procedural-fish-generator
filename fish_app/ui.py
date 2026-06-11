"""Minimal pygame UI widgets: sliders, option selectors, buttons, section
headers, and a scrollable panel that lays them out vertically.

Widgets expose `position` (set by their container), `height`, `width`,
`handle_event(event)` (with panel-local mouse coordinates), and
`draw(surface)`. Value widgets fire `on_change(value)` and support
`set_value()` so the app can sync them to external state (e.g. presets).
"""

from typing import Callable, List, Optional, Sequence, Tuple

import pygame

from colors import WHITE, GRAY, BLUE, BLACK, PANEL_BG, PANEL_BORDER, TEXT_COLOR, ACCENT

_FONTS = {}


def get_font(size: int = 15, bold: bool = False) -> "pygame.font.Font":
    """Returns a cached font, initializing pygame.font on first use."""
    key = (size, bold)
    if key not in _FONTS:
        if not pygame.font.get_init():
            pygame.font.init()
        _FONTS[key] = pygame.font.SysFont("Arial", size, bold=bold)
    return _FONTS[key]


class UI_Slider:
    """A horizontal slider with a label row above the track."""

    def __init__(self, name: str, min_value: float = -1, max_value: float = 1,
                 current_value: float = 0, width: int = 200,
                 on_change: Optional[Callable[[float], None]] = None):
        self.name = name
        self.min_value = min_value
        self.max_value = max_value
        self.current_value = current_value
        self.width = width
        self.height = 42
        self.track_y = 30  # track offset inside the widget
        self.knob_radius = 8
        self.dragging = False
        self.on_change = on_change
        self.position = (0, 0)  # set by the container

    def get_value(self) -> float:
        return self.current_value

    def set_value(self, value: float) -> None:
        self.current_value = min(max(value, self.min_value), self.max_value)

    def _value_from_x(self, mouse_x: int) -> float:
        rel_x = max(0, min(mouse_x - self.position[0], self.width))
        return self.min_value + (rel_x / self.width) * (self.max_value - self.min_value)

    def _knob_pos(self) -> Tuple[int, int]:
        span = self.max_value - self.min_value
        rel = (self.current_value - self.min_value) / span if span else 0
        return (int(self.position[0] + rel * self.width),
                self.position[1] + self.track_y)

    def _on_track(self, pos: Tuple[int, int]) -> bool:
        x, y = self.position
        return (x - self.knob_radius <= pos[0] <= x + self.width + self.knob_radius
                and abs(pos[1] - (y + self.track_y)) <= self.knob_radius + 4)

    def handle_event(self, event) -> None:
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self._on_track(event.pos):
                self.dragging = True
                self._drag_to(event.pos[0])
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            self.dragging = False
        elif event.type == pygame.MOUSEMOTION and self.dragging:
            self._drag_to(event.pos[0])

    def _drag_to(self, mouse_x: int) -> None:
        new_value = self._value_from_x(mouse_x)
        if new_value != self.current_value:
            self.current_value = new_value
            if self.on_change:
                self.on_change(new_value)

    def draw(self, screen) -> None:
        x, y = self.position
        font = get_font()
        screen.blit(font.render(self.name, True, TEXT_COLOR), (x, y + 4))
        value_text = font.render(f"{self.current_value:.2f}", True, GRAY)
        screen.blit(value_text, (x + self.width - value_text.get_width(), y + 4))
        track_y = y + self.track_y
        pygame.draw.line(screen, PANEL_BORDER, (x, track_y), (x + self.width, track_y), 4)
        knob = self._knob_pos()
        pygame.draw.line(screen, ACCENT, (x, track_y), knob, 4)
        pygame.draw.circle(screen, ACCENT, knob, self.knob_radius)


class UI_OptionSelector:
    """A `< value >` cycle selector with a label row above it."""

    ARROW_W = 26

    def __init__(self, name: str, options: Sequence[str], current_value: Optional[str] = None,
                 width: int = 200, on_change: Optional[Callable[[str], None]] = None):
        if not options:
            raise ValueError("options must be a non-empty sequence")
        self.name = name
        self.options = list(options)
        self.index = self.options.index(current_value) if current_value in self.options else 0
        self.width = width
        self.height = 46
        self.row_y = 20  # selector row offset inside the widget
        self.row_h = 24
        self.on_change = on_change
        self.position = (0, 0)

    def get_value(self) -> str:
        return self.options[self.index]

    def set_value(self, value: str) -> None:
        if value in self.options:
            self.index = self.options.index(value)

    def _arrow_rects(self) -> Tuple[pygame.Rect, pygame.Rect]:
        x, y = self.position
        row_y = y + self.row_y
        left = pygame.Rect(x, row_y, self.ARROW_W, self.row_h)
        right = pygame.Rect(x + self.width - self.ARROW_W, row_y, self.ARROW_W, self.row_h)
        return left, right

    def _cycle(self, step: int) -> None:
        self.index = (self.index + step) % len(self.options)
        if self.on_change:
            self.on_change(self.get_value())

    def handle_event(self, event) -> None:
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            left, right = self._arrow_rects()
            if left.collidepoint(event.pos):
                self._cycle(-1)
            elif right.collidepoint(event.pos):
                self._cycle(1)

    def draw(self, screen) -> None:
        x, y = self.position
        font = get_font()
        screen.blit(font.render(self.name, True, TEXT_COLOR), (x, y))
        left, right = self._arrow_rects()
        for rect, glyph in ((left, "<"), (right, ">")):
            pygame.draw.rect(screen, ACCENT, rect, border_radius=4)
            text = get_font(15, bold=True).render(glyph, True, WHITE)
            screen.blit(text, text.get_rect(center=rect.center))
        value_text = font.render(self.get_value(), True, TEXT_COLOR)
        row_rect = pygame.Rect(x + self.ARROW_W, y + self.row_y,
                               self.width - 2 * self.ARROW_W, self.row_h)
        screen.blit(value_text, value_text.get_rect(center=row_rect.center))


class UI_Button:
    """A clickable button executing a callback."""

    def __init__(self, text: str, action: Callable[[], None],
                 width: int = 200, height: int = 28):
        self.text = text
        self.action = action
        self.width = width
        self.height = height
        self.position = (0, 0)

    def handle_event(self, event) -> None:
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            x, y = self.position
            if x <= event.pos[0] <= x + self.width and y <= event.pos[1] <= y + self.height:
                self.action()

    def draw(self, screen) -> None:
        rect = pygame.Rect(*self.position, self.width, self.height)
        pygame.draw.rect(screen, BLUE, rect, border_radius=4)
        text = get_font(15, bold=True).render(self.text, True, WHITE)
        screen.blit(text, text.get_rect(center=rect.center))


class UI_SectionHeader:
    """A non-interactive group title with a separator line."""

    def __init__(self, text: str, width: int = 200):
        self.text = text
        self.width = width
        self.height = 30
        self.position = (0, 0)

    def handle_event(self, event) -> None:
        pass

    def draw(self, screen) -> None:
        x, y = self.position
        screen.blit(get_font(15, bold=True).render(self.text, True, BLACK), (x, y + 8))
        pygame.draw.line(screen, PANEL_BORDER, (x, y + self.height - 2),
                         (x + self.width, y + self.height - 2), 1)


class ScrollablePanel:
    """Stacks widgets vertically inside a screen rect, with mouse-wheel
    scrolling. Renders to its own surface and translates mouse event
    coordinates into panel-local space before forwarding them to widgets.
    """

    SCROLL_STEP = 40
    MARGIN = 14
    ITEM_GAP = 8

    def __init__(self, rect: Tuple[int, int, int, int]):
        self.rect = pygame.Rect(rect)
        self.items: List = []
        self.scroll = 0
        self.content_height = self.MARGIN
        self._surface = pygame.Surface(self.rect.size)

    def add(self, widget) -> None:
        if not hasattr(widget, "draw") or not hasattr(widget, "handle_event"):
            raise ValueError("widget must have draw and handle_event methods")
        self.items.append(widget)
        self._layout()

    def _layout(self) -> None:
        y = self.MARGIN
        for item in self.items:
            item.position = (self.MARGIN, y)  # panel-local coordinates
            y += item.height + self.ITEM_GAP
        self.content_height = y + self.MARGIN

    def _max_scroll(self) -> int:
        return max(0, self.content_height - self.rect.height)

    def handle_event(self, event) -> None:
        if event.type == pygame.MOUSEWHEEL:
            if self.rect.collidepoint(pygame.mouse.get_pos()):
                self.scroll = min(max(self.scroll - event.y * self.SCROLL_STEP, 0),
                                  self._max_scroll())
            return
        if event.type not in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP,
                              pygame.MOUSEMOTION):
            return
        # Button presses must originate inside the panel; releases and motion
        # are always forwarded so a slider drag can leave the panel.
        if event.type == pygame.MOUSEBUTTONDOWN and not self.rect.collidepoint(event.pos):
            return
        local_pos = (event.pos[0] - self.rect.x,
                     event.pos[1] - self.rect.y + self.scroll)
        local_event = pygame.event.Event(event.type, {**event.dict, "pos": local_pos})
        for item in self.items:
            item.handle_event(local_event)

    def draw(self, screen) -> None:
        self._surface.fill(PANEL_BG)
        for item in self.items:
            top = item.position[1] - self.scroll
            if top + item.height < 0 or top > self.rect.height:
                continue
            original = item.position
            item.position = (original[0], top)
            item.draw(self._surface)
            item.position = original
        pygame.draw.line(self._surface, PANEL_BORDER, (0, 0), (0, self.rect.height), 2)
        screen.blit(self._surface, self.rect.topleft)


def _demo() -> None:
    pygame.init()
    screen = pygame.display.set_mode((360, 480))
    pygame.display.set_caption("UI demo")
    panel = ScrollablePanel((0, 0, 360, 480))
    panel.add(UI_SectionHeader("Demo"))
    panel.add(UI_Slider("Volume", 0, 100, 50, on_change=print))
    panel.add(UI_OptionSelector("Mode", ["a", "b", "c"], on_change=print))
    panel.add(UI_Button("Click", lambda: print("clicked")))
    clock = pygame.time.Clock()
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            panel.handle_event(event)
        screen.fill(WHITE)
        panel.draw(screen)
        pygame.display.flip()
        clock.tick(60)
    pygame.quit()


if __name__ == "__main__":
    _demo()
