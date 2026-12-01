# DevOps with AWS CDK (C#)

## Repository layout (suggested)
```text
infra/                      # C# CDK app (Amazon.CDK.Lib, .NET 8+)
  src/Infra/Program.cs      # instantiates stacks per environment
  src/Infra/Stacks/
    NetworkStack.cs         # VPC, NAT + EIP, endpoints
    DataLakeStack.cs        # S3 buckets, Glue DB/tables, Athena workgroup, lifecycle
    StateStack.cs           # DynamoDB tables (journal, idempotency, lease), optional DocumentDB/ElastiCache
    PlatformStack.cs        # ECR, ECS cluster, log groups, shared roles
    CaptureStack.cs         # capture service, Kinesis/Firehose
    TradingStack.cs         # one bot service per strategy/account, secrets refs, alarms
    BacktestStack.cs        # task definitions, Step Functions/Batch, schedules
  test/Infra.Tests/         # Amazon.CDK.Assertions snapshot + policy tests
src/                        # bot / LEAN plugins / converters
docker/                     # Dockerfiles
```
- **Stateful vs stateless stacks:** keep stateful resources (buckets, tables, databases) in separate stacks with `RemovalPolicy.RETAIN` and termination protection. Stateless stacks can then be destroyed and recreated freely.
- **Per-environment config:** keep environment settings (account, Region, sizes, symbols, alarm thresholds) in typed C# records, not scattered context strings.
- **Secrets stay out of CDK code:** CDK creates or references Secrets Manager secrets but never contains their values. Set the values out-of-band.
- **cdk-nag:** run it for security and best-practice checks, and document any suppressions.

## CI/CD pipeline (GitHub Actions + OIDC)
1. **PR stage:**
   - `dotnet build` and `dotnet test`.
   - The bot's unit tests, plus LEAN regression or backtest smoke tests for strategy changes.
   - `cdk synth`, CDK assertion tests and cdk-nag.
   - Container build and image scan.
   - Post `cdk diff` output to the PR.
2. **Main branch:**
   - Build the image once and tag it with the git SHA. Push to ECR with immutable tags.
   - Deploy to dev automatically.
   - Run testnet smoke checks: market-data heartbeat, order place/cancel on testnet, reconciliation.
3. **Promote the same image digest:** staging, then prod, with manual approval for prod.
4. **Prod deploy guard:** deploy only during an agreed window. Check that no orders are in flight, or put the bot in "no new orders" mode first. Keep a rollback path to the previous task definition revision.

## Strategy releases vs infrastructure releases
- Version strategy parameters separately, for example in SSM Parameter Store or AppConfig, with validation. A parameter change still needs review and an audit trail.
- Every strategy change needs a backtest report artifact and a paper or testnet run before it's promoted.

## Local and dev tooling
- Use LocalStack, or the real dev account, for S3, DynamoDB and Kinesis integration tests.
- Run LEAN locally with the same rendered-config entrypoint as the container.
- Keep `cdk deploy` and `cdk destroy` scripts for dev so idle dev costs stay low.
