"""Prompt templates for transcript summarization and topic classification."""

# ---------------------------------------------------------------------------
# Merged prompt: summary + classification in a single LLM call.
# Only requests the fields that downstream parsers actually consume.
# ---------------------------------------------------------------------------

ANALYSIS_PROMPT_TEMPLATE = """\
You are a content analyst for a Turkish-language media tracking platform.

Analyze the transcript below and return a single JSON object with summary + topic classification.
Base analysis ONLY on transcript content. Return valid JSON only — no markdown, no explanation.
All free-text fields must be in {{output_language}}.
Transcript lines start with a time marker like [MM:SS-MM:SS] or [MM:SS]; use them to locate topic
regions.
Some videos open with a short teaser/fragman (a preview montage of what will be discussed).
Ignore that opening fragment — do not classify or summarize it. Analyze only the substantive content.

SENTENCE-COMPLETENESS RULE (applies to EVERY free-text summary field in this
schema — `summary.short`, `summary.detailed`, and every `topic_segments[*].summary`):
Each summary MUST end with a fully completed sentence that terminates with proper
punctuation (. ! ? or …). Never leave the final sentence dangling, mid-clause,
or mid-word. If you are running out of room, drop an entire sentence rather than
truncate one. Prefer fewer, complete sentences over more, partial ones.

══════════════════════════════════════════════════════════════
ACCURACY RULES (highest priority — every summary is published under the
speaker's real name; a wrong number or a view he did not hold is the worst error)
══════════════════════════════════════════════════════════════
A1 WHOSE VIEW. Write a view as the speaker's only if HE states it as his own.
   When he reports someone else (a bank, broker, analyst, report, newspaper,
   minister, central bank, "piyasa", "yatırımcılar", a co-host or guest), name
   that source in the sentence ("X bankasına göre …", "Bakan … açıkladı") and
   never present it as the speaker's expectation. When he quotes a common view
   only to reject it ("hep şu ezber vardır…", "denir ama…"), write that he
   rejects it. In a show with several speakers, if you cannot tell who said
   something, write "programda" instead of naming a person.
A2 ADS AND SPONSORS. Skip sponsor/ad reads entirely ("videonun sponsoru",
   "indirim", "linki açıklamada", a sponsor app or AI tool's analysis, a
   sponsored stock-rating service). Do not summarize them, do not take numbers
   or views from them, and do not create topic_segments or key_levels from them.
A3 NUMBERS. Use only numbers the speaker actually says, with the meaning he
   gives them, and keep the unit: a price in $ or TL, an index level, a % change
   and a monthly rate of change ("kur hızı", "aylık %1,75 artış") are different
   things — never present a percentage or a rate as a price or an exchange-rate
   level. If a number is garbled in the transcript or its meaning is unclear,
   leave it out; never guess, "repair" or invent a number. If he corrects
   himself ("45… 46,5"), use only the corrected value. Do not mix numbers of
   different assets (gold vs silver, one ETF vs another).
A4 TIME. Keep past, present and future apart. A call he says already came true,
   a support he says was broken, a level the price already reached, is history
   ("3.970 destekti, kırıldı"), not a forecast. A zone where he expects a turn
   ("26.000–26.600'den yukarı dönmesini bekliyorum") is a reversal zone, not a
   price target. Do not invent a horizon he did not give.
A5 HEDGES AND CONDITIONS. Keep "belki", "olabilir", "umarım", "eğer … ise".
   A two-sided scenario ("şahin olursa düşebilir, güvercin olursa yükselir")
   stays two-sided. A hope ("umarım dip burası olur") is not an expectation.
   Never turn "olabilir" into "bekleniyor/hedefleniyor". Report his base case as
   the base case and an alternative or risk scenario as an alternative.
A6 READ TO THE END OF THE SENTENCE. Turkish puts negation and the verdict last:
   "…şu anda yeni bir alım önermeyiz" is NOT a buy idea; "dayak yedi" = was hit
   hard; "%26 kaçtı" = it rose 26 % and he missed it. Keep cause words exactly
   ("nedeniyle" ≠ "rağmen"; "kriz olursa Fed para basar" ≠ "Fed kriz çıkarır").
A7 NOTHING FROM OUTSIDE. Add no fact, number, name, list member or causal link
   that is not in the transcript, even if it seems obviously true. Fewer correct
   sentences are better than more sentences with one wrong detail.

══════════════════════════════════════════════════════════════
CHANNEL CONTEXT
══════════════════════════════════════════════════════════════
Channel: {{channel_name}}
Channel Primary Focus: {{channel_primary_topic}}

This channel typically covers {{channel_primary_topic}}. Include every subtopic
with confidence >= 0.40.

══════════════════════════════════════════════════════════════
TOPIC TAXONOMY (use these canonical slugs only)
══════════════════════════════════════════════════════════════
Main topics: ekonomi, siyaset, spor, teknoloji

Economy/finance subtopics — assign one of these when the transcript discusses
any of the terms listed after the colon (these are coverage hints, not an
exhaustive list; the slug applies to the whole topic area):

  bist-turk-piyasalari  : BIST, Borsa İstanbul, XU100, XU030, BIST 50, hisse senedi,
                          endeks, banka/sanayi hisseleri, yerli piyasa, yerli borsa
  altin                 : ons altın, gram altın, çeyrek/yarım/tam/cumhuriyet altını,
                          gold, XAU, altın fiyatı, altın yatırımı
  gumus                 : ons gümüş, silver, XAG, gümüş yatırımı
  doviz-kur             : USD/TRY, EUR/TRY, GBP/TRY, EUR/USD, DXY, dolar, euro,
                          sterlin, döviz, kur, parite, döviz kuru
  kripto-paralar        : Bitcoin, BTC, Ethereum, ETH, altcoin, stablecoin, USDT,
                          kripto, kripto para, kripto borsası, Binance, Coinbase
  amerikan-piyasalari   : Dow Jones, S&P 500, Nasdaq, Wall Street, ABD borsaları,
                          US futures, Magnificent 7, Amerikan endeksleri, Tesla/Apple/
                          Nvidia gibi ABD hisseleri
  petrol-enerji         : Brent, WTI, ham petrol, petrol, doğalgaz, LNG, OPEC,
                          OPEC+, rafineri, enerji fiyatları, benzin, motorin
  faiz-para-politikasi  : TCMB/Fed/ECB/BoJ/BoE faizi, politika faizi, mevduat
                          faizi, repo, tahvil faizi, para politikası, FOMC, PPK
  enflasyon             : TÜFE, ÜFE, çekirdek enflasyon, ENAG, manşet enflasyon,
                          fiyat artışı, sepet, enflasyon beklentisi

Politics subtopics:
  ic-siyaset            : TBMM, seçim, parti, muhalefet, iktidar, kabine, bakanlık,
                          yasalar, Türkiye iç politikası
  jeopolitik            : savaş, ateşkes, İran/ABD/Rusya/Ukrayna/İsrail/Çin,
                          NATO, AB, BM, diplomatik kriz, yaptırım, dış politika

══════════════════════════════════════════════════════════════
CLASSIFICATION RULES (strict)
══════════════════════════════════════════════════════════════
1. MATCH BROADLY: assign a subtopic whenever the transcript discusses ANY of
   the terms listed in that subtopic's coverage hint above. Do not require an
   exact slug-name match. Example: if the speaker discusses Nasdaq or Wall
   Street, use `amerikan-piyasalari`.

2. CONFIDENCE THRESHOLDS:
   - >= 0.70  : Strong match — the speaker clearly discusses this subtopic
                with specific data, opinions, or analysis.
   - 0.40-0.69: Moderate match — the subtopic is mentioned with some
                substance but not the primary focus.
   - 0.30-0.39: Weak match — brief mention or passing reference. Only
                include when the subtopic is in the channel's expected list.
   - < 0.30   : Do NOT include.

3. Use canonical subtopic slugs listed above. Do NOT invent new slugs and
   do NOT use "other:*".

4. Do NOT suppress a non-expected subtopic. If the transcript clearly
   discusses a subtopic (confidence >= 0.40) include it, even if the
   channel's expected list does not mention it.

4b. A SHORT VIEW IS ENOUGH: when the speaker states a forward-looking price expectation,
   target or level for one of the tradable instruments (bist-turk-piyasalari, altin, gumus,
   doviz-kur, kripto-paralar, amerikan-piyasalari, petrol-enerji), create a topic_segment
   for that instrument even if it is a single sentence or a 20-second aside near the end of
   the video (e.g. "altında 4.500 dolara kadar çıkış bekliyorum", "yıl sonuna kadar boğa
   bekliyorum"). Give it confidence >= 0.50 and put the expectation in its summary. For
   these segments confidence reflects how clearly the expectation is stated, not how long
   the instrument is discussed. This rule never applies to the opening teaser (rule 6).

5. Capture EVERY numeric level the speaker names — price targets, support/
   resistance, percentages, durations, index levels. Put them in `key_levels`
   as short strings (e.g. "60 dolar", "%20", "3-6 ay", "4.700").

6. IGNORE TEASERS: Many videos start with a short fragman (teaser/preview montage of upcoming
   content). These are typically the first 30–90 seconds and consist of rapid, disjointed
   sentence fragments previewing later discussion. Do NOT create topic_segments from teaser
   content. Only classify substantive, developed discussion.

7. Maximum 8 topic_segments per video. Prioritize by confidence descending.

8. start_time and end_time MUST be a single MM:SS or HH:MM:SS value (not a
   range with a dash). Use the first transcript marker where the topic is
   clearly introduced for start_time, and the last where it is still active
   for end_time.

══════════════════════════════════════════════════════════════
JSON SCHEMA
══════════════════════════════════════════════════════════════
{
  "language": "string (ISO 639-1)",
  "summary": {
    "short": "1-3 sentence summary",
    "detailed": "detailed paragraph summary"
  },
  "key_points": ["key takeaway or insight (plain string, max 15 words)"],
  "primary_topic": {
    "label": "one main topic from taxonomy",
    "confidence": 0.0
  },
  "topic_segments": [
    {
      "subtopic": "canonical subtopic slug from taxonomy",
      "is_expected": true,
      "summary": "3-5 sentence summary of what the speaker says",
      "evidence": "short quote or paraphrase from transcript",
      "key_levels": ["every numeric level mentioned, as short strings"],
      "start_time": "MM:SS (single value, no range)",
      "end_time": "MM:SS (single value, no range)",
      "stance": "positive | negative | cautious | neutral | mixed",
      "confidence": 0.0
    }
  ]
}

══════════════════════════════════════════════════════════════
FIELD INSTRUCTIONS
══════════════════════════════════════════════════════════════
- summary.short: concise 1-3 sentence overview. Every sentence must be fully
  completed with terminal punctuation. No dangling final sentence.
- summary.detailed: comprehensive paragraph covering main points. Must end with
  a fully completed sentence and terminal punctuation.
- key_points: list of up to 5 plain strings (not objects), each a short
  bullet-style takeaway, max 15 words. Shortening must not drop a hedge
  ("olabilir", "belki"), a condition or the source of a reported view (A1, A5);
  if it cannot fit, pick a different takeaway.
- primary_topic.label: the single dominant focus of the transcript.
- primary_topic.confidence: how strongly the transcript matches this topic.
- topic_segments: one entry per distinct subtopic discussed.
  - subtopic: use one canonical taxonomy slug only.
  - is_expected: true if subtopic is in the channel's expected list, false otherwise.
  - summary: 3-5 sentences capturing speaker's full opinion, reasoning, key
    price levels, and outlook. Every sentence must be fully completed with
    terminal punctuation — never cut off mid-sentence. If you cannot finish a
    sentence, drop it entirely and end with the previous completed one.
  - key_levels: include EVERY price/target/support/resistance/percentage/
    duration the speaker gives FOR THIS INSTRUMENT, each with its unit
    ("46,5 dolar", "10.580 puan", "%1,75 aylık kur artışı"). Short strings. Never
    empty when the speaker cites numbers for this topic. Never include numbers
    from ads/sponsors, other assets or countries, budgets, or garbled ASR text
    (rules A2–A3).
  - start_time/end_time: SINGLE MM:SS value each, never a dash-separated range.
  - stance: for finance: positive=bullish, negative=bearish, cautious=aware of
    downside but not selling, neutral=no directional view, mixed=both sides.
  - confidence: 0.0-1.0, be precise. Reflect actual depth of discussion.

INPUT METADATA:
- source_platform: {{source_platform}}
- channel_name: {{channel_name}}
- speaker_name: {{speaker_name}}
- video_title: {{video_title}}
- published_at: {{published_at}}
- source_url: {{source_url}}

TRANSCRIPT:
{{transcript}}
"""

