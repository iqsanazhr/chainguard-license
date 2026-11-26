from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import (
    Ed25519PrivateKey,
    Ed25519PublicKey,
)


def canonical_json_bytes(data: Any) -> bytes:
    """Deterministic UTF-8 JSON serialization for hashing and Ed25519 signing."""
    return json.dumps(
        data,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode("utf-8")


def sha256_hex(data: bytes | str) -> str:
    raw = data.encode("utf-8") if isinstance(data, str) else data
    return hashlib.sha256(raw).hexdigest()


class CryptoService:
    """Manages persistent Ed25519 vendor authority keys and deterministic signing."""

    def __init__(self, keys_dir: Path) -> None:
        self.keys_dir = keys_dir
        self.keys_dir.mkdir(parents=True, exist_ok=True)
        self.private_key_path = self.keys_dir / "vendor_private.pem"
        self.public_key_path = self.keys_dir / "vendor_public.pem"
        self._private_key, self._public_key = self._load_or_generate_keys()

    def _load_or_generate_keys(self) -> tuple[Ed25519PrivateKey, Ed25519PublicKey]:
        if self.private_key_path.exists() and self.public_key_path.exists():
            priv = serialization.load_pem_private_key(
                self.private_key_path.read_bytes(),
                password=None,
            )
            pub = serialization.load_pem_public_key(self.public_key_path.read_bytes())
            if not isinstance(priv, Ed25519PrivateKey) or not isinstance(
                pub, Ed25519PublicKey
            ):
                raise RuntimeError("Stored key files are not valid Ed25519 keys.")
            return priv, pub

        priv = Ed25519PrivateKey.generate()
        pub = priv.public_key()

        priv_pem = priv.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=serialization.NoEncryption(),
        )
        pub_pem = pub.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo,
        )

        self.private_key_path.write_bytes(priv_pem)
        self.public_key_path.write_bytes(pub_pem)
        return priv, pub

    @property
    def public_key_hex(self) -> str:
        raw = self._public_key.public_bytes(
            encoding=serialization.Encoding.Raw,
            format=serialization.PublicFormat.Raw,
        )
        return raw.hex()

    @property
    def public_key_pem(self) -> str:
        return self.public_key_path.read_text(encoding="utf-8")

    def sign_dict(self, data: dict[str, Any]) -> str:
        message = canonical_json_bytes(data)
        return self._private_key.sign(message).hex()

    def verify_dict(
        self,
        data: dict[str, Any],
        signature_hex: str,
        public_key_hex: str | None = None,
    ) -> bool:
        try:
            sig_bytes = bytes.fromhex(signature_hex)
            message = canonical_json_bytes(data)
            if public_key_hex:
                pub = Ed25519PublicKey.from_public_bytes(bytes.fromhex(public_key_hex))
            else:
                pub = self._public_key
            pub.verify(sig_bytes, message)
            return True
        except (ValueError, InvalidSignature):
            return False
