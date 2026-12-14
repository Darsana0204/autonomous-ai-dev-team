
from langchain_ollama import ChatOllama

# Shared local AI model
llm = ChatOllama(
    model="qwen2.5-coder:3b",
    temperature=0
)

def test_local_model():
    response = llm.invoke(
        "Write a Python function to add two numbers."
    )

    print("\n===== LOCAL QWEN MODEL RESPONSE =====")
    print(response.content)


if __name__ == "__main__":
    test_local_model()

