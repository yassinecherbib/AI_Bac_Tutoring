import sys
import os

# Force UTF-8 output
if sys.stdout.encoding != 'utf-8':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

"""Quick integration test for the enhanced classifier + state machine."""
import asyncio
from app.database import supabase
from app.services.ai_service import generate_chat_response, MODEL
from app.services.classifier import classify_reply


def test_classifier():
    print("=== CLASSIFIER TESTS ===")
    tests = [
        ("oui", "disengaged"),
        ("je sais pas du tout", "disengaged"),
        ("idk", "disengaged"),
        ("c'est trop dur je comprends rien du tout", "disengaged"),
        ("j'en ai marre de cet exercice", "disengaged"),
        ("laisse tomber jsuis perdu", "disengaged"),
        ("je pense que la variable i ne decremente pas dans la boucle", "attempt"),
        ("peut etre que le probleme vient de la condition while", "attempt"),
    ]
    passed = 0
    for text, expected in tests:
        result = classify_reply(text)
        ok = result == expected
        passed += ok
        status = "PASS" if ok else "FAIL"
        print(f'  [{status}] "{text[:50]}" -> {result} (expected {expected})')

    print(f"\nClassifier: {passed}/{len(tests)} passed")
    return passed == len(tests)


async def test_ai():
    print(f"\n=== AI SERVICE TEST (Model: {MODEL}) ===")
    db = supabase
    corr_res = (
        db.table("ai_corrections")
        .select("*, submissions(*, exercises(*))")
        .limit(1)
        .execute()
    )
    if not corr_res.data:
        print("No corrections found — skipping AI test")
        return False
    corr = corr_res.data[0]
    exercise = corr["submissions"]["exercises"]

    # Test first response (AWAITING_FIRST_RESPONSE)
    print("\n--- Test: First Response ---")
    try:
        response = await generate_chat_response(
            correction=corr,
            exercise=exercise,
            chat_history=[],
            new_message="Je ne comprends pas pourquoi ca ne marche pas",
            lang="FR",
        )
        if response:
            words = len(response.split())
            print(f"  Words: {words}")
            print(f"  Content: {response[:300]}")
            ok1 = True
        else:
            print("  FAIL: Empty response")
            ok1 = False
    except Exception as e:
        print(f"  ERROR: {str(e)}")
        ok1 = False

    # Test frustration reset (RESET_TO_FOUNDATIONS)
    print("\n--- Test: Frustration Reset ---")
    fake_history = [
        {"role": "ASSISTANT", "content": "Bonne approche! Qu'est-ce que tu penses de la condition?"},
    ]
    try:
        response2 = await generate_chat_response(
            correction=corr,
            exercise=exercise,
            chat_history=fake_history,
            new_message="c'est trop dur, j'en ai marre",
            lang="FR",
        )
        if response2:
            words2 = len(response2.split())
            print(f"  Words: {words2}")
            print(f"  Content: {response2[:300]}")
            ok2 = True
        else:
            print("  FAIL: Empty response")
            ok2 = False
    except Exception as e:
        print(f"  ERROR: {str(e)}")
        ok2 = False

    # Test normal follow-up (FOLLOWING_UP)
    print("\n--- Test: Normal Follow-up ---")
    try:
        response3 = await generate_chat_response(
            correction=corr,
            exercise=exercise,
            chat_history=fake_history,
            new_message="je pense que le probleme est dans la condition de la boucle, elle ne decremente pas i",
            lang="FR",
        )
        if response3:
            words3 = len(response3.split())
            print(f"  Words: {words3}")
            print(f"  Content: {response3[:300]}")
            ok3 = True
        else:
            print("  FAIL: Empty response")
            ok3 = False
    except Exception as e:
        print(f"  ERROR: {str(e)}")
        ok3 = False

    return ok1 and ok2 and ok3


if __name__ == "__main__":
    classifier_ok = test_classifier()
    
    try:
        ai_ok = asyncio.run(test_ai())
    except Exception as e:
        print(f"CRITICAL AI TEST FAILURE: {str(e)}")
        ai_ok = False

    print("\n" + "=" * 40)
    if classifier_ok and ai_ok:
        print("ALL TESTS PASSED")
    else:
        print("SOME TESTS FAILED")
