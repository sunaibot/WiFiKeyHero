# -*- coding: UTF-8 -*-
"""
断点续传管理器 - 管理破解进度，支持下次启动继续（支持加密）
"""
import os
import json
import hashlib
from datetime import datetime
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, asdict
from utils.path_manager import get_path_manager
from utils.crypto_manager import CryptoManager


@dataclass
class CrackSession:
    """破解会话记录"""
    id: int = 0
    ssid: str = ""
    password_file: str = ""
    password_file_hash: str = ""
    last_index: int = 0
    total_passwords: int = 0
    status: str = "cracking"  # 'cracking', 'success', 'failed', 'paused'
    created_at: str = ""
    updated_at: str = ""
    attempts: int = 0
    success_password: str = None
    start_time: datetime = None
    password: str = None
    attempt_count: int = 0
    signal: int = 0
    
    @property
    def progress_percent(self) -> float:
        """计算进度百分比"""
        if self.total_passwords > 0:
            return round((self.last_index / self.total_passwords) * 100, 2)
        return 0.0
    
    @property
    def remaining_count(self) -> int:
        """剩余密码数量"""
        return self.total_passwords - self.last_index
    
    def to_dict(self) -> dict:
        """转换为字典"""
        d = asdict(self)
        if d.get('start_time'):
            if isinstance(d['start_time'], datetime):
                d['start_time'] = d['start_time'].isoformat()
        return d
    
    @classmethod
    def from_dict(cls, data: dict) -> 'CrackSession':
        """从字典创建"""
        return cls(**data)


