import os
import sqlite3
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY_2"))


# Mock Data Sources (CRM Dictionary + In-Memory SQLite)
CRM_DB = {
    1: {"customer_id": 1, "name": "Alice Chen", "plan": "Basic", "status": "Active"},
    2: {"customer_id": 2, "name": "Marcus Vance", "plan": "Premium", "status": "Active"},
    3: {"customer_id": 3, "name": "Priya Nair", "plan": "Enterprise", "status": "Past Due"},
}

def init_orders_db() -> sqlite3.Connection:
    conn = sqlite3.connect(":memory:")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE orders (
            order_id INTEGER PRIMARY KEY,
            customer_id INTEGER,
            item TEXT,
            status TEXT
        )
    """)
    cursor.executemany(
        "INSERT INTO orders VALUES (?, ?, ?, ?)",
        [
            (1041, 1, "Wireless Keyboard", "Delivered"),
            (1042, 2, "4K Monitor", "Out for delivery"),
            (1043, 3, "USB-C Dock", "Processing"),
        ],
    )
    conn.commit()
    return conn

DB_CONN = init_orders_db()

# Tool Definitions
def get_customer(customer_id: int) -> dict:
    """Look up a customer's profile and subscription plan from the CRM by customer_id."""
    customer = CRM_DB.get(customer_id)
    if not customer:
        return {"status": "error", "message": f"Customer ID {customer_id} not found."}
    return {"status": "success", "data": customer}

def get_order_status(order_id: int) -> dict:
    """Look up the shipping and fulfillment status of an order from the SQLite database by order_id."""
    cursor = DB_CONN.cursor()
    cursor.execute(
        "SELECT order_id, customer_id, item, status FROM orders WHERE order_id = ?",
        (order_id,),
    )
    row = cursor.fetchone()
    if not row:
        return {"status": "error", "message": f"Order ID {order_id} not found."}
    return {
        "status": "success",
        "data": {
            "order_id": row[0],
            "customer_id": row[1],
            "item": row[2],
            "order_status": row[3],
        },
    }

# Registry mapping tool names to actual Python callables
TOOL_REGISTRY = {
    "get_customer": get_customer,
    "get_order_status": get_order_status,
}


# Safe Tool Dispatcher
def execute_tool_call(tool_name: str, tool_args: dict) -> dict:
    func = TOOL_REGISTRY.get(tool_name)
    if not func:
        return {
            "status": "error",
            "message": f"Tool '{tool_name}' does not exist. Available tools: {list(TOOL_REGISTRY.keys())}",
        }
    try:
        return func(**tool_args)
    except Exception as e:
        return {"status": "error", "message": f"Error executing '{tool_name}': {str(e)}"}

# Agent Loop 
def ask_agent(user_query: str):
    print(f"\nQuery: {user_query}")
    
    config = types.GenerateContentConfig(
        tools=[get_customer, get_order_status],
        automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
        temperature=0.0,
    )

    contents = [types.Content(role="user", parts=[types.Part.from_text(text=user_query)])]

    while True:
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=contents,
            config=config,
        )
        if not response.function_calls:
            print(f"Answer: {response.text.strip()}")
            break

        contents.append(response.candidates[0].content)

        logged_calls = []
        response_parts = []

        for call in response.function_calls:
            args_str = ", ".join(str(v) for v in call.args.values())
            logged_calls.append(f"Tool: {call.name}({args_str})")

            result = execute_tool_call(call.name, call.args)

            response_parts.append(
                types.Part.from_function_response(
                    name=call.name,
                    response=result,
                )
            )

        print(" | ".join(logged_calls))

        contents.append(types.Content(role="user", parts=response_parts))

# Run Tests
if __name__ == "__main__":
    # Test 1: multi-tool query
    ask_agent("Which plan is customer 2 on and where is order 1042?")

    # Test 2: Unknown IDs
    ask_agent("Check customer 999 and order 8888.")

    print("\n--- Direct Non-Existent Tool Check ---")
    bad_tool_res = execute_tool_call("delete_customer", {"customer_id": 2})
    print("Safe fallback result:", bad_tool_res)
