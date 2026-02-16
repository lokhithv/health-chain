import { ethers } from 'ethers';
import HealthDataRegistryArtifact from '../contracts/HealthDataRegistry.json';

const HEALTH_DATA_REGISTRY_ABI = HealthDataRegistryArtifact.abi;

export default class HealthDataRegistryService {
  constructor() {
    this.contract = null;
    this.provider = null;
    this.signer = null;
  }

  async initialize(provider, contractAddress) {
    if (!provider || !contractAddress) {
      return false;
    }

    try {
      this.provider = provider;
      this.signer = await provider.getSigner();
      this.contract = new ethers.Contract(contractAddress, HEALTH_DATA_REGISTRY_ABI, this.signer);
      return true;
    } catch (error) {
      console.error('Failed to initialize HealthDataRegistry service:', error);
      return false;
    }
  }

  _toBytes32(scope) {
    if (!scope) {
      return ethers.utils.hexZeroPad('0x0', 32);
    }

    try {
      return ethers.utils.formatBytes32String(scope.slice(0, 31));
    } catch (error) {
      console.warn('Failed to format scope to bytes32, hashing instead');
      return ethers.utils.keccak256(ethers.utils.toUtf8Bytes(scope));
    }
  }

  async grantConsent({ insurerAddress, recordId, expiryTimestamp, scope }) {
    if (!this.contract) {
      throw new Error('HealthDataRegistry service not initialized');
    }

    if (!ethers.utils.isAddress(insurerAddress)) {
      throw new Error('Invalid insurer address');
    }

    const scopeBytes = this._toBytes32(scope || 'underwrite');
    const expiry = expiryTimestamp ? Math.floor(expiryTimestamp) : 0;

    const tx = await this.contract.grantAccess(insurerAddress, recordId, expiry, scopeBytes);
    const receipt = await tx.wait();

    return {
      transactionHash: tx.hash,
      blockNumber: receipt.blockNumber,
    };
  }

  async revokeConsent({ insurerAddress, recordId }) {
    if (!this.contract) {
      throw new Error('HealthDataRegistry service not initialized');
    }

    if (!ethers.utils.isAddress(insurerAddress)) {
      throw new Error('Invalid insurer address');
    }

    const tx = await this.contract.revokeAccess(insurerAddress, recordId);
    const receipt = await tx.wait();

    return {
      transactionHash: tx.hash,
      blockNumber: receipt.blockNumber,
    };
  }

  async hasValidConsent({ patientAddress, insurerAddress, recordId }) {
    if (!this.contract) {
      throw new Error('HealthDataRegistry service not initialized');
    }

    return this.contract.hasValidConsent(patientAddress, insurerAddress, recordId);
  }

  async getConsent({ patientAddress, insurerAddress, recordId }) {
    if (!this.contract) {
      throw new Error('HealthDataRegistry service not initialized');
    }

    const [expiry, scope, exists] = await this.contract.getConsent(
      patientAddress,
      insurerAddress,
      recordId
    );

    return {
      expiry: Number(expiry),
      scope,
      exists,
    };
  }

  async getRecord(recordId) {
    if (!this.contract) {
      throw new Error('HealthDataRegistry service not initialized');
    }

    const record = await this.contract.getRecord(recordId);
    return {
      patient: record.patient,
      issuer: record.issuer,
      dataHash: record.dataHash,
      recordType: record.recordType,
      uri: record.uri,
      timestamp: Number(record.timestamp),
    };
  }
}
