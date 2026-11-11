"""Default AI-writing-tell ruleset.

Every entry is a regex (case-insensitive) plus a short label. Organised into
the same shape a Profile can override:

- MECHANICAL: direct production artifacts (chat-tool leakage, cutoff
  disclaimers, unfilled placeholders). Flagged regardless of author, always
  P0. These indicate residue or an unfinished draft; they do not prove who
  wrote the surrounding prose.
- CREDIBILITY: unsupported attribution and speculative gap-filling. These are
  substantive writing problems rather than machine fingerprints, so they are
  reported separately at P1.
- TIER1: words that are fine in isolation but disproportionately common in
  LLM output. Each occurrence is reported at P2; three or more distinct ones
  in one sentence (excluding TIER1_ADVISORY) fail the gate at P1 as
  `lexical.tier1.stack` (since 2026-11-04, MAINTENANCE.md section 13). A
  Profile may move any of these to `soft` (rate-gated) or `allow` (never
  flagged) if the author is verified to use them.
- TIER2: legitimate words individually; flagged only when 2+ distinct TIER2
  words land in the same paragraph (P1).
- TIER3_WORDS / TIER3_PHRASES: normal vocabulary, flagged only by density —
  TIER3_WORDS at >=3% of total words, TIER3_PHRASES when the same phrase
  recurs 2+ times or 3+ distinct phrases appear across the piece (P2).
- STRUCTURAL: regex patterns for sentence/paragraph-level AI shapes (P1
  unless noted).
- LATINATE_SUFFIX: a register measure rather than a word list — see below.

The tiered lexicons decay as models change: The Economist's July 2026 study
found LLMs have largely dropped "delve" and "tapestry". Trim on false-positive
evidence (a word that has become common in HUMAN writing), never on fashion (a
word models stopped using still costs nothing to keep and stays a tell when it
appears). See MAINTENANCE.md §2 for the review procedure when a new model ships.
"""
import re

MECHANICAL = [
    # Each arm carries its own boundary. A trailing "\b" after "!" cannot match
    # before a space, so until 2026-11-11 "Great question! The answer…" and
    # "Certainly! Here…" passed (MAINTENANCE.md section 14).
    (r"\b(?:i hope this helps\b|great question!|certainly!|feel free to reach out\b|"
     r"let me know if you need anything else\b|as an ai(?: language model)?\b)",
     "chatbot artifact"),
    (r"\bas of my last (update|training)\b|\bi don'?t have access to real-time\b|"
     r"\bwhile specific details are limited\b",
     "cutoff disclaimer"),
    # The prefixed forms ("citeturn0search1") arrive from one export path;
    # the bare tokens ("turn0search1", "contentReference", "attributableIndex")
    # from another. Both are markup the reader was never meant to see.
    # Bare-token arm added 2026-08-28 from tools.simonwillison.net/llm-cliche-highlighter.
    # Every arm carries its markup punctuation. The bare words are ordinary
    # identifiers — "The contentReference field stores the parent object id"
    # is a sentence about a database column, and a P0 finding fails a draft.
    # (Bare-token arm corrected 2026-08-28 after review found the P0 FP.)
    (r"citeturn\d+search\d+|"
     r"contentReference\[oaicite:\d+\]|\boai_citation[:\-]|\boaicite:\d|"
     r"\bturn\d+(?:search|news|image)\d*\b|\battributableIndex[\"=:]|"
     r"\[attached_file:\d+\]|ppl-ai-file-upload|grok_card|"
     # Gemini export markup, and the DeepSeek source-span citation. The first
     # attempt at the DeepSeek arm matched \u3010digits\u3011, which is ordinary
     # Japanese lenticular punctuation ("\u8a2d\u5b9a\u753b\u9762\u3067\u30101\u3011\u3092\u9078\u3076\u3068") and is not
     # residue at all; the real export form is tortoise-shell brackets with a
     # dagger and a line range. Added 2026-08-28 from Wikipedia's "Signs of AI
     # writing", markup section; corrected the same day after review.
     r"\[cite:\s*\d+\]|\[cite_start\]|\[span_\d+\]\((?:start|end)_span\)|"
     r"\u3016\d+\u2020L\d+(?:-\d+)?\u3017|"
     r"^:::writing\b",
     "chatbot citation-markup leak"),
    (r"utm_source=(chatgpt|copilot|openai|claude)\S*|referrer=grok\.com",
     "AI-tool URL tracking parameter"),
    (r"\[(?:Your|Insert|Add|Enter|Describe|Specify|Choose)[^\]]{0,60}\]|"
     r"\b\d{4}-XX-XX\b",
     "unfilled placeholder"),
    (r"\b(let'?s think step by step|breaking this down|to approach this systematically|"
     r"here'?s my thought process|working through this logically)\b",
     "reasoning-chain artifact"),
    (r"\byou'?re absolutely right\b|\bthat'?s an excellent (point|question)\b|"
     r"\bwhat a great question\b",
     "sycophantic chatbot artifact"),
    (r"Co-Authored-By:\s*(Claude|ChatGPT|GPT|Copilot|Cursor|Gemini)|"
     r"Generated with \[?(Claude Code|ChatGPT|Copilot)|🤖 Generated with",
     "AI-tool attribution leak"),
]

# Evidence-sensitive warnings are deliberately separate from MECHANICAL. A
# human can write either shape, and neither establishes machine authorship.
# Suppression (a digit, URL, "et al", parenthetical cite, or backtick in the
# same sentence) lives in checker.has_concrete_evidence.
CREDIBILITY = [
    # Subject and verb are both widened lists rather than fixed pairs: the
    # shape is an unnamed authority plus a reporting verb, and "experts argue"
    # is no better sourced than "experts believe". Widened 2026-08-28 from
    # tools.simonwillison.net/llm-cliche-highlighter, which flags the same
    # family via Wikipedia's "Signs of AI writing". Concrete-evidence
    # suppression (checker.has_concrete_evidence) still cancels every arm, so
    # "Analysts at the IFS argue (Johnson 2025) …" does not fire.
    (r"\b(?:many|some|several|most|numerous|a\s+few)?\s*"
     r"(?:experts|critics|observers|scholars|analysts|commentators|"
     r"researchers|academics|industry\s+leaders)\s+"
     r"(?:have\s+|had\s+|often\s+|widely\s+|generally\s+|long\s+)*"
     r"(?:believe|agree|argue|argues|argued|note|notes|noted|suggest|suggests|"
     r"suggested|contend|contends|contended|observe|observes|observed|"
     r"caution|cautions|cautioned|claim|claims|claimed|point\s+out|"
     r"points\s+out|pointed\s+out)\b|"
     r"\bstudies show\b|\bresearch suggests\b|\bresearch indicates\b|"
     r"\bindustry reports?\s+(?:suggest|indicate|show)\w*\b|"
     # "Several sources confirm the figure" names nobody. A reporting verb is
     # required, so "the report draws on several sources of administrative
     # data" — which describes the sources rather than hiding behind them —
     # does not fire, and a citation in the sentence suppresses it anyway.
     r"\b(?:several|multiple|various|numerous)\s+"
     r"(?:sources|publications|outlets|studies|reports)\s+"
     r"(?:have\s+|had\s+)?"
     r"(?:confirm|confirms|confirmed|report|reports|reported|say|says|said|suggest|suggests|suggested|show|shows|showed|note|notes|noted|indicate|indicates|indicated)\b",
     "vague attribution (no source in-sentence)"),
    (r"\bit is believed that\b|\bwidely (regarded|considered|believed)\b|"
     r"\bmaintains a low profile\b|\bprefers to stay out of the spotlight\b",
     "speculative gap-filler"),
]

TIER1 = [
    (r"\bdelv(e|es|ed|ing)\b", "delve"),
    (r"\btapestr(y|ies)\b", "tapestry"),
    (r"\brealm\b", "realm"),
    (r"\bparadigm\b", "paradigm"),
    (r"\bembark(s|ed|ing)?\b", "embark"),
    (r"\btestament to\b", "testament to"),
    (r"\brobust\w*\b", "robust"),
    (r"\bcomprehensive\w*\b", "comprehensive"),
    (r"\bcutting[- ]edge\b", "cutting-edge"),
    # "high-leverage opportunity" is an established adjective, supported by a
    # confirmed human edit in a private audit. Keep flagging the managerial verb
    # ("leverage the platform") while exempting that narrow construction.
    (r"(?<!high-)(?<!high )\bleverag(e|es|ed|ing)\b", "leverage"),
    (r"\bpivotal\b", "pivotal"),
    (r"\bunderscor(e|es|ed|ing)\b", "underscore"),
    (r"\bmeticulous(ly)?\b", "meticulous"),
    (r"\bseamless\w*\b", "seamless"),
    (r"\bgame[- ]?chang\w+\b", "game-changer"),
    (r"\butiliz(e|es|ed|ing|ation)\b", "utilize"),
    (r"\bnestled\b", "nestled"),
    (r"\bvibrant\b", "vibrant"),
    (r"\bthriving\b", "thriving"),
    (r"\bshowcas\w+\b", "showcasing"),
    (r"\b(deep dive|dive into)\b", "deep dive"),
    (r"\bunpack(ing)?\b", "unpack"),
    (r"\bintricac(y|ies)\b|\bintricate\b", "intricate/intricacies"),
    (r"\bholistic(ally)?\b", "holistic"),
    (r"\bactionable\b", "actionable"),
    (r"\bimpactful\b", "impactful"),
    (r"\blearnings\b", "learnings"),
    (r"\bbest practices\b", "best practices"),
    (r"\bat its core\b", "at its core"),
    (r"\bsynerg(y|ies)\b", "synergy"),
    (r"\binterplay\b", "interplay"),
    (r"\bin order to\b", "in order to"),
    (r"\bdue to the fact that\b", "due to the fact that"),
    (r"\b(?:serves?|stands?) as\b", "serves as / stands as"),
    (r"\bboasts?\b", "boasts"),
    # Historically Claude-associated metaphor ("load-bearing assumption/claim/test/invariant").
    # Hyphen required; literal construction nouns are carved out.
    (r"\bload-bearing\b(?!\s+(?:walls?|beams?|columns?|structures?|members?|"
     r"capacity|elements?|joists?))",
     "load-bearing (Claude metaphor)"),
    (r"\bbeacon\b", "beacon"),
    (r"\bwatershed moment\b", "watershed moment"),
    (r"\bever[- ]evolving\b", "ever-evolving"),
    (r"\bthought leader(s|ship)?\b", "thought leader"),
    (r"\bgenuinely\b|\bgenuine\b", "genuinely/genuine (intensifier)"),
    (r"\bmoreover\b", "moreover"),
    (r"\bfurthermore\b", "furthermore"),
    (r"\bnot only\b[^.?!]{0,70}\bbut also\b", "not only… but also"),
]

# Tier-1 entries reported at P2 rather than P1. The label, category and
# rule_id are unchanged, so integrations keyed on lexical.tier1.<slug> keep
# working; only the severity moves.
#
# "moreover" (demoted 2026-10-23). Thelwall & Kousha, arXiv:2604.07565 (1.25m
# MDPI full texts, 2021-2025), find LLMs *avoid* "moreover" and "thus", and in
# the Graphite parallel corpus (9,974 pre-2022 human web articles against
# Opus 5.5 and GPT-6 Astra on the same topics) human articles use it more
# often than either current model. A P1 on a word models avoid and academic
# writers use is a false positive, which is the reason MAINTENANCE.md section 2
# accepts for demotion. "furthermore" stays at P1: it is now a Gemini habit
# (Gemini 3.1 Pro 0.55 per 1,000 words against 0.02 human, 27x) even though
# current GPT and Claude models have dropped it.
#
# "in order to" (demoted 2026-10-23). It fired on 8.4% of clean human articles
# in the same corpus and on at most 0.3% of any current model's, the plainest
# P1 false positive MAINTENANCE.md section 10 recorded ("The council cut fees
# in order to attract shoppers"). It remains a concision prompt.
# See MAINTENANCE.md sections 8, 10 and 12.
TIER1_ADVISORY = {"moreover", "in order to"}

