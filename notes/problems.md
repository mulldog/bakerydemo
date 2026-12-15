# 문제 기록 (초안) — Wagtail 2.16.3 → 8.1 · Django 4.0 → 6 · Python 3.10 → 3.12

`notes/gap.md`의 차이 분석을 문제 단위로 묶었다. 어떤 문제를 올릴지는 아래 선택표에서 고른다.

- 입력: `notes/request.md`(유지할 기능 8개), `notes/keep.md`(체크리스트), `notes/gap.md`(차이 분석 37줄).
- **문제로 올린 기준**: 올리기를 막는 줄, 또는 `keep.md`·`request.md`의 기능을 깨뜨릴 수 있는 줄. 이 둘에 해당하지 않는 줄은 맨 아래 「올리지 않은 줄」에 이유와 함께 모았다.
- 한 문제에 `gap.md`의 줄이 둘 이상 들어가기도 한다(같이 풀어야 같이 확인되는 줄). `gap.md` 37줄은 모두 아래 문제 19개 또는 「올리지 않은 줄」 10개 중 한 곳에 있다.
- 「추측」은 `gap.md`에서 그대로 가져온 표시로, 직접 확인하지 못했다는 뜻이다.
- 이 파일은 초안이다. 코드, 설정, 의존성은 고치지 않았다.
- 명령은 저장소 루트(`bakerydemo`)에서 PowerShell로 친다. 목표 환경은 `.venv`다(`CLAUDE.md`의 앱 Python). 지금 `.venv`는 2022 판이라 올리기 전에는 옛 판이 나오고, 올린 뒤에 목표 판이 나온다. Python 버전은 패키지 설치로 바뀌지 않으므로 3.12로 올리려면 `.venv`를 3.12로 다시 만들어야 한다. 옛 환경은 `setup/lock-2022.txt`로 다시 만들 수 있다.

## 선택표

| 선택 | ID | 문제 | 구분 | 걸리는 기능 | 얽힘 |
|---|---|---|---|---|---|
| [ ] | P-01 | Python·Django 판과 `requirements` 핀이 목표를 금지한다 | 막음 | 전부 | 묶음 1 |
| [ ] | P-02 | 패키지 의존성이 서로 묶여 한꺼번에만 올라간다 | 막음 | 전부 | 묶음 1 |
| [ ] | P-03 | `wagtailfontawesome`가 8.1에서 못 돌고 템플릿이 그 태그를 쓴다 | 막음 | 전부(모든 화면, 메뉴·푸터) | 묶음 1·2 |
| [ ] | P-04 | `django-debug-toolbar` 핀과 무조건 임포트 | 막음 | 전부 | 묶음 1·2 |
| [ ] | P-05 | `django-dotenv`가 3.12·Django 6에서 도는지 모른다 | 위험(추측) | 전부 | 묶음 1·2 |
| [ ] | P-06 | 8.1의 새 의존과 extra가 설치되는지 모른다 | 위험(추측) | 전부 | 묶음 1 |
| [ ] | P-07 | 삭제된 `wagtail.core.*` 임포트(마이그레이션 포함) | 막음 | 전부 | 묶음 2·3 |
| [ ] | P-08 | 삭제된 패널·`edit_handlers` 임포트 | 막음 | 전부 | 묶음 2 |
| [ ] | P-09 | 삭제된 `wagtail.contrib.modeladmin` | 막음 | 전부 | 묶음 2 |
| [ ] | P-10 | `Query` 임포트 위치 | 막음(조건부) | 검색 | 묶음 2·4 |
| [ ] | P-11 | 본문(StreamField) 정의와 저장된 본문 데이터 | 위험 | 홈·블로그·빵·매장·문의, API | 묶음 3 |
| [ ] | P-12 | 검색 동작·설정과 색인·검색어 데이터 | 위험 | 검색 | 묶음 4 |
| [ ] | P-13 | 문의 폼과 저장된 제출 데이터 | 위험 | 문의 | 묶음 3 |
| [ ] | P-14 | 페이지 컨텍스트(`get_context`, 태그 화면) | 위험(낮음·추측) | 블로그(순서·태그), 빵, 매장 | — |
| [ ] | P-15 | 외부 연동 API 응답이 달라질 수 있다 | 위험 | 외부 연동 API | P-02·P-11과 겹침 |
| [ ] | P-16 | 영업 상태 문구가 현재 시각에 따라 바뀐다 | 위험(검증) | 매장(영업 상태 문구) | — |
| [ ] | P-17 | 이미지 렌디션이 Pillow·Willow 교체로 달라질 수 있다 | 위험(추측) | 이미지가 있는 모든 화면, 데이터(이미지) | P-02와 겹침 |
| [ ] | P-18 | DB 마이그레이션을 한 번에 점프해도 되는지 모른다 | 위험(추측) | 데이터 | 묶음 3 |
| [ ] | P-19 | DB 기준점이 git 밖에 있다 | 위험 | 데이터 | P-18의 전제 |

## 함께 풀어야 하는 묶음

