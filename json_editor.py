"""
JSON Editor  —  visual form editor + raw JSON + sidebars
Pure stdlib.  Run:  python json_editor.py [file.json ...]
"""
import tkinter as tk
from tkinter import filedialog, messagebox, ttk, simpledialog
import json, os, sys, io, traceback, re, datetime

# ── palette ───────────────────────────────────────────────────────────────────
BG      = "#ffffff"
BG2     = "#f5f5f5"
BG3     = "#ebebeb"
BG4     = "#e0e0e0"
BORDER  = "#d0d0d0"
FG      = "#111111"
FG2     = "#555555"
FG3     = "#999999"
SEL_BG  = "#e0e0e0"
ERR_BG  = "#fff0f0"
ERR_FG  = "#cc0000"
OK_FG   = "#007700"
WARN_FG = "#886600"
FONT    = ("Courier New", 11)
UI      = ("Segoe UI", 9)
UI_B    = ("Segoe UI", 9, "bold")
UI_S    = ("Segoe UI", 8)
UI_T    = ("Segoe UI", 7)

# ── default template ──────────────────────────────────────────────────────────
DEFAULT_JSON = {
    "version": "1.5",
    "BASE_DATA": {
        "radius": 314970.0,
        "radiusDifficultyScale": {},
        "gravity": 9.8,
        "gravityDifficultyScale": {},
        "timewarpHeight": 25000.0,
        "velocityArrowsHeight": 5000.0,
        "mapColor": {"r": 0.45, "g": 0.68, "b": 1.0, "a": 1.0},
        "significant": True,
        "rotateCamera": True
    }
}

# ── planet presets ────────────────────────────────────────────────────────────
PRESETS = {
    "Gas Giant": {
        "version": "1.5",
        "BASE_DATA": {
            "radius": 2911600.0,
            "radiusDifficultyScale": {},
            "gravity": 10.44,
            "gravityDifficultyScale": {},
            "timewarpHeight": 80000.0,
            "velocityArrowsHeight": 0.0,
            "mapColor": {"r": 0.85, "g": 0.75, "b": 0.525, "a": 1.0},
            "significant": True,
            "rotateCamera": True
        },
        "ATMOSPHERE_PHYSICS_DATA": {
            "height": 100000.0,
            "density": 0.025,
            "curve": 15.0,
            "curveScale": {},
            "parachuteMultiplier": 3.0,
            "upperAtmosphere": 0.3,
            "heightDifficultyScale": {},
            "shockwaveIntensity": 0.5,
            "minHeatingVelocityMultiplier": 1.0
        },
        "ATMOSPHERE_VISUALS_DATA": {
            "GRADIENT": {
                "positionZ": 40000,
                "height": 240000.0,
                "heightDifficultyScale": {},
                "texture": "Atmo_Saturn"
            },
            "CLOUDS": {
                "texture": "Earth_Clouds",
                "startHeight": 0.0,
                "width": 1200000.0,
                "height": 950000.0,
                "alpha": 0.0,
                "velocity": 0.0
            },
            "FOG": {"keys": []}
        },
        "FRONT_CLOUDS_DATA": {
            "cloudsTexture": "Saturn",
            "cloudTextureCutout": 0.9,
            "fadeZoneHeight": 10000.0,
            "height": 10000.0,
            "positionZ": -5000.0,
            "sharpenAlpha": False
        },
        "POST_PROCESSING": {
            "keys": [
                {"height": 30000.0,  "shadowIntensity": 1.35, "starIntensity": 0.0,
                 "hueShift": 0.0, "saturation": 0.95, "contrast": 1.1,
                 "red": 1.0, "green": 1.0, "blue": 1.0},
                {"height": 100000.0, "shadowIntensity": 1.75, "starIntensity": 0.0,
                 "hueShift": 0.0, "saturation": 0.95, "contrast": 1.2,
                 "red": 1.0, "green": 1.0, "blue": 1.0},
                {"height": 150000.0, "shadowIntensity": 1.75, "starIntensity": 1.0,
                 "hueShift": 0.0, "saturation": 0.95, "contrast": 1.2,
                 "red": 1.0, "green": 1.0, "blue": 1.0}
            ]
        },
        "ORBIT_DATA": {
            "parent": "Sun",
            "semiMajorAxis": 71676500000.0,
            "smaDifficultyScale": {},
            "eccentricity": 0.05,
            "argumentOfPeriapsis": 339.39,
            "direction": 1,
            "multiplierSOI": 1.5,
            "soiDifficultyScale": {}
        },
        "ACHIEVEMENT_DATA": {
            "Landed": True, "Takeoff": True, "Atmosphere": True,
            "Orbit": True, "Crash": True
        },
        "LANDMARKS": []
    },
    "Gas Giant (with Rings)": {
        "version": "1.5",
        "BASE_DATA": {
            "radius": 2911600.0,
            "radiusDifficultyScale": {},
            "gravity": 10.44,
            "gravityDifficultyScale": {},
            "timewarpHeight": 80000.0,
            "velocityArrowsHeight": 0.0,
            "mapColor": {"r": 0.85, "g": 0.75, "b": 0.525, "a": 1.0},
            "significant": True,
            "rotateCamera": True
        },
        "ATMOSPHERE_PHYSICS_DATA": {
            "height": 100000.0,
            "density": 0.025,
            "curve": 15.0,
            "curveScale": {},
            "parachuteMultiplier": 3.0,
            "upperAtmosphere": 0.3,
            "heightDifficultyScale": {},
            "shockwaveIntensity": 0.5,
            "minHeatingVelocityMultiplier": 1.0
        },
        "ATMOSPHERE_VISUALS_DATA": {
            "GRADIENT": {
                "positionZ": 40000,
                "height": 240000.0,
                "heightDifficultyScale": {},
                "texture": "Atmo_Saturn"
            },
            "CLOUDS": {
                "texture": "Earth_Clouds",
                "startHeight": 0.0,
                "width": 1200000.0,
                "height": 950000.0,
                "alpha": 0.0,
                "velocity": 0.0
            },
            "FOG": {"keys": []}
        },
        "FRONT_CLOUDS_DATA": {
            "cloudsTexture": "Saturn",
            "cloudTextureCutout": 0.9,
            "fadeZoneHeight": 10000.0,
            "height": 10000.0,
            "positionZ": -5000.0,
            "sharpenAlpha": False
        },
        "RINGS_DATA": {
            "ringsTexture": "Saturn_Rings",
            "startRadius": 3800000.0,
            "endRadius": 6600000.0,
            "positionZ": 5000.0,
            "mapColor": {"r": 0.85, "g": 0.75, "b": 0.65, "a": 0.2}
        },
        "POST_PROCESSING": {
            "keys": [
                {"height": 30000.0,  "shadowIntensity": 1.35, "starIntensity": 0.0,
                 "hueShift": 0.0, "saturation": 0.95, "contrast": 1.1,
                 "red": 1.0, "green": 1.0, "blue": 1.0},
                {"height": 100000.0, "shadowIntensity": 1.75, "starIntensity": 0.0,
                 "hueShift": 0.0, "saturation": 0.95, "contrast": 1.2,
                 "red": 1.0, "green": 1.0, "blue": 1.0},
                {"height": 150000.0, "shadowIntensity": 1.75, "starIntensity": 1.0,
                 "hueShift": 0.0, "saturation": 0.95, "contrast": 1.2,
                 "red": 1.0, "green": 1.0, "blue": 1.0}
            ]
        },
        "ORBIT_DATA": {
            "parent": "Sun",
            "semiMajorAxis": 71676500000.0,
            "smaDifficultyScale": {},
            "eccentricity": 0.05,
            "argumentOfPeriapsis": 339.39,
            "direction": 1,
            "multiplierSOI": 1.5,
            "soiDifficultyScale": {}
        },
        "ACHIEVEMENT_DATA": {
            "Landed": True, "Takeoff": True, "Atmosphere": True,
            "Orbit": True, "Crash": True
        },
        "LANDMARKS": []
    },
    "Rocky Planet": {
        "version": "1.5",
        "BASE_DATA": {
            "radius": 314970.0,
            "radiusDifficultyScale": {},
            "gravity": 9.8,
            "gravityDifficultyScale": {},
            "timewarpHeight": 25000.0,
            "velocityArrowsHeight": 5000.0,
            "mapColor": {"r": 0.45, "g": 0.68, "b": 1.0, "a": 1.0},
            "significant": True,
            "rotateCamera": True
        },
        "ATMOSPHERE_PHYSICS_DATA": {
            "height": 30000.0,
            "density": 0.005,
            "curve": 10.0,
            "curveScale": {},
            "parachuteMultiplier": 1.0,
            "upperAtmosphere": 0.333,
            "heightDifficultyScale": {},
            "shockwaveIntensity": 1.0,
            "minHeatingVelocityMultiplier": 1.0
        },
        "ATMOSPHERE_VISUALS_DATA": {
            "GRADIENT": {
                "positionZ": 4000,
                "height": 45000.0,
                "heightDifficultyScale": {},
                "texture": "Atmo_Earth"
            },
            "CLOUDS": {
                "texture": "Earth_Clouds",
                "startHeight": 1200.0,
                "width": 40845.87,
                "height": 36000.0,
                "alpha": 0.5,
                "velocity": 2.0
            },
            "FOG": {
                "keys": [
                    {"color": {"r": 0.461872876, "g": 0.463235319, "b": 0.3644572, "a": 0.0}, "distance": 500.0},
                    {"color": {"r": 0.647058845, "g": 0.848739564, "b": 0.891, "a": 0.117647059}, "distance": 3000.0},
                    {"color": {"r": 0.53, "g": 0.8, "b": 1.0, "a": 0.6}, "distance": 30000.0}
                ]
            }
        },
        "FRONT_CLOUDS_DATA": {
            "cloudsTexture": "Earth_Clouds_Front",
            "cloudTextureCutout": 1.0,
            "fadeZoneHeight": 20000.0,
            "height": 10000.0,
            "positionZ": -5000.0,
            "sharpenAlpha": True
        },
        "TERRAIN_DATA": {
            "TERRAIN_TEXTURE_DATA": {
                "planetTexture": "Earth_WithOceans",
                "planetTextureCutout": 0.9947,
                "planetTextureRotation": 1.85,
                "planetTextureDontDistort": True,
                "surfaceTexture_A": "Blured02",
                "surfaceTextureSize_A": {"x": 20.0, "y": 8.0},
                "surfaceTexture_B": "None",
                "surfaceTextureSize_B": {"x": -1.0, "y": -1.0},
                "terrainTexture_C": "Neutral",
                "terrainTextureSize_C": {"x": 100.0, "y": 30.0},
                "surfaceLayerSize": 20.0,
                "minFade": 0.0,
                "maxFade": 1.0,
                "shadowIntensity": 6.0,
                "shadowHeight": 15.0
            },
            "terrainFormulaDifficulties": {
                "Normal": [
                    "OUTPUT = AddHeightMap(Perlin,190300.8016515536, 35)",
                    "OUTPUT = AddHeightMap(Perlin,2452.54445075783, 5)",
                    "OUTPUT = AddHeightMap(Perlin,1319.46891450771, 1)",
                    "OUTPUT = Add(30)"
                ]
            },
            "textureFormula": [],
            "verticeSize": 2.0,
            "collider": True,
            "flatZones": [{"height": 48.0, "angle": 1.5707, "width": 900.0, "transition": 700.0}],
            "flatZonesDifficulties": {
                "Normal":    [{"height": 48.0, "angle": 1.5707, "width": 900.0, "transition": 2000.0}],
                "Hard":      [{"height": 48.0, "angle": 1.5707, "width": 900.0, "transition": 1500.0}],
                "Realistic": [{"height": 48.0, "angle": 1.5707, "width": 900.0, "transition": 2000.0}]
            },
            "rocks": {
                "rockType": "Rock Round",
                "rockDensity": 0.5,
                "minSize": 0.1,
                "maxSize": 0.2,
                "powerCurve": 0.5,
                "maxAngle": 90.0
            }
        },
        "WATER_DATA": {
            "oceanMaskTexture": "Earth_OceanMask_V2",
            "lowerTerrain": True,
            "oceanDepth": 5000.0,
            "sand":    {"r": 0.9,  "g": 0.86, "b": 0.81, "a": 1.0},
            "floor":   {"r": 0.25, "g": 0.25, "b": 0.25, "a": 1.0},
            "shallow": {"r": 0.1,  "g": 0.68, "b": 1.0,  "a": 0.4},
            "deep":    {"r": 0.1,  "g": 0.15, "b": 0.55, "a": 1.0},
            "maskGradient_Water":   {"must": 1000.0, "cannot": 700.0,  "global": 2000.0},
            "waterGradientWidthMultiplier": 0.5,
            "maskGradient_Terrain": {"must": 25.0,   "cannot": 25.0,   "global": 50.0},
            "sandGradientWidthMultiplier":  2.0,
            "floorGradientWidthMultiplier": 10.0,
            "shoreNoiseSize": {"x": 3000.0, "y": 1000.0},
            "sandNoiseSize":  {"x": 500.0,  "y": 100.0},
            "wavesSize":      {"x": 16.0,   "y": 0.3},
            "opacity_Surface": 0.8,
            "opacity_Far": 1.0,
            "opacity_FullDarkness": 0.95,
            "surfaceVisibilityDistance": 1200.0,
            "fullDarknessDepth": 500.0,
            "fullDarknessVisibilityDistance": 300.0,
            "mapColor": {"r": 0.1, "g": 0.4, "b": 1.0, "a": 0.4}
        },
        "POST_PROCESSING": {
            "keys": [
                {"height": 0.0,     "shadowIntensity": 1.35, "starIntensity": 0.0, "hueShift": 0.0, "saturation": 0.95, "contrast": 1.2, "red": 1.03, "green": 1.02, "blue": 1.0},
                {"height": 7000.0,  "shadowIntensity": 1.5,  "starIntensity": 0.0, "hueShift": 0.0, "saturation": 0.95, "contrast": 1.2, "red": 1.0,  "green": 1.0,  "blue": 1.0},
                {"height": 25000.0, "shadowIntensity": 1.75, "starIntensity": 0.0, "hueShift": 0.0, "saturation": 0.95, "contrast": 1.2, "red": 1.0,  "green": 1.0,  "blue": 1.0},
                {"height": 40000.0, "shadowIntensity": 1.75, "starIntensity": 0.0, "hueShift": 0.0, "saturation": 0.95, "contrast": 1.2, "red": 1.0,  "green": 1.0,  "blue": 1.0},
                {"height": 50000.0, "shadowIntensity": 1.75, "starIntensity": 1.0, "hueShift": 0.0, "saturation": 0.95, "contrast": 1.2, "red": 1.0,  "green": 1.0,  "blue": 1.0}
            ]
        },
        "ORBIT_DATA": {
            "parent": "Sun",
            "semiMajorAxis": 7480000000.0,
            "smaDifficultyScale": {},
            "eccentricity": 0.0,
            "argumentOfPeriapsis": 0.0,
            "direction": 1,
            "multiplierSOI": 2.5,
            "soiDifficultyScale": {}
        },
        "ACHIEVEMENT_DATA": {
            "Landed": False, "Takeoff": True, "Atmosphere": True,
            "Orbit": True, "Crash": True
        },
        "LANDMARKS": [
            {"name": "Space Center", "startAngle": 85.0, "endAngle": 95.0}
        ]
    },
    "Earth-like Planet": {
        "version": "1.5",
        "BASE_DATA": {
            "radius": 314970.0,
            "radiusDifficultyScale": {},
            "gravity": 9.8,
            "gravityDifficultyScale": {},
            "timewarpHeight": 25000.0,
            "velocityArrowsHeight": 5000.0,
            "mapColor": {"r": 0.45, "g": 0.68, "b": 1.0, "a": 1.0},
            "significant": True,
            "rotateCamera": True
        },
        "ATMOSPHERE_PHYSICS_DATA": {
            "height": 30000.0,
            "density": 0.005,
            "curve": 10.0,
            "curveScale": {},
            "parachuteMultiplier": 1.0,
            "upperAtmosphere": 0.333,
            "heightDifficultyScale": {},
            "shockwaveIntensity": 1.0,
            "minHeatingVelocityMultiplier": 1.0
        },
        "ATMOSPHERE_VISUALS_DATA": {
            "GRADIENT": {
                "positionZ": 4000,
                "height": 45000.0,
                "heightDifficultyScale": {},
                "texture": "Atmo_Earth"
            },
            "CLOUDS": {
                "texture": "Earth_Clouds",
                "startHeight": 1200.0,
                "width": 40845.87,
                "height": 36000.0,
                "alpha": 0.5,
                "velocity": 2.0
            },
            "FOG": {
                "keys": [
                    {"color": {"r": 0.461872876, "g": 0.463235319, "b": 0.3644572,  "a": 0.0},   "distance": 500.0},
                    {"color": {"r": 0.647058845, "g": 0.848739564, "b": 0.891,       "a": 0.117647059}, "distance": 3000.0},
                    {"color": {"r": 0.53,        "g": 0.8,         "b": 1.0,         "a": 0.6},   "distance": 30000.0}
                ]
            }
        },
        "FRONT_CLOUDS_DATA": {
            "cloudsTexture": "Earth_Clouds_Front",
            "cloudTextureCutout": 1.0,
            "fadeZoneHeight": 20000.0,
            "height": 10000.0,
            "positionZ": -5000.0,
            "sharpenAlpha": True
        },
        "TERRAIN_DATA": {
            "TERRAIN_TEXTURE_DATA": {
                "planetTexture": "Earth_WithOceans",
                "planetTextureCutout": 0.9947,
                "planetTextureRotation": 1.85,
                "planetTextureDontDistort": True,
                "surfaceTexture_A": "Blured02",
                "surfaceTextureSize_A": {"x": 20.0, "y": 8.0},
                "surfaceTexture_B": "None",
                "surfaceTextureSize_B": {"x": -1.0, "y": -1.0},
                "terrainTexture_C": "Neutral",
                "terrainTextureSize_C": {"x": 100.0, "y": 30.0},
                "surfaceLayerSize": 20.0,
                "minFade": 0.0,
                "maxFade": 1.0,
                "shadowIntensity": 6.0,
                "shadowHeight": 15.0
            },
            "terrainFormulaDifficulties": {
                "Normal": [
                    "OUTPUT = AddHeightMap(Perlin,190300.8016515536, 35)",
                    "OUTPUT = AddHeightMap(Perlin,2452.54445075783, 5)",
                    "OUTPUT = AddHeightMap(Perlin,1319.46891450771, 1)",
                    "OUTPUT = Add(30)"
                ]
            },
            "textureFormula": [],
            "verticeSize": 2.0,
            "collider": True,
            "flatZones": [{"height": 48.0, "angle": 1.5707, "width": 900.0, "transition": 700.0}],
            "flatZonesDifficulties": {
                "Normal":   [{"height": 48.0, "angle": 1.5707, "width": 900.0, "transition": 2000.0}],
                "Hard":     [{"height": 48.0, "angle": 1.5707, "width": 900.0, "transition": 1500.0}],
                "Realistic":[{"height": 48.0, "angle": 1.5707, "width": 900.0, "transition": 2000.0}]
            },
            "rocks": {"rockType": "Rock Round", "rockDensity": 0.5, "minSize": 0.1,
                      "maxSize": 0.2, "powerCurve": 0.5, "maxAngle": 90.0}
        },
        "WATER_DATA": {
            "oceanMaskTexture": "Earth_OceanMask_V2",
            "lowerTerrain": True,
            "oceanDepth": 5000.0,
            "sand":    {"r": 0.9,  "g": 0.86, "b": 0.81, "a": 1.0},
            "floor":   {"r": 0.25, "g": 0.25, "b": 0.25, "a": 1.0},
            "shallow": {"r": 0.1,  "g": 0.68, "b": 1.0,  "a": 0.4},
            "deep":    {"r": 0.1,  "g": 0.15, "b": 0.55, "a": 1.0},
            "maskGradient_Water":   {"must": 1000.0, "cannot": 700.0,  "global": 2000.0},
            "waterGradientWidthMultiplier": 0.5,
            "maskGradient_Terrain": {"must": 25.0,   "cannot": 25.0,   "global": 50.0},
            "sandGradientWidthMultiplier":  2.0,
            "floorGradientWidthMultiplier": 10.0,
            "shoreNoiseSize": {"x": 3000.0, "y": 1000.0},
            "sandNoiseSize":  {"x": 500.0,  "y": 100.0},
            "wavesSize":      {"x": 16.0,   "y": 0.3},
            "opacity_Surface": 0.8,
            "opacity_Far": 1.0,
            "opacity_FullDarkness": 0.95,
            "surfaceVisibilityDistance": 1200.0,
            "fullDarknessDepth": 500.0,
            "fullDarknessVisibilityDistance": 300.0,
            "mapColor": {"r": 0.1, "g": 0.4, "b": 1.0, "a": 0.4}
        },
        "POST_PROCESSING": {
            "keys": [
                {"height": 0.0,     "shadowIntensity": 1.35, "starIntensity": 0.0,
                 "hueShift": 0.0, "saturation": 0.95, "contrast": 1.2,
                 "red": 1.03, "green": 1.02, "blue": 1.0},
                {"height": 7000.0,  "shadowIntensity": 1.5,  "starIntensity": 0.0,
                 "hueShift": 0.0, "saturation": 0.95, "contrast": 1.2,
                 "red": 1.0, "green": 1.0, "blue": 1.0},
                {"height": 25000.0, "shadowIntensity": 1.75, "starIntensity": 0.0,
                 "hueShift": 0.0, "saturation": 0.95, "contrast": 1.2,
                 "red": 1.0, "green": 1.0, "blue": 1.0},
                {"height": 40000.0, "shadowIntensity": 1.75, "starIntensity": 0.0,
                 "hueShift": 0.0, "saturation": 0.95, "contrast": 1.2,
                 "red": 1.0, "green": 1.0, "blue": 1.0},
                {"height": 50000.0, "shadowIntensity": 1.75, "starIntensity": 1.0,
                 "hueShift": 0.0, "saturation": 0.95, "contrast": 1.2,
                 "red": 1.0, "green": 1.0, "blue": 1.0}
            ]
        },
        "ORBIT_DATA": {
            "parent": "Sun",
            "semiMajorAxis": 7480000000.0,
            "smaDifficultyScale": {},
            "eccentricity": 0.0,
            "argumentOfPeriapsis": 0.0,
            "direction": 1,
            "multiplierSOI": 2.5,
            "soiDifficultyScale": {}
        },
        "ACHIEVEMENT_DATA": {
            "Landed": False, "Takeoff": True, "Atmosphere": True,
            "Orbit": True, "Crash": True
        },
        "LANDMARKS": [{"name": "Space Center", "startAngle": 85.0, "endAngle": 95.0}]
    },
    "Moon (No Atmosphere)": {
        "version": "1.5",
        "BASE_DATA": {
            "radius": 28945.0,
            "radiusDifficultyScale": {},
            "gravity": 0.246,
            "gravityDifficultyScale": {},
            "timewarpHeight": 5000.0,
            "velocityArrowsHeight": 1000.0,
            "mapColor": {"r": 0.7, "g": 0.7, "b": 0.7, "a": 1.0},
            "significant": False,
            "rotateCamera": True
        },
        "TERRAIN_DATA": {
            "planetTexture": "Ariel",
            "surfaceTextures": [],
            "shadowIntensity": 1.2,
            "terrainFormulas": {},
            "flatZones": [],
            "rocks": []
        },
        "POST_PROCESSING": {
            "keys": [
                {"height": 0.0,     "shadowIntensity": 1.2, "starIntensity": 0.0,
                 "hueShift": 0.0, "saturation": 0.9, "contrast": 1.1,
                 "red": 1.0, "green": 1.0, "blue": 1.0},
                {"height": 50000.0, "shadowIntensity": 1.5, "starIntensity": 1.0,
                 "hueShift": 0.0, "saturation": 0.8, "contrast": 1.2,
                 "red": 1.0, "green": 1.0, "blue": 1.0}
            ]
        },
        "ORBIT_DATA": {
            "parent": "Planet",
            "semiMajorAxis": 500000000.0,
            "smaDifficultyScale": {},
            "eccentricity": 0.01,
            "argumentOfPeriapsis": 0.0,
            "direction": 1,
            "multiplierSOI": 1.0,
            "soiDifficultyScale": {}
        },
        "ACHIEVEMENT_DATA": {
            "Landed": True, "Takeoff": True, "Atmosphere": False,
            "Orbit": True, "Crash": True
        },
        "LANDMARKS": []
    }
}
def rgba_to_hex(c):
    try:
        r = max(0, min(255, int(c.get("r", 0) * 255)))
        g = max(0, min(255, int(c.get("g", 0) * 255)))
        b = max(0, min(255, int(c.get("b", 0) * 255)))
        return f"#{r:02x}{g:02x}{b:02x}"
    except Exception:
        return "#888888"

