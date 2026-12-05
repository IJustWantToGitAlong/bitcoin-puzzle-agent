# BTC Puzzle v2.0.1 client source and release-security review — 2026-12-05

## Scope and decision

Reviewed the public `ilkerccom/btcpuzzle-v2` source at release tag `v2.0.1`, its Windows release metadata, README, example configuration, and relevant client API/configuration/encryption modules. This is a source-level review, not a binary audit or a guarantee that the pool is trustworthy.

**Decision: do not install, register, or scan yet.** The client is a plausible free local candidate for Puzzle #71's solo pool, but the Windows archive's checksum/signature have not been independently verified in this review, the user's GPU is unknown, and pool account/fee conditions must be checked again immediately before any participation.

## Findings

### Release and platform

- Latest release inspected: `v2.0.1`, tag published 2026-12-04.
- Windows asset listed: `btcpuzzle-2.0.1-windows-x64.zip`, 2,606,844 bytes.
- GitHub release metadata advertises SHA-256 digest `aa0d7daa63a64ce69d25969897b02c2e3a8b1fbe3ca915d2c948d5e25e82d4af` for that asset.
- Release also publishes `SHA256SUMS.txt` and `SHA256SUMS.txt.minisig`; README publishes a minisign public key and instructs users to verify the signature first, then the archive checksum.
- The release assets were not downloaded or cryptographically verified here. GitHub's release metadata digest is not a substitute for verifying the signed checksum file.
- README and source state that range mode supports NVIDIA CUDA/OpenCL, AMD/Intel OpenCL, and CPU. The site Getting Started page has previously described an NVIDIA minimum, so this documentation discrepancy remains to be reconciled before onboarding.

### Network and credential handling

- Default API base is `https://btcpuzzle.info/api`.
- `Api::new` configures the HTTP client with redirects disabled. The source comment explicitly explains that this prevents a redirect from carrying the custom `UserToken` header to another origin.
- The miner token is sent in request headers to the configured API host. The configuration accepts a custom HTTPS API URL, so a user-supplied alternate URL could receive the token. For safe use, retain the default API URL; do not paste a token into an unknown host or support request.
- Plain HTTP is accepted only for localhost/loopback test pools by the configuration validator.
- The optional webhook (`api_share_url`) and Telegram notification settings are blank in `pool.conf.example`. Do not configure them: a webhook or Telegram path expands the number of systems receiving result data.
- Keep the default `save_key=false`. If enabled, the client uploads the already RSA-encrypted found key to the pool account.
- Do not enable any option that sends an unencrypted private key to a webhook, Telegram, or third party.

### Local key protection

- The source implements RSA-OAEP with SHA-1 for compatibility with v1.
- The client warns for RSA keys under 2048 bits and recommends 4096 bits.
- A public key can be configured so found keys are encrypted on the worker before display, saving, or transmission. The matching private key must remain under the user's exclusive control and be backed up safely.
- README states that if encryption fails later, the plaintext key is written only to the local winner file, not displayed or sent. This means local disk protection and backups still matter.
- The v1 README's sample RSA key is known to have a publicly published private half; v2 explicitly warns against using it.

### Puzzle #71 economics and pool behavior

- The pool's public Puzzle #71 page currently labels it Active Solo. Its FAQ/terms say the solo worker that finds the key receives the full reward, unlike the separate shared pool.
- Current live homepage snapshot: 1.067799% of 33,554,432 ranges scanned; 139.2 billion keys/second aggregate pool speed; 61 workers active in the last hour; one range is 35.18 trillion keys. These are pool-reported, time-varying dashboard metrics, not independently audited coverage.
- The pool FAQ describes six extra proof-of-work addresses being supplied within each assigned range and hashed proof data being returned to the server. Participation therefore entails running the pool's range/proof protocol, not merely a local offline benchmark.
- The pool can change fee rules. Recheck the current FAQ and terms before registration or scanning; do not accept an entry fee, subscription, cloud rental, or any charge.

## Guardrails for this project

1. No AWS, paid IBM Quantum, paid cloud/GPU rental, or paid API.
2. No pool account, miner token, client installation, configuration, or Puzzle #71 range request until the user explicitly approves the next step.
3. Before any client use, verify the official release signature and archive checksum on the actual Windows file; if verification fails or cannot be completed, do not run it.
4. First run only non-network commands such as `--version`, `devices`, `selftest`, and a short local benchmark after signature verification. Do not provide a miner token for those checks.
5. If later approved for pool participation, use only the default HTTPS API, a fresh 4096-bit RSA keypair stored locally, no webhook, no Telegram, and `save_key=false`; first validate encryption and result handling on test puzzle 38.
6. Do not request or scan Puzzle #71 until the user explicitly approves after seeing hardware, speed, fee, and security results.
7. No claim that this pool or client makes finding the key likely. The full 71-bit interval remains overwhelmingly large; pool metrics do not imply an individual probability beyond the number of ranges actually completed.

## Sources inspected

- Client source: https://github.com/ilkerccom/btcpuzzle-v2
- Release v2.0.1: https://github.com/ilkerccom/btcpuzzle-v2/releases/tag/v2.0.1
- API implementation: `crates/client/src/api.rs`
- Configuration: `crates/client/src/config.rs`
- RSA encryption: `crates/client/src/crypto.rs`
- Example configuration: `pool.conf.example`
- Pool announcement: https://btcpuzzle.info/announcements/btc-puzzle-v2-released-the-new-client-is-now-available
- Pool FAQ: https://btcpuzzle.info/faq
- Live Puzzle #71 dashboard: https://btcpuzzle.info/puzzles/71

## Limitations

No client binary was executed; no release asset signature or checksum was verified; no pool account was created; no token was generated or shared; no network range was requested; no key scan was started. No Puzzle #71 key or shortcut was found.
