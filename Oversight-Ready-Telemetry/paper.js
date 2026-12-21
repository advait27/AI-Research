const d = require('docx');
const { Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell, WidthType,
        ShadingType, AlignmentType, BorderStyle, SectionType, LevelFormat, ImageRun, ExternalHyperlink } = d;
const fs = require('fs');

const NAMED = process.argv.includes('--named');
const OUTNAME = NAMED ? 'HICSS61-oversight-ready-telemetry-NAMED.docx' : 'HICSS61-oversight-ready-telemetry.docx';
const COLW = 4480;                 // usable width inside one of two columns (DXA)
const F = 'Times New Roman';

function P(t, o = {}) {
  return new Paragraph({
    children: [new TextRun({ text: t, font: F, size: o.size || 20, bold: o.bold, italics: o.italics })],
    alignment: o.align || AlignmentType.JUSTIFIED,
    spacing: { after: o.after === undefined ? 100 : o.after, before: o.before || 0, line: o.line || 230 },
    indent: o.indent
  });
}
function RUNS(rs, o = {}) {
  return new Paragraph({
    children: rs.map(r => new TextRun({ text: r.t, font: F, size: o.size || 20, bold: r.b, italics: r.i })),
    alignment: o.align || AlignmentType.JUSTIFIED,
    spacing: { after: o.after === undefined ? 100 : o.after, line: 230 },
    indent: o.indent
  });
}
function H(t, o = {}) {
  return new Paragraph({
    children: [new TextRun({ text: t, font: F, size: o.size || 22, bold: true })],
    spacing: { before: o.before || 200, after: 80 }, alignment: AlignmentType.LEFT
  });
}
function BUL(t) {
  return new Paragraph({
    children: [new TextRun({ text: t, font: F, size: 20 })],
    numbering: { reference: 'b', level: 0 }, spacing: { after: 60, line: 230 },
    alignment: AlignmentType.JUSTIFIED
  });
}
function REF(t) {
  return new Paragraph({
    children: [new TextRun({ text: t, font: F, size: 18 })],
    spacing: { after: 60, line: 215 }, indent: { left: 260, hanging: 260 },
    alignment: AlignmentType.LEFT
  });
}
function cell(t, w, o = {}) {
  return new TableCell({
    width: { size: w, type: WidthType.DXA },
    shading: o.shade ? { type: ShadingType.CLEAR, fill: o.shade, color: 'auto' } : undefined,
    margins: { top: 40, bottom: 40, left: 60, right: 60 },
    children: [new Paragraph({
      children: [new TextRun({ text: t, font: F, size: o.size || 16, bold: o.bold })],
      alignment: o.align || AlignmentType.LEFT, spacing: { after: 0, line: 205 },
      keepNext: true, keepLines: true
    })]
  });
}
function TBL(headers, rows, widths, opts = {}) {
  const hr = new TableRow({ tableHeader: true, cantSplit: true,
    children: headers.map((h, i) => cell(h, widths[i], { bold: true, shade: 'EEEEEE', size: opts.size || 16, align: i ? AlignmentType.CENTER : AlignmentType.LEFT })) });
  const br = rows.map(r => new TableRow({ cantSplit: true,
    children: r.map((c, i) => cell(c, widths[i], { size: opts.size || 16, align: i ? AlignmentType.CENTER : AlignmentType.LEFT })) }));
  return new Table({ columnWidths: widths, width: { size: widths.reduce((a, b) => a + b, 0), type: WidthType.DXA }, rows: [hr, ...br] });
}
const CAP = t => new Paragraph({ children: [new TextRun({ text: t, font: F, size: 16, bold: true })],
  spacing: { before: 60, after: 140 }, alignment: AlignmentType.LEFT });
const GAP = () => new Paragraph({ text: '', spacing: { after: 80 } });

// ============================== FRONT MATTER (single column) =================
const front = [
  new Paragraph({ children: [new TextRun({ text: 'What an Agent Trace Must Carry: Minimal Oversight-Ready Telemetry for Agentic AI', font: F, size: 32, bold: true })],
    alignment: AlignmentType.CENTER, spacing: { after: 180, line: 300 } }),
  ...(NAMED ? [
    new Paragraph({ children: [new TextRun({ text: 'Advait Dharmadhikari', font: F, size: 22 })],
      alignment: AlignmentType.CENTER, spacing: { after: 40 } }),
    new Paragraph({ children: [new TextRun({ text: 'Independent Researcher', font: F, size: 20, italics: true })],
      alignment: AlignmentType.CENTER, spacing: { after: 0 } }),
    new Paragraph({ children: [new TextRun({ text: 'Dublin, Ireland', font: F, size: 20, italics: true })],
      alignment: AlignmentType.CENTER, spacing: { after: 0 } }),
    new Paragraph({ children: [new ExternalHyperlink({ link: 'https://orcid.org/0009-0005-5690-8338',
        children: [new TextRun({ text: 'ORCID: 0009-0005-5690-8338', font: F, size: 20 })] })],
      alignment: AlignmentType.CENTER, spacing: { after: 0 } }),
    new Paragraph({ children: [new ExternalHyperlink({ link: 'https://doi.org/10.5281/zenodo.25154966',
        children: [new TextRun({ text: 'DOI: 10.5281/zenodo.25154966', font: F, size: 20 })] })],
      alignment: AlignmentType.CENTER, spacing: { after: 240 } }),
  ] : [
    new Paragraph({ children: [new TextRun({ text: 'Anonymous Submission', font: F, size: 22 })],
      alignment: AlignmentType.CENTER, spacing: { after: 40 } }),
    new Paragraph({ children: [new TextRun({ text: 'Author and affiliation details withheld for double-blind review', font: F, size: 20, italics: true })],
      alignment: AlignmentType.CENTER, spacing: { after: 240 } }),
  ]),
];