def contrasting(h):
    h = h.lstrip("#")
    r, g, b = int(h[0:2],16), int(h[2:4],16), int(h[4:6],16)
    return "#000000" if 0.299*r + 0.587*g + 0.114*b > 128 else "#ffffff"

def _swatch_frame(parent, label, rgba_dict, bg=BG):
    hex_c = rgba_to_hex(rgba_dict)
    f = tk.Frame(parent, bg=bg)
    f.pack(fill="x", padx=10, pady=1)
    tk.Label(f, text=label, bg=bg, fg=FG3, font=UI_S,
             width=17, anchor="w").pack(side="left")
    tk.Label(f, text=hex_c, bg=hex_c, fg=contrasting(hex_c),
             font=UI_S, padx=8, pady=2).pack(side="left")
    a = rgba_dict.get("a", 1.0)
    tk.Label(f, text=f"  α={a:.2f}", bg=bg, fg=FG3,
             font=UI_S).pack(side="left")

# ── per-tab state ─────────────────────────────────────────────────────────────
class Tab:
    _counter = 0
    def __init__(self, filepath=None):
        Tab._counter += 1
        self.id         = Tab._counter
        self.filepath   = filepath
        self.modified   = False
        self.editor     = None
        self.ln_nums    = None
        self._frame     = None
        self._tab_frame = None
        self._tab_lbl   = None
        self._tab_x     = None
        self._full_text = ""

    @property
    def base_name(self):
        n = os.path.basename(self.filepath) if self.filepath else f"Untitled {self.id}"
        return (n[:10]+"…"+n[-9:]) if len(n)>22 else n

    @property
    def short(self):  return self.base_name + (" •" if self.modified else "")

    @property
    def title(self):
        n = os.path.basename(self.filepath) if self.filepath else f"Untitled {self.id}"
        return n + (" •" if self.modified else "")


