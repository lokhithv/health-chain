const { ethers } = require('ethers');
const { Web3 } = require('web3');

class BlockchainService {
  constructor() {
    // Initialize Web3 connection to Hardhat local network
    const rpcUrl = process.env.BLOCKCHAIN_RPC_URL || 'http://localhost:8545';
    this.web3 = new Web3(rpcUrl);
    this.provider = new ethers.JsonRpcProvider(rpcUrl);
    
    // Contract addresses from environment (set by deployment)
    this.healthChainAddress = process.env.HEALTHCHAIN_ADDRESS || '0x5FbDB2315678afecb367f032d93F642f64180aa3';
    this.fitnessOracleAddress = process.env.FITNESSORACLE_ADDRESS || '0xe7f1725E7734CE288F8367e1Bb143E90bb3F0512';
    
    // Initialize wallet for transactions
    // Use private key from environment or default Hardhat account #0
    const privateKey = process.env.ORACLE_PRIVATE_KEY || '0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80';
    this.wallet = new ethers.Wallet(privateKey, this.provider);
  }

  async updateFitnessData(userId, fitnessData) {
    try {
      // Contract ABI (simplified - in production, import from artifacts)
      const fitnessOracleABI = [
        "function updateFitnessData(address _user, uint256 _dailySteps, uint256 _weeklyWorkouts, uint256 _sleepHours, uint256 _heartRate, bytes32 _dataHash) external",
        "function submitFitnessData(address _user, uint256 _dailySteps, uint256 _weeklyWorkouts, uint256 _sleepHours, uint256 _heartRate, bytes32 _deviceHash, string memory _dataSource) external payable"
      ];

      const contract = new ethers.Contract(
        this.fitnessOracleAddress,
        fitnessOracleABI,
        this.wallet
      );

      // Create data hash for verification
      const dataHash = ethers.keccak256(
        ethers.toUtf8Bytes(
          `${userId}-${fitnessData.dailySteps}-${fitnessData.weeklyWorkouts}-${fitnessData.sleepHours}-${fitnessData.heartRate}-${Date.now()}`
        )
      );

      // Submit transaction to update fitness data
      const tx = await contract.updateFitnessData(
        userId,
        fitnessData.dailySteps || 0,
        fitnessData.weeklyWorkouts || 0,
        fitnessData.sleepHours || 0,
        fitnessData.heartRate || 0,
        dataHash
      );

      const receipt = await tx.wait();

      return {
        success: true,
        transactionHash: receipt.hash,
        blockNumber: receipt.blockNumber,
        gasUsed: receipt.gasUsed.toString(),
        dataHash: dataHash
      };

    } catch (error) {
      console.error('Blockchain update error:', error);
      throw new Error(`Failed to update blockchain: ${error.message}`);
    }
  }

  async createPolicy(holderAddress, premium, coverage, duration) {
    try {
      const healthChainABI = [
        "function createPolicy(address _holder, uint256 _premium, uint256 _coverage, uint256 _duration) external returns (uint256)"
      ];

      const contract = new ethers.Contract(
        this.healthChainAddress,
        healthChainABI,
        this.wallet
      );

      const tx = await contract.createPolicy(
        holderAddress,
        ethers.parseEther(premium.toString()),
        ethers.parseEther(coverage.toString()),
        duration
      );

      const receipt = await tx.wait();
      
      // Extract policy ID from events
      const policyCreatedEvent = receipt.logs.find(log => 
        log.topics[0] === ethers.id("PolicyCreated(uint256,address,address,uint256,uint256)")
      );
      
      const policyId = policyCreatedEvent ? 
        ethers.AbiCoder.defaultAbiCoder().decode(['uint256'], policyCreatedEvent.topics[1])[0] : 
        null;

      return {
        success: true,
        transactionHash: receipt.hash,
        policyId: policyId?.toString(),
        blockNumber: receipt.blockNumber
      };

    } catch (error) {
      console.error('Policy creation error:', error);
      throw new Error(`Failed to create policy: ${error.message}`);
    }
  }

