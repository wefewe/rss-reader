"""Credential-free lifecycle regression tests."""
import unittest
from unittest.mock import AsyncMock, MagicMock, patch
import ingest


class LifecycleTests(unittest.IsolatedAsyncioTestCase):
    async def test_close_after_error(self):
        browser = MagicMock()
        browser.close = AsyncMock()
        playwright = MagicMock()
        playwright.chromium.launch = AsyncMock(return_value=browser)
        manager = MagicMock()
        manager.__aenter__ = AsyncMock(return_value=playwright)
        manager.__aexit__ = AsyncMock(return_value=False)
        with patch.object(ingest, 'async_playwright', return_value=manager):
            with self.assertRaises(RuntimeError):
                async with ingest.managed_browser():
                    raise RuntimeError('simulated feed failure')
        browser.close.assert_awaited_once()

    async def test_close_after_success(self):
        browser = MagicMock(close=AsyncMock())
        playwright = MagicMock()
        playwright.chromium.launch = AsyncMock(return_value=browser)
        manager = MagicMock(__aenter__=AsyncMock(return_value=playwright),
                            __aexit__=AsyncMock(return_value=False))
        with patch.object(ingest, 'async_playwright', return_value=manager):
            async with ingest.managed_browser() as value:
                self.assertIs(value, browser)
        browser.close.assert_awaited_once()


if __name__ == '__main__':
    unittest.main()
