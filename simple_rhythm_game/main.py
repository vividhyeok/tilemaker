import pygame
import os
import sys
import json

# =========================
# 게임 설정 (세로 화면)
# =========================
SCREEN_WIDTH = 400
SCREEN_HEIGHT = 800
LANE_COUNT = 4
LANE_WIDTH = SCREEN_WIDTH // LANE_COUNT
HIT_Y = SCREEN_HEIGHT - 150
NOTE_SPEED = 0.4  # 픽셀 per ms
SPAWN_Y = -200

# 색상
BG_COLOR = (20, 20, 20)
NOTE_COLOR = (0, 200, 200)
HIT_LINE_COLOR = (200, 50, 50)
TEXT_COLOR = (255, 255, 255)
SELECT_COLOR = (100, 200, 100)

# 키 매핑
KEY_MAPPING = {
    pygame.K_1: 1,
    pygame.K_2: 2,
    pygame.K_3: 3,
    pygame.K_4: 4,
}

# 판정 설정
PERFECT_WINDOW = 50
GOOD_WINDOW = 150
PERFECT_SCORE = 300
GOOD_SCORE = 100
JUDGE_DISPLAY_TIME = 500

class HitEffect:
    def __init__(self, x, y, color, start_time):
        self.x = x
        self.y = y
        self.color = color
        self.start_time = start_time
        self.duration = 300

    def draw(self, surface, current_time):
        elapsed = current_time - self.start_time
        if elapsed > self.duration:
            return False
        alpha = max(0, 255 - int((elapsed / self.duration) * 255))
        radius = 20 + int((elapsed / self.duration) * 30)
        temp = pygame.Surface((radius*2, radius*2), pygame.SRCALPHA)
        pygame.draw.circle(temp, (*self.color, alpha), (radius, radius), radius)
        surface.blit(temp, (self.x - radius, self.y - radius))
        return True

# ------------------------------
# 곡 리스트 찾기
# ------------------------------
def find_tracks():
    files = os.listdir(os.getcwd())
    mp3s = [f for f in files if f.endswith('.mp3')]
    track_list = []
    for mp3 in mp3s:
        base = os.path.splitext(mp3)[0]
        jsonf = base + '.json'
        if jsonf in files:
            track_list.append((mp3, jsonf))
    return track_list

# ------------------------------
# 노트 로드
# ------------------------------
def load_notes(json_path):
    with open(json_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    notes = [(item['time'], item['line']) for item in data]
    notes.sort(key=lambda x: x[0])
    return notes

# ------------------------------
# 게임 실행
# ------------------------------
def main_game(mp3_file, json_file):
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption('Rhythm Game')
    clock = pygame.time.Clock()

    notes = load_notes(json_file)
    note_idx = 0
    active_notes = []
    score = 0
    judgments = []
    effects = []

    pygame.mixer.init()
    pygame.mixer.music.load(mp3_file)
    pygame.mixer.music.play()
    start_ticks = pygame.time.get_ticks()

    # 한글 폰트 사용
    font = pygame.font.SysFont('malgungothic', 36)
    running = True

    # 노트가 화면에 미리 뜨는 시간 (ms)
    note_approach_time = (HIT_Y - SPAWN_Y) / NOTE_SPEED

    while running:
        dt = clock.tick(60)
        elapsed = pygame.time.get_ticks() - start_ticks
        now = pygame.time.get_ticks()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN and event.key in KEY_MAPPING:
                line = KEY_MAPPING[event.key]
                for n in active_notes:
                    n_time, n_line = n
                    if n_line == line:
                        diff = elapsed - n_time
                        if abs(diff) <= GOOD_WINDOW:
                            if abs(diff) <= PERFECT_WINDOW:
                                judgement = 'Perfect'
                                score += PERFECT_SCORE
                                effects.append(HitEffect((n_line - 1) * LANE_WIDTH + LANE_WIDTH // 2,
                                                         HIT_Y, (0,255,100), now))
                            else:
                                judgement = 'Good'
                                score += GOOD_SCORE
                                effects.append(HitEffect((n_line - 1) * LANE_WIDTH + LANE_WIDTH // 2,
                                                         HIT_Y, (100,200,255), now))
                            judgments.append((judgement, now))
                            active_notes.remove(n)
                            break

        # 새로운 노트 활성화
        while note_idx < len(notes) and notes[note_idx][0] < elapsed + note_approach_time:
            active_notes.append(notes[note_idx])
            note_idx += 1

        screen.fill(BG_COLOR)
        pygame.draw.line(screen, HIT_LINE_COLOR, (0, HIT_Y), (SCREEN_WIDTH, HIT_Y), 4)

        # 노트 그리기 + Miss 판정
        for n in list(active_notes):
            n_time, n_line = n
            x = (n_line - 1) * LANE_WIDTH + LANE_WIDTH // 2
            y = HIT_Y - (n_time - elapsed) * NOTE_SPEED

            if elapsed - n_time > GOOD_WINDOW and y > HIT_Y + 40:
                judgments.append(('Miss', now))
                effects.append(HitEffect(x, HIT_Y, (255,50,50), now))
                active_notes.remove(n)
                continue

            pygame.draw.circle(screen, NOTE_COLOR, (int(x), int(y)), 18)

        for effect in effects.copy():
            if not effect.draw(screen, now):
                effects.remove(effect)

        score_surf = font.render(f'Score: {score}', True, TEXT_COLOR)
        screen.blit(score_surf, (10, 10))

        for text, tstamp in judgments.copy():
            if now - tstamp <= JUDGE_DISPLAY_TIME:
                surf = font.render(text, True, TEXT_COLOR)
                rect = surf.get_rect(center=(SCREEN_WIDTH//2, HIT_Y - 50))
                screen.blit(surf, rect)
            else:
                judgments.remove((text, tstamp))

        pygame.display.flip()

    pygame.quit()

# ------------------------------
# 곡 선택 메뉴
# ------------------------------
def select_track_menu():
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption('Select Track')
    clock = pygame.time.Clock()

    tracks = find_tracks()
    if not tracks:
        print("트랙 파일(mp3/json) 없음")
        pygame.quit()
        sys.exit(1)

    # 한글 지원 폰트 사용
    font = pygame.font.SysFont('malgungothic', 40)
    selected = 0
    running = True

    while running:
        clock.tick(60)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit(0)
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP:
                    selected = (selected - 1) % len(tracks)
                elif event.key == pygame.K_DOWN:
                    selected = (selected + 1) % len(tracks)
                elif event.key == pygame.K_RETURN:
                    return tracks[selected]

        screen.fill(BG_COLOR)
        title = font.render("곡을 선택하세요 (↑↓, Enter)", True, TEXT_COLOR)
        screen.blit(title, (20, 30))

        for i, (mp3, jsonf) in enumerate(tracks):
            color = SELECT_COLOR if i == selected else TEXT_COLOR
            text = font.render(f"{i+1}. {mp3}", True, color)
            screen.blit(text, (40, 100 + i*50))

        pygame.display.flip()

# ------------------------------
# 메인 루프 (게임 종료 후 메뉴로 이동)
# ------------------------------
def main():
    while True:
        chosen_mp3, chosen_json = select_track_menu()
        main_game(chosen_mp3, chosen_json)

if __name__ == '__main__':
    main()
