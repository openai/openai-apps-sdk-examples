# Shopping cart MCP server (Python)

This example shows how to thread state across conversation turns by pairing `_meta["openai/widgetSessionId"]` with `window.openai.widgetState`. The Python server ships a simple `add_to_cart` tool as an example, plus a widget that stays in sync even when the user adjusts quantities in the UI between turns.

## Installation

Use the same dependencies as the other FastMCP Python examples:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r shopping_cart_python/requirements.txt
```

## Run the server

In one shell, serve the static assets from the repo root:

```bash
pnpm run serve
```

In another shell, start the shopping-cart MCP server (from the repo root):

```bash
python shopping_cart_python/main.py
# or
python -m uvicorn shopping_cart_python.main:app --host 0.0.0.0 --port 8000
```

The server exposes `GET /mcp` for SSE and `POST /mcp/messages?sessionId=...` for follow-up messages, mirroring the other FastMCP examples.

## How the state flow works

- A successful `add_to_cart` call returns the cart identifier in both `structuredContent.cartId` and `_meta["openai/widgetSessionId"]`. Pass that `cartId` in subsequent tool calls to continue the same cart. Omitting it starts a new cart.
- The widget adds the incoming quantities to matching items by name, including quantities edited in the UI. Each successful call returns a fresh `additionId`. The widget saves applied IDs alongside the items in `window.openai.widgetState`, so reopening the same result does not add the items again. Two separate calls with identical items still count twice.
- The widget starts with an empty cart when the incoming identifier changes. The server returns only the items added by the current call.

## Recommended production pattern

This demo leans on `window.openai.widgetState` to illustrate the mechanics. In production, keep the cart in your MCP server (or a backing datastore) instead of relying on client-side state:

- On each `add_to_cart` (or similar) tool call, load the cart from your datastore using the session/cart ID, apply the incoming items, persist the new snapshot, and return it along with `_meta["openai/widgetSessionId"]`.
- From the widget, treat the datastore as the source of truth: every UX interaction (like incrementing quantities) should invoke your backend—either via another MCP tool call or a direct HTTP request—to mutate and re-read the cart.

A lightweight in-memory store works for local testing; swap in a persistent datastore when you move beyond the demo.

## Example demo flow

Start a cart by calling `add_to_cart` with these arguments.

```json
{"items": [{"name": "Eggs", "quantity": 2}]}
```

For the next call, replace `<cartId>` with the first result's `structuredContent.cartId`.

```json
{"cartId": "<cartId>", "items": [{"name": "Eggs", "quantity": 1}]}
```

The widget now shows three eggs. If you omit `cartId` on the second call, the widget shows one egg in a new cart.