- **묶음 1 — 설치**: P-01, P-02, P-03, P-04, P-05, P-06. 2.16.3이 거는 상한과 8.1이 거는 하한이 서로 반대 방향이라 한 환경에 한꺼번에 설치돼야 확인된다. P-01만 풀고 P-02를 남기면 목표 판이 `.venv`에 설치되지 않는다.
- **묶음 2 — 서버 시작**: P-03, P-04, P-05, P-07, P-08, P-09, P-10. 하나라도 남으면 서버가 안 떠서, 뒤의 동작 문제(P-11~P-17)는 하나도 확인할 수 없다. 이 묶음이 모두 풀려야 `manage.py check`가 통과한다.
- **묶음 3 — 마이그레이션과 데이터 변환**: P-07, P-11, P-13, P-18. 과거 마이그레이션이 `wagtail.core`를 가져오므로 P-07이 풀려야 `migrate`가 시작되고, 그 결과로 본문(P-11)과 폼 제출(P-13)이 변환된다.
- **묶음 4 — 검색**: P-10, P-12. 검색 뷰가 임포트되는지(P-10)와 검색이 같은 결과를 내는지(P-12)를 같이 봐야 한다.
- **순서 제약**: P-19(기준점)는 어떤 마이그레이션보다 먼저 한다. P-19 없이 P-18을 시도하면 되돌릴 수 없다.

---

## 문제

### P-01. Python·Django 판과 `requirements` 핀이 목표를 금지한다
- **구분**: 막음 · 패키지 · 묶음 1
- **걸리는 기능**: 전부
- **근거** (`gap.md` 패키지 3줄)
  - `.venv`의 Python은 3.10.22인데, Wagtail 8.1.1은 `Python >=3.11`, Django 6.0은 `3.12~3.14`다.
  - Wagtail 8.1.1은 `Django>=5.2`를 요구한다(문서 표는 5.2·6.0·6.1). 설치된 Django는 4.0.10이다.
  - `requirements/base.txt`가 `Django>=4.0,<4.1`, `wagtail>=2.16,<2.17`, `django-debug-toolbar>=3.2,<4`, `wagtailfontawesome>=1.1.3,<1.2`로 목표 판을 직접 금지한다.
- **완료 상태**
  - `.venv`의 Python이 3.12.x이고, 설치된 Django가 6.0 또는 6.1, Wagtail이 8.1.x다.
  - `requirements/base.txt`에 목표 판을 막는 핀이 남아 있지 않다.
- **직접 해 볼 확인**
  - `.\.venv\Scripts\python.exe --version` → `Python 3.12.x`
  - `py -3.13 ..\setup\kituv.py pip list -p .venv` → `django`, `wagtail` 줄이 목표 판
  - `Select-String -Path requirements\base.txt -Pattern "<4\.1|<2\.17"` → 출력 없음
- **얽힘**: 묶음 1. P-02와 같이 풀어야 한다.

### P-02. 패키지 의존성이 서로 묶여 한꺼번에만 올라간다
- **구분**: 막음 · 패키지 · 묶음 1
- **걸리는 기능**: 전부
- **근거** (`gap.md` 패키지 「묶임」 줄, 「Pillow」 줄)
  - 설치된 판과 8.1.1 요구, 2.16.3 상한이 모두 어긋난다. 표기는 `설치된 판 → 8.1 요구 / 2.16.3 상한`이다.
    - django-modelcluster 5.3 → `>=6.5,<7` / `<6`
    - django-taggit 2.1.0 → `>=5,<7` / `<3`
    - djangorestframework 3.15.1 → `>=3.18,<4`
    - django-filter 21.1 → `>=23.3` / `<22`
    - draftjs-exporter 2.1.7 → `>=7.3,<8` / `<3`
    - beautifulsoup4 4.9.3 → `>=4.13.3,<5` / `<4.10`
    - Willow 1.4.1 → `>=1.11,<2` / `<1.5`
    - django-treebeard 4.7.1 → `>=4.8,<6`
    - Pillow 9.5.0 → `>=9.1.0` / `<10`
  - Pillow 9.5.0에 3.12용 설치 파일이 없다는 것은 슬라이드를 인용한 것이고 직접 확인하지 않았다(「추측」).
- **완료 상태**
  - 목표 환경 전체가 한 번의 설치로 만들어지고 `pip check`가 통과한다.
  - 위 9개 패키지가 모두 8.1이 요구하는 범위 안에 있다.
- **직접 해 볼 확인**
  - `py -3.13 ..\setup\kituv.py pip check -p .venv` → `All installed packages are compatible`
  - `py -3.13 ..\setup\kituv.py pip list -p .venv`에서 위 9개 판을 8.1 범위와 대조한다.
- **얽힘**: 묶음 1. P-17(Pillow 교체)과 겹친다.

### P-03. `wagtailfontawesome`가 8.1에서 못 돌고 템플릿이 그 태그를 쓴다
- **구분**: 막음 · 패키지+템플릿 · 묶음 1·2
- **걸리는 기능**: 전부(모든 화면). 메뉴(`request.md` 메뉴), 푸터·브레드크럼 아이콘(`keep.md` A1)
- **근거** (`gap.md` 패키지 「wagtailfontawesome」·「pkg_resources」, 템플릿 「fontawesome」 3줄)
  - 최신 1.2.1도 `wagtail_hooks.py`가 `from wagtail.core import hooks`와 `pkg_resources`를, `blocks.py`가 `wagtail.core.blocks`를 가져온다. 8.1에는 `wagtail/core/`가 없다(8.1 직접 확인). 시작할 때 터질 가능성이 크다(Wagtail이 훅 모듈을 자동으로 가져오는 동작은 「추측」).
  - `pkg_resources`는 설치된 debug_toolbar 3.8.1과 wagtailfontawesome 1.1.4도 가져온다. `lock-2022.txt`가 `setuptools==81.0.0`을 따로 고정한 이유도 이것으로 보인다. 3.12 새 venv에는 setuptools가 기본으로 없어서 `ModuleNotFoundError`가 날 수 있다(「추측」).
  - `templates/includes/head.html:30-31`이 `{% load wagtailfontawesome %}`와 `{% fontawesome_css %}`를 쓴다. 패키지가 없거나 안 돌면 모든 화면에서 `TemplateSyntaxError`가 난다. 아이콘(`fa fa-*`)은 `footer.html:9-27`, `breadcrumbs.html:11`에서 쓴다.