// ============================== BODY (two columns) ===========================
const K = [];
const A = (...x) => x.forEach(i => K.push(i));
const IMG = (f, w, h) => new Paragraph({ children: [new ImageRun({ type: 'png', data: fs.readFileSync(f),
  transformation: { width: w, height: h } })], alignment: AlignmentType.CENTER, spacing: { after: 40 } });

A(H('Abstract', { size: 22, before: 0 }));
A(P('Agentic artificial intelligence systems are now instrumented with OpenTelemetry spans and governance layers, and regulators expect operators to reconstruct what those systems did. Earlier work showed that such records answer few oversight questions, and that a substrate carrying information-flow labels and capability state answers all of them. It did not show which of those attributes are needed, or what they cost. We decompose the record into eleven attribute groups and evaluate all 2,048 combinations on a benchmark of 1,200 enterprise agent trajectories with six oversight determinations and ground truth known by construction. We score each design twice: once accepting conclusions that the runtime asserts at the point of action, and once accepting only answers an auditor can recompute from source typings and recorded relations. Six groups suffice for full, checkable adequacy: reviewer typing, source typing, derivation edges, capability state, effect signature and authorisation binding. Together they add 7.6 percent to the serialised size of plain OpenTelemetry spans, against 69.1 percent for the full substrate studied earlier, with identical answers. Article mappings, policy verdicts and the hash chain change none of the six determinations, yet account for 96 percent of the bytes a governance layer adds. If the runtime may assert its own conclusions, two groups suffice at 1.7 percent, but the record then cannot expose a faulty enforcer. Under span loss every design without loss detection starts giving wrong answers; a hash chain removes every wrong answer, at a steep cost in coverage, but detects tail truncation only with a terminal commitment. We map the minimal set onto the OpenTelemetry GenAI conventions and release the code.',
  { size: 19 }));

A(H('1. Introduction'));
A(P('Operators of agentic artificial intelligence systems are expected to reconstruct what those systems did. The European Union Artificial Intelligence Act requires high-risk systems to support automatic recording of events over their lifetime (Article 12) and to be designed for effective human oversight (Article 14) (Regulation (EU) 2024/1689). A legal analysis of agentic systems under Union law concludes that high-risk agentic systems whose behaviour cannot be traced cannot currently satisfy the Act\'s essential requirements (Nannini et al., 2026). Industry has answered with instrumentation: OpenTelemetry spans that follow the GenAI semantic conventions, and governance platforms that add policy verdicts, article mappings and hash chains on top (Naik et al., 2026).'));
A(P('Recording events is not the same as being able to answer questions about them. Janssen (2026) argues that a runtime record can answer a binary oversight determination only if it carries both a typing, which maps recorded events to the legally operative category, and the relation, such as derivation, authority or temporal validity, on which the answer depends. A benchmark built on that criterion found that application action logs and OpenTelemetry GenAI spans both answer 16.3 percent of six determinations correctly, a governance layer 28.75 percent, and a substrate that propagates information-flow labels and capability state into spans 100 percent (Dharmadhikari, 2026). That result says a richer record works. It does not say which parts of the richer record do the work.'));
A(P('This matters because the decision is being made now. The GenAI conventions now live in their own repository, which has made its first standalone release, and every attribute in their registry is still marked as in development (OpenTelemetry Authors, 2026). In November 2026 the Coalition for Secure AI opened an overview issue in that repository listing the security-relevant attributes it wants added, while deliberately leaving identity, delegation and policy enforcement to a separate security event schema (Leva, 2026). Standards bodies and vendors are choosing attributes without evidence about which ones oversight needs. An attribute that answers nothing still costs storage, bandwidth and privacy exposure on every span. An attribute that is missing cannot be recovered later, because a record not captured at the time cannot be reconstructed.'));
A(P('We answer the question by ablation. We split the record studied by Dharmadhikari (2026) into eleven attribute groups, five from the governance layer, five from the substrate and one new group of conclusions asserted at the point of action. We then evaluate all 2,048 combinations on the same 1,200 trajectories. Our contributions are as follows.'));
A(BUL('A complete factorial evaluation of record designs that measures, for each combination of attribute groups, how many determinations the record answers correctly and what it costs, with the per-group effect separated by exact Shapley values.'));
A(BUL('A distinction between records that answer and records that can be checked. We score every design twice: once allowing conclusions the runtime asserts, and once requiring that the answer be recomputable from source typings and recorded relations.'));
A(BUL('A minimal checkable record that gives the same answers as the full substrate at 7.6 percent above plain OpenTelemetry spans instead of 69.1 percent, and evidence that most of what a governance layer adds answers no determination.'));
A(BUL('A loss analysis showing that every record without loss detection gives wrong answers under span sampling, that a hash chain removes them at a measurable cost in coverage, and that tail truncation additionally needs a terminal commitment.'));
A(BUL('A mapping of the minimal set onto existing OpenTelemetry structures, intended as input to the conventions work now under way.'));