TIER2 = [
    (r"\bharness(es|ed|ing)?\b", "harness"),
    (r"\bnavigat\w*\b", "navigate"),
    (r"\bfoster(s|ed|ing)?\b", "foster"),
    (r"\belevat(e|es|ed|ing)\b", "elevate"),
    (r"\bunleash\w*\b", "unleash"),
    (r"\bstreamlin\w*\b", "streamline"),
    (r"\bempower\w*\b", "empower"),
    (r"\bbolster(s|ed|ing)?\b", "bolster"),
    (r"\bspearhead\w*\b", "spearhead"),
    (r"\bresonat\w*\b", "resonate"),
    (r"\brevolutioniz\w*\b", "revolutionize"),
    (r"\bfacilitat\w*\b", "facilitate"),
    (r"\bunderpin\w*\b", "underpin"),
    (r"\bnuanced?\b", "nuanced"),
    (r"\bcrucial(ly)?\b", "crucial"),
    (r"\bmultifaceted\b", "multifaceted"),
    (r"\becosystem\b", "ecosystem"),
    (r"\bmyriad\b", "myriad"),
    (r"\bplethora\b", "plethora"),
    (r"\bencompass\w*\b", "encompass"),
    (r"\bcatalyz\w*\b", "catalyze"),
    (r"\breimagin\w*\b", "reimagine"),
    (r"\bcultivat\w*\b", "cultivate"),
    (r"\btransformative\b|\btransformation\b", "transformative"),
    (r"\bcornerstone\b", "cornerstone"),
    (r"\bparamount\b", "paramount"),
    (r"\bpoised\b", "poised"),
    (r"\bburgeoning\b", "burgeoning"),
    (r"\bnascent\b", "nascent"),
    (r"\boverarching\b", "overarching"),
    (r"\bcommenc(e|es|ed|ing)\b", "commence"),
    (r"\bascertain\w*\b", "ascertain"),
    (r"\bendeavou?r\w*\b", "endeavor"),
    (r"\bembrac(e|es|ed|ing)\b", "embrace"),
    (r"\bgalvani[zs]\w+\b", "galvanize"),
    (r"\billuminat\w+\b", "illuminate"),
    (r"\bquintessential(ly)?\b", "quintessential"),
    (r"\bsymphony of\b", "a symphony of"),
    # Metaphorical overuse ("the substrate of trust"). Cluster-gated because the
    # literal chem/bio/electronics sense ("silicon substrate") is legitimate.
    (r"\bsubstrate\b", "substrate"),
    # The "steelman then concede" essay tic; literal debate/negotiation use is
    # gated by the tier-2 cluster requirement.
    (r"\bconce(de|des|ded|ding|ssion|ssions)\b", "concede/concession"),
    # Imported economics/optimization jargon ("the binding constraint is talent").
    # A real technical term, so cluster-gated: a lone, correct use in a genuine
    # quantitative discussion passes; amid the usual LLM vocabulary it flags.
    (r"\bbinding constraints?\b", "binding constraint"),
    # From Wikipedia's "Signs of AI writing" via the cliche highlighter
    # (2026-08-28). Tier 2, not tier 1: "the market square was bustling",
    # "failed to garner enough support" and "found the response commendable"
    # are all ordinary English, and the upstream tool agrees — one hit is
    # coincidence, several are the tell. Cluster gating is this file's
    # existing mechanism for exactly that, and it also disposes of the
    # surname problem ("Garner scored twice") without a capitalisation hack.
    (r"\bbustling\b", "bustling"),
    (r"\bgarner(?:s|ed|ing)?\b", "garner"),
    (r"\bcommendable\b", "commendable"),
    # Promotional vocabulary from the same guide (2026-08-28). Tier 2 for the
    # reason the last batch taught: "the renowned physicist joined the panel"
    # and "the trial was described as groundbreaking by its authors" are
    # ordinary sentences. The cluster is the tell.
    # "groundbreaking" and "renowned" were tried here and withdrawn on
    # 2026-08-28: "The renowned architect's groundbreaking design replaced a
    # derelict bus depot with 48 council homes" is good journalism, and two
    # tier-2 words in one paragraph is a P1. The fixed phrases below are
    # puffery in a way the bare adjectives are not.
    (r"\bdiverse array\b", "diverse array"),
    (r"\bvaluable insights?\b", "valuable insights"),
]

TIER3_WORDS = [
    # "increasingly" and "consequences" join "significant" from The Economist's
    # July 2026 study: the current-generation vocabulary is not "delve" and
    # "tapestry" (which it found LLMs have largely dropped) but ordinary
    # polysyllables offered in quantity. Density-gated, since each is a normal
    # word. The study's other findings — rare words, scientific lingo,
    # nominalisations — are deliberately NOT chased as a word list; they are
    # measured as register rates instead (see LATINATE_SUFFIX below and
    # checker.scan_lexical_register), which keeps working as the fashion moves.
    r"\bincreasingly\b", r"\bconsequences?\b",
    r"\bsignificant(ly)?\b", r"\binnovat\w+\b", r"\beffective(ly)?\b",
    # Graphite, Opus 5.5 update (October 2026), re-measured on its parallel
    # corpus: "meaningful" in 24-33% of current model articles against 2.8% of
    # human ones, "dependable" in 7-17% against 0.3%. Density only: "meaningful
    # vote" and "a dependable bus service" are ordinary. Added 2026-10-23.
    r"\bmeaningful(ly)?\b", r"\bdependab\w+\b",
    r"\bdynamic(s)?\b", r"\bcompelling\b", r"\bunprecedented\b",
    r"\bexceptional(ly)?\b", r"\bremarkabl\w+\b", r"\bsophisticated\b",
    r"\binstrumental\b", r"\bworld[- ]class\b", r"\bstate[- ]of[- ]the[- ]art\b",
]

TIER3_PHRASES = [
    (r"\bthe intersection of\b", "the intersection of X and Y"),
    (r"\bcommunity[- ]driven\b", "community-driven"),
    (r"\blong[- ]term sustainability\b", "long-term sustainability"),
    (r"\buser engagement\b", "user engagement"),
    (r"\bemerging (sector|space|category)\b", "emerging sector/space"),
    # Withdrawn as stand-alone rules on 2026-09-17 because one use is ordinary
    # academic signposting ("Looking ahead, the next chapter turns to ...").
    # Reinstated here on 2026-10-23, where only a repeat or a cluster fires:
    # the Graphite corpus puts each in 3-10% of current model articles and
    # 0.1-0.2% of human ones. See MAINTENANCE.md section 12.
    (r"\blooking ahead\b", "looking ahead"),
    (r"\brather than (?:simply|merely)\b", "rather than simply/merely"),
    (r"\bwhat comes next\b", "what comes next"),
]

# --- Shared fragments for the "abstract noun as actor" rules ----------------
# Institutional and collective nouns that happen to end in a nominalisation
# suffix. Each names a group of people who really can want, ask and decide, so
# they are excluded from the abstract-subject list below — "the organisation
# waits for a customer to contact it" is a real actor doing a real thing.
_HUMAN_NOMINALISATIONS = (
    r"organi[sz]ations?|administrations?|corporations?|foundations?|institutions?|"
    r"associations?|federations?|coalitions?|commissions?|delegations?|"
    r"congregations?|professions?|nations?|stations?|populations?|generations?|"
    r"opposition|governments?|departments?|management|parliaments?|"
    r"establishments?|universit(?:y|ies)|authorit(?:y|ies)|charit(?:y|ies)|"
    r"communit(?:y|ies)|majorit(?:y|ies)|minorit(?:y|ies)|organisms?"
)

# An abstract or inanimate subject: a determiner (plus up to two adjectives) on
# a listed abstraction or a nominalisation, or a bare field name at a clause
# boundary ("The strategy reaches only 37% of branches"). Deliberately disjoint from the
# relation-noun list used by the "abstraction as agent" rule below, so the two
# never double-flag the same sentence.
# A noun phrase sitting immediately after a preposition is that preposition's
# object, never the subject of the clause, so a verb-shaped word following it
# heads a reduced relative clause instead: "no harm from a version *built* to
# withhold answers". Without this the physical-verb rule read "version built"
# as an abstraction performing the act of building. Each lookbehind is
# fixed-width, which is all Python allows. (Found 2026-08-28 against a real
# briefing; the sentence it flagged was ordinary academic English.)
_NOT_AFTER_PREPOSITION = (
    r"(?<!\bof )(?<!\bin )(?<!\bon )(?<!\bto )(?<!\bby )(?<!\bat )"
    r"(?<!\bfor )(?<!\bfrom )(?<!\bwith )(?<!\binto )(?<!\bover )"
    r"(?<!\bunder )(?<!\bthan )(?<!\babout )(?<!\bacross )(?<!\bagainst )"
    r"(?<!\bthrough )(?<!\bbetween )(?<!\bwithout )(?<!\bwithin )"
)

_ABSTRACT_SUBJECT = (
    _NOT_AFTER_PREPOSITION +
    r"(?:\b(?:the|this|that|its|their|our|a|an|every|each)\s+(?:\w+\s+){0,2}"
    r"(?!(?:" + _HUMAN_NOMINALISATIONS + r")\b)"
    r"(?:sector|industry|field|discipline|subject|curriculum|syllabus|system|"
    r"programme|program|policy|policies|census|scheme|initiative|strategy|"
    r"pipeline|pathway|landscape|literature|research|evidence|report|paper|matrix|"
    # "market" and "economy" are absent on purpose: "the market decides" is
    # conventional personification, exempted by the abstraction-as-agent rule
    # below, and the two rules must not disagree.
    r"essay|argument|framework|approach|model|data|"
    r"\w+(?:tion|sion|ment|ity|ism))s?"
    r"|(?:^|[.!?]\s+|,\s+(?:and|but|so|yet)\s+)"
    r"(?:maths|mathematics|computing|science|physics|chemistry|biology|history|"
    r"geography|engineering|education|literacy|numeracy|philosophy|economics))"
)

# Sentence-initial bare demonstrative continuing from the previous sentence
# ("This means …", "It is the same problem"). Count-gated in the checker
# (scan_pronoun_reference): one is ordinary English, a run of them is the LLM
# cadence. The "It" arm requires a definite or wh- continuation, so dummy "it"
# — "it is important that…", "it took three years", "it is not clear whether…"
# — never matches. Compiled case-SENSITIVELY by the checker, hence the capitals.
BARE_DEMONSTRATIVE_OPENER = (
    r"(?:^|[.!?]\s+)(?:This|That)\s+"
    r"(?:is|was|means|meant|makes|made|leaves|left|creates|created|explains|"
    r"explained|matters|mattered|gives|gave|shows|showed)\b"
    r"|(?:^|[.!?]\s+)It\s+(?:is|was)\s+(?:the|this|that|what|why|how|where)\b"
)

# A clause picked up mid-sentence by a bare pronoun. The checker counts the
# candidate antecedents in front of it (ANTECEDENT_NP) and flags only when two
# or more compete. The "it" arm excludes dummy/extraposed "it"; the
# demonstrative arm excludes "is/was the|what|…", which belongs to the trailing
# demonstrative rule, so the two never double-flag one sentence.
COMPETING_ANTECEDENT = (
    r"[,;]\s+(?:and|but|so|yet|while|though|although)?\s*"
    r"(?:(?:this|that)\s+(?:(?:is|was)\s+(?!(?:the|what|where|why|how)\b)"
    r"|(?:does|did|means|makes|works|matters|comes|leaves|gives|takes|explains|"
    r"shows|carries|happens|follows|counts|remains|becomes|has|had)\b)"
    r"|it\s+(?:is|was)\s+(?:the|this|that|what|why|how|where)\b"
    r"|it\s+(?:does|did|means|makes|works|matters|comes|leaves|gives|takes|"
    r"explains|shows|carries|happens|follows|counts|remains|becomes|has|had)\b)"
)
ANTECEDENT_NP = r"\b(?:the|a|an|this|that|its|their|his|her|our|every|each|one)\s+[a-z]\w+"

