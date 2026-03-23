import sys
import os
import json
import asyncio
from unittest.mock import MagicMock, AsyncMock

# Set dummy env vars BEFORE importing anything from app
os.environ["GOOGLE_API_KEY"] = "dummy"

# Mock cerebras BEFORE any imports
mock_cerebras_client = MagicMock()
mock_compl = MagicMock()
mock_cerebras_client.chat.completions = mock_compl

def mock_cerebras_init(api_key=None):
    return mock_cerebras_client

sys.modules['cerebras.cloud.sdk'] = MagicMock(Cerebras=mock_cerebras_init)

# Mock prompt_builder
mock_pb = MagicMock()
mock_pb.get_chat_prompt.return_value = "System: Respond in JSON."
mock_pb.get_amir_correction_system_prompt.return_value = "System: Correction JSON."
mock_pb.build_correction_prompt.return_value = "User: Correct this."
sys.modules['app.prompts.prompt_builder'] = mock_pb

# Now import ai_service
import app.services.ai_service as ai_service
ai_service.client = mock_cerebras_client

async def test_chat_response_parsing():
    print("Testing chat response parsing...")
    # Mock model response
    mock_resp_obj = MagicMock()
    mock_choice = MagicMock()
    mock_choice.message.content = '{"tutor_reply": "Excellent travail !", "leaked_solution": false}'
    mock_resp_obj.choices = [mock_choice]
    mock_compl.create.return_value = mock_resp_obj

    result = await ai_service.generate_chat_response("Calculer 2+2", "4", [])
    print(f"Result: {result}")
    assert result == "Excellent travail !"
    print("Pass!")

async def test_anti_leak_fallback():
    print("Testing anti-leak fallback...")
    # Mock model response with leak
    mock_resp_obj = MagicMock()
    mock_choice = MagicMock()
    mock_choice.message.content = '{"tutor_reply": "La réponse est 4", "leaked_solution": true}'
    mock_resp_obj.choices = [mock_choice]
    mock_compl.create.return_value = mock_resp_obj

    result = await ai_service.generate_chat_response("Calculer 2+2", "Je ne sais pas", [])
    print(f"Result: {result}")
    assert "décomposer" in result or "indices" in result or "failli" in result
    print("Pass!")

async def test_invalid_json_fallback():
    print("Testing invalid JSON fallback...")
    # Mock model response with invalid JSON
    mock_resp_obj = MagicMock()
    mock_choice = MagicMock()
    mock_choice.message.content = "This is not JSON at all."
    mock_resp_obj.choices = [mock_choice]
    mock_compl.create.return_value = mock_resp_obj

    result = await ai_service.generate_chat_response("Calculer 2+2", "Je ne sais pas", [])
    print(f"Result: {result}")
    assert len(result) > 0
    print("Pass!")

async def main():
    await test_chat_response_parsing()
    await test_anti_leak_fallback()
    await test_invalid_json_fallback()
    print("\nAll tests passed successfully!")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except Exception as e:
        print(f"\nTest failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
