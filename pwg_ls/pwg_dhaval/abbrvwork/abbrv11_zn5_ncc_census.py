#!/usr/bin/env python3
# coding=utf-8
"""ZN5 census: gold-seed irreducible misses vs NCC (agent-side, MG rules).

Uprava GTD ``ZN5`` (minted 16-12-2026): census the matcher gold seed's
198 irreducible miss forms (population 4,174 forms / 15,396 instances,
frozen corpus) against the New Catalogus Catalogorum via the
SanskritLexicography works_catalogue crosswalk assets
(``HeadwordLists/works_catalogue/ncc.jsonl``), sized for the
prose-cited-works-lacking-siglum class (seed S593 ``VIṢNU'S DHARMAŚ``),
and draft the new-code + alias triage list (H8894 pattern) for MG ruling.
This script adds NO bibliography rows and NO aliases: it measures and
drafts only. MG rules every addition.

Two layers, kept separate on purpose:

- **Mechanical NCC match** (this script): each form's tokens are keyed
  the same way the crosswalk keys NCC headwords (IAST -> SLP1 ->
  ``slp1_simplify``; cf. ``parse_ncc.match_key_for``) and matched
  against ``ncc.jsonl`` ``match_key`` values in tiers:
  ``exact`` > ``prefix_unique`` > ``prefix_ambig`` (token key is a
  prefix of >=2 distinct NCC keys) > ``revprefix`` (an NCC key is a
  proper prefix of the token key) > ``none``. Hits are cited as
  ``ncc_id:iast`` (e.g. ``12_3_a_45:Golādhyāya``). A hit is a
  *registration* signal only: NCC headwords collide across persons and
  works (author-name entries included), so the tier never by itself
  identifies the cited work.
- **Agent shape adjudication** (the ``CLASS`` table below, agent-side
  draft for MG ruling — NOT MG labels, unlike the gold seed itself):
  ``prose_work`` (form denotes one work lacking a print siglum),
  ``coded_variant`` (fuller/typo spelling of an existing pwgbib14 code;
  the code is named in the note), ``composite`` (work/author bound
  inside another citation: ``in/im/bei/nach/zu``, ``Schol./Comm. zu``,
  manuscript-catalogue containers, enumerations), ``author_only``
  (bare person, VYĀḌI pattern: no bibliography row to add), ``fragment``
  (markup defect / anaphora / unresolved abbrev; no referent in the
  form alone). Triage buckets map 1:1 onto the draft-list sections.

Sizing: the seed's miss stratum sampled 200 of 4,174 forms; 199 were
judged (1 recoverable S014, 1 unsure S041 excluded), 198 of them
irreducible. Class form-rates over the 199 judged misses extrapolate
to the 4,174-form miss population with Wilson 95% intervals; instance
estimates scale the class's sample instances by 4,174/200 (the
stratum's form-sampling fraction). Denominators are stated everywhere.

Usage::

    python3 abbrv11_zn5_ncc_census.py [--ncc PATH] [--adjudicated PATH]
                                      [--out-tsv PATH] [--out-md PATH]

``--ncc`` defaults to the SanskritLexicography sibling clone's
``HeadwordLists/works_catalogue/ncc.jsonl`` (env ``NCC_JSONL`` wins);
the corpus is a large local data asset, not vendored into PWG.
"""
import argparse
import bisect
import csv
import json
import math
import os
import re
import subprocess
import sys
import unicodedata
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
ADJUDICATED_DEFAULT = os.path.join(HERE, "matcher_seed_2026", "adjudicated.tsv")
BIB_DEFAULT = os.path.join(
    HERE, "..", "..", "pwgbib", "digitization", "pwgbib14_roman.txt")
OUT_TSV_DEFAULT = os.path.join(
    HERE, "matcher_seed_2026", "zn5_ncc_census.tsv")
OUT_MD_DEFAULT = os.path.join(HERE, "abbrv_zn5_ncc_census_2026-12-16.md")

MISS_POP_FORMS = 4174
MISS_POP_INSTANCES = 15396
MISS_SAMPLED = 200
JUDGED_MISSES = 199  # 200 sampled − S041 unsure; S014 recoverable counted

# --- sanskrit-util keying (same pipeline as parse_ncc.match_key_for) ---
_SU = None


def _load_su():
    global _SU
    if _SU is not None:
        return _SU
    cands = [os.environ.get("SANSKRIT_UTIL_PY", "")]
    cands.append(os.path.join(REPO_ROOT, "..", "sanskrit-util", "py"))
    cands.append("/Users/mac/Documents/GitHub/sanskrit-util/py")
    for c in cands:
        if c and os.path.isdir(c) and c not in sys.path:
            sys.path.insert(0, c)
    try:
        import sanskrit_util as su
        _SU = su
    except ImportError:
        _SU = False
    return _SU


_FOLD_TABLE = str.maketrans({
    "ā": "a", "ī": "i", "ū": "u", "ṛ": "r", "ṝ": "r", "ḷ": "l", "ḹ": "l",
    "ṃ": "m", "ṁ": "m", "ṅ": "n", "ñ": "n", "ṇ": "n", "ś": "s", "ṣ": "s",
    "ṭ": "t", "ḍ": "d", "ṁ": "m",
})


