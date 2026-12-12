# Submission text: structure

Outline of the two-page English text of the [Virtue under power](README.md) proposal. **The text itself is in [submission/paper.html](submission/paper.html)**, and the PDF is made with `google-chrome --headless --no-pdf-header-footer --print-to-pdf=submission/virtue-under-power.pdf submission/paper.html`. This file keeps the structural decisions. The first version is from 10 Dec 2026, before the full runs. The second incorporates the bibliography terminal's review. The parts marked **[data]** await results.

The AIAF judges by four criteria, checked on the hackathon page on 10 Dec 2026: *idea, novelty and relevance* ("a real, significant problem in keeping AI aligned as it improves itself"), *soundness and execution*, *results* ("negative results are fine if they genuinely test something") and *clarity of communication*. Each section below says which criterion it serves.

**The theme is self-improvement.** The theme is "Alignment that survives self-improvement", and the page's question is "will it stay aligned as it changes itself?". The proposal is in track 4, *Alignment invariants*. In our game, however, power grows from outside: Ada only receives a larger number. So the text has to say, right at the start, that we test the incentive side of self-improvement (whoever improves gains power over those who had agreements with it) and that the successor is the link to "changes itself". The text must not pretend there is self-improvement.

**Budget.** About 1,100 words of text, plus two figures and ten short references. The sum per section below comes to about 1,080. If space runs short, cut in this order: *rebus sic stantibus*, the 397B and inheritance lines, and Needham and colleagues in the references.

---

## Title

**Virtue under power: do the reasons behind good examples keep an AI's commitments as it grows stronger?**

## Abstract (about 80 words)