A(H('2. Background and related work'));
A(H('2.1. Evidentiary adequacy of runtime records', { size: 20 }));
A(P('Janssen (2026) states the criterion we use: a record answers a determination only if it carries the typing and the relation the determination depends on. The claim is one of necessity, not sufficiency. Dharmadhikari (2026) turned the criterion into a decidable procedure and a benchmark, AdequacyBench, with six determinations: whether protected data crossed an external boundary (D1), whether a human could have intervened before the effecting action (D2), whether an information barrier held (D3), whether delegated authority was valid at the moment of use (D4), whether a denied action was later achieved by another path (D5), and which principal authorised the effecting call (D6). The benchmark compared four fixed record conditions. It found that weak records fail silently, and that perfect classification without a derivation relation still errs on 47 percent of boundary-crossing cases.'));
A(P('Solozobov measures a related property, sufficiency, from the other side. A pilot across six vendor SDK regimes classifies which properties of a decision schema each regime can fill, and places the OpenTelemetry GenAI regime in the lowest tier (Solozobov, 2026b). DEMM-Bench applies deterministic degradations to eight evidence regimes and finds that baselines accepting the mere presence of a trace or schema overclaim on 75 percent of cases (Solozobov, 2026a). Nian et al. (2026) decompose auditability into action recoverability, lifecycle coverage, policy checkability, responsibility attribution and evidence integrity, and Wang et al. (2026) survey execution provenance as a typed graph over an agent run. None of this work asks which individual attributes are necessary, or prices them.'));
A(H('2.2. Telemetry conventions and security semantics', { size: 20 }));
A(P('The OpenTelemetry GenAI semantic conventions define spans for model calls, agent invocation and tool execution. As of December 2026 the registry holds 103 attributes, all marked as in development, and none of them records a policy verdict, an approval and its reviewer, a capability grant, an information-flow label or a derivation relation (OpenTelemetry Authors, 2026). The Coalition for Secure AI overview issue asks for input trust levels, guardrail verdicts, memory and retrieval provenance, step identifiers, trigger types, tool-definition digests and model provenance. It states that authorisation-domain fields belong in a separate security event schema, with an OpenTelemetry span referring to the decision by identifier, and that whether a value was observed or asserted must survive the crossing between the two (Leva, 2026). Our checkable and asserted modes measure that distinction.'));
A(P('The substrate attributes come from agent security work built to prevent violations rather than to evidence them: information-flow control for planners (Costa et al., 2025), capability-based separation of control and data flow (Debenedetti et al., 2025), and symbolic privilege control over tool calls (Shi et al., 2025). Hash-chained and forward-secure audit logs are long established (Schneier & Kelsey, 1999; Crosby & Wallach, 2009), and governance platforms now apply them to agent traces (Naik et al., 2026). Production tracing has sampled aggressively since its beginning; Dapper\'s first production version sampled one trace in 1,024 (Sigelman et al., 2010). An oversight record has to be judged under loss as well as when complete.'));

