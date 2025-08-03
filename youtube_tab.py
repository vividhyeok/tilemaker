"""
YouTube 검색 및 다운로드 탭 (Enhanced UI 통합 버전)
- 새로운 썸네일 기반 검색 결과 표시
- 향상된 다운로드 프로세스 UI
- 오류 처리 및 사용자 경험 개선
"""
from typing import List
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QMessageBox, 
    QInputDialog, QListWidgetItem, QFrame
)
from PyQt5.QtCore import pyqtSignal
from ui_widgets import (
    ModernGroupBox, ModernLineEdit, ModernButton, ModernProgressBar, 
    ModernListWidget, ThumbnailLabel
)
from youtube_downloader import (
    YouTubeDownloader, YouTubeDownloadThread, 
    YouTubeSearchThread, YouTubeSearchResult
)
from enhanced_youtube_widget import EnhancedYouTubeSearchWidget

class YouTubeTab(QWidget):
    """YouTube 검색 및 다운로드 탭"""
    audio_downloaded = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self.youtube_downloader = YouTubeDownloader()
        self.download_thread = None
        self.search_thread = None
        self.search_results = []

        self.init_ui()
        self.setup_connections()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(25)  # 간격 증가
        layout.setContentsMargins(20, 20, 20, 20)  # 여백 추가

        # --- 검색 섹션 ---
        search_group = ModernGroupBox("🔍 YouTube 음악 검색")
        search_layout = QHBoxLayout(search_group)
        search_layout.setSpacing(15)  # 간격 증가
        search_layout.setContentsMargins(15, 15, 15, 15)  # 여백 추가

        self.search_input = ModernLineEdit("아티스트와 곡명을 함께 입력하세요 (예: Ed Sheeran - Shape of You)")
        self.search_input.returnPressed.connect(self.start_search)
        self.search_input.setMinimumHeight(50)  # 높이 증가
        self.search_input.setMinimumWidth(800)  # 너비 지정
        search_layout.addWidget(self.search_input)

        self.search_btn = ModernButton("🔍 검색", primary=True)
        self.search_btn.setMinimumHeight(50)  # 높이 증가
        self.search_btn.setMinimumWidth(150)  # 너비 증가
        search_layout.addWidget(self.search_btn)

        layout.addWidget(search_group)

        # --- Enhanced YouTube Widget으로 교체 ---
        self.enhanced_youtube_widget = EnhancedYouTubeSearchWidget()
        self.enhanced_youtube_widget.download_requested.connect(self.on_download_requested)
        layout.addWidget(self.enhanced_youtube_widget)

        # --- 다운로드 상태 ---
        status_group = ModernGroupBox("📥 다운로드 상태")
        status_layout = QVBoxLayout(status_group)
        
        self.status_label = QLabel("검색어를 입력하고 검색 버튼을 누르세요.")
        self.status_label.setMinimumHeight(35)
        status_layout.addWidget(self.status_label)
        
        self.download_progress = ModernProgressBar()
        self.download_progress.setVisible(False)
        self.download_progress.setMinimumHeight(35)
        status_layout.addWidget(self.download_progress)
        
        layout.addWidget(status_group)

    def setup_connections(self):
        self.search_btn.clicked.connect(self.start_search)
        
        # YouTube downloader 시그널 연결
        self.youtube_downloader.search_finished.connect(self.on_search_finished)
        self.youtube_downloader.download_progress.connect(self.download_progress.setValue)
        self.youtube_downloader.download_finished.connect(self.on_download_finished)
        self.youtube_downloader.download_error.connect(self.on_download_error)
    
    def on_download_requested(self, url: str, title: str):
        """Enhanced widget에서 다운로드 요청이 올 때"""
        default_name = "".join(c for c in title if c.isalnum() or c in ' -_').strip()
        
        filename, ok = QInputDialog.getText(
            self, "파일 이름 설정", 
            "저장할 파일 이름을 입력하세요.", 
            text=default_name
        )
        
        if ok and filename.strip():
            self.download_youtube_video(url, filename.strip(), title)
    
    def download_youtube_video(self, youtube_url: str, filename: str, title: str):
        """실제 다운로드 실행"""
        self.status_label.setText(f"다운로드 시작: {title}")
        self.download_progress.setVisible(True)
        self.download_progress.setValue(0)
        
        self.download_thread = YouTubeDownloadThread(
            self.youtube_downloader, 
            youtube_url, 
            filename
        )
        self.download_thread.start()

    def start_search(self):
        query = self.search_input.text().strip()
        if not query:
            QMessageBox.warning(self, "입력 오류", "검색어를 입력해주세요.")
            return

        self.set_ui_for_searching(True)
        self.status_label.setText("검색 중...")
        
        # 실제 YouTube 검색 수행
        if self.search_thread and self.search_thread.isRunning():
            self.search_thread.quit()
            self.search_thread.wait()
        
        self.search_thread = YouTubeSearchThread(self.youtube_downloader, query)
        self.search_thread.start()
    
    def on_search_finished(self, results):
        """검색 완료 시 호출"""
        self.set_ui_for_searching(False)
        self.search_results = results
        
        if results:
            self.status_label.setText(f"{len(results)}개의 검색 결과를 찾았습니다.")
            # Enhanced widget에 결과 전달
            self.enhanced_youtube_widget.set_results(results)
        else:
            self.status_label.setText("검색 결과가 없습니다.")
            self.enhanced_youtube_widget.clear_results()

    def set_ui_for_searching(self, is_searching: bool):
        self.search_btn.setEnabled(not is_searching)
        self.search_input.setEnabled(not is_searching)
        if is_searching:
            self.search_btn.setText("🔍 검색 중...")
        else:
            self.search_btn.setText("🔍 검색")

    def on_download_finished(self, file_path: str):
        self.download_progress.setVisible(False)
        self.status_label.setText(f"다운로드 완료: {file_path}")
        self.audio_downloaded.emit(file_path)
        QMessageBox.information(self, "완료", f"음악이 성공적으로 다운로드되었습니다.\n\n저장 위치: {file_path}")

    def on_download_error(self, error: str):
        self.download_progress.setVisible(False)
        self.status_label.setText("다운로드 실패")
        QMessageBox.critical(self, "다운로드 오류", f"다운로드 중 오류가 발생했습니다:\n\n{error}")
