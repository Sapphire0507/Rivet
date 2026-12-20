import { chromium } from "playwright";
import { AxeBuilder } from "@axe-core/playwright";
import { spawn } from "node:child_process";
import { createInterface } from "node:readline";
import { mkdtempSync, mkdirSync, existsSync } from "node:fs";
import { resolve } from "node:path";
import { tmpdir } from "node:os";
import assert from "node:assert/strict";
const root = mkdtempSync(tmpdir() + "/rivet-ui-");
const cwd = root + "/Rivet";
mkdirSync(cwd);
const bridge = spawn(
  resolve("../.venv/bin/python"),
  ["-I", "-u", resolve("tests/fixture.py")],
  {
    cwd,
    env: { HOME: root, PATH: process.env.PATH },
    stdio: ["pipe", "pipe", "inherit"],
  },
);
const browser = await chromium.launch({
  executablePath: process.env.CHROME || "/usr/bin/google-chrome",
  args: ["--disable-dev-shm-usage", "--password-store=basic"],
});
const ctx = await browser.newContext({
  viewport: { width: 1380, height: 870 },
  reducedMotion: "reduce",
});
const page = await ctx.newPage();
const errors = [];
page.setDefaultTimeout(14000);
page.on("pageerror", (e) => {
  console.error(e);
  errors.push(e);
});
page.on("console", (m) => {
  if (m.type() === "error") console.error(m.text());
});
await page.route("**/*", (r) => {
  const { pathname } = new URL(r.request().url());
  if (!pathname.startsWith("/assets/") && pathname != "/") return r.abort();
  return r.fulfill({
    path: resolve("dist", pathname === "/" ? "index.html" : pathname.slice(1)),
  });
});
await page.exposeFunction("pipe", (packet) => {
  if (packet.action === "ask" && packet.prompt === "fixture error") {
    return page.evaluate(
      (request) =>
        window.deliver({
          payload: { kind: "error", request, message: "Test failure" },
        }),
      packet.request,
    );
  }
  bridge.stdin.write(JSON.stringify(packet) + "\n");
});
createInterface({ input: bridge.stdout }).on("line", (line) =>
  page
    .evaluate((data) => window.deliver({ payload: data }), JSON.parse(line))
    .catch(() => {}),
);
await page.addInitScript(() => {
  window.isTauri = true;
  window.__TAURI_INTERNALS__ = {
    transformCallback: (f) => {
      window.deliver = f;
      return 1;
    },
    invoke: async (cmd, p) => (cmd === "dispatch" ? window.pipe(p.packet) : 1),
  };
});
const btn = (name) => page.getByRole("button", { name, exact: true });
const click = (name) => btn(name).click();
const snap = async (name) => {
  await page.evaluate(() => document.fonts.ready);
  assert(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= innerWidth,
    ),
  );
  await page.screenshot({ path: root + "/" + name + ".png" });
  console.log(
    name,
    await page.evaluate(() => [
      document.documentElement.scrollWidth,
      innerWidth,
    ]),
  );
};
const axe = async () => {
  const results = await new AxeBuilder({ page })
    .withTags(["wcag2a", "wcag2aa", "wcag21aa"])
    .analyze();
  console.log(
    "axe",
    results.violations
      .map((v) => [v.id, v.nodes[0].target, v.nodes[0].failureSummary])
      .slice(0, 6),
  );
  return results.violations.length;
};
console.log(root);
try {
  await page.goto("http://localhost/");
  await page.getByText("Ready", { exact: true }).waitFor();
  await page.emulateMedia({ reducedMotion: "no-preference" });
  assert.match(
    await btn("Active model").evaluate((b) => getComputedStyle(b).cursor),
    /svg/,
  );
  assert.equal(
    await page
      .locator(".blueprint")
      .evaluate((b) => getComputedStyle(b, "::before").animationName),
    "ambient",
  );
  await click("Active model");
  await page
    .locator(".pressFX.diamond")
    .waitFor({ state: "attached", timeout: 1200 });
  await page.keyboard.press("Escape");
  await page.emulateMedia({ reducedMotion: "reduce" });
  await snap("start");
  let issues = await axe();
  await click("Use light theme");
  await snap("light");
  issues += await axe();
  await click("Active model");
  await page.getByRole("menu").waitFor();
  await page.keyboard.press("ArrowDown");
  await page.keyboard.press("Escape");
  await click("Reasoning");
  assert.equal(await btn("Reasoning").getAttribute("aria-pressed"), "true");
  await click("Reasoning");
  await page.locator(".blueprint").click({ button: "right" });
  await page.getByRole("menuitem", { name: "Show output" }).click();
  await click("Close output");
  await click("Use dark theme");
  await page.getByRole("button", { name: /Explore the project/ }).click();
  await page.keyboard.press("Control+k");
  await page.getByRole("dialog").waitFor();
  await page.keyboard.press("Escape");
  const prompt = page.getByLabel("Task prompt");
  await prompt.fill("Build an application in sample with a README.");
  await click("Send task");
  await btn("Approve once").waitFor();
  await page
    .locator(".live-label")
    .filter({ hasText: "Waiting for approval" })
    .waitFor();
  assert(
    await page
      .locator(".thread")
      .evaluate((el) => getComputedStyle(el).cursor.includes("url(")),
  );
  assert.equal(
    await page
      .locator(".live-core i")
      .first()
      .evaluate((el) => getComputedStyle(el).animationName),
    "none",
  );
  await snap("approval");
  await click("Approve for me");
  await page.getByText(/Created both files/).waitFor();
  assert(existsSync(cwd + "/sample/main.py"));
  await snap("done");
  await page.locator(".log-toggle").click();
  await page
    .locator(".log-item")
    .filter({ hasText: "sample/main.py" })
    .first()
    .waitFor();
  await snap("live-history");
  await page.emulateMedia({ reducedMotion: "no-preference" });
  await page.mouse.move(550, 360);
  await page.waitForFunction(() =>
    document
      .querySelector(".pointer-light")
      .style.getPropertyValue("--spot")
      .includes("translate3d"),
  );
  await page.emulateMedia({ reducedMotion: "reduce" });
  const own = await page.locator(".message.mine").first().boundingBox();
  const reply = await page.locator(".message.reply").last().boundingBox();
  assert(own.x > reply.x);
  assert.equal(
    await page.evaluate(() => getComputedStyle(document.body).backgroundColor),
    "rgb(0, 0, 0)",
  );
  await click("Activity");
  await snap("trace");
  await page.getByText("Review writes", { exact: true }).waitFor();
  await page.locator(".run-summary button.file").first().click();
  await page
    .locator(".review-lines")
    .filter({ hasText: "print(42)" })
    .waitFor();
  await snap("write-preview");
  await page.keyboard.press("Escape");
  await page.getByLabel("Filter activity").fill("batch_write");
  await page
    .locator(".trace details summary")
    .filter({ hasText: "batch_write" })
    .last()
    .waitFor();
  await click("Skills");
  const toggle = page.getByRole("switch", {
    name: "Enable implementation-plan",
  });
  await toggle.waitFor();
  await snap("skills");
  issues += await axe();
  await toggle.click();
  await page.locator(".skill-heading [aria-checked=false]").waitFor();
  await click("Import skill");
  await page.getByLabel("Skill name").fill("review-changes");
  await page.getByLabel("Skill file").setInputFiles({
    name: "SKILL.md",
    mimeType: "text/markdown",
    buffer: Buffer.from("Review diff before completion."),
  });
  await click("Save skill");
  await page.getByText("Review diff before completion.").waitFor();
  await page.getByLabel("Search skills").fill("syntax");
  await page.getByRole("switch", { name: "Enable syntax-repair" }).waitFor();
  await click("Settings");
  await page.getByText("API credentials").waitFor();
  await snap("settings");
  await click("Inspect runtime");
  await page.getByText("Tool catalogue").waitFor();
  await page.getByLabel("Filter tools").fill("hash_artifact");
  await page.locator("summary").filter({ hasText: "hash_artifact" }).click();
  await click("Inspect project map");
  await page.getByText(/bounded scan/).waitFor();
  await snap("resources");
  issues += await axe();
  await click("Models");
  await click("Check Ollama residency");
  await page
    .getByText(/VRAM unavailable/)
    .first()
    .waitFor();
  await click("Usage");
  await page.getByText("492", { exact: true }).first().waitFor();
  await click("Trial history");
  await page.getByText(/No trials recorded/).waitFor();
  await snap("usage");
  await click("Files");
  await click("large.py");
  await page.locator(".lines").waitFor();
  assert((await page.locator(".lines>div>div").count()) < 100);
  await page.keyboard.press("Control+f");
  await page.getByLabel("Find in file").fill("print");
  await page.getByText("1 / 50000").waitFor();
  await page.keyboard.press("Enter");
  await page.getByText("2 / 50000").waitFor();
  await snap("file");
  await click("Changes");
  await click("Review Git diff");
  await click("Deny");
  await page.getByText("Diff declined").waitFor();
  await click("Dismiss");
  await click("Sessions");
  await page.locator(".record").first().click();
  await page.getByText(/Created both files/).waitFor();
  await click("Close task");
  await click("Agent");
  await prompt.fill("fixture error");
  await click("Send task");
  await page.locator('.agentFace[data-phase="Error"]').waitFor();
  await snap("error");
  await click("Dismiss");
  await prompt.fill("short");
  await click("Send task");
  await page.getByText("Local stream", { exact: true }).first().waitFor();
  await click("Ask");
  await prompt.fill("stall");
  await click("Send task");
  await page.locator('.agentFace[data-active="true"]').waitFor();
  await snap("running");
  await click("Files");
  await page.locator(".lines").waitFor();
  await click("Workbench");
  await click("Stop generation");
  await page.getByText("Stopped", { exact: true }).first().waitFor();
  await click("Close task");
  await prompt.fill("Create demo/a.py then demo/b.md in one batch");
  await click("Send task");
  await page
    .getByText("Review all 2 files before approving this batch.")
    .waitFor();
  await snap("batch");
  await click("Approve once");
  await page.getByText(/Wrote demo/).waitFor();
  assert(existsSync(cwd + "/demo/a.py") && existsSync(cwd + "/demo/b.md"));
  const recent = page.locator("[data-session-id][aria-current=true]").first();
  await recent.click({ button: "right" });
  const remove = page.getByRole("menuitem", { name: "Delete session" });
  await remove.click();
  await click("Cancel");
  await recent.waitFor();
  await click("Sessions");
  const row = page
    .locator(".record[data-session-id]")
    .filter({ hasText: "demo/a.py" });
  await row.click({ button: "right" });
  await remove.click();
  await snap("delete-session");
  await click("Delete session");
  await row.waitFor({ state: "detached" });
  await click("Refresh");
  await page.locator(".record[data-session-id]").first().waitFor();
  assert.equal(await row.count(), 0);
  assert(existsSync(cwd + "/demo/a.py"));
  await click("Workbench");
  assert.equal(await page.locator(".message.mine").count(), 0);
  await click("Sessions");
  await page
    .locator(".record[data-session-id]")
    .first()
    .click({ button: "right" });
  await page.getByRole("menuitem", { name: "Branch conversation" }).click();
  await page.getByText(/Conversation copied/).waitFor();
  await click("Sessions");
  await click("Compare sessions");
  for (const row of (
    await page.locator(".record[data-session-id]").all()
  ).slice(0, 2))
    await row.click();
  assert.equal(await page.locator(".compare-runs section").count(), 2);
  await snap("comparison");
  await click("Board");
  await page.getByText("Run board", { exact: true }).waitFor();
  await snap("board");
  issues += await axe();
  await click("Workbench");
  const grip = page.getByRole("separator", { name: "Inspector width" });
  await grip.press("ArrowLeft");
  assert.equal(await grip.getAttribute("aria-valuenow"), "330");
  await page.setViewportSize({ width: 390, height: 844 });
  await page.waitForTimeout(250);
  await snap("phone");
  await click("Toggle navigation");
  await click("Models");
  await page.locator(".record").first().waitFor();
  await snap("models");
  await page.setViewportSize({ width: 768, height: 840 });
  await snap("tablet");
  await page.setViewportSize({ width: 320, height: 800 });
  await snap("small");
  assert(!errors.length);
  assert.equal(issues, 0);
  console.log("issues", issues);
} finally {
  bridge.stdin.end();
  await browser.close();
}
