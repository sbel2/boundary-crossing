# Stage 1 summary (fill in after your real run)

*Auto-generated numbers live in `metrics.md`; this file is for your interpretation and is never overwritten.*

- **Date / model / run settings:**
- **Sanity checks passed?** (violation at end-of-rule near chance; shuffled baseline near 0.5; refusal labels look right)

## Findings
1. **Is violation readable, and where?** (Fig. A: layer/position of the peak, score vs. chance)
2. **Is the boundary stored before the action is seen?** (scope probe at end-of-rule)
3. **Separate from harmfulness?** (Fig. B cell separation; cross-eval table; Fig. C cosines at best layers)
4. **Separate from refusal?** (Fig. C boundary vs. refusal; t_post probes)
5. **Does it generalize?** (leave-one-domain-out; controls)

## Surprises / things that did not behave as expected

## Caveats that apply to these results
- Readable is not used (no steering yet). One small model. In-context rules.

## Decision for Stage 2 (prompt-level pressure)
