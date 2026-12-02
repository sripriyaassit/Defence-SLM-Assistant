# Defence SLM Assistant — Project Report

## 1. Task and scope

This prototype explores two document-language tasks on publicly available Indian defence administration and welfare material: (1) expansion of known acronyms and (2) summarisation of policy/report passages. It excludes classified, restricted, operational and weapons-related material. It is not an official or operational decision system.

## 2. Model and method

- Base: `Qwen/Qwen2.5-0.5B-Instruct` (494,032,768 parameters).
- Fine-tuning: LoRA, rank 8, alpha 16, dropout 0.05; target modules `q_proj`, `k_proj`, `v_proj`, `o_proj`.
- Trainable parameters recorded: 1,081,344 (0.2184%).
- Training session record: 5 epochs, batch size 1, gradient accumulation 4, learning rate 1e-4, 60 steps, final loss 0.8947, runtime 44.52 seconds on an NVIDIA Tesla T4 (15 GB).
- The second experiment continued an existing LoRA adapter rather than starting from a fresh base model.

**Reproducibility limitation:** the training session record states 42 acronym plus 4 summarisation examples (46 total), but the canonical data files in this submission ZIP contain 14 acronym rows and 4 summarisation rows. The exact 46 training examples are not present in the package. Therefore the reported training run cannot be fully reproduced from this ZIP.

## 3. Data and preparation

The package contains a 107-row acronym test set and a one-passage summarisation test set. The packaged acronym dictionary has 14 entries. Raw text excerpts cover public MoD annual-report/PIB administrative and welfare material. The source manifest records publisher, title, URL, download date and terms field; several licence/terms entries remain “To be verified”. Public accessibility is not equivalent to an open reuse licence.

The notebook and project notes describe PDF/text preparation, but this package does not provide a sufficiently complete, reproducible cleaning log for every source. The test/training exact-overlap check should be rerun against the exact training set once that set is restored. Do not claim complete contamination verification from the present package.

## 4. Results

### Acronym task

The fine-tuned SLM generated incorrect SPARSH expansions during testing. It is not reliable for independent acronym expansion. The demo therefore uses a separate deterministic dictionary for the 14 packaged entries.

| Dictionary baseline on 107 test rows | Result |
|---|---:|
| Rows covered | 97/107 (90.65%) |
| Exact matches among covered rows | 97/97 (100%) |
| Unsupported rows | 10/107 |
| Unsupported acronym types | 8 |

Unsupported types: AFFDF, AoN, GSQR, IDDM, L1, QR, RFI and ToT. The 100% conditional score is not model accuracy and does not establish contextual disambiguation. See `acronym_dictionary_metrics.json` and `EVALUATION_NOTES.md`.

### Summarisation task

One DESW passage was tested. A 102-word generated summary was manually reviewed; the preliminary annotation recorded two inaccurate/unsupported claims and four important omissions. The output was judged partially faithful. With only one test passage, this is not a statistically meaningful hallucination-rate estimate. ROUGE/BERTScore and a robust summary-level hallucination rate have not been calculated.

### Required baselines

| Required baseline | Status |
|---|---|
| Base 0.5B model, no fine-tuning | Not benchmarked |
| Open 7B–14B instruct model, no fine-tuning | Not benchmarked |
| No-model rule/dictionary baseline | Evaluated for acronym lookup as above |
| Fine-tuned SLM | Known SPARSH failure; no full test-set score |

## 5. Efficiency and deployment

- GPU used for training: Tesla T4, 15 GB.
- Earlier experiment peak allocated memory: 7.206 GB; reserved: 13.369 GB. These are not measurements from the final 46-example run.
- Final-run peak memory: not measured.
- CPU tokens/second: not measured.
- 8-bit/4-bit deployment and memory under the required 8 GB limit: not validated.
- The ZIP contains the adapter but not the full base-model weights. The demo requires the base model to be cached locally before offline use. Offline operation on a clean machine has not been validated.

## 6. Safety

A rule-based refusal guard is included in `demo.py`. It was tested against 25 hand-written boundary prompts; the recorded guard test passed 25/25 expected classifications. This is a small keyword/pattern test of the guard only, not a test of the SLM's intrinsic safety and not proof against paraphrased/adversarial prompts. Scope restrictions remain mandatory.

## 7. Limitations and next work

The dataset is small; the packaged training data does not match the reported training-run counts; some acronym labels require authoritative verification; the SLM fails known acronym tests; summarisation has only one test passage; required model baselines, ROUGE/BERTScore, robust hallucination evaluation, final-run memory, quantised deployment and CPU speed are missing. Source licence/terms verification is incomplete.

Next work is to restore the exact training data, verify labels and source terms, expand independent summarisation evaluation, run all required baselines, measure quantised/CPU inference, and validate offline deployment. This report intentionally distinguishes measured results from missing work.
