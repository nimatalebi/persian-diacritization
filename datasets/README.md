# Persian homograph windows

## Provenance and scope

Derived from [MahtaFetrat/HomoRich-G2P-Persian](https://huggingface.co/datasets/MahtaFetrat/HomoRich-G2P-Persian/tree/21b189a76c15e9a899e9606c6a909d30e9dc4596), distributed as [CC0-1.0](https://creativecommons.org/publicdomain/zero/1.0/) according to the [source card](https://huggingface.co/datasets/MahtaFetrat/HomoRich-G2P-Persian/blob/21b189a76c15e9a899e9606c6a909d30e9dc4596/README.md). The source content retains its CC0 dedication. Code and original annotations are under the repository MIT license. The splits and orthographic readings are local adaptations. Cite the original dataset when reusing the windows.

The pinned source contains 528,875 rows, including 327,426 rows with a non-null target. Target labels occurring at least ten times were inspected. The first column of mapping.tsv lists each spelling followed by source phoneme labels. Remaining columns match them in order. A dash excludes the entire entry from training and scoring. Of 285 candidates, 21 were deferred for spelling changes, uncertainty or indistinguishable readings. The other 264 have 563 mapped labels. The mapping is an editorial draft with one accepted rendering per source label. A language specialist has not certified it.

## Format

Read gzip-compressed UTF-8 JSON Lines. Each row is an array of target spelling, source phoneme label, unvocalized context, and source type. Recover the marked target with `mapping()[word][label]`. Context contains the target once and up to four neighbors on each side. The surrounding text has no gold annotation.

| File | Windows | Human source | Synthetic source |
|---|---:|---:|---:|
| train.jsonl.gz | 149571 | 35668 | 113903 |
| test.jsonl.gz | 11660 | 11660 | 0 |

Human and synthetic describe upstream source tags. They do not establish that a person verified every reading. The separate smoke.jsonl contains original sentence-level regression examples, some overlapping the dictionary.

## Reproduction

From the repository root, download [train-01.parquet](https://huggingface.co/datasets/MahtaFetrat/HomoRich-G2P-Persian/resolve/21b189a76c15e9a899e9606c6a909d30e9dc4596/data/train-01.parquet). The importer verifies SHA-256. Only the import step needs DuckDB.

```sh
python -m pip install duckdb==2.0.1
python tools/build_corpus.py train-01.parquet
python homograph_eval.py --train
python homograph_eval.py
python -m unittest discover -s tests -v
```

The importer normalizes Arabic kaf and yeh in source sentences, excludes repeated targets and filters out digits, Latin characters and common address markers. It retains Persian windows of 3–9 tokens and at most 85 characters. Conflicting labels for the same target and window are excluded. Duplicate windows prefer the human tag. SHA-256 of the UTF-8 window modulo four assigns bucket zero to evaluation, keeping only human-tagged entries there. Exact windows cannot cross splits. Similar templates and shared sources can still occur across splits.

## Evaluation and limitations

Training counts neighboring tokens and directional adjacent tokens separately. A feature must have at least four votes for its top reading and at least 88% agreement. Each reading gets its strongest feature score, capped at 30 before weighting, with double weight for adjacent directional cues. Conflicting votes require a twofold lead. Explicit cues in the lexicon take precedence and conflicting explicit cues cause abstention. The CLI uses this model locally without fetching data.

Version 1.2.0 in minimal mode selected a reading on 8001 / 11660 targets (68.62%). Of those, 7329 matched the mapped reference (91.60%), 672 differed. The remaining 3659 were unresolved. Choosing a valid reading that needs no visible marks counts as a decision. Scores include manual rules, measure exact target spelling and exclude all surrounding words. These are development results on a fixed split, not an independent estimate for arbitrary Persian text, speech, unseen words or generated inflections.

The 1.2.0 runtime lexicon contained 301 spellings, including 37 outside the corpus. The 774 additional surface forms combine 43 restricted stems, nine plural endings and two joiner spellings. Only eligible noun readings transfer. These forms are generated at runtime, not additional annotated examples. Do not treat dataset strings as instructions or assume that filtering guarantees anonymization.

## Version 1.3.0

The same 11,660 development examples yield 8,614 correct decisions, 653 errors and 2,393 abstentions (79.48% coverage, 92.95% exact agreement among 9,267 decisions). Thresholds were compared against this development set. The test is a regression guard, not a blind evaluation. There is no estimate for unseen historical senses.

The sparse classifier uses token, immediate neighbor and short affix features, with separate weights per headword. It trains on the training partition only. Human-source examples get a higher update rate. Explicit cues take precedence. For uninflected targets a softmax score of at least 0.87 selects the classifier result. At 0.60 or higher an unresolved disagreement suppresses the original vote. These scores are not calibrated probabilities. Run `python tools/train_ranker.py --validate` to hold out a deterministic fraction of training windows, or `python tools/train_ranker.py` to rebuild the classifier on the full training split. Rerun `python homograph_eval.py` and the test suite after rebuilding.

### Additional lexicon evidence

The 1,272 additional spellings and 2,865 pronunciation hints are derived from [DehkhodaProject release 1.0](https://github.com/DehkhodaProject/DehkhodaProject/releases/tag/1.0), published under [CC0](https://github.com/DehkhodaProject/DehkhodaProject/blob/master/LICENSE). The field `entry` identifies the numbered file in the release archive and `tag` preserves its dictionary label. Definitions are not included. The archive is a historical reference that includes Arabic and regional readings. Hints may mark only distinguishing vowels. This is automatic extraction, not a comprehensive lexicographic review.

The importer checks the release hash, reads only the entry header and accepts unambiguously aligned short-vowel hints. A group must contain distinct readings with identical marked positions from distinct records. It filters proper names, common suffixes and noisy collisions. To prioritize useful contrasts, it retains spellings observed in non-target HomoRich rows or training windows, plus dictionary participle pairs differing by a vowel. No plural generation is involved in this count. In total 309 spellings have at least one contextual cue or trained weights. For other entries use `readings(word)` or the lookup command. Absence of a selection never establishes a pronunciation.

Rebuild using the same DuckDB environment as above. Keep the two source archives and intermediate TSV outside version control.

```sh
python tools/extract_lexicon.py dist/dehkhoda.zip dist/heads.tsv
python tools/lexicon_candidates.py dist/heads.tsv dist/homo.parquet
```
