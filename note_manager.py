"""
노트 데이터 관련 클래스들
"""
from typing import List, Dict
from PyQt5.QtCore import QObject, pyqtSignal


class NoteData:
    """노트 데이터를 저장하는 클래스"""
    def __init__(self, time: int, line: int, note_type: str = "normal"):
        self.time = time  # 밀리초 단위
        self.line = line  # 1-4 라인
        self.note_type = note_type  # normal, long, special 등
    
    def to_dict(self) -> Dict:
        return {
            "time": self.time, 
            "line": self.line,
            "type": self.note_type
        }
    
    def __str__(self):
        return f"Note(time={self.time}, line={self.line}, type={self.note_type})"


class NoteManager(QObject):
    """노트 관리 클래스"""
    notes_changed = pyqtSignal()  # 노트 리스트 변경 시그널
    note_added = pyqtSignal(NoteData)  # 노트 추가 시그널
    note_removed = pyqtSignal(int)  # 노트 제거 시그널 (인덱스)
    
    def __init__(self):
        super().__init__()
        self.notes: List[NoteData] = []
    
    def add_note(self, note: NoteData):
        """노트 추가"""
        self.notes.append(note)
        self.notes.sort(key=lambda n: n.time)
        self.note_added.emit(note)
        self.notes_changed.emit()
    
    def remove_note(self, index: int):
        """노트 제거"""
        if 0 <= index < len(self.notes):
            del self.notes[index]
            self.note_removed.emit(index)
            self.notes_changed.emit()
    
    def clear_notes(self):
        """모든 노트 삭제"""
        self.notes.clear()
        self.notes_changed.emit()
    
    def get_notes(self) -> List[NoteData]:
        """노트 리스트 반환"""
        return self.notes.copy()
    
    def update_note(self, index: int, time: int = None, line: int = None, note_type: str = None):
        """노트 정보 수정"""
        if 0 <= index < len(self.notes):
            note = self.notes[index]
            if time is not None:
                note.time = time
            if line is not None:
                note.line = line
            if note_type is not None:
                note.note_type = note_type
            
            # 시간 순으로 재정렬
            self.notes.sort(key=lambda n: n.time)
            self.notes_changed.emit()
    
    def get_notes_in_range(self, start_time: int, end_time: int) -> List[NoteData]:
        """특정 시간 범위의 노트들 반환"""
        return [note for note in self.notes if start_time <= note.time <= end_time]
    
    def export_to_dict(self) -> List[Dict]:
        """딕셔너리 형태로 내보내기"""
        return [note.to_dict() for note in self.notes]