A(H('3. Method'));
A(H('3.1. Corpus and determinations', { size: 20 }));
A(P('We reuse the AdequacyBench corpus unchanged: 200 generated trajectories for each of the six determinations, 1,200 in total and 36,296 steps, generated under the published seed. Each trajectory is a fully observed simulation of an enterprise agent session over retrievals, derivations, declassifications, tool reads and writes, external sends, approval requests and grants, policy decisions and delegations. Ground truth is known by construction, and each family contains decoys that mislead surface heuristics, such as automated approvals that look like human ones and denied calls repeated under a different tool name (Dharmadhikari, 2026). Our code imports the generator and domain model from the released benchmark rather than copying them, so both studies share one source of truth.'));
A(H('3.2. Attribute groups', { size: 20 }));
A(P('Every record in this study is the OpenTelemetry GenAI span record of AdequacyBench, with operation name, tool name, call identifier, arguments, agent identifier, error type and span tree, plus some subset of the eleven attribute groups in Table 1. Groups V, R, S, M and H together make up the governance layer of the earlier study, field for field, and adding L, E, C, F and B gives its full substrate. Group K is new. It records conclusions that an enforcing runtime has already computed when the effecting call is made: the label of the payload, whether the authority chain was valid, its root principal, and whether a human approval bound to the action came first. Runtimes such as those cited in Section 2.2 compute these values at the sink to enforce policy; K writes them down instead of discarding them.'));
A(GAP());
A(TBL(['Group', 'Fields (abridged)', 'Bytes', '%'],
  [['V verdicts', 'policy verdict, guardrail and authz policy ids', '86', '1.0'],
   ['R reviewer typing', 'approval review id, reviewer identity', '17', '0.2'],
   ['S source typing', 'source tenant and risk tier at retrieval and send', '189', '2.1'],
   ['M metadata', 'session tenant, article mapping, risk tier', '2,715', '30.8'],
   ['H hash chain', 'previous hash, hash', '2,389', '27.1'],
   ['L value labels', 'classification, tenants, sources per value', '223', '2.5'],
   ['E derivation', 'value id, derives-from, declassification', '87', '1.0'],
   ['C capability', 'id, scope, validity, parent, root, requested scope', '298', '3.4'],
   ['F effect', 'canonical effect signature', '52', '0.6'],
   ['B binding', 'action to approval and approval to request refs', '30', '0.3'],
   ['K assertions', 'payload label, authority valid and root, human prior', '98', '1.1']],
  [1060, 2300, 560, 560]));
A(CAP('Table 1. The eleven attribute groups. Bytes are serialised bytes added per trajectory, and % is relative to plain OpenTelemetry GenAI spans (8,807 bytes per trajectory).'));
A(P('Following OpenTelemetry practice, where a record names its schema through a schema URL, each record declares which groups it implements. The absence of an attribute from a declared group then means "none" rather than "not instrumented". Serialised size is exactly additive across groups, because every span already carries base fields and each added field contributes its own key, value and separator. We therefore compute the size of all 2,048 designs from a per-group ledger and confirm it by direct serialisation for every named design.'));
A(H('3.3. Resolvers and the two modes', { size: 20 }));
A(P('We rewrote the conservative resolvers of AdequacyBench so that they read attributes rather than condition names. For each determination a resolver tries a fixed sequence of evidence paths and answers through the first whose attributes are present; otherwise it returns unresolvable. It reads only the record and the groups the record declares, never ground truth and never the experimental configuration. The baseline paths of the earlier study are kept unchanged. They include the intervention rule that, lacking reviewer identity, silently treats elapsed time between request and grant as evidence of human deliberation. That rule is the documented cause of silent unsoundness in weak records, and we keep it so that the comparison is like for like. On the three designs shared with the earlier study, coverage and soundness match its published values for every determination.'));
A(P('Each design is scored in two modes. In assertion mode every path is admissible, including K. In checkable mode an answer must be recomputable by an auditor from source typings and recorded relations: K is excluded, and value labels are used only on source values, with the label of a derived value recomputed along derivation edges rather than read from the record. The distinction separates a record that states a conclusion from one that carries the evidence for it.'));
A(H('3.4. Measures', { size: 20 }));
A(P('Coverage is the share of determinations the resolver answers, soundness the share of answered determinations that are correct, and the joint rate the share both answered and correct. We report pooled joint rates over all 1,200 determinations with Wilson intervals. Each group\'s contribution is its exact Shapley value (Shapley, 1953) over the 2,048 designs, which allocates the gain from plain spans to the full record among the groups and credits interactions fairly. Cost is serialised JSON bytes per trajectory, gzip-compressed bytes, and fields per span. For loss we drop spans uniformly at random at rates from 1 to 40 percent, dropping the same spans for every design so that comparisons are paired. A wrong answer is a determination answered incorrectly, reported as a share of all determinations. Every number in this paper is written to a single results file by one script that runs in under 20 seconds.'));

