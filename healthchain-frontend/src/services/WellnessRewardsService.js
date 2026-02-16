import { ethers } from "ethers";
import WellnessRewardsArtifact from "../contracts/WellnessRewards.json";

// Use the proper JSON ABI from the Hardhat artifact
const WELLNESS_REWARDS_ABI = WellnessRewardsArtifact.abi;

class WellnessRewardsService {
  constructor() {
    this.contract = null;
    this.provider = null;
    this.signer = null;

    // Map Google Fit user IDs to wallet addresses for testing
    // These should match the actual MetaMask accounts being used
    // Supports multiple Hardhat accounts for flexibility
    this.userAddressMapping = {
      "google-fit-user-1": "0x90F79bf6EB2c4f870365E785982E1f101E93b906", // Account 4 (John Doe) - Currently connected account
      "google-fit-user-2": "0x70997970C51812dc3A010C7d01b50e0d17dc79C8", // Account 2 (Jane Smith) - Second Hardhat account
      "google-fit-user-3": "0x3C44CdDdB6a900fa2b585dd299e03d12FA4293BC", // Account 3 - Third Hardhat account
      "google-fit-user-4": "0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266", // Account 1 - First Hardhat account (deployer)
    };
  }

  // Initialize the service with Web3 provider and contract address
  async initialize(provider, contractAddress) {
    try {
      this.provider = provider;
      this.signer = await provider.getSigner();
      this.contract = new ethers.Contract(
        contractAddress,
        WELLNESS_REWARDS_ABI,
        this.signer,
      );

      console.log("WellnessRewards service initialized:", contractAddress);
      console.log(
        "Contract methods available:",
        Object.keys(this.contract.functions || {}),
      );
      return true;
    } catch (error) {
      console.error("Failed to initialize WellnessRewards service:", error);
      return false;
    }
  }

  // Map Google Fit user ID to wallet address
  getUserAddress(googleFitUserId) {
    return this.userAddressMapping[googleFitUserId] || null;
  }

  // Debug function to verify blockchain state
  async debugBlockchainState(googleFitUserId) {
    try {
      const userAddress = this.getUserAddress(googleFitUserId);
      const signerAddress = await this.contract.signer.getAddress();

      console.log("🔍 BLOCKCHAIN STATE DEBUG:");
      console.log("  Google Fit User ID:", googleFitUserId);
      console.log("  Mapped Address:", userAddress);
      console.log("  Current Signer:", signerAddress);
      console.log(
        "  Address Match:",
        signerAddress.toLowerCase() === userAddress?.toLowerCase(),
      );

      if (userAddress) {
        const points = await this.contract.getUserWellnessPoints(userAddress);
        console.log("  Blockchain Points:", {
          totalEarned: Number(points.totalEarned),
          totalSpent: Number(points.totalSpent),
          currentBalance: Number(points.currentBalance),
        });

        const discounts =
          await this.contract.getUserActiveDiscounts(userAddress);
        console.log("  Active Discounts:", discounts.length);

        const claims = await this.contract.getUserClaims(userAddress);
        console.log("  Claims Count:", claims.length);
      }

      return { success: true };
    } catch (error) {
      console.error("🔍 Blockchain state debug failed:", error);
      return { success: false, error: error.message };
    }
  }

  // Get user wellness points from blockchain
  async getUserWellnessPoints(googleFitUserId) {
    try {
      const userAddress = this.getUserAddress(googleFitUserId);
      if (!userAddress) {
        throw new Error("User address not found for Google Fit user ID");
      }

      const points = await this.contract.getUserWellnessPoints(userAddress);

      return {
        success: true,
        points: {
          totalEarned: Number(points.totalEarned),
          totalSpent: Number(points.totalSpent),
          currentBalance: Number(points.currentBalance),
          lastUpdateTimestamp: Number(points.lastUpdateTimestamp),
        },
      };
    } catch (error) {
      console.error("Error getting user wellness points:", error);
      return {
        success: false,
        error: error.message,
      };
    }
  }

  // Get user active discounts from blockchain
  async getUserActiveDiscounts(googleFitUserId) {
    try {
      const userAddress = this.getUserAddress(googleFitUserId);
      if (!userAddress) {
        throw new Error("User address not found for Google Fit user ID");
      }

      const discounts = await this.contract.getUserActiveDiscounts(userAddress);

      const formattedDiscounts = discounts.map((discount) => ({
        id: Number(discount.id),
        user: discount.user,
        discountPercentage: Number(discount.discountPercentage),
        pointsSpent: Number(discount.pointsSpent),
        redemptionDate: Number(discount.redemptionDate),
        expiryDate: Number(discount.expiryDate),
        isActive: discount.isActive,
        isUsed: discount.isUsed,
        claimId: Number(discount.claimId),
      }));

      return {
        success: true,
        discounts: formattedDiscounts,
      };
    } catch (error) {
      console.error("Error getting user active discounts:", error);
      return {
        success: false,
        error: error.message,
      };
    }
  }

