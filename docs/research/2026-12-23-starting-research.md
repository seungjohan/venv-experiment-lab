# Starting research

Condensed from the owner's Claude desktop chat, 2026-12-23. Only the urinal paper's main
numbers and the ellipse formula were re-checked. Tool notes are as given in the chat:
check licences and Mac support before choosing.

## Splash (checked against the paper abstract)

- Below a critical impact angle of about 30°, measured from the surface, splashback drops sharply.
- The best published designs cut splashback to 1.4% of a common commercial urinal.
- They come from the isogonal curve problem: a wall that meets the stream at a constant
  angle. For straight streams from one point in 2D, that is a logarithmic spiral.
- Source: https://doi.org/10.1093/pnasnexus/pgaf087

## The ellipse idea (formula re-derived)

- The focus-to-focus property describes clean reflection. A liquid jet spreads and
  breaks up, so the second focus is not expected to collect it.
- Straight stream from one focus: `sin(angle) = b / sqrt(r1 * r2)`.
- Ends of the long axis: 90°, the worst case.
- Best point (end of the short axis): `arcsin(b/a)`, so 30° needs `a >= 2b`.
- Open: does a section of a long ellipse work once gravity bends the stream?

## Tools

**Later finding:** this Mac is Intel, so several of these do not run on it. See the [lab guide](../guide/lab-guide.md).

| Job | Tool |
| :-- | :-- |
| 3D design and visuals | Blender |
| Math-driven shapes in code | build123d |
| Click-based CAD | FreeCAD |
| Text to 3D | CADAM |
| General physics, solids and liquids | Genesis World |
| Fluids | SPlisHSPlasH; DualSPHysics + DesignSPHysics |
| Research-grade splash | Basilisk |
| Robots and mechanisms | MuJoCo, Newton |
| Web demos | Three.js + Rapier |

SimScale is hosted, not open source; the chat says its free plan makes projects public.
