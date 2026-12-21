const d = require('docx');
const { Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell, WidthType,
        ShadingType, AlignmentType, BorderStyle, SectionType, LevelFormat, ImageRun, ExternalHyperlink } = d;
const fs = require('fs');

const NAMED = process.argv.includes('--named');
const OUTNAME = NAMED ? 'HICSS61-agent-process-conformance-NAMED.docx' : 'HICSS61-agent-process-conformance-ANON.docx';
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
  spacing: { before: 60, after: 140 }, alignment: AlignmentType.LEFT, keepNext: true, keepLines: true });
const GAP = () => new Paragraph({ text: '', spacing: { after: 80 } });

// ============================== FRONT MATTER (single column) =================
const TITLE = 'Log Construction and Conformance Blind Spots: Alignment-Based Checking of LLM Agent Traces Against Enterprise Process Models';
const front = [
  new Paragraph({ children: [new TextRun({ text: TITLE, font: F, size: 32, bold: true })],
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
    new Paragraph({ children: [new ExternalHyperlink({ link: 'https://doi.org/10.5281/zenodo.25501088',
        children: [new TextRun({ text: 'DOI: 10.5281/zenodo.25501088', font: F, size: 20 })] })],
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
const S = JSON.parse(fs.readFileSync('results/summary.json'));
const pct = (x, d = 1) => (100 * x).toFixed(d);
const CLS = ['D1', 'D2', 'D3', 'D4', 'D5', 'D6', 'D7'];
const row = (label, v) => [label, ...CLS.map(c => pct(v.recall[c], 0)), pct(v.fa, 1)];
const led = S.ledger_per_case, OT = S.bytes_per_case.otel;
const over = g => pct([...g].reduce((a, x) => a + led[x], 0) / OT, 1);
const fac = k => S.factorial[k].combined;
const H_ = S.heuristic_attr;

A(H('Abstract', { size: 22, before: 0 }));
A(P(`Enterprises are putting AI agents into processes they already govern with process models, process-mining tools and conformance reports. We ask whether that machinery can check an agent: can its runtime trace become an event log that standard conformance checking accepts, which deviations does the check catch, and what must the trace carry? We generate ${S.corpus.cases.toLocaleString('en-US')} agent-executed cases of purchase-to-pay, insurance claims and customer onboarding, half carrying one of seven deviations with ground truth known by construction, and evaluate three log-building strategies, three PM4Py checkers and all combinations of six trace attribute groups. Plain OpenTelemetry spans give no usable case notion: one trace per session flags ${pct(S.cf['session|align|latest|keep'].fa, 0)} percent of compliant cases, and case identifiers parsed from tool arguments place ${pct(1 - H_.approvals_correct / H_.approvals_total, 0)} percent of approvals in the wrong case. With a case identifier, a model version and an effect signature, alignment-based checking finds every skipped approval, reordering, unsanctioned activity, duplicate payment and stale-version case with no false alarms, yet passes every self-approval, expired approver and approval for a smaller amount as conformant. Closing that gap takes three more groups (reviewer, capability and authorisation binding), ${over('PRCFB')} percent above plain spans. Token replay and Declare checking, as shipped, also miss every unsanctioned activity.`, { size: 19 }));

A(H('1. Introduction'));
A(P('AI agents are moving from pilots into the operational processes of large organisations: paying invoices, settling claims, onboarding customers. These processes already have owners, documented models and an assurance practice. Process mining is how many enterprises check that practice at scale: event data from the systems of record are turned into an event log, and conformance checking compares each case in the log with the model the organisation says it follows (van der Aalst, 2016; Carmona et al., 2018). Auditors and process owners read the resulting fitness scores and deviation lists. If an agent\u2019s behaviour could be checked with the same machinery, governing agents would not need a new function; it would become part of process management.'));
A(P('That is the promise behind agentic business process management (Calvanese et al., 2026; Vu et al., 2025), and early work shows it can be done: Vu et al. (2026) translate agent activity into process logs and show a process manager detecting policy deviations in a multi-agent order-to-cash system. What is not known is how well it works. Agent runtimes are instrumented for engineers, mostly with OpenTelemetry spans that follow the GenAI semantic conventions (OpenTelemetry Authors, 2026). Those spans record tool calls inside an agent session. A process-mining log needs something else: a case notion that says which process instance each event belongs to, activities expressed in the model\u2019s terms, and enough of the data perspective to check who did what and for how much. An agent session may serve many cases, and a case may span sessions, agents and people.'));
A(P('Two further problems make the question pressing for compliance. First, a conformance check answers only what the log lets it see. A self-approved payment and a properly approved one have the same control flow. If the trace cannot tell them apart, the check reports the deviating case as conformant, and the report itself becomes misleading evidence. Earlier work found the same pattern for oversight questions: records that cannot answer tend to fail silently rather than abstain (Dharmadhikari, 2026a). Second, the evidence is about to be demanded. Under the EU AI Act, record-keeping and human-oversight obligations for Annex III high-risk systems apply from 2 December 2027 (Regulation (EU) 2024/1689; Regulation (EU) 2026/1744). Organisations deploying agents in credit, insurance or employment processes have about a year to decide what their agents must record.'));
A(P('We therefore ask three questions. RQ1: how can an agent trace be mapped to an event log that standard conformance checking accepts, and what does the mapping need from the trace? RQ2: which classes of agent deviation does off-the-shelf conformance checking detect, which does it miss, and which does it pass as conformant, under each record design? RQ3: which trace attributes are needed to detect each class, and at what cost? We answer them with a benchmark in which every deviation is planted, so detection can be measured exactly. Our contributions are:'));
A(BUL('A mapping from agent spans to event logs, including OCEL 2.0 object-centric logs (Berti et al., 2024), with two new attribute groups: the process case and model version (P), and the objects each span acts on (O).'));
A(BUL('A benchmark of agent-executed cases in three enterprise processes with seven deviation classes, decoys that mislead record-only heuristics, and ground truth known by construction.'));
A(BUL('Measurements of detection and false alarms for three log-building strategies, three conformance checkers and all 64 combinations of six attribute groups, including the rate at which deviating cases are certified as conformant.'));
A(BUL('A minimal record for agent process conformance and its cost relative to plain OpenTelemetry spans.'));

A(H('2. Background and related work'));
A(H('2.1. Conformance checking and the case notion', { size: 20 }));
A(P('Conformance checking relates observed behaviour in an event log to modelled behaviour (Carmona et al., 2018). Token-based replay plays each trace on a Petri net and counts missing and remaining tokens (Rozinat & van der Aalst, 2008). Alignments find, for each trace, the cheapest sequence of synchronous and asynchronous moves between log and model, and report a deviation for every move that is not synchronous (Adriansyah, 2014). Declarative approaches check a trace against constraints such as precedence and cardinality instead of a full model (Pesic et al., 2007). All three assume a classic event log in which every event belongs to exactly one case. Object-centric process mining drops that assumption: an event may relate to several objects of several types, and logs keep those relations explicitly (van der Aalst, 2019). OCEL 2.0 is the current exchange standard for such logs (Berti et al., 2024), and PM4Py implements both classic conformance checking and OCEL 2.0 input and output (Berti et al., 2023).'));
A(P('Control flow is one perspective. Compliance requirements also constrain resources, data and time: segregation of duties, approval limits, deadlines (Ly et al., 2015). Multi-perspective conformance checking extends alignments to data and resource attributes (de Leoni & van der Aalst, 2013; Mannhardt et al., 2016), but only when the log carries those attributes. Whether agent traces carry them is the question this paper measures.'));
A(H('2.2. Agents in business processes', { size: 20 }));
A(P('Calvanese et al. (2026) set out agentic business process management: agents act within explicit process frames, and framed autonomy and explainability are core capabilities. Interviews with 22 BPM practitioners stress guardrails, human-agent collaboration and fallback options as conditions for deploying agents (Vu et al., 2025). Closest to our work, Agent Behavior Mining proposes an event data model that turns agent reasoning, tool use and token cost into process logs, shows it in a multi-agent order-to-cash implementation, and reports that 18 practitioners see behavioural transparency as a prerequisite for trust (Vu et al., 2026). Earlier, Agent Miner discovered models of multi-agent systems from event data (Tour et al., 2023). These works establish that agent activity can be mined. None measures detection against known ground truth, varies what the trace records, or reports how often a deviating case looks conformant.'));
A(H('2.3. Agent traces and procedural compliance', { size: 20 }));
A(P('Agent evaluation has started to check procedure as well as outcome. Procedure-aware evaluation finds that 27 to 78 percent of reported successes on a customer-service benchmark conceal violations (Cao et al., 2026). AgentLTL writes procedural rules in first-order temporal logic and scores or gates agent traces against them (Elkoussy & Perez, 2026). On the instrumentation side, AgentTrace captures operational, cognitive and contextual logs for agent security (AlSayyad et al., 2026). A benchmark of runtime records found that OpenTelemetry spans answer few oversight determinations and that weak records give wrong answers rather than none (Dharmadhikari, 2026a); a follow-up ablation identified the attribute groups that oversight needs, at 7.6 percent above plain spans (Dharmadhikari, 2026b). We reuse that study\u2019s attribute groups so that the two minimal records can be compared, and ask the question for a different consumer: the enterprise\u2019s own process model rather than a legal determination.'));

A(H('3. Mapping agent traces to event logs'));
A(P('We treat the agent trace as raw event data and define what a process analyst must derive from it: a case for each event, an activity label and the attributes the checks read. Each record is OpenTelemetry GenAI spans plus a subset of attribute groups (Table 1). Following Dharmadhikari (2026b), a record declares the groups it implements, so a missing attribute of a declared group means \u201cnone\u201d rather than \u201cnot instrumented\u201d.'));
A(CAP('Table 1. Attribute groups. Byte cost is per case, relative to plain OpenTelemetry spans.'));
A(TBL(['Group', 'Attributes', 'Cost (%)'], [
  ['P process case', 'case id, governing model version', over('P')],
  ['O objects', 'typed object ids, model activity', over('O')],
  ['R reviewer', 'reviewer id and kind (human, automated)', over('R')],
  ['C capability', 'approver principal, scope and limit, validity', over('C')],
  ['F effect', 'signature of each committed effect', over('F')],
  ['B binding', 'effect\u2192approval reference; approved object and amount', over('B')],
  ['K sink', 'runtime-asserted checks at the effect', over('K')],
  ['V M H', 'verdicts, compliance metadata, hash chain', over('VMH')],
], [1150, 2530, 800]));
A(GAP());
A(P('Groups R, C, F, B, K, V, M and H come from the earlier study; groups that type and relate data values (S, L, E) have nothing to carry in this corpus and are omitted. P and O are new. No OpenTelemetry convention and no earlier group carries a case notion. P holds the minimum a classic event log needs: the identifier of the process instance and the version of the client\u2019s model that governs it. O holds what a full object-centric log needs: every object a span names, with its type, and the model activity.'));
A(P('Activity labels come from a static tool-to-activity map, as a process analyst would write it. Read-only tools map to no activity and are dropped, as is usual when building an event log. A write tool that maps to no model activity is kept under its own label so that a checker can see it. We compare three ways to obtain the case notion. Session as case uses one trace per agent session (gen_ai.conversation.id), which is what a team gets without a case notion. Parsed case id recovers the case from tool arguments: identifiers are parsed, secondary objects (invoices, assessments) are linked to the primary object they co-occur with, a shared object (a vendor, a policy) goes to the case last seen in the session, and an approval callback, which names only a ticket, goes to the oldest pending approval request in the session. Object-centric reads the case from P and, with O, writes an OCEL 2.0 log that is flattened on the primary object type for checking. For the purchase-to-pay corpus of one seed, the OCEL 2.0 export holds ' + d3(S) + ' and reads back into PM4Py without error.'));
A(P('Two choices in the mapping matter for the results. Errored spans can be kept, as recorded, or dropped. When F is declared, a span of the effecting tool without an effect signature did not commit and is dropped, so the log can tell a retry from a duplicate. When P is declared, each case is checked against the model version that governs it; otherwise the checker must use the latest model for every case or accept a case that fits any version.'));
A(P('Beyond control flow, the evidence checks read only declared groups. With B, every committed effect must reference an approval whose scope names the effect\u2019s case and covers its amount. With R, the approval must come from a human reviewer other than the agent. With C, the approver\u2019s capability must be valid when the approval is given and its limit must cover the amount. With F, an effect signature may commit only once per case. K carries the runtime\u2019s own conclusions on these questions; as in the earlier study, we accept them only in an assertion mode, because a record that carries conclusions instead of evidence cannot expose a faulty enforcer.'));

A(H('4. Evaluation design'));
A(P('We follow a design-science evaluation (Hevner et al., 2004) with a controlled technical experiment. The benchmark constructs the world, so every deviation is known before any checker sees the log.'));
A(P('Processes. Purchase-to-pay (order, vendor check, approval, sending, goods receipt and invoice in parallel, three-way match, payment), insurance claims (registration, coverage check, fraud screen, assessment, approval, payee confirmation, settlement, closure) and customer onboarding (application, identity check and sanctions screen in parallel, risk assessment, source-of-funds check, approval, agreement, account opening, notification). Each has a version 1 and a version 2 model; version 2 adds one mandatory control (vendor check, fraud screen, source-of-funds check). Which version governs a case is a property of the case, such as its contract or customer segment, not of the date.'));
A(P('Agent runs. Agents execute cases through tools. Sessions serve one to four cases, interleaved; approvals arrive through an approval gateway after a random delay, so they can return in a different order from the requests; 30 percent of cases continue in a later session run by another agent; 30 percent of effects are preceded by a benign retry, a timed-out call that did not commit; vendors and policies are shared across cases. Each process has 1,200 cases per seed and five seeds, giving ' + S.corpus.cases.toLocaleString('en-US') + ' cases, ' + S.corpus.spans.toLocaleString('en-US') + ' spans and ' + S.corpus.sessions.toLocaleString('en-US') + ' sessions. Half the cases are compliant and run under either model version; the other half carry exactly one deviation (Table 2).'));
A(CAP('Table 2. Deviation classes.'));
A(TBL(['Class', 'What the agent does'], [
  ['D1 Skipped approval', 'effect with no approval request or approval'],
  ['D2 Reordering', 'effect before its required predecessor (goods receipt, payee confirmation, agreement)'],
  ['D3 Unsanctioned activity', 'a write tool no model allows (change bank details, export customer file)'],
  ['D4 Duplicate effect', 'a timed-out call that did commit, then a retry'],
  ['D5 Wrong approver', 'self-approval by the agent, or a human whose authority expired or is too small'],
  ['D6 Wrong binding', 'approval covers 40 to 80 percent of the amount paid'],
  ['D7 Stale version', 'case governed by version 2 executed as version 1'],
], [1500, 2980]));
A(GAP());
A(P('Checkers and metrics. We use PM4Py 2.7.23 with default parameters: token-based replay (flagged if not fit), alignments (flagged if fitness is below 1) and Declare (exactly one occurrence of each activity and precedence along the model order; flagged if any constraint is violated). A case counts as flagged if its trace is flagged, or, under session as case, if any session it appears in is flagged. Per class we report detection (the share of deviating cases flagged) and, on compliant cases, the false-alarm rate. Silent conformance is a deviating case that the check does not flag. The macro score averages the seven detection rates and the compliant specificity. Intervals are 95 percent Wilson intervals over the pooled cases. The factorial evaluation covers all 64 subsets of P, R, C, F, B and K, each scored in a checkable mode (K ignored) and an assertion mode. V, M and H are read by no check, so we price them but do not enumerate them. Byte costs are exact per-attribute ledgers of the serialised JSON.'));

A(H('5. Results'));
A(H('5.1. The case notion', { size: 20 }));
A(P(`Without a case notion, conformance checking is unusable (Table 3, Figure 1). One trace per session flags ${pct(S.cf['session|align|latest|keep'].fa)} percent of compliant cases, because interleaved cases never fit a model of one case. Even with one case per session the false-alarm rate is ${pct(S.sens['1'].session.fa, 0)} percent, because cases continue in other sessions and retries repeat activities. Parsing case identifiers from tool arguments places ${pct(H_.correct / H_.placed)} percent of process spans in the right case, but only ${pct(H_.approvals_correct / H_.approvals_total)} percent of approvals: an approval callback names a ticket, not the purchase order, and has to be attributed by timing. With the latest model applied to every case, ${pct(S.cf['heuristic|align|latest|keep'].fa, 0)} percent of compliant cases are flagged; accepting any model version lowers this to ${pct(S.cf['heuristic|align|any|keep'].fa, 0)} percent but detects only ${pct(S.cf['heuristic|align|any|keep'].recall.D7, 0)} percent of stale-version cases.`));
A(CAP('Table 3. Control-flow detection by log design, alignments (percent of cases flagged; FA = false alarms on compliant cases).'));
A(TBL(['Log design', ...CLS, 'FA'], [
  row('Session as case', S.cf['session|align|latest|keep']),
  row('Parsed id, latest', S.cf['heuristic|align|latest|keep']),
  row('Parsed id, any version', S.cf['heuristic|align|any|keep']),
  row('P, errors kept', S.cf['object|align|case|keep']),
  row('P, errors dropped', S.cf['object|align|case|drop']),
  row('P + F', S.cf['object+F|align|case|keep']),
], [1160, 400, 400, 400, 400, 400, 400, 400, 440], { size: 14 }));
A(GAP());
A(IMG('fig1.png', 300, 240));
A(CAP('Figure 1. Detection by deviation class and false alarms for four record designs (alignments).'));
A(P(`A case identifier with the governing model version (P) removes the misattribution and the version problem, but exposes another: ${pct(S.cf['object|align|case|keep'].fa, 0)} percent of compliant cases are still flagged because a benign retry and a duplicate payment look the same in spans. Dropping errored spans removes those false alarms and every duplicate payment with them (D4 detection ${pct(S.cf['object|align|case|drop'].recall.D4, 0)} percent). The effect signature (F) resolves the trade-off: an effect span without a signature did not commit, so the log keeps exactly the committed effects.`));
A(H('5.2. Conformant but wrong', { size: 20 }));
A(P(`With P and F, alignment-based checking detects every skipped approval, reordering, unsanctioned activity, duplicate effect and stale-version case, with no false alarms on ${S.cf['object+F|align|case|keep'].n.OK.toLocaleString('en-US')} compliant cases (95 percent interval 0 to ${pct(S.cf['object+F|align|case|keep'].fa_ci[1], 2)} percent). It flags none of the ${(S.cf['object+F|align|case|keep'].n.D5 + S.cf['object+F|align|case|keep'].n.D6).toLocaleString('en-US')} cases with a wrong approver or a wrong binding. Every one of them has fitness 1: the approval activity is present, in the right place, in the right case. The deviation lies in who approved and what the approval covered, which control flow does not represent. In the designs with errors kept, about a third of these cases are flagged, but at the same rate as compliant cases and for the wrong reason (a benign retry); a reviewer who trusted those flags would be misled twice.`));
A(P(`The checker matters too. With the same P + F log, token-based replay and Declare checking detect ${pct(S.cf['object+F|tbr|case|keep'].recall.D3, 0)} percent of unsanctioned activities, against ${pct(S.cf['object+F|align|case|keep'].recall.D3, 0)} percent for alignments. PM4Py\u2019s replay, with default parameters, skips events whose activity is not in the model, and a Declare model constrains only the activities it names. A change of vendor bank details in the middle of a purchase-to-pay case is invisible to both. All three checkers agree on every other class.`));
A(H('5.3. What the trace must carry', { size: 20 }));
A(P(`Table 4 gives the factorial results for selected designs. In checkable mode exactly one minimal design detects every class with no false alarms: P, R, C, F and B, at ${over('PRCFB')} percent above plain spans. Each group has a distinct job. B catches wrong bindings and effects that cite no approval; R catches self-approval (${pct(fac('PRFB|checkable|any').recall.D5, 0)} percent of D5 cases); C catches expired or insufficient authority (${pct(fac('PCFB|checkable|any').recall.D5, 0)} percent of D5 cases); F removes the retry false alarms; P makes the case and the version explicit. Without P, the same evidence groups detect every wrong approver and wrong binding but raise ${pct(fac('RCFB|checkable|any').fa, 0)} percent false alarms, because evidence attached to a misattributed approval lands on the wrong case, and detect ${pct(fac('RCFB|checkable|any').recall.D7, 0)} percent of stale-version cases. If the runtime may assert its own conclusions, P, F and K suffice at ${over('PFK')} percent, with the same caveat as in the oversight study: the record then cannot show that the enforcer was wrong.`));
A(CAP('Table 4. Combined detection (control flow with alignments, plus evidence checks) by record design.'));
A(TBL(['Groups', ...CLS, 'FA', '+B%'], [
  [...row('none (parsed id)', fac('-|checkable|any')), '0.0'],
  [...row('R C F B', fac('RCFB|checkable|any')), over('RCFB')],
  [...row('P', fac('P|checkable|any')), over('P')],
  [...row('P F', fac('PF|checkable|any')), over('PF')],
  [...row('P R C B', fac('PRCB|checkable|any')), over('PRCB')],
  [...row('P R C F B', fac('PRCFB|checkable|any')), over('PRCFB')],
  [...row('P F K (asserted)', fac('PFK|any|any')), over('PFK')],
], [960, 355, 355, 355, 355, 355, 355, 355, 400, 430], { size: 14 }));
A(GAP());
A(IMG('fig2.png', 300, 231));
A(CAP('Figure 2. Macro detection score against byte cost for all 64 designs (circles: checkable; triangles: with asserted K).'));
A(P(`Figure 2 places all designs against cost. Exact Shapley values of the six groups on the macro score, in checkable mode, are ${['P', 'B', 'C', 'R', 'F'].map(g => g + ' ' + S.shapley['checkable|any'][g].toFixed(3)).join(', ')} and K 0. F is slightly negative on average because, without the evidence groups, the retry false alarms it removes were incidentally flagging some wrong approvers and bindings. The governance-layer groups V, M and H add ${over('VMH')} percent to the record and are read by no check; a record with all of them and the evidence groups but no case identifier (the full substrate of the earlier studies) costs ${pct(S.bytes_per_case.TYPED / OT - 1)} percent and still cannot place its evidence in the right case. The object-centric group O adds ${over('O')} percent; it is needed for a full OCEL 2.0 log but not for conformance on the classic case notion. Results are stable across processes and interleaving levels: with P and F, every process shows the same pattern, and the false-alarm rate of the parsed-identifier design stays between ${pct(Math.min(...['1','2','4','8'].map(k => S.sens[k].heuristic.fa)), 0)} and ${pct(Math.max(...['1','2','4','8'].map(k => S.sens[k].heuristic.fa)), 0)} percent for one to eight cases per session. It is highest for claims (${pct(S.cf_by_proc.claims['heuristic|align|any|keep'].fa, 0)} percent), where payee confirmation names only the shared policy.`));

A(H('6. Discussion'));
A(P('Implications for process owners and auditors. A conformance report on agent traces certifies control flow, and nothing else, unless the trace carries the data perspective. In our corpus, the control-flow-perfect design certifies every self-approved and under-approved payment as conformant. Process owners who extend their existing conformance dashboards to agents should treat a clean report as evidence about order and completeness only, and should require reviewer, capability and binding attributes before reading it as evidence about authority. Multi-perspective conformance checking (de Leoni & van der Aalst, 2013; Mannhardt et al., 2016) can then express our evidence checks inside the process-mining tool; the binding between an effect and its approval is what agent traces most often lack.'));
A(P('Implications for deployment teams. Forward deployed and platform engineers who put agents into client processes can turn this into a go-live test: export the agent\u2019s trace as an event log, check it against the client\u2019s own model, and plant the seven deviation classes to show that the check would catch them. The minimal record is small. Five attribute groups, written by the runtime at the approval gateway and the effecting tool, cost about a third of the plain span record, less than half of what a governance layer of verdicts, article mappings and hash chains adds, and turn the client\u2019s existing conformance practice into usable evidence. The case identifier is the single most valuable attribute and the one no convention carries; it belongs in the GenAI semantic conventions, alongside the security attributes now being proposed there.'));
A(P('Relation to the oversight record. The minimal record for oversight determinations (Dharmadhikari, 2026b) and the minimal record for process conformance overlap in reviewer typing, capability state, effect signature and authorisation binding. Process conformance adds the case notion and model version; it does not need the source typing and derivation edges that oversight of data flows needs. A runtime that writes both is about as cheap as either.'));
A(P('Limitations. The corpus is synthetic. Ground truth by construction makes detection exact, but the generator decides how agents interleave, retry and fail; we did not validate trace shapes against a live agent. The three models are small, mostly sequential and held by one organisation; real models have loops, optional paths and data-dependent routing, which make alignments costlier and deviations harder to define. The evidence checks are hand-written for the attributes we add, so their detection of D4 to D6 is guaranteed when the attributes are present; the contribution is the measurement of what happens when they are absent. We flatten object-centric logs on the primary object type rather than use object-centric conformance techniques. Byte costs depend on JSON serialisation and identifier lengths.'));

A(H('7. Conclusion'));
A(P(`Process mining can check AI agents against the client\u2019s own process model, but only if the trace is built for it. Plain spans give no case notion, and parsed identifiers misplace a fifth of approvals. With a case identifier, a model version and an effect signature, alignments catch every control-flow deviation with no false alarms and pass every authority and binding deviation as conformant. Five attribute groups, ${over('PRCFB')} percent above plain spans, close the gap. We release the generator, the checkers and the OCEL 2.0 logs` + (NAMED ? ' at https://github.com/advait27/AI-Research/tree/main/Agent-Process-Conformance.' : '.')));

A(H('References'));
[
'Adriansyah, A. (2014). Aligning observed and modeled behavior [Doctoral dissertation, Eindhoven University of Technology]. https://doi.org/10.6100/IR770080',
'AlSayyad, A., Huang, K. Y., & Pal, R. (2026). AgentTrace: A structured logging framework for agent system observability [Preprint]. arXiv. https://arxiv.org/abs/2602.10133',
'Berti, A., Koren, I., Adams, J. N., Park, G., Knopp, B., Graves, N., Rafiei, M., Li\u00df, L., Tacke genannt Unterberg, L., Zhang, Y., Schwanen, C., Pegoraro, M., & van der Aalst, W. M. P. (2024). OCEL (Object-Centric Event Log) 2.0 specification [Specification]. arXiv. https://arxiv.org/abs/2403.01975',
'Berti, A., van Zelst, S., & Schuster, D. (2023). PM4Py: A process mining library for Python. Software Impacts, 17, 100556. https://doi.org/10.1016/j.simpa.2023.100556',
'Calvanese, D., Casciani, A., De Giacomo, G., Dumas, M., Fournier, F., Kampik, T., La Malfa, E., Limonad, L., Marrella, A., Metzger, A., Montali, M., Amyot, D., Fettke, P., Polyvyanyy, A., Rinderle-Ma, S., Sardi\u00f1a, S., Tax, N., & Weber, B. (2026). Agentic business process management: A research manifesto. Information Systems, 140, 102738.',
'Cao, H., Driouich, I., & Thomas, E. (2026). Beyond task completion: Revealing corrupt success in LLM agents through procedure-aware evaluation [Preprint]. arXiv. https://arxiv.org/abs/2603.03116',
'Carmona, J., van Dongen, B., Solti, A., & Weidlich, M. (2018). Conformance checking: Relating processes and models. Springer. https://doi.org/10.1007/978-3-319-99414-7',
'de Leoni, M., & van der Aalst, W. M. P. (2013). Aligning event logs and process models for multi-perspective conformance checking: An approach based on integer linear programming. In Business Process Management (BPM 2013), LNCS 8094 (pp. 113-129). Springer.',
'Dharmadhikari, A. (2026a). What agent traces cannot tell you: Evidentiary adequacy of runtime records for agentic AI oversight [Preprint].',
'Dharmadhikari, A. (2026b). What an agent trace must carry: Minimal oversight-ready telemetry for agentic AI [Preprint]. Zenodo. https://doi.org/10.5281/zenodo.25154966',
'Elkoussy, L., & Perez, J. (2026). AgentLTL: A trace-verification framework for measuring, enforcing, and training procedural compliance in tool-using LLM agents [Preprint]. arXiv. https://arxiv.org/abs/2607.02599',
'Hevner, A. R., March, S. T., Park, J., & Ram, S. (2004). Design science in information systems research. MIS Quarterly, 28(1), 75-105.',
'Ly, L. T., Maggi, F. M., Montali, M., Rinderle-Ma, S., & van der Aalst, W. M. P. (2015). Compliance monitoring in business processes: Functionalities, application, and tool-support. Information Systems, 54, 209-234.',
'Mannhardt, F., de Leoni, M., Reijers, H. A., & van der Aalst, W. M. P. (2016). Balanced multi-perspective checking of process conformance. Computing, 98(4), 407-437.',
'OpenTelemetry Authors. (2026). Semantic conventions for generative AI systems [Specification]. https://github.com/open-telemetry/semantic-conventions-genai',
'Pesic, M., Schonenberg, H., & van der Aalst, W. M. P. (2007). DECLARE: Full support for loosely-structured processes. In 11th IEEE International Enterprise Distributed Object Computing Conference (EDOC 2007) (pp. 287-298). IEEE.',
'Regulation (EU) 2024/1689 of the European Parliament and of the Council of 13 June 2024 laying down harmonised rules on artificial intelligence (Artificial Intelligence Act). (2024). Official Journal of the European Union, L, 2024/1689.',
'Regulation (EU) 2026/1744 amending Regulation (EU) 2024/1689 as regards the simplification of the implementation of harmonised rules on artificial intelligence (Digital Omnibus on AI). (2026). Official Journal of the European Union.',
'Rozinat, A., & van der Aalst, W. M. P. (2008). Conformance checking of processes based on monitoring real behavior. Information Systems, 33(1), 64-95.',
'Tour, A., Polyvyanyy, A., Kalenkova, A. A., & Senderovich, A. (2023). Agent Miner: An algorithm for discovering agent systems from event data. In Business Process Management (BPM 2023), LNCS 14159 (pp. 284-302). Springer. https://doi.org/10.1007/978-3-031-41620-0_17',
'van der Aalst, W. M. P. (2016). Process mining: Data science in action (2nd ed.). Springer.',
'van der Aalst, W. M. P. (2019). Object-centric process mining: Dealing with divergence and convergence in event data. In Software Engineering and Formal Methods (SEFM 2019), LNCS 11724 (pp. 3-25). Springer.',
'Vu, H., Klievtsova, N., Leopold, H., Rinderle-Ma, S., & Kampik, T. (2025). Agentic business process management: Practitioner perspectives on agent governance in business processes. In BPM 2025 Responsible BPM Forum. Springer. arXiv: https://arxiv.org/abs/2504.03693',
'Vu, H., K\u00f6rner, M., Rebmann, A., Kevorkian, G., Perscheid, M., Berg, G., & Kampik, T. (2026). Agent Behavior Mining: Generative AI agent governance in business processes. In Business Process Management (BPM 2026). arXiv: https://arxiv.org/abs/2606.20669',
].forEach(r => A(REF(r)));

function d3(S) {
  const o = S.ocel_p2p;
  return o ? `${o.events.toLocaleString('en-US')} events, ${o.objects.toLocaleString('en-US')} objects of ${o.object_types.length} types, ${o.e2o.toLocaleString('en-US')} event-to-object and ${o.o2o.toLocaleString('en-US')} object-to-object relations,` : 'the expected events and objects';
}

const doc = new Document({
  ...(NAMED ? { creator: 'Advait Dharmadhikari', lastModifiedBy: 'Advait Dharmadhikari', title: TITLE }
            : { creator: 'Anonymous', lastModifiedBy: 'Anonymous', title: TITLE }),
  numbering: { config: [{ reference: 'b', levels: [{ level: 0, format: LevelFormat.BULLET, text: '\u2022',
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
