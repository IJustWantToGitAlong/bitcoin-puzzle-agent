# Casascius Bitcoin Address Utility: upstream source and chronology lock

**Reviewed:** 2026-12-05  
**Upstream:** https://github.com/casascius/Bitcoin-Address-Utility  
**Pinned source snapshot:** upstream commit `e493d51e4a1da7536fc8e8aea38eeaee38abf4cb` (2013-02-02)  
**Purpose:** verify the exact upstream generator formulas and their historical availability from primary repository objects. This is a source-provenance audit, not a Puzzle #71 linkage claim or a passphrase search.

## Primary-source objects

| Object | Pinned upstream blob | What it establishes |
|---|---|---|
| [Forms/Walletgen.cs](https://github.com/casascius/Bitcoin-Address-Utility/blob/e493d51e4a1da7536fc8e8aea38eeaee38abf4cb/Forms/Walletgen.cs) | `046c37f2a96c900f09856b3872c0f5a92703d7b2` | 1-based sequence loop, C1/C2 formulas, SHA256 call, UI default and alternate-formula toggle |
| [Model/Bitcoin.cs](https://github.com/casascius/Bitcoin-Address-Utility/blob/e493d51e4a1da7536fc8e8aea38eeaee38abf4cb/Model/Bitcoin.cs) | `115ccc3c8b0462d8b837445864189b7c0a2a4786` | String hashing uses UTF-8 without BOM before SHA256 |
| [Model/KeyPair.cs](https://github.com/casascius/Bitcoin-Address-Utility/blob/e493d51e4a1da7536fc8e8aea38eeaee38abf4cb/Model/KeyPair.cs) | `c05fdc76b509f17fa360f0608a78a682d92fcdb4` | Byte-array constructor defaults `compressed=false`; compressed and uncompressed public-key serialization differ |

The pinned Walletgen source performs:

```text
for i = 1..count:
    C1 input = UTF8(passphrase || decimal(i))
    C2 input = UTF8(decimal(i) || "/" || passphrase || "/" || decimal(i) || "/BITCOIN")
    private_scalar_bytes = SHA256(input)
    KeyPair(private_scalar_bytes)
```

The C# implementation calls `Util.ComputeSha256(string)`; the pinned `Model/Bitcoin.cs` implementation explicitly uses `new UTF8Encoding(false)`. The Walletgen code passes the 32-byte digest to `new KeyPair(privatekey)`. In the pinned KeyPair source, that constructor's default argument is `compressed=false`. Thus the BAU-generated address from that code path is uncompressed by default. The scalar bytes can still be imported and reserialized compressed by a separate tool, but that extra step is not part of this Walletgen path.

## Historical availability from upstream commit history

The GitHub commits API for `Walletgen.cs` returned this chronology:

| Upstream commit | Author date (UTC) | Verified source change |
|---|---:|---|
| [`591eb235372e8b3bf331aebb8342c6d8838f6ffb`](https://github.com/casascius/Bitcoin-Address-Utility/commit/591eb235372e8b3bf331aebb8342c6d8838f6ffb) | 2011-08-03 22:27:58 | Initial GitHub source; only C2 expression in the fixed 1–10 loop |
| [`572ec93bf925408e60d3346314607fc43747c475`](https://github.com/casascius/Bitcoin-Address-Utility/commit/572ec93bf925408e60d3346314607fc43747c475) | 2011-09-09 17:22:23 | Adds C1 as a selectable formula; C2 remains the default (`GenerationFormula = 0`) |
| [`8b09119362ed3e891cf216e3a1ea8b3741c0b560`](https://github.com/casascius/Bitcoin-Address-Utility/commit/8b09119362ed3e891cf216e3a1ea8b3741c0b560) | 2012-11-07 15:39:43 | Changes default to C1 (`GenerationFormula = 1`); C2 remains available by the formula-label double-click |
| [`e493d51e4a1da7536fc8e8aea38eeaee38abf4cb`](https://github.com/casascius/Bitcoin-Address-Utility/commit/e493d51e4a1da7536fc8e8aea38eeaee38abf4cb) | 2013-02-02 06:30:48 | Pinned post-reorganization source snapshot; both formulas remain present |

The three historical source versions were fetched directly at their commit refs. Their Git blob IDs were:
- 2011-08-03 `Walletgen.cs`: `6aa11aa224183034249d3b7998ea755946147b9e`
- 2011-09-09 `Walletgen.cs`: `f5f640fbbdf3baa6d001a6b2acf9c1a59654e0ba`
- 2012-11-07 `Walletgen.cs`: `6dfb5806053e87a04b16297b34d780306fc72735`

The creator's 2013 announcement independently says the source was on GitHub and the downloadable binary package included its source: https://casascius.wordpress.com/2013/01/26/bitcoin-address-utility/

## What this does and does not establish

**Established:** BAU was a real, pre-2015 deterministic consecutive-key generator; its exact C1/C2 input strings, 1-based index convention, UTF-8 encoding and SHA256 operation are directly visible in upstream source. The default formula changed over time, so a generic claim that “BAU was used” is not enough to choose C1 or C2. The default public-key serialization in this code path is uncompressed.

**Not established:** no evidence links Casascius, this software, a BAU wallet export, its passphrase, or either formula to Puzzle #71's creator or funding. No mask (T) from the raw BAU scalar to the puzzle's compressed-address scalar is identified. This source audit does not explain the puzzle's compressed outputs by itself.

## Research decision

- Keep C1 and C2 as historically real, exactly specified hypotheses, not as likely creator choices.
- Preserve the distinction between raw scalar generation and the later puzzle mask/serialization pipeline.
- Do not enumerate passphrases or run a seed scan based on this source match alone.
- Reopen only if a contemporaneous creator-linked artifact, wallet export, passphrase evidence, mask script, or funding-address linkage appears.

## Reproduction / verification

The source files were retrieved through GitHub's public repository API at the pinned refs above. Historical formula presence/defaults were checked by reading each commit's `Walletgen.cs`; source blob IDs are recorded above. No runtime key search, transaction broadcast, paid compute, or private-key recovery was performed.