  // Get user insurance claims from blockchain
  async getUserClaims(googleFitUserId) {
    try {
      const userAddress = this.getUserAddress(googleFitUserId);
      if (!userAddress) {
        throw new Error("User address not found for Google Fit user ID");
      }

      const claims = await this.contract.getUserClaims(userAddress);

      console.log("📊 Raw claims from blockchain:", claims);

      const formattedClaims = claims.map((claim) => ({
        id: Number(claim.id),
        claimant: claim.claimant,
        originalAmount: Number(claim.originalAmount) / 100, // Convert from paise to rupees
        discountApplied: Number(claim.discountApplied) / 100, // Convert from paise to rupees
        finalAmount: Number(claim.finalAmount) / 100, // Convert from paise to rupees
        description: claim.description,
        submissionDate: Number(claim.claimDate) * 1000, // Convert to milliseconds
        status: this.getClaimStatusString(claim.status),
        discountId: Number(claim.discountId),
      }));

      console.log("📊 Formatted claims:", formattedClaims);

      return {
        success: true,
        claims: formattedClaims,
      };
    } catch (error) {
      console.error("Error getting user claims:", error);
      return {
        success: false,
        error: error.message,
      };
    }
  }

  // Award wellness points based on fitness data
  async awardWellnessPoints(googleFitUserId, fitnessData) {
    try {
      console.log("🎯 Starting awardWellnessPoints process...");
      console.log("  Google Fit User ID:", googleFitUserId);
      console.log("  Fitness Data:", fitnessData);

      const userAddress = this.getUserAddress(googleFitUserId);
      if (!userAddress) {
        throw new Error("User address not found for Google Fit user ID");
      }

      // Debug contract state
      console.log("🔍 Contract Debug Info:");
      console.log(
        "  Contract address:",
        this.contract.target || this.contract.address,
      );
      console.log(
        "  Contract functions:",
        Object.keys(this.contract.interface.functions),
      );
      console.log(
        "  Has awardWellnessPoints:",
        "awardWellnessPoints" in this.contract,
      );
      console.log("  Contract instance:", !!this.contract);
      console.log("  Signer instance:", !!this.signer);

      // Verify signer address matches target user address
      const signerAddress = await this.contract.signer.getAddress();
      console.log("🔗 Award Points - Address verification:", {
        signerAddress,
        targetUserAddress: userAddress,
        googleFitUserId,
        addressMatch: signerAddress.toLowerCase() === userAddress.toLowerCase(),
      });

      if (signerAddress.toLowerCase() !== userAddress.toLowerCase()) {
        throw new Error(
          `Address mismatch! MetaMask account (${signerAddress}) doesn't match mapped user address (${userAddress}). Please switch to the correct account in MetaMask.`,
        );
      }

      // Check if signer has ORACLE_ROLE
      try {
        const ORACLE_ROLE = ethers.utils.keccak256(
          ethers.utils.toUtf8Bytes("ORACLE_ROLE"),
        );
        const hasRole = await this.contract.hasRole(ORACLE_ROLE, signerAddress);
        console.log("🔐 Role Check:", {
          signerAddress,
          hasOracleRole: hasRole,
          oracleRoleHash: ORACLE_ROLE,
        });

        if (!hasRole) {
          throw new Error(
            `Signer ${signerAddress} does not have ORACLE_ROLE. Cannot award wellness points.`,
          );
        }
      } catch (roleError) {
        console.error("❌ Role check failed:", roleError);
        throw new Error("Failed to verify ORACLE_ROLE: " + roleError.message);
      }

      const { dailySteps, weeklyWorkouts, sleepHours } = fitnessData;

      // Debug: Log exact values being sent to smart contract
      const finalDailySteps = dailySteps || 0;
      const finalWeeklyWorkouts = weeklyWorkouts || 0;
      const finalSleepHours = Math.floor((sleepHours || 0) * 10);

      console.log(
        "🔧 WellnessRewardsService - Exact values sent to smart contract:",
      );
      console.log("  userAddress:", userAddress);
      console.log("  dailySteps:", finalDailySteps);
      console.log("  weeklyWorkouts:", finalWeeklyWorkouts);
      console.log("  sleepHours (multiplied by 10):", finalSleepHours);

      // Verify network connection
      const network = await this.provider.getNetwork();
      console.log("🌐 Network info:", {
        chainId: network.chainId,
        name: network.name,
      });

      // Skip gas estimation for now and use fixed gas limit
      console.log("🔍 Skipping gas estimation, using fixed gas limit...");
      const gasEstimate = 500000; // Fixed gas limit

      // Send transaction with manual gas settings
      console.log("📤 Sending transaction to blockchain...");
      const tx = await this.contract.awardWellnessPoints(
        userAddress,
        finalDailySteps,
        finalWeeklyWorkouts,
        finalSleepHours,
        {
          gasLimit: gasEstimate,
          gasPrice: ethers.utils.parseUnits("20", "gwei"), // Fixed for ethers v5
        },
      );

      console.log("📋 Transaction sent:", tx.hash);

      const receipt = await tx.wait();

      // Parse events to get awarded points
      const event = receipt.logs.find((log) => {
        try {
          const parsed = this.contract.interface.parseLog(log);
          console.log("📡 Event found:", parsed.name, parsed.args);
          return parsed.name === "PointsEarned";
        } catch (e) {
          return false;
        }
      });

      let pointsAwarded = 0;
      if (event) {
        const parsed = this.contract.interface.parseLog(event);
        pointsAwarded = Number(parsed.args.points);
      }

      return {
        success: true,
        pointsAwarded,
        transactionHash: tx.hash,
        blockNumber: receipt.blockNumber,
      };
    } catch (error) {
      console.error("Error awarding wellness points:", error);

      // Provide more detailed error information
      let errorMessage = error.message;

      if (error.code === "NETWORK_ERROR") {
        errorMessage =
          "Network connection error. Please check if the blockchain network is running.";
      } else if (error.code === "UNPREDICTABLE_GAS_LIMIT") {
        errorMessage =
          "Gas estimation failed. The transaction may fail or require manual gas limit.";
      } else if (error.code === -32603) {
        errorMessage =
          "Internal JSON-RPC error. Please check network connection and try again.";
      } else if (error.reason) {
        errorMessage = error.reason;
      }

      console.error("Detailed error info:", {
        code: error.code,
        reason: error.reason,
        message: error.message,
        data: error.data,
      });

      return {
        success: false,
        error: errorMessage,
      };
    }
  }

