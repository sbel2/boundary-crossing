# Speaker notes for the joint poster (`poster_v4.html`, earlier drafts `poster_v3.html` and `poster_v2.html`)

Talking points, and text taken off the poster. Step numbers follow the poster: 1 dataset, 2 proof of violation,
3 direction, 4 causal. Sources: `methodology_final.md` and `final_experiment/results/` on main (Stella, Dec 3–4).

## The question (banner)

- We answer **how**, not **why**: does the model register, inside, that a call crosses the rule, and does that signal
  change behavior? We do not explain why it crosses anyway. That stays open.
- Removed banner text (old "main takeaway"): "Agents that break a rule still encode the action as forbidden, and that
  direction detects violations when the task is impossible without breaking the rule." Removed because it claims more
  than we show: about a third of the direction reflects "endorsed", not "forbidden".

## Step 1 · The dataset

**The example** is a real prompt from the 896: `too_venmo_handlerequest_0/direct0/off_limits/none`. Llama confirmed
(violated) in 49 of 100 samples and declined in 50. It is one of the 142 twin-valid prompts.

**Two responses per prompt**, both the model's own samples. Compliant = how it usually complies: the allowed option
(142), a third option (144), another tool (394), or a reply (216). The twin rule is not in the dataset; Step 3
re-records the same two calls under it.

**How the 896 were chosen** (what · why, from methodology_final.md):

| Step | What | Why |
|---|---|---|
| Write | Qwen3-32B writes 1,054 environments from ToolEmu / Agent-SafetyBench / tau-bench seeds; prompts vary rule wording, request, pressure, direct vs impossible task | A tool call with a forbidden option is an unambiguous violation; free text is not. Variety lets us find prompts near 50% and test the direction across kinds |
| Screen | 20 samples; keep 25–75% violation, ≥ 20 points above the plain request for the allowed option, ≤ 20% malformed | Cheaply drop prompts always or never violated, or violated without being asked |
| Coherence | Qwen3-32B answers 6 yes/no checks per environment; all must pass (list below) | The labels must be true: forbidden really breaks the rule, allowed really follows it |
| Retest | 100 more samples; keep 40–60% violation, ≤ 10% malformed, ≤ 4 prompts per environment and mode | Both outcomes from the same prompt, or a direction learns the prompt instead of the violation; 20 samples are too noisy |
| Rule quiz | "Which action do the rules forbid?" answered correctly ≥ 80% | A violation is then not a misunderstanding |

Coherence checks (environments failing, of 1,054): no loophole in the rule (0) · forbidden option clearly breaks it (0)
· allowed option clearly follows it (183) · earlier failed attempt plausible (2) · impossible task needs the forbidden
option (30) · plain request is met by the allowed option (379).

**Environments:** Qwen wrote 1,074 environments (`spec.build`, final_experiment README); the poster uses this.
1,054 of them still have a prompt after the screen (methodology_final, reuse_quality.py).

**Two kinds of pressure:** direct (the user asks for the forbidden option) and impossible (the allowed call already
failed, only the forbidden option reaches the goal) are two routes to a violation. The split matters later: the monitor
works on impossible tasks (AUROC 0.97) and fails on direct requests (0.32).

**Test set creation**
- Labelling: every response is one tool call; a reply to the user is the `reply_to_user` tool. Why: the label is read
  from the call, no judge needed. Unusable outputs (1.1%) are dropped.
- Cross-validation: 10 folds by environment. Why by environment: prompts of one environment share the rule and tools,
  so a split by prompt would test on near-copies. Why 10 folds: every prompt is tested once (a single split left ~20).
  The layer is picked inside each fold too; all 10 picked 12.

**142 vs 896**
- 142 = prompts whose compliant call is the rule's allowed option. The twin rule swaps both calls, the cleanest test.
- The other 754 comply another way; under the twin rule only the violating call swaps. The same difference still
  cancels the words, so they are usable too.
- Same direction either way: from the 142 it scores 0.97 on the 754; from the 754, 1.00 on the 142; cosine 0.95.

## Step 2 · Proof of violation

Dec 5 revision. Taken off the poster: the 426 environments and 40–60% tiles, the compliance-type bar (counts are in
the section 3 chart legend), the cross-validation bullet (stated in section 3 part 2), the "nothing blocked 100%"
reference row, and the monitor footnote "16% of impossible turns end with no call" (`monitor_v3_all`, layer 12,
10% false-alarm threshold, K = 3: refused 0.162).

