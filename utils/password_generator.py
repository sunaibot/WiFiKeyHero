# -*- coding: UTF-8 -*-
"""
智能密码生成器 - 根据WiFi名称生成可能的密码
"""
import re
import itertools
from typing import List, Set, Dict


class SmartPasswordGenerator:
    """智能密码生成器"""
    
    # 常见密码后缀
    COMMON_SUFFIXES = [
        '', '123', '1234', '12345', '123456',
        '888', '8888', '88888', '888888',
        '666', '6666', '66666', '666666',
        '000', '0000', '00000', '000000',
        '111', '1111', '11111', '111111',
        'abc', '123abc', 'abc123',
        '2023', '2024', '2025', '2026',
        '01', '02', '03', '04', '05', '06', '07', '08', '09', '10',
        '11', '12', '13', '14', '15', '16', '17', '18', '19', '20',
        '!', '@', '#', '$', '%', '*',
        '01', '02', '03', '04', '05', '06', '07', '08', '09', '10',
        '11', '12', '13', '14', '15', '16', '17', '18', '19', '20',
        '21', '22', '23', '24', '25', '26', '27', '28', '29', '30',
        '31', '32', '33', '34', '35', '36', '37', '38', '39', '40',
        '41', '42', '43', '44', '45', '46', '47', '48', '49', '50',
        '51', '52', '53', '54', '55', '56', '57', '58', '59', '60',
        '61', '62', '63', '64', '65', '66', '67', '68', '69', '70',
        '71', '72', '73', '74', '75', '76', '77', '78', '79', '80',
        '81', '82', '83', '84', '85', '86', '87', '88', '89', '90',
        '91', '92', '93', '94', '95', '96', '97', '98', '99', '00',
        '520', '521', '1314', '5201314',
        '168', '1688', '518', '5188',
        '110', '119', '120', '114',
    ]
    
    # 常见替换规则
    REPLACE_RULES = {
        'a': ['@', '4'],
        'e': ['3'],
        'i': ['1', '!'],
        'o': ['0'],
        's': ['$', '5'],
        't': ['7'],
        'l': ['1'],
        'g': ['9'],
        'b': ['8'],
        'z': ['2'],
    }
    
    def __init__(self):
        self.generated_passwords: Set[str] = set()
    
    def generate_from_ssid(self, ssid: str, max_length: int = 16) -> List[str]:
        """
        根据WiFi名称生成可能的密码
        :param ssid: WiFi名称
        :param max_length: 最大密码长度
        :return: 密码列表
        """
        self.generated_passwords.clear()
        
        if not ssid:
            return []
        
        # 清理SSID
        clean_ssid = self._clean_ssid(ssid)
        
        # 生成各种变体
        self._add_variants(clean_ssid, max_length)
        self._add_with_suffixes(clean_ssid, max_length)
        self._add_leet_variants(clean_ssid, max_length)
        self._add_reversed(clean_ssid, max_length)
        self._add_numeric_variants(ssid, max_length)
        self._add_common_patterns(clean_ssid, max_length)
        
        # 返回排序后的列表（按长度和字母顺序）
        return sorted(self.generated_passwords, key=lambda x: (len(x), x))
    
    def _clean_ssid(self, ssid: str) -> str:
        """清理SSID，移除特殊字符"""
        # 保留字母和数字
        return re.sub(r'[^a-zA-Z0-9]', '', ssid)
    
    def _add_variants(self, ssid: str, max_length: int):
        """添加基本变体"""
        variants = [
            ssid,
            ssid.lower(),
            ssid.upper(),
            ssid.capitalize(),
            ssid.swapcase(),
        ]
        
        for variant in variants:
            if len(variant) <= max_length and len(variant) >= 6:
                self.generated_passwords.add(variant)
    
    def _add_with_suffixes(self, ssid: str, max_length: int):
        """添加带后缀的变体"""
        base_variants = [
            ssid,
            ssid.lower(),
            ssid.upper(),
            ssid.capitalize(),
        ]
        
        for base in base_variants:
            for suffix in self.COMMON_SUFFIXES:
                password = base + suffix
                if len(password) <= max_length and len(password) >= 6:
                    self.generated_passwords.add(password)
    
    def _add_leet_variants(self, ssid: str, max_length: int):
        """添加Leet speak变体"""
        # 生成所有可能的替换组合
        chars = list(ssid.lower())
        positions = []
        
        for i, char in enumerate(chars):
            if char in self.REPLACE_RULES:
                positions.append((i, char))
        
        if not positions:
            return
        
        # 生成替换组合（最多3个字符替换，避免组合爆炸）
        for r in range(1, min(4, len(positions) + 1)):
            for combo in itertools.combinations(positions, r):
                new_chars = chars.copy()
                for pos, char in combo:
                    # 只使用第一个替换
                    new_chars[pos] = self.REPLACE_RULES[char][0]
                
                variant = ''.join(new_chars)
                if len(variant) <= max_length and len(variant) >= 6:
                    self.generated_passwords.add(variant)
                    # 添加带后缀的版本
                    for suffix in ['', '123', '1234', '12345', '123456']:
                        password = variant + suffix
                        if len(password) <= max_length:
                            self.generated_passwords.add(password)
    
    def _add_reversed(self, ssid: str, max_length: int):
        """添加反转变体"""
        reversed_ssid = ssid[::-1]
        variants = [
            reversed_ssid,
            reversed_ssid.lower(),
            reversed_ssid.upper(),
            reversed_ssid.capitalize(),
        ]
        
        for variant in variants:
            if len(variant) <= max_length and len(variant) >= 6:
                self.generated_passwords.add(variant)
            # 添加带后缀
            for suffix in ['', '123', '1234', '12345', '123456']:
                password = variant + suffix
                if len(password) <= max_length:
                    self.generated_passwords.add(password)
    
    def _add_numeric_variants(self, ssid: str, max_length: int):
        """添加数字变体（如果SSID包含数字）"""
        # 提取数字
        numbers = re.findall(r'\d+', ssid)
        
        for num in numbers:
            # 纯数字密码
            if len(num) >= 6 and len(num) <= max_length:
                self.generated_passwords.add(num)
            
            # 数字+常见后缀
            for suffix in ['', '123', '456', '789', '000']:
                password = num + suffix
                if len(password) <= max_length:
                    self.generated_passwords.add(password)
            
            # 常见前缀+数字
            for prefix in ['', '520', '1314', '888']:
                password = prefix + num
                if len(password) <= max_length:
                    self.generated_passwords.add(password)
    
    def _add_common_patterns(self, ssid: str, max_length: int):
        """添加常见模式"""
        clean = self._clean_ssid(ssid)
        
        # 如果SSID很短，添加重复模式
        if len(clean) <= 4:
            # 重复模式
            for repeat in [2, 3, 4]:
                password = clean * repeat
                if len(password) <= max_length and len(password) >= 6:
                    self.generated_passwords.add(password)
        
        # 添加年份+SSID
        for year in ['2023', '2024', '2025', '2026']:
            password = year + clean
            if len(password) <= max_length:
                self.generated_passwords.add(password)
            password = clean + year
            if len(password) <= max_length:
                self.generated_passwords.add(password)
        
        # 如果SSID包含字母，添加字母部分
        letters = re.sub(r'[^a-zA-Z]', '', ssid)
        if letters:
            for suffix in ['123', '1234', '12345', '123456', '888', '666']:
                password = letters.lower() + suffix
                if len(password) <= max_length and len(password) >= 6:
                    self.generated_passwords.add(password)
                password = letters.upper() + suffix
                if len(password) <= max_length and len(password) >= 6:
                    self.generated_passwords.add(password)
    
    def generate_batch(self, ssids: List[str], max_per_ssid: int = 50) -> Dict[str, List[str]]:
        """
        批量生成密码
        :param ssids: WiFi名称列表
        :param max_per_ssid: 每个SSID最多生成多少个密码
        :return: {ssid: [passwords]}
        """
        result = {}
        for ssid in ssids:
            passwords = self.generate_from_ssid(ssid)
            result[ssid] = passwords[:max_per_ssid]
        return result
    
    def save_to_file(self, ssid: str, filepath: str, max_passwords: int = 100):
        """
        将生成的密码保存到文件
        :param ssid: WiFi名称
        :param filepath: 文件路径
        :param max_passwords: 最大密码数量
        """
        passwords = self.generate_from_ssid(ssid)[:max_passwords]
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(f"# 智能生成的密码 - {ssid}\n")
            f.write(f"# 共 {len(passwords)} 个\n\n")
            for pwd in passwords:
                f.write(pwd + '\n')
        
        return len(passwords)


