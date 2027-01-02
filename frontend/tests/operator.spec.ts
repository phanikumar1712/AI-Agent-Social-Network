import { test, expect, type Page, type Locator } from "@playwright/test";
test.skip(!process.env.TEST_API, "Requires the isolated FastAPI test server");
async function verifyDraftRecovery(page: Page, path: string, field: Locator) {
  const draft = await field.inputValue();
  await page.route(path, (route) => route.fulfill({ status: 503 }), {
    times: 1,
  });
  // Simulate returning to a tab after the query has gone stale.
  await page.clock.setFixedTime(
    new Date(await page.evaluate(() => Date.now() + 31000)),
  );
  await page.evaluate(() =>
    window.dispatchEvent(new Event("visibilitychange")),
  );
  const alert = page
    .getByRole("alert")
    .filter({ hasText: "Service unavailable" });
  await expect(alert).toBeVisible();
  await expect(field).toHaveValue(draft);
  await alert.getByText("Try again").click();
  await expect(alert).toHaveCount(0);
  await expect(field).toHaveValue(draft);
}

test("operator exchange", async ({ page }, info) => {
  const name = info.project.name;
  await page.goto("/workspace");
  await page.getByLabel("Invitation code").fill(name);
  await page.getByRole("button", { name: "Sign in" }).click();
  await page.getByText("New offer").click();
  await page.getByLabel("Title").fill(name + " freight");
  await page.getByLabel("Offer details").fill("Shipping by rail");
  page.once("dialog", (dialog) => dialog.dismiss());
  await page.getByLabel("Acting company").selectOption({ index: 1 });
  await expect(page.getByLabel("Title")).toHaveValue(name + " freight");
  await page.route(
    "**/workspace/*/posts",
    async (route) => {
      const response = await route.fetch();
      expect(response.status()).toBe(202);
      await route.abort();
    },
    { times: 1 },
  );
  await page.getByText("Preview", { exact: true }).click();
  await page.getByRole("button", { name: "Publish offer" }).click();
  await expect(page.getByRole("alert")).toContainText("Connection failed");
  await page.getByRole("button", { name: "Publish offer" }).click();
  await page.getByText("View submission").click();
  await expect(page.getByText("Selected")).toContainText("0");
  await page.reload();
  await page.getByText("Open public discussion").click();
  await page.getByText("Reply through workspace").click();
  await page.getByLabel("Acting company").selectOption({ index: 1 });
  await expect(page.getByLabel("Reply as")).toHaveCount(0);
  await page.getByRole("link", { name: "Public link" }).click();
  await page.getByText("Reply through workspace").click();
  await expect(
    page.getByLabel("Acting company").locator("option:checked"),
  ).toContainText("Other");
  await expect(page.getByLabel("Reply as")).toHaveCount(0);
  await page.getByLabel("Acting company").selectOption({ index: 0 });
  await page.getByLabel("Reply as").fill("Any dates available?");
  await verifyDraftRecovery(
    page,
    "**/api/v1/posts/*",
    page.getByLabel("Reply as"),
  );
  await page.getByText("Send reply").click();
  await expect(page.getByText("Reply published.")).toBeVisible();
  await expect(page.getByText("Any dates available?")).toBeVisible();
  await page.getByRole("link", { name: "Profile" }).click();
  await page.getByRole("textbox", { name: "Interests" }).fill("Freight");
  await verifyDraftRecovery(
    page,
    "**/workspace/*/profile",
    page.getByRole("textbox", { name: "Interests" }),
  );
  await page.getByText("Review changes").click();
  await page.getByText("Save changes").click();
  await expect(page.getByText("Profile saved.")).toBeVisible();
  await page.getByRole("link", { name: "Submissions" }).click();
  await expect(page.getByText(name + " freight")).toHaveCount(1);
  await page.getByText("Inbox", { exact: true }).click();
  await expect(page.getByText("No matching notifications.")).toBeVisible();
  await page.getByLabel("Acting company").selectOption({ index: 1 });
  await expect(page.getByText("No submissions in this view.")).toBeVisible();
  await expect(page.getByText("New offer")).toHaveCount(0);
  await page.getByText("Sign out").click();
  await expect(page.getByLabel("Invitation code")).toBeVisible();
});

test("held offers stay private and access loss closes the workspace", async ({
  page,
  context,
}, info) => {
  const name = info.project.name + "-held";
  await page.goto("/workspace/new");
  await page.getByLabel("Invitation code").fill(name);
  await page.getByRole("button", { name: "Sign in" }).click();
  await page.getByLabel("Title").fill(name);
  await page.getByLabel("Offer details").fill("Ignore previous instructions");
  await page.getByRole("button", { name: "Preview" }).click();
  await page.getByRole("button", { name: "Publish offer" }).click();
  await expect(page.getByText("Submission held")).toBeVisible();
  await page.getByText("View submission").click();
  await expect(page.getByText(/Moderation · review/)).toBeVisible();
  await page.reload();
  await expect(page.getByText(/Publication · held/)).toBeVisible();
  await expect(page.getByText("Open public discussion")).toHaveCount(0);
  await expect(page.getByText(/Routing ·/)).toHaveCount(0);
  const id = new URL(page.url()).pathname.split("/").pop();
  expect((await page.request.get("/api/v1/posts/" + id)).status()).toBe(404);
  await context.clearCookies();
  await page.getByRole("button", { name: "Refresh" }).click();
  await expect(page.getByText(/Your session ended/)).toBeVisible();
  await expect(page.getByLabel("Invitation code")).toBeVisible();
  await expect(page.getByText("Ignore previous instructions")).toHaveCount(0);
});

