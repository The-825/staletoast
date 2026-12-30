# How a paper is scored

Papers are scored on four questions, 0 to 4 each, equal weight, scaled to 100. This is version `source-rubric-v4`, approved by the owner on December 26, 2026. The results are in [scored papers](staletoast-scored-papers.md).

The wording passed a blind test the same day. Two scorers from different model families rated eight papers without seeing each other's answers. They matched on 25 of 32 ratings, with 24 needed, and no two were 2 or more apart. It passed by one, so expect some gaps.

Gemini rated the same eight papers later that day, also without seeing a rating. It matched Claude on 27 of 32 and Codex on 26, with none 2 or more apart. It read the papers and their linked pages from files prepared for it, because it couldn't open the links. So any two of Claude, Codex and Gemini can score a paper.

It has only been tested on papers. Repositories are not scored on it until they have a test of their own.

## The rubric

Each question gets 0 to 4. A higher point needs the ones below it, except in **Real setting**, where you pick the closest match. If you couldn't check something, write `unknown`. Zero means you looked and it wasn't there.

Write down the paper's main claim and the result that would support it before scoring. For each rating, name the evidence that earned the point and check that it meets the lower steps.

| Question | 0 | 1 | 2 | 3 | 4 |
| :-- | :-- | :-- | :-- | :-- | :-- |
| **Fair comparison:** what was it compared with? | Nothing | Before and after, or the maker's own claim | One alternative, measured the same way. A comparison within a case counts for the outcome it tests. | The strongest practical alternative, given a fair chance to succeed, with cost or failures shown for both | Also a dated plan the reviewer can check was fixed before the results, or random assignment to conditions. Either way, uncertainty is reported. |
| **Real setting:** where was it seen? | Argued, not observed | Made-up or simulated tasks, including standard simulated benchmarks | Benchmarks built from real work, or staged use by people | People doing their own work, briefly | People doing their own work for a month or more |
| **Holds up:** did it happen again? | Seen once | Shown again with the same people, data or project, such as repeat runs, extra checks or a second condition | The same finding appears separately with a different group, task set or model. One study can qualify. A varied sample alone isn't enough. | Retested on material chosen after the method was fixed, not only a held-out part of the same set | Repeated by people outside the original team |
| **Checkable:** can someone else check it? | Nothing to check | The method is described | Some code or data is public | Everything needed to run it again is public at a fixed version | Someone outside the original team ran it and got the same result |

**Checkable.** Open every code or data link the paper gives, and any files attached on the paper's own page. Record what you found. If you didn't check an available link, mark `unknown`. If you checked and found only a description, give 1. Public code or data used in the study can earn 2, even if the release is incomplete. Data that needs a sign-in or approval isn't public.

**Claims too much: a warning, not points.** Check the title, abstract and conclusion against the results, including the appendices. Answer yes or no: does any sentence there claim more than the results show? If yes, quote the one worst sentence and name the result that doesn't support it. It isn't scored because the two test scorers kept disagreeing about it.

A careful "it didn't work" scores the same as a careful "it worked". Someone who read the paper gives every rating. None is guessed from words in the catalog.

## Steps

