export type Scene = {
  scene: string;
  prompt: string;
};

export type RemotionManifest = {
  duration_seconds: number;
  fps: number;
  script: string;
  voiceover_file: string | null;
  subtitles_file: string;
  scenes: Scene[];
};

