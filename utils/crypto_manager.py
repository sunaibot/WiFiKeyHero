# -*- coding: UTF-8 -*-
"""
加密管理器
支持数据加密、解密、哈希计算等
"""
import os
import base64
import hashlib
from typing import Optional, Union, Any
import json


class CryptoManager:
    """加密管理器"""
    
    def __init__(self, key: Optional[str] = None):
        self.key = key or self._generate_default_key()
    
    def _generate_default_key(self) -> str:
        """生成默认密钥"""
        # 使用机器信息生成默认密钥（简单实现）
        import platform
        machine_info = f"{platform.node()}-{platform.system()}-{platform.release()}"
        return hashlib.sha256(machine_info.encode()).hexdigest()[:32]
    
    def encrypt(self, data: Union[str, bytes, dict, list]) -> str:
        """加密数据
        
        Args:
            data: 要加密的数据（字符串、字节、字典、列表）
            
        Returns:
            加密后的Base64字符串
        """
        try:
            # 转换为字符串
            if isinstance(data, (dict, list)):
                data_str = json.dumps(data, ensure_ascii=False)
            elif isinstance(data, bytes):
                data_str = base64.b64encode(data).decode('utf-8')
            else:
                data_str = str(data)
            
            # 使用简单的XOR加密（生产环境建议使用AES）
            key_bytes = self.key.encode('utf-8')
            data_bytes = data_str.encode('utf-8')
            
            encrypted_bytes = bytearray()
            key_len = len(key_bytes)
            
            for i, byte in enumerate(data_bytes):
                encrypted_bytes.append(byte ^ key_bytes[i % key_len])
            
            # Base64编码
            encrypted_base64 = base64.b64encode(encrypted_bytes).decode('utf-8')
            return encrypted_base64
            
        except Exception as e:
            raise RuntimeError(f"加密失败: {e}")
    
    def decrypt(self, encrypted_data: str, as_dict: bool = False) -> Union[str, dict, list]:
        """解密数据
        
        Args:
            encrypted_data: 加密的Base64字符串
            as_dict: 是否返回字典/列表
            
        Returns:
            解密后的数据
        """
        try:
            # Base64解码
            encrypted_bytes = base64.b64decode(encrypted_data.encode('utf-8'))
            
            # XOR解密
            key_bytes = self.key.encode('utf-8')
            decrypted_bytes = bytearray()
            key_len = len(key_bytes)
            
            for i, byte in enumerate(encrypted_bytes):
                decrypted_bytes.append(byte ^ key_bytes[i % key_len])
            
            # 转换为字符串
            decrypted_str = decrypted_bytes.decode('utf-8')
            
            # 如果需要返回字典/列表
            if as_dict:
                try:
                    return json.loads(decrypted_str)
                except json.JSONDecodeError:
                    return decrypted_str
            
            return decrypted_str
            
        except Exception as e:
            raise RuntimeError(f"解密失败: {e}")
    
    def hash_sha256(self, data: Union[str, bytes]) -> str:
        """计算SHA256哈希
        
        Args:
            data: 要哈希的数据
            
        Returns:
            SHA256哈希值（十六进制字符串）
        """
        if isinstance(data, str):
            data = data.encode('utf-8')
        
        sha256_hash = hashlib.sha256()
        sha256_hash.update(data)
        return sha256_hash.hexdigest()
    
    def hash_md5(self, data: Union[str, bytes]) -> str:
        """计算MD5哈希
        
        Args:
            data: 要哈希的数据
            
        Returns:
            MD5哈希值（十六进制字符串）
        """
        if isinstance(data, str):
            data = data.encode('utf-8')
        
        md5_hash = hashlib.md5()
        md5_hash.update(data)
        return md5_hash.hexdigest()
    
    def generate_random_key(self, length: int = 32) -> str:
        """生成随机密钥
        
        Args:
            length: 密钥长度
            
        Returns:
            随机密钥
        """
        random_bytes = os.urandom(length)
        return base64.urlsafe_b64encode(random_bytes).decode('utf-8')[:length]
    
    def encrypt_file(self, file_path: str, output_path: Optional[str] = None) -> str:
        """加密文件
        
        Args:
            file_path: 源文件路径
            output_path: 输出文件路径（可选）
            
        Returns:
            加密后的文件路径
        """
        try:
            if not output_path:
                output_path = f"{file_path}.encrypted"
            
            with open(file_path, 'rb') as f:
                file_data = f.read()
            
            encrypted_data = self.encrypt(file_data)
            
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(encrypted_data)
            
            return output_path
            
        except Exception as e:
            raise RuntimeError(f"加密文件失败: {e}")
    
    def decrypt_file(self, file_path: str, output_path: Optional[str] = None) -> str:
        """解密文件
        
        Args:
            file_path: 加密文件路径
            output_path: 输出文件路径（可选）
            
        Returns:
            解密后的文件路径
        """
        try:
            if not output_path:
                if file_path.endswith('.encrypted'):
                    output_path = file_path[:-10]
                else:
                    output_path = f"{file_path}.decrypted"
            
            with open(file_path, 'r', encoding='utf-8') as f:
                encrypted_data = f.read()
            
            decrypted_str = self.decrypt(encrypted_data)
            decrypted_data = base64.b64decode(decrypted_str.encode('utf-8'))
            
            with open(output_path, 'wb') as f:
                f.write(decrypted_data)
            
            return output_path
            
        except Exception as e:
            raise RuntimeError(f"解密文件失败: {e}")
