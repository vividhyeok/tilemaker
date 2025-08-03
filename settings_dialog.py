"""
설정 대화상자
- 폰트 크기 및 UI 스케일 조정
- 실시간 미리보기
"""
from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QSlider, 
    QPushButton, QGroupBox, QSpacerItem, QSizePolicy
)
from PyQt5.QtCore import Qt, pyqtSignal
from settings_manager import SettingsManager

class SettingsDialog(QDialog):
    """설정 대화상자"""
    settings_applied = pyqtSignal()
    
    def __init__(self, settings_manager: SettingsManager, parent=None):
        super().__init__(parent)
        self.settings_manager = settings_manager
        self.init_ui()
        self.load_current_settings()
    
    def init_ui(self):
        self.setWindowTitle("⚙️ 설정")
        self.setFixedSize(1000, 700)  # 크기 더 증가
        self.setModal(True)
        
        layout = QVBoxLayout(self)
        layout.setSpacing(25)  # 간격 증가
        layout.setContentsMargins(40, 40, 40, 40)  # 여백 더 증가
        
        # 폰트 크기 설정
        font_group = QGroupBox("📝 폰트 크기")
        font_layout = QVBoxLayout(font_group)
        
        self.font_label = QLabel("폰트 크기: 100%")
        font_layout.addWidget(self.font_label)
        
        self.font_slider = QSlider(Qt.Orientation.Horizontal)
        self.font_slider.setRange(50, 200)  # 50% ~ 200%
        self.font_slider.setValue(100)
        self.font_slider.setTickPosition(QSlider.TickPosition.TicksBelow)
        self.font_slider.setTickInterval(25)
        self.font_slider.valueChanged.connect(self.on_font_scale_changed)
        font_layout.addWidget(self.font_slider)
        
        layout.addWidget(font_group)
        
        # UI 크기 설정
        ui_group = QGroupBox("📐 UI 요소 크기")
        ui_layout = QVBoxLayout(ui_group)
        
        self.ui_label = QLabel("UI 크기: 100%")
        ui_layout.addWidget(self.ui_label)
        
        self.ui_slider = QSlider(Qt.Orientation.Horizontal)
        self.ui_slider.setRange(50, 200)  # 50% ~ 200%
        self.ui_slider.setValue(100)
        self.ui_slider.setTickPosition(QSlider.TickPosition.TicksBelow)
        self.ui_slider.setTickInterval(25)
        self.ui_slider.valueChanged.connect(self.on_ui_scale_changed)
        ui_layout.addWidget(self.ui_slider)
        
        layout.addWidget(ui_group)
        
        # 미리보기 영역
        preview_group = QGroupBox("👀 미리보기")
        preview_layout = QVBoxLayout(preview_group)
        
        self.preview_label = QLabel("이것은 미리보기 텍스트입니다. 📝")
        self.preview_label.setStyleSheet("QLabel { padding: 10px; background-color: #3e4451; border-radius: 5px; }")
        preview_layout.addWidget(self.preview_label)
        
        self.preview_button = QPushButton("🎹 미리보기 버튼")
        self.preview_button.setEnabled(False)
        preview_layout.addWidget(self.preview_button)
        
        layout.addWidget(preview_group)
        
        layout.addItem(QSpacerItem(20, 40, QSizePolicy.Minimum, QSizePolicy.Expanding))
        
        # 버튼들
        button_layout = QHBoxLayout()
        button_layout.setSpacing(15)  # 간격 증가
        
        self.reset_button = QPushButton("🔄 기본값으로 재설정")
        self.reset_button.clicked.connect(self.reset_to_defaults)
        self.reset_button.setMinimumHeight(45)  # 최소 높이 설정
        self.reset_button.setMinimumWidth(150)  # 최소 너비 설정
        button_layout.addWidget(self.reset_button)
        
        button_layout.addStretch()
        
        self.cancel_button = QPushButton("❌ 취소")
        self.cancel_button.clicked.connect(self.reject)
        self.cancel_button.setMinimumHeight(45)  # 최소 높이 설정
        self.cancel_button.setMinimumWidth(100)  # 최소 너비 설정
        button_layout.addWidget(self.cancel_button)
        
        self.apply_button = QPushButton("✅ 적용")
        self.apply_button.clicked.connect(self.apply_settings)
        self.apply_button.setMinimumHeight(45)  # 최소 높이 설정
        self.apply_button.setMinimumWidth(100)  # 최소 너비 설정
        button_layout.addWidget(self.apply_button)
        
        layout.addLayout(button_layout)
    
    def load_current_settings(self):
        """현재 설정값을 UI에 로드"""
        font_scale = self.settings_manager.get_setting("font_scale", 1.0) or 1.0
        ui_scale = self.settings_manager.get_setting("ui_scale", 1.0) or 1.0
        
        self.font_slider.setValue(int(font_scale * 100))
        self.ui_slider.setValue(int(ui_scale * 100))
        
        self.update_preview()
    
    def on_font_scale_changed(self, value):
        """폰트 크기 슬라이더 변경"""
        self.font_label.setText(f"폰트 크기: {value}%")
        self.update_preview()
    
    def on_ui_scale_changed(self, value):
        """UI 크기 슬라이더 변경"""
        self.ui_label.setText(f"UI 크기: {value}%")
        self.update_preview()
    
    def update_preview(self):
        """미리보기 업데이트"""
        font_scale = self.font_slider.value() / 100.0
        ui_scale = self.ui_slider.value() / 100.0
        
        # 미리보기 스타일 적용
        font_size = int(26 * font_scale)  # 기본 26px
        padding = int(10 * ui_scale)
        border_radius = int(5 * ui_scale)
        
        label_style = f"""
            QLabel {{ 
                font-size: {font_size}px; 
                padding: {padding}px; 
                background-color: #3e4451; 
                border-radius: {border_radius}px; 
                color: #abb2bf;
            }}
        """
        self.preview_label.setStyleSheet(label_style)
        
        button_font_size = int(24 * font_scale)
        button_padding = int(8 * ui_scale)
        button_style = f"""
            QPushButton {{ 
                font-size: {button_font_size}px; 
                padding: {button_padding}px {button_padding * 2}px; 
                background-color: #3e4451; 
                color: #abb2bf; 
                border: 1px solid #3e4451; 
                border-radius: {border_radius}px; 
            }}
        """
        self.preview_button.setStyleSheet(button_style)
    
    def reset_to_defaults(self):
        """기본값으로 재설정"""
        self.font_slider.setValue(100)
        self.ui_slider.setValue(100)
    
    def apply_settings(self):
        """설정 적용"""
        font_scale = self.font_slider.value() / 100.0
        ui_scale = self.ui_slider.value() / 100.0
        
        self.settings_manager.set_setting("font_scale", font_scale)
        self.settings_manager.set_setting("ui_scale", ui_scale)
        
        self.settings_applied.emit()
        self.accept()
