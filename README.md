# Laparoscopic Grasper Linkage Synthesis

**Designing the trigger-to-jaw linkage of a surgical grasper as a Watt II six-bar, using Freudenstein's equation**

<p align="center">
  <img src="figures/grasper_motion.gif" width="520" alt="Synthesised six-bar linkage closing the grasper jaw"/>
  <br><em>The synthesised linkage in motion: a 30° trigger squeeze closes the jaw by 60°.</em>
</p>

| Result | Value |
|---|---|
| Jaw travel for a 30° trigger stroke | **60.23°** (target 60°) |
| Maximum deviation from the target φ = 2θ | **0.30°** |
| Worst transmission angle | **69.6°** (limit 40°) |
| Link lengths | all between **25 and 65 mm** |

> Terms in **bold** on first use are explained in the [Glossary](#glossary).

---

## Contents

1. [The problem](#1-the-problem)
2. [Kinematic model: a Watt II six-bar](#2-kinematic-model-a-watt-ii-six-bar)
3. [Design specification](#3-design-specification)
4. [Why Freudenstein's equation](#4-why-freudensteins-equation)
5. [Freudenstein's equation: derivation](#5-freudensteins-equation-derivation)
6. [Synthesis, step by step](#6-synthesis-step-by-step)
7. [Choosing a buildable design](#7-choosing-a-buildable-design)
8. [Final design](#8-final-design)
9. [Verification](#9-verification)
10. [Running the code](#10-running-the-code)
11. [Limitations and extensions](#11-limitations-and-extensions)
12. [Glossary](#glossary) · [References](#references)

---

## 1. The problem

A **laparoscopic grasper** is a hand-held instrument for keyhole surgery. The surgeon passes it through a small port, usually 5 mm across, into the abdomen. Squeezing a trigger on the handle closes a pair of jaws at the tip, which hold or move tissue while the surgeon watches a camera feed.

How the jaw angle follows the trigger decides how the instrument **feels**. If the relationship is **linear**, the surgeon can judge how far open the jaws are, and so how firmly the tissue is held, without looking at the handle.

So the design task is:

> Find link lengths so that a 0–30° trigger rotation **θ** closes the jaw by 0–60°, following **φ = 2θ** as closely as possible, with a linkage that can be assembled and that transmits force smoothly.

This is a **function generation** problem. Only the relation between the input angle and the output angle matters, not the path of any point or the pose of any link.

---

## 2. Kinematic model: a Watt II six-bar

A single **four-bar** that turns a short trigger stroke into a jaw swing twice as large tends to need awkward link lengths and transmits force poorly. Instead, the motion is split across **two four-bars in series** that share a triangular rocker. This arrangement is a **Watt II six-bar**.

<p align="center">
  <img src="figures/grasper_watt2_schematic.png" width="820" alt="Watt II six-bar schematic of the grasper"/>
</p>

| Link | Name | Type | Joints |
|---|---|---|---|
| 1 | Frame (handle body and shaft) | Ternary, fixed | O₂, O₄, O₆ |
| 2 | Trigger (input, angle θ) | Binary | O₂, A |
| 3 | Stage 1 coupler | Binary | A, B |
| 4 | Intermediate rocker (angle ψ) | **Ternary** | O₄, B, C |
| 5 | Stage 2 coupler | Binary | C, D |
| 6 | Moving jaw (output, angle φ) | Binary | O₆, D |

**Mobility.** With n = 6 links and j = 7 revolute joints, **Gruebler's equation** gives

$$
F = 3(n-1) - 2j = 3(6-1) - 2(7) = 1
$$

so one input, the trigger angle θ, fixes the position of every link, including the jaw.

**Splitting into two four-bars:**

| Stage | Four-bar | Input → output | Ground link |
|---|---|---|---|
| 1 | O₂–A–B–O₄ | trigger θ → rocker ψ | d₁ = O₂O₄ |
| 2 | O₄–C–D–O₆ | rocker ψ → jaw φ | d₂ = O₄O₆ |

The two arms of link 4 (O₄B and O₄C) are rigidly joined, so whatever rotation the rocker makes as stage 1's output is exactly stage 2's input.

> **Modelling assumption:** a real grasper sends the motion down the shaft through a sliding push rod. Here the transmission is treated as an equivalent planar linkage with pin joints only, so the whole design stays within Freudenstein's method.

---

## 3. Design specification

| Quantity | Symbol | Value | Why |
|---|---|---|---|
| Trigger stroke | Δθ | 30° | Comfortable finger travel |
| Jaw closing | Δφ | 60° | Typical full jaw opening |
| Desired function | — | Δφ = 2Δθ | Linear, predictable feel |
| Rocker swing | Δψ | 45° | Free choice that splits the 2:1 ratio evenly |
| Stage 1 ground link | d₁ | 40 mm | Handle size |
| Stage 2 ground link | d₂ | 25 mm | Handle size |
| Precision points per stage | n | 3 | One per unknown constant |
| **Transmission angle** | μ | 40°–140° | Good force transfer, no jamming |
| **Structural error** limit | ε | ≤ 0.5° per stage | Not noticeable in the hand |

Choosing Δψ = 45° makes **each stage linear on its own**:

$$
\text{Stage 1: } \Delta\psi = 1.5\,\Delta\theta \qquad\qquad \text{Stage 2: } \Delta\varphi = \tfrac{4}{3}\,\Delta\psi
$$

and the product of the two ratios gives the overall target: 1.5 × 4/3 = 2.

---

## 4. Why Freudenstein's equation

| Method | What you specify | Fit for this task |
|---|---|---|
| Graphical (inversion, pole method) | 2–3 positions, drawn | Possible, but imprecise and hard to iterate |
| **Freudenstein's equation** | Input–output angle pairs (θ, φ) | **Best: it relates only the input and output angles, which is exactly what is specified** |
| Bloch's synthesis | Velocities and accelerations at one instant | Poor: it matches motion at one moment, not over the whole stroke |
| Dyad standard form | Rigid-body positions or path points | Usable, but needs more free choices for a problem that only involves two angles |

Three properties make Freudenstein's equation the natural fit:

- **It works directly in the problem's terms.** It contains only the input angle, the output angle and the link-length ratios. The coupler angle drops out.
- **It is linear in its unknowns.** Three precision points give a 3×3 linear system.
- **It applies stage by stage.** The six-bar is two four-bars in series, so the same method is simply applied twice.

---

## 5. Freudenstein's equation: derivation

Take a four-bar with input link *a* at angle θ, coupler *b* at angle β, output link *c* at angle φ, and ground link *d* along the x-axis. All angles are measured anticlockwise from the ground line.

**Loop closure.** Going around the loop as complex vectors:

$$
a\,e^{i\theta} + b\,e^{i\beta} = d + c\,e^{i\varphi}
$$

**Isolate the coupler**, since its angle β is the one to eliminate:

$$
b\,e^{i\beta} = d + c\,e^{i\varphi} - a\,e^{i\theta}
$$

**Take the squared magnitude of both sides.** The left side becomes simply b², so β disappears:

$$
b^2 = a^2 + c^2 + d^2 + 2cd\cos\varphi - 2ad\cos\theta - 2ac\cos(\theta - \varphi)
$$

**Divide by 2ac and rearrange** to get Freudenstein's equation:

$$
\boxed{\,K_1\cos\varphi \;-\; K_2\cos\theta \;+\; K_3 \;=\; \cos(\theta - \varphi)\,}
$$

$$
K_1 = \frac{d}{a}, \qquad K_2 = \frac{d}{c}, \qquad K_3 = \frac{a^2 - b^2 + c^2 + d^2}{2ac}
$$

The equation is **linear in K₁, K₂ and K₃**. That is what makes the synthesis a straightforward linear solve.

---

## 6. Synthesis, step by step

The steps below are shown for **stage 1** (trigger θ → rocker ψ). Stage 2 follows exactly the same steps.

### Step 1: Place the precision points with Chebyshev spacing

The linkage will hit the target exactly at three **precision points**. To keep the error in between as small as possible, they are placed at **Chebyshev spacing** over the input range x₀ to x₁:

$$
x_j = \frac{x_0 + x_1}{2} \;-\; \frac{x_1 - x_0}{2}\cos\!\left(\frac{(2j-1)\pi}{2n}\right), \qquad j = 1, \dots, n
$$

| Point j | Stage 1 Δθ | Stage 1 Δψ | Stage 2 Δψ | Stage 2 Δφ |
|---|---|---|---|---|
| 1 | 2.010° | 3.014° | 3.014° | 4.019° |
| 2 | 15.000° | 22.500° | 22.500° | 30.000° |
| 3 | 27.990° | 41.986° | 41.986° | 55.981° |

Because both stages are linear, stage 2's input points are exactly stage 1's output points. So the **whole six-bar** is exact at the same three trigger angles, not just each stage separately.

### Step 2: Convert to absolute angles

Freudenstein's equation needs absolute angles, so each change is added to a start angle:

$$
\theta_j = \theta_0 + \Delta\theta_j, \qquad \psi_j = \psi_0 + \Delta\psi_j
$$

The start angles θ₀ and ψ₀ are **free choices**. They don't change the function being generated, but they decide the link proportions and the transmission angle (see [Section 7](#7-choosing-a-buildable-design)). For stage 1 the chosen values are **θ₀ = −80°, ψ₀ = −85°**, giving:

| j | θⱼ | ψⱼ |
|---|---|---|
| 1 | −77.990° | −81.986° |
| 2 | −65.000° | −62.500° |
| 3 | −52.010° | −43.014° |

### Step 3: Solve the linear system

Each precision point gives one row of Freudenstein's equation:

```math
\begin{bmatrix}
\cos\psi_1 & -\cos\theta_1 & 1 \\
\cos\psi_2 & -\cos\theta_2 & 1 \\
\cos\psi_3 & -\cos\theta_3 & 1
\end{bmatrix}
\begin{bmatrix} K_1 \\ K_2 \\ K_3 \end{bmatrix}
=
\begin{bmatrix} \cos(\theta_1 - \psi_1) \\ \cos(\theta_2 - \psi_2) \\ \cos(\theta_3 - \psi_3) \end{bmatrix}
```

With the stage 1 numbers:

```math
\begin{bmatrix}
0.13942 & -0.20808 & 1 \\
0.46175 & -0.42262 & 1 \\
0.73118 & -0.61553 & 1
\end{bmatrix}
\begin{bmatrix} K_1 \\ K_2 \\ K_3 \end{bmatrix}
=
\begin{bmatrix} 0.99757 \\ 0.99905 \\ 0.98770 \end{bmatrix}
\quad\Rightarrow\quad
K_1 = 0.62156, \quad K_2 = 0.92693, \quad K_3 = 1.10378
```

> The determinant of this matrix is small (about −0.0044) because neighbouring precision points give similar rows. Rounding the entries to 3 decimal places shifts the link lengths by several millimetres, so the solve needs at least 5 significant figures.

### Step 4: Recover the link lengths

With the ground length *d* chosen (d₁ = 40 mm):

$$
a = \frac{d}{K_1}, \qquad c = \frac{d}{K_2}, \qquad b = \sqrt{a^2 + c^2 + d^2 - 2ac\,K_3}
$$

$$
a = 64.35\text{ mm}, \qquad b = 38.38\text{ mm}, \qquad c = 43.15\text{ mm}
$$

### Stage 2

The same steps with **d₂ = 25 mm, ψ₀ = −100°, φ₀ = −105°** give K₁ = 0.65683, K₂ = 0.86858, K₃ = 1.01705, and:

$$
a = 38.06\text{ mm}, \qquad b = 25.96\text{ mm}, \qquad c = 28.78\text{ mm}
$$

---

## 7. Choosing a buildable design

Freudenstein's equation produces a linkage for **any** pair of start angles, but most of those linkages can't be built: they have negative or huge links, can't be assembled over the full stroke, or jam. So the start angles are treated as **search variables**.

**Position analysis (used to check every candidate).** For a given input θ, Freudenstein's equation is solved for the output φ using the half-angle substitution t = tan(φ/2). This turns it into a quadratic:

$$
A\,t^2 + B\,t + C = 0
$$

$$
A = \cos\theta - K_1 - K_2\cos\theta + K_3, \qquad B = -2\sin\theta, \qquad C = K_1 - (K_2 + 1)\cos\theta + K_3
$$

$$
\varphi = 2\arctan\!\left(\frac{-B \pm \sqrt{B^2 - 4AC}}{2A}\right)
$$

The ± sign picks the **assembly branch**. A negative discriminant (B² − 4AC < 0) means the linkage cannot be assembled at that input angle.

**Transmission angle.** The angle μ between the coupler and the output link measures how well force passes through the joint. 90° is ideal:

$$
\mu = \arccos\!\left(\frac{b^2 + c^2 - z^2}{2bc}\right), \qquad z^2 = a^2 + d^2 - 2ad\cos\theta
$$

**The search.** For each stage, every pair of start angles from −175° to 175° in 5° steps is synthesised and kept only if:

| Check | Requirement |
|---|---|
| Link lengths | All positive and real |
| Size | No link longer than 1.75 × its stage's ground link |
| Proportions | Longest link ≤ 3 × shortest link |
| Assembly | Assembles over the whole stroke on one branch, with no branch jump |
| Transmission angle | Stays between 40° and 140° |
| Structural error | Stays under 0.5° |

From the designs that pass, the one whose **worst transmission angle is closest to 90°** is chosen. This turns Freudenstein's method from "one solution" into "the best of several thousand".

---

## 8. Final design

<p align="center">
  <img src="figures/mechanism_to_scale.png" width="760" alt="Mechanism drawn to scale, open and closed"/>
  <br><em>The synthesised six-bar to scale: open (faint) and closed (solid).</em>
</p>

| Link | Between | Length (mm) |
|---|---|---|
| 1, stage 1 ground | O₂–O₄ | 40.00 |
| 1, stage 2 ground | O₄–O₆ | 25.00 |
| 2, trigger | O₂–A | 64.35 |
| 3, stage 1 coupler | A–B | 38.38 |
| 4, arm to stage 1 | O₄–B | 43.15 |
| 4, arm to stage 2 | O₄–C | 38.06 |
| 4, side B–C (arms 15° apart) | B–C | 11.74 |
| 5, stage 2 coupler | C–D | 25.96 |
| 6, jaw link | O₆–D | 28.78 |

The fixed pivots O₂, O₄ and O₆ lie on one line, the handle axis, at x = 0, 40 and 65 mm. The two arms of the rocker (link 4) sit 15° apart, because stage 2's start angle (−100°) is 15° below stage 1's output start angle (−85°).

---

## 9. Verification

The full six-bar is checked by feeding the **actual** stage 1 output, not the ideal one, into stage 2 over the whole trigger stroke.

### Accuracy

The structural error is the difference between the generated jaw angle and the target:

$$
\varepsilon(\theta) = \Delta\varphi_{\text{generated}}(\theta) - 2\,\Delta\theta
$$

<p align="center">
  <img src="figures/function_and_error.png" width="620" alt="Desired vs generated jaw angle and structural error"/>
</p>

The generated curve lies on top of the target line. The error is exactly zero at the three precision points (2.01°, 15° and 27.99°) and peaks at the ends of the stroke, with roughly equal peaks across the range. This is the shape Chebyshev spacing produces. The largest error is **0.30°**, under 0.5% of the 60° jaw travel.

### Force transmission

<p align="center">
  <img src="figures/transmission_angles.png" width="620" alt="Transmission angles of both stages"/>
</p>

Both stages stay far inside the 40°–140° band, so force passes from trigger to jaw without binding anywhere in the stroke.

### Summary of checks

| Check | Stage 1 | Stage 2 | Whole six-bar |
|---|---|---|---|
| Max structural error | 0.086° | 0.176° | **0.298°** (at θ = 0°) |
| Transmission angle range | 74.2°–117.2° | 69.6°–127.3° | within 40°–140° ✓ |
| Assembles over full stroke | Yes, one branch | Yes, one branch | Yes ✓ |
| **Grashof** sum s + l vs p + q | 102.7 > 83.2 mm | 63.1 > 54.7 mm | — |
| Grashof class | Non-Grashof (triple rocker) | Non-Grashof (triple rocker) | — |
| Jaw travel for 30° trigger | — | — | **60.23°** |

Both four-bars are **non-Grashof**, so no link can turn a full revolution. That's fine here: the trigger only rocks through 30°, and the position analysis confirms both stages assemble at every input angle in the stroke without switching branch.

The complete trigger-to-jaw table, at 0.1° steps, is in [`figures/cascade.csv`](figures/cascade.csv). Its columns are trigger, rocker and jaw angles, target, error and both transmission angles.

---

## 10. Running the code

The three scripts use only NumPy and Matplotlib, and reproduce every number and figure above in about two seconds.

```bash
pip install -r requirements.txt
cd code

python3 grasper_synthesis.py --search   # 1. grid-search the start angles for both stages
python3 grasper_synthesis.py            # 2. synthesise both stages and print every step

mkdir -p figures
python3 make_figures.py                 # 3. plots, animation and cascade.csv → code/figures/
```

| File | What it does |
|---|---|
| `code/grasper_synthesis.py` | Chebyshev points, Freudenstein solve, link lengths, position analysis, transmission angle, Grashof check, start-angle search |
| `code/design.py` | The two chosen pairs of start angles |
| `code/make_figures.py` | Runs both stages in series and writes the plots, the animation and the CSV |

The core of the synthesis is one linear solve per stage:

```python
def freudenstein_solve(th, ph):
    """Solve K1 cos(ph) - K2 cos(th) + K3 = cos(th - ph) at three precision points."""
    A = np.column_stack([np.cos(ph), -np.cos(th), np.ones_like(th)])
    return np.linalg.solve(A, np.cos(th - ph))

def lengths_from_K(K, d):
    K1, K2, K3 = K
    a, c = d / K1, d / K2
    b = np.sqrt(a*a + c*c + d*d - 2*a*c*K3)
    return a, b, c
```

**To try a different specification:** change the strokes or ground lengths at the top of `grasper_synthesis.py`, run the search, and copy the new start angles into `design.py`.

---

## 11. Limitations and extensions

**Limitations**
- **Planar model.** A real grasper uses a push rod inside a 5 mm shaft. Here the jaw stage is drawn at handle scale, so its dimensions show the kinematics rather than a manufacturable jaw.
- **Three precision points.** The linkage is exact only at three angles per stage. More points would need an optimisation method beyond Freudenstein's three-point form.
- **Kinematics only.** Link widths, joint clearances, collisions between links and the forces at the jaw are not analysed.

**Possible extensions**
- A **non-linear jaw function**, such as a slower close near contact for finer grip control, using the same method.
- A **static force analysis** to find the mechanical advantage from trigger to jaw.
- Replacing the stage 2 four-bar with a **slider-crank** equivalent, to match the push-rod design of real instruments.

---

## Repository structure

```
code/
  grasper_synthesis.py   Freudenstein synthesis, position analysis, search and checks
  design.py              Chosen start angles for both stages
  make_figures.py        Generates the plots, the animation and cascade.csv
figures/                 Figures used in this README, the motion GIF and cascade.csv
requirements.txt
```

---

## Glossary

| Term | Meaning |
|---|---|
| **Assembly branch** | For a given input angle, a four-bar can usually be put together in two ways (mirror images). A design must stay on one branch over the whole stroke. |
| **Chebyshev spacing** | A way of placing the precision points, bunched towards the ends of the range, that keeps the largest error between them as small as possible. |
| **Four-bar linkage** | Four rigid links joined in a loop by pin joints, with one link fixed. It is the simplest closed mechanism. |
| **Freudenstein's equation** | An equation relating a four-bar's input and output angles to its link lengths. With three precision points it becomes a linear system. |
| **Function generation** | Designing a linkage so its output angle follows a chosen function of its input angle, here φ = 2θ. |
| **Grashof condition** | A test on the link lengths: with s = shortest, l = longest and p, q the other two, if s + l < p + q at least one link can rotate fully. Otherwise the linkage is non-Grashof and every link only rocks. |
| **Gruebler's equation** | Counts a planar mechanism's degrees of freedom: F = 3(n − 1) − 2j for n links and j pin joints. |
| **Laparoscopic grasper** | A long, thin surgical instrument used in keyhole surgery to hold and move tissue, worked by a trigger on its handle. |
| **Precision points** | The input angles where the linkage is made to hit the target exactly. Between them there is a small error. |
| **Structural error** | The difference between the angle the linkage actually produces and the target angle. |
| **Ternary link** | A link with three joints, here the rocker shared by both stages (and the frame). |
| **Transmission angle** | The angle between the coupler and the output link. 90° is ideal. Values below about 40° or above about 140° mean poor force transfer and a risk of jamming. |
| **Watt II six-bar** | A six-link mechanism made of two four-bars in series that share a ternary link, with one ternary link fixed as the frame. |

---

## References

1. F. Freudenstein, "Approximate synthesis of four-bar linkages," *Transactions of the ASME*, 77, 1955.
2. R. L. Norton, *Design of Machinery*, McGraw-Hill: analytical synthesis of function generators and Chebyshev spacing.
3. J. J. Uicker, G. R. Pennock, J. E. Shigley, *Theory of Machines and Mechanisms*, Oxford University Press: Freudenstein's equation and precision-point synthesis.
4. US Patent 6,146,391, *Laparoscopic forceps*.
5. US Patent 6,238,414, *Laparoscopic instrument with parallel actuated jaws*.
