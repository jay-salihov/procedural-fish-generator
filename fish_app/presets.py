"""Preset fish archetypes.

Each preset is a complete-enough dict of `FishParams` field values capturing a
common real-fish body plan. Values not listed keep the FishParams defaults
(which approximate a generic perch). Applied via `FishParams.apply(preset)`.
"""

PRESETS = {
    # Generic spiny-rayed river fish: moderate depth, two dorsals
    # (spiny first, soft second), emarginate tail.
    "Perch": {
        "body_depth": 0.32, "max_depth_pos": 0.40, "dorsal_share": 0.52,
        "head_length": 0.27, "snout_curve": 0.15, "body_fullness": 0.5,
        "peduncle_depth": 0.25,
        "eye_size": 0.22, "eye_pos_x": 0.45, "eye_height": 0.25,
        "mouth_type": "terminal", "mouth_size": 0.35, "operculum_bulge": 0.4,
        "caudal_type": "emarginate", "caudal_length": 0.22, "caudal_span": 0.9,
        "fork_tune": 0.5,
        "dorsal_mode": "two", "d1_pos": 0.33, "d1_base": 0.22, "d1_height": 0.45,
        "d1_shape": "spiny-triangular", "d2_base": 0.14, "d2_height": 0.35,
        "anal_pos": 0.68, "anal_base": 0.15, "anal_height": 0.35,
        "anal_shape": "soft-rounded",
        "pect_length": 0.16, "pect_angle": -25.0, "pect_shape": "rounded",
        "pelvic_mode": "present", "pelvic_pos": 0.42, "pelvic_length": 0.10,
    },

    # Fusiform open-water cruiser: shallow streamlined body, very narrow
    # peduncle, deeply lunate tail, short falcate fins.
    "Tuna": {
        "body_depth": 0.26, "max_depth_pos": 0.42, "dorsal_share": 0.50,
        "head_length": 0.26, "snout_curve": 0.35, "body_fullness": 0.65,
        "peduncle_depth": 0.10,
        "eye_size": 0.18, "eye_pos_x": 0.40, "eye_height": 0.20,
        "mouth_type": "terminal", "mouth_size": 0.40, "operculum_bulge": 0.3,
        "caudal_type": "lunate", "caudal_length": 0.24, "caudal_span": 1.3,
        "fork_tune": 0.6,
        "dorsal_mode": "two", "d1_pos": 0.36, "d1_base": 0.14, "d1_height": 0.45,
        "d1_shape": "falcate", "d2_base": 0.10, "d2_height": 0.35,
        "anal_pos": 0.70, "anal_base": 0.10, "anal_height": 0.35,
        "anal_shape": "falcate",
        "pect_length": 0.22, "pect_angle": -15.0, "pect_shape": "pointed",
        "pelvic_mode": "present", "pelvic_pos": 0.38, "pelvic_length": 0.07,
    },

    # Laterally compressed disc body: very deep, tall falcate dorsal and anal
    # fins, small rounded tail, long trailing pelvic fins.
    "Angelfish": {
        "body_depth": 0.90, "max_depth_pos": 0.45, "dorsal_share": 0.52,
        "head_length": 0.30, "snout_curve": -0.35, "body_fullness": 0.55,
        "peduncle_depth": 0.16,
        "eye_size": 0.26, "eye_pos_x": 0.50, "eye_height": 0.20,
        "mouth_type": "terminal", "mouth_size": 0.25, "operculum_bulge": 0.4,
        "caudal_type": "rounded", "caudal_length": 0.18, "caudal_span": 0.55,
        "fork_tune": 0.5,
        "dorsal_mode": "single", "d1_pos": 0.32, "d1_base": 0.30, "d1_height": 0.95,
        "d1_shape": "falcate", "d2_base": 0.10, "d2_height": 0.30,
        "anal_pos": 0.58, "anal_base": 0.26, "anal_height": 0.85,
        "anal_shape": "falcate",
        "pect_length": 0.14, "pect_angle": -20.0, "pect_shape": "rounded",
        "pelvic_mode": "present", "pelvic_pos": 0.36, "pelvic_length": 0.20,
    },

    # Elongated body: very shallow, long low dorsal and anal fringes merging
    # toward a pointed tail, no pelvic fins.
    "Eel": {
        "body_depth": 0.13, "max_depth_pos": 0.35, "dorsal_share": 0.50,
        "head_length": 0.18, "snout_curve": 0.3, "body_fullness": 0.6,
        "peduncle_depth": 0.45,
        "eye_size": 0.15, "eye_pos_x": 0.35, "eye_height": 0.20,
        "mouth_type": "superior", "mouth_size": 0.50, "operculum_bulge": 0.2,
        "caudal_type": "pointed", "caudal_length": 0.12, "caudal_span": 0.5,
        "fork_tune": 0.5,
        "dorsal_mode": "single", "d1_pos": 0.28, "d1_base": 0.45, "d1_height": 0.30,
        "d1_shape": "long-low", "d2_base": 0.10, "d2_height": 0.20,
        "anal_pos": 0.55, "anal_base": 0.35, "anal_height": 0.25,
        "anal_shape": "long-low",
        "pect_length": 0.10, "pect_angle": -20.0, "pect_shape": "rounded",
        "pelvic_mode": "none", "pelvic_pos": 0.42, "pelvic_length": 0.05,
    },
}
