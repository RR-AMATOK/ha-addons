"""Income tax calculation for 2026 (Single filer, Federal + TX/CA).

Pure functions. No I/O. The FastAPI server and any budget-app code can call
`calculate(Inputs(...))` directly.

All monetary inputs are **annual dollars**. Cadence conversion (monthly / per
paycheck) is handled at the UI boundary, not here.
"""

from dataclasses import dataclass, field, replace
from typing import Literal


# ---------- Bracket tables (editable at the UI; these are defaults) ----------

@dataclass(frozen=True)
class Bracket:
    upper: float | None   # None = infinity (top bracket)
    rate: float


# 2026 Federal Single brackets (IRS Rev. Proc. 2025-32).
DEFAULT_FED_BRACKETS: list[Bracket] = [
    Bracket(12_400,  0.10),
    Bracket(50_400,  0.12),
    Bracket(105_700, 0.22),
    Bracket(201_775, 0.24),
    Bracket(256_225, 0.32),
    Bracket(640_600, 0.35),
    Bracket(None,    0.37),
]

# 2026 Federal Married-Filing-Jointly brackets (IRS Rev. Proc. 2025-32).
# Note: the lower five breakpoints are exactly 2× Single, but the 35→37% breakpoint
# is NOT ($768,700, not 2×$640,600) — the top-bracket "marriage penalty".
MFJ_FED_BRACKETS: list[Bracket] = [
    Bracket(24_800,  0.10),
    Bracket(100_800, 0.12),
    Bracket(211_400, 0.22),
    Bracket(403_550, 0.24),
    Bracket(512_450, 0.32),
    Bracket(768_700, 0.35),
    Bracket(None,    0.37),
]



# California was REMOVED 2026-08-24 at the owner's request. It had never been selectable in the
# UI (the chips have only ever offered Federal-only / Texas / Washington in this app's shipped
# life), its figures lived in code rather than tax_data/<year>.json so the annual refresh never
# touched them, its bracket table was still 2025's, and its married-filing-jointly schedule was
# missing entirely (BUG-0009). Carrying unreachable, unmaintained, knowingly-incomplete tax law is
# worse than not carrying it: it reads as supported.
State = Literal["none", "TX", "WA"]
FilingStatus = Literal["single", "mfj"]


# ---------- Inputs ----------

@dataclass
class Inputs:
    # Compensation (annual, cash)
    salary: float = 0.0

    # Second-earner (spouse) wage (TODO-247, MFJ only). "salary" above remains "you";
    # this is the spouse's own W-2 cash wage. Server-clamped to 0.0 for any non-MFJ
    # filing_status (see server.py calculate_endpoint) — this dataclass has no opinion
    # on filing status itself, so a directly-constructed single-filer Inputs with a
    # nonzero spouse_salary is the caller's responsibility, not validated here.
    #
    # 401(k)/HSA/MDV/employer match are NOT split per earner (this field only adds a
    # second wage, not a second set of deductions). The true rule — corrected in the
    # 2026-08-05 fix round; a prior version of this comment wrongly said "primary-only"
    # — is that they reduce HOUSEHOLD fed_wages/state_wages but only the PRIMARY's own
    # FICA base. See the "Wage bases" comment in calculate() for the full rationale.
    spouse_salary: float = 0.0

    # Pre-tax payroll deductions
    trad_401k: float = 0.0         # Fed-exempt, NOT FICA-exempt, CA-exempt
    hsa: float = 0.0               # Fed-exempt, FICA-exempt, NOT CA-exempt
    employer_hsa: float = 0.0      # Employer HSA (§125): Fed/FICA-exempt, added to CA wages, no cash

    # Pre-tax §125 cafeteria-plan health/dental/vision premiums.
    # CA conforms to §125 for these (unlike §223 HSA) → premiums reduce
    # federal wages, FICA wages, AND CA wages (SDI follows FICA wages).
    medical: float = 0.0           # Medical insurance premium (§125, annual)
    dental: float = 0.0            # Dental insurance premium (§125, annual)
    vision: float = 0.0            # Vision insurance premium (§125, annual)

    # OTHER VOLUNTARY ELECTIONS (owner ask, 2026-08-30: "let's do legal ... but have a bucket for
    # other as a whole"). Three fields rather than one because the ONLY thing that matters to the
    # maths is which wage bases an election reduces, and that is not derivable from its name:
    #
    #   other_pre_tax_fica_exempt  §125-style — reduces federal AND FICA wages, like medical/
    #                              dental/vision. Health FSA and dependent-care FSA belong here.
    #   other_pre_tax              deferral-style — reduces federal wages ONLY; FICA is still
    #                              owed, exactly as it is on trad_401k. 457(b)/403(b) belong here.
    #   other_post_tax             no tax effect at all; reduces take-home only. THIS IS THE
    #                              DEFAULT FOR A LEGAL PLAN: the §120 group-legal-services
    #                              exclusion was repealed in 1992 and legal is not a qualified
    #                              §125 benefit, so treating it pre-tax would overstate the
    #                              deduction and understate the tax.
    #
    # Naming an election in the engine was deliberately avoided: the client decides what to call
    # each row, the engine only needs to know how it is taxed. That keeps a future FSA or commuter
    # line a UI change rather than an engine change.
    other_pre_tax_fica_exempt: float = 0.0
    other_pre_tax: float = 0.0
    other_post_tax: float = 0.0

    # Post-tax payroll deductions (reduce cash, no tax benefit)
    roth_401k: float = 0.0
    ee_stock: float = 0.0          # ESPP contribution
    roth_ira: float = 0.0          # IRA contribution from net take-home

    # Non-cash taxable additions (flow into Box 1 / 3 / 5)
    er_stock: float = 0.0          # employer stock match, immediately taxable
    gtli: float = 0.0              # §79 imputed income on GTLI > $50k

    # Jurisdiction
    state: State = "none"
    # Filing status. Informational on a directly-constructed Inputs (whose defaults are
    # Single); use Inputs.for_filing_status("mfj", ...) to also swap in the MFJ brackets,
    # standard deduction, NIIT / Add'l-Medicare / LTCG thresholds, and Roth MAGI band.
    filing_status: FilingStatus = "single"

    # HSA legal limits (2026 IRS projections; editable if IRS finalizes different).
    # TODO: HSA 55+ catch-up (+$1,000) — not modeled yet.
    hsa_coverage: Literal["self", "family"] = "self"
    hsa_limit_self: float = 4_400.0
    hsa_limit_family: float = 8_750.0

    # Roth IRA contribution + MAGI phase-out (Single filer, tax year 2026).
    # Source: IRS 2026 retirement-limit release. Editable via the Advanced panel;
    # the canonical figures live in tax_data/2026.json (kept current by
    # scripts/update_tax_values.py).
    roth_ira_limit: float = 7_500.0
    roth_ira_phase_in: float = 153_000.0   # full contribution allowed at or below
    roth_ira_phase_out: float = 168_000.0  # zero contribution allowed at or above

    # Backdoor Roth IRA: when True, the phase-out is bypassed entirely and the
    # full roth_ira_limit is allowed regardless of MAGI.
    backdoor_roth: bool = False

    # Bonus / supplemental income.  Taxed at marginal rates stacked on top of
    # regular wages.  Never changes take-home or any wage base.
    bonus: float = 0.0
    # BUG-0104. The bonus you EXPECT (above) and the bonus that ACTUALLY LANDED. Both exist
    # because a bonus is a guess until it is paid, and the number that decides Roth eligibility
    # must not stay a guess: an ineligible contribution costs 6% a year until it is unwound.
    #
    # ACTUAL REPLACES PROJECTED — the owner's choice, made explicitly. `None` means "not yet",
    # not "zero"; a paid-out bonus of exactly $0 is expressible and different from an unpaid one.
    # Resolved ONCE at the top of calculate(), so every `i.bonus` below is already the figure in
    # force and no call site has to remember which of the two it wanted.
    bonus_actual: float | None = None

    # Mega-backdoor Roth source (after-tax 401k).  Post-tax payroll deduction:
    # reduces take-home (like roth_401k) but does NOT reduce any wage base.
    after_tax_401k: float = 0.0

    # Employer 401(k) plan contributions (match / profit-sharing / non-elective).
    # Counts toward the §415(c) annual-additions limit. NOT er_stock (that is
    # taxable stock comp into Box 1, not a qualified-plan addition).
    employer_401k_match: float = 0.0
    # §415(c) overall defined-contribution annual-additions limit (2026).
    sec415c_limit: float = 72_000.0

    # ----- Investment income (taxed at FILING, isolated from the paycheck) -----
    # Recurring amounts, each net of its own kind; a negative gain figure counts as zero.
    # calculate() nets the two gain figures with the share-sale results, as Schedule D does.
    long_term_gains: float = 0.0       # net LTCG (Schedule D line 15 if > 0)
    short_term_gains: float = 0.0      # net STCG (taxed as ordinary)
    qualified_dividends: float = 0.0   # 1099-DIV box 1b (subset of ordinary_dividends)
    ordinary_dividends: float = 0.0    # 1099-DIV box 1a (total, incl. qualified)
    taxable_interest: float = 0.0      # 1099-INT box 1 (taxed as ordinary)
    # LTCG / qualified-dividend preferential-rate breakpoints (Single, 2026). A fallback only: the
    # server passes the requested tax year's figures from tax_data/<year>.json.
    ltcg_0pct_upper: float = 49_450.0  # total taxable income at/below which LTCG = 0%
    ltcg_15pct_upper: float = 545_500.0  # ... below which LTCG = 15% (20% above)
    # Net Investment Income Tax (§1411). Threshold is statutory, NOT inflation-indexed.
    niit_threshold: float = 200_000.0  # single filer MAGI threshold
    niit_rate: float = 0.038
    capital_loss_limit: float = 3_000.0  # §1211(b): statutory, not indexed, the same single or joint
    # Supplemental-wage flat federal withholding rate (bonus/RSU vests under $1M).
    supplemental_withholding_rate: float = 0.22

    # ----- ESPP disposition (opt-in; only enter if shares were SOLD this year) -----
    espp_shares_sold: float = 0.0
    espp_purchase_price_per_share: float = 0.0    # discounted price actually paid
    espp_purchase_fmv_per_share: float = 0.0      # FMV on the purchase/exercise date
    espp_grant_fmv_per_share: float = 0.0         # FMV on the grant/offering date
    espp_sale_price_per_share: float = 0.0
    espp_qualifying: bool = True                  # True = qualifying, False = disqualifying
    espp_disq_gain_long_term: bool = False        # disqualifying only: was the cap gain LT?
    # ----- RSU disposition (vest was already W-2; this is the SALE only) -----
    rsu_shares_sold: float = 0.0
    rsu_vest_fmv_per_share: float = 0.0           # cost basis = FMV at vest
    rsu_sale_price_per_share: float = 0.0
    rsu_long_term: bool = True                    # True = LTCG, False = STCG

    # ----- Safe harbor / estimated tax (opt-in: enter prior-year total federal tax) -----
    prior_year_fed_tax: float = 0.0
    safe_harbor_rate: float = 1.10                # 110% of prior-year (AGI > $150k); else 1.00

    # Federal
    fed_std_deduction: float = 16_100.0
    fed_brackets: list[Bracket] = field(default_factory=lambda: list(DEFAULT_FED_BRACKETS))

    # FICA (2026)
    ss_wage_base: float = 184_500.0
    ss_rate: float = 0.062
    medicare_rate: float = 0.0145
    addl_medicare_threshold: float = 200_000.0    # single filer
    addl_medicare_rate: float = 0.009

    # California

    # Washington — no wage income tax; two payroll deductions plus a capital-gains
    # excise at filing (2026 values, sources in state_compare.py / TODO-224).
    wa_pfml_total_rate: float = 0.0113            # PFML premium; wages capped at ss_wage_base
    wa_pfml_employee_share: float = 0.7143        # employer covers the rest
    wa_cares_rate: float = 0.0058                 # WA Cares LTC; NO wage cap, 100% employee
    wa_ltcg_deduction: float = 278_000.0          # TY2025 figure; 2026 unpublished as of 2026-07
    wa_ltcg_rate: float = 0.07
    wa_ltcg_surcharge_rate: float = 0.029         # +2.9% (9.9% total) above the $1M tier
    wa_ltcg_surcharge_threshold: float = 1_000_000.0

    @classmethod
    def for_filing_status(cls, filing_status: FilingStatus = "single", **overrides) -> "Inputs":
        """Build Inputs with filing-status-correct federal defaults.

        ``single`` uses the dataclass defaults (the single source of truth that
        tax_data/<year>.json overlays). ``mfj`` layers FILING_STATUS_OVERRIDES["mfj"]
        on top, then any caller ``overrides`` win over both. FICA (SS wage base,
        Medicare) is per-individual and identical across statuses, so it is untouched.
        """
        base = dict(FILING_STATUS_OVERRIDES.get(filing_status, {}))
        return cls(filing_status=filing_status, **{**base, **overrides})