# ── main window ───────────────────────────────────────────────────────────────
class JSONEditor(tk.Tk):
    LOCKED_CATS = {"BASE_DATA", "ACHIEVEMENT_DATA", "LANDMARKS"}

    # All valid planet categories — only these can be added/removed
    KNOWN_CATS = [
        "BASE_DATA",
        "ATMOSPHERE_PHYSICS_DATA",
        "ATMOSPHERE_VISUALS_DATA",
        "FRONT_CLOUDS_DATA",
        "RINGS_DATA",
        "TERRAIN_DATA",
        "WATER_DATA",
        "POST_PROCESSING",
        "ORBIT_DATA",
        "ACHIEVEMENT_DATA",
        "LANDMARKS",
    ]

    def __init__(self):
        super().__init__()
        self.title("JSON Editor")
        self.geometry("1400x860")
        self.minsize(1000, 600)
        self.configure(bg=BG)

        self.tabs:  list = []
        self.active: Tab = None
        self._cat_vars:   dict = {}
        self._cat_hidden: set  = set()

        # sidebar visibility state
        self._left_visible  = True
        self._right_visible = True

        self._build_menu()
        self._build_toolbar()
        self._build_body()
        self._build_statusbar()

        self.bind("<Control-n>",         lambda e: self.new_tab())
        self.bind("<Control-o>",         lambda e: self.open_file())
        self.bind("<Control-s>",         lambda e: self.save_file())
        self.bind("<Control-S>",         lambda e: self.save_as())
        self.bind("<Control-w>",         lambda e: self.close_tab())
        self.bind("<Control-Tab>",       lambda e: self._next_tab())
        self.bind("<Control-f>",         lambda e: self._toggle_find())
        self.bind("<Control-Key-grave>", lambda e: self._toggle_console())
        self.bind("<F5>",                lambda e: self.run_as_python())
        self.protocol("WM_DELETE_WINDOW", self._on_close)

        self.new_tab()

    # ── menu ──────────────────────────────────────────────────────────────────
    def _build_menu(self):
        mb = tk.Menu(self, bg=BG, fg=FG, activebackground=BG3,
                     activeforeground=FG, relief="flat", bd=0)
        self.config(menu=mb)

        def _m(label, items):
            m = tk.Menu(mb, tearoff=0, bg=BG, fg=FG, activebackground=BG3,
                        activeforeground=FG, relief="flat", bd=1, font=UI)
            mb.add_cascade(label=label, menu=m, font=UI)
            for item in items:
                if item == "---": m.add_separator()
                else:
                    lbl, cmd, acc = item
                    m.add_command(label=lbl, command=cmd, accelerator=acc, font=UI)

        _m("File", [
            ("New Tab",    self.new_tab,   "Ctrl+N"),
            ("Open...",    self.open_file, "Ctrl+O"),
            "---",
            ("Save",       self.save_file, "Ctrl+S"),
            ("Save As...", self.save_as,   "Ctrl+Shift+S"),
            "---",
            ("Close Tab",  self.close_tab, "Ctrl+W"),
            ("Exit",       self._on_close, ""),
        ])
        _m("Edit", [
            ("Undo",  self._undo,        "Ctrl+Z"),
            ("Redo",  self._redo,        "Ctrl+Y"),
            "---",
            ("Find",  self._toggle_find, "Ctrl+F"),
        ])
        _m("JSON", [
            ("Format / Pretty-print", self.format_json,   ""),
            ("Minify",                self.minify_json,   ""),
            ("Validate",              self.validate_json, ""),
            "---",
            ("Run as Python",         self.run_as_python, "F5"),
        ])
        _m("Planet", [
            ("Add Category...",    self.add_category,    ""),
            ("Remove Category...", self.remove_category, ""),
            "---",
            ("Add Landmark...",    self.add_landmark,    ""),
            ("Remove Landmark...", self.remove_landmark, ""),
            "---",
            ("Set Map Color...",   self.set_map_color,   ""),
            ("Scale Radius...",    self.scale_radius,    ""),
        ])
        _m("View", [
            ("Toggle Tree Sidebar",    self._toggle_left,    ""),
            ("Toggle Planet Sidebar",  self._toggle_right,   ""),
            ("Toggle Console",         self._toggle_console, "Ctrl+`"),
            ("Clear Console",          self.clear_console,   ""),
        ])

    # ── toolbar ───────────────────────────────────────────────────────────────
    def _build_toolbar(self):
        bar = tk.Frame(self, bg=BG2, highlightthickness=1,
                       highlightbackground=BORDER)
        bar.pack(fill="x", side="top")

        def _b(text, cmd, tip=""):
            b = tk.Button(bar, text=text, command=cmd, bg=BG2, fg=FG,
                          relief="flat", bd=0, font=UI, padx=10, pady=5,
                          activebackground=BG3, cursor="hand2")
            b.pack(side="left")
            return b

        def _sep():
            tk.Frame(bar, bg=BORDER, width=1).pack(
                side="left", fill="y", padx=5, pady=4)

        # sidebar toggles on far left
        self._btn_left    = _b("◀ Tree",    self._toggle_left)
        self._btn_right   = _b("Planet ▶",  self._toggle_right)
        self._btn_console = _b("Console ▼", self._toggle_console)
        _sep()

        _b("New",      self.new_tab)
        _b("Open",     self.open_file)
        _b("Presets",  self.apply_preset)
        _b("Save",     self.save_file)
        _b("Save As",  self.save_as)
        _b("Close",    self.close_tab)
        _sep()
        _b("Format",   self.format_json)
        _b("Validate", self.validate_json)
        _sep()
        _b("Run  F5",  self.run_as_python)
        _sep()
        _b("Find",     self._toggle_find)
        _sep()
        _b("+ Cat",    self.add_category)
        _b("- Cat",    self.remove_category)
        _b("+ Field",  self.add_field)
        _b("+ Array",  self.add_array)
        _b("+ Landmark", self.add_landmark)

    # ── body ──────────────────────────────────────────────────────────────────
    def _build_body(self):
        # Outer vertical pane: top row (3-col) + optional console bottom
        self._outer_v = tk.PanedWindow(self, orient="vertical",
                                       bg=BG, bd=0, sashwidth=5,
                                       sashrelief="flat")
        self._outer_v.pack(fill="both", expand=True)

        # top row frame
        self._top_row = tk.Frame(self._outer_v, bg=BG)
        self._outer_v.add(self._top_row, stretch="always")

        # three columns inside top row
        self._left_sb  = tk.Frame(self._top_row, bg=BG, width=230,
                                   highlightthickness=1,
                                   highlightbackground=BORDER)
        self._right_sb = tk.Frame(self._top_row, bg=BG, width=280,
                                   highlightthickness=1,
                                   highlightbackground=BORDER)
        self._centre   = tk.Frame(self._top_row, bg=BG)

        self._left_sb.pack(side="left", fill="y")
        self._right_sb.pack(side="right", fill="y")
        self._centre.pack(side="left", fill="both", expand=True)

        self._left_sb.pack_propagate(False)
        self._right_sb.pack_propagate(False)

        # console pane (hidden initially)
        self._console_frame = tk.Frame(self._outer_v, bg=BG,
                                       highlightthickness=1,
                                       highlightbackground=BORDER)
        self._console_visible = False

        self._build_left_sidebar(self._left_sb)
        self._build_right_sidebar(self._right_sb)
        self._build_centre(self._centre)
        self._build_console_pane(self._console_frame)

    # ── left sidebar: Structure tree + Categories checklist ───────────────────
    def _build_left_sidebar(self, parent):
        # Use a vertical PanedWindow to split tree and checklist
        vpane = tk.PanedWindow(parent, orient="vertical", bg=BG,
                               bd=0, sashwidth=5, sashrelief="flat")
        vpane.pack(fill="both", expand=True)

        # ── top: structure tree ───────────────────────────────────────────────
        tree_frame = tk.Frame(vpane, bg=BG)
        vpane.add(tree_frame, stretch="always", minsize=80)

        hdr = tk.Frame(tree_frame, bg=BG2)
        hdr.pack(fill="x")
        tk.Label(hdr, text="STRUCTURE", bg=BG2, fg=FG3,
                 font=UI_T, padx=10, pady=5).pack(side="left")
        tk.Frame(tree_frame, bg=BORDER, height=1).pack(fill="x")

        sty = ttk.Style()
        sty.theme_use("default")
        sty.configure("Treeview", background=BG, foreground=FG,
                      fieldbackground=BG, rowheight=22, borderwidth=0,
                      font=("Courier New", 10))
        sty.configure("Treeview.Heading", background=BG2,
                      foreground=FG2, borderwidth=0)
        sty.map("Treeview",
                background=[("selected", SEL_BG)],
                foreground=[("selected", FG)])

        self.tree = ttk.Treeview(tree_frame, show="tree", selectmode="browse")
        self.tree.pack(fill="both", expand=True)

        # ── bottom: categories checklist ──────────────────────────────────────
        cat_frame = tk.Frame(vpane, bg=BG)
        vpane.add(cat_frame, stretch="never", minsize=60)

        cat_hdr = tk.Frame(cat_frame, bg=BG2)
        cat_hdr.pack(fill="x")
        tk.Label(cat_hdr, text="CATEGORIES", bg=BG2, fg=FG3,
                 font=UI_T, padx=10, pady=5).pack(side="left")
        tk.Button(cat_hdr, text="All", command=self._cat_all_on,
                  bg=BG2, fg=FG2, relief="flat", bd=0, font=UI_T,
                  padx=6, pady=4, activebackground=BG3,
                  cursor="hand2").pack(side="right")
        tk.Button(cat_hdr, text="None", command=self._cat_all_off,
                  bg=BG2, fg=FG2, relief="flat", bd=0, font=UI_T,
                  padx=6, pady=4, activebackground=BG3,
                  cursor="hand2").pack(side="right")
        tk.Frame(cat_frame, bg=BORDER, height=1).pack(fill="x")

        # scrollable list of checkboxes
        cat_canvas = tk.Canvas(cat_frame, bg=BG, bd=0, highlightthickness=0)
        cat_scroll = tk.Scrollbar(cat_frame, orient="vertical", bg=BG2,
                                  troughcolor=BG2, activebackground=BG3,
                                  relief="flat", bd=0, command=cat_canvas.yview)
        cat_canvas.configure(yscrollcommand=cat_scroll.set)
        cat_scroll.pack(side="right", fill="y")
        cat_canvas.pack(side="left", fill="both", expand=True)

        self._cat_list_inner = tk.Frame(cat_canvas, bg=BG)
        self._cat_list_win = cat_canvas.create_window(
            (0, 0), window=self._cat_list_inner, anchor="nw")
        self._cat_list_inner.bind("<Configure>",
            lambda e: cat_canvas.configure(
                scrollregion=cat_canvas.bbox("all")))
        cat_canvas.bind("<Configure>",
            lambda e: cat_canvas.itemconfig(self._cat_list_win, width=e.width))
        for widget in (cat_canvas, self._cat_list_inner):
            widget.bind("<MouseWheel>",
                lambda e, c=cat_canvas: c.yview_scroll(-1*(e.delta//120), "units"))
            widget.bind("<Button-4>",
                lambda e, c=cat_canvas: c.yview_scroll(-1, "units"))
            widget.bind("<Button-5>",
                lambda e, c=cat_canvas: c.yview_scroll(1, "units"))

        self._cat_canvas_ref = cat_canvas  # keep ref for scrollregion updates
        self._cat_vars:  dict = {}
        self._cat_hidden: set = set()

        # populate once with all known cats (greyed if not in file yet)
        self._rebuild_cat_bar(reset=True)

    # ── right sidebar: Planet inspector ───────────────────────────────────────
    def _build_right_sidebar(self, parent):
        hdr = tk.Frame(parent, bg=BG2)
        hdr.pack(fill="x")
        tk.Label(hdr, text="PLANET INSPECTOR", bg=BG2, fg=FG3,
                 font=UI_T, padx=10, pady=5).pack(side="left")
        tk.Button(hdr, text="↺", command=self._refresh_planet,
                  bg=BG2, fg=FG3, relief="flat", bd=0, font=UI_S,
                  padx=6, pady=4, activebackground=BG3,
                  cursor="hand2").pack(side="right")
        tk.Frame(parent, bg=BORDER, height=1).pack(fill="x")

        pp_canvas = tk.Canvas(parent, bg=BG, bd=0, highlightthickness=0)
        pp_scroll = tk.Scrollbar(parent, orient="vertical", bg=BG2,
                                 troughcolor=BG2, activebackground=BG3,
                                 relief="flat", bd=0, command=pp_canvas.yview)
        pp_canvas.configure(yscrollcommand=pp_scroll.set)
        pp_scroll.pack(side="right", fill="y")
        pp_canvas.pack(side="left", fill="both", expand=True)

        self.planet_inner = tk.Frame(pp_canvas, bg=BG)
        self._pp_win = pp_canvas.create_window(
            (0, 0), window=self.planet_inner, anchor="nw")
        self.planet_inner.bind("<Configure>",
            lambda e: pp_canvas.configure(
                scrollregion=pp_canvas.bbox("all")))
        pp_canvas.bind("<Configure>",
            lambda e: pp_canvas.itemconfig(self._pp_win, width=e.width))

        # mouse-wheel scroll
        for widget in (pp_canvas, self.planet_inner):
            widget.bind("<MouseWheel>",
                lambda e, c=pp_canvas: c.yview_scroll(
                    -1*(e.delta//120), "units"))
            widget.bind("<Button-4>",
                lambda e, c=pp_canvas: c.yview_scroll(-1, "units"))
            widget.bind("<Button-5>",
                lambda e, c=pp_canvas: c.yview_scroll(1, "units"))

        self._pp_canvas = pp_canvas

    # ── console bottom pane ───────────────────────────────────────────────────
    def _build_console_pane(self, parent):
        # header bar
        hdr = tk.Frame(parent, bg=BG2)
        hdr.pack(fill="x", side="bottom")
        tk.Label(hdr, text="CONSOLE", bg=BG2, fg=FG3,
                 font=UI_T, padx=10, pady=3).pack(side="left")
        tk.Button(hdr, text="Clear", command=self.clear_console,
                  bg=BG2, fg=FG2, relief="flat", bd=0, font=UI_T,
                  padx=8, pady=3, activebackground=BG3,
                  cursor="hand2").pack(side="right")
        tk.Button(hdr, text="Run  F5", command=self.run_as_python,
                  bg=BG2, fg=FG2, relief="flat", bd=0, font=UI_T,
                  padx=8, pady=3, activebackground=BG3,
                  cursor="hand2").pack(side="right")
        tk.Frame(parent, bg=BORDER, height=1).pack(fill="x", side="bottom")

        # output
        out_f = tk.Frame(parent, bg=BG)
        out_f.pack(fill="both", expand=True)
        cs = tk.Scrollbar(out_f, orient="vertical", bg=BG2, troughcolor=BG2,
                          activebackground=BG3, relief="flat", bd=0)
        cs.pack(side="right", fill="y")
        self.console_out = tk.Text(
            out_f, bg=BG, fg=FG, font=("Courier New", 9),
            bd=0, highlightthickness=0, wrap="word",
            state="disabled", padx=8, pady=4,
            yscrollcommand=cs.set, selectbackground=SEL_BG)
        self.console_out.pack(fill="both", expand=True)
        cs.config(command=self.console_out.yview)
        self.console_out.tag_config("error", foreground=ERR_FG)
        self.console_out.tag_config("ok",    foreground=OK_FG)
        self.console_out.tag_config("warn",  foreground=WARN_FG)
        self.console_out.tag_config("echo",  foreground=FG2)
        self.console_out.tag_config("ts",    foreground=FG3)

        # input row
        tk.Frame(parent, bg=BORDER, height=1).pack(fill="x", side="bottom")
        in_f = tk.Frame(parent, bg=BG2)
        in_f.pack(fill="x", side="bottom")
        tk.Label(in_f, text=">>>", bg=BG2, fg=FG3,
                 font=("Courier New", 9), padx=6, pady=4).pack(side="left")
        self._con_var = tk.StringVar()
        self._con_input = tk.Entry(
            in_f, textvariable=self._con_var,
            bg=BG, fg=FG, insertbackground=FG,
            relief="flat", bd=0, font=("Courier New", 9),
            highlightthickness=0)
        self._con_input.pack(side="left", fill="x", expand=True, padx=4, pady=4)
        self._con_input.bind("<Return>", self._console_run)
        self._con_input.bind("<Up>",     self._hist_up)
        self._con_input.bind("<Down>",   self._hist_down)
        tk.Button(in_f, text="Run", command=self._console_run,
                  bg=BG3, fg=FG, relief="flat", bd=0, font=UI_S,
                  padx=8, pady=3, activebackground=BG4,
                  cursor="hand2").pack(side="right", padx=4)

        self._history:  list = []
        self._hist_idx: int  = -1
        self._ns:       dict = {}

        self.console_log(
            "Console ready\n"
            "  json    = parsed current file\n"
            "  run()   = execute tab as Python\n"
            "  clear() = clear console\n\n", "ok")

    def _toggle_console(self, *_):
        if self._console_visible:
            self._outer_v.remove(self._console_frame)
            self._console_visible = False
            self._btn_console.config(text="Console ▼")
        else:
            self._outer_v.add(self._console_frame,
                              minsize=100, height=200, stretch="never")
            self._console_visible = True
            self._btn_console.config(text="Console ▲")
            self._con_input.focus_set()

    # ── centre: tab bar + find bar + view switcher + editor stack ─────────────
    def _build_centre(self, parent):
        # tab bar
        self.tab_bar = tk.Frame(parent, bg=BG2, highlightthickness=1,
                                highlightbackground=BORDER)
        self.tab_bar.pack(fill="x", side="top")

        # view mode bar: Form / Raw
        mode_bar = tk.Frame(parent, bg=BG3, highlightthickness=1,
                            highlightbackground=BORDER)
        mode_bar.pack(fill="x", side="top")
        tk.Label(mode_bar, text="VIEW:", bg=BG3, fg=FG3,
                 font=UI_T, padx=8).pack(side="left")
        self._view_mode = tk.StringVar(value="form")
        self._mode_btns = {}
        for val, txt in [("form","Form Editor"), ("raw","Raw JSON")]:
            def _cmd(v=val):
                self._view_mode.set(v)
                self._switch_view(v)
            b = tk.Button(mode_bar, text=txt, command=_cmd,
                          bg=BG3, fg=FG2, relief="flat", bd=0,
                          font=UI_S, padx=10, pady=3,
                          activebackground=BG4, cursor="hand2")
            b.pack(side="left")
            self._mode_btns[val] = b
        self._mode_btns["form"].config(bg=BG4, fg=FG)

        # find bar (hidden)
        self.find_frame = tk.Frame(parent, bg=BG2, highlightthickness=1,
                                   highlightbackground=BORDER)
        self._build_find_bar(self.find_frame)

        # stacked editor frames
        self.editor_stack = tk.Frame(parent, bg=BG)
        self.editor_stack.pack(fill="both", expand=True)

    def _switch_view(self, mode):
        if not self.active:
            return
        for v, b in self._mode_btns.items():
            b.config(bg=BG4 if v==mode else BG3, fg=FG if v==mode else FG2)
        if mode == "form":
            self.active._raw_frame.pack_forget()
            self.active._form_frame.pack(fill="both", expand=True)
            self._rebuild_form(self.active)
        else:
            self.active._form_frame.pack_forget()
            self.active._raw_frame.pack(fill="both", expand=True)

    # ── find bar ──────────────────────────────────────────────────────────────
    def _build_find_bar(self, parent):
        tk.Label(parent, text="Find:", bg=BG2, fg=FG2,
                 font=UI, padx=8).pack(side="left")
        self.find_var = tk.StringVar()
        e = tk.Entry(parent, textvariable=self.find_var,
                     bg=BG, fg=FG, insertbackground=FG,
                     relief="solid", bd=1, font=UI,
                     highlightthickness=0, width=26)
        e.pack(side="left", padx=4, pady=5)
        e.bind("<Return>", lambda _: self._find_next())
        e.bind("<Escape>", lambda _: self._toggle_find())
        for lbl, cmd in [("Next",self._find_next),("Prev",self._find_prev),("✕",self._toggle_find)]:
            tk.Button(parent, text=lbl, command=cmd, bg=BG2, fg=FG,
                      relief="flat", bd=0, font=UI, padx=8, pady=4,
                      activebackground=BG3, cursor="hand2").pack(side="left")
        self.find_count = tk.Label(parent, text="", bg=BG2, fg=FG3, font=UI, padx=8)
        self.find_count.pack(side="left")

    # ── status bar ────────────────────────────────────────────────────────────
    def _build_statusbar(self):
        bar = tk.Frame(self, bg=BG2, highlightthickness=1,
                       highlightbackground=BORDER)
        bar.pack(fill="x", side="bottom")
        self.st_msg  = tk.Label(bar, text="Ready", bg=BG2, fg=FG2,
                                font=UI, anchor="w", padx=10, pady=3)
        self.st_msg.pack(side="left")
        self.st_json = tk.Label(bar, text="", bg=BG2, fg=OK_FG,
                                font=UI, anchor="e", padx=10)
        self.st_json.pack(side="right")
        self.st_pos  = tk.Label(bar, text="Ln 1, Col 1", bg=BG2, fg=FG3,
                                font=UI, anchor="e", padx=10)
        self.st_pos.pack(side="right")
        self.st_file = tk.Label(bar, text="", bg=BG2, fg=FG3,
                                font=UI, anchor="e", padx=10)
        self.st_file.pack(side="right")

    # ── sidebar visibility toggles ────────────────────────────────────────────
    def _toggle_left(self):
        self._left_visible = not self._left_visible
        if self._left_visible:
            self._left_sb.pack(side="left", fill="y", before=self._centre)
            self._btn_left.config(text="◀ Tree")
        else:
            self._left_sb.pack_forget()
            self._btn_left.config(text="Tree ▶")

    def _toggle_right(self):
        self._right_visible = not self._right_visible
        if self._right_visible:
            self._right_sb.pack(side="right", fill="y")
            self._btn_right.config(text="Planet ▶")
        else:
            self._right_sb.pack_forget()
            self._btn_right.config(text="◀ Planet")

    # ── form editor ───────────────────────────────────────────────────────────
    def _rebuild_form(self, tab):
        """Rebuild the visual form editor from the current JSON."""
        for w in tab._form_inner.winfo_children():
            w.destroy()

        try:
            data = json.loads(tab._full_text or "{}")
        except Exception:
            tk.Label(tab._form_inner, text="Invalid JSON — switch to Raw to fix.",
                     bg=BG, fg=ERR_FG, font=UI, padx=16, pady=16).pack(anchor="w")
            return

        if not isinstance(data, dict):
            tk.Label(tab._form_inner, text="Root must be a JSON object.",
                     bg=BG, fg=ERR_FG, font=UI, padx=16, pady=16).pack(anchor="w")
            return

        # version field (special top row)
        if "version" in data:
            vf = tk.Frame(tab._form_inner, bg=BG2, highlightthickness=1,
                          highlightbackground=BORDER)
            vf.pack(fill="x", padx=0, pady=(0,1))
            tk.Label(vf, text="version", bg=BG2, fg=FG3,
                     font=UI_S, padx=12, pady=4, width=14, anchor="w").pack(side="left")
            vv = tk.StringVar(value=str(data["version"]))
            ve = tk.Entry(vf, textvariable=vv, bg=BG, fg=FG, insertbackground=FG,
                          relief="flat", bd=1, font=UI, highlightthickness=0, width=10)
            ve.pack(side="left", padx=6, pady=4)
            def _save_version(v=vv, d=data, t=tab):
                d["version"] = v.get()
                self._form_flush(t, d)
            vv.trace_add("write", lambda *_: _save_version())

        # render each top-level category
        for cat_key, cat_val in data.items():
            if cat_key == "version":
                continue
            if cat_key in self._cat_hidden:
                continue
            self._render_category(tab._form_inner, tab, data, cat_key, cat_val)

        # add-category button at bottom
        add_f = tk.Frame(tab._form_inner, bg=BG)
        add_f.pack(fill="x", padx=12, pady=8)
        tk.Button(add_f, text="+ Add Category", command=self.add_category,
                  bg=BG2, fg=FG2, relief="flat", bd=1, font=UI_S,
                  padx=10, pady=4, activebackground=BG3,
                  cursor="hand2").pack(side="left")

        tab._form_inner.update_idletasks()
        tab._form_canvas.configure(scrollregion=tab._form_canvas.bbox("all"))

    def _render_category(self, parent, tab, root_data, cat_key, cat_val):
        """Render one top-level category as a collapsible card."""
        locked = cat_key in self.LOCKED_CATS

        # card frame
        card = tk.Frame(parent, bg=BG, highlightthickness=1,
                        highlightbackground=BORDER)
        card.pack(fill="x", padx=0, pady=2)

        # header bar
        hdr = tk.Frame(card, bg=BG3)
        hdr.pack(fill="x")

        collapsed = tk.BooleanVar(value=False)
        body_frame = tk.Frame(card, bg=BG)
        body_frame.pack(fill="x")

        def _toggle_collapse():
            if collapsed.get():
                collapsed.set(False)
                body_frame.pack(fill="x")
                toggle_btn.config(text="▾")
            else:
                collapsed.set(True)
                body_frame.pack_forget()
                toggle_btn.config(text="▸")

        toggle_btn = tk.Button(hdr, text="▾", command=_toggle_collapse,
                               bg=BG3, fg=FG2, relief="flat", bd=0,
                               font=UI_S, padx=6, pady=3, cursor="hand2",
                               activebackground=BG4)
        toggle_btn.pack(side="left")

        tk.Label(hdr, text=cat_key, bg=BG3, fg=FG if not locked else FG2,
                 font=UI_B if not locked else UI_S,
                 padx=4, pady=3, anchor="w").pack(side="left")

        if locked:
            tk.Label(hdr, text="locked", bg=BG3, fg=FG3,
                     font=UI_T, padx=4).pack(side="left")

        # header action buttons (right side)
        if not locked:
            tk.Button(hdr, text="× remove", command=lambda k=cat_key: self._remove_cat_direct(k),
                      bg=BG3, fg=FG3, relief="flat", bd=0,
                      font=UI_T, padx=6, pady=3, cursor="hand2",
                      activebackground=BG4).pack(side="right")

        # render body based on value type
        if isinstance(cat_val, dict):
            self._render_dict_body(body_frame, tab, root_data, cat_key, cat_val)
        elif isinstance(cat_val, list):
            self._render_list_body(body_frame, tab, root_data, cat_key, cat_val)
        else:
            # primitive at top level
            self._render_primitive_row(body_frame, tab, root_data, cat_key,
                                       cat_val, root_data)

    def _render_dict_body(self, parent, tab, root_data, cat_key, d):
        """Render fields of a dict with add-field/add-array/add-category buttons."""
        for field_key, field_val in d.items():
            self._render_field_row(parent, tab, root_data, cat_key,
                                   field_key, field_val, d)

        # action row
        act = tk.Frame(parent, bg=BG)
        act.pack(fill="x", padx=8, pady=(2,6))

        def _add_field_here():
            key = simpledialog.askstring("Add Field",
                f"New field name in {cat_key}:", parent=self)
            if not key: return
            if key in d:
                messagebox.showerror("Error", f"'{key}' already exists."); return
            d[key] = ""
            self._form_flush(tab, root_data)

        def _add_array_here():
            key = simpledialog.askstring("Add Array",
                f"New array name in {cat_key}:", parent=self)
            if not key: return
            if key in d:
                messagebox.showerror("Error", f"'{key}' already exists."); return
            d[key] = []
            self._form_flush(tab, root_data)

        def _add_object_here():
            key = simpledialog.askstring("Add Object",
                f"New object (category) name in {cat_key}:", parent=self)
            if not key: return
            if key in d:
                messagebox.showerror("Error", f"'{key}' already exists."); return
            d[key] = {}
            self._form_flush(tab, root_data)

        for txt, cmd in [("+ field", _add_field_here),
                         ("+ array [ ]", _add_array_here),
                         ("+ object { }", _add_object_here)]:
            tk.Button(act, text=txt, command=cmd, bg=BG, fg=FG3,
                      relief="flat", bd=1, font=UI_T,
                      padx=6, pady=2, activebackground=BG2,
                      cursor="hand2").pack(side="left", padx=(0,4))

    def _render_list_body(self, parent, tab, root_data, cat_key, lst):
        """Render array items with add/remove buttons."""
        if not lst:
            tk.Label(parent, text="  (empty array)", bg=BG, fg=FG3,
                     font=UI_S, padx=16, pady=2).pack(anchor="w")

        for i, item in enumerate(lst):
            row = tk.Frame(parent, bg=BG)
            row.pack(fill="x", padx=8, pady=1)

            idx_lbl = tk.Label(row, text=f"[{i}]", bg=BG, fg=FG3,
                               font=("Courier New", 8), width=4, anchor="w")
            idx_lbl.pack(side="left")

            if isinstance(item, dict):
                # inline dict summary + expand
                summary = "  {" + ",  ".join(
                    f'{k}: {str(v)[:20]}' for k,v in list(item.items())[:3]) + "}"
                if len(summary) > 60: summary = summary[:60] + "…"
                tk.Label(row, text=summary, bg=BG, fg=FG2,
                         font=("Courier New", 8), anchor="w").pack(side="left", fill="x", expand=True)
                def _edit_item(idx=i, parent_lst=lst):
                    self._edit_dict_item_dialog(tab, root_data, cat_key,
                                                parent_lst, idx)
                tk.Button(row, text="edit", command=_edit_item,
                          bg=BG, fg=FG3, relief="flat", bd=0,
                          font=UI_T, padx=4, cursor="hand2",
                          activebackground=BG2).pack(side="left")
            else:
                var = tk.StringVar(value=str(item))
                e = tk.Entry(row, textvariable=var, bg=BG, fg=FG,
                             insertbackground=FG, relief="flat", bd=1,
                             font=("Courier New", 9), highlightthickness=0)
                e.pack(side="left", fill="x", expand=True, padx=4)
                def _save(v=var, idx=i, l=lst, t=tab, r=root_data):
                    try: l[idx] = json.loads(v.get())
                    except Exception: l[idx] = v.get()
                    self._form_flush(t, r)
                var.trace_add("write", lambda *_, cb=_save: cb())

            def _del(idx=i, l=lst, t=tab, r=root_data):
                del l[idx]
                self._form_flush(t, r)
            tk.Button(row, text="×", command=_del,
                      bg=BG, fg=FG3, relief="flat", bd=0,
                      font=UI_S, padx=4, cursor="hand2",
                      activebackground=BG2).pack(side="right")

        # add item
        act = tk.Frame(parent, bg=BG)
        act.pack(fill="x", padx=8, pady=(2,6))

        def _add_str():
            lst.append("")
            self._form_flush(tab, root_data)

        def _add_obj():
            lst.append({})
            self._form_flush(tab, root_data)

        for txt, cmd in [('+ item ""', _add_str), ("+ item { }", _add_obj)]:
            tk.Button(act, text=txt, command=cmd, bg=BG, fg=FG3,
                      relief="flat", bd=1, font=UI_T,
                      padx=6, pady=2, activebackground=BG2,
                      cursor="hand2").pack(side="left", padx=(0,4))

    # ── color widget ──────────────────────────────────────────────────────────
    @staticmethod
    def _is_color_dict(v):
        """True if v is a dict with r/g/b keys (and optionally a)."""
        return (isinstance(v, dict) and
                {"r", "g", "b"}.issubset(v.keys()) and
                len(v) <= 4)

    def _render_color_widget(self, parent, tab, root_data, field_key,
                             color_dict, container_dict):
        """Inline color widget: swatch + hex entry + RGBA sliders."""
        outer = tk.Frame(parent, bg=BG2, highlightthickness=1,
                         highlightbackground=BORDER)
        outer.pack(fill="x", padx=8, pady=2)

        # ── header row: key label + swatch + hex entry ────────────────────
        hdr = tk.Frame(outer, bg=BG2)
        hdr.pack(fill="x", padx=6, pady=(4, 2))

        tk.Label(hdr, text=field_key, bg=BG2, fg=FG2, font=UI_S,
                 width=22, anchor="w").pack(side="left")

        swatch_lbl = tk.Label(hdr, text="    ", bg="#888888",
                              relief="flat", bd=1, cursor="hand2", width=4)
        swatch_lbl.pack(side="left", padx=(0, 6))

        hex_var = tk.StringVar()
        hex_entry = tk.Entry(hdr, textvariable=hex_var, bg=BG, fg=FG,
                             insertbackground=FG, relief="flat", bd=1,
                             font=("Courier New", 9), width=9,
                             highlightthickness=0)
        hex_entry.pack(side="left", padx=(0, 6))

        alpha_lbl = tk.Label(hdr, text="a=1.00", bg=BG2, fg=FG3, font=UI_T)
        alpha_lbl.pack(side="left")

        def _del_field(k=field_key, d=container_dict, t=tab, r=root_data):
            del d[k]
            self._form_flush(t, r)
        tk.Button(hdr, text="×", command=_del_field, bg=BG2, fg=FG3,
                  relief="flat", bd=0, font=UI_S, padx=4,
                  cursor="hand2", activebackground=BG3).pack(side="right")

        # ── slider rows ───────────────────────────────────────────────────
        sliders_frame = tk.Frame(outer, bg=BG2)
        sliders_frame.pack(fill="x", padx=6, pady=(0, 4))

        channels = ["r", "g", "b"] + (["a"] if "a" in color_dict else [])
        chan_colors = {"r": "#c0504d", "g": "#70ad47", "b": "#4472c4", "a": "#888888"}
        slider_vars = {}

        _updating = [False]

        def _update_display(*_):
            if _updating[0]: return
            c = color_dict
            hex_c = rgba_to_hex(c)
            swatch_lbl.config(bg=hex_c,
                              fg=contrasting(hex_c))
            hex_var.set(hex_c)
            a_val = c.get("a", 1.0)
            alpha_lbl.config(text=f"a={a_val:.2f}")

        def _on_slider(ch, v, *_):
            if _updating[0]: return
            val = round(float(v), 4)
            color_dict[ch] = val
            slider_vars[ch]["label"].config(text=f"{val:.3f}")
            _update_display()
            self._color_flush(tab, root_data)

        def _on_hex(*_):
            if _updating[0]: return
            h = hex_var.get().strip()
            if not h.startswith("#") or len(h) != 7: return
            try:
                r = int(h[1:3], 16) / 255
                g = int(h[3:5], 16) / 255
                b = int(h[5:7], 16) / 255
                _updating[0] = True
                color_dict["r"] = round(r, 4)
                color_dict["g"] = round(g, 4)
                color_dict["b"] = round(b, 4)
                for ch in ("r", "g", "b"):
                    slider_vars[ch]["scale"].set(color_dict[ch])
                    slider_vars[ch]["label"].config(text=f"{color_dict[ch]:.3f}")
                _update_display()
                _updating[0] = False
                self._color_flush(tab, root_data)
            except Exception:
                pass

        for ch in channels:
            row = tk.Frame(sliders_frame, bg=BG2)
            row.pack(fill="x", pady=1)

            tk.Label(row, text=ch.upper(), bg=BG2,
                     fg=chan_colors.get(ch, FG3), font=UI_T,
                     width=2, anchor="w").pack(side="left", padx=(0, 4))

            scale = tk.Scale(row, from_=0.0, to=1.0, resolution=0.001,
                             orient="horizontal", bg=BG2, fg=FG,
                             troughcolor=BG3, highlightthickness=0,
                             bd=0, sliderrelief="flat", showvalue=False,
                             activebackground=chan_colors.get(ch, FG3),
                             command=lambda v, c=ch: _on_slider(c, v))
            scale.set(color_dict.get(ch, 1.0))
            scale.pack(side="left", fill="x", expand=True)

            val_lbl = tk.Label(row, text=f"{color_dict.get(ch, 1.0):.3f}",
                               bg=BG2, fg=FG2, font=("Courier New", 8), width=5)
            val_lbl.pack(side="left", padx=(4, 0))

            slider_vars[ch] = {"scale": scale, "label": val_lbl}

        hex_var.trace_add("write", _on_hex)
        _update_display()

    def _render_field_row(self, parent, tab, root_data, cat_key,
                          field_key, field_val, container_dict):
        """One key-value row inside a dict."""

        # ── color dict: render inline color widget ─────────────────────────
        if self._is_color_dict(field_val):
            self._render_color_widget(parent, tab, root_data, field_key,
                                      field_val, container_dict)
            return

        if isinstance(field_val, dict):
            # nested dict — render as sub-card
            sub = tk.Frame(parent, bg=BG2, highlightthickness=1,
                           highlightbackground=BORDER)
            sub.pack(fill="x", padx=8, pady=(1,0))
            sub_hdr = tk.Frame(sub, bg=BG2)
            sub_hdr.pack(fill="x")

            sub_collapsed = tk.BooleanVar(value=True)
            sub_body = tk.Frame(sub, bg=BG2)

            def _toggle_sub(sb=sub_body, sc=sub_collapsed, tb=None):
                if sc.get():
                    sc.set(False)
                    sb.pack(fill="x")
                    if tb: tb.config(text="▾")
                else:
                    sc.set(True)
                    sb.pack_forget()
                    if tb: tb.config(text="▸")

            stb = tk.Button(sub_hdr, text="▸",
                            bg=BG2, fg=FG3, relief="flat", bd=0,
                            font=UI_T, padx=4, cursor="hand2",
                            activebackground=BG3)
            stb.config(command=lambda sb=sub_body, sc=sub_collapsed, tb=stb: _toggle_sub(sb,sc,tb))
            stb.pack(side="left")

            lbl_text = f"{field_key}  " + "{ }" if not field_val else f"{field_key}  {{{len(field_val)} keys}}"
            tk.Label(sub_hdr, text=lbl_text, bg=BG2, fg=FG2,
                     font=UI_S, padx=2, pady=2, anchor="w").pack(side="left")

            def _del_field(k=field_key, d=container_dict, t=tab, r=root_data):
                del d[k]
                self._form_flush(t, r)
            tk.Button(sub_hdr, text="×", command=_del_field,
                      bg=BG2, fg=FG3, relief="flat", bd=0,
                      font=UI_S, padx=4, cursor="hand2",
                      activebackground=BG3).pack(side="right")

            # sub-body populated when expanded
            def _expand_sub(sb=sub_body, fv=field_val, t=tab, r=root_data,
                            ck=cat_key, fk=field_key, cd=container_dict):
                for w in sb.winfo_children(): w.destroy()
                for sk, sv in fv.items():
                    self._render_field_row(sb, t, r, ck, sk, sv, fv)
                def _add_sub():
                    nk = simpledialog.askstring("Add Field",
                        f"New field in {fk}:", parent=self)
                    if nk and nk not in fv:
                        fv[nk] = ""
                        self._form_flush(t, r)
                tk.Button(sb, text="+ field", command=_add_sub,
                          bg=BG2, fg=FG3, relief="flat", bd=1, font=UI_T,
                          padx=6, pady=2, activebackground=BG3,
                          cursor="hand2").pack(anchor="w", padx=8, pady=(2,4))

            stb.config(command=lambda sb=sub_body, sc=sub_collapsed, tb=stb: (
                _expand_sub() if not sc.get() or not sb.winfo_children() else None,
                _toggle_sub(sb, sc, tb)))
            return

        elif isinstance(field_val, list):
            # list — render inline
            row = tk.Frame(parent, bg=BG)
            row.pack(fill="x", padx=8, pady=1)
            tk.Label(row, text=field_key, bg=BG, fg=FG2, font=UI_S,
                     width=22, anchor="w").pack(side="left")
            tk.Label(row, text=f"[ {len(field_val)} items ]", bg=BG, fg=FG3,
                     font=("Courier New", 8)).pack(side="left")
            def _edit_list(fk=field_key, fl=field_val, t=tab, r=root_data):
                self._edit_list_dialog(t, r, fk, fl, container_dict)
            tk.Button(row, text="edit array", command=_edit_list,
                      bg=BG, fg=FG3, relief="flat", bd=1, font=UI_T,
                      padx=6, cursor="hand2", activebackground=BG2).pack(side="left", padx=4)
            def _del_field(k=field_key, d=container_dict, t=tab, r=root_data):
                del d[k]
                self._form_flush(t, r)
            tk.Button(row, text="×", command=_del_field, bg=BG, fg=FG3,
                      relief="flat", bd=0, font=UI_S, padx=4, cursor="hand2",
                      activebackground=BG2).pack(side="right")
            return

        # primitive value row
        self._render_primitive_row(parent, tab, root_data, cat_key,
                                   field_key, field_val, container_dict)

    def _render_primitive_row(self, parent, tab, root_data, cat_key,
                               field_key, field_val, container_dict):
        row = tk.Frame(parent, bg=BG)
        row.pack(fill="x", padx=8, pady=1)

        # key label (editable on double-click? keep simple: just label)
        tk.Label(row, text=field_key, bg=BG, fg=FG2, font=UI_S,
                 width=22, anchor="w").pack(side="left")

        # type tag
        if isinstance(field_val, bool):
            type_tag = "bool"
        elif isinstance(field_val, (int, float)):
            type_tag = "num"
        elif field_val is None:
            type_tag = "null"
        else:
            type_tag = "str"
        tk.Label(row, text=type_tag, bg=BG, fg=FG3, font=UI_T,
                 width=4, anchor="w").pack(side="left")

        # value widget
        if isinstance(field_val, bool):
            var = tk.BooleanVar(value=field_val)
            cb = tk.Checkbutton(row, variable=var, bg=BG,
                                activebackground=BG, selectcolor=BG,
                                relief="flat", bd=0, cursor="hand2")
            cb.pack(side="left")
            def _save_bool(v=var, k=field_key, d=container_dict, t=tab, r=root_data):
                d[k] = v.get()
                self._form_flush(t, r, silent=True)
            var.trace_add("write", lambda *_, cb=_save_bool: cb())
        else:
            var = tk.StringVar(value="" if field_val is None else str(field_val))
            width = 28 if type_tag == "str" else 16
            e = tk.Entry(row, textvariable=var, bg=BG, fg=FG,
                         insertbackground=FG, relief="flat", bd=1,
                         font=("Courier New", 9), highlightthickness=0,
                         width=width)
            e.pack(side="left", fill="x", expand=True, padx=(0,4))
            def _save(v=var, k=field_key, d=container_dict, t=tab, r=root_data):
                raw = v.get()
                if raw == "null":  d[k] = None
                elif raw == "true": d[k] = True
                elif raw == "false": d[k] = False
                else:
                    try: d[k] = int(raw)
                    except ValueError:
                        try: d[k] = float(raw)
                        except ValueError: d[k] = raw
                self._form_flush(t, r, silent=True)
            var.trace_add("write", lambda *_, cb=_save: cb())

        # delete button
        def _del(k=field_key, d=container_dict, t=tab, r=root_data):
            del d[k]
            self._form_flush(t, r)
        tk.Button(row, text="×", command=_del, bg=BG, fg=FG3,
                  relief="flat", bd=0, font=UI_S, padx=4,
                  cursor="hand2", activebackground=BG2).pack(side="right")

    def _form_flush(self, tab, data, silent=False):
        """Write data back to the tab's JSON text and sync everything."""
        new_text = json.dumps(data, indent=4, ensure_ascii=False)
        tab._full_text = new_text
        tab.modified = True
        self._refresh_tab_lbl(tab)
        # sync raw editor
        tab.editor.delete("1.0", "end")
        tab.editor.insert("1.0", new_text)
        self._highlight(tab)
        self._update_ln(tab)
        if not silent:
            self._update_tree()
            self._refresh_planet()
            self._rebuild_cat_bar(reset=True)
        tab._form_canvas.configure(scrollregion=tab._form_canvas.bbox("all"))

    def _color_flush(self, tab, data):
        """Lightweight flush for color slider drags — only writes JSON text, no UI rebuild."""
        new_text = json.dumps(data, indent=4, ensure_ascii=False)
        tab._full_text = new_text
        tab.modified = True
        self._refresh_tab_lbl(tab)
        tab.editor.delete("1.0", "end")
        tab.editor.insert("1.0", new_text)

    def _edit_dict_item_dialog(self, tab, root_data, cat_key, lst, idx):
        """Open a simple edit dialog for a dict inside an array."""
        item = lst[idx]
        dlg = tk.Toplevel(self)
        dlg.title(f"Edit item [{idx}]")
        dlg.configure(bg=BG)
        dlg.geometry("440x480")
        dlg.grab_set()

        tk.Label(dlg, text=f"Editing  {cat_key}[{idx}]",
                 bg=BG2, fg=FG2, font=UI, padx=10, pady=6,
                 anchor="w").pack(fill="x")
        tk.Frame(dlg, bg=BORDER, height=1).pack(fill="x")

        # scrollable inner area
        scroll_f = tk.Frame(dlg, bg=BG)
        scroll_f.pack(fill="both", expand=True)
        sy = tk.Scrollbar(scroll_f, orient="vertical", bg=BG2, troughcolor=BG2,
                          relief="flat", bd=0)
        sy.pack(side="right", fill="y")
        canvas = tk.Canvas(scroll_f, bg=BG, bd=0, highlightthickness=0,
                           yscrollcommand=sy.set)
        canvas.pack(side="left", fill="both", expand=True)
        sy.config(command=canvas.yview)
        inner = tk.Frame(canvas, bg=BG)
        win = canvas.create_window((0, 0), window=inner, anchor="nw")
        inner.bind("<Configure>", lambda e: canvas.configure(
            scrollregion=canvas.bbox("all")))
        canvas.bind("<Configure>", lambda e: canvas.itemconfig(win, width=e.width))

        entries = {}
        for k, v in item.items():
            if self._is_color_dict(v):
                # inline color widget — edits v in-place
                self._render_color_widget(inner, tab, root_data, k, v, item)
            else:
                row = tk.Frame(inner, bg=BG)
                row.pack(fill="x", padx=10, pady=2)
                tk.Label(row, text=k, bg=BG, fg=FG2, font=UI_S,
                         width=18, anchor="w").pack(side="left")
                var = tk.StringVar(value="" if v is None else str(v))
                tk.Entry(row, textvariable=var, bg=BG, fg=FG,
                         insertbackground=FG, relief="flat", bd=1,
                         font=("Courier New", 9), highlightthickness=0
                         ).pack(side="left", fill="x", expand=True)
                entries[k] = var

        # add field row
        add_row = tk.Frame(dlg, bg=BG2)
        add_row.pack(fill="x")
        add_key_v = tk.StringVar()
        tk.Entry(add_row, textvariable=add_key_v, bg=BG, fg=FG,
                 relief="flat", bd=1, font=UI_S, width=16,
                 insertbackground=FG, highlightthickness=0
                 ).pack(side="left", padx=6, pady=4)
        def _add_field_dlg():
            k = add_key_v.get().strip()
            if not k: return
            item[k] = ""
            entries[k] = tk.StringVar()
            row = tk.Frame(inner, bg=BG)
            row.pack(fill="x", padx=10, pady=2)
            tk.Label(row, text=k, bg=BG, fg=FG2, font=UI_S,
                     width=18, anchor="w").pack(side="left")
            tk.Entry(row, textvariable=entries[k], bg=BG, fg=FG,
                     insertbackground=FG, relief="flat", bd=1,
                     font=("Courier New", 9), highlightthickness=0
                     ).pack(side="left", fill="x", expand=True)
            add_key_v.set("")
        tk.Button(add_row, text="+ Add field", command=_add_field_dlg,
                  bg=BG2, fg=FG2, relief="flat", bd=0, font=UI_S,
                  padx=8, cursor="hand2", activebackground=BG3).pack(side="left")

        def _save_close():
            for k, var in entries.items():
                raw = var.get()
                if raw == "null": item[k] = None
                elif raw == "true": item[k] = True
                elif raw == "false": item[k] = False
                else:
                    try: item[k] = int(raw)
                    except ValueError:
                        try: item[k] = float(raw)
                        except ValueError: item[k] = raw
            self._form_flush(tab, root_data)
            dlg.destroy()

        btn_row = tk.Frame(dlg, bg=BG2)
        btn_row.pack(fill="x", pady=4)
        tk.Button(btn_row, text="Save & Close", command=_save_close,
                  bg=BG3, fg=FG, relief="flat", bd=0, font=UI,
                  padx=14, pady=4, activebackground=BG4,
                  cursor="hand2").pack(side="right", padx=8)
        tk.Button(btn_row, text="Cancel", command=dlg.destroy,
                  bg=BG2, fg=FG2, relief="flat", bd=0, font=UI_S,
                  padx=10, pady=4, activebackground=BG3,
                  cursor="hand2").pack(side="right")
        dlg.wait_window()

    def _edit_list_dialog(self, tab, root_data, field_key, lst, container):
        """Dedicated list editor dialog."""
        dlg = tk.Toplevel(self)
        dlg.title(f"Edit array: {field_key}")
        dlg.configure(bg=BG)
        dlg.geometry("440x400")
        dlg.grab_set()

        tk.Label(dlg, text=f"Array  \"{field_key}\"",
                 bg=BG2, fg=FG2, font=UI, padx=10, pady=6,
                 anchor="w").pack(fill="x")
        tk.Frame(dlg, bg=BORDER, height=1).pack(fill="x")

        inner = tk.Frame(dlg, bg=BG)
        inner.pack(fill="both", expand=True)

        entries = []

        def _repopulate():
            for w in inner.winfo_children(): w.destroy()
            entries.clear()
            for i, v in enumerate(lst):
                row = tk.Frame(inner, bg=BG)
                row.pack(fill="x", padx=10, pady=2)
                tk.Label(row, text=f"[{i}]", bg=BG, fg=FG3,
                         font=("Courier New", 8), width=4).pack(side="left")
                var = tk.StringVar(value=json.dumps(v) if isinstance(v, (dict,list)) else str(v))
                tk.Entry(row, textvariable=var, bg=BG, fg=FG,
                         insertbackground=FG, relief="flat", bd=1,
                         font=("Courier New", 9), highlightthickness=0
                         ).pack(side="left", fill="x", expand=True, padx=4)
                entries.append(var)
                def _del(idx=i):
                    del lst[idx]
                    _repopulate()
                tk.Button(row, text="×", command=_del, bg=BG, fg=FG3,
                          relief="flat", bd=0, font=UI_S, padx=4,
                          cursor="hand2", activebackground=BG2).pack(side="right")
        _repopulate()

        add_row = tk.Frame(dlg, bg=BG2)
        add_row.pack(fill="x")
        new_v = tk.StringVar()
        tk.Entry(add_row, textvariable=new_v, bg=BG, fg=FG,
                 insertbackground=FG, relief="flat", bd=1, font=UI_S,
                 highlightthickness=0, width=20).pack(side="left", padx=6, pady=4)
        def _add_item():
            raw = new_v.get()
            try: lst.append(json.loads(raw))
            except Exception: lst.append(raw)
            new_v.set("")
            _repopulate()
        tk.Button(add_row, text="+ Add item", command=_add_item,
                  bg=BG2, fg=FG2, relief="flat", bd=0, font=UI_S,
                  padx=8, cursor="hand2", activebackground=BG3).pack(side="left")

        def _save_close():
            new_lst = []
            for var in entries:
                raw = var.get()
                try: new_lst.append(json.loads(raw))
                except Exception: new_lst.append(raw)
            container[field_key] = new_lst
            self._form_flush(tab, root_data)
            dlg.destroy()

        btn_row = tk.Frame(dlg, bg=BG2)
        btn_row.pack(fill="x", pady=4)
        tk.Button(btn_row, text="Save & Close", command=_save_close,
                  bg=BG3, fg=FG, relief="flat", bd=0, font=UI,
                  padx=14, pady=4, activebackground=BG4,
                  cursor="hand2").pack(side="right", padx=8)
        tk.Button(btn_row, text="Cancel", command=dlg.destroy,
                  bg=BG2, fg=FG2, relief="flat", bd=0, font=UI_S,
                  padx=10, pady=4, activebackground=BG3,
                  cursor="hand2").pack(side="right")
        dlg.wait_window()

    # ── tab management ────────────────────────────────────────────────────────
    def new_tab(self, filepath=None, content=""):
        tab = Tab(filepath)
        # use default template for blank tabs
        if not content:
            content = json.dumps(DEFAULT_JSON, indent=4, ensure_ascii=False)
        tab._full_text = content
        self.tabs.append(tab)

        # outer frame placed in editor_stack
        outer = tk.Frame(self.editor_stack, bg=BG)
        outer.place(relx=0, rely=0, relwidth=1, relheight=1)
        tab._frame = outer

        # ── form view (default)
        form_outer = tk.Frame(outer, bg=BG)
        form_outer.place(relx=0, rely=0, relwidth=1, relheight=1)
        tab._form_frame = form_outer

        fc = tk.Canvas(form_outer, bg=BG, bd=0, highlightthickness=0)
        fy = tk.Scrollbar(form_outer, orient="vertical", bg=BG2, troughcolor=BG2,
                          activebackground=BG3, relief="flat", bd=0,
                          command=fc.yview)
        fc.configure(yscrollcommand=fy.set)
        fy.pack(side="right", fill="y")
        fc.pack(side="left", fill="both", expand=True)
        fi = tk.Frame(fc, bg=BG)
        fc.create_window((0,0), window=fi, anchor="nw",
                          tags=("inner",))
        fi.bind("<Configure>",
                lambda e, c=fc: c.configure(scrollregion=c.bbox("all")))
        fc.bind("<Configure>",
                lambda e, c=fc: c.itemconfig("inner", width=e.width))
        fc.bind("<MouseWheel>",
                lambda e, c=fc: c.yview_scroll(-1*(e.delta//120), "units"))
        fc.bind("<Button-4>",
                lambda e, c=fc: c.yview_scroll(-1, "units"))
        fc.bind("<Button-5>",
                lambda e, c=fc: c.yview_scroll(1, "units"))
        tab._form_canvas = fc
        tab._form_inner  = fi

        # ── raw view (hidden by default)
        raw_outer = tk.Frame(outer, bg=BG)
        tab._raw_frame = raw_outer

        ln = tk.Text(raw_outer, width=4, bg=BG2, fg=FG3, font=FONT,
                     state="disabled", bd=0, highlightthickness=0,
                     padx=6, pady=4, cursor="arrow", selectbackground=BG2)
        ln.pack(side="left", fill="y")
        tk.Frame(raw_outer, bg=BORDER, width=1).pack(side="left", fill="y")
        tab.ln_nums = ln

        sy = tk.Scrollbar(raw_outer, orient="vertical", bg=BG2, troughcolor=BG2,
                          activebackground=BG3, relief="flat", bd=0)
        sy.pack(side="right", fill="y")
        sx = tk.Scrollbar(raw_outer, orient="horizontal", bg=BG2, troughcolor=BG2,
                          activebackground=BG3, relief="flat", bd=0)
        sx.pack(side="bottom", fill="x")

        ed = tk.Text(raw_outer, bg=BG, fg=FG, insertbackground=FG,
                     selectbackground=SEL_BG, selectforeground=FG,
                     font=FONT, bd=0, highlightthickness=0,
                     undo=True, maxundo=300, wrap="none",
                     padx=12, pady=4, tabs=(40,),
                     yscrollcommand=lambda *a: (sy.set(*a), ln.yview_moveto(a[0])),
                     xscrollcommand=sx.set)
        ed.pack(side="left", fill="both", expand=True)
        sy.config(command=lambda *a: (ed.yview(*a), ln.yview(*a)))
        sx.config(command=ed.xview)
        tab.editor = ed

        ed.tag_config("key",        foreground="#222222")
        ed.tag_config("string",     foreground="#555555")
        ed.tag_config("number",     foreground="#333333")
        ed.tag_config("bool",       foreground="#111111")
        ed.tag_config("null",       foreground="#888888")
        ed.tag_config("error_line", background=ERR_BG)
        ed.tag_config("found",      background=SEL_BG)

        ed.insert("1.0", content)
        ed.bind("<<Modified>>",    lambda e, t=tab: self._on_modified(t))
        ed.bind("<KeyRelease>",    lambda e, t=tab: self._on_key(t))
        ed.bind("<ButtonRelease>", lambda e, t=tab: self._on_key(t))
        ed.edit_modified(False)

        self._add_tab_btn(tab)
        self.switch_tab(tab)
        return tab

    def _add_tab_btn(self, tab):
        f = tk.Frame(self.tab_bar, bg=BG2)
        f.pack(side="left")
        tab._tab_frame = f
        lbl = tk.Label(f, text=tab.short, bg=BG2, fg=FG2, font=UI,
                       padx=10, pady=6, cursor="hand2")
        lbl.pack(side="left")
        lbl.bind("<Button-1>", lambda e, t=tab: self.switch_tab(t))
        tab._tab_lbl = lbl
        x = tk.Label(f, text="×", bg=BG2, fg=FG3, font=UI,
                     padx=4, pady=6, cursor="hand2")
        x.pack(side="left")
        x.bind("<Button-1>", lambda e, t=tab: self.close_tab(t))
        tab._tab_x = x

    def switch_tab(self, tab):
        if self.active and self.active._frame.winfo_exists():
            self.active._frame.lower()
            self.active._tab_frame.config(bg=BG2)
            self.active._tab_lbl.config(bg=BG2, fg=FG2)
            self.active._tab_x.config(bg=BG2)
        self.active = tab
        tab._frame.lift()
        tab._tab_frame.config(bg=BG)
        tab._tab_lbl.config(bg=BG, fg=FG)
        tab._tab_x.config(bg=BG)
        self._update_ln(tab)
        self._update_tree()
        self._refresh_planet()
        self._rebuild_cat_bar(reset=True)
        self._update_title()
        self._update_status()
        # sync view mode
        mode = self._view_mode.get()
        if mode == "form":
            tab._raw_frame.pack_forget()
            tab._form_frame.pack(fill="both", expand=True)
            self._rebuild_form(tab)
        else:
            tab._form_frame.pack_forget()
            tab._raw_frame.pack(fill="both", expand=True)

    def _next_tab(self):
        if len(self.tabs) < 2: return
        idx = self.tabs.index(self.active)
        self.switch_tab(self.tabs[(idx+1) % len(self.tabs)])

    def _refresh_tab_lbl(self, tab):
        tab._tab_lbl.config(text=tab.short)

    def close_tab(self, tab=None):
        tab = tab or self.active
        if not tab: return
        if tab.modified:
            ans = messagebox.askyesnocancel(
                "Unsaved changes", f"Save '{tab.title}' before closing?")
            if ans is None: return
            if ans: self._save_tab(tab)
        idx = self.tabs.index(tab)
        self.tabs.remove(tab)
        tab._tab_frame.destroy()
        tab._frame.destroy()
        if not self.tabs:
            self.new_tab(); return
        self.switch_tab(self.tabs[min(idx, len(self.tabs)-1)])

    # ── file I/O ──────────────────────────────────────────────────────────────
    def open_file(self):
        paths = filedialog.askopenfilenames(
            filetypes=[("JSON files","*.json"),("Text files","*.txt"),("All files","*.*")])
        for path in paths:
            for t in self.tabs:
                if t.filepath == path:
                    self.switch_tab(t); break
            else:
                try:
                    with open(path, "r", encoding="utf-8") as f:
                        content = f.read()
                    tab = self.new_tab(filepath=path, content=content)
                    tab.modified = False
                    tab._full_text = content
                    tab.editor.edit_modified(False)
                    self._refresh_tab_lbl(tab)
                    self._highlight(tab)
                    self._rebuild_cat_bar(reset=True)
                    self._rebuild_form(tab)
                    self._set_status(f"Opened  {path}")
                    self.console_log(f"Opened: {path}\n", "ok")
                except Exception as ex:
                    messagebox.showerror("Error", str(ex))

    def save_file(self):
        self.active and self._save_tab(self.active)

    def save_as(self):
        self.active and self._save_tab_as(self.active)

    def _save_tab(self, tab):
        if not tab.filepath: self._save_tab_as(tab)
        else: self._write(tab, tab.filepath)

    def _save_tab_as(self, tab):
        path = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON files","*.json"),("Text files","*.txt"),("All files","*.*")])
        if path: self._write(tab, path)

    def _write(self, tab, path):
        try:
            content = tab._full_text or tab.editor.get("1.0", "end-1c")
            with open(path, "w", encoding="utf-8") as f:
                f.write(content)
            tab.filepath = path
            tab.modified = False
            self._refresh_tab_lbl(tab)
            self._update_title()
            self._set_status(f"Saved  {path}")
            self.console_log(f"Saved: {path}\n", "ok")
        except Exception as ex:
            messagebox.showerror("Error", str(ex))

    def _on_close(self):
        unsaved = [t for t in self.tabs if t.modified]
        if unsaved:
            names = "\n".join(f"  • {t.title}" for t in unsaved)
            ans = messagebox.askyesnocancel(
                "Unsaved changes", f"Save before exit?\n\n{names}")
            if ans is None: return
            if ans:
                for t in unsaved: self._save_tab(t)
        self.destroy()

    # ── editor events ─────────────────────────────────────────────────────────
    def _on_modified(self, tab):
        if tab.editor.edit_modified():
            tab.modified = True
            tab.editor.edit_modified(False)
            self._refresh_tab_lbl(tab)
            if tab is self.active:
                self._update_title()
                self._update_ln(tab)
                self._highlight(tab)
                self._update_tree()
                self._refresh_planet()
                try:
                    json.loads(tab.editor.get("1.0", "end-1c"))
                    tab._full_text = tab.editor.get("1.0", "end-1c")
                    self._rebuild_cat_bar(reset=True)
                except Exception:
                    pass

    def _on_key(self, tab):
        if tab is self.active: self._update_status()

    def _update_title(self):
        if self.active: self.title(f"{self.active.title}  —  JSON Editor")

    def _update_status(self):
        if not self.active: return
        try:
            ln, col = self.active.editor.index("insert").split(".")
            self.st_pos.config(text=f"Ln {ln}, Col {int(col)+1}")
        except Exception: pass
        self.st_file.config(text=self.active.filepath or "")

    def _set_status(self, msg, color=FG2):
        self.st_msg.config(text=msg, fg=color)

    def _update_ln(self, tab):
        content = tab.editor.get("1.0", "end-1c")
        nums = "\n".join(str(i) for i in range(1, content.count("\n")+2))
        tab.ln_nums.config(state="normal")
        tab.ln_nums.delete("1.0", "end")
        tab.ln_nums.insert("1.0", nums)
        tab.ln_nums.config(state="disabled")

    # ── syntax highlight ──────────────────────────────────────────────────────
    def _highlight(self, tab):
        ed = tab.editor
        for tag in ("key","string","number","bool","null"):
            ed.tag_remove(tag, "1.0", "end")
        text = ed.get("1.0", "end-1c")
        for tag, pat in [
            ("key",    r'"([^"\\]|\\.)*"\s*:'),
            ("string", r'(?<![:\w])\s*"([^"\\]|\\.)*"'),
            ("number", r'\b-?(?:0|[1-9]\d*)(?:\.\d+)?(?:[eE][+-]?\d+)?\b'),
            ("bool",   r'\b(?:true|false)\b'),
            ("null",   r'\bnull\b'),
        ]:
            for m in re.finditer(pat, text):
                ed.tag_add(tag, f"1.0+{m.start()}c", f"1.0+{m.end()}c")

    # ── tree view ─────────────────────────────────────────────────────────────
    def _update_tree(self):
        self.tree.delete(*self.tree.get_children())
        if not self.active: return
        try:
            obj = json.loads(self.active._full_text or "{}")
            self._pop_tree("", obj, "root")
        except Exception:
            self.tree.insert("", "end", text="(invalid JSON)")

    def _pop_tree(self, parent, obj, label):
        if isinstance(obj, dict):
            node = self.tree.insert(parent, "end", text=f"{{}} {label}", open=True)
            for k, v in obj.items(): self._pop_tree(node, v, k)
        elif isinstance(obj, list):
            node = self.tree.insert(parent, "end",
                                    text=f"[] {label}  ({len(obj)})",
                                    open=len(obj)<=15)
            for i, v in enumerate(obj): self._pop_tree(node, v, str(i))
        else:
            disp = str(obj)
            self.tree.insert(parent, "end",
                             text=f"{label}: {disp[:44]+'…' if len(disp)>44 else disp}")

    # ── category checklist helpers ────────────────────────────────────────────
    def _rebuild_cat_bar(self, reset=False):
        if not hasattr(self, '_cat_list_inner'):
            return
        for w in self._cat_list_inner.winfo_children():
            w.destroy()

        old_vars = {} if reset else self._cat_vars
        self._cat_vars = {}

        try:
            data = json.loads(self.active._full_text if self.active else "{}")
            present = set(data.keys()) if isinstance(data, dict) else set()
        except Exception:
            present = set()

        for key in self.KNOWN_CATS:
            locked  = key in self.LOCKED_CATS
            in_file = key in present

            # preserve checked state; default on if in file, off if not
            if key in old_vars:
                checked = old_vars[key].get() if in_file else False
            else:
                checked = in_file

            var = tk.BooleanVar(value=checked)
            self._cat_vars[key] = var

            row = tk.Frame(self._cat_list_inner, bg=BG)
            row.pack(fill="x", padx=6, pady=1)

            if locked:
                tk.Label(row, text="✓  " + key, bg=BG, fg=FG3,
                         font=UI_T, anchor="w", padx=2).pack(side="left", fill="x", expand=True)
                tk.Label(row, text="●", bg=BG, fg=BG4,
                         font=UI_T, padx=4).pack(side="right")
            elif not in_file:
                # not in file — show greyed, no checkbox interaction
                tk.Label(row, text="○  " + key, bg=BG, fg=FG3,
                         font=UI_T, anchor="w", padx=2).pack(side="left")
            else:
                cb = tk.Checkbutton(
                    row, text=key, variable=var,
                    bg=BG, fg=FG,
                    selectcolor=BG,
                    activebackground=BG, activeforeground=FG,
                    font=UI_T, relief="flat", bd=0,
                    padx=2, pady=1, cursor="hand2",
                    command=lambda k=key, v=var: self._cat_toggle(k, v))
                cb.pack(anchor="w", fill="x")

        # rebuild hidden set from current var states
        self._cat_hidden = {
            k for k, v in self._cat_vars.items()
            if not v.get() and k not in self.LOCKED_CATS
        }

        if hasattr(self, '_cat_canvas_ref'):
            self._cat_list_inner.update_idletasks()
            self._cat_canvas_ref.configure(
                scrollregion=self._cat_canvas_ref.bbox("all"))

    def _cat_toggle(self, key, var):
        if var.get():
            self._cat_hidden.discard(key)
        else:
            self._cat_hidden.add(key)
        # only refresh the form content, not the checklist itself
        if self._view_mode.get() == "form" and self.active:
            self._rebuild_form(self.active)

    def _cat_all_on(self):
        try:
            data = json.loads(self.active._full_text if self.active else "{}")
            present = set(data.keys()) if isinstance(data, dict) else set()
        except Exception:
            present = set()
        for k, v in self._cat_vars.items():
            if k not in self.LOCKED_CATS and k in present:
                v.set(True)
        self._cat_hidden.clear()
        if self._view_mode.get() == "form" and self.active:
            self._rebuild_form(self.active)

    def _cat_all_off(self):
        try:
            data = json.loads(self.active._full_text if self.active else "{}")
            present = set(data.keys()) if isinstance(data, dict) else set()
        except Exception:
            present = set()
        for k, v in self._cat_vars.items():
            if k not in self.LOCKED_CATS and k in present:
                v.set(False)
                self._cat_hidden.add(k)
        if self._view_mode.get() == "form" and self.active:
            self._rebuild_form(self.active)

    # ── JSON ops ──────────────────────────────────────────────────────────────
    def _text(self):
        return self.active._full_text if self.active else ""

    def _set_text(self, text):
        if not self.active: return
        self.active._full_text = text
        self.active.editor.delete("1.0","end")
        self.active.editor.insert("1.0", text)
        self._highlight(self.active)
        self._update_ln(self.active)
        self._update_tree()
        self._refresh_planet()
        self._rebuild_cat_bar(reset=True)
        if self._view_mode.get() == "form":
            self._rebuild_form(self.active)

    def validate_json(self):
        if not self.active: return
        ed = self.active.editor
        ed.tag_remove("error_line","1.0","end")
        try:
            json.loads(self._text())
            self.st_json.config(text="✓ Valid JSON", fg=OK_FG)
            self._set_status("JSON is valid", OK_FG)
            self.console_log("Validate: OK\n", "ok")
        except json.JSONDecodeError as e:
            ed.tag_add("error_line", f"{e.lineno}.0", f"{e.lineno}.end")
            ed.see(f"{e.lineno}.0")
            self.st_json.config(text="✗ Invalid JSON", fg=ERR_FG)
            self._set_status(f"JSON error  line {e.lineno}: {e.msg}", ERR_FG)
            self.console_log(f"Validate: ERROR  line {e.lineno}: {e.msg}\n","error")

    def format_json(self):
        try:
            self._set_text(json.dumps(json.loads(self._text()), indent=4, ensure_ascii=False))
            self.st_json.config(text="✓ Valid JSON", fg=OK_FG)
            self._set_status("Formatted")
        except json.JSONDecodeError as e:
            self._set_status(f"Cannot format — {e.msg}", ERR_FG)

    def minify_json(self):
        try:
            self._set_text(json.dumps(json.loads(self._text()), separators=(",",":"), ensure_ascii=False))
            self.st_json.config(text="✓ Valid JSON", fg=OK_FG)
            self._set_status("Minified")
        except json.JSONDecodeError as e:
            self._set_status(f"Cannot minify — {e.msg}", ERR_FG)

    # ── planet panel ──────────────────────────────────────────────────────────
    def _refresh_planet(self):
        for w in self.planet_inner.winfo_children(): w.destroy()
        try:
            data = json.loads(self._text())
        except Exception:
            tk.Label(self.planet_inner, text="(invalid JSON)",
                     bg=BG, fg=FG3, font=UI, padx=10, pady=8).pack(anchor="w")
            return

        def _sec(title):
            tk.Frame(self.planet_inner, bg=BORDER, height=1).pack(fill="x", pady=(8,0))
            tk.Label(self.planet_inner, text=title, bg=BG2, fg=FG3,
                     font=UI_T, anchor="w", padx=10, pady=3).pack(fill="x")

        def _row(label, value, color=FG2):
            f = tk.Frame(self.planet_inner, bg=BG)
            f.pack(fill="x", padx=10, pady=1)
            tk.Label(f, text=label, bg=BG, fg=FG3, font=UI_T,
                     width=16, anchor="w").pack(side="left")
            tk.Label(f, text=str(value), bg=BG, fg=color,
                     font=UI_S, anchor="w").pack(side="left")

        base   = data.get("BASE_DATA", {})
        mcolor = base.get("mapColor", {})
        hex_p  = rgba_to_hex(mcolor)

        c = tk.Canvas(self.planet_inner, width=70, height=70, bg=BG,
                      bd=0, highlightthickness=0)
        c.pack(pady=(10,2))
        c.create_oval(6, 6, 64, 64, fill=hex_p, outline=BORDER, width=1)

        name = ""
        if self.active and self.active.filepath:
            name = os.path.splitext(os.path.basename(self.active.filepath))[0]
        if name:
            tk.Label(self.planet_inner, text=name, bg=BG, fg=FG, font=UI_B).pack()
        tk.Label(self.planet_inner, text=f"v{data.get('version','?')}",
                 bg=BG, fg=FG3, font=UI_T).pack(pady=(0,4))

        if base:
            _sec("BASE DATA")
            r = base.get("radius","?")
            _row("Radius", f"{r:,.0f} m" if isinstance(r,(int,float)) else r)
            g = base.get("gravity","?")
            _row("Gravity", f"{g} m/s²")
            if mcolor: _swatch_frame(self.planet_inner, "Map color", mcolor)

        orbit = data.get("ORBIT_DATA",{})
        if orbit:
            _sec("ORBIT")
            _row("Parent",   orbit.get("parent","?"))
            sma = orbit.get("semiMajorAxis",0)
            _row("SMA",      f"{sma:,.0f} m")
            _row("Eccent.",  orbit.get("eccentricity","?"))
            d = orbit.get("direction",1)
            _row("Direction","Prograde" if d==1 else "Retrograde")

        atm = data.get("ATMOSPHERE_PHYSICS_DATA",{})
        if atm:
            _sec("ATMOSPHERE")
            _row("Height",  f"{atm.get('height','?'):,} m")
            _row("Density", atm.get("density","?"))

        rings = data.get("RINGS_DATA",{})
        if rings:
            _sec("RINGS")
            sr, er = rings.get("startRadius",0), rings.get("endRadius",0)
            _row("Inner", f"{sr:,.0f} m")
            _row("Outer", f"{er:,.0f} m")
            rc = rings.get("mapColor",{})
            if rc: _swatch_frame(self.planet_inner, "Ring color", rc)

        ach = data.get("ACHIEVEMENT_DATA",{})
        if ach:
            _sec("ACHIEVEMENTS")
            af = tk.Frame(self.planet_inner, bg=BG)
            af.pack(fill="x", padx=10, pady=4)
            for n,v in ach.items():
                tk.Label(af, text=("✓ " if v else "○ ")+n, bg=BG,
                         fg=OK_FG if v else FG3, font=UI_T,
                         padx=2).pack(side="left")

        lms = data.get("LANDMARKS",[])
        _sec("LANDMARKS")
        if lms:
            for lm in lms:
                lf = tk.Frame(self.planet_inner, bg=BG)
                lf.pack(fill="x", padx=10, pady=1)
                tk.Label(lf, text="📍", bg=BG, font=UI_T).pack(side="left")
                tk.Label(lf, text=f" {lm.get('name','?')}", bg=BG, fg=FG,
                         font=UI_S).pack(side="left")
                tk.Label(lf, text=f"  {lm.get('startAngle','?')}°–{lm.get('endAngle','?')}°",
                         bg=BG, fg=FG3, font=UI_T).pack(side="left")
        else:
            tk.Label(self.planet_inner, text="  (none)", bg=BG, fg=FG3,
                     font=UI_T, padx=10, pady=2, anchor="w").pack(fill="x")

        self.planet_inner.update_idletasks()
        self._pp_canvas.configure(scrollregion=self._pp_canvas.bbox("all"))

    # ── planet edit helpers ───────────────────────────────────────────────────
    def _parse_or_warn(self):
        try: return json.loads(self._text())
        except json.JSONDecodeError as e:
            messagebox.showerror("Invalid JSON", f"Fix errors first.\n{e.msg}")
            return None

    # ── presets ───────────────────────────────────────────────────────────────
    def apply_preset(self):
        names = list(PRESETS.keys())

        dlg = tk.Toplevel(self)
        dlg.title("Apply Preset")
        dlg.geometry("380x" + str(60 + len(names) * 38 + 60))
        dlg.configure(bg=BG)
        dlg.resizable(False, False)
        dlg.grab_set()

        tk.Label(dlg, text="Choose a preset template:", bg=BG, fg=FG2,
                 font=UI, padx=16, anchor="w").pack(fill="x", pady=(14, 6))
        tk.Frame(dlg, bg=BORDER, height=1).pack(fill="x")

        selected = {"name": None}

        btn_frames = {}
        for name in names:
            f = tk.Frame(dlg, bg=BG, cursor="hand2")
            f.pack(fill="x", padx=12, pady=3)
            btn_frames[name] = f

            def _select(n=name):
                selected["name"] = n
                for nm, fr in btn_frames.items():
                    fr.config(bg=BG4 if nm == n else BG)
                    for w in fr.winfo_children():
                        w.config(bg=BG4 if nm == n else BG)
                ok_btn.config(state="normal")

            icon = "🪐" if "Gas" in name else ("🌍" if "Rocky" in name else "🌑")
            tk.Label(f, text=f"  {icon}  {name}", bg=BG, fg=FG,
                     font=UI, anchor="w", pady=6, padx=4).pack(side="left", fill="x", expand=True)
            f.bind("<Button-1>", lambda e, n=name: _select(n))
            for w in f.winfo_children():
                w.bind("<Button-1>", lambda e, n=name: _select(n))

        tk.Frame(dlg, bg=BORDER, height=1).pack(fill="x", pady=(8, 0))

        note = tk.Label(dlg, text="⚠ This will replace the current tab's content.",
                        bg=BG, fg=WARN_FG, font=UI_S, padx=16, anchor="w")
        note.pack(fill="x", pady=(4, 0))

        result = {"ok": False}
        def _ok(*_):
            if not selected["name"]: return
            result["ok"] = True; dlg.destroy()
        def _cancel(*_): dlg.destroy()

        br = tk.Frame(dlg, bg=BG)
        br.pack(fill="x", padx=16, pady=10)
        ok_btn = tk.Button(br, text="Apply", command=_ok, bg=BG3, fg=FG,
                           relief="flat", bd=0, font=UI, padx=14, pady=4,
                           activebackground=BG4, cursor="hand2", state="disabled")
        ok_btn.pack(side="right", padx=(4, 0))
        tk.Button(br, text="Cancel", command=_cancel, bg=BG2, fg=FG2,
                  relief="flat", bd=0, font=UI, padx=10, pady=4,
                  activebackground=BG3, cursor="hand2").pack(side="right")
        dlg.bind("<Escape>", _cancel)
        dlg.wait_window()

        if not result["ok"] or not selected["name"]: return
        preset_data = PRESETS[selected["name"]]
        self._set_text(json.dumps(preset_data, indent=4, ensure_ascii=False))
        self._rebuild_cat_bar(reset=True)
        self._set_status(f"Preset applied: {selected['name']}")
        self.console_log(f"Preset applied: {selected['name']}\n", "ok")

    def add_field(self):
        data = self._parse_or_warn()
        if not data: return
        keys = [k for k in data if isinstance(data[k], dict)]
        if not keys:
            messagebox.showinfo("Add Field", "No categories to add a field to.")
            return
        cat = simpledialog.askstring("Add Field",
            "Category name:\n" + "\n".join(f"  • {k}" for k in keys), parent=self)
        if not cat or cat not in data: return
        fname = simpledialog.askstring("Add Field", f"Field name in {cat}:", parent=self)
        if not fname: return
        data[cat][fname] = ""
        self._set_text(json.dumps(data, indent=4, ensure_ascii=False))
        self._set_status(f"Field '{fname}' added to {cat}")

    def add_array(self):
        data = self._parse_or_warn()
        if not data: return
        keys = [k for k in data if isinstance(data[k], dict)]
        cat = simpledialog.askstring("Add Array",
            "Category name:\n" + "\n".join(f"  • {k}" for k in keys), parent=self)
        if not cat or cat not in data: return
        aname = simpledialog.askstring("Add Array", f"Array name in {cat}:", parent=self)
        if not aname: return
        data[cat][aname] = []
        self._set_text(json.dumps(data, indent=4, ensure_ascii=False))
        self._set_status(f"Array '{aname}' added to {cat}")

    def add_category(self):
        data = self._parse_or_warn()
        if not isinstance(data, dict): return

        # Only show categories not already present
        available = [k for k in self.KNOWN_CATS if k not in data]
        if not available:
            messagebox.showinfo("Add Category", "All categories are already present.")
            return

        dlg = tk.Toplevel(self)
        dlg.title("Add Category")
        dlg.geometry("340x" + str(min(80 + len(available) * 30, 420)))
        dlg.configure(bg=BG)
        dlg.resizable(False, False)
        dlg.grab_set()

        tk.Label(dlg, text="Select categories to add:", bg=BG, fg=FG2,
                 font=UI, padx=16, anchor="w").pack(fill="x", pady=(12, 4))
        tk.Frame(dlg, bg=BORDER, height=1).pack(fill="x")

        checks = {}
        for cat in available:
            var = tk.BooleanVar(value=False)
            checks[cat] = var
            row = tk.Frame(dlg, bg=BG)
            row.pack(fill="x", padx=16, pady=2)
            tk.Checkbutton(row, text=cat, variable=var,
                           bg=BG, fg=FG, selectcolor=BG,
                           activebackground=BG, activeforeground=FG,
                           font=("Courier New", 9), relief="flat", bd=0,
                           cursor="hand2").pack(anchor="w")

        tk.Frame(dlg, bg=BORDER, height=1).pack(fill="x", pady=(8, 0))
        result = {"ok": False}
        def _ok(*_): result["ok"] = True; dlg.destroy()
        def _cancel(*_): dlg.destroy()

        br = tk.Frame(dlg, bg=BG)
        br.pack(fill="x", padx=16, pady=10)
        tk.Button(br, text="Add Selected", command=_ok, bg=BG3, fg=FG,
                  relief="flat", bd=0, font=UI, padx=14, pady=4,
                  activebackground=BG4, cursor="hand2").pack(side="right", padx=(4,0))
        tk.Button(br, text="Cancel", command=_cancel, bg=BG2, fg=FG2,
                  relief="flat", bd=0, font=UI, padx=10, pady=4,
                  activebackground=BG3, cursor="hand2").pack(side="right")
        dlg.bind("<Escape>", _cancel)
        dlg.wait_window()

        if not result["ok"]: return
        selected = [k for k, v in checks.items() if v.get()]
        if not selected: return

        # Insert each selected category in KNOWN_CATS order
        items = dict(data)
        for cat in self.KNOWN_CATS:
            if cat in selected:
                items[cat] = [] if cat == "LANDMARKS" else {}
        # Rebuild in canonical order (present first in original order, then new ones appended)
        merged = {k: data[k] for k in data}
        for cat in self.KNOWN_CATS:
            if cat in selected:
                merged[cat] = [] if cat == "LANDMARKS" else {}

        self._set_text(json.dumps(merged, indent=4, ensure_ascii=False))
        for cat in selected:
            self.console_log(f"Added category: {cat}\n", "ok")

    def _remove_cat_direct(self, key):
        data = self._parse_or_warn()
        if not data: return
        if key in self.LOCKED_CATS:
            messagebox.showwarning("Locked", f"'{key}' cannot be removed."); return
        if not messagebox.askyesno("Remove Category",
            f"Remove '{key}' and all its contents?"): return
        del data[key]
        self._set_text(json.dumps(data, indent=4, ensure_ascii=False))
        self.console_log(f"Removed category: {key}\n", "warn")

    def remove_category(self):
        data = self._parse_or_warn()
        if not isinstance(data, dict): return
        keys = [k for k in self.KNOWN_CATS if k in data and k not in self.LOCKED_CATS]
        if not keys:
            messagebox.showinfo("Remove Category", "No removable categories present."); return

        dlg = tk.Toplevel(self)
        dlg.title("Remove Category")
        dlg.configure(bg=BG)
        dlg.resizable(False, False)
        dlg.grab_set()

        tk.Label(dlg, text="Select to remove:", bg=BG, fg=FG2, font=UI,
                 padx=16, pady=12, anchor="w").pack(fill="x")
        lf = tk.Frame(dlg, bg=BG2, highlightthickness=1, highlightbackground=BORDER)
        lf.pack(fill="x", padx=16, pady=(0,8))
        sb = tk.Scrollbar(lf, orient="vertical", command=None,
                          bg=BG2, troughcolor=BG2, relief="flat", bd=0)
        sb.pack(side="right", fill="y")
        lb = tk.Listbox(lf, bg=BG2, fg=FG, font=("Courier New",10),
                        selectbackground=SEL_BG, relief="flat", bd=0,
                        highlightthickness=0, height=min(len(keys),12),
                        yscrollcommand=sb.set)
        sb.config(command=lb.yview)
        lb.pack(fill="x", padx=4, pady=4)
        for k in keys:
            v = data[k]
            hint = (f"  {{{len(v)} keys}}" if isinstance(v,dict) else
                    f"  [{len(v)} items]" if isinstance(v,list) else
                    f"  = {str(v)[:20]}")
            lb.insert("end", f"{k}{hint}")

        preview = tk.Label(dlg, text="", bg=ERR_BG, fg=ERR_FG,
                           font=UI_S, padx=16, pady=4, anchor="w")
        lb.bind("<<ListboxSelect>>",
                lambda e: preview.config(
                    text=f"Will remove: \"{keys[lb.curselection()[0]]}\"")
                if lb.curselection() else None)

        result = {"ok":False}
        def _ok(*_):
            if not lb.curselection():
                messagebox.showwarning("Nothing selected","Select a category.", parent=dlg); return
            result["ok"]=True; dlg.destroy()
        def _cancel(*_): dlg.destroy()

        br = tk.Frame(dlg, bg=BG)
        br.pack(fill="x", padx=16, pady=(4,12))
        tk.Button(br, text="Remove", command=_ok, bg=BG3, fg=ERR_FG,
                  relief="flat", bd=0, font=UI, padx=16, pady=4,
                  activebackground=BG4, cursor="hand2").pack(side="right", padx=(4,0))
        tk.Button(br, text="Cancel", command=_cancel, bg=BG2, fg=FG2,
                  relief="flat", bd=0, font=UI_S, padx=12, pady=4,
                  activebackground=BG3, cursor="hand2").pack(side="right")
        lb.bind("<Return>", _ok)
        dlg.bind("<Escape>", _cancel)
        lb.bind("<<ListboxSelect>>",
                lambda e: (preview.config(
                    text=f"Will remove: \"{keys[lb.curselection()[0]]}\""),
                    preview.pack(fill="x", padx=16, pady=(0,8)))
                if lb.curselection() else None)
        dlg.wait_window()
        if not result["ok"]: return
        sel = lb.curselection()
        if not sel: return
        key = keys[sel[0]]
        del data[key]
        self._set_text(json.dumps(data, indent=4, ensure_ascii=False))
        self.console_log(f"Removed category: {key}\n", "warn")

    def add_landmark(self):
        data = self._parse_or_warn()
        if data is None: return
        name = simpledialog.askstring("Add Landmark","Landmark name:", parent=self)
        if not name: return
        try:
            sa = float(simpledialog.askstring("Add Landmark","Start angle (°):", parent=self) or "")
            ea = float(simpledialog.askstring("Add Landmark","End angle (°):", parent=self) or "")
        except (TypeError,ValueError):
            messagebox.showerror("Error","Angles must be numbers."); return
        data.setdefault("LANDMARKS",[]).append({"name":name,"startAngle":sa,"endAngle":ea})
        self._set_text(json.dumps(data, indent=4, ensure_ascii=False))
        self.console_log(f"Added landmark: {name}  {sa}°–{ea}°\n","ok")

    def remove_landmark(self):
        data = self._parse_or_warn()
        if data is None: return
        lms = data.get("LANDMARKS",[])
        if not lms: messagebox.showinfo("Remove Landmark","No landmarks."); return
        names = [lm.get("name",f"#{i}") for i,lm in enumerate(lms)]
        choice = simpledialog.askstring("Remove Landmark",
            "Landmark to remove:\n"+"\n".join(f"  • {n}" for n in names), parent=self)
        if not choice: return
        before = len(lms)
        data["LANDMARKS"] = [lm for lm in lms if lm.get("name","")!=choice]
        if len(data["LANDMARKS"])==before:
            messagebox.showwarning("Not found",f"No landmark '{choice}'."); return
        self._set_text(json.dumps(data, indent=4, ensure_ascii=False))
        self.console_log(f"Removed landmark: {choice}\n","warn")

    def set_map_color(self):
        data = self._parse_or_warn()
        if data is None: return
        cur = data.get("BASE_DATA",{}).get("mapColor",{"r":0.5,"g":0.5,"b":0.5,"a":1.0})
        val = simpledialog.askstring("Set Map Color",
            f"r g b a  (0–1) or #rrggbb\nCurrent: {rgba_to_hex(cur)}", parent=self)
        if not val: return
        val = val.strip()
        try:
            if val.startswith("#"):
                h=val.lstrip("#"); r=int(h[0:2],16)/255; g=int(h[2:4],16)/255; b=int(h[4:6],16)/255; a=cur.get("a",1.0)
            else:
                pts=[float(x) for x in val.split()]; r,g,b=pts[0],pts[1],pts[2]; a=pts[3] if len(pts)>3 else cur.get("a",1.0)
        except Exception:
            messagebox.showerror("Error","Could not parse color."); return
        data.setdefault("BASE_DATA",{})["mapColor"]={"r":r,"g":g,"b":b,"a":a}
        self._set_text(json.dumps(data,indent=4,ensure_ascii=False))

    def scale_radius(self):
        data = self._parse_or_warn()
        if data is None: return
        cur = data.get("BASE_DATA",{}).get("radius",1.0)
        f_str = simpledialog.askstring("Scale Radius",
            f"Current: {cur:,.1f} m\nScale factor:", parent=self)
        if not f_str: return
        try: factor=float(f_str)
        except ValueError: messagebox.showerror("Error","Factor must be a number."); return
        data.setdefault("BASE_DATA",{})["radius"]=round(cur*factor,4)
        self._set_text(json.dumps(data,indent=4,ensure_ascii=False))
        self.console_log(f"Radius: {cur:,.1f} → {cur*factor:,.1f} m\n","ok")

    # ── run / eval ────────────────────────────────────────────────────────────
    def run_as_python(self):
        code = self._text()
        name = (self.active.filepath or "Untitled") if self.active else "?"
        self.console_log(f"\n--- run: {os.path.basename(name)} ---\n","echo")
        self._exec(code, name)

    def _run_code(self):
        if hasattr(self, '_code_editor'):
            code = self._code_editor.get("1.0", "end-1c")
            self._exec(code, "<code>")

    def _exec(self, code, filename="<run>"):
        self._exec_to(code, self.console_out, filename)

    def _exec_to(self, code, out_widget, filename="<code>"):
        ns = {**self._ns}
        self._inject_ns(ns)
        buf, ebuf = io.StringIO(), io.StringIO()
        old_o, old_e = sys.stdout, sys.stderr
        sys.stdout, sys.stderr = buf, ebuf
        try:
            exec(compile(code, filename, "exec"), ns)
        except Exception:
            traceback.print_exc()
        finally:
            sys.stdout, sys.stderr = old_o, old_e
        out_widget.config(state="normal")
        o, e = buf.getvalue(), ebuf.getvalue()
        if o: out_widget.insert("end", o)
        if e: out_widget.insert("end", e, "error")
        if not o and not e: out_widget.insert("end", "(no output)\n", "warn" if hasattr(out_widget,"tag_config") else ())
        out_widget.see("end")
        out_widget.config(state="disabled")

    def _inject_ns(self, ns):
        try: ns["json"] = json.loads(self._text())
        except Exception: ns["json"] = None
        ns["run"]    = self.run_as_python
        ns["clear"]  = self.clear_console

    # ── console I/O ───────────────────────────────────────────────────────────
    def console_log(self, text, tag=""):
        self.console_out.config(state="normal")
        self.console_out.insert("end", text, tag if tag else ())
        self.console_out.see("end")
        self.console_out.config(state="disabled")

    def clear_console(self):
        self.console_out.config(state="normal")
        self.console_out.delete("1.0","end")
        self.console_out.config(state="disabled")

    def _console_run(self, *_):
        expr = self._con_var.get().strip()
        if not expr: return
        self._history.append(expr)
        self._hist_idx = len(self._history)
        self._con_var.set("")
        ts = datetime.datetime.now().strftime("%H:%M:%S")
        self.console_log(f"[{ts}] ", "ts")
        self.console_log(f">>> {expr}\n", "echo")
        ns = {**self._ns}
        self._inject_ns(ns)
        buf = io.StringIO()
        old = sys.stdout; sys.stdout = buf
        try:
            try:
                result = eval(expr, ns)
                sys.stdout = old
                o = buf.getvalue()
                if o: self.console_log(o)
                if result is not None: self.console_log(repr(result)+"\n","ok")
            except SyntaxError:
                sys.stdout = old
                buf2 = io.StringIO(); sys.stdout = buf2
                try:
                    exec(compile(expr,"<console>","exec"), ns)
                    sys.stdout = old
                    o2 = buf2.getvalue()
                    if o2: self.console_log(o2)
                except Exception:
                    sys.stdout = old
                    self.console_log(traceback.format_exc(),"error")
        except Exception:
            sys.stdout = old
            self.console_log(traceback.format_exc(),"error")

    def _hist_up(self, *_):
        if not self._history: return
        self._hist_idx = max(0, self._hist_idx-1)
        self._con_var.set(self._history[self._hist_idx])
        self._con_input.icursor("end")

    def _hist_down(self, *_):
        if self._hist_idx >= len(self._history)-1:
            self._hist_idx = len(self._history); self._con_var.set(""); return
        self._hist_idx += 1
        self._con_var.set(self._history[self._hist_idx])
        self._con_input.icursor("end")

    # ── find ──────────────────────────────────────────────────────────────────
    def _toggle_find(self):
        if self.find_frame.winfo_ismapped():
            self.find_frame.pack_forget()
            if self.active: self.active.editor.tag_remove("found","1.0","end")
        else:
            self.find_frame.pack(fill="x", side="top", before=self.editor_stack)

    def _find_all(self):
        if not self.active: return []
        ed = self.active.editor
        ed.tag_remove("found","1.0","end")
        needle = self.find_var.get()
        if not needle: self.find_count.config(text=""); return []
        positions, start = [], "1.0"
        while True:
            pos = ed.search(needle, start, stopindex="end", nocase=True)
            if not pos: break
            end = f"{pos}+{len(needle)}c"
            ed.tag_add("found", pos, end)
            positions.append(pos); start = end
        self.find_count.config(text=f"{len(positions)} found" if positions else "not found")
        return positions

    def _find_next(self):
        pos = self._find_all()
        if not pos or not self.active: return
        ed, cur = self.active.editor, self.active.editor.index("insert")
        for p in pos:
            if ed.compare(p,">",cur): ed.mark_set("insert",p); ed.see(p); return
        ed.mark_set("insert",pos[0]); ed.see(pos[0])

    def _find_prev(self):
        pos = self._find_all()
        if not pos or not self.active: return
        ed, cur = self.active.editor, self.active.editor.index("insert")
        for p in reversed(pos):
            if ed.compare(p,"<",cur): ed.mark_set("insert",p); ed.see(p); return
        ed.mark_set("insert",pos[-1]); ed.see(pos[-1])

    # ── undo/redo ─────────────────────────────────────────────────────────────
    def _undo(self):
        try: self.active and self.active.editor.edit_undo()
        except tk.TclError: pass

    def _redo(self):
        try: self.active and self.active.editor.edit_redo()
        except tk.TclError: pass

    def eval_expr_dlg(self):
        expr = simpledialog.askstring("Evaluate",
            "Python expression ('json' = parsed file):", parent=self)
        if not expr: return
        ts = datetime.datetime.now().strftime("%H:%M:%S")
        self.console_log(f"[{ts}] ","ts")
        self.console_log(f">>> {expr}\n","echo")
        ns = {}; self._inject_ns(ns)
        buf = io.StringIO(); old=sys.stdout; sys.stdout=buf
        try:
            result = eval(expr, ns)
            sys.stdout=old
            o=buf.getvalue()
            if o: self.console_log(o)
            if result is not None: self.console_log(repr(result)+"\n","ok")
        except Exception:
            sys.stdout=old
            self.console_log(traceback.format_exc(),"error")


# ── entry point ───────────────────────────────────────────────────────────────
if __name__ == "__main__":
    app = JSONEditor()
    for arg in sys.argv[1:]:
        if os.path.isfile(arg):
            try:
                with open(arg, "r", encoding="utf-8") as f:
                    content = f.read()
                tab = app.new_tab(filepath=arg, content=content)
                tab.modified = False
                tab._full_text = content
                tab.editor.edit_modified(False)
                app._refresh_tab_lbl(tab)
                app._highlight(tab)
                app._rebuild_form(tab)
            except Exception as ex:
                print(f"Could not open {arg}: {ex}", file=sys.stderr)
    app.mainloop()
