import os
from llama_cpp import Llama

LLM_MODEL_PATH = os.path.join("models", "llm", "qwen2.5-1.5b-instruct-q4_k_m.gguf")


def load_local_llm() -> Llama:
    if not os.path.exists(LLM_MODEL_PATH):
        raise FileNotFoundError(
            f"Offline LLM model not found at {LLM_MODEL_PATH}. Ensure models/llm/ contains the GGUF file."
        )
    return Llama(
        model_path=LLM_MODEL_PATH,
        n_ctx=3072,
        n_threads=max(2, (os.cpu_count() or 4) - 1),
        verbose=False,
    )


def generate_response(llm: Llama, system_prompt: str, user_prompt: str, max_tokens: int = 650) -> str:
    response = llm.create_chat_completion(
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.1,
        top_p=0.9,
        max_tokens=max_tokens,
    )
    return response["choices"][0]["message"]["content"].strip()