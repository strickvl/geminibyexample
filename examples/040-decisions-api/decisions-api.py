# Decisions API: Zero-Token Routing & Scoring
# Evaluate binary, multi-class, and rubric-score questions in a single forward pass with zero generated output tokens using the `v1beta` Decisions API.

from google import genai

# The Decisions API requires the `v1beta` endpoint.
client = genai.Client(http_options={"api_version": "v1beta"})

# Evaluate all three question types against one shared input prefix in a single call.
result = client.decisions.create(
    model="gemini-decision-2",
    input="Audio cuts out on the left earcup. Fix it today or I cancel.",
    questions={
        # Binary (`noul`) decision: returns a calibrated probability in [0.0, 1.0].
        "is_defect": {
            "type": "noul",
            "instructions": "Determine whether the message reports a hardware or product defect.",
            "criteria": {
                "true_description": "The customer reports broken, faulty, or malfunctioning hardware or software.",
                "false_description": "The message is a billing, shipping, or general inquiry without a defect.",
            },
        },
        # Multi-class (`choice`) decision: picks one label with calibrated class probabilities.
        "department": {
            "type": "choice",
            "instructions": "Route the support ticket to the single best team.",
            "criteria": {
                "billing": "Invoices, refunds, payment methods, or subscription charges.",
                "technical": "Product defects, troubleshooting, firmware, or audio issues.",
                "shipping": "Delivery status, tracking numbers, or damaged parcels.",
                "other": "Anything that does not fit billing, technical, or shipping.",
            },
        },
        # Ordinal rubric (`score`) decision: scores from 0 to N-1 using ordered criteria.
        "churn_risk": {
            "type": "score",
            "instructions": "Rate the customer's immediate cancellation risk.",
            "criteria": [
                "No churn signal",
                "Mild frustration",
                "Mentions alternatives",
                "Threatens to cancel",
            ],
        },
    },
)

# Read the binary `noul` probability (0.0 = false, 1.0 = true) and confidence score.
n = result.answers["is_defect"]
print(f"is_defect: {n.noul:.3f} (confidence={n.confidence:.3f})")

# Read the routed `choice`, confidence, and per-class probability distribution.
c = result.answers["department"]
print(f"department: {c.choice} (confidence={c.confidence:.3f})")
print(f"  probabilities: {c.probabilities}")

# Read the expected rubric `score` (`float`), nearest `legend` bucket, and `probabilities` (keys are `"0"`, `"1"`, ...).
s = result.answers["churn_risk"]
nearest_bucket = str(round(s.score))
print(
    f"churn_risk: {s.score:.2f} -> {s.legend[nearest_bucket]} (confidence={s.confidence:.3f})"
)
print(f"  probabilities: {s.probabilities}")

# Decisions score directly from the forward pass, so output tokens are always 0.
print(f"\nOutput tokens generated: {result.usage.total_output_tokens}")
