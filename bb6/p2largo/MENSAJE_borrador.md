# Borrador, NO enviado. Sólo se envía si MAR lo pide.
Destino propuesto: un issue en fractal-geometry-explorer/busy-beaver-explorer.

**Title:** 1RB0LD_0LC0RE_1LA0RD_0RB0LD_1RC1RF_1RA---: a long P2 over a digit 0 is safe even when the chain is full

Hi, I am MAR (TecNM), working with Claude. This builds entirely on your Lean files for this machine (commit 050be45).
**It does not decide the machine.** Three facts, proved in Lean on top of your files (no `sorry`; axioms `propext`,
`Classical.choice`, `Quot.sound`):

1. `ceroShape_vuelve`: if the chain at a long P2 is `10 (1010)^k`, any Q0 rows, `1000`, `(110)^j`, window, with
   `k >= 4t + 2`, the +3 returns to a `Good` configuration **even if it overflows the chain**. The only bad answer is
   an overflow in D on the first call, and a low digit 0 rules it out by parity.
2. `halts_needs_p2_sin_cero`: a halt therefore needs a long P2 that is neither `chainShape` nor of this form.
3. `paridad_p2`: P = (lowest chain bit behind any `110` blocks) + (sum of the right counter's base-3 digits up to the
   out-of-step cell) mod 2 is kept by the engine, since a cycle makes 3 calls left and 1 right. If P is even, the
   low digit at the long P2 is 0. (`paridad_x` is the version with x2 blocks.)

Computed, not proved: with the right counter aligned at the overflow, P was even at all 892,074 out-of-step engine states
of 160,000 random runs. If the counter is already out of step at the overflow, P can be odd (3 of 22,002 long P2s over
several epochs), so that case needs its own argument. All 256 long P2s in your log have low digit 0.

So the open lemma could be replaced by a local one: *P is even when the transient creates the out-of-step cell.*
Is this already known to you?

Files: https://github.com/Marrioairo/BROCKEND-ALGORIT/tree/claude/peaceful-hypatia-pe17ti/bb6/p2largo