- **완료 상태**
  - 서버가 `wagtailfontawesome`의 문제 없이 뜨고, 모든 화면이 오류 없이 렌더링된다.
  - 푸터와 브레드크럼의 아이콘이 원본과 같이 보인다(아이콘 공급 방식은 고르는 사람이 정한다).
  - 목표 환경이 `pkg_resources`(setuptools)에 기대지 않거나, 기대는 이유가 정해져 있다.
- **직접 해 볼 확인**
  - `.\.venv\Scripts\python.exe manage.py check` → 오류 없음
  - `.\.venv\Scripts\python.exe manage.py runserver 8040` 후 `/`, 빵 상세, 블로그 상세를 열어 500이 없는지 본다.
  - 푸터의 GitHub·Twitter·링크 아이콘과 브레드크럼의 홈 아이콘이 네모 글자로 깨지지 않았는지 눈으로 본다.
  - 좁은 창(폭 약 400px)에서 ☰ 단추를 눌러 메뉴가 열리는지 본다(이 확인은 P-03 이후 처음 가능하다).
  - `.\.venv\Scripts\python.exe -c "import pkg_resources"` → 목표 환경에서 실패하는지 확인한다. 실패하면서 서버가 뜬다면 `pkg_resources` 의존이 남지 않은 것이다.
- **얽힘**: 묶음 1(설치 판)과 묶음 2(서버 시작). 이 패키지를 대체하거나 빼면 P-03 한 곳으로 `settings`의 INSTALLED_APPS, `head.html`, 푸터 아이콘이 함께 바뀐다.

### P-04. `django-debug-toolbar` 핀과 무조건 임포트
- **구분**: 막음 · 패키지+코드 · 묶음 1·2
- **걸리는 기능**: 전부
- **근거** (`gap.md` 패키지 「debug-toolbar」 줄)
  - `<4`로 묶여 있으면 Django 6을 못 올린다. Django 6.0 지원은 6.2.0부터이고, 최신 9.0.0은 `django>=5.2`다.
  - `urls.py:5,18`이 `import debug_toolbar`와 `debug_toolbar.urls`를 `DEBUG` 여부와 관계없이 쓰고, `settings/base.py`의 INSTALLED_APPS와 MIDDLEWARE 첫 줄도 이 패키지를 무조건 쓴다. 9.0.0에도 `debug_toolbar/urls.py`는 있다(9.0.0 직접 확인).
- **완료 상태**
  - 설치된 `django-debug-toolbar`가 Django 6.0 지원 판이다.
  - 서버가 시작되고 모든 URL이 응답한다(툴바가 보이는지는 완료 조건이 아니다).
- **직접 해 볼 확인**
  - `py -3.13 ..\setup\kituv.py pip list -p .venv`에서 `django-debug-toolbar` 판을 확인한다.
  - `.\.venv\Scripts\python.exe manage.py check`
  - `.\.venv\Scripts\python.exe manage.py runserver 8040` 후 `/__debug__/` 경로가 404/500이 아니라 정상 응답하는지 본다.
- **얽힘**: 묶음 1(핀)과 묶음 2(시작).

### P-05. `django-dotenv`가 3.12·Django 6에서 도는지 모른다
- **구분**: 위험(추측) · 패키지 · 묶음 1·2
- **걸리는 기능**: 전부(`manage.py`가 맨 처음 부른다)
- **근거** (`gap.md` 패키지 「dotenv」 줄)
  - 1.4.1은 분류자가 Python ≤3.4이고 Django 판 표기가 없다. 최신 1.4.2(2017)도 wheel이 없어 소스를 못 봤다.
  - `manage.py:5,10`이 `import dotenv`와 `dotenv.read_dotenv()`를 쓴다.
  - 3.12와 Django 6에서 도는지는 「추측」이다.
- **완료 상태**
  - 목표 환경에서 `manage.py`가 `dotenv` 때문에 실패하지 않는다. 또는 `dotenv` 사용을 대체한 방식이 정해져 있다.
- **직접 해 볼 확인**
  - `.\.venv\Scripts\python.exe -c "import dotenv; print(dotenv.read_dotenv)"` → 오류 없음
  - `.\.venv\Scripts\python.exe manage.py check`
- **얽힘**: 묶음 1·2. 작아 보이지만 `manage.py` 첫 줄이라 실패하면 모든 명령이 막힌다.

### P-06. 8.1의 새 의존과 extra가 설치되는지 모른다
- **구분**: 위험(추측) · 패키지 · 묶음 1
- **걸리는 기능**: 전부
- **근거** (`gap.md` 패키지 「새 의존」 줄, 「Pillow」 줄의 heif 부분)
  - 8.1이 새로 요구한다: django-permissionedforms, django-ninja, pydantic, laces, django-tasks, modelsearch, swapper.
  - 이 가운데 modelsearch는 INSTALLED_APPS에 넣지 않아도 된다(8.1 직접 확인). 나머지가 설정 변경을 요구하는지는 「추측」이다.
  - `Willow[heif]` extra가 Windows에서 설치되는지는 「추측」이다.
