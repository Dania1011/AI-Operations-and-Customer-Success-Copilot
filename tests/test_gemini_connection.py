
from services.gemini_service import generate_text


print("\nGEMINI API CONNECTION TEST")
print("--------------------------")

result = generate_text(
    "Reply with exactly this sentence: "
    "Gemini integration is working successfully."
)

if result["success"]:

    print("\nPASS:", result["message"])
    print("Model:", result["model"])
    print("Generated response:")
    print(result["text"])

else:

    print("\nFAIL:", result["message"])

    raise RuntimeError(
        "Gemini connection test failed."
    )

print("\nGEMINI CONNECTION TEST COMPLETED")
