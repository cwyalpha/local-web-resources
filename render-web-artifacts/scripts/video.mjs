#!/usr/bin/env node
// Deterministic capture of a trusted local HTML timeline. No realtime recording.
import { spawn, execFileSync } from "node:child_process";
import { mkdir, mkdtemp, link, rm, stat, writeFile } from "node:fs/promises";
import { createRequire } from "node:module";
import path from "node:path";
import { pipeline } from "node:stream/promises";
import { parseArgs } from "node:util";
import { browserPath, createStaticServer, closeServer } from "./runtime.mjs";

const usage = "node scripts/video.mjs --input scene.html --output clip.mp4 --seconds 5 [--width 1920 --height 1080 --fps 30 --audio voice.wav]";
const require = createRequire(import.meta.url);

async function main() {
  const { values: args } = parseArgs({options: {
    ...Object.fromEntries(["input","output","seconds","width","height","fps","audio"].map(k => [k,{type:"string"}])),
    help: { type:"boolean" },
  }});
  if (args.help) return console.log(usage);
  if (!args.input || !args.output || !args.seconds) throw Error(usage);
  const input = path.resolve(args.input), output = path.resolve(args.output);
  const format = path.extname(output).slice(1).toLowerCase();
  const width = Number(args.width ?? 1920), height = Number(args.height ?? 1080);
  const fps = Number(args.fps ?? 30), seconds = Number(args.seconds);
  const frames = Math.round(fps * seconds);
  if (![width,height].every(n => Number.isInteger(n) && n >= 2 && n <= 8192 && n % 2 === 0)
      || !Number.isInteger(fps) || fps < 1 || fps > 120 || !Number.isSafeInteger(frames) || frames < 1)
    throw Error("Expected even dimensions 2..8192, fps 1..120 and at least one frame");
  if (!["mp4","webm","gif","frames"].includes(format)) throw Error("Use .mp4, .webm, .gif or .frames");
  if (args.audio && !["mp4","webm"].includes(format)) throw Error("Audio requires MP4 or WebM");
  for (const file of [input,args.audio].filter(Boolean)) {
    if (!(await stat(file)).isFile()) throw Error("Expected a local file: " + file);
  }
  if (await stat(output).catch(e => { if (e.code !== "ENOENT") throw e; })) throw Error("Output exists");
  const { chromium } = require("playwright");
  await mkdir(path.dirname(output), { recursive:true });
  const png = format === "frames";
  const work = await mkdtemp(path.join(path.dirname(output), ".capture-"));
  const tmp = path.join(work,"out."+format);
  let server, browser;
  try {
    const local = await createStaticServer(path.dirname(input));
    server = local.server;
    browser = await chromium.launch({ executablePath:browserPath(chromium), headless:true });
    const page = await browser.newPage({ viewport:{width,height}, deviceScaleFactor:1, locale:"zh-CN" });
    const errors = [];
    page.on("pageerror", e => errors.push(e.message));
    page.on("requestfailed", r => errors.push(r.url()));
    page.on("response", r => { if (r.status() >= 400) errors.push(r.status()+" "+r.url()); });
    page.on("console", m => { if (m.type() === "error") errors.push(m.text()); });
    await page.goto(local.origin + "/" + encodeURIComponent(path.basename(input)));
    await page.waitForFunction(() => window.__RENDER_READY__ !== false);
    if (!await page.evaluate(() => typeof window.__RENDER_AT__ === "function"))
      throw Error("Missing window.__RENDER_AT__(seconds). This page cannot seek.");
    async function* capture() {
      for (let i=0; i<frames; i++) {
        await page.evaluate(async t => {
          const draw = async () => {
            await window.__RENDER_AT__(t);
            await document.fonts.ready;
            await Promise.all(Array.from(document.images, img => img.decode()));
            await new Promise(resolve => requestAnimationFrame(() => resolve()));
          };
          let id;
          try {
            await Promise.race([draw(),new Promise((_,reject) => {
              id=setTimeout(() => reject(Error("Frame timeout at "+t)),30000);
            })]);
          } finally { clearTimeout(id); }
        },i/fps);
        const buf = await page.screenshot({ type:"png",omitBackground:png });
        if (errors.length) throw Error(errors.slice(0,3).join(", "));
        yield buf;
      }
    }
    let codec = "png";
    if (png) {
      await mkdir(output);
      let i=0;
      for await (const data of capture()) {
        await writeFile(path.join(output,String(i++).padStart(8,"0")+".png"),data,{flag:"wx"});
      }
    } else {
      const options = ["-nostdin","-v","error","-f","image2pipe","-framerate",String(fps),"-c:v","png","-i","pipe:0"];
      if (args.audio) options.push("-i",path.resolve(args.audio),"-map","0:v","-map","1:a:0","-af","apad",
        "-shortest","-c:a",format==="mp4"?"aac":"libopus");
      if (format === "mp4") options.push("-c:v","libx264","-pix_fmt","yuv420p","-movflags","+faststart");
      if (format === "webm") options.push("-c:v","libvpx-vp9","-pix_fmt","yuv420p","-row-mt","1","-cpu-used","4");
      if (format === "gif") options.push("-vf","split[a][b];[a]palettegen=stats_mode=single[p];[b][p]paletteuse=new=1","-loop","0");
      const proc = spawn("ffmpeg",[...options,tmp],{stdio:["pipe","ignore","inherit"]});
      const finished = new Promise((resolve,reject) => {
        proc.on("error",reject);
        proc.on("close",code => code===0 ? resolve() : reject(Error("FFmpeg exit "+code)));
      });
      try { await Promise.all([finished,pipeline(capture(),proc.stdin)]); }
      finally { if (proc.exitCode === null) proc.kill(); }
      const probe = JSON.parse(execFileSync("ffprobe",["-v","error","-count_frames","-show_streams","-of","json",tmp]));
      const stream = probe.streams.find(s => s.codec_type==="video");
      if (!stream || stream.width!==width || stream.height!==height || Number(stream.nb_read_frames)!==frames
          || (args.audio && !probe.streams.some(s=>s.codec_type==="audio"))) throw Error("Encoded stream verification failed");
      codec=stream.codec_name;
      await link(tmp,output);
    }
    console.log(JSON.stringify({ok:true,output,width,height,fps,frames,seconds:frames/fps,codec}));
  } finally {
    await browser?.close().catch(()=>{});
    await closeServer(server);
    await rm(work,{recursive:true,force:true});
  }
}
main().catch(error=>{console.error(JSON.stringify({ok:false,error:error.message}));process.exitCode=1;});
