import requests
import json
import uuid
import logging
from google.genai import types
from .config import (
    LLM_GATEWAY_URL,
    LLM_GATEWAY_AUTH_TOKEN,
    LLM_GATEWAY_MODEL,
    LLM_GATEWAY_CORRELATION_ID,
    LLM_GATEWAY_REQUEST_ID,
)

logger = logging.getLogger(__name__)

def call_llm_gateway(messages, system_instruction=None, temperature=0.2, max_tokens=512):
    """
    Call the Sysco LLM Gateway with the provided messages and system instruction.
    """
    request_id = LLM_GATEWAY_REQUEST_ID or str(uuid.uuid4())
    headers = {
        "Authorization": f"Bearer {LLM_GATEWAY_AUTH_TOKEN}",
        "Syy-Correlation-Id": LLM_GATEWAY_CORRELATION_ID,
        "Syy-Request-Id": request_id,
        "Content-Type": "application/json",
    }

    # Format messages for the gateway
    formatted_messages = []
    
    if system_instruction:
        formatted_messages.append({
            "role": "system",
            "content": [{"type": "text", "text": str(system_instruction)}]
        })
    
    # Role mapping: model -> assistant
    role_map = {
        "user": "user",
        "model": "assistant",
        "system": "system"
    }

    for msg in messages:
        # Handle google.genai.types.Content or dict
        role = getattr(msg, 'role', msg.get('role') if isinstance(msg, dict) else 'user')
        mapped_role = role_map.get(role, "user")
        
        parts = getattr(msg, 'parts', msg.get('parts') if isinstance(msg, dict) else [])
        
        content_text = ""
        if isinstance(parts, list):
            for part in parts:
                if hasattr(part, 'text'):
                    content_text += part.text or ""
                elif isinstance(part, dict) and 'text' in part:
                    content_text += part.get('text') or ""
        elif hasattr(parts, 'text'): # Handle cases where parts is not a list but has text
             content_text = parts.text

        if content_text:
            formatted_messages.append({
                "role": mapped_role,
                "content": [{"type": "text", "text": content_text}]
            })

    payload = {
        "model": LLM_GATEWAY_MODEL,
        "messages": formatted_messages,
        "temperature": temperature,
        "max_tokens": max_tokens,
        "stream": False,
    }

    try:
        print(f"DEBUG: POST {LLM_GATEWAY_URL}")
        response = requests.post(LLM_GATEWAY_URL, headers=headers, json=payload)
        
        if response.status_code != 200:
            print(f"DEBUG: Gateway returned status {response.status_code}")
            print(f"DEBUG: Gateway response: {response.text}")
            
        response.raise_for_status()
        data = response.json()
        
        if "choices" in data and len(data["choices"]) > 0:
            return data["choices"][0]["message"]["content"]
        else:
            print(f"DEBUG: Unexpected gateway response format: {data}")
            return "Error: Unexpected response from LLM gateway."
            
    except Exception as e:
        print(f"DEBUG: Exception in call_llm_gateway: {str(e)}")
        if hasattr(e, 'response') and e.response is not None:
             print(f"DEBUG: Error response content: {e.response.text}")
        return f"Error calling LLM gateway: {str(e)}"