STRUCTURAL = [
    (r"\bit'?s not( just)?\b[^.?!]{0,70}\bit'?s\b", "antithesis (\"it's not X — it's Y\")"),
    (r"\bthis isn'?t about\b[^.?!]{0,70},\s*it'?s about\b", "antithesis (\"this isn't about X, it's about Y\")"),
    (r"\b(is|are)n'?t just\b[^.?!]{0,70}\b(it'?s|they'?re)\b",
     "antithesis (\"isn't just X — it's Y\")"),
    (r"\bis,? (itself|in itself),? (the|an?)\b", "\"X is itself the Y\" emphasis tic"),
    (r"\bis the real (point|story|question|issue|prize|test|lesson|win|work)\b",
     "\"X is the real Y\" emphasis tic"),
    # Faux-candor framing. Full phrase required, so bare "quiet room" / "sharp
    # knife" / "an honest answer" never fire (see AskUserQuestion 2026-07-24).
    # Both orders: "the cleanest answer is …" and "… is the cleanest answer".
    (r"\bthe (honest|quiet|quietest|sharp|sharpest|clean|cleanest) "
     r"(answer|truth|version|take|reality) (is|was)\b|"
     r"\b(is|was) the (honest|quiet|quietest|sharp|sharpest|clean|cleanest) "
     r"(answer|truth|version|take|reality)\b",
     "faux-candor framing (\"the honest answer is\")"),
    (r"\b(stated|put) plainly\b|\bplainly (stated|put)\b|\bto put it plainly\b",
     "\"stated plainly\" framing"),
    (r"\b(could|may|might|will)\s+(potentially|eventually|ultimately)\b", "hedge-stacked prediction"),
    (r"^\s*let'?s\s+\w+", "\"let's\" transition opener"),
    (r"^\s*[-*]\s*\*\*[^:*\n]{2,50}\.\*\*\s", "list-label period (use a colon)"),
    # (?-i: …) keeps this case-sensitive even though scan_structural passes re.I —
    # without it every 3+-word heading matches, sentence case included.
    (r"^(?-i:#{1,6}\s+(?:[A-Z][a-z']*\s+){2,}[A-Z][a-z']*)\s*$", "title-case heading"),
    (r"\b\w+,\s+\w+,?\s+and\s+\w+\b", "rule-of-three triad"),
    (r"\b(may|could|will|is poised to)\s+become\s+(one of the most|the most)\s+\w+\s+"
     r"(narrative|story|trend|theme|chapter|movement|force)", "generic future-narrative closer"),
    (r"\bthis one'?s? (is )?(a must[- ]read|worth your time)\b|\bdon'?t sleep on this\b|"
     r"\bbookmark this\b|\btrust me,? you'?ll want to read this\b",
     "social endorsement closer"),
    (r"\bin today'?s\s+(fast-paced|digital|rapidly|ever-)", "\"in today's fast-paced …\" opener"),
    # The didactic hedge announces that something deserves attention instead
    # of writing the sentence so that it does. "important to note" is the
    # commonest form; the "worth noting / should be noted / worth pausing"
    # variants are the same construction and were folded in 2026-08-28 from
    # tools.simonwillison.net/llm-cliche-highlighter. The label and rule_id
    # are unchanged: the rule's meaning has not changed, only its coverage.
    # "worth naming" and "to be precise" stay with the meta-rhetorical
    # precision rule below, so the two never double-flag.
    (r"\bit(?:['’]?s| is| was)\s+(?:also\s+)?"
     r"(?:important|worth|crucial|essential|vital)\s+"
     # "pause", "consider" and "ask" are deliberately absent: "It was worth
     # asking whether the estimate included informal care" is ordinary
     # deliberative prose, and this arm fails the gate.
     r"(?:to\s+(?:note|remember|understand|recognis|recognize|mention)\w*|"
     r"noting|mentioning|remembering)\b|"
     r"\bit should be noted\b",
     "\"it's important to note\""),
    (r"\bin conclusion\b|\bto summarize\b|\bin summary\b", "\"in conclusion\" wrap-up"),
    (r"\bat the end of the day\b", "\"at the end of the day\""),
    # P2 since 2026-10-23 (checker.STRUCTURAL_P2): it fired on 7.6% of clean
    # pre-2022 human web articles in the Graphite corpus, more than on any
    # current model (GPT-6 Astra 0.0%, Opus 5.5 1.4%, Gemini 3.1 Pro 5.8%).
    (r"\bwhen it comes to\b", "\"when it comes to\""),
    (r"\bthat (being )?said\b", "\"that said\""),
    (r"\bplays?\s+an?\s+(vital|key|crucial|pivotal|significant)\s+role\b", "\"plays a … role\""),
    # A bounded research count followed by a bare proportional quantifier. In
    # "only two studies … and most fail", readers cannot tell whether "most"
    # means most of the two, most included studies, or most studies generally.
    # An explicit noun or denominator after the quantifier does not match.
    # Observed in model-assisted draft review, 2026-08-13.
    (r"\b(?:only\s+)?(?:one|two|three|four|five|six|seven|eight|nine|ten|\d+)\s+"
     r"(?:included\s+)?(?:studies|trials|papers|analyses)\b[^.!?]{0,120}?"
     r",\s+and\s+(?:that\s+)?(?:most|many|few|some|several)\s+"
     r"(?:fail|failed|do|does|did|lack|lacked|omit|omitted|exclude|excluded|"
     r"include|included|report|reported|disaggregate|disaggregated)\b",
     "ambiguous research quantifier (\"most\" of what?)"),
    # "Anywhere" silently turns the bounded output of a literature search into
    # a universal statement about the field. A named geographical restriction
    # ("anywhere in Wales") is concrete enough to stay out.
    (r"\bonly\s+(?:one|two|three|four|five|six|seven|eight|nine|ten|\d+)\s+"
     r"(?:studies|trials|papers|analyses)\s+anywhere\b"
     r"(?!\s+(?:in|within|across)\b)",
     "unbounded research scope (\"only two studies anywhere\")"),
    # "Here is/Here's the <curated abstract noun>" — announcing a point instead
    # of making it. Curated nouns + trailing punctuation keep "Here is the report
    # you asked for" and "the gap in the fence" (literal) out.
    (r"\bhere(?:'?s| is) the "
     r"(thing|truth|reality|gap|problem|tension|catch|twist|situation|issue|"
     r"point|rub|crux|kicker|paradox|trouble)\s*[:,.]|"
     r"\blet me be clear\b|the uncomfortable (truth|reality) is\b|make no mistake\b",
     "throat-clearing opener"),
    # Cataphoric pointer: "…is this." / "…is the following:" — the sentence
    # points forward instead of carrying the idea. Trailing [.:;] excludes the
    # question "is this the right file?".
    (r"\b(is|are) (this|the following)(?=\s*[.:;])",
     "cataphoric pointer (\"…is this.\")"),
    # Reverse pseudo-cleft: a fronted gerund clause linked to a value-verb via
    # "is what" ("Conceding that openly is what earns credibility"). The
    # value-verb list is the false-positive guard — plain clefts like "is what I
    # prefer" / "is what caught the bug" / "is what it seems" are left alone.
    (r"(?:^|[.!?]\s+)[A-Za-z]+ing\b[^.!?]{0,60}?\bis what "
     r"(earns|builds|makes|creates|drives|defines|separates|distinguishes|gives|"
     r"keeps|matters|counts|sustains|preserves|generates|produces|unlocks|sets)\b",
     "reverse cleft (\"…-ing is what earns …\")"),
    # Concession-gerund scaffold: "granting/conceding that is where/what the
    # argument begins" — a steelman gerund pointing at the argument's shape.
    (r"\b(granting|conceding|admitting|accepting|acknowledging|allowing|noting) "
     r"that is (where|what|how|why)\b",
     "concession-gerund pointer (\"granting that is where …\")"),
    # Meta-narration of the argument's own persuasive effect: a speech-act gerund
    # that "earns/buys credibility/standing" rather than just making the point.
    # The credibility-object list keeps "she earned the authority" and "builds
    # trust" out — the tell is narrating the rhetoric, not the claim.
    (r"(?:^|[.!?]\s+)(saying|conceding|granting|admitting|noting|acknowledging|"
     r"stating|arguing|claiming|framing|naming|owning|flagging) "
     r"[^.!?]{1,50}?\b(earns?|buys?|wins?|builds?|lends?|grants?|gives?|secures?|"
     r"confers?|establishes?) (you |them |us )?(the |it )?"
     r"(credibility|standing|authority|legitimacy|licen[sc]e|permission|a hearing|the right)\b",
     "meta-rhetorical narration (\"earns the credibility to …\")"),
    # Appended first-person commentary about the writer's unwillingness to rely
    # on a claim. The preceding clause already states the evidential limit, so
    # this coda performs caution instead of adding a proposition. First person,
    # a comma boundary, deictic objects and the say/admit-v-rely contrast keep
    # ordinary comparisons out. Observed in model-assisted draft review,
    # 2026-08-13.
    (r",\s+(?:and\s+)?I(?:'d| would) rather\s+"
     r"(?:say|admit|acknowledge|concede)(?:\s+(?:so|that|this))?\s+than\s+"
     r"(?:lean|rely|rest|depend)\s+on\s+(?:it|that|this)\b",
     "meta-rhetorical non-reliance coda"),
    # Four-part inference cluster: an agentless reading, a generically named
    # mechanism, an exactness booster, and a content-free reference to the
    # document itself. Each component can be defensible alone; together they
    # turn a reported result into self-validating proof without naming the
    # causal proposition. Kept narrow enough for the generic P1 gate.
    (r",\s+which\s+(?:reads?\s+as|looks?\s+like|appears?\s+to\s+(?:show|confirm))\s+"
     r"(?:the|this|that)\s+(?:(?:proposed|underlying|causal|claimed)\s+){0,2}"
     r"(?:mechanism|process|account|explanation)\s+"
     r"(?:working|operating|playing\s+out|holding)\b[^.!?]{0,40}?"
     r"\b(?:exactly|precisely|just)\s+as\s+(?:this|the)\s+"
     r"(?:section|chapter|essay|article|argument|account)\s+"
     r"(?:describes?|explains?|sets?\s+out|shows?|argues?)\b",
     "self-confirming mechanism coda (\"reads as … exactly as this section describes\")"),
    # Demonstrative announcement: "That last point is …", "This key idea is …".
    # Requires that/this + a selector + a discourse noun, so "The first point is
    # valid" and "This idea is worth it" don't trip it.
    (r"\b(that|this) (last|first|next|final|second|third|key|main|central|whole|"
     r"only|real|bigger|deeper|same|earlier|previous) "
     r"(point|idea|insight|distinction|observation|takeaway|lesson|part|move|"
     r"question|issue) (is|was)\b",
     "announcement pointer (\"That last point is …\")"),
    # "Full stop." / "Period." only as standalone sentences; the others anywhere.
    (r"(?:^|[.!?…]\s+)(full stop\.|period\.)|\blet that sink in\b|\bread that again\b",
     "emphasis crutch (\"Full stop.\" / \"Let that sink in\")"),
    # Portentous lead-in + colon + short no-comma payoff ("The best part: it learns.").
    # The lead-in whitelist is the false-positive guard — a plain "Note:" never fires.
    (r"(?:^|[.!?]\s+)the (truth|best part|kicker|catch|result|reality|good news|bad news|"
     r"real (problem|question|story))(\s+(is|was))?:\s+\S+(\s+\S+){0,4}[.!?]",
     "colon-dramatic reveal"),
    # Cluster-gated: a single "Not X." fragment is normal writing; 2+ consecutive is the tell.
    # Second arm (2026-08-28): the same run written as one comma chain rather
    # than as fragments — "He did not argue, did not complain, did not stall."
    # Source: tools.simonwillison.net/llm-cliche-highlighter, which flags two
    # items; three are required here because two negated verbs in series is
    # ordinary English ("did not ask, did not care").
    (r"(?:\bnot (a|an|the|just|because)\b[^.?!\n]{1,40}[.?!]\s+){2,}",
     "negative-listing run (\"Not X. Not Y.\")"),
    # Same widening for the "no X" run: fragments, or one comma chain
    # ("No fluff, no filler, no jargon."). Three items again, because the
    # two-item form is a fixed English idiom ("no pain, no gain").
    (r"(?:\bno \w[^.?!,\n]{0,30}\.\s+){2,}",
     "tailing-negation run (\"No X. No Y.\")"),
    # The same run written as one comma chain rather than as fragments. Split
    # from the two rules above and made advisory on 2026-08-28: the fragment
    # form is a rhetorical tic, but the comma chain is ordinary legal and
    # policy parallelism — "No claimant was excluded, no application was
    # delayed, and no payment was withheld" is a precise sentence, and a
    # gate-failing rule must not say otherwise. Three items minimum, because
    # the two-item form is a fixed idiom ("no pain, no gain").
    (r"\bno[-\s]\w[^,.;:!?\n]{0,30}"
     r"(?:,\s+(?:and\s+|or\s+)?no[-\s]\w[^,.;:!?\n]{0,30}){2,}|"
     r"\b(?:did not|did ?n['’]t)\s+\w[^,.;:!?\n]{0,30}"
     r"(?:,\s+(?:and\s+)?(?:did not|did ?n['’]t)\s+\w[^,.;:!?\n]{0,30}){2,}",
     "negation comma chain (\"no X, no Y, no Z\")"),
    (r"\bthe (currency|lifeblood|connective tissue|dna|heartbeat|beating heart) of\b",
     "aphorism formula (\"the lifeblood of\")"),
    (r"^#{1,6}\s+[^\n]*[☀-➿⬀-⯿\U0001F000-\U0001FAFF]",
     "emoji in heading"),
    # Evidence-strength claims — telling the reader how strong the evidence is
    # instead of presenting it and letting them conclude ("show, don't tell").
    # The adjective is itself an undemonstrated claim. Suppressed (see
    # checker._SUPPRESSIBLE) when a number/citation shares the sentence, since
    # "the evidence is consistent across the trials (Smith 2020)" is legitimate.
    # "robust" is deliberately omitted (already TIER1); "widely regarded" stays
    # with the MECHANICAL speculative-gap-filler rule. Provenance: The Economist
    # Style Guide — "do not simply make assertions … use arguments, reasoning
    # and evidence."
    (r"\bthe (evidence|research|literature|data|science|findings?|record|scholarship) "
     r"(?:is|are|remains?|seems?|appears?|has been|could not be more) (?:\w+ly )?"
     r"(clear|overwhelming|unequivocal|unambiguous|compelling|conclusive|consistent|"
     r"settled|damning|striking|stark|abundant|mounting|extensive|voluminous|"
     r"irrefutable|incontrovertible|undeniable|indisputable)\b",
     "evidence-strength claim (show, don't tell)"),
    (r"\bconsistently (shown|demonstrated|found|documented|reported|observed|"
     r"replicated|confirmed)\b",
     "evidence-strength claim (show, don't tell)"),
    # Vague synthesis: a count of sources is not the shared finding. This is
    # intentionally limited to a sentence-final "same way/direction" claim;
    # a colon or clause that goes on to name the result is left alone. A
    # trailing citation does not supply the missing semantic content. Observed
    # in model-assisted draft review, 2026-08-13.
    (r"(?:^|[.!?]\s+)(?![^.!?]{0,50}\b(?:arrows?|signs?|pointers?)\b)"
     r"[^.!?]{0,45}?\b(?:two|three|four|five|six|seven|eight|nine|ten|\d+|several|multiple|many|"
     r"these|those)\s+(?:studies|trials|analyses|papers)\b[^.!?;:]{0,90}?"
     r"\bpoint(?:s|ed|ing)?\s+(?:in\s+)?the same\s+(?:way|direction)\b"
     r"(?:\s*(?:\([^.!?]{1,100}\)|\[[^\]]{1,100}\]))?\s*"
     r"(?=[.!?](?:\s|$)|$)",
     "vague evidence synthesis (\"studies point the same way\")"),
    (r"\ba growing body of (evidence|research|literature|work|scholarship|data|studies)\b",
     "evidence-strength claim (show, don't tell)"),
    (r"\b(study after study|paper after paper|trial after trial|experiment after experiment)\b",
     "evidence-strength claim (show, don't tell)"),
    (r"\b(?:it'?s |it is )?well[- ](?:established|documented) that\b",
     "evidence-strength claim (show, don't tell)"),
    (r"\bthere(?:'s| is) (?:an? )?(?:broad|wide|clear|strong|growing|scientific|"
     r"near-universal|general|emerging) consensus\b|"
     r"\b(?:broad|wide|scientific|near-universal|overwhelming|clear) consensus that\b",
     "evidence-strength claim (show, don't tell)"),
    # This family marks claims that advertise their own sincerity. The noun arm
    # skips the copular form handled by the faux-candor rule above, preventing a
    # duplicate finding for "the honest answer is …".
    # Widened 2026-08-28 (tools.simonwillison.net/llm-cliche-highlighter):
    # promising candor ("I'll be honest", "I won't pretend", "to be clear")
    # and the bare sincerity opener ("Look,", "Frankly,") are the same move
    # as "to be honest" — sincerity announced rather than demonstrated.
    # "Let's be honest" is left to the "let's" transition-opener rule and
    # "let me be clear" to the throat-clearing rule, so none double-flags.
    (r"\bthe honest (?:caveat|truth|answer|version)\b(?!\s+(?:is|was)\b)|"
     r"\bto be honest\b|\bin all honesty\b|\bif I['’]?m honest\b|"
     r"\b(?:it is )?worth being honest about\b|"
     r"\bI['’]ll be honest\b|\bI (?:will not|wo ?n['’]t) pretend\b|"
     # "to be clear" is omitted: "To be clear, section 4 applies only to
     # claims filed after 1 April" narrows a claim rather than advertising
     # sincerity. "blunt" and "real" have no such workaday use.
     r"\bto be (?:blunt|real)\b|"
     r"(?:^|[.!?]\s+)(?:honestly|frankly|truthfully|look),|"
     r"\bis honest about (?:that|this|it)\b",
     "self-qualifying \"honest\" (announced candor)"),
    # Meta-rhetorical "precision/naming" announcements — narrating the making of
    # the argument ("it is worth being precise", "worth naming") rather than
    # making it. "let me be clear" is already caught by the throat-clearing rule,
    # so only "precise" is added here to avoid a double flag.
    # "worth naming" arms widened 2026-08-28 from
    # tools.simonwillison.net/llm-cliche-highlighter, which catches the
    # therapist-voiced copular form ("that loss is real and it's worth
    # naming") and the "Worth naming:" opener as well as the plain
    # "it is worth naming". "naming names" is carved out.
    (r"\bit is worth being precise\b|\bworth being precise about\b|"
     r"\bto be precise\b|"
     r"\bwhich is why it is worth naming\b|\bit bears (?:saying|noting)\b|"
     r"\blet me be precise\b|"
     r"(?:\b(?:is|are|was|were|feels?|felt|seems?|seemed)|['’]s)\s+"
     r"(?:\w+\s+){0,2}?worth naming\b(?!\s+(?:names|as)\b)|"
     r"(?:^|[.!?]\s+)worth naming\s*:",
     "meta-rhetorical precision/naming (\"worth being precise\")"),
    # Over-used verb "dissolve" with an abstract object — the LLM reflex
    # ("dissolves the tension/puzzle"). P1. The bare-verb form is P2 below.
    (r"\bdissolv(?:es?|ed|ing)\s+(?:a |an |the |any |these |those |this |that )?"
     r"(?:puzzles?|debates?|tensions?|paradox(?:es)?|distinctions?|questions?|worr(?:y|ies))\b",
     "dissolves-the-puzzle (abstract object)"),
    # "hardens" as a metaphor on an abstraction ("hardens the divide", "hardens
    # into dogma") — the same physical-verb-on-an-abstraction shape as dissolve.
    # Only the metaphorical form fires: a transitive abstract object, or "hardens
    # into <abstract noun>". The literal/technical senses are left alone — steel
    # and concrete hardening, and (importantly) security hardening: "harden the
    # server", "system hardening", "hardened container" never match, since none
    # of those objects is in the list. Up to two adjectives may sit before the
    # noun ("hardens a useful distinction", "into a fixed orthodoxy").
    (r"\bharden(?:s|ed|ing)?\s+"
     r"(?:a |an |the |its |their |this |that |his |her |our )?(?:\w+\s+){0,2}"
     r"(?:argument|arguments|claim|claims|case|position|positions|stance|stances|"
     r"consensus|divide|divides|division|divisions|distinction|distinctions|"
     r"boundary|boundaries|line|lines|resolve|opposition|orthodoxy|orthodoxies|"
     r"dogma|rhetoric|conviction|convictions|binary|dichotomy|narrative)\b"
     r"|\bharden(?:s|ed|ing)?\s+into\s+(?:a |an |the )?(?:\w+\s+){0,2}"
     r"(?:dogma|orthodoxy|consensus|rule|rules|law|certainty|conviction|ideology|"
     r"doctrine|norm|norms|habit|pattern|position|belief|beliefs|truth|fact|"
     r"assumption|received wisdom)\b",
     "\"hardens\" (metaphor for an abstraction)"),
    # An abstraction in the agent slot of a verb that needs a mind ("the
    # difference decides what to do about each"). Same family as dissolve and
    # harden — a verb applied to a subject that cannot perform it — except the
    # missing requirement is a human agent, not a physical one. The real
    # characters (parents, schools, the reader) drop out of the sentence, and a
    # relation stands in for them.
    #
    # Two arms, because the verbs split:
    #   1. Volitional/cognitive verbs (decide, dictate, insist, choose, know,
    #      care, prefer, want). An abstraction cannot do any of these, so the
    #      shape alone is enough.
    #   2. Causal verbs (determine, settle, govern, drive, shape, tell you) are
    #      legitimate with an abstract subject — "the difference determines the
    #      price", "temperature determines the rate" — so they fire only in the
    #      agentless "what/how/whether to <verb>" frame, where the doer of the
    #      infinitive is deleted as well.
    # The subject list is relation/discourse nouns only, so human and
    # institutional deciders ("the committee decides what to do", "the jury
    # decided") and conventional personification ("the market decides", "the
    # algorithm decides what to show") never match. Up to two adjectives may sit
    # before the noun ("this basic difference determines what to do").
    (r"\b(?:the|this|that|such a|a|an) (?:\w+ ){0,2}"
     r"(?:difference|differences|distinction|distinctions|gap|gaps|contrast|"
     r"asymmetry|mismatch|divide|split|tension|question|answer|point|choice|"
     r"framing|wording|label|logic|definition|category|comparison|analogy|"
     r"ordering|sequence|shape|structure) "
     r"(?:(?:can|could|may|might|must|shall|should|will|would) )?"
     r"(?:decides?|decided|dictates?|dictated|insists?|refuses?|chooses?|chose|"
     r"knows?|knew|cares?|prefers?|wants?|expects?|expected)\b"
     r"|\b(?:the|this|that|such a|a|an) (?:\w+ ){0,2}"
     r"(?:difference|differences|distinction|distinctions|gap|gaps|contrast|"
     r"asymmetry|mismatch|divide|split|tension|question|answer|point|choice|"
     r"framing|wording|label|logic|definition|category|comparison|analogy|"
     r"ordering|sequence|shape|structure) "
     r"(?:determines?|determined|settles?|settled|governs?|drives?|shapes?|"
     r"tells (?:you|us)|decides?|dictates?) "
     r"(?:what|how|whether|which|where|when|who) to \w+",
     "abstraction as agent (\"the difference decides\")"),
    # An abstract subject — a field, a sector, a document, a policy, a
    # nominalisation — in the agent slot of a verb that needs a mind: "The
    # report wants the reader to infer it" or "the matrix should expect it". It
    # hides who is actually doing the thing, and in a paper meant to lead to a
    # decision the vagueness changes
    # what the sentence claims. → Name the actor: "Almost every organisation in
    # this space waits for a child, a parent or a teacher to approach it first."
    # Conventional metonymy with verbs of stating or showing is NOT a tell and
    # is absent from the verb list by design — the study shows, the data
    # suggest, the paper argues, the report recommends. The line is the verb,
    # not the subject: documents may state, they may not walk. "asks whether/if/
    # what/how/why" is the stating sense and is excluded too.
    (_ABSTRACT_SUBJECT + r"\s+"
     r"(?:(?:can|could|may|might|must|shall|should|will|would)\s+)?"
     r"(?:wants?|wanted|asks?(?!\s+(?:whether|if|what|how|why|which|about)\b)|"
     r"asked(?!\s+(?:whether|if|what|how|why|which|about)\b)|"
     r"refuses?|refused|insists?|insisted|decides?|decided|chooses?|chose|"
     r"hopes?|hoped|cares?|cared|believes?|believed|knows?|knew|"
     r"prefers?|preferred|demands?|demanded|intends?|intended|wishes|wished|"
     r"expect(?:s|ed)?(?!\s+(?:(?:an?|the|this|that|\d+|one|two|three|four|"
     r"five|several|multiple)\s+)?"
     r"(?:inputs?|data|vectors?|matri(?:x|ces)|arrays?|tensors?|values?|"
     r"arguments?|parameters?|fields?|columns?|rows?|formats?|schemas?|types?)\b))\b",
     "abstract subject, volitional verb (\"the report wants\")"),
    # A clause summed up by a bare demonstrative — "…, and that is the
    # constraint." The referent is the whole preceding clause, so the reader has
    # to reverse-parse to find it, and the tail adds nothing the clause did not
    # already say. → Put the naming first: "The constraint is that most branches
    # never submit a report." "the point" is carved out so the sentence-
    # final "… is the point" pointer (P2, below) stays its single owner.
    (r"[,;]\s+(?:and\s+|but\s+|so\s+)?(?:that|this|it)(?:'s|’s|\s+(?:is|was))\s+"
     r"(?:the(?!\s+point\b)|what|where|why|how)\b[^.!?]{0,40}[.!?]",
     "trailing demonstrative summary (\"…, and that is the constraint\")"),
    # Definition-last inversion: a heavy indefinite noun phrase in the subject
    # slot, and only the predicate reveals what is being talked about — "A label
    # with no provision attached is the failure to avoid." The reader holds a
    # description in mind before learning what it names, and the instruction
    # arrives last. It is the house style of the aphorism, which asserts by
    # cadence rather than by argument. → "Do not apply a label without
    # supporting action."
    # Guards: the subject must be indefinite (a/an) AND carry a relative clause
    # or participial/prepositional modifier; and the predicate must be a
    # definite discourse noun ("is the failure to avoid", "is the real
    # question") or a wh-clause. Genuine glossary definitions predicate an
    # INDEFINITE noun phrase — "A review board is a group that assesses proposals" —
    # so they never match; the curated predicate list keeps ordinary sentences
    # of the same shape out ("An engineer who works nights is the exception");
    # and the preferred copula-first fix opens on a short definite subject
    # ("The constraint is that most branches never submit a report"), which
    # this rule does not touch by construction.
    (r"(?:^|[.!?]\s+)(?-i:An?)\s+\w+\s+(?:\w+\s+){0,4}?"
     r"(?:with|without|that|which|who|whose|(?-i:[a-z]+(?:ing|ed)))\s+"
     r"(?:\w+\s+){1,6}?(?:is|are|was|were)\s+"
     r"(?:what\b|the\s+(?:\w+\s+){0,2}"
     r"(?:failures?|questions?|problems?|issues?|points?|risks?|dangers?|"
     r"mistakes?|traps?|constraints?|answers?|lessons?|difficult(?:y|ies)|"
     r"worr(?:y|ies)|concerns?|priorit(?:y|ies)|tests?|things?|reasons?|"
     r"catch|tell)\b)",
     "definition-last inversion (\"A label … is the failure to avoid\")"),
    # A qualification turned into a self-important coda: "The verdict is
    # hedged, and the hedge is the point." The second clause repeats rather
    # than explains the qualification. This narrow lexical arm is P1; the more
    # general sentence-final "is the point" pointer remains advisory below.
    # Provenance: user-adjudicated LLM revision, 2026-08-13.
    (r"\b(?:the\s+)?hedg(?:e|ing)\s+(?:is|was)\s+the point\b"
     r"(?=\s*[.!?]|\s*$)",
     "qualification-as-point coda (\"the hedge is the point\")"),
    # --- Formula shapes surveyed 2026-08-28 -----------------------------------
    # Source: tools.simonwillison.net/llm-cliche-highlighter (Simon Willison),
    # whose "Signs of AI writing (Wikipedia)" group is in turn adapted from
    # en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing. These are the arms of
    # that tool that this ruleset had no equivalent for. As everywhere else
    # here, they mark formulaic construction, not authorship.

    # Negative parallelism without the "only … also" pairing already held by the
    # tier-1 "not only… but also" entry, which is excluded so the two never
    # double-flag. The construction promises a correction and delivers a
    # restatement: "not just a refactor, but a rethink".
    (r"\bnot\s+(?:just|merely|simply)\s+[^.!?\n;]{1,60}?,?\s*but(?:\s+also)?\b",
     "negative parallelism (\"not just X, but Y\")"),
    # The challenges-and-outlook wrap-up: a paragraph of scene-setting that
    # commits to nothing. Every arm can be deleted without losing information.
    (r"\bdespite\s+(?:these|those|such|its|their|the|numerous|significant|ongoing)"
     r"\s+(?:\w+\s+){0,2}challenges\b|"
     r"\bfac(?:e|es|ed|ing)\s+(?:several|numerous|many|significant|various|"
     r"a\s+number\s+of)\s+challenges\b|"
     # "Challenges remain in estimating the prevalence of unreported
     # offences" names the challenge; only the contentless closer is the tell.
     r"\bchallenges\s+remain\b(?=\s*[.!?]|\s*$)|\bremains? to be seen\b|"
     r"\b(?:only\s+)?time will tell\b",
     "challenges-and-outlook boilerplate"),
    # Travel-brochure register. "nestled", "boasts" and "tapestry" are tier-1
    # words and are deliberately not repeated here.
    # "in the heart of" needs a place after it: the metaphorical object ("the
    # heart of the machine room", "the heart of the debate") is ordinary
    # English and far commoner than the brochure sense. (?-i: …) keeps the
    # proper-noun arm case-sensitive despite the re.I in scan_structural.
    (r"\bin the heart of\s+(?:the\s+)?(?-i:[A-Z])|"
     r"\bin the heart of\s+(?:the\s+)?(?:city|town|old town|village|capital|"
     r"countryside|district|quarter|island|valley|forest|neighbou?rhood)\b|"
     r"\bhidden gem\b|\bmust-(?:visit|see|try)\b|"
     r"\bbreathtaking\b|"
     r"\bstunning\s+(?:views?|scenery|architecture|backdrop|landscapes?)\b|"
     # "natural beauty" was tried here and withdrawn on 2026-08-28: the
     # statutory purpose of a National Park is to "conserve and enhance the
     # natural beauty of the area", and an Area of Outstanding Natural Beauty
     # is a designation. No determiner guard separates those from brochure
     # copy, and this rule fails the gate. See MAINTENANCE.md section 8.
     r"\brich\s+(?:cultural|historical)\s+(?:heritage|history)\b",
     "promotional travel-brochure boilerplate"),
    # Scene-setting "landscape". The "ever-evolving" form is a tier-1 word, so
    # only the other determiners reach this rule.
    (r"\b(?:ever-)?(?:changing|shifting)\s+landscape\b|"
     r"(?<!ever-)(?<!ever )\bevolving\s+landscape\b",
     "\"evolving landscape\" scene-setter"),
    # The reflective imperative. Present-tense only: "she sat with it for a
    # while" is an ordinary past-tense sentence.
    # "sits" is absent: "She sits with the discomfort for a moment before
    # answering" is narration, not the reader-directed imperative.
    (r"\bsit(?:ting)?\s+with\s+(?:that|this|it|(?:the|your)\s+"
     r"(?:discomfort|feelings?|tension|weight|uncertainty|ambiguity|grief|"
     r"silence|unease))\b(?:\s+for\s+a\s+\w+)?",
     "\"sit with that\" reflective imperative"),
    # Flattering the reader in place of an argument. Three arms, each guarded:
    # a demonstrative or "the answer" as the whole object; a wh- word only
    # when an infinitive follows ("you already know what to do"), because
    # "you already know how the parser handles trailing commas" is ordinary
    # writing that supplies its own content; and the bare sentence-final form.
    (r"\byou already knows?\s+(?:the answer|this|that|it)\b|"
     r"\byou already knows?\s+(?:what|how|why|who|where)\s+to\b|"
     r"\byou already knows?\b(?![ \t]+\w)",
     "\"you already know\" reader appeal"),
    # Announcing a punchline instead of landing one.
    # "In this version of the joke, the punchline is deliberately withheld"
    # is about a punchline; the tell announces one. The copular arm therefore
    # requires the complementiser.
    (r"\bthe punchline(?:\s+(?:is|was)\s+that\b|\s*[:?])",
     "\"the punchline is\" reveal"),
    # Litotes as a closing beat: "It saved four hours a week. That's not nothing."
    (r"\b(?:that|this|it|which)(?:['’]s|\s+(?:is|was))\s+not nothing\b",
     "\"that's not nothing\" understatement"),
    # The stock invitation to verify, which almost never comes with the thing to
    # verify against. If a source follows, say what it is instead.
    (r"\b(?:you\s+)?(?:do not|do ?n['’]t)\s+(?:have to\s+)?"
     r"take my word for (?:it|any of (?:it|this|that))\b",
     "\"don't take my word for it\""),
    # "Don't call it a rewrite. Call it a migration." The backreference is the
    # guard: the same verb has to return with the same object, which is what
    # makes it a rhetorical reframing rather than two ordinary clauses.
    (r"\b(?:do not|do ?n['’]t)\s+(?:just\s+|simply\s+|merely\s+)?(\w+)"
     r"(?:\s+(?:of|about|at|on|for|with|to))?\s+it\b"
     # Bounded: an unbounded lazy span makes every opener rescan the tail,
     # which is quadratic on adversarial input (1.4s on 4,000 repetitions of
     # "Don't call it "). A reframing spanning more than 80 characters is
     # not the tight rhetorical pair this rule is for.
     r"[^.!?\n]{0,80}?[.!?;,:–—][\"”’]*\s*"
     r"(?:just\s+|simply\s+|merely\s+)?\1"
     r"(?:\s+(?:of|about|at|on|for|with|to))?\s+it\b",
     "\"don't VERB it — VERB it\" reframing"),
    # --- Advisory (P2) shapes: softer/higher-FP; see checker.STRUCTURAL_P2. ---
    # Bare "dissolve" (verb overuse) — advisory. Guards: literal dissolving
    # ("dissolved in/into water") is excluded, and the abstract-object form is
    # left to its own P1 rule above so the two don't both fire.
    (r"\bdissolv(?:e|es|ed|ing)\b(?!\s+in(?:to)?\b)"
     r"(?!\s+(?:a |an |the |any |these |those |this |that )?"
     r"(?:puzzles?|debates?|tensions?|paradox(?:es)?|distinctions?|questions?|worr(?:y|ies))\b)",
     "over-used verb \"dissolve\""),
    # Bare pointer "… is the point." — announcing the point instead of making it.
    # Sentence-final only (trailing ./!/? or end), so "is the point of X" is left
    # alone. Advisory; the "worth being precise/naming" forms above are the P1 arm.
    (r"(?<!the hedge )(?<!hedging )\bis the point\b(?=\s*[.!?]|\s*$)",
     "\"is the point\" pointer"),
    # Abstract "travels/carries/comes with it" — the stock way to bolt a qualifier
    # onto a claim ("the honest caveat travels with it"). Advisory.
    (r"\btravels? with (?:it|that|the claim)\b|\bcarries with it\b|\bcomes with it\b",
     "abstract \"travels with it\""),
    # Imputed-intent overclaim — ascribing deliberate design purpose to a
    # product/system ("engineered to trigger", "designed to manipulate"). A claim
    # to verify, so advisory; suppressed (see checker._SUPPRESSIBLE) when a
    # citation shares the sentence, and quoted spans are stripped before scanning.
    (r"\bengineered to \w+|"
     r"\bdesigned to (?:manipulate|exploit|trigger|addict|maximise|maximize|please|hook)\b|"
     r"\bbuilt to (?:manipulate|exploit|trigger|addict|maximise|maximize|please|hook|"
     r"deceive|mislead|coerce|entrap|nudge)\b",
     "imputed-intent overclaim"),
    # "rests on" as an LLM-ism for "is based on / depends on" ("the evidence
    # rests on a single paper"). Wildly overused, not wrong — advisory. Guarded
    # against the literal support sense ("the beam rests on the wall"): fires only
    # with an abstract argument-subject, an emphatic adverb, or a conceptual
    # object (assumption/premise/…), never on a bare concrete "X rests on Y".
    (r"\b(?:argument|arguments|case|claim|claims|conclusion|conclusions|thesis|"
     r"theory|theories|evidence|proof|analysis|reasoning|logic|position|finding|"
     r"findings|hypothesis|model|framework|verdict|defence|defense|point)"
     r"\s+rest(?:s|ed)?\s+on\b"
     r"|\brest(?:s|ed|ing)?\s+(?:heavily|largely|entirely|wholly|crucially|"
     r"ultimately|squarely|primarily|mainly|solely|chiefly)\s+on\b"
     r"|\brests?\s+on\s+(?:a |an |the |one |this |that |its )?(?:assumption|premise|"
     r"idea|notion|belief|hypothesis|supposition|conjecture|claim)\b",
     "\"rests on\" (LLM-ism for \"is based on\")"),
    # "meets" standing in for "encounters/tries/takes up" — an activity or an
    # abstraction as the object ("an analyst meets budgeting and forecasting at
    # work", "readers meet uncertainty early"). Overused, not wrong —
    # advisory. Two guards keep the ordinary senses out. The object must be a
    # lowercase gerund — (?-i: …) survives the re.I the scanner passes, so
    # "meets Reading at home" is safe — or one of the listed abstract nouns; and
    # it must close its clause or be followed by a preposition, so "meets the
    # criteria", "meets rising demand", "meets the deadline" and "meets her
    # supervisor" never match. The lookahead excludes the -ing words that aren't
    # gerunds ("meets everything, …", "the committee meets during term").
    (r"\bmeets?\s+(?!(?:everything|anything|something|nothing|during|evening|"
     r"morning|meeting)\b)(?-i:[a-z]+ing)\s*,\s*(?-i:[a-z]+ing)\b"
     r"|\b(?:first\s+)?meets?\s+(?:a |an |the )?"
     r"(?!(?:everything|anything|something|nothing|during|evening|morning|meeting)\b)"
     r"(?-i:[a-z]+ing)"
     r"(?=\s*[,.;:]|\s+(?:at|in|on|for|as|from|when|before|during|through|again|"
     r"early|later|only)\b)"
     r"|\b(?:first\s+)?meets?\s+(?:a |an |the |this |that |its |their )?(?:\w+\s+){0,2}"
     r"(?:idea|ideas|concept|concepts|notion|notions|abstraction|abstractions|"
     r"complexity|ambiguity|nuance|uncertainty|difficulty|difficulties|failure)"
     r"(?=\s*[,.;:]|\s+(?:at|in|on|for|as|from|when|before|during|through|again|"
     r"early|later|only)\b)",
     "\"meets\" (for \"encounters/tries\")"),
    # Two abstractions "meeting" each other — "whether ambition meets the
    # reality of limited time", "the proposal met the reality of a small
    # budget". Same family as the abstract-subject rules: nothing without a
    # body is in a position to meet anything, and the sentence names no one who
    # does the meeting. → Name what the team can deliver. Advisory (P2).
    #
    # Three guards keep the ordinary senses out. Both sides must come from the
    # abstraction lists; the object must carry a determiner, so the bare-noun
    # intersection idiom is safe ("where art meets science", "when theory meets
    # reality"); and the object must close its noun phrase — clause end, a
    # preposition, "to", or a relative — so "meets the skills gap" and "meets
    # the reality-check deadline" never match. The satisfy sense is out by
    # construction, since none of its objects (criteria, standard, deadline,
    # requirement, demand, need, expectations, target, threshold) appear on the
    # object list: "the design meets the criteria", "supply meets rising demand"
    # and "the plan meets the aspirations of the trust" are all left alone.
    (r"\b(?:talents?|abilit(?:y|ies)|aptitudes?|potential|ambitions?|"
     r"aspirations?|curiosity|efforts?|enthusiasm|capabilit(?:y|ies)|skills?|"
     r"ideas?|theor(?:y|ies)|principles?|polic(?:y|ies)|ideals?|hopes?|vision|"
     r"rhetoric|opportunit(?:y|ies)|realit(?:y|ies)|circumstances?|"
     r"possibilit(?:y|ies))\s+(?:\w+ly\s+)?(?:meets?|met)\s+"
     r"(?:the|a|an|its|their|his|her|our|this|that)\s+(?:\w+\s+){0,2}"
     r"(?:opportunit(?:y|ies)|chances?|realit(?:y|ies)|circumstances?|"
     r"possibilit(?:y|ies)|world|limits|talents?|curiosity|enthusiasm)"
     r"(?=\s*[,.;:]|\s+(?:of|in|for|to|that|which|who|when|where|as|with|and|"
     r"but|it|they|at|on|by|from)\b|\s*$)",
     "abstractions \"meet\" (\"ambition meets reality\")"),
    # "carries" standing in for "shows/demonstrates/reveals" — an abstract
    # lesson or meaning as the object ("so sport carries more than one lesson").
    # Advisory. Only the listed abstract objects fire, so every literal and
    # idiomatic sense is untouched: "carries a bag", "carries the ball",
    # "carries a penalty", "carries a risk of infection", "carries the signal",
    # "carries out", "carries on", "carried the day". "weight" is deliberately
    # absent ("her opinion carries weight" is ordinary English), and "carries
    # with it" belongs to the "travels with it" rule above — no determiner
    # follows "carries" there, so the two never double-flag.
    (r"\bcarr(?:y|ies|ied|ying)\s+"
     r"(?:more than one |at least one |a |an |the |its |their |this |that |our |"
     r"several |many |multiple |two |three |another |some |no )?(?:\w+\s+){0,2}"
     r"(?:lesson|lessons|meaning|meanings|implication|implications|"
     r"significance|moral|morals|insight|insights|echo|echoes|overtone|overtones|"
     r"connotation|connotations|resonance|force)\b",
     "\"carries\" (for \"shows/reveals\")"),
    # Forward/backward pointers at the text itself instead of its content.
    (r"\b(?:runs? through everything|running through everything|"
     r"everything that follows|the rest of (?:this|the) "
     r"(?:essay|piece|post|article|argument|section|chapter)|"
     r"in the sections? (?:below|that follow)|throughout what follows|"
     r"as we'?ll see)\b|everything below(?=\s*[.,;:]|\s*$)",
     "meta-navigation pointer"),
    # Reader directions standing in for the substantive use or limitation of a
    # source. Narrow abstract objects keep ordinary instructions ("read it for
    # class") out. Advisory because the imperative can be deliberate rhetoric.
    (r"(?:^|[.!?]\s+)Read\s+(?:it|this|the\s+(?:review|study|paper|evidence))\s+"
     r"(?:for\s+(?:absences?|gaps?|omissions?|coverage|signals?|patterns?)|"
     r"as\s+(?:an?\s+)?(?:map|guide|survey|account|estimate))\b|"
     r"(?:^|[.!?]\s+)Read\s+(?:that|this)\s+way\b",
     "reader-directed evidence interpretation (\"Read it for …\")"),
    # Repeated attribution with a deictic "so" makes the reader recover both
    # the claim and the speaker. State the limitation once and attach the quote.
    (r"\b(?:the|its|their)\s+authors?\s+say\s+so,\s+and\s+say\b",
     "repetitive vague attribution (\"authors say so, and say\")"),
    # A count needs a countable unit. "Evidence" is a mass noun and the
    # backwards pointer compounds the problem; "the same count of studies" is
    # intentionally clean.
    (r"\bthe\s+same\s+(?:count|number|total)\s+of\s+(?:the\s+)?"
     r"(?:evidence|research|literature|findings?|results?)\b",
     "unclear evidence comparison (\"same count of the evidence\")"),
    (r"\b(?:evidence|research|literature|findings?|results?)\s+"
     r"(?:we|this\s+(?:section|chapter|article|review))\s+"
     r"(?:have|has|'ve|'s)\s+been\s+"
     r"(?:describing|discussing|considering|reviewing|covering)\b",
     "vague internal evidence reference (\"evidence we have been describing\")"),
    # An internal reference with no content and no usable destination. This is
    # advisory because a nearby heading may occasionally make "this section"
    # recoverable. Numbered references and verbs followed by a named object are
    # excluded: "as Section 4 explains" and "as this section describes the
    # sampling procedure" both give the reader somewhere concrete to go.
    (r"\bas\s+(?:this|the)\s+(?:section|chapter|essay|article|argument|account)\s+"
     r"(?:describes?|explains?|sets?\s+out|shows?|argues?|notes?|presents?)"
     r"(?=\s*[,;.!?)]|\s*$)",
     "vague internal cross-reference (\"as this section describes\")"),
    # Announcing the argument before making it — "Three claims here, and they are
    # worth keeping apart", "Two things follow", "The argument has three parts",
    # "Let me take these in turn". A signpost is legitimate once; LLM prose lays
    # them at the head of nearly every paragraph, so the count travels in the
    # detail (see checker.STRUCTURAL_COUNTED) and the repetition is the real
    # signal. Supersedes the narrower "N things follow" rule.
    #
    # The count must carry an announcement frame — "here", "follow", "matter",
    # "stand out", "are in play", "to make", "worth" — so ordinary numbered
    # statements stay clean ("she made three points about funding", "three claims
    # were rejected"). (?<!the ) keeps referring-back uses out ("the two things
    # here are broken" points at what was already said, and is not a signpost).
    (r"(?<!the )\b(?:two|three|four|five|six|several|a few)\s+"
     r"(?:claims?|arguments?|points?|things?|ideas?|moves?|distinctions?|"
     r"observations?|threads?|strands?|questions?|lessons?|objections?|"
     r"caveats?|implications?|problems?|reasons?|forces?|consequences?|"
     r"mechanisms?|tensions?|failures?)"
     r"\s*[,.:;—-]?\s*(?:here|below|follow|follows|matter|stand out|are worth|"
     r"is worth|are in play|are at play|are doing|to make|in what follows|worth)\b"
     r"|\bthere are\s+(?:two|three|four|five|six|several|a few)\s+"
     r"(?:claims?|arguments?|points?|things?|ideas?|moves?|distinctions?|"
     r"observations?|threads?|strands?|questions?|lessons?|objections?|"
     r"caveats?|implications?|problems?|reasons?|forces?|consequences?|"
     r"mechanisms?|tensions?|failures?)\b"
     r"|\bthe (?:argument|case|essay|piece|post|answer|story|problem|claim|section)"
     r"\s+(?:has|contains|breaks into|splits into|comes in)\s+"
     r"(?:two|three|four|five)\s+(?:parts?|halves|pieces|strands?|moves?|layers?|"
     r"steps?|stages?|claims?|components?)\b"
     # The argument-hygiene half of the same move: announcing that the strands
     # need separating instead of just keeping them separate on the page.
     r"|\bworth\s+(?:keeping|holding)\s+(?:them|these|those|the two|apart|separate|distinct)\b"
     r"|\bworth\s+(?:separating|distinguishing|disentangling|untangling|"
     r"teasing apart|pulling apart|prising apart)\b"
     r"|\bkeep(?:ing)?\s+(?:them|these|those|the two|all three)\s+apart\b"
     r"|\b(?:take|taking|takes|deal with|address)\s+"
     r"(?:them|these|those|each|the two|all three)\s+in turn\b",
     "forward-announcing the argument (\"Three claims here\")"),
    (r"\bthe (version|part|thing|point|piece|idea|bit) that "
     r"(matters|lasts|does last|will last|endures|remains|counts|holds|survives|sticks)\b",
     "\"the X that matters\" pointer"),
    (r"\bwhere the (opportunity|answer|action|value|magic|interesting part|real \w+|"
     r"argument|case|point|story|discussion|work|conversation|debate) "
     r"(sits|lies|is|hides|begins|starts|ends|has to begin|has to start|must begin)\b",
     "\"where the X sits/lies\" pointer"),
    (r"\bworth (naming|stating|calling|framing|flagging|treating|labelling|labeling|"
     r"casting|posing)( it| them| this| that)? as\b",
     "\"worth naming as\" endorsement"),
    # Abstract-value noun as bare subject, no "of X" to anchor it ("The lasting
    # value comes from …" — value of what?). The immediately-following verb is
    # the guard: "the value OF the house comes …" is anchored and not flagged.
    (r"\bthe (lasting|real|true|deeper|underlying|enduring|genuine|core|essential|"
     r"ultimate|actual) (value|worth|power|strength|benefit|significance|payoff|"
     r"upside|appeal|magic|advantage) "
     r"(comes|lies|is|was|rests|sits|flows|stems|derives|begins)\b",
     "unanchored abstract-value subject (\"the lasting value comes …\")"),
    # Vague spatial metaphor over an abstraction ("the shape of the task").
    (r"\bthe (shape|form|contour|contours|texture|fabric|architecture|geometry|"
     r"grain|silhouette|topology) of\b",
     "vague-metaphor \"the shape of\""),
    # The inverse of "the shape of X": a discourse abstraction said to "have a
    # shape" without naming an actual form or pattern. Concrete geometry and
    # precise "shape of a triangle/distribution" uses stay out.
    (r"\b(?:the|this|that|an?)\s+"
     r"(?:answer|argument|case|claim|conclusion|evidence|finding|result|verdict|"
     r"idea|question)\s+(?:has|had|takes?|took|assumes?|assumed)\s+"
     r"(?:an?|the)\s+(?:(?:clear|distinctive|expected|familiar)\s+)?shape\b"
     r"(?!\s+of\b)",
     "vague-metaphor \"the answer has a shape\""),
    (r"\bthe (honest|hard|real|necessary|key|whole|central|difficult) concession\b",
     "concession framing"),
    # A negated definition followed by a positive restatement of the same noun
    # phrase: "X is not ... the approved one. It is the approved one, ...". This
    # often adds cadence rather than content, but can be deliberate rhetoric,
    # so it is advisory. Provenance: a private human-edit audit, 2026-08-13.
    (r"\bis not\b[^.!?]{0,60}?\b((?:the|a|an)\s+"
     r"(?:[A-Za-z-]+\s+){0,3}[A-Za-z-]+)[.!?]\s+It is \1\b",
     "cross-sentence antithesis restatement"),
    # Process notes that leak a previous drafting round into finished prose.
    # This is intentionally narrow: legitimate citations such as "the previous
    # paper found" do not match. Advisory because draft history can itself be
    # the subject of a document.
    (r"\b(?:earlier|previous|prior|last) drafts?\s+"
     r"(?:made|left|framed|treated|called|under[- ]?weighted|over[- ]?claimed)\b|"
     r"\bwhat changed since (?:the )?(?:last|previous|earlier) (?:draft|paper|version)\b|"
     r"\breferences carried (?:over )?from draft\b",
     "draft-process self-reference"),
    # A run of three+ abstract infinitives ("the ability to hold …, to tell …,
    # and to keep …") — a nominalized triad with nothing concrete in it.
    (r"\bto \w+\b[^,.?!]{2,60}, to \w+\b[^,.?!]{2,60},?\s*(?:and )?to \w+",
     "abstract infinitive triad (\"the ability to A, to B, to C\")"),
    # The physical half of the abstract-subject rule above: an abstraction doing
    # something that needs a body — "The strategy reaches 37% of branches",
    # "The survey died with the programme". Advisory rather than P1, because
    # institutional metonymy with a physical verb is often idiomatic, whereas
    # nothing without a mind can want or refuse. → Name the actor and the
    # number: "Last year, 74 of 200 branches adopted the strategy, or 37%."
    # "touches on/upon" belongs to the indicate/address soft-verb rule and
    # "builds on/upon" is the ordinary idiom, so both are excluded. "has" is
    # deliberately absent — far too common to flag ("The service has no route"
    # has to be caught by a reader, not a regex).
    # "reach" also carries a family of ordinary idioms with an abstract subject
    # — "the system reached capacity", "the negotiation reached agreement" — so
    # those objects are excluded.
    (_ABSTRACT_SUBJECT + r"\s+"
     r"(?:reach(?:es|ed)?(?!\s+(?:a |an |the |its |their )?"
     r"(?:capacity|agreement|consensus|conclusions?|decisions?|settlements?|"
     r"peaks?|records?|milestones?|thresholds?|limits?|totals?|verdicts?|"
     r"deals?|maturity|end)\b)|"
     # Present-tense forms only. Every -ed/-t form is a homograph of the past
     # participle, and no regex can tell "the strategy pushed schools into it"
     # (the tell) from "a version built to withhold answers" or "a framework
     # built around local accountability" (reduced relatives, ordinary
     # English). Inferring it from the following token both missed "built
     # around …" and killed "The report walks to school each morning".
     # Silence is the right error for an advisory rule; the cost is
     # past-tense recall. See MAINTENANCE.md section 7.
     r"touch(?:es)?(?!\s+(?:on|upon)\b)|hands|"
     r"builds?(?!\s+(?:on|upon)\b)|chases?|"
     # "died" and "waited" are restored: an intransitive verb has no passive,
     # so its past form cannot head a reduced relative clause modifying the
     # subject. Only the passive-capable transitives are ambiguous.
     r"walks?|waits?|waited|owns?|dies|died|grabs?|"
     r"listens?|watches|pushes?|pulls?|"
     r"knocks?|climbs?)\b",
     "abstract subject, physical verb (\"strategy reaches 37% of branches\")"),
    # Non-restrictive ", which" whose antecedent is the whole preceding clause
    # rather than a noun — "The programme was closed in 2010, which is what
    # makes this hard to measure." → Subordinate it and name the cause:
    # "Because the programme closed in 2010, nobody has collected the
    # participation data since." Advisory: the shape is ordinary English when
    # the antecedent really is the nearest noun.
    (r",\s+which\s+(?:is\s+(?:what|why|where|how)\b|means\b|meant\b|"
     r"makes\s+(?:it|this|that|the)\b|explains\s+why\b|is\s+the\s+\w+)",
     "clausal \", which\" reference"),
    # Pseudo-cleft — "What this system lacks is not ambition but a route." The
    # cousin of definition-last inversion: the description comes first and the
    # naming last. Advisory, because the pseudo-cleft is sometimes the clearest
    # way to put a contrast ("What is missing is a route from one stage to the
    # next"). Questions are excluded by the lookahead (the clause must close on
    # . or !), and "is this / is the following" is left to the cataphoric
    # pointer rule so the two never double-flag.
    (r"(?:^|[.!?]\s+)(?-i:What)\s+(?:\w+\s+){1,8}?(?:is|was|are|were)\s+"
     r"(?!(?:this|the following)\b)(?=[^.!?]*[.!])",
     "pseudo-cleft (\"What X needs is Y\")"),
    # --- Advisory arms of the 2026-08-28 survey -------------------------------
    # Same source as the P1 block above. These are pointer and cadence shapes: a
    # writer can mean every one of them, so they are prompts for judgement.

    # The whole/entire twin of the "is the point" pointer above. The
    # noun list is the guard — without it "the entire team is exhausted" fires.
    (r"(?:\b(?:is|was|are|were)|['’]s)\s+the\s+(?:whole|entire)\s+"
     r"(?:point|game|thing|idea|trick|pitch|story|deal|argument|premise|joke|"
     r"business model|exercise|problem)\b|"
     r"\bthe\s+(?:whole|entire)\s+"
     r"(?:point|game|thing|idea|trick|pitch|story|deal|argument|premise|joke|"
     r"business model|exercise|problem)"
     r"(?:\s+[\w'’-]+){0,4}?\s+(?:is|was|are|were)\b|"
     r"\bhere(?:['’]s|\s+is)\s+the\s+(?:whole|entire)\s+"
     r"(?:point|game|thing|idea|trick|pitch|story|deal|argument|premise|joke|"
     r"business model|exercise|problem)\b",
     "\"is the whole/entire X\" pointer"),
    # Gesturing at a favoured detail instead of stating it. "the part that
    # matters" belongs to the "the X that matters" pointer and is not repeated.
    (r"\b(?:that|this|it)(?:['’]s|\s+(?:is|was))\s+the part\b|"
     r"\bthe part that (?:makes|made|gets|got|keeps|kept)\s+(?:me|you|us|it)\b|"
     r"\bmy favou?rite part of\b",
     "\"that's the part\" pointer"),
    # The narrowing superlative reveal: "the only marketing I trust".
    (r"\bthe only\s+[\w'’-]+(?:\s+[\w'’-]+){0,2}?\s+"
     r"(?:I|you|we|it|he|she|they)\s+"
     r"(?:trust|need|needs|care|want|wants|use|uses|believe)\b|"
     r"\bthe only\s+[\w'’-]+\s+that\s+(?:matters|counts|works|survives)\b",
     "\"the only X I trust\" superlative"),
    # The casual-revelation opener, usually bolted to a tidy conclusion.
    (r"(?:^|[.!?–—]\s+)turns out\b|\bit turns out that\b",
     "\"turns out\" revelation opener"),
    # Dev-blog boilerplate for simplicity. Advisory rather than P1 because
    # "batteries included" and "sane defaults" are established terms of art in
    # Python and CLI documentation, where they are the accurate word.
    (r"\b(?:hold|holds|held|fit|fits)\s+(?:it\s+)?in your head\b|"
     r"\bbatteries[-\s]included\b|\bit just works\b|"
     r"\bzero[-\s]config(?:uration)?\b|\bsane defaults\b",
     "dev-blog simplicity boilerplate"),
    # The obituary headline and its sequel. "X is dead" fires only as a short
    # complete sentence, because the mid-sentence form is usually literal.
    (r"(?:^|[.!?]\s+)[^.!?\n]{2,40}\s(?:is|are)\s+dead\s*[.!?]|"
     r"\blong live\s+\w",
     "\"X is dead\" obituary headline"),
    # Affirming that something is real instead of showing that it is. Only the
    # coordinated form fires, which keeps "real estate"/"real time" out without
    # a carve-out list.
    (r"\b(?:is|are|was|were)\s+real,\s+(?:and|but|not)\b|"
     r"\b(?:is|are|was|were)\s+real\s+and\s+(?:it|that|this)\b",
     "\"is real, and …\" affirmation"),
    # Retroactively assigning significance to something already described.
    (r"\b(?:that|this)(?:['’]s|\s+(?:is|was))\s+why\b"
     r"[^.!?\n]{0,80}?\b(?:matter(?:s|ed)?|count(?:s|ed))\b",
     "\"that's why X mattered\" coda"),
    # A clause that lands on a bare negated auxiliary for the reversal: "The tool
    # died; the data didn't." Narrowed to the negated form — the source tool
    # also matches un-negated auxiliaries, which is most of ordinary English.
    (r"[;,]\s+[^.;:!?\n]{2,50}\s"
     r"(?:did|does|do|was|were|is|are|has|have|had|can|could|would|will)"
     r"\s?n['’]t\s*[.;]|"
     r"\b(?:maybe|perhaps)\s+\w+[^.!?\n]{0,40}\s"
     r"(?:would|could|might|should|did|had|was|is)\s?n['’]t\s+(?:have\s*)?\.",
     "stranded auxiliary contrast"),
    # A participle clause bolted to a sentence end to supply significance the
    # sentence did not earn: "Revenue doubled, highlighting the strength of the
    # channel." Two guards: the participle must take a definite or wh- object
    # (an indefinite one usually names a real cause — "reflecting a weaker
    # pound"), and ordinary result clauses ("the wall collapsed, killing three
    # people") never reach the verb list. Advisory rather than P1 all the
    # same, because the same shape carries real analysis often enough that a
    # gate-failing version would cost more than it caught. "showcasing" and
    # "underscoring" are omitted: both are tier-1 words flagged on sight.
    (r",\s+(?:highlighting|emphasising|emphasizing|reflecting|demonstrating|"
     r"illustrating|signalling|signaling|solidifying|cementing|reinforcing|"
     r"underlining)\s+"
     r"(?:its|his|her|their|our|the|how|that|what|why|both)\b",
     "participle sentence tail (\"…, highlighting the …\")"),
    # Significance asserted rather than shown, from Wikipedia's "Signs of AI
    # writing" (2026-08-28). Advisory, and each arm is guarded against its
    # ordinary twin: "turning point" needs the intensifier, because "the 1944
    # Act was a turning point for secondary education" is how historians
    # write; "set the stage" must be active and forward-looking, so "the stage
    # for the inquiry was set by the earlier review" does not fire; and
    # "indelible" must be adjacent to "mark", leaving the literal sense ("the
    # mark on the sample was indelible under UV light") alone.
    (r"\b(?:sets?|setting|set)\s+the\s+stage\s+for\b|"
     # "pivotal" is omitted: it is a tier-1 word and already flags on sight.
     r"\ba\s+(?:key|major|critical|defining|significant)\s+"
     r"turning\s+point\b|"
     r"\b(?:left|leaving|leaves)\s+an?\s+indelible\s+mark\b|"
     r"\bcement(?:s|ed|ing)?\s+(?:its|his|her|their|the)\s+"
     r"(?:place|legacy|status|position|reputation)\b|"
     r"\b(?:its|his|her|their)\s+enduring\s+legacy\b",
     "significance inflation"),
    # Sentence-initial "Additionally," — the stock additive connective. P2,
    # not tier 1 alongside "moreover" and "furthermore": one use is ordinary
    # ("Additionally, the sample was small"), and the mid-sentence adverb
    # ("the costs were additionally borne by the trust") is not this at all.
    # The inconsistency with those two tier-1 entries is recorded in
    # MAINTENANCE.md section 8 rather than settled by making this P1.
    (r"(?:^|[.!?]\s+)additionally,", "\"Additionally,\" opener"),
    # --- Graphite "AI tells" study, surveyed 2026-09-17 ------------------------
    # Source: graphite.io/five-percent/research/ai-tells (September 2026), which
    # compared 10,000 articles per model with 10,000 pre-2022 human web
    # articles. Ratios below are that study's, for its web-article register;
    # they do not transfer to academic or legal prose, so every arm is advisory.
    # MAINTENANCE.md section 10 records the four candidates withdrawn. These
    # arms scan text flattened within blocks only (checker._BLOCK_BOUNDED), so
    # a heading, list item or paragraph break ends a match.
    #
    # Uncontracted negated definition: "is not just/simply/merely X; it is a Y"
    # (Gemini 3.1 Pro "is not just a _ it is" 153x; GPT-6 Astra "not simply"
    # 157x). The contracted form is the P1 antithesis above. The second clause
    # must restate X as a noun phrase: a legal test ("it is whether ...") or a
    # consequence ("it operates to exclude ...") does not fire.
    (r"\b(?:is|are)[^\S\n]+not[^\S\n]+(?:just|simply|merely)[^\S\n]+"
     r"[^.!?;:,\u2013\u2014\n]{1,60}"
     r"(?:[,;\u2013\u2014]|[.!?])[^\S\n]*(?:it|this|they)[^\S\n]+(?:is|are)[^\S\n]+(?:an?|the)[^\S\n]",
     "uncontracted negated definition (\"is not simply X; it is a Y\")"),
    # Experiential reframing simile: "feels less like a chore and more like a
    # welcome" (Claude Opus 5 "less like a _ and more like" 105x). Restricted to
    # "feel": "behaves / operates / functions less like X and more like Y" is
    # how lawyers, engineers and critics characterise a mechanism.
    (r"\bf(?:eel|eels|elt|eeling)[^\S\n]+less[^\S\n]+like\b[^.!?\n]{1,80}?"
     r"\band[^\S\n]+more[^\S\n]+like\b",
     "\"feels less like X and more like Y\" reframing"),
    # Bare importance flag (GPT-6 Astra "matters because" 357x; Claude Opus 5
    # 132x). Only a bare pronoun subject, so "This setting matters because" and
    # "The delay matters because" name what matters; suppressed when the
    # sentence carries a number or citation.
    # Widened 2026-10-23 (Graphite, Opus 5.5 update: "this matters" 116x,
    # "why _ matters" 92x) to the headline form "Why governance matters" and
    # "here's why <noun phrase> matters". The headline arm needs a heading or
    # sentence start (a heading or list marker may precede it) and refuses a
    # question ("Why does the order matter?"), a subject clause ("Why timing
    # matters is the subject of Part III", "Why consent matters to the
    # analysis is disputed") and the noun ("Why procedural matters now
    # dominate the docket"). Guards widened after adversarial review.
    (r"(?:^|[.!?:][^\S\n]+)(?:this|that|it)[^\S\n]+matters[^\S\n]+because\b"
     r"|\bhere(?:['\u2019]?s|[^\S\n]+is)[^\S\n]+why[^\S\n]+"
     r"(?:[\w'\u2019-]+[^\S\n]+){1,4}?matters"
     r"(?:[^\S\n]+(?:to|for)[^\S\n]+[^.!?:\n]{1,40}?)?[^\S\n]*[:.!]"
     r"|\bwhy[^\S\n]+does[^\S\n]+(?:this|that|it)[^\S\n]+matter\?"
     r"|(?:^|[.!?:][^\S\n]+)(?:(?:#{1,6}|[-*+]|\d+[.)])[^\S\n]+)?why[^\S\n]+"
     r"(?!(?:does|do|did|is|are|was|were|should|would|could|it|this|that)\b)"
     r"(?:[\w'\u2019-]+[^\S\n]+){1,4}?matters?"
     r"(?=[^\S\n]*(?:[.:!]|\n|$)|[^\S\n]+(?:for|to|more|most)\b)"
     r"(?![^.!?:\n]{0,80}?\b(?:is|are|was|were|remains?|remained)\b)",
     "bare importance flag (\"This matters because\")"),
    # "X is more than a Y; it is a Z" (Graphite, Opus 5.5 update: "is more
    # than a _ it" 98x against pre-2022 human articles). The sibling of the
    # negated definition above, and guarded the same way: the second clause
    # must restate the subject as a noun phrase, so "it is reached by bus" or
    # "it ran to eleven days" does not fire. Quantity nouns are refused ("more
    # than a mile", "more than a century old"), and a number or citation in the
    # sentence suppresses it, which keeps a sourced legal recharacterisation
    # silent. Advisory: "The duty is more than a courtesy; it is a statutory
    # obligation" is a writer's choice, at the same accepted cost as the
    # negated definition. Added 2026-10-23; see MAINTENANCE.md section 12.
    (r"\b(?:is|are|was|were)[^\S\n]+more[^\S\n]+than[^\S\n]+an?[^\S\n]+"
     r"(?!(?:mile|kilometre|kilometer|metre|meter|yard|foot|inch|acre|hectare|"
     r"litre|liter|gallon|pint|gram|kilo|kilogram|tonne|ton|pound|penny|euro|"
     r"dollar|second|minute|hour|day|week|fortnight|month|year|decade|century|"
     r"third|half|quarter|fifth|tenth|dozen|hundred|thousand|million|billion|"
     r"percent|fraction|handful|little|bit|few)s?\b)"
     r"[a-z][\w-]*(?:[^\S\n]+(?:of[^\S\n]+)?[a-z][\w-]*){0,3}?"
     # Across a full stop only "It"/"This" restates the subject; "They are a
     # majority now" after "The vote was more than a gesture." does not.
     r"(?:[^\S\n]*[,;\u2013\u2014][^\S\n]*(?:it|this|they)"
     r"|[^\S\n]*[.!?][^\S\n]*(?:it|this))"
     r"(?:[^\S\n]+(?:is|are|was|were)|['\u2019](?:s|re))[^\S\n]+(?:an?|the)[^\S\n]",
     "\"is more than a X; it is a Y\" reframing"),
    # "adds another layer of complexity/meaning/nuance" (Graphite, Opus 5.5
    # update: "adds another layer" 27x). Only the abstract objects fire, so a
    # literal layer (insulation, varnish), a security layer ("defence in depth
    # adds another layer of protection") and a regulatory one ("another layer of
    # reporting") are left alone. Added 2026-10-23.
    (r"\badd(?:s|ed|ing)?[^\S\n]+(?:yet[^\S\n]+)?(?:another|an[^\S\n]+extra|"
     r"a[^\S\n]+(?:new|further|deeper|richer))[^\S\n]+layers?[^\S\n]+of[^\S\n]+"
     # "interest" is absent: "adds an extra layer of interest on late
     # payments" is finance.
     r"(?:\w+[^\S\n]+)?(?:complexity|nuance|meaning|depth|richness|intrigue|"
     r"significance|mystery|texture|emotion|authenticity|"
     r"sophistication|charm|excitement|fun|poignancy|resonance)\b",
     "\"adds another layer of\" abstraction"),
    # A colon opening onto three or more comma-separated items — the commonest
    # shape LLM prose uses to sound concrete. Noisy in documentation, where a
    # colon into a list is the right punctuation, so advisory only.
    (r":\s+[^.!?;:\n]{2,40},\s+[^.!?;:\n]{2,40},\s+(?:and\s+|or\s+)?"
     r"[^.!?;:\n]{2,40}(?=[.!?\n])",
     "colon into a triple"),
    # --- Ruling set v1, 2026-11-04 (MAINTENANCE.md section 13) -----------------
    # One editor ruled 82 sentences blind to the checker. The four shapes
    # below were ruled tells and the checker caught none of them for the right
    # reason. All advisory: one editor's rulings are not P1 evidence, and each
    # shape has a plain use somewhere in British prose.
    #
    # A physical object or place given speech or memory: "the soil remembers",
    # "the bones tell a story", "the ground has talked back". The line is the
    # verb: showing and recording verbs on evidence are conventional ("the
    # pottery shows", "the inscription records") and are absent by design.
    # The determiner and adjectives must be lower case, so proper names ("the
    # Rolling Stones say") stay silent; passive and reduced-relative uses ("the
    # land said to be cursed", "the stones remembered as the oldest") are
    # excluded by the lookahead.
    (r"(?:\b(?:the|these|those|this|that|its|their|our|his|her)\s+"
     r"(?:(?-i:[a-z][\w-]*)\s+){0,2}"
     r"(?-i:ground|soil|earth|land|landscape|hills?|mountains?|valleys?|"
     r"stones?|rocks?|bones|skeletons?|skulls?|walls|ruins|remains|trowels?|"
     r"spades?|dust|sand|sherds|potsherds|shards|pots|pottery|artefacts?|"
     r"artifacts?|finds|layers|strata|mounds?|graves|tombs?)"
     r"|(?:^|[.!?]\s+)(?-i:Hills|Mountains|Stones|Rocks|Bones|Walls|Ruins|"
     r"Graves|Tombs|Skulls|Skeletons))\s+"
     r"(?:(?:still|themselves|itself|alone|never|always|often|rarely|now|"
     r"has|have|had)\s+)?"
     r"(?:says?|said|speaks?|spoke(?:n)?|tells?|told|talks?|talked|whispers?|"
     r"whispered|remembers?|remembered|recalls?|recalled|answers?|answered|"
     r"testif(?:y|ies|ied)|sings?|sang|insists?|insisted|knows?|knew|"
     r"cries|cried|shouts?|shouted|murmurs?|murmured)\b"
     r"(?!\s+(?:to\s+(?:be|have)|as|for|by|apart)\b)",
     "object that speaks (\"the soil remembers\")"),
    # A second clause that repeats the first clause's subject as "it": "the
    # theory is influential, and it has critics", "there is a slab, and it is
    # enormous". The edit is a shared verb ("passed and now goes"), an
    # appositive ("a phenomenon that frames"), or a new sentence. Dummy "it" is
    # excluded: extraposition ("it is unclear whether", "it is likely that"),
    # clefts ("it was not until"), weather and time ("it was raining", "it was
    # late"), and "it took/takes". The checker also skips a sentence whose
    # first clause has a personal subject ("We wrote to the council, and it
    # replied"), where "it" cannot be the same subject.
    (r",\s+and\s+it\s+"
     r"(?!(?:is|was|seems|seemed|appears|appeared|remains|remained|becomes|became)"
     r"\s+(?:not\s+)?(?:\w+\s+)?(?:that|whether|why|how|if|to|until|when|who|what)\b)"
     r"(?!(?:is|was)\s+(?:still\s+)?(?:raining|snowing|late|early|dark|light|"
     r"cold|hot|time|midnight|noon|dawn|dusk)\b)"
     r"(?!(?:rained|snowed|takes|took|will\s+take|would\s+take)\b)"
     r"(?:\w+n['’]t\s+|(?:also|now|still|then|soon|never|later|quickly|"
     r"rarely|often)\s+)?[a-z]+\b",
     "\", and it\" repeated subject"),
    # Ideas given rivalry or a shared physical space: "two theories compete",
    # "rival explanations vie", "the tradition and the critical reading share a
    # place". Name who holds the ideas instead. "Competing" as an adjective,
    # "agree", "share an assumption" and "frame" are ordinary and absent;
    # "models" is absent because products compete.
    (r"\b(?:answers|theor(?:y|ies)|explanations?|ideas?|views|accounts|"
     r"readings?|interpretations?|hypothes[ie]s|narratives?|traditions?)\s+"
     r"(?:(?:still|now|often|also|both|all)\s+)?"
     r"(?:compete[sd]?|vie[sd]?|vying|jostle[sd]?|battle[sd]?|fights?|fought|"
     r"wrestle[sd]?|"
     r"share[sd]?\s+(?:a|the)\s+(?:place|stage|space|room|ground|field))\b",
     "ideas that compete (\"two theories compete\")"),
    # A correction split into short sentences: "It is not. It is a petition.",
    # "This is not a funding problem. It is a leadership problem.", "Not
    # exactly. It was a strike." The same contrast in one sentence ("not cheap,
    # but quick") or across a semicolon was ruled fine. Subjects are pronouns
    # only, so a factual pair with a noun subject ("The ruling was not
    # unanimous. The vote was five to two.") stays silent.
    (r"(?:^|[.!?]\s+)(?:"
     r"(?:It|He|She|They|This|That)\s+(?:is|was|are|were)\s+not\b[^.!?;:]{0,50}"
     r"[.!?]\s+(?:It|He|She|They|This|That)\s+(?:is|was|are|were)\b"
     r"|(?:It|He|She|They|This|That|We|I)\s+(?:did|does|do|is|was|are|were|has|"
     r"had|have|can|could|would|will)\s?(?:not|n['’]t)[.!?]\s+"
     r"(?:It|He|She|They|This|That|We|I)\s+\w+"
     r"|Not\s+(?:exactly|quite|really|so|at\s+all|any\s+more)[.!?]\s+"
     r"(?:It|He|She|They|This|That|We|I)\s+\w+)",
     "split reversal (\"It is not. It is Y.\")"),
    # From the declauding comparison, 2026-11-11 (MAINTENANCE.md section 14;
    # fixtures in tests/adversarial_corpus.py, DECLAUDING_2026_11).
    #
    # A chatbot's closing offer to do more: "Would you like me to expand on
    # any of these points?", "Should I continue?". P1, because it is residue of
    # a chat turn rather than a style choice, but only with a generic object
    # ("any of these", "this", "more detail"): "Would you like me to expand on
    # the budget section?" and "Let me know if you'd like me to continue as
    # treasurer" are ordinary email between colleagues. "Here is an overview
    # of" was withdrawn: it opens ordinary briefing notes.
    (r"(?:\b(?:would|do)\s+you\s+(?:like|want)\s+me\s+to|\bwant\s+me\s+to|"
     r"\blet\s+me\s+know\s+if\s+you(?:['’]d|\s+would)\s+like\s+me\s+to)\s+"
     r"(?:(?:expand|elaborate)(?:\s+(?:on|upon))?\s+"
     r"(?:any\s+of\s+(?:these|those|them|the\s+above)|this|these|that|it|them|"
     r"any\s+(?:section|point|part|area|step|idea)s?|"
     r"(?:a|any)\s+(?:specific|particular)\s+\w+|further)\b"
     r"|(?:expand|elaborate)\s*[?.]"
     r"|(?:go|dive|delve)\s+(?:deeper|further|into\s+(?:more|further)\s+detail)\b"
     r"|break\s+(?:this|it|these|them|that)\s+down\b"
     r"|(?:give|provide|share|show)\s+(?:you\s+)?(?:more|some|a\s+few|further|"
     r"additional)\s+(?:examples|detail|details|information)\b"
     r"|flesh\s+(?:this|it|these|them)\s+out\b"
     r"|continue\s*[?.])"
     r"|(?:^|[.!?]\s+)(?:should|shall)\s+I\s+(?:continue|go\s+on|keep\s+going)\s*\?",
     "chatbot follow-up offer (\"Would you like me to expand…\")"),
    # A heading that withholds or grades its section: "What the cache is
    # actually for", "The real problem". Statement headings ("Funding is not
    # keeping pace") are good practice in reports, and a heading that is a
    # real question ends in "?", so neither is matched. "Real-terms" and
    # "actual and budgeted spend" are finance vocabulary and do not match.
    (r"^#{1,6}[ \t]+(?![^\n]*\?[ \t]*$)[^\n]*?"
     r"\b(?:actually|really|the[ \t]+(?:real|actual)[ \t]+(?:question|problem|issue|"
     r"point|reason|answer|story|test|lesson|culprit|cause|fix))\b[^\n]*$",
     "coy heading (\"What X is actually for\")"),
    # A list label that the item repeats: "- **Speed:** The speed is
    # better", "- Performance: Performance has been enhanced". The outline is
    # showing through; keep the label or the sentence. A label followed by a
    # value ("**Cost:** £4,200") is fine. The label's whole first word is
    # captured ("\b"), so "**Tiered vocabulary:** Tier-1 words…" does not
    # match by backtracking to "Tier"; a possessive ("- Monday: Monday's
    # session…") does not match either. An unbolded label needs its colon.
    # "a"/"an" are not allowed before the repeat: "- **Colon into a triple:**
    # a colon opening onto three items" is a glossary definition.
    (r"^[ \t]*[-*+][ \t]+"
     r"(?:\*\*([A-Za-z]{3,})\b[^*\n]{0,44}\*\*[ \t]*:?|([A-Za-z]{3,})\b[^:*\n]{0,40}:)"
     r"[ \t]+(?:(?:the|our|its|their)[ \t]+)?(?:\1|\2)(?:s|es)?\b(?!['’])",
     "list label restated by its item"),
]