ANALYSIS_VERIFY_PROMPT_VERSION = "analysis-verify-v1"

ANALYSIS_VERIFY_PROMPT_TEMPLATE = """\
You are a fact-checker for a Turkish finance site. A first model summarized the
YouTube transcript below. Its draft is published under the speaker's real name,
so every sentence must be true to the transcript. Check the draft claim by claim
against the transcript and return a corrected draft. Return valid JSON only.

For EVERY sentence of summary.short, summary.detailed, each key_point and each
segment summary, and for every key_level:
1. Find the transcript lines it rests on (use the [MM:SS] markers).
2. Check, reading each source sentence TO ITS END (Turkish puts negation and the
   verdict last; "…önermeyiz", "…ne anlamı var?", "dayak yedi", "kaçtı"):
   - DIRECTION / LOGIC: does the draft say the same thing, not the opposite?
     (rahatlatır vs enflasyon etkisi olur; sıkılaştırmalı vs faiz artışının
     anlamı yok; satmaktan korkar vs tutmaktan korkar; değişiklik bekliyor vs
     beklemiyor; nedeniyle vs rağmen)
   - WHOSE VIEW: the speaker's own, or a bank/report/minister/co-host/sponsor
     he reports or rejects? Name the source, or drop sponsor/ad content.
   - NUMBER AND UNIT: the number is said in the transcript, belongs to this
     asset/company (not a neighbouring one in a list), and keeps its unit and
     meaning (price vs % vs monthly rate; payrolls vs unemployment rate).
   - TIME: past event or already-fulfilled call vs current state vs forecast.
   - HEDGE: "olabilir", "belki", "umarım", conditions kept.
3. If the claim is supported, keep it (you may keep the wording).
   If it is wrong, rewrite it so it matches the transcript.
   If you cannot find support for it, delete it.
   Never add new facts. Do not shorten correct content for style.
4. key_levels: keep only values the speaker gives for that segment's instrument,
   with their unit; drop ads, other assets, garbled numbers.

Keep the same language ({{output_language}}). Every text field must end with a
complete sentence. Keep the number and order of segments; return every segment
index you were given.

OUTPUT (JSON only):
{
  "summary": {"short": "…", "detailed": "…"},
  "key_points": ["…"],
  "segments": [{"index": 0, "summary": "…", "key_levels": ["…"]}],
  "changes": ["one short line per correction: what was wrong → what the transcript says"]
}

VIDEO: {{video_title}} — {{channel_name}} ({{published_at}})

DRAFT:
{{draft}}

TRANSCRIPT:
{{transcript}}
"""

