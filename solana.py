"""Solana grounding: verify token mints on-chain via public RPC, and anchor
decision-report hashes on devnet with the Memo program (free, no real funds)."""
import hashlib, json, os, requests

RPC = os.environ.get("SOLANA_RPC", "https://api.mainnet-beta.solana.com")
DEVNET = "https://api.devnet.solana.com"
KEYPATH = os.path.expanduser("~/.longtail/devnet-key.json")

def rpc(url, method, params):
    r = requests.post(url, json={"jsonrpc": "2.0", "id": 1, "method": method, "params": params}, timeout=30)
    r.raise_for_status()
    return r.json().get("result")

def mint_info(mint):
    """Return on-chain mint facts (decimals, supply) or None if not a mint."""
    res = rpc(RPC, "getAccountInfo", [mint, {"encoding": "jsonParsed"}])
    if not res or not res.get("value"):
        return None
    info = (res["value"].get("data") or {}).get("parsed", {}).get("info", {})
    if "decimals" not in info:
        return None
    return {"mint": mint, "decimals": info["decimals"], "supply": info.get("supply"),
            "mint_authority": info.get("mintAuthority"), "freeze_authority": info.get("freezeAuthority")}

def _keypair():
    from solders.keypair import Keypair
    if os.path.exists(KEYPATH):
        return Keypair.from_bytes(bytes(json.load(open(KEYPATH))))
    kp = Keypair()
    os.makedirs(os.path.dirname(KEYPATH), exist_ok=True)
    json.dump(list(bytes(kp)), open(KEYPATH, "w"))
    os.chmod(KEYPATH, 0o600)
    return kp

def anchor_hash(report_hash):
    """Post the report hash as a devnet Memo transaction; returns signature."""
    from solders.keypair import Keypair
    from solders.pubkey import Pubkey
    from solders.transaction import Transaction
    from solders.instruction import Instruction
    from solders.message import Message
    from solders.hash import Hash
    kp = _keypair()
    bal = rpc(DEVNET, "getBalance", [str(kp.pubkey())]) or {}
    if (bal.get("value") or 0) < 100000:
        rpc(DEVNET, "requestAirdrop", [str(kp.pubkey()), 1_000_000_000])
    blockhash = rpc(DEVNET, "getLatestBlockhash", [])["value"]["blockhash"]
    memo = Instruction(Pubkey.from_string("MemoSq4gqABAXKb96qnH8TysNcWxMyWCqXgDLGmfcHr"), [],
                       f"longtail-sentinel:{report_hash}".encode())
    msg = Message.new_with_blockhash([memo], kp.pubkey(), Hash.from_string(blockhash))
    tx = Transaction([kp], msg, Hash.from_string(blockhash))
    sig = rpc(DEVNET, "sendTransaction", [bytes(tx).hex(), {"encoding": "hex"}])
    return sig
