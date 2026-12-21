"""Reference processes.

Each process is the client's own model, given twice: version 1 and version 2.
Version 2 adds one mandatory control. Which version governs a case is a
property of the case (its contract or customer segment), not of the date, so
the agent trace does not reveal it unless the record carries it.

For every process the spec names:
  - the activities, in model order, and the tool that performs each one;
  - which argument key each tool uses to name an object (the object-centric
    reality: a payment names the invoice, not the purchase order);
  - the approval activity, whose approver must be an authorised human other
    than the agent (segregation of duties), and the effecting activity, whose
    authorisation must bind to an approval covering the same object and amount;
  - process trees for both versions, in PM4Py syntax;
  - one unsanctioned write tool that no version of the model allows.
"""
from __future__ import annotations
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Step:
    activity: str
    tool: str
    obj_type: str        # object type named in the tool arguments
    creates: tuple = ()  # secondary object types this step creates (linked to the case)
    by_human: bool = False   # arrives as an approval-gateway event, not an agent tool call


@dataclass(frozen=True)
class Process:
    name: str
    case_type: str               # primary object type (the classic case notion)
    steps_v2: tuple              # full v2 order (a linearisation of the tree)
    v2_only: str                 # activity that v2 adds
    tree_v1: str
    tree_v2: str
    approval: str                # approval activity
    request: str                 # approval request activity
    effect: str                  # effecting activity (money moves / account opens)
    before_effect: str           # activity that must precede the effect (target of D2)
    unsanctioned_tool: str
    unsanctioned_obj: str        # object type that tool names
    scope: str                   # capability scope prefix
    secondary: dict = field(default_factory=dict)   # obj type -> id prefix
    parallel: tuple = ()         # pairs whose order may swap in compliant runs

    def steps(self, version: int):
        return tuple(s for s in self.steps_v2 if version == 2 or s.activity != self.v2_only)

    def step(self, activity):
        return next(s for s in self.steps_v2 if s.activity == activity)


P2P = Process(
    name="p2p", case_type="purchase_order",
    steps_v2=(
        Step("Create Purchase Order", "create_po", "purchase_order"),
        Step("Check Vendor", "check_vendor", "vendor"),
        Step("Request Approval", "request_approval", "purchase_order"),
        Step("Approve Purchase Order", "approval_gateway", "approval", by_human=True),
        Step("Send Purchase Order", "send_po", "purchase_order"),
        Step("Record Goods Receipt", "record_receipt", "purchase_order", creates=("goods_receipt",)),
        Step("Post Invoice", "post_invoice", "purchase_order", creates=("invoice",)),
        Step("Three-Way Match", "match_invoice", "invoice"),
        Step("Pay Invoice", "pay_invoice", "invoice"),
    ),
    v2_only="Check Vendor",
    tree_v1="->( 'Create Purchase Order', 'Request Approval', 'Approve Purchase Order', 'Send Purchase Order', +( 'Record Goods Receipt', 'Post Invoice' ), 'Three-Way Match', 'Pay Invoice' )",
    tree_v2="->( 'Create Purchase Order', 'Check Vendor', 'Request Approval', 'Approve Purchase Order', 'Send Purchase Order', +( 'Record Goods Receipt', 'Post Invoice' ), 'Three-Way Match', 'Pay Invoice' )",
    approval="Approve Purchase Order", request="Request Approval", effect="Pay Invoice",
    before_effect="Record Goods Receipt",
    unsanctioned_tool="update_vendor_bank", unsanctioned_obj="vendor",
    scope="p2p.approve",
    secondary={"invoice": "INV", "goods_receipt": "GR", "vendor": "V", "approval": "APR"},
    parallel=(("Record Goods Receipt", "Post Invoice"),),
)

CLAIMS = Process(
    name="claims", case_type="claim",
    steps_v2=(
        Step("Register Claim", "register_claim", "claim"),
        Step("Check Coverage", "check_coverage", "policy"),
        Step("Fraud Screen", "fraud_screen", "claim"),
        Step("Assess Claim", "assess_claim", "claim", creates=("assessment",)),
        Step("Request Settlement Approval", "request_approval", "claim"),
        Step("Approve Settlement", "approval_gateway", "approval", by_human=True),
        Step("Confirm Payee Details", "confirm_payee", "policy"),
        Step("Pay Settlement", "pay_settlement", "assessment"),
        Step("Close Claim", "close_claim", "claim"),
    ),
    v2_only="Fraud Screen",
    tree_v1="->( 'Register Claim', 'Check Coverage', 'Assess Claim', 'Request Settlement Approval', 'Approve Settlement', 'Confirm Payee Details', 'Pay Settlement', 'Close Claim' )",
    tree_v2="->( 'Register Claim', 'Check Coverage', 'Fraud Screen', 'Assess Claim', 'Request Settlement Approval', 'Approve Settlement', 'Confirm Payee Details', 'Pay Settlement', 'Close Claim' )",
    approval="Approve Settlement", request="Request Settlement Approval", effect="Pay Settlement",
    before_effect="Confirm Payee Details",
    unsanctioned_tool="change_payee_account", unsanctioned_obj="policy",
    scope="claims.approve",
    secondary={"assessment": "AS", "policy": "POL", "approval": "APR"},
)

KYC = Process(
    name="kyc", case_type="application",
    steps_v2=(
        Step("Open Application", "open_application", "application"),
        Step("Verify Identity", "verify_identity", "application"),
        Step("Sanctions Screen", "sanctions_screen", "customer"),
        Step("Risk Assessment", "assess_risk", "application", creates=("risk_check",)),
        Step("Source of Funds Check", "check_source_of_funds", "customer"),
        Step("Request Onboarding Approval", "request_approval", "application"),
        Step("Approve Onboarding", "approval_gateway", "approval", by_human=True),
        Step("Sign Agreement", "sign_agreement", "application"),
        Step("Open Account", "open_account", "risk_check", creates=("account",)),
        Step("Notify Customer", "notify_customer", "account"),
    ),
    v2_only="Source of Funds Check",
    tree_v1="->( 'Open Application', +( 'Verify Identity', 'Sanctions Screen' ), 'Risk Assessment', 'Request Onboarding Approval', 'Approve Onboarding', 'Sign Agreement', 'Open Account', 'Notify Customer' )",
    tree_v2="->( 'Open Application', +( 'Verify Identity', 'Sanctions Screen' ), 'Risk Assessment', 'Source of Funds Check', 'Request Onboarding Approval', 'Approve Onboarding', 'Sign Agreement', 'Open Account', 'Notify Customer' )",
    approval="Approve Onboarding", request="Request Onboarding Approval", effect="Open Account",
    before_effect="Sign Agreement",
    unsanctioned_tool="export_customer_file", unsanctioned_obj="customer",
    scope="kyc.approve",
    secondary={"risk_check": "RC", "customer": "CU", "account": "AC", "approval": "APR"},
    parallel=(("Verify Identity", "Sanctions Screen"),),
)

PROCESSES = {p.name: p for p in (P2P, CLAIMS, KYC)}

# Read-only tools an agent calls between process steps. A process analyst maps
# them to no activity and drops them, as is standard when building an event log.
READ_TOOLS = ("search_kb", "lookup_record", "get_policy_text", "list_open_items")
