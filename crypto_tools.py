import base64
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2
from cryptography.hazmat.backends import default_backend
import os

class CryptoTools:
    def __init__(self):
        self.key = self.generate_key()
        self.cipher = Fernet(self.key)
    
    def generate_key(self):
        from config import Config
        password = Config.AES_KEY.encode()
        salt = b'cybersecurity_bot_salt_2024'
        
        kdf = PBKDF2(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
            backend=default_backend()
        )
        key = base64.urlsafe_b64encode(kdf.derive(password))
        return key
    
    def encrypt_text(self, text):
        try:
            encrypted = self.cipher.encrypt(text.encode())
            encrypted_b64 = base64.urlsafe_b64encode(encrypted).decode()
            
            result = f"🔒 **Text Encrypted**\n\n"
            result += f"Encrypted: `{encrypted_b64}`\n\n"
            result += "⚠️ **Note:** Save this encrypted text safely!\n"
            result += "Use /decrypt command to decrypt it."
            
            return result
        
        except Exception as e:
            return f"❌ Error: {str(e)}"
    
    def decrypt_text(self, encrypted_text):
        try:
            encrypted = base64.urlsafe_b64decode(encrypted_text.encode())
            decrypted = self.cipher.decrypt(encrypted).decode()
            
            result = f"🔓 **Text Decrypted**\n\n"
            result += f"Decrypted: `{decrypted}`\n"
            
            return result
        
        except Exception as e:
            return f"❌ Error: Invalid encrypted text or wrong key!"
    
    def base64_encode(self, text):
        try:
            encoded = base64.b64encode(text.encode()).decode()
            
            result = f"🔑 **Base64 Encoded**\n\n"
            result += f"Encoded: `{encoded}`\n"
            
            return result
        
        except Exception as e:
            return f"❌ Error: {str(e)}"
    
    def base64_decode(self, text):
        try:
            decoded = base64.b64decode(text.encode()).decode()
            
            result = f"🔐 **Base64 Decoded**\n\n"
            result += f"Decoded: `{decoded}`\n"
            
            return result
        
        except Exception as e:
            return f"❌ Error: Invalid Base64 string!"
    
    def caesar_cipher(self, text, shift):
        result_text = ""
        
        for char in text:
            if char.isalpha():
                ascii_offset = 65 if char.isupper() else 97
                shifted = (ord(char) - ascii_offset + shift) % 26
                result_text += chr(shifted + ascii_offset)
            else:
                result_text += char
        
        return result_text
    
    def rot13(self, text):
        return self.caesar_cipher(text, 13)
