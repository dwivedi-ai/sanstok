/** Goes through the built program as a person would: `npm run flows`, or `npm run flows -- desk start` for some of it.
    It starts a program of its own whose writing goes to a new folder below the system's temporary folder, and stops if that is not so. */
import { spawn } from "node:child_process";
import { mkdtemp, readdir, rm } from "node:fs/promises";
import { createServer } from "node:net";
import { tmpdir } from "node:os";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url)), project = join(here, "..", "..");
const asked = process.argv.slice(2);
const flows = (await readdir(here)).filter(f => f.endsWith(".mjs") && f !== "run.mjs").map(f => f.slice(0, -4)).filter(f => !asked.length || asked.includes(f));
const AT_ONCE = Number(process.env.AT_ONCE ?? 2);

const freePort = () => new Promise(done => {
  const s = createServer().listen(0, "127.0.0.1", () => { const { port } = s.address(); s.close(() => done(port)); });
});
/** Runs one flow against a program of its own, so that flows never see each other's pieces or lessons. */
async function run(flow) {
  const began = performance.now(), port = await freePort(), site = `http://127.0.0.1:${port}`;
  const folder = await mkdtemp(join(tmpdir(), "sanstok-flow-"));
  const program = spawn(join(project, ".venv", "bin", "sanstok"), ["serve", "--port", String(port)], { cwd: project, env: { ...process.env, SANSTOK_USER: folder }, stdio: ["ignore", "ignore", "pipe"] });
  let said = "";
  program.stderr.on("data", d => (said = (said + d).slice(-4000)));
  try {
    for (let i = 0; ; i++) {
      const health = await fetch(`${site}/api/v1/health`).then(r => r.json(), () => null);
      if (health && health.status !== "starting") break;
      if (program.exitCode !== null || i > 240) throw new Error(`The program did not start.\n${said}`);
      await new Promise(r => setTimeout(r, 250));
    }
    const { folder: used } = await fetch(`${site}/api/v1/settings`).then(r => r.json());
    if (used !== folder) throw new Error(`Stopped: the program writes to ${used}, not to the throwaway folder.`);
    const [code, out] = await new Promise(done => {
      let text = "";
      const child = spawn(process.execPath, [join(here, `${flow}.mjs`)], { env: { ...process.env, SITE: site }, stdio: ["ignore", "pipe", "pipe"] });
      child.stdout.on("data", d => (text += d));
      child.stderr.on("data", d => (text += d));
      child.on("close", c => done([c, text]));
    });
    console.log(`${code ? "FAILED" : "ok    "} ${flow} (${((performance.now() - began) / 1000).toFixed(0)} s)${code ? `\n${out}` : ""}`);
    return !code;
  } catch (e) {
    console.log(`FAILED ${flow}\n${e.message}`);
    return false;
  } finally {
    if (program.exitCode === null) {
      program.kill("SIGINT");
      await new Promise(done => { program.on("exit", done); setTimeout(() => { program.kill("SIGKILL"); done(); }, 5000).unref(); });
    }
    await rm(folder, { recursive: true, force: true });
  }
}
const waiting = [...flows], results = [];
await Promise.all(Array.from({ length: AT_ONCE }, async () => { while (waiting.length) results.push(await run(waiting.shift())); }));
process.exit(results.length && results.every(Boolean) ? 0 : 1);
