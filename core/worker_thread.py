# -*- coding: UTF-8 -*-
"""
工作线程模块 - 所有耗时操作的后台执行
"""
from PySide6.QtCore import QThread, Signal
from typing import List, Dict, Callable, Any


class BaseWorkerThread(QThread):
    """工作线程基类"""
    finished = Signal(object)  # 完成信号
    error = Signal(str)        # 错误信号
    progress = Signal(int, int, str)  # 进度信号 (当前, 总数, 消息)
    log = Signal(str, str)     # 日志信号 (消息, 颜色)
    
    def __init__(self):
        super().__init__()
        self._is_running = True
        self._is_paused = False
        
    def stop(self):
        """停止线程"""
        self._is_running = False
        self._is_paused = False
        
    def pause(self):
        """暂停"""
        self._is_paused = True
        
    def resume(self):
        """继续"""
        self._is_paused = False
        
    def check_pause(self):
        """检查是否暂停 - 优化响应速度"""
        while self._is_paused and self._is_running:
            self.msleep(10)  # 减少等待时间，提高响应速度


class ScanWiFiThread(BaseWorkerThread):
    """扫描WiFi线程 - 获取详细信息"""
    
    # 新增信号：逐个发现WiFi
    wifi_found = Signal(str, int, str)  # ssid, signal, security
    
    def __init__(self, wifi_core, scan_time=8):
        super().__init__()
        self.wifi_core = wifi_core
        self.scan_time = scan_time
        
    def run(self):
        try:
            self.log.emit("开始扫描WiFi...", "blue")
            # 使用详细扫描获取更多信息
            networks = self.wifi_core.scan_networks_detailed(self.scan_time)
            
            # 逐个发送发现的WiFi
            for network in networks:
                if not self._is_running:
                    break
                self.wifi_found.emit(network.ssid, network.signal, network.security)
            
            # 整理数据
            ssids = [n.ssid for n in networks]
            signals = {n.ssid: n.signal for n in networks}
            securities = {n.ssid: n.security for n in networks}
            
            self.finished.emit({
                'ssids': ssids,
                'signals': signals,
                'networks': networks,
                'securities': securities
            })
        except Exception as e:
            self.error.emit(str(e))


class CrackWiFiThread(BaseWorkerThread):
    """破解WiFi线程"""
    
    def __init__(self, wifi_core, crack_engine, ssid: str, 
                 anti_detect=False, anti_detect_delay=(3, 8)):
        super().__init__()
        self.wifi_core = wifi_core
        self.crack_engine = crack_engine
        self.ssid = ssid
        self.anti_detect = anti_detect
        self.anti_detect_delay = anti_detect_delay
        
    def run(self):
        try:
            self.log.emit(f"开始破解 [{self.ssid}]...", "blue")
            
            def progress_callback(current, total, password):
                self.progress.emit(current, total, password)
                self.check_pause()
                return self._is_running
            
            def success_callback(password):
                self.log.emit(f"破解成功！密码: {password}", "green")
                
            def fail_callback():
                self.log.emit("破解失败，已尝试完所有密码", "red")
            
            success, password = self.crack_engine.crack_single(
                self.ssid,
                progress_callback=progress_callback,
                success_callback=success_callback,
                fail_callback=fail_callback,
                anti_detect=self.anti_detect,
                anti_detect_delay=self.anti_detect_delay
            )
            
            self.finished.emit({
                'ssid': self.ssid,
                'success': success,
                'password': password
            })
            
        except Exception as e:
            self.error.emit(str(e))


