import os
import time
from typing import Literal, Union
from dotenv import load_dotenv
from google import genai
from google.genai import types
from pydantic import BaseModel, Field, ValidationError

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY_2"))

# Pydantic schema and strict validation rules
class TicketInfo(BaseModel):
    customer_name: str = Field(min_length=1)
    product: str = Field(min_length=1)
    issue_type: Literal["Billing", "Technical", "Account"]
    urgency: int = Field(ge=1, le=5, description="Urgency score strictly between 1 (low) and 5 (critical)")
    summary: str = Field(min_length=5, max_length=200)

# Extraction function with up to 3 self-correcting retries
def extract_ticket_info(ticket_text: str, max_retries: int = 3) -> Union[TicketInfo, dict]:
    system_instruction = (
        "Extract ticket details as a JSON object with exact keys: "
        "customer_name (string), product (string), "
        "issue_type ('Billing', 'Technical', or 'Account'), "
        "urgency (integer from 1 to 5), and summary (concise string)."
    )

    
    contents = [
        types.Content(
            role="user",
            parts=[types.Part.from_text(text=f"Extract info from this ticket:\n{ticket_text}")]
        )
    ]

    for attempt in range(1, max_retries + 1):
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=contents,
            config=types.GenerateContentConfig(
                system_instruction=system_instruction,
                response_mime_type="application/json",
                temperature=0.0,
            ),
        )
        
        raw_json = response.text

        try:
            ticket_info = TicketInfo.model_validate_json(raw_json)
            print(f"Attempt {attempt}: success")
            return ticket_info

        except ValidationError as e:
            first_err = e.errors()[0]
            field = ".".join(str(loc) for loc in first_err["loc"])
            msg = first_err["msg"]
            print(f"Attempt {attempt}: validation error ({field}: {msg})")

            if attempt == max_retries:
                return {
                    "status": "failed",
                    "attempts": max_retries,
                    "error": f"Validation failed after {max_retries} attempts: {field} - {msg}",
                    "last_raw_output": raw_json,
                }


            contents.append(
                types.Content(role="model", parts=[types.Part.from_text(text=raw_json)])
            )
            contents.append(
                types.Content(
                    role="user",
                    parts=[
                        types.Part.from_text(
                            text=f"Your JSON failed validation with error: {e}\nPlease fix the JSON and return only valid JSON."
                        )
                    ],
                )
            )
            time.sleep(1)

# Test with 5 free-text tickets
if __name__ == "__main__":
    sample_tickets = [
        "Hi, I'm Alice Chen. Our Enterprise CloudDB instance has been completely down for 2 hours! Priority level 10 emergency!!",
        "Hello, Marcus Vance here. I noticed a duplicate $49 charge on my Pro Workspace invoice today. Not urgent, just whenever you get a chance.",
        "Hey support, this is Priya Nair. I can't log into Analytics Studio because my 2FA app was wiped when I got a new phone.",
        "David Kim from Acme Corp. The API Gateway is returning 502 Bad Gateway errors on 30% of production traffic right now.",
        "Hi, Sophia Rossi. Please cancel my DesignSuite subscription before next Tuesday so I don't get billed for another year."
    ]

    for idx, ticket in enumerate(sample_tickets, 1):
        print(f"\n--- Ticket {idx} ---")
        result = extract_ticket_info(ticket)
        if isinstance(result, TicketInfo):
            print("Extracted:", result.model_dump())
        else:
            print("Failure Result:", result)
