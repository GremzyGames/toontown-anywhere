"""Shared colors and rounded frames for the Modern TT battle and gag grids."""
import builtins
from functools import lru_cache

from direct.gui.DirectGui import DirectFrame
from direct.gui import DirectGuiGlobals as DGG
from panda3d.core import PNMImage, Texture, TransparencyAttrib


OUTLINE = (230 / 255, 26 / 255, 19 / 255, 1)
PANEL_FILL = OUTLINE
PANEL_OUTLINE = (112 / 255, 23 / 255, 17 / 255, 1)
BOOK_OUTLINE = (13 / 255, 36 / 255, 102 / 255, 1)
COUNT_OUTER = (245 / 255, 233 / 255, 0, 1)
COUNT_INNER = (67 / 255, 243 / 255, 1, 1)
COUNT_TEXT = (13 / 255, 36 / 255, 102 / 255, 1)
BUTTON = (0, 138 / 255, 229 / 255, 1)


def enabled():
    device = getattr(builtins, 'ttaDevice', None)
    return device is not None and device.get('ui_style') == 'modern-tt'


def rounded(frame, stroke=0, radius=12):
    left, right, bottom, top = frame
    width = right - left
    height = top - bottom
    detail = 3 if radius < 12 else 1
    scale = 64 * detail / min(width, height)
    return _mask(min(1024 * detail, round(width * scale)),
                 min(1024 * detail, round(height * scale)),
                 max(1, round(stroke * scale)) if stroke else 0, radius * detail)


@lru_cache(maxsize=96)
def _mask(width, height, stroke, radius):
    image = PNMImage(width, height, 4)
    image.fill(1)
    image.alphaFill(0 if stroke else 1)
    edge = max(radius, stroke) + 1
    for y in range(height):
        dy = min(y + 0.5, height - y - 0.5)
        columns = range(width) if dy < edge else (*range(edge), *range(width - edge, width))
        for x in columns:
            dx = min(x + 0.5, width - x - 0.5)
            distance = ((max(radius - dx, 0) ** 2 + max(radius - dy, 0) ** 2) ** 0.5
                        + min(max(radius - dx, radius - dy), 0) - radius)
            alpha = max(0, min(1, 0.5 - distance))
            if stroke:
                alpha *= max(0, min(1, distance + stroke + 0.5))
            image.setAlpha(x, y, alpha)
    texture = Texture('modern-tt-rounded')
    texture.load(image)
    texture.setMinfilter(Texture.FTLinear)
    texture.setMagfilter(Texture.FTLinear)
    texture.setWrapU(Texture.WMClamp)
    texture.setWrapV(Texture.WMClamp)
    return texture


def roundFrame(widget, radius=12):
    widget['frameTexture'] = rounded(widget['frameSize'], radius=radius)
    widget.setTransparency(TransparencyAttrib.MAlpha)


def outline(parent, frame, stroke, color=OUTLINE, radius=12):
    node = DirectFrame(parent=parent, relief=DGG.FLAT, state=DGG.DISABLED,
                       frameSize=frame, frameTexture=rounded(frame, stroke, radius), frameColor=color)
    node.setTransparency(TransparencyAttrib.MAlpha)
    return node
