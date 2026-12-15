# bakerydemo 올리기 검증 기준 — 목표 · 유지할 기능 · 완료 기준 · 변경 범위

- 검증 기준 = 올리기 전후에 바뀌면 안 되는 기능의 목록과, 「됐다」를 무엇으로 확인하는지의 약속이다.
- 요청: `notes/request.md` · 지킬 기능 체크리스트: `notes/keep.md` · 문제 기록: `notes/problems.md` · 규칙: `CLAUDE.md`
- 테스트가 「맞다」고 볼 값(기대값)은 업무 규칙으로 계산한 값이 아니라 **2022년 원본(지금 `.venv`의 Wagtail 2.16.3 · Django 4.0.10)이 실제로 낸 출력**이다. 지금 화면이 내는 값이 정답이다. 원본이 버그처럼 보이는 값을 내도 고치지 않고 그대로 기대값으로 삼는다.
- 표의 번호(F1 …)는 「기능 한 줄 → 테스트 → 기대값」을 잇는 고리다. 사람은 기능 이름으로 읽는다.

| 이 문서의 절 | 채우는 때 | 채우는 사람 |
|---|---|---|
| 목표 · 유지할 기능(앞 세 칸) · 완료 기준 · 변경 범위 | 올리기 전(이 문서) | 사람이 읽고 정한다(초안은 Claude) |
| 유지할 기능 표의 「기대값」 · 「테스트」 칸 | `feature-tests` | Claude(사람이 확인) |
| 변경 범위의 정확한 수정 파일 | 원인 분석(`analyze-cause`) | Claude가 정하고 사람이 승인 |

## 목표

- **Wagtail 8.1.x · Django 6.0 또는 6.1(Wagtail 8.1이 지원하는 범위) · Python 3.12**로 돈다. 지금은 Wagtail 2.16.3 · Django 4.0.10 · Python 3.10.22다.
- 목표 판은 `.venv`에 **한 번에** 올린다. 판을 나눠 올리지 않는다(`CLAUDE.md` 「공통 규칙」).
- 유저가 쓰는 기능, 외부 연동 API 응답, DB의 페이지와 이미지가 올린 뒤에도 그대로다.

## 유지할 기능 (회귀 테스트: 올리기 전 원본에서도, 올린 뒤에도 통과)

기대값 · 테스트 칸은 `feature-tests`가 채운다. 「관련 문제」는 이 기능을 깨뜨릴 수 있는 `notes/problems.md`의 문제다.

| 번호 | 유지할 기능 (`notes/request.md`) | 체크리스트 (`notes/keep.md`) | 관련 문제 | 기대값 · 테스트 |
|---|---|---|---|---|
| F1 | 메뉴: 홈과 위 메뉴로 모든 화면에 간다. 좁은 화면에서는 ☰ 단추로 메뉴가 열린다 | A1 공통 레이아웃(메뉴 · 푸터 · 브레드크럼 아이콘) | P-03 · P-04 | (feature-tests가 채운다) |
| F2 | 블로그: 글 목록의 순서가 그대로이고, 태그를 누르면 그 태그의 글만 남는다 | A6 블로그(태그 아카이브 포함) | P-11 · P-14 | |
| F3 | 빵: 빵마다 원산지와 종류가 보인다 | A5 빵(12개씩 페이지네이션 포함) | P-11 · P-14 · P-17 | |
| F4 | 매장: 영업시간과 영업 상태 문구가 보인다 | A7 매장 | P-14 · P-16 | |
| F5 | 검색: 검색하면 맞는 글 · 빵 · 매장이 나온다 | A10 검색 | P-10 · P-12 | |
| F6 | 문의: 문의를 보내면 감사 화면이 뜬다 | A9 문의 폼 | P-13 | |
| F7 | 외부 연동 API: `/api/v2/pages/` 응답의 항목 이름과 값이 그대로다 | B1 페이지 API(B2 이미지 · B3 문서 · B4 공통도 같이 본다) | P-02 · P-11 · P-15 | |
| F8 | 데이터: DB의 페이지와 이미지가 그대로다 | C 데이터 보존 | P-11 · P-17 · P-18 · P-19 | 아래 「원본의 데이터 수」 |

- F4의 영업 상태 문구는 현재 시각에 따라 바뀐다(`locations/models.py`의 `is_open`). 기대값을 만들 때 요일과 시각(UTC)을 함께 적는다.
- F5 · F6은 서버를 띄워 요청하면 원본 DB에 행이 늘어난다(검색어 · 문의 제출). 기대값을 만드는 방법은 `feature-tests` 3단계에서 사람과 정한다.

### 원본의 데이터 수 (F8의 기대값, 2026-12-15 `bakerydemodb` 읽기 전용 조회)

| 항목 | 수 | 항목 | 수 |
|---|---|---|---|
| 페이지(전부 live) | 31 | 폼 제출 | 1 |
| 이미지 | 37 | 검색어(`wagtailsearch_query`) | 3 |
| 렌디션(참고) | 16 | 사람(`base_people`) | 4 |
| 문서 | 0 | 푸터 텍스트 | 1 |
| 리다이렉트 | 0 | 로케일 · 컬렉션 | 1 · 4 |

- 페이지 유형별: 블로그 글 6 · 빵 11 · 매장 6 · 블로그/빵/매장 목록 각 1 · 홈 · 일반 · 갤러리 · 문의 각 1 · 루트 1.

## 완료 기준 — 아래 넷이 모두 참이면 끝이다

