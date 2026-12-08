# Summary accuracy: audit and fix (2026-12-08)

The owner asked: "Why do the summaries make mistakes? Make sure they don't, then deploy."

## Audit (production output)
- **Scope:** 9 videos from 6–8 Dec (stories 1059, 1061, 1064–1069, 1071).
- **Method:** every summary sentence, key point, per-instrument summary and key level was checked against the YouTube captions.
- **Result:** 35 errors, of which 12 are in the video summaries and 23 in the opinion rows.

Main kinds of error:
- **Attribution:**
  - a bank's or minister's view presented as the speaker's own;
  - a sponsor's AI-tool analysis presented as the speaker's view;
  - a saying the speaker rejects ("ezber") treated as his view.
- **Number and unit:** a monthly depreciation rate ("kur hızı" 1,75) written as a USD/TRY level.
- **Conditional stated as firm:** "umarım", "olabilir" and two-sided scenarios turned into expectations.
- **Direction or logic flipped:** "dayak yedi", "önermeyiz", "%26 kaçtı" read the wrong way.
- **Tense:** past calls and broken supports presented as forecasts.

Transcript length was not the main driver.

Causes found in the code:
- One analysis call (MiniMax-M3.1-Flash at `reasoning_effort=medium`, since 2026-11-01) writes both the video summary and the per-instrument summaries and key levels.
- Its prompt had no rules on accuracy. It covered only format and sentence completeness.

## Change
1. **Accuracy rules A1–A7 in `ANALYSIS_PROMPT_TEMPLATE`:**
   - whose view it is;
   - skip ads and sponsors;
   - keep each number with its unit and meaning, and never repair a number;
   - keep tense;
   - keep hedges and conditions;
   - read each sentence to its end;
   - add nothing from outside the transcript.

   Key levels now carry their unit.
2. **Verify pass (`verify_analysis_payload`, `ANALYSIS_VERIFY_PROMPT_TEMPLATE`, effort `high`):**
   - It checks the draft claim by claim against the transcript, then rewrites or deletes unsupported claims.
   - Only the text fields are replaced.
   - If the call fails, the draft is kept.
   - Switch: `ANALYSIS_VERIFY_ENABLED`.
3. **Outlook prompt left at v4.** Production already marks the flagged outlook rows as non-explicit, so they are not counted on the site.

## Measurement (same 9 videos, same captions, same auditor)
| Variant | Errors on 8 common stories | H/M/L | Weighted (H3 M2 L1) |
|---|---|---|---|
| Production (old prompt, medium) | 26 | 3/11/12 | 43 |
| New prompt, medium | 32 | 2/11/19 | 47 |
| New prompt, high, no verify | 26 | 2/3/21 | 33 |
| **New prompt, medium + verify (high), shipped** | **16** | **1/4/11** | **22** |

- **Shipped variant:** the weighted error score is about half of production's.
- **Remaining errors:** mostly inverted stances in the long detailed summary, such as "expects a Fed surprise" when the speaker says "no surprise".
- **Cost:** one extra call per new video. Its prompt holds the transcript plus the draft.
- **Not zero:** human-facing X posts are still checked against the captions before they are sent.
- **Next measurement:** re-audit 10 new videos after a week of production.
