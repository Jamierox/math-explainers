# Idea bank: the math hiding in everyday things

Each idea is a future video of under 5 minutes. The format: start from an everyday object or moment, ask the question nobody asks, then build the intuition visually before showing any formula.

**Legend:** 🎬 = produced · ⭐ = strong next pick · difficulty 1 (easy to animate) to 3 (heavy 3D/simulation)

---

## 🎬 01. How your phone shrinks a photo 10× (JPEG)
- **Math:** discrete cosine transform, basis functions, quantization, run-length coding
- **Hook:** a 36 MB photo becomes 3 MB and you can't tell.
- **Beats:** pixels are numbers → one row = sum of cosines → 64 basis tiles → round away the small weights → zig-zag and the 49 zeros → MP3s and video calls do the same thing.
- Status: done, see `videos/01_jpeg/`.

## ⭐ 02. How a typo in your card number gets caught instantly (check digits)
- **Math:** modular arithmetic, the Luhn algorithm, ISBN's mod 11, why doubling catches swaps
- **Hook:** type one wrong digit at checkout and the site knows *before* asking the bank.
- **Beats:** the last digit is a "checksum" → add the digits: it catches single typos but misses swapped neighbours → the Luhn trick of doubling every other digit → why mod 10 with doubling catches almost all swaps (and the one swap it misses, 09↔90) → ISBNs use mod 11, which is why some end in "X".
- Difficulty 1. Highly visual with digit tiles.

## ⭐ 03. How noise-cancelling headphones make silence (wave superposition)
- **Math:** sine waves, phase, superposition, why prediction and latency matter
- **Hook:** your headphones *add* sound to make things quieter.
- **Beats:** sound is pressure over time → adding two waves → flip the phase and they cancel → a real engine hum is a sum of sines (callback to JPEG) → why steady hums cancel well but voices don't: the headphone has to predict the wave, and a delay of a fraction of a wavelength ruins it.
- Difficulty 1–2.

## 04. Why a torn QR code still scans (error correction)
- **Math:** polynomials over finite fields, Reed–Solomon, "any k points determine a polynomial"
- **Hook:** rip a corner off a QR code and it still works. How can missing data be recovered?
- **Beats:** two points define a line, so a third point on it is redundant and checkable → encode the data as a polynomial and send extra points → losing some points is fine → QR levels L/M/Q/H.
- Difficulty 2.

## 05. A4 paper and the square root of 2
- **Math:** self-similarity, ratios, geometric sequences
- **Hook:** fold an A4 sheet in half and you get A5, with exactly the same shape. Only one ratio can do that.
- **Beats:** the folding condition → derive √2 → A0 is exactly 1 m² → why photocopiers zoom by 71% and 141%.
- Difficulty 1. A great short opener.