- **완료 상태**
  - 목표 환경이 새 의존을 포함해 설치되고, `manage.py check`와 `migrate`가 이들 때문에 실패하지 않는다.
- **직접 해 볼 확인**
  - `py -3.13 ..\setup\kituv.py pip check -p .venv`
  - `.\.venv\Scripts\python.exe manage.py check`
  - `py -3.13 ..\setup\kituv.py pip list -p .venv`에서 위 7개 패키지와 `pillow-heif` 계열이 들어왔는지 본다.
- **얽힘**: 묶음 1.

### P-07. 삭제된 `wagtail.core.*` 임포트(마이그레이션 포함)
- **구분**: 막음 · 코드 · 묶음 2·3
- **걸리는 기능**: 전부
- **근거** (`gap.md` 코드 「wagtail.core」 줄)
  - 가져오는 곳: `base/models.py:16-17`, `blog/models.py:14-15`, `breads/models.py:10-11`, `locations/models.py:9,11`, `search/views.py:5`, `base/blocks.py:3`, `navigation_tags.py:3`, `load_initial_data.py:8`, `urls.py:9`(`wagtail.core.urls`), INSTALLED_APPS `'wagtail.core'`(`settings/base.py:60`).
  - 과거 마이그레이션 8개 파일도 `wagtail.core.fields`·`wagtail.core.blocks`를 가져와서 `migrate`가 임포트에서 실패한다.
  - 8.1에는 `wagtail/core/`가 없다(8.1 직접 확인). 문서의 대체 도구는 `wagtail updatemodulepaths`다.
- **완료 상태**
  - 저장소의 Python 코드와 마이그레이션 어디에도 `wagtail.core`가 남아 있지 않다.
  - `manage.py check`와 `manage.py migrate --plan`이 임포트 오류 없이 끝난다.
- **직접 해 볼 확인**
  - `git grep -n "wagtail\.core" -- "*.py"` → 출력 없음
  - `.\.venv\Scripts\python.exe manage.py check` → 오류 없음
  - `.\.venv\Scripts\python.exe manage.py migrate --plan` → 실행하지 않고 계획만 나온다(오류 없이).
- **얽힘**: 묶음 2(서버 시작). 묶음 3(마이그레이션)도 이 문제가 풀려야 시작된다.

### P-08. 삭제된 패널·`edit_handlers` 임포트
- **구분**: 막음 · 코드 · 묶음 2
- **걸리는 기능**: 전부
- **근거** (`gap.md` 코드 「패널」 줄)
  - `wagtail.admin.edit_handlers`를 가져온다(`base/models.py:8`, `blog:13`, `breads:7`, `locations:10`). `StreamFieldPanel`, `ImageChooserPanel`, `SnippetChooserPanel`, `wagtail.snippets.edit_handlers`(`blog:18`)도 쓴다.
  - 8.1에는 `wagtail/admin/edit_handlers`와 `wagtail/snippets/edit_handlers`가 없고, `wagtail/images/edit_handlers.py`에는 `ImageChooserPanel`이 없다(8.1 직접 확인).
  - `FieldPanel`, `MultiFieldPanel`, `InlinePanel`, `FieldRowPanel`, `PageChooserPanel`은 `wagtail.admin.panels`에 있다(8.1 직접 확인).
- **완료 상태**
  - 모델 파일 어디에도 삭제된 패널 클래스와 모듈 경로가 없고, 앱이 임포트된다.
  - 관리자의 페이지 편집 화면이 같은 필드를 보여 준다(관리자는 범위 밖이지만 임포트가 이 모델들을 거친다).
- **직접 해 볼 확인**
  - `git grep -n -E "edit_handlers|StreamFieldPanel|ImageChooserPanel|SnippetChooserPanel" -- "*.py"` → 출력 없음
  - `.\.venv\Scripts\python.exe manage.py check`
- **얽힘**: 묶음 2. P-07과 같은 파일을 건드린다.

### P-09. 삭제된 `wagtail.contrib.modeladmin`
- **구분**: 막음 · 코드 · 묶음 2
- **걸리는 기능**: 전부(서버 시작)
- **근거** (`gap.md` 코드 「modeladmin」 줄)
  - `base/wagtail_hooks.py:1`이 가져오고 `settings/base.py:57`이 INSTALLED_APPS에 넣고 있다. 8.1에 이 디렉터리가 없다(8.1 직접 확인).
  - 대체는 별도 `wagtail-modeladmin` 패키지(8.1 호환은 「추측」) 또는 SnippetViewSet 다시 쓰기다.
- **완료 상태**
  - INSTALLED_APPS와 `wagtail_hooks.py`에 `modeladmin`이 없거나, 설치된 대체 패키지로 이름이 바뀌어 서버가 뜬다.
  - 빵 종류·원산지·재료·사람·푸터 텍스트를 관리하는 길이 남아 있다(어떤 방식이든 선택).
- **직접 해 볼 확인**
  - `git grep -n "modeladmin" -- "*.py"` → 의도한 대체 외에는 없음
  - `.\.venv\Scripts\python.exe manage.py check`
  - 관리자(`/admin/`)에 들어가 빵 종류·원산지·푸터 텍스트를 편집할 메뉴가 있는지 본다.
- **얽힘**: 묶음 2. 대체 방식을 고르면 P-01·P-02의 설치 목록이 바뀔 수 있다.

