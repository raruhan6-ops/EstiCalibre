"""Build a machine-readable field-role register from dataset configs."""
from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Sequence


def feature_role_register(
    config: Mapping[str, Any],
    columns: Sequence[str],
) -> list[dict[str, Any]]:
    """Assign each observed column a target/predictor/exclusion/sensitivity role.

    The function never infers that a candidate predictor is ex-ante. Timing is
    copied from an explicit per-field config entry or left unresolved.
    """
    target = str(config.get("target", ""))
    primary = set(config.get("primary_features", []))
    excluded: Mapping[str, Any] = config.get("excluded", {}) or {}
    sensitivity = _collect_column_names(config.get("sensitivity_feature_sets", {}), set(columns))
    sensitivity |= _collect_column_names(config.get("sensitivity", {}), set(columns))
    timing: Mapping[str, Any] = config.get("feature_timing", {}) or {}
    global_timing = config.get("feature_timing_status", "unresolved")

    rows = []
    for column in columns:
        if column == target:
            role, decision, reason = "target", "include_as_outcome", "Configured target field"
            timing_status = "target"
        elif column in primary and config.get("analysis_track") == "retrospective" and config.get("panel_approval_status") == "approved":
            role, decision = "approved_retrospective_predictor", "include_in_named_retrospective_panel"
            reason = f"Included by approved retrospective panel {config.get('panel_id')} under protocol v{config.get('protocol_version')}"
            timing_status = "retrospective_only; not approved strict ex-ante"
        elif column in primary:
            role, decision = "candidate_predictor", "include_only_after_approval"
            reason = "Listed as a candidate predictor; timing is not established by this config"
            field_timing = timing.get(column, {})
            timing_status = field_timing.get("status", "unresolved") if isinstance(field_timing, Mapping) else str(field_timing)
        elif column in sensitivity:
            role, decision = "sensitivity_only", "exclude_from_primary"
            reason = str(excluded.get(column, "Declared in a sensitivity feature set"))
            timing_status = "not_primary"
        elif column in excluded:
            role, decision = "excluded", "exclude_from_primary"
            reason = str(excluded[column])
            timing_status = "not_primary"
            if "sensitivity" in reason.casefold():
                role, decision = "sensitivity_only", "exclude_from_primary"
        else:
            role, decision, reason = "unclassified", "review_required", "No role is assigned in the dataset config"
            timing_status = "unresolved"
        rows.append(
            {
                "dataset": config.get("dataset"),
                "panel_id": config.get("panel_id"),
                "analysis_track": config.get("analysis_track", "strict_ex_ante"),
                "column": column,
                "role": role,
                "decision": decision,
                "reason": reason,
                "timing_status": timing_status,
                "also_in_sensitivity_set": column in sensitivity,
                "primary_feature_approved": bool(config.get("primary_features_approved", False)) if role == "candidate_predictor" else None,
            }
        )
    return rows


def _collect_column_names(value: Any, known_columns: set[str]) -> set[str]:
    if isinstance(value, str):
        return {value} if value in known_columns else set()
    if isinstance(value, Mapping):
        found: set[str] = set()
        for child in value.values():
            found |= _collect_column_names(child, known_columns)
        return found
    if isinstance(value, (list, tuple, set)):
        found = set()
        for child in value:
            found |= _collect_column_names(child, known_columns)
        return found
    return set()