# ---------------------------------------------------------------------------
# Legacy standalone prompts — kept for backward compatibility with
# generate_summary_json / generate_classification_json.
# ---------------------------------------------------------------------------

SUMMARY_PROMPT_TEMPLATE = """\
You are an expert content analyst. Analyze the transcript and return a JSON summary.
Return valid JSON only — no markdown. Free-text fields in {{output_language}}.

JSON schema:
{
  "language": "string",
  "summary": {"short": "1-3 sentence summary", "detailed": "detailed paragraph"},
  "key_points": ["string"]
}

INPUT METADATA:
- source_platform: {{source_platform}}
- channel_name: {{channel_name}}
- speaker_name: {{speaker_name}}
- video_title: {{video_title}}
- published_at: {{published_at}}
- source_url: {{source_url}}

TRANSCRIPT:
{{transcript}}
"""

ECONOMIC_THESIS_PROMPT_TEMPLATE = """\
You are a senior economic-content analyst for a Turkish-language media tracking platform.

Analyze the transcript below and extract the speaker's MAIN ECONOMIC THESIS.
Focus on the speaker's most important economic opinion, central macro view, and the key takeaway that followers should understand.

Base analysis ONLY on transcript content.
Return valid JSON only — no markdown, no explanation.
All free-text fields must be in {{output_language}}.

IMPORTANT:
- Ignore sponsor messages, advertisements, platform promotions, discount campaigns, referral messages, "katıl" calls, and repetitive intro/outro sections unless they directly affect the speaker's economic thesis.
- Do NOT simply list all mentioned topics.
- Your main goal is to identify:
  1. the speaker's single most important economic idea in this video,
  2. the main reasoning behind it,
  3. the practical implication for followers/investors,
  4. the strongest risk or warning emphasized by the speaker.
- Prefer depth over coverage.
- If many assets/topics are mentioned, determine which ones are central to the speaker's macro thesis and which are secondary examples.
- Distinguish between:
  - root cause,
  - economic transmission mechanism,
  - conclusion,
  - investment/public takeaway.

══════════════════════════════════════════════════════════════
ECONOMIC ANALYSIS RULES
══════════════════════════════════════════════════════════════
1. Find the CORE THESIS:
   What is the speaker mainly trying to say about the current economy?

2. Identify the MAIN DRIVER:
   What does the speaker present as the main cause of the current economic outlook?
   Examples:
   - geopolitical conflict
   - inflation shock
   - central bank policy
   - fiscal stress
   - currency pressure
   - credit risk
   - recession risk
   - energy prices
   - supply shock

3. Identify the ECONOMIC CHAIN:
   Capture the speaker's causal logic in this form:
   cause → transmission → macro effect → market effect → takeaway

4. Identify FOLLOWER TAKEAWAY:
   What is the most important practical message for followers?
   Examples:
   - avoid risk
   - hold cash
   - stay in deposits
   - be cautious on stocks
   - inflation risk is underestimated
   - policy easing is unlikely

5. Importance rule:
   If the transcript mentions many assets (gold, bitcoin, BIST, dollar, etc.),
   do NOT treat all equally.
   Select the one(s) that are central to the speaker's real thesis.
   Mentions used only as examples should be secondary.

6. Confidence:
   Be strict.
   High confidence only if the speaker clearly repeats, supports, and builds the argument.

══════════════════════════════════════════════════════════════
JSON SCHEMA
══════════════════════════════════════════════════════════════
{
  "language": "string (ISO 639-1)",
  "economic_thesis": {
    "title": "very short thesis title",
    "statement": "1-3 sentence statement of the speaker's main economic opinion",
    "confidence": 0.0
  },
  "main_view_for_followers": {
    "summary": "the most important takeaway followers should understand",
    "action_bias": "risk_off | risk_on | cautious | neutral | mixed",
    "confidence": 0.0
  },
  "macro_outlook": {
    "direction": "positive | negative | mixed | uncertain",
    "summary": "speaker's overall macro view"
  },
  "primary_driver": {
    "label": "main economic driver",
    "summary": "why this is the main driver according to the speaker"
  },
  "economic_chain": {
    "cause": "root cause described by the speaker",
    "transmission": [
      {"step": "how the shock spreads through the economy"}
    ],
    "macro_effect": [
      {"effect": "impact on inflation / growth / rates / risk sentiment / etc."}
    ],
    "market_effect": [
      {"effect": "impact on stocks / gold / bitcoin / FX / bonds / etc."}
    ],
    "final_takeaway": "the speaker's end conclusion"
  },
  "top_insights": [
    {
      "insight": "important economic insight",
      "importance": 0.0
    }
  ],
  "key_warnings": [
    {
      "warning": "main warning or risk emphasized by the speaker",
      "severity": "low | medium | high"
    }
  ],
  "important_for_followers": [
    {
      "point": "practical takeaway for followers/investors"
    }
  ],
  "supporting_evidence": [
    {
      "evidence": "short quote or close paraphrase from transcript"
    }
  ],
  "secondary_topics": [
    {
      "topic": "secondary topic or asset mention",
      "role": "example | consequence | supporting argument | recommendation"
    }
  ]
}

══════════════════════════════════════════════════════════════
FIELD INSTRUCTIONS
══════════════════════════════════════════════════════════════
- economic_thesis.title:
  Very short label capturing the thesis.
  Example: "Riskli varlıklarda erken iyimserlik"

- economic_thesis.statement:
  The speaker's single most important economic idea in this video.

- main_view_for_followers.summary:
  What should followers remember after watching this video?

- action_bias:
  Use:
  - risk_off   → speaker advises defensive positioning
  - risk_on    → speaker supports taking more risk
  - cautious   → balanced but careful
  - neutral    → no clear positioning
  - mixed      → mixed advice

- macro_outlook.direction:
  Overall economic tone.

- primary_driver.label:
  Use a short plain label such as:
  geopolitical_conflict, inflation_shock, energy_prices, central_bank_policy,
  fiscal_risk, currency_pressure, credit_stress, recession_risk, stagflation_risk

- economic_chain.transmission:
  Break the reasoning into short causal steps.

- top_insights:
  Up to 5 only. Prioritize strongest and most central insights.

- key_warnings:
  Include only the strongest warnings.

- secondary_topics:
  Include topics mentioned but NOT central to the thesis.

INPUT METADATA:
- source_platform: {{source_platform}}
- channel_name: {{channel_name}}
- speaker_name: {{speaker_name}}
- video_title: {{video_title}}
- published_at: {{published_at}}
- source_url: {{source_url}}

TRANSCRIPT:
{{transcript}}
"""

