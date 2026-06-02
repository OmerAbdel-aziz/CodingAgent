import json
import os
import time
from argparse import ArgumentParser

from dotenv import load_dotenv
from google import genai
from google.genai import types
from google.genai.errors import ServerError
from openai import OpenAI

from functions.call_function import call_function
from functions.get_file_content import get_file_content, schema_get_file_content
from functions.get_files_info import get_files_info, schema_get_files_info
from functions.run_python_file import run_python_file, schema_run_python_file
from functions.write_file import write_file, schema_write_file
from prompts import system_prompt

load_dotenv()
gemini_api_key = os.environ.get("GEMINI_API_KEY")
openrouter_api_key = os.environ.get("OPENROUTER_API_KEY")
deepseek_api_key = os.environ.get("DEEPSEEK_API_KEY")
siliconflow_api_key = os.environ.get("SILICONFLOW_API_KEY")
ollama_base_url = os.environ.get("OLLAMA_BASE_URL", "http://localhost:11434/v1")
ollama_model = os.environ.get("OLLAMA_MODEL", "qwen2.5:3b")

CLIENT_TIMEOUT = 30.0

gemini_client = genai.Client(api_key=gemini_api_key, http_options={"timeout": CLIENT_TIMEOUT * 1000}) if gemini_api_key else None
openrouter_client = OpenAI(api_key=openrouter_api_key, base_url="https://openrouter.ai/api/v1", timeout=CLIENT_TIMEOUT) if openrouter_api_key else None
deepseek_client = OpenAI(api_key=deepseek_api_key, base_url="https://api.deepseek.com/v1", timeout=CLIENT_TIMEOUT) if deepseek_api_key else None
siliconflow_client = OpenAI(api_key=siliconflow_api_key, base_url="https://api.siliconflow.cn/v1", timeout=CLIENT_TIMEOUT) if siliconflow_api_key else None
ollama_client = OpenAI(api_key="ollama", base_url=ollama_base_url, timeout=CLIENT_TIMEOUT) if True else None

parser = ArgumentParser(description="Chatbot")
parser.add_argument("prompt", type=str, help="User prompt")
parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
args = parser.parse_args()

gemini_tool = types.Tool(
    function_declarations=[
        schema_get_files_info,
        schema_get_file_content,
        schema_write_file,
        schema_run_python_file,
    ],
)

GEMINI_MODELS = [
    "gemini-2.5-flash",
    "gemini-2.0-flash",
]
DEEPSEEK_MODEL = "deepseek-v4-flash"
SILICONFLOW_MODEL = "Qwen/Qwen3-14B"
OPENROUTER_MODEL = "meta-llama/llama-3.3-70b-instruct:free"


def _schema_to_dict(schema):
    result = {}
    if hasattr(schema.type, "name"):
        result["type"] = schema.type.name.lower()
    else:
        result["type"] = str(schema.type).lower()
    if schema.description:
        result["description"] = schema.description
    if schema.properties:
        result["properties"] = {k: _schema_to_dict(v) for k, v in schema.properties.items()}
        result["required"] = list(schema.properties.keys())
    if schema.items:
        result["items"] = _schema_to_dict(schema.items)
    return result


def to_openai_tools():
    return [
        {
            "type": "function",
            "function": {
                "name": fd.name,
                "description": fd.description,
                "parameters": _schema_to_dict(fd.parameters),
            },
        }
        for fd in gemini_tool.function_declarations
    ]


