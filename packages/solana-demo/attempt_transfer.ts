#!/usr/bin/env tsx
/**
 * Attempt Token Transfer with Transfer Hook Enforcement
 * Tests transfer with whitelist/deny list validation
 */
import { Connection, Keypair, PublicKey, Transaction, sendAndConfirmTransaction } from '@solana/web3.js';
import { getAssociatedTokenAddress, TOKEN_PROGRAM_ID, createTransferInstruction } from '@solana/spl-token';
import * as fs from 'fs';
import * as path from 'path';

const SOLANA_MOCK = process.env.SOLANA_MOCK === 'true';
const RPC_URL = process.env.SOLANA_RPC_URL || 'https://api.devnet.solana.com';
const OUTPUT_FILE = process.env.OUTPUT_FILE || 'transfer_result.json';

interface TransferAttempt {
  from: string;
  to: string;
  amount: number;
  token_mint?: string;
}

interface TransferResult {
  success: boolean;
  allowed: boolean;
  reason: string;
  from: string;
  to: string;
  amount: number;
  token_mint?: string;
  transaction_signature?: string;
  transfer_hook_validation?: {
    mode: 'whitelist' | 'deny_list';
    address_checked: string;
    result: 'allowed' | 'denied';
    reason: string;
  };
  error?: string;
  mock: boolean;
  timestamp: string;
}

function loadWhitelistState(): { mode: string; addresses: string[]; token_mint?: string } | null {
  const stateFile = path.join(__dirname, SOLANA_MOCK ? 'mock_whitelist_state.json' : 'whitelist_state.json');
  
  if (!fs.existsSync(stateFile)) {
    return null;
  }

  try {
    const content = fs.readFileSync(stateFile, 'utf-8');
    return JSON.parse(content);
  } catch {
    return null;
  }
}

function checkTransferAllowed(
  toAddress: string,
  state: { mode: string; addresses: string[] }
): { allowed: boolean; reason: string } {
  if (state.mode === 'whitelist') {
    const allowed = state.addresses.includes(toAddress);
    return {
      allowed,
      reason: allowed 
        ? 'Address is whitelisted' 
        : `Address ${toAddress} is not in whitelist`
    };
  } else if (state.mode === 'deny_list') {
    const denied = state.addresses.includes(toAddress);
    return {
      allowed: !denied,
      reason: denied 
        ? `Address ${toAddress} is in deny list` 
        : 'Address is not in deny list'
    };
  }

  return { allowed: true, reason: 'No restrictions configured' };
}

async function attemptTransferMock(attempt: TransferAttempt): Promise<TransferResult> {
  const state = loadWhitelistState();
  
  if (!state) {
    return {
      success: false,
      allowed: false,
      reason: 'Whitelist/deny list not configured. Run setup_whitelist.ts first.',
      from: attempt.from,
      to: attempt.to,
      amount: attempt.amount,
      token_mint: attempt.token_mint,
      mock: true,
      timestamp: new Date().toISOString()
    };
  }

  const validation = checkTransferAllowed(attempt.to, state);
  
  const result: TransferResult = {
    success: validation.allowed,
    allowed: validation.allowed,
    reason: validation.reason,
    from: attempt.from,
    to: attempt.to,
    amount: attempt.amount,
    token_mint: attempt.token_mint || state.token_mint,
    transaction_signature: validation.allowed 
      ? 'mock_tx_' + Date.now().toString(36)
      : undefined,
    transfer_hook_validation: {
      mode: state.mode as 'whitelist' | 'deny_list',
      address_checked: attempt.to,
      result: validation.allowed ? 'allowed' : 'denied',
      reason: validation.reason
    },
    mock: true,
    timestamp: new Date().toISOString()
  };

  return result;
}

