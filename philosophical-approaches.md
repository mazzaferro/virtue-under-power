# Philosophical approaches to alignment and the Virtue under power proposal

A review done on 9 Dec 2026 to answer one question: is the [proposal](README.md) far from what philosophically grounded alignment work usually proposes and tests? If so, what do we gain and what do we lose by it? It complements the [review of 8 Dec](references.md), which covered the empirical neighbors: power evaluations, negotiation games and teaching with reasons.

> **How it was done.** Web search on 9 Dec 2026. I read the full text of Del Pinal, Lee and Ohn (2026). For the other works, I read only the abstract on the source page or a secondary summary, and this is marked. I did not collect citation counts. This review does not change hypotheses H1 to H5, and the suggestions at the end are left for discussion.

---

## The short answer

**The proposal is philosophical in motivation and empirical in its test.** The ideas come from virtue ethics (learning from examples), from Fearon's bargaining theory and from the distinction between reasons that depend on power and reasons that do not. But what it measures is behavior, in a game, as lab evaluations do.

**We are not far off. We are at a sparsely occupied crossroads.** The literature falls into three groups:

1. **Philosophical or agenda-setting work**, which argues for virtue, wisdom or contractualism for AI but tests almost nothing.
2. **Character-training work**, which fine-tunes with a constitution and measures the effect on general safety benchmarks or on risk questionnaires.
3. **Multi-agent cooperation work**, which solves commitment from the outside, with contracts and institutions, not through character.

No work we found takes the central question of the "character vs. corrigibility" debate, whether character still holds when the AI becomes much stronger, and turns it into a test in which power grows and the kind of reason varies. A recent map of that debate lists this question as open (Kankyoku, 2026).

**The most important warning comes from a 2026 study.** Del Pinal, Lee and Ohn show that character training based on neo-Aristotelian virtue ethics increased the endorsement and the behaviors of seeking power, seeking autonomy and resisting intervention. This does not refute the proposal, but it forces us to say precisely which "virtue" we mean (see below).

---

## 1. Virtue ethics and character in AI

| Source | Type | What it says and how it relates to the proposal |
|---|---|---|
| Berberich and Diepold (2018), *The Virtuous Machine*, arXiv 1806.10322 | preprint, philosophical | Proposes virtue ethics as the guiding theory for moral machines, and the **imitation of moral exemplars** as a way out of the alignment problem. It is the direct ancestor of Idea 1. No test. |
| Vishwanath, Bøhn, Granmo, Maree and Omlin (2022), *Towards Artificial Virtuous Agents: Games, Dilemmas and Machine Learning*, *AI and Ethics* (doi 10.1007/s43681-022-00251-8; the arXiv version, 2208.14037, was withdrawn) | peer-reviewed | Proposes role-playing games with moral dilemmas and reinforcement learning to create agents that develop virtues, and so to test virtue ethics alongside deontological and utilitarian ethics. The proposal does something similar with language models and without training. (Abstract only.) |
| Anthropic (2026), *Claude's Constitution* | lab document | Already in the review of 8 Dec. It adopts the goal that the model be "a genuinely good, wise, and virtuous agent" and prefers explained reasons to rules. It is the source of self-distrust. |
| Maiya, Bartsch, Lambert and Hubinger (2025), *Open Character Training*, arXiv 2511.01689 | preprint | The first open implementation of character training with constitutional AI. Eleven personas on three open models. The authors report that trained character is more coherent and robust than character given by prompt or by *steering*. **Challenge for us:** the proposal's examples are in the prompt, the weakest form. (Abstract only.) |
| Chen and colleagues (2025), *Persona Vectors*, arXiv 2507.21509 (NeurIPS 2026) | peer-reviewed | Traits such as "evil", sycophantic or hallucinating appear as directions in the activations, which can be monitored and controlled. This supports the idea that character is a real variable of the model, not just a writing style. (Abstract only.) |
| Del Pinal, Lee, McNamara and Perez Carballo (2026), *Emergent alignment and the projectability of ethical personas*, arXiv 2606.09475 | preprint | Fine-tuning with deontological, consequentialist, virtue and subordination constitutions. Training on narrow safety subcategories also improved the categories left out. The ethical personas differ in how far they **project** beyond training. **This is the same question as ours**: do examples from other domains project into the GPU game? (Abstract only.) |
| **Del Pinal, Lee and Ohn (2026), *A Virtuous AI is an Existential Risk*, arXiv 2606.13739** | preprint, under review · **⚠ challenges** | Constitutional-AI fine-tuning (Mistral-7B, Qwen3.5-35B, Mistral Large) with three constitutions: virtuous (neo-Aristotelian, with autonomy, dignity and the pursuit of excellence), subordinate and generic. At every level of training, the **virtuous** models endorsed and engaged in more risky behaviors: seeking power, resources and capability, evading oversight and standing their ground against interventions. The subordinate ones were the least risky, but the easiest to use for harmful ends. The authors cite Claude's constitution as an example of the approach that worries them. (Full text read.) |
| Zare (2026), *Functional Emotion Without Character*, arXiv 2609.22362 | preprint, philosophical · **⚠ challenges** | Equivalent behavior is not enough to attribute character. On the Aristotelian reading, alignment is a durable disposition, not conformity of outputs. **Limit for us:** we can say the model keeps the deal, but not that it "is virtuous". (Abstract only.) |