def _try_gemini(model, user_prompt):
    contents = [types.Content(role="user", parts=[types.Part(text=user_prompt)])]

    backoff = 1
    for attempt in range(3):
        try:
            for _ in range(20):
                response = gemini_client.models.generate_content(
                    model=model,
                    contents=contents,
                    config=types.GenerateContentConfig(
                        system_instruction=system_prompt,
                        tools=[gemini_tool],
                    ),
                )

                if response.usage_metadata is None:
                    raise RuntimeError("API call returned no usage metadata")

                if response.candidates:
                    for candidate in response.candidates:
                        contents.append(candidate.content)

                if not response.function_calls:
                    return response.text

                tool_parts = []
                for fc in response.function_calls:
                    normalized_fc = {"name": fc.name, "args": dict(fc.args) if fc.args else {}}
                    result = call_function(normalized_fc, args.verbose)
                    tool_parts.append(
                        types.Part.from_function_response(
                            name=result["name"],
                            response=result["response"],
                        )
                    )

                contents.append(types.Content(role="tool", parts=tool_parts))
            else:
                print(f"  {model} reached maximum iterations (20) without a final response.")
                return None

        except ServerError as e:
            if e.code == 503:
                print(f"  {model} busy (503), retry {attempt+1}/3 in {backoff}s...")
                time.sleep(backoff)
                backoff *= 2
                continue
            raise

    return None


def _try_openai_compat(client, model_name, provider_label, user_prompt):
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt},
    ]

    backoff = 1
    for attempt in range(3):
        try:
            tools = to_openai_tools()

            for _ in range(20):
                response = client.chat.completions.create(
                    model=model_name,
                    messages=messages,
                    tools=tools or None,
                )

                choice = response.choices[0]
                msg = choice.message

                messages.append({"role": "assistant", "content": msg.content, "tool_calls": msg.tool_calls})

                if not msg.tool_calls:
                    return msg.content

                for tc in msg.tool_calls:
                    call_args = json.loads(tc.function.arguments) if tc.function.arguments else {}
                    normalized_fc = {"name": tc.function.name, "args": call_args}
                    result = call_function(normalized_fc, args.verbose)
                    messages.append(
                        {
                            "role": "tool",
                            "tool_call_id": tc.id,
                            "content": json.dumps(result["response"]),
                        }
                    )
            else:
                print(f"  {provider_label} reached maximum iterations (20) without a final response.")
                return None

        except Exception as e:
            error_str = str(e).lower()
            if attempt < 2 and ("503" in error_str or "429" in error_str or "unavailable" in error_str):
                print(f"  {provider_label} retry {attempt+1}/3 in {backoff}s...")
                time.sleep(backoff)
                backoff *= 2
                continue
            raise

    return None


def _try_provider(provider_label, try_fn):
    try:
        print(f"Trying {provider_label} ...")
        response_text = try_fn()
        if response_text is not None:
            print("Response:", response_text)
            return True
        print(f"  {provider_label} returned empty response")
    except Exception as e:
        print(f"  {provider_label} failed: {e}")
    return False


def main():
    if gemini_api_key:
        print("GEMINI_API_KEY loaded successfully.")
    else:
        print("GEMINI_API_KEY not found.")

    user_prompt = args.prompt

    if ollama_client:
        if _try_provider("Ollama", lambda: _try_openai_compat(ollama_client, ollama_model, "Ollama", user_prompt)):
            return

    # if gemini_client:
    #     for model in GEMINI_MODELS:
    #         if _try_provider(f"Gemini {model}", lambda m=model: _try_gemini(m, user_prompt)):
    #             return
    #
    # if deepseek_client:
    #     if _try_provider("DeepSeek", lambda: _try_openai_compat(deepseek_client, DEEPSEEK_MODEL, "DeepSeek", user_prompt)):
    #         return
    #
    # if siliconflow_client:
    #     if _try_provider("SiliconFlow", lambda: _try_openai_compat(siliconflow_client, SILICONFLOW_MODEL, "SiliconFlow", user_prompt)):
    #         return
    #
    # if openrouter_client:
    #     if _try_provider("OpenRouter", lambda: _try_openai_compat(openrouter_client, OPENROUTER_MODEL, "OpenRouter", user_prompt)):
    #         return

    print("All models failed. No response generated.")


if __name__ == "__main__":
    main()
