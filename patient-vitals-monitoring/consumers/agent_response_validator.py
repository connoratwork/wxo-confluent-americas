#!/usr/bin/env python3
"""
Validate watsonx Orchestrate agent responses for healthcare alerts.
Ensures responses meet schema requirements and contain valid clinical decisions.
"""

from typing import Any, Dict, List, Optional


class AgentResponseValidationError(Exception):
    """Raised when agent response fails validation."""
    pass


def validate_agent_response(response: Dict[str, Any]) -> Dict[str, Any]:
    """
    Validate agent response structure and content.
    
    Args:
        response: Agent response payload
        
    Returns:
        Validated response (same as input if valid)
        
    Raises:
        AgentResponseValidationError: If validation fails
    """
    errors: List[str] = []
    
    # Validate top-level structure
    if not isinstance(response, dict):
        raise AgentResponseValidationError("Response must be a dictionary")
    
    # Check for agentDecision (required)
    if "agentDecision" not in response:
        errors.append("Missing required field: agentDecision")
    else:
        decision_errors = _validate_agent_decision(response["agentDecision"])
        errors.extend(decision_errors)
    
    # Validate optional fields if present
    if "patientContext" in response:
        context_errors = _validate_patient_context(response["patientContext"])
        errors.extend(context_errors)
    
    if "notifications" in response:
        notification_errors = _validate_notifications(response["notifications"])
        errors.extend(notification_errors)
    
    if "processingMetadata" in response:
        metadata_errors = _validate_processing_metadata(response["processingMetadata"])
        errors.extend(metadata_errors)
    
    # Raise exception if any errors found
    if errors:
        error_message = "Agent response validation failed:\n" + "\n".join(f"  - {e}" for e in errors)
        raise AgentResponseValidationError(error_message)
    
    return response


def _validate_agent_decision(decision: Any) -> List[str]:
    """Validate agentDecision structure."""
    errors: List[str] = []
    
    if not isinstance(decision, dict):
        errors.append("agentDecision must be a dictionary")
        return errors
    
    # Required fields
    required_fields = {
        "riskLevel": str,
        "confidenceScore": (int, float),
        "recommendedActions": list
    }
    
    for field, expected_type in required_fields.items():
        if field not in decision:
            errors.append(f"agentDecision missing required field: {field}")
        elif not isinstance(decision[field], expected_type):
            errors.append(f"agentDecision.{field} must be {expected_type}")
    
    # Validate riskLevel enum
    if "riskLevel" in decision:
        valid_risk_levels = ["CRITICAL", "HIGH", "MODERATE", "LOW"]
        if decision["riskLevel"] not in valid_risk_levels:
            errors.append(f"agentDecision.riskLevel must be one of {valid_risk_levels}")
    
    # Validate confidenceScore range
    if "confidenceScore" in decision:
        score = decision["confidenceScore"]
        if isinstance(score, (int, float)):
            if not 0.0 <= score <= 1.0:
                errors.append("agentDecision.confidenceScore must be between 0.0 and 1.0")
    
    # Validate recommendedActions
    if "recommendedActions" in decision:
        actions = decision["recommendedActions"]
        if isinstance(actions, list):
            if len(actions) == 0:
                errors.append("agentDecision.recommendedActions must not be empty")
            else:
                for idx, action in enumerate(actions):
                    action_errors = _validate_recommended_action(action, idx)
                    errors.extend(action_errors)
    
    # Validate optional baselineComparison if present
    if "baselineComparison" in decision:
        baseline_errors = _validate_baseline_comparison(decision["baselineComparison"])
        errors.extend(baseline_errors)
    
    return errors


def _validate_recommended_action(action: Any, index: int) -> List[str]:
    """Validate individual recommended action."""
    errors: List[str] = []
    prefix = f"agentDecision.recommendedActions[{index}]"
    
    if not isinstance(action, dict):
        errors.append(f"{prefix} must be a dictionary")
        return errors
    
    # Required fields
    required_fields = ["priority", "action", "rationale", "timeframe"]
    for field in required_fields:
        if field not in action:
            errors.append(f"{prefix} missing required field: {field}")
    
    # Validate priority is positive integer
    if "priority" in action:
        priority = action["priority"]
        if not isinstance(priority, int) or priority < 1:
            errors.append(f"{prefix}.priority must be a positive integer")
    
    # Validate action is non-empty string
    if "action" in action:
        if not isinstance(action["action"], str) or not action["action"].strip():
            errors.append(f"{prefix}.action must be a non-empty string")
    
    # Validate rationale is non-empty string
    if "rationale" in action:
        if not isinstance(action["rationale"], str) or not action["rationale"].strip():
            errors.append(f"{prefix}.rationale must be a non-empty string")
    
    # Validate timeframe enum
    if "timeframe" in action:
        valid_timeframes = ["IMMEDIATE", "URGENT", "ROUTINE"]
        if action["timeframe"] not in valid_timeframes:
            errors.append(f"{prefix}.timeframe must be one of {valid_timeframes}")
    
    return errors


def _validate_baseline_comparison(comparison: Any) -> List[str]:
    """Validate baseline comparison structure."""
    errors: List[str] = []
    prefix = "agentDecision.baselineComparison"
    
    if not isinstance(comparison, dict):
        errors.append(f"{prefix} must be a dictionary")
        return errors
    
    # Validate numeric fields
    numeric_fields = ["currentValue", "baselineAvg", "percentDeviation"]
    for field in numeric_fields:
        if field in comparison:
            if not isinstance(comparison[field], (int, float)):
                errors.append(f"{prefix}.{field} must be a number")
    
    # Validate trend enum if present
    if "trend" in comparison:
        valid_trends = ["INCREASING", "DECREASING", "STABLE", "FLUCTUATING"]
        if comparison["trend"] not in valid_trends:
            errors.append(f"{prefix}.trend must be one of {valid_trends}")
    
    return errors


