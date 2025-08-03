"""
오디오 재생 관련 클래스들
"""
import pygame
from PyQt5.QtCore import QObject, pyqtSignal, QTimer


class AudioPlayer(QObject):
    """오디오 재생을 관리하는 클래스"""
    position_changed = pyqtSignal(int)  # 재생 위치 변경 시그널
    playback_finished = pyqtSignal()   # 재생 완료 시그널
    
    def __init__(self):
        super().__init__()
        pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=1024)
        self.audio_file = None
        self.is_playing = False
        self.is_paused = False
        self.start_time = 0
        self.pause_time = 0
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_position)
        
    def load_audio(self, file_path: str) -> bool:
        """오디오 파일 로드"""
        try:
            pygame.mixer.music.load(file_path)
            self.audio_file = file_path
            self.is_playing = False
            self.is_paused = False
            return True
        except Exception as e:
            print(f"오디오 로드 실패: {e}")
            return False
    
    def play(self):
        """재생 시작"""
        if self.audio_file:
            if self.is_paused:
                pygame.mixer.music.unpause()
                self.start_time += pygame.time.get_ticks() - self.pause_time
                self.is_paused = False
            else:
                pygame.mixer.music.play()
                self.start_time = pygame.time.get_ticks()
            
            self.is_playing = True
            self.timer.start(50)  # 50ms마다 위치 업데이트
    
    def pause(self):
        """일시정지"""
        if self.is_playing and not self.is_paused:
            pygame.mixer.music.pause()
            self.pause_time = pygame.time.get_ticks()
            self.is_playing = False
            self.is_paused = True
            self.timer.stop()
    
    def stop(self):
        """정지"""
        pygame.mixer.music.stop()
        self.is_playing = False
        self.is_paused = False
        self.timer.stop()
        self.position_changed.emit(0)
    
    def get_position(self) -> int:
        """현재 재생 위치를 밀리초로 반환"""
        # pygame.mixer.music.get_pos()는 재생 시작 후 경과 시간을 ms 단위로 반환
        pos = pygame.mixer.music.get_pos()
        return pos if pos >= 0 else 0
    
    def update_position(self):
        """재생 위치 업데이트"""
        if self.is_playing:
            position = self.get_position()
            self.position_changed.emit(position)
            
            # 음악이 끝났는지 확인
            if not pygame.mixer.music.get_busy():
                self.is_playing = False
                self.timer.stop()
                self.playback_finished.emit()
    
    def set_volume(self, volume: float):
        """볼륨 설정 (0.0 ~ 1.0)"""
        pygame.mixer.music.set_volume(volume)
