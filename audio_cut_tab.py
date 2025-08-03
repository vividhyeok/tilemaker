import os, tempfile
from PyQt5.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, QFileDialog, QMessageBox
from PyQt5.QtCore import Qt, pyqtSignal
from audio_player import AudioPlayer
from pydub import AudioSegment

class AudioCutTab(QWidget):
    """오디오 파일의 시작/끝 지점을 선택하여 자르는 탭"""
    audio_cut = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self.audio_player = AudioPlayer()
        self.current_file = None
        self.start_ms = 0
        self.end_ms = 0

        # UI 구성
        layout = QVBoxLayout(self)
        btn_layout = QHBoxLayout()
        self.load_btn = QPushButton("📁 오디오 로드")
        self.play_btn = QPushButton("▶️ 재생")
        self.stop_btn = QPushButton("⏹️ 정지")
        btn_layout.addWidget(self.load_btn)
        btn_layout.addWidget(self.play_btn)
        btn_layout.addWidget(self.stop_btn)
        layout.addLayout(btn_layout)

        mark_layout = QHBoxLayout()
        self.start_btn = QPushButton("⬅️ 시작 지점 설정")
        self.end_btn = QPushButton("➡️ 종료 지점 설정")
        self.mark_label = QLabel("[시작: 0ms, 종료: 0ms]")
        mark_layout.addWidget(self.start_btn)
        mark_layout.addWidget(self.end_btn)
        mark_layout.addWidget(self.mark_label)
        layout.addLayout(mark_layout)

        self.save_btn = QPushButton("💾 구간 저장")
        layout.addWidget(self.save_btn)

        # 시그널 연결
        self.load_btn.clicked.connect(self.load_audio)
        self.play_btn.clicked.connect(self.toggle_play)
        self.stop_btn.clicked.connect(self.stop)
        self.audio_player.position_changed.connect(self.update_mark_label)
        self.start_btn.clicked.connect(self.set_start)
        self.end_btn.clicked.connect(self.set_end)
        self.save_btn.clicked.connect(self.save_cut)

    def load_audio(self, file_path=None):
        # file_path가 주어지면 해당 파일 로드, 아니면 다이얼로그
        if not file_path:
            file_path, _ = QFileDialog.getOpenFileName(self, "오디오 파일 선택", "", "Audio Files (*.mp3 *.wav *.m4a *.flac *.ogg)")
        if file_path and os.path.exists(file_path):
            if self.audio_player.load_audio(file_path):
                self.current_file = file_path
                self.start_ms = 0
                self.end_ms = 0
                self.mark_label.setText(f"[시작: {self.start_ms}ms, 종료: {self.end_ms}ms]")
            else:
                QMessageBox.warning(self, "오류", "오디오 파일 로드 실패")

    def toggle_play(self):
        if self.audio_player.is_playing:
            self.audio_player.pause()
        else:
            self.audio_player.play()

    def stop(self):
        self.audio_player.stop()

    def update_mark_label(self, pos):
        self.mark_label.setText(f"[시작: {self.start_ms}ms, 종료: {self.end_ms or pos}ms]")

    def set_start(self):
        self.start_ms = self.audio_player.get_position()
        self.mark_label.setText(f"[시작: {self.start_ms}ms, 종료: {self.end_ms}ms]")

    def set_end(self):
        self.end_ms = self.audio_player.get_position()
        self.mark_label.setText(f"[시작: {self.start_ms}ms, 종료: {self.end_ms}ms]")

    def save_cut(self):
        if not self.current_file:
            QMessageBox.warning(self, "오류", "먼저 오디오 파일을 로드하세요")
            return
        if self.end_ms <= self.start_ms:
            QMessageBox.warning(self, "오류", "종료 지점이 시작 지점보다 커야 합니다")
            return
        # 자르기
        audio = AudioSegment.from_file(self.current_file)
        segment = audio[self.start_ms:self.end_ms]
        save_path, _ = QFileDialog.getSaveFileName(self, "파일 저장", "cut.mp3", "MP3 Audio Files (*.mp3)")
        if save_path:
            try:
                segment.export(save_path, format="mp3")
                QMessageBox.information(self, "성공", f"파일 저장 완료\n{save_path}")
                self.audio_cut.emit(save_path)
            except Exception as e:
                QMessageBox.critical(self, "오류", f"저장 실패: {e}")