# Federal constants that differ by filing status. ``single`` is the Inputs() default,
# so only the MFJ deltas are listed here (2026, IRS Rev. Proc. 2025-32). FICA is
# per-person and genuinely unchanged across statuses.
#
# "CA figures are independent of federal filing status" used to stand here and IS WRONG. It is the
# reason no CA MFJ figures were ever added, and therefore the reason BUG-0009 exists: California
# has its own married-filing-jointly brackets (broadly the single schedule doubled) and its own
# doubled standard deduction, and this table supplies neither — so an MFJ request still receives
# single-filer CA math. The claim is corrected here rather than acted on because inventing the
# numbers from memory is precisely how BUG-0006 shipped five states of superseded law. BUG-0009
# stays open with the sourcing named: FTB Schedule Y / the 2026 CA indexed figures, verified
# against the FTB publication, the way tax_data/<year>.json entries carry a `sources` string.
#
# LIMIT WORTH KNOWING WHEREVER THIS TABLE IS READ: these are 2026 values in code. For the indexed
# ones (std deduction, brackets, capital-gains breakpoints, Roth MAGI band) the server prefers
# tax_data/<year>.json's values.mfj and falls back here only when a year file lacks a figure;
# scripts/update_tax_values.py never writes values.mfj, so it is filled in by hand each year. The
# NIIT and Add'l-Medicare thresholds are statutory, not indexed, and are read from here.
FILING_STATUS_OVERRIDES: dict[str, dict] = {
    "mfj": {
        "fed_std_deduction": 32_200.0,
        "fed_brackets": list(MFJ_FED_BRACKETS),
        "addl_medicare_threshold": 250_000.0,   # §3101(b)(2) MFJ liability threshold
        "niit_threshold": 250_000.0,            # §1411 MFJ MAGI threshold
        "ltcg_0pct_upper": 98_900.0,
        "ltcg_15pct_upper": 613_700.0,
        "roth_ira_phase_in": 242_000.0,
        "roth_ira_phase_out": 252_000.0,
    },
}


# ---------- Bracket math ----------

