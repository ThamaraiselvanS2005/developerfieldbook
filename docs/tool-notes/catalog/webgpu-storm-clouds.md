# WebGPU storm clouds

[Tool notes index](../README.md) · [Full handbook](../../README.md)

**Topic:** Graphics

## When to use it

Study ray marching, temporal accumulation and procedural lightning in a working WebGPU renderer.

## Try it on a local example

**The animation contains flashes.** Running it requires a browser and device that support WebGPU.

The [WGSL viewer](https://anriku-ventures.github.io/webgpu-storm-clouds/?shader=storm-cloud) opens without starting the animation. You can read the code without WebGPU.

Choose **Download this shader**. Open `storm-cloud.wgsl` offline in a text editor and search for `@fragment`.

You should find two entry points. After warm-up, the renderer uses `fragment_main` to update one of six vertical strips of cloud per frame. It draws the bolt every frame with `bolt_fragment_main`. A strike can end before the same strip comes around again.

## Limits and tradeoffs

The viewer only shows shaders for this scene. The [renderer](https://github.com/anriku-ventures/webgpu-storm-clouds) is MIT-licensed. The demo is free, with no sign-in, usage quota or paid tier (checked 2026-12-30).
