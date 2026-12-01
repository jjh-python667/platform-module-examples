import { pathToFileURL } from "node:url";
import { projectRadar } from "./radar-frame.ts";

const base = [
  ["quality", "质量", 76],
  ["stability", "稳定性", 84],
  ["availability", "可用性", 91],
  ["interaction", "交互", 72],
  ["rendering", "渲染", 83],
  ["design", "设计", 80],
  ["delivery", "交付", 88],
];

const axesToUnlock = [
  { id: "local_bridge", label: "桥接", min_samples: 2, score: 78 },
  { id: "workflow_loop", label: "工作流", min_samples: 3, score: 81 },
  { id: "channel_metering", label: "计量", min_samples: 4, score: 85 },
];

export function createDemoSnapshot(samples) {
  const axes = base.map(([id, label, score]) => ({ id, label, score }));
  const pending = [];
  for (const spec of axesToUnlock) {
    const sample_size = samples[spec.id] ?? 0;
    if (sample_size >= spec.min_samples) {
      axes.push({ id: spec.id, label: spec.label, score: spec.score });
    } else {
      pending.push({
        id: spec.id, label: spec.label, status: "待激活", sample_size,
      });
    }
  }
  return {
    rubric_version: 2,
    scoring_version: "10d-v1",
    axes,
    dimensions: axes.map(({ id, label }, index) => ({ id, label, index, status: "已激活" })),
    pending_dimensions: pending,
    axis_specs: axesToUnlock.map(({ id, min_samples }) => ({ id, min_samples })),
  };
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  for (const samples of [
    {},
    { local_bridge: 2 },
    { local_bridge: 2, workflow_loop: 3 },
    { local_bridge: 2, workflow_loop: 3, channel_metering: 4 },
  ]) {
    const frame = projectRadar(createDemoSnapshot(samples));
    const labels = frame.drawn.map(axis => axis.label).join("、");
    console.log(`已启用 ${frame.drawn.length} 维 · ${labels}`);
    if (frame.progress.caption) console.log(frame.progress.caption);
  }
}
