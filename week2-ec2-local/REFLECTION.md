# Lab 1 Reflection — Why local EC2 disk storage fails

SnapCloud v0.1 stores uploads in `/tmp/uploads` on the EC2 instance itself.

1. **Ephemeral on restart/termination** — `/tmp` is cleared when the instance
   stops, and terminating the instance destroys its EBS root volume, so every
   uploaded photo disappears. A lab demo "works" until the instance is recycled.
2. **Does not scale horizontally** — with two EC2 instances behind a load
   balancer, an upload landing on instance A is invisible to instance B
   (no shared filesystem).
3. **No durability guarantees** — local disk has no versioning, replication,
   or 11-nines durability story like Amazon S3 (99.999999999%).

**Fix (Lab 2):** store objects in Amazon S3 via `boto3` with an IAM instance
profile (no hardcoded keys). Objects survive instance termination and are
accessible from any instance — proven by terminating EC2 #1 and launching
EC2 #2 against the same bucket.
