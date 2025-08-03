"""
BPM 분석 및 게임 스타일 시각화 위젯
- BPM 자동 감지
- 비트 그리드 표시
- 게임 스타일 노트 매핑 시각화
- 1,2,3,4 키 매핑 지원
"""
import numpy as np
import librosa
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, 
    QSlider, QFrame, QSpinBox, QCheckBox
)
from PyQt5.QtCore import Qt, pyqtSignal, QTimer, QThread
from PyQt5.QtGui import QPainter, QPen, QBrush, QColor, QFont
from ui_widgets import ModernGroupBox, ModernButton

class BPMAnalyzer(QThread):
    """BPM 분석 스레드"""
    bpm_detected = pyqtSignal(float)  # 감지된 BPM
    analysis_progress = pyqtSignal(int)  # 분석 진행률
    analysis_finished = pyqtSignal()
    
    def __init__(self, audio_file_path: str):
        super().__init__()
        self.audio_file_path = audio_file_path
    
    def run(self):
        try:
            self.analysis_progress.emit(10)
            
            # 오디오 로드
            y, sr = librosa.load(self.audio_file_path, duration=60)  # 첫 60초만 분석
            self.analysis_progress.emit(30)
            
            # BPM 감지
            tempo, _ = librosa.beat.beat_track(y=y, sr=sr)
            self.analysis_progress.emit(70)
            
            # 결과 전송
            self.bpm_detected.emit(float(tempo))
            self.analysis_progress.emit(100)
            self.analysis_finished.emit()
            
        except Exception as e:
            print(f"BPM 분석 실패: {e}")
            self.bpm_detected.emit(120.0)  # 기본값
            self.analysis_finished.emit()

