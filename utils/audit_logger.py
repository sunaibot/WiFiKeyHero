# -*- coding: UTF-8 -*-
"""
操作日志审计器
记录所有用户操作，便于审计
"""
import os
import json
import datetime
from typing import Optional, Dict, Any, List
from dataclasses import dataclass, asdict
from enum import Enum


class AuditAction(Enum):
    """审计操作类型"""
    APP_START = "app_start"
    APP_EXIT = "app_exit"
    REFRESH_INTERFACES = "refresh_interfaces"
    SCAN_WIFI = "scan_wifi"
    SELECT_WIFI = "select_wifi"
    START_CRACK = "start_crack"
    PAUSE_CRACK = "pause_crack"
    RESUME_CRACK = "resume_crack"
    STOP_CRACK = "stop_crack"
    CRACK_SUCCESS = "crack_success"
    CRACK_FAILED = "crack_failed"
    LOAD_PASSWORD_FILE = "load_password_file"
    EXPORT_RESULTS = "export_results"
    SHOW_HISTORY = "show_history"
    DELETE_HISTORY = "delete_history"
    SHOW_STATISTICS = "show_statistics"
    CHECK_UPDATE = "check_update"
    SHARE_RESULTS = "share_results"
    DECRYPT_RESULTS = "decrypt_results"
    CHANGE_SETTINGS = "change_settings"
    CHANGE_THEME = "change_theme"
    OTHER = "other"


@dataclass
class AuditLog:
    """审计日志记录"""
    id: str
    timestamp: str
    action: str
    action_name: str
    details: Dict[str, Any]
    user: str
    ip: Optional[str] = None
    session_id: Optional[str] = None