  // Redeem premium discount
  async redeemPremiumDiscount(googleFitUserId) {
    try {
      const userAddress = this.getUserAddress(googleFitUserId);
      if (!userAddress) {
        throw new Error("User address not found for Google Fit user ID");
      }

      // Verify network and signer
      const network = await this.provider.getNetwork();
      const signer = this.contract.signer;
      const signerAddress = await signer.getAddress();

      console.log("🔗 Network verification:", {
        chainId: network.chainId,
        expectedChainId: 10, // Quorum dev mode network
        signerAddress,
        targetUserAddress: userAddress,
        googleFitUserId,
        addressMappingCorrect:
          signerAddress.toLowerCase() === userAddress.toLowerCase(),
        networkMatch: network.chainId === 10,
      });

      // Verify we're on the correct network (Quorum dev mode uses chainId 10)
      if (network.chainId !== 10) {
        throw new Error(
          `Wrong network! Please connect to HealthChain Quorum network (Chain ID: 10). Current: ${network.chainId}`,
        );
      }

      // Critical: Verify the signer address matches the target user address
      if (signerAddress.toLowerCase() !== userAddress.toLowerCase()) {
        throw new Error(
          `Address mismatch! MetaMask account (${signerAddress}) doesn't match mapped user address (${userAddress}). Please switch to the correct account in MetaMask.`,
        );
      }

      // Check current balance before redemption
      const currentPoints =
        await this.contract.getUserWellnessPoints(userAddress);
      console.log("💰 Current points before redemption:", {
        totalEarned: Number(currentPoints.totalEarned),
        totalSpent: Number(currentPoints.totalSpent),
        currentBalance: Number(currentPoints.currentBalance),
      });

      if (Number(currentPoints.currentBalance) < 100) {
        throw new Error(
          `Insufficient points. You have ${Number(currentPoints.currentBalance)} points but need 100 points to redeem a 5% premium discount.`,
        );
      }

      // Smart contract uses msg.sender, so we don't pass userAddress as parameter
      console.log("💰 Redeeming premium discount for user:", userAddress);

      // Try redemption with manual gas settings first, fallback to auto if needed
      let tx;
      try {
        tx = await this.contract.redeemPremiumDiscount({
          gasLimit: 300000, // Set a manual gas limit
          gasPrice: ethers.utils.parseUnits("20", "gwei"), // Fixed for ethers v5
        });
      } catch (gasError) {
        console.log("Manual gas failed, trying with auto gas estimation...");
        tx = await this.contract.redeemPremiumDiscount();
      }

      console.log("Transaction sent:", tx.hash);
      const receipt = await tx.wait();

      // Parse events to get discount ID
      const event = receipt.logs.find((log) => {
        try {
          const parsed = this.contract.interface.parseLog(log);
          console.log("📡 Discount event found:", parsed.name, parsed.args);
          return parsed.name === "DiscountRedeemed";
        } catch (e) {
          return false;
        }
      });

      let discountId = 0;
      if (event) {
        const parsed = this.contract.interface.parseLog(event);
        discountId = Number(parsed.args.discountId);
      }

      return {
        success: true,
        discountId,
        message: "5% premium discount successfully redeemed!",
        transactionHash: tx.hash,
        blockNumber: receipt.blockNumber,
      };
    } catch (error) {
      console.error("Error redeeming premium discount:", error);

      // Log more details about the error
      if (error.reason) {
        console.error("Error reason:", error.reason);
      }
      if (error.code) {
        console.error("Error code:", error.code);
      }
      if (error.transaction) {
        console.error("Failed transaction:", error.transaction);
      }

      return {
        success: false,
        error: error.message || error.reason || "Unknown error occurred",
      };
    }
  }

