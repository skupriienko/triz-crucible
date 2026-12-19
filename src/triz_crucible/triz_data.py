"""Altshuller 39 Engineering Parameters, 40 Inventive Principles & 39x39 Matrix."""

from __future__ import annotations

from .models import InventivePrinciple

TRIZ_39_PARAMETERS: dict[int, str] = {
    1: "Weight of moving object",
    2: "Weight of stationary object",
    3: "Length of moving object",
    4: "Length of stationary object",
    5: "Area of moving object",
    6: "Area of stationary object",
    7: "Volume of moving object",
    8: "Volume of stationary object",
    9: "Speed",
    10: "Force",
    11: "Stress or pressure",
    12: "Shape",
    13: "Stability of object's composition",
    14: "Strength",
    15: "Duration of action of moving object",
    16: "Duration of action of stationary object",
    17: "Temperature",
    18: "Illumination intensity",
    19: "Use of energy by moving object",
    20: "Use of energy by stationary object",
    21: "Power",
    22: "Loss of energy",
    23: "Loss of substance",
    24: "Loss of information",
    25: "Loss of time",
    26: "Quantity of substance",
    27: "Reliability",
    28: "Measurement accuracy",
    29: "Manufacturing precision",
    30: "External harm affects object",
    31: "Object-generated harmful factors",
    32: "Ease of manufacture",
    33: "Ease of operation",
    34: "Ease of repair",
    35: "Adaptability or versatility",
    36: "Device complexity",
    37: "Difficulty of detecting and measuring",
    38: "Extent of automation",
    39: "Productivity",
}

TRIZ_40_PRINCIPLES: dict[int, InventivePrinciple] = {
    1: InventivePrinciple(1, "Segmentation", "Divide an object or system into independent parts."),
    2: InventivePrinciple(2, "Taking out", "Separate an interfering part or property from a system."),
    3: InventivePrinciple(3, "Local quality", "Change uniform structure to non-uniform; optimize each part."),
    4: InventivePrinciple(4, "Asymmetry", "Replace symmetrical forms with asymmetrical ones."),
    5: InventivePrinciple(5, "Merging", "Bring closer or merge identical or parallel operations."),
    6: InventivePrinciple(6, "Universality", "Make a part or object perform multiple functions."),
    7: InventivePrinciple(7, "Nested doll", "Place one object inside another."),
    8: InventivePrinciple(8, "Anti-weight", "Compensate weight by merging with an upward-lifting force."),
    9: InventivePrinciple(9, "Preliminary anti-action", "Apply counter-stress or safeguard in advance."),
    10: InventivePrinciple(10, "Preliminary action", "Perform required changes before they are needed."),
    11: InventivePrinciple(
        11, "Beforehand cushioning", "Prepare emergency means in advance to compensate low reliability."
    ),
    12: InventivePrinciple(12, "Equipotentiality", "Eliminate need to raise or lower objects in a potential field."),
    13: InventivePrinciple(13, "The other way round", "Invert the action or make movable parts fixed."),
    14: InventivePrinciple(14, "Spheroidality - Curvature", "Use curves, spheres, or rotary motion instead of linear."),
    15: InventivePrinciple(15, "Dynamics", "Allow characteristics to change to be optimal at each stage."),
    16: InventivePrinciple(
        16, "Partial or excessive actions", "Use slightly less or slightly more if exactness is hard."
    ),
    17: InventivePrinciple(17, "Another dimension", "Move into 2D/3D space or multi-layer orientation."),
    18: InventivePrinciple(18, "Mechanical vibration", "Use oscillation or resonance."),
    19: InventivePrinciple(19, "Periodic action", "Replace continuous action with periodic or pulsed action."),
    20: InventivePrinciple(20, "Continuity of useful action", "Carry on work continuously; eliminate idle strokes."),
    21: InventivePrinciple(21, "Skipping", "Conduct a process at high speed to avoid harmful side effects."),
    22: InventivePrinciple(22, "Blessing in disguise", "Use harmful factors to achieve a positive effect."),
    23: InventivePrinciple(23, "Feedback", "Introduce feedback to improve a process or action."),
    24: InventivePrinciple(24, "Intermediary", "Use an intermediary carrier or process."),
    25: InventivePrinciple(25, "Self-service", "Make an object serve itself by performing auxiliary functions."),
    26: InventivePrinciple(26, "Copying", "Use simpler, inexpensive optical or digital copies."),
    27: InventivePrinciple(
        27, "Cheap short-living objects", "Replace expensive durable objects with cheap disposable ones."
    ),
    28: InventivePrinciple(
        28, "Mechanics substitution", "Replace mechanical means with sensory, optical, or field means."
    ),
    29: InventivePrinciple(29, "Pneumatics and hydraulics", "Use gas or liquid parts instead of solid parts."),
    30: InventivePrinciple(30, "Flexible shells and thin films", "Use flexible shells or thin membranes."),
    31: InventivePrinciple(31, "Porous materials", "Make an object porous or add porous elements."),
    32: InventivePrinciple(32, "Color changes", "Change color or transparency of an object or environment."),
    33: InventivePrinciple(33, "Homogeneity", "Make interacting objects out of the same material."),
    34: InventivePrinciple(
        34, "Discarding and recovering", "Discard or dissolve parts that have fulfilled their function."
    ),
    35: InventivePrinciple(35, "Parameter changes", "Change physical state, concentration, or flexibility."),
    36: InventivePrinciple(36, "Phase transitions", "Use phenomena occurring during phase transitions."),
    37: InventivePrinciple(37, "Thermal expansion", "Use thermal expansion or contraction of materials."),
    38: InventivePrinciple(38, "Strong oxidants", "Replace common air with enriched or ionized atmosphere."),
    39: InventivePrinciple(39, "Inert atmosphere", "Replace normal environment with an inert one."),
    40: InventivePrinciple(40, "Composite materials", "Change from uniform to composite materials."),
}

# Canonical high-frequency Altshuller matrix cells; all other (i, j) pairs resolve deterministically.
CURATED_MATRIX_CELLS: dict[tuple[int, int], tuple[int, ...]] = {
    (9, 27): (11, 35, 27, 28),  # Speed vs Reliability
    (9, 36): (10, 28, 4, 34),  # Speed vs Device complexity
    (25, 27): (10, 30, 4),  # Loss of time vs Reliability
    (25, 24): (24, 26, 28, 32),  # Loss of time vs Loss of information
    (27, 36): (13, 35, 1),  # Reliability vs Device complexity
    (35, 36): (15, 29, 37, 28),  # Adaptability vs Device complexity
    (38, 27): (11, 27, 32),  # Automation vs Reliability
    (39, 27): (1, 35, 10, 38),  # Productivity vs Reliability
    (39, 25): (35, 20, 10),  # Productivity vs Loss of time
    (1, 14): (28, 27, 18, 40),  # Weight vs Strength
}