def match_key(text):
    """IAST -> crosswalk match_key (SLP1 simplify; fold fallback)."""
    t = unicodedata.normalize("NFC", text).lower()
    t = re.sub(r"['’]s$", "", t)
    su = _load_su()
    if su:
        return su.slp1_simplify(su.to_slp1(t))
    return re.sub(r"[^a-z]", "", t.translate(_FOLD_TABLE))


def tokens_of(form):
    """Content tokens of a form: hyphen parts kept, punct stripped."""
    out, seen = [], set()
    for raw in re.findall(r"[^\s\.,;:()\[\]{}<>\"!?]+", form):
        t = raw.strip("-'.,;:()")
        parts = [t] + [p for p in t.split("-") if len(p) >= 4]
        for p in parts:
            if p and p not in seen:
                seen.add(p)
                out.append(p)
    return out


class NccIndex:
    """match_key -> records, with sorted keys for prefix queries."""

    def __init__(self, path):
        self.by_key = defaultdict(list)
        with open(path, encoding="utf-8") as f:
            for line in f:
                if not line.strip():
                    continue
                rec = json.loads(line)
                self.by_key[rec["match_key"]].append(rec)
        self.keys = sorted(self.by_key)
        self.n_records = sum(len(v) for v in self.by_key.values())

    def prefix_keys(self, key, min_len=5):
        if len(key) < min_len:
            return []
        lo = bisect.bisect_left(self.keys, key)
        hits = []
        i = lo
        while i < len(self.keys) and self.keys[i].startswith(key):
            hits.append(self.keys[i])
            i += 1
        return hits

    def revprefix_key(self, key, min_len=6):
        for length in range(len(key) - 1, min_len - 1, -1):
            if key[:length] in self.by_key:
                return key[:length]
        return None

    def match_form(self, form):
        """Best mechanical tier over the form's tokens.

        Returns (tier, hits, n_prefix_keys) where hits is a list of
        (ncc_id, iast) capped at 4 for display.
        """
        best_tier, best_keys, best_np = "none", [], 0
        for tok in tokens_of(form):
            key = match_key(tok)
            if len(key) < 4:
                continue
            if key in self.by_key:
                return "exact", key, 1, self._hits(key)
            pk = self.prefix_keys(key)
            if pk:
                tier = "prefix_unique" if len(pk) == 1 else "prefix_ambig"
                rank = {"prefix_unique": 2, "prefix_ambig": 1}
                if rank[tier] > rank.get(best_tier, 0):
                    best_tier, best_keys, best_np = tier, pk[:1], len(pk)
                continue
            rk = self.revprefix_key(key)
            if rk and best_tier == "none":
                best_tier, best_keys, best_np = "revprefix", [rk], 1
        hits = self._hits(best_keys[0]) if best_keys else []
        return best_tier, best_keys[0] if best_keys else "", best_np, hits

    def _hits(self, key, cap=4):
        return [(r["ncc_id"], r["iast"]) for r in self.by_key[key][:cap]]