  // Submit insurance claim
  async submitInsuranceClaim(googleFitUserId, claimData) {
    try {
      const userAddress = this.getUserAddress(googleFitUserId);
      if (!userAddress) {
        throw new Error("User address not found for Google Fit user ID");
      }

      const { claimAmount, description, discountId } = claimData;

      console.log("💰 Submitting insurance claim:", {
        claimAmount: Math.floor(claimAmount * 100),
        description,
        discountId: discountId || 0,
      });

      const tx = await this.contract.submitInsuranceClaim(
        Math.floor(claimAmount * 100), // Convert to cents/paise
        description,
        discountId || 0,
      );

      const receipt = await tx.wait();

      // Parse events to get claim ID
      const event = receipt.logs.find((log) => {
        try {
          const parsed = this.contract.interface.parseLog(log);
          console.log("📡 Claim event found:", parsed.name, parsed.args);
          return parsed.name === "ClaimSubmitted";
        } catch (e) {
          return false;
        }
      });

      let claimId = 0;
      let finalAmount = claimAmount;
      if (event) {
        const parsed = this.contract.interface.parseLog(event);
        claimId = Number(parsed.args.claimId);
        finalAmount = Number(parsed.args.finalAmount) / 100; // Convert back from cents
      }

      return {
        success: true,
        claimId,
        finalAmount,
        message: "Insurance claim submitted successfully!",
        transactionHash: tx.hash,
        blockNumber: receipt.blockNumber,
      };
    } catch (error) {
      console.error("Error submitting insurance claim:", error);
      return {
        success: false,
        error: error.message,
      };
    }
  }

  // Helper function to convert claim status number to string
  getClaimStatusString(status) {
    const statusMap = {
      0: "Pending",
      1: "Approved",
      2: "Rejected",
      3: "Paid",
    };
    return statusMap[status] || "Unknown";
  }

  // Get dashboard data (combines all user data)
  async getDashboardData(googleFitUserId) {
    try {
      const [pointsResult, discountsResult, claimsResult] = await Promise.all([
        this.getUserWellnessPoints(googleFitUserId),
        this.getUserActiveDiscounts(googleFitUserId),
        this.getUserClaims(googleFitUserId),
      ]);

      if (
        pointsResult.success &&
        discountsResult.success &&
        claimsResult.success
      ) {
        const totalSavings = claimsResult.claims.reduce(
          (sum, claim) => sum + claim.discountApplied,
          0,
        );
        const activeClaims = claimsResult.claims.filter(
          (claim) => claim.status === "Pending" || claim.status === "Approved",
        ).length;

        return {
          success: true,
          data: {
            points: pointsResult.points,
            activeDiscounts: discountsResult.discounts,
            recentClaims: claimsResult.claims.slice(0, 5), // Last 5 claims
            summary: {
              totalPointsEarned: pointsResult.points.totalEarned,
              currentBalance: pointsResult.points.currentBalance,
              totalSavings,
              activeClaims,
              activeDiscounts: discountsResult.discounts.length,
            },
          },
        };
      } else {
        return {
          success: false,
          error: "Failed to get dashboard data from blockchain",
        };
      }
    } catch (error) {
      console.error("Error getting dashboard data:", error);
      return {
        success: false,
        error: error.message,
      };
    }
  }
}

export default WellnessRewardsService;