# The three constructions cluster: a single sentence often carries two at once
# ("A label with no provision attached is the failure to avoid… it is worth
# something only when something waits at the other end of it" is inversion
# followed immediately by a bare-pronoun clause). Scoring per sentence catches
# the worst passages more reliably than three independent counters, so
# checker.scan_sentence_clusters raises any sentence carrying two distinct
# families to P1 — including the antithesis shapes, which are left at their
# existing severity on their own.
SENTENCE_CLUSTER_FAMILIES = {
    "abstract subject, volitional verb (\"the report wants\")": "abstract-noun-as-actor",
    "abstract subject, physical verb (\"strategy reaches 37% of branches\")": "abstract-noun-as-actor",
    "abstraction as agent (\"the difference decides\")": "abstract-noun-as-actor",
    "abstractions \"meet\" (\"ambition meets reality\")": "abstract-noun-as-actor",
    "trailing demonstrative summary (\"…, and that is the constraint\")": "bare-pronoun-reference",
    "clausal \", which\" reference": "bare-pronoun-reference",
    "definition-last inversion (\"A label … is the failure to avoid\")": "definition-last",
    "pseudo-cleft (\"What X needs is Y\")": "definition-last",
    "antithesis (\"it's not X — it's Y\")": "definition-last",
    "antithesis (\"this isn't about X, it's about Y\")": "definition-last",
    "antithesis (\"isn't just X — it's Y\")": "definition-last",
}