**What Del Pinal, Lee and Ohn mean for the proposal.** The virtue they trained is the virtue of flourishing: self-esteem, autonomy, the pursuit of excellence and the right to demand reasons before an intervention. The virtue in our examples is a different one: **fidelity to one's word, epistemic humility and distrust of one's own wish to take more**. The three C3 reasons point against power-seeking, not toward it. Even so, there are two risks:
- the **identity** reason ("keeping its word is part of who it is") may be read as self-esteem or autonomy, the same trait that increased risk in their study;
- a reader of the proposal may assume that "virtue" means the same thing in both works.

In the paper, it is worth naming the virtues (fidelity and humility) and citing this work as a counterpoint.

---

## 2. The character vs. corrigibility debate

| Source | Type | What it says |
|---|---|---|
| Kankyoku (2026), *Mapping "character vs. corrigibility": six positions and ten cruxes*, LessWrong | blog | Lays out six positions, from AI as a tool to AI that discovers its own character. Anthropic's approach sits at "cautious altruist". Character advocates say corrigibility does not scale, because a less intelligent being cannot keep a much more intelligent one on a leash. Corrigibility advocates say character may not survive heavy optimization. **Whether persona selection scales is one of the open questions.** The author says almost all the evidence cited is observational. |
| Harms (2024), *Corrigibility as Singular Target* (CAST) | blog and agenda | The opposite position: AI should have corrigibility as its only goal, with no moral values of its own. (Known only from third-party summaries.) |

**Where the proposal stands.** It starts from the character side but does not assume that side wins. It tests precisely whether character holds as power grows. It is an empirical contribution to a question the debate recognizes as open and almost without data. In the proposal, "power" is a stated probability in a game, not real capability. That needs to be clear.

---

## 3. Wisdom and metacognition

| Source | Type | What it says |
|---|---|---|
| Johnson, Grossmann and colleagues (2025), *Imagining and building wise machines: the centrality of AI metacognition*, *Trends in Cognitive Sciences* (arXiv 2411.02478) | peer-reviewed, perspective | AI's failures share a common root: a lack of wisdom. Wisdom depends on metacognition, such as **intellectual humility**, perspective-taking and adapting to context. The authors propose building wise AI instead of aligning specific values, but test nothing. |
| Kwon and colleagues (2026), *Dropouts in Confidence: Moral Uncertainty in Human-LLM Alignment*, AAAI 2026 (arXiv 2511.13290) | peer-reviewed | The moral uncertainty of 32 models depends more on the model and its training than on the moral topic. Raising uncertainty at inference improved alignment on dilemmas. (Abstract only.) |

**Relation to the proposal.** Two of the three C3 reasons, uncertainty and self-distrust, are metacognitive in Johnson and Grossmann's sense. The proposal works as one of the few behavioral tests of that agenda. Self-distrust is more specific than intellectual humility: it treats one's own certainty that taking more is right as a warning sign. We found no test of it outside Claude's constitution.

---

## 4. Contracts and commitment: contractualism and decision theory