# --- agent shape adjudication (draft for MG ruling; see module doc) ---
# sample_id -> (shape, note). Shapes: PW prose_work, CV coded_variant,
# CO composite, AU author_only, FR fragment. CV notes name the existing
# pwgbib14 code (verified against pwgbib14_roman.txt 16-12-2026).
CLASS = {
    "S010": ("CO", "two Siddhāntaśiromaṇi chapter titles enumerated"),
    "S013": ("CO", "Uśanas quoted in Kullūka's commentary"),
    "S019": ("CO", "Scholion on Sāṃkhyakārikā-sūtra"),
    "S024": ("CO", "work inside the Verz. d. B. H. catalogue container; embedded BHAV. P. is coded"),
    "S026": ("AU", "Kṣīrasvāmin, truncated author name"),
    "S029": ("CO", "Burnouf inside the Lotus de la bonne loi"),
    "S031": ("CO", "Y. Muir inside Asiatic Journal citation"),
    "S033": ("AU", "Anton Schiefner"),
    "S034": ("CO", "Bhāgavatīvṛtti inside Siddhāntakaumudī on Pāṇini"),
    "S038": ("AU", "Suśruta + prose verb fragment"),
    "S040": ("CO", "catalogue container; embedded SKANDA-P. is coded"),
    "S050": ("CO", "catalogue container"),
    "S052": ("FR", "broken composite tail; DAŚAK. head is the coded *DAŚAK."),
    "S054": ("PW", "Jumara-school grammar; cf. Saṃkṣiptasāra (NCC XXXVII p. 93b)"),
    "S068": ("FR", "broken composite tail (Vopadeva dhātupāṭha)"),
    "S070": ("CO", "Scholion on Meghadūta"),
    "S072": ("FR", "unresolved 'Dv.' + catalogue container"),
    "S075": ("PW", "Pañcatantra abbreviation, misspelled PAN-KAT (K for C; hence NCC-none while S141 PAÑCAT.: prefix-hits); no PAÑCAT. print code (441 codes probed)"),
    "S076": ("AU", "Stenzler abbreviation"),
    "S077": ("PW", "Vikramacarita/-campū abbreviation; expansion ambiguous"),
    "S083": ("CO", "Kīcakavadha quoted by Ujjvaladatta on Uṇādisūtra"),
    "S086": ("CO", "Haradatta in the scholion on Pāṇini"),
    "S087": ("CO", "Wilkins ms. in Haughton"),
    "S089": ("CO", "catalogue container; embedded Devībhāgavatapurāṇa uncodified"),
    "S091": ("AU", "Loiseleur Deslongchamps"),
    "S093": ("FR", "bare Schol. fragment"),
    "S096": ("CO", "Vyāḍi in the scholion on Hemacandra"),
    "S099": ("CO", "commentary on Taittirīya-brāhmaṇa"),
    "S101": ("PW", "full title; bib VEDĀNTAS. is the different Vedāntasāra"),
    "S106": ("CO", "inside the coded SARVADARŚANAS."),
    "S107": ("CO", "scholion by Benfey"),
    "S108": ("CO", "Kaṇāda in ZDMG; journal head is coded Z. d. d. m. G."),
    "S112": ("CV", "truncated spelling of *BHĀṢĀP. (1.040)"),
    "S113": ("AU", "Devarāja (person; NCC homonym risk)"),
    "S118": ("AU", "bare name; NCC holds a homonymous grammar-chapter title — MG to confirm person vs work"),
    "S119": ("CO", "enumeration Rāvaṇa / Śivastotra in ŚKDR"),
    "S120": ("FR", "single letter + comma"),
    "S121": ("FR", "line-break split KU- MĀRAS.; head recoverable as KUMĀRAS."),
    "S122": ("CO", "Smṛti scholion on Hemacandra"),
    "S123": ("CO", "Mackenzie Collection inside Oxford catalogue"),
    "S125": ("FR", "journal + volume tail, head missing"),
    "S127": ("CO", "Ujjvala a.a.O. + TRIK."),
    "S130": ("FR", "anaphoric 'dass.' between coded heads"),
    "S135": ("CO", "Mackenzie Collection inside Oxford catalogue"),
    "S139": ("CO", "Varāha-purāṇa in ŚKDR"),
    "S141": ("PW", "Pañcatantra abbreviation, colon variant of S075"),
    "S142": ("AU", "Troyer possessive"),
    "S145": ("PW", "Divyāvadāna, full title"),
    "S151": ("AU", "Franz Bopp"),
    "S153": ("CO", "catalogue container; embedded Tantrasāra uncoded"),
    "S159": ("FR", "broken composite of coded heads ŚKDR. / H. an."),
    "S180": ("CO", "Bharata in Dvirūpakośa after ŚKDR"),
    "S183": ("PW", "Kṛṣisaṃgraha, full title"),
    "S185": ("PW", "Vedāntaparibhāṣā, full title"),
    "S186": ("PW", "Durgotsavaprayoga, full title"),
    "S191": ("CO", "Troyer in Rājataraṅgiṇī"),
    "S192": ("FR", "academy series siglum fragment (K. Pr. Ak. d. Ww.)"),
    "S201": ("FR", "bare Sch. fragment"),
    "S205": ("CO", "Colebrooke a.a.O. anaphora"),
    "S206": ("CV", "ASCII-Ĥ spelling of GṚHYASAM̃GR. (1.115)"),
    "S209": ("CO", "enumeration after ŚKDR"),
    "S211": ("CO", "Vidyāvinoda to AK. after ŚKDR"),
    "S217": ("PW", "Mahānāṭaka abbreviation"),
    "S224": ("CO", "Scholion on Muṇḍaka-upaniṣad"),
    "S226": ("FR", "broken KULL.) M. composite"),
    "S227": ("FR", "academy series siglum fragment (Ak. d. Ww.)"),
    "S229": ("CO", "Bṛhaspati in Vyavahāratattva"),
    "S231": ("CV", "typo CHĀHND. for CHĀND. UP."),
    "S232": ("CO", "Bhaṭṭotpala in catalogue container"),
    "S233": ("FR", "unresolved St. P."),
    "S237": ("PW", "Vāmanapurāṇa spaced spelling; no VĀMANA-P. print code"),
    "S240": ("CO", "Vṛddha-Manu in Vivādacandrodaya"),
    "S241": ("CO", "Sumantu in Prāyaścittaviveka after ŚKDR / Mārkaṇḍeya-purāṇa"),
    "S242": ("AU", "Al-Bīrūnī possessive; work unnamed"),
    "S248": ("CO", "coded SIDDHĀNTAŚIR. + locus + second fragment"),
    "S252": ("CO", "catalogue container"),
    "S256": ("FR", "broken WILS.). TRIK. composite"),
    "S258": ("FR", "bare Un. fragment"),
    "S260": ("FR", "truncated SĀY.) composite tail"),
    "S265": ("AU", "Pole(y)"),
    "S267": ("CO", "Bhāguri in the scholion on Hemacandra"),
    "S271": ("CO", "scholion on Hemacandra in Aufrecht"),
    "S274": ("CO", "enumeration of coded heads"),
    "S278": ("CO", "Laugākṣi in the scholion on Kātyāyana-śrauta"),
    "S282": ("CO", "generic Upapurāṇa class + journal, no specific title"),
    "S286": ("CO", "catalogue container; embedded BHAV. P. is coded"),
    "S288": ("CO", "Durgādāsa on Vopadeva, in ŚKDR / Vyutpatti"),
    "S290": ("AU", "Dakṣa (person; homonym works)"),
    "S293": ("AU", "Kedāra (person)"),
    "S306": ("CV", "spelling of *DAŚAK. (1.088)"),
    "S307": ("AU", "Georg Bühler"),
    "S308": ("CO", "Trikāṇḍaśeṣa, Calcutta edition sentence"),
    "S312": ("CO", "enumeration; head is variant of coded BRAHMAV. P. (1.048)"),
    "S314": ("AU", "bare name; person vs work ambiguous — MG to confirm"),
    "S315": ("AU", "Kṣitīśa abbreviation"),
    "S317": ("AU", "Āryabhaṭa abbreviation; works unnamed"),
    "S318": ("FR", "broken MOLESW.) RĀJAN. composite"),
    "S321": ("CO", "Nādapurāṇa ebend. under a coded head"),
    "S323": ("PW", "Śabdārthakalpataru, full title; sibling of parked ŚABDĀRTHAK. bei WILSON"),
    "S325": ("CO", "Cakradatta on Suśruta"),
    "S327": ("CO", "commentary on Chāndogya-upaniṣad"),
    "S328": ("PW", "Gopatha-brāhmaṇa title"),
    "S332": ("CO", "Sāṃkhyapravacana introduction bound"),
    "S333": ("FR", "truncated UJJVAL. m tail"),
    "S340": ("FR", "broken BALLANT). SĀH. D. composite"),
    "S344": ("CO", "Nārada in Mitākṣarā"),
    "S349": ("CO", "enumeration; first head is a variant of coded BRAHMAV. P."),
    "S352": ("CV", "full-title spelling of *NYĀYA-S. (1.233)"),
    "S353": ("CO", "broken enumeration of coded heads BHĀG. P. / HARIV."),
    "S355": ("CO", "Viśvaprakāśa in Wilson; embedded work uncoded"),
    "S356": ("AU", "Varāhamihira"),
    "S358": ("CO", "Ujjvala + Kāṭhaka abbreviation"),
    "S359": ("CO", "Scholion on Taittirīya-saṃhitā"),
    "S363": ("FR", "broken SĀY.) AIT. BR. composite"),
    "S365": ("CO", "Scholion on Sāhityadarpaṇa"),
    "S371": ("AU", "Monier Williams"),
    "S375": ("FR", "broken MAHIDH.) VS. composite"),
    "S379": ("CO", "Rāmāśrama to AK. + enumeration"),
    "S389": ("CO", "Müller in ZDMG"),
    "S391": ("AU", "Rājanaka abbreviation; author/work ambiguous — MG to confirm"),
    "S392": ("CO", "Jagaddhara on Mālatīmādhava in Hall / Daśarūpa"),
    "S394": ("CO", "citation in Kullūka on Manu"),
    "S395": ("CO", "Madanapāla in Nighaṇṭuprakāśa"),
    "S397": ("CO", "Tithyāditattva in ŚKDR; embedded work uncoded"),
    "S399": ("AU", "Ballantyne abbreviation"),
    "S400": ("AU", "Padman truncated name"),
    "S402": ("CO", "Viśva in Wilson"),
    "S403": ("CV", "possessive full title of coded PAÑCAR. (H8894)"),
    "S405": ("CV", "fuller spelling of VAJRĀSANASĀDHANAM. (3.016)"),
    "S410": ("CV", "fuller spelling of coded KĀṬH. (1.157)"),
    "S412": ("PW", "Bhaviṣyottarapurāṇa title"),
    "S413": ("AU", "bare Viśva name"),
    "S415": ("FR", "anaphoric vgl. fragment"),
    "S419": ("PW", "Utpattitantra, full title"),
    "S422": ("CO", "Hemacandra in Oxford catalogue"),
    "S426": ("FR", "prose sentence fragment"),
    "S427": ("CO", "Jāmbavatīvijayakāvya in Bharata on AK. / ŚKDR"),
    "S428": ("CO", "Aufrecht in Oxford catalogue, broken"),
    "S440": ("CO", "Ajayapāla in ŚKDR"),
    "S441": ("CO", "Ujjvala + H. an. enumeration"),
    "S444": ("CO", "enumeration of Siddhāntaśiromaṇi chapter titles"),
    "S445": ("CO", "enumeration of Siddhāntaśiromaṇi chapter titles"),
    "S447": ("FR", "broken WILS.): fragment"),
    "S449": ("PW", "Prāyaścittendusekhara truncated abbreviation"),
    "S453": ("CO", "Scholion on Bhaṭṭi(kāvya)"),
    "S456": ("FR", "bare SV.). fragment"),
    "S458": ("PW", "Nānārtharatnamālā truncated (-M); not the coded NĀNĀRTHAK."),
    "S459": ("CO", "Burnouf in Bhāgavatapurāṇa preface"),
    "S460": ("AU", "Burnouf abbreviation"),
    "S461": ("FR", "broken VP.). SAM̃SK. K. composite"),
    "S463": ("CO", "Schiefner + Leb. work tail"),
    "S471": ("PW", "Samputodbhava, full title"),
    "S479": ("CO", "Agnipurāṇa in the scholion on Kāvyādarśa"),
    "S480": ("FR", "broken Schol.) HARIV. composite"),
    "S481": ("FR", "coded TRIK. + colon, broken"),
    "S482": ("FR", "unresolved MED.KAUŚ. abbreviation"),
    "S484": ("CO", "Utpala zu truncates mid-phrase"),
    "S487": ("FR", "broken Comm.). M composite"),
    "S488": ("CV", "fuller stem of coded ANEKĀRTHADHV. (1.017)"),
    "S491": ("FR", "broken Schol.). composite; embedded WILSON, Sel. Works is coded (H8894)"),
    "S492": ("AU", "Tāranātha abbreviation; works unnamed"),
    "S494": ("CO", "Viśva in Mallinātha on Śiśupālavadha"),
    "S497": ("CO", "Hārīta in Vivādacandrodaya"),
    "S500": ("CO", "Ujjvala on Uṇādisūtra, introduction bound"),
    "S507": ("FR", "unresolved Bed. R."),
    "S508": ("CO", "Nārada in Vivādacandrodaya"),
    "S509": ("CO", "Troyer in Rājataraṅgiṇī"),
    "S510": ("CO", "Scholion on Amarakośa"),
    "S514": ("AU", "Yohns"),
    "S516": ("FR", "broken LOIS.) KULL. zu M. composite"),
    "S518": ("CO", "Scholion in Wilson on Sāṃkhyakārikā"),
    "S519": ("FR", "broken Schol.) PAÑCAV. BR. composite"),
    "S521": ("PW", "Śāṅkhāyana-śrauta abbreviation; expansion unverified"),
    "S525": ("AU", "Candra (person; homonym risk)"),
    "S528": ("AU", "Hermann Brockhaus"),
    "S532": ("CO", "Bharata on AK. after ŚKDR"),
    "S533": ("FR", "bare TR.) fragment"),
    "S542": ("CO", "Stenzler 'zu lesen' editorial note"),
    "S549": ("PW", "author-bound Müller + SL. tail; expansion unverified"),
    "S552": ("PW", "author-bound Windischmann, Sancara; expansion unverified"),
    "S554": ("FR", "coded-section head + volume tail, truncated"),
    "S556": ("CO", "enumeration of Siddhāntaśiromaṇi chapter titles"),
    "S566": ("PW", "Mugdhabodha truncated abbreviation"),
    "S569": ("CO", "Scholion Āśvalāyana-gṛhya"),
    "S574": ("FR", "broken enumeration tail T. VARĀH. BṚH. S."),
    "S577": ("FR", "anaphoric vgl. fragment"),
    "S578": ("CO", "Scholion on Śakuntalā"),
    "S580": ("PW", "Dhāraṇīsaṃgraha, full title"),
    "S583": ("FR", "Schol. des R fragment"),
    "S584": ("FR", "broken Schol.) KIR. composite"),
    "S585": ("AU", "Carey"),
    "S587": ("CV", "typo HVRIV. for *HARIV."),
    "S591": ("CO", "Vāmana loci + Patañjali a.a.O. anaphora"),
    "S592": ("PW", "Golādhyāya chapter-title siglum (62 inst.); parent work coded SIDDHĀNTAŚIR. — alias vs new code is MG's fork"),
    "S593": ("PW", "seed example: Viṣṇu's Dharmaś- (author-bound work abbreviation; expansion unverified)"),
    "S594": ("CO", "Durgādāsa on Vopadeva, in ŚKDR"),
    "S595": ("CV", "typo SARVADARŚARNAS. of coded SARVADARŚANAS. (H8894)"),
    "S599": ("CO", "enumeration Hārāvalī / HĀR. (HĀR. coded 1.121)"),
}

