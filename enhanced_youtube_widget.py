"""
향상된 YouTube 검색 결과 위젯
- 썸네일 이미지 표시
- 상세 정보 표시 (제목, 재생시간, 채널)
- 선택 가능한 리스트 아이템
"""
import requests
from PyQt5.QtWidgets import (
    QWidget, QHBoxLayout, QVBoxLayout, QLabel, QPushButton, 
    QListWidget, QListWidgetItem, QFrame
)
from PyQt5.QtCore import Qt, pyqtSignal, QThread
from PyQt5.QtGui import QPixmap
from ui_widgets import ModernButton

class ThumbnailLoader(QThread):
    """썸네일 이미지를 비동기로 로드하는 스레드"""
    thumbnail_loaded = pyqtSignal(str, QPixmap)  # URL, 이미지
    
    def __init__(self, url: str):
        super().__init__()
        self.url = url
    
    def run(self):
        try:
            # 기본 헤더 추가로 더 안정적인 요청
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            response = requests.get(self.url, timeout=10, headers=headers)
            if response.status_code == 200:
                pixmap = QPixmap()
                if pixmap.loadFromData(response.content):
                    self.thumbnail_loaded.emit(self.url, pixmap)
        except Exception as e:
            print(f"썸네일 로드 실패: {e}")
            # 기본 이미지나 빈 픽스맵 전송
            default_pixmap = QPixmap(120, 90)
            default_pixmap.fill()
            self.thumbnail_loaded.emit(self.url, default_pixmap)

class YouTubeResultItem(QWidget):
    """YouTube 검색 결과를 표시하는 위젯"""
    download_requested = pyqtSignal(str, str)  # URL, 제목
    
    def __init__(self, title: str, url: str, duration: str, thumbnail_url: str, channel: str = ""):
        super().__init__()
        self.title = title
        self.url = url
        self.duration = duration
        self.thumbnail_url = thumbnail_url
        self.channel = channel
        self.thumbnail_loader = None
        self.init_ui()
        self.load_thumbnail()
    
    def init_ui(self):
        layout = QHBoxLayout(self)
        layout.setSpacing(15)
        layout.setContentsMargins(10, 10, 10, 10)
        
        # 썸네일 영역
        self.thumbnail_label = QLabel()
        self.thumbnail_label.setFixedSize(120, 90)
        self.thumbnail_label.setStyleSheet("""
            QLabel {
                background-color: #3e4451;
                border: 1px solid #61afef;
                border-radius: 5px;
                color: #abb2bf;
                font-size: 12px;
            }
        """)
        self.thumbnail_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.thumbnail_label.setText("로딩...")
        layout.addWidget(self.thumbnail_label)
        
        # 정보 영역
        info_layout = QVBoxLayout()
        info_layout.setSpacing(5)
        
        # 제목
        self.title_label = QLabel(self.title)
        self.title_label.setWordWrap(True)
        self.title_label.setStyleSheet("""
            QLabel {
                font-size: 16px;
                font-weight: bold;
                color: #e0e0e0;
                max-height: 40px;
            }
        """)
        info_layout.addWidget(self.title_label)
        
        # 채널과 재생시간
        details_layout = QHBoxLayout()
        details_layout.setSpacing(20)
        
        if self.channel:
            self.channel_label = QLabel(f"채널: {self.channel}")
            self.channel_label.setStyleSheet("QLabel { color: #abb2bf; font-size: 14px; }")
            details_layout.addWidget(self.channel_label)
        
        self.duration_label = QLabel(f"재생시간: {self.duration}")
        self.duration_label.setStyleSheet("QLabel { color: #abb2bf; font-size: 14px; }")
        details_layout.addWidget(self.duration_label)
        
        details_layout.addStretch()
        info_layout.addLayout(details_layout)
        
        info_layout.addStretch()
        layout.addLayout(info_layout)
        
        # 다운로드 버튼
        self.download_btn = ModernButton("⬇️ 다운로드", primary=True)
        self.download_btn.setFixedSize(120, 40)
        self.download_btn.clicked.connect(self.on_download_clicked)
        layout.addWidget(self.download_btn)
        
        # 전체 위젯 스타일
        self.setStyleSheet("""
            YouTubeResultItem {
                background-color: #282c34;
                border: 1px solid #3e4451;
                border-radius: 8px;
                margin: 2px;
            }
            YouTubeResultItem:hover {
                background-color: #3a3f4b;
                border-color: #61afef;
            }
        """)
    
    def load_thumbnail(self):
        """썸네일 이미지 로드"""
        if self.thumbnail_url:
            self.thumbnail_loader = ThumbnailLoader(self.thumbnail_url)
            self.thumbnail_loader.thumbnail_loaded.connect(self.set_thumbnail)
            self.thumbnail_loader.start()
    
    def set_thumbnail(self, url: str, pixmap: QPixmap):
        """썸네일 이미지 설정"""
        if url == self.thumbnail_url:
            scaled_pixmap = pixmap.scaled(118, 88, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
            self.thumbnail_label.setPixmap(scaled_pixmap)
    
    def on_download_clicked(self):
        """다운로드 버튼 클릭"""
        self.download_requested.emit(self.url, self.title)

class EnhancedYouTubeSearchWidget(QWidget):
    """향상된 YouTube 검색 결과 표시 위젯"""
    download_requested = pyqtSignal(str, str)  # URL, 제목
    
    def __init__(self):
        super().__init__()
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(10)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # 결과 목록
        self.results_list = QListWidget()
        self.results_list.setStyleSheet("""
            QListWidget {
                background-color: #21252b;
                border: 1px solid #3e4451;
                border-radius: 8px;
                selection-background-color: transparent;
            }
            QListWidget::item {
                background-color: transparent;
                border: none;
                padding: 5px;
                margin: 2px;
            }
        """)
        layout.addWidget(self.results_list)
    
    def clear_results(self):
        """검색 결과 지우기"""
        self.results_list.clear()
    
    def add_result(self, title: str, url: str, duration: str, thumbnail_url: str, channel: str = ""):
        """검색 결과 추가"""
        item_widget = YouTubeResultItem(title, url, duration, thumbnail_url, channel)
        item_widget.download_requested.connect(self.download_requested.emit)
        
        item = QListWidgetItem()
        item.setSizeHint(item_widget.sizeHint())
        
        self.results_list.addItem(item)
        self.results_list.setItemWidget(item, item_widget)
    
    def search_videos(self, query: str):
        """YouTube 동영상 검색 (외부에서 호출됨)"""
        # 검색 결과 초기화
        self.clear_results()
        
        # 검색은 youtube_tab.py에서 처리하고 결과만 받아 표시
        # 이 메서드는 호환성을 위해 추가됨
        pass
    
    def set_results(self, results):
        """검색 결과 일괄 설정"""
        self.clear_results()
        for result in results:
            self.add_result(
                result.title,
                result.url, 
                result.duration,
                result.thumbnail,
                getattr(result, 'channel', '')
            )
