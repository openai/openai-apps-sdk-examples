"""Run after building the widget with pnpm run build."""

import unittest
from unittest.mock import patch

from mcp import types

import main


class SolarToolTest(unittest.IsolatedAsyncioTestCase):
    async def focus(self, planet_name):
        request = types.CallToolRequest.model_validate(
            {
                "method": "tools/call",
                "params": {
                    "name": "focus-solar-planet",
                    "arguments": {"planetName": planet_name},
                },
            }
        )
        result = await main._call_tool_request(request)
        return result.model_dump(mode="json", by_alias=True, exclude_none=True)

    async def test_symbols_return_the_unknown_planet_error_without_a_widget(self):
        with patch.object(
            main, "_embedded_widget_resource", wraps=main._embedded_widget_resource
        ) as embed:
            unknown = await self.focus("Vulcan")
            self.assertTrue(unknown["isError"])
            self.assertNotIn("structuredContent", unknown)
            self.assertNotIn("_meta", unknown)
            for name in ("!!!", "🪐"):
                with self.subTest(name=name):
                    self.assertEqual(await self.focus(name), unknown)
            embed.assert_not_called()
