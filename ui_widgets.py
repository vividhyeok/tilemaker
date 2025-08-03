"""
현대적인 UI 위젯 (개선 버전)
- WaveformWidget: 실제 오디오 파형 데이터를 시각화하도록 개선
- ThumbnailLabel: YouTube 썸네일을 비동기적으로 로드하는 라벨 추가
- 전반적인 스타일 및 구조 개선
"""
import os
import urllib.request
from typing import List
import numpy as np
from PyQt5.QtWidgets import (
    QPushButton, QGroupBox, QLineEdit, QProgressBar, QListWidget, 
    QTableWidget, QWidget, QSlider, QStatusBar, QLabel, QListWidgetItem
)
from PyQt5.QtCore import Qt, pyqtSignal, QThread, QObject
from PyQt5.QtGui import QPainter, QColor, QPen, QBrush, QLinearGradient, QPixmap, QFont
from note_manager import NoteData

# --- 비동기 썸네일 로더 ---
class ThumbnailLoader(QObject):
    """썸네일 이미지를 백그라운드에서 로드하는 워커"""
    finished = pyqtSignal(bytes)

    def __init__(self, url):
        super().__init__()
        self.url = url

    def run(self):
        try:
            with urllib.request.urlopen(self.url) as response:
                data = response.read()
                self.finished.emit(data)
        except Exception as e:
            print(f"썸네일 로드 실패: {e}")
            self.finished.emit(b'')

class ThumbnailLabel(QLabel):
    """YouTube 썸네일을 비동기적으로 로드하고 표시하는 라벨"""
    def __init__(self, url: str, parent=None):
        super().__init__(parent)
        self.setFixedSize(120, 90)
        self.setStyleSheet("background-color: #1e1e1e; border-radius: 4px;")
        self.setAlignment(Qt.AlignCenter)
        self.setText("로딩 중...")
        
        self.thread = QThread()
        self.loader = ThumbnailLoader(url)
        self.loader.moveToThread(self.thread)
        
        self.loader.finished.connect(self.set_thumbnail)
        self.thread.started.connect(self.loader.run)
        self.thread.start()

    def set_thumbnail(self, data: bytes):
        if data:
            pixmap = QPixmap()
            pixmap.loadFromData(data)
            self.setPixmap(pixmap.scaled(self.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation))
        else:
            self.setText("이미지 없음")
        self.thread.quit()
        self.thread.wait()

# --- 스타일링된 위젯들 ---
class ModernButton(QPushButton):
    """현대적인 스타일의 버튼"""
    def __init__(self, text: str, primary: bool = False):
        super().__init__(text)
        self.primary = primary
        self.setMinimumHeight(38)
        # 스타일은 main.py의 전역 스타일시트에서 관리

class ModernGroupBox(QGroupBox):
    """현대적인 스타일의 그룹박스"""
    def __init__(self, title: str):
        super().__init__(title)
        # 스타일은 main.py의 전역 스타일시트에서 관리

class ModernLineEdit(QLineEdit):
    """현대적인 스타일의 라인 에디트"""
    def __init__(self, placeholder: str = ""):
        super().__init__()
        if placeholder:
            self.setPlaceholderText(placeholder)
        self.setMinimumHeight(38)
        # 스타일은 main.py의 전역 스타일시트에서 관리

class ModernProgressBar(QProgressBar):
    """현대적인 스타일의 프로그레스 바"""
    def __init__(self):
        super().__init__()
        self.setMinimumHeight(10)
        self.setTextVisible(False)
        # 스타일은 main.py의 전역 스타일시트에서 관리

class ModernListWidget(QListWidget):
    """현대적인 스타일의 리스트 위젯"""
    def __init__(self):
        super().__init__()
        # 스타일은 main.py의 전역 스타일시트에서 관리

class ModernTableWidget(QTableWidget):
    """현대적인 스타일의 테이블 위젯"""
    def __init__(self):
        super().__init__()
        # 스타일은 main.py의 전역 스타일시트에서 관리

class VolumeSlider(QSlider):
    """볼륨 컨트롤 슬라이더"""
    def __init__(self):
        super().__init__(Qt.Horizontal)
        self.setRange(0, 100)
        self.setValue(70)
        self.setMinimumWidth(120)
        # 스타일은 main.py의 전역 스타일시트에서 관리

