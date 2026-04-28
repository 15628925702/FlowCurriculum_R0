"""Tool call parser for FlowCurriculum-R0."""
from __future__ import annotations

import json
import re
from typing import Any


def parse_tool_calls(llm_output: str) -> list[dict[str, Any]]:
    """Parse tool calls from LLM output.

    Supports multiple formats:
    1. XML-style: <tool>api_name(param1="value1", param2="value2")</tool>
    2. JSON-style: {"tool": "api_name", "params": {"param1": "value1"}}
    3. Function-style: api_name(param1="value1", param2="value2")

    Args:
        llm_output: LLM generated text

    Returns:
        List of parsed tool calls
    """
    calls = []

    # Try XML-style format
    xml_pattern = r'<tool>(.*?)</tool>'
    xml_matches = re.findall(xml_pattern, llm_output, re.DOTALL)
    for match in xml_matches:
        call = _parse_function_call(match.strip())
        if call:
            calls.append(call)

    # Try JSON-style format
    if not calls:
        json_pattern = r'\{[^}]*"tool"[^}]*\}'
        json_matches = re.findall(json_pattern, llm_output)
        for match in json_matches:
            try:
                data = json.loads(match)
                if "tool" in data:
                    calls.append({
                        "api": data["tool"],
                        "params": data.get("params", {})
                    })
            except json.JSONDecodeError:
                continue

    # Try function-style format
    if not calls:
        func_pattern = r'(\w+)\((.*?)\)'
        func_matches = re.findall(func_pattern, llm_output)
        for api_name, params_str in func_matches:
            # Filter out common non-API function names
            if api_name.lower() in ['print', 'return', 'if', 'for', 'while', 'def', 'class']:
                continue
            call = _parse_function_call(f"{api_name}({params_str})")
            if call:
                calls.append(call)

    return calls


def _parse_function_call(call_str: str) -> dict[str, Any] | None:
    """Parse a single function-style call.

    Args:
        call_str: Function call string like "api_name(param1="value1", param2=123)"

    Returns:
        Parsed call dict or None
    """
    match = re.match(r'(\w+)\((.*?)\)', call_str, re.DOTALL)
    if not match:
        return None

    api_name = match.group(1)
    params_str = match.group(2)

    params = _parse_parameters(params_str)

    return {
        "api": api_name,
        "params": params
    }


def _parse_parameters(params_str: str) -> dict[str, Any]:
    """Parse parameter string into dict.

    Args:
        params_str: Parameter string like 'param1="value1", param2=123'

    Returns:
        Parameter dict
    """
    params = {}

    # Handle empty params
    if not params_str.strip():
        return params

    # Split by comma (but not inside quotes)
    param_pattern = r'(\w+)\s*=\s*([^,]+)'
    matches = re.findall(param_pattern, params_str)

    for key, value in matches:
        value = value.strip()

        # Remove quotes
        if (value.startswith('"') and value.endswith('"')) or \
           (value.startswith("'") and value.endswith("'")):
            value = value[1:-1]
            params[key] = value
        # Try to parse as number
        elif value.isdigit():
            params[key] = int(value)
        elif value.replace('.', '', 1).isdigit():
            params[key] = float(value)
        # Boolean
        elif value.lower() in ['true', 'false']:
            params[key] = value.lower() == 'true'
        else:
            params[key] = value

    return params
