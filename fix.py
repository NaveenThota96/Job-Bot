p="bot/cli.py"
s=open(p).read()
old='''    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", headless=False, args=["--disable-blink-features=AutomationControlled"])
        ctx = browser.new_context(storage_state=str(session_path(name)) if session_path(name).exists() else None,
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
        try:
            from playwright_stealth import stealth_sync
            stealth_sync(ctx)
        except Exception:
            pass
        page = ctx.new_page()
'''
new='''    with sync_playwright() as p:
        user_data = os.path.join("user_data", name)
        os.makedirs(user_data, exist_ok=True)
        ctx = p.chromium.launch_persistent_context(user_data, channel="chrome", headless=False,
            args=["--disable-blink-features=AutomationControlled"])
        try:
            from playwright_stealth import stealth_sync
            stealth_sync(ctx)
        except Exception:
            pass
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
'''
assert old in s, "old not found"
s=s.replace(old,new)
# remove browser.close() calls? ctx.close() not needed; replace browser.close with ctx.close
s=s.replace("        browser.close(); return","        ctx.close(); return")
s=s.replace("        browser.close()","        ctx.close()")
open(p,"w").write(s)
print("ok")
'''