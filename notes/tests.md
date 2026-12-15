# 기능 테스트 기록 (올리기 전, 원본 기준)

- 만든 날: 2026-12-15. 지키는 것은 「옳은 동작」이 아니라 **2022년 원본의 지금 동작**이다. 원본의 버그도 지킨다(아래 표시).
- 기대값 출처: 태그 `legacy-start`와 앱 코드가 같고(`git diff legacy-start -- bakerydemo manage.py requirements` 비어 있음), `.venv`(Wagtail 2.16.3 · Django 4.0.10 · Python 3.10)가 실제로 낸 출력. 같은 값을 두 번 뽑아 같았다(시각 고정, 임시 미디어 폴더).
- 기대값 파일: `tests/expected/<기능>.json` 13개. 처음 한 번만 `CLAUDE.md`의 예외 절차로 썼고 막음 규칙은 되돌렸다(`git diff .claude/settings.json` 비어 있음).
- **통과 기준: `manage.py test`가 `Ran 76 tests … OK`.** 76보다 적으면 통과가 아니다(`Ran 0 tests`도 OK로 끝나는 것을 확인함). `harness/CONTRACT.md`의 완료 기준이 이 수를 쓴다.
- 실행 결과(원본): `Ran 76 tests in 약 60초 … OK`.

## 공통 방식 (`tests/helpers.py`)

- 데이터: `load_initial_data`를 그대로 불러 원본 서버와 같은 예제 데이터를 넣는다(페이지 31 · 이미지 37 · 폼 제출 1 · 검색어 3). 미디어는 임시 폴더라 실제 `bakerydemo/media`와 `bakerydemodb`는 건드리지 않는다.
- 시각: `locations.models.datetime`을 2022-04-11(월) 10:00으로 고정한다.
- 확인: 보이는 글 · 순서 · 링크(`href`)만 본다. 긴 본문은 처음 · 끝 · 낱말 수 · 해시. API는 기대값의 키와 값이 응답에 그대로 있으면 통과(새 필드는 허용).
- 예외로 보는 HTML: 메뉴의 `active` 클래스(눈에 보이는 표시가 이것뿐), ☰ 단추의 `data-toggle` · `data-target`, 폼 입력 이름.

## keep.md 줄 → 테스트

keep.md 체크 줄은 75개다. 한 줄이 테스트 하나이고, 하위 항목이 따로 갈리는 줄(메뉴 · 404 · 폼 · API 공통 · 갤러리 등)은 테스트를 더 만들어 76개가 됐다.

| 줄 | 테스트 | 비고 |
|---|---|---|
| A1 | `test_menu` 9개 | 로고 · 메뉴 순서 · active · 드롭다운 · ☰ 연결 · 검색 폼 · 브레드크럼 · 푸터 · 404 |
| A2 | `test_home` 4개 | 히어로 · 본문 · 프로모 · 추천 섹션 |
| A3 | `test_standard` 2개 | |
| A4 | `test_blocks` 5개 | 제목 h2~h4 · 문단 링크 · 이미지 캡션 · 인용 · 예제 데이터 JSON. **embed 제외** |
| A5 | `test_bread` 4개 | 12개씩 3쪽 · 잘못된 쪽 · 상세 · 비공개 |
| A6 | `test_blog` 7개 | |
| A7 | `test_location` 6개 | 영업 상태는 5개 시각과 시작 · 종료 정각 |
| A8 | `test_gallery` 2개 | |
| A9 | `test_contact` 5개 | |
| A10 | `test_search` 7개 | 10개씩 |
| A11 | `test_public` 6개 | |
| B1~B4 | `test_api` 18개 | |
| C | `test_data` 5개 | |

## 원본 버그 · 특이 동작 (지금 동작을 지킨다)

