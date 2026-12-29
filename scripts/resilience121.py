"""Two anonymous production sessions, then isolated client-side fault injection."""

import asyncio
import time
from playwright.async_api import async_playwright


async def run():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(channel="msedge")
        pages = [await b.new_page(reduced_motion="reduce") for _ in range(2)]
        topics = ("dengue", "malaria")

        async def open_page(p):
            p.set_default_timeout(45000)
            await p.goto("https://bharathealth-ai.vercel.app/#assistant")
            await p.locator("textarea").wait_for()
            assert await p.locator("article").count() == 0

        async def send(p, question):
            box = p.locator("textarea")
            await box.fill(question)
            await box.press("Enter")

        async def check(i, follow):
            p = pages[i]
            async with p.expect_response("**/api/chat") as event:
                await send(p, "What are its symptoms?" if follow else f"What is {topics[i]}?")
            response = await event.value
            assert response.status == 200 and "no-store" in response.headers["cache-control"]
            r = await response.json()
            assert {x["chunk"]["disease"] for x in r["citations"]} == {topics[i]}
            if follow:
                assert r["trace"]["context_used"]
            await p.locator(".reply").nth(int(follow)).wait_for()

        await asyncio.gather(*(open_page(p) for p in pages))
        for follow in (False, True):
            start = time.perf_counter()
            await asyncio.gather(check(0, follow), check(1, follow))
            print("pair ms", round((time.perf_counter() - start) * 1000), flush=True)
        p = pages[0]
        await p.reload(wait_until="domcontentloaded")
        await p.locator("textarea").wait_for()
        assert await p.locator("article").count() == 0
        await p.context.set_offline(True)
        await send(p, "What is dengue?")
        await p.locator(".failedTurn").wait_for()
        await p.context.set_offline(False)
        await p.get_by_role("button", name="Retry").click()
        await p.locator(".reply").wait_for()
        await p.context.set_offline(True)
        await send(p, "saans nhi aa rhi aur chest me pain hai")
        await p.locator(".emergency a[href='tel:112']").first.wait_for()
        assert await pages[1].locator("article").count() == 2
        await b.close()
        print("isolated, refresh empty, offline retry and offline escalation passed")


if __name__ == "__main__":
    asyncio.run(run())
