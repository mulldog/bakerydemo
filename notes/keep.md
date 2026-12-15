# 업그레이드 중 유지해야 할 기능 체크리스트

Wagtail 2.16.3 · Django 4.0.10 · Python 3.10 → Wagtail 8.1 · Django 6 · Python 3.12 업그레이드 동안 깨지면 안 되는 기능이다. 유저 화면과 외부 연동 API만 다룬다.

- 근거: `urls.py`, 각 앱의 `models.py`, `search/views.py`, `templates/`, 네비게이션·갤러리 템플릿태그를 읽고 정리했다. 서버를 띄워 실제 응답을 확인하지는 않았다.
- 기대값은 **지금 판에서 실제로 실행해 얻은 값**으로 고정한다(코드가 "맞아야 하는" 값이 아니다).
- 관리자 화면(`/admin/`)은 범위 밖이다. 다만 데이터 입력 경로라 업그레이드 뒤 한 번은 열어 본다.

## A. 유저 화면

### A1. 공통 레이아웃 (모든 페이지)
- [ ] 헤더 로고 "The Wagtail Bakery"가 `/`로 연결된다.
- [ ] 상단 메뉴는 사이트 루트의 자식 중 `live` + `in_menu` 페이지만 순서대로 보여 준다.
  - 현재 페이지가 속한 메뉴 항목에 active 표시가 붙는다(`url_path` 접두 비교).
  - 메뉴 항목에 하위 메뉴가 있으면 드롭다운으로 나온다.
- [ ] 모바일 메뉴(☰) 접기가 동작한다(`data-toggle="collapse"`, jQuery + bootstrap.js 3.3.7 의존). **JS 교체 시 가장 깨지기 쉬운 곳.**
- [ ] 검색창(`/search?q=`)이 있고, 검색 아이콘 클릭 동작도 유지된다(인라인 SVG).
- [ ] 브레드크럼은 홈에서는 안 나오고, 깊이 3 이상에서는 조상 페이지가 나온다.
- [ ] 푸터 텍스트(`FooterText` 스니펫의 첫 번째 값)가 나온다. 값이 없으면 빈 문자열.
- [ ] 404 / 500 템플릿이 렌더링된다(`DEBUG` 모드의 `/test404/`, `/test500/` 포함).

### A2. 홈 (`HomePage`, `/`)
- [ ] 히어로: 이미지, `hero_text`, CTA 버튼(`hero_cta` 문구가 `hero_cta_link` 페이지로 연결).
- [ ] 본문 StreamField(`body`) 렌더링.
- [ ] 프로모 영역: `promo_image`, `promo_title`, `promo_text`(리치 텍스트).
- [ ] 추천 섹션 3개: 각 제목과 연결된 페이지의 하위 라이브 페이지 목록.
  - 섹션 1·2는 최대 3개, 섹션 3은 최대 6개.
  - 항목의 이미지 렌더링(`{% image %}`)이 유지된다.

### A3. 일반 페이지 (`StandardPage`, 예: About)
- [ ] 제목, 소개글(`introduction`), 대표 이미지, 본문 StreamField 렌더링.
- [ ] 사이드바 메뉴와 목차 메뉴(`sidebar_menu`, `table_of_contents_menu`)가 나온다.

### A4. 본문 StreamField 블록 (모든 페이지 공통)
- [ ] `heading_block`: h2~h4 크기 선택이 반영된다.
- [ ] `paragraph_block`: 리치 텍스트(굵게, 링크, 목록 등). 내부 페이지 링크와 문서 링크가 올바른 URL로 변환된다.
- [ ] `image_block`: 이미지, 캡션, 출처.
- [ ] `block_quote`: 인용문과 인용자 이름.
- [ ] `embed_block`: 외부 임베드(YouTube 등).
- [ ] **기존 DB의 StreamField JSON이 새 판에서 깨지지 않고 읽힌다.** 가장 큰 위험 중 하나.

### A5. 빵 (`BreadsIndexPage` / `BreadPage`)
- [ ] 목록은 라이브 빵을 `first_published_at` 내림차순으로, **12개씩 페이지네이션**한다.
  - `?page=2`가 동작한다.
  - 숫자가 아니면 1페이지, 범위를 벗어나면 마지막 페이지로 처리된다.
  - 이전/다음 링크의 활성·비활성 상태가 유지된다.
- [ ] 상세: 제목, 소개글, 이미지, 본문, 원산지(`Country`), 빵 종류(`BreadType`), 재료(`BreadIngredient` 다대다).
- [ ] 비공개(`live=False`) 빵은 목록과 상세 모두에서 노출되지 않는다.

