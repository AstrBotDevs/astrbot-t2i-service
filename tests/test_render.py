import asyncio
from unittest.mock import Mock

import pytest
from playwright.async_api import Browser, Playwright

from src.render import Text2ImgRender


@pytest.mark.parametrize(
    ("setting", "offline"), [(None, False), ("false", False), ("true", True)]
)
def test_render_offline_is_opt_in(monkeypatch, setting, offline):
    if setting is None:
        monkeypatch.delenv("RENDER_OFFLINE", raising=False)
    else:
        monkeypatch.setenv("RENDER_OFFLINE", setting)

    renderer = Text2ImgRender()
    renderer.playwright = Mock(spec=Playwright)
    renderer.browser = Mock(spec=Browser)

    async def check_contexts():
        new_context = renderer.browser.new_context
        for level, scale in renderer.SCALE_FACTOR_MAP.items():
            context = await renderer._ensure_context(level)
            options = new_context.await_args.kwargs
            assert options.get("offline", False) is offline
            assert options["device_scale_factor"] == scale
            assert await renderer._ensure_context(level) is context
        assert new_context.await_count == len(renderer.SCALE_FACTOR_MAP)
        await renderer.terminate()

    asyncio.run(check_contexts())
