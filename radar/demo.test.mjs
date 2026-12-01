import assert from "node:assert/strict";
import { test } from "node:test";
import { createDemoSnapshot } from "./demo.mjs";
import { projectRadar } from "./radar-frame.ts";

test("示例按模拟证据门槛从七维逐步升到十维", () => {
  const states = [
    {},
    { local_bridge: 2 },
    { local_bridge: 2, workflow_loop: 3 },
    { local_bridge: 2, workflow_loop: 3, channel_metering: 4 },
  ];
  assert.deepEqual(states.map(samples => projectRadar(createDemoSnapshot(samples)).drawn.length), [7, 8, 9, 10]);
});

test("样本不足的维度只显示进度，未进入当前多边形", () => {
  const frame = projectRadar(createDemoSnapshot({ channel_metering: 3 }));
  assert.equal(frame.viewBox, "0 0 320 320");
  assert.equal(frame.drawn.length, 7);
  assert.match(frame.progress.caption, /计量 3\/4/u);
  assert.equal(frame.drawn.some(axis => axis.id === "channel_metering"), false);
});
