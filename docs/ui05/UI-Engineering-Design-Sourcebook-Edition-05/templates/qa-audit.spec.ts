import { test, expect, type Page } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";

// Run against a real, deterministic test fixture (never production private data).
// Required: Playwright baseURL or QA_BASE_URL. QA_ROUTES comma-separated paths.
// Each audited page must expose one main landmark and, when relevant, stable
// [data-qa-dialog-trigger="id"] -> [data-qa-dialog="id"] on actual modal.
// Declare QA_DIALOG_REQUIRED_ROUTES to prevent silently missing required dialogs.
// Intentional clipping: mark only the specific element with a nonempty
// data-qa-allow-clipping reason, and test an accessible full-text alternative.
// Intentional horizontal scrolling: mark scroll region with data-qa-scroll-region
// (a nonempty reason), give it a name and keyboard access. No document overflow.
const routes = (process.env.QA_ROUTES || "/").split(",").map((s) => s.trim()).filter(Boolean);
const requiredDialogs = new Set((process.env.QA_DIALOG_REQUIRED_ROUTES || "").split(",").map((s) => s.trim()).filter(Boolean));
const widths = [390, 768, 1024, 1440, 1920] as const;
const themes = (process.env.QA_THEMES || "light,dark").split(",").map((s) => s.trim()).filter((s): s is "light" | "dark" => s === "light" || s === "dark");
if (!themes.length) throw new Error("QA_THEMES must specify light and/or dark");
const safe = (value: string) => value.replace(/[^a-zA-Z0-9_-]/g, "_").slice(0, 60) || "root";

async function visit(page: Page, route: string) {
  const url = process.env.QA_BASE_URL ? new URL(route, process.env.QA_BASE_URL).toString() : route;
  await page.goto(url, { waitUntil: "domcontentloaded" });
  await expect(page.getByRole("main")).toBeVisible();
  // For async routes, replace with a deterministic ready marker or fixture
  // specific assertion. Do not use arbitrary timeouts as a loading contract.
  await page.evaluate(async () => { await document.fonts.ready; });
}

async function layoutAudit(page: Page) {
  return page.evaluate(() => {
    const root = document.documentElement;
    const viewport = root.clientWidth;
    const documentOverflow = Math.max(root.scrollWidth, document.body.scrollWidth) - viewport;
    const clipped: string[] = [];
    const outOfBounds: string[] = [];
    const exceptions: string[] = [];
    const tolerance = 1; // subpixel rounding tolerance, not permission to hide overflow
    const desc = (el: HTMLElement) => `${el.tagName.toLowerCase()}${el.id ? `#${el.id}` : ""} ${(el.getAttribute("aria-label") || el.textContent || "").trim().replace(/\s+/g, " ").slice(0, 100)}`;
    const intentionallyScrolls = (el: HTMLElement) => {
      const container = el.closest<HTMLElement>("[data-qa-scroll-region]");
      return Boolean(container?.getAttribute("data-qa-scroll-region")?.trim() && /auto|scroll/.test(getComputedStyle(container).overflowX));
    };
    for (const el of document.querySelectorAll<HTMLElement>("body *")) {
      if (!(el instanceof HTMLElement) || el.closest("[hidden], [inert], [aria-hidden='true']")) continue;
      const rect = el.getBoundingClientRect();
      const style = getComputedStyle(el);
      if (!rect.width || !rect.height || style.visibility === "hidden" || style.display === "none") continue;
      // Ignore genuine visually-hidden accessibility text, not arbitrary hidden panels.
      if ((style.position === "absolute" || style.position === "fixed") && rect.width <= 2 && rect.height <= 2 && (style.clipPath !== "none" || style.clip !== "auto")) continue;
      // Elements within bounded, explicitly designated scroll regions are not
      // document overflow. They still require keyboard/label checks separately.
      if ((rect.right > viewport + tolerance || rect.left < -tolerance) && !intentionallyScrolls(el)) {
        if (style.position !== "fixed" || el.matches("button, a, input, [role='button']")) outOfBounds.push(desc(el));
      }
      const hasOwnText = [...el.childNodes].some((n) => n.nodeType === Node.TEXT_NODE && Boolean(n.textContent?.trim()));
      const textControl = el.matches("button, a, label, [role='button'], [role='heading'], h1, h2, h3, h4, p, span, td, th");
      // Inputs intentionally scroll typed text; validate them via separate form tests.
      if (!(hasOwnText || textControl) || el.matches("input, textarea") || el.clientWidth === 0) continue;
      const horizontal = el.scrollWidth > el.clientWidth + tolerance;
      const vertical = el.scrollHeight > el.clientHeight + tolerance && /hidden|clip/.test(style.overflowY);
      if (!horizontal && !vertical) continue;
      const clippedByStyle = /hidden|clip/.test(style.overflowX) || style.textOverflow === "ellipsis" || vertical;
      // Visible overflow on an inline leaf is not itself text loss, but report
      // when it is clipped by its own box or an ancestor with clipping.
      let clippedByAncestor = false;
      for (let ancestor = el.parentElement; ancestor && ancestor !== document.body; ancestor = ancestor.parentElement) {
        const a = getComputedStyle(ancestor);
        const r = ancestor.getBoundingClientRect();
        if (/hidden|clip/.test(a.overflowX) && rect.left + el.scrollWidth > r.right + tolerance) { clippedByAncestor = true; break; }
      }
      if (!clippedByStyle && !clippedByAncestor && intentionallyScrolls(el)) continue;
      if (clippedByStyle || clippedByAncestor || horizontal) {
        const reason = el.getAttribute("data-qa-allow-clipping")?.trim();
        if (reason) exceptions.push(`${desc(el)} — ${reason}`);
        else clipped.push(`${desc(el)} — ${el.scrollWidth}/${el.clientWidth}px${vertical ? " vertical clipping" : ""}`);
      }
    }
    return { documentOverflow: Math.max(0, documentOverflow), clipped, outOfBounds, exceptions };
  });
}

