"""N.O.I.R. HSC Science Formula Vault.

Stores, searches, and renders scientific formulas and mathematical theorems
with LaTeX expressions and variable definitions.
"""

from __future__ import annotations

import json
from typing import Dict, List, Any, Optional
from backend.db.database import Database, get_database


DEFAULT_HSC_FORMULAS = [
    # ---- PHYSICS 1ST & 2ND PAPER ----
    {
        "formula_id": "phy_vec_01",
        "subject": "Physics",
        "chapter": "Vectors",
        "title": "Dot (Scalar) Product",
        "latex_expression": r"\vec{A} \cdot \vec{B} = |\vec{A}| |\vec{B}| \cos\theta = A_x B_x + A_y B_y + A_z B_z",
        "variables": {"A": "Magnitude of vector A", "B": "Magnitude of vector B", "theta": "Angle between vectors"},
        "description": "Calculates scalar product. If dot product is zero, vectors are mutually perpendicular.",
    },
    {
        "formula_id": "phy_vec_02",
        "subject": "Physics",
        "chapter": "Vectors",
        "title": "Cross (Vector) Product",
        "latex_expression": r"\vec{A} \times \vec{B} = (|\vec{A}| |\vec{B}| \sin\theta) \hat{\eta}",
        "variables": {"A": "Magnitude of A", "B": "Magnitude of B", "eta_hat": "Unit normal vector by right-hand rule"},
        "description": "Vector product. Area of parallelogram formed by A and B is |A x B|.",
    },
    {
        "formula_id": "phy_mech_01",
        "subject": "Physics",
        "chapter": "Newtonian Mechanics",
        "title": "Newton's Second Law & Momentum",
        "latex_expression": r"\vec{F} = \frac{d\vec{p}}{dt} = m\vec{a}",
        "variables": {"F": "Force (N)", "p": "Linear momentum (kg m/s)", "m": "Mass (kg)", "a": "Acceleration (m/s^2)"},
        "description": "Fundamental relation between net applied force and rate of change of momentum.",
    },
    {
        "formula_id": "phy_mech_02",
        "subject": "Physics",
        "chapter": "Newtonian Mechanics",
        "title": "Torque and Moment of Inertia",
        "latex_expression": r"\vec{\tau} = \vec{r} \times \vec{F} = I\vec{\alpha}",
        "variables": {"tau": "Torque (N m)", "r": "Position vector", "I": "Moment of inertia (kg m^2)", "alpha": "Angular acceleration (rad/s^2)"},
        "description": "Rotational analog of Newton's second law.",
    },
    {
        "formula_id": "phy_wep_01",
        "subject": "Physics",
        "chapter": "Work, Energy & Power",
        "title": "Work-Energy Theorem",
        "latex_expression": r"W_{net} = \Delta K = \frac{1}{2}m v_f^2 - \frac{1}{2}m v_i^2",
        "variables": {"W_net": "Net work done (J)", "K": "Kinetic energy (J)", "m": "Mass", "v": "Velocity"},
        "description": "The net work done by all forces equals the change in kinetic energy.",
    },
    {
        "formula_id": "phy_grav_01",
        "subject": "Physics",
        "chapter": "Gravitation & Gravity",
        "title": "Universal Law of Gravitation & Acceleration",
        "latex_expression": r"F = G \frac{m_1 m_2}{r^2}, \quad g = \frac{G M}{R^2}",
        "variables": {"G": "Gravitational constant (6.674e-11 N m^2/kg^2)", "M": "Mass of planet", "R": "Radius of planet"},
        "description": "Universal gravitational attraction force and surface gravitational acceleration.",
    },
    {
        "formula_id": "phy_thermo_01",
        "subject": "Physics",
        "chapter": "Thermodynamics",
        "title": "First Law of Thermodynamics & Carnot Efficiency",
        "latex_expression": r"dQ = dU + dW, \quad \eta = 1 - \frac{T_2}{T_1} = \frac{Q_1 - Q_2}{Q_1}",
        "variables": {"Q": "Heat absorbed/released", "U": "Internal energy", "W": "Work done by system", "T": "Absolute temperature (K)"},
        "description": "Conservation of thermal energy and maximum reversible Carnot cycle efficiency.",
    },
    {
        "formula_id": "phy_elec_01",
        "subject": "Physics",
        "chapter": "Current Electricity",
        "title": "Ohm's Law & Kirchhoff's Rules",
        "latex_expression": r"V = I R, \quad \sum I_{in} = \sum I_{out}, \quad \sum \mathcal{E} = \sum I R",
        "variables": {"V": "Potential difference (V)", "I": "Current (A)", "R": "Resistance (Ohms)", "E": "Electromotive force"},
        "description": "Ohm's law and Kirchhoff's Current and Voltage Laws for electrical circuit analysis.",
    },

    # ---- CHEMISTRY 1ST & 2ND PAPER ----
    {
        "formula_id": "chem_qual_01",
        "subject": "Chemistry",
        "chapter": "Qualitative Chemistry",
        "title": "Rydberg Formula for Hydrogen Spectrum",
        "latex_expression": r"\frac{1}{\lambda} = \bar{\nu} = R_H \left( \frac{1}{n_1^2} - \frac{1}{n_2^2} \right)",
        "variables": {"lambda": "Wavelength (m)", "R_H": "Rydberg constant (1.09678e7 m^-1)", "n1, n2": "Principal quantum numbers (n2 > n1)"},
        "description": "Calculates wavelengths of spectral emission lines (Lyman, Balmer, Paschen, Brackett, Pfund).",
    },
    {
        "formula_id": "chem_change_01",
        "subject": "Chemistry",
        "chapter": "Chemical Changes",
        "title": "Equilibrium Constants Relation & Henderson-Hasselbalch",
        "latex_expression": r"K_p = K_c (R T)^{\Delta n}, \quad \text{pH} = \text{p}K_a + \log\frac{[\text{Conjugate Base}]}{[\text{Weak Acid}]}",
        "variables": {"Kp, Kc": "Equilibrium constants", "R": "Gas constant (0.0821 L atm / mol K)", "Delta_n": "Moles gaseous products - reactants"},
        "description": "Gas equilibrium transformation and buffer solution pH determination.",
    },
    {
        "formula_id": "chem_quant_01",
        "subject": "Chemistry",
        "chapter": "Quantitative Chemistry",
        "title": "Ideal Gas Equation & Solution Concentration",
        "latex_expression": r"P V = n R T = \frac{w}{M} R T, \quad w = \frac{S \times M \times V_{mL}}{1000}",
        "variables": {"P": "Pressure", "V": "Volume", "S": "Molarity (mol/L)", "M": "Molar mass (g/mol)", "w": "Mass of solute (g)"},
        "description": "Ideal gas behavior and molar concentration calculations in solution preparation.",
    },
    {
        "formula_id": "chem_org_01",
        "subject": "Chemistry",
        "chapter": "Organic Chemistry",
        "title": "Markovnikov's & Saytzeff's Addition/Elimination Rules",
        "latex_expression": r"R-CH=CH_2 + HX \longrightarrow R-CH(X)-CH_3 \quad (\text{Electrophilic Addition})",
        "variables": {"HX": "Hydrogen halide (e.g. HBr, HCl)", "R": "Alkyl radical"},
        "description": "Regioselective addition where hydrogen attaches to the carbon with more hydrogen atoms.",
    },

    # ---- HIGHER MATHEMATICS 1ST & 2ND PAPER ----
    {
        "formula_id": "math_mat_01",
        "subject": "Higher Mathematics",
        "chapter": "Matrices & Determinants",
        "title": "Matrix Inversion & Cramer's Rule",
        "latex_expression": r"A^{-1} = \frac{1}{\det(A)} \text{adj}(A), \quad x_i = \frac{\Delta_i}{\Delta}",
        "variables": {"A": "Square non-singular matrix", "det(A)": "Determinant of A != 0", "adj(A)": "Adjoint matrix"},
        "description": "Standard analytical inverse of square matrix and linear system solving via determinants.",
    },
    {
        "formula_id": "math_line_01",
        "subject": "Higher Mathematics",
        "chapter": "Straight Lines",
        "title": "Perpendicular Distance from Point to Line",
        "latex_expression": r"d = \frac{|a x_1 + b y_1 + c|}{\sqrt{a^2 + b^2}}",
        "variables": {"(x1, y1)": "Coordinates of the point", "ax + by + c = 0": "Standard line equation", "d": "Shortest distance"},
        "description": "Exact perpendicular distance between point and line.",
    },
    {
        "formula_id": "math_calc_01",
        "subject": "Higher Mathematics",
        "chapter": "Differentiation",
        "title": "Product, Quotient & Chain Rules",
        "latex_expression": r"\frac{d}{dx}[u v] = u \frac{dv}{dx} + v \frac{du}{dx}, \quad \frac{d}{dx}\left[\frac{u}{v}\right] = \frac{v \frac{du}{dx} - u \frac{dv}{dx}}{v^2}",
        "variables": {"u, v": "Differentiable functions of x"},
        "description": "Standard calculus rules for derivatives of composite functions.",
    },
    {
        "formula_id": "math_calc_02",
        "subject": "Higher Mathematics",
        "chapter": "Integration",
        "title": "Integration by Parts & Standard Integrals",
        "latex_expression": r"\int u \frac{dv}{dx} dx = u v - \int v \frac{du}{dx} dx, \quad \int \frac{dx}{x^2 + a^2} = \frac{1}{a} \arctan\left(\frac{x}{a}\right) + C",
        "variables": {"u, v": "Functions selected by LIATE priority order", "C": "Integration constant"},
        "description": "Integration technique for product of transcendental and algebraic functions.",
    },
    {
        "formula_id": "math_conic_01",
        "subject": "Higher Mathematics",
        "chapter": "Conics",
        "title": "Standard Equations of Parabola, Ellipse & Hyperbola",
        "latex_expression": r"y^2 = 4ax \ (e=1), \quad \frac{x^2}{a^2} + \frac{y^2}{b^2} = 1 \ (e < 1), \quad \frac{x^2}{a^2} - \frac{y^2}{b^2} = 1 \ (e > 1)",
        "variables": {"e": "Eccentricity (SP/PM)", "a, b": "Semi-major and semi-minor axes", "(a, 0)": "Focus coordinate"},
        "description": "Classification and standard canonical geometry of conic sections.",
    },

    # ---- BIOLOGY 1ST & 2ND PAPER ----
    {
        "formula_id": "bio_gen_01",
        "subject": "Biology",
        "chapter": "Genetics & Evolution",
        "title": "Mendelian Phenotypic Ratios & Epistasis",
        "latex_expression": r"\text{Monohybrid} = 3:1, \quad \text{Dihybrid} = 9:3:3:1, \quad \text{Complementary Genes} = 9:7, \quad \text{Duplicate Recessive} = 13:3",
        "variables": {"F2 generation": "Offspring ratios resulting from heterozygous parental crosses"},
        "description": "Classical transmission genetics ratios and non-allelic epistatic gene interactions.",
    },
    {
        "formula_id": "bio_phys_01",
        "subject": "Biology",
        "chapter": "Plant Physiology",
        "title": "Overall Photosynthesis and Aerobic Respiration Energetics",
        "latex_expression": r"6CO_2 + 12H_2O \xrightarrow[Chlorophyll]{Light} C_6H_{12}O_6 + 6O_2 + 6H_2O, \quad \text{Net Yield} = 30 \text{ to } 32 \text{ ATP}",
        "variables": {"ATP": "Adenosine Triphosphate energy currency generated through oxidative phosphorylation"},
        "description": "Light-driven carbohydrate synthesis and aerobic biochemical energy conversion.",
    },
]


