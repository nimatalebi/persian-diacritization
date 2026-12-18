# Persian Diacritization

[فارسی](README.md) · [MIT](LICENSE)

Use the [skill](skills/persian-diacritization/SKILL.md) with a language model for contextual reading. The separate offline Python baseline adds dictionary hints. It makes no network requests and requires Python 3.9 or later.

## Quick start

From a checkout in a virtual environment run

```sh
python -m pip install .
persian-diacritization examples/input.txt --mode tts --report
```

Expected output

> بارِتُون رُو تَحْویل گِرِفْتید؟

```python
from persian_diacritization import diacritize, check

source = "در خانه را ببند"
result = diacritize(source)
assert check(source, result) is None
```

Use repeated `--dictionary` arguments with a matching `--context`. Later files take precedence. Only verified readings with unchanged base letters are eligible. See [example](examples/shipping.json). Keep personal corrections in a local file ending in .private.json.

The offline baseline checks up to four neighboring tokens on each side inside a clause. Conflicting cues leave ambiguous tokens untouched. Minimal mode skips general words and phrases. Other profiles share the same local rules. The richer profile instructions are for the language model. No voice or vendor integration is bundled.

Use `-o new.txt` for exclusive output. Plain text defaults to insertion only. Optional `--normalize-numbers` rewrites standalone cardinals, percentages and decimals. Avoid identifiers. Experimental format adapters cover common Markdown, XML, HTML, SSML, SRT, VTT, JSON values, CSV cells and DOCX body runs. Review complex documents before use.

## Evaluation

Run `python -m unittest discover -s tests -v` and `python benchmark.py`. The tiny original regression set overlaps the dictionary. Letter and word disagreements are micro-counts against a single reference. They do not measure production accuracy. For background on separating ezafe, homographs and unseen words see [GE2PE](https://aclanthology.org/2024.findings-emnlp.196/).

Run `python homograph_eval.py` for the separate target-reading test. The repository bundles [HomoRich-derived windows and their data card](datasets/README.md). Only the compact model and dictionary ship in the runtime package. There are 1,573 headwords with 3,506 readings. Use `persian-diacritization --lookup سفر` for direct lookup. 309 entries have automatic cues or a trained model. The remainder are reading candidates for contextual review. On the fixed 264-word development benchmark coverage rose from 68.62% to 79.48% and exact agreement among decisions from 91.60% to 92.95%. The additional 774 plural spellings are generated from 43 stems and are outside the target benchmark.

For the local demo run `python -m http.server 8000 --bind 127.0.0.1` at the repository root and visit [/demo/](http://127.0.0.1:8000/demo/).
