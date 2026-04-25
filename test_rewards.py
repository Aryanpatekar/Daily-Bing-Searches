import asyncio
from playwright.async_api import async_playwright

async def test_rewards():
    async with async_playwright() as pw:
        # connect to existing edge or we can just ask the user to leave edge open
        try:
            browser = await pw.chromium.connect_over_cdp("http://localhost:9222")
            ctx = browser.contexts[0]
            page = ctx.pages[0] if ctx.pages else await ctx.new_page()
            
            print("Current URL:", page.url)
            
            # test the fetch
            resp = await page.evaluate("""
                async () => {
                    try {
                        const r = await fetch('https://rewards.bing.com/api/getuserinfo?type=1', {credentials:'include'});
                        const text = await r.text();
                        return {status: r.status, text: text};
                    } catch (e) {
                        return {error: e.toString()};
                    }
                }
            """)
            print("\nAPI Response:")
            import json
            if 'error' in resp:
                print("JS Error occurred:", resp['error'])
            else:
                print("Status:", resp['status'])
                try:
                    data = json.loads(resp['text'])
                    # dump the counters keys just to see if pcSearch is there
                    counters = data.get("dashboard", {}).get("userStatus", {}).get("counters", {})
                    pc = counters.get("pcSearch", [])
                    print("Counters keys:", list(counters.keys()))
                    print("pcSearch value:", pc)
                except Exception as e:
                    print("JSON parse failed:", e)
                    print(resp['text'][:500])
                    
        except Exception as e:
            print("Failed to connect or test:", e)

asyncio.run(test_rewards())
