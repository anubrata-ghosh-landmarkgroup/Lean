# Sources to cite (checked 2026-12-01)

Fetch the current page before quoting any limit, feature or price, because these change. For example, the [Lambda timeout page](https://docs.aws.amazon.com/lambda/latest/dg/configuration-timeout.html) (checked 2026-12-01) gives a standard maximum of 1,800 seconds (30 minutes); many older articles still say 900 seconds (15 minutes). Lambda Managed Instances allow up to 90 minutes for asynchronous and most event-source-mapping invocations. Synchronous callers can also stop waiting before the function's timeout. Never base an order-execution design on the maximum.

## Compute
- [AWS Fargate for Amazon ECS](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/AWS_Fargate.html)
- [Fargate task ephemeral storage](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/fargate-task-storage.html) (20 GiB default, up to 200 GiB)
- [Fargate capacity providers (including Spot)](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/fargate-capacity-providers.html)
- [ECS Exec](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/ecs-exec.html)
- [Lambda timeout](https://docs.aws.amazon.com/lambda/latest/dg/configuration-timeout.html)
- [Lambda internet access from a VPC](https://docs.aws.amazon.com/lambda/latest/dg/configuration-vpc-internet.html)
- [Static outbound IP for Lambda (Prescriptive Guidance)](https://docs.aws.amazon.com/prescriptive-guidance/latest/patterns/generate-a-static-outbound-ip-address-using-a-lambda-function-amazon-vpc-and-a-serverless-architecture.html)
- [Powertools for AWS Lambda (.NET): idempotency](https://docs.powertools.aws.dev/lambda/dotnet/utilities/idempotency/)

## Eventing and data
- [SQS FIFO queues](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/FIFO-queues.html)
- [EventBridge](https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-what-is.html)
- [Kinesis Data Streams](https://docs.aws.amazon.com/streams/latest/dev/introduction.html)
- [Firehose record format conversion (JSON to Parquet)](https://docs.aws.amazon.com/firehose/latest/dev/record-format-conversion.html)
- [Athena partitioning](https://docs.aws.amazon.com/athena/latest/ug/partitions.html)

## State and time-series stores
- [DynamoDB quotas (item size)](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/ServiceQuotas.html)
- [DynamoDB condition expressions](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/Expressions.ConditionExpressions.html)
- [Amazon DocumentDB](https://docs.aws.amazon.com/documentdb/latest/developerguide/what-is.html)
- [Amazon ElastiCache](https://docs.aws.amazon.com/AmazonElastiCache/latest/dg/WhatIs.html)
- [Amazon Timestream for InfluxDB](https://docs.aws.amazon.com/timestream/latest/developerguide/timestream-for-influxdb.html)
- [QuestDB capacity planning (storage and filesystems)](https://questdb.com/docs/getting-started/capacity-planning/)

## Security, networking, DevOps, operations
- [ECS secrets from Secrets Manager](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/secrets-envvar-secrets-manager.html)
- [ECS task IAM role](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/task-iam-roles.html) and [task execution role](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/task_execution_IAM_role.html)
- [Secrets in Lambda (extension)](https://docs.aws.amazon.com/secretsmanager/latest/userguide/retrieving-secrets_lambda.html)
- [NAT gateways](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-nat-gateway.html) and [gateway endpoints](https://docs.aws.amazon.com/vpc/latest/privatelink/gateway-endpoints.html)
- [AWS CDK in C#](https://docs.aws.amazon.com/cdk/v2/guide/work-with-cdk-csharp.html) (.NET 8 or later) and [CDK testing](https://docs.aws.amazon.com/cdk/v2/guide/testing.html)
- [cdk-nag](https://github.com/cdklabs/cdk-nag)
- [GitHub Actions OIDC with AWS](https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/configuring-openid-connect-in-amazon-web-services)
- [CloudWatch Embedded Metric Format](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/CloudWatch_Embedded_Metric_Format.html)
- [AWS Well-Architected Framework](https://docs.aws.amazon.com/wellarchitected/latest/framework/welcome.html)
- [AWS pricing](https://aws.amazon.com/pricing/)

## Exchange and LEAN
- [Binance spot websocket streams](https://developers.binance.com/en/docs/products/spot/web-socket-streams) (connections last at most 24 hours). Binance pages may block automated fetches, so open them in a browser.
- [Binance spot testnet](https://developers.binance.com/docs/binance-spot-api-docs/testnet)
- [Lean.Brokerages.Binance (Apache-2.0)](https://github.com/QuantConnect/Lean.Brokerages.Binance)
- [QuantConnect.Indicators NuGet package](https://www.nuget.org/packages/QuantConnect.Indicators)