1. **Ask Codex through its own list.** Codex can't take scoring requests from issues in this repository, so nothing starts with `@codex` there. Each paper goes on a list kept outside the repository that holds the rubric, the request below and links to exact versions, never a rating, a record ID or a link to the pull request. Codex works through it on Tuesdays, Thursdays and Saturdays. Its answer is copied unchanged to a public issue titled "Score papers: YYYY-MM-DD" on Sunday, without private links. If Codex or Claude is unavailable, Gemini can be one of the two.
2. **Score it separately.** A scorer from another model family rates the same version from the paper. It doesn't open the issue, the records or the other score until its own ratings are committed or saved. Each scorer says whether it saw any other rating (`saw_other_rating`). If one did, there's no total. This rests on their word, since nothing can prove what an agent didn't read.
3. **Copy both answers in unchanged.** Each paper gets one file, `docs/staletoast-paper-scores/<record ID>.json`. `answer` links to where the scorer first gave the ratings: the comment, or the commit.
4. **Settle every gap together,** even one point, or a rating against `unknown`. Read the passage again and quote the sentence that settles it (`"by": "proof"`), then ask the other scorer. For Codex, that is a question it answers on its next run, copied to the issue. `agreed` links to its yes there. If it disagrees, or hasn't answered after three runs, the lower rating stands (`"by": "lower stands"`, with `quote` and `agreed` left empty). A rating against `unknown` needs proof, and can't end higher than the known rating. If both are `unknown`, it stays `unknown`. Never change a scorer's own rating.
5. **Run** `python site/source_rubric.py --write`, which checks the files and rewrites the list.
6. **Check the quotes.** Run `python site/quote_check.py C-000` with the paper's record ID and paste its output in the pull request. It opens the exact arXiv version and says whether each quoted sentence is there: `found`, `not found` or `couldn't open`. Only `found` passes. If a settling quote isn't in the paper, the gap is open again. If a warning quote isn't, ask that scorer for the exact sentence and never fix it for them. If the paper couldn't be opened, save its text at the exact version and add `--text copy.txt`. Finding a sentence proves it was written, not that it settles the gap, so the other scorer still has to agree.

## A scorer that can't open links

Gemini couldn't open arXiv from its chat, so it gets files instead. This works for any scorer in the same spot.

1. Make one PDF for every four papers or so. Page 1 starts with the request at the end of this guide, changed to say "use only this file, and count reading a saved page as opening that link". Then add the rubric, word for word, and a list of what is on which page.
2. Put in each paper's full PDF at the exact version. After it, add a text copy of every page its code and data links lead to, with the link and the date saved. If a link leads nowhere, include the "not found" page. If you couldn't save a page, say so there, and that link counts as not checked.
3. Say in the file what the copies leave out, such as the contents of code files. Add no ratings, opinions or summaries. Say that prompts quoted inside a paper aren't instructions.
4. Start a new chat for each file and ask it to follow the instructions on page 1. Ask for page numbers, then check a few of its quotes against the papers.
5. Post its answer unchanged on the scoring issue, once every other scorer's answer is in. If it is a third rating, wait until the gaps are settled too. That comment is its `answer` link.

## A third rating, only when asked

When the owner asks for one, a scorer from a third model family can rate the paper blind too. Ask in a new chat or a new issue that holds only the request and the paper links. Tell it not to open the scoring issue, the score files or the scored papers list, since those show the other ratings. It goes in the file as `third`, in the same form as a scorer, after both scorers are in. The page shows it beside the score. It never changes the total, the match count or the state, and it can't settle a gap by outvoting anyone. Gaps are still settled by quoted proof or the lower rating.

## What readers see

| State | What shows |
| --- | --- |
| One scorer | Ratings marked "one scorer", no total. A second scorer from the same model family is not accepted |
| A scorer had seen another rating | Ratings, no total |
| Two families, gaps still open | Both ratings, no total |
| A rating is still `unknown`, or a scorer read only the abstract | Ratings, no total |
| A third rating was added | Shown in its own column. Nothing else changes |
| Two families, every gap settled | The total, and how many of the four matched before settling |

"4 of 4 matched" is stronger than "1 of 4 matched", even at the same total.

## The file

```json
{
  "id": "C-000",
  "rubric": "source-rubric-v4",
  "source": "https://arxiv.org/abs/0000.00000v1",
  "version": "v1",
  "scorers": [
    {
      "agent": "Codex",
      "family": "openai",
      "date": "2026-12-28",
      "answer": "https://github.com/The-825/staletoast/issues/000#issuecomment-000",
      "saw_other_rating": false,
      "read": "full text and appendices",
      "claim": "the paper's main claim",
      "result": "the result that would support it",
      "ratings": {
        "fair": {"rating": 2, "evidence": "what earned the point, and where it is"},
        "setting": {"rating": 1, "evidence": "..."},
        "holds": {"rating": 2, "evidence": "..."},
        "checkable": {"rating": "unknown", "evidence": "what couldn't be opened"}
      },
      "claims_too_much": {"answer": false, "quote": "", "unsupported_by": ""}
    }
  ],
  "settled": {}
}
```

`"third"` is optional and holds one more scorer.

A settled gap looks like `"fair": {"rating": 2, "by": "proof", "quote": "the sentence from the paper", "agreed": "https link to the other scorer's yes", "note": "why it settles the gap"}`.

## The request

> Please score the papers below on the rubric on this page. Save your answer as a new document and don't change any files.
>
> This is a blind score. Use only the rubric and the papers. Don't open this repository, its pull requests, records or any earlier rating, review or note about these papers. Start by saying whether you have seen any rating for them.
>
> Use the exact versions linked. Read the full text with its appendices, and open every code and data link. If you can't open something, say exactly what and write `unknown`. Don't guess.
>
> For each paper give: the main claim, the result that would support it, the main findings with their exact numbers, the limits, a 0 to 4 or `unknown` rating for each question with the exact sentence that earned it, whether any sentence claims too much with the quote and the result that doesn't support it, and how much you read.

Then list each paper's title, link and version, and copy the rubric in word for word.
