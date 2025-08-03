import os
import yt_dlp
from youtubesearchpython import VideosSearch
from PyQt5.QtCore import QThread, pyqtSignal, QObject
from typing import List, Dict


class YouTubeSearchResult:
    """YouTube 검색 결과를 저장하는 클래스"""
    def __init__(self, title: str, url: str, duration: str, thumbnail: str):
        self.title = title
        self.url = url
        self.duration = duration
        self.thumbnail = thumbnail


class YouTubeDownloader(QObject):
    """YouTube 다운로드를 관리하는 클래스"""
    
    # 시그널 정의
    download_progress = pyqtSignal(int)  # 다운로드 진행률
    download_finished = pyqtSignal(str)  # 다운로드 완료 (파일 경로)
    download_error = pyqtSignal(str)     # 다운로드 에러
    search_finished = pyqtSignal(list)   # 검색 완료
    
    def __init__(self):
        super().__init__()
        self.downloads_dir = os.path.join(os.getcwd(), "downloads")
        if not os.path.exists(self.downloads_dir):
            os.makedirs(self.downloads_dir)
    
    def search_youtube(self, query: str, max_results: int = 10) -> List[YouTubeSearchResult]:
        """YouTube에서 음악 검색"""
        try:
            print(f"Starting YouTube search for: {query}")
            videos_search = VideosSearch(query, limit=max_results)
            print("VideosSearch object created")
            
            results = videos_search.result()
            print(f"Search results obtained: {len(results.get('result', []))} videos")
            
            search_results = []
            for video in results['result']:
                result = YouTubeSearchResult(
                    title=video['title'],
                    url=video['link'],
                    duration=video['duration'],
                    thumbnail=video['thumbnails'][0]['url'] if video['thumbnails'] else ""
                )
                search_results.append(result)
            
            print(f"Processed {len(search_results)} search results")
            self.search_finished.emit(search_results)
            return search_results
            
        except Exception as e:
            self.download_error.emit(f"검색 실패: {str(e)}")
            return []
    
    def download_audio(self, url: str, filename: str = None):
        """YouTube에서 오디오 다운로드"""
        try:
            # 파일명 설정
            if not filename:
                filename = "downloaded_audio"
            
            # 안전한 파일명으로 변환
            safe_filename = "".join(c for c in filename if c.isalnum() or c in (' ', '-', '_')).strip()
            output_path = os.path.join(self.downloads_dir, f"{safe_filename}.%(ext)s")
            
            # yt-dlp 설정
            ydl_opts = {
                'format': 'bestaudio/best',
                'outtmpl': output_path,
                'extractaudio': True,
                'audioformat': 'mp3',
                'audioquality': '192K',
                'postprocessors': [{
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': 'mp3',
                    'preferredquality': '192',
                }],
                'progress_hooks': [self._progress_hook],
                'proxy': None,  # 프록시 비활성화
                'no_warnings': True,  # 경고 메시지 비활성화
                'quiet': False,  # 디버그용으로 일단 False
            }
            
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                # 영상 정보 가져오기
                info = ydl.extract_info(url, download=False)
                video_title = info.get('title', 'Unknown')
                
                # 파일명이 지정되지 않았으면 영상 제목 사용
                if filename == "downloaded_audio":
                    safe_title = "".join(c for c in video_title if c.isalnum() or c in (' ', '-', '_')).strip()
                    output_path = os.path.join(self.downloads_dir, f"{safe_title}.%(ext)s")
                    ydl_opts['outtmpl'] = output_path
                
                # 다운로드 실행
                ydl.download([url])
                
                # 다운로드된 파일 경로 찾기
                expected_path = output_path.replace('.%(ext)s', '.mp3')
                if os.path.exists(expected_path):
                    self.download_finished.emit(expected_path)
                else:
                    # 다른 확장자로 찾기
                    base_path = output_path.replace('.%(ext)s', '')
                    for ext in ['.mp3', '.m4a', '.webm', '.ogg']:
                        test_path = base_path + ext
                        if os.path.exists(test_path):
                            self.download_finished.emit(test_path)
                            break
                    else:
                        self.download_error.emit("다운로드된 파일을 찾을 수 없습니다.")
                        
        except Exception as e:
            self.download_error.emit(f"다운로드 실패: {str(e)}")
    
    def _progress_hook(self, d):
        """다운로드 진행률 콜백"""
        if d['status'] == 'downloading':
            if 'total_bytes' in d and d['total_bytes']:
                percent = int(d['downloaded_bytes'] / d['total_bytes'] * 100)
                self.download_progress.emit(percent)
            elif '_percent_str' in d:
                # 퍼센트 문자열에서 숫자 추출
                percent_str = d['_percent_str'].replace('%', '').strip()
                try:
                    percent = int(float(percent_str))
                    self.download_progress.emit(percent)
                except:
                    pass


class YouTubeDownloadThread(QThread):
    """YouTube 다운로드를 별도 스레드에서 실행"""
    
    def __init__(self, downloader: YouTubeDownloader, url: str, filename: str = None):
        super().__init__()
        self.downloader = downloader
        self.url = url
        self.filename = filename
    
    def run(self):
        """스레드 실행"""
        self.downloader.download_audio(self.url, self.filename)


class YouTubeSearchThread(QThread):
    """YouTube 검색을 별도 스레드에서 실행"""
    
    def __init__(self, downloader: YouTubeDownloader, query: str, max_results: int = 10):
        super().__init__()
        self.downloader = downloader
        self.query = query
        self.max_results = max_results
    
    def run(self):
        """스레드 실행"""
        self.downloader.search_youtube(self.query, self.max_results)
