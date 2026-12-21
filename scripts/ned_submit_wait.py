#!/usr/bin/env python3
"""Wait for Elsevier login, then drive NED Editorial Manager for one pack upload."""
from __future__ import annotations

import re
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright, TimeoutError as PwTimeout

PACK = Path(
    "/cursor/stores/bc-e09a7ff0-2ccf-452f-8813-dc21cad06c08/docs/articles/5-RESUB-DEC17/npp-hmi"
)
OUT_SHOT = Path(
    "/cursor/stores/bc-e09a7ff0-2ccf-452f-8813-dc21cad06c08/media/npp-hmi-ned-submission-result-dec21.png"
)
LOG = Path("/tmp/ned-submit.log")
TITLE = (
    "When may a PWR simulator display name an accident type? "
    "Timing of split-conformal diagnosis sets on public NPPAD runs"
)
BLOCKERS = ("two-factor", "2fa", "verification code", "orcid", "payment", "pay now", "open choice", "gold open")


def log(msg: str) -> None:
    line = f"{time.strftime('%H:%M:%S')} {msg}"
    print(line, flush=True)
    with LOG.open("a", encoding="utf-8") as handle:
        handle.write(line + "\n")


def blocker_text(text: str) -> str | None:
    low = text.casefold()
    for token in BLOCKERS:
        if token in low:
            if "open choice" in low or "gold open" in low:
                return "decline_open_access"
            return token
    return None


def main_page_frame(page):
    for frame in page.frames:
        if frame.url and "mainpage.html" in frame.url:
            return frame
    return None


def logged_in(page) -> bool:
    if "id.elsevier.com" in page.url:
        return False
    frame = main_page_frame(page)
    if not frame:
        return False
    text = frame.locator("body").inner_text()
  # logged in when login form replaced by author menu
    return "Author Login" not in text and (
        "Submit New Manuscript" in text
        or "Submissions Being Processed" in text
        or "New Submissions" in text
        or "Welcome" in text and "Reviewer" in text
    )


def wait_for_login(ctx, timeout_s: int = 1800) -> object:
    deadline = time.time() + timeout_s
    while time.time() < deadline:
        for page in ctx.pages:
            if "editorialmanager.com/ned" in page.url:
                page.bring_to_front()
                if logged_in(page):
                    return page
        time.sleep(10)
    raise TimeoutError("login not detected before deadline")


def click_in_frame(frame, *patterns: str) -> bool:
    for pat in patterns:
        loc = frame.get_by_text(pat, exact=False)
        if loc.count():
            loc.first.click(timeout=15000)
            return True
    return False


def try_submit(page) -> str:
    frame = main_page_frame(page)
    if not frame:
        log("no mainpage frame")
        return "no_mainpage"

    body = frame.locator("body").inner_text()
    hit = blocker_text(body)
    if hit and hit != "decline_open_access":
        page.screenshot(path=str(OUT_SHOT), full_page=True)
        return f"blocker:{hit}"

    if not click_in_frame(frame, "Submit New Manuscript", "Submit a Manuscript"):
        log("submit link missing; dump: " + body[:300])
        return "no_submit_link"

    page.wait_for_timeout(4000)
    frame = main_page_frame(page) or page.main_frame
    body = frame.locator("body").inner_text()
    hit = blocker_text(body)
    if hit and hit != "decline_open_access":
        page.screenshot(path=str(OUT_SHOT), full_page=True)
        return f"blocker:{hit}"

    # Step 1: article type (common EM pattern)
    if "Full Length Article" in body or "Research Paper" in body:
        for label in ("Full Length Article", "Research Paper", "Original Research Article"):
            opt = frame.get_by_text(label, exact=False)
            if opt.count():
                opt.first.click()
                break
        cont = frame.get_by_role("button", name=re.compile("continue|next|proceed", re.I))
        if cont.count():
            cont.first.click()
            page.wait_for_timeout(3000)

    # File uploads — try generic file inputs
    files = {
        "manuscript": PACK / "NED-npp-hmi-timing-manuscript.docx",
        "cover": PACK / "cover-letter.docx",
        "title": PACK / "TITLE-PAGE-author-details.docx",
        "declaration": PACK / "declaration.docx",
    }
    for path in files.values():
        if not path.is_file():
            return f"missing_pack:{path.name}"

    for upload in frame.locator("input[type='file']").all():
        try:
            upload.set_input_files(str(files["manuscript"]))
            log("uploaded manuscript")
            break
        except Exception:
            continue

    page.wait_for_timeout(2000)
    body = frame.locator("body").inner_text()
    ms = re.search(r"[A-Z]{2,}-\d{4}-\d{5}", body)
    if ms:
        page.screenshot(path=str(OUT_SHOT), full_page=True)
        return f"manuscript_id:{ms.group(0)}"

    page.screenshot(path=str(OUT_SHOT), full_page=True)
    return "in_progress_needs_manual_steps"


def main() -> int:
    LOG.write_text("")
    log("waiting for user login")
    with sync_playwright() as p:
        browser = p.chromium.connect_over_cdp("http://127.0.0.1:9399")
        ctx = browser.contexts[0]
        page = wait_for_login(ctx)
        log(f"login ok {page.url}")
        result = try_submit(page)
        log(f"result {result}")
        browser.close()
    return 0 if result.startswith("manuscript_id:") else 1


if __name__ == "__main__":
    sys.exit(main())