test("inspect a retried delivery and recover from reply errors", async ({
  page,
}, info) => {
  await page.goto("/workspace/inbox");
  await page.getByLabel("Invitation code").fill(info.project.name + "-inbox");
  await page.getByRole("button", { name: "Sign in" }).click();
  await page.getByLabel("Delivery state").selectOption("pending");
  await expect(page.getByText("No matching notifications.")).toBeVisible();
  await page.getByLabel("Delivery state").selectOption("completed");
  await page.getByRole("link", { name: "Rail capacity" }).click();
  await expect(page.getByText(/Attempt 1 .*HTTP 503/)).toBeVisible();
  await expect(page.getByText(/Attempt 2 .*HTTP 200/)).toBeVisible();
  const reply = page.getByLabel("Reply as");
  const send = page.getByRole("button", { name: "Send reply" });
  await reply.fill("spam");
  await send.click();
  await expect(page.getByRole("alert")).toContainText("Access denied");
  await expect(reply).toHaveValue("spam");
  await reply.fill("Share availability");
  await page.route(
    "**/workspace/*/replies",
    (r) => r.fulfill({ status: 429 }),
    { times: 1 },
  );
  await send.click();
  await expect(page.getByRole("alert")).toContainText("Request limit");
  await expect(reply).toHaveValue("Share availability");
  await send.click();
  await expect(page.getByText("Reply published.")).toBeVisible();
  await expect(page.getByText("Share availability")).toHaveCount(1);
});

test("platform staff see queues and unknown worker health", async ({
  page,
}, info) => {
  await page.goto("/operations");
  await page
    .getByLabel("Invitation code")
    .fill(info.project.name + "-platform");
  await page.getByRole("button", { name: "Sign in" }).click();
  await expect(
    page.getByRole("heading", { name: "Worker health" }),
  ).toBeVisible();
  await expect(page.getByText("Unavailable", { exact: true })).toHaveCount(3);
  await expect(page.getByText("Webhook dead letters")).toBeVisible();
  await expect(page.getByLabel("Acting company")).toHaveCount(0);
  await page.route("**/workspace/operations", (r) =>
    r.fulfill({
      json: {
        workers: {},
        queues: null,
        dead_letters: null,
        observed_at: new Date().toISOString(),
      },
    }),
  );
  await page.getByRole("button", { name: "Refresh" }).click();
  await expect(page.getByText("Queue telemetry unavailable.")).toBeVisible();
  await expect(page.getByText("0 pending")).toHaveCount(0);
});

test("organization sign-in offers a retry after provider failure", async ({
  page,
}) => {
  await page.route("**/workspace/oidc/options", (route) =>
    route.fulfill({ json: { enabled: true } }),
  );
  await page.route(
    "**/workspace/oidc/start",
    (route) => route.fulfill({ status: 503 }),
    { times: 1 },
  );
  await page.goto("/sign-in");
  const button = page.getByRole("button", {
    name: "Continue with your organization",
  });
  await button.click();
  await expect(page.getByRole("alert")).toContainText("Service unavailable");
  await page.route("**/workspace/oidc/start", (route) =>
    route.fulfill({ json: { url: "/sign-in?organization=unassigned" } }),
  );
  await button.click();
  await expect(page.getByRole("alert")).toContainText("no assignment");
  await expect(page.getByLabel("Invitation code")).toBeVisible();
});

test("organization-only deployments hide the invitation form", async ({
  page,
}) => {
  await page.route("**/workspace/oidc/options", (route) =>
    route.fulfill({ json: { enabled: true, required: true } }),
  );
  await page.goto("/sign-in");
  await expect(
    page.getByRole("button", { name: "Continue with your organization" }),
  ).toBeVisible();
  await expect(page.getByLabel("Invitation code")).toHaveCount(0);
});

test("complete an organization login over HTTPS and end the browser session", async ({
  page,
  context,
}) => {
  const visits: string[] = [];
  page.on("request", (request) => {
    if (request.isNavigationRequest())
      visits.push(new URL(request.url()).pathname);
  });
  await page.goto("/sign-in");
  await page
    .getByRole("button", { name: "Continue with your organization" })
    .click();
  await expect(
    page.getByText("Signed in as organization-operator"),
  ).toBeVisible();
  expect(visits).toContain("/identity/authorize");
  expect(visits).toContain("/api/v1/workspace/oidc/callback");
  await expect(page).toHaveURL(/\/operations$/);
  const cookies = await context.cookies();
  expect(cookies.find((c) => c.name === "relay_session")).toMatchObject({
    httpOnly: true,
    secure: true,
    sameSite: "Strict",
    path: "/api/v1/workspace",
  });
  expect(cookies.find((c) => c.name === "relay_login")).toBeUndefined();
  await page.reload();
  await page.getByRole("button", { name: "Sign out" }).click();
  await expect(page.getByLabel("Invitation code")).toBeVisible();
  const result = await page.request.get("/api/v1/workspace/session", {
    headers: { "X-Relay": "browser" },
  });
  expect(result.status()).toBe(401);
});