# --- 핵심 UI 위젯 ---
class WaveformWidget(QWidget):
    """오디오 파형 및 노트 시각화 위젯 (개선 버전)"""
    def __init__(self):
        super().__init__()
        self.waveform_data = None
        self.notes: List[NoteData] = []
        self.current_position_ms = 0
        self.duration_ms = 1
        self.zoom_factor = 1.0
        self.setMinimumHeight(120)
        self.setMaximumHeight(250)

    def set_waveform(self, data: List[float], duration: float):
        self.waveform_data = data
        self.duration_ms = duration
        self.update()

    def set_notes(self, notes: List[NoteData]):
        self.notes = notes
        self.update()

    def set_position(self, position_ms: int):
        self.current_position_ms = position_ms
        self.update()

    def set_zoom(self, zoom_factor: float):
        self.zoom_factor = zoom_factor
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        rect = self.rect()
        width, height = rect.width(), rect.height()

        # 배경 그리기
        painter.fillRect(rect, QColor("#1E1E1E"))

        if self.waveform_data is None or len(self.waveform_data) == 0:
            painter.setPen(QColor("#888"))
            painter.drawText(rect, Qt.AlignCenter, "오디오 파일을 로드하세요.")
            return

        # 파형 그리기
        pen = QPen(QColor("#007ACC"), 2)
        painter.setPen(pen)
        
        num_points = len(self.waveform_data)

        # 줌 레벨에 따른 시작/끝 인덱스 계산
        view_width_ms = self.duration_ms / self.zoom_factor
        start_ms = max(0, self.current_position_ms - view_width_ms / 2)
        end_ms = min(self.duration_ms, start_ms + view_width_ms)

        start_idx = int((start_ms / self.duration_ms) * num_points)
        end_idx = int((end_ms / self.duration_ms) * num_points)
        
        max_amp = np.max(self.waveform_data) if len(self.waveform_data) > 0 else 1
        if max_amp == 0: max_amp = 1.0

        for i in range(start_idx, end_idx - 1):
            x1 = width * ((i / num_points) * self.duration_ms - start_ms) / view_width_ms
            y1_amp = self.waveform_data[i] / max_amp
            y1 = height / 2 * (1 - y1_amp)

            x2 = width * (((i + 1) / num_points) * self.duration_ms - start_ms) / view_width_ms
            y2_amp = self.waveform_data[i+1] / max_amp
            y2 = height / 2 * (1 - y2_amp)
            
            painter.drawLine(int(x1), int(y1), int(x2), int(y2))
            painter.drawLine(int(x1), int(height - y1), int(x2), int(height - y2))

        # 노트 그리기
        for note in self.notes:
            if start_ms <= note.time <= end_ms:
                x = width * (note.time - start_ms) / view_width_ms
                y = (note.line - 0.5) * (height / 4)
                
                color = QColor("#28a745") # 기본 녹색
                if note.note_type == "long": color = QColor("#ffc107") # 노란색
                elif note.note_type == "special": color = QColor("#dc3545") # 빨간색
                
                painter.setBrush(color)
                painter.setPen(Qt.NoPen)
                painter.drawRect(int(x) - 2, 0, 4, height) # 전체 세로줄
                
                painter.setBrush(color.lighter(120))
                painter.setPen(color.darker(120))
                painter.drawEllipse(int(x) - 8, int(y) - 8, 16, 16)

        # 중앙 재생선 그리기
        playhead_x = width / 2
        painter.setPen(QPen(QColor("#E94560"), 2))
        painter.drawLine(int(playhead_x), 0, int(playhead_x), height)


class StatusBar(QStatusBar):
    """현대적인 스타일의 상태바"""
    def __init__(self):
        super().__init__()
        self.setFixedHeight(30)
        
        self.file_label = QLabel("파일 없음")
        self.position_label = QLabel("00:00.0 / 00:00.0")
        self.bpm_label = QLabel("BPM: --")
        self.notes_count_label = QLabel("노트: 0개")
        
        self.addWidget(self.file_label, 1)
        self.addPermanentWidget(self.notes_count_label)
        self.addPermanentWidget(self.bpm_label)
        self.addPermanentWidget(self.position_label)

    def update_file(self, filename: str):
        if filename:
            self.file_label.setText(f"📁 {os.path.basename(filename)}")
        else:
            self.file_label.setText("파일 없음")

    def update_position(self, current_ms: int, total_ms: int):
        def format_ms(ms):
            seconds = ms // 1000
            m, s = divmod(seconds, 60)
            return f"{int(m):02d}:{int(s):02d}.{int(ms % 1000 // 100)}"
        self.position_label.setText(f"{format_ms(current_ms)} / {format_ms(total_ms)}")

    def update_bpm(self, bpm: float):
        self.bpm_label.setText(f"BPM: {bpm:.1f}")

    def update_notes_count(self, count: int):
        self.notes_count_label.setText(f"노트: {count}개")