  async submitClaim(policyId, amount, description, evidenceHash) {
    try {
      const healthChainABI = [
        "function submitClaim(uint256 _policyId, uint256 _amount, string memory _description, string memory _evidenceHash) external returns (uint256)"
      ];

      const contract = new ethers.Contract(
        this.healthChainAddress,
        healthChainABI,
        this.wallet
      );

      const tx = await contract.submitClaim(
        policyId,
        ethers.parseEther(amount.toString()),
        description,
        evidenceHash
      );

      const receipt = await tx.wait();

      return {
        success: true,
        transactionHash: receipt.hash,
        blockNumber: receipt.blockNumber
      };

    } catch (error) {
      console.error('Claim submission error:', error);
      throw new Error(`Failed to submit claim: ${error.message}`);
    }
  }

  async getPolicyDetails(policyId) {
    try {
      const healthChainABI = [
        "function getPolicyDetails(uint256 _policyId) external view returns (tuple(uint256 id, address holder, address insurer, uint256 premium, uint256 coverage, uint256 startDate, uint256 endDate, bool isActive, uint256 discountPercentage, uint256 lastFitnessUpdate, uint256 lastPremiumPayment, uint256 totalClaimsPaid, bool premiumPaid) policy, uint256 effectivePremium, bool isPremiumDue)"
      ];

      const contract = new ethers.Contract(
        this.healthChainAddress,
        healthChainABI,
        this.provider
      );

      const result = await contract.getPolicyDetails(policyId);
      
      return {
        success: true,
        policy: {
          id: result.policy.id.toString(),
          holder: result.policy.holder,
          insurer: result.policy.insurer,
          premium: ethers.formatEther(result.policy.premium),
          coverage: ethers.formatEther(result.policy.coverage),
          startDate: new Date(Number(result.policy.startDate) * 1000).toISOString(),
          endDate: new Date(Number(result.policy.endDate) * 1000).toISOString(),
          isActive: result.policy.isActive,
          discountPercentage: result.policy.discountPercentage.toString(),
          premiumPaid: result.policy.premiumPaid
        },
        effectivePremium: ethers.formatEther(result.effectivePremium),
        isPremiumDue: result.isPremiumDue
      };

    } catch (error) {
      console.error('Policy fetch error:', error);
      throw new Error(`Failed to fetch policy: ${error.message}`);
    }
  }

  async getUserWellnessSummary(userAddress) {
    try {
      const healthChainABI = [
        "function getUserWellnessSummary(address _user) external view returns (tuple(uint256 totalSteps, uint256 totalWorkouts, uint256 averageSleep, uint256 averageHeartRate, uint256 streakDays, uint256 lastUpdateDate) metrics, uint256 fitnessScore, uint256 totalPolicies, uint256 totalClaims)"
      ];

      const contract = new ethers.Contract(
        this.healthChainAddress,
        healthChainABI,
        this.provider
      );

      const result = await contract.getUserWellnessSummary(userAddress);
      
      return {
        success: true,
        metrics: {
          totalSteps: result.metrics.totalSteps.toString(),
          totalWorkouts: result.metrics.totalWorkouts.toString(),
          averageSleep: result.metrics.averageSleep.toString(),
          averageHeartRate: result.metrics.averageHeartRate.toString(),
          streakDays: result.metrics.streakDays.toString(),
          lastUpdateDate: new Date(Number(result.metrics.lastUpdateDate) * 1000).toISOString()
        },
        fitnessScore: result.fitnessScore.toString(),
        totalPolicies: result.totalPolicies.toString(),
        totalClaims: result.totalClaims.toString()
      };

    } catch (error) {
      console.error('Wellness summary fetch error:', error);
      throw new Error(`Failed to fetch wellness summary: ${error.message}`);
    }
  }

  async calculatePremiumDiscount(userAddress) {
    try {
      const wellnessSummary = await this.getUserWellnessSummary(userAddress);
      const fitnessScore = parseInt(wellnessSummary.fitnessScore);
      
      // Calculate discount based on fitness score (0-100 scale)
      let discountPercentage = 0;
      
      if (fitnessScore >= 90) discountPercentage = 15; // Maximum discount
      else if (fitnessScore >= 80) discountPercentage = 12;
      else if (fitnessScore >= 70) discountPercentage = 10;
      else if (fitnessScore >= 60) discountPercentage = 7;
      else if (fitnessScore >= 50) discountPercentage = 5;
      
      return {
        success: true,
        fitnessScore,
        discountPercentage,
        wellnessMetrics: wellnessSummary.metrics
      };

    } catch (error) {
      console.error('Discount calculation error:', error);
      throw new Error(`Failed to calculate discount: ${error.message}`);
    }
  }
}

module.exports = new BlockchainService();
