---
name: blockchain
description: Contracts, wallets and nodes.
languages: Solidity, Vyper, Rust, Move, TEAL, Clarity, Cairo, TypeScript, Go
---

# Blockchain and smart contracts

Contracts, wallets and nodes.

| Area | Languages | Used for |
|---|---|---|
| EVM contracts | Solidity, Vyper | Ethereum and compatible chains |
| Other contracts | Rust (Solana, CosmWasm), Move (Sui, Aptos), TEAL (Algorand), Clarity (Stacks), Cairo (Starknet) | Each with its own account model |
| Clients | TypeScript, Rust | Wallets and applications |
| Nodes | Go, Rust | Consensus and networking |

## Rules for the code

- Pin the compiler version.
- Check conditions, change state, then call other contracts.
- Say who may call each function. Test that nobody else can.
- Never ask for, store or print a private key or seed phrase.
- Work in the token's smallest unit and read its decimals from the chain.
- Treat the result as unaudited. Test it on a local chain, then a test network.
