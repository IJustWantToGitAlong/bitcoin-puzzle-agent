# BitGo 100 BTC discussion: public address analysis

## Scope and source

This note analyzes only the public Bitcoin address quoted in the Reddit discussion:
`bc1qg4jcyumevszta3rs869v9jrf6rz9z360svp03jsl5xcryfd7xqvs4hurnq`.

The local validator implements Bech32 decoding and derives the corresponding
SegWit output script. It does not connect to BitGo systems, attempt wallet
access, search for keys, guess scripts, or construct transactions.

## Confirmed by address encoding

The address is a Bitcoin mainnet Bech32 witness-v0 address with a 32-byte
witness program. That is the P2WSH address form. Its output script is
`OP_0 PUSH32 <32-byte witness program>`.

P2WSH means the output commits to a witness script by SHA-256. The address does
not disclose that script. Until a valid spend reveals it, the address alone
cannot establish the script's contents, signature threshold, key holders,
custody architecture, or challenge rules.

## Important correction to overconfident descriptions

Calling this particular output "multisig" based only on its address would be
an unsupported inference. P2WSH is compatible with multisig scripts, but also
with many other scripts. A multisig claim needs the actual witness script or
authoritative documentation specific to this output.

## Next safe research steps

1. Verify the address and any matching outputs using independent public-chain
   explorers or a locally operated Bitcoin node.
2. Record transaction IDs, output indexes, values, and confirmation heights
   as public chain facts, with timestamps and source URLs.
3. Search primary-source statements for challenge rules and scope.
4. Keep all technical work to public-chain data, published specifications,
   and systems for which explicit authorization exists.

## Non-goals

No credential theft, phishing, social engineering, intrusion, malware, bypass
of access controls, or attacks on BitGo infrastructure. The Reddit post alone
is not treated as a scoped security-testing authorization.
