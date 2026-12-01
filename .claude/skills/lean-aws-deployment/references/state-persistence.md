# Persisting live state: ObjectStore, DocumentDB, ElastiCache, S3, DynamoDB

## First principle: what "open positions" means in production
The exchange holds the authoritative balances, positions and open orders. LEAN's live setup loads them from the brokerage at startup:
- cash via `brokerage.GetCashBalance()` (`Engine/Setup/BrokerageSetupHandler.cs:379`)
- holdings via `GetAccountHoldings()` (`Engine/Setup/BrokerageSetupHandler.cs:424`)
- open orders via `GetOpenOrders()` (`Engine/Setup/BrokerageSetupHandler.cs:492`)

The interface methods are on `IBrokerage` (`Common/Interfaces/IBrokerage.cs:100`).

So you don't need an external store just to remember positions. Persist what the exchange can't tell you:
- strategy state (entry reasons, trailing-stop levels, cooldowns, indicator warm-up snapshots)
- the order journal and client-order-ID map
- risk counters (daily loss, trade counts)
- an audit trail

On restart: load the snapshot, reconcile it against the exchange, log and alert on any differences, and only then resume.

## How LEAN's ObjectStore works (verified)
- **Algorithm access:** algorithms use `QCAlgorithm.ObjectStore` (`Algorithm/QCAlgorithm.cs:766`), a wrapper (`Common/Storage/ObjectStore.cs:40`) over `IObjectStore` (`Common/Interfaces/IObjectStore.cs:27`).
- **Interface members:** `Initialize` (`:52`), `ContainsKey` (`:59`), `ReadBytes` (`:66`), `SaveBytes` (`:74`), `Delete` (`:81`), `GetFilePath` (`:88`), `Keys` (`:93`), `Clear` (`:98`).
- **Engine selection:** the engine picks the implementation from the `object-store` config key (`Launcher/config.json:43`, read at `Engine/LeanEngineAlgorithmHandlers.cs:243`) through Composer (`:256`).
- **Default implementation:** the default `LocalObjectStore` uses `object-store-root` (`Engine/Storage/LocalObjectStore.cs:75`).
  - It keeps data in memory and persists dirty keys on a timer (`Engine/Storage/LocalObjectStore.cs:163-165`). The interval comes from `Controls.PersistenceIntervalSeconds`, default 5 (`Common/Packets/Controls.cs:153`).
  - The overridable hook is `PersistData()` (`Engine/Storage/LocalObjectStore.cs:597`).
- **Durability caveat:** a crash can lose up to one persistence interval of writes. For critical journal records, write synchronously to your durable store from the algorithm or a service; don't rely only on the ObjectStore timer.

## Implementation options
| Option | How | Pros | Cons |
|---|---|---|---|
| **S3-backed store** (subclass `LocalObjectStore`) | Override `PersistData()` to upload dirty keys to S3, and load from S3 at `Initialize` | Least code; keeps LEAN semantics and local caching | Periodic, not transactional; S3 isn't a low-latency KV store |
| **DynamoDB store** (implement `IObjectStore`) | Key = `{strategy}/{key}`, value as binary; conditional writes for leases and idempotency | Serverless, durable, conditional writes, PITR backups, simple IAM | 400 KB item size limit; larger blobs go to S3 with a pointer |
| **DocumentDB store** | Collection per strategy, document per key | Rich queries and indexes over JSON state; MongoDB-compatible API | Always-on cluster cost; VPC-only access; more ops; not needed for plain KV |
| **ElastiCache (Valkey/Redis OSS)** | Key-value plus optional pub/sub | Very low latency, shared across services | A cache, not a system of record; pair with a durable store |

**Recommendation for one bot:** keep the order journal and idempotency keys in DynamoDB, and snapshots in DynamoDB or S3. Add ElastiCache only when several services need sub-millisecond shared reads. Choose DocumentDB when you need ad-hoc document queries across many strategies or tenants.

## Custom ObjectStore recipe
1. **Create the class library:** `MyCompany.Lean.Storage` referencing `QuantConnect.Common` and `QuantConnect.Lean.Engine`, plus `AWSSDK.S3` or `AWSSDK.DynamoDBv2`.
2. **Implement the store:**
   - Either `class S3ObjectStore : LocalObjectStore` (override `Initialize` to hydrate, and `PersistData` to upload),
   - or a full `IObjectStore` implementation. Copy `LocalObjectStore` for its semantics: key normalization, storage limits, and the error event.
3. **Authenticate:** use the ECS task role credentials. The AWS SDK default credential chain picks them up; never use access keys.
4. **Wire it in:**
   - Set `"object-store": "MyCompany.Lean.Storage.S3ObjectStore"`.
   - Put the DLL in `composer-dll-directory`.
   - Add the bucket and table names to the rendered config.
5. **Test:**
   - Unit-test against LocalStack or DynamoDB Local.
   - Run an ObjectStore regression algorithm such as `Algorithm.CSharp/CustomDataObjectStoreRegressionAlgorithm.cs`.
   - Run a kill-and-restart test.

Use `lean-extensibility` for the full wiring details and the existing tests to mirror.