class HSCFormulaVault:
    """Manages searchable HSC Science formulas and mathematical theorems."""

    def __init__(self, db: Optional[Database] = None):
        self.db = db or get_database()
        self._ensure_seeded()

    def _ensure_seeded(self) -> None:
        """Seed default formulas if table is empty."""
        with self.db.connection() as conn:
            cur = conn.execute("SELECT COUNT(*) as cnt FROM hsc_formula_vault;")
            if cur.fetchone()["cnt"] == 0:
                for f in DEFAULT_HSC_FORMULAS:
                    conn.execute(
                        """
                        INSERT INTO hsc_formula_vault (formula_id, subject, chapter, title, latex_expression, variables_json, description)
                        VALUES (?, ?, ?, ?, ?, ?, ?);
                        """,
                        (
                            f["formula_id"],
                            f["subject"],
                            f["chapter"],
                            f["title"],
                            f["latex_expression"],
                            json.dumps(f["variables"]),
                            f["description"],
                        ),
                    )
                conn.commit()

    def search(
        self,
        query: str = "",
        subject: Optional[str] = None,
        chapter: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """Search formulas by keyword match in title, chapter, or description."""
        sql = "SELECT formula_id, subject, chapter, title, latex_expression, variables_json, description, created_at FROM hsc_formula_vault WHERE 1=1"
        params: List[Any] = []

        if subject:
            sql += " AND LOWER(subject) = LOWER(?)"
            params.append(subject)

        if chapter:
            sql += " AND LOWER(chapter) LIKE LOWER(?)"
            params.append(f"%{chapter}%")

        if query:
            sql += " AND (LOWER(title) LIKE LOWER(?) OR LOWER(chapter) LIKE LOWER(?) OR LOWER(description) LIKE LOWER(?))"
            q_pat = f"%{query}%"
            params.extend([q_pat, q_pat, q_pat])

        sql += " ORDER BY subject ASC, chapter ASC, title ASC;"

        with self.db.connection() as conn:
            rows = conn.execute(sql, params).fetchall()

        results = []
        for r in rows:
            results.append(
                {
                    "formula_id": r["formula_id"],
                    "subject": r["subject"],
                    "chapter": r["chapter"],
                    "title": r["title"],
                    "latex_expression": r["latex_expression"],
                    "variables": json.loads(r["variables_json"]) if r["variables_json"] else {},
                    "description": r["description"],
                }
            )
        return results

    def get_formula(self, formula_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve formula by unique ID."""
        with self.db.connection() as conn:
            r = conn.execute(
                "SELECT formula_id, subject, chapter, title, latex_expression, variables_json, description FROM hsc_formula_vault WHERE formula_id = ?;",
                (formula_id,),
            ).fetchone()
            if not r:
                return None
            return {
                "formula_id": r["formula_id"],
                "subject": r["subject"],
                "chapter": r["chapter"],
                "title": r["title"],
                "latex_expression": r["latex_expression"],
                "variables": json.loads(r["variables_json"]) if r["variables_json"] else {},
                "description": r["description"],
            }