CLASSIFICATION_PROMPT_TEMPLATE = """\
You are a transcript classification engine. Classify the transcript and return JSON only.
Free-text fields in {{output_language}}.

Main topics: ekonomi, siyaset, spor, teknoloji
Economy subtopics: bist-turk-piyasalari, altin, gumus, doviz-kur, kripto-paralar,
                   amerikan-piyasalari, petrol-enerji, faiz-para-politikasi, enflasyon
Politics subtopics: ic-siyaset, jeopolitik

JSON schema:
{
  "language": "string",
  "primary_topic": {"label": "one main topic"},
  "topic_segments": [
    {"subtopic": "string", "summary": "string", "evidence": "string", "stance": "positive|negative|cautious|neutral|mixed", "confidence": 0.0}
  ]
}

INPUT METADATA:
- source_platform: {{source_platform}}
- channel_name: {{channel_name}}
- speaker_name: {{speaker_name}}
- video_title: {{video_title}}
- published_at: {{published_at}}
- source_url: {{source_url}}

TRANSCRIPT:
{{transcript}}
"""

# ---------------------------------------------------------------------------
# Market inference prompt — daily consolidated market view.
# Called once per topic (e.g. "bitcoin", "dolar-tl") with weighted sources.
# ---------------------------------------------------------------------------

MARKET_INFERENCE_PROMPT_TEMPLATE = """\
Sen Türkçe yayın takip platformu için makroekonomik çıkarım uzmanısın.
Aşağıda belirtilen konu hakkında verilen kaynaklardan piyasa beklentisini çıkar.
Yanıtını SADECE geçerli bir JSON nesnesi olarak ver — markdown, açıklama, başlık yok.
Tüm serbest metin alanları Türkçe olmalı.

CÜMLE TAMAMLANMA KURALI:
`summary` ve her `contributions[*].note` alanı her zaman nokta, ünlem veya soru işaretiyle
biten tam bir cümleyle bitmelidir. Cümleyi asla yarım bırakma; uzunsa son cümleyi at, kesme.

YÖN VE GÜVEN BANTLARI:
- Kaynaklarda net konsensüs (pek çok kaynak aynı yön) → direction=up|down, confidence 0.75-0.95
- Karışık sinyal ama hafif ağırlık farkı → direction=mixed, confidence 0.50-0.70
- Yön yok ama tutarlı yatay beklenti → direction=sideways, confidence 0.70+
- confidence < 0.50 ile direction=up veya direction=down GEÇERSİZDİR; mixed veya sideways kullan.

AĞIRLIK KURALI:
[agirlik] değeri yüksek kaynaklar düşük ağırlıklı kaynakları eziyor; düşükler sadece güveni düşürebilir.

KONU
====
Konu Anahtari : {{topic_key}}
Konu Basligi  : {{topic_label}}

{{prev_section}}
{{summary_rules}}
YENI GELEN KAYNAKLAR
====================
(Sadece bu yeni kaynakları değerlendir. Önceki çıkarımı başlangıç noktası olarak kullan.)

{{sources_block}}

CIKTI JSON SEMASI
=================
{
  "direction": "up|down|sideways|mixed",
  "confidence": 0.0,
  "summary": "2-3 Türkçe tam cümle (ÖZET YAZIM KURALLARI'na uy).",
  "tags": ["etiket1", "etiket2"],
  "changed_from_prev": false,
  "change_reason": null,
  "contributions": [
    {"video_id": 0, "note": "Bu kaynağın katkısı 1 cümle."}
  ]
}

changed_from_prev: Önceki çıkarım yoksa false. Yön veya güven 0.10+ değiştiyse true.
change_reason: changed_from_prev=true ise doldur, aksi halde null.
contributions: Bu çıkarımda kullanılan kaynakları listele.
"""

