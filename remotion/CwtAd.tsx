import React from "react";
import { AbsoluteFill, Audio, Sequence, interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import type { RemotionManifest } from "./types";

type Props = {
  manifest: RemotionManifest;
};

const bgColors = ["#0d1117", "#111827", "#1f2937", "#0f172a", "#111111"];

const SceneCard: React.FC<{ title: string; prompt: string; index: number }> = ({ title, prompt, index }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const opacity = interpolate(frame, [0, fps], [0, 1], { extrapolateRight: "clamp" });
  return (
    <AbsoluteFill
      style={{
        backgroundColor: bgColors[index % bgColors.length],
        justifyContent: "center",
        alignItems: "center",
        color: "white",
        fontFamily: "Arial, sans-serif",
        padding: 80,
        opacity,
      }}
    >
      <div style={{ fontSize: 52, fontWeight: 700, marginBottom: 24, textAlign: "center" }}>{title}</div>
      <div style={{ fontSize: 30, lineHeight: 1.4, maxWidth: 1200, textAlign: "center", color: "#d1d5db" }}>
        {prompt}
      </div>
    </AbsoluteFill>
  );
};

export const CwtAd: React.FC<Props> = ({ manifest }) => {
  const { fps, durationInFrames } = useVideoConfig();
  const scenes = manifest.scenes?.length ? manifest.scenes : [{ scene: "Ad", prompt: manifest.script }];
  const sceneDuration = Math.floor(durationInFrames / scenes.length);

  return (
    <AbsoluteFill style={{ backgroundColor: "#000" }}>
      {manifest.voiceover_file ? <Audio src={manifest.voiceover_file} /> : null}
      {scenes.map((scene, idx) => (
        <Sequence key={`${scene.scene}-${idx}`} from={idx * sceneDuration} durationInFrames={sceneDuration}>
          <SceneCard title={scene.scene} prompt={scene.prompt} index={idx} />
        </Sequence>
      ))}
      <AbsoluteFill style={{ justifyContent: "flex-end", padding: "0 56px 56px 56px" }}>
        <div
          style={{
            fontSize: 32,
            color: "#f9fafb",
            backgroundColor: "rgba(0,0,0,0.55)",
            padding: "18px 24px",
            borderRadius: 12,
          }}
        >
          {manifest.script.slice(0, 180)}...
        </div>
      </AbsoluteFill>
      <AbsoluteFill style={{ alignItems: "center", paddingTop: 26 }}>
        <div style={{ color: "#facc15", fontSize: 28, fontWeight: 700 }}>CrowdWisdomTrading</div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