class CrackMultipleThread(BaseWorkerThread):
    """批量破解线程 - 每个密码轮流尝试所有WiFi"""
    
    # 新增信号
    password_try = Signal(str, str, int, float)  # ssid, password, attempt_count, speed
    password_success = Signal(str, str, int)  # ssid, password, attempts
    crack_completed = Signal(str, bool, int)  # ssid, success, attempts
    
    def __init__(self, wifi_core, crack_engine, ssids: List[str],
                 anti_detect=False, anti_detect_delay=(3, 8)):
        super().__init__()
        self.wifi_core = wifi_core
        self.crack_engine = crack_engine
        self.ssids = ssids
        self.anti_detect = anti_detect
        self.anti_detect_delay = anti_detect_delay
        
    def run(self):
        from core.event_system import emit_event, EventType
        import time
        import random
        
        # 初始化结果字典
        results = {}
        for ssid in self.ssids:
            results[ssid] = {'success': False, 'password': None, 'attempts': 0}
            # 触发单个WiFi破解开始事件
            emit_event(EventType.CRACK_STARTED, {'ssid': ssid}, self)
        
        password_list = self.crack_engine.password_list
        total_passwords = len(password_list)
        total_ssids = len(self.ssids)
        
        self.log.emit(f"开始破解 {total_ssids} 个WiFi，每个密码轮流尝试所有WiFi...", "blue")
        
        # 速度计算相关
        start_time = time.time()
        last_time = start_time
        last_attempt = 0
        
        # 遍历密码列表
        for password_idx, password in enumerate(password_list):
            # 检查是否停止
            if not self._is_running:
                break
            
            # 检查是否暂停
            self.check_pause()
            
            # 再次检查是否停止
            if not self._is_running:
                break
            
            current_password_num = password_idx + 1
            
            # 计算速度
            current_time = time.time()
            time_diff = current_time - last_time
            if time_diff >= 1.0:  # 每秒更新一次速度
                attempt_diff = current_password_num - last_attempt
                speed = attempt_diff / time_diff
                last_time = current_time
                last_attempt = current_password_num
            else:
                speed = 0
            
            # 对每个WiFi尝试这个密码
            for ssid in self.ssids:
                # 检查是否停止
                if not self._is_running:
                    break
                
                # 检查是否暂停
                self.check_pause()
                
                # 如果这个WiFi已经破解成功，跳过
                if results[ssid]['success']:
                    continue
                
                # 更新尝试次数
                results[ssid]['attempts'] = current_password_num
                
                # 发送进度信号（带速度）
                self.password_try.emit(ssid, password, current_password_num, speed)
                
                # 触发密码尝试事件
                emit_event(EventType.PASSWORD_TRY, {
                    'ssid': ssid,
                    'password': password,
                    'attempt': current_password_num,
                    'total': total_passwords
                }, self)
                
                # 防检测延迟
                if self.anti_detect:
                    delay = random.uniform(self.anti_detect_delay[0], self.anti_detect_delay[1])
                    start_time = time.time()
                    while time.time() - start_time < delay:
                        if not self._is_running:
                            break
                        self.check_pause()
                        time.sleep(0.05)
                    if not self._is_running:
                        break
                
                # 尝试连接
                try:
                    if self.wifi_core.connect(ssid, password):
                        # 成功
                        results[ssid]['success'] = True
                        results[ssid]['password'] = password
                        self.log.emit(f"[{ssid}] 破解成功！密码: {password}", "green")
                        self.password_success.emit(ssid, password, current_password_num)
                        
                        # 触发破解成功事件
                        emit_event(EventType.PASSWORD_SUCCESS, {
                            'ssid': ssid,
                            'password': password,
                            'attempts': current_password_num
                        }, self)
                except Exception as e:
                    # 不要静默所有异常，记录连接错误
                    self.log.emit(f"[{ssid}] 连接尝试失败: {str(e)}", "warning")
            
            # 检查是否所有WiFi都破解成功
            all_success = all(result['success'] for result in results.values())
            if all_success:
                self.log.emit("所有WiFi都破解成功！", "green")
                break
        
        # 处理破解完成的WiFi
        for ssid in self.ssids:
            if not results[ssid]['success']:
                self.log.emit(f"[{ssid}] 破解失败", "red")
                
                # 触发破解完成（失败）事件
                emit_event(EventType.CRACK_COMPLETED, {
                    'ssid': ssid,
                    'success': False,
                    'attempts': results[ssid]['attempts']
                }, self)
            else:
                self.crack_completed.emit(ssid, True, results[ssid]['attempts'])
        
        # 触发批量破解完成事件
        emit_event(EventType.CRACK_COMPLETED, {
            'results': results,
            'total': len(results)
        }, self)
        
        self.finished.emit(results)


