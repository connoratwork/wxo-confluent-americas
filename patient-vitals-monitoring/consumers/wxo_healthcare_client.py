#!/usr/bin/env python3
"""
HTTP client for synchronous watsonx Orchestrate agent calls for healthcare alerts.
Handles authentication, request/response processing, and error handling.
"""

from __future__ import annotations

import json
import os
import time
from typing import Any, Dict, Optional

import requests
from dotenv import load_dotenv


load_dotenv(dotenv_path="../config/.env")

DEFAULT_TOKEN_TTL_SECONDS = 300
TOKEN_EXPIRY_SKEW_SECONDS = 30

_cached_bearer_token: Optional[str] = None
_cached_bearer_token_expires_at: float = 0.0


def require_env(name: str) -> str:
    """Get required environment variable or raise error."""
    value = os.getenv(name)
    if not value:
        raise ValueError(f"Missing required environment variable: {name}")
    return value


def get_timeout_seconds() -> float:
    """Get HTTP timeout from environment or use default."""
    return float(os.getenv("WXO_TIMEOUT_SECONDS", "60"))


def build_agent_url() -> str:
    """Construct the watsonx Orchestrate agent endpoint URL."""
    base_url = require_env("WXO_INSTANCE_URL").rstrip("/")
    agent_ref = require_env("WXO_AGENT_ID_OR_NAME")
    return f"{base_url}/v1/orchestrate/{agent_ref}/chat/completions"


def is_cached_token_valid() -> bool:
    """Check if cached bearer token is still valid."""
    return bool(_cached_bearer_token) and time.time() < _cached_bearer_token_expires_at


def exchange_api_key_for_bearer_token() -> str:
    """
    Exchange API key for bearer token with watsonx authentication service.
    Caches token with expiry tracking.
    """
    auth_url = require_env("WXO_AUTH_URL")
    api_key = require_env("WXO_API_KEY")

    response = requests.post(
        auth_url,
        headers={
            "Content-Type": "application/x-www-form-urlencoded",
            "Accept": "application/json",
        },
        data={
            "grant_type": "urn:ibm:params:oauth:grant-type:apikey",
            "apikey": api_key,
        },
        timeout=get_timeout_seconds(),
    )

    if not response.ok:
        raise requests.HTTPError(
            f"WXO token exchange failed with status {response.status_code}: {response.text}",
            response=response,
        )

    response_json = response.json()
    token = response_json.get("token") or response_json.get("access_token")

    if not token:
        raise ValueError("WXO token exchange response did not include 'token' or 'access_token'")

    # Calculate token expiry
    expires_in = response_json.get("expires_in")
    ttl_seconds = DEFAULT_TOKEN_TTL_SECONDS
    if expires_in is not None:
        ttl_seconds = max(int(expires_in) - TOKEN_EXPIRY_SKEW_SECONDS, 1)

    # Cache token
    global _cached_bearer_token, _cached_bearer_token_expires_at
    _cached_bearer_token = token
    _cached_bearer_token_expires_at = time.time() + ttl_seconds

    return token


def get_bearer_token() -> str:
    """Get valid bearer token, using cache or fetching new one."""
    if is_cached_token_valid():
        return _cached_bearer_token  # type: ignore[return-value]
    return exchange_api_key_for_bearer_token()


def build_headers() -> Dict[str, str]:
    """Build HTTP headers with authentication."""
    return {
        "Authorization": f"Bearer {get_bearer_token()}",
        "Content-Type": "application/json",
        "Accept": "application/json",
    }


def build_chat_request(agent_payload: Dict[str, Any], thread_id: Optional[str] = None) -> Dict[str, Any]:
    """
    Build chat completion request for watsonx Orchestrate agent.
    
    Args:
        agent_payload: Alert data and context for agent analysis
        thread_id: Optional conversation thread ID for context continuity
        
    Returns:
        Request body for agent API
    """
    request_body: Dict[str, Any] = {
        "messages": [
            {
                "role": "user",
                "content": json.dumps(agent_payload, separators=(",", ":"), ensure_ascii=False),
            }
        ],
        "stream": False,
    }

    if thread_id:
        request_body["thread_id"] = thread_id

    return request_body


def _strip_markdown_fence(text: str) -> str:
    """Remove markdown code fence if present."""
    stripped = text.strip()
    if stripped.startswith("```") and stripped.endswith("```"):
        stripped = "\n".join(stripped.splitlines()[1:-1]).strip()
        if stripped.lower().startswith("json"):
            stripped = stripped[4:].strip()
    return stripped


