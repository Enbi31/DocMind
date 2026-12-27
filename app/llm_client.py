import json
import urllib.request
import urllib.error


class LocalLLMClient:
    """
    HTTP client for the local llama.cpp OpenAI-compatible server.
    """

    def __init__(
        self,
        base_url: str = "http://127.0.0.1:8080/v1/chat/completions",
        timeout: int = 300
    ):
        self.base_url = base_url
        self.timeout = timeout

    def generate_answer(self, question: str, context_chunks: list[dict]) -> str:
        """
        Send compact retrieved passages to the local Qwen model with strict grounding rules.
        """
        context_blocks = [
            f"[Page {c['page']}]: {c['text']}" for c in context_chunks
        ]
        context_str = "\n\n".join(context_blocks)

        system_prompt = (
            "You are a strict document QA assistant. Answer the user's question ONLY "
            "using the provided excerpts. Always cite the page number like (Page X). "
            "If the excerpts do not contain enough information to answer the question, "
            "reply exactly with: 'The provided document does not contain enough information to answer this question.' "
            "Do not invent facts or page numbers."
        )

        user_prompt = (
            f"Document Excerpts:\n{context_str}\n\n"
            f"Question: {question}\n"
            f"Answer (concise, grounded, with page citations):"
        )

        payload = {
            "model": "qwen2.5-0.5b-instruct",
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            "temperature": 0.1,
            "max_tokens": 100
        }

        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            self.base_url,
            data=data,
            headers={"Content-Type": "application/json"},
            method="POST"
        )

        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                body = json.loads(resp.read().decode("utf-8"))
                return body["choices"][0]["message"]["content"].strip()
        except urllib.error.URLError as exc:
            raise ConnectionError(
                f"Could not connect to local llama-server at {self.base_url}. "
                f"Make sure llama-server is running. Details: {exc}"
            ) from exc
        except TimeoutError as exc:
            raise TimeoutError(
                f"Local LLM timed out after {self.timeout}s. Try reducing top_k or chunk_size."
            ) from exc
        except (KeyError, IndexError, json.JSONDecodeError) as exc:
            raise RuntimeError(f"Unexpected response format from llama-server: {exc}") from exc