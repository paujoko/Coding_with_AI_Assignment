"""Shared playfield tuning values (fixed difficulty), mirrored by the browser client.

Design element: module constants of the package "Playfield". The browser copy lives
in static/js/constants.js; this module keeps the headless rule check in step.
Trace: REQ-002, REQ-004, REQ-010, REQ-013
"""

from __future__ import annotations

PLAYFIELD_WIDTH = 480
PLAYFIELD_HEIGHT = 720
GROUND_HEIGHT = 96

BIRD_X = 132
BIRD_RADIUS = 14
GRAVITY = 1650.0
FLAP_SPEED = 520.0
MAX_FALL_SPEED = 760.0

PIPE_WIDTH = 68
PIPE_GAP = 184
PIPE_SPEED = 180.0
SPAWN_INTERVAL = 1.55
MIN_GAP_TOP = 64
GAP_BOTTOM_MARGIN = 56
