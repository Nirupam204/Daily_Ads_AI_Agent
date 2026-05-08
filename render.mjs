import fs from "node:fs";
import path from "node:path";
import { bundle } from "@remotion/bundler";
import { getCompositions, renderMedia } from "@remotion/renderer";

const root = process.cwd();
const latestArtifactsPath = path.join(root, "latest_artifacts.json");

function resolveManifest() {
  if (!fs.existsSync(latestArtifactsPath)) {
    throw new Error("latest_artifacts.json not found. Run Python pipeline first.");
  }
  const artifacts = JSON.parse(fs.readFileSync(latestArtifactsPath, "utf-8"));
  const manifestPath = artifacts.remotion_manifest;
  if (!manifestPath || !fs.existsSync(manifestPath)) {
    throw new Error("remotion_manifest.json missing. Run Python pipeline first.");
  }
  return manifestPath;
}

async function main() {
  const manifestPath = resolveManifest();
  const manifest = JSON.parse(fs.readFileSync(manifestPath, "utf-8"));
  const voicePath = manifest.voiceover_file && fs.existsSync(manifest.voiceover_file) ? manifest.voiceover_file : null;
  const normalizedManifest = {
    ...manifest,
    voiceover_file: voicePath,
  };

  const entry = path.join(root, "remotion", "index.ts");
  const serveUrl = await bundle(entry);
  const compositions = await getCompositions(serveUrl, {
    inputProps: { manifest: normalizedManifest },
  });
  const composition = compositions.find((c) => c.id === "CwtAdComposition");
  if (!composition) {
    throw new Error("Composition CwtAdComposition not found.");
  }

  const outPath = path.join(path.dirname(manifestPath), "final_ad.mp4");
  await renderMedia({
    serveUrl,
    codec: "h264",
    composition: {
      ...composition,
      width: 1080,
      height: 1920,
    },
    outputLocation: outPath,
    inputProps: { manifest: normalizedManifest },
  });
  console.log(`Rendered video: ${outPath}`);
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});

