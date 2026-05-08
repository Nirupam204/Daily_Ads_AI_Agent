import React from "react";
import { Composition } from "remotion";
import { CwtAd } from "./CwtAd";
import type { RemotionManifest } from "./types";

type Props = {
  manifest: RemotionManifest;
};

export const Root: React.FC<Props> = ({ manifest }) => {
  const fps = manifest.fps || 30;
  const durationInFrames = (manifest.duration_seconds || 60) * fps;
  return (
    <Composition
      id="CwtAdComposition"
      component={CwtAd}
      durationInFrames={durationInFrames}
      fps={fps}
      width={1080}
      height={1920}
      defaultProps={{ manifest }}
    />
  );
};

