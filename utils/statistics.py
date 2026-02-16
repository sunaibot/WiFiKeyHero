# -*- coding: UTF-8 -*-
"""
统计分析模块 - 生成破解统计报告和密码分析
"""
import os
import json
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from collections import Counter


@dataclass
class CrackStatistics:
    """破解统计数据"""
    total_sessions: int = 0
    success_count: int = 0
    failed_count: int = 0
    paused_count: int = 0
    total_attempts: int = 0
    total_passwords_used: int = 0
    success_rate: float = 0.0
    avg_attempts_per_success: float = 0.0
    avg_time_per_success: float = 0.0
    recent_activity: List[Dict] = None
    top_wifis: List[Dict] = None
    password_analysis: Dict = None


class StatisticsAnalyzer:
    """统计分析器"""
    
    def __init__(self, resume_manager):
        self.resume_manager = resume_manager
    
    def analyze(self) -> CrackStatistics:
        """分析所有破解数据"""
        stats = CrackStatistics()
        sessions = self.resume_manager.get_all_sessions()
        
        stats.total_sessions = len(sessions)
        stats.success_count = sum(1 for s in sessions if s.status == 'success')
        stats.failed_count = sum(1 for s in sessions if s.status == 'failed')
        stats.paused_count = sum(1 for s in sessions if s.status in ['cracking', 'paused'])
        stats.total_attempts = sum(s.attempts for s in sessions)
        
        if stats.total_sessions > 0:
            stats.success_rate = round(stats.success_count / stats.total_sessions * 100, 2)
        
        # 分析成功的会话
        success_sessions = [s for s in sessions if s.status == 'success']
        if success_sessions:
            stats.avg_attempts_per_success = round(
                sum(s.attempts for s in success_sessions) / len(success_sessions),
                2
            )
        
        # 最近活动
        stats.recent_activity = self._get_recent_activity(sessions)
        
        # 最常破解的WiFi
        stats.top_wifis = self._get_top_wifis(sessions)
        
        # 密码分析
        stats.password_analysis = self._analyze_passwords(success_sessions)
        
        return stats
    
    def _get_recent_activity(self, sessions, limit: int = 10) -> List[Dict]:
        """获取最近的活动记录"""
        sorted_sessions = sorted(sessions, key=lambda x: x.updated_at, reverse=True)
        recent = []
        for s in sorted_sessions[:limit]:
            recent.append({
                'ssid': s.ssid,
                'status': s.status,
                'attempts': s.attempts,
                'updated_at': s.updated_at
            })
        return recent
    
    def _get_top_wifis(self, sessions, limit: int = 10) -> List[Dict]:
        """获取最常破解的WiFi"""
        wifi_counter = Counter()
        for s in sessions:
            wifi_counter[s.ssid] += 1
        
        top_wifis = []
        for ssid, count in wifi_counter.most_common(limit):
            success = sum(1 for s in sessions if s.ssid == ssid and s.status == 'success')
            top_wifis.append({
                'ssid': ssid,
                'total_attempts': count,
                'success_count': success
            })
        return top_wifis
    
    def _analyze_passwords(self, success_sessions) -> Dict:
        """分析成功的密码特征"""
        passwords = [s.success_password for s in success_sessions if s.success_password]
        
        if not passwords:
            return {}
        
        # 密码长度分析
        length_counter = Counter(len(p) for p in passwords)
        
        # 字符类型分析
        type_counts = {
            'numeric': 0,
            'alpha': 0,
            'alphanumeric': 0,
            'special': 0,
            'mixed': 0
        }
        
        for pwd in passwords:
            has_num = any(c.isdigit() for c in pwd)
            has_alpha = any(c.isalpha() for c in pwd)
            has_special = any(not c.isalnum() for c in pwd)
            
            if has_num and not has_alpha and not has_special:
                type_counts['numeric'] += 1
            elif has_alpha and not has_num and not has_special:
                type_counts['alpha'] += 1
            elif has_num and has_alpha and not has_special:
                type_counts['alphanumeric'] += 1
            elif has_special:
                type_counts['special'] += 1
            else:
                type_counts['mixed'] += 1
        
        # 最常见密码
        common_passwords = Counter(passwords).most_common(10)
        
        return {
            'total_success': len(passwords),
            'length_distribution': dict(length_counter),
            'type_distribution': type_counts,
            'common_passwords': [{'password': pwd, 'count': cnt} for pwd, cnt in common_passwords]
        }
    
    def export_report(self, output_file: str = None) -> str:
        """导出统计报告"""
        stats = self.analyze()
        
        if output_file is None:
            from utils.path_manager import get_path_manager
            output_file = os.path.join(
                get_path_manager().get_log_dir(),
                f'statistics_report_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json'
            )
        
        report = {
            'generated_at': datetime.now().isoformat(),
            'statistics': {
                'total_sessions': stats.total_sessions,
                'success_count': stats.success_count,
                'failed_count': stats.failed_count,
                'paused_count': stats.paused_count,
                'total_attempts': stats.total_attempts,
                'success_rate': stats.success_rate,
                'avg_attempts_per_success': stats.avg_attempts_per_success
            },
            'recent_activity': stats.recent_activity,
            'top_wifis': stats.top_wifis,
            'password_analysis': stats.password_analysis
        }
        
        os.makedirs(os.path.dirname(output_file), exist_ok=True)
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
        
        return output_file
    
    def get_text_report(self) -> str:
        """获取文本格式的报告"""
        stats = self.analyze()
        
        lines = []
        lines.append("=" * 80)
        lines.append("WiFi破解统计报告")
        lines.append(f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        lines.append("=" * 80)
        lines.append("")
        
        lines.append("【总体统计】")
        lines.append(f"  总会话数: {stats.total_sessions}")
        lines.append(f"  成功: {stats.success_count}")
        lines.append(f"  失败: {stats.failed_count}")
        lines.append(f"  进行中: {stats.paused_count}")
        lines.append(f"  总尝试次数: {stats.total_attempts}")
        lines.append(f"  成功率: {stats.success_rate}%")
        if stats.avg_attempts_per_success > 0:
            lines.append(f"  平均成功尝试次数: {stats.avg_attempts_per_success}")
        lines.append("")
        
        if stats.top_wifis:
            lines.append("【最常破解的WiFi】")
            for i, wifi in enumerate(stats.top_wifis[:5], 1):
                lines.append(f"  {i}. {wifi['ssid']} - 尝试{wifi['total_attempts']}次, 成功{wifi['success_count']}次")
            lines.append("")
        
        if stats.password_analysis and stats.password_analysis.get('total_success', 0) > 0:
            pa = stats.password_analysis
            lines.append("【密码分析】")
            lines.append(f"  成功密码总数: {pa['total_success']}")
            
            if pa.get('length_distribution'):
                lines.append("  密码长度分布:")
                for length, count in sorted(pa['length_distribution'].items()):
                    lines.append(f"    {length}位: {count}个")
            
            if pa.get('type_distribution'):
                lines.append("  密码类型分布:")
                type_names = {
                    'numeric': '纯数字',
                    'alpha': '纯字母',
                    'alphanumeric': '字母数字',
                    'special': '含特殊字符',
                    'mixed': '混合'
                }
                for pwd_type, count in pa['type_distribution'].items():
                    if count > 0:
                        lines.append(f"    {type_names.get(pwd_type, pwd_type)}: {count}个")
            
            if pa.get('common_passwords'):
                lines.append("  最常见密码:")
                for i, cp in enumerate(pa['common_passwords'][:5], 1):
                    lines.append(f"    {i}. {cp['password']} ({cp['count']}次)")
        
        lines.append("")
        lines.append("=" * 80)
        
        return "\n".join(lines)