### A6. 블로그 (`BlogIndexPage` / `BlogPage`)
- [ ] 목록: `date_published` 내림차순으로 라이브 포스트.
- [ ] 목록 상단 태그 목록이 나오고 중복은 제거되며 정렬된다.
- [ ] **태그 아카이브 라우팅**: `<블로그 경로>/tags/<slug>/`
  - 포스트가 해당 태그로 필터링되고 "Viewing all blog posts by …" 문구가 나온다.
  - 없는 태그 slug면 안내 메시지("There are no blog posts tagged with …")와 함께 블로그 목록으로 리다이렉트된다.
  - `/tags/`(slug 없음)도 블로그 목록으로 리다이렉트된다.
- [ ] 상세: 제목, 부제(`subtitle`), 발행일, 이미지, 본문, **저자(People) 목록**(이름, 직함, 썸네일), 태그 버튼(각각 태그 아카이브 URL로 연결).
- [ ] 관리자 미리보기(`serve_preview`)가 목록 페이지에서 정상 동작한다.

### A7. 매장 (`LocationsIndexPage` / `LocationPage`)
- [ ] 목록: 라이브 매장을 제목순(`title`)으로.
- [ ] 상세: 제목, 소개글, 이미지, 본문, 주소.
- [ ] 영업시간 표(`hours_of_operation`: 요일, 시작·종료, 휴무 여부).
- [ ] 현재 영업 중 여부(`is_open`)가 요일과 시간 기준으로 계산된다.
- [ ] 지도 컨텍스트: `lat_long`을 위도와 경도로 분리하고 `GOOGLE_MAP_API_KEY`를 템플릿에 전달한다.
- [ ] 위경도 형식 검증이 유지된다(`^-?\d+(\.\d+)?,\s*-?\d+(\.\d+)?$`).

### A8. 갤러리 (`GalleryPage`)
- [ ] 선택한 컬렉션(`Collection`)의 이미지 전체가 나온다. 이미지가 없는 컬렉션도 오류가 없어야 한다.
- [ ] 제목, 소개글, 본문, 대표 이미지.

### A9. 문의 폼 (`FormPage`, 이메일 폼)
- [ ] 관리자가 정의한 폼 필드(`FormField`)가 렌더링된다.
- [ ] GET으로 폼이 표시된다.
- [ ] POST 정상 제출: 제출이 DB에 저장되고, 감사 페이지(`thank_you_text`)가 나오고, 이메일이 발송된다(from, to, subject). dev에서는 콘솔 백엔드.
- [ ] POST 검증 오류: 필수 필드를 비우면 오류 메시지와 함께 폼이 다시 표시된다.
- [ ] CSRF 토큰이 포함된다.

### A10. 검색 (`/search/?q=`)
- [ ] `q`가 없으면 "You didn't search for anything!"이 나온다.
- [ ] 결과가 없으면 "No results found"가 나온다.
- [ ] 결과 대상은 **BlogPage, BreadPage, LocationPage의 라이브 페이지만**이다(DB 검색 백엔드 기준).
  - 본문(`body`), 매장 주소(`address`), 제목이 검색 대상이다.
  - 다른 유형(Standard, Home 등)은 나오지 않는다.
- [ ] 결과 제목 앞 접두어("Blog post:", "Location:", 빵은 "Bread")와 링크가 맞다.
- [ ] 페이지당 10개씩 페이지네이션하고, 잘못된 `page` 값은 안전하게 처리된다.
- [ ] 검색어 히트가 `Query` 통계에 기록된다(`add_hit`).
- [ ] 검색어에 HTML 특수문자를 넣어도 이스케이프되어 출력된다.

### A11. 기타 공개 URL
- [ ] `/sitemap.xml`: 라이브 페이지 URL이 포함되고 비공개 페이지는 제외된다.
- [ ] `/documents/<id>/<filename>`: 문서 다운로드(`wagtaildocs_urls`).
- [ ] 이미지 렌디션(`{% image %}`로 생성한 리사이즈본)과 `/media/` 서빙.
- [ ] 리다이렉트(`wagtail.contrib.redirects`)에 등록한 경로가 새 URL로 이동한다.
- [ ] 정적 파일(CSS, JS, 이미지, favicon)이 로드된다.
- [ ] 다국어(`wagtail.locales`, `simple_translation`) 설정은 현재 단일 로케일 동작을 유지한다.

## B. 외부 연동 API (`/api/v2/`, Wagtail API v2)

세 엔드포인트(`pages`, `images`, `documents`)가 등록되어 있다. 각각 목록과 상세 둘 다 고정한다.

