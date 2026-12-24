# 직접 빌드하기

## 준비물
- 원본 디스크 이미지(README의 해시와 일치). 원본이 있는 폴더에 이 저장소의 `tools` 를 두고, 모든 명령은 그 폴더에서 실행합니다.
- `text/ko/*.txt` 를 `work/tr/` 로 복사합니다.
- Python 3.12 이상, `pip install pillow numpy scipy capstone keystone-engine`
- 글꼴: `FONT_CREDITS.md` 참고 (`기본셋/` 폴더)
- xdelta3

## 순서
1. `python tools/extract.py` — 디스크 파일을 `work/d/` 로 추출
2. `python tools/build.py` — 그림·좌표표·영상 자막을 넣어 `(Korean) (Track 01).bin` 생성 (`--nomovie` 는 영상 제외)
3. `python tools/wide.py build` — 한글판에서 `(Korean, 16-9) (Track 01).bin` 생성
4. `xdelta3 -e -S none -0 -f -s 원본.bin 결과.bin 패치.xdelta`

## 번역문
| 파일 | 내용 |
| --- | --- |
| `menu.txt` | 메뉴 (좌표표 번호=번역) |
| `moves.txt` | 기술 이름 |
| `profile.txt` | 프로필 |
| `story.txt` | 프롤로그 |
| `movie.txt` | 영상 자막 (시작초 끝초 자막) |
| `conte.txt` | 콘티 글과 칸 좌표 |

메모리 카드·일시정지·프랙티스·난입 대사는 `tools/small.py`, BGM 제목은 `tools/names.py` 에 있습니다.

## 검수 도구
- `boot.py`, `host.py`, `emu.py`, `play.py`, `clear.py` — 에뮬레이터 코어를 화면 없이 띄워 조작·메모리 접근·화면 저장. 코어 파일 위치는 환경변수 `CORE` 로 지정하고, 본체 BIOS는 `work/system/` 에 직접 준비합니다.
- `measure.py` — 원본과 한글 글자 상자의 위치 비교
- `hid.py`, `duckpad.py` — PCSX2·DuckStation 자동 조작

도구는 제작 과정에서 쓴 그대로라 다른 환경에서는 손질이 필요할 수 있습니다.
