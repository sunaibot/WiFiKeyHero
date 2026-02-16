# -*- coding: UTF-8 -*-
"""
WiFi核心模块 - 处理WiFi扫描和连接的基础功能
增强版：支持获取信号强度、安全方式等详细信息
"""
import time
import platform
import subprocess
import re
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass
from pywifi import const, PyWiFi, Profile


@dataclass
class WiFiNetwork:
    """WiFi网络详细信息"""
    ssid: str
    signal: int  # 信号强度 (dBm)
    security: str  # 安全方式
    bssid: str = ""  # MAC地址
    channel: int = 0  # 信道
    frequency: str = ""  # 频率
    
    @property
    def signal_quality(self) -> int:
        """
        将dBm转换为信号质量百分比 (0-100)
        -30 dBm = 100%
        -90 dBm = 0%
        """
        if self.signal >= -30:
            return 100
        elif self.signal <= -90:
            return 0
        else:
            return int((self.signal + 90) / 60 * 100)
    
    @property
    def signal_icon(self) -> str:
        """信号强度图标"""
        quality = self.signal_quality
        if quality >= 80:
            return "📶"
        elif quality >= 60:
            return "📶"
        elif quality >= 40:
            return "📶"
        elif quality >= 20:
            return "📶"
        else:
            return "📶"
    
    @property
    def security_icon(self) -> str:
        """安全方式图标"""
        if self.security == "OPEN":
            return "🔓"
        elif self.security in ["WPA3", "WPA3SAE"]:
            return "🔐"
        else:
            return "🔒"