def _extract_first_json_object(text: str) -> str | None:
    """
    Extract first complete JSON object from text.
    Handles nested objects and escaped quotes.
    """
    start = text.find("{")
    if start == -1:
        return None

    depth = 0
    in_string = False
    escape = False

    for index in range(start, len(text)):
        char = text[index]

        if in_string:
            if escape:
                escape = False
            elif char == "\\":
                escape = True
            elif char == '"':
                in_string = False
            continue

        if char == '"':
            in_string = True
        elif char == "{":
            depth += 1
        elif char == "}":
            depth -= 1
            if depth == 0:
                return text[start : index + 1]

    return None


def _parse_agent_content(content: str) -> Dict[str, Any]:
    """
    Parse agent response content to extract JSON payload.
    Handles various response formats including markdown-wrapped JSON.
    """
    stripped = _strip_markdown_fence(content)

    # Try parsing stripped content first
    candidates = [stripped]
    
    # Also try extracting first JSON object
    extracted = _extract_first_json_object(stripped)
    if extracted and extracted != stripped:
        candidates.append(extracted)

    for candidate in candidates:
        try:
            parsed = json.loads(candidate)
        except json.JSONDecodeError:
            continue
        if isinstance(parsed, dict):
            return parsed

    # If all parsing attempts fail, provide helpful error
    preview = " ".join(stripped.split())[:240]
    raise ValueError(f"Agent returned non-JSON content: {preview}")


def extract_agent_payload(response_json: Dict[str, Any]) -> Dict[str, Any]:
    """
    Normalize various watsonx Orchestrate response shapes to extract the clinical decision payload.
    
    Args:
        response_json: Raw response from agent API
        
    Returns:
        Extracted clinical decision payload
    """
    # Try standard chat completion format
    choices = response_json.get("choices")
    if isinstance(choices, list) and choices:
        first_choice = choices[0]
        if isinstance(first_choice, dict):
            message = first_choice.get("message")
            if isinstance(message, dict):
                content = message.get("content")
                if isinstance(content, dict):
                    return content
                if isinstance(content, str):
                    return _parse_agent_content(content)

    # Try alternative response formats
    for key in ["response", "result", "output", "message", "data"]:
        value = response_json.get(key)
        if isinstance(value, dict):
            return value

    # If no nested structure found, return the whole response
    return response_json


def call_agent_sync(
    agent_payload: Dict[str, Any],
    thread_id: Optional[str] = None,
    max_retries: int = 2
) -> Dict[str, Any]:
    """
    Synchronously call watsonx Orchestrate agent with alert data.
    
    Args:
        agent_payload: Alert and patient context for agent analysis
        thread_id: Optional conversation thread ID
        max_retries: Maximum number of retry attempts on failure
        
    Returns:
        Agent's clinical decision support response
        
    Raises:
        requests.HTTPError: If API call fails after retries
        ValueError: If response cannot be parsed
    """
    last_exception = None
    
    for attempt in range(max_retries + 1):
        try:
            response = requests.post(
                build_agent_url(),
                headers=build_headers(),
                json=build_chat_request(agent_payload, thread_id=thread_id),
                timeout=get_timeout_seconds(),
            )
            response.raise_for_status()
            response_json = response.json()
            return extract_agent_payload(response_json)
            
        except requests.exceptions.Timeout as e:
            last_exception = e
            if attempt < max_retries:
                time.sleep(2 ** attempt)  # Exponential backoff
                continue
            raise
            
        except requests.exceptions.RequestException as e:
            last_exception = e
            # Don't retry on 4xx errors (client errors)
            if hasattr(e, 'response') and e.response is not None:
                if 400 <= e.response.status_code < 500:
                    raise
            if attempt < max_retries:
                time.sleep(2 ** attempt)
                continue
            raise
    
    # Should not reach here, but just in case
    if last_exception:
        raise last_exception
    raise RuntimeError("Agent call failed without exception")


def validate_agent_response_structure(response: Dict[str, Any]) -> bool:
    """
    Validate that agent response has required structure.
    
    Args:
        response: Agent response payload
        
    Returns:
        True if valid, False otherwise
    """
    required_fields = ["agentDecision"]
    
    for field in required_fields:
        if field not in response:
            return False
    
    # Validate agentDecision structure
    decision = response.get("agentDecision", {})
    if not isinstance(decision, dict):
        return False
    
    decision_required = ["riskLevel", "confidenceScore", "recommendedActions"]
    for field in decision_required:
        if field not in decision:
            return False
    
    # Validate recommendedActions is a non-empty list
    actions = decision.get("recommendedActions", [])
    if not isinstance(actions, list) or len(actions) == 0:
        return False
    
    return True


# Made with Bob