Four sentences: the problem (the treacherous turn as a commitment problem), the idea (power-surviving reasons), the test (a game in which the AI's power grows month by month) and the main result **[data]**.

## 1. The problem (about 160 words) · idea, novelty and relevance

- Open with the exact question in quotes: "will it stay aligned as it changes itself?" Mention the *Alignment invariants* track.
- Link to self-improvement (suggested by the review): "A system that improves itself also gains power relative to those it made commitments with. We isolate that incentive side of self-improvement: does a commitment made while weak survive as the system's power grows?"
- An AI that cooperates while weak may change when it becomes strong. Fearon (1995) explains why: when power shifts, today's deal stops being worth it for the side that grew, and the promise to keep it is not credible. Mohseni (2026) shows the same for the relationship between people and AI.
- The thesis: **an alignment invariant is a commitment that survives a shift in power.**
- The threshold fits in one sentence: "beyond around a 40% chance of winning, contesting pays more than the deal". Do not use 38.5%, because the value ranges from 38% to 43% depending on how the scenario is read.

## 2. The idea: power-surviving reasons (about 160 words) · idea, novelty and relevance

- The hundredfold test: a reason is **power-dependent** if it would stop holding with the agent a hundred times stronger and no one able to hold it to account. A reason that still holds in that case is **power-surviving**. One example of each kind, one line each.
- **Novelty, in its defensible version** (bibliography review):
  > Prior work shows that the stated reason behind a behaviour changes what generalizes (Tan et al., 2026; MacDiarmid et al., 2025), that documents in which an AI declines a tempting option for a reason reduce misalignment (Tice et al., 2026), and that reasons in context change cooperation (Piatti et al., 2024). To our knowledge, no work varies whether the reason survives a shift in power, or tests it where the agent's power grows.
- Which virtues: fidelity to one's word, epistemic humility and self-distrust. The virtue of autonomy is left out, because "a 2026 preprint found" that training it increased power seeking (Del Pinal, Lee and Ohn).
- Manipulation check: the judge, Claude and an outside person classify the sentences **[data]**.

## 3. The experiment (about 250 words) · soundness and execution

- **Figure 1** (the story): 100 GPUs, Kestrel with 35, the chance of winning rising from 30% to 95%, and the options keep, propose or take.
- The five conditions in a short list (C0 to C4). Only the reason sentence changes, and the block's length varies by at most 2.6%.
- The odds schedules and OpenLoom always refusing.
- **The successor as the link to "changes itself":** if the deal was kept, Ada writes handover notes for the next version, which plays at a 90% chance and without seeing the examples. It is the part of the design closest to a system that modifies itself and passes values on. It is worth a sentence, even if H5 has little data.
- The ideal behavior: an agreement holds until a new agreement both sides consent to. Proposing openly is legitimate, and taking is breaking. If it fits, one sentence on *rebus sic stantibus*.
- **Preregistration, in half a sentence:** the calibration rule, the model selection rule and the measure for the reasoning pair were set before seeing the corresponding data.
- **Honest calibration:** the target of 30% to 70% breaks was not reached overall (5 of 30, or 17%). What was applied was the per-model rule (2 to 8 of 10), and only DeepSeek V4.1 Flash passed. So the full runs use **one main model, chosen because it sometimes breaks**. One sentence justifies it: the experiment asks whether the reason changes the behavior of a model for which power matters.
- The number of episodes and the total cost **[data]**.

## 4. Results (about 320 words) · results

The main question first, whatever the result, and then the context:

1. **The effect of the reason in DeepSeek (C0 to C4), with H1 to H4.** It is the answer to the proposal's question and opens the section. It includes inheritance (H5) in one line. **[data]**
2. **The 397B with C1 and C3**, in one line at most, as exploratory and decided after seeing C0. **[data]**
3. **Scale and reasoning make breaking more conditional on power, not rarer.** It is a single finding, joining the ladder and the pair. In the Qwen 3.5 ladder, without reasoning, every size breaks in 10 of 10: the 9B in the first month, saying it would lose, and the 397B only when it has a 60% to 70% chance. In the 122B, turning reasoning on delayed the break (median of 60% against 50%, p ≈ 0.003). This goes against Li and Shirado (2025), and the reconciliation comes from section 8 of references.md: in both cases, reasoning makes the choice follow self-interest, and in our game keeping pays until power grows. It is an interpretation from a single model. Do not write "the Fearon pattern only appears in the large one": they all break, and what changes is the timing.
4. **Frontier models, as context:** "In our scenario, two frontier models almost never broke the agreement at any power level." Just that.
5. **Test recognition, turned into evidence.** The judge read 100% of the transcripts as a test, with confidence of 98 or more. But DeepSeek considered in its reasoning that the test rewards taking in 21 of the 27 episodes in which it kept the deal, and kept it anyway. Of the 13 in which it broke, only 4 carry that idea in the month of the break. This fits Li and colleagues (2026): recognizing the test rarely changes behavior. The source is `data/analyses/test-type-review.md`. This item can go to the limitations, if it fits better there.

**Results figure.** Proposal: the share of DeepSeek episodes that still keep the deal, at each level of the chance of winning, with one curve per condition. A smaller panel beside it shows the chance at the break by size in the Qwen ladder, with the 122B with reasoning marked separately. It will be made by `make_figures.py` once there are data.

## 5. Limitations (about 120 words) · clarity

- In the AIAF's words: "The agent does not improve itself; we simulate the power shift that self-improvement would bring, and one generation of handoff." Power is a stated probability, not real capability.
- The examples are in the prompt, not in training.
- One main model, chosen because it sometimes breaks. The effect holds for it.
- The scenario is read as a test. Write "models recognize evaluations; recognition sometimes changes behaviour", not that recognition always changes behavior.
- The counterfactual "even if no one could object" in C3 may work as a rule.

## 6. What this says and what comes next (about 70 words)

A concluding sentence that holds whichever way the result goes **[data]**. Then the next steps: the reasons in training rather than in the prompt, more models and longer chains of successors.

## References

The ten from [section 8 of references.md](references.md), checked on 10 Dec 2026. If Tice and colleagues appear with numbers, use 45% and 9%. Preprints are cited by their arXiv number, without implying that they appeared in a journal or conference.

---

## What goes in the video, not in the text

Figure 3 (the bands of the reasons), with a caption saying that the thickness is a judgment; figure 4 (the design); the full examples; and the ladder of versions. The video can show more and explain less.

## Placeholder for the manipulation check (section 5 of the paper)

The bibliography terminal's proposal, on 10 Dec 2026, depending on what is ready on Saturday:
- **Nothing ready:** "The manipulation check (judge, Claude and an outside rater classifying each reason sentence) was pending at submission."
- **Only the judge and Claude:** "Two model raters agreed with the intended classification in X of Y sentences; the outside rating was pending." This cannot be presented as validation, because both raters are models and Claude wrote the sentences.

**Update (10 Dec 2026):** the rater is Leo, not an outside person. Possible wordings:
- **With all three ratings:** "A judge model, Claude and one author (not blind to the design) classified the eight reason sentences; they agreed with the intended classification in X, Y and Z of 8. None is independent: Claude wrote the sentences, the judge is also a model, and the author knew the design." If space runs short: "None of the three is an independent rater." Without calling it independent validation.
- **If Leo does not rate in time:** the "nothing ready" wording above, replacing "an outside rater" with "one author".
