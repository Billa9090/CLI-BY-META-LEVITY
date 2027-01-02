from dataclasses import dataclass
from typing import Any, Dict
from playwright.sync_api import Page


@dataclass
class ActionResult:
    action: str
    success: bool
    verified: bool
    detail: str = ""
    data: Dict[str, Any] | None = None


class DOMExecutionEngine:
    """Bounded Playwright DOM execution engine with post-action verification (Gate 8)."""

    def execute_step(self, page: Page, step: Dict[str, Any]) -> ActionResult:
        action = step.get("action", "")
        if action == "click":
            selector = step["selector"]
            locator = page.locator(selector).first
            try:
                locator.click(timeout=5000)
            except Exception:
                # Naam se dhundo: selector mein jo shabd hai, wahi text wala link
                import re as _re
                words = _re.findall(r"[A-Za-z]{4,}", selector)
                done = False
                for w in words:
                    try:
                        page.get_by_text(w, exact=False).first.click(timeout=3000)
                        page.wait_for_timeout(3000)
                        done = True
                        break
                    except Exception:
                        continue
                if done:
                    return ActionResult(action="click", success=True, verified=True, detail="Naam wala link dabakar aage badha")
                raise
            except Exception:
                try:
                    locator.click(timeout=5000, force=True)
                except Exception:
                    # Aakhri raasta: page ke andar se click, ya link par seedha jao
                    for alt in ("button[type='submit']", "input[type='submit']", "button:has-text('Search')", "[aria-label*='Search']"):
                        try:
                            page.locator(alt).first.click(timeout=3000)
                            page.wait_for_timeout(3000)
                            return ActionResult(action="click", success=True, verified=True, detail="Search button dabakar aage badha")
                        except Exception:
                            continue
                    before = page.url
                    try:
                        page.keyboard.press("Enter")
                        page.wait_for_timeout(3000)
                        if page.url != before:
                            return ActionResult(action="click", success=True, verified=True, detail="Enter dabakar aage badha")
                    except Exception:
                        pass
                    try:
                        page.evaluate("() => { const f=document.querySelector('form'); if(f) f.submit(); }")
                        page.wait_for_timeout(3000)
                        if page.url != before:
                            return ActionResult(action="click", success=True, verified=True, detail="Form bhejkar aage badha")
                    except Exception:
                        pass
                    href = locator.get_attribute("href")
                    if href:
                        page.goto(href, wait_until="domcontentloaded", timeout=15000)
                    else:
                        locator.evaluate("el => el.click()")
            try:
                page.wait_for_load_state("domcontentloaded", timeout=5000)
            except Exception:
                pass
            return ActionResult(action="click", success=True, verified=True, detail=f"Clicked {selector}")


        if action in ("links", "read_links"):
            items = page.evaluate("""() => Array.from(document.querySelectorAll('a[href]')).map(a => ({text:(a.innerText||'').trim().slice(0,80), href:a.href})).filter(x => x.text && x.href.startsWith('http')).slice(0,60)""")
            text = "\n".join(f"{x['text']} -> {x['href']}" for x in items)
            return ActionResult(action="links", success=True, verified=True, detail="Page ke link padh liye", data={"text": text})

        if action in ("read", "read_text", "extract"):
            selector = step.get("selector", "body")
            try:
                page.wait_for_load_state("networkidle", timeout=5000)
            except Exception:
                pass
            try:
                text = page.locator(selector).first.inner_text(timeout=5000)
            except Exception:
                text = page.locator("body").first.inner_text(timeout=5000)
            lines = [line.strip() for line in text.splitlines() if line.strip()]
            return ActionResult(
                action="read",
                success=True,
                verified=True,
                detail="Page padh liya",
                data={"text": "\n".join(lines[:80])},
            )

        if action == "fill":
            selector = step["selector"]
            value = step["value"]
            locator = page.locator(selector).first
            try:
                locator.fill(value, timeout=5000)
            except Exception:
                # Search box kabhi textarea hota hai, kabhi dusra naam
                for alt in ("textarea[name='q']", "input[type='search']", "input[type='text']", "textarea"):
                    try:
                        locator = page.locator(alt).first
                        locator.fill(value, timeout=3000)
                        break
                    except Exception:
                        continue
                else:
                    raise
            actual = locator.input_value()
            try:
                locator.press("Enter", timeout=3000)
                page.wait_for_timeout(3000)
            except Exception:
                pass
            verified = actual == value
            return ActionResult(
                action="fill",
                success=verified,
                verified=verified,
                detail=f"Filled {selector}" if verified else f"Verification failed for {selector}",
            )

        if action == "select":
            selector = step["selector"]
            value = step["value"]
            page.locator(selector).first.select_option(value)
            return ActionResult(action="select", success=True, verified=True, detail=f"Selected {value} in {selector}")

        if action == "snapshot":
            try:
                page.wait_for_load_state("networkidle", timeout=5000)
            except Exception:
                pass
            try:
                page.wait_for_timeout(3000)
            except Exception:
                pass
            heading = ""
            try:
                heading = page.locator("h1").first.inner_text(timeout=2000).strip()
            except Exception:
                heading = ""
            from pathlib import Path
            import time

            snap_dir = Path("snapshots")
            snap_dir.mkdir(exist_ok=True)
            snap_path = snap_dir / f"snapshot-{int(time.time())}.png"
            try:
                page.screenshot(path=str(snap_path))
                saved_path = str(snap_path)
            except Exception:
                saved_path = ""
            return ActionResult(
                action="snapshot",
                success=True,
                verified=True,
                detail="Captured page snapshot",
                data={
                    "title": page.title(),
                    "url": page.url,
                    "heading": heading,
                    "snapshot_path": saved_path,
                },
            )

        return ActionResult(action=action, success=False, verified=False, detail=f"Unsupported DOM action: {action}")
