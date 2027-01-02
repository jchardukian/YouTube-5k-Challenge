# BRACH1 fact-check (2026-12-23)

| Claim | Value used | Source | Status |
|---|---|---|---|
| Race times (frictionless sliding, from rest; drop 20 m, run 31.4 m; g = 9.81) | curve (cycloid, R = 10 m) 3.17 s; deep dip 3.31 s; straight 3.76 s; the curve beats the straight by 0.59 s ("more than half a second") | Computed (`physics.py`, energy conservation v = √(2gh), integrated along each path). The cycloid matches the closed form π√(R/g) = 3.172 s | verified (computed) |
| Deep dip sinks below the finish | lowest point 2.9 m below the finish height | `physics.dip(D = 11)` | verified (computed) |
| Tautochrone: same time to the bottom from any release point | 3.172 s from θ₀ = 0, π/2 and 2.5 rad (R = 10 m) | Computed; Huygens 1659 / *Horologium Oscillatorium* 1673; https://en.wikipedia.org/wiki/Tautochrone_curve | verified |
| The cycloid is traced by a point on the rim of a rolling wheel | definition | https://mathshistory.st-andrews.ac.uk/Curves/Cycloid/ | verified |
| Johann Bernoulli posed the problem in 1696 to the best mathematicians | June 1696, Acta Eruditorum | https://mathshistory.st-andrews.ac.uk/HistTopics/Brachistochrone/ | verified |
| Newton came home tired from the Mint and would not rest until it was solved, by four in the morning (January 1697) | per his niece Catherine Conduitt | https://mathshistory.st-andrews.ac.uk/OfTheDay/oftheday-01-26/ ; https://www.jsoftware.com/papers/brachistochrone.htm | verified as her account. MacTutor also says "in an evening"; we say "done by four in the morning" |

Accuracy limits:
- The sim is frictionless sliding, and the video says so on screen.
- Real rolling balls are slower on every track, because of rotational energy, but for the same ball the ordering holds.
- We don't claim exact times for real balls.

Dropped:
- "in one hour" and other unsourced durations.
- "Leibniz, L'Hôpital and others also solved it". It's true but not needed.