class GameVisualizationWidget(QWidget):
    """게임 스타일 시각화 위젯"""
    note_added = pyqtSignal(float, int)  # 시간, 레인 (1-4)
    
    def __init__(self):
        super().__init__()
        self.setMinimumSize(800, 600)
        self.setMaximumSize(800, 600)
        
        # 게임 상태
        self.current_time = 0.0
        self.bpm = 120.0
        self.notes = []  # [(time, lane), ...]
        self.is_playing = False
        self.audio_duration = 0.0
        
        # 시각화 설정
        self.lane_width = 150
        self.lane_colors = [
            QColor(255, 100, 100, 100),  # 빨간색 (1번 키)
            QColor(100, 255, 100, 100),  # 초록색 (2번 키)  
            QColor(100, 100, 255, 100),  # 파란색 (3번 키)
            QColor(255, 255, 100, 100)   # 노란색 (4번 키)
        ]
        self.note_colors = [
            QColor(255, 150, 150),  # 빨간색
            QColor(150, 255, 150),  # 초록색
            QColor(150, 150, 255),  # 파란색  
            QColor(255, 255, 150)   # 노란색
        ]
        
        # 타이머 설정
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_visualization)
        
        self.setStyleSheet("""
            GameVisualizationWidget {
                background-color: #1a1a1a;
                border: 2px solid #61afef;
                border-radius: 10px;
            }
        """)
    
    def set_bpm(self, bpm: float):
        """BPM 설정"""
        self.bpm = bpm
        self.update()
    
    def set_audio_duration(self, duration: float):
        """오디오 길이 설정"""
        self.audio_duration = duration
    
    def add_note(self, time: float, lane: int):
        """노트 추가 (lane: 1-4)"""
        if 1 <= lane <= 4:
            self.notes.append((time, lane - 1))  # 0-3으로 변환
            self.note_added.emit(time, lane)
            self.update()
    
    def remove_note_at_time(self, time: float, lane: int, tolerance: float = 0.1):
        """특정 시간과 레인의 노트 제거"""
        lane_idx = lane - 1
        self.notes = [
            (t, l) for t, l in self.notes 
            if not (abs(t - time) < tolerance and l == lane_idx)
        ]
        self.update()
    
    def clear_notes(self):
        """모든 노트 지우기"""
        self.notes.clear()
        self.update()
    
    def set_current_time(self, time: float):
        """현재 재생 시간 설정"""
        self.current_time = time
        self.update()
    
    def start_visualization(self):
        """시각화 시작"""
        self.is_playing = True
        self.timer.start(16)  # 60 FPS
    
    def stop_visualization(self):
        """시각화 중지"""
        self.is_playing = False
        self.timer.stop()
    
    def update_visualization(self):
        """시각화 업데이트"""
        self.update()
    
    def paintEvent(self, event):
        """위젯 그리기"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        # 배경
        painter.fillRect(self.rect(), QColor(26, 26, 26))
        
        # 레인 그리기
        self.draw_lanes(painter)
        
        # BPM 그리드 그리기
        self.draw_bpm_grid(painter)
        
        # 노트 그리기
        self.draw_notes(painter)
        
        # 현재 시간 라인 그리기
        self.draw_time_line(painter)
        
        # 정보 표시
        self.draw_info(painter)
    
    def draw_lanes(self, painter):
        """레인 그리기"""
        height = self.height()
        lane_start_x = (self.width() - 4 * self.lane_width) // 2
        
        for i in range(4):
            x = lane_start_x + i * self.lane_width
            
            # 레인 배경
            painter.fillRect(x, 0, self.lane_width, height, self.lane_colors[i])
            
            # 레인 경계선
            painter.setPen(QPen(QColor(255, 255, 255, 100), 2))
            painter.drawLine(x, 0, x, height)
            
            # 키 번호 표시
            painter.setPen(QPen(QColor(255, 255, 255), 2))
            painter.setFont(QFont("Arial", 20, QFont.Weight.Bold))
            painter.drawText(x + self.lane_width//2 - 10, height - 30, str(i + 1))
    
    def draw_bpm_grid(self, painter):
        """BPM 기준 그리드 그리기"""
        if self.bpm <= 0:
            return
            
        height = self.height()
        beat_interval = 60.0 / self.bpm  # 초 단위
        pixels_per_second = height / max(10.0, self.audio_duration or 10.0)
        
        # 현재 시간 기준으로 그리드 계산
        start_beat = int(self.current_time / beat_interval)
        end_beat = start_beat + int(height / (beat_interval * pixels_per_second)) + 2
        
        painter.setPen(QPen(QColor(255, 255, 255, 50), 1))
        
        for beat in range(start_beat, end_beat):
            beat_time = beat * beat_interval
            y = height - int((beat_time - self.current_time) * pixels_per_second) - height//2
            
            if 0 <= y <= height:
                # 강박 (4박자마다)
                if beat % 4 == 0:
                    painter.setPen(QPen(QColor(255, 255, 255, 150), 2))
                else:
                    painter.setPen(QPen(QColor(255, 255, 255, 80), 1))
                
                painter.drawLine(0, y, self.width(), y)
    
    def draw_notes(self, painter):
        """노트 그리기"""
        if not self.notes:
            return
            
        height = self.height()
        lane_start_x = (self.width() - 4 * self.lane_width) // 2
        pixels_per_second = height / max(10.0, self.audio_duration or 10.0)
        note_height = 20
        
        for note_time, lane in self.notes:
            # 노트 위치 계산
            x = lane_start_x + lane * self.lane_width + 10
            y = height - int((note_time - self.current_time) * pixels_per_second) - height//2
            
            # 화면에 보이는 노트만 그리기
            if -note_height <= y <= height + note_height:
                # 노트 그리기
                painter.fillRect(
                    x, y - note_height//2, 
                    self.lane_width - 20, note_height,
                    self.note_colors[lane]
                )
                
                # 노트 테두리
                painter.setPen(QPen(QColor(255, 255, 255), 2))
                painter.drawRect(
                    x, y - note_height//2,
                    self.lane_width - 20, note_height
                )
    
    def draw_time_line(self, painter):
        """현재 시간 라인 그리기"""
        if self.is_playing:
            painter.setPen(QPen(QColor(255, 0, 0), 3))
            y = self.height() // 2
            painter.drawLine(0, y, self.width(), y)
    
    def draw_info(self, painter):
        """정보 표시"""
        painter.setPen(QPen(QColor(255, 255, 255), 1))
        painter.setFont(QFont("Arial", 12))
        
        info_text = f"BPM: {self.bpm:.1f} | 시간: {self.current_time:.1f}s | 노트: {len(self.notes)}개"
        painter.drawText(10, 20, info_text)
    
    def mousePressEvent(self, event):
        """마우스 클릭으로 노트 추가/제거"""
        if event.button() == Qt.MouseButton.LeftButton:
            lane = self.get_lane_from_position(event.x())
            time = self.get_time_from_position(event.y())
            
            if lane is not None and time >= 0:
                # 기존 노트가 있는지 확인
                existing_note = False
                for note_time, note_lane in self.notes:
                    if abs(note_time - time) < 0.2 and note_lane == lane:
                        self.remove_note_at_time(note_time + 0.01, lane + 1)
                        existing_note = True
                        break
                
                if not existing_note:
                    self.add_note(time, lane + 1)
    
    def get_lane_from_position(self, x):
        """X 좌표에서 레인 번호 계산"""
        lane_start_x = (self.width() - 4 * self.lane_width) // 2
        if x < lane_start_x:
            return None
            
        lane = (x - lane_start_x) // self.lane_width
        return lane if 0 <= lane < 4 else None
    
    def get_time_from_position(self, y):
        """Y 좌표에서 시간 계산"""
        height = self.height()
        pixels_per_second = height / max(10.0, self.audio_duration or 10.0)
        
        # 화면 중앙이 현재 시간
        time_offset = (height//2 - y) / pixels_per_second
        return self.current_time + time_offset

class BPMVisualizationWidget(QWidget):
    """BPM 분석 및 시각화 통합 위젯"""
    bpm_changed = pyqtSignal(float)
    note_added = pyqtSignal(float, int)
    
    def __init__(self):
        super().__init__()
        self.current_bpm = 120.0
        self.analyzer = None
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        
        # BPM 컨트롤 그룹
        bpm_group = ModernGroupBox("🎵 BPM 설정 및 분석")
        bpm_layout = QHBoxLayout(bpm_group)
        bpm_layout.setSpacing(15)
        
        # BPM 표시
        self.bpm_label = QLabel("BPM: 120.0")
        self.bpm_label.setStyleSheet("QLabel { font-size: 18px; font-weight: bold; }")
        bpm_layout.addWidget(self.bpm_label)
        
        # BPM 수동 조정
        self.bpm_spinbox = QSpinBox()
        self.bpm_spinbox.setRange(60, 200)
        self.bpm_spinbox.setValue(120)
        self.bpm_spinbox.setSuffix(" BPM")
        self.bpm_spinbox.valueChanged.connect(self.on_bpm_manual_change)
        bpm_layout.addWidget(self.bpm_spinbox)
        
        # BPM 자동 감지 버튼
        self.analyze_btn = ModernButton("🔍 BPM 자동 감지", primary=True)
        self.analyze_btn.clicked.connect(self.analyze_bpm)
        bpm_layout.addWidget(self.analyze_btn)
        
        # 그리드 표시 옵션
        self.show_grid_cb = QCheckBox("비트 그리드 표시")
        self.show_grid_cb.setChecked(True)
        bpm_layout.addWidget(self.show_grid_cb)
        
        bpm_layout.addStretch()
        layout.addWidget(bpm_group)
        
        # 게임 시각화
        viz_group = ModernGroupBox("🎮 게임 스타일 노트 매핑")
        viz_layout = QVBoxLayout(viz_group)
        
        # 안내 텍스트
        help_label = QLabel(
            "💡 <b>사용법:</b><br/>"
            "• 클릭하여 노트 추가/제거<br/>"
            "• 1,2,3,4 키로 각 레인에 노트 추가<br/>"
            "• 빨강(1), 초록(2), 파랑(3), 노랑(4)"
        )
        help_label.setWordWrap(True)
        help_label.setStyleSheet("QLabel { color: #abb2bf; font-size: 14px; }")
        viz_layout.addWidget(help_label)
        
        # 게임 시각화 위젯
        self.game_viz = GameVisualizationWidget()
        self.game_viz.note_added.connect(self.note_added.emit)
        viz_layout.addWidget(self.game_viz)
        
        # 컨트롤 버튼들
        control_layout = QHBoxLayout()
        
        self.clear_notes_btn = ModernButton("🗑️ 모든 노트 지우기")
        self.clear_notes_btn.clicked.connect(self.game_viz.clear_notes)
        control_layout.addWidget(self.clear_notes_btn)
        
        control_layout.addStretch()
        
        viz_layout.addLayout(control_layout)
        layout.addWidget(viz_group)
    
    def set_audio_file(self, file_path: str, duration: float):
        """오디오 파일 설정"""
        self.audio_file_path = file_path
        self.game_viz.set_audio_duration(duration)
        self.analyze_btn.setEnabled(True)
    
    def analyze_bpm(self):
        """BPM 자동 분석"""
        if not hasattr(self, 'audio_file_path'):
            return
            
        self.analyze_btn.setEnabled(False)
        self.analyze_btn.setText("🔍 분석 중...")
        
        self.analyzer = BPMAnalyzer(self.audio_file_path)
        self.analyzer.bpm_detected.connect(self.on_bpm_detected)
        self.analyzer.analysis_finished.connect(self.on_analysis_finished)
        self.analyzer.start()
    
    def on_bpm_detected(self, bpm: float):
        """BPM 감지 완료"""
        self.current_bpm = bpm
        self.bpm_spinbox.setValue(int(bpm))
        self.update_bpm_display()
        self.game_viz.set_bpm(bpm)
        self.bpm_changed.emit(bpm)
    
    def on_analysis_finished(self):
        """분석 완료"""
        self.analyze_btn.setEnabled(True)
        self.analyze_btn.setText("🔍 BPM 자동 감지")
    
    def on_bpm_manual_change(self, bpm: int):
        """수동 BPM 변경"""
        self.current_bpm = float(bpm)
        self.update_bpm_display()
        self.game_viz.set_bpm(self.current_bpm)
        self.bpm_changed.emit(self.current_bpm)
    
    def update_bpm_display(self):
        """BPM 표시 업데이트"""
        self.bpm_label.setText(f"BPM: {self.current_bpm:.1f}")
    
    def set_current_time(self, time: float):
        """현재 재생 시간 설정"""
        self.game_viz.set_current_time(time)
    
    def start_visualization(self):
        """시각화 시작"""
        self.game_viz.start_visualization()
    
    def stop_visualization(self):
        """시각화 중지"""
        self.game_viz.stop_visualization()
    
    def keyPressEvent(self, event):
        """키 입력으로 노트 추가"""
        if hasattr(self, 'audio_file_path'):
            current_time = self.game_viz.current_time
            
            if event.key() == Qt.Key.Key_1:
                self.game_viz.add_note(current_time, 1)
            elif event.key() == Qt.Key.Key_2:
                self.game_viz.add_note(current_time, 2)
            elif event.key() == Qt.Key.Key_3:
                self.game_viz.add_note(current_time, 3)
            elif event.key() == Qt.Key.Key_4:
                self.game_viz.add_note(current_time, 4)
            else:
                super().keyPressEvent(event)
        else:
            super().keyPressEvent(event)