def _validate_patient_context(context: Any) -> List[str]:
    """Validate patient context structure."""
    errors: List[str] = []
    
    if not isinstance(context, dict):
        errors.append("patientContext must be a dictionary")
        return errors
    
    # Validate demographics if present
    if "demographics" in context:
        if not isinstance(context["demographics"], dict):
            errors.append("patientContext.demographics must be a dictionary")
    
    # Validate vitalBaselines if present
    if "vitalBaselines" in context:
        if not isinstance(context["vitalBaselines"], dict):
            errors.append("patientContext.vitalBaselines must be a dictionary")
    
    # Validate activeMedications if present
    if "activeMedications" in context:
        if not isinstance(context["activeMedications"], list):
            errors.append("patientContext.activeMedications must be a list")
    
    # Validate diagnoses if present
    if "diagnoses" in context:
        if not isinstance(context["diagnoses"], list):
            errors.append("patientContext.diagnoses must be a list")
    
    return errors


def _validate_notifications(notifications: Any) -> List[str]:
    """Validate notifications structure."""
    errors: List[str] = []
    
    if not isinstance(notifications, list):
        errors.append("notifications must be a list")
        return errors
    
    for idx, notification in enumerate(notifications):
        if not isinstance(notification, dict):
            errors.append(f"notifications[{idx}] must be a dictionary")
            continue
        
        # Required fields
        required_fields = ["recipient", "role", "priority", "message"]
        for field in required_fields:
            if field not in notification:
                errors.append(f"notifications[{idx}] missing required field: {field}")
        
        # Validate role enum
        if "role" in notification:
            valid_roles = ["PHYSICIAN", "NURSE", "SPECIALIST", "RESPIRATORY_THERAPIST", "PHARMACIST"]
            if notification["role"] not in valid_roles:
                errors.append(f"notifications[{idx}].role must be one of {valid_roles}")
        
        # Validate priority enum
        if "priority" in notification:
            valid_priorities = ["STAT", "URGENT", "ROUTINE"]
            if notification["priority"] not in valid_priorities:
                errors.append(f"notifications[{idx}].priority must be one of {valid_priorities}")
        
        # Validate channels if present
        if "channels" in notification:
            if not isinstance(notification["channels"], list):
                errors.append(f"notifications[{idx}].channels must be a list")
            else:
                valid_channels = ["PAGER", "SMS", "EMAIL", "EHR_ALERT", "PHONE"]
                for channel in notification["channels"]:
                    if channel not in valid_channels:
                        errors.append(f"notifications[{idx}].channels contains invalid channel: {channel}")
    
    return errors


def _validate_processing_metadata(metadata: Any) -> List[str]:
    """Validate processing metadata structure."""
    errors: List[str] = []
    
    if not isinstance(metadata, dict):
        errors.append("processingMetadata must be a dictionary")
        return errors
    
    # Validate processingTime if present
    if "processingTime" in metadata:
        if not isinstance(metadata["processingTime"], (int, float)):
            errors.append("processingMetadata.processingTime must be a number")
        elif metadata["processingTime"] < 0:
            errors.append("processingMetadata.processingTime must be non-negative")
    
    # Validate dataSourcesQueried if present
    if "dataSourcesQueried" in metadata:
        if not isinstance(metadata["dataSourcesQueried"], list):
            errors.append("processingMetadata.dataSourcesQueried must be a list")
    
    return errors


def get_validation_summary(response: Dict[str, Any]) -> Dict[str, Any]:
    """
    Get summary of response validation status without raising exceptions.
    
    Args:
        response: Agent response payload
        
    Returns:
        Dictionary with validation summary
    """
    try:
        validate_agent_response(response)
        return {
            "valid": True,
            "errors": [],
            "warnings": []
        }
    except AgentResponseValidationError as e:
        return {
            "valid": False,
            "errors": str(e).split("\n")[1:],  # Skip first line
            "warnings": []
        }


def check_clinical_completeness(response: Dict[str, Any]) -> List[str]:
    """
    Check if response has clinically complete information (beyond schema validation).
    
    Args:
        response: Agent response payload
        
    Returns:
        List of warnings about missing or incomplete clinical information
    """
    warnings: List[str] = []
    
    decision = response.get("agentDecision", {})
    
    # Check for clinical insights
    if "clinicalInsights" not in decision or not decision["clinicalInsights"]:
        warnings.append("No clinical insights provided")
    
    # Check for baseline comparison
    if "baselineComparison" not in decision:
        warnings.append("No baseline comparison provided")
    
    # Check for differential considerations
    if "differentialConsiderations" not in decision or not decision["differentialConsiderations"]:
        warnings.append("No differential considerations provided")
    
    # Check if notifications are present
    if "notifications" not in response or not response["notifications"]:
        warnings.append("No care team notifications generated")
    
    # Check if patient context is present
    if "patientContext" not in response:
        warnings.append("No patient context included")
    else:
        context = response["patientContext"]
        if "vitalBaselines" not in context or not context["vitalBaselines"]:
            warnings.append("No vital signs baseline data included")
        if "activeMedications" not in context or not context["activeMedications"]:
            warnings.append("No active medications data included")
    
    return warnings


# Made with Bob