"""Default AI-writing-tell ruleset.

Every entry is a regex (case-insensitive) plus a short label. Organised into
the same shape a Profile can override:

- MECHANICAL: near-zero-false-positive fingerprints (chat-tool leakage,
  cutoff disclaimers, unfilled placeholders, unsourced attribution). Flagged
  regardless of author, always P0.
- TIER1: words that are fine in isolation but disproportionately common in
  LLM output. Flagged on sight by default (P1); a Profile may move any of
  these to `soft` (rate-gated) or `allow` (never flagged) if the author is
  verified to use them.
- TIER2: legitimate words individually; flagged only when 2+ distinct TIER2
  words land in the same paragraph (P1).
- TIER3_WORDS / TIER3_PHRASES: normal vocabulary, flagged only by density —
  TIER3_WORDS at >=3% of total words, TIER3_PHRASES when the same phrase
  recurs 2+ times or 3+ distinct phrases appear across the piece (P2).
- STRUCTURAL: regex patterns for sentence/paragraph-level AI shapes (P1
  unless noted).
"""

MECHANICAL = [
    (r"\b(i hope this helps|great question!|certainly!|feel free to reach out|"
     r"let me know if you need anything else|as an ai( language model)?)\b",
     "chatbot artifact"),
    (r"\bas of my last (update|training)\b|\bi don'?t have access to real-time\b|"
     r"\bwhile specific details are limited\b",
     "cutoff disclaimer"),
    (r"citeturn\d+search\d+|contentReference\[oaicite:\d+\]|oai_citation|"
     r"\[attached_file:\d+\]|grok_card",
     "chatbot citation-markup leak"),
    (r"utm_source=(chatgpt|copilot|openai|claude)\S*|referrer=grok\.com",
     "AI-tool URL tracking parameter"),
    (r"\[(?:Your|Insert|Add|Enter|Describe|Specify|Choose)[^\]]{0,60}\]|"
     r"\b\d{4}-XX-XX\b",
     "unfilled placeholder"),
    # Suppression (any digit, URL, "et al", parenthetical cite, or backtick in
    # the same sentence) lives in checker.has_concrete_evidence, not here.
    (r"\b(experts (believe|agree)|studies show|research suggests|"
     r"research indicates|industry leaders agree)\b",
     "vague attribution (no source in-sentence)"),
    (r"\b(let'?s think step by step|breaking this down|to approach this systematically|"
     r"here'?s my thought process|working through this logically)\b",
     "reasoning-chain artifact"),
    (r"\byou'?re absolutely right\b|\bthat'?s an excellent (point|question)\b|"
     r"\bwhat a great question\b",
     "sycophantic chatbot artifact"),
    (r"Co-Authored-By:\s*(Claude|ChatGPT|GPT|Copilot|Cursor|Gemini)|"
     r"Generated with \[?(Claude Code|ChatGPT|Copilot)|🤖 Generated with",
     "AI-tool attribution leak"),
    # Speculative gap-filling around an unknown subject — suppressed in the
    # checker when concrete evidence (digit, URL, citation) shares the sentence.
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
    (r"\bleverag(e|es|ed|ing)\b", "leverage"),
    (r"\bpivotal\b", "pivotal"),
    (r"\bunderscore[sd]?\b", "underscore"),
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
    # Claude-signature metaphor ("load-bearing assumption/claim/test/invariant").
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
]

TIER3_WORDS = [
    r"\bsignificant(ly)?\b", r"\binnovat\w+\b", r"\beffective(ly)?\b",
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
]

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
    (r"\bit'?s important to note\b", "\"it's important to note\""),
    (r"\bin conclusion\b|\bto summarize\b|\bin summary\b", "\"in conclusion\" wrap-up"),
    (r"\bat the end of the day\b", "\"at the end of the day\""),
    (r"\bwhen it comes to\b", "\"when it comes to\""),
    (r"\bthat (being )?said\b", "\"that said\""),
    (r"\bplays?\s+an?\s+(vital|key|crucial|pivotal|significant)\s+role\b", "\"plays a … role\""),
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
    (r"(?:\bnot (a|an|the|just|because)\b[^.?!\n]{1,40}[.?!]\s+){2,}",
     "negative-listing run (\"Not X. Not Y.\")"),
    (r"(?:\bno \w[^.?!,\n]{0,30}\.\s+){2,}",
     "tailing-negation run (\"No X. No Y.\")"),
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
    # Self-qualifying "honest": labelling your own caveat/claim as honest instead
    # of just being it. Extends the faux-candor family. The "the honest X" arm
    # excludes the "…is/was" form (already caught by the faux-candor framing rule
    # above) so the two don't double-flag "the honest answer is …".
    (r"\bthe honest (?:caveat|truth|answer|version)\b(?!\s+(?:is|was)\b)|"
     r"\bto be honest\b|\bin all honesty\b|\bif I'?m honest\b|"
     r"(?:^|[.!?]\s+)honestly,|"
     r"\bis honest about (?:that|this|it)\b",
     "self-qualifying \"honest\" (announced candor)"),
    # Meta-rhetorical "precision/naming" announcements — narrating the making of
    # the argument ("it is worth being precise", "worth naming") rather than
    # making it. "let me be clear" is already caught by the throat-clearing rule,
    # so only "precise" is added here to avoid a double flag.
    (r"\bit is worth being precise\b|\bworth being precise about\b|"
     r"\bto be precise\b|\bit is worth naming\b|"
     r"\bwhich is why it is worth naming\b|\bit bears (?:saying|noting)\b|"
     r"\blet me be precise\b",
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
     r"(?:decides?|decided|dictates?|dictated|insists?|refuses?|chooses?|chose|"
     r"knows?|knew|cares?|prefers?|wants?)\b"
     r"|\b(?:the|this|that|such a|a|an) (?:\w+ ){0,2}"
     r"(?:difference|differences|distinction|distinctions|gap|gaps|contrast|"
     r"asymmetry|mismatch|divide|split|tension|question|answer|point|choice|"
     r"framing|wording|label|logic|definition|category|comparison|analogy|"
     r"ordering|sequence|shape|structure) "
     r"(?:determines?|determined|settles?|settled|governs?|drives?|shapes?|"
     r"tells (?:you|us)|decides?|dictates?) "
     r"(?:what|how|whether|which|where|when|who) to \w+",
     "abstraction as agent (\"the difference decides\")"),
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
    (r"\bis the point\b(?=\s*[.!?]|\s*$)",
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
    # abstraction as the object ("almost every child meets running, jumping and
    # throwing at school", "pupils meet ambiguity early"). Overused, not wrong —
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
    (r"\bthe (honest|hard|real|necessary|key|whole|central|difficult) concession\b",
     "concession framing"),
    # A run of three+ abstract infinitives ("the ability to hold …, to tell …,
    # and to keep …") — a nominalized triad with nothing concrete in it.
    (r"\bto \w+\b[^,.?!]{2,60}, to \w+\b[^,.?!]{2,60},?\s*(?:and )?to \w+",
     "abstract infinitive triad (\"the ability to A, to B, to C\")"),
]

US_SPELLINGS = [
    r"\borganiz", r"\bcolor\b", r"\bcolors\b", r"\bbehavior", r"\bfavor\b",
    r"\bcenter\b", r"\bcenters\b", r"\banaly[z]", r"\bdefense\b", r"\bprogram\b",
    r"\bfulfill\b", r"\bmath\b",
]
