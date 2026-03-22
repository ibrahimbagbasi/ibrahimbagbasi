"""Encryption service for secure credential storage"""
import os
import base64
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.backends import default_backend
from typing import Dict, Any, Optional

class EncryptionService:
    """AES-256 encryption for sensitive credentials"""
    
    def __init__(self):
        self.master_key = os.environ.get("ENCRYPTION_MASTER_KEY")
        if not self.master_key:
            raise ValueError("ENCRYPTION_MASTER_KEY not found in environment")
        
        # Derive encryption key from master key
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=b'signalforge_salt_v1',  # Static salt for deterministic key derivation
            iterations=100000,
            backend=default_backend()
        )
        key = base64.urlsafe_b64encode(kdf.derive(self.master_key.encode()))
        self.cipher = Fernet(key)
    
    def encrypt_string(self, plain_text: str) -> str:
        """Encrypt a single string"""
        if not plain_text:
            return ""
        encrypted = self.cipher.encrypt(plain_text.encode())
        return base64.urlsafe_b64encode(encrypted).decode()
    
    def decrypt_string(self, encrypted_text: str) -> str:
        """Decrypt a single string"""
        if not encrypted_text:
            return ""
        try:
            decoded = base64.urlsafe_b64decode(encrypted_text.encode())
            decrypted = self.cipher.decrypt(decoded)
            return decrypted.decode()
        except Exception as e:
            raise ValueError(f"Decryption failed: {str(e)}")
    
    def encrypt_credentials(self, credentials: Dict[str, Any]) -> Dict[str, str]:
        """Encrypt a dictionary of credentials"""
        encrypted = {}
        for key, value in credentials.items():
            if value and isinstance(value, str):
                encrypted[key] = self.encrypt_string(value)
            elif value:
                encrypted[key] = self.encrypt_string(str(value))
        return encrypted
    
    def decrypt_credentials(self, encrypted_credentials: Dict[str, str]) -> Dict[str, str]:
        """Decrypt a dictionary of credentials"""
        decrypted = {}
        for key, value in encrypted_credentials.items():
            if value:
                try:
                    decrypted[key] = self.decrypt_string(value)
                except Exception:
                    decrypted[key] = None
        return decrypted
    
    def mask_secret(self, secret: Optional[str], visible_chars: int = 4) -> str:
        """Mask secret for UI display"""
        if not secret or len(secret) < visible_chars:
            return "••••••••" if secret else ""
        return secret[:visible_chars] + "•" * (len(secret) - visible_chars)

# Global instance
encryption_service = EncryptionService()