### P-10. `Query` 임포트 위치
- **구분**: 막음(조건부) · 코드 · 묶음 2·4
- **걸리는 기능**: 검색(`keep.md` A10: 검색어 통계 기록)
- **근거** (`gap.md` 코드 「Query」 줄)
  - `search/views.py:6`이 `from wagtail.search.models import Query`를 쓴다.
  - 8.1에서 `Query` 클래스 정의는 `wagtail/contrib/search_promotions/models.py`에만 있다. `wagtail.search.models`가 다시 내보내는지는 확인하지 못했다(「추측」).
- **완료 상태**
  - `search/views.py`가 임포트되고 `/search/?q=…`가 응답한다.
  - 검색할 때마다 검색어가 `Query`에 기록되고 조회 수가 오른다.
- **직접 해 볼 확인**
  - `.\.venv\Scripts\python.exe -c "from wagtail.search.models import Query"` → 실패하면 이 줄이 막는 것이다.
  - 올린 뒤 `/search/?q=<아무 검색어>`를 두 번 열고, 관리자 또는 DB에서 해당 검색어의 히트 수가 늘었는지 본다.
- **얽힘**: 묶음 2(임포트)와 묶음 4(검색 동작, P-12).

### P-11. 본문(StreamField) 정의와 저장된 본문 데이터
- **구분**: 위험 · 코드+데이터 · 묶음 3
- **걸리는 기능**: 홈, 블로그, 빵, 매장, 문의 화면의 본문(`keep.md` A2~A9, A4), API `body`(`keep.md` B1), 데이터(`request.md`)
- **근거** (`gap.md` 코드 「StreamField」 줄, 데이터 「본문 JSON」 줄)
  - 정의 7곳이 `StreamField(BaseStreamBlock(), ...)`다(`base/models.py:124,174,306,350`, `blog:70`, `breads:101`, `locations:142`). 8.1은 `__init__(block_types, use_json_field=True, ...)`이고 `use_json_field`는 무시된다. 블록 인스턴스를 그대로 받는지는 「추측」이다.
  - 저장된 본문은 text JSON이다(`base_homepage.body`는 `[{"type": "paragraph_block", ...`로 시작, DB 직접 조회). 3.0이 TextField에서 JSONField로 바꾼다. 내부 링크와 임베드가 다 읽히는지는 「추측」이다.
- **완료 상태**
  - 7개 본문 필드의 모든 행이 변환 후에도 읽히고, 블록 5종(제목·문단·이미지·인용·임베드)이 원본과 같이 렌더링된다.
  - 페이지 수 31개, 이미지 수 37개가 그대로다.
- **직접 해 볼 확인**
  - 올리기 **전**: 홈, 블로그 글 1개, 빵 1개, 매장 1개의 본문 부분을 화면 저장 또는 HTML 저장으로 남겨 둔다.
  - 올린 뒤: 같은 페이지를 열어 문단·링크·이미지·인용이 같은지 비교한다.
  - API: `/api/v2/pages/?type=blog.BlogPage&fields=body`를 전후로 저장해 `body`의 `type`과 `value`를 비교한다.
- **얽힘**: 묶음 3. P-07(마이그레이션 임포트)과 P-18(점프)이 풀려야 변환이 일어난다. P-15(API)와 겹친다.

### P-12. 검색 동작·설정과 색인·검색어 데이터
- **구분**: 위험 · 코드+데이터 · 묶음 4
- **걸리는 기능**: 검색(`request.md` 검색, `keep.md` A10)
- **근거** (`gap.md` 코드 「검색 설정과 동작」 줄, 데이터 「검색 쪽 데이터」 줄)
  - `WAGTAILSEARCH_BACKENDS`의 `'INDEX': 'bakerydemo'`(`settings/base.py:181`)는 7.2에서 `INDEX_PREFIX`로 바뀌었다. 옛 키가 무시되는지 오류인지는 「추측」이다.
  - 뷰가 `BlogPage/BreadPage/LocationPage.objects.live().search()` 결과를 합치는 방식(`search/views.py:20-36`)에서 결과와 순서가 달라질 수 있다.
  - DB에 `wagtailsearch_indexentry` 72행과 FTS5 테이블이 있고, 8.1 `wagtailsearch` 마이그레이션은 `0008`(Query 모델 제거)부터 `0010`까지 있다. 색인은 올린 뒤 `update_index`로 다시 만들어야 할 가능성이 높다(「추측」). 검색어 3행과 일일 히트 3행이 `search_promotions`로 이어지는지도 「추측」이다.
- **완료 상태**
  - 올리기 전에 정한 검색어들이 같은 결과 집합(블로그 글·빵·매장)을 낸다. 순서가 달라지면 그 차이가 기록돼 있다.
  - 검색어 3행과 일일 히트 3행이 보존된다.
- **직접 해 볼 확인**
  - 올리기 **전**: 검색어 3~4개(빵 이름, 매장 이름, 블로그 단어, 결과 없는 단어)로 `/search/?q=…`를 열어 결과 제목 목록을 저장한다.
  - 올린 뒤 `update_index`를 실행하고 같은 검색어의 결과 목록을 비교한다.
  - DB 행 수: `py -3.13 -I -c "import sqlite3;c=sqlite3.connect('file:bakerydemodb?mode=ro',uri=True);print(c.execute('select count(*) from wagtailsearch_query').fetchone())"` 형태로 전후를 비교한다(올린 뒤에는 8.1에서 테이블 이름이 바뀔 수 있다).
