# Nylocas training — resume handoff

## Strategy 2 partner cleanup, 28 November 2026

Use `::nylobot range 2` or `::nylobot mage 2` for the revised human-partner playtest. Shared mages split north to the ranger and south to the mage when both sides are equally early. After east 30 dies, the mage casts until the first wave-28 small expiry. It can hand the last shared mage to the ranger up to eight ticks early to work on multiple melee targets. It can defer a sole uncovered melee to save travel. The ranger clears ranged targets first.

The selected pair completed all 200 reserved native rooms. Compared with the previous Strategy 2 on the same seeds, rooms ending with two or more uncovered fresh melees fell from 73 to 41. Eligible mean boss time rose from 3:11.61 to 3:12.55 and P95 from 3:16.8 to 3:19.2. The pair met 3:22 in 199/200 rooms. Seed 112829204 is a residual case with eight uncovered melees left together. The selected source, native trace and trial CSV are in `.state/simulations/strategy2-partner-cleanup-holdout200/`; `.state/simulations/strategy2-partner-cleanup-control200/` contains the paired control. [Training results and replay instructions](nylocas-strategy-2-training.md#partner-cleanup-comparison)

## Previous Strategy 2 checkpoint, 28 November 2026

Jordan asked to finish the running comparisons and pause training. The working tree contains the validated ranger and mage policies. Use `::nylobot range 2`, `::nylobot mage 2` or `::nylobot spectate 2` to run them. Omitting the number selects strategy 1. A 100-seed replay of strategy 1 matched every recorded gameplay column of the original control.

The retained strategy 2 checkpoint completed 500/500 fresh rooms and reached boss spawn by 3:22 in 494 (98.8%). The 488 rooms with zero wave-19 stalls averaged 3:11.81. P5 was 3:04.8 and P95 was 3:19.2. The outstanding goals are a 3:09 eligible mean and a 3:16.8 eligible P95. All 500 rangers spent their three specials as assigned. Both the working policy and the native adapter were saved in `.state/simulations/strategy2-goal-repairs-independent500/`. The per-seed table includes that run as `resumed-repairs-independent500`. [Training results and replay command](nylocas-strategy-2-training.md) · [Per-seed data](research/nylocas/strategy-2-2026-11-28.csv)

On the next training request, use the retained pair as the control. Wave 21 delayed admission to 22 in 158 of the 488 eligible rooms. Follow those rooms through cleanup when evaluating changes. The original movement and mandatory parent attacks performed better than moving toward every firing tile during cooldown or taking an extra two-target scythe after the wave-21 barrage. Compare changes on matched seeds first, then use fresh seeds to check all three time targets.

For a focused replay, seed `156337459231358` reached the first admission check after wave 24 with exactly 24 bodies at tick 204. At tick 198 the mage was ready and adjacent to melee child 139 with 8 HP. A sulphur-blade attack could have landed before the check and still left the mage ready for its east-24 scythe at tick 202. This is an opportunity from the trace. Its effect on room time still needs a native comparison. The local gate audit is in `.state/simulations/strategy2-mage-random300-gate-audit/handoff.json`.

## Earlier strategy 1 checkpoint

Subsequent commit request: rsmod local checkpoint `21cccf08de8ccaab52e08f1423460393d9f5ca8f` on `nylocas-training-v2`; parent commit records the submodule and training evidence. Training remains paused. See [the commit-aware handoff](nylocas-training-handoff-2026-11-25.md).

Jordan explicitly asked to finish the current experiment and wrap up. **Training is paused. No Gradle job remains and no new training batch should start without explicit resume.** Read the concise [25 November handoff](nylocas-training-handoff-2026-11-25.md) first; the older queue/status sections below are historical.

Canonical source still matches `training-v4-retained-timestamp-combined-checkpoint/policy-source`: normal500 average3:15.252980,min3:04.8,max3:28.8;453eligible/47wave19exclusions,452/500(90.4%)all rooms by3:22. Mage ready-Magic V1 has separate500validation and49native checks but is **not retained**. Final mixed-cleave200: average3:15.645405,min3:04.8,max3:31.2;185eligible/15excluded,178/200(89%)timely. Its useful-fresh cleanup NULL protection worked in this cohort, while fresh expiry increased; it needs independent validation and remains isolated. Goals are not met.

All uncommitted work and original guidance entries remain. Final Python55tests pass with4skipped; current retained350 strategy checks and native46, experimental MageV1 364/native49. Exact candidate paths, residual failures, evidence, commands and priority leads are in the new handoff and role stop-state notes.

Resumed on **25 November 2026** from Jordan's handoff. Branch: `nylocas-training-v2`. Work is uncommitted in the parent repository **and** the `upstream/rsmod` submodule. Preserve both working trees and the original untracked strategy/brief files.

Prior checkpoint (before this active session): shared-flight claims, Jordan’s explicit ranger corrections, idle-only mage pipe assistance and first19-parent minimum age3 are canonical. The age3 change has selection100, validation200 and genuinely fresh200 comparisons. Coordinated west19 follow-up, earlier staging, ranger west18 priority, terminal cleanup assistance and the recorded east19 Shadow opening did not improve the benchmark. The historical results below remain measurements of their saved sources.

Start by reading [Jordan's editable guidance](nylocas-training-guidance.md), [the original brief](../nylo-training.md), [mage notes](../mage-strategy.md) and [range notes](../range-strategy.md). Update the handoff as work resumes; preserve Jordan's guidance.

## Current retained checkpoint and active training

Canonical nine Java files now match `.state/simulations/training-v4-retained-timestamp-combined-checkpoint/policy-source` (the validated corrected combined timestamp candidate). Before promotion, all nine matched the separately validated provisional-claim source; the complete prior source, both repository diffs/status and guidance snapshot are preserved in this checkpoint. Only MageStrategy.java and RangerStrategy.java differ from that preceding canonical tree. No engine, damage, caps, resources or loadout rules changed. All other uncommitted work remains.

Retained normal validation is200plus independent fresh300: **500/500 complete, zero deaths; reported mean3:15.252980, minimum3:04.80, maximum3:28.80;453eligible/47wave19failure exclusions. All-room reliability452/500=90.4%within3:22**, rawP95 3:26.4. The3:09average gap is6.252980seconds;95%would require23more of these500rooms within3:22. Role checks350/350 (four separately pending behaviors excluded explicitly), native46/46 including two real-map LOS rows, Python53/53with4skipped before the latest dim-counter regression, which separately passes5/5. Goals are NOT achieved; training continues.

Corrected500dim audit has0dimmedprimary attacks. Required23South/24South/24West/24East/25West die500/500;26West499dead/1MageNULL survivor. Both12packets,21barrage and22Dinh are preserved. Fresh300hasone missingSouth30chin because both targets born at260become intentionallydimmed atactual31tick264 (cutoff260), before their rangewindow265; this is not refusal/food/movement. Native Ranger31lane-rangers alive atpermanentMelee:0/300.

Root runs only one Gradle job: optional23East sparePIPE native200is active (`training-v4-timestamp-combined-optional-east23-pipe-random-200`, seeds121903063071120–121903063071319). Late24East recovery200finished with186eligible/14excluded, mean3:15.15,min3:04.8,max3:28.8; audits pending. Next is Mage readyMagic versus moving-melee chase, followed by Ranger actual30fresh partnerNULL rescue. All candidates remain isolated and require behavioral audit plus fresh validation before further retention. EarlyWest18Eye5 remains a separate promising pre31 hypothesis; its historical19/200wave19failure result is unresolved.

The sections below preserve earlier progress and experimental context. Their old “current”, “running”, “pending clarification” and canonical statements describe their historical checkpoint; this section and inspected source govern resumption.

## Active timestamp dim correction — user clarification received

Current native queue: corrected combined timestamp dim fresh300 (`training-v4-timestamp-dim29-and-28plus16-fresh-300`, seeds74504266803060–74504266803359). First combined200 completes200/200:186eligible/14excluded19failures, average3:15.445161,min3:04.80,max3:28.80;181/200(90.5%)by3:22. Timestamp audit:0dimmedprimary,107rooms affected by extraoffset,44undimmedexpiryrooms,60madeexpiry/6ties/134freshlast. Different intentionally ignored populations mean fewer fresh expiries is not by itself a speed/behavior improvement.

Active role investigations: Ranger actual30fresh partnerNULL rescue (current rescuepriority starts31); Mage cleanup moving-melee chase versus already serviceable magic, with native map-ray verification requested. A separate required24East lifecycle recovery candidate passes361checks with3focused control failures and awaits native measurement. None is canonical.

Jordan confirmed that later splits remain fresh: wave29spawn240does not dim a split born252. Corrected29dim is inclusive actualbirth≤actualspawn29, not the entire wave29birth label. Bothdims use max(actualspawn29,actualspawn28+16), activated actual31. The glossary and original brief now record this definition. Prior whole-wave-label dim cohorts below are historical measurements, not validation of the intended definition. Canonical cleanup strategy remains retainedSouth20 plus the separate validated provisional-claim API/native fix.

Two new isolated candidates use the same349parent-lifecycle base: `.state/simulations/training-v4-candidate-timestamp-dim29-control` and `training-v4-candidate-timestamp-dim29-and-28plus16`. Main selection, NULLrescue, idle helpers and final-target assistance now use timestamp freshness, including later29splits. Both complete candidate role suites pass350checks after reconciling old whole-wave fixtures with explicit timestamps. The new10-case Mage freshness matrix and34focused Ranger cleanup checks also pass. No max-hit metric will be used. Corrected29-only native200completed200/200:182eligible/18wave19failures, mean3:15.349451,min3:07.20,max3:26.40;179/200(89.5%)allrooms by3:22. Timestamp-aware audit finds0dimmedprimary attacks,235legitimate birth≤29primaries during31,99rooms with undimmed expiry,25madeexpiry and11ties. Newfresh targets reaching expiry are a priority investigation. Combinedtimestamp200nowruns using fresh independent randomness; source and adapter match except the additionaloffsetpredicate.

Historicalparent-lifecycle normal500:453eligible/47wave19failure rooms, reportedaverage3:15.427815,min3:04.80,max3:28.80;447/500(89.4%)allrooms by3:22. One required24East remains Mage-available/unhit (fresh300 seed68515107335293,parent136); separate26West survivors are MageNULL. These correctness gaps and the timing goals remain unresolved.

Independent pre31 earlyWest18Eye5 native200completed200/200:181eligible/19wave19failures, average3:15.85,min3:07.20,max3:31.20;176/200(88%)allrooms by3:22. This historicalpost31dim cohort is useful specifically for wave19behavior, not as a correctedtimestampbenchmark. Ranger is auditing the observed phase19opportunities. Root alone runs Gradle, serialized; all new cohorts use fresh randomized seeds. Training continues.

## Current validation — west30parent lifecycle

The normal modern-API cleanup control200 completes200/200,184eligible/16wave19failures, reportedmean **3:15.30**, min **3:04.80**, max **3:31.20**;179/200(89.5%)by3:22. Its source is `training-v4-candidate-cooperation-early29-separated-claims-combined-dims`; these are not pooled with older adapter hashes.

A single Mageparent-lifecycle candidate adds permanentMELEE26+30Westtakeover and otherwise-idle cooldownapproach on that exactcontrol; other8Java files matchbyte-for-byte.349checks pass. Firstnative200 completes200/200,179eligible/21failures, reportedmean **3:15.418994**, min **3:04.80**, max **3:28.80**;180/200(90%)by3:22. Do not rank the0.12secondmean difference as decisive. Fresh300same-source validation now runs at `training-v4-west30-parent-lifecycle-fresh-300`, seeds68515107335048–68515107335347. Intended retention only after independent validation, native checks and behavioral audit; no cleanup strategy candidate has been copied into canonical yet.

Mage is researching the latest dimmed-small expiry floor and parent origins, including27EastMAGIC/Melee humanEye service during28, to distinguish unserved fresh work from slowrooms already constrained by ignored children. Ranger is investigating earlyWest18Eye5 and27Eastpre31NULLbackup as separate hypotheses; neither is in the349candidate. Native caps, resources, damage and dim semantics are preserved. Training continues until the stated goals or an explicit stop.

## Current canonical API/native correction and native queue

Canonical strategy behavior is still retainedSouth20, with a new Ranger model/API field `provisionalClaimUntil` and the native controller reserving that timestamp separately from real queued damage. It no longer overwrites `pendingDamage`/physical claim metadata during same-cycle Mage planning. Current canonical nine files match `.state/simulations/training-v4-separated-provisional-claim-change/policy-source`, not the older exacthash retainedSouth20 checkpoint. The change saves both before/after sources and patches; all historical measured candidates remain immutable. Reason: native seed84567516980367/tick314 lost a known0 own flight under the provisional Mage claim and refused permissible final-target assistance. New5-case contract covers last/nonlast, knownlethal, unknownown flight and future beam claim expiry. Native suite44/44 passes.

Latest early29+cooperation+combineddims200 (pre-separation adapter):200complete,185eligible/15excluded, mean3:15.593514,min3:04.80,max3:33.60;173/200(86.5%)by3:22. Normal cooperation29-only200:200complete,188eligible/12excluded,mean3:15.421277,min3:07.20,max3:31.20;180/200(90%)by3:22. These are independent-seed experiments, not promoted strategy changes.

The modern-API control candidate `.state/simulations/training-v4-candidate-cooperation-early29-separated-claims-combined-dims/policy-source` passes334checks. Its normal200native trial is running at `training-v4-cleanup-early29-separated-claims-random-200`. Do not pool its metrics with the preceding200: adapter/model hashes changed. Otherwiseidentical modern29-only candidate is prepared at `training-v4-candidate-cooperation-separated-claims-dim29`.

Mage is composing a single isolated30Westparent-lifecycle delta on the current moderncontrol: permanentMELEE26+ takeover priority when ownEast30/31and NULL rescue work is clear, plus cooldownapproach for otherwiseidle parents. This is a conservative native-recovery extrapolation (no Mage30West primary in vetted46/42corpora), with exact normalwitnesses and separate red/green checks; rootwilltest fresh200 before freshvalidation. Ranger is investigating the still-unmet zero-wave19failure requirement using exact cap snapshots and the isolated earlyWest18Eye5 eligibility. No native cap, hit rolls, supplies, loadouts or expiry rules are changed. OneGradlejob; no more max-hit litmus for28+16dim.

## Current native queue and cleanup behavior

Latest instruction: ignore the max-hit3:02.4metric when assessing28+16; normal randomized metrics decide. First cooperation+combineddims200 completes200/200,183eligible/17wave19failures, reportedmean **3:16.380328**, minimum **3:04.80**, maximum **3:26.40**;171/200(85.5%)by3:22. Dim-aware audit has0dimmed primary violations,10/200rooms with undimmed expiry versus26/200in the first combineddim control; independent seeds mean this is behavioral evidence, not a paired causal estimate. Makingdimexpiry91/200, same-tick16,undimmedlast93. Canonical unchanged.

Otherwiseidentical cooperation29-only variant passes317checks and its200-room native comparison is running (`training-v4-cooperation-dim29-random-200`). Next candidate `.state/simulations/training-v4-candidate-cooperation-early29-on-combined-dims/policy-source` adds only removal of the experimental actual30-only gate for the assignedSouth29parent.329checks pass, including updated candidate-local legacy expectation permitting a real29attack while preserving unknown30spawn and actual31dim. Vetted human first29South attacks occur actual29in19/46,30in23,31in4; normal retained seed257451351778366/tick260 supplies the ready/nearby refusal witness. Native early29trial is pending. Keep all policy snapshots separate until independently validated; do not treat any experimental tree as canonical.

## Latest metric correction —28+16dim

Jordan explicitly says not to use the3:02.4max-hit metric for28+16dim because that time is difficult with the dim. This supersedes the prior general litmus for this experiment/comparisons. Preserve diagnostic results as history, but make no acceptance/rejection decision from them and run no more max-hit cohorts for this dim. Evaluate normal randomized average/min/max,95%of all rooms by3:22and dim-aware expiry; intentionally ignored targets are not refusal bugs. Both role agents informed. Normal cooperation+combineddims200 continues; training is active.

## Latest measured cleanup experiments

Training remains active. The requested combineddims (29OR28+16, activationactual31) completed500/500normal rooms in200+fresh300 with identical policy/adapter/fixture and disjoint random ranges:474eligible/26wave19failures, reportedaverage **3:16.197468**, min **3:04.80**, max **3:33.60**,430/500(86%)by3:22, rawP95 3:26.4. Fresh29-only matched-fixture control500:450eligible/50failures, average **3:16.064**, min **3:04.80**, max **3:31.20**,424/500(84.8%)by3:22, rawP95 3:28.8. The0.133secondmean difference is small; pre31/wave19 variations are independent-seed effects because policies change onlyactual31.

Separate max-hit controls:29-only100 completes100, mean3:02.256,min2:57.60,max3:09.60,81/100≤3:02.4; combineddims100 completes100, mean3:05.472,min2:57.60,max3:12.00,14/100≤3:02.4. Combineddim newlyignores30/31targets in78/100diagnostic rooms and lets newlydimmed bigs expire in28. Diagnostic mode is not a policy input and never enters normal benchmarks. No dim candidate is canonical yet; inspect native identities rather than declaring a small normalmean ranking decisive.

New joint candidate `.state/simulations/training-v4-candidate-cooperation-on-combined-dims/policy-source` composes both-role partnerNULL priority, literal-last unknown/nonlethal partner-claim release, Ranger idle normalclaws and Mage idle normalPipe/Scythe-parent help. Dim remains hard before all rescue/fallbacks; literal-last count includes dimmed living NPCs.325checks pass, with four explicit unrelated pending ranger behaviors excluded. Candidate-local namedEast31helper fixture adds an ignored old living body to retain packet protection when it is not literally last; the last-target exception remains separately tested. Native200 currently running at `training-v4-cooperation-combined-dims-random-200`. An otherwiseidentical29-only candidate is prepared at `training-v4-candidate-cooperation-on-dim29` for comparison; it has not yet been compiled/tested independently. Canonical still matches retainedSouth20.

Portable evidence and hashes: `docs/research/nylocas/training-v2/cleanup-session-2026-11-25/manifest.json`. New dim-aware trace audit is `tools/research/nylocas_cleanup_dim_audit.py`;3regressions pass, fullPython52tests pass with4skipped. Keepfreshseeds, finite normal combat/loadouts and oneGradlejob.

## Active dim experiment —29plus28+16

User-defined dim terminology is inGLOSSARY.md and the brief. Jordan explicitly requested testing28+16 and then clarified to apply **both29and28+16 dims**. New immutable candidate `.state/simulations/training-v4-candidate-dim29-and-28plus16/policy-source` adds the birthtime cutoff to currentcanonical only, activated atactual31; filters also remove dimmed reservations/cluster contributors. Eight targeted checks pass. Fresh29control200 completes200/200;181eligible/19excluded, reportedavg3:16.097238,min3:07.20,max3:31.20,174/200(87%)by3:22. Combineddims200 running next with freshly randomized seeds, oneGradlejob. Canonical remains retainedSouth20; no retention decision yet. Rescue/idle helpers remain isolated for later controlled validation. Training is active; prior pause notes are historical.

## Training resumed — cleanup reliability focus

Jordan explicitly resumed training after the review: “return to training with the goal of cleaning up the slow tail end of rooms to boost the average up”. The earlier pause descriptions below are historical and no longer prohibit training. Both ranger and mage role agents have resumed. Current source was inspected and still matches retainedSouth20; a fresh preservation checkpoint is `.state/simulations/training-v4-cleanup-resume-control/`, including both tracked diffs/status, current policy/native/test source and the latest user guidance.

Primary focus: legal fresh30/31survivors left idle, partnerNULL priority, final-target cooperation, cleanup movement and making expiry. Measure at least95% of ALL trials by3:22, preserve original3:09average target; exclude whole wave19failure rooms only from the reported average and count them as hard policy failures. Starting metrics:470eligible/30excluded, average3:16.171915, eligible min3:04.80/max3:31.20;440/500(88%)all rooms within3:22, P95 3:26.4. Keep ordinary randomized damage, finite supplies, specified loadouts, actual31cutoff, oneGradlejob, fresh seed ranges and independent validation. Do not stop because a candidate or batch finishes.

## Latest reliability objective — cleanup and95% by3:22

Jordan identifies cleanup as the main opportunity for reducing slow boss spawns and adds **at least95% of all rooms at3:22 or faster**. Retain the3:09reported-average and zero-wave19failure goals. The timing reliability denominator includes all trials; the wave19exclusion applies only to the reported average. Current retainedSouth20: **440/500(88%)** meet202seconds,60late, P95 **3:26.40**. At500trials the target requires475timely rooms;35more than current.40of60late rooms have no wave19stall. Prioritize legal fresh-target service, partnerNULL rescue, last-target cooperation and making expiry; validate under normal randomness/resources. See review question6 and appended guidance. Training remains paused; no new simulations or policy fixes were made for this clarification.

## Latest coordination clarification — partner NULL and final target

Jordan requires both bots to track the other player's per-NPC NULL state and prioritize rescuing targets the partner cannot damage, including when paired with a human. Last-living-target double-ups are acceptable; ordinary ownership/anti-overlap rules must not alone cause inactivity. Native observations already populate both `partnerNulled` fields, but comprehensive strategy priority and last-target claim exceptions remain unimplemented/unvalidated. See review question5 and the appended guidance. Preserve ownNULL/native restrictions and the settled actual31 cutoff. Training remains paused.

## Latest cleanup observation — live targets left idle

Jordan observed that a bot sometimes does not hit a living nylo. The exact observation and review checks are appended to the guidance; all original guidance text is preserved in place and in a snapshot linked from review question4. The original session checksum therefore no longer matches the intentionally appended file. Prioritize unexplained refusal to attack or approach a legal fresh target, including useful partner assistance. Check exact native constraints and queued damage before attributing refusal to strategy. Existing idle-helper candidates remain experimental; no fix has been retained for this new observation. Training remains paused.

## Latest review correction — wave-19 stalls

Jordan states that **any wave-19 stall is a policy mistake and must be prevented**. Exclude entire affected rooms from the reported boss-spawn average; do not merely subtract stall time. Always show excluded rooms as policy failures (target zero), retain raw all-room results, and preserve death/completion/consistency denominators. This changes reporting, not encounter admission rules. Current retainedSouth20: **470 eligible /30 excluded of500**, reported average **3:16.171915**, eligible minimum **3:04.80**, eligible maximum **3:31.20**; historical raw mean3:16.704 remains intact. See [the review log](nylocas-performance-review-questions.md) and its recomputed report. Targeted existing-trace investigation is underway; no policy prevention fix is implemented yet. Broader training remains paused.

## Paused for reflection — latest state

Jordan's subsequent review questions are recorded in [the performance review question log](nylocas-performance-review-questions.md) for reuse when assessing future runs. Answering and documenting questions does not resume training.

Jordan explicitly paused training to reflect. **Do not restart until Jordan explicitly resumes.** Both role agents were interrupted; the last simulation had already completed, and no Gradle simulation remains running. No new fixes, retention decisions or simulations were performed after the pause. Preserve all partial candidate work and Jordan's guidance.

Canonical remains **retainedSouth20**, checkpoint `.state/simulations/training-v3-retained-south20-checkpoint/policy-source`, validated500/500: **3:16.704 average,3:04.80 minimum,3:38.40 maximum**. Mean pre-cap2.49, complete transition322/500(64.4%), average gap7.704seconds. Native regression suite44/44, Python45tests with4skipped. Guidance checksum remains unchanged.

Recent additional experiments are **not canonical**:

| Cohort | Completed | Average | Minimum | Maximum | State |
|---|---:|---:|---:|---:|---|
| Movement200 + fresh300 | 500/500 | 3:16.84 | 3:07.20 | 3:43.20 | Same movement source; separate from South20 correction; combined validation pending |
| Ranger cleanup-intent200 | 200/200 | 3:16.152 | 3:04.80 | 3:43.20 | Guidance/forecast audit clean |
| Ranger both-intents200 | 200/200 | 3:16.644 | 3:07.20 | 3:36.00 | Pre-cap newer-split delta added; audits started |
| Packet/singleton200 | 200/200 | 3:17.244 | 3:07.20 | 3:48.00 | All12/21/22packets;16Ranger claws +2Mage pipe literal helpers; food-delayed17 recovery not represented |
| West11first9 200 | 200/200 | 3:17.244 | 3:07.20 | 3:33.60 |65splits before13;120after,15same tick; fresh validation pending |
| Mage idle ranged cleanup200 | 200/200 | 3:17.256 | 3:07.20 | 3:38.40 | Last completed batch; behavior audit not yet run |

All above use fresh random seed ranges, normal damage/resources, HP99, specified gear and serialized Gradle. Small cohort mean differences are not rejection criteria. Source and adapter hashes are recorded per run. Earlier age29 max-hit diagnostic100 (before retainedSouth20) measured3:01.872 average/min2:57.60/max3:07.20;92/100≤3:02.4, pre-cap0. It remains separate from normal benchmarks.

A joint review source is assembled at `.state/simulations/training-v3-candidate-guidance-joint-review/policy-source`: retainedSouth20 + movement + bothRangerintent corrections + packet/singletons + MageidleRANGE helper. **It has not yet been jointly compiled or native-tested; do not copy it wholesale into canonical.** Original literal-singleton probes need separate broader-helper assertions; preserve their archived proof. Broader Ranger idleMELEE helper was being prepared from vetted human/native witnesses when interrupted; inspect actual partial source and tests before using it. Mage South29 moving-target return margin investigation was also pending. Conservative West20melee backup and conditional4tickSouth20Sulphur modifiers are isolated on coherent source and untested natively. No user guidance entries were modified.

Main reflection: guidance mistakes now have concrete native witnesses and deterministic checks, while randomized500 validates the retained policy. Remaining speed/consistency gaps are substantial: usually≤1pre-cap is not met; transition64.4% is incomplete; late fresh30parents can survive their flicker and expire, creating fresh31children. The380tick experimental tail traced to missedSouth29 and an untouched30West parent, not a failure of its eventual singleton helper. Prioritize phase coverage and failure recovery, then validate combined corrections on fresh rooms; do not chase minor independent-cohort mean rankings.

## Active guidance-focused session — 25 November 2026

Jordan explicitly restarted training and then clarified three priorities: heavily focus on the mistakes in `nylocas-training-guidance.md`; use newly randomized seed ranges and do not reject a strategy for small between-batch gains/losses; report average, minimum and maximum boss spawn. The additional always-max-hit litmus is **almost every room ≤304 ticks / 3:02.4**. It is diagnostic only; randomized damage remains the training benchmark. Policies receive no flag for diagnostic mode.

Two role agents are active. Initial source/control and both repositories' tracked patches/status are preserved under `.state/simulations/training-v3-resume-control/`. Jordan's guidance file is unchanged and its initial checksum is recorded there. The full guidance release was retained after its independent500-room validation. At retention all nine canonical Java files exactly matched that measured snapshot; all prior uncommitted work remains. The subsequent forecast API/native observation implementation has now passed its500-room validation and enabled live/harness defaults; the latest active experiment section below supersedes this earlier checkpoint. Inspect current source and explicit run metadata rather than assuming the retained checkpoint is the latest experimental implementation. Native utilities prohibit renewal-driven SBS, use confirmed five-tick windows, and protect the entire12packet before ancient staging. Later scratch/required-parent recovery and queued-damage candidates remain experimental. Training is ongoing; goals remain unmet.

| Cohort | Damage / policy | Complete | Average | Minimum | Maximum | Status |
|---|---|---:|---:|---:|---:|---|
| Retained seeds131–630 | Random / canonical age3 | 500/500 | 3:20.6496 | 3:09.60 | 3:45.60 | Prior canonical benchmark |
| `training-v3-control-631-100-retry` | Random / same canonical | 100/100 | 3:21.768 | 3:09.60 | 3:38.40 | Started before new randomized-seed instruction; historical control |
| `training-v3-ranger-guidance-random-505139299904-100` | Random / prohibit all small bows except birth1/2 | 100/100 | 3:19.224 | 3:07.20 | 3:33.60 | Fresh independently randomized cohort; behavior correction, no paired speed claim |
| `training-v3-combined-guidance-random-100` | Random / full ranger + mage order + utility corrections | 100/100 | 3:19.368 | 3:07.20 | 3:36.00 | First combined behavior check; continued investigation |
| `training-v3-control-maxhit-diagnostic-100` | **Max-hit diagnostic** / prior canonical | 100/100 | 3:02.616 | 2:57.60 | 3:09.60 | 73/100 ≤304 ticks; separate diagnostic |
| `training-v3-combined-guidance-maxhit-diagnostic-100` | **Max-hit diagnostic** / combined corrections | 100/100 | 3:02.616 | 2:57.60 | 3:07.20 | 82/100 ≤304 ticks; same mean does not invalidate corrections |

The runner now chooses a fresh random seed range by default, records it, and exposes `--max-hit-diagnostic` through the pre-existing native `NyloMaxHit.AllWeapons` setting. Reports label diagnostic runs separately and include min/max. One Gradle job runs at a time; the initial sandbox wildcard-IP failure was retried with authorized local socket access.

Concrete guidance violations reproduced so far: 170 forbidden small bows across97/100 canonical rooms; the named opening scratch loses to filler/has small-claw movement suppressed; south30 chin can be blocked by a stale west30 reservation; mage wave3 melee is not excluded (64 launches in canonical100); west27 can displace living west26; full-HP south23 after ranger zero hit has no backup; west24 recovery is missing. Isolated role candidates and red/green checks are under `.state/simulations/training-v3-candidate-*` and `training-v3-*-guidance-checks`. Native utility renewal-driven SBS and four-tick optional swaps have been fixed with native red→green checks (three parameterized cases). Combat-swap audit: baseline731 swaps/418 outside five-tick windows/184 Arceuus requests without Death Charge ready; combined392/11/0 respectively. Remaining11 are late ancient recovery atwave20. A new native red→green check is addressing ancient staging priority after12Dinh/13Scythe. Combined18,717 native primaries have zero attribution mismatches. Mage combined audit: wave3 lane melee0; west27-while26living0;11order96correct (exceptions include ranger stealing its south primary);19order99correct/1missing; west24 backup37launches. Required-parent recovery after assignment deadlines remains a further isolated candidate. Both roles continue investigating remaining guidance.

Further valid randomized cohorts (different seeds, never paired for speed claims):

| Cohort | Complete | Average | Minimum | Maximum | Mean pre-cap |
|---|---:|---:|---:|---:|---:|
| `training-v3-required-close-fixed-utilities-random-100` | 100/100 | 3:20.136 | 3:12.00 | 3:40.80 | 3.20 |
| `training-v3-asap-followup-random-200` | 200/200 | 3:19.368 | 3:07.20 | 3:40.80 | 3.04 |
| `training-v3-both-followups-random-200` | 200/200 | 3:19.284 | 3:07.20 | 3:43.20 | 2.92 |
| `training-v3-fresh-control-current-utilities-random-200` | 200/200 | 3:20.100 | 3:07.20 | 3:40.80 | 3.29 |

The corrected native utility guard preserves the complete12 packet before any SBS, including crossing actual13. Both12 packets launch in100/100,200/200 and200/200 of the three valid corrected cohorts above. All observed combat swaps in those cohorts fit confirmed five-tick windows; no renewal-only Arceuus swap is observed. The full native bot suite passes39 tests; Python44 tests pass with4 skipped. Role tests and immutable sources continue to evolve per candidate; use each snapshot, not an old test count, as its definition.

The 500-room `training-v3-guidance-release-random-500` validation completed500/500 without deaths and its policy is now retained. It includes the full corrected strategy, saved22Dinh primary (including incidental chin protection), and food-delayed21barrage recovery through request3. A policy is not rejected merely for small mean fluctuations. Explicit guidance failures and packet preservation are the primary retention criteria.

The next read-only queued-damage experiment is grounded in the user's west24 instruction: in two valid100-room traces,46/36 known nonlethal firstpipe rolls are all still airborne at requestage5; none receive the required Eye before its magic flicker passes.13 vetted human Eyes follow a pipe at observedage6. Native forecast red test uses the real Shadow queue plus trailing native hits; zero/nonlethal scenarios fail while lethal protection passes. This experimental adapter is isolated under `.state/simulations/training-v3-candidate-queued-damage`; it is not active in the500 cohort. Raw damage, encounter rules and resources remain untouched.


**Validation-discovered scheduling regression, not retained:** `training-v3-combined-recovery-random-200` completed200/200, mean3:22.056/min3:09.60/max3:40.80, and `training-v3-combined-close-random-100` completed100/100, mean3:22.320/min3:12.00/max3:43.20. Both used a faulty intermediate ancient-staging change that could SBS after12 east scythe before12 west Dinh (only2/200 west Dinh in recovery). These runs cannot validate timing or packet preservation for the corrected strategy. Their role behavior audits remain useful witnesses. A native packet-in-progress red→green check and an explicit no-SBS guard are being added. Baseline utility sources remain saved in each immutable adapter snapshot. No role candidate was promoted based on those flawed runs; retention followed the later valid500. No engine combat/resource/loadout changes are planned.

## Active experiment queue (latest source and next steps)

- **Retained:** the canonical nine Java files now exactly match `training-v3-retained-south20-checkpoint/policy-source`, and native/runner defaults enable already-rolled queued-damage knowledge. Use `--no-queued-damage-forecast` only for an explicit control. The baseline unknown model value remains-1 for older clients/provisional same-cycle claims. Normal rolls/HP/cooldowns/NULL/resources are unchanged.
- Retention checkpoint: `.state/simulations/training-v3-retained-forecast-checkpoint/retention.json` and source copies. Full native suite with forecasting enabled passes44/44, including live/human compatibility; unknown-forecast legacy flight tests explicitly disable the feature. Read-only-hit conservation checks now correctly include the ranger's genuine applied follow-up damage (a draft assumed all ranger attacks also missed; it was corrected).
- Validated conditional West24 behavior across same-source500:251/251 nonlethal firstpipes receive age5Eye;249/249 queued-lethal pipes skipEye. Opening order and South30chins500/500, no protected11/12/22primary theft or protected22chin rolls. All required23/24/25parents observeddead500/500;26W497dead/3mageNULL. All observed27launches while26HPremained were covered by queued lethal hits.
- Latest experiments: deferred13 first-request age29 and30, rebased as a **single assignment delta on retained source**, not copied older policies. `training-v3-deferred13-age29-random-200`:200/200, mean328.38 /3:17.028, min312 /3:07.20, max368 /3:40.80, pre-cap2.535, last16mean.295. `training-v3-deferred13-age30-random-200`:200/200, mean330.04 /3:18.024, min312 /3:07.20, max356 /3:33.60, pre-cap2.65, last16mean.405. Both preserve normal damage/resources and finish all required23–26parents. Small mean ranking is not a rejection rule.
- Age29 aligns first-attack ages with vetted humans and moves13childbirths out of16:61/200→10/200 versus the earlier forecast cohort; threshold12/both-child snapshot witnesses23→2. Age29 first cohort has172splits in17/18in18; age30 has157in17/34in18. Phase caveat remains; native CSV stall counters are authoritative. No13abandonment. Age29 passed fresh300 validation and is retained; do not rejectage30 solely for the small independent-cohort mean difference.
- Native `NylocasAttackStylesTest` passes11/11, log `training-v3-native-attack-style-check.log`. Its stale MAGE DARTS fixture name was corrected to current PIPE; actual LongrangeMagic/RapidRanged mappings are verified. Completed: fresh300 validation of age29 in `training-v3-deferred13-age29-fresh-300`, pooled with its first200; all seeds were newly randomized.
- Role agents have isolated pending deltas: literal singleton cleanup helpers (ranger normal claws / mage normal pipe, count all living births); manual South29 pre-staging while preserving actual30attack gate and actual31cutoff; early movement toward21northSulphur primary; a fighting-melee return margin before22(already retained);12Dinh food recovery due+3 with corresponding Ranger savedprimary through17; west11backup continuation through12packet age15; ranger spare-cooldown close movement. Rebase exact deltas onto current typed source so none of the retained forecast/priority fixes are lost.
- South20 coherent lifecycle (age29+forecast base): recovery of unopened melee7 parents, future melee approach during range5–6, assigned-parent priority, and stale-intent release. First fresh200 completes200/200, average327.24ticks/3:16.344, minimum316/3:09.60, maximum356/3:33.60. Transition128/200 clear, South20uncovered13/200 versus59intent-only and73opening-only;68rooms receiveScythe. Independent fresh300 passed:300/300, mean328.24ticks/min308/max364. Pooled500 source is now retained. No deterministic damage or mandatory21 changes.
- Manual movement group200 completes200/200, average328.18ticks/3:16.908, minimum312/3:07.20, maximum372/3:43.20. Both12 packets,21barrage and22Dinh200/200; north21Sulphur177/200 versus333/500 retained; actualSouth29Mage firstattack195/200 versus464/500. All required23–26parents dead. One absentSouth30chin is a native manta-delay witness atHP60 (seed82520092687067), with the correctCHIN decision selected; no close-movement action in that window. This is food timing, not a movement-delta regression. Three South29misses still reflect underestimated return after chasing mobile north melee; do not assume movement budget is fully solved. Movement group awaits fresh validation.
- Packet/singleton recovery group is prepared separately on canonicalage29, with12Dinh food recovery due+3 and Ranger saved12through17, West11backup continuation, and literal final-crab helpers.271 compatible/probe tests pass; independently pending late18test excluded explicitly. It has no native cohort yet.
- Movement fresh300 also completes300/300, average327.99ticks/3:16.794, minimum312/3:07.20, maximum360/3:36.00; both12packets/21barrage/22Dinh all300, north21Sulphur272. One absentSouth30chin again follows native food atHP60 (seed154405240787962), not Eye close movement. Movement group has500measured rooms but still needs joint validation on retainedSouth20 before canonical promotion.
- Ranger post-cap fresh-split intent guard on retainedSouth20 completes200/200, mean326.92ticks/3:16.152, minimum308/3:04.80, maximum372/3:43.20; all101 nonlethal24West pipes receiveEye and99lethal skip, zero protected-primary theft/forbiddenbows, opening200. Newer adjacent cleanup split red→green is preserved; pre-cap equivalent is isolated separately. Native packet/singleton group200 now running, followed by isolatedWest11first9 investigation.
- RetainedSouth20 native fullsuite44/44 passes (`training-v3-retained-south20-native-suite.log`); current completePython suite45tests passes with4skipped. Guidance SHA256 still matches the initial snapshot.
- One Gradle job at a time. Every new batch gets a new random seed range. Keep average/minimum/maximum, completions/deaths, phase stalls, transition, packet coverage, finite resources and cutoff audits. Preserve Jordan's guidance file, both uncommitted trees and all `.state` evidence. No commit/push/deployment was performed. Training remains active until goals are met or Jordan stops it / a genuine blocker needs input.

## Current outcome

Live `::nylobot range` / `::nylobot mage` companions are implemented. Training remains active; goals are **not achieved**. Current canonical source matches `.state/simulations/training-v3-retained-south20-checkpoint/policy-source`: age29+forecast plus the coherent South20 lifecycle correction. Two identical-policy/adapter cohorts with disjoint freshly randomized seed ranges complete **500/500 without deaths**, average **327.84ticks /3:16.704**, minimum **308 /3:04.80**, maximum **364 /3:38.40** (`training-v3-south20-coherent-pooled-500`). Mean pre-cap stalls **2.49**; transition clear **322/500 (64.4%)**; South20 uncovered **37/500 (7.4%)**. The3:09 average target remains **7.704 seconds** away. The previous age29 policy measured329.088ticks/3:17.4528, forecast-only329.76/3:17.856, original334.416/3:20.6496. These are independent randomized samples; behavior, safety and phase coverage ground retention.

South20now plans its legal melee follow-up during range5–6, recovers a missed opener fromage7, preserves parent priority against small fillers and releases stale small intents. It preserves mandatory21 budgets and higher-priority19 parents. One fresh300 required26West survivor is MageNULL; the remainder of required23–26parents die. Normal damage, resources, weapons and encounter rules are unchanged.

The retained-age29 separate max-hit diagnostic100 completes100/100: average303.12ticks/3:01.872, minimum296/2:57.60, maximum312/3:07.20;92/100 meet304ticks/3:02.4. Pre-cap and waves21–27 stalls are zero. Diagnostic source `.state/simulations/training-v3-age29-maxhit-diagnostic-100/` is excluded from randomized benchmarks; investigate its cleanup tail without tuning to deterministic damage.

South20 transition witnesses produced two isolated fresh200 checks: opened-parent intent override averages328.44ticks/3:17.064 (min312/3:07.20, max368/3:40.80); missed-opener recovery averages329.32ticks/3:17.592 (min308/3:04.80, max356/3:33.60). Both complete200/200. Neither is retained yet: a coherent lifecycle fix is being developed from remaining cases. Small mean fluctuations are not rejection criteria. Current queue: retained-age29 max-hit diagnostic100, followed by manual movement corrections (Eye cooldown close, actual north21 target approach, corrected22 split return margin, and South29 pre-staging). Normal randomized trials remain authoritative.

The retained guidance release adds: no small bow except births1/2; prescribed opening order; south11 and22Dinh primary protection (including incidental chins); south30 chin reservation repair; East31 priority; settled ranger survivor follow-up; mage wave3 exclusion; south11-before-west11 and east19-before-south19; west26-before-west27 with early-only unopened27; west24/south23 recovery; required24–26 follow-up priority; no stale intent overriding opened4/8 or required-parent work; normal cooldown movement toward ranged/magic targets; late21barrage recovery after native food; and corrected utility scheduling. It also preserves the previous shared-flight protection, idle-only mage pipe assistance, narrow cleanup rescue, saved-wave-12-primary protection and age3 gate for unopened east/south19 parents. The latter reduces the last19 admission stalls by keeping parents intact through the initial cap check. West19 human/partner-unavailable fallback and opened-parent follow-ups remain immediate. Measured runs below have immutable policy snapshots and explicit conditions; avoid attaching their averages to later source revisions.

[The shared in-flight claim bug is fixed](nylocas-shared-flight-resume.md): corrected native red→green regression, 32 native tests passing, and zero overlaps in fresh100. The isolated comparisons and holdouts are recorded below; the combined fresh-approach policy did not retain its initial advantage.

## Rules and definitions already settled

- The user explicitly confirmed the cutoff: **when wave 31 actually spawns**, ignore every primary target born on wave 29 or earlier. Preserve wave-29 shots during actual waves 29–30. Fresh split births use their actual birth wave.
- A stall is named after the **last wave successfully spawned**. Pre-cap is last-spawned 1–19. Historical CSV `wave_29_stalls` means incoming 29, therefore **wave-28 stalls** in the brief.
- Measure waves 21–27 separately from the allowed two or three wave-28 stalls. Failures never count as meeting consistency goals.
- Training ends at **boss spawn**, not boss death. Live bots continue with a basic, unoptimized boss policy.
- Preserve normal server combat, cooldowns, movement, finite supplies, NULL restrictions and randomized damage. Do not change encounter rules, grant combat resources or force max hits to meet the benchmark.
- Follow the user's loadouts. Human replay gear differs in places; it is evidence for strategy, not permission to silently substitute equipment.

## Verified baseline and experiments

All rows here use normal 99 HP, finite run energy/supplies, native pre-pot inputs and randomized damage. `live` means `--server-boosts --utilities`: the actual pre-existing LoginScript maintains 118 melee / 112 ranged / 112 Magic and StatRegenScript supplies native passive regeneration.

| Run directory under `.state/simulations/` | Conditions / change | N / seeds | Mean ticks / boss time | Mean pre-cap stalls | Decision |
|---|---|---|---|---|---|
| `training-v2-seven-fresh-100` | Older potion-only profile; utilities off | 100 / 31–130 | 337.76 / 3:22.66 | 4.32 | Historical control; different profile |
| `training-v2-nine-utilities-fresh-100` | Potion-only; native utilities, wave-18 order | 100 / 31–130 | 340.52 / 3:24.31 | 5.03 | Historical utility control |
| `training-v2-west19-handoff-fresh-100` | Potion-only; soft west-19 handoff | 100 / 31–130 | 339.68 / 3:23.81 | 4.92 | Small timing difference |
| `training-v2-live-boosts-baseline-fresh-100` | Live profile; feasibility-gated west-19 handoff | 100 / 31–130 | 338.80 / 3:23.28 | 4.54 | Main comparison baseline |
| `training-v2-live-boosts-cleanup-ranger-null-100` | Same baseline; prioritize fresh magic split only if ranger NULL | 100 / 31–130 | 338.40 / 3:23.04 | 4.54 | Narrow rule adopted |
| `training-v2-live-boosts-initial-ghost-100` | Same baseline; no mage thrall renewal | 100 / 31–130 | 338.44 / 3:23.06 | 4.54 | Near-flat; flag stays experimental/off |
| `training-v2-live-boosts-wave11-south-first-100` | Same baseline; one-time south-11 priority | 100 / 31–130 | 339.24 / 3:23.54 | 4.90 | Not adopted |
| `training-v2-flight-fix-fresh-100` | Shared-flight fix + final saved12 guard; live profile | 100 / 131–230 | 336.36 / 3:21.816 | 4.47 | New canonical baseline; zero flight overlaps |
| `training-v2-flight-ranger-guidance-100` | Same baseline; opening bow enforcement, no south6-small bow, west11 backup at12 | 100 / 131–230 | 336.96 / 3:22.176 | 4.45 | User behavior corrections; no speed-win claim |
| `training-v2-flight-one-tick-bow-100` | Same baseline; rebased one-tick ordinary-small bow suppression | 100 / 131–230 | 337.20 / 3:22.320 | 4.56 | Not adopted |
| `training-v2-flight-fresh-intent-100` | Same baseline; fresh small may replace unopened full-HP approach | 100 / 131–230 | 334.84 / 3:20.904 | 4.01 | Unpromoted after combined holdout |
| `training-v2-flight-mage-fresh-split-100` | Same baseline; fresh pre-cap magic split age0–3 +2400 | 100 / 131–230 | 337.94 / 3:22.764 | 4.71 | Rejected: 99 completions, one death |
| `training-v2-flight-guidance-fresh-intent-100` | Ranger guidance + fresh approach release | 100 / 131–230 | 335.80 / 3:21.480 | 4.10 | Holdout did not confirm advantage |
| `training-v2-flight-control-holdout-200` | Flight-fix control, new holdout | 200 / 231–430 | 337.42 / 3:22.452 | 4.46 | Holdout control |
| `training-v2-flight-guidance-fresh-intent-holdout-200` | Combined ranger policy, same holdout | 200 / 231–430 | 338.64 / 3:23.184 | 4.57 | Unpromoted |
| `training-v2-flight-guidance-holdout-200` | Explicit ranger corrections only, same holdout | 200 / 231–430 | 338.04 / 3:22.824 | 4.525 | Canonical for user behavior; no speed claim |
| `training-v2-flight-mage-late18-rescue-100` | Fresh-intent baseline + mage Eye rescue of18 magic big at age≥26, actual19–20 | 100 / 131–230 | 335.00 / 3:21.000 | 4.01 | Unpromoted: near-flat;21 barrage99 in both exact runs |
| `training-v2-flight-mage-idle-pipe-100` | Canonical ranger guidance + fresh RANGE split pipe only if mage otherwise idle | 100 / 131–230 | 336.56 / 3:21.936 | 4.43 | Adopted as narrow partner help; no strong speed claim |
| `training-v2-flight-mage-idle-pipe-validation-200` | Same mage assistance, existing validation cohort | 200 / 231–430 | 337.76 / 3:22.656 | 4.565 | Adopted;200/200 complete |
| `training-v2-flight-west19-followup-100` | Coupled strict survivor follow-up; requires no active18 flight | 100 / 131–230 | 336.56 / 3:21.936 | 4.43 | Inactive; identical to pipe control |
| `training-v2-flight-west19-known-pipe-100` | Normal pipe cooldown projection for already confirmed18 work | 100 / 131–230 | 336.76 / 3:22.056 | 4.45 | Unpromoted; paired+0.20 ticks |
| `training-v2-flight-mage-east19-staging-100` | Earlier east19 opening through east staging | 100 / 131–230 | 338.48 / 3:23.088 | 4.73 | Rejected; earlier children worsen occupied cap |
| `training-v2-flight-mage-south19-staging-100` | South staging, then east19 | 100 / 131–230 | 338.04 / 3:22.824 | 4.70 | Rejected |
| `training-v2-flight-ranger-early-west18-100` | Prefer first west18 among equally early choices | 100 / 131–230 | 338.88 / 3:23.328 | 4.72 | Rejected; paired+2.32 ticks |
| `training-v2-flight-mage-19-age3-100` | First unopened east/south19 parent no earlier than age3 | 100 / 131–230 | 333.84 / 3:20.304 | 3.42 | Retained; paired−2.72 ticks vs pipe |
| `training-v2-flight-mage-19-age3-validation-200` | Same age3 policy, existing validation seeds | 200 / 231–430 | 334.02 / 3:20.412 | 3.49 | Retained; paired−3.74 ticks vs pipe |
| `training-v2-flight-age3-control-fresh-200` | Pipe control on genuinely new seeds | 200 / 431–630 | 337.26 / 3:22.356 | 4.36 | Fresh matched control |
| `training-v2-flight-age3-fresh-200` | Same age3 policy on genuinely new seeds | 200 / 431–630 | 335.10 / 3:21.060 | 3.83 | Retained; paired−2.16 ticks, SE0.787 |
| `training-v2-flight-cleanup-aging-magic-100` | Aging magic priority when ranger has fresh ranged work; pipe baseline | 100 / 131–230 | 336.80 / 3:22.080 | 4.43 | Unpromoted; paired+0.24 ticks |
| `training-v2-flight-ranger-idle-melee-100` | Immediate nearby melee helper; age3 baseline | 100 / 131–230 | 333.84 / 3:20.304 | 3.42 | Inactive; all100 identical |
| `training-v2-flight-ranger-terminal-melee-100` | Closed-work melee helper with normal approach; age3 baseline | 100 / 131–230 | 333.84 / 3:20.304 | 3.42 | Unpromoted;1 faster,98 tied,1 slower |
| `training-v2-flight-mage-east19-shadow-100` | First unopened east19 Shadow option; age3 baseline | 100 / 131–230 | 334.24 / 3:20.544 | 3.39 | Unpromoted; paired+0.40 ticks, SE0.884 |

All rows completed their full trial count except the resumed mage fresh-split variant (99 completions, one death). Failure timing is excluded from completion means and never counts as a met goal. The cleanup rescue's paired change is −0.40 ticks, standard error 0.193: eight faster, 90 tied, two slower. The south-11 variant is +0.44 ticks, standard error 1.477: 43 faster, 13 tied, 44 slower. It matches human order but has not shown a speed win.

The ranger guidance-only300-room comparison is +0.613 ticks versus matched flight-only control (paired SE0.752). It enforces the user’s behavior requests rather than demonstrating a speed win. In the first100, south6-small bows fall55→0 and west11-big backup launches during actual12 rise0→34. Target-identity auditing shows east2 was already bowed at age1 in100/100 control rooms; named-rule coverage alone had misleadingly suggested none.

Fresh approach release plus guidance measured −0.56 ticks on selection100 (SE1.665) but +1.22 on holdout200 (SE1.106). Against guidance alone its pooled300 difference is essentially flat (+0.013 ticks); it is not canonical. The18 mage rescue measured +0.16 ticks versus its exact fresh-intent baseline (SE0.179,94/100 ties), with transition40→42; both exact runs record99 wave21 barrages. The same native eating delay blocks seed135 in both. An earlier100→99 claim compared different baselines and is withdrawn; no speed win is established.

Idle-only mage pipe support is −0.32 ticks over matched300 (SE0.351),14 faster/76 tied/10 slower in selection100 and18/165/17 in validation200. It preserves own feasible approaches and applies only to fresh age0–4 ranged splits, current line of sight/range, actual wave<20, no pending claim/flight/NULL, and immediate launch plus packet-return budget. All300 complete; this is useful partner behavior, not a demonstrated substantial speed gain.

Minimum age3 for the first east/south19 parent is the strongest retained policy result in this session. Its first300 improve by3.40 ticks (paired SE0.645); a genuinely fresh200 improve by2.16 ticks (SE0.787;88 faster,47 tied,65 slower). All500 complete. In the first100, last19 stalls fall1.45→0.44. Earlier east/south staging had the opposite effect: killing a parent replaces one occupied slot with two children before the cap check. The age gate applies only to unopened parents; normal follow-ups, west19 fallback and mandatory packets retain their normal timing.

The strict west19 follow-up candidate was inactive. A native phase probe showed why: `TRACE` copies HP/position/NULL before the decision, but prints claims and own-flight leases after the native cycle and applied-hit release. A current-row zero lease can therefore describe a hit that was still in flight when the decision ran. Use the preceding snapshot's leases when reconstructing opportunities. A relaxed known-pipe projection activated, but was near-flat and is unpromoted; no queued-damage forecast API was added.

The final terminal helper allowed normal movement only after all big parents/bodies and the ranger's live ranged/magic work were gone. It made three additional primary launches but had no mean speed benefit in100 rooms (paired SE0.057). The east19 Shadow option follows15/46 human openings and uses real range/cooldown/return budgets; its100-room result was also inconclusive (39 faster,22 tied,39 slower). Both remain isolated candidates; neither is canonical.

Native `NYLO_PRIMARY` telemetry and `tools/research/nylocas_primary_attribution_audit.py` independently compare actual targets/weapons and pending decisions with attack-tagged planner rows. Across final mage-pipe300, **56,733 launches have zero attribution mismatches**. Legacy logs without the new tag are unknown, not zero. Actual room coverage is300/300 for both12 packets and299/300 for21 west barrage. A suspected99-versus100 rescue discrepancy was a wrong-baseline comparison; both exact rescue/control runs have99. No attribution bug was observed in the new telemetry.

Further controls already tried:

- **Forced south-3 chin reservation:** 30/30 named throws and transition goal 14/30 versus baseline 9/30, but boss mean 339.73 versus 337.73 and pre-cap 4.93 versus 4.63. Not adopted.
- **Ordinary magic-small assignment demotion:** corrected potion-only control mean 340.13, pre-cap 5.20. Not adopted. An older rejection used an invalid consumable fixture; the corrected rerun now exists.
- **Optional fourth Dinh on west-25 big:** mean 337.07 versus 337.73 on 30 seeds, but only one optional launch. Readiness, position and matching cluster geometry eliminate most opportunities. Keep `--extra-dinh-25` off; do not relax the real energy budget merely to raise usage.
- **Broad cleanup magic-split priority:** live 30-room mean 342.40 versus 340.40. Rejected; it can displace useful ranger work. Only the partner-NULL subset was adopted.
- **Unconditional early west-18 / broad mage priority changes:** regressed early controls. Those early runs also have fixture limitations; see the detailed report before reusing their numbers.
- **Same-cycle movement estimate:** retained. On 100 seeds it improved sixth→seventh by 4.12 ticks, paired standard error 1.54, despite a worse initial 30-seed sample.

See [the detailed training history](nylocas-training-v2.md) for earlier runs and caveats. Portable results and checksums are in [the artifact manifest](research/nylocas/training-v2/manifest.json). Full traces, immutable policies, adapter snapshots for newer runs, and experimental test sources remain under `.state/simulations/`; that directory is ignored by Git, so preserve it when moving workspaces.

## Current implementation

Canonical policies are in `upstream/rsmod/api/nylocas-agents/src/main/java/org/localscape/nylocas/`. Role tests are in `client/src/test/java/org/localscape/nylocas/{mage,ranger}/`.

- **Ranger:** explicit earliest-feasible opening bow preference, no bow on incoming south6 smalls, and west11 magic-big backup during actual12; early bow suppression when pipe can already launch; continued wave-18 service through actual 20; equally early transition lanes west→south→east; exact actual-19+3 west Eye reservation and public `west19PacketDue`; personal/partner NULL awareness and saved flicker identities. Final guard protects the west-12 south-slot small through request age 15 while mage is not NULL; releases afterward or when mage is NULL. This fixes the audited ranger claw stealing the mage's Dinh primary. No forced south-3 or one-tick bow experiment is canonical.
- **Mage:** earliest feasible ordinary attacks; user-required 11/12/21/22/28 packets; ranger packet protection; NULL awareness; actual-30 south-29-big timing; late-28 Dinh remains eligible after actual 29/30; conditional west-19 handoff. The handoff's hard protection requires a feasible ranger packet, native action readiness, no food due and both roles controlled; human-partner fallback remains. Unopened east/south19 parents cannot launch before age3. Idle-only pre-cap pipe support is described above. Adopted cleanup bonus applies only to actual 31, birth ≥30, split, small magic, ranger NULL. Ordinary magic assignment score remains 12000. South-11 priority experiment is not canonical.
- **Native controller:** `upstream/rsmod/content/other/nylocas-bots/`; normal input handlers, finite inventory/equipment transactions, prayers/potions/food, native utilities and combat feedback. `NylocasBotController.kt` owns observation conversion, claims and attack acknowledgements. `NylocasBotUtilities.kt` owns native SBS/thrall/Death Charge scheduling. Optional fourth-Dinh and initial-only-mage-thrall flags default off.
- **Live service:** solo unstarted lobby only; reserves an exact duo; transient bot identity with no saved account; shared world event dispatcher; cleanup on departure/death/end/logout. Human inventory/equipment/inputs remain untouched. See [live command documentation](nylocas-bots.md).
- **Simulation:** `tools/simulate-nylocas.py`; `NylocasSimulationTest.kt`, shared supply/world script helpers and area helper under `api/combat/combat-scripts/src/integration/...`. It runs the real engine, not a separate damage simulator.

## Important fixture lessons

Do not reinterpret old results as if they used the current conditions.

1. **Multi-combat:** the old fixture registered instance coordinates, but AreaChecker normalizes to source coordinates. Secondary barrage/chin/scythe/Dinh effects were suppressed. Actual adjacent-barrage regression went red→green; ancient spell checks passed.
2. **Run energy:** GameTestScope initializes unlimited energy. The harness now explicitly starts at 10000 energy and 99 Agility, matching live setup.
3. **Consumable input bridge:** ConsumablesScript without HeldOpScript accepted no food/potion inventory clicks. Earlier “pre-pot” runs were not boosted. Shared `nylocasSupplyScripts()` and native dose/boost checks now cover the actual batch seam.
4. **Live boosts and regeneration:** production LoginScript already maintains 118/112/112 for humans and bots. Earlier standalone fixtures omitted it and StatRegenScript. `--server-boosts` loads the actual scripts; regression proves initial levels, complete drain recovery and recurring decay. This is existing server behavior, not a new controller grant.
5. **Measurements:** ready-idle is a policy-cooldown proxy and can include food/SBS-blocked frames. Same-tick double-ups miss overlapping projectiles. Shared-target counts also do not prove wasted damage. Native applied thrall damage is clipped to actual remaining HP; zero rooms are real measurements, missing old CSV columns are unknown.

## Evidence and next steps

**Completed on resume:** [native shared-flight regression and fix](nylocas-shared-flight-resume.md), 32 native tests passing, a fresh live-profile100 baseline on seeds131–230, and representative saved12 protection (100/100 Dinh packets). Exact historical saved12 failure: seed22, wave12 born88, scythe95, Dinh due100/last101; generic ranger claws98 used to kill the west-south primary. That regression remains covered.

The rebased one-tick ordinary-small bow candidate now has175 passing role tests and a100-room same-seed comparison; mean337.20 versus336.36, paired+0.84 ticks (SE1.298), so it remains unpromoted. Ranger guidance corrections are canonical behavior changes with no established speed benefit (+0.613 over300, SE0.752). Isolated fresh approach release initially looked promising (−1.52, SE1.388), but its combined holdout did not confirm that advantage; it remains unpromoted. The mage first-window fresh-split priority is rejected after one death and slower successful rooms.

Next:

1. Audit the remaining pre-cap and cleanup gap against the retained age3 baseline. Only44/500 rooms have ≤1 pre-cap stall;355/500 have no wave21–27 stalls;270/500 have two or three wave28 stalls. Boss times fall in3:07–3:12 for42/500 and exceed3:14 for458/500. The latest terminal-helper and east19-Shadow comparisons are complete and unpromoted, not pending tasks.
2. Continue auditing cap checks after last-spawned10/11/12/16. Separate living targets, death bodies, travel, packet conflicts and NULL. The age3 result and staging regressions show that an earlier big kill can increase occupied count at the next cap check; evaluate parent and child service together.
3. Preserve completions/deaths, pre-cap distributions, transition goal, waves21–27, wave28 distribution, boss bands and packet coverage. Seeds131–630 have now been used; reserve newer seeds for future independent holdouts. The target remains315 ticks; the retained improvement is not convergence.
4. A south11 ordering change is still unpromoted. All46 human mage recordings shoot south11 before west11, but the prior isolated100 did not show a speed win. Rebase any saved candidate's isolated delta onto current canonical policies before reuse.

Jordan also asks for both roles to know whether an airborne attack will kill. The current fix reserves targets until actual impact; it does **not** expose queued damage or a predicted remaining-HP field. A future implementation must use already-rolled native hits without altering rolls, handle zero hits/trailing splats/thralls/cancellation, preserve provisional same-cycle coordination and human-partner behavior, and distinguish useful nonlethal follow-up flights from waste. This remains open work.

Unpromoted candidates are retained locally:

- `.state/simulations/training-v2-candidate-small-bow-one-tick/`
- `.state/simulations/training-v2-candidate-wave11-south-first/`
- `.state/simulations/training-v2-candidate-south3-packet/`

They copy older baselines and can omit later adopted rules or typed fields. **Rebase their isolated delta onto the current source before a new comparison.** Portable candidate patches are retained alongside the research artifacts; they are historical deltas, not instructions to overwrite current policy trees.

Research references:

- [Vetted duos and source restrictions](nylocas-training-v2-evidence.md): five whole-history qualifying pairs, 69 unique eligible recordings, 46 mage / 42 ranger rooms with overlap. Do not pool the overlapping corpora as independent observations. Recheck raw checksums with `tools/research/nylocas_duo_vetting.py`.
- [Pre-cap analysis](nylocas-precap-gap-evidence.md): human west18→west19→south18→east18 interleaving, early packet counts, thrall initial versus renewal timing.
- [Cleanup analysis](nylocas-cleanup-gap-evidence.md): most delay is already present at31; extra cleanup was about4.67 ticks; seed34 demonstrates a ranger-NULL magic survivor ignored by mage.
- [Gear and damage evidence](nylocas-gear-damage-evidence.md):16,206 human attack equipment identities verified; ranger Eye uses Void ranger helm or Torva/Masori, while ranger levels/rings/ammunition are unreported. Existing native Anguish already maps to intended Rupture bonuses, and ordinary dragon arrows receive seeking accuracy for the bow. Native Eye ranges are ranger0–32/mage0–39 at112 Magic. Read-only instrumentation exactly reproduced all100 gameplay rows. This does not establish an engine accuracy defect or quantify a gear-driven boss-time gap; preserve the user's loadouts.
- Remaining engine limits: pillar damage/collapse is not modeled; natural-expiry explosion damage/radius is provisional; some powered weapon/blowpipe supply consumption is unlimited in the existing human server implementation. The controller does not refill those resources.

## Running and checking work

From `/home/jordan/osrs`, use a fresh output directory:

```bash
python3 tools/simulate-nylocas.py \
  --trials 100 --seed 131 --offline --trace \
  --starting-hitpoints 99 --prepot --utilities --server-boosts \
  --output .state/simulations/nylo-resume-baseline
python3 tools/analyze-nylocas-training.py .state/simulations/nylo-resume-baseline
```

Run only one Gradle job at a time. The sandbox may require escalation for Gradle's local socket/wildcard-IP discovery. `tools/dev.py` supplies the local JDK21 environment and `.state/gradle` cache. New runs save Java policies, adapter source/hashes, conditions, CSV and summary. Old snapshots may require their matching adapter to compile after model fields evolve.

Role tests compile canonical Java plus role test directories with the local JDK21 and JUnit4.12/Hamcrest1.3/Gson2.10.1 jars in `.state/m2`; run the four Ranger/Mage Strategy/Replay JUnit classes and `RangerGuidanceAuditTest`. Current canonical counts are **105 ranger + 92 mage =197** passing. Python: `python3 -m unittest discover -s tests -p 'test_*.py'` — **38 tests, four skipped**. Native supply/world-profile checks: **3 passed**. Native bot suite: `:content:other:nylocas-bots:integration` — **32 passed** after the shared-flight fix. The targeted `SeekingDragonArrowsTest` suite also passes **12 tests**. Final native log: `.state/simulations/training-v2-resume-native-checks.log`.

At this checkpoint the canonical nine Java policy files and archived adapter files exactly match the measured fresh200 snapshot. The portable manifest verifies377 artifacts across27 resumed flight-run directories, including the pooled500 report, candidate patches, phase-correct audits and gear research. Current source hashes and test results are in [verification.json](research/nylocas/training-v2/resume-checks/verification.json). Both repository diff checks pass. All delegated agents have finished and no simulation or Gradle job remains intentionally running. No commit, push or deployment was performed. This is a progress checkpoint; the training goals and queued-damage coordination remain unfinished.

## Historical pause-wrap verification (before resume)

- Repository Spotless formatting applied to the bot and combat-script modules; final native bot suite **21/21 passed**. Log: `.state/simulations/training-v2-wrap-checks.log`.
- Final combined canonical role suite **169/169 passed**; Python suite **38 tests, four skipped**. Log for Python: `.state/simulations/training-v2-python-checks.log`.
- One live-profile smoke, seed22, completed without death at348 ticks, confirmed the wave12 west Dinh, retained112 Magic and made zero birth≤29 primary attacks after actual31. Directory: `.state/simulations/training-v2-wrap-smoke-seed22`. This is a functional smoke, **not** a representative performance estimate or a large validation of the final guard.
- Document links, artifact checksums and both repository diff checks passed. Candidate deltas/test sources and completed reports were copied into the portable research directory.
- All delegated agents stopped. No simulation or Gradle process remains intentionally running. No commit, push or deployment was performed.