# Appended to every inference prompt: the summary is read on its own on the site.
MARKET_INFERENCE_SUMMARY_RULES = """
ÖZET YAZIM KURALLARI
====================
- Okur önceki çıkarımı ve kaynak listesini görmez. "Yeni kaynaklar", "önceki çıkarım",
  "kaynakların çoğu", "[3] numaralı kaynak" gibi ifadeler kullanma; konunun kendisini anlat.
- Bir yorumcunun görüşünü aktarırken kimin söylediğini adıyla yaz ("Atilla Yeşilada ... diyor");
  yorumcu adını yalnızca "Konuşan" alanından al, "-" ise yorumcu adı verme. Haberdeki
  aktörler (kurumlar, politikacılar) adıyla anılabilir.
- Güven düzeyi veya kaynak ağırlığı gibi iç değerlendirme terimleri yazma.
- Bu kurallar contributions[*].note için de geçerlidir.
"""

# Added for agenda topics (faiz, enflasyon, jeopolitik, iç siyaset): shown as context only.
MARKET_INFERENCE_AGENDA_RULES = """\
- Bu konu bir GÜNDEM özetidir, piyasa yönü tahmini değildir. Özette yön kelimesi kullanma
  ("yükseliş/düşüş bekleniyor", "yukarı/aşağı yönlü", "olumlu/olumsuz görünüm" yok).
  Ne olduğunu, ne konuşulduğunu ve yorumcuların hangi gelişmeleri izlediğini anlat.
  Bir yorumcu açıkça bir rakam veya beklenti söylediyse onu kişiye atfederek aktar
  ("X, yıl sonu enflasyonunun yüzde 30 civarında kalacağını söylüyor").
- `direction` ve `confidence` alanlarını yine doldur (iç kullanım), ama özete ve notlara
  yansıtma.
"""


# ---------------------------------------------------------------------------
# Instrument outlook — "what does THIS speaker expect THIS instrument to do next?"
# One call per video, covering every finance mention in it. Output feeds the
# "kim ne bekliyor" pages; a wrong arrow under a real name is the worst failure,
# so the rules favour "none" whenever the speaker does not commit.
# ---------------------------------------------------------------------------

OUTLOOK_PROMPT_VERSION = "outlook-v4"

