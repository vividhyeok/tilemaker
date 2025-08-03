"""
오디오 분석 관련 기능 (효율성 개선)
- 불필요한 오디오 특성 분석 제거
- 시각화를 위한 다운샘플된 파형 데이터 추가
"""
import librosa
import numpy as np
from PyQt5.QtCore import QObject, pyqtSignal, QThread

class AudioAnalyzer(QObject):
    """오디오 분석 클래스 (최적화 버전)"""
    analysis_finished = pyqtSignal(dict)
    analysis_error = pyqtSignal(str)

    def __init__(self):
        super().__init__()

    def analyze_audio(self, file_path: str):
        """
        오디오 파일을 분석하여 BPM, 길이, 시각화용 파형 데이터를 추출합니다.
        """
        try:
            # res_type='kaiser_fast'로 로딩 속도 향상, 샘플링레이트 22050으로 고정
            y, sr = librosa.load(file_path, sr=22050, res_type='kaiser_fast')

            # BPM 분석
            tempo, _ = librosa.beat.beat_track(y=y, sr=sr)

            # 오디오 길이 (밀리초)
            duration_ms = librosa.get_duration(y=y, sr=sr) * 1000

            # 시각화를 위한 파형 데이터 다운샘플링 (최대 2048 포인트)
            # 각 구간의 최대 절대값을 대표값으로 사용하여 파형의 형태 유지
            target_points = 2048
            if len(y) > target_points:
                step = len(y) // target_points
                y_vis = [np.max(np.abs(y[i:i+step])) for i in range(0, len(y), step)]
            else:
                y_vis = np.abs(y)

            analysis_result = {
                'bpm': float(tempo),
                'duration': duration_ms,
                'waveform': np.array(y_vis),
            }
            self.analysis_finished.emit(analysis_result)

        except Exception as e:
            error_msg = f"오디오 분석 실패: {str(e)}"
            self.analysis_error.emit(error_msg)


class AudioAnalysisThread(QThread):
    """오디오 분석을 별도 스레드에서 실행"""
    def __init__(self, analyzer: AudioAnalyzer, file_path: str):
        super().__init__()
        self.analyzer = analyzer
        self.file_path = file_path

    def run(self):
        """스레드 실행"""
        self.analyzer.analyze_audio(self.file_path)