const fs = require("fs");
const path = require("path");
const puppeteer = require("puppeteer-core");

const MERMAID_JS = path.resolve(process.cwd(), "node_modules/mermaid/dist/mermaid.min.js");
const CHROME =
  process.env.CHROME_PATH ||
  "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe";
const SCALE = 2;

const jobs = [
  ["docs/upwork/diagram-1-overview.mmd", "docs/upwork/diagram-1-overview.png"],
  ["docs/upwork/diagram-2-run-flow.mmd", "docs/upwork/diagram-2-run-flow.png"],
  ["docs/upwork/diagram-3-reliability.mmd", "docs/upwork/diagram-3-reliability.png"],
];

function buildHtml(source) {
  const escaped = source
    .replace(/\\/g, "\\\\")
    .replace(/`/g, "\\`")
    .replace(/\$/g, "\\$");
  return `<!DOCTYPE html>
<html>
<head>
  <meta charset="utf-8" />
  <style>
    body { background: #ffffff; margin: 0; padding: 24px; font-family: "Segoe UI", Arial, sans-serif; }
    #container { display: inline-block; }
    #container svg { max-width: none !important; height: auto !important; }
  </style>
</head>
<body>
  <div id="container" class="mermaid">${source}</div>
  <script src="file://${MERMAID_JS.replace(/\\/g, "/")}"></script>
  <script>
    mermaid.initialize({
      startOnLoad: false,
      theme: "default",
      securityLevel: "loose",
      flowchart: { useMaxWidth: false, htmlLabels: true },
      sequence: { useMaxWidth: false },
    });
  </script>
</body>
</html>`;
}

(async () => {
  const browser = await puppeteer.launch({
    executablePath: CHROME,
    headless: "new",
    args: ["--no-sandbox", "--disable-setuid-sandbox", "--allow-file-access-from-files"],
  });

  for (const [input, output] of jobs) {
    const source = fs.readFileSync(input, "utf8").trim();
    const html = buildHtml(source);
    const tmp = path.resolve(`.mermaid-tmp-${path.basename(output, ".png")}.html`);
    fs.writeFileSync(tmp, html, "utf8");

    const page = await browser.newPage();
    await page.setViewport({ width: 2400, height: 1600, deviceScaleFactor: SCALE });
    await page.goto("file://" + tmp.replace(/\\/g, "/"), { waitUntil: "networkidle0" });

    // Render explicitly and wait for SVG
    await page.evaluate(async () => {
      await mermaid.run({ querySelector: ".mermaid" });
    });
    await page.waitForSelector(".mermaid svg", { timeout: 30000 });

    const el = await page.$("#container");
    await el.screenshot({ path: path.resolve(output), omitBackground: false, captureBeyondViewport: true });
    await page.close();
    fs.unlinkSync(tmp);
    console.log("Rendered:", output);
  }

  await browser.close();
})().catch((err) => {
  console.error("Render failed:", err);
  process.exit(1);
});