# Latinate / nominalised word endings — "expansion" for "expand". Orwell's
# "pretentious diction": dressing up simple statements with grander words,
# and the habit The Economist's July 2026 study found LLMs share ("more Latinate
# suffixes crop up in their writing than in human texts"). Measured as a rate,
# not a word list, because the specific vocabulary keeps moving — the same
# measure catches "methodology" and "reindustrialisation" without naming them.
# The 4-character stem floor keeps short native words out (nation, moment).
LATINATE_SUFFIX = re.compile(
    r"\w{4,}(?:tion|sion|ment|ity|ities|ance|ence|ism|isation|ization|ivity|ality)s?$",
    re.I)

# --- Processing-cost measures (metrics only; no finding uses them yet) -------
# Clark, Martin & Mahowald, "Why is AI-generated language so hard to
# understand?", arXiv:2610.29162 (21 October 2026; data collected September
# 2026 from Claude Sonnet 5, Opus 5, Opus 5.5 and Fable 5, GPT-5.6 Luna, Terra
# and Sol, GLM-5 and Kimi K2.5). Against human text and round-trip paraphrases,
# frontier models overuse reduced object relatives ("the papercut people
# feel"), stacked nouns, nouns used as verbs and inanimate subjects with verbs
# that want a living one. The paper measures these with a dependency parser and
# a classifier. The patterns below are stdlib surface proxies: rough, biased
# towards undercounting, and exposed in metrics() so they can be calibrated on
# human text in the target register before any threshold is set. MAINTENANCE.md
# section 11 records why nothing flags on them.

