"""
노트 매핑 작업 탭 (기본 버전)
- 기본 파형 매핑 기능
- 노트 추가/제거 기능
- 오디오 재생 컨트롤
"""
print(">>> mapping_tab.py loaded")

import os
from typing import List
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFileDialog,
    QMessageBox, QTableWidgetItem, QSlider, QFrame, QSplitter,
    QHeaderView, QSpinBox
)
from PyQt5.QtCore import Qt, pyqtSignal
from ui_widgets import (
    ModernGroupBox, ModernButton, ModernTableWidget, WaveformWidget, 
    VolumeSlider
)
from note_manager import NoteManager, NoteData
from audio_player import AudioPlayer
from audio_analyzer import AudioAnalyzer, AudioAnalysisThread
import tempfile
from pydub import AudioSegment

class MappingTab(QWidget):
    """노트 매핑 작업 탭"""
    def __init__(self):
        super().__init__()
        # Initialize note manager, audio player, and analyzer
        self.note_manager = NoteManager()
        self.audio_player = AudioPlayer()
        self.audio_analyzer = AudioAnalyzer()
        self.current_audio_file = None
        self.audio_duration = 0
        self.analysis_thread = None

        # Build UI and connections
        self.init_ui()
        self.setup_connections()
        self.update_ui_states()

    def init_ui(self):
        # Set up main layout
        main_layout = QHBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        self.setLayout(main_layout)

        splitter = QSplitter(Qt.Orientation.Horizontal)
        
        # 왼쪽 패널: 컨트롤 및 시각화
        left_panel = QFrame()
        left_layout = QVBoxLayout(left_panel)
        left_layout.setSpacing(15)

        # 오디오 컨트롤
        audio_group = ModernGroupBox("🎵 오디오 컨트롤")
        audio_layout = QVBoxLayout(audio_group)
        
        control_buttons_layout = QHBoxLayout()
        self.load_btn = ModernButton("📁 오디오 로드", primary=True)
        self.play_btn = ModernButton("▶️ 재생")
        self.stop_btn = ModernButton("⏹️ 정지")
        control_buttons_layout.addWidget(self.load_btn)
        control_buttons_layout.addWidget(self.play_btn)
        control_buttons_layout.addWidget(self.stop_btn)
        control_buttons_layout.addStretch()
        audio_layout.addLayout(control_buttons_layout)

        # 오디오 세그먼트 설정
        segment_layout = QHBoxLayout()
        self.start_spin = QSpinBox()
        self.start_spin.setRange(0, 3600)
        self.start_spin.setPrefix("시작: ")
        self.start_spin.setSuffix("초")
        self.end_spin = QSpinBox()
        self.end_spin.setRange(0, 3600)
        self.end_spin.setPrefix("종료: ")
        self.end_spin.setSuffix("초")
        segment_layout.addWidget(self.start_spin)
        segment_layout.addWidget(self.end_spin)
        segment_layout.addStretch()
        audio_layout.addLayout(segment_layout)

        # 볼륨 및 줌
        sliders_layout = QHBoxLayout()
        sliders_layout.addWidget(QLabel("🔊 볼륨:"))
        self.volume_slider = VolumeSlider()
        sliders_layout.addWidget(self.volume_slider)
        sliders_layout.addSpacing(20)
        sliders_layout.addWidget(QLabel("🔍 확대:"))
        self.zoom_slider = QSlider(Qt.Orientation.Horizontal)
        self.zoom_slider.setRange(10, 500) # 1x to 50x zoom
        self.zoom_slider.setValue(10)
        sliders_layout.addWidget(self.zoom_slider)
        audio_layout.addLayout(sliders_layout)
        left_layout.addWidget(audio_group)

        # 파형 위젯
        self.waveform_widget = WaveformWidget()
        left_layout.addWidget(self.waveform_widget, 1)

        # 오른쪽 패널: 노트 목록 및 가이드
        right_panel = QFrame()
        right_layout = QVBoxLayout(right_panel)
        right_layout.setSpacing(15)

        # 노트 목록
        notes_group = ModernGroupBox("🎵 노트 목록")
        notes_layout = QVBoxLayout(notes_group)
        self.notes_table = ModernTableWidget()
        self.notes_table.setColumnCount(4)
        self.notes_table.setHorizontalHeaderLabels(["시간 (ms)", "레인", "타입", "삭제"])
        header = self.notes_table.horizontalHeader()
        if header:
            # 테이블 칼럼을 화면 폭에 맞게 자동 분배
            header.setSectionResizeMode(QHeaderView.Stretch)
        self.notes_table.setColumnWidth(0, 80)
        self.notes_table.setColumnWidth(1, 50)
        self.notes_table.setColumnWidth(2, 80)
        self.notes_table.setColumnWidth(3, 50)
        notes_layout.addWidget(self.notes_table)
        # 노트 컨트롤(전체 삭제 버튼)
        notes_controls = QHBoxLayout()
        self.clear_notes_btn = ModernButton("🗑️ 전체 노트 삭제")
        notes_controls.addWidget(self.clear_notes_btn)
        notes_controls.addStretch()
        notes_layout.addLayout(notes_controls)
        # 노트 그룹 추가
        right_layout.addWidget(notes_group)

        # 키 매핑 가이드
        guide_group = ModernGroupBox("⌨️ 키보드 가이드")
        guide_layout = QVBoxLayout(guide_group)
        guide_text = QLabel("<b>재생 중:</b> 1, 2, 3, 4 키로 노트 추가\n" \
                            "<b>항상:</b> 스페이스바로 재생/일시정지, ESC로 정지")
        guide_text.setWordWrap(True)
        guide_layout.addWidget(guide_text)
        right_layout.addWidget(guide_group)

        splitter.addWidget(left_panel)
        splitter.addWidget(right_panel)
        splitter.setSizes([600, 300])
        main_layout.addWidget(splitter)

    def setup_connections(self):
        self.load_btn.clicked.connect(self.load_audio_file)
        self.play_btn.clicked.connect(self.toggle_playback)
        self.stop_btn.clicked.connect(self.stop_playback)
        self.volume_slider.valueChanged.connect(self.change_volume)
        self.zoom_slider.valueChanged.connect(lambda v: self.waveform_widget.set_zoom(v / 10.0))
        self.clear_notes_btn.clicked.connect(self.clear_all_notes)

        self.audio_player.position_changed.connect(self.update_position)
        self.audio_player.playback_finished.connect(self.on_playback_finished)
        self.note_manager.notes_changed.connect(self.update_notes_display)
        self.audio_analyzer.analysis_finished.connect(self.on_analysis_finished)
        self.audio_analyzer.analysis_error.connect(self.on_analysis_error)

    def load_audio_file(self, file_path=None):
        if not file_path:
            file_path, _ = QFileDialog.getOpenFileName(self, "오디오 파일 선택", "", "Audio Files (*.mp3 *.wav *.m4a *.flac *.ogg)")
        
        if file_path and os.path.exists(file_path):
            # 오디오 전체 길이에 맞춰 스핀박스 범위 및 기본값 설정
            try:
                audio_full = AudioSegment.from_file(file_path)
                dur_sec = int(len(audio_full) / 1000)
                self.start_spin.setRange(0, dur_sec)
                self.end_spin.setRange(0, dur_sec)
                self.end_spin.setValue(dur_sec)
            except Exception:
                pass
            # 지정된 구간만 자르기
            try:
                audio = AudioSegment.from_file(file_path)
                start_ms = self.start_spin.value() * 1000
                end_ms = self.end_spin.value() * 1000
                if end_ms <= start_ms or end_ms > len(audio):
                    end_ms = len(audio)
                segment = audio[start_ms:end_ms]
                tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".mp3")
                tmp.close()
                segment.export(tmp.name, format="mp3")
                load_path = tmp.name
            except Exception:
                load_path = file_path
            if self.audio_player.load_audio(load_path):
                self.current_audio_file = file_path
                self.note_manager.clear_notes()
                try:
                    window = self.window()
                    sb = getattr(window, 'status_bar', None)
                    if sb:
                        sb.update_file(file_path)
                except:
                    pass
                
                self.analyze_audio(file_path)
            else:
                QMessageBox.warning(self, "오류", "오디오 파일을 로드할 수 없습니다.")

    def analyze_audio(self, file_path: str):
        if self.analysis_thread and self.analysis_thread.isRunning():
            self.analysis_thread.quit()
            self.analysis_thread.wait()
        
        self.analysis_thread = AudioAnalysisThread(self.audio_analyzer, file_path)
        self.analysis_thread.start()

    def on_analysis_finished(self, result: dict):
        self.audio_duration = result.get('duration', 0)
        self.waveform_widget.set_waveform(result.get('waveform', []), self.audio_duration)
        try:
            window = self.window()
            sb = getattr(window, 'status_bar', None)
            if sb:
                sb.update_bpm(result.get('bpm', 0))
        except:
            pass
        self.update_ui_states()

    def on_analysis_error(self, error: str):
        QMessageBox.critical(self, "분석 오류", error)
        self.update_ui_states()

    def toggle_playback(self):
        if self.audio_player.is_playing:
            self.audio_player.pause()
        else:
            self.audio_player.play()
        self.update_ui_states()

    def stop_playback(self):
        self.audio_player.stop()
        self.update_ui_states()

    def on_playback_finished(self):
        self.stop_playback()

    def change_volume(self, value: int):
        self.audio_player.set_volume(value / 100.0)

    def update_position(self, position_ms: int):
        self.waveform_widget.set_position(position_ms)
        try:
            window = self.window()
            sb = getattr(window, 'status_bar', None)
            if sb:
                sb.update_position(position_ms, self.audio_duration)
        except:
            pass

    def keyPressEvent(self, event):
        key = event.key()
        # PyQt5에서 사용 가능한 키 상수들 (ASCII 코드 사용)
        if key in [49, 50, 51, 52] and self.audio_player.is_playing:  # 1,2,3,4 키
            line = key - 48  # 0의 ASCII 코드를 빼서 숫자로 변환
            try:
                # 현재 재생 위치에서 노트 추가
                position = self.audio_player.get_position()
                note = NoteData(position, line)
                self.note_manager.add_note(note)
            except:
                pass
        elif key == Qt.Key.Key_Space:
            self.toggle_playback()
        elif key == Qt.Key.Key_Escape:
            self.stop_playback()
        else:
            super().keyPressEvent(event)

    def update_notes_display(self):
        notes = self.note_manager.get_notes()
        self.notes_table.setRowCount(len(notes))
        for i, note in enumerate(notes):
            self.notes_table.setItem(i, 0, QTableWidgetItem(str(note.time)))
            self.notes_table.setItem(i, 1, QTableWidgetItem(str(note.line)))
            self.notes_table.setItem(i, 2, QTableWidgetItem(note.note_type))
            delete_btn = ModernButton("🗑️")
            delete_btn.clicked.connect(lambda _, idx=i: self.note_manager.remove_note(idx))
            self.notes_table.setCellWidget(i, 3, delete_btn)
        
        self.waveform_widget.set_notes(notes)
        try:
            window = self.window()
            sb = getattr(window, 'status_bar', None)
            if sb:
                sb.update_notes_count(len(notes))
        except:
            pass
        self.update_ui_states()

    def clear_all_notes(self):
        if self.note_manager.notes:
            reply = QMessageBox.question(
                self, "확인", "모든 노트를 삭제하시겠습니까?",
                buttons=QMessageBox.Yes | QMessageBox.No
            )
            if reply == QMessageBox.StandardButton.Yes:
                self.note_manager.clear_notes()

    def update_ui_states(self):
        has_audio = self.current_audio_file is not None
        is_playing = self.audio_player.is_playing
        self.play_btn.setEnabled(has_audio)
        self.stop_btn.setEnabled(has_audio)
        self.play_btn.setText("⏸️ 일시정지" if is_playing else "▶️ 재생")
        self.clear_notes_btn.setEnabled(len(self.note_manager.get_notes()) > 0)

    def get_notes_for_export(self) -> List[dict]:
        return self.note_manager.export_to_dict()

    def get_current_audio_file(self):
        return self.current_audio_file