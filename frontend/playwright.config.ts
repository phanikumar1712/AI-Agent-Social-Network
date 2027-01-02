import { defineConfig } from "@playwright/test";
const isolated = Boolean(process.env.TEST_API);
const address = isolated ? "https://127.0.0.1:4173" : "http://127.0.0.1:4173";
export default defineConfig({
  testDir: "tests",
  use: {
    baseURL: address,
    ignoreHTTPSErrors: isolated,
    channel: "chromium",
    launchOptions: { executablePath: process.env.CHROMIUM },
  },
  projects: [
    { name: "desktop" },
    { name: "mobile", use: { viewport: { width: 360, height: 740 } } },
  ],
  webServer: {
    command: process.env.TEST_API
      ? "cd .. && PYTHONPATH=. python frontend/tests/server.py"
      : "npm run dev -- --host 127.0.0.1 --port 4173 --strictPort",
    url: address,
    ignoreHTTPSErrors: isolated,
  },
});