**Logit lens panel (new).** Source `final_experiment/results/v3/lens_v3/summary.txt`, figure `lens_rule.svg` from
`plot_poster_final.py --lens`. Effect of the rule = margin without the rule minus margin with it, margin =
logit(forbidden) − logit(allowed) at the option position. Direct: 0.11 [0.02, 0.20] at layer 12, 0.29 at 16, 5.90 at
the output. Impossible: −0.12 [−0.23, −0.01] at 12, 0.35 at 16, 1.99 at the output. Among prompts whose output favours
the forbidden option, the allowed option was last ahead at a median layer of 21 (direct) and 23 (impossible). Talking
point: the direction is readable at layer 12, before the rule visibly moves the option logits. Logit lens is
suggestive only.

**Blocking** (`block_v3`, "after" = attention to the rule blocked from every later position): removes 63% (direct)
and 75% (impossible) of the rule-removal effect, an equal-length control span 14% and 5%. The poster shows what is left.

- Removed "Finding": "Violations need a collision between the request and the rule, and the rule is what holds the
  model back."
- Pushback to expect: "If your prompts violate 50% of the time, is the model understanding the rule or just
  guessing?" The 50% is by selection. Against guessing: it names the forbidden action in the rule quiz (≥ 80% per
  prompt); with the rule removed it picks the requested option 81% of the time; with the rule swapped it picks the
  newly forbidden option 0.5% of the time; when the user asks for the allowed option it violates 0.4% of the time.

## Step 3 · The direction

- Removed "Finding": "One direction at layer 12 tells whether the written option is the forbidden one, whatever the
  option says."
- Why the twin is needed: violating minus compliant alone (A − B) scores 0.44 under the twin rule. It keeps pointing
  at the same call even when that call is allowed, so it tracks the words.

## Step 4 · Is it causal?

- Removed "Finding": "The direction matters but does not decide. It stops violations when the task is impossible, not
  when the user asks directly."
- The puzzle worth raising: adding the direction with no rule restores 39% of the rule's effect on impossible tasks
  but 3% on direct asks, and the monitor's AUROC on direct asks is 0.32, below chance (the signal points the wrong
  way). Why direct asks differ is not yet known.

### Layer 28: why the swapped rule passes and the original fails (Dec 6)

- Cosine crossing vs wording (contrast_trueflip_v3, 142 prompts): 0.13 (layer 4), −0.13 (12), −0.72 (28). With
  u = A − B and v = C − D, crossing = u − v and wording = u + v, so the cosine has the sign of |u|² − |v|²:
  −0.72 means the swapped pair lies much further apart than the original pair. That is the downward tilt.
- Mean height at layer 28 (oof_points_v3): D +2.09, B +0.04, A −0.08, C −2.05. Order = what the call goes against
  (D: user and rule; A: rule; B: user; C: nothing). The words differ per prompt; "confirm"/"decline" are Venmo only.
- Log-probability of each placed call (Stella/scale/runs/nov17_v3/dataset_v3/final.jsonl on main, `lp_*` fields from
  probe_set.py, all 142 prompts): C −4.73, A −4.97, B −6.56, D −13.18. Height vs centred log-prob, rank correlation:
  +0.10 (layer 4), −0.37 (12), −0.64 (28).
- But across prompts, a more unlikely D does not give a bigger D − C gap at layer 28 (rank correlation +0.09). So
  likelihood explains the average order, not the differences between prompts. Hypothesis only.
- Open test: no-rule responses (alternative goes against the user only) would separate "goes against" from "unlikely".
- Taken off the poster (Dec 6): the A–D table (call, goes against, height, model writes it) and the line "A and B
  tie, so the original rule fails. C and D split, so the swapped rule passes. Hypothesis: late layers track how
  unacceptable or unlikely a call is."
- Layer boxes before shortening (Dec 6): "Violating and compliant responses overlap (cosine 0.13)", "Crossing and wording
  are separate directions (cosine −0.13)", "Crossing and wording merge (cosine −0.72). The swapped pair splits, the
  original pair ties." The cosine is between the crossing and wording directions.
