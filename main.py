"""
Piano Tile Mapper - 최종 개선 버전
- 전역 스타일시트(QSS)를 적용하여 일관되고 현대적인 UI 구현
- 탭 전환 로직 개선 및 데이터 흐름 최적화
- 전체적인 애플리케이션 구조 및 안정성 향상
"""

import sys
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QTabWidget, QWidget, QAction, QMessageBox, QMenuBar,
    QVBoxLayout
)
from PyQt5.QtCore import pyqtSignal
from youtube_tab import YouTubeTab
from audio_cut_tab import AudioCutTab
from mapping_tab import MappingTab
from export_tab import ExportTab
from ui_widgets import StatusBar
from settings_manager import SettingsManager
from settings_dialog import SettingsDialog

class PianoTileMapper(QMainWindow):
    """메인 애플리케이션 클래스"""
    def __init__(self):
        super().__init__()
        self.settings_manager = SettingsManager()
        self.settings_manager.settings_changed.connect(self.on_settings_changed)
        self.init_ui()
        self.setup_connections()
        self.setup_menubar()
        self.apply_initial_settings()

    def init_ui(self):
        self.setWindowTitle("🎹 Piano Tile Mapper (Modern Edition)")
        # 적절한 크기로 조정
        self.resize(1400, 900)
        self.setMinimumSize(1200, 800)

        # 중앙 위젯 및 레이아웃 설정
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        central_layout = QVBoxLayout(central_widget)
        central_layout.setContentsMargins(0, 0, 0, 0)

        # 탭 위젯 추가
        self.tab_widget = QTabWidget()
        central_layout.addWidget(self.tab_widget)

        self.youtube_tab = YouTubeTab()
        self.audio_cut_tab = AudioCutTab()
        self.mapping_tab = MappingTab()
        self.export_tab = ExportTab()

        self.tab_widget.addTab(self.youtube_tab, "🎵 1. 음악 가져오기")
        self.tab_widget.addTab(self.audio_cut_tab, "✂️ 2. 오디오 자르기")
        self.tab_widget.addTab(self.mapping_tab, "🎹 3. 노트 매핑")
        self.tab_widget.addTab(self.export_tab, "📤 4. 내보내기")

        self.status_bar = StatusBar()
        self.setStatusBar(self.status_bar)

    def setup_menubar(self):
        try:
            menubar = QMenuBar(self)
            self.setMenuBar(menubar)
            
            # 파일 메뉴
            file_menu = menubar.addMenu('📁 파일')
            
            if file_menu is None:
                print("Warning: 메뉴 생성에 실패했습니다.")
                return
                
            load_action = QAction('📂 오디오 파일 열기', self)
            load_action.setShortcut('Ctrl+O')
            load_action.triggered.connect(self.load_audio_from_menu)
            file_menu.addAction(load_action)

            file_menu.addSeparator()

            export_action = QAction('📦 내보내기', self)
            export_action.setShortcut('Ctrl+S')
            export_action.triggered.connect(self.export_from_menu)
            file_menu.addAction(export_action)

            file_menu.addSeparator()

            exit_action = QAction('🚪 종료', self)
            exit_action.setShortcut('Ctrl+Q')
            exit_action.triggered.connect(self.exit_application)
            file_menu.addAction(exit_action)
            
            # 설정 메뉴
            settings_menu = menubar.addMenu('⚙️ 설정')
            
            preferences_action = QAction('🎨 환경설정', self)
            preferences_action.setShortcut('Ctrl+,')
            preferences_action.triggered.connect(self.show_settings_dialog)
            settings_menu.addAction(preferences_action)
            
        except Exception as e:
            print(f"메뉴바 설정 중 오류 발생: {e}")

    def exit_application(self):
        """애플리케이션 종료"""
        self.close()
    
    def show_settings_dialog(self):
        """설정 대화상자 표시"""
        dialog = SettingsDialog(self.settings_manager, self)
        dialog.settings_applied.connect(self.on_settings_changed)
        dialog.exec_()
    
    def apply_initial_settings(self):
        """초기 설정 적용"""
        width = self.settings_manager.get_setting("window_width", 3840) or 3840
        height = self.settings_manager.get_setting("window_height", 1600) or 1600
        min_width = self.settings_manager.get_setting("min_width", 3200) or 3200
        min_height = self.settings_manager.get_setting("min_height", 1400) or 1400
        
        self.resize(int(width), int(height))
        self.setMinimumSize(int(min_width), int(min_height))
        self.update_stylesheet()
    
    def on_settings_changed(self):
        """설정 변경 시 호출"""
        self.update_stylesheet()
    
    def update_stylesheet(self):
        """설정에 따라 스타일시트 업데이트"""
        font_scale = self.settings_manager.get_setting("font_scale", 1.0)
        ui_scale = self.settings_manager.get_setting("ui_scale", 1.0)
        
        # 기본 크기들 (80%로 조정된 값들을 더 크게)
        base_sizes = {
            "tab_font": 28,      # 35 * 0.8
            "tab_padding_v": 20, # 더 크게 조정
            "tab_padding_h": 50, # 더 크게 조정
            "group_font": 26,    # 33 * 0.8
            "group_padding": 40, # 더 크게 조정
            "group_radius": 10,  # 13 * 0.8
            "group_margin": 25,  # 더 크게 조정
            "label_font": 26,    # 33 * 0.8
            "input_font": 28,    # 35 * 0.8
            "input_padding": 20, # 더 크게 조정
            "input_radius": 8,   # 10 * 0.8
            "button_font": 26,   # 33 * 0.8
            "button_padding_v": 20, # 더 크게 조정
            "button_padding_h": 30, # 더 크게 조정
            "button_radius": 8,  # 10 * 0.8
            "list_font": 24,     # 30 * 0.8
            "list_padding": 20,  # 더 크게 조정
            "list_item_height": 50, # 리스트 아이템 최소 높이
            "text_font": 22,     # 28 * 0.8
            "text_padding": 15,  # 더 크게 조정
            "status_font": 22,   # 28 * 0.8
            "status_height": 45, # 더 크게 조정
            "menu_font": 24,     # 30 * 0.8
            "menu_height": 50,   # 더 크게 조정
            "menu_item_height": 40, # 메뉴 아이템 높이
            "header_font": 24,   # 30 * 0.8
            "header_padding": 20, # 더 크게 조정
            "header_height": 50, # 헤더 최소 높이
            "progress_font": 22, # 28 * 0.8
            "progress_height": 35, # 더 크게 조정
            "progress_radius": 10, # 13 * 0.8
            "slider_groove": 8,   # 10 * 0.8
            "slider_handle": 32,  # 40 * 0.8
            "slider_margin": -14, # -18 * 0.8 (약간 조정)
            "table_row_height": 45, # 테이블 행 높이
            "dialog_spacing": 20,   # 대화상자 요소 간격
            "widget_spacing": 15    # 위젯 간격
        }
        
        # 스케일 적용
        scaled_sizes = {}
        for key, value in base_sizes.items():
            if "font" in key:
                scaled_sizes[key] = self.settings_manager.get_font_size(value)
            else:
                scaled_sizes[key] = self.settings_manager.get_ui_size(value)
        
        stylesheet = self.generate_stylesheet(scaled_sizes)
        self.setStyleSheet(stylesheet)
    
    def generate_stylesheet(self, sizes):
        """동적 스타일시트 생성"""
        return f"""
            /* QSS 스타일시트 */
            QMainWindow, QDialog {{
                background-color: #282c34;
            }}
            QDialog {{
                min-width: 600px;
                min-height: 400px;
            }}
            QTabWidget::pane {{
                border-top: 2px solid #3e4451;
                background: #282c34;
                margin-top: 5px;
            }}
            QTabWidget {{
                padding: {sizes['widget_spacing']}px;
            }}
            QTabBar::tab {{
                background: #282c34;
                color: #abb2bf;
                border: 1px solid #282c34;
                border-bottom: none;
                padding: {sizes['tab_padding_v']}px {sizes['tab_padding_h']}px;
                font-weight: bold;
                font-size: {sizes['tab_font']}px;
            }}
            QTabBar::tab:selected {{
                background: #3e4451;
                color: #ffffff;
                border: 1px solid #3e4451;
                border-bottom: 1px solid #3e4451;
            }}
            QTabBar::tab:hover {{
                background: #3a3f4b;
            }}
            QStatusBar {{
                background-color: #21252b;
                color: #abb2bf;
                border-top: 1px solid #3e4451;
                font-size: {sizes['status_font']}px;
                min-height: {sizes['status_height']}px;
            }}
            QStatusBar::item {{ border: none; }}
            QMenuBar {{ 
                background-color: #282c34; 
                color: #abb2bf; 
                font-size: {sizes['menu_font']}px;
                min-height: {sizes['menu_height']}px;
                padding: 5px;
            }}
            QMenuBar::item {{ 
                padding: 8px 15px;
                min-height: {sizes['menu_item_height']}px;
            }}
            QMenuBar::item:selected {{ background-color: #3e4451; }}
            QMenu {{ 
                background-color: #282c34; 
                color: #abb2bf; 
                border: 1px solid #3e4451; 
                font-size: {sizes['menu_font']}px;
                padding: 5px;
            }}
            QMenu::item {{ 
                padding: 8px 20px;
                min-height: {sizes['menu_item_height']}px;
            }}
            QMenu::item:selected {{ background-color: #3e4451; }}
            ModernGroupBox, QGroupBox {{
                font-weight: bold;
                font-size: {sizes['group_font']}px;
                color: #e0e0e0;
                border: 1px solid #3e4451;
                border-radius: {sizes['group_radius']}px;
                margin-top: {sizes['group_margin']}px;
                padding: {sizes['group_padding']}px;
            }}
            QGroupBox::title {{
                subcontrol-origin: margin;
                subcontrol-position: top left;
                left: {sizes['group_margin']}px;
                padding: 0 {sizes['group_radius']}px;
                background-color: #282c34;
            }}
            QLabel {{ color: #abb2bf; font-size: {sizes['label_font']}px; }}
            ModernLineEdit, QLineEdit {{
                background-color: #21252b;
                color: #abb2bf;
                border: 1px solid #3e4451;
                border-radius: {sizes['input_radius']}px;
                padding: {sizes['input_padding']}px;
                font-size: {sizes['input_font']}px;
                min-width: 300px;
            }}
            QLineEdit:focus {{ border-color: #61afef; }}
            ModernButton, QPushButton {{
                background-color: #3e4451;
                color: #abb2bf;
                border: 1px solid #3e4451;
                border-radius: {sizes['button_radius']}px;
                padding: {sizes['button_padding_v']}px {sizes['button_padding_h']}px;
                font-size: {sizes['button_font']}px;
                min-width: 150px;
                max-width: none;
            }}
            QPushButton:hover {{ background-color: #4a505c; }}
            QPushButton:pressed {{ background-color: #323841; }}
            QPushButton:disabled {{ background-color: #21252b; color: #5c6370; }}
            QPushButton[primary="true"] {{
                background-color: #61afef;
                color: #ffffff;
                font-weight: bold;
            }}
            QPushButton[primary="true"]:hover {{ background-color: #7abcfb; }}
            QPushButton[primary="true"]:pressed {{ background-color: #5298d8; }}
            ModernProgressBar, QProgressBar {{
                border: 1px solid #3e4451;
                border-radius: {sizes['progress_radius']}px;
                background-color: #21252b;
                text-align: center;
                font-size: {sizes['progress_font']}px;
                min-height: {sizes['progress_height']}px;
            }}
            QProgressBar::chunk {{
                background-color: #61afef;
                border-radius: {sizes['input_radius']}px;
            }}
            ModernListWidget, QListWidget, ModernTableWidget, QTableWidget {{
                background-color: #21252b;
                color: #abb2bf;
                border: 1px solid #3e4451;
                border-radius: {sizes['input_radius']}px;
                selection-background-color: #3e4451;
                outline: none;
                font-size: {sizes['list_font']}px;
                min-width: 800px;
            }}
            QTableWidget {{
                gridline-color: #3e4451;
                min-width: 1200px;
            }}
            QTableWidget::item {{
                padding: {sizes['list_padding']}px;
                min-height: {sizes['table_row_height']}px;
                border-bottom: 1px solid #3e4451;
                min-width: 120px;
            }}
            QHeaderView {{
                background-color: #282c34;
            }}
            QHeaderView::section {{
                background-color: #282c34;
                color: #abb2bf;
                padding: {sizes['header_padding']}px;
                border: 1px solid #3e4451;
                font-weight: bold;
                font-size: {sizes['header_font']}px;
                min-height: {sizes['header_height']}px;
                min-width: 150px;
            }}
            QTextEdit {{
                background-color: #21252b;
                color: #abb2bf;
                border: 1px solid #3e4451;
                border-radius: {sizes['input_radius']}px;
                font-size: {sizes['text_font']}px;
                padding: {sizes['text_padding']}px;
                line-height: 1.4;
                min-width: 600px;
            }}
            QListWidget::item {{ 
                padding: {sizes['list_padding']}px; 
                border-bottom: 1px solid #282c34; 
                min-height: {sizes['list_item_height']}px;
                min-width: 400px;
            }}
            QSlider::groove:horizontal {{
                height: {sizes['slider_groove']}px;
                background: #3e4451;
                border-radius: {sizes['slider_groove']//2}px;
            }}
            QSlider::handle:horizontal {{
                background: #61afef;
                border: 1px solid #61afef;
                width: {sizes['slider_handle']}px;
                height: {sizes['slider_handle']}px;
                margin: {sizes['slider_margin']}px 0;
                border-radius: {sizes['slider_handle']//2}px;
            }}
            QMessageBox {{
                background-color: #282c34;
                color: #abb2bf;
                font-size: {sizes['text_font']}px;
                min-width: 400px;
            }}
            QMessageBox QPushButton {{
                min-width: 100px;
                min-height: 40px;
                margin: 5px;
            }}
            QFileDialog {{
                background-color: #282c34;
                color: #abb2bf;
                font-size: {sizes['text_font']}px;
            }}
            QComboBox {{
                background-color: #21252b;
                color: #abb2bf;
                border: 1px solid #3e4451;
                border-radius: {sizes['input_radius']}px;
                padding: {sizes['input_padding']}px;
                font-size: {sizes['input_font']}px;
                min-height: 30px;
            }}
            QComboBox::drop-down {{
                border: none;
                width: 30px;
            }}
            QComboBox::down-arrow {{
                width: 12px;
                height: 12px;
            }}
            QScrollBar:vertical {{
                background-color: #282c34;
                width: 20px;
                border-radius: 10px;
            }}
            QScrollBar::handle:vertical {{
                background-color: #3e4451;
                border-radius: 8px;
                min-height: 30px;
            }}
            QScrollBar::handle:vertical:hover {{
                background-color: #4a505c;
            }}
        """

    def setup_connections(self):
        # 음악 가져오기 탭 -> 오디오 자르기 탭으로 전달
        self.youtube_tab.audio_downloaded.connect(self.audio_cut_tab.load_audio)
        # 오디오 자르기 탭 -> 매핑 탭으로 전달
        self.audio_cut_tab.audio_cut.connect(self.on_audio_cut)
        self.tab_widget.currentChanged.connect(self.on_tab_changed)

    def on_audio_cut(self, file_path: str):
        print(f"Audio cut complete: {file_path}")
        # 자르기 완료 후 매핑 탭으로 전환 및 로드
        # 탭 인덱스: 0=YouTube,1=AudioCut,2=Mapping,3=Export
        self.tab_widget.setCurrentIndex(2)
        self.mapping_tab.load_audio_file(file_path)

    def on_tab_changed(self, index: int):
        # Export 탭 진입 시 데이터 업데이트
        if index == 3:
            notes = self.mapping_tab.get_notes_for_export()
            audio_file = self.mapping_tab.get_current_audio_file() or ''
            self.export_tab.update_data(notes, audio_file)

    def load_audio_from_menu(self):
        self.tab_widget.setCurrentIndex(1)
        self.mapping_tab.load_audio_file()

    def export_from_menu(self):
        self.tab_widget.setCurrentIndex(2)
        self.export_tab.export_both()

    def keyPressEvent(self, event):
        if self.tab_widget.currentIndex() == 1:
            self.mapping_tab.keyPressEvent(event)
        else:
            super().keyPressEvent(event)

    def closeEvent(self, event):
        reply = QMessageBox.question(
            self, '종료 확인',
            '작업을 종료하시겠습니까?\n저장하지 않은 데이터는 사라집니다.',
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            event.accept()
        else:
            event.ignore()

def main():
    app = QApplication(sys.argv)
    window = PianoTileMapper()
    window.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()
