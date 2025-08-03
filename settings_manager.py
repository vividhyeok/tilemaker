"""
설정 관리 클래스
- 폰트 크기 및 UI 스케일 설정 관리
- JSON 파일로 설정 저장/로드
"""
import json
import os
from typing import Dict, Any
from PyQt5.QtCore import QObject, pyqtSignal

class SettingsManager(QObject):
    """애플리케이션 설정 관리"""
    settings_changed = pyqtSignal(dict)
    
    def __init__(self):
        super().__init__()
        self.settings_file = "settings.json"
        self.default_settings = {
            "font_scale": 1.0,  # 기본 폰트 크기 배율
            "ui_scale": 1.0,    # UI 요소 크기 배율
            "window_width": 3840,  # 4K 대응 너비
            "window_height": 1600, # 높이 조정
            "min_width": 3200,     # 최소 너비 증가
            "min_height": 1400     # 최소 높이 조정
        }
        self.current_settings = self.load_settings()
    
    def load_settings(self) -> Dict[str, Any]:
        """설정 파일에서 설정 로드"""
        if os.path.exists(self.settings_file):
            try:
                with open(self.settings_file, 'r', encoding='utf-8') as f:
                    settings = json.load(f)
                    # 기본 설정과 병합
                    for key, value in self.default_settings.items():
                        if key not in settings:
                            settings[key] = value
                    return settings
            except Exception as e:
                print(f"설정 로드 실패: {e}")
        return self.default_settings.copy()
    
    def save_settings(self):
        """현재 설정을 파일에 저장"""
        try:
            with open(self.settings_file, 'w', encoding='utf-8') as f:
                json.dump(self.current_settings, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"설정 저장 실패: {e}")
    
    def get_setting(self, key: str, default=None):
        """설정값 가져오기"""
        return self.current_settings.get(key, default)
    
    def set_setting(self, key: str, value):
        """설정값 변경"""
        self.current_settings[key] = value
        self.save_settings()
        self.settings_changed.emit(self.current_settings)
    
    def get_font_size(self, base_size: int) -> int:
        """기본 폰트 크기에 스케일 적용"""
        return int(base_size * self.current_settings["font_scale"])
    
    def get_ui_size(self, base_size: int) -> int:
        """기본 UI 크기에 스케일 적용"""
        return int(base_size * self.current_settings["ui_scale"])
