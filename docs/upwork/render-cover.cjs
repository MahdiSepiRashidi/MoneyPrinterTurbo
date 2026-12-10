const fs = require("fs");
const path = require("path");
const puppeteer = require("puppeteer-core");

const CHROME =
  process.env.CHROME_PATH ||
  "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe";

const WIDTH = 1600;
const HEIGHT = 900;
const SCALE = 2;

const html = `<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8" />
<style>
  @font-face { font-family: "Cover Sans"; src: url("file:///C:/Windows/Fonts/segoeui.ttf"); font-weight: 400; }
  @font-face { font-family: "Cover Sans"; src: url("file:///C:/Windows/Fonts/segoeuib.ttf"); font-weight: 700; }
  @font-face { font-family: "Cover Sans"; src: url("file:///C:/Windows/Fonts/seguibl.ttf"); font-weight: 900; }
  * { margin: 0; padding: 0; box-sizing: border-box; }
  html, body { width: ${WIDTH}px; height: ${HEIGHT}px; overflow: hidden; }
  body {
    font-family: "Cover Sans", "Segoe UI", Arial, sans-serif;
    background:
      radial-gradient(circle at 18% 18%, rgba(168,85,247,0.26), transparent 46%),
      radial-gradient(circle at 84% 82%, rgba(236,72,153,0.24), transparent 46%),
      radial-gradient(circle at 70% 15%, rgba(56,189,248,0.18), transparent 40%),
      linear-gradient(135deg, #100a1f 0%, #160f2b 45%, #0b0a19 100%);
    color: #f2ecff;
    position: relative;
  }
  .grid {
    position: absolute; inset: 0;
    background-image:
      linear-gradient(rgba(216,180,254,0.06) 1px, transparent 1px),
      linear-gradient(90deg, rgba(216,180,254,0.06) 1px, transparent 1px);
    background-size: 48px 48px;
    mask-image: radial-gradient(circle at 50% 42%, #000 42%, transparent 85%);
  }
  .wrap {
    position: relative; z-index: 2;
    width: 100%; height: 100%;
    padding: 84px 96px;
    display: flex; flex-direction: column; justify-content: space-between;
  }
  .top { display: flex; align-items: center; gap: 18px; }
  .logo {
    width: 54px; height: 54px; border-radius: 15px;
    background: linear-gradient(135deg, #a855f7, #ec4899);
    display: flex; align-items: center; justify-content: center;
    font-size: 28px; box-shadow: 0 10px 30px rgba(236,72,153,0.4);
  }
  .brand { font-size: 22px; font-weight: 800; letter-spacing: 0.5px; }
  .brand span { color: #ec4899; }
  .pill {
    margin-left: auto;
    font-size: 15px; font-weight: 600; color: #fbcfe8;
    border: 1px solid rgba(236,72,153,0.4);
    background: rgba(236,72,153,0.12);
    padding: 9px 18px; border-radius: 999px;
    letter-spacing: 0.4px;
  }
  .mid { max-width: 1200px; }
  .kicker {
    font-size: 20px; font-weight: 700; letter-spacing: 3px;
    text-transform: uppercase; color: #c084fc; margin-bottom: 26px;
  }
  h1 {
    font-size: 82px; line-height: 1.05; font-weight: 900;
    letter-spacing: -1.5px; margin-bottom: 30px;
  }
  h1 .grad {
    background: linear-gradient(120deg, #c084fc 0%, #ec4899 55%, #f472b6 100%);
    -webkit-background-clip: text; background-clip: text;
    -webkit-text-fill-color: transparent;
  }
  .sub {
    font-size: 27px; line-height: 1.5; font-weight: 400;
    color: #d8cbe8; max-width: 1000px;
  }
  .bottom { display: flex; align-items: center; gap: 14px; flex-wrap: wrap; }
  .chip {
    font-size: 17px; font-weight: 600; color: #f3e8ff;
    border: 1px solid rgba(216,180,254,0.26);
    background: rgba(216,180,254,0.10);
    padding: 11px 20px; border-radius: 12px;
  }
  .footer {
    position: absolute; right: 96px; bottom: 84px;
    text-align: right; z-index: 2;
  }
  .footer .url { font-size: 24px; font-weight: 800; color: #f2ecff; }
  .footer .url span { color: #ec4899; }
  .footer .tag { font-size: 15px; color: #a99bc2; margin-top: 6px; letter-spacing: 0.5px; }
  .orb { position: absolute; border-radius: 50%; filter: blur(64px); z-index: 1; }
  .orb.a { width: 440px; height: 440px; background: rgba(168,85,247,0.30); top: -130px; right: 6%; }
  .orb.b { width: 380px; height: 380px; background: rgba(236,72,153,0.24); bottom: -150px; left: 3%; }
</style>
</head>
<body>
  <div class="grid"></div>
  <div class="orb a"></div>
  <div class="orb b"></div>
  <div class="wrap">
    <div class="top">
      <div class="logo">🎬</div>
      <div class="brand">IG Reel <span>Agent</span></div>
      <div class="pill">● WORKING END-TO-END</div>
    </div>

    <div class="mid">
      <div class="kicker">Autonomous AI Video Pipeline</div>
      <h1>From a book to a<br/><span class="grad">daily Instagram Reel</span><br/>— fully automated.</h1>
      <p class="sub">An AI agent that writes the script, records the voiceover, sources and ranks
      footage, renders a captioned 9:16 video, and publishes to Instagram on schedule —
      with a human in the loop only where it matters.</p>
    </div>

    <div class="bottom">
      <div class="chip">Python</div>
      <div class="chip">LLM + TTS</div>
      <div class="chip">Telegram Bot</div>
      <div class="chip">Buffer / Instagram</div>
      <div class="chip">moviepy</div>
      <div class="chip">Self-healing pipeline</div>
    </div>
  </div>

  <div class="footer">
    <div class="url">autonomous&nbsp;<span>content&nbsp;engine</span></div>
    <div class="tag">Idea generation · Voiceover · Footage ranking · Publishing</div>
  </div>
</body>
</html>`;

(async () => {
  const tmp = path.resolve(".cover-tmp.html");
  fs.writeFileSync(tmp, html, "utf8");
  const browser = await puppeteer.launch({
    executablePath: CHROME,
    headless: "new",
    args: ["--no-sandbox", "--disable-setuid-sandbox", "--allow-file-access-from-files", "--font-render-hinting=none"],
  });
  const page = await browser.newPage();
  await page.setViewport({ width: WIDTH, height: HEIGHT, deviceScaleFactor: SCALE });
  await page.goto("file://" + tmp.replace(/\\/g, "/"), { waitUntil: "networkidle0" });
  try { await page.evaluate(() => document.fonts && document.fonts.ready); } catch (_) {}
  await new Promise((r) => setTimeout(r, 500));
  const out = path.resolve("docs/upwork/cover.png");
  await page.screenshot({ path: out, type: "png", clip: { x: 0, y: 0, width: WIDTH, height: HEIGHT } });
  await page.close();
  await browser.close();
  fs.unlinkSync(tmp);
  console.log("Rendered:", out);
})().catch((err) => {
  console.error("Cover render failed:", err);
  process.exit(1);
});
