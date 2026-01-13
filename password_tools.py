import hashlib
import secrets
import string
import re

class PasswordTools:
    def generate_password(self, length=16):
        if length < 8:
            length = 8
        if length > 128:
            length = 128
        
        chars = string.ascii_letters + string.digits + string.punctuation
        password = ''.join(secrets.choice(chars) for _ in range(length))
        
        result = f"🔐 **Password Generated**\n\n"
        result += f"Password: `{password}`\n"
        result += f"Length: {length} characters\n\n"
        result += "⚠️ **Security Tips:**\n"
        result += "• Store securely\n"
        result += "• Never share\n"
        result += "• Use password manager\n"
        
        return result
    
    def check_strength(self, password):
        score = 0
        feedback = []
        
        if len(password) >= 8:
            score += 1
        else:
            feedback.append("❌ Too short (min 8 chars)")
        
        if len(password) >= 12:
            score += 1
        
        if re.search(r'[a-z]', password):
            score += 1
        else:
            feedback.append("❌ Add lowercase letters")
        
        if re.search(r'[A-Z]', password):
            score += 1
        else:
            feedback.append("❌ Add uppercase letters")
        
        if re.search(r'\d', password):
            score += 1
        else:
            feedback.append("❌ Add numbers")
        
        if re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
            score += 1
        else:
            feedback.append("❌ Add special characters")
        
        if len(password) >= 16:
            score += 1
        
        common_passwords = ['password', '123456', 'qwerty', 'admin', 'letmein']
        if password.lower() in common_passwords:
            score = 0
            feedback.append("❌ Common password detected!")
        
        strength_levels = {
            0: "💀 Very Weak",
            1: "🔴 Weak",
            2: "🔴 Weak",
            3: "🟠 Moderate",
            4: "🟡 Good",
            5: "🟢 Strong",
            6: "🟢 Strong",
            7: "💪 Very Strong"
        }
        
        strength = strength_levels.get(score, "Unknown")
        
        result = f"💪 **Password Strength Analysis**\n\n"
        result += f"Strength: {strength}\n"
        result += f"Score: {score}/7\n"
        result += f"Length: {len(password)} characters\n\n"
        
        if feedback:
            result += "**Suggestions:**\n"
            for item in feedback:
                result += f"{item}\n"
        else:
            result += "✅ Excellent password!\n"
        
        return result
    
    def generate_hash(self, text, hash_type):
        try:
            hash_type = hash_type.lower()
            
            if hash_type == 'md5':
                hash_obj = hashlib.md5(text.encode())
            elif hash_type == 'sha1':
                hash_obj = hashlib.sha1(text.encode())
            elif hash_type == 'sha256':
                hash_obj = hashlib.sha256(text.encode())
            elif hash_type == 'sha512':
                hash_obj = hashlib.sha512(text.encode())
            else:
                return "❌ Invalid hash type! Use: md5, sha1, sha256, sha512"
            
            hash_value = hash_obj.hexdigest()
            
            result = f"🔨 **Hash Generated**\n\n"
            result += f"Type: {hash_type.upper()}\n"
            result += f"Hash: `{hash_value}`\n\n"
            result += f"⚠️ Note: MD5 and SHA1 are not secure for passwords!"
            
            return result
        
        except Exception as e:
            return f"❌ Error: {str(e)}"