- **얽힘**: 묶음 4. P-10이 풀려야 확인할 수 있다.

### P-13. 문의 폼과 저장된 제출 데이터
- **구분**: 위험 · 코드+데이터 · 묶음 3
- **걸리는 기능**: 문의(`request.md` 문의, `keep.md` A9)
- **근거** (`gap.md` 코드 「문의 폼」 줄)
  - `FormPage(AbstractEmailForm)`(`base/models.py:342`)이 문제다. 3.0에서 `form_data`가 JSONField가 됐고(8.1 마이그레이션 `0005_alter_formsubmission_form_data`가 있음, 직접 확인), 8.0에서 `submissions_list_view_class`가 바뀌었다(이 코드는 안 씀).
  - DB에 제출 1건이 있다.
  - 감사 화면과 메일 발송이 그대로인지는 「추측」이다.
- **완료 상태**
  - 문의를 보내면 감사 화면이 뜨고, 필수 값을 비우면 오류와 함께 폼이 다시 나온다.
  - 개발 설정(`EMAIL_BACKEND`는 console)에서 메일 본문이 콘솔에 출력된다.
  - 기존 제출 1건이 보존되고 읽힌다.
- **직접 해 볼 확인**
  - 올린 뒤 문의 페이지에서 정상 제출과 필수 항목 비움을 한 번씩 해 본다. `runserver` 콘솔에 메일이 찍히는지 본다.
  - `py -3.13 -I -c "import sqlite3;c=sqlite3.connect('file:bakerydemodb?mode=ro',uri=True);print(c.execute('select count(*) from wagtailforms_formsubmission').fetchone())"` → 올리기 전 1(올린 뒤 제출을 새로 보냈다면 그만큼 는다).
- **얽힘**: 묶음 3(마이그레이션).

### P-14. 페이지 컨텍스트(`get_context`, 태그 화면)
- **구분**: 위험(낮음·추측) · 코드+템플릿
- **걸리는 기능**: 블로그(글 목록 순서, 태그 필터), 빵, 매장 목록(`request.md` 블로그·빵·매장, `keep.md` A5~A7)
- **근거** (`gap.md` 코드 「get_context」 줄, 템플릿 「tag_archive」 줄)
  - `get_context(self, request)`를 오버라이드한 곳이 있다(`blog/models.py`, `breads`, `locations`). 8.1의 `Page.get_context`는 `(self, request, *args, **kwargs)`이고 `RoutablePageMixin.serve`가 `get_context(request, *args, **kwargs)`로 부른다(8.1 직접 확인). 추가 인자가 오면 `TypeError`가 날 수 있다. 현재 경로는 인자가 비어 있어 위험은 낮다고 본다(「추측」).
  - `tag_archive`는 `render(request, 'blog/blog_index_page.html', {tag, posts})`로 `page`와 `self` 없이 그린다. 지금도 이 화면은 메뉴 active 표시가 비는 상태다. 8.1에서 같은 결과인지는 「추측」이다.
- **완료 상태**
  - 블로그 목록이 `date_published` 내림차순이고, 태그를 누르면 그 태그의 글만 남는다. 없는 태그는 안내 메시지와 함께 목록으로 돌아간다.
  - 빵 목록(12개씩)과 매장 목록(제목순)이 같은 순서·같은 개수다.
- **직접 해 볼 확인**
  - 올리기 **전**: 블로그 목록의 글 제목을 위에서 아래로 적어 둔다. 태그 하나를 눌러 남는 글을 적어 둔다.
  - 올린 뒤 같은 화면을 열어 순서와 남는 글을 대조한다.
  - `/<블로그 경로>/tags/없는태그/`를 열어 목록으로 리다이렉트되는지 본다. 빵 목록 `?page=2`도 연다.
- **얽힘**: 없음.

### P-15. 외부 연동 API 응답이 달라질 수 있다
- **구분**: 위험 · 코드 · P-02·P-11과 겹침
- **걸리는 기능**: 외부 연동 API(`request.md`: `/api/v2/pages/` 응답의 항목 이름과 값, `keep.md` B1~B4)
- **근거** (`gap.md` 코드 「외부 API」 줄)
  - `PagesAPIViewSet`·`ImagesAPIViewSet`·`DocumentsAPIViewSet`(`api.py:1-4`)은 8.1에서 v2가 유지된다(8.2부터 경고, 9.0 제거 예정, 문서). images/documents api v2 파일은 8.1에 있다(8.1 직접 확인).
  - 알려진 변경: DRF 3.15.1→3.18, 5.0에서 `download_url` 직렬화 변경, 7.2에서 리치텍스트 HTML 직렬화 추가.
  - 항목과 값이 그대로인지는 실제 응답 비교 전에는 「추측」이다.
- **완료 상태**
  - 올리기 전에 저장한 `/api/v2/pages/` 응답과 올린 뒤 응답을 비교했을 때, 기존 항목의 이름과 값이 같다. 새로 늘어난 항목은 허용하고 목록으로 남긴다(`keep.md` B4).
  - `total_count`가 같다.
- **직접 해 볼 확인**
  - 올리기 **전**(서버 실행 중): `curl.exe -s "http://localhost:8040/api/v2/pages/?limit=100" -o pages.before.json`, 같은 방식으로 `images`, `documents`, `?type=blog.BlogPage&fields=*`를 저장한다.
  - 올린 뒤 같은 URL을 `*.after.json`으로 저장하고, 두 JSON의 키 이름과 값을 비교한다(비교 도구는 고르는 사람이 정한다).
  - 없는 ID는 404, 잘못된 필드는 400인지도 한 번씩 본다.
