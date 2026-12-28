# Zipline

[Tool notes index](../README.md) · [Full handbook](../../README.md)

**Topic:** CI/CD

## When to use it

Runs GitHub Actions jobs on hosted Linux machines with 2 to 64 vCPU, while the workflow stays on GitHub.

## Try it on a local example

Connect a test repository, change one job from `runs-on: ubuntu-latest` to `runs-on: zipline`, and compare its steps and run time with the last run.

## Limits and tradeoffs

Linux x86-64 only, so macOS, Windows, and Arm jobs stay on GitHub-hosted runners. It needs a GitHub sign-in. The first 12,000 vCPU-minutes of each month are free, then it costs US$0.001 per vCPU-minute; Actions cache above 500 GiB is extra ([prices](https://zipline.fast/pricing), checked 2026-12-27).

For current setup instructions, supported versions, and terms, see the [official source](https://zipline.fast/docs).