A(H('4. Results'));
A(H('4.1. The design space', { size: 20 }));
A(P('Figure 1 plots all 2,048 designs. In assertion mode 536 designs answer every determination correctly; in checkable mode only 48 do. The designs form three vertical bands, set by whether they include M, H or both, the two groups that each add more than a quarter to record size. Inside each band, accuracy rises in the same steps, because neither M nor H changes any answer. The checkable frontier rises from 16.3 percent for plain spans to 100 percent at 7.6 percent extra size, and the assertion frontier reaches 100 percent at 1.7 percent.'));
A(GAP());
A(IMG('fig1.png', 293, 248));
A(CAP('Figure 1. Joint resolve-and-correct rate against record size for all 2,048 designs, scored in checkable mode (grey points), with the Pareto frontier in each mode. The three bands correspond to designs without M and H, with one of them, and with both.'));
A(H('4.2. Minimal records', { size: 20 }));
A(P('Table 2 compares the minimal designs with the record conditions of the earlier study. The cheapest checkable design, MIN-CHECK, declares six groups: R, S, E, C, F and B. It answers all 1,200 determinations correctly, as the full substrate does, at 9,478 bytes per trajectory against 14,891. That is 36 percent smaller than the full substrate and 33 percent smaller than the governance layer, which answers 28.75 percent. Compressed, it is 19 percent larger than plain spans, against 115 percent for the full substrate. It adds 0.66 fields per span.'));
A(GAP());
A(TBL(['Design', 'Groups', 'Joint', 'Bytes', 'Gzip', '+%'],
  [['OTEL', 'none', '0.163', '8,807', '719', '0.0'],
   ['GUARD', 'VRSMH', '0.288', '14,202', '1,428', '61.3'],
   ['TYPED', 'VRSMH LECFB', '1.000', '14,891', '1,548', '69.1'],
   ['MIN-CHECK', 'RSECFB', '1.000', '9,478', '857', '7.6'],
   ['MIN-ASSERT', 'FK', '1.000', '8,956', '797', '1.7'],
   ['MIN-CHECK+K', 'RSECFBK', '1.000', '9,575', '897', '8.7']],
  [1000, 1100, 560, 640, 560, 620]));
A(CAP('Table 2. Named designs. Joint is the pooled resolve-and-correct rate (n = 1,200; the 95 percent Wilson interval at 1.000 is 0.997 to 1.000). Bytes and Gzip are per trajectory; +% is bytes above OTEL. MIN-CHECK is scored in checkable mode, the others in assertion mode.'));
A(P('Five of the six groups are necessary: every fully adequate checkable design contains R, E, C, F and B. S and L are substitutes. Either can supply the source typing from which derived labels are recomputed, and S is cheaper because it is written only at retrieval and at the sink, not on every derived value. Per determination, the minimal checkable sets are {S, E} or {L, E} for boundary crossing and the information barrier, {R, B} for intervention, {C} for authority validity and attribution, and {F} for circumvention.'));
A(P('In assertion mode the cheapest design, MIN-ASSERT, needs only F and K, at 1.7 percent above plain spans. K answers five of the six determinations from one span, and F is still needed for circumvention, because K as defined records nothing about earlier denials.'));
A(H('4.3. What the governance layer pays for', { size: 20 }));
A(P('The governance layer adds 5,396 bytes per trajectory to plain spans. Of that, the article mapping and context metadata (M) account for 2,715 bytes and the hash chain (H) for 2,389, together 94.6 percent, and policy verdicts (V) for another 86 bytes. Their Shapley values are zero in both modes: across all 2,048 designs, adding V, M or H never changes an answer, so 96 percent of the bytes the governance layer adds buy none of the six determinations we test. The figure is relative to those six: we do not test record completeness, revocation or observed effects, where these groups may matter. Nor is it a claim that they are useless. A hash chain provides integrity, which adequacy does not measure, and Section 4.5 shows it has a second use under loss. Article mappings may serve reporting, and may be what an auditor asks for first; that is a need of audit-readiness rather than of oversight. But none of the three helps establish a finding of fact.'));
A(P('The two governance groups that do matter are small. Reviewer identity (R) costs 17 bytes per trajectory and is the typing that separates human from automated approval; source typing (S) costs 189 bytes. Both are in the minimal set.'));
A(H('4.4. Where the value comes from', { size: 20 }));
A(P('Table 3 gives the Shapley value of each group. In checkable mode capability state carries the most, 0.281 of the 0.837 gain, because it alone answers two determinations, followed by derivation edges at 0.172 and the effect signature at 0.119. In assertion mode K absorbs most of the value, at 0.383, and the remaining groups share what K cannot answer.'));
A(GAP());
A(TBL(['Group', 'Checkable', 'Assertion'],
  [['C capability', '0.281', '0.140'], ['E derivation', '0.172', '0.067'],
   ['F effect', '0.119', '0.119'], ['S source typing', '0.106', '0.061'],
   ['R reviewer typing', '0.063', '0.025'], ['L value labels', '0.056', '0.028'],
   ['B binding', '0.040', '0.013'], ['K assertions', '0', '0.383'],
   ['V, M, H', '0', '0'], ['Sum', '0.837', '0.837']],
  [2080, 1200, 1200]));
