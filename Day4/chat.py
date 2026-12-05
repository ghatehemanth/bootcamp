
import os
from dotenv import load_dotenv
from google import genai
import csv
from datetime import datetime   
from google.genai.errors import APIError
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception

def is_retryable_error(exception):
    return (
        isinstance(exception, APIError)
        and exception.code in (429, 500, 502, 503, 504)
    )

@retry(
    retry=retry_if_exception(is_retryable_error),
    wait=wait_exponential(multiplier=1, min=1, max=8),
    stop=stop_after_attempt(4),
    reraise=True
)
def send_message_with_retry(user_input):
    usage_metadata = None

    for chunk in chat.send_message_stream(user_input):
        if chunk.text:
            print(chunk.text, end="", flush=True)

        if chunk.usage_metadata is not None:
            usage_metadata = chunk.usage_metadata

    return usage_metadata

if not os.path.exists("cost_log.csv"):
    with open("cost_log.csv", "w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow([
            "timestamp",
            "model",
            "input_tokens",
            "output_tokens",
            "cost_usd"
        ])

load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

chat = client.chats.create(
    model="gemini-3.5-flash-lite"
)

while True:
    user_input = input("\nYou: ")

    if user_input.lower() == "exit":
        print("Goodbye!")
        break

    print("Gemini: ", end="", flush=True)

    usage_metadata = send_message_with_retry(user_input)

    print()

    if usage_metadata:
        print("Input tokens:", usage_metadata.prompt_token_count)
        print("Output tokens:", usage_metadata.candidates_token_count)
        input_tokens = usage_metadata.prompt_token_count
        output_tokens = usage_metadata.candidates_token_count

        input_cost = (input_tokens / 1_000_000) * 0.30
        output_cost = (output_tokens / 1_000_000) * 2.50

        total_cost = input_cost + output_cost

        print(f"Estimated cost: ${total_cost:.8f}")
        with open("cost_log.csv", "a", newline="") as file:
            writer = csv.writer(file)
            writer.writerow([
                datetime.now().isoformat(),
                "gemini-3.5-flash-lite",
                input_tokens,
                output_tokens,
                total_cost
            ])