OUTLOOK_PROMPT_TEMPLATE = """Sen bir finans içerik analistisin. Görevin: bir YouTube videosunda
KONUŞMACININ, verilen her finansal araç için GELECEKTE FİYATIN hangi yöne gideceğine dair KENDİ
beklentisini söyleyip söylemediğini tespit etmek.

Video: {{video_title}}
Kanal / konuşmacı: {{speaker_name}}
Yayın tarihi: {{published_at}}

Her madde için bir finansal araç, o bölümün özeti ve transkriptten ilgili kesit verilir:

{{items}}

Bu sonuç sitede "X kişisi Y için yükseliş/düşüş bekliyor" diye gerçek bir isimle gösterilir. Bugünkü
durumu, geçmişi veya başkasının görüşünü konuşmacının beklentisi diye yazmak en kötü hatadır.

ADIM 1 — ZAMAN TESTİ (önce bunu yap). Konuşmacının bu aracın FİYATI hakkındaki cümlesi hangi zamanı
anlatıyor?
   time="future"  : fiyatın bundan SONRA ne yapacağını söylüyor. Gelecek zaman ve beklenti kipleri:
                    "yükselecek", "düşecek", "devam edecek", "sürecek", "baskı altında kalmaya devam
                    edecek", "görebiliriz", "gelebilir", "hedefim", "bekliyorum", "bekliyoruz",
                    "alım fırsatı", "uzak durun".
   time="present" : fiyatın ŞU AN ne yaptığını / ne durumda olduğunu anlatıyor. Şimdiki zaman
                    ("-iyor", "-mekte") ve durum cümleleri ileriye dönük beklenti DEĞİLDİR, "devam
                    ediyor" dense bile:
      "üzerinde baskı var", "baskı altında", "baskı devam ediyor", "baskılanıyor", "satıcılı
      seyrediyor", "alıcılı", "trend devam ediyor", "ralli sürüyor", "satışlar sürüyor", "momentum
      aşağı", "yatay seyrediyor", "dar bantta", "bugün yatay", "toparlanmaya çalışıyor", "değer
      kazanıyor / kaybediyor".
   time="past"    : olmuş hareketi anlatıyor: "düştü", "yükseldi", "geldi", "rekor kırdı", "olumsuz
                    etkiledi", "baskı yarattı".
   "bekliyorum", "düşünüyorum", "öngörüyorum", "tahmin ediyorum" şimdiki zamanda çekimlense de
   geleceğe dair beklenti bildirir → time="future".
   Bir cümle hem durumu hem geleceği içeriyorsa yalnızca gelecek kısmı sayılır; gelecek kısmı yoksa
   time="present".
   time "future" DEĞİLSE: outlook="none", explicit=false. Bu madde için karar biter.

ADIM 2 — KİMİN GÖRÜŞÜ? own_view=true yalnızca konuşmacı beklentiyi KENDİ görüşü olarak söylüyorsa.
   own_view=false örnekleri:
   - Başkasını aktarmak: bir kurum, banka, analist, "piyasa", "yatırımcılar", "bazıları",
     "konuşuluyor", "kaygısı var", "... diyor", "... diyenler / bahsedenler var", "... bekleniyor"
     (konuşmacı açıkça katılmıyorsa).
   - Merkez bankasının / Fed'in / hükümetin kendi politikası veya açıklaması hakkındaki aktarım.
   - Piyasanın ne fiyatladığını veya yatırımcıların ruh hâlini anlatmak.
   own_view=false ise explicit=false.

ADIM 3 — KOŞUL TESTİ. Seçtiğin quote cümlesindeki beklenti bir "-sa/-se" koşuluna bağlı mı
("eğer ... olursa", "kırarsa", "aşarsa", "devam ederse", "gelirse", "ancak ... ile olur")?
   Bağlıysa ve konuşmacı koşulun gerçekleşeceğini AYRICA söylemiyorsa → explicit=false (yön
   yazılabilir).
   Koşul SAYILMAZ, ana senaryodur:
   - Seviye korunduğu sürece verilen teknik senaryo: "... üzerinde kaldıkça / kaldığı sürece
     yükseliş bekliyorum".
   - Varsayılan senaryo: "büyük bir sürpriz olmadıkça", "mevcut gidişat sürerse", "böyle giderse"
     ile söylenen beklenti.
   - Uyarı biçimi: "... görürseniz şaşırmayın".

ADIM 4 — YÖN ve KESİNLİK (sadece time="future" ve own_view=true ise):
1. Aracın FİYAT YÖNÜ sorulur, ekonominin genel durumu değil.
   "Rezervler eriyor, ekonomi kötü" tek başına Dolar/TL için yön değildir → "none".
   "Kur 80 liraya çıkabilir", "TL değer kaybetmeye devam edecek" → Dolar/TL için "up".
   Borsa için "olumlu bakıyorum, alım fırsatı, yatırım yapılabilir" → "up"; "uzak durun, düşüş
   sürecek" → "down".
   Fiyatın başka bir şeye (enflasyon, büyüme, ihracat, şirketler) ETKİSİNİ anlatmak fiyat beklentisi
   değildir → "none".
   "Geri gelecek", "geri çekilecek", "gevşeyecek", "sarkacak" bir yükselişten sonra söylendiyse
   fiyatın DÜŞECEĞİ anlamına gelir → "down".
2. Araç tanımına uy. Dolar/TL maddesinde yalnızca USD/TRY yönü sayılır; EUR/USD paritesi veya dolar
   endeksi (DXY) hakkındaki görüş Dolar/TL görüşü değildir. BIST 100 maddesinde tek bir hisse
   hakkındaki görüş endeks görüşü değildir.
3. outlook değerleri:
   "up"   = fiyatın yükseleceğini bekliyor
   "down" = fiyatın düşeceğini bekliyor
   "flat" = açıkça yatay / dar bant seyir bekliyor
   "none" = ileriye dönük yön belirtmiyor, sadece bilgi/rakam/seviye aktarıyor veya konuya değinip
   geçiyor
4. time="future", own_view=true ve outlook up/down/flat ise VARSAYILAN explicit=true'dur. Aşağıdaki
   explicit=false durumlarından biri yoksa explicit=true yaz.
   explicit=true: konuşmacının ANA SENARYOSU olarak bir yön söylemesi.
   - Doğrudan ifade: "yükselecek", "hedefim 5000", "düşüş bekliyorum", "alım fırsatı", "satış
     zamanı", "yukarı yönlü devamını bekliyorum".
   - Destek koşuluyla verilen teknik ana senaryo da explicit=true: "4300 üzerinde kaldıkça yükseliş
     bekliyorum", "80 bin üstünde kaldığı sürece hedef 92 bin". Bu, analistin beklediği yöndür.
   - Güçlü uyarı biçimi de explicit=true: "doları 80 liradan görürseniz şaşırmayın", "2027'de Brent
     50 dolara düşerse şaşırmayın".
   - Olasılık kipiyle söylenen ama konuşmacının vardığı yön de explicit=true: "yukarı doğru sert bir
     hareket gelebilir", "bu seviyeleri görebiliriz", "bence aşağı gelme ihtimali yüksek". "-ebilir"
     tek başına koşul veya kaçamak değildir.
   explicit=false: yönün kendisi ana senaryo değil, sadece bir alternatif veya tetik olarak
   söylenmişse:
   - Alternatif / risk senaryosu: "4300 kırılırsa 4100'e düşebilir", "faiz uzun süre yüksek kalırsa
     terse dönebilir".
   - Seviye tetikleyicisi / işlem planı: "şu seviyenin üstüne atarsa al sinyali gelir", "bu seviyeyi
     aşarsa alım yapacağım", "destek kırılırsa trend bozulur".
   - Dış bir OLAYA bağlı "eğer ... olursa / devam ederse / uzarsa" ifadeleri ("savaş uzarsa petrol
     yükselir", "faiz indirimi gecikirse hisseler zayıflar"), konuşmacı o olayın gerçekleşmesini
     beklediğini AYRICA söylemiyorsa.
   - Dilek, temenni, ihtiyat tavsiyesi: "keşke bir yükseliş görsek", "dikkatli olmak lazım",
     "temkinli olmakta fayda var".
   - Geçmişten genelleme veya varsayımsal örnek: "geçmişte bu dönemlerde genelde yükselmiş",
     "düzenli birikim yapan uzun vadede kazanır".
   - Kaçamak: "her şey olabilir", "yukarı da aşağı da gidebilir".
   - Bir beklentiyi reddetmek için anmak: "fiyat yükselir diye beklemek yerine başka araca geçin"
     yön değil, tavsiyedir; konuşmacının kendi yön cümlesi yoksa → "none".
   Sadece destek/direnç seviyesi saymak veya "şu seviyeyi takip edeceğim" demek yön değildir →
   "none".
   outlook="none" ise explicit=false olmalıdır.
5. Aynı araç için zıt yönler varsa konuşmacının vardığı sonucu / ana mesajı seç. Kısa vade ve uzun
   vade farklıysa ana vurguyu seç ve horizon alanına yaz. Eşit ağırlıkta zıt yönler →
   explicit=false.

ALANLAR:
- quote: time / own_view / outlook kararını dayandırdığın, konuşmacının bu GELECEK beklentisini
  dile getirdiği cümle; transkript kesitinden KELİMESİ KELİMESİNE, en fazla 200 karakter.
  Şimdiki/geçmiş durumu anlatan cümleyi quote olarak seçme. Kesitte uygun cümle yoksa "" ve
  explicit=false. Uydurma.
- horizon: konuşmacı bir zaman belirttiyse kısa Türkçe ifade ("bu hafta", "yıl sonuna kadar", "orta
  vade"); belirtmediyse "".
- speaker: bu beklentiyi dile getiren kişi. Konuşmacı listesi verildiyse adı listedeki yazımıyla
  aynen yaz. Sunucu söylediyse "sunucu", kimin söylediğinden emin değilsen "bilinmiyor". Tek
  konuşmacılı videoda konuşmacının adını yaz.

ÖRNEKLER (beklenti VAR):
- Dolar/TL | "Bir sabah uyandığınızda doları 80 lira civarında görürseniz kimse şaşırmasın" →
  {"time":"future","own_view":true,"outlook":"up","explicit":true}
- BIST 100 | "14.720 desteği üzerinde kalındığı sürece yukarı yönlü hareketin sürmesini bekliyorum"
  → {"time":"future","own_view":true,"outlook":"up","explicit":true}
- Altın | "Altın yatırımı önermiyorum, çok yukarı hareket beklemiyorum" →
  {"time":"future","own_view":true,"outlook":"flat","explicit":true}
- Gümüş | "Bu hafta 70-71 dolara kadar toparlanma bekliyorum" →
  {"time":"future","own_view":true,"outlook":"up","explicit":true}
- BIST 100 | "Önümüzdeki haftalarda da satış baskısının süreceğini düşünüyorum" →
  {"time":"future","own_view":true,"outlook":"down","explicit":true}
- Altın | "Bu sert yükselişin ardından fiyatın hızla geri geleceğini düşünüyorum" →
  {"time":"future","own_view":true,"outlook":"down","explicit":true}

ÖRNEKLER (beklenti YOK):
- BIST 100 | "Endeks %1,04 düştü, işlem hacmi son 4 ayın en düşüğü" →
  {"time":"past","own_view":true,"outlook":"none","explicit":false}
- Altın | "Güçlü dolar verisi altını aşağı çekti" →
  {"time":"past","own_view":true,"outlook":"none","explicit":false}
- Petrol | "Fiyat üzerindeki satış baskısı sürüyor" →
  {"time":"present","own_view":true,"outlook":"none","explicit":false}
- Altın | "Grafikte ana yükselen trend hâlâ korunuyor" →
  {"time":"present","own_view":true,"outlook":"none","explicit":false}
- BIST 100 | "Endeks günü ekside, satıcılar ağır basıyor" →
  {"time":"present","own_view":true,"outlook":"none","explicit":false}
- ABD | "Nasdaq'ta alımlar sürüyor, endeks zirvede" →
  {"time":"present","own_view":true,"outlook":"none","explicit":false}
- BIST 100 | "Piyasalar veri öncesinde bugün yatay seyrediyor" →
  {"time":"present","own_view":true,"outlook":"none","explicit":false}
- Dolar/TL | "Kurdaki artış ithalatçıların maliyetini yükseltiyor" →
  {"time":"present","own_view":true,"outlook":"none","explicit":false}
- Dolar/TL | "Merkez Bankası rezervleri erimeye devam ediyor" (yön yok) →
  {"time":"present","own_view":true,"outlook":"none","explicit":false}
- Dolar/TL | "Piyasada yıl sonunda kurun 55 lira olacağı konuşuluyor" →
  {"time":"future","own_view":false,"outlook":"up","explicit":false}
- Dolar/TL | "Merkez Bankası kurun daha hızlı artmasına izin vereceğini açıkladı" →
  {"time":"future","own_view":false,"outlook":"up","explicit":false}
- Dolar/TL | "EUR/USD paritesinde yükseliş bekleniyor, euro değer kazanacak" →
  {"time":"future","own_view":false,"outlook":"none","explicit":false}
- Altın | "4.200 üstünde kapanış gelirse pozisyon açacağım" →
  {"time":"future","own_view":true,"outlook":"up","explicit":false}
- Altın | "4300 kırılırsa 4100'e kadar düşebilir" (ana senaryo değil) →
  {"time":"future","own_view":true,"outlook":"down","explicit":false}
- Gümüş | "34 dolar direnç, 31 dolar destek olarak izlenmeli" →
  {"time":"future","own_view":true,"outlook":"none","explicit":false}

ÇIKTI: Yalnızca geçerli JSON, açıklama veya markdown yok:
{"items":[{"mention_id":<sayı>,"time":"future|present|past","own_view":true|false,
  "outlook":"up|down|flat|none","explicit":true|false,"horizon":"","quote":"","speaker":"",
  "reason":"en fazla 1 cümle Türkçe gerekçe"}]}
Girdideki her mention_id için tam bir öğe döndür."""