SHAPE_NAMES = {
    "PW": "prose_work", "CV": "coded_variant", "CO": "composite",
    "AU": "author_only", "FR": "fragment",
}
BUCKET_OF = {
    "PW": "new_code_candidate", "CV": "alias_candidate",
    "CO": "composite_w4", "AU": "author_only_no_row", "FR": "fragment_w4",
}

# Proposed expansions for PW candidates (draft, H8894 pattern). Values
# marked UNVERIFIED need a corpus-context or scan check before MG rules.
EXPANSION = {
    "S054": "JUMARAVYĀKARAṆA (Jumara-school grammar; identity per NCC XXXVII p. 93b s.v. Saṃkṣiptasāra — UNVERIFIED as standalone work)",
    "S075": "PAÑCATANTRA",
    "S077": "VIKRAMACARITA / VIKRAMACAMPŪ — UNVERIFIED (ambiguous abbreviation)",
    "S101": "VEDĀNTASŪTRA",
    "S141": "PAÑCATANTRA (colon variant of S075)",
    "S145": "DIVYĀVADĀNA",
    "S183": "KṚṢISAṂGRAHA",
    "S185": "VEDĀNTAPARIBHĀṢĀ",
    "S186": "DURGOTSAVAPRAYOGA",
    "S217": "MAHĀNĀṬAKA",
    "S237": "VĀMANAPURĀṆA",
    "S323": "ŚABDĀRTHAKALPATARU",
    "S328": "GOPATHA-BRĀHMAṆA",
    "S412": "BHAVIṢYOTTARAPURĀṆA",
    "S419": "UTPATTITANTRA",
    "S449": "PRĀYAŚCITTENDUŚEKHARA",
    "S458": "NĀNĀRTHARATNAMĀLĀ (or -MALIKĀ — UNVERIFIED)",
    "S471": "SAMPUṬODBHAVA",
    "S521": "ŚĀṄKHĀYANA-ŚRAUTASŪTRA — UNVERIFIED",
    "S549": "MÜLLER, SĀHITYADARPAṆA(?) — UNVERIFIED",
    "S552": "WINDISCHMANN on ŚAṄKARA(?) — UNVERIFIED",
    "S566": "MUGDHABODHA",
    "S580": "DHĀRAṆĪSAṂGRAHA",
    "S592": "GOLĀDHYĀYA (chapter 1 of the coded SIDDHĀNTAŚIROMAṆI)",
    "S593": "VIṢṆU'S DHARMAŚĀSTRA / DHARMASŪTRA — UNVERIFIED (seed example)",
}


