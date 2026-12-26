# BitGo 100 BTC challenge — public-source refresh — 2026-12-26

## Target and scope
Challenge address: `bc1qg4jcyumevszta3rs869v9jrf6rz9z360svp03jsl5xcryfd7xqvs4hurnq`.

This track is separate from Bitcoin Puzzle #71. Research is limited to public blockchain data, public statements, Bitcoin documentation, and reproducible local tests. No BitGo systems, credentials, signers, or access controls are in scope. No formal rules or safe-harbor authorization have been established in the material reviewed.

## Fresh official BitGo roadmap (published 2026-12-21)
BitGo's official technical-insights article states:
- More than 87% of bitcoin in BitGo custodial wallets is held at addresses whose public keys remain unexposed; BitGo targets 100% coverage in Q1 2027.
- BitGo reports more than 115,000 BTC migrated with BiT Global on 2026-12-12 to addresses whose public keys had not been revealed on-chain.
- Automated bitcoin exposure remediation is planned for Q1 2027.
- Lattice-based and hash-based post-quantum MPC signing are targeted for production readiness across HSMs and SDK by the end of Q2 2027.
- BitGo describes Bitcoin Bunker Mode as research into protection beyond public-key-exposure mitigation.

Official source: https://bitgo.com/technical-insights/bitgo-quantum-readiness-roadmap/ (published 2026-12-21; accessed 2026-12-26).
Related official roadmap: https://bitgo.com/en-eu/quantum-roadmap/ (updated 2026-12-21).

These are BitGo's company statements and targets. They are not evidence of the exact policy, signers, or witnessScript of the specific challenge output.

## Challenge-address freshness check
- TFTC's article, dated 2026-12-10, states that the challenge wallet held 100.00022376 BTC as of that date and says no funds had moved by that snapshot.
  Source: https://www.tftc.io/bitgo-ceo-100-btc-bounty-anthropic-challenge
- The live status page was opened on 2026-12-26, but the rendered balance, USD value, withdrawals, and last-checked fields were all dashes. It therefore supplied no current numerical balance or verified no-spend result through this retrieval.
  Source: https://hasthebitcoinmoved.com/
- Search also surfaced a secondary report describing the wallet as untouched, but no current raw UTXO or transaction JSON was retrieved from an independent explorer/API in this run.
- Accordingly, current balance, current UTXO set, and current no-spend status remain unverified as of 2026-12-26. Do not carry forward the 2026-12-10 balance as today's confirmed value.

## What is and is not established
- Prior repository decoding records the address as Bitcoin mainnet Bech32 witness version 0 with a 32-byte witness program (P2WSH), scriptPubKey `002045658273796404bec4703e8ac2c869d0c451474f8302f8ca1fa1b03225be3019`.
- A P2WSH address commits to a SHA256 witnessScript hash; the address alone does not reveal the witnessScript, signer identities, or threshold.
- TFTC describes the custody setup as 2-of-3 multisig. That is secondary-source reporting and is not independently established for this exact output from the address alone.
- The public invitation is not a formal authorization to access BitGo systems or other people's infrastructure. No exploit, key-recovery, credential, or access-control testing was performed.

## Next evidence needed
1. Obtain raw address stats, UTXOs, funding transaction(s), and complete transaction history from an accessible public Bitcoin explorer/API; preserve raw response, retrieval time, and chain tip.
2. Independently reconcile the reported 100 BTC funding and any later spends.
3. Keep BitGo roadmap claims separate from facts about this specific P2WSH output.
4. Do not attempt key recovery, 256-bit enumeration, BitGo system access, or signing-infrastructure access.
