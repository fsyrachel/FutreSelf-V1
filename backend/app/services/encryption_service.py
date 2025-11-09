"""数据加密服务 - 用于PII字段加密

使用 Fernet 对称加密（AES-128）
基于 cryptography 库

参考: https://cryptography.io/en/latest/fernet/
"""

from cryptography.fernet import Fernet, InvalidToken
from typing import Any, Dict, Optional
import json
import base64
import logging
import os

from app.core.config import settings

logger = logging.getLogger(__name__)


class EncryptionService:
    """数据加密/解密服务"""
    
    def __init__(self):
        """初始化加密服务
        
        从环境变量读取加密密钥。
        如果未设置，则生成新密钥（仅开发环境）。
        """
        encryption_key = getattr(settings, 'ENCRYPTION_KEY', None)
        
        if not encryption_key:
            logger.warning("ENCRYPTION_KEY not set, generating new key (DEV ONLY!)")
            encryption_key = Fernet.generate_key().decode()
            logger.warning(f"Generated encryption key: {encryption_key}")
            logger.warning("Add this to your .env file: ENCRYPTION_KEY={encryption_key}")
        
        # 确保密钥是bytes类型
        if isinstance(encryption_key, str):
            encryption_key = encryption_key.encode()
        
        try:
            self.cipher = Fernet(encryption_key)
            logger.info("Encryption service initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize encryption service: {e}")
            raise
    
    def encrypt_string(self, plaintext: str) -> str:
        """加密字符串
        
        Args:
            plaintext: 明文字符串
            
        Returns:
            加密后的字符串（Base64编码）
        """
        if not plaintext:
            return ""
        
        try:
            # 转换为bytes
            plaintext_bytes = plaintext.encode('utf-8')
            
            # 加密
            encrypted_bytes = self.cipher.encrypt(plaintext_bytes)
            
            # 返回Base64编码的字符串
            return encrypted_bytes.decode('utf-8')
        
        except Exception as e:
            logger.error(f"Failed to encrypt string: {e}")
            raise
    
    def decrypt_string(self, ciphertext: str) -> str:
        """解密字符串
        
        Args:
            ciphertext: 密文字符串（Base64编码）
            
        Returns:
            解密后的明文字符串
        """
        if not ciphertext:
            return ""
        
        try:
            # 转换为bytes
            ciphertext_bytes = ciphertext.encode('utf-8')
            
            # 解密
            plaintext_bytes = self.cipher.decrypt(ciphertext_bytes)
            
            # 返回字符串
            return plaintext_bytes.decode('utf-8')
        
        except InvalidToken:
            logger.error("Invalid encryption token - data may be corrupted or key changed")
            raise ValueError("Failed to decrypt data - invalid encryption key")
        except Exception as e:
            logger.error(f"Failed to decrypt string: {e}")
            raise
    
    def encrypt_json(self, data: Dict[str, Any]) -> str:
        """加密JSON对象
        
        Args:
            data: 要加密的字典
            
        Returns:
            加密后的字符串
        """
        if not data:
            return ""
        
        try:
            # 序列化为JSON字符串
            json_string = json.dumps(data, ensure_ascii=False)
            
            # 加密
            return self.encrypt_string(json_string)
        
        except Exception as e:
            logger.error(f"Failed to encrypt JSON: {e}")
            raise
    
    def decrypt_json(self, ciphertext: str) -> Dict[str, Any]:
        """解密JSON对象
        
        Args:
            ciphertext: 加密的字符串
            
        Returns:
            解密后的字典
        """
        if not ciphertext:
            return {}
        
        try:
            # 解密为字符串
            json_string = self.decrypt_string(ciphertext)
            
            # 反序列化为字典
            return json.loads(json_string)
        
        except Exception as e:
            logger.error(f"Failed to decrypt JSON: {e}")
            raise
    
    def encrypt_dict_fields(
        self, 
        data: Dict[str, Any], 
        fields_to_encrypt: list[str]
    ) -> Dict[str, Any]:
        """加密字典中的指定字段
        
        Args:
            data: 原始数据字典
            fields_to_encrypt: 需要加密的字段名列表
            
        Returns:
            包含加密字段的新字典
        """
        encrypted_data = data.copy()
        
        for field in fields_to_encrypt:
            if field in encrypted_data and encrypted_data[field]:
                value = encrypted_data[field]
                
                # 根据类型选择加密方法
                if isinstance(value, str):
                    encrypted_data[field] = self.encrypt_string(value)
                elif isinstance(value, dict):
                    encrypted_data[field] = self.encrypt_json(value)
                else:
                    # 其他类型转为字符串
                    encrypted_data[field] = self.encrypt_string(str(value))
        
        return encrypted_data
    
    def decrypt_dict_fields(
        self, 
        data: Dict[str, Any], 
        fields_to_decrypt: list[str],
        json_fields: list[str] = None
    ) -> Dict[str, Any]:
        """解密字典中的指定字段
        
        Args:
            data: 加密的数据字典
            fields_to_decrypt: 需要解密的字段名列表
            json_fields: 需要解析为JSON的字段名列表（可选）
            
        Returns:
            包含解密字段的新字典
        """
        decrypted_data = data.copy()
        json_fields = json_fields or []
        
        for field in fields_to_decrypt:
            if field in decrypted_data and decrypted_data[field]:
                value = decrypted_data[field]
                
                # 根据字段类型选择解密方法
                if field in json_fields:
                    decrypted_data[field] = self.decrypt_json(value)
                else:
                    decrypted_data[field] = self.decrypt_string(value)
        
        return decrypted_data


# 单例实例
encryption_service = EncryptionService()


# 便捷函数
def encrypt_pii_data(data: Dict[str, Any], pii_fields: list[str]) -> Dict[str, Any]:
    """加密PII数据的便捷函数
    
    Args:
        data: 原始数据
        pii_fields: PII字段列表
        
    Returns:
        加密后的数据
    """
    return encryption_service.encrypt_dict_fields(data, pii_fields)


def decrypt_pii_data(
    data: Dict[str, Any], 
    pii_fields: list[str],
    json_fields: list[str] = None
) -> Dict[str, Any]:
    """解密PII数据的便捷函数
    
    Args:
        data: 加密的数据
        pii_fields: PII字段列表
        json_fields: JSON字段列表
        
    Returns:
        解密后的数据
    """
    return encryption_service.decrypt_dict_fields(data, pii_fields, json_fields)


# 密钥生成工具
def generate_encryption_key() -> str:
    """生成新的加密密钥
    
    Returns:
        Base64编码的加密密钥
    """
    key = Fernet.generate_key()
    return key.decode()


if __name__ == "__main__":
    # 测试代码
    print("Generating new encryption key...")
    key = generate_encryption_key()
    print(f"ENCRYPTION_KEY={key}")
    print("\nAdd this to your backend/.env file")
    
    # 测试加密/解密
    service = EncryptionService()
    
    # 测试字符串
    test_string = "张三"
    encrypted = service.encrypt_string(test_string)
    decrypted = service.decrypt_string(encrypted)
    print(f"\nString test: '{test_string}' -> '{encrypted[:50]}...' -> '{decrypted}'")
    assert test_string == decrypted, "String encryption/decryption failed"
    
    # 测试JSON
    test_json = {"name": "张三", "age": 25}
    encrypted_json = service.encrypt_json(test_json)
    decrypted_json = service.decrypt_json(encrypted_json)
    print(f"\nJSON test: {test_json} -> '{encrypted_json[:50]}...' -> {decrypted_json}")
    assert test_json == decrypted_json, "JSON encryption/decryption failed"
    
    print("\n✅ All encryption tests passed!")