async function checkAxe(page: Page) {
  const result = await new AxeBuilder({ page }).analyze();
  const severe = result.violations.filter((v) => v.impact === "critical" || v.impact === "serious");
  await test.info().attach("axe-results", { body: JSON.stringify(result.violations, null, 2), contentType: "application/json" });
  expect(severe.map((v) => ({ id: v.id, impact: v.impact, nodes: v.nodes.map((n) => n.target) })), "Critical/serious axe violations").toEqual([]);
}

for (const [routeIndex, route] of routes.entries()) {
  for (const width of widths) {
    for (const theme of themes) {
      test.describe(`${route} · ${width}px · ${theme}`, () => {
        test.use({ viewport: { width, height: width === 390 ? 844 : 900 }, colorScheme: theme, reducedMotion: "reduce" });
        test("layout, semantic tree and accessibility", async ({ page }, info) => {
          await visit(page, route);
          // Fixture must actually respond to prefers-color-scheme or set the
          // requested app theme via its real settings before checks. Record it.
          const actualScheme = await page.evaluate(() => getComputedStyle(document.documentElement).colorScheme);
          expect.soft(actualScheme, "Fixture should apply requested root color-scheme; adapt setup for the app").toBe(theme);
          const report = await layoutAudit(page);
          await info.attach("layout-audit", { body: JSON.stringify(report, null, 2), contentType: "application/json" });
          await info.attach("rendered-screenshot", { body: await page.screenshot({ fullPage: true, animations: "disabled" }), contentType: "image/png" });
          expect.soft(report.documentOverflow, "Document horizontal overflow").toBeLessThanOrEqual(1);
          expect.soft(report.outOfBounds, "Unexpected off-viewport content").toEqual([]);
          expect.soft(report.clipped, "Unapproved text clipping / overflow").toEqual([]);
          // Use a named, version-controlled .aria.yml snapshot. First capture
          // must be reviewed, never automatically accepted as correct.
          await expect.soft(page.getByRole("main")).toMatchAriaSnapshot({ name: `${routeIndex}-${safe(route)}-${width}-${theme}.aria.yml` });
          await checkAxe(page);
        });
        test("keyboard dialog focus restoration", async ({ page }, info) => {
          await visit(page, route);
          const triggers = page.locator("[data-qa-dialog-trigger]");
          const visibleIds: string[] = [];
          for (const trigger of await triggers.all()) {
            if (await trigger.isVisible()) {
              const id = await trigger.getAttribute("data-qa-dialog-trigger");
              expect(id, "Named dialog trigger hook").toBeTruthy();
              visibleIds.push(id!);
            }
          }
          if (requiredDialogs.has(route)) expect(visibleIds.length, "Required dialog triggers missing at this viewport").toBeGreaterThan(0);
          test.skip(visibleIds.length === 0, "No visible configured dialog trigger on this route/viewport; not a focus PASS.");
          expect(new Set(visibleIds).size, "Unique dialog IDs").toBe(visibleIds.length);
          for (const id of visibleIds) {
            // Use a conservative hook grammar so selectors cannot be injected.
            expect(id).toMatch(/^[a-zA-Z0-9_-]+$/);
            const trigger = page.locator(`[data-qa-dialog-trigger="${id}"]`);
            const dialog = page.locator(`[data-qa-dialog="${id}"]`);
            await trigger.focus();
            await expect(trigger).toBeFocused();
            await trigger.press("Enter");
            await expect(dialog).toBeVisible();
            await expect(dialog.and(page.getByRole("dialog").or(page.getByRole("alertdialog")))).toBeVisible();
            await expect.poll(() => dialog.evaluate((node) => node.contains(document.activeElement))).toBe(true);
            // Repeated Tab/Shift+Tab verifies focus containment, not just one hop.
            for (const key of ["Tab", "Tab", "Tab", "Shift+Tab", "Shift+Tab"]) {
              await page.keyboard.press(key);
              await expect.poll(() => dialog.evaluate((node) => node.contains(document.activeElement))).toBe(true);
            }
            await checkAxe(page);
            await page.keyboard.press("Escape");
            await expect(dialog).toBeHidden();
            await expect(trigger).toBeFocused();
          }
          await info.attach("focus-audit", { body: JSON.stringify(visibleIds), contentType: "application/json" });
        });
      });
    }
  }
}