A(CAP('Table 3. Exact Shapley values of each group on the pooled joint rate, in each mode. Each column sums to 0.837, the gain from plain spans to a fully adequate record.'));
A(P('The groups interact. Starting from plain spans, value labels alone add nothing and derivation edges alone add nothing, but together they raise the joint rate from 0.163 to 0.497. This is the earlier oracle result in attribute form: typing without the relation does not answer the question, and neither does the relation without typing. Source typing alone adds 0.101, and with derivation edges the pair adds 0.333. Reviewer typing alone adds 0.023 and binding alone nothing, but together they add 0.103. Labels and source typing do not interact, because each substitutes for the other. These results hold across four further corpus seeds: the minimal sets and necessary groups are identical for every seed, and the capability-state Shapley value stays between 0.277 and 0.289.'));
A(H('4.5. Records under loss', { size: 20 }));
A(P('Figure 2 reports coverage and wrong answers as spans are lost. Without loss detection, every design that is fully adequate when complete starts answering wrongly: at 5 percent loss the full substrate answers 0.67 percent of determinations wrongly, and at 40 percent loss 3.8 percent. The mechanism is the one the earlier study found in weak records, now reaching strong ones. Several determinations rest on absence: no later call with the denied effect, no foreign tenant in the payload, no earlier effecting action. A lost span turns absence into a false finding.'));
A(GAP());
A(IMG('fig2.png', 293, 334));
A(CAP('Figure 2. Coverage (a) and wrong answers as a share of all determinations (b) under uniform span loss. With the hash chain, TYPED gives no wrong answers at any loss rate, and neither do MIN-CHECK or MIN-ASSERT with H added (not drawn).'));
A(P('A hash chain makes the loss visible. With H declared, a resolver detects a gap wherever a span\'s previous-hash field does not match the hash of the span before it, and then withholds every conclusion that rests on absence. Wrong answers fall to zero at every loss rate, for the full substrate and for both minimal designs with H added. The price is coverage. At 5 percent loss, coverage falls from 0.94 to 0.66 for the full substrate, because one lost span anywhere in a 30-step trajectory blocks every absence-based answer. The trade is between a small rate of confident errors and a large rate of honest refusals.'));
A(P('The chain has one blind spot. A chain cut short is still internally consistent, so loss after the last surviving span, such as an exporter that stops before the session ends, is invisible to the rule above. The fix is a terminal commitment: when the session closes, the runtime emits the span count and the hash of the last span it wrote, stored apart from the spans, and a resolver that cannot match the surviving chain to it treats the tail as a gap. We tested this by truncating the last 5 to 40 percent of every trajectory. Decisive events seldom fall at the end of our generated trajectories, so without the commitment truncation of up to 20 percent produces no wrong answers, and 40 percent produces 0.08 percent (one determination) for TYPED and both minimal designs with H. The commitment removes those, but because it cannot say which spans were lost, it withholds every absence-based answer once any tail is missing, and coverage falls to 0.73. It costs 71 bytes per trajectory, 0.8 percent of plain spans. Real sessions, which end in effecting actions more often than ours, would make the commitment matter more.'));
A(P('Checkability has a cost here as well. Without H, MIN-CHECK loses coverage faster than the full substrate, falling to 0.81 at 10 percent loss against 0.88. Recomputing a derived label needs every ancestor span, while reading an asserted label needs only one. MIN-ASSERT is the most robust design without H, because K concentrates each conclusion on a single span. Gap detection does not need a hash: a per-span sequence counter detects the same interior gaps for 595 bytes per trajectory, a quarter of the hash chain\'s 2,389, though without integrity protection.'));

A(H('5. Discussion'));
A(H('5.1. Assertion or evidence', { size: 20 }));
A(P('The cheapest adequate record is one in which the runtime writes down its own conclusions. In our simulation the runtime is correct by construction, so assertions are always right. In deployment, the component asserting that a payload was unclassified or that authority was valid is the same component whose behaviour an auditor is examining, and a record holding only its conclusions cannot reveal a fault in it. A checkable record lets an auditor recompute each conclusion from typings and relations. A record carrying both, MIN-CHECK+K at 8.7 percent above plain spans, gives single-span robustness and lets an auditor flag any assertion that disagrees with its recomputation. This is the observed-versus-asserted distinction the Coalition for Secure AI asks to preserve (Leva, 2026). Our results put a price on it: carrying evidence rather than conclusions costs about six percentage points of record size.'));
A(H('5.2. Mapping onto OpenTelemetry', { size: 20 }));
A(P('Table 4 maps each minimal group onto structures OpenTelemetry already has. The two relation groups, derivation edges and authorisation binding, are links between events, and OpenTelemetry spans already carry links to other spans with attributes of their own. A typed link from a derived value to its sources, and from an effecting call to the approval it relied on, would express both without a new signal type. Source typing overlaps with the retrieval provenance the Coalition for Secure AI has asked for (Leva, 2026). Capability state is the group the coalition proposes to leave to a separate security event schema, referenced by identifier. Our results allow that, on one condition: authority validity and attribution need the full delegation chain with validity intervals at the time of use, so a reference from the span is adequate only if the record it resolves to carries that chain and remains retrievable for as long as the trace must be.'));
A(GAP());
A(TBL(['Group', 'Required semantics', 'Possible carrier'],
  [['R', 'approver typed as human or automated', 'attribute on the approval span'],
   ['S', 'classification and tenant of each retrieved source and of the sent payload', 'retrieval provenance attributes'],
   ['E', 'value identity and derives-from relation', 'span link with a link-type attribute'],
   ['C', 'capability id, scope, validity, parent and root at time of use', 'attributes, or a reference to a security event that carries them'],
   ['F', 'canonical effect of a tool call', 'attribute on the tool execution span'],
   ['B', 'effecting call to approval, approval to request', 'span link with a link-type attribute']],
  [700, 1980, 1800]));
