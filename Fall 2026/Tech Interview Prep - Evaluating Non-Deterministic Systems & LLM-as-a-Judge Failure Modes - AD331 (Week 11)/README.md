# Tech Interview Prep - Evaluating Non-Deterministic Systems & LLM-as-a-Judge Failure Modes - AD331 (Week 11)

*1. Context:*

Traditional software tests rely on deterministic assertions with exact expected answers. Generative AI and agentic systems are different: creative writing, multi-document summarization, conversational support, open-ended code generation, and multi-step reasoning may have no single deterministic “ground truth.” Multiple responses can be correct, high quality, and contextually aligned.

To evaluate these tasks at scale, production systems often use an **LLM-as-a-Judge** architecture, routing an output to a secondary evaluator model guided by a rubric. This introduces systematic risks, including position bias, verbosity bias, self-enhancement/egocentric bias, and alignment calibration drift or prompt-injection vulnerabilities. Senior AI reliability and LLMOps engineers therefore combine reference-free heuristics, component assertions, rubric-constrained judges, and statistical debiasing.

*2. Objective:*

Demonstrate technical mastery of non-deterministic LLM evaluation architectures and automated judge calibration by:

1. Formulating a comprehensive evaluation strategy for open-ended tasks without ground truth using the **Triad of Evaluation**: deterministic assertions (syntax, schemas, length), reference-free heuristics (semantic similarity, toxicity, readability), and model-based judging.
2. Deconstructing LLM-as-a-Judge failure modes: position bias, verbosity bias, self-preference/egocentric bias, and authority/tone bias.
3. Designing engineering mitigations: pairwise position swapping (A/B and B/A calibration), few-shot rubric-anchored scorecards, multi-judge ensembles, and chain-of-thought pre-scoring justification.
4. Establishing continuous validation frameworks by tracking human-to-judge correlation metrics such as Cohen’s κ, Spearman’s ρ, and Gwet’s AC1, and integrating synthetic evaluation gates into CI/CD pipelines.

*3. Source Files:*

The slide deck files and self-authored visual diagrams are included in this folder:

- `Slides - Tech Interview Prep - Evaluating Non-Deterministic Systems & LLM-as-a-Judge Failure Modes - Week 11 - AD331_Darasen.pdf`
- `Slides - Tech Interview Prep - Evaluating Non-Deterministic Systems & LLM-as-a-Judge Failure Modes - Week 11 - AD331_Darasen.pptx`
- `slide2.png`, `slide3.png`, `slide4.png`, and `slide5.png`

*4. YouTube Link:*

https://youtu.be/oeZTSxzK0xs