class ResumeManager:
    """断点续传管理器（支持加密）"""
    
    def __init__(self, encrypt: bool = True):
        path_mgr = get_path_manager()
        self.data_dir = path_mgr.get_data_dir()
        self.sessions_file = path_mgr.get_sessions_file()
        self._sessions: Dict[str, CrackSession] = {}
        self._pending_save = False
        self._next_id = 1
        self.encrypt = encrypt
        self.crypto = CryptoManager() if encrypt else None
        self._load_sessions()
    
    def _load_sessions(self):
        """加载所有会话（支持加密）"""
        self._sessions = {}
        self._next_id = 1
        if os.path.exists(self.sessions_file):
            try:
                with open(self.sessions_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                if self.encrypt and content.strip().startswith('{'):
                    data = json.loads(content)
                elif self.encrypt:
                    data = self.crypto.decrypt(content, as_dict=True)
                else:
                    data = json.loads(content)
                
                for ssid, session_data in data.items():
                    session = CrackSession.from_dict(session_data)
                    self._sessions[ssid] = session
                    if session.id >= self._next_id:
                        self._next_id = session.id + 1
            except Exception as e:
                print(f"[断点续传] 加载会话失败: {e}")
                self._sessions = {}
                self._next_id = 1
    
    def _save_sessions(self):
        """保存所有会话（支持加密）"""
        try:
            os.makedirs(self.data_dir, exist_ok=True)
            data = {ssid: session.to_dict() for ssid, session in self._sessions.items()}
            
            if self.encrypt:
                encrypted = self.crypto.encrypt(data)
                with open(self.sessions_file, 'w', encoding='utf-8') as f:
                    f.write(encrypted)
            else:
                with open(self.sessions_file, 'w', encoding='utf-8') as f:
                    json.dump(data, f, indent=4, ensure_ascii=False)
        except Exception as e:
            print(f"[断点续传] 保存会话失败: {e}")
    
    def _get_file_hash(self, filepath: str) -> str:
        """计算文件哈希，用于检测密码本是否变化"""
        try:
            with open(filepath, 'rb') as f:
                return hashlib.md5(f.read()).hexdigest()[:16]
        except:
            return ""
    
    def create_session(self, ssid: str, password_file: str, 
                       total_passwords: int) -> CrackSession:
        """
        创建新的破解会话
        :param ssid: WiFi名称
        :param password_file: 密码文件路径
        :param total_passwords: 密码总数
        :return: 会话对象
        """
        now = datetime.now().isoformat()
        session = CrackSession(
            id=self._next_id,
            ssid=ssid,
            password_file=password_file,
            password_file_hash=self._get_file_hash(password_file),
            last_index=0,
            total_passwords=total_passwords,
            status='cracking',
            created_at=now,
            updated_at=now,
            attempts=0,
            start_time=datetime.now()
        )
        self._next_id += 1
        self._sessions[ssid] = session
        self._save_sessions()
        return session
    
    def get_session(self, ssid: str) -> Optional[CrackSession]:
        """获取指定WiFi的会话"""
        return self._sessions.get(ssid)
    
    def update_progress(self, ssid: str, last_index: int, 
                       status: str = 'cracking', attempts: int = None, 
                       force_save: bool = False):
        """
        更新破解进度
        :param ssid: WiFi名称
        :param last_index: 当前尝试到的索引
        :param status: 状态
        :param attempts: 尝试次数
        :param force_save: 是否强制保存到磁盘
        """
        if ssid in self._sessions:
            session = self._sessions[ssid]
            session.last_index = last_index
            session.status = status
            session.updated_at = datetime.now().isoformat()
            if attempts is not None:
                session.attempts = attempts
            if force_save:
                self._save_sessions()
            else:
                self._pending_save = True
    
    def save_pending(self):
        """保存待保存的进度"""
        if self._pending_save:
            self._save_sessions()
            self._pending_save = False
    
    def mark_success(self, ssid: str, password: str, attempts: int):
        """标记破解成功"""
        if ssid in self._sessions:
            session = self._sessions[ssid]
            session.status = 'success'
            session.success_password = password
            session.attempts = attempts
            session.updated_at = datetime.now().isoformat()
            self._save_sessions()
    
    def mark_failed(self, ssid: str, attempts: int):
        """标记破解失败"""
        if ssid in self._sessions:
            session = self._sessions[ssid]
            session.status = 'failed'
            session.attempts = attempts
            session.updated_at = datetime.now().isoformat()
            self._save_sessions()
    
    def pause_session(self, ssid: str):
        """暂停会话"""
        if ssid in self._sessions:
            self._sessions[ssid].status = 'paused'
            self._sessions[ssid].updated_at = datetime.now().isoformat()
            self._save_sessions()
    
    def resume_session(self, ssid: str) -> Optional[CrackSession]:
        """
        恢复会话
        :param ssid: WiFi名称
        :return: 会话对象，如果不存在则返回None
        """
        session = self._sessions.get(ssid)
        if session and session.status in ['cracking', 'paused']:
            # 检查密码本是否变化
            current_hash = self._get_file_hash(session.password_file)
            if current_hash != session.password_file_hash:
                print(f"[断点续传] 警告: {ssid} 的密码本已变化，进度可能不准确")
            return session
        return None
    
    def delete_session(self, ssid: str):
        """删除会话"""
        if ssid in self._sessions:
            del self._sessions[ssid]
            self._save_sessions()
    
    def get_resumable_sessions(self) -> List[CrackSession]:
        """
        获取所有可恢复的会话
        :return: 可恢复会话列表
        """
        resumable = []
        for session in self._sessions.values():
            if session.status in ['cracking', 'paused']:
                # 检查密码文件是否还存在
                if os.path.exists(session.password_file):
                    resumable.append(session)
        return sorted(resumable, key=lambda x: x.updated_at, reverse=True)
    
    def get_all_sessions(self) -> List[CrackSession]:
        """获取所有会话"""
        return sorted(self._sessions.values(), key=lambda x: x.updated_at, reverse=True)
    
    def get_statistics(self) -> Dict:
        """获取统计信息"""
        total = len(self._sessions)
        success = sum(1 for s in self._sessions.values() if s.status == 'success')
        failed = sum(1 for s in self._sessions.values() if s.status == 'failed')
        cracking = sum(1 for s in self._sessions.values() if s.status in ['cracking', 'paused'])
        
        return {
            'total': total,
            'success': success,
            'failed': failed,
            'cracking': cracking,
            'success_rate': round(success / total * 100, 2) if total > 0 else 0
        }
    
    def can_resume(self, ssid: str) -> bool:
        """检查是否可以恢复指定WiFi的破解"""
        session = self._sessions.get(ssid)
        if not session:
            return False
        if session.status not in ['cracking', 'paused']:
            return False
        if not os.path.exists(session.password_file):
            return False
        return True
    
    def get_resume_info(self, ssid: str) -> Optional[Dict]:
        """
        获取恢复信息
        :return: 恢复信息字典，包含进度、剩余数量等
        """
        session = self._sessions.get(ssid)
        if not session:
            return None
        
        return {
            'ssid': ssid,
            'last_index': session.last_index,
            'total': session.total_passwords,
            'remaining': session.remaining_count,
            'progress': session.progress_percent,
            'status': session.status,
            'updated_at': session.updated_at
        }