class AuditLogger:
    """审计日志记录器"""
    
    def __init__(self, log_dir: Optional[str] = None):
        from utils.path_manager import get_path_manager
        
        if log_dir:
            self.log_dir = log_dir
        else:
            self.log_dir = get_path_manager().get_data_dir()
        
        self.log_file = os.path.join(self.log_dir, "audit_log.json")
        self.logs: List[AuditLog] = []
        self._load_logs()
    
    def _load_logs(self):
        """加载日志"""
        try:
            if os.path.exists(self.log_file):
                with open(self.log_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.logs = [AuditLog(**item) for item in data]
        except Exception:
            self.logs = []
    
    def _save_logs(self):
        """保存日志"""
        try:
            os.makedirs(os.path.dirname(self.log_file), exist_ok=True)
            data = [asdict(log) for log in self.logs]
            with open(self.log_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"[审计] 保存日志失败: {e}")
    
    def log(self, action: AuditAction, details: Optional[Dict[str, Any]] = None, 
            session_id: Optional[str] = None):
        """记录审计日志
        
        Args:
            action: 操作类型
            details: 详细信息
            session_id: 会话ID
        """
        try:
            import uuid
            import getpass
            import socket
            
            log_id = str(uuid.uuid4())
            timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            # 获取用户名和IP
            try:
                user = getpass.getuser()
            except Exception:
                user = "unknown"
            
            try:
                ip = socket.gethostbyname(socket.gethostname())
            except Exception:
                ip = None
            
            # 创建日志记录
            audit_log = AuditLog(
                id=log_id,
                timestamp=timestamp,
                action=action.value,
                action_name=self._get_action_name(action),
                details=details or {},
                user=user,
                ip=ip,
                session_id=session_id
            )
            
            self.logs.append(audit_log)
            
            # 只保留最近1000条日志
            if len(self.logs) > 1000:
                self.logs = self.logs[-1000:]
            
            self._save_logs()
            
        except Exception as e:
            print(f"[审计] 记录日志失败: {e}")
    
    def _get_action_name(self, action: AuditAction) -> str:
        """获取操作名称"""
        names = {
            AuditAction.APP_START: "应用启动",
            AuditAction.APP_EXIT: "应用退出",
            AuditAction.REFRESH_INTERFACES: "刷新网卡",
            AuditAction.SCAN_WIFI: "扫描WiFi",
            AuditAction.SELECT_WIFI: "选择WiFi",
            AuditAction.START_CRACK: "开始破解",
            AuditAction.PAUSE_CRACK: "暂停破解",
            AuditAction.RESUME_CRACK: "继续破解",
            AuditAction.STOP_CRACK: "停止破解",
            AuditAction.CRACK_SUCCESS: "破解成功",
            AuditAction.CRACK_FAILED: "破解失败",
            AuditAction.LOAD_PASSWORD_FILE: "加载密码文件",
            AuditAction.EXPORT_RESULTS: "导出结果",
            AuditAction.SHOW_HISTORY: "查看历史",
            AuditAction.DELETE_HISTORY: "删除历史",
            AuditAction.SHOW_STATISTICS: "查看统计",
            AuditAction.CHECK_UPDATE: "检查更新",
            AuditAction.SHARE_RESULTS: "分享结果",
            AuditAction.DECRYPT_RESULTS: "解密结果",
            AuditAction.CHANGE_SETTINGS: "修改设置",
            AuditAction.CHANGE_THEME: "切换主题",
            AuditAction.OTHER: "其他操作"
        }
        return names.get(action, "未知操作")
    
    def get_logs(self, limit: int = 100, action: Optional[AuditAction] = None,
                 start_date: Optional[str] = None, end_date: Optional[str] = None) -> List[AuditLog]:
        """获取审计日志
        
        Args:
            limit: 返回数量限制
            action: 操作类型过滤
            start_date: 开始日期
            end_date: 结束日期
            
        Returns:
            审计日志列表
        """
        logs = self.logs.copy()
        
        # 过滤操作类型
        if action:
            logs = [log for log in logs if log.action == action.value]
        
        # 过滤日期
        if start_date:
            logs = [log for log in logs if log.timestamp >= start_date]
        if end_date:
            logs = [log for log in logs if log.timestamp <= end_date]
        
        # 按时间倒序
        logs.sort(key=lambda x: x.timestamp, reverse=True)
        
        return logs[:limit]
    
    def clear_logs(self):
        """清空日志"""
        self.logs = []
        self._save_logs()
    
    def export_logs(self, file_path: str, format: str = "json"):
        """导出审计日志
        
        Args:
            file_path: 导出文件路径
            format: 导出格式（json/txt/csv）
        """
        try:
            if format == "json":
                data = [asdict(log) for log in self.logs]
                with open(file_path, 'w', encoding='utf-8') as f:
                    json.dump(data, f, ensure_ascii=False, indent=2)
            
            elif format == "csv":
                import csv
                with open(file_path, 'w', encoding='utf-8-sig', newline='') as f:
                    writer = csv.writer(f)
                    writer.writerow(["时间", "操作", "操作名称", "用户", "IP", "详情", "会话ID"])
                    for log in self.logs:
                        writer.writerow([
                            log.timestamp,
                            log.action,
                            log.action_name,
                            log.user,
                            log.ip or "",
                            json.dumps(log.details, ensure_ascii=False),
                            log.session_id or ""
                        ])
            
            else:
                with open(file_path, 'w', encoding='utf-8') as f:
                    for log in self.logs:
                        f.write(f"[{log.timestamp}] {log.action_name} (用户: {log.user})\n")
                        if log.details:
                            f.write(f"  详情: {json.dumps(log.details, ensure_ascii=False)}\n")
                        f.write("\n")
                        
        except Exception as e:
            raise RuntimeError(f"导出审计日志失败: {e}")


# 单例实例
_audit_logger: Optional[AuditLogger] = None


def get_audit_logger() -> AuditLogger:
    """获取审计日志记录器单例"""
    global _audit_logger
    if _audit_logger is None:
        _audit_logger = AuditLogger()
    return _audit_logger