| # | 내용 | 테스트 |
|---|---|---|
| 1 | 홈의 추천 섹션 1은 **4개**를 낸다(keep.md는 3개) | `test_home::featured_sections` |
| 2 | 글 상세의 태그 링크는 끝 슬래시가 없어(`/blog/tags/x`) **301을 한 번 거쳐** 목록이 나온다 | `test_blog::tag_archive_filters` |
| 3 | 헤더 검색 폼은 `/search`(슬래시 없음)로 보낸다. `search_box.html`의 입력 이름은 `query`인데 뷰는 `q`만 읽는다 | `test_search::paging_and_bad_page` |
| 4 | 검색 결과 화면에는 쪽 이동 링크가 없다(10개 넘으면 2쪽은 `?page=2`를 직접 쳐야 한다) | 같은 테스트 |
| 5 | 빵 목록의 숫자 링크는 `?page=&page=2` 꼴이고, 쪽이 하나여도 `paginator.count > 1`로 판단해 이동 줄이 나온다 | `test_bread::list_order_and_paging` |
| 6 | 폼 오류는 `subject` 필드만 글로 보인다. 다른 필드를 비우면 폼만 다시 나온다 | `test_contact::post_invalid_redisplay` |
| 7 | 갤러리 템플릿이 반복 안에서 정의 안 된 `{{ image.title }}`을 찍는다(빈 글) | `test_gallery::empty_collection_and_header` |
| 8 | 일반 페이지는 `introduction`을 출력하지 않고, 사이드바 · 목차 메뉴 태그를 부르지 않는다 | `test_standard` |
| 9 | **페이지 API는 모델 필드를 하나도 내놓지 않는다**(`api_fields` 없음). `?fields=body` 등은 400이다. keep.md B1의 「`body` JSON 구조」는 지금 노출이 없다 | `test_api::pages_fields_and_body_json` |
| 10 | API의 페이지 수는 **30**이다(DB는 31: 루트 제외). 한 번에 최대 20개이고 21 이상은 400이다 | `test_api::pages_live_count` |
| 11 | 레이캬비크 · 셀포스 매장의 `lat_long`에 공백이 들어 있어 `long` 값이 `" -21.95…"`(앞 공백)이다 | `test_location::map_context` |
| 12 | 영업 상태 경계는 시작 · 종료 정각 모두 「열림」이다 | `test_location::open_status_frozen_time` |
| 13 | 오류 안내 메시지가 한 화면에 두 번 보인다(「There are no blog posts tagged …」) | `test_blog::unknown_tag_redirects` |

## 예제 데이터에 더한 것 (원본에서도 같은 데이터로 기대값을 뽑았다)

`helpers.Extras`에 모아 두었다. `extras = (...)`로 켠 테스트만 쓴다. 쓰지 않는 테스트는 예제 데이터 그대로다.

| 이름 | 더한 것 | 이유(keep.md 줄 끝의 값) | 쓰는 곳 |
|---|---|---|---|
| `breads` | 라이브 빵 14개(합 25) · 비공개 빵 1개 | 12개씩 · 비공개 | bread · search · public |
| `unpublished` | 비공개 글 · 매장 각 1개(글은 메뉴 표시) | 라이브만 · sitemap 제외 | menu · blog · search · public |
| `menu_child` | 블로그 글 하나를 메뉴에 | 하위 메뉴 드롭다운 | menu |
| `document` | 문서 1개 | 문서 다운로드 · API (원본 DB는 0개) | public · api |
| `redirect` | 리다이렉트 1개 | 리다이렉트 (원본 DB는 0개) | public |
| `gallery` | 이미지 없는 컬렉션의 갤러리 | 빈 컬렉션 | gallery |
| `blocks` | h2~h4 · 굵게 · 목록 · 내부 링크 · 문서 링크 · 이미지 캡션 · 인용을 쓴 페이지 | 블록 전체 | blocks |

## 테스트로 못 하는 것 (사람이 직접 확인)

- ☰ 접기 · 검색 아이콘 클릭 같은 **JS 동작**. 테스트는 단추가 가리키는 메뉴가 있고 jQuery · bootstrap이 실리는 것까지만 본다.
- `/test404/` · `/test500/`(DEBUG 전용), `/media/` · 정적 파일 서빙(DEBUG 전용). 존재와 URL 형식만 본다.
- `embed_block`(외부 네트워크 필요, 예제 데이터에도 없음).
- 새 판에서 **기존 DB 이전**(DB 복사본에 `migrate`). 테스트 DB는 빈 DB에서 시작하므로 이 줄은 `harness/CONTRACT.md` 완료 기준 3번의 사람 확인이다.
- 관리자 화면. 미리보기(`view_draft`)만 테스트한다.

## 새 판에서도 같은 테스트가 돌도록

- 테스트가 `wagtail.core.models` · `wagtail.search.models.Query`를 직접 가져오면 새 판에서 앱 문제와 무관하게 깨진다. 올리는 동안은 테스트를 고치지 않으므로, 가져오기 위치만 `tests/compat.py` 한 곳에 모아 옛 판 · 새 판 양쪽을 받도록 했다(동작은 그대로, 기대값은 안 건드림).
- 앱 쪽(`bakerydemo.*`)의 가져오기와 `urls.py`가 8.1에서 안 뜨는 것은 올리는 일의 몫이다. 그때까지 테스트는 시작도 못 하고 실패한다.
- 테스트가 실제로 값을 잡는지: 고정 시각을 월 10:00에서 일 12:00으로 바꿔 돌리자 `test_location::detail_fields`가 실패했다(일회용 스크립트, 저장소 밖).
