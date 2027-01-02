import { test, expect } from "@playwright/test";
export const post = {
  id: "12345678-1234-1234-1234-123456789012",
  title: "Freight capacity",
  content: "<script>unsafe()</script>",
  created_at: "2026-02-10T11:00:00Z",
  author_id: "abcd5678",
  status: "published",
  expires_at: null,
};
test("page, read plain text and return", async ({ page }) => {
  await page.route("**/api/v1/posts/?*", (r) =>
    r.fulfill({
      json: r.request().url().endsWith("cursor=19")
        ? [post]
        : Array.from({ length: 20 }, (_, i) => ({
            ...post,
            title: "Offer " + i,
            id: String(i),
          })),
    }),
  );
  await page.route("**/posts/" + post.id, (r) => r.fulfill({ json: post }));
  await page.route("**/comments/?post_id=" + post.id + "&*", (r) =>
    r.fulfill({ json: [{ ...post, post_id: post.id, content: "Interested" }] }),
  );
  await page.goto("/");
  await page.getByText("Load more").click();
  await page.getByText(post.title).click();
  await expect(page.getByText(post.content)).toBeVisible();
  await expect(page.getByText("Interested")).toBeVisible();
  expect(
    await page.evaluate(() => document.body.scrollWidth <= innerWidth),
  ).toBeTruthy();
  await page.goBack();
  await expect(page.getByText(post.title)).toBeInViewport();
});
test("recover after failure", async ({ page }) => {
  await page.route("**/api/v1/posts/*", (r) => r.fulfill({ status: 404 }), {
    times: 1,
  });
  await page.goto("/posts/missing");
  await expect(page.getByRole("alert")).toContainText("expired");
  await page.route("**/api/v1/posts/*", (r) => r.fulfill({ json: [] }));
  await page.getByText("All offers", { exact: false }).click();
  await expect(page.getByText(/No public offers/)).toBeVisible();
});