# 便捷函数
def generate_smart_passwords(ssid: str, max_length: int = 16) -> List[str]:
    """根据SSID生成智能密码"""
    generator = SmartPasswordGenerator()
    return generator.generate_from_ssid(ssid, max_length)


def generate_common_passwords() -> List[str]:
    """生成常见通用密码"""
    common = []
    
    # 常见简单密码
    simple = [
        '123456', '12345678', '123456789', '1234567890',
        'password', 'password123', 'admin', 'admin123',
        'qwerty', 'qwerty123', 'abc123', 'iloveyou',
        '111111', '222222', '333333', '444444',
        '555555', '666666', '777777', '888888', '999999', '000000',
        '123123', '321321', '112233', '654321',
        '00000000', '11111111', '88888888',
        '1234567890', '0987654321',
        'password1', 'password12', 'password1234',
        'admin1', 'admin12', 'admin1234',
        'user', 'user123', 'test', 'test123',
        'guest', 'guest123', 'default', 'default123',
        'welcome', 'welcome123', 'hello', 'hello123',
    ]
    
    common.extend(simple)
    
    # 常见WiFi默认密码
    wifi_defaults = [
        'wifi123456', 'wireless123', 'network123',
        'internet123', 'broadband123', 'telecom123',
        'chinaunicom', 'chinamobile', 'chinatelecom',
        'tp-link123', 'tplink123', 'tplink123456',
        'huawei123', 'huawei123456', 'xiaomi123',
        'mercury123', 'fast123', 'tenda123',
        'netcore123', 'dlink123', 'd-link123',
    ]
    
    common.extend(wifi_defaults)
    
    return common


# 测试
if __name__ == '__main__':
    generator = SmartPasswordGenerator()
    
    test_ssids = [
        'TP-LINK_1234',
        'ChinaNet-5G',
        'CMCC-WiFi',
        'MyHome2024',
        'Guest_WiFi',
    ]
    
    for ssid in test_ssids:
        passwords = generator.generate_from_ssid(ssid)
        print(f"\n[{ssid}] 生成了 {len(passwords)} 个密码:")
        for pwd in passwords[:10]:
            print(f"  - {pwd}")
        if len(passwords) > 10:
            print(f"  ... 还有 {len(passwords) - 10} 个")