class ResumableCrackThread(BaseWorkerThread):
    """
    支持断点续传的破解线程 - 每个密码轮流尝试所有WiFi
    可以从上次保存的进度继续破解
    """
    
    password_try = Signal(str, str, int, float)  # ssid, password, attempt_count, speed
    password_success = Signal(str, str, int)  # ssid, password, attempts
    
    def __init__(self, wifi_core, crack_engine, resume_manager,
                 ssids: List[str], resume_info: List,
                 anti_detect=False, anti_detect_delay=(3, 8)):
        super().__init__()
        self.wifi_core = wifi_core
        self.crack_engine = crack_engine
        self.resume_manager = resume_manager
        self.ssids = ssids
        # 支持字典和CrackSession对象两种格式
        self.resume_info = {}
        for info in resume_info:
            if isinstance(info, dict):
                ssid = info['ssid']
                self.resume_info[ssid] = info
            else:
                # 如果是CrackSession对象，转换为字典格式
                ssid = info.ssid
                self.resume_info[ssid] = resume_manager.get_resume_info(ssid)
        self.anti_detect = anti_detect
        self.anti_detect_delay = anti_detect_delay
        
    def run(self):
        from core.event_system import emit_event, EventType
        import time
        import random
        
        # 初始化结果字典
        results = {}
        for ssid in self.ssids:
            results[ssid] = {'success': False, 'password': None, 'attempts': 0}
            # 获取恢复信息
            resume_data = self.resume_info.get(ssid, {})
            start_index = resume_data.get('last_index', 0)
            
            # 触发单个WiFi破解开始事件
            emit_event(EventType.CRACK_STARTED, {
                'ssid': ssid,
                'resume': True,
                'start_index': start_index
            }, self)
            
            # 创建或更新会话
            session = self.resume_manager.get_session(ssid)
            if not session:
                session = self.resume_manager.create_session(
                    ssid,
                    self.crack_engine.password_list,
                    len(self.crack_engine.password_list)
                )
        
        password_list = self.crack_engine.password_list
        total_passwords = len(password_list)
        total_ssids = len(self.ssids)
        
        # 找到最大的起始索引
        max_start_index = 0
        for ssid in self.ssids:
            resume_data = self.resume_info.get(ssid, {})
            start_index = resume_data.get('last_index', 0)
            if start_index > max_start_index:
                max_start_index = start_index
        
        self.log.emit(f"继续破解 {total_ssids} 个WiFi，从第{max_start_index}个密码开始，每个密码轮流尝试所有WiFi...", "blue")
        
        # 速度计算相关
        start_time = time.time()
        last_time = start_time
        last_attempt = max_start_index
        
        # 遍历密码列表（从最大的起始索引开始）
        for password_idx in range(max_start_index, total_passwords):
            # 检查是否停止
            if not self._is_running:
                break
            
            # 检查是否暂停
            self.check_pause()
            
            # 再次检查是否停止
            if not self._is_running:
                break
            
            password = password_list[password_idx]
            current_password_num = password_idx + 1
            
            # 计算速度
            current_time = time.time()
            time_diff = current_time - last_time
            if time_diff >= 1.0:  # 每秒更新一次速度
                attempt_diff = current_password_num - last_attempt
                speed = attempt_diff / time_diff
                last_time = current_time
                last_attempt = current_password_num
            else:
                speed = 0
            
            # 对每个WiFi尝试这个密码
            for ssid in self.ssids:
                # 检查是否停止
                if not self._is_running:
                    break
                
                # 检查是否暂停
                self.check_pause()
                
                # 如果这个WiFi已经破解成功，跳过
                if results[ssid]['success']:
                    continue
                
                # 获取这个WiFi的起始索引
                resume_data = self.resume_info.get(ssid, {})
                start_index = resume_data.get('last_index', 0)
                
                # 如果这个WiFi已经尝试过这个密码，跳过
                if password_idx < start_index:
                    continue
                
                # 更新尝试次数
                results[ssid]['attempts'] = current_password_num
                
                # 触发信号和事件
                self.password_try.emit(ssid, password, current_password_num, speed)
                
                emit_event(EventType.PASSWORD_TRY, {
                    'ssid': ssid,
                    'password': password,
                    'attempt': current_password_num,
                    'total': total_passwords
                }, self)
                
                # 防检测延迟
                if self.anti_detect:
                    delay = random.uniform(self.anti_detect_delay[0], self.anti_detect_delay[1])
                    start_time = time.time()
                    while time.time() - start_time < delay:
                        if not self._is_running:
                            break
                        self.check_pause()
                        time.sleep(0.05)
                    if not self._is_running:
                        break
                
                # 尝试连接
                try:
                    if self.wifi_core.connect(ssid, password):
                        # 成功
                        self.resume_manager.mark_success(ssid, password, current_password_num)
                        results[ssid]['success'] = True
                        results[ssid]['password'] = password
                        
                        self.password_success.emit(ssid, password, current_password_num)
                        emit_event(EventType.PASSWORD_SUCCESS, {
                            'ssid': ssid,
                            'password': password,
                            'attempts': current_password_num
                        }, self)
                        
                        self.log.emit(f"[{ssid}] 破解成功！密码: {password}", "green")
                except Exception as e:
                    # 不要静默所有异常，记录连接错误
                    self.log.emit(f"[{ssid}] 连接尝试失败: {str(e)}", "warning")
                
                # 每10个密码保存一次进度
                if current_password_num % 10 == 0:
                    self.resume_manager.update_progress(
                        ssid, current_password_num, 'cracking', current_password_num
                    )
            
            # 检查是否所有WiFi都破解成功
            all_success = all(result['success'] for result in results.values())
            if all_success:
                self.log.emit("所有WiFi都破解成功！", "green")
                break
            
            # 保存进度（所有WiFi）
            if current_password_num % 10 == 0:
                for ssid in self.ssids:
                    if not results[ssid]['success']:
                        self.resume_manager.update_progress(
                            ssid, current_password_num, 'cracking', results[ssid]['attempts']
                        )
            
            # 检查是否停止
            if not self._is_running:
                # 保存所有WiFi的进度
                for ssid in self.ssids:
                    if not results[ssid]['success']:
                        self.resume_manager.update_progress(
                            ssid, current_password_num, 'paused', results[ssid]['attempts']
                        )
                break
        
        # 处理破解完成的WiFi
        for ssid in self.ssids:
            if not results[ssid]['success']:
                # 标记为失败
                self.resume_manager.mark_failed(ssid, results[ssid]['attempts'])
                self.log.emit(f"[{ssid}] 破解失败，已尝试完所有密码", "red")
                
                emit_event(EventType.CRACK_COMPLETED, {
                    'ssid': ssid,
                    'success': False,
                    'attempts': results[ssid]['attempts']
                }, self)
        
        # 触发批量破解完成事件
        emit_event(EventType.CRACK_COMPLETED, {
            'results': results,
            'total': len(results),
            'resume': True
        }, self)
        
        self.finished.emit(results)


class RefreshInterfaceThread(BaseWorkerThread):
    """刷新网卡线程"""
    
    def __init__(self, wifi_core):
        super().__init__()
        self.wifi_core = wifi_core
        
    def run(self):
        try:
            self.log.emit("正在刷新网卡列表...", "blue")
            interfaces = self.wifi_core.get_interfaces()
            self.finished.emit({'interfaces': interfaces})
        except Exception as e:
            self.error.emit(str(e))


class LoadPasswordFileThread(BaseWorkerThread):
    """加载密码文件线程"""
    
    def __init__(self, crack_engine, file_path: str):
        super().__init__()
        self.crack_engine = crack_engine
        self.file_path = file_path
        
    def run(self):
        try:
            self.log.emit(f"正在加载密码文件...", "blue")
            count = self.crack_engine.load_password_file(self.file_path)
            self.finished.emit({
                'file_path': self.file_path,
                'count': count
            })
        except Exception as e:
            self.error.emit(str(e))