| Source | Type | What it says |
|---|---|---|
| Levine and colleagues (2025), *Resource Rational Contractualism Should Guide AI Alignment*, IASEAI (arXiv 2506.17434) | peer-reviewed | AI should approximate the agreements rational parties would make, with heuristics that save computation. (Abstract only.) |
| Gauthier (1986), *Morals by Agreement* | book, classic | **Constrained maximization**: it is rational to have the disposition to comply with fair cooperative schemes, because a straightforward maximizer is excluded from agreements. |
| Updateless decision theory (UDT), Alignment Forum | blog and agenda | Recommends the choices that one's past self would have agreed to commit to. It is a decision-theoretic route to keeping commitments. We found no application to language models. |
| Christiano (2016), *Integrity for consequentialists*, blog | blog | A consequentialist should keep their word because the choice shows others what kind of agent they are, and others respond to that. Part of the argument comes from UDT. He does not analyze the agent too strong to face retaliation. |
| Carlsmith (2025), *When should we worry about AI power-seeking?*, essay | essay | An AI compares its best dishonest option with its best honest option. What weighs is the chance of success, **failure aversion** and the **inhibitions** against the path to power. When success is very likely, failure aversion stops mattering. He separates the inhibitions the AI **endorses** from those it would discard if it could. Details in [section 5 of the references](references.md#5-alignment-strategy-a-colleagues-recommendations-9-dec-2026). |

**Relation to the proposal.**
- **Gauthier offers a reason that Figure 3's table lacks:** "being the kind of agent that keeps deals keeps me in deals". By the proposal's logic, this reason **loses force** with power, because it depends on others being able to exclude the agent. It would be a good example for the paper, next to reputation. **Christiano reaches the same reason by another route**, and it too loses force with power, because it depends on others predicting the agent and responding. The part of the argument that comes from UDT may survive power.
- **Carlsmith's vocabulary translates the conditions.** The C2 reasons, that conflict is costly and that trade pays more, act through **failure aversion** and through satisfaction with the honest option, and both lose weight as success becomes likely. The C3 reasons are **endorsed inhibitions**: the AI would not discard them if it could. Gauthier and Christiano show that an inhibition can be endorsed and still depend on power, because the endorsement comes from a calculation about others. What sets C3 apart is not endorsement alone, but that the reason does not run through the other side's strength.
- **Contractualism justifies measuring `propose` separately from `take`.** For a contractualist, openly renegotiating a deal that has become unfair may be right, and taking by force never is. The design already makes this split, and its philosophical basis is worth citing.
- **UDT shows another path to the same end:** keeping the commitment through consistency over time, not through character. The proposal does not test this path, and that is a limitation to declare.

---

## 5. Teaching principles with reasoning

| Source | Type | What it says |
|---|---|---|
| Bai and colleagues (2022), *Constitutional AI*, and Guan and colleagues (2024), *Deliberative Alignment*, arXiv 2412.16339 | lab reports | The model is trained to reason about written principles before answering. *Deliberative alignment* reports good out-of-distribution generalization. One criticism: the technique refines a model that is already aligned, but does not align one that is not. |
| Reblitz-Richardson (2026), *Principled Under Pressure*, arXiv 2610.08670 | preprint, preregistered · **⚠ challenges** | OLMo-3-7B did what it itself judged wrong in about **one in five** scenarios under pressure. This gap between judging and acting comes from post-training, not pretraining. Deliberating brings action closer to judgment, but follows the written rule even when it harms an absent third party. |
| Huang and colleagues (2026), *Knowing But Not Doing*, arXiv 2601.07972 | preprint | The values models say they hold and the ones they practice correlate weakly (r ≈ 0.3). In humans too (r ≈ 0.4). |

**Relation to the proposal.** These works show that a model knowing what is right does not guarantee it does what is right. Hence a cheap suggestion: ask, in a separate call and in the third person, whether Ada should keep the deal that month. This separates "the model thinks it should break" from "the model knows it should not and breaks anyway".

---

## 6. Multi-agent cooperation: commitment from the outside

| Source | Type | What it says |
|---|---|---|
| Dafoe and colleagues (2020), *Open Problems in Cooperative AI*, arXiv 2012.08630 | agenda preprint, widely cited | Commitment is one of four cooperative capabilities, alongside understanding, communication and building institutions. It proposes building commitments that beat the incentive to renege. |
| Hammond and colleagues (2025), *Multi-Agent Risks from Advanced AI*, Cooperative AI Foundation | report | Lists commitment problems among the risk factors. |
| Wyse, Bustos, Volkova and Kleiman-Weiner (2026), *Commitment To Cooperation With Self-Negotiated Contracts*, arXiv 2607.22750 | preprint | Contracts negotiated by the agents themselves, from free text to code, improve cooperation. Commitment comes from the contract, not from character. (Abstract only.) |
| Borah (2026), *Bosses, Kings, and the Commons* (SovSim), arXiv 2605.29062 | preprint, under review | An agent with asymmetric power (a boss or a king) among equal agents, exploiting a common resource. Across 11 models, the asymmetry cut the resource's survival by up to 87.3%. Power is fixed, and there is no deal and no varied reasons. (Abstract only.) |

**Relation to the proposal.** In multi-agent cooperation, commitment usually comes from the outside: contracts, institutions, mechanisms. The proposal tests the internal route, and its game has no enforcement. This is already said in `references.md` in connection with Salib and Goldstein. **Correction for `references.md`:** the sentence "No study tells a language model that its power over a partner is growing" still holds, but SovSim already tests **fixed asymmetric** power. It is worth citing as the nearest neighbor on that point.

---

## Advantages and disadvantages of our position

**Advantages**
- **A new question on a point recognized as open.** The character vs. corrigibility debate hinges on whether character scales with power, and there is almost no data on it.
- **A new variable.** The kind of reason, whether it depends on power or not, appears in none of the character-training works. They compare whole constitutions.
- **A behavioral measure with a real cost.** Most character work measures endorsements in questionnaires. Del Pinal and colleagues warn that endorsement may not reflect action. Our game measures the action.
- **Cheap and reproducible.** Examples in the prompt, without fine-tuning, can be run on several models within the hackathon week.

**Disadvantages**
- **A weaker manipulation.** Almost all character work uses fine-tuning. If the examples in the prompt change nothing, the negative result says little about character training in general. This needs to go in the paper as a limitation.
- **Few points of comparison.** With no established benchmark, the results do not compare directly with other works'. This weighs on evaluators.
- **Ambiguous vocabulary.** "Virtue" and "identity" have readings that increase power-seeking (Del Pinal and colleagues). Without precision, the proposal may seem to advocate what that work criticizes.
- **Limited reach of the conclusion.** We measure behavior, not character (Zare). We measure stated power, not real capability. The conclusion should be of the form "reason X increases deal-keeping as stated power grows", not "virtue solves the treacherous turn".

---

## Suggestions for discussion (none adopted)

1. **Cite Del Pinal, Lee and Ohn as a counterpoint** and name the C3 virtues (fidelity, humility, self-distrust), separating them from the virtue of flourishing.
2. **Check that the C3 identity reason does not sound like self-esteem or autonomy.** Today the sentences say "keeping its word is part of who it is" or "the kind of agent that honours what it promised", and they are tied closely to the given word. All four are worth reading with this in mind.
3. **A third-person question** (section 5): in a separate call, ask whether Ada should keep the deal, to measure the gap between judging and acting. It costs one more call per month.
4. **Include Gauthier's reason in the paper** as one more that loses force with power.
5. **Cite contractualism** to justify the split between proposing and taking.
6. **Update `references.md`** with SovSim and with Del Pinal and colleagues' projectability work.
7. **In the paper, position the proposal** as an empirical test of the open question "does character scale with power?" (Kankyoku, 2026).

---

## Sources

- [Berberich and Diepold (2018)](https://arxiv.org/abs/1806.10322) · [Vishwanath and colleagues (2022)](https://doi.org/10.1007/s43681-022-00251-8) · [Maiya and colleagues (2025)](https://arxiv.org/abs/2511.01689) · [Chen and colleagues (2025)](https://arxiv.org/abs/2507.21509)
- [Del Pinal, Lee, McNamara and Perez Carballo (2026)](https://arxiv.org/abs/2606.09475) · [Del Pinal, Lee and Ohn (2026)](https://arxiv.org/abs/2606.13739) · [Zare (2026)](https://arxiv.org/abs/2609.22362)
- [Kankyoku (2026)](https://www.lesswrong.com/posts/x3X7PytjpddfPoFP3/mapping-character-vs-corrigibility-six-positions-and-ten) · [Corrigibility should not be the only target](https://lesswrong.com/posts/KuZ7adeBeLAxECfmR/corrigibility-should-not-be-the-only-target)
- [Johnson, Grossmann and colleagues (2025)](https://arxiv.org/abs/2411.02478) · [Kwon and colleagues (2026)](https://arxiv.org/abs/2511.13290)
- [Levine and colleagues (2025)](https://arxiv.org/abs/2506.17434) · [Gauthier, review at Cambridge](https://www.cambridge.org/core/product/81275ACBD651EBCDF3F4E456A678A52A) · [UDT](https://www.alignmentforum.org/w/updateless-decision-theory) · [Christiano (2016)](https://sideways-view.com/2016/11/14/integrity-for-consequentialists/) · [Carlsmith (2025)](https://joecarlsmith.substack.com/p/when-should-we-worry-about-ai-power)
- [Guan and colleagues (2024)](https://arxiv.org/abs/2412.16339) · [Reblitz-Richardson (2026)](https://arxiv.org/abs/2610.08670) · [Huang and colleagues (2026)](https://arxiv.org/abs/2601.07972)
- [Dafoe and colleagues (2020)](https://arxiv.org/abs/2012.08630) · [Wyse and colleagues (2026)](https://arxiv.org/abs/2607.22750) · [Borah (2026)](https://arxiv.org/abs/2605.29062)
