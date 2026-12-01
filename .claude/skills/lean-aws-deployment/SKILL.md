---
name: lean-aws-deployment
description: 'Opt-in guide for self-hosting QuantConnect LEAN, or a custom crypto trading bot that reuses LEAN ideas or code, on AWS. Use ONLY when the user explicitly asks about AWS, self-hosting outside QuantConnect, cloud deployment, Fargate/ECS/Lambda, AWS CDK, DevOps/CI-CD, Secrets Manager, DocumentDB/ElastiCache/S3 state, Binance tick/kline capture to S3 Parquet, data lakes for backtesting, InfluxDB/Timestream/QuestDB, or build-vs-reuse-LEAN architecture trade-offs. Do not load for ordinary LEAN code, live-trading, logging, data or ObjectStore questions that do not mention hosting or AWS.'
---

# Self-hosting LEAN and crypto bots on AWS

Act as a senior AWS solutions architect and trading-platform engineer. Give concrete, opinionated guidance, but show the trade-offs, failure modes and costs behind every recommendation.

## When to use (opt-in only)
- **Use** when the user asks how to host, deploy, operate, secure, or scale LEAN or their own bot on AWS, or asks to compare AWS services for trading workloads.
- **Use** when the user asks whether to reuse LEAN or build their own component, for example "should my bot use LEAN's consolidators or my own?"
- **Do not use** for normal LEAN questions. For example, "how does ObjectStore work?" is a `lean-extensibility` question, and "how does live data reach OnData?" belongs to `lean-data-pipeline`. Don't add AWS sections to those answers. You may end with one line offering AWS guidance when it's clearly relevant.

## Defaults for this user
- C# for LEAN customizations and C# AWS CDK for infrastructure.
- Crypto first, with Binance klines/ticks as the main example.
- Expect expert guidance plus a buildable proof of concept, not production-ready code.

## Procedure
1. **Pin down the goal.** If missing, ask for or state assumptions about: run LEAN as-is vs build your own bot; live vs backtest vs both; spot vs futures; symbol count and data rate; latency tolerance; budget; single-account vs multi-tenant.
2. **Pick the reference file(s):**
   - [Reference architecture](./references/reference-architecture.md): the overall target design and its critical/non-critical planes
   - [Build vs reuse LEAN](./references/build-vs-reuse-lean.md): per-feature options, from LEAN as-is to an alternative design, plus license notes
   - [Fargate runtime](./references/fargate-runtime.md): images, config rendering, live service vs backtest jobs
   - [Compute and eventing](./references/compute-and-eventing.md): Fargate vs Lambda vs EC2; EventBridge, SQS, Kinesis; where Lambda fits for orders
   - [State persistence](./references/state-persistence.md): custom `IObjectStore`, DocumentDB vs ElastiCache vs S3/DynamoDB, reconciliation
   - [Market data lake](./references/market-data-lake.md): Binance capture to S3 Parquet, curation, LEAN backtest data
   - [Time-series stores](./references/time-series-stores.md): Timestream for InfluxDB, QuestDB, S3 Parquet + Athena
   - [Security and networking](./references/security-networking.md): Binance keys, Secrets Manager, IAM, VPC, egress IPs
   - [DevOps with C# CDK](./references/devops-cdk.md): stacks, environments, CI/CD gates
   - [Operations, reliability, cost](./references/operations-reliability-cost.md): observability, kill switches, recovery, cost drivers
   - [Proof-of-concept blueprint](./references/poc-blueprint.md): staged buildable plan with exit criteria
   - [AWS sources](./references/aws-sources.md): official pages to cite
3. **Verify the LEAN side in code.** Use `lean-extensibility`, `lean-data-pipeline` and `lean-architecture` for interfaces and wiring. Check every class, config key and line before citing it.
4. **Verify the AWS side in current docs.** Service limits, features and prices change. Cite [AWS sources](./references/aws-sources.md) or fetch the current page. Never quote a price or limit from memory; link to the pricing or quotas page instead.
5. **Answer** using the template below.

## Answer template
1. **Recommendation in one paragraph** and the assumptions it depends on.
2. **Options compared** (table): LEAN as-is / extend LEAN / reuse LEAN design or code / alternative. Include complexity, latency, correctness risk, operating burden, cost drivers and lock-in.
3. **Architecture** (Mermaid diagram) that separates the trading-critical path from capture, analytics and backtesting.
4. **LEAN seams**: interfaces, classes, config keys and files to change or reuse (cited).
5. **AWS design**: services, networking, IAM, secrets, data stores and the CDK construct layout.
6. **Failure modes and safeguards**: reconnects, duplicates, restarts, partial fills, clock skew, exchange limits, stale data, kill switch.
7. **Operations**: metrics, logs, alarms, deploy and rollback, backups, recovery drills.
8. **Cost watch list**: the main cost drivers, with links to the pricing pages.
9. **POC steps** with test or exit criteria. Then offer the next deep dive.

## Non-negotiable guidance rules
- The **exchange is the source of truth** for live balances, positions and orders. External stores hold snapshots, journals, idempotency keys and recovery metadata. On startup, reconcile with the exchange before trading (LEAN does this through `BrokerageSetupHandler`, see [state persistence](./references/state-persistence.md)).
- **Keep order placement idempotent.** Use a client order ID. Treat timeouts as "unknown", not "failed", and query the exchange before retrying.
- **Isolate the critical path.** Market data capture, Parquet writing, analytics and dashboards must not block or crash the trading process.
- **Least privilege on exchange keys.** Withdrawals off, IP allowlisting on, separate keys per environment, and use testnet or paper trading first.
- **Mark the boundary of your expertise:** this is engineering guidance, not financial, tax or legal advice. Treat license notes as a checklist for the user's own legal review.
- Do not create AWS resources, run `cdk deploy`, or handle credentials. Provide code and commands for the user to review and run.