- **얽힘**: P-02(DRF 판), P-11(`body` JSON), P-17(이미지 URL)과 같은 결과를 본다.

### P-16. 영업 상태 문구가 현재 시각에 따라 바뀐다
- **구분**: 위험(검증) · 코드
- **걸리는 기능**: 매장(`request.md` 매장: 영업시간과 영업 상태 문구, `keep.md` A7)
- **근거** (`gap.md` 코드 「is_open」 줄)
  - `LocationPage.is_open()`(`locations/models.py`)이 `datetime.now()`를 쓴다. 올리기 전후의 문구를 비교하려면 같은 시각이어야 한다.
  - 저장소에는 테스트 파일이 하나도 없다(`git ls-files`에 test 파일 없음).
- **완료 상태**
  - 같은 요일·시각을 가정했을 때 올리기 전과 올린 뒤의 영업 상태 문구가 같다는 것을 확인할 수 있다(시간을 고정하는 방법은 고르는 사람이 정한다).
  - 영업시간 표(요일, 시작·종료, 휴무)가 원본과 같다.
- **직접 해 볼 확인**
  - 올리기 **전**: 매장 상세 한 곳의 영업시간 표와 영업 상태 문구, 그리고 그때의 요일·시각(UTC)을 기록한다.
  - 올린 뒤 같은 시간대에 같은 화면을 열어 대조한다. 시간이 다르면 `HH:MM` 경계(여는 시각 직전·직후)에서 한 번 더 본다.
- **얽힘**: 없음. 다만 이 항목이 풀려야 매장 화면의 전후 비교가 의미를 가진다.

### P-17. 이미지 렌디션이 Pillow·Willow 교체로 달라질 수 있다
- **구분**: 위험(추측) · 템플릿+패키지
- **걸리는 기능**: 이미지가 있는 모든 화면(홈·빵·블로그·매장), 데이터(이미지 37개, `request.md` 데이터)
- **근거** (`gap.md` 템플릿 「렌디션」 줄)
  - `{% image ... fill-1920x600 %}` 같은 지정에서 바뀐 점은 문서에서 못 찾았다. Pillow와 Willow 교체로 렌디션 파일 바이트와 이름이 달라질 수 있다(「추측」).
  - 렌디션 16개가 DB에 있다.
- **완료 상태**
  - 이미지 원본 37개가 그대로이고, 화면의 이미지가 같은 위치·같은 크기(가로·세로)로 나온다. 파일 바이트는 같을 필요가 없다.
  - `/api/v2/images/`의 `total_count`가 37이다.
- **직접 해 볼 확인**
  - 올리기 **전**: 홈의 히어로 이미지와 빵 목록 이미지의 표시 크기를 적어 둔다(브라우저 개발자 도구).
  - 올린 뒤 같은 화면에서 크기와 깨진 이미지가 없는지 본다.
  - `py -3.13 -I -c "import sqlite3;c=sqlite3.connect('file:bakerydemodb?mode=ro',uri=True);print(c.execute('select count(*) from wagtailimages_image').fetchone())"` → 37
- **얽힘**: P-02(Pillow 판)와 겹친다. P-15의 이미지 URL과도 같이 본다.

### P-18. DB 마이그레이션을 한 번에 점프해도 되는지 모른다
- **구분**: 위험(추측) · 데이터 · 묶음 3
- **걸리는 기능**: 데이터 전부(`request.md` 데이터: 페이지와 이미지)
- **근거** (`gap.md` 데이터 「마이그레이션 경로」 줄)
  - DB가 `wagtailcore 0066`, `wagtailimages 0023`, `wagtailsearch 0006`, `wagtailforms 0004`에서 멈춰 있다(DB 직접 조회). 8.1 `wagtailcore`는 0066부터 0098까지 이어진다(8.1 직접 확인).
  - 공식 문서는 "한 번에 한 feature release씩" 올리라고 권한다. 이것은 "한 번에 올린다"는 방침과 부딪친다. 한 번에 점프한 `migrate`가 성공하는지는 「추측」이다.
  - 막히면 판을 나눠 올리는 것이 `AGENTS.md` 3단계의 대비책이다.
- **완료 상태**
  - 복사본 DB에서 `migrate`가 오류 없이 끝나고, 페이지 31, 이미지 37, 렌디션 16, 폼 제출 1, 사람 4, 푸터 1, 로케일 1이 그대로다. 페이지 유형별 수(블로그 글 6, 빵 11, 매장 6, 인덱스 3, 홈·일반·갤러리·문의 각 1, 루트 1)도 그대로다.
  - 실패하면 어디서 실패했는지 기록하고 판을 나눠 올릴지 정해져 있다.
- **직접 해 볼 확인**
  - 복사본 DB로만 실행한다(P-19 먼저). `.\.venv\Scripts\python.exe manage.py migrate --plan`으로 계획을 보고, `migrate`를 돌린 뒤 `showmigrations`가 모두 적용으로 나오는지 본다.
  - 페이지 수: `py -3.13 -I -c "import sqlite3;c=sqlite3.connect('file:<복사본 경로>?mode=ro',uri=True);print(c.execute('select count(*) from wagtailcore_page').fetchone())"` → 31
  - 3.12 환경의 SQLite 버전(Django 6.0은 3.31.0 이상 요구): `.\.venv\Scripts\python.exe -c "import sqlite3;print(sqlite3.sqlite_version)"`
