"""Los tres circuitos de Polvareda: piezas (clase, largo, altura), colores y nivel.

``level`` se suma a la velocidad de los rivales. Deja sitio para coger carrera
antes de cada tronco.
"""

LOG = ("log", 60, 24)

TRACKS = [
    {
        "name": "Dunas", "level": 0,
        "sky": (0.96, 0.78, 0.52), "far": (0.88, 0.62, 0.40), "near": (0.78, 0.48, 0.30),
        "ground": (0.62, 0.36, 0.22), "edge": (0.95, 0.74, 0.44), "sun": (1.0, 0.93, 0.72),
        "pieces": [
            ("hill", 700, 70), ("hill", 600, 90), ("flat", 300, 0), ("ramp", 320, 60), ("flat", 500, 0), LOG,
            ("flat", 300, 0), ("hill", 800, 130), ("bumps", 480, 16), ("flat", 200, 0), ("ramp", 360, 80),
            ("flat", 400, 0), ("slope", 700, 150), ("hill", 500, 60), ("slope", 800, -200), ("flat", 300, 0), LOG,
            ("flat", 400, 0), ("ramp", 320, 70), ("hill", 700, 80), ("hill", 900, 150), ("bumps", 600, 18),
            ("flat", 300, 0), ("ramp", 400, 95), ("flat", 500, 0), LOG, ("flat", 400, 0), LOG, ("flat", 300, 0),
            ("slope", 600, 100), ("slope", 900, -180), ("hill", 600, 80),
        ],
    },
    {
        "name": "Cantera", "level": 0.03,
        "sky": (0.62, 0.78, 0.86), "far": (0.52, 0.62, 0.68), "near": (0.42, 0.48, 0.52),
        "ground": (0.34, 0.34, 0.38), "edge": (0.66, 0.66, 0.68), "sun": (0.95, 0.97, 0.94),
        "pieces": [
            ("flat", 200, 0), ("ramp", 360, 85), ("flat", 300, 0), ("ramp", 360, 85), ("flat", 500, 0), LOG,
            ("flat", 300, 0), ("slope", 800, -260), ("bumps", 720, 20), ("slope", 700, 170), ("hill", 400, -60),
            ("ramp", 380, 90), ("flat", 500, 0), LOG, ("flat", 360, 0), LOG, ("flat", 300, 0), ("hill", 500, -90),
            ("hill", 500, -90), ("slope", 900, 260), ("flat", 300, 0), LOG, ("flat", 400, 0), ("ramp", 420, 110),
            ("slope", 900, -300), ("bumps", 480, 22), ("hill", 700, 140), ("ramp", 340, 75), ("flat", 300, 0),
            ("ramp", 340, 75), ("flat", 500, 0), LOG, ("flat", 360, 0), LOG, ("slope", 700, 130),
        ],
    },
    {
        "name": "Volcán", "level": 0.05,
        "sky": (0.20, 0.10, 0.16), "far": (0.30, 0.12, 0.16), "near": (0.22, 0.09, 0.12),
        "ground": (0.13, 0.08, 0.10), "edge": (0.95, 0.42, 0.16), "sun": (0.98, 0.50, 0.22),
        "pieces": [
            ("slope", 1000, 260), ("flat", 300, 0), LOG, ("flat", 360, 0), LOG, ("flat", 400, 0), ("ramp", 420, 120),
            ("slope", 1000, -380), ("bumps", 600, 24), ("hill", 700, 160), ("hill", 600, -110), ("ramp", 400, 105),
            ("flat", 300, 0), ("ramp", 400, 105), ("flat", 500, 0), LOG, ("flat", 300, 0), ("slope", 1300, 330),
            ("bumps", 480, 20), ("ramp", 440, 130), ("slope", 900, -300), ("hill", 800, 180), ("hill", 500, -90),
            ("slope", 800, -250), ("ramp", 400, 110), ("flat", 500, 0), LOG, ("flat", 340, 0), LOG, ("flat", 340, 0),
            LOG, ("flat", 300, 0), ("bumps", 720, 24), ("ramp", 440, 130), ("flat", 800, 0),
        ],
    },
]