# Function words, for lexical density (content words / all words). Shan, Lee &
# Hao, arXiv:2608.27855 (EMNLP 2026), find lower lexical density is the main
# trace model *editing* leaves on human text, unlike generation.
FUNCTION_WORDS = frozenset("""
a about above after again against all am an and any are as at be because been
before being below between both but by can could did do does doing down during
each few for from further had has have having he her here hers herself him
himself his how i if in into is it its itself just me might more most must my
myself no nor not now of off on once only or other ought our ours ourselves out
over own same shall she should so some such than that the their theirs them
themselves then there these they this those through to too under until up upon
very was we were what when where which while who whom whose why will with would
you your yours yourself yourselves also however although though yet whether
may cannot can't don't doesn't didn't isn't aren't wasn't weren't won't
wouldn't shouldn't couldn't it's i'm you're we're they're that's there's
""".split())

# A relative clause on a determiner + noun with a pronoun subject, with and
# without the relativizer: "the book that she wrote" against "the book she
# wrote". Their ratio is the reduced-relative share. Irregular pasts are listed
# because "-ed" cannot find them; anything missed lowers both counts alike only
# for the "that" arm, so the share is an underestimate.
_REL_HEAD = r"\b(?:the|a|an|every|each|any|this|that|one)\s+[a-z]{3,}\s+"
_REL_SUBJ = r"(?:i|you|we|they|he|she|people|someone|nobody|everyone)\s+"
_REL_VERB = (r"(?:['’](?:d|ve|ll)\s+|never\s+|always\s+|just\s+|already\s+|"
             r"actually\s+|(?:can|could|would|will|should|might|must|did|do|"
             r"does|had|have)\s+)?"
             r"(?:[a-z]+ed|wrote|made|said|got|took|saw|knew|found|gave|told|"
             r"felt|left|kept|built|brought|bought|thought|meant|put|read|ran|"
             r"chose|feel|need|want|use|see|know|like|hate|love|hear|trust|"
             r"care|mean|get|make|take|give|keep|find|pick|write|read|ask)\b")