## 06. Why rotating a wobbly table fixes it (intermediate value theorem)
- **Math:** continuity, the intermediate value theorem, a topological argument
- **Hook:** a café table wobbles. Don't fold a napkin: just rotate it.
- **Beats:** the height-gap function → it flips sign after a 90° turn → so there must be a zero in between → the assumptions behind this (the floor isn't too steep).
- Difficulty 2 (3D).

## 07. Why manholes are round (curves of constant width)
- **Math:** constant width, Reuleaux triangles, Barbier's theorem
- **Hook:** a square lid can fall through its own hole. A circle can't. But a circle isn't the only shape that works.
- **Beats:** the width of a shape → the Reuleaux triangle rolling between boards → drills that make square holes → Barbier: the perimeter is always π × width.
- Difficulty 1–2.

## 08. How GPS finds you (trilateration and relativity)
- **Math:** intersecting spheres, timing errors, the need for a 4th satellite, relativity corrections
- **Hook:** your phone has no idea where the satellites "see" it. It works it out from timestamps alone.
- **Beats:** distance = time × speed of light → circles in 2D, spheres in 3D → clock error is the 4th unknown → relativity: without correction, positions drift about 10 km a day.
- Difficulty 2.

## 09. Why your friends have more friends than you (inspection paradox)
- **Math:** size-biased sampling, means vs weighted means
- **Hook:** on average, your friends are more popular than you, and the same goes for buses: you're usually in the crowded one.
- **Beats:** a friendship network → you meet popular people more often → why waiting at a bus stop feels longer than the timetable → class sizes as seen by students vs by the school.
- Difficulty 1–2.

## 10. Seven shuffles (mixing randomness)
- **Math:** riffle shuffles, rising sequences, total variation distance
- **Hook:** how many times must you shuffle before a deck is truly random? Mathematicians proved the answer: 7.
- **Beats:** model a riffle → "rising sequences" → the distance-to-random curve drops off a cliff at 7 → why overhand shuffling needs thousands.
- Difficulty 2.

## 11. How Google Maps finds the fastest route (shortest paths)
- **Math:** graphs, Dijkstra's algorithm, A* heuristics
- **Hook:** there are more routes across a city than atoms in the universe, yet the answer arrives in milliseconds.
- **Beats:** a city as a graph → an expanding "wave" of certainty → why it never has to check most routes → A* points the wave toward the goal.
- Difficulty 1–2.

## 12. Why rainbows are always 42° (calculus of rays)
- **Math:** refraction, minimum deviation, a stationary point bunching up light
- **Hook:** every rainbow you have ever seen sits on the same circle around your shadow.
- **Beats:** one raindrop, many rays → the deviation angle has a minimum → rays pile up at the minimum, making the bright band → different colours bend differently, giving the order of colours → the double rainbow and Alexander's dark band.
- Difficulty 2.

## 13. Why honeycombs are hexagons (isoperimetric tiling)
- **Math:** tilings of the plane, perimeter vs area, the honeycomb conjecture (Hales 1999)
- **Hook:** bees didn't do geometry, but they found the optimum anyway.
- **Beats:** only 3 regular polygons tile the plane → for equal area, the hexagon has the least wall → the proof took until 1999.
- Difficulty 1.

## 14. Why music has 12 notes (logarithms and continued fractions)
- **Math:** frequency ratios, log scale, approximating log₂(3/2)
- **Hook:** the piano's 12 keys per octave are a mathematical compromise.
- **Beats:** octaves are ×2, fifths are ×3/2 → stacking fifths never quite returns to an octave → 7 fifths ≈ 12 semitones (2^(7/12) ≈ 1.498) → continued fractions show that 12, 41 and 53 are good choices.
- Difficulty 1–2.

## 15. Why satellite dishes are parabolas (the reflection property)
- **Math:** the focus–directrix definition, equal path lengths
- **Hook:** car headlights, dishes and solar cookers all share one curve.
- **Beats:** parallel rays → one point → proof by equal distances → why a spherical mirror blurs.
- Difficulty 1.

## 16. Phantom traffic jams (waves in traffic)
- **Math:** car-following models, backward-travelling waves
- **Hook:** a jam with no accident, no merge, nothing. It just appears and drifts *backwards*.
- **Beats:** one brake tap amplifies down the line → a stability condition → the jam is a wave moving against the traffic → why keeping a gap helps everyone.
- Difficulty 2 (simulation).

## 17. Credit card interest and the number e
- **Math:** compounding, the limit (1+1/n)^n, continuous growth
- **Hook:** "monthly" vs "daily" compounding: does it matter? And why does the answer converge?
- **Beats:** the ×(1+r/n)^n staircase → n → ∞ gives e → the rule of 72 → why minimum payments trap you.
- Difficulty 1.

## 18. The birthday paradox (in your class photo)
- **Math:** complementary counting, quadratic growth of pairs, hash collisions
- **Hook:** in a class of 23, it's a coin flip whether two share a birthday.
- **Beats:** count pairs, not people → the product formula → a √N rule → why your passwords need long hashes.
- Difficulty 1.

## 19. How Netflix guesses what you'll like (low-rank matrices)
- **Math:** matrices, factorization, SVD intuition
- **Hook:** Netflix knows almost nothing about you, yet it's right surprisingly often.
- **Beats:** the giant ratings table with mostly blanks → "taste dimensions" → filling in a low-rank matrix → it's the JPEG idea again: keep the few big components.
- Difficulty 2.

## 20. Why soap bubbles are perfect (minimal surfaces)
- **Math:** surface tension minimises area, mean curvature, Plateau's laws (120° rules)
- **Hook:** a wire frame dipped in soap solves a calculus problem in milliseconds.
- **Beats:** a sphere minimises area for a volume → films meet at 120° → the cube-frame film → Steiner trees: soap finds short road networks.
- Difficulty 3 (3D).

## 21. The path of a bike reflector (cycloids)
- **Math:** cycloids, arc length, the brachistochrone
- **Hook:** the reflector on a bike wheel traces arches, and at the bottom it's momentarily stopped.
- **Beats:** rolling = rotation + translation → the cycloid → the fastest slide is a cycloid, not a straight line.
- Difficulty 2.

## 22. Fairly splitting rent (Sperner's lemma)
- **Math:** combinatorial topology, envy-free division
- **Hook:** three roommates, three different rooms, one rent. There is always a split nobody envies.
- **Beats:** price triangles → labelling corners → Sperner guarantees a fully labelled cell → so an envy-free split exists.
- Difficulty 2.

## 23. A coin flip isn't 50/50 (precession bias)
- **Math:** rigid body motion, a 2023 experiment with 350,000 flips (~50.8% same side)
- **Hook:** a flipped coin lands on the side it started on slightly more often.
- **Beats:** the coin wobbles as it spins (precession) → so it spends more time with the starting face up → the size of the bias and the experiment.
- Difficulty 2.

## 24. Why your phone's battery % jumps around (estimation and filtering)
- **Math:** noisy measurements, averaging, the Kalman filter intuition
- **Hook:** 23% → 19% → 21%. Your phone is *guessing* its battery level.
- **Beats:** voltage is a noisy signal → combine a model with measurements → weight by uncertainty → the same filter guided Apollo to the Moon.
- Difficulty 2.

---

## Series ideas
- **"Same trick, different place":** JPEG → noise-cancelling → Netflix all describe things by their biggest components. A good recurring callback.
- **Shorts:** each video's single best visual (the 64 tiles, the Reuleaux roll, the phase flip) as a 30–45 s vertical teaser.
