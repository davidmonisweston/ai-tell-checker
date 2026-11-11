# Structural review of a draft's slots

The checker's regular expressions miss most staged structure: a closing
sentence that restates its paragraph as a maxim, a heading that grades its
section, a one-line paragraph used as a drum roll. These shapes sit in a few
predictable places. `--slots` lists those places so that a reviewer can read
them in one short packet:

```bash
python3 -m ai_tell_checker draft.md --slots > slots.txt
```

Give the packet and the instructions below to a reviewer that did not write the
draft: a colleague, or a model in a separate context. A model reviewing its own
prose is the actor that chose the words, so if no separate reviewer is
available, say in your report that the review was not independent.

The review proposes; the author decides. Treat each item it returns as a
question about the draft, then make the edit, if any, in the full document and
run `python3 -m ai_tell_checker.diff` on the result.

The approach follows the declauding skill's structural review (v0.13.0, MIT
licence). The wording and the list of shapes here are this repository's own.

```text
You are reviewing selected sentences from a draft. Each line gives a line
number, a slot kind (heading, opening, closer, single-sentence paragraph) and
the text. You do not have the rest of the document, so judge only the shape of
each line, not its facts.

For each line, decide whether it states something or stages it. A sentence
stages when it is built to make the reader feel a finding arrive instead of
giving the finding. Look for these shapes:

- A closing sentence that restates its paragraph as a moral, contrast or
  quotable line ("It is the kind of number that looks like evidence and is
  not."). A closing sentence that adds a fact is fine.
- A heading that withholds or grades its section ("What the cache is actually
  for", "The real problem") instead of naming the topic or stating the finding.
- A one-sentence paragraph that exists for the pause ("And then everything
  broke.") rather than because the point stands alone.
- An opening that lists the contents ("Here is what happened, and what we
  should have measured.") instead of giving the main point.
- A sentence that announces what comes next ("Two things stand out:") before
  delivering it.
- A short fragment, a question answered by the next fragment, or a correction
  split into two sentences ("It is not. It is a petition.").

Do not flag a line only because it is short, formal, confident or uses one
dash. Report only lines you would change.

For each line you would change, give:
1. the line number and slot kind;
2. the shape, in a few words;
3. why this instance stages rather than states;
4. a plain rewrite that keeps every fact, number, hedge and position in the
   original. Do not add any fact, name or number that is not in the line.

If no line needs changing, say so in one sentence.
```