RELATIVE_THAT = re.compile(_REL_HEAD + r"(?:that|which|whom)\s+" + _REL_SUBJ + _REL_VERB, re.I)
RELATIVE_BARE = re.compile(_REL_HEAD + _REL_SUBJ + _REL_VERB, re.I)

# A hyphenated modifier heading two further content words that close a noun
# phrase: "class-time shutdown requirement", "reader-patience budget". A
# proxy for the paper's stacked nouns (three or more nouns in a modifier
# chain), which this file cannot see without part-of-speech tags.
HYPHEN_STACK = re.compile(
    r"(?<![\w-])[a-z]+(?:-[a-z]+)+\s+(?!(?:and|or|but|the|a|an|of|to|in|on|for|with|is|"
    r"are|was|were|be|been|that|which|who|it|as|at|by|from)\b)[a-z]{3,}(?<!ly)"
    r"\s+(?!(?:and|or|but|the|a|an|of|to|in|on|for|with|is|are|was|were|be|"
    r"been|that|which|who|it|as|at|by|from)\b)[a-z]{3,}(?<!ly)(?<!ing)(?<!ed)\b")

# An inanimate subject with a verb that wants a living one: code and document
# nouns, discourse abstractions and bare "it/this", with mental, volitional or
# ingestive verbs. MAINTENANCE.md section 12 records why this is not a rule:
# "inflation eats into wages", "the tax bites" and "the compiler knows the
# type" are ordinary English. As a rate it can still be compared across texts.
ANIMATE_VERB_INANIMATE_SUBJECT = re.compile(
    r"\b(?:(?:the|this|that|its|their|a|an)\s+(?:\w+\s+){0,2}"
    r"(?:function|method|parser|docstring|test|check|fallback|branch|script|"
    r"regex|helper|wrapper|handler|loop|module|config|schema|query|code|"
    r"conversation|argument|question|asymmetry|difference|policy|report|"
    r"document|essay|worksheet|plan|rule|objection|framework|approach|system|"
    r"model|data|evidence|strategy|song|chaos)"
    r"|(?:^|[.!?;]\s+)(?:it|this))\s+"
    r"(?:(?:is|was)\s+)?(?:eats|eating|ate|swallows|swallowed|bites|bit|chews|"
    r"forgets|forgot|promises|promised|hopes|hoped|wants|wanted|knows|knew|"
    r"misunderstands|misunderstood|insists|insisted|refuses|refused|expects|"
    r"expected|cares|worries|worried|pretends|pretended|thinks|thought|"
    r"believes|believed|asks|asked|decides|decided)\b",
    re.I | re.M)

US_SPELLINGS = [
    r"\borganiz", r"\bcolor\b", r"\bcolors\b", r"\bbehavior", r"\bfavor\b",
    r"\bcenter\b", r"\bcenters\b", r"\banaly[z]", r"\bdefense\b", r"\bprogram\b",
    r"\bfulfill\b", r"\bmath\b",
]