def apply_brackets(income: float, brackets: list[Bracket]) -> float:
    """Tax on `income`; a base at or below zero owes nothing, so a deduction may take it negative."""
    if income <= 0:
        return 0.0
    tax = 0.0
    lower = 0.0
    for b in brackets:
        upper = b.upper if b.upper is not None else float("inf")
        if income <= lower:
            break
        slice_amt = min(income, upper) - lower
        if slice_amt > 0:
            tax += slice_amt * b.rate
        if income <= upper:
            break
        lower = upper
    return tax


def find_marginal(income: float, brackets: list[Bracket]) -> float:
    """The rate of the bracket `income` falls in; a base at or below zero is in none, so 0."""
    if income <= 0:
        return 0.0
    for b in brackets:
        upper = b.upper if b.upper is not None else float("inf")
        if income <= upper:
            return b.rate
    return brackets[-1].rate


# ---------- Core ----------

def calculate(i: Inputs) -> dict:
    """Compute the annual wage, bonus and filing-time tax figures for `i`.

    Federal income tax stacks income as one return does: wages, then the bonus, then ordinary
    investment income, then long-term gains and qualified dividends. The standard deduction is
    used once, in that order. `bonus.fedTax` is what the bonus adds on top of wages, and
    `investment` holds what investment income adds on top of wages and the bonus. A negative
    bonus counts as zero under investment income, so it never frees deduction for it.
    `investment.ltcgAt0` includes the gains that the deduction covers, and the three `ltcgAt*`
    figures add up to `investment.preferentialIncome`. `investment.ltcgTax` is the smaller of the tax
    on those three and the ordinary rates on the same income (IRS gains worksheet, line 25).

    An HSA amount above the wages cannot have come from payroll, so it was paid directly. Up to
    what the limit leaves after employer and payroll money, it comes off the other income in the
    same order, and off AGI and both MAGI figures, which may then be below zero.

    The payroll wage bases come down only by the HSA that the primary earner's own pay can hold
    after the 401(k), the other pre-tax elections and the premiums: that is the paycheck it comes
    from, and the spouse's wages make no room in it. The rest lowers no payroll tax, whether the
    limit leaves room to deduct it or not.

    `rates.marginal` is the federal bracket of the wage taxable income, and 0 when the whole return
    has no taxable income. When the wages stay inside the deduction but other income does not, it is
    the first bracket's rate.

    Share-sale results and recurring gains are netted as on Schedule D: short-term, long-term, then
    across. At most `capital_loss_limit` of a remaining net loss comes off ordinary income and AGI,
    so `investment.totalInvestmentTax` is negative when that saves more than the other investment
    income costs. Qualified dividends are never netted. `investment.capitalLoss` gives the two
    signed nets, the amount deducted and what carries to next year. The carry is larger than the
    net loss less `deducted` when taxable income is too low to use the whole deduction.

    When neither net is negative there is nothing to net: the recurring amounts and the sale
    amounts are added separately, not summed into the two nets first, so those results stay exactly
    the same as without netting, to the last bit.

    Two figures are not netted this way. The Washington excise counts long-term results only, and
    `limits.rothIraMagi` ignores share sales.
    """
    # BUG-0104, resolved before anything reads it. One substitution here beats twenty call sites
    # each deciding for themselves which bonus they meant — the shape that lets two of them
    # disagree. `bonus_projected` is kept only to report it back.
    bonus_projected = i.bonus
    if i.bonus_actual is not None:
        i = replace(i, bonus=i.bonus_actual)

    taxable_additions = i.er_stock + i.gtli

    # §125 medical/dental/vision premiums: reduce all three wage bases.
    # `other_pre_tax_fica_exempt` joins mdv rather than being tracked separately: it is the SAME
    # treatment (§125 — federal, FICA and state wages all reduced), and giving one treatment two
    # code paths is how they drift apart. Every wage base below that already subtracts `mdv` now
    # subtracts this too, for free and without a second place to get it wrong.
    mdv = i.medical + i.dental + i.vision + i.other_pre_tax_fica_exempt

    # Second-earner (spouse) wage, clamped ONCE here and reused everywhere it flows
    # below (fed_wages, state_wages, fica_wages_spouse, take_home, total_comp,
    # cash.totalGross, and the "inputs" echo) — a negative spouse_salary must not cut
    # federal/CA tax while leaving FICA untouched, and must not be echoed back as if
    # it had any effect (adversarial-review finding D, TODO-247 fix round 2026-08-05;
    # `i.spouse_salary` itself is never read again below this line).
    spouse = max(0.0, i.spouse_salary)

    # Wage bases (annual).
    # Employer HSA is excluded from Federal Box 1 and FICA Box 3/5 under
    # §125 + §223; California does NOT conform to §223 → it is added to CA wages.
    # MDV premiums (§125) are exempt from Federal, FICA, AND CA (CA conforms to §125).
    #
    # Fed/CA wages are HOUSEHOLD aggregates (TODO-247): the salary box has always meant
    # "combined household wages" for a joint return (see git history: this predates
    # TODO-247 and the spouse-salary field entirely — pre-existing single-box MFJ
    # behavior, not a new TODO-247 choice). NOTE: `#filingNote` in index.html is NOT
    # authority for this — its copy changed under TODO-247 (it now reads "Social
    # Security is computed per person from the wages you each enter above" and the
    # salary label reads "Your gross salary", not "household") to match the NEW
    # split-entry UI; it describes the UI's current instructions to the user, not the
    # engine's wage-aggregation contract. Do not cite it as backing for this comment —
    # a comment's cited authority must actually say what the comment claims (adversarial-
    # review finding, 2026-08-05 fix round: a prior version of this comment did exactly
    # that and drifted out of sync with `#filingNote`'s copy).
    # Adding spouse here is what keeps take-home/fed/CA math unchanged for a user who
    # splits one household total into two per-earner numbers.
    #
    # 401(k)/HSA/MDV/employer match are NOT split per earner — they stay single,
    # household-shaped inputs — but they do NOT apply symmetrically to every wage base
    # below. They reduce these HOUSEHOLD fed_wages/state_wages figures (this line), exactly
    # as before TODO-247. Of the four, only hsa/mdv also reduce the PRIMARY's own FICA
    # base (fica_wages_primary, below) — never the spouse's; trad_401k is FICA-taxable
    # (see the field annotation at line ~85) and employer match is excluded from
    # taxable_additions entirely, so neither one is subtracted from fica_wages_primary,
    # though trad_401k limits the HSA part that the primary's own pay can hold. That
    # hsa/mdv reduce only the primary's FICA base is genuinely correct, not
    # an oversight: Social Security/Medicare withholding is a per-W-2 mechanism (each
    # employer withholds against its own employee's own wages), so a deduction elected
    # against the primary's paycheck cannot reduce a wage base the primary never earned.
    # The two max(0.0, ...) clamps below therefore bind at DIFFERENT granularities on
    # purpose: fed_wages/state_wages floor the JOINT RETURN total at $0 (correct — a joint
    # return's combined taxable wage can't go negative), while fica_wages_primary floors
    # the PRIMARY's OWN W-2 at $0 independently of the spouse's W-2 (also correct — one
    # employee's payroll deductions can't spill over and reduce a different employer's
    # wage report for a different employee).
    #
    # VERIFIED REACHABILITY (adversarial-review finding C, TODO-247 fix round
    # 2026-08-05): the reviewer's repro — primary $10,000 salary with $8,750 HSA +
    # $6,000 MDV ($14,750 of deductions against $10,000 of primary pay) — cannot arise
    # from real payroll IF hsa/mdv are both sourced from the primary's own paycheck
    # (payroll cannot withhold pre-tax deductions in excess of that paycheck's own gross
    # pay). The one case where it's still reachable is a non-payroll HSA (HSA
    # contributions have no earned-income test, unlike a Roth IRA, so a low earner can
    # legally fund the full $8,750 family limit from savings/gift/spousal funds outside
    # payroll) — but a non-payroll HSA is an ABOVE-THE-LINE §223 deduction taken at the
    # JOINT-RETURN level on Form 1040, not a per-W-2 Box-1 adjustment, so subtracting it
    # from the HOUSEHOLD total (this formula), and carrying what exceeds that total to
    # `direct_hsa_deduction` below, is exactly what real math does too.
    # Working the two orderings out algebraically — a per-W-2 floor for the
    # payroll-sourced trad_401k/mdv, THEN an above-the-line household floor for hsa —
    # gives two DISTINCT claims that this comment used to merge into one (fix-round
    # error, corrected 2026-08-05 THIRD fix round — see below):
    #
    # 1. LITERAL COLLAPSE (the two formulas produce the identical dollar figure):
    # both formulas exclude bonus — bonus is stacked separately as a marginal
    # increment at line ~513, below, and is not a term in either wage-base formula —
    # so the collapse condition is bonus-FREE. They collapse whenever the
    # payroll-sourced deductions (trad_401k + mdv), IN TOTAL, do not exceed the
    # primary's OWN gross pay EXCLUDING bonus (salary + er_stock/gtli). A prior
    # version of this comment stated the bound as INCLUDING bonus, which is false as a
    # collapse claim: the reviewer found 36 counterexamples inside that bonus-inclusive
    # bound where the two formulas actually diverge by up to $10,000 of wage base
    # (e.g. salary=0, bonus=10000, spouse=100000, trad_401k=10000 → $90,000 vs
    # $100,000).
    #
    # 2. NO UNDERSTATEMENT (the actual safety property this section relies on) is a
    # separate, WEAKER claim than literal collapse, and it DOES hold under the
    # bonus-INCLUSIVE bound — trad_401k + mdv <= salary + er_stock/gtli + bonus —
    # because for any S, max(0, S) + bonus >= max(0, S + bonus): outside the
    # (bonus-free) collapse region the household formula's max(0.0, ...) clamp only
    # ever floors the combined base HIGHER than the per-W-2-then-household reference
    # model would, never lower. Proven analytically (not just grid-tested) and
    # confirmed over a 1,440-point MFJ grid: 0 understatements inside this bound, and
    # the check has real power — 84 understatements outside it, down to -$1,920.
    #
    # So: no legally-reachable input understates federal tax through this asymmetry
    # (also independently supported by the payroll-feasibility reachability argument
    # above, which rules out the bound ever being exceeded by real payroll); it is
    # PINNED, not "fixed", by
    # test_second_earner_clamp_asymmetry_fed_wages_household_vs_fica_primary_only /
    # ..._state_wages_household_vs_sdi_primary_only in tests/test_calculator.py.
    #
    # A STRONGER, ASSUMPTION-FREE ARGUMENT (not merely "safe", adversarial-review
    # finding B, 2026-08-05 fix round): even setting the reachability analysis above
    # aside, the household clamp is the more DEFENSIBLE choice on its own terms, not
    # just the conservative one. Consider a primary with $0 or near-$0 salary whose
    # household's 401(k)/HSA/MDV deductions actually belong to the earning spouse (the
    # natural shape of a single-earner-spouse household using this UI, which has no
    # per-spouse deduction fields — see FICA finding D below for the field this same
    # shape stresses on the FICA side). A per-W-2 floor model would clamp those
    # deductions against the near-$0 primary wage and lose most of them, misattributing
    # every payroll deduction in the household to whichever spouse happens to sit in
    # the "primary" field — an artifact of data entry, not of who actually earned the
    # deduction. The household clamp sidesteps that misattribution entirely: it floors
    # the JOINT RETURN total, which is correct regardless of which spouse's paycheck
    # the deduction actually came from. So the household clamp isn't just tolerable
    # because it's unreachable in the failure direction — it is the right model even
    # when reachable, because it doesn't assume the deduction belongs to whichever
    # earner is in the "primary" box.
    # `other_pre_tax` sits beside trad_401k in every base, and that placement IS its definition:
    # federal and state wages come down, FICA does not (see fica_wages_primary below, which
    # subtracts hsa and mdv but deliberately not trad_401k — and now not this either).
    fed_wages = max(0.0, i.salary + spouse + taxable_additions - i.trad_401k - i.other_pre_tax - i.hsa - mdv)
    state_wages = max(0.0, i.salary + spouse + taxable_additions - i.trad_401k - i.other_pre_tax + i.employer_hsa - mdv)

    # FICA wage bases (TODO-247): Social Security is capped PER PERSON, so it (and the
    # other per-person payroll items below — CA SDI, WA PFML, WA Cares) must be computed
    # on each earner's own wage base, not a pooled household total, or a couple who
    # split $300k into two $150k earners is wrongly capped as if it were one $300k
    # earner. `fica_wages_primary` is BYTE-IDENTICAL to the pre-DEC-040 `fica_wages`
    # whenever the primary's pay can hold the whole HSA, so an empty/zero spouse_salary
    # then reproduces that float bit pattern (IEEE `x + 0.0 == x`). `fica_wages` remains the
    # HOUSEHOLD AGGREGATE — its pre-existing meaning is preserved and it still feeds
    # Medicare/Additional-Medicare below, which are genuinely combined-base taxes.
    #
    # KNOWN, UNPINNED-UNTIL-NOW ASYMMETRY (adversarial-review finding D, TODO-247 fix
    # round 2026-08-05 — a DIFFERENT "finding D" than the negative-spouse-salary clamp
    # referenced two lines below; that one is from the FIRST fix round, this one is
    # from the second): `fica_wages_primary` absorbs hsa/mdv only — NOT trad_401k, which
    # is FICA-taxable (see the field annotation at line ~85) and only limits the HSA part;
    # the spouse's own FICA base (`fica_wages_spouse`, below) absorbs NONE of hsa/mdv
    # either — there is no per-spouse deduction field to attribute them to instead
    # (locked scope: spouse_salary is wages-only). This is correct when the deductions
    # genuinely are the primary's own (FICA is a per-W-2 mechanism; a deduction from
    # your paycheck cannot reduce your spouse's Box 3/5). It produces a REAL, DOLLAR-MEASURABLE
    # divergence when the primary has $0 (or near-$0) salary and the household's
    # medical/dental/vision premiums are still entered in the primary's mdv fields —
    # the natural shape for a single-earner-spouse household, since there is no spouse
    # mdv field to put them in instead. Pinned, not fixed: same $100k household wage,
    # same $6,000 mdv, same fed_tax ($6,920) either way the $100k is entered —
    # salary=100000 (spouse=0): ssTax $5,828.00, medTax $1,363.00, takeHome $79,889.00;
    # salary=0/spouse=100000: ssTax $6,200.00, medTax $1,450.00, takeHome $79,430.00 —
    # a $459.00/yr FICA-only divergence, entirely a function of which box the SAME
    # dollar of wage is typed into. See
    # test_second_earner_fica_attribution_divergence_primary_vs_spouse_box_pin below.
    # NOT fixed in this round — reported for a modeling decision, not silently changed.
    # This comment's job is only to make the behavior a documented, tested decision
    # instead of a silent accident.
    primary_wages_before_hsa = max(0.0, i.salary + taxable_additions - i.trad_401k - i.other_pre_tax - mdv)
    hsa_by_primary_payroll = min(i.hsa, primary_wages_before_hsa)
    fica_wages_primary = max(0.0, i.salary + taxable_additions - hsa_by_primary_payroll - mdv)
    fica_wages_spouse = spouse   # already clamped above (finding D, FIRST fix round) — no need to re-clamp
    fica_wages = fica_wages_primary + fica_wages_spouse

    hsa_legal = i.hsa_limit_family if i.hsa_coverage == "family" else i.hsa_limit_self
    hsa_employee_cap = max(0.0, hsa_legal - i.employer_hsa)
    wages_before_hsa = max(0.0, i.salary + spouse + taxable_additions - i.trad_401k - i.other_pre_tax - mdv)
    hsa_by_payroll = min(i.hsa, wages_before_hsa)
    direct_hsa_deduction = min(max(0.0, i.hsa - wages_before_hsa),
                               max(0.0, hsa_employee_cap - hsa_by_payroll))

    # Federal income tax
    fed_taxable = max(0.0, fed_wages - i.fed_std_deduction)
    unused_deductions = max(0.0, i.fed_std_deduction - fed_wages) + direct_hsa_deduction
    fed_tax = apply_brackets(fed_taxable, i.fed_brackets)

    # FICA
    # Social Security: capped PER PERSON (TODO-247) — sum the capped tax on each
    # earner's own wages rather than capping the household total once.
    ss_tax = (
        min(fica_wages_primary, i.ss_wage_base) * i.ss_rate
        + min(fica_wages_spouse, i.ss_wage_base) * i.ss_rate
    )
    # Regular Medicare is uncapped and a flat rate, so per-person vs. combined-base are
    # arithmetically identical — computed on the combined base (unchanged formula/shape).
    med_tax = fica_wages * i.medicare_rate
    # Additional Medicare (0.9%) is a per-RETURN liability threshold ($250k MFJ / $200k
    # single) — a genuinely COMBINED-base tax, not per-person. Do NOT split this; doing
    # so would newly UNDER-tax a couple whose combined wages clear the threshold but
    # whose individual wages don't (see TODO-247 cross-check: $150k/$150k must still
    # owe $450, not $0).
    addl_med_tax = max(0.0, fica_wages - i.addl_medicare_threshold) * i.addl_medicare_rate

    # State
    # state_tax / state_taxable stay as the GENERIC slot a future state would fill. Neither
    # supported state taxes wage income today, so both are structurally zero — kept rather
    # than removed because the shape of the result should not change the next time a state
    # with an income tax is added.
    state_tax = 0.0
    state_taxable = 0.0
    wa_pfml_tax = 0.0
    wa_cares_tax = 0.0
    if i.state == "WA":
        # No wage income tax. PFML rides the FICA wage concept capped at the SS wage
        # base PER PERSON (the caps track each other by law, TODO-247); WA Cares is
        # uncapped per person (same "identical either way, split for consistency"
        # reasoning as CA SDI above).
        # DOCUMENTED APPROXIMATION: fica_wages excludes §125 cafeteria amounts (HSA/MDV),
        # while real PFML/Cares wages generally do NOT exclude them — an HSA contributor
        # is modeled a few dollars light (~1.39% of the cafeteria amount). Accepted for
        # consistency with the CA SDI base; revisit if payroll-exact figures ever matter.
        wa_pfml_tax = (
            min(fica_wages_primary, i.ss_wage_base) * i.wa_pfml_total_rate * i.wa_pfml_employee_share
            + min(fica_wages_spouse, i.ss_wage_base) * i.wa_pfml_total_rate * i.wa_pfml_employee_share
        )
        wa_cares_tax = fica_wages_primary * i.wa_cares_rate + fica_wages_spouse * i.wa_cares_rate

    total_tax = fed_tax + ss_tax + med_tax + addl_med_tax + state_tax + wa_pfml_tax + wa_cares_tax

    # Cash flow: ER stock and GTLI are non-cash → they add to tax but not to take-home
    # MDV premiums are a cash pre-tax deduction (like trad_401k / hsa).
    # after_tax_401k is a post-tax payroll deduction (no tax benefit, but reduces take-home).
    # `mdv` already carries other_pre_tax_fica_exempt (see above), so only the Fed-only bucket
    # needs adding here — the §125 one would be double-counted if it were listed again.
    cash_pre_tax = i.trad_401k + i.other_pre_tax + i.hsa + mdv
    cash_post_tax = i.roth_401k + i.ee_stock + i.roth_ira + i.after_tax_401k + i.other_post_tax
    # take_home is a HOUSEHOLD aggregate (TODO-247): the spouse's cash wage (clamped
    # `spouse`, above) flows straight through (no per-earner deduction to net against
    # it, by locked scope).
    #
    # NOT SPLIT-INVARIANT, BY DESIGN -- distinct from fed_wages/state_wages/total_comp/
    # totalGross above, which ARE pure sums of salary + spouse and so are unchanged
    # whether a household's income is entered as one earner or split across two.
    # take_home is NOT: it nets out total_tax, and total_tax embeds ss_tax/
    # wa_pfml_tax, which are capped PER PERSON (see fica_wages_primary/_spouse above).
    # A household that splits $300k into two $150k earners pays MORE combined SS than
    # one $300k earner (two uncapped $150k bases vs. one base partly over the cap), so
    # its take_home is correctly LOWER. That is the entire point of TODO-247, not a
    # bug -- do not "fix" this back into a false take-home-is-split-invariant
    # assumption; see test_second_earner_take_home_is_not_split_invariant_by_design.
    take_home = i.salary + spouse - cash_pre_tax - cash_post_tax - total_tax

    # Employer HSA is non-cash compensation; the bonus is also compensation, so the
    # total-comp / gross / earnings figures AGGREGATE the bonus (take-home and the
    # regular paycheck do NOT). Effective rate (below) includes the bonus tax too.
    # total_comp is a HOUSEHOLD aggregate (TODO-247): +spouse.
    total_comp = i.salary + spouse + taxable_additions + i.employer_hsa + i.bonus

    # ----- Bonus: incremental (marginal) taxes stacked on top of regular wages -----
    # The bonus is NOT reduced by any payroll deduction and does NOT change any
    # wage base, take-home, or the regular tax section above.
    bonus_fed = apply_brackets(fed_taxable - unused_deductions + i.bonus, i.fed_brackets) - fed_tax
    # Bonus attributed to the PRIMARY earner only (TODO-247 locked scope: bonus is a
    # primary/household-level field, not split). It must ride the PRIMARY's own SS
    # headroom (fica_wages_primary), not the household-aggregate fica_wages — otherwise
    # a bonus would phantom-share SS cap room with the spouse's separate wages. Forced
    # by the empty-spouse byte-identity requirement (fica_wages_primary == fica_wages
    # when spouse_salary is 0).
    bonus_ss = (
        (min(fica_wages_primary + i.bonus, i.ss_wage_base) - min(fica_wages_primary, i.ss_wage_base))
        * i.ss_rate
    )
    bonus_med = i.bonus * i.medicare_rate
    # Additional Medicare stays on the COMBINED household base (unchanged) — same
    # rationale as addl_med_tax above: it's a per-return liability threshold, not per-person.
    bonus_addl = (
        max(0.0, fica_wages + i.bonus - i.addl_medicare_threshold)
        - max(0.0, fica_wages - i.addl_medicare_threshold)
    ) * i.addl_medicare_rate
    bonus_state = 0.0
    bonus_wa_pfml = 0.0
    bonus_wa_cares = 0.0
    if i.state == "WA":
        # JUDGMENT CALL (TODO-247, flagged per the spec's own instruction rather than
        # decided silently): same reasoning as bonus_ss above — WA PFML is capped at the
        # SS wage base per person, mechanically identical to SS, so the (primary-only)
        # bonus rides the PRIMARY's PFML headroom too. Byte-identical for empty
        # spouse_salary either way.
        bonus_wa_pfml = (
            min(fica_wages_primary + i.bonus, i.ss_wage_base) - min(fica_wages_primary, i.ss_wage_base)
        ) * i.wa_pfml_total_rate * i.wa_pfml_employee_share
        bonus_wa_cares = i.bonus * i.wa_cares_rate
    bonus_total = bonus_fed + bonus_ss + bonus_med + bonus_addl + bonus_state + bonus_wa_pfml + bonus_wa_cares
    bonus_net = i.bonus - bonus_total
    bonus_eff = bonus_total / i.bonus if i.bonus > 0 else 0.0
    # Supplemental-wage withholding gap: a bonus/RSU vest has federal income tax WITHHELD
    # at the flat 22% supplemental rate, but the true liability is the stacked-marginal
    # bonus_fed — so a high earner under-withholds and owes the difference at filing.
    bonus_withheld_flat = i.bonus * i.supplemental_withholding_rate
    bonus_under_withholding = bonus_fed - bonus_withheld_flat

    # ----- ESPP / RSU dispositions (share SALES) — isolated, owed at filing -----
    # ESPP qualifying: ordinary/share = min(sale−price, grant_fmv−price) (lesser-of); rest LTCG.
    # ESPP disqualifying: ordinary/share = purchase_fmv−price, whatever the sale price (Pub. 525);
    # rest cap gain or loss over the purchase FMV.
    # RSU sale: pure capital gain over the vest-date basis (vest was already W-2). The ESPP
    # ordinary portion is COMP income (ordinary rate) but NOT FICA at sale and NOT in NII.
    espp_n = i.espp_shares_sold
    espp_spread = i.espp_sale_price_per_share - i.espp_purchase_price_per_share
    if i.espp_qualifying:
        espp_ord_ps = max(0.0, min(espp_spread, i.espp_grant_fmv_per_share - i.espp_purchase_price_per_share))
        espp_cap_long = True
    else:
        espp_ord_ps = max(0.0, i.espp_purchase_fmv_per_share - i.espp_purchase_price_per_share)
        espp_cap_long = i.espp_disq_gain_long_term
    espp_ordinary = espp_ord_ps * espp_n
    espp_cap_gain = (espp_spread - espp_ord_ps) * espp_n          # signed (negative = loss)
    rsu_cap_gain = (i.rsu_sale_price_per_share - i.rsu_vest_fmv_per_share) * i.rsu_shares_sold
    disp_ordinary = espp_ordinary
    disp_st_gain = (0.0 if espp_cap_long else espp_cap_gain) + (0.0 if i.rsu_long_term else rsu_cap_gain)
    disp_lt_gain = (espp_cap_gain if espp_cap_long else 0.0) + (rsu_cap_gain if i.rsu_long_term else 0.0)
    disp_nii = espp_cap_gain + rsu_cap_gain                        # cap gains only (ESPP comp excluded from NII)

    # ----- Investment income: capital gains, qualified dividends, interest, NIIT -----
    # Investment tax settles at FILING (it is not withheld),
    # so NOTHING here touches take_home / total_tax / total_comp / any wage base. NIIT
    # uses its OWN MAGI (magi_niit, below) — deliberately distinct from the canonical
    # Roth-IRA MAGI computed after AGI, further down — so the two are never conflated.
    qual_div = min(i.qualified_dividends, i.ordinary_dividends)   # qualified ⊆ ordinary
    non_qual_div = max(0.0, i.ordinary_dividends - qual_div)
    ltcg = max(0.0, i.long_term_gains)
    stcg = max(0.0, i.short_term_gains)
    interest = max(0.0, i.taxable_interest)
    net_short = stcg + disp_st_gain
    net_long = ltcg + disp_lt_gain
    net_capital = net_short + net_long
    loss_deducted = min(max(0.0, -net_capital), i.capital_loss_limit)
    st_amount = stcg
    st_sale_amount = disp_st_gain
    lt_amount = ltcg
    lt_sale_amount = disp_lt_gain
    sale_nii = disp_nii
    if net_short < 0 or net_long < 0:
        st_sale_amount = lt_sale_amount = sale_nii = 0.0
        if net_capital < 0:
            st_amount, lt_amount = -loss_deducted, 0.0
        elif net_short < 0:
            st_amount, lt_amount = 0.0, net_capital
        else:
            st_amount, lt_amount = net_capital, 0.0
    # Ordinary-rate income stacks on ordinary taxable income (incl. ESPP comp + short-term disposition gains).
    ordinary_additions = st_amount + non_qual_div + interest + disp_ordinary + st_sale_amount
    investment_stack_base = fed_taxable - unused_deductions + max(0.0, i.bonus)
    oti = investment_stack_base + ordinary_additions
    tax_below_investments = apply_brackets(investment_stack_base, i.fed_brackets)
    ordinary_tax_with_investments = apply_brackets(oti, i.fed_brackets)
    inv_ordinary_tax = ordinary_tax_with_investments - tax_below_investments
    # Preferential income (LTCG + qualified dividends + long-term disposition gains) stacks ABOVE,
    # taxed at 0/15/20% by where it lands in the total-taxable-income stack.
    pref_income = lt_amount + qual_div + lt_sale_amount
    pti_end = oti + pref_income
    loss_used_this_year = min(loss_deducted, max(0.0, pti_end + loss_deducted))
    carry_short = max(0.0, -net_short - loss_used_this_year - max(0.0, net_long))
    carry_long = max(0.0, -net_long - max(0.0, net_short) - max(0.0, loss_used_this_year - max(0.0, -net_short)))
    ltcg_at_0 = max(0.0, min(pti_end, i.ltcg_0pct_upper) - oti)
    ltcg_at_15 = max(0.0, min(pti_end, i.ltcg_15pct_upper) - max(oti, i.ltcg_0pct_upper))
    ltcg_at_20 = max(0.0, pti_end - max(oti, i.ltcg_15pct_upper))
    ltcg_tax_at_gain_rates = ltcg_at_15 * 0.15 + ltcg_at_20 * 0.20
    ltcg_tax_at_ordinary_rates = apply_brackets(pti_end, i.fed_brackets) - ordinary_tax_with_investments
    ltcg_tax = min(ltcg_tax_at_gain_rates, ltcg_tax_at_ordinary_rates)
    # NIIT (§1411): 3.8% on the LESSER of net investment income or (MAGI − threshold).
    signed_investment_income = lt_amount + st_amount + i.ordinary_dividends + interest + sale_nii
    net_investment_income = max(0.0, signed_investment_income)
    # BUG-0104. THE BONUS BELONGS HERE AND NOT IN `fed_wages`, and the distinction is the whole
    # subtlety. `fed_wages` is a WITHHOLDING base: the bonus is deliberately excluded from it so
    # that `bonus_fed` can stack it marginally on top. Adding it to `fed_wages` would tax it twice.
    #
    # AGI and MAGI are not wage bases. They are annual income, and a bonus is ordinary W-2 Box 1
    # wages — so leaving it out understated both. Measured before the fix: salary $150,000 with a
    # $30,000 bonus reported MAGI $150,000 and a Roth cap of $7,500, when the true MAGI is
    # $180,000, above the $168,000 phase-out, and the correct cap is $0. The app was telling
    # someone they could make a contribution the IRS charges 6% a year to unwind.
    magi_niit = (fed_wages + i.bonus + signed_investment_income + disp_ordinary   # ESPP comp raises MAGI but not NII
                 - direct_hsa_deduction)
    niit = max(0.0, min(net_investment_income, max(0.0, magi_niit - i.niit_threshold)) * i.niit_rate)
    # WA capital-gains excise (filing-time, like the rest of this section): LONG-TERM
    # gains only — STCG, dividends, interest, and W-2 stock comp are out of scope.
    wa_capgains_tax = 0.0
    if i.state == "WA":
        wa_taxable_ltcg = max(0.0, (ltcg + disp_lt_gain) - i.wa_ltcg_deduction)
        wa_capgains_tax = (
            i.wa_ltcg_rate * min(wa_taxable_ltcg, i.wa_ltcg_surcharge_threshold)
            + (i.wa_ltcg_rate + i.wa_ltcg_surcharge_rate)
            * max(0.0, wa_taxable_ltcg - i.wa_ltcg_surcharge_threshold)
        )
    investment_tax = inv_ordinary_tax + ltcg_tax + niit + wa_capgains_tax
    total_investment_income = ordinary_additions + pref_income
    inv_eff = max(0.0, investment_tax) / total_investment_income if total_investment_income > 0 else 0.0

    marginal = 0.0
    if pti_end > 0:
        marginal = (find_marginal(fed_taxable, i.fed_brackets) if fed_taxable > 0
                    else i.fed_brackets[0].rate)
    # All-in marginal on the next earned wage dollar: fed bracket + FICA (+ CA when applicable).
    # This is the true wedge on a dollar of pay; the fed-only figure understates it.
    marginal_all_in = marginal + i.medicare_rate
    if fica_wages >= i.addl_medicare_threshold:
        marginal_all_in += i.addl_medicare_rate
    # SS-headroom test uses the PRIMARY's own wage base (DEC-040, locked scope): "the
    # next earned wage dollar" here means the PRIMARY earner's next dollar (this figure
    # has no per-spouse variant), so its SS-cap check must mirror bonus_ss above and use
    # fica_wages_primary, not the household aggregate fica_wages. Forced by the
    # empty-spouse byte-identity requirement (fica_wages_primary == fica_wages when
    # spouse_salary is 0, so single-filer/no-spouse output is unchanged).
    if fica_wages_primary < i.ss_wage_base:
        marginal_all_in += i.ss_rate
    if i.state == "WA":
        marginal_all_in += i.wa_cares_rate
        # JUDGMENT CALL (DEC-040 — not explicitly enumerated in the locked spec, flagged
        # per its own instruction to say so rather than decide silently): WA PFML is
        # capped at the SS wage base PER PERSON, mechanically identical to the SS
        # headroom test just above. Applying the same "primary earner's own headroom"
        # reasoning here for consistency; byte-identical for empty spouse_salary either way.
        if fica_wages_primary < i.ss_wage_base:
            marginal_all_in += i.wa_pfml_total_rate * i.wa_pfml_employee_share

    # AGI: Box-1 wages + all 1040 investment income (incl. the disposition explorer —
    # see disp_ordinary/disp_st_gain/disp_lt_gain, above), less the direct HSA deduction.
    # Equals magi_niit for the modeled inputs (no foreign-income addbacks). AGI can DIFFER
    # from the canonical Roth MAGI below only when the explorer holds a sale — see that
    # block's rationale.
    agi = (fed_wages + i.bonus + total_investment_income   # BUG-0104: Box 1 includes the bonus
           - direct_hsa_deduction)

    # ----- Roth IRA MAGI + phase-out (Single) -----
    # Canonical definition (docs/magi-canonicalization-plan.md §1, 2026-07-26, TODO-244):
    # Box-1-style federal wages + RECURRING investment income — interest, ordinary +
    # qualified dividends (i.ordinary_dividends already totals both — qual_div is a
    # subset per its own definition above), and net short/long-term capital gains from
    # the RECURRING investment inputs (ltcg, stcg), less the direct HSA deduction —
    # EXCLUDING every ESPP/RSU disposition-explorer component (disp_ordinary,
    # disp_st_gain, disp_lt_gain / disp_nii).
    #
    # Why the exclusion: the disposition section is a "what-if-I-sell" scratchpad,
    # isolated by design (see :388-392 above — nothing there touches take-home). Folding
    # an explored, hypothetical sale into eligibility MAGI would let a scratchpad entry
    # flip a REAL Roth-eligibility determination — unacceptable given the 6%/yr IRS
    # excise on an excess/ineligible contribution. AGI (above) is the filing-year
    # estimate and DOES keep disposition income; that asymmetry is the design, not a
    # bug — it's why roth_magi == agi when the explorer is empty, and why agi − roth_magi
    # is the sales' netted effect (ESPP comp plus what netting lets through) when it isn't.
    #
    # This block was formerly ABOVE the investment-income section (pre-2026-07-26) and
    # used `magi = fed_wages` only (D1 defect, TODO-244) — moved here because the
    # recurring-income terms (interest, ltcg, stcg) aren't computed until above.
    # roth_ira_max is first consumed in the return dict, well below — safe to move.
    roth_magi = (fed_wages + i.bonus + interest + i.ordinary_dividends + ltcg + stcg   # BUG-0104
                 - direct_hsa_deduction)
    if roth_magi <= i.roth_ira_phase_in:
        roth_ira_max = i.roth_ira_limit
    elif roth_magi >= i.roth_ira_phase_out:
        roth_ira_max = 0.0
    else:
        frac = (i.roth_ira_phase_out - roth_magi) / (i.roth_ira_phase_out - i.roth_ira_phase_in)
        roth_ira_max = i.roth_ira_limit * frac

    # Backdoor Roth IRA bypass: treat the phase-out as if it does not exist. Ordered
    # after roth_magi/roth_ira_max so the bypass still wins regardless of MAGI.
    if i.backdoor_roth:
        roth_ira_max = i.roth_ira_limit

    # ----- §415(c) overall annual-additions limit (mega-backdoor headroom) -----
    # Counts elective deferrals + after-tax + employer plan contributions. Excludes HSA,
    # Roth IRA, age-50 catch-up, and er_stock (taxable stock comp, not a plan addition).
    sec415c_additions = i.trad_401k + i.roth_401k + i.after_tax_401k + i.employer_401k_match
    sec415c_room = i.sec415c_limit - sec415c_additions
    sec415c_overage = max(0.0, sec415c_additions - i.sec415c_limit)

    # ----- Safe harbor / estimated tax (only meaningful once prior_year_fed_tax is entered) -----
    # Target the 110%-of-prior-year safe harbor (reliable; doesn't depend on current-year
    # completeness — see DEC-005 review). Projected federal income tax WITHHELD ≈ wage liability
    # + the 22%-flat bonus withholding. The shortfall is what to pay in quarterly estimates to
    # avoid the §6654 underpayment penalty. The 90%-of-current path is reported only as a caveated
    # secondary (it relies on income this tool may not fully capture).
    # FEDERAL only: the WA capital-gains excise inside investment_tax is a STATE tax and
    # must not inflate the federal safe-harbor target (review finding, 2026-07-09).
    current_total_fed = fed_tax + bonus_fed + (investment_tax - wa_capgains_tax)
    fed_withholding = fed_tax + bonus_withheld_flat
    safe_harbor_target = i.prior_year_fed_tax * i.safe_harbor_rate
    safe_harbor_shortfall = max(0.0, safe_harbor_target - fed_withholding)

    # Effective rate over total comp INCLUDING the bonus and the tax on it.
    effective = (total_tax + bonus_total) / total_comp if total_comp > 0 else 0.0

    return {
        "inputs": {
            "salary": i.salary,
            # Echoes the CLAMPED value (finding D), not the raw i.spouse_salary — a
            # negative spouse_salary is fully inert (see `spouse = max(0.0, ...)`
            # above), so echoing it back unclamped would misreport it as having had
            # an effect it never had.
            "spouseSalary": spouse,
            "trad401k": i.trad_401k,
            "roth401k": i.roth_401k,
            "hsa": i.hsa,
            "employerHsa": i.employer_hsa,
            "medical": i.medical,
            "dental": i.dental,
            "vision": i.vision,
            "hsaCoverage": i.hsa_coverage,
            "eeStock": i.ee_stock,
            "erStock": i.er_stock,
            "gtli": i.gtli,
            "rothIra": i.roth_ira,
            "state": i.state,
            "bonus": i.bonus,
            "afterTax401k": i.after_tax_401k,
            "backdoorRoth": i.backdoor_roth,
        },
        "wages": {
            "fedWages": fed_wages,
            "fedTaxable": fed_taxable,
            "ficaWages": fica_wages,              # HOUSEHOLD aggregate — unchanged meaning
            "ficaWagesPrimary": fica_wages_primary,  # TODO-247: primary earner's own base
            "ficaWagesSpouse": fica_wages_spouse,    # TODO-247: spouse's own base
            # Was "caWages". The concept — wages subject to a state income tax — outlives
            # California; the name was the only part specific to it.
            "stateWages": state_wages,
            "stateTaxable": state_taxable,
        },
        "taxes": {
            "fedTax": fed_tax,
            "ssTax": ss_tax,
            "medTax": med_tax,
            "addlMedTax": addl_med_tax,
            "stateTax": state_tax,
            "waPfmlTax": wa_pfml_tax,
            "waCaresTax": wa_cares_tax,
            "totalTax": total_tax,
        },
        "cash": {
            # PRIMARY-ONLY (TODO-247): unlike "wages"/"cash".totalGross/totalComp/
            # takeHome above, which are HOUSEHOLD aggregates (+ spouse), this field
            # never gained spouse_salary — it is, and always was, "your own" cash
            # salary. Any future Python consumer of this dict (reports, add-on,
            # tracking) must read cash.totalGross / the "inputs".spouseSalary field
            # for household gross, not this one. (index.html carries the equivalent
            # JS-side note; see householdCashSalary() there.)
            "salary": i.salary,
            "trad401k": i.trad_401k,
            "roth401k": i.roth_401k,
            "hsa": i.hsa,
            "employerHsa": i.employer_hsa,
            "medical": i.medical,
            "dental": i.dental,
            "vision": i.vision,
            "mdv": mdv,
            "eeStock": i.ee_stock,
            "erStock": i.er_stock,
            "gtli": i.gtli,
            "rothIra": i.roth_ira,
            "afterTax401k": i.after_tax_401k,
            "cashPreTax": cash_pre_tax,
            "cashPostTax": cash_post_tax,
            "takeHome": take_home,
            "totalComp": total_comp,
            # Summary lines for the paycheck view:
            "totalGross": i.salary + spouse + taxable_additions + i.bonus,   # gross taxable wages incl. bonus; HOUSEHOLD aggregate (TODO-247)
            "totalEarnings": total_comp,                            # full economic value incl. employer HSA + bonus
            "totalDeductions": cash_pre_tax + cash_post_tax,   # all pre-tax + post-tax payroll deductions
        },
        "limits": {
            "hsaLegal": hsa_legal,
            "hsaEmployee": hsa_employee_cap,
            "hsaCoverage": i.hsa_coverage,
            "rothIraLimit": i.roth_ira_limit,
            "rothIraMax": roth_ira_max,
            "rothIraPhaseIn": i.roth_ira_phase_in,
            "rothIraPhaseOut": i.roth_ira_phase_out,
            "rothIraMagi": roth_magi,
            "agi": agi,
            # §415(c) overall annual-additions limit (mega-backdoor headroom).
            "sec415cLimit": i.sec415c_limit,
            "sec415cAdditions": sec415c_additions,
            "sec415cRoom": sec415c_room,            # negative ⇒ over the limit
            "sec415cOverage": sec415c_overage,      # 0 when compliant
        },
        "rates": {
            "effRate": effective,
            "marginal": marginal,
            "marginalAllIn": marginal_all_in,
        },
        # Bonus section: all values are zero when no bonus was provided.
        # Not part of take-home, taxes or any wage base. Investment income is taxed on top of the bonus.
        "bonus": {
            "gross": i.bonus,
            "fedTax": bonus_fed,
            "ssTax": bonus_ss,
            "medTax": bonus_med,
            "addlMedTax": bonus_addl,
            "stateTax": bonus_state,
            "waPfmlTax": bonus_wa_pfml,
            "waCaresTax": bonus_wa_cares,
            "totalTax": bonus_total,
            "net": bonus_net,
            "effectiveRate": bonus_eff,
            # Supplemental-wage withholding gap (federal income tax only): flat 22%
            # withheld vs. the true stacked-marginal liability → owed at filing.
            "withheldFlat": bonus_withheld_flat,
            "underWithholding": bonus_under_withholding,
        },
        # Investment income: ISOLATED — taxed at filing, NOT withheld. Does not affect
        # take-home, total tax, or any wage base above. All zero when no inputs given.
        "investment": {
            "longTermGains": i.long_term_gains,
            "shortTermGains": i.short_term_gains,
            "qualifiedDividends": i.qualified_dividends,
            "ordinaryDividends": i.ordinary_dividends,
            "taxableInterest": i.taxable_interest,
            "ordinaryAdditions": ordinary_additions,        # netted short-term (may be < 0) + non-qual div + interest + ESPP
            "preferentialIncome": pref_income,              # netted LTCG + qualified dividends
            "netInvestmentIncome": net_investment_income,
            "magiNiit": magi_niit,
            "ltcgAt0": ltcg_at_0,
            "ltcgAt15": ltcg_at_15,
            "ltcgAt20": ltcg_at_20,
            "ordinaryPortionTax": inv_ordinary_tax,
            "ltcgTax": ltcg_tax,
            "niit": niit,
            "waCapGainsTax": wa_capgains_tax,
            "totalInvestmentTax": investment_tax,
            "effectiveRate": inv_eff,
            "capitalLoss": {
                "netShortTerm": net_short,
                "netLongTerm": net_long,
                "deducted": loss_deducted,
                "carryShortTerm": carry_short,
                "carryLongTerm": carry_long,
                "carryForward": carry_short + carry_long,
            },
        },
        # ESPP / RSU share sales. Amounts feed the investment section above; zero by default.
        "dispositions": {
            "espp": {
                "sharesSold": i.espp_shares_sold,
                "qualifying": i.espp_qualifying,
                "ordinaryIncome": espp_ordinary,       # comp income at ordinary rates (not FICA, not NII)
                "capitalGain": espp_cap_gain,          # signed
                "capitalGainLongTerm": espp_cap_long,
            },
            "rsu": {
                "sharesSold": i.rsu_shares_sold,
                "capitalGain": rsu_cap_gain,           # signed
                "capitalGainLongTerm": i.rsu_long_term,
            },
            "addedOrdinaryIncome": disp_ordinary,
            "addedShortTermGain": disp_st_gain,
            "addedLongTermGain": disp_lt_gain,
        },
        # Safe harbor / estimated tax. Only actionable when prior-year tax is provided.
        "safeHarbor": {
            "priorYearFedTax": i.prior_year_fed_tax,
            "rate": i.safe_harbor_rate,
            "target": safe_harbor_target,              # 110% (or 100%) of prior-year federal tax
            "projectedWithholding": fed_withholding,   # wage liability + 22%-flat bonus withholding
            "shortfall": safe_harbor_shortfall,        # pay this in estimates to be safe-harbored
            "quarterly": safe_harbor_shortfall / 4,
            "currentTotalFed": current_total_fed,
            "ninetyPctCurrent": 0.90 * current_total_fed,   # caveated secondary (incomplete income)
        },
    }


__all__ = [
    "Bracket",
    "Inputs",
    "FilingStatus",
    "DEFAULT_FED_BRACKETS",
    "MFJ_FED_BRACKETS",
    "FILING_STATUS_OVERRIDES",
    "apply_brackets",
    "find_marginal",
    "calculate",
]