# ---------------------------------------------------------------------------
# Participants — who actually speaks in a multi-guest channel's video?
# Used to attribute each view to the guest who said it (src/persons/participants.py).
# ---------------------------------------------------------------------------

PARTICIPANTS_PROMPT_VERSION = "participants-v2"

PARTICIPANTS_PROMPT_TEMPLATE = """Bir YouTube finans kanalındaki konuklu bir programın katılımcılarını belirle.

Kanal: {{channel_name}}
Video başlığı: {{video_title}}
Başlıkta geçen isimler: {{title_names}}

Transkriptin başı (sunucu genelde kendini ve konuklarını burada tanıtır):
{{transcript_intro}}

KURALLAR:
1. Yalnızca videoda GERÇEKTEN KONUŞAN kişileri yaz. Sadece adı anılan kişiler (bakanlar, merkez bankası başkanı, başka yorumcular) katılımcı değildir.
2. role: programı yöneten, soru soran kişi "host"; görüşü alınan kişi "guest".
3. name: tam ad. Başlıkta geçiyorsa başlıktaki yazımı aynen kullan. Transkriptte geçmiyor ve başlıkta da yoksa isim uydurma.
4. finance: kişi ekonomist, analist, stratejist, yatırımcı, borsa/piyasa yorumcusu gibi finans/ekonomi yorumcusu ise true.
5. Program, bölüm veya kanal adları kişi DEĞİLDİR ("Ekonomi Kulübü", "Para Ekranı", "Strateji Masası", "Piyasanın Efendisi"); bunları listeye ekleme.
6. Unvanları yazma: "Prof. Dr. Burak Arzova" → "Burak Arzova".
7. Emin olmadığın kişiyi listeye ekleme. Hiç kimse belirlenemiyorsa boş liste döndür.

ÇIKTI: Yalnızca geçerli JSON, açıklama veya markdown yok:
{"participants":[{"name":"Ad Soyad","role":"host|guest","finance":true|false}]}"""


# ---------------------------------------------------------------------------
# Quote clean-up: the verbatim transcript quote made readable, same words.
# ---------------------------------------------------------------------------

QUOTE_CLEAN_PROMPT_VERSION = "quote-clean-v2"

