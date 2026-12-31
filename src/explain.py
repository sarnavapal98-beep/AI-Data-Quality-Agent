"""Explain an issue and recommend one fix.

Every explainer returns the SAME shape, so the rules-only version (this file)
and the LLM version (added later) can be compared fairly:

    {"explanation": str,        # what is wrong and why it matters
     "recommended_fix": str,    # always a name from the suggestions, or None
     "reason": str}             # why that fix was chosen
"""

EXPLANATIONS = {
    "duplicate_rows": "Some rows appear more than once. Repeated rows count the same record twice and distort totals and averages.",
    "missing_values": "The column '{column}' has empty cells. Many calculations and models cannot use empty values.",
    "inconsistent_category": "The column '{column}' writes the same thing in different ways (for example different capital letters or spaces), so it is counted as separate groups.",
    "category_typo": "The column '{column}' has a rare value that looks like a misspelling of a common one. Misspellings split one group into two.",
    "mixed_types": "The column '{column}' is mostly numbers, but some cells contain text. The whole column is then treated as text and cannot be averaged or compared.",
    "negative_values": "The column '{column}' has negative numbers, which are not normally possible for this kind of value (such as an age or a price).",
    "outliers": "The column '{column}' has values far outside the normal range. They may be typing mistakes or rare but real cases.",
    "future_dates": "The column '{column}' has dates that are in the future, which is usually a data-entry mistake.",
}


def explain_with_template(issue, suggestions):
    """Rules-only explanation: fixed text per issue type, first suggestion wins."""
    text = EXPLANATIONS.get(issue["type"], "This issue type has no explanation yet.")
    explanation = text.format(column=issue.get("column"))
    if not suggestions:
        return {
            "explanation": explanation,
            "recommended_fix": None,
            "reason": "No automatic fix is available.",
        }
    best = suggestions[0]
    return {
        "explanation": explanation,
        "recommended_fix": best["fix"],
        "reason": "Listed first because it is the safest standard option for this issue type.",
    }


def validate_recommendation(result, suggestions):
    """Make sure a recommendation only names a fix that was actually suggested.

    Used for the LLM later: if it names anything else, we ignore its choice.
    """
    allowed = {s["fix"] for s in suggestions}
    fix = result.get("recommended_fix")
    if fix is not None and fix not in allowed:
        return {**result, "recommended_fix": None,
                "reason": "The suggested fix was not in the allowed list, so it was ignored."}
    return result