- **얽힘**: 묶음 3. P-07이 풀려야 시작하고, P-11·P-13·P-12의 데이터 변환이 이 한 번의 `migrate`에서 같이 일어난다. P-19가 전제다.

### P-19. DB 기준점이 git 밖에 있다
- **구분**: 위험 · 데이터 · P-18의 전제
- **걸리는 기능**: 데이터(`request.md` 데이터), 완료 조건 「기준점과 올린 결과가 커밋되어 있다」(`AGENTS.md`)
- **근거** (`gap.md` 데이터 「git 무시」 줄)
  - `bakerydemodb`는 `.gitignore`가 무시한다(직접 확인). 이름이 `bakerydemodb`인 파일만 무시되므로, 다른 이름으로 복사한 파일은 git이 무시하지 않는다.
  - `fixtures/bakerydemo.json`은 2.16 스키마 덤프라서, 8.1 스키마에 `load_initial_data`로 다시 넣을 수 있는지는 「추측」이다. 즉 DB가 망가지면 fixture로 되살린다는 대비책이 확실하지 않다.
- **완료 상태**
  - 올리기 전 DB의 복사본이 있고, 그 복사본이 원본과 같은 수치(페이지 31 등)임이 확인돼 있다. 복사본을 어디에 두는지(저장소 안·밖, 커밋 여부)가 정해져 있다.
  - 테스트 커밋이 마이그레이션보다 먼저 만들어져 있다.
- **직접 해 볼 확인**
  - `Copy-Item bakerydemodb <복사본 경로>` 후 두 파일의 해시가 같은지: `Get-FileHash bakerydemodb, <복사본 경로>`
  - 복사본의 `wagtailcore_page` 행 수가 31인지(P-18의 조회 명령 사용).
  - `git status`에 복사본이 의도대로 나오는지(무시되는지, 추적 대상인지)를 본다.
- **얽힘**: P-18보다 먼저 한다.

---

## 올리지 않은 줄 (`gap.md`의 10줄)

| 분류 | `gap.md` 줄 | 올리지 않은 이유 |
|---|---|---|
| 패키지 | 운영 전용 `production.txt` 의존(psycopg2, whitenoise, django-redis, django-storages, elasticsearch5, boto3 등) | 개발 서버(dev)에는 영향이 없고 `request.md`의 유지 기능과 무관하다. 다만 루트 `requirements.txt`가 `-r requirements/production.txt`를 포함하므로, 목표 환경을 어느 파일 기준으로 설치할지 정할 때(P-01·P-02) 확인한다. |
| 패키지 | 환경 파일이 옛 Python을 고정(`Dockerfile`, `runtime.txt`) | 배포용 파일이라 유저 기능과 올리기 자체에는 영향이 없다. 배포를 올릴 때 따로 다룬다. |
| 코드 | 운영 설정 `STATICFILES_STORAGE`·`DEFAULT_FILE_STORAGE`·`USE_L10N` | 운영 전용이고, 남겨 두면 오류가 아니라 무시된다고 본다(「추측」). `request.md`의 기능과 무관하다. |
| 템플릿 | `self` 컨텍스트 변수 | 문제가 아니다. 8.1의 `Page.get_context`가 지금도 `"self": self`를 준다(8.1 직접 확인). `notes/keep.md` D-7의 반대 설명을 고치는 일이 남았다. |
| 프런트 | jQuery 1.12.4·bootstrap.js 3.3.7·html5shiv·respond (☰ 메뉴 포함) | `static/js/`의 저장소 파일이라 업그레이드가 직접 건드리지 않는다. 다만 `request.md`의 ☰ 동작은 올린 뒤 회귀 확인에 넣었다(P-03의 확인 방법). |
| 프런트 | 관리자 쪽 블록 아이콘(`icon='fa-...'`, 메뉴 `fa-suitcase`) | 유저 화면이 아니라 관리자 화면이다(범위 밖). 아이콘이 안 보일 수 있다는 위험은 「추측」으로 남는다. |
| 프런트 | 매장 지도의 Google Maps 호출 | 외부 서비스이고 업그레이드와 무관하다. |
| 데이터 | `wagtailcore_pagerevision` 0행 | 3.0·4.2의 리비전 이름 변경과 데이터 손실 주의가 이 DB에는 거의 해당하지 않는다(「추측」). 이 DB에서는 깨질 데이터가 없다. |
| 데이터 | 기준값(페이지 31, 이미지 37, 렌디션 16 등) | 문제가 아니라 완료 상태에 쓰는 기준 숫자다. P-11, P-13, P-17, P-18의 완료 상태에 인용했다. |
| 데이터 | SQLite 버전 | Django 6.0이 요구하는 3.31.0 이상을 시스템 Python 3.13의 3.50.4가 충족한다. 3.12 환경의 값은 P-18의 확인 방법에 넣었다(「추측」). |

## 한계

- 이 문서의 근거는 `gap.md`의 정적 분석이다. 설치하거나 서버를 띄워 본 적이 없다.
- 문서 인용 항목(「문서」)은 서브에이전트가 읽은 내용이고, Wagtail 7.3·7.4 노트와 v2 deprecation 타임라인은 읽지 못했다.
- 「직접 해 볼 확인」의 명령은 `CLAUDE.md`의 앱 Python(`.\.venv\Scripts\python.exe`)과 서버 포트(8040)를 쓴 예이고, 실행해 본 것이 아니다.
