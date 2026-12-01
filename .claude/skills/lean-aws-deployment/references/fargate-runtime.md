# Running LEAN on ECS Fargate

## Image
- LEAN's `Dockerfile` is a dev/debug image. It is based on `quantconnect/lean:foundation` (`Dockerfile:7`), installs remote debuggers (`Dockerfile:12`, `Dockerfile:15`), copies Debug build outputs (`Dockerfile:19`), and has the entrypoint `dotnet QuantConnect.Lean.Launcher.dll` (`Dockerfile:27`).
- For AWS, build your own image in CI:
  1. Use a multi-stage build that compiles a Release build of LEAN plus your algorithm DLL and plugin DLLs.
  2. Copy only the runtime outputs into the image. Leave out debuggers and bulk data.
  3. Run as a non-root user.
  4. Pin the base image by digest.
  5. Scan the image in ECR.
- Add the Binance brokerage/data plugin from `QuantConnect/Lean.Brokerages.Binance`, built against the same LEAN version. Load extra DLLs with `composer-dll-directory` (`Configuration/LeanArgumentParser.cs:67`, `Common/Util/Composer.cs:62`).
- Keep data out of the image. Fetch it from S3 at startup, or use a custom `IDataProvider` (`Common/Interfaces/IDataProvider.cs:39`).

## Configuration (verified behavior)
- LEAN reads `config.json`, and some keys can be overridden on the command line. The CLI accepts only the options declared in `Configuration/LeanArgumentParser.cs` (for example `config` at `:37`, `environment` at `:55`, `data-folder` at `:70`), and they are merged by `Config.MergeCommandLineArgumentsWithConfiguration` (`Configuration/Config.cs:57`). There is no general environment-variable override.
- **Recommended pattern:** a small entrypoint script, or a .NET bootstrapper, does four things:
  1. Reads a non-secret config template (built into the image, or from S3 or the SSM Parameter Store).
  2. Merges in secrets that ECS injected from Secrets Manager.
  3. Writes the result to a temporary file in the task.
  4. Runs `dotnet QuantConnect.Lean.Launcher.dll --config /tmp/lean/config.json`.

  Never pass secrets as CLI arguments, because they show up in process lists and logs.
- Live environments in `Launcher/config.json` set `live-mode-brokerage`, `setup-handler`, `data-feed-handler` and `transaction-handler` (e.g. `Launcher/config.json:395-402`). Copy that structure for Binance, using the key names from the plugin repo's documentation or config.

## Live trading: ECS service
- **Run one task per strategy/account** with desired count 1.
  - Don't run two live tasks against the same account. Overlapping deployments can create a split-brain where both tasks trade.
  - For a strategy that must never overlap, set deployment `maximumPercent=100` and `minimumHealthyPercent=0`. That accepts a short outage in exchange for no overlap.
  - Add a distributed lock as a second safeguard: a DynamoDB conditional write with a lease, so a second task refuses to trade.
- **Use private subnets**, with outbound traffic through a NAT gateway that has an Elastic IP. That gives Binance one fixed IP to allowlist.
- **Size CPU and memory from measurements.** Start small, watch CPU and GC pauses, then adjust.
- **Health:** a container health check only proves the process is alive. Also publish heartbeat metrics: last market-data timestamp, last order acknowledgment, and the age of the last reconciliation. Alarm when they go stale.
- **Graceful stop:** handle SIGTERM and set `stopTimeout` so the bot can cancel or keep orders by policy, flush the journal, and persist its state.

## Backtests: ECS tasks
- **Start backtests with Step Functions** (`ecs:runTask.sync`), EventBridge Scheduler, or AWS Batch on Fargate. Pass the job ID as an override.
- **Inputs and outputs:**
  - Point `data-folder` at a local copy of S3 data downloaded at startup. Fargate ephemeral storage defaults to 20 GiB and can be increased to 200 GiB.
  - Alternatively, stream data with a custom `IDataProvider`.
  - Upload results to S3 when the run finishes.
- **Fan out optimizations** as many independent tasks, and use Fargate Spot for interruptible work.

## When not to use Fargate
- **Persistent databases** such as QuestDB need block storage and mmap support; see [time-series stores](./time-series-stores.md).
- **Very large local datasets** that exceed ephemeral storage.
- **Needs like CPU pinning, custom kernels, or a steady load** that makes reserved EC2 capacity cheaper.