class WiFiCore:
    """WiFi核心类 - 高内聚的WiFi操作封装"""
    
    def __init__(self):
        self.wifi = PyWiFi()
        self.interfaces = []
        self.current_iface = None
        self._scan_results: List[WiFiNetwork] = []
        self._networks_dict: Dict[str, WiFiNetwork] = {}
        self._log_callback = None  # 日志回调函数
    
    def set_log_callback(self, callback):
        """设置日志回调函数"""
        self._log_callback = callback
    
    def _log(self, message: str, level: str = "info"):
        """记录日志"""
        if self._log_callback:
            self._log_callback(message, level)
        
    def get_interfaces(self) -> List[Dict]:
        """获取所有无线网卡接口"""
        self.interfaces = self.wifi.interfaces()
        return [
            {
                'index': i,
                'name': iface.name(),
                'status': iface.status()
            }
            for i, iface in enumerate(self.interfaces)
        ]
    
    def select_interface(self, index: int) -> bool:
        """选择指定的网卡接口"""
        if 0 <= index < len(self.interfaces):
            self.current_iface = self.interfaces[index]
            return True
        return False
    
    def scan_networks_detailed(self, scan_time: int = 8, retry: int = 3) -> List[WiFiNetwork]:
        """
        扫描WiFi网络 - 获取详细信息（包括信号强度和安全方式）
        :param scan_time: 扫描时间
        :param retry: 重试次数
        :return: WiFi网络详细信息列表
        """
        if not self.current_iface:
            raise ValueError("未选择网卡接口")
        
        networks = []
        
        for attempt in range(retry):
            try:
                # 断开当前连接以便扫描
                self.current_iface.disconnect()
                time.sleep(1)
                
                # 执行扫描
                self.current_iface.scan()
                time.sleep(scan_time)
                
                # 获取扫描结果
                results = self.current_iface.scan_results()
                
                for network in results:
                    ssid = network.ssid
                    if not ssid:
                        continue
                    
                    # 获取信号强度
                    signal = getattr(network, 'signal', -70)
                    
                    # 获取安全方式
                    security = self._detect_security(network)
                    
                    # 获取BSSID
                    bssid = getattr(network, 'bssid', '')
                    
                    # 创建网络对象
                    wifi_network = WiFiNetwork(
                        ssid=ssid,
                        signal=signal,
                        security=security,
                        bssid=bssid
                    )
                    
                    # 去重，保留信号最强的
                    existing = next((n for n in networks if n.ssid == ssid), None)
                    if existing:
                        if signal > existing.signal:
                            networks.remove(existing)
                            networks.append(wifi_network)
                    else:
                        networks.append(wifi_network)
                
                if networks:
                    break
                    
            except Exception as e:
                if attempt == retry - 1:
                    raise Exception(f"扫描失败: {str(e)}")
                time.sleep(2)
        
        # 按信号强度排序
        networks.sort(key=lambda x: x.signal, reverse=True)
        
        self._scan_results = networks
        self._networks_dict = {n.ssid: n for n in networks}
        
        return networks
    
    def scan_networks(self, scan_time: int = 8, retry: int = 3) -> Tuple[List[str], Dict[str, int]]:
        """
        扫描WiFi网络 - 兼容旧接口
        :return: (WiFi名称列表, 信号强度字典)
        """
        networks = self.scan_networks_detailed(scan_time, retry)
        ssids = [n.ssid for n in networks]
        signals = {n.ssid: n.signal for n in networks}
        return ssids, signals
    
    def _detect_security(self, network) -> str:
        """
        检测WiFi的安全方式
        """
        try:
            # 尝试从network对象获取akm信息
            akm_values = getattr(network, 'akm', [])
            
            if not akm_values:
                return "UNKNOWN"
            
            # 映射AKM值到安全方式，先检查常量是否存在
            akm_map = {
                const.AKM_TYPE_NONE: "OPEN",
                const.AKM_TYPE_WPA: "WPA",
                const.AKM_TYPE_WPAPSK: "WPA-PSK",
                const.AKM_TYPE_WPA2: "WPA2",
                const.AKM_TYPE_WPA2PSK: "WPA2-PSK",
            }
            
            # 检查是否有WPA3相关常量
            if hasattr(const, 'AKM_TYPE_WPA3'):
                akm_map[const.AKM_TYPE_WPA3] = "WPA3"
            if hasattr(const, 'AKM_TYPE_SAE'):
                akm_map[const.AKM_TYPE_SAE] = "WPA3-SAE"
            
            # 获取第一个AKM值
            akm = akm_values[0] if isinstance(akm_values, list) else akm_values
            
            return akm_map.get(akm, "WPA2-PSK")
            
        except Exception as e:
            return "WPA2-PSK"  # 默认返回最常见的安全方式
    
    def get_network_info(self, ssid: str) -> Optional[WiFiNetwork]:
        """获取指定WiFi的详细信息"""
        return self._networks_dict.get(ssid)
    
    def get_all_networks(self) -> List[WiFiNetwork]:
        """获取所有扫描到的网络"""
        return self._scan_results.copy()
    
    def connect(self, ssid: str, password: str, security_type: str = "WPA2PSK", 
                timeout: int = 8) -> bool:
        """
        连接到指定的WiFi
        :param ssid: WiFi名称
        :param password: 密码
        :param security_type: 安全类型
        :param timeout: 连接超时时间（秒）
        :return: 是否连接成功
        """
        if not self.current_iface:
            raise ValueError("未选择网卡接口")
        
        try:
            # 断开现有连接
            self._log(f"[握手] 断开现有连接...", "info")
            self.current_iface.disconnect()
            time.sleep(0.8)
            
            # 创建配置
            self._log(f"[握手] 创建配置文件 - SSID: {ssid}, 安全类型: {security_type}", "info")
            profile = Profile()
            profile.ssid = ssid
            profile.auth = const.AUTH_ALG_OPEN
            profile.akm = self._get_akm_value(security_type)
            profile.cipher = const.CIPHER_TYPE_CCMP
            profile.key = password
            
            # 添加并连接
            try:
                self._log(f"[握手] 移除旧的网络配置...", "info")
                self.current_iface.remove_network_profile(profile)
            except Exception as e:
                self._log(f"[握手] 移除旧配置时出错（忽略）: {e}", "warning")
            
            self._log(f"[握手] 添加网络配置...", "info")
            temp_profile = self.current_iface.add_network_profile(profile)
            
            self._log(f"[握手] 开始连接到 {ssid}...", "info")
            self.current_iface.connect(temp_profile)
            
            # 等待连接结果 - 增加超时时间并更频繁检查
            elapsed = 0
            check_interval = 0.2
            last_status = None
            
            self._log(f"[握手] 等待连接... (超时: {timeout}秒)", "info")
            
            while elapsed < timeout:
                time.sleep(check_interval)
                elapsed += check_interval
                
                status = self.current_iface.status()
                
                # 状态变化时打印日志
                if status != last_status:
                    status_text = self._get_status_text(status)
                    self._log(f"[握手] 状态变化: {status_text} ({elapsed:.1f}s)", "info")
                    last_status = status
                
                if status == const.IFACE_CONNECTED:
                    # 确认连接稳定
                    self._log(f"[握手] 已连接！确认连接稳定性...", "info")
                    time.sleep(0.5)
                    if self.current_iface.status() == const.IFACE_CONNECTED:
                        self._log(f"[握手] ✅ 连接成功！密码正确", "success")
                        return True
                elif status == const.IFACE_DISCONNECTED:
                    # 等待一下看是否会重连
                    self._log(f"[握手] 已断开，等待可能的重连...", "info")
                    time.sleep(0.5)
                    if self.current_iface.status() == const.IFACE_DISCONNECTED:
                        self._log(f"[握手] ❌ 连接被拒绝（密码错误或安全类型不匹配）", "warning")
                        break
            
            # 连接超时
            self._log(f"[握手] ⏱️ 连接超时（{timeout}秒）", "warning")
            
            # 连接失败，清理
            try:
                self._log(f"[握手] 清理网络配置...", "info")
                self.current_iface.remove_network_profile(profile)
            except Exception as e:
                self._log(f"[握手] 清理配置时出错: {e}", "warning")
            
            self.current_iface.disconnect()
            time.sleep(0.3)
            return False
            
        except Exception as e:
            self._log(f"[握手] ❌ 连接异常: {str(e)}", "error")
            try:
                self.current_iface.disconnect()
            except:
                pass
            raise Exception(f"连接失败: {str(e)}")
    
    def _get_status_text(self, status):
        """获取连接状态的文本描述"""
        status_map = {
            const.IFACE_DISCONNECTED: "已断开",
            const.IFACE_SCANNING: "扫描中",
            const.IFACE_INACTIVE: "未激活",
            const.IFACE_CONNECTING: "连接中",
            const.IFACE_CONNECTED: "已连接"
        }
        return status_map.get(status, f"未知状态({status})")
    
    def _get_akm_value(self, security_type: str) -> int:
        """获取安全类型的AKM值"""
        akm_map = {
            'OPEN': const.AKM_TYPE_NONE,
            'WPA': const.AKM_TYPE_WPA,
            'WPAPSK': const.AKM_TYPE_WPAPSK,
            'WPA2': const.AKM_TYPE_WPA2,
            'WPA2PSK': const.AKM_TYPE_WPA2PSK,
        }
        
        # 检查是否有WPA3相关常量
        if hasattr(const, 'AKM_TYPE_WPA3'):
            akm_map['WPA3'] = const.AKM_TYPE_WPA3
        if hasattr(const, 'AKM_TYPE_SAE'):
            akm_map['WPA3SAE'] = const.AKM_TYPE_SAE
        
        return akm_map.get(security_type, const.AKM_TYPE_WPA2PSK)
    
    def get_connection_status(self) -> int:
        """获取当前连接状态"""
        if self.current_iface:
            return self.current_iface.status()
        return const.IFACE_DISCONNECTED
    
    def disconnect(self):
        """断开当前连接"""
        if self.current_iface:
            self.current_iface.disconnect()
