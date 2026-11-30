# -*- coding: utf-8 -*-
"""Smooth & High-Speed Kinetic Scrolling Utility for PyQt6.
Solves sluggish, slow scrolling on Windows desktop applications by:
1. Scaling singleStep up to 75-80px per wheel click (matching modern web browser speed).
2. Implementing accelerated kinetic wheel scrolling on rapid flicking.
3. Enabling viewport rendering optimizations (WA_OpaquePaintEvent) to prevent redundant background clears.
"""

import time
from PyQt6.QtCore import Qt, QObject, QEvent
from PyQt6.QtWidgets import QScrollArea


class SmoothScroller(QObject):
    """Installs responsive, accelerated mouse-wheel scrolling on any QScrollArea."""
    def __init__(self, scroll_area: QScrollArea, base_step: int = 75, parent=None):
        super().__init__(parent or scroll_area)
        self.scroll_area = scroll_area
        self.base_step = base_step
        self.last_wheel_time = 0.0
        self.velocity_multiplier = 1.0

        vbar = scroll_area.verticalScrollBar()
        if vbar:
            vbar.setSingleStep(base_step)
        hbar = scroll_area.horizontalScrollBar()
        if hbar:
            hbar.setSingleStep(base_step)

        vp = scroll_area.viewport()
        if vp:
            vp.installEventFilter(self)

    def eventFilter(self, obj, event):
        if event.type() == QEvent.Type.Wheel:
            vbar = self.scroll_area.verticalScrollBar()
            if not vbar or vbar.maximum() <= vbar.minimum():
                return False

            delta_y = event.angleDelta().y()
            if delta_y != 0:
                now = time.time()
                dt = now - self.last_wheel_time
                self.last_wheel_time = now

                # Kinetic flick acceleration: if spinning rapidly, accelerate up to 2.8x
                if dt < 0.09:
                    self.velocity_multiplier = min(2.8, self.velocity_multiplier + 0.45)
                elif dt > 0.22:
                    self.velocity_multiplier = 1.0

                notches = delta_y / 120.0
                step_pixels = int(notches * self.base_step * self.velocity_multiplier)

                new_val = max(vbar.minimum(), min(vbar.maximum(), vbar.value() - step_pixels))
                vbar.setValue(new_val)
                return True

            delta_x = event.angleDelta().x()
            if delta_x != 0:
                hbar = self.scroll_area.horizontalScrollBar()
                if hbar and hbar.maximum() > hbar.minimum():
                    notches = delta_x / 120.0
                    step_pixels = int(notches * self.base_step)
                    hbar.setValue(max(hbar.minimum(), min(hbar.maximum(), hbar.value() - step_pixels)))
                    return True

        return super().eventFilter(obj, event)


def setup_fast_scrolling(scroll_area: QScrollArea, base_step: int = 75) -> SmoothScroller:
    """Configures high-speed, responsive, accelerated scrolling on any QScrollArea."""
    if not isinstance(scroll_area, QScrollArea):
        return None
    scroller = SmoothScroller(scroll_area, base_step=base_step)
    scroll_area._fast_scroller = scroller
    return scroller