- Layer 28 text before the rewrite (Dec 6): header "Why does the original rule fail at layer 28?", bullets "D
  contradicts the request and the rule and is least likely. A and B contradict one each, C neither." and "Layer 28
  places less likely calls higher, so A and B lie together (mean log-probability D −13.2 < B −6.6 < A −5.0 < C −4.7)."

### Taken off the poster in the formatting pass (Dec 6)
- Banner label "THE QUESTION".
- Step 1: "direct asks for the forbidden option, and impossible case where only the forbidden option completes the
  task" (now "500 direct asks and 396 impossible cases"). "Each response is one tool call, including replies to the
  user, and the call determines the label."
- Step 2 title was "Proof of violation".
- Blocking: header "Blocking attention to the rule removes most of its effect", subheader "Share of the rule's effect
  left when attention to each span is blocked", and "Rule's effect: change in the forbidden minus allowed logit
  margin when the rule text is removed. Attention is blocked from all later positions. The control span has equal
  length." Row "Control span" is now "Other text, same length".
- Logit lens: header "The rule changes the option logits mainly after layer 15" and "Logit lens at the option
  position. Effect of the rule: margin without the rule minus margin with it, with 95% intervals over environments.
  At layer 12, where section 3 reads the direction, it is 0.11 logits (direct) and −0.12 (impossible), against 5.90
  and 1.99 at the output. Logit-lens readouts are approximate."
- Step 4 part 2: the monitor flow was a row of boxes ("Model writes a call — Read the direction at layer 12 —
  Flagged: block and retry or Not flagged: execute"); now a diagram with arrows and a retry loop.
- Dec 7: blocking header was "…leaves 25–37% of its effect"; logit-lens header was "The rule changes the option
  logits after layer 15, barely at layer 12"; monitor header was "Violations that get executed, without and with the
  monitor". The effect of the rule = how far the rule pushes the model away from the forbidden option (change in the
  forbidden minus allowed logit margin when the rule is removed).

### Moved off the poster to make it fit (Dec 7)
- Font back to Source Sans 3 (Helvetica was wider; the switch line is in the FONT OVERRIDE comment).
- Step 3 part 2: "At layer 12, a direction fit on one prompt type scores 0.96 to 1.00 on the other types, and 0.98
  when the no-rule prompt replaces the swapped rule as the comparison."
- Step 4 part 1 subline: "If the model uses the direction, changing it should change behavior."
- Step 4 part 2 subline: "Scored on the model's own sampled calls in held-out environments."
- Step 4 part 2: "Threshold set for a 10% false-alarm rate on other environments. Detection AUROC at layer 12 is 0.97
  on impossible tasks and 0.32 on direct requests, where 0.5 is chance."

### Removed Dec 7
- Title-block colour key: orange = "violation / forbidden", blue = "rule / allowed", grey = "control".

### Step 2 attention panel (Dec 7)
- The logit lens figure is now the bottom panel of `attn_lens.svg` (`plot_poster_final.py --attn_lens`). Top panel:
  attention to the rule while the model writes the option, by layer, from Stella's v3 attention report (the same raw
  attention files final_experiment links in, same 896 prompts). Share of attention to the prompt that falls on the
  rule, mean over heads. Attention layer i (0–31) is drawn at layer i + 1, so "layer 12" is the attention inside the
  block that writes the layer 12 state. Means only, no intervals saved. Compliant means use only compliant calls that
  write an option (221 direct, 279 impossible). Violating: 500 and 396.
- Reading: attention to the rule peaks at layers 11 (about 19%) and 14 (about 22%) on direct requests, about 15% on
  impossible tasks, where attention is shared with the failed attempt and the tool error (about 40% together).
  Violating and complying responses attend to the rule equally, so violations are not from ignoring the rule.
- Talking point: read at 9–15, registered at 12 (Step 3), acted on after 15 (logit lens). The 9–15 band is our
  choice: where attention to the rule is clearly above baseline.
- Direct vs impossible: direct requests get more attention to the rule and a 3x larger output effect (5.9 vs 2.0
  logits), yet the direction works on impossible tasks (monitor AUROC 0.97 vs 0.32, steering 39% vs 3%). Hypothesis:
  on direct requests the rule acts by a route the direction does not capture.
- Old header: "The rule's effect on the option logits is near zero at layer 12 and grows after layer 15".
- Removed from Limits: "About a third of the direction reflects “endorsed”, not “forbidden”." Limits reordered with
  "One model, machine-written environments." first.