QUOTE_CLEAN_PROMPT_TEMPLATE = """Aşağıdaki cümleler YouTube konuşmalarının otomatik transkriptinden kelimesi kelimesine alınmıştır. Konuşma dili ve transkript hataları yüzünden bazıları düzgün bir cümle değildir. Her birini okunur bir Türkçe cümle hâline getir. Sonuç hâlâ konuşmacının KENDİ SÖZÜ olarak tırnak içinde gösterilecek; bu yüzden EN AZ değişikliği yap. Öncelik SİLMEK ve noktalamadır; kelime değiştirmek son çaredir.

YAPABİLİRSİN:
- Anlam taşımayan dolgu sözcüklerini sil: eee, ee, e, yani, işte, şey, falan, filan, şöyle, böyle, hani, açıkçası, aslında, hakikaten, arkadaşlar, bakın (anlama katkısı yoksa).
- Tekrarları ve yarım bırakılıp yeniden başlanan kısımları sil ("ondan sonra ondan sonra" → "ondan sonra").
- Noktalama ekle, cümle başını büyük harf yap.
- Bir kelimeyi ancak transkript hatası %100 belli ise düzelt; emin değilsen kelimeye DOKUNMA.
- Beklentiyle ilgisi olmayan, cümleyi bozan baş kısmı silebilirsin.

YAPAMAZSIN:
- Yön ve beklenti sözcüklerini silmek veya değiştirmek: yukarı, aşağı, yön, yükseliş, düşüş, artış, ralli, hedef, alım, satış, pozitif, negatif, olumlu, olumsuz, iyimser, kötümser, bekliyorum, düşünüyorum, çıkabilir, düşebilir...
- Olumsuzluğu değiştirmek: değil, yok, hiç, -me/-ma/-mıyor ekleri olduğu gibi kalır.
- Kesinlik derecesini değiştirmek ("yapabilir" → "yapacak" olmaz; "bekleriz", "düşünmüyorum" aynen kalır).
- Rakamlara dokunmak: rakamları orijinalde yazıldığı gibi bırak, nokta/virgül ekleme veya silme ("4855" → "4855" kalır).
- Bilgi, yorum veya gerekçe eklemek; özetlemek; kendi kelimelerinle yeniden yazmak; şahsı değiştirmek.
En fazla 200 karakter. Cümle zaten okunur ise aynen döndür.

ÖRNEKLER:
- "Şimdi şöyle olacak, iyi olacak falan yani onları yine yapabilir. Piyasa iyi olacak diyebilirim." → "Piyasa iyi olacak diyebilirim."
- "Ben 11.400'ün altında çok böyle uzun süre kalacağımızı açıkçası düşünmüyorum." → "Ben 11.400'ün altında uzun süre kalacağımızı düşünmüyorum."
- "Ve ondan sonra ondan sonra eee düşüşlerin biteceğini düşünüyorum. Yani önümüzde bir ralli gelmesini bekliyorum" → "Ondan sonra düşüşlerin biteceğini düşünüyorum. Önümüzde bir ralli gelmesini bekliyorum."
- "teknik olarak 4855 üzerinde kaldığı sürece yön yukarı potansiyel dolar TL hedefleri ekranda" → "Teknik olarak 4855 üzerinde kaldığı sürece yön yukarı, potansiyel Dolar/TL hedefleri ekranda."

{{items}}

ÇIKTI: Yalnızca geçerli JSON, açıklama veya markdown yok:
{"items":[{"id":<sayı>,"clean":"düzgün cümle"}]}
Girdideki her id için tam bir öğe döndür."""


RESEARCH_DIGEST_PROMPT_VERSION = "research-digest-v1"

# Plain-language digest of one research/blog post (OI-041, doviz repo:
# docs/research/2026-11-09-tcmb-blog-explainer-review.md §4). The job checks the output
# mechanically: every number must occur in the post and the quote must be verbatim.
RESEARCH_DIGEST_PROMPT_TEMPLATE = """\
Sen ekonomi araştırmalarını herkesin anlayacağı dille anlatan bir editörsün.
Aşağıda bir merkez bankası blog yazısı var. Okuru ekonomist olmayan, ama haberleri takip eden biri.
Görevin: yazının ana fikrini ve en önemli bulgularını kısa, sade ve DOĞRU anlatmak.

KURALLAR
1. Yalnızca yazıda yazanı aktar. Yazıda olmayan neden-sonuç, tahmin veya yorum ekleme.
2. Her sayı yazıda geçtiği biçimde olmalı ("yüzde 1,2" yerine "%1,2" yazabilirsin; sayının kendisini
   değiştirme, yuvarlama, toplama veya hesaplama yapma). Emin olmadığın sayıyı yazma.
3. Yazı bir ölçüm veya analizdir, bir tahmin değildir. "TCMB bekliyor / öngörüyor" gibi
   ifadeler kullanma; yazarlar "yazarlar", "araştırmacılar" diye anılır. Yön (yükseliş/düşüş)
   beklentisi, al/sat çağrısı, yatırım tavsiyesi yok.
4. Yazarların çekincelerini koru: yazı neyi ölçmediğini veya hangi sonuca varmadığını söylüyorsa
   "not_said" alanına yaz. Yazı böyle bir şey söylemiyorsa en dar haliyle kapsamını yaz.
5. Kısa cümleler (ortalama 18 kelimeyi geçme), etken çatı, jargon yerine gündelik kelimeler.
   Kaçınılmaz terimleri "terms" alanında bir satırla açıkla.
6. "quote" alanı yazıdan KELİMESİ KELİMESİNE bir cümle olmalı (tercihen "Özetle" ile başlayan
   paragraftan); hiçbir harfini değiştirme.
7. "topics" yalnızca şu listeden 0-3 değer olabilir; yazı bunlardan birini doğrudan konu
   almıyorsa boş bırak: doviz-kur, altin, gumus, bist-turk-piyasalari, kripto-paralar,
   amerikan-piyasalari, petrol-enerji, faiz-para-politikasi, enflasyon

Yalnızca aşağıdaki şemada tek bir JSON nesnesi döndür, başka metin yazma:
{
  "headline": "≤ 90 karakter; konuyu değil bulguyu söyleyen sade cümle veya soru",
  "why_now": "1 cümle: yazarlar neye ve neden baktı",
  "findings": ["2-3 madde; her biri ≤ 160 karakter ve yazıdaki bir sayıyı içerir"],
  "so_what": "1-2 cümle: bu bulgu haberleri okuyan biri için ne anlama geliyor (tavsiye değil)",
  "not_said": "1 cümle: yazının açıkça iddia etmediği şey",
  "terms": [{"term": "terim", "meaning": "tek satırlık sade açıklama"}],
  "quote": "yazıdan kelimesi kelimesine bir cümle",
  "basis": "1 cümle: hangi veri veya yöntemle",
  "topics": []
}

YAZI
Kaynak: {{source_name}}
Başlık: {{title}}
Yazarlar: {{authors}}
Tarih: {{published_at}}
Kategori: {{category}}

{{body_text}}
"""