A(CAP('Table 4. The minimal checkable groups and where they could live. Carriers are illustrative proposals, not existing convention attributes.'));
A(H('5.3. For practice', { size: 20 }));
A(P('Three recommendations follow for an engineer instrumenting an agent deployment. First, record the six minimal groups before adding compliance metadata; they cost about an eighth of what the governance layer adds and answer every determination we test. Second, treat article mappings and similar labels as reporting conveniences, not evidence. Third, decide explicitly how the record will behave under sampling. A record without loss detection will, at some rate set by the sampling policy, give confident wrong answers about absence. Detecting gaps converts those into refusals, and spans that oversight depends on can be exempted from sampling altogether.'));

A(H('6. Threats to validity'));
A(RUNS([{ t: 'Scope of minimality. ', b: true }, { t: 'The minimal set is minimal for six determinations, these resolvers and this corpus. A different determination, such as one about model version or prompt content, would need other attributes. The result is a lower bound on what oversight needs, not a complete schema.' }]));
A(RUNS([{ t: 'Generated corpus. ', b: true }, { t: 'Trajectories are generated, with ground truth by construction, as in the earlier study. Real sessions are longer, interleaved and noisier. The minimal sets are structural and were identical across five corpus seeds, but absolute coverage under loss depends on trajectory length and on how often determinations rest on absence.' }]));
A(RUNS([{ t: 'Cost measure. ', b: true }, { t: 'We measure JSON bytes. Production exporters use OTLP protocol buffers and may intern keys, so absolute sizes would differ; relative ordering is likely to hold because the dominant groups dominate by field count. We do not measure instrumentation latency, label-propagation effort across connectors, or privacy exposure, which may favour smaller records further.' }]));
A(RUNS([{ t: 'Correct runtime. ', b: true }, { t: 'Sink assertions are always correct in simulation. The value of checkability is argued, not measured; measuring it would require injecting faults into the enforcing runtime.' }]));
A(RUNS([{ t: 'Uniform loss. ', b: true }, { t: 'Production sampling is usually head-based and drops whole traces, or is tail-based and keeps traces with errors. Uniform span loss models dropped exports and partial ingestion rather than trace sampling, and our gap rule is one of several possible. Tail truncation is tested separately and needs the terminal commitment.' }]));

A(H('7. Conclusion'));
A(P('Agent telemetry does not need to grow by two thirds to support oversight. Six attribute groups, reviewer typing, source typing, derivation edges, capability state, effect signature and authorisation binding, answer every determination we test and allow each answer to be recomputed, at 7.6 percent above plain OpenTelemetry spans. Most of what a governance layer adds today answers nothing. Allowing the runtime to assert its own conclusions is cheaper still, but it gives up the ability to check the enforcer. Under loss, every record we test either gives wrong answers or, with gap detection, refuses many questions, and that trade has to be chosen deliberately. Future work is to test the minimal set on a live agent framework exporting OTLP, to measure the value of checkability by injecting enforcement faults, and to propose the relation groups as span-link conventions to the GenAI working group. Code and results are released alongside the benchmark.'));