### B1. 페이지: `/api/v2/pages/`
- [ ] 목록 응답 구조: `meta.total_count`, `items[]`(각 항목에 `id`, `meta.type`, `meta.detail_url`, `meta.html_url`, `meta.slug`, `meta.first_published_at`, `title`).
- [ ] 기본적으로 라이브 페이지만 나오고, **전체 페이지 수가 그대로**다.
- [ ] `?type=blog.BlogPage`, `breads.BreadPage`, `locations.LocationPage`, `base.StandardPage` 등 앱 레이블 형식 필터.
- [ ] `?fields=…`로 모델별 추가 필드 지정(예: `introduction`, `body`, `date_published`, `tags`). StreamField `body`의 JSON 구조(블록 type과 value)가 그대로다.
- [ ] 쿼리: `limit`, `offset`, `order`, `search`, `child_of`, `descendant_of`, `slug`, `locale`.
- [ ] 상세: `/api/v2/pages/<id>/`
- [ ] 없는 ID는 404, 잘못된 필드나 필터는 400.
- [ ] `/api/v2/pages/find/?html_path=…` 경로 찾기.

### B2. 이미지: `/api/v2/images/`
- [ ] 목록과 상세 구조: `id`, `meta.type`, `meta.detail_url`, `meta.tags`, `title`, `width`, `height`, `meta.download_url`.
- [ ] **이미지 총 개수가 그대로**다.
- [ ] 이미지 렌디션 URL이 유효하다(Pillow와 함께 바뀌는 부분).

### B3. 문서: `/api/v2/documents/`
- [ ] 목록과 상세 구조: `id`, `meta.type`, `meta.detail_url`, `meta.download_url`, `title`.
- [ ] 문서 총 개수가 그대로다.

### B4. API 공통
- [ ] 응답이 JSON이고 Content-Type이 유지된다.
- [ ] 인증 없이 읽기 전용으로 접근 가능한 현재 정책이 유지된다.
- [ ] 응답에 들어가는 URL 형식(호스트, 경로)이 그대로다.
- [ ] 비교 기준: 새 Wagtail에서 **필드가 추가된 것은 허용**하되, 기존 필드가 사라지거나 값·타입이 바뀌지 않았는지 본다.

## C. 데이터 보존 확인
- [ ] 페이지 수(유형별: Home, Standard, Gallery, Form, Breads, Blog, Locations).
- [ ] 이미지 수와 문서 수.
- [ ] 스니펫 수(Country, BreadType, BreadIngredient, People, FooterText).
- [ ] 마이그레이션이 새 판에서 오류 없이 적용된다(DB 복사본으로 시험).
- [ ] 폼 제출 데이터, 검색 쿼리 통계, 리다이렉트 항목이 보존된다.

## D. 업그레이드에서 특히 깨지기 쉬운 지점

현재 코드를 보고 짚은 후보다. 앞의 항목 중 먼저 고정해 둘 곳을 고를 때 쓴다.

1. `wagtail.core.*` 임포트가 `wagtail.*`로 바뀌었다(코드 수정 사항, 화면 영향 없어야 함).
2. `StreamFieldPanel`, `ImageChooserPanel`, `SnippetChooserPanel`, `wagtail.admin.edit_handlers`는 제거되었다. 기능은 그대로여야 한다.
3. `modeladmin`은 새 판에서 별도 패키지로 빠졌다. 관리자 쪽이라 범위 밖이지만 설치 목록에 영향이 있다.
4. 블로그 태그 URL은 `get_tags`에서 문자열로 직접 조립한다. 라우팅이 바뀌어도 URL이 그대로여야 한다.
5. `tag_archive`에는 `@route`가 두 개 걸려 있다. 라우트 이름 충돌 처리가 바뀔 수 있다.
6. 모바일 메뉴와 검색 아이콘은 jQuery와 bootstrap.js에 기댄다.
7. `breadcrumbs` 태그는 컨텍스트의 `self`를 쓴다. `self`는 새 판에서 제거되어 `page`로 바꿔야 한다.
8. 페이지네이션 템플릿의 숫자 링크는 `?page={{ query_string|urlencode }}&amp;page=N` 형태다. 현재 동작을 고정할 때 이 링크 형식을 그대로 기록한다.
9. `debug_toolbar`가 `urls.py`에 무조건 임포트된다. 설치되지 않으면 서버가 뜨지 않는다.
10. `WAGTAILSEARCH_BACKENDS`는 DB 백엔드를 쓴다. 검색 결과 순서와 매칭 방식은 판에 따라 바뀔 수 있어, 순서 비교 방식을 신중히 정한다.

## 참고
- 위 항목은 코드에서 읽은 것이라, 실제 DB(`bakerydemodb`)에 어떤 페이지와 이미지가 있는지는 확인하지 않았다.
- 7번과 D의 제거된 API들은 Wagtail 5~8 변경 이력에 대한 지식에 근거한 것이라, 목표 판의 릴리스 노트로 확인이 필요하다.
