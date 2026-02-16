# HealthChain - Blockchain-based Fitness Tracking and Health Insurance Platform

HealthChain is a decentralized application that connects fitness tracking data with health insurance policies on the blockchain. It allows users to submit fitness data from various devices, which is verified and used to calculate wellness metrics, potentially leading to premium discounts and other benefits.

## Features

- Fitness data tracking (steps, workouts, sleep, heart rate)
- Fitness data verification through oracles
- Health insurance policy management
- Premium discounts based on fitness achievements
- Automated claim processing
- Fraud detection

## Project Structure

- Smart Contracts: Solidity contracts for the blockchain logic
- Frontend: React-based web interface built with Vite
- Tests: JavaScript tests for smart contracts

## Prerequisites

- Node.js (v14+)
- npm or yarn
- MetaMask or another Web3 wallet

## Installation

1. Clone the repository

```bash
git clone <repository-url>
cd healthchain-frontend
```

2. Install dependencies

```bash
npm install --legacy-peer-deps
```

3. Create a `.env` file in the root directory with the following variables:

```
SEPOLIA_URL=<your-sepolia-rpc-url>
MAINNET_URL=<your-mainnet-rpc-url>
PRIVATE_KEY=<your-private-key>
ETHERSCAN_API_KEY=<your-etherscan-api-key>
COINMARKETCAP_API_KEY=<your-coinmarketcap-api-key>
REPORT_GAS=true
```

## Smart Contract Development

### Compile Contracts

```bash
npx hardhat compile
```

### Run Tests

```bash
npx hardhat test
```

### Deploy Contracts

#### Local Development

```bash
npx hardhat node
npx hardhat deploy --network localhost
```

#### Testnet (Sepolia)

```bash
npx hardhat deploy --network sepolia
```

## Frontend Development

### Run Development Server

```bash
npm run dev
```

### Build for Production

```bash
npm run build
```

## Smart Contract Architecture

### HealthChain.sol

The main contract that stores fitness data, manages insurance policies, and calculates wellness metrics and discounts.

### FitnessOracle.sol

An oracle contract that receives fitness data from authorized providers, verifies it, and forwards it to the HealthChain contract.

### HealthChainUpgradeable.sol

An upgradeable version of the HealthChain contract with additional governance features.

## License

MIT
