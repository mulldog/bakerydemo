# bakerydemo 현대화 — 2022년에 멈춘 Wagtail 사이트를 현행 판으로

목표: **Wagtail 8.1 · Django 6 · Python 3.12**. 올린 뒤에도 지킬 기능은 `notes/request.md` 대로다. 문제 기록은 `notes/problems.md`에 있다.

## 폴더

폴더마다 Claude의 권한이다.

| 폴더 | 역할 | Claude 권한 |
|---|---|---|
| `notes/` | 요청 · 문제 기록 · 체크리스트 · 분석 메모 | 묻지 않고 쓴다 |
| `tests/` | 기능 중심 테스트(`tests/test_<기능>.py`) | `feature-tests`가 쓴다. 고치는 동안(`fix-issue`)에는 고치지 않는다 |
| `tests/expected/` | 테스트의 기대값(2022년 원본이 실제로 낸 출력) | 고치지 않는다. 예외: 처음 만들 때 한 번, 사람이 확인하고 막음 규칙을 풀어 쓰고 곧바로 다시 막는다 |
| `requirements/` | 의존성 목록 | 묻고 고친다 |
| `.claude/` | 스킬 · 권한 설정 | 묻고 고친다 |

## 실행 환경

가상환경을 활성화하지 않고 가상환경의 Python을 직접 부른다. 명령은 저장소 루트에서 실행한다. 아래는 Windows PowerShell 표기이고, Git Bash에서는 `.venv/Scripts/python.exe`다.

| 하는 일 | 명령 |
|---|---|
| 서버 | `.\.venv\Scripts\python.exe manage.py runserver 8040` |
| 테스트 | `.\.venv\Scripts\python.exe manage.py test` |
| 점검(서버가 뜨기 전, 테스트를 돌릴 수 없을 때) | `.\.venv\Scripts\python.exe manage.py check` |

## 공통 규칙

- 목표 판으로 **한 번에** 올린다. 판을 나눠 올리지 않는다.
- 테스트가 실패하면 테스트와 기대값은 그대로 두고 **멈춘다**. 코드를 더 고치지 않고 실패한 테스트와 출력을 보고한다.
- 커밋과 태그는 사람이 한다. Claude는 하지 않는다.
- 비교 기준은 `baseline` 태그다. 테스트와 기대값을 커밋한 뒤 사람이 단다. 바뀐 것은 `git diff baseline`으로 본다.

## 보고 형식

1. 결론 한 줄
2. 표 하나: 구분 | 항목 | 결과 | 근거(파일:줄 또는 명령 출력)
3. 내가 판단할 것: 사람이 정하거나 직접 확인할 것 1~3줄

- 직접 확인하지 못한 것은 「추측」이라고 적는다.
