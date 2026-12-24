# 리얼바웃 아랑전설 스페셜 도미네이티드 마인드 (PS1) 비공식 한글패치

PS1 일본판 **リアルバウト餓狼伝説スペシャル DOMINATED MIND (SLPM-86085)** 비공식 한국어 패치입니다. 모든 문장을 직접 번역했고, **16:9 와이드판 패치**를 함께 제공합니다. (v1.0, 2026-12-24)

**[패치 다운로드](../../releases/latest)** · [16:9 와이드판](#169-와이드판) · [기술 설명](docs/TECHNICAL.md) · [재빌드](docs/BUILD.md) · [변경 기록](CHANGELOG.md) · [권리 안내](RIGHTS.md)

릴리즈에는 아래 두 패치가 있습니다. **둘 중 하나만** 원본에 적용하세요. (각 약 13MB, 무압축)

- `Real_Bout_Dominated_Mind_PS1_KO_v1.0.xdelta` — 한글판 (원래 4:3 화면)
- `Real_Bout_Dominated_Mind_PS1_KO_16-9_v1.0.xdelta` — 한글 + 16:9 와이드판

게임 원본과 완성 이미지는 제공하지 않습니다.

![타이틀](docs/images/01_title.png)

## 게임 소개

『리얼바웃 아랑전설 스페셜 도미네이티드 마인드』는 SNK의 대전 격투 게임 「리얼바웃 아랑전설 스페셜」을 플레이스테이션에 맞게 고쳐 1998년 6월 25일 일본에서 발매한 작품입니다.

두 라인을 오가는 방식을 없애고, 필살기를 초필살기로 이어 가는 **파이널 임팩트**를 넣었습니다. 「리얼바웃 아랑전설 2」의 숨은 보스였던 **알프레드**를 직접 고를 수 있으며, 마인드 컨트롤로 빌리 칸을 조종하는 새 보스 **화이트**와 맞섭니다. 새로 만든 애니메이션 영상, 서바이벌 모드, 캐릭터 자료와 특전도 들어 있습니다.

## 적용할 원본

| 항목 | 값 |
| --- | --- |
| 원본 Track 01 크기 | 281,985,984 바이트 |
| 원본 Track 01 MD5 | `caf7074994aeab4f9067e4e26b71d78f` |
| 원본 Track 01 SHA-1 | `d6376364528fb02c183b3a56829ad93426d15ad9` |
| 원본 Track 01 SHA-256 | `5303d042f29bef11c59fec9a8fd68f37a692c08f87a89d335ca800d63c20becc` |

| 항목 | 한글판 | 한글 + 16:9 와이드판 |
| --- | --- | --- |
| 패치 파일 | `Real_Bout_Dominated_Mind_PS1_KO_v1.0.xdelta` | `Real_Bout_Dominated_Mind_PS1_KO_16-9_v1.0.xdelta` |
| xdelta 크기 | 13,881,977 바이트 | 13,883,861 바이트 |
| xdelta SHA-256 | `8475c920a2a19a838e58ff6c3a3991ee18d8bb43b3ee96f06008142a59291d08` | `e8b170830004da3785d55ab0bfece4fa2cadefbc6dbe1cefeddd343951dfdb07` |
| 결과 Track 01 크기 | 281,985,984 바이트 (원본과 같음) | 281,985,984 바이트 (원본과 같음) |
| 결과 Track 01 MD5 | `52c590443287cee9419236b948d7e3a7` | `8ac96868ba2b0b5c52edbd7d03924c81` |
| 결과 Track 01 SHA-256 | `9af3e014536cfc3adb3a4b9b8b02f2c80b1c67f61ebab0f8ba5895e70df2ddb8` | `0bac5c186f6e9342315655e97557c24e68bc1167883fa2321dfe324091c677a8` |

## 적용 방법
1. 위 해시와 일치하는 **원본 `.bin`/`.cue`** (트랙 28개)를 준비합니다. CHD·PBP·ECM 등으로 변환한 이미지에는 적용할 수 없습니다.
   ```powershell
   Get-FileHash -Algorithm MD5 -LiteralPath '.\Real Bout Garou Densetsu Special - Dominated Mind (Japan) (Track 01).bin'
   ```
2. xdeltaUI 같은 도구로 **Track 01** 에 xdelta를 적용합니다. (Patch = xdelta, Source File = 원본 Track 01 BIN, Output File = 새 파일명)
   ```
   xdelta3 -d -s "Real Bout Garou Densetsu Special - Dominated Mind (Japan) (Track 01).bin" Real_Bout_Dominated_Mind_PS1_KO_v1.0.xdelta "Real Bout Garou Densetsu Special - Dominated Mind (Korean) (Track 01).bin"
   ```
   와이드판은 `Real_Bout_Dominated_Mind_PS1_KO_16-9_v1.0.xdelta` 를 쓰고, 결과 이름을 `Real Bout Garou Densetsu Special - Dominated Mind (Korean, 16-9) (Track 01).bin` 으로 합니다. 한글판 위에 덧씌우지 말고 **원본에** 적용하세요.
3. Track 02~28(음악)은 원본을 그대로 씁니다. 결과 파일을 원본과 같은 폴더에 두세요.
4. 원본 `.cue` 를 복사해 이름을 바꾸고, 첫 번째 `FILE "..."` 줄만 새 Track 01 파일명으로 고칩니다.
5. 만들어진 `.cue` 를 DuckStation 등 PS1 에뮬레이터에서 실행합니다.

원본에서 만든 **상태저장(세이브 스테이트)** 은 불러오지 마세요. 이어 하기는 게임 안 메모리 카드 저장을 쓰세요.

## 16:9 와이드판
게임 옵션에는 와이드 설정이 없어 직접 만들었습니다. 대전 화면을 단순히 늘리지 않고 **좌우 배경을 더 넓게** 그립니다.

- 에뮬레이터의 화면 비율을 **16:9(늘이기)** 로 맞추세요. 4:3에서는 홀쭉하게 보입니다.
- 에뮬레이터 자체의 와이드스크린 핵은 끄세요.
- 메뉴·로딩·영상은 넓게 그리지 않아 옆으로 늘어나 보입니다.

| | |
| --- | --- |
| ![와이드 대전 1](docs/images/18_wide1.png) | ![와이드 대전 2](docs/images/19_wide2.png) |

## 한글화 범위
- 메뉴·옵션·버튼 설정·일시정지·프랙티스·메모리 카드 안내문
- 캐릭터별 커맨드 표와 기술 이름, 필살기 선택 화면
- 캐릭터 프로필과 프롤로그 22편, BGM 제목
- 서바이벌 난입 대사 12종
- 오프닝·중간 데모·엔딩 영상 한글 자막
- 특전 애니메이션 콘티 76쪽
- 모든 문장 직접 번역 (기계 번역 사용하지 않음)
- 원본 글자의 위치·크기를 재서 그림 글자를 다시 그림
- 글꼴: 나눔스퀘어 네오, 서울한강체. 아주 작은 글자만 갈무리

### 고친 문제
- 일본판 원본은 PCSX2에서 싱글 모드로 들어갈 때 멈춥니다. 두 패치 모두 이 멈춤을 피하도록 고쳤습니다.

### 그대로 둔 것
- 타이틀 로고는 가리지 않고 아래에 작게 한글 제목을 넣었습니다.
- 원래 영어인 전투 표시·캐릭터 이름·스태프 롤, 음성과 음악은 원본 그대로입니다.

## 확인 범위와 알려진 한계
- 원본 → xdelta → 결과가 바이트 단위로 같고, 섹터 오류 정정 부호도 검사했습니다.
- 에뮬레이터에서 치트를 써 가며 플레이어 캐릭터 21명 전원의 싱글 모드 클리어와 엔딩, VS·서바이벌·프랙티스, 메모리 카드 저장·불러오기, 특전 메뉴를 화면으로 확인했습니다.
- 와이드판은 싱글 모드 전체 클리어 1회와 VS·서바이벌·프랙티스를 확인했습니다. 메뉴·로딩·영상은 넓게 그리지 않아 옆으로 늘어나 보입니다.
- 공통 엔딩 영상의 첫마디 「어, 어째서냐!?」는 음성이 또렷하지 않아 추정해서 옮겼습니다.
- 콘티의 알아볼 수 없는 작은 낙서 2곳은 원문 그대로입니다. 대사 음성이 없는 캐릭터별 엔딩 영상에는 자막이 없습니다.
- PCSX2의 PS1 모드는 cue를 열지 못해 CD 음악이 나오지 않습니다. DuckStation을 권장합니다.
- **PS1 실기에서는 확인하지 않았습니다.**

문제를 발견하면 Issues에 상황과 화면을 함께 알려 주세요.

## 스크린샷
| | |
| --- | --- |
| ![옵션 (특전 해금 후)](docs/images/02_option.png)<br>옵션 (특전 해금 후) | ![게임 설정](docs/images/03_gameset.png)<br>게임 설정 |
| ![캐릭터 인포메이션](docs/images/04_info.png)<br>캐릭터 인포메이션 | ![프로필](docs/images/05_profile.png)<br>프로필 |
| ![프롤로그](docs/images/06_prologue.png)<br>프롤로그 | ![커맨드 표](docs/images/07_command.png)<br>커맨드 표 |
| ![대전](docs/images/08_fight.png)<br>대전 | ![일시정지](docs/images/09_pause.png)<br>일시정지 |
| ![대전 중 커맨드 표](docs/images/10_pausecmd.png)<br>대전 중 커맨드 표 | ![서바이벌 난입 대사 1](docs/images/11_survival.png)<br>서바이벌 난입 대사 1 |
| ![서바이벌 난입 대사 2](docs/images/12_survival2.png)<br>서바이벌 난입 대사 2 | ![오프닝 자막](docs/images/13_movie1.png)<br>오프닝 자막 |
| ![중간 데모 자막 1](docs/images/14_movie2.png)<br>중간 데모 자막 1 | ![중간 데모 자막 2](docs/images/15_movie3.png)<br>중간 데모 자막 2 |
| ![특전 콘티](docs/images/16_conte.png)<br>특전 콘티 | ![필살기 선택](docs/images/17_special.png)<br>필살기 선택 |

## 재빌드
번역문(`text/ko`)과 제작 도구(`tools`)를 공개합니다. 방법은 [docs/BUILD.md](docs/BUILD.md), 글꼴은 [docs/FONT_CREDITS.md](docs/FONT_CREDITS.md)를 보세요. 게임 원본·일본어 대사 원문·글꼴 파일은 넣지 않았습니다.
