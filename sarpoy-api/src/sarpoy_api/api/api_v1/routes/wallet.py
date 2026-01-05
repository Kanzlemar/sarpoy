from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from solders.pubkey import Pubkey

from ....core.solana import get_solana_client, validate_solana_address
from ....schemas.auth import AuthUserResponse, NonceResponse, VerifyRequest, VerifyResponse
from ....schemas.wallet import WalletBalance
from ....services.auth import (
    AuthError,
    create_access_token,
    create_nonce_message,
    generate_nonce,
    get_current_address,
    get_or_create_user,
    verify_signature,
)

router = APIRouter(tags=["wallet"])


@router.get("/{address}/balance", response_model=WalletBalance)
async def get_wallet_balance(address: str) -> WalletBalance:
    """Get the SOL balance for a wallet address."""
    if not validate_solana_address(address):
        raise HTTPException(status_code=400, detail="Invalid Solana address")

    client = get_solana_client()
    try:
        balance = client.get_balance(Pubkey.from_string(address))
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    return WalletBalance(address=address, balance=balance.value / 1_000_000_000)


@router.get("/auth/nonce/{address}", response_model=NonceResponse)
async def get_auth_nonce(address: str) -> NonceResponse:
    """
    Get a nonce to sign for authentication.

    The frontend should use the wallet adapter to sign the returned message
    with the user's wallet, then submit the signature to /wallet/auth/verify.
    """
    if not validate_solana_address(address):
        raise HTTPException(status_code=400, detail="Invalid Solana address")

    nonce = generate_nonce(address)
    message = create_nonce_message(address, nonce)

    return NonceResponse(
        address=address,
        nonce=nonce,
        message=message,
        expires_in=300,  # 5 minutes
    )


@router.post("/auth/verify", response_model=VerifyResponse)
async def verify_auth(verify_request: VerifyRequest) -> VerifyResponse:
    """
    Verify a signed message and return a JWT access token.

    The frontend should use the wallet adapter to sign the message
    returned by /wallet/auth/nonce/{address}, then submit here.
    """
    if not validate_solana_address(verify_request.address):
        raise HTTPException(status_code=400, detail="Invalid Solana address")

    # Verify the signature
    is_valid = verify_signature(
        verify_request.address,
        verify_request.nonce,
        verify_request.signature,
    )

    if not is_valid:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid signature",
        )

    # Create the access token
    access_token = create_access_token(verify_request.address)

    return VerifyResponse(
        access_token=access_token,
        token_type="bearer",
        expires_in=86400,  # 24 hours
    )


@router.get("/auth/me", response_model=AuthUserResponse)
async def get_current_user(address: str = Depends(get_current_address)) -> AuthUserResponse:
    """
    Get the current authenticated user.

    Requires a valid JWT token in the Authorization header:
    Authorization: Bearer <token>
    """
    try:
        user = await get_or_create_user(address)
        return AuthUserResponse(
            id=user.id,
            address=user.address,
            username=user.username,
        )
    except AuthError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e),
        )


__all__ = ["router"]
