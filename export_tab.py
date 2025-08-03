"""
JSON 내보내기 탭 (UI/UX 개선 버전)
- UI 레이아웃을 더 명확하고 단순하게 재구성
- JSON 미리보기 기능 개선
- 내보내기 옵션 및 안내사항 가독성 향상
"""
import json
import os
from typing import List, Dict
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFileDialog,
    QMessageBox, QTextEdit, QFrame, QSpinBox
)
from pydub import AudioSegment
from ui_widgets import ModernGroupBox, ModernButton

class ExportTab(QWidget):
    """JSON 내보내기 탭"""
    def __init__(self):
        super().__init__()
        self.notes_data = []
        self.audio_file_path = None
        self.init_ui()
        self.update_ui_states()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(25)  # 간격 증가
        layout.setContentsMargins(20, 20, 20, 20)  # 여백 추가

        # --- 정보 및 미리보기 ---
        info_group = ModernGroupBox("1. 내보내기 정보 확인")
        info_layout = QVBoxLayout(info_group)
        info_layout.setSpacing(15)  # 내부 간격 증가
        
        self.info_label = QLabel("매핑 탭에서 데이터를 불러오세요.")
        info_layout.addWidget(self.info_label)

        self.json_preview = QTextEdit()
        self.json_preview.setReadOnly(True)
        self.json_preview.setPlaceholderText("JSON 데이터 미리보기가 여기에 표시됩니다.")
        self.json_preview.setMinimumHeight(400)  # 높이 더 크게
        self.json_preview.setMinimumWidth(800)   # 너비 지정
        info_layout.addWidget(self.json_preview)
        layout.addWidget(info_group)

        # --- 내보내기 옵션 ---
        export_group = ModernGroupBox("2. 내보내기 실행")
        export_layout = QHBoxLayout(export_group)
        export_layout.setSpacing(20)  # 간격 증가
        export_layout.setContentsMargins(15, 15, 15, 15)  # 여백 추가

        self.export_json_btn = ModernButton("📄 JSON만 저장")
        self.export_audio_btn = ModernButton("🎵 오디오만 저장 (MP3)")
        self.export_both_btn = ModernButton("📦 JSON + 오디오 저장", primary=True)

        # 버튼 최소 크기 설정 - 더 크게 조정
        for btn in [self.export_json_btn, self.export_audio_btn, self.export_both_btn]:
            btn.setMinimumHeight(60)    # 높이 증가
            btn.setMinimumWidth(350)    # 너비 대폭 증가
            btn.setSizePolicy(btn.sizePolicy().horizontalPolicy(), btn.sizePolicy().verticalPolicy())

        export_layout.addWidget(self.export_json_btn)
        export_layout.addWidget(self.export_audio_btn)
        export_layout.addWidget(self.export_both_btn)
        export_layout.addStretch()
        layout.addWidget(export_group)

        # --- 안내 ---
        guide_group = ModernGroupBox("💡 안내")
        guide_layout = QVBoxLayout(guide_group)
        guide_layout.setSpacing(10)
        guide_layout.setContentsMargins(15, 15, 15, 15)
        
        guide_text = QLabel(
            "<b>- JSON + 오디오 저장 (권장):</b> Unity 등 게임 엔진에서 바로 사용할 수 있도록<br/>" \
            "&nbsp;&nbsp;노트 데이터(song.json)와 오디오 파일(song.mp3)을 함께 저장합니다.<br/><br/>" \
            "<b>- JSON만 저장:</b> 노트 데이터만 필요할 경우 사용합니다.<br/><br/>" \
            "<b>- 오디오만 저장:</b> 매핑된 오디오 파일을 MP3로 변환하여 저장할 때 사용합니다."
        )
        guide_text.setWordWrap(True)
        guide_text.setMinimumHeight(120)  # 최소 높이 설정
        guide_layout.addWidget(guide_text)
        layout.addWidget(guide_group)

        # --- 오디오 구간 설정 ---
        segment_group = ModernGroupBox("2. 오디오 구간 설정")
        segment_layout = QHBoxLayout(segment_group)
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
        layout.addWidget(segment_group)

        layout.addStretch()

        # 시그널 연결
        self.export_json_btn.clicked.connect(self.export_json_only)
        self.export_audio_btn.clicked.connect(self.export_audio_only)
        self.export_both_btn.clicked.connect(self.export_both)

    def update_data(self, notes_data: List[Dict], audio_file_path: str):
        self.notes_data = notes_data
        self.audio_file_path = audio_file_path
        # 구간 스핀박스 범위 및 기본값 설정
        try:
            audio = AudioSegment.from_file(self.audio_file_path)
            duration_sec = int(len(audio) / 1000)
            self.start_spin.setRange(0, duration_sec)
            self.end_spin.setRange(0, duration_sec)
            self.end_spin.setValue(duration_sec)
        except:
            pass
        self.update_display()
        self.update_ui_states()

    def update_display(self):
        if self.audio_file_path:
            filename = os.path.basename(self.audio_file_path)
            info_text = f"<b>오디오 파일:</b> {filename}\n<b>총 노트 수:</b> {len(self.notes_data)}개"
        else:
            info_text = "오디오 파일이 로드되지 않았습니다."
        self.info_label.setText(info_text)

        if self.notes_data:
            preview_data = self.notes_data[:15] # 미리보기 노트 수 증가
            json_str = json.dumps(preview_data, indent=2, ensure_ascii=False)
            if len(self.notes_data) > 15:
                json_str += "\n..." 
            self.json_preview.setPlainText(json_str)
        else:
            self.json_preview.setPlainText("노트 데이터가 없습니다.")

    def update_ui_states(self):
        has_notes = bool(self.notes_data)
        has_audio = bool(self.audio_file_path)
        self.export_json_btn.setEnabled(has_notes)
        self.export_audio_btn.setEnabled(has_audio)
        self.export_both_btn.setEnabled(has_notes and has_audio)

    def get_save_path(self, default_suffix, file_filter):
        base_name = "song"
        if self.audio_file_path:
            base_name = os.path.splitext(os.path.basename(self.audio_file_path))[0]
        
        default_path = f"{base_name}{default_suffix}"
        return QFileDialog.getSaveFileName(self, "파일 저장", default_path, file_filter)

    def export_json_only(self):
        path, _ = self.get_save_path(".json", "JSON Files (*.json)")
        if not path: return
        try:
            with open(path, 'w', encoding='utf-8') as f:
                json.dump(self.notes_data, f, indent=2, ensure_ascii=False)
            QMessageBox.information(self, "성공", f"JSON 파일 저장 완료!\n{path}")
        except Exception as e:
            QMessageBox.critical(self, "오류", f"JSON 파일 저장 실패: {e}")

    def export_audio_only(self):
        path, _ = self.get_save_path(".mp3", "MP3 Audio Files (*.mp3)")
        if not path: return
        try:
            audio = AudioSegment.from_file(self.audio_file_path)
            # 선택된 구간만 자르기
            start_ms = self.start_spin.value() * 1000
            end_ms = self.end_spin.value() * 1000
            segment = audio[start_ms:end_ms]
            segment.export(path, format="mp3")
            QMessageBox.information(self, "성공", f"오디오 파일 저장 완료!\n{path}")
        except Exception as e:
            QMessageBox.critical(self, "오류", f"오디오 파일 저장 실패: {e}")

    def export_both(self):
        path, _ = self.get_save_path(".json", "JSON Files (*.json)")
        if not path: return
        try:
            # JSON 저장
            with open(path, 'w', encoding='utf-8') as f:
                json.dump(self.notes_data, f, indent=2, ensure_ascii=False)
            # 오디오 저장 (지정 구간 자르기)
            audio = AudioSegment.from_file(self.audio_file_path)
            start_ms = self.start_spin.value() * 1000
            end_ms = self.end_spin.value() * 1000
            segment = audio[start_ms:end_ms]
            audio_path = os.path.splitext(path)[0] + ".mp3"
            segment.export(audio_path, format="mp3")

            QMessageBox.information(self, "성공", f"프로젝트 저장 완료!\nJSON: {path}\nAudio: {audio_path}")
        except Exception as e:
            QMessageBox.critical(self, "오류", f"프로젝트 저장 실패: {e}")