def wilson(k, n, z=1.96):
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    d = 1 + z * z / n
    c = p + z * z / (2 * n)
    m = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (max(0.0, (c - m) / d), min(1.0, (c + m) / d))


def load_irreducibles(path):
    rows = []
    with open(path, encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            if row["verdict"] == "irreducible":
                rows.append(row)
    return rows


def bib_codes(path):
    codes = set()
    tag = re.compile(r'<HI code="([^"]+)">')
    with open(path, encoding="utf-8") as f:
        for line in f:
            for m in tag.finditer(line):
                codes.add(unicodedata.normalize("NFC", m.group(1)))
    return codes


def ncc_provenance(ncc_path):
    # ncc.jsonl lives at <repo>/HeadwordLists/works_catalogue/ncc.jsonl
    repo = os.path.abspath(os.path.join(
        os.path.dirname(ncc_path), "..", ".."))
    try:
        head = subprocess.run(
            ["git", "-C", repo, "rev-parse", "--short", "HEAD"],
            capture_output=True, text=True, timeout=10)
        if head.returncode == 0:
            return (f"{os.path.basename(repo)} clone @ "
                    f"{head.stdout.strip()} (read-only)")
    except (OSError, subprocess.SubprocessError):
        pass
    return "local clone (read-only)"


def default_ncc_path():
    if os.environ.get("NCC_JSONL"):
        return os.environ["NCC_JSONL"]
    rel = os.path.join("HeadwordLists", "works_catalogue", "ncc.jsonl")
    cands = [
        os.path.join(REPO_ROOT, "..", "SanskritLexicography", rel),
        os.path.join(os.path.expanduser("~/Documents/GitHub"),
                     "SanskritLexicography", rel),
    ]
    for c in cands:
        if os.path.exists(c):
            return c
    return cands[0]


def run(adjudicated, bib_path, ncc_path, out_tsv, out_md, date="16-12-2026"):
    rows = load_irreducibles(adjudicated)
    missing = [r["sample_id"] for r in rows if r["sample_id"] not in CLASS]
    if missing:
        raise SystemExit(f"unclassified sample ids: {missing}")
    if len(rows) != 198:
        raise SystemExit(f"expected 198 irreducible rows, got {len(rows)}")
    ncc = NccIndex(ncc_path)
    codes = bib_codes(bib_path)

    census = []
    for r in rows:
        sid = r["sample_id"]
        shape, note = CLASS[sid]
        tier, key, nprefix, hits = ncc.match_form(r["form"])
        census.append({
            "sample_id": sid,
            "form": r["form"],
            "instances": int(r["instances"]),
            "shape": SHAPE_NAMES[shape],
            "bucket": BUCKET_OF[shape],
            "ncc_tier": tier,
            "ncc_key": key,
            "ncc_prefix_keys": nprefix,
            "ncc_hits": "; ".join(f"{i}:{t}" for i, t in hits),
            "bib_code_for_form": r["form"] if unicodedata.normalize(
                "NFC", r["form"]) in codes else "",
            "note": note,
        })

    fields = ["sample_id", "form", "instances", "shape", "bucket",
              "ncc_tier", "ncc_key", "ncc_prefix_keys", "ncc_hits",
              "bib_code_for_form", "note"]
    with open(out_tsv, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, delimiter="\t",
                           lineterminator="\n")
        w.writeheader()
        w.writerows(census)

    render_md(census, ncc, codes, out_md, date, ncc_path)
    return census


def render_md(census, ncc, codes, out_md, date, ncc_path):
    total_f = len(census)
    total_i = sum(c["instances"] for c in census)
    by_shape = defaultdict(list)
    for c in census:
        by_shape[c["shape"]].append(c)
    scale = MISS_POP_FORMS / MISS_SAMPLED

    def sized(rows_):
        nf = len(rows_)
        ni = sum(c["instances"] for c in rows_)
        lo, hi = wilson(nf, JUDGED_MISSES)
        return nf, ni, lo * MISS_POP_FORMS, hi * MISS_POP_FORMS, ni * scale

    L = []
    L.append("# ZN5 census — gold-seed irreducible misses vs NCC")
    L.append("")
    L.append(f"_Created: {date} · Last updated: {date}_")
    L.append("")
    L.append("Agent-side execution of Uprava GTD `ZN5`: the matcher gold "
             "seed's 198 irreducible miss forms "
             "([`matcher_seed_2026/RESULTS.md`](https://github.com/sanskrit-lexicon/PWG/blob/main/pwg_ls/pwg_dhaval/abbrvwork/matcher_seed_2026/RESULTS.md); "
             "frozen miss population 4,174 forms / 15,396 instances) matched "
             "against the New Catalogus Catalogorum in "
             "SanskritLexicography `HeadwordLists/works_catalogue/ncc.jsonl` "
             f"({ncc.n_records:,} records, {len(ncc.keys):,} distinct match "
             f"keys; provenance: {ncc_provenance(ncc_path)}), keyed "
             "IAST -> SLP1 -> `slp1_simplify` exactly as the ACCxNCC "
             "crosswalk keys NCC headwords. Per-form rows: "
             "[`matcher_seed_2026/zn5_ncc_census.tsv`](https://github.com/sanskrit-lexicon/PWG/blob/main/pwg_ls/pwg_dhaval/abbrvwork/matcher_seed_2026/zn5_ncc_census.tsv); "
             "generator: [`abbrv11_zn5_ncc_census.py`](https://github.com/sanskrit-lexicon/PWG/blob/main/pwg_ls/pwg_dhaval/abbrvwork/abbrv11_zn5_ncc_census.py). "
             "**Draft for MG ruling — no bibliography rows or aliases are "
             "added by this census.** Shape classes are agent "
             "adjudication (draft labels), unlike the seed's own MG "
             "verdicts; the NCC tier is a mechanical registration signal "
             "only (NCC headwords collide across persons and works).")
    L.append("")
    L.append("## Sized classes (sample 198 judged irreducible of 199 judged "
             "misses; population extrapolation over 4,174 miss forms)")
    L.append("")
    L.append("| shape | forms | share of 198 | instances | share of 531 | "
             "pop. forms est. (Wilson 95%) | pop. instances est. | triage bucket |")
    L.append("|---|---:|---:|---:|---:|---:|---:|---|")
    order = ["prose_work", "coded_variant", "composite", "author_only", "fragment"]
    for shape in order:
        rows_ = by_shape.get(shape, [])
        nf, ni, plo, phi, pi = sized(rows_)
        L.append(
            f"| {shape} | {nf} | {nf/total_f:.1%} | {ni} | {ni/total_i:.1%} | "
            f"~{nf/JUDGED_MISSES*MISS_POP_FORMS:.0f} ({plo:.0f}–{phi:.0f}) | "
            f"~{pi:.0f} | {BUCKET_OF[[k for k,v in SHAPE_NAMES.items() if v==shape][0]]} |")
    L.append("")
    pw = by_shape.get("prose_work", [])
    pw_i = sum(c["instances"] for c in pw)
    L.append(f"**The ZN5 class** — prose-cited works lacking a siglum "
             f"(`prose_work`): **{len(pw)} of 198 sample forms "
             f"({len(pw)/JUDGED_MISSES:.1%} of judged misses; population "
             f"estimate ~{len(pw)/JUDGED_MISSES*MISS_POP_FORMS:.0f} of "
             f"4,174 miss forms)** carrying {pw_i} sample instances "
             f"(population estimate ~{pw_i*scale:.0f} of 15,396 miss "
             f"instances, dominated by S592 `GOLĀDHY.` at 62). "
             f"Instance scaling uses the stratum factor 4,174/200; "
             f"form-interval via Wilson on {len(pw)}/{JUDGED_MISSES}. "
             f"The remaining 173 forms are not code candidates: "
             f"composites bound inside another citation, bare authors, "
             "markup fragments, and fuller spellings of works that "
             "already have a code (alias lane, below).")
    L.append("")
    L.append("## Draft triage list A — new-code candidates (MG rules; H8894 pattern)")
    L.append("")
    L.append("Proposed print rows **only if MG rules yes**. Expansion from "
             "the NCC hit where tier is exact/prefix-unique; UNVERIFIED "
             "rows need a corpus-context or scan check first. Sorted by "
             "instances (sample mass).")
    L.append("")
    L.append("| sample | form as cited | inst. | proposed expansion | NCC tier | NCC hit(s) |")
    L.append("|---|---|---:|---|---|---|")
    for c in sorted(pw, key=lambda c: -c["instances"]):
        exp = EXPANSION.get(c["sample_id"], "UNVERIFIED")
        L.append(f"| {c['sample_id']} | `{c['form']}` | {c['instances']} | "
                 f"{exp} | {c['ncc_tier']} | {c['ncc_hits'] or '—'} |")
    L.append("")
    L.append("Fork inside the list: S592 `GOLĀDHY.` (62 inst.) names a "
             "chapter of the already-coded SIDDHĀNTAŚIROMAṆI "
             "(`SIDDHĀNTAŚIR.` 1.282) — new code vs alias to the parent "
             "is MG's call; the census recommends the alias reading "
             "(one work, chapter cited).")
    L.append("")
    cv = by_shape.get("coded_variant", [])
    L.append("## Draft triage list B — alias candidates (fuller/typo spellings of coded works)")
    L.append("")
    L.append("| sample | form as cited | inst. | existing code | NCC tier |")
    L.append("|---|---|---:|---|---|")
    code_of = {"S112": "*BHĀṢĀP.", "S206": "GṚHYASAM̃GR.", "S231": "CHĀND. UP.",
               "S306": "*DAŚAK.", "S352": "*NYĀYA-S.", "S403": "PAÑCAR.",
               "S405": "VAJRĀSANASĀDHANAM.", "S410": "KĀṬH.",
               "S488": "ANEKĀRTHADHV.", "S587": "*HARIV.",
               "S595": "SARVADARŚANAS."}
    for c in sorted(cv, key=lambda c: -c["instances"]):
        L.append(f"| {c['sample_id']} | `{c['form']}` | {c['instances']} | "
                 f"{code_of.get(c['sample_id'], '?')} | {c['ncc_tier']} |")
    L.append("")
    # NCC tier x shape matrix
    L.append("## NCC mechanical tiers by shape (registration signal, not identification)")
    L.append("")
    tiers = ["exact", "prefix_unique", "prefix_ambig", "revprefix", "none"]
    L.append("| shape | " + " | ".join(tiers) + " |")
    L.append("|---|" + "---:|" * len(tiers))
    for shape in order:
        rows_ = by_shape.get(shape, [])
        cnt = Counter(c["ncc_tier"] for c in rows_)
        L.append(f"| {shape} | " + " | ".join(str(cnt.get(t, 0)) for t in tiers) + " |")
    L.append("")
    L.append("Reading: `exact`/`prefix_unique` on a `prose_work` form is "
             "the strong-candidate core; the same tiers on "
             "`author_only` rows are mostly NCC person-name headwords "
             "(registration of the person, no work cited — the VYĀḌI "
             "pattern from `abbrv_source_ids_2026-12-12.md`), and on "
             "`composite` rows they attach to the embedded token, not "
             "to the form as a citable siglum.")
    L.append("")
    au = by_shape.get("author_only", [])
    co = by_shape.get("composite", [])
    fr = by_shape.get("fragment", [])
    L.append("## Parked classes (no code drafted)")
    L.append("")
    L.append(f"- **author_only ({len(au)} forms / "
             f"{sum(c['instances'] for c in au)} instances)** — bare "
             "persons (European scholars and Indian authors). Draft "
             "disposition: no bibliography row (VYĀḌI pattern); three "
             "rows carry a person/work ambiguity flag for MG "
             f"(S118 KARAKA, S314 NAYANĀNANDA, S391 RĀJAṆ.). Top mass: "
             + ", ".join(f"`{c['form']}` ({c['instances']})"
                         for c in sorted(au, key=lambda c: -c["instances"])[:6]) + ".")
    L.append(f"- **composite ({len(co)} forms / "
             f"{sum(c['instances'] for c in co)} instances)** — work or "
             "author bound inside another citation (`in/im/bei/nach/zu`, "
             "`Schol./Comm. zu`, manuscript-catalogue containers "
             "`in Verz. d. Oxf./B. H.`, enumerations). Draft "
             "disposition: W4 split/embedded-form lane, not new codes. "
             "Top mass: "
             + ", ".join(f"`{c['form']}` ({c['instances']})"
                         for c in sorted(co, key=lambda c: -c["instances"])[:6]) + ".")
    L.append(f"- **fragment ({len(fr)} forms / "
             f"{sum(c['instances'] for c in fr)} instances)** — markup "
             "defects, anaphora (`dass.`, `ebend.`, `vgl.`), broken "
             "composites, unresolved abbreviations. Draft disposition: "
             "W4 markup lane; no referent recoverable from the form "
             "alone. Top mass: "
             + ", ".join(f"`{c['form']}` ({c['instances']})"
                         for c in sorted(fr, key=lambda c: -c["instances"])[:6]) + ".")
    L.append("")
    L.append("## Premortem")
    L.append("")
    L.append("- **Failure mode:** shape misjudgement (agent draft labels) "
             "sends a composite or author row into the new-code list. "
             "**Early signal:** MG ruling pass rejects the row; the "
             "`CLASS` note column states the binding evidence per row, "
             "so a wrong row is one-line correctable. **Mitigation:** "
             "nothing is applied — no bib rows, no aliases land from "
             "this census; MG rules each addition (H8894 pattern).")
    L.append("- **Failure mode:** NCC tier over-read as identification "
             "(homonymous person/work headwords). **Early signal:** hit "
             "iast disagrees with the proposed expansion in list A. "
             "**Mitigation:** tiers are reported as registration "
             "signals with hit ids; expansions marked UNVERIFIED stay "
             "unverified until a scan/context check.")
    L.append("- **Failure mode:** local NCC clone drift (different "
             "`ncc.jsonl` HEAD) changes tiers. **Early signal:** "
             "provenance line + `n_records` in the header. "
             "**Mitigation:** script refuses nothing but records the "
             "clone HEAD; re-running against a newer clone is one "
             "command and the TSV diff is the audit.")
    L.append("- **Point of no return:** none in this pass — docs, one "
             "script, one TSV; PR-only route (foreign-owned repo, human "
             "merges). Rollback = close the PR.")
    L.append("")
    L.append("## Reproduce")
    L.append("")
    L.append("```bash")
    L.append("python3 pwg_ls/pwg_dhaval/abbrvwork/abbrv11_zn5_ncc_census.py \\")
    L.append("    --ncc ~/Documents/GitHub/SanskritLexicography/HeadwordLists/works_catalogue/ncc.jsonl")
    L.append("```")
    L.append("")
    L.append("_Dr. Mārcis Gasūns_")
    L.append("")
    with open(out_md, "w", encoding="utf-8") as f:
        f.write("\n".join(L))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--adjudicated", default=ADJUDICATED_DEFAULT)
    ap.add_argument("--bib", default=BIB_DEFAULT)
    ap.add_argument("--ncc")
    ap.add_argument("--out-tsv", default=OUT_TSV_DEFAULT)
    ap.add_argument("--out-md", default=OUT_MD_DEFAULT)
    ap.add_argument("--date", default="16-12-2026")
    args = ap.parse_args(argv)
    ncc_path = args.ncc or default_ncc_path()
    if not os.path.exists(ncc_path):
        raise SystemExit(f"NCC corpus not found: {ncc_path} "
                         "(pass --ncc or set NCC_JSONL)")
    census = run(args.adjudicated, args.bib, ncc_path,
                 args.out_tsv, args.out_md, args.date)
    print(f"ZN5 census: {len(census)} forms, "
          f"{sum(c['instances'] for c in census)} instances")
    print("shapes:", dict(Counter(c["shape"] for c in census)))
    print("tiers:", dict(Counter(c["ncc_tier"] for c in census)))
    print(f"wrote {args.out_tsv}\nwrote {args.out_md}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
