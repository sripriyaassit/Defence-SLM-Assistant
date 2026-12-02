# Evaluation notes

## Acronym dictionary baseline
Run: `python evaluate_acronyms.py`

The script performs exact string matching of the dictionary expansion against the supplied expected expansion. It does not call the language model and does not test whether sentence context correctly disambiguates an acronym.

Observed result on the packaged 107-row test set:
- 97 rows covered by the 14-entry dictionary.
- 97 exact matches among covered rows.
- 10 rows unsupported, covering 8 acronym types: AFFDF, AoN, GSQR, IDDM, L1, QR, RFI and ToT.
- Coverage-adjusted exact match: 97/107 = 90.65%.
- Exact match among covered rows: 97/97 = 100%.

The 100% figure is conditional on dictionary coverage and must not be presented as model accuracy. The 8 unsupported acronym types are the intended difficult/civilian-meaning cases in this test file, but their labels and ambiguity status still require authoritative source verification.

## Summarisation
Only one summarisation test passage is packaged. A prior manual review recorded two inaccurate/unsupported claims and four important omissions in a 102-word generated summary. This is a preliminary single-example review, not a statistically meaningful hallucination-rate estimate. ROUGE/BERTScore and a multi-example hallucination rate have not been computed.

## Baseline requirements not completed
- Base Qwen2.5-0.5B-Instruct without fine-tuning: not benchmarked on the packaged test set.
- Open 7B-14B instruct model: not benchmarked.
- SLM acronym generation: known SPARSH failures were observed; no full 107-row model evaluation was run.
- Rule-based dictionary: evaluated above.
