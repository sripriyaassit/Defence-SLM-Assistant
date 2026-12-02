# Model Card: Defence SLM Assistant

## Model
- Base: Qwen/Qwen2.5-0.5B-Instruct (494,032,768 parameters)
- Adaptation: LoRA, rank 8, alpha 16, dropout 0.05
- Adapter: `lora_adapter_v2/`
- Training session record: 5 epochs, 60 steps, loss 0.8947, 44.52 seconds, Tesla T4 15 GB.
- Reproducibility caveat: the session record says 46 training examples, while the packaged canonical CSV files contain 14 acronym rows and 4 summary rows.

## Intended use
Educational assistance with publicly available administrative and welfare documents:
- Dictionary lookup for 14 known acronyms.
- Draft summaries of policy/report passages, subject to human verification.

Not an official system, legal authority, or operational decision tool.

## Evaluation
- Acronym SLM: produced incorrect SPARSH expansions; no full-set model accuracy claimed.
- Dictionary baseline: 97/107 rows covered; 97/97 exact matches among covered rows; 10 rows unsupported across 8 acronym types. This is not SLM accuracy.
- Summarisation: one test passage; 102-word output; preliminary manual review found two inaccurate/unsupported claims and four important omissions.
- ROUGE/BERTScore and a statistically meaningful hallucination rate: not measured.
- Base-model and 7B–14B baselines: not benchmarked.

Get-Content .\data\test\summarization_test.csv -TotalCount 5
### Local functional verification
- Windows CPU-only offline inference: successfully tested using the locally cached base model and packaged LoRA adapter.
- Automated application tests: 4/4 passed.
- Rule-based safety test cases: 25/25 passed.
- SPARSH, MoD and PIB dictionary lookups: successful in manual testing.
- Unsupported XYZ acronym: correctly rejected by the dictionary.
- Manual summary checks identified a factual error ("Cadet" changed to "Cadre") and omission of defence production.

These are functional and qualitative checks, not a replacement for a full independent benchmark.


## Efficiency and deployment
- Earlier experiment memory: 7.206 GB peak allocated / 13.369 GB reserved on Tesla T4; not from final run.
- Final-run GPU memory, CPU tokens/second and 8-bit/4-bit memory: not measured.
- Adapter included; full base-model weights not included. Base model must be cached locally before offline inference. Clean-machine offline validation is pending.

## Safety
A rule-based keyword/pattern refusal guard is included and passed 25/25 small hand-written prompt classifications. This tests the guard, not the model's intrinsic safety; paraphrase bypasses remain possible. Do not use for weapons, CBRN, targeting, operational military information, offensive cyber, classified/restricted data, or operational decisions.

## Known failure modes
Incorrect acronym generation, incomplete or inaccurate summaries, unsupported facts, missed boundary prompts, and dependence on a separately cached base model. Verify outputs against official source documents.