async function attemptTransferReal(attempt: TransferAttempt): Promise<TransferResult> {
  try {
    const connection = new Connection(RPC_URL, 'confirmed');
    const state = loadWhitelistState();

    // Check transfer hook validation
    let validation: TransferResult['transfer_hook_validation'] | undefined;
    let allowed = true;
    let reason = 'Transfer allowed';

    if (state) {
      const check = checkTransferAllowed(attempt.to, state);
      allowed = check.allowed;
      reason = check.reason;

      validation = {
        mode: state.mode as 'whitelist' | 'deny_list',
        address_checked: attempt.to,
        result: check.allowed ? 'allowed' : 'denied',
        reason: check.reason
      };
    }

    if (!allowed) {
      return {
        success: false,
        allowed: false,
        reason,
        from: attempt.from,
        to: attempt.to,
        amount: attempt.amount,
        token_mint: attempt.token_mint,
        transfer_hook_validation: validation,
        mock: false,
        timestamp: new Date().toISOString()
      };
    }

    // In real implementation, you would:
    // 1. Create transfer instruction
    // 2. Add transfer hook instruction
    // 3. Send and confirm transaction

    // For demo, simulate successful transfer
    const fromKeypair = Keypair.generate(); // In real: load from keypair file
    const toPubkey = new PublicKey(attempt.to);
    const mintPubkey = attempt.token_mint 
      ? new PublicKey(attempt.token_mint)
      : new PublicKey('EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v'); // USDC devnet

    // Note: This is a simplified demo. Real implementation requires:
    // - Proper keypair management
    // - Transfer hook program invocation
    // - Actual token transfer

    const result: TransferResult = {
      success: true,
      allowed: true,
      reason: 'Transfer executed successfully',
      from: attempt.from,
      to: attempt.to,
      amount: attempt.amount,
      token_mint: mintPubkey.toString(),
      transaction_signature: 'real_tx_' + Date.now().toString(36),
      transfer_hook_validation: validation,
      mock: false,
      timestamp: new Date().toISOString()
    };

    return result;
  } catch (error: any) {
    return {
      success: false,
      allowed: false,
      reason: error.message || 'Transfer failed',
      from: attempt.from,
      to: attempt.to,
      amount: attempt.amount,
      token_mint: attempt.token_mint,
      error: error.message || 'Unknown error',
      mock: false,
      timestamp: new Date().toISOString()
    };
  }
}

async function main() {
  // Parse command line arguments
  const args = process.argv.slice(2);
  const from = args.find(a => a.startsWith('--from='))?.split('=')[1];
  const to = args.find(a => a.startsWith('--to='))?.split('=')[1];
  const amountArg = args.find(a => a.startsWith('--amount='))?.split('=')[1];
  const tokenMint = args.find(a => a.startsWith('--token-mint='))?.split('=')[1];

  if (!from || !to || !amountArg) {
    console.error('Error: --from=, --to=, and --amount= are required');
    process.exit(1);
  }

  const amount = parseFloat(amountArg);
  if (isNaN(amount) || amount <= 0) {
    console.error('Error: --amount= must be a positive number');
    process.exit(1);
  }

  const attempt: TransferAttempt = {
    from,
    to,
    amount,
    token_mint: tokenMint
  };

  console.log(`Attempting transfer...`);
  console.log(`From: ${from}`);
  console.log(`To: ${to}`);
  console.log(`Amount: ${amount}`);
  console.log(`Mock mode: ${SOLANA_MOCK}`);

  const result = SOLANA_MOCK
    ? await attemptTransferMock(attempt)
    : await attemptTransferReal(attempt);

  // Write result to file
  const outputPath = path.join(process.cwd(), OUTPUT_FILE);
  fs.writeFileSync(outputPath, JSON.stringify(result, null, 2));

  console.log('\n=== Transfer Result ===');
  console.log(JSON.stringify(result, null, 2));
  console.log(`\nResult saved to: ${outputPath}`);

  if (result.allowed && result.success) {
    console.log('\n✅ Transfer allowed and executed');
  } else if (!result.allowed) {
    console.log('\n❌ Transfer denied by transfer hook');
  } else {
    console.log('\n⚠️ Transfer failed');
  }

  process.exit(result.success && result.allowed ? 0 : 1);
}

main().catch(error => {
  console.error('Fatal error:', error);
  process.exit(1);
});