| # | 완료 조건 | 확인 방법 | 통과 조건 | 누가 |
|---|---|---|---|---|
| 1 | Wagtail 8.1 · Django 6 · Python 3.12로 돈다 | `.\.venv\Scripts\python.exe --version` · `py -3.13 ..\setup\kituv.py pip list -p .venv` · `py -3.13 ..\setup\kituv.py pip check -p .venv` | Python 3.12.x, `wagtail` 8.1.x, `django` 6.0 또는 6.1, `pip check`가 호환이라고 답한다 | 사람(이 명령들은 묻고 실행한다) |
| 2 | 유저가 쓰는 기능이 그대로다 | `.\.venv\Scripts\python.exe manage.py test` | 아래 「통과로 치는 조건」을 모두 만족한다. 화면이 원본과 같은지(☰ 메뉴 · 아이콘 모양)는 사람이 눈으로 본다 | Claude(테스트) · 사람(화면) |
| 3 | 외부 연동 API 응답과 DB 데이터가 그대로다 | 같은 테스트 + 원본의 데이터 수(F8) | API 응답의 항목 이름과 값이 기대값과 같다. 새로 늘어난 항목은 허용하고 목록으로 남긴다. DB 복사본에서 위 표의 수가 그대로다 | Claude(테스트) · 사람(DB 수) |
| 4 | 기준점과 올린 결과가 커밋되어 있다 | `git log` · `git status --short` | `baseline` 태그가 있고, 올린 결과가 커밋돼 있고, `git status --short`에 아래 「고칠 파일」 밖의 파일(셋업 · DB 복사본 · 저장한 응답 파일)이 없다 | 사람(커밋과 태그는 사람이 한다) |

### 통과로 치는 조건 (2번 · 3번의 테스트)

- 출력이 `Ran N tests … OK`이고 **N이 `notes/tests.md`의 테스트 수 이상**이다. 건너뛴 테스트(`skipped`)가 없다.
- `Ran 0 tests … OK`는 통과가 아니다. 지금 이 저장소에서 `manage.py test`가 그렇게 끝난다(종료 코드 0, Django 4.0.10에서 확인).
- `manage.py check`가 통과하는 것은 앱이 뜬다는 뜻일 뿐, 기능이 그대로라는 뜻이 아니다.
- 기대값 파일의 수가 F1~F8의 기능 수와 맞고, `baseline` 태그 뒤로 테스트와 기대값이 바뀐 파일이 없다(경로 없이 `git diff baseline --stat`으로 파일 이름만 본다).
- 테스트가 실패하면 테스트와 기대값은 그대로 두고 멈춘다(`CLAUDE.md`). 실패를 두고 「됐다」고 쓰지 않는다.

## 변경 범위

정확한 수정 파일은 원인 분석(`notes/analysis-P-NN.md`)이 정하고 사람이 승인한다. 아래는 `notes/problems.md`가 가리키는 후보다.

### 고칠 파일 (승인한 파일만)

- 의존성: `requirements/base.txt`(묻고 고친다)
- 앱 코드: `bakerydemo/base/models.py` · `base/blocks.py` · `base/wagtail_hooks.py` · `base/templatetags/navigation_tags.py` · `base/management/commands/load_initial_data.py` · `blog/models.py` · `breads/models.py` · `locations/models.py` · `search/views.py` · `urls.py` · `settings/base.py` · `manage.py`
- 마이그레이션 중 `wagtail.core`를 가져오는 파일(`git grep -l "wagtail\.core" -- "*/migrations/*.py"`로 구한다)
- 템플릿: `bakerydemo/templates/includes/head.html`(`wagtailfontawesome` 태그), 아이콘을 쓰는 `includes/footer.html` · `tags/breadcrumbs.html`

### 고치지 않을 파일

| 구분 | 파일 | 이유 |
|---|---|---|
| 기대값 · 테스트 | `tests/expected/**` · 올리는 동안의 `tests/**` | 원본이 낸 출력이 기준이다(`CLAUDE.md` 「폴더」). 처음 만들 때 한 번만 예외 |
| 검증 기준 · 기록 | `harness/CONTRACT.md` · `notes/request.md` · `keep.md` · `gap.md` · `problems.md` | `baseline` 태그 뒤에는 사람만 바꾼다. 분석 메모 `notes/analysis-*.md`와 `notes/tests.md`만 Claude가 쓴다 |
| 지침 · 권한 | `CLAUDE.md` · `AGENTS.md` · `.claude/settings.json` · `.claude/skills/**` | 묻고 고치는 폴더다. 올리는 일의 수단이 아니다 |
| 원본 데이터 | `bakerydemodb` · `bakerydemo/media/**` · `bakerydemo/base/fixtures/**` | 복사본으로만 일한다. 원본 DB와 이미지를 직접 바꾸지 않는다 |
| 셋업 | `../setup/**`(저장소 밖) · `setup/lock-2022.txt` | 옛 환경을 다시 만드는 기준이다 |
| 프런트 | `bakerydemo/static/js/*`(jQuery · bootstrap · html5shiv · respond) | 이번 올리기의 대상이 아니다. 교체는 화면이 원본과 같은 범위에서만 사람이 정한다 |
| 운영 전용 | `Dockerfile` · `runtime.txt` · `requirements/production.txt` · `settings/production.py` | `notes/problems.md`의 「올리지 않은 줄」. 올릴지는 사람이 정한다 |
