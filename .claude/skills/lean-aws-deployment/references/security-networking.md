# Security, secrets, IAM and networking

## Binance API keys
- **Permissions and IP allowlist:** enable only the permissions the bot needs, such as reading and spot/margin/futures trading. **Never enable withdrawals.** Turn on "restrict access to trusted IPs" and allowlist the NAT gateway's Elastic IP(s).
- **Separate keys per environment and strategy:** for example a testnet key, a staging key with tiny capital, and a prod key. Use Binance sub-accounts to limit the blast radius.
- **Rotation:** Binance has no AWS-native rotation. Run a manual or semi-automated runbook: create a new key on Binance, update the secret, force a new ECS deployment, verify the bot, then delete the old key.

## Secrets Manager
- **Storage:** store one JSON secret per environment/account, such as `{ "apiKey": "...", "apiSecret": "..." }`, encrypted with a customer-managed KMS key.
- **Injection into ECS:** use the task definition `secrets` (`valueFrom` with a JSON key).
  - Injected values are fixed when the task starts. After a rotation you need a new deployment.
  - Environment variables are visible to the processes in the container and to debugging tools. Never log them.
- **Lambda:** cache the secret with the Parameters and Secrets Lambda Extension or an SDK cache.
- **IAM:**
  - The **task execution role** needs `secretsmanager:GetSecretValue` on the specific secret ARN, plus `kms:Decrypt` on its key.
  - The **task role** (what the app uses) gets only the S3 prefixes, DynamoDB tables and Kinesis streams it actually needs.

## IAM
- Make roles specific to each service and environment, and scope resource ARNs. Avoid `*` actions.
- Use permission boundaries or SCPs in multi-account setups.
- CI/CD authenticates with GitHub Actions OIDC, using a deploy role per environment. Never store long-lived access keys in CI.
- Turn on CloudTrail for the whole organization, and alarm on secret reads from unexpected principals.

## Network
- **Topology:** use a VPC with private subnets for bots, databases and capture, and public subnets only for NAT gateways.
- **Fixed egress:** a NAT gateway with an Elastic IP gives Binance a fixed source IP to allowlist.
  - One NAT gateway per AZ improves availability, but every NAT gateway adds hourly and data-processing charges.
  - Because a single live task runs in one AZ at a time, a single NAT gateway is a valid cost trade-off for a POC. Allowlist every EIP you might use.
- **VPC endpoints:** use them for S3 and DynamoDB (gateway endpoints) and for ECR, CloudWatch Logs, Secrets Manager and Kinesis (interface endpoints). This keeps AWS traffic off the NAT gateway and reduces NAT data-processing charges. Interface endpoints have their own hourly cost.
- **Security groups:** no inbound access to the bot at all. Use ECS Exec or SSM Session Manager for debugging. Restrict database security groups to their client security groups.

## Data protection
- **S3:** Block Public Access, enforce TLS, and use SSE-KMS (or SSE-S3) encryption. Turn on versioning for state and journal buckets, and Object Lock where needed for audits.
- **Databases:** turn on encryption at rest and automated backups.
- **Logs:** never write keys, signatures or full order payloads that contain secrets to them.