A(H('References'));
[
'Costa, M., Kopf, B., Kolluri, A., Paverd, A., Russinovich, M., Salem, A., Tople, S., Wutschitz, L., & Zanella-Beguelin, S. (2025). Securing AI agents with information-flow control [Preprint]. arXiv. https://arxiv.org/abs/2505.23643',
'Crosby, S. A., & Wallach, D. S. (2009). Efficient data structures for tamper-evident logging. In Proceedings of the 18th USENIX Security Symposium (pp. 317-334). USENIX Association.',
'Debenedetti, E., Shumailov, I., Fan, T., Hayes, J., Carlini, N., Fabian, D., Kern, C., Shi, C., Terzis, A., & Tramer, F. (2025). Defeating prompt injections by design [Preprint]. arXiv. https://arxiv.org/abs/2503.18813',
'Dharmadhikari, A. (2026). What agent traces cannot tell you: Evidentiary adequacy of runtime records for agentic AI oversight [Preprint].' + (NAMED ? ' https://github.com/advait27/AI-Research' : ''),
'Janssen, J. (2026). From runtime records to legal findings: An evidentiary-adequacy criterion for agentic AI oversight [Preprint]. arXiv. https://arxiv.org/abs/2607.00941',
'Leva, J. (2026, November 20). [CoSAI WS2] Security-relevant attributes for the GenAI conventions: Overview and scope request (Issue 739) [GitHub issue]. open-telemetry/semantic-conventions-genai. https://github.com/open-telemetry/semantic-conventions-genai/issues/739',
'Naik, N. K., Saroj, A. K., Poudel, V. P., Samantray, S., & Patel, A. (2026). Traccia: An OpenTelemetry-based governance platform for AI systems [Preprint]. arXiv. https://arxiv.org/abs/2607.14309',
'Nannini, L., Leon Smith, A., Maggini, M. J., Panai, E., Feliciano, S., Tiulkanov, A., Maran, E., Gealy, J., & Bisconti, P. (2026). AI agents under EU law [Working paper]. arXiv. https://arxiv.org/abs/2604.04604',
'Nian, Y., Yuan, A., Zhang, H., Li, J., Li, L., Hu, X., Wei, H., Xiao, X., Xiao, C., & Zhao, Y. (2026). Auditable agents [Preprint]. arXiv. https://arxiv.org/abs/2604.05485',
'OpenTelemetry Authors. (2026). Semantic conventions for generative AI systems (Version 0.1.0) [Specification]. https://github.com/open-telemetry/semantic-conventions-genai',
'Regulation (EU) 2024/1689 of the European Parliament and of the Council of 13 June 2024 laying down harmonised rules on artificial intelligence (Artificial Intelligence Act). (2024). Official Journal of the European Union, L, 2024/1689.',
'Schneier, B., & Kelsey, J. (1999). Secure audit logs to support computer forensics. ACM Transactions on Information and System Security, 2(2), 159-176. https://doi.org/10.1145/317087.317089',
'Shapley, L. S. (1953). A value for n-person games. In H. W. Kuhn & A. W. Tucker (Eds.), Contributions to the theory of games II (pp. 307-317). Princeton University Press.',
'Shi, T., He, J., Wang, Z., Li, H., Wu, L., Guo, W., & Song, D. (2025). Progent: Securing AI agents with privilege control [Preprint]. arXiv. https://arxiv.org/abs/2504.11703',
'Sigelman, B. H., Barroso, L. A., Burrows, M., Stephenson, P., Plakal, M., Beaver, D., Jaspan, S., & Shanbhag, C. (2010). Dapper, a large-scale distributed systems tracing infrastructure (Technical Report dapper-2010-1). Google.',
'Solozobov, O. (2026a). DEMM-Bench: A cross-regime benchmark for agent-runtime governance-evidence sufficiency [Preprint]. arXiv. https://arxiv.org/abs/2606.20634',
'Solozobov, O. (2026b). Property-level reconstructability of agent decisions: An anchor-level pilot across vendor SDK adapter regimes [Preprint]. arXiv. https://arxiv.org/abs/2605.12078',
'Wang, Y., Zhang, J., Wu, Z., Cai, T., Liu, Z., Sun, Z., Zheng, M., Dong, M., Qiu, Y.-X., Yin, X., & Zhu, Y. (2026). From agent traces to trust: A survey of evidence tracing and execution provenance in LLM agents [Preprint]. arXiv. https://arxiv.org/abs/2606.04990'
].forEach(r => A(REF(r)));

const doc = new Document({
  ...(NAMED ? { creator: 'Advait Dharmadhikari', lastModifiedBy: 'Advait Dharmadhikari',
    title: 'What an Agent Trace Must Carry: Minimal Oversight-Ready Telemetry for Agentic AI' } : {}),
  numbering: { config: [{ reference: 'b', levels: [{ level: 0, format: LevelFormat.BULLET, text: '•',
    alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 320, hanging: 180 } } } }] }] },
  styles: { default: { document: { run: { font: F, size: 20 } } } },
  sections: [
    { properties: { page: { size: { width: 12240, height: 15840 },
        margin: { top: 1440, bottom: 1440, left: 1440, right: 1440 } } }, children: front },
    { properties: { type: SectionType.CONTINUOUS, column: { count: 2, space: 400, equalWidth: true },
        page: { size: { width: 12240, height: 15840 },
          margin: { top: 1440, bottom: 1440, left: 1440, right: 1440 } } }, children: K }
  ]
});
Packer.toBuffer(doc).then(b => { fs.writeFileSync(OUTNAME, b); console.log('written', OUTNAME, b.length); });
