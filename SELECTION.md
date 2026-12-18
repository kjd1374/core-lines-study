# Selection frozen before measurement

[Original plan](https://github.com/kjd1374/core-lines-study/blob/ba5aaf6ef886cac9da1a88649b42e80fc5a724ca/PLAN.md) · [Exact decisions, pins, dates, document hashes and directory links](selection.json) · [Interleaved hits](discovery/order.json)

On 18 December 2026 I froze eligibility at 03:00 UTC and published the plan before discovery. This log fixes A1 Aleo, D1 Bitcoin, A2 BNB Smart Chain, C2 Chia for measurement against Atto. No implementation line counts were used or produced at this stage. The same maintenance window applies throughout, from 2025-12-18T03:00:00Z to 2026-12-18T03:00:00Z inclusive.

## Discovery

| Source | Request began (UTC) | Returned (UTC) | Index matches¹ | Retained |
| --- | --- | --- | ---: | ---: |
| [A](discovery/A.json) | 2026-12-18T03:02:17.273Z | 2026-12-18T03:02:18.100Z | 945 | 8 |
| [B](discovery/B.json) | 2026-12-18T03:02:18.105Z | 2026-12-18T03:02:18.838Z | 7661 | 8 |
| [C](discovery/C.json) | 2026-12-18T03:02:18.842Z | 2026-12-18T03:02:19.629Z | 1880 | 8 |
| [D](discovery/D.json) | 2026-12-18T03:02:19.631Z | 2026-12-18T03:02:20.302Z | 675 | 12 |

¹ GitHub search totals, or active positive-ranked coins in the directory. All three GitHub responses were complete at the requested depth. All 24 search positions contain the literal phrases when lowercasing the pinned README text and collapsing whitespace. No alternate queries, replacements or failed discovery requests. Directory input order among [qualifying IDs and ranks](discovery/D-ranked-input.json) is preserved. The JSON records contain response fingerprints and the selected fields, not full API dumps. The live indexes can change.

The three README searches targeted small implementations. They also found educational material and resource lists. Sorting by stars and adding a high-rank directory favors prominent projects. Neither the terms nor prominence imply small size. A directory asset is a lead only. I checked network identity separately. A catalogue never promotes the projects it lists into the sample.

## All 36 positions

There were 12 distinct eligible networks. The first 4 qualify for measurement and the remaining 8 are reserves. Duplicates retain their original positions. The table stays in the exact frozen order. Details below include the maintenance and build/run evidence for every eligible implementation.

| # | Slot | Matched project or directory entry | Decision | Reason and evidence |
| ---: | --- | --- | --- | --- |
| 1 | A1 | [aleo-labs-protocol/snarkOS](https://github.com/aleo-labs-protocol/snarkOS/commit/25b224eee64f7c569223a4b577ae5d30e0b4b77f) (4527 stars) | **select** | Aleo · [aleo-labs-protocol/snarkOS@25b224eee64f](https://github.com/aleo-labs-protocol/snarkOS/commit/25b224eee64f7c569223a4b577ae5d30e0b4b77f) |
| 2 | B1 | [VoltAgent/claude-code-skills](https://github.com/VoltAgent/claude-code-skills/commit/5bf3e6921d9067e6245488203f15d9c342c04844) (38191 stars) | **exclude** | Curated agent skills repository. No specific production ledger. [project](https://github.com/VoltAgent/claude-code-skills/blob/5bf3e6921d9067e6245488203f15d9c342c04844/README.md#L34-L38) |
| 3 | C1 | [VoltAgent/claude-code-skills](https://github.com/VoltAgent/claude-code-skills/commit/5bf3e6921d9067e6245488203f15d9c342c04844) (38191 stars) | **duplicate** | Same skills catalogue as B1. [project](https://github.com/VoltAgent/claude-code-skills/blob/5bf3e6921d9067e6245488203f15d9c342c04844/README.md#L34-L38) |
| 4 | D1 | [Bitcoin](https://api.coinpaprika.com/v1/coins/btc-bitcoin) (rank 1) | **select** | Bitcoin · [bitcoin/bitcoin@8889a69ded31](https://github.com/bitcoin/bitcoin/commit/8889a69ded31f973111e9d02d9ea7b47f825f05b) |
| 5 | A2 | [bnb-chain/bsc](https://github.com/bnb-chain/bsc/commit/51bc0a1158d93e30c02113d188dab676c4dd1c7f) (3328 stars) | **select** | BNB Smart Chain · [bnb-chain/bsc@51bc0a1158d9](https://github.com/bnb-chain/bsc/commit/51bc0a1158d93e30c02113d188dab676c4dd1c7f) |
| 6 | B2 | [smartcontractkit/full-blockchain-solidity-course-js](https://github.com/smartcontractkit/full-blockchain-solidity-course-js/commit/3e1b1d8bc558df64d19fd31ac363089a2e5d69ff) (14044 stars) | **exclude** | Development course with examples. [project](https://github.com/smartcontractkit/full-blockchain-solidity-course-js/blob/3e1b1d8bc558df64d19fd31ac363089a2e5d69ff/README.md#L7-L10) |
| 7 | C2 | [Chia-Network/chia-blockchain](https://github.com/Chia-Network/chia-blockchain/commit/16fe07f9170eca3f93e40ce1fadbb144080016bb) (10795 stars) | **select** | Chia · [Chia-Network/chia-blockchain@16fe07f9170e](https://github.com/Chia-Network/chia-blockchain/commit/16fe07f9170eca3f93e40ce1fadbb144080016bb) |
| 8 | D2 | [Ethereum](https://api.coinpaprika.com/v1/coins/eth-ethereum) (rank 2) | **reserve** | Ethereum · [ethereum/go-ethereum@34a164e3c581](https://github.com/ethereum/go-ethereum/commit/34a164e3c5812f4f10ceb58367eb949a5eb5ee42) + [sigp/lighthouse@57c2abc13078](https://github.com/sigp/lighthouse/commit/57c2abc13078bf949e4d19df6178a644b064c32c) |
| 9 | A3 | [karpathy/cryptos](https://github.com/karpathy/cryptos/commit/e59d4ca9a77da7459e0e792e9a3a82882c41a11d) (1947 stars) | **duplicate** | Educational Bitcoin implementation. The network was already represented by D1. [purpose](https://github.com/karpathy/cryptos/blob/e59d4ca9a77da7459e0e792e9a3a82882c41a11d/README.md#L1-L6) |
| 10 | B3 | [OffcierCia/DeFi-Developer-Road-Map](https://github.com/OffcierCia/DeFi-Developer-Road-Map/commit/90d3fa4807f02bd3280c3049b7fee9231ea15192) (10910 stars) | **exclude** | Learning and research links spanning many projects. [project](https://github.com/OffcierCia/DeFi-Developer-Road-Map/blob/90d3fa4807f02bd3280c3049b7fee9231ea15192/README.md#L1-L4) |
| 11 | C3 | [yjjnls/awesome-blockchain](https://github.com/yjjnls/awesome-blockchain/commit/2f2831c418543707811974a3a601f4336845ecb0) (3650 stars) | **exclude** | Index of blockchain projects. [project](https://github.com/yjjnls/awesome-blockchain/blob/2f2831c418543707811974a3a601f4336845ecb0/README.md#L1-L6) |
| 12 | D3 | [BNB](https://api.coinpaprika.com/v1/coins/bnb-binance-coin) (rank 5) | **duplicate** | The BNB entry links the BSC explorer. Its network is already represented by A2. No additional chain inferred from the asset name. [BSC](https://docs.bnbchain.org/bnb-smart-chain/overview/) |
| 13 | A4 | [igorbarinov/awesome-bitcoin](https://github.com/igorbarinov/awesome-bitcoin/commit/ea40972a8f15f4e4e63242131bc182c705a30cbf) (1358 stars) | **exclude** | Service and tool list for Bitcoin developers. Lists do not nominate the network. [project](https://github.com/igorbarinov/awesome-bitcoin/blob/ea40972a8f15f4e4e63242131bc182c705a30cbf/README.md#L1-L5) |
| 14 | B4 | [bkrem/awesome-solidity](https://github.com/bkrem/awesome-solidity/commit/06adc6d381efa7d72a5c348b29a97a5d4bccd11a) (7078 stars) | **exclude** | Solidity resources. [project](https://github.com/bkrem/awesome-solidity/blob/06adc6d381efa7d72a5c348b29a97a5d4bccd11a/README.md#L17-L21) |
| 15 | C4 | [jim-schwoebel/awesome_ai_agents](https://github.com/jim-schwoebel/awesome_ai_agents/commit/51b1a7ebc7ad9bfa91632ef77a315faca0bb8356) (2036 stars) | **exclude** | Agent and tooling directory. [project](https://github.com/jim-schwoebel/awesome_ai_agents/blob/51b1a7ebc7ad9bfa91632ef77a315faca0bb8356/README.md#L1-L14) |
| 16 | D4 | [XRP](https://api.coinpaprika.com/v1/coins/xrp-xrp) (rank 6) | **reserve** | XRP Ledger · [XRPLF/xrpld@15e64a5aa610](https://github.com/XRPLF/xrpld/commit/15e64a5aa610029d2f2f8729b51776521411ba47) |
| 17 | A5 | [moonbeam-foundation/moonbeam](https://github.com/moonbeam-foundation/moonbeam/commit/04c8feef1486c10d7aa5b7a613e4a56925cbd495) (931 stars) | **exclude** | The matched node implements a Polkadot parachain. No qualifying standalone L1 in this path. [architecture](https://github.com/moonbeam-foundation/moonbeam/blob/04c8feef1486c10d7aa5b7a613e4a56925cbd495/README.md#L5-L10) · [parachain model](https://docs.polkadot.com/reference/parachains/) |
| 18 | B5 | [x402-foundation/x402](https://github.com/x402-foundation/x402/commit/b2028c6ab75149c8baaf6bcb9195bbd74452bcdf) (6873 stars) | **exclude** | Cross-network payment standard. No standalone ledger. [project](https://github.com/x402-foundation/x402/blob/b2028c6ab75149c8baaf6bcb9195bbd74452bcdf/README.md#L4-L8) |
| 19 | C5 | [karpathy/cryptos](https://github.com/karpathy/cryptos/commit/e59d4ca9a77da7459e0e792e9a3a82882c41a11d) (1947 stars) | **duplicate** | Same teaching project as A3. Bitcoin is represented by D1. [purpose](https://github.com/karpathy/cryptos/blob/e59d4ca9a77da7459e0e792e9a3a82882c41a11d/README.md#L1-L6) |
| 20 | D5 | [Solana](https://api.coinpaprika.com/v1/coins/sol-solana) (rank 7) | **reserve** | Solana · [anza-xyz/agave@65fb3f0baccb](https://github.com/anza-xyz/agave/commit/65fb3f0baccb6f4b8791b6c798b3fbfc9ffc4648) |
| 21 | A6 | [celo-org/celo-blockchain](https://github.com/celo-org/celo-blockchain/commit/b1b88599dae455ccc08a1084acea6ccdcb817612) (628 stars) | **exclude** | The old client is in maintenance mode. The current network is an Ethereum L2. [legacy client](https://github.com/celo-org/celo-blockchain/blob/b1b88599dae455ccc08a1084acea6ccdcb817612/README.md#L1-L7) · [network](https://docs.celo.org/) |
| 22 | B6 | [ethereum-optimism/optimism](https://github.com/ethereum-optimism/optimism/commit/107f14f685e73365880828d383bc8918b7d004ce) (6495 stars) | **exclude** | Rollup implementation that submits L2 batches and outputs to L1. [components](https://github.com/ethereum-optimism/optimism/blob/107f14f685e73365880828d383bc8918b7d004ce/README.md#L71-L84) |
| 23 | C6 | [frankiefab100/Blockchain-Development-Resources](https://github.com/frankiefab100/Blockchain-Development-Resources/commit/cfcee9a3d180cb80d7b1e1ddedf21d610ad22803) (1574 stars) | **exclude** | Curated training material. [project](https://github.com/frankiefab100/Blockchain-Development-Resources/blob/cfcee9a3d180cb80d7b1e1ddedf21d610ad22803/README.md#L5-L9) |
| 24 | D6 | [TRON](https://api.coinpaprika.com/v1/coins/trx-tron) (rank 8) | **reserve** | TRON · [tronprotocol/java-tron@71654e1700b5](https://github.com/tronprotocol/java-tron/commit/71654e1700b56712815d922e781538d18a648953) |
| 25 | A7 | [lukasmasuch/best-of-crypto](https://github.com/lukasmasuch/best-of-crypto/commit/902ffb5e8667ec279c6d4480bddef9e97b614e36) (552 stars) | **exclude** | Ranked catalogue of software. [project](https://github.com/lukasmasuch/best-of-crypto/blob/902ffb5e8667ec279c6d4480bddef9e97b614e36/README.md#L18-L23) |
| 26 | B7 | [Cyfrin/foundry-full-course-cu](https://github.com/Cyfrin/foundry-full-course-cu/commit/b92616c4212d40cacfeeff4ea0f30501cafad094) (5894 stars) | **exclude** | Foundry course. [project](https://github.com/Cyfrin/foundry-full-course-cu/blob/b92616c4212d40cacfeeff4ea0f30501cafad094/README.md#L678-L697) |
| 27 | C7 | [dcbuild3r/blockchain-development-guide](https://github.com/dcbuild3r/blockchain-development-guide/commit/5746fbc8d3b0fee2b065c9228fa99201209c2c2c) (1339 stars) | **exclude** | Development guide with an explicit maintenance disclaimer. [project](https://github.com/dcbuild3r/blockchain-development-guide/blob/5746fbc8d3b0fee2b065c9228fa99201209c2c2c/README.md#L1-L4) |
| 28 | D7 | [Hyperliquid](https://api.coinpaprika.com/v1/coins/hype-hyperliquid) (rank 9) | **exclude** | Insufficient open-source build evidence. The documented route downloads a mainnet binary. The published repository contains operations files and pruning scripts. No buildable production node is evident here. This does not establish that no source exists elsewhere. [binary instructions](https://github.com/hyperliquid-dex/node/blob/405cc08b17a727ee51b0f9128918955a84439915/README.md#L28-L46) · [pinned tree](https://github.com/hyperliquid-dex/node/tree/405cc08b17a727ee51b0f9128918955a84439915) |
| 29 | A8 | [web3privacy/web3privacy](https://github.com/web3privacy/web3privacy/commit/6b7f8b98b7d0966f11b4ee6891ddc00c15fe1f19) (515 stars) | **exclude** | Database and dashboard indexing privacy projects. [project](https://github.com/web3privacy/web3privacy/blob/6b7f8b98b7d0966f11b4ee6891ddc00c15fe1f19/README.md#L1-L6) |
| 30 | B8 | [yjjnls/awesome-blockchain](https://github.com/yjjnls/awesome-blockchain/commit/2f2831c418543707811974a3a601f4336845ecb0) (3650 stars) | **duplicate** | Same blockchain index as C3. [index](https://github.com/yjjnls/awesome-blockchain/blob/2f2831c418543707811974a3a601f4336845ecb0/README.md#L1-L6) |
| 31 | C8 | [uhub/awesome-cpp](https://github.com/uhub/awesome-cpp/commit/d4181247c87bfe26390db896226c3299b8dfbfa3) (1201 stars) | **exclude** | General C++ library catalogue. [project](https://github.com/uhub/awesome-cpp/blob/d4181247c87bfe26390db896226c3299b8dfbfa3/README.md#L1-L4) |
| 32 | D8 | [Zcash](https://api.coinpaprika.com/v1/coins/zec-zcash) (rank 11) | **reserve** | Zcash · [ZcashFoundation/zebra@4cb7631c626e](https://github.com/ZcashFoundation/zebra/commit/4cb7631c626e1efa705461ba26a32ce907daf515) |
| 33 | D9 | [Dogecoin](https://api.coinpaprika.com/v1/coins/doge-dogecoin) (rank 14) | **reserve** | Dogecoin · [dogecoin/dogecoin@13ab626ec4d1](https://github.com/dogecoin/dogecoin/commit/13ab626ec4d18fdf4e6c82eac8b84e8831cbc667) |
| 34 | D10 | [Monero](https://api.coinpaprika.com/v1/coins/xmr-monero) (rank 15) | **reserve** | Monero · [monero-project/monero@e82d770be722](https://github.com/monero-project/monero/commit/e82d770be7221b50d5e4b9f13cb37be4726d05fb) |
| 35 | D11 | [WhiteBIT Coin](https://api.coinpaprika.com/v1/coins/wbt-whitebit) (rank 19) | **exclude** | The directory website and explorer identify Whitechain. The project describes Ethereum settlement as an L2. No separate qualifying L1 identified. [asset](https://whitebit.com/wbt) · [project](https://whitechain.io/) · [architecture](https://docs.whitechain.io/learn/introduction) |
| 36 | D12 | [Cardano](https://api.coinpaprika.com/v1/coins/ada-cardano) (rank 21) | **reserve** | Cardano · [IntersectMBO/cardano-node@ecfe27f983af](https://github.com/IntersectMBO/cardano-node/commit/ecfe27f983af9909dd143ee2951fead2154ad0ed) |

## How to read the evidence

For every project, I recorded the canonical default branch tip, then queried its commits through the cutoff. The first returned commit matched the observed tip in every case. Dates beside source pins are committer dates in UTC. The JSON also records author dates and retrieval times. Branch names such as staging, master and develop are intentional. A production implementation can have an unreleased tip. Release dates below establish maintenance of the implementation and are distinct from source pins. No assumption that a tagged binary is identical to the chosen snapshot.

Open-source evidence uses repository license metadata, project terms and source availability. GitHub’s summary can miss combined or custom licenses. Status as a live standalone network rests on project documentation, actual node roles, mainnet instructions and release or runtime evidence. This is a static screen. I did not execute nodes, test liveness, validate release binaries or audit upstream licenses. Pinned source documents are primary evidence. External guide links are supporting, mutable references.

## Fixed comparator

### AT · Atto · Atto Node (voter)

Customer baseline. The live voting node maintains its own ledger, validates state, exchanges peer data and votes. Use local signing, with peer networking and storage. No separate remote signer service is necessary.

[node](https://github.com/attocash/node/blob/575cfc2f77ad3c699e255f1f8ae732f92acebdf5/README.md#L1-L11) · [ledger and votes](https://github.com/attocash/node/blob/575cfc2f77ad3c699e255f1f8ae732f92acebdf5/README.md#L27-L40) · [native build](https://github.com/attocash/node/blob/575cfc2f77ad3c699e255f1f8ae732f92acebdf5/README.md#L312-L322) · [binary](https://github.com/attocash/node/blob/575cfc2f77ad3c699e255f1f8ae732f92acebdf5/Dockerfile#L13-L26) · [LIVE profile](https://github.com/attocash/node/blob/575cfc2f77ad3c699e255f1f8ae732f92acebdf5/src/main/resources/application-live.yaml#L1-L7) · [voter guide](https://atto.cash/docs/integration/node) · [terms](https://github.com/attocash/node/blob/575cfc2f77ad3c699e255f1f8ae732f92acebdf5/LICENSE#L26-L56)

- [attocash/node](https://github.com/attocash/node/commit/575cfc2f77ad3c699e255f1f8ae732f92acebdf5) · `main` · `575cfc2f77ad3c699e255f1f8ae732f92acebdf5` · 2026-12-17T20:34:44Z
- [v1.40](https://github.com/attocash/node/releases/tag/v1.40) · 2026-11-11T19:59:06Z · Peer transport and transaction recovery

License evidence — Custom Atto Node License. See the additional public token network fork allocation condition, including its 1% provision. Public source with an extra condition. No claim of OSI approval. Fixed comparator outside the candidate screen.

## Selected in order

### A1 · Aleo · snarkOS (validator)

The Aleo project identifies snarkOS as the node that maintains application state. Its mainnet validator participates in consensus. The release schedules mainnet changes. The default staging branch is the study pin.

[network and roles](https://github.com/aleo-labs-protocol/snarkOS/blob/25b224eee64f7c569223a4b577ae5d30e0b4b77f/README.md#L39-L50) · [mainnet build](https://github.com/aleo-labs-protocol/snarkOS/blob/25b224eee64f7c569223a4b577ae5d30e0b4b77f/README.md#L84-L104) · [validator launch](https://github.com/aleo-labs-protocol/snarkOS/blob/25b224eee64f7c569223a4b577ae5d30e0b4b77f/README.md#L189-L193) · [Aleo](https://aleo.org/)

- [aleo-labs-protocol/snarkOS](https://github.com/aleo-labs-protocol/snarkOS/commit/25b224eee64f7c569223a4b577ae5d30e0b4b77f) · `staging` · `25b224eee64f7c569223a4b577ae5d30e0b4b77f` · 2026-12-17T16:15:15Z
- [v5.1.0](https://github.com/aleo-labs-protocol/snarkOS/releases/tag/v5.1.0) · 2026-12-09T23:17:16Z · Mainnet V24 and router version transition

License evidence — Apache-2.0.

### D1 · Bitcoin · Bitcoin Core (bitcoind)

The directory points directly to Bitcoin Core. A full peer verifies the Bitcoin chain under its own consensus rules. Its headless program and public network operation are documented.

[full verification](https://github.com/bitcoin/bitcoin/blob/8889a69ded31f973111e9d02d9ea7b47f825f05b/README.md#L9-L28) · [build](https://github.com/bitcoin/bitcoin/blob/8889a69ded31f973111e9d02d9ea7b47f825f05b/doc/build-unix.md#L1-L14) · [headless run](https://github.com/bitcoin/bitcoin/blob/8889a69ded31f973111e9d02d9ea7b47f825f05b/doc/README.md#L10-L20) · [production guide](https://bitcoin.org/en/full-node) · [distribution](https://bitcoincore.org/en/download/)

- [bitcoin/bitcoin](https://github.com/bitcoin/bitcoin/commit/8889a69ded31f973111e9d02d9ea7b47f825f05b) · `master` · `8889a69ded31f973111e9d02d9ea7b47f825f05b` · 2026-12-17T22:04:42Z
- [v31.3](https://github.com/bitcoin/bitcoin/releases/tag/v31.3) · 2026-11-20T11:29:43Z · Production bug-fix release
- [a0545eb85775](https://github.com/bitcoin/bitcoin/commit/a0545eb8577580c1222de5951b07079ed7a81f31) · 2026-11-30T20:15:41Z · Peer transaction handling after a package fee failure

License evidence — MIT.

### A2 · BNB Smart Chain · BSC geth (Parlia)

The fork maintains its own ledger and validator set. Parlia uses system contracts and its own block-production rules. Use the documented mainnet binary. The maintenance evidence is the mainnet upgrade, independent of the newer testnet announcement.

[chain](https://github.com/bnb-chain/bsc/blob/51bc0a1158d93e30c02113d188dab676c4dd1c7f/README.md#L13-L17) · [Parlia](https://github.com/bnb-chain/bsc/blob/51bc0a1158d93e30c02113d188dab676c4dd1c7f/README.md#L40-L45) · [build](https://github.com/bnb-chain/bsc/blob/51bc0a1158d93e30c02113d188dab676c4dd1c7f/README.md#L54-L65) · [node run](https://github.com/bnb-chain/bsc/blob/51bc0a1158d93e30c02113d188dab676c4dd1c7f/README.md#L107-L155) · [licenses](https://github.com/bnb-chain/bsc/blob/51bc0a1158d93e30c02113d188dab676c4dd1c7f/README.md#L297-L305) · [network guide](https://docs.bnbchain.org/bnb-smart-chain/overview/)

- [bnb-chain/bsc](https://github.com/bnb-chain/bsc/commit/51bc0a1158d93e30c02113d188dab676c4dd1c7f) · `master` · `51bc0a1158d93e30c02113d188dab676c4dd1c7f` · 2026-12-17T07:11:51Z
- [v1.8.2](https://github.com/bnb-chain/bsc/releases/tag/v1.8.2) · 2026-11-03T02:12:36Z · Mainnet Jenner activation and block rules

License evidence — LGPL-3.0 library and GPL-3.0 command programs per README.

### C2 · Chia · chia-blockchain (chia_full_node)

Chia documents a live mainnet, its own consensus and full-node operation. Use the headless full node. The service group for node can run separately from farmer, timelord and wallet.

[network](https://github.com/Chia-Network/chia-blockchain/blob/16fe07f9170eca3f93e40ce1fadbb144080016bb/README.md#L8-L16) · [operation](https://github.com/Chia-Network/chia-blockchain/blob/16fe07f9170eca3f93e40ce1fadbb144080016bb/README.md#L23-L42) · [source install](https://github.com/Chia-Network/chia-blockchain/blob/16fe07f9170eca3f93e40ce1fadbb144080016bb/install.sh#L189-L198) · [executables](https://github.com/Chia-Network/chia-blockchain/blob/16fe07f9170eca3f93e40ce1fadbb144080016bb/pyproject.toml#L20-L24) · [node group](https://github.com/Chia-Network/chia-blockchain/blob/16fe07f9170eca3f93e40ce1fadbb144080016bb/chia/util/service_groups.py#L37-L41) · [official installation](https://docs.chia.net/installation/)

- [Chia-Network/chia-blockchain](https://github.com/Chia-Network/chia-blockchain/commit/16fe07f9170eca3f93e40ce1fadbb144080016bb) · `main` · `16fe07f9170eca3f93e40ce1fadbb144080016bb` · 2026-12-18T00:44:59Z
- [2.7.6](https://github.com/Chia-Network/chia-blockchain/releases/tag/2.7.6) · 2026-12-02T18:03:29Z · Block fee policy and fee estimation changes

License evidence — Apache-2.0.

## Eligible reserves, outside the measured set

### D2 · Ethereum · Geth + Lighthouse

Ethereum has multiple clients. Start with the directory-linked execution implementation. Its official pairing guide requires a consensus client and lists Lighthouse first. These form one mainnet node, with execution state and beacon consensus.

[execution build](https://github.com/ethereum/go-ethereum/blob/34a164e3c5812f4f10ceb58367eb949a5eb5ee42/README.md#L16-L26) · [programs](https://github.com/ethereum/go-ethereum/blob/34a164e3c5812f4f10ceb58367eb949a5eb5ee42/README.md#L35-L46) · [terms](https://github.com/ethereum/go-ethereum/blob/34a164e3c5812f4f10ceb58367eb949a5eb5ee42/README.md#L247-L255) · [pairing](https://geth.ethereum.org/docs/getting-started/consensus-clients) · [beacon mainnet](https://github.com/sigp/lighthouse/blob/57c2abc13078bf949e4d19df6178a644b064c32c/README.md#L1-L23) · [install](https://lighthouse-book.sigmaprime.io/installation.html) · [run both](https://lighthouse-book.sigmaprime.io/run_a_node.html) · [Ethereum node guide](https://ethereum.org/en/run-a-node/)

- [ethereum/go-ethereum](https://github.com/ethereum/go-ethereum/commit/34a164e3c5812f4f10ceb58367eb949a5eb5ee42) · `master` · `34a164e3c5812f4f10ceb58367eb949a5eb5ee42` · 2026-12-17T20:13:20Z
- [sigp/lighthouse](https://github.com/sigp/lighthouse/commit/57c2abc13078bf949e4d19df6178a644b064c32c) · `stable` · `57c2abc13078bf949e4d19df6178a644b064c32c` · 2026-11-09T06:19:46Z
- [v1.17.11](https://github.com/ethereum/go-ethereum/releases/tag/v1.17.11) · 2026-12-03T04:15:36Z · Execution client maintenance and trie changes
- [v8.3.3](https://github.com/sigp/lighthouse/releases/tag/v8.3.3) · 2026-11-09T07:12:58Z · Beacon-node patch for all operators

License evidence — Geth LGPL-3.0 library and GPL-3.0 command programs, Lighthouse Apache-2.0.

### D4 · XRP Ledger · xrpld

Follow the directory repository redirect from ripple/rippled to XRPLF/xrpld. This is the production ledger server with its own consensus network.

[server](https://github.com/XRPLF/xrpld/blob/15e64a5aa610029d2f2f8729b51776521411ba47/README.md#L3-L22) · [build](https://github.com/XRPLF/xrpld/blob/15e64a5aa610029d2f2f8729b51776521411ba47/BUILD.md#L141-L159) · [network and operation](https://xrpl.org/docs/infrastructure/installation/install-xrpld-on-ubuntu)

- [XRPLF/xrpld](https://github.com/XRPLF/xrpld/commit/15e64a5aa610029d2f2f8729b51776521411ba47) · `develop` · `15e64a5aa610029d2f2f8729b51776521411ba47` · 2026-12-17T23:53:02Z
- [3.5.0](https://github.com/XRPLF/xrpld/releases/tag/3.5.0) · 2026-12-04T22:22:15Z · Ledger transaction changes including MPToken key rotation

License evidence — ISC.

### D5 · Solana · Agave

Follow the directory organization to its archived Solana implementation. Its handoff names Agave. Use Anza’s production validator for the Solana ledger and consensus, with a release build.

[handoff](https://github.com/solana-labs/solana/blob/7700cb3128c1f19820de67b81aa45d18f73d2ac0/README.md#L1-L7) · [production warning](https://github.com/anza-xyz/agave/blob/65fb3f0baccb6f4b8791b6c798b3fbfc9ffc4648/README.md#L47-L54) · [build](https://docs.anza.xyz/cli/install#build-from-source) · [validator](https://docs.anza.xyz/operations/setup-a-validator)

- [anza-xyz/agave](https://github.com/anza-xyz/agave/commit/65fb3f0baccb6f4b8791b6c798b3fbfc9ffc4648) · `master` · `65fb3f0baccb6f4b8791b6c798b3fbfc9ffc4648` · 2026-12-18T01:21:59Z
- [v4.5.0](https://github.com/anza-xyz/agave/releases/tag/v4.5.0) · 2026-12-08T21:55:58Z · Stable release recommended for general use
- [53d2dcee03bc](https://github.com/anza-xyz/agave/commit/53d2dcee03bc384307519cc0a51593c37464789a) · 2026-12-02T22:19:11Z · Replay scheduling behavior

License evidence — Apache-2.0.

### D6 · TRON · java-tron FullNode

The directory and network guide point to the TRON server. It synchronizes and verifies its own chain with delegated block producers.

[build](https://github.com/tronprotocol/java-tron/blob/71654e1700b56712815d922e781538d18a648953/README.md#L36-L70) · [mainnet](https://github.com/tronprotocol/java-tron/blob/71654e1700b56712815d922e781538d18a648953/README.md#L119-L153) · [full node guide](https://developers.tron.network/docs/deploy-the-fullnode-or-supernode)

- [tronprotocol/java-tron](https://github.com/tronprotocol/java-tron/commit/71654e1700b56712815d922e781538d18a648953) · `develop` · `71654e1700b56712815d922e781538d18a648953` · 2026-12-01T07:49:05Z
- [GreatVoyage-v4.8.2.4](https://github.com/tronprotocol/java-tron/releases/tag/GreatVoyage-v4.8.2.4) · 2026-10-22T09:22:23Z · Mandatory execution and contract storage update

License evidence — LGPL-3.0.

### D8 · Zcash · Zebra (zebrad)

The directory points to zcashd. Its own notice names Zebra first as successor. Use this production Zcash full node for the independent ledger and consensus. The old example tag in the installation text is not the study pin.

[succession](https://github.com/zcash/zcash/blob/558f686599586f55def3db86955d74d3be44605e/README.md#L11-L15) · [full node](https://github.com/ZcashFoundation/zebra/blob/4cb7631c626e1efa705461ba26a32ce907daf515/README.md#L22-L29) · [build and start](https://github.com/ZcashFoundation/zebra/blob/4cb7631c626e1efa705461ba26a32ce907daf515/README.md#L123-L139) · [Zebra book](https://zebra.zfnd.org/)

- [ZcashFoundation/zebra](https://github.com/ZcashFoundation/zebra/commit/4cb7631c626e1efa705461ba26a32ce907daf515) · `main` · `4cb7631c626e1efa705461ba26a32ce907daf515` · 2026-12-17T23:03:00Z
- [v8.0.1](https://github.com/ZcashFoundation/zebra/releases/tag/v8.0.1) · 2026-12-16T20:41:28Z · Peer recovery and startup behavior

License evidence — Apache-2.0 and MIT license files.

### D9 · Dogecoin · Dogecoin Core (dogecoind)

The directory links the maintained production implementation. It verifies its own chain. Merged mining does not require a parent network to settle balances. The runtime commit supplies the maintenance test despite the age of the release tag.

[implementation](https://github.com/dogecoin/dogecoin/blob/13ab626ec4d18fdf4e6c82eac8b84e8831cbc667/README.md#L13-L32) · [build](https://github.com/dogecoin/dogecoin/blob/13ab626ec4d18fdf4e6c82eac8b84e8831cbc667/doc/build-unix.md#L94-L102) · [node operation](https://dogecoin.com/dogepedia/how-tos/operating-a-node/)

- [dogecoin/dogecoin](https://github.com/dogecoin/dogecoin/commit/13ab626ec4d18fdf4e6c82eac8b84e8831cbc667) · `master` · `13ab626ec4d18fdf4e6c82eac8b84e8831cbc667` · 2026-12-14T17:55:46Z
- [268917deb1cc](https://github.com/dogecoin/dogecoin/commit/268917deb1ccb0d8ad8c88a8506696fe54261de3) · 2026-08-01T20:48:44Z · Changed inbound peer distribution behavior

License evidence — MIT.

### D10 · Monero · Monero (monerod)

The directory links the official daemon for syncing and validating Monero’s own ledger. Its production release includes a timestamp validation change.

[build](https://github.com/monero-project/monero/blob/e82d770be7221b50d5e4b9f13cb37be4726d05fb/README.md#L198-L226) · [daemon](https://github.com/monero-project/monero/blob/e82d770be7221b50d5e4b9f13cb37be4726d05fb/README.md#L527-L537) · [terms](https://github.com/monero-project/monero/blob/e82d770be7221b50d5e4b9f13cb37be4726d05fb/LICENSE#L5-L21) · [official distribution](https://www.getmonero.org/downloads/)

- [monero-project/monero](https://github.com/monero-project/monero/commit/e82d770be7221b50d5e4b9f13cb37be4726d05fb) · `master` · `e82d770be7221b50d5e4b9f13cb37be4726d05fb` · 2026-12-17T14:16:31Z
- [v0.18.5.5](https://github.com/monero-project/monero/releases/tag/v0.18.5.5) · 2026-12-07T15:33:40Z · Daemon timestamp validation

License evidence — Three-clause redistribution terms in LICENSE. GitHub reports NOASSERTION.

### D12 · Cardano · cardano-node

The directory source points to a network library. Resolve through the official Cardano node documentation to the production executable combining ledger, consensus and networking. The project recommends this release for mainnet.

[Cardano nodes](https://docs.cardano.org/about-cardano/learn/cardano-node) · [components](https://github.com/IntersectMBO/cardano-node/blob/ecfe27f983af9909dd143ee2951fead2154ad0ed/README.md#L8-L22) · [operator guides](https://github.com/IntersectMBO/cardano-node/blob/ecfe27f983af9909dd143ee2951fead2154ad0ed/README.md#L48-L54) · [build guide](https://github.com/IntersectMBO/cardano-node/blob/ecfe27f983af9909dd143ee2951fead2154ad0ed/CONTRIBUTING.md#L6-L12) · [server target](https://github.com/IntersectMBO/cardano-node/blob/ecfe27f983af9909dd143ee2951fead2154ad0ed/cardano-node/cardano-node.cabal#L191-L198) · [run](https://developers.cardano.org/docs/operate-a-stake-pool/node-operations/running-cardano)

- [IntersectMBO/cardano-node](https://github.com/IntersectMBO/cardano-node/commit/ecfe27f983af9909dd143ee2951fead2154ad0ed) · `master` · `ecfe27f983af9909dd143ee2951fead2154ad0ed` · 2026-12-17T20:44:43Z
- [11.2.4](https://github.com/IntersectMBO/cardano-node/releases/tag/11.2.4) · 2026-12-14T22:55:11Z · Mainnet release including ledger snapshot memory changes

License evidence — Apache-2.0.

## Recheck this log

Using Node.js 26.10.0, run `node scripts/selection.mjs` from the repository root. This offline check reconstructs order and decisions from the stored evidence, checks dates and pins and compares this page with its rendering. Add `--documents` to fetch all 48 cited source documents, compare hashes and check the search terms. Human eligibility judgments remain open to review.

For a new live observation with GitHub CLI 2.102.0 configured for API access, use `node scripts/discover.mjs NEW_LOG_DIRECTORY NEW_PRIVATE_CACHE` with empty destinations. The original arguments were `discovery ../cache`. Rerunning later cannot reconstruct past search indexes. No credentials are required to read the published log.
