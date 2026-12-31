"""Pure pinch-distance -> volume mapping helpers.

This module has no third-party dependencies (no OpenCV, MediaPipe or
pycaw), so the mapping logic can be unit-tested on any platform,
including headless CI machines without a webcam or Windows audio.
"""

# Pinch distance range, in pixels at 640x480 capture resolution, that is
# mapped onto the full volume range. Distances outside the range clamp.
MIN_PINCH_PX = 50.0
MAX_PINCH_PX = 300.0


def clamp(value, low, high):
    """Return ``value`` constrained to the inclusive range [low, high]."""
    if high < low:
        raise ValueError("high must be >= low")
    return min(max(value, low), high)


def interp(value, in_min, in_max, out_min, out_max):
    """Linearly map ``value`` from [in_min, in_max] to [out_min, out_max].

    Values outside the input range clamp to the nearest output end,
    matching the behaviour of ``numpy.interp`` used previously.
    ``out_min`` may be greater than ``out_max`` (inverted mapping, e.g.
    the on-screen volume bar where a larger pinch means a higher bar).
    """
    if in_max <= in_min:
        raise ValueError("in_max must be greater than in_min")
    fraction = (clamp(value, in_min, in_max) - in_min) / (in_max - in_min)
    return out_min + fraction * (out_max - out_min)


def pinch_to_percent(length_px, min_px=MIN_PINCH_PX, max_px=MAX_PINCH_PX):
    """Map a thumb-index pinch distance to a volume percentage (0-100)."""
    return interp(length_px, min_px, max_px, 0.0, 100.0)


def pinch_to_volume_level(length_px, min_level, max_level,
                          min_px=MIN_PINCH_PX, max_px=MAX_PINCH_PX):
    """Map a pinch distance onto a speaker's volume level range.

    ``min_level``/``max_level`` are the endpoints reported by the Windows
    audio endpoint (typically negative dB values up to 0.0).
    """
    if max_level < min_level:
        raise ValueError("max_level must be >= min_level")
    return interp(length_px, min_px, max_px, min_level, max_level)


def pinch_to_bar_y(length_px, top=150, bottom=400,
                   min_px=MIN_PINCH_PX, max_px=MAX_PINCH_PX):
    """Y coordinate of the top of the on-screen volume bar.

    The bar grows upward, so a larger pinch distance returns a smaller y.
    """
    return interp(length_px, min_px, max_px, bottom, top)


def smooth(previous, current, new_weight):
    """Exponential smoothing: blend ``current`` into ``previous``.

    ``new_weight`` is how much of the new sample to take (0 = frozen,
    1 = no smoothing). Used to stop the volume jittering when the
    tracked pinch distance wobbles in poor lighting.
    """
    if not 0.0 <= new_weight <= 1.0:
        raise ValueError("new_weight must be between 0 and 1")
    if previous is None:
        return current
    return previous + (current - previous) * new_weight
