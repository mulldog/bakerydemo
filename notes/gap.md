# 올리기를 막는 것과 깨질 위험 (Wagtail 2.16.3 → 8.1 · Django 4.0 → 6 · Python 3.10 → 3.12)

조사 일자: 2026-12-15. 코드, 설정, 의존성은 고치지도 설치하지도 않고 읽기만 했다.

## 확인 방법
- **설치된 판**: `py -3.12`가 이 PC에 없어서 `py -3.13 ..\setup\kituv.py pip list -p .venv`로 봤다(`kituv.py` 안내문은 3.12 이상이면 된다고 한다). `pip check`는 현재 38개가 서로 호환된다고 나왔다. 막히는 것은 설치된 판이 어긋나서가 아니라 목표 판의 요구가 달라서다.
- **「8.1 직접 확인」**: PyPI 메타데이터와 Wagtail 8.1.1 배포 파일(wheel)의 파일 목록·소스를 메모리에서 열어 확인했다. 설치하지 않았다.
- **「문서」**: 서브에이전트가 공식 문서(Upgrading Wagtail의 지원 표, Wagtail·Django 릴리스 노트)를 읽어 온 내용이다. 직접 다시 읽지는 않았다. Wagtail 7.3·7.4 노트와 v2 deprecation 타임라인은 읽지 못했다.
- **DB**: `bakerydemodb`를 읽기 전용으로 열어 조회했다.
- **「추측」**: 직접 확인하지 못한 것.
- **구분**: 「막음」은 올리기 자체나 서버 시작을 막는 것, 「위험」은 올린 뒤 기능이 깨질 수 있는 것.
- **「걸리는 기능」**은 `notes/keep.md`와 `notes/request.md`의 항목이다. 「전부」는 서버가 뜨지 않아 모든 화면이 막힌다는 뜻이다.

## 표

| 분류 | 구분 | 내용 | 근거 | 걸리는 기능 |
|---|---|---|---|---|
| 패키지 | 막음 | Python 3.10.22는 Wagtail 8.1.1의 `Python >=3.11`과 Django 6.0의 `3.12~3.14` 범위 밖이다. | `.venv` python 3.10.22를 실행해 확인. 8.1 직접 확인(`requires_python >=3.11`). 문서(Django 6.0 지원 표). | 전부 |
| 패키지 | 막음 | `requirements/base.txt`의 핀이 목표 판을 금지한다. `Django>=4.0,<4.1`, `wagtail>=2.16,<2.17`, `django-debug-toolbar>=3.2,<4`, `wagtailfontawesome>=1.1.3,<1.2`. | `requirements/base.txt`를 읽음. | 전부 |
| 패키지 | 막음 | Wagtail 8.1.1은 `Django>=5.2`를 요구한다(문서 표는 5.2·6.0·6.1). 설치된 Django는 4.0.10이다. | 8.1 직접 확인(PyPI `requires_dist`). 문서 호환 표. | 전부 |
| 패키지 | 막음(묶임) | 8.1이 요구하는 범위와 설치된 판이 모두 어긋나고, 2.16.3은 반대 방향 상한을 건다. 하나만 올릴 수 없다. 표기는 `설치된 판 → 8.1 요구 / 2.16.3 상한`이다.<br>· django-modelcluster 5.3 → `>=6.5,<7` / `<6`<br>· django-taggit 2.1.0 → `>=5,<7` / `<3`<br>· djangorestframework 3.15.1 → `>=3.18,<4`<br>· django-filter 21.1 → `>=23.3` / `<22`<br>· draftjs-exporter 2.1.7 → `>=7.3,<8` / `<3`<br>· beautifulsoup4 4.9.3 → `>=4.13.3,<5` / `<4.10`<br>· Willow 1.4.1 → `>=1.11,<2` / `<1.5`<br>· django-treebeard 4.7.1 → `>=4.8,<6`<br>· Pillow 9.5.0 → `>=9.1.0`(상한 없음) / `<10` | 두 판(2.16.3, 8.1.1)의 `requires_dist`를 비교. 설치된 판은 pip list 기준. | 전부 |
| 패키지 | 막음 | `wagtailfontawesome`는 최신 1.2.1도 8.1에서 못 돈다. `wagtail_hooks.py`가 `from wagtail.core import hooks`와 `pkg_resources`를 가져오고, `blocks.py`가 `wagtail.core.blocks`를 가져온다. 8.1에는 `wagtail/core/`가 없다. 시작할 때 터질 가능성이 크다(Wagtail이 훅 모듈을 자동으로 가져오는 동작은 「추측」). | 8.1 직접 확인(파일 목록). 최신 1.2.1 wheel 소스를 직접 읽음. | 전부 |
| 패키지 | 위험 | `pkg_resources` 의존이 두 곳에 있다. 설치된 debug_toolbar 3.8.1과 wagtailfontawesome 1.1.4다. `lock-2022.txt`가 `setuptools==81.0.0`을 따로 고정한 이유도 이것으로 보인다. 3.12 새 venv에는 setuptools가 기본으로 없어서 `ModuleNotFoundError`가 날 수 있다(「추측」). | `.venv` grep. `lock-2022.txt` 주석. | 전부 |
| 패키지 | 막음 | django-debug-toolbar를 `<4`로 묶어 두면 Django 6을 못 올린다. Django 6.0 지원은 6.2.0부터이고, 최신 9.0.0은 `django>=5.2`다. `urls.py:5,18`과 `settings/base.py`의 INSTALLED_APPS·MIDDLEWARE 첫 줄이 이 패키지를 무조건 쓴다. 9.0.0에도 `debug_toolbar/urls.py`는 있다. | 문서(changelog). 9.0.0 wheel 직접 확인. | 전부 |
| 패키지 | 위험 | django-dotenv 1.4.1은 분류자가 Python ≤3.4이고 Django 판 표기가 없다. 최신 1.4.2(2017)도 wheel이 없어 소스를 못 봤다. `manage.py`가 `dotenv.read_dotenv()`를 쓴다. 3.12와 Django 6에서 도는지는 「추측」이다. | PyPI JSON(서브에이전트). `manage.py:5,10`. | 전부 |
| 패키지 | 위험 | 8.1이 새 의존을 요구한다. django-permissionedforms, django-ninja, pydantic, laces, django-tasks, modelsearch, swapper. 이 가운데 modelsearch는 INSTALLED_APPS에 넣지 않아도 된다. 나머지가 설정 변경을 요구하는지는 「추측」이다. | 8.1 직접 확인(`wagtail/search/models.py` 주석, `requires_dist`). | 전부 |
| 패키지 | 위험 | Pillow 9.5.0에는 3.12용 설치 파일이 없다는 것은 슬라이드를 인용한 것이고 직접 확인하지 않았다(「추측」). 8.1은 Pillow 상한이 없어서 올릴 수는 있다. `Willow[heif]` extra가 Windows에서 설치되는지는 「추측」이다. | 슬라이드. 8.1 `requires_dist`. | 빵·매장·홈 이미지, API 이미지 |
| 패키지 | 위험(운영만) | `production.txt`의 `psycopg2>=2.7,<3`은 Django 6.0이 요구하는 `psycopg2 2.9.9+`와 맞지 않는다. 그 밖에 `whitenoise<5.1`(6.x가 Django 6.0 분류자), `django-redis==5.2.0`(7.0은 Django 5.2+ 요구), `django-storages<1.9`, `elasticsearch5` 백엔드(`settings/production.py:54`, 6.0에서 ES5·6 제거), `boto3==1.9.189`·`google-cloud-storage==1.20.0`·`botocore<1.13`이 위험하다. `dj-database-url`과 `django-cache-url`은 PyPI 조회가 막혀 확인하지 못했다(「추측」). | 문서(Django 6.0 databases 문서, 서브에이전트가 읽은 PyPI 분류자와 changelog). | 개발 서버(dev)에는 영향 없음 |
| 패키지 | 위험 | 환경 파일이 옛 Python을 고정한다. `Dockerfile`은 `python:3.9-slim`과 `python3.9 -m venv`, `runtime.txt`는 `python-3.10.2`다. | 직접 읽음. | 배포만 |
| 코드 | 막음 | 삭제된 `wagtail.core.*`를 가져오는 곳이 있다. `base/models.py:16-17`, `blog/models.py:14-15`, `breads/models.py:10-11`, `locations/models.py:9,11`, `search/views.py:5`, `base/blocks.py:3`, `navigation_tags.py:3`, `load_initial_data.py:8`, `urls.py:9`(`wagtail.core.urls`), INSTALLED_APPS `'wagtail.core'`(`base.py:60`). 과거 마이그레이션 8개 파일도 `wagtail.core.fields`와 `wagtail.core.blocks`를 가져와서 `migrate`가 임포트에서 실패한다. 문서의 대체 도구는 `wagtail updatemodulepaths`다. | 8.1 직접 확인(`wagtail/core/` 없음, `wagtail/urls.py` 있음). 마이그레이션 grep. 문서(3.0, 5.0 노트). | 전부 |
| 코드 | 막음 | 삭제된 패널과 모듈을 쓴다. `wagtail.admin.edit_handlers`(`base/models.py:8`, `blog:13`, `breads:7`, `locations:10`), `StreamFieldPanel`, `ImageChooserPanel`, `SnippetChooserPanel`, `wagtail.snippets.edit_handlers`(`blog:18`). 8.1에서 `FieldPanel`, `MultiFieldPanel`, `InlinePanel`, `FieldRowPanel`, `PageChooserPanel`은 `wagtail.admin.panels`에 있다. | 8.1 직접 확인(`edit_handlers` 없음, `images/edit_handlers.py`에는 `ImageChooserPanel` 없음, 패널 클래스 존재 여부). | 전부 |
| 코드 | 막음 | `wagtail.contrib.modeladmin`이 8.1에 없다. `base/wagtail_hooks.py:1`이 가져오고 `settings/base.py:57`이 INSTALLED_APPS에 넣고 있어서 서버가 못 뜬다. 대체는 별도 `wagtail-modeladmin` 패키지(8.1 호환은 「추측」) 또는 SnippetViewSet 다시 쓰기다. | 8.1 직접 확인(디렉터리 없음). 문서(6.0 노트). | 전부 |
| 코드 | 막음(조건부) | `search/views.py:6`의 `from wagtail.search.models import Query`가 문제다. 8.1에서 `Query` 클래스 정의는 `contrib/search_promotions/models.py`에만 있고, `wagtail.search.models`가 다시 내보내는지는 확인하지 못했다(「추측」). | 8.1 직접 확인(`class Query` 위치). 문서(5.0 노트). | 검색, 검색어 통계 |
| 코드 | 위험 | 검색 설정과 동작이 바뀐다. `WAGTAILSEARCH_BACKENDS`의 `'INDEX': 'bakerydemo'`(`base.py:181`)는 7.2에서 `INDEX_PREFIX`로 바뀌었고, 옛 키가 무시되는지 오류인지는 「추측」이다. `partial_match`는 6.0에서 제거됐다(이 코드는 안 씀). 뷰가 `BlogPage/BreadPage/LocationPage.objects.live().search()` 결과를 합치는 방식에서 결과와 순서가 달라질 수 있다. | 문서(5.0, 6.0, 7.2 노트). 코드 `search/views.py:20-36`. | 검색 |
| 코드 | 위험 | StreamField 7개(`base/models.py:124,174,306,350`, `blog:70`, `breads:101`, `locations:142`)가 `StreamField(BaseStreamBlock(), ...)`로 정의돼 있다. 8.1은 `__init__(block_types, use_json_field=True, ...)`이고 `use_json_field`는 무시된다. 블록 인스턴스를 그대로 받는지는 「추측」이다. | 8.1 직접 확인(`wagtail/fields.py`). | 홈, 블로그, 빵, 매장, 문의 본문, API `body` |
| 코드 | 위험 | 문의 폼 `FormPage(AbstractEmailForm)`(`base/models.py:342`)이 문제다. 3.0에서 `form_data`가 JSONField가 됐고, 8.0에서 `submissions_list_view_class`가 바뀌었다(이 코드는 안 씀). 감사 화면과 메일 발송이 그대로인지는 「추측」이다. | 8.1 직접 확인(forms 마이그레이션 `0005_alter_formsubmission_form_data`). 문서(3.0, 8.0 노트). | 문의 |
| 코드 | 위험 | `get_context(self, request)`를 오버라이드한 곳이 있다(`blog/models.py`, `breads`, `locations`). 8.1의 `Page.get_context`는 `(self, request, *args, **kwargs)`이고, `RoutablePageMixin.serve`가 `get_context(request, *args, **kwargs)`로 부른다. 추가 인자가 오면 `TypeError`가 날 수 있다. 현재 경로는 인자가 비어 있어 위험은 낮다고 본다(「추측」). | 8.1 직접 확인(`pages.py:1331`, `routable_page/models.py:62,212`). | 블로그, 빵, 매장 목록 |
| 코드 | 위험 | 외부 API에 이미 알려진 변경이 있다. `PagesAPIViewSet`·`ImagesAPIViewSet`·`DocumentsAPIViewSet`(`api.py:1-4`)은 8.1에서 v2 유지(8.2부터 경고, 9.0 제거 예정), DRF 3.15.1→3.18, 5.0에서 `download_url` 직렬화 변경, 7.2에서 리치텍스트 HTML 직렬화 추가. 항목과 값이 그대로인지는 실제 응답 비교 전에는 「추측」이다. | 문서(8.1, 5.0, 7.2 노트). 8.1 직접 확인(images/documents api v2 파일 존재). | 외부 연동 API |
| 코드 | 위험(운영만) | `STATICFILES_STORAGE`와 `DEFAULT_FILE_STORAGE`(`settings/production.py`)는 Django 5.1에서 제거돼 조용히 무시되고 `STORAGES`로 옮겨야 한다. `USE_L10N`(`base.py`)은 5.0에서 제거됐다. 남겨 두면 오류가 아니라 무시된다고 본다(「추측」). | 문서(Django 5.0, 5.1 노트). | 운영 정적 파일, 이미지 서빙 |
| 코드 | 위험 | `LocationPage.is_open()`(`locations/models.py`)이 `datetime.now()`를 쓴다. 영업 상태 문구가 현재 시각에 따라 바뀌므로 올리기 전후 비교에는 시간 고정이 필요하다. 저장소에는 테스트 파일이 하나도 없다. | 직접 읽음. `git ls-files`에 test 파일 없음. | 매장, 전체 회귀 확인 |
| 템플릿 | 막음 | `templates/includes/head.html:30-31`의 `{% load wagtailfontawesome %}`와 `{% fontawesome_css %}`가 문제다. 패키지가 없거나 안 돌면 모든 화면에서 `TemplateSyntaxError`가 난다. 아이콘(`fa fa-*`)은 `footer.html:9-27`과 `breadcrumbs.html:11`에서 쓴다. 이 패키지는 FontAwesome 4.7 CSS와 글꼴을 같이 싣고 있어서, 그 파일을 가져와 쓰는 길은 열려 있다. | 직접 읽음. 패키지 정적 파일 직접 확인. | 모든 화면(메뉴, 푸터) |
| 템플릿 | 낮음 | 앞서 `notes/keep.md` D-7에 쓴 "`self`가 새 판에서 제거됐다"는 틀렸다. 8.1의 `Page.get_context`는 지금도 `"self": self`를 준다. `base.html:7,12`, `head.html`, `header.html:27`, `image self.image`가 있는 템플릿은 안전하다. | 8.1 직접 확인(`pages.py:1334`). | 메뉴, 모든 화면 |
| 템플릿 | 위험 | `blog/models.py`의 `tag_archive`는 `render(request, 'blog/blog_index_page.html', {tag, posts})`로 `page`와 `self` 없이 그린다. 지금도 이 화면은 메뉴 active 표시가 비는 상태다. 8.1에서 같은 결과인지는 「추측」이다. | 코드 직접 읽음. | 블로그 태그 필터 |
| 템플릿 | 위험 | `{% image ... fill-1920x600 %}` 같은 렌디션 지정에서 바뀐 점은 문서에서 못 찾았다. Pillow와 Willow 교체로 렌디션 파일 바이트와 이름이 달라질 수 있어서, 비교는 크기와 URL 존재로 해야 한다(「추측」). | 문서(5.1, 8.0 노트). 템플릿 grep. | 홈, 빵, 블로그, 매장 이미지 |
| 프런트 | 영향 없음 | jQuery 1.12.4, bootstrap.js 3.3.7, html5shiv, respond는 `static/js/`에 있는 저장소 파일이다. 업그레이드가 직접 깨지 않는다. ☰는 `header.html`의 `data-toggle="collapse"`, 드롭다운은 `top_menu.html`의 `data-toggle="dropdown"`에 기댄다. 교체할 때만 위험해진다. 실제 브라우저 동작은 이번에 확인하지 못했다. | `base.html:42-43`, `head.html:46-47`, `header.html`을 읽음. | 메뉴 ☰ |
| 프런트 | 위험 | 관리자 쪽 블록 아이콘이 `icon='fa-paragraph'`, `fa-s15`(`base/blocks.py`)와 메뉴 `fa-suitcase`, `fa-users`다. 6.0에서 아이콘 글꼴이 제거돼 관리자에서 아이콘이 안 보일 수 있고, 모르는 아이콘 이름이 오류를 내는지는 「추측」이다. 유저 화면은 아니다. | 문서(5.0, 6.0 노트). 코드 grep. | (관리자) |
| 프런트 | 영향 없음 | 매장 지도는 외부 Google Maps를 부른다(`location_page.html:109`, 키는 `settings/base.py:176`에 박혀 있음). 업그레이드와 무관하다. | 직접 읽음. | 매장 |
| 데이터 | 위험 | DB 마이그레이션이 `wagtailcore 0066`, `wagtailimages 0023`, `wagtailsearch 0006`, `wagtailforms 0004`에서 멈춰 있다. 8.1 `wagtailcore`는 0066부터 0098까지 이어진다. 그런데 공식 문서는 "한 번에 한 feature release씩" 올리라고 권하고, 이것은 "한 번에 올린다"는 방침과 부딪친다. 한 번에 점프한 `migrate`가 성공하는지는 「추측」이다. | sqlite 읽기 전용 조회. 8.1 직접 확인(마이그레이션 목록). 문서(upgrading). | 데이터 전부 |
| 데이터 | 위험 | 본문 7개 필드가 text JSON이다(`base_homepage.body`는 `[{"type": "paragraph_block", ...`로 시작). 3.0이 TextField에서 JSONField로 바꾼다. 내부 링크와 임베드가 다 읽히는지는 「추측」이다. | sqlite 조회. 문서(3.0 노트). | 모든 본문, API `body` |
| 데이터 | 위험 | 검색 쪽 데이터가 있다. `wagtailsearch_indexentry` 72행과 FTS5 테이블이 있고, 8.1 `wagtailsearch` 마이그레이션은 `0008`(Query 모델 제거)부터 `0010`까지 있다. 색인은 올린 뒤 `update_index`로 다시 만들어야 할 가능성이 높다(「추측」). 검색어 3행과 일일 히트 3행이 `search_promotions`로 이어지는지도 「추측」이다. | sqlite 조회. 8.1 직접 확인(`wagtail/search/migrations/`). | 검색 |
| 데이터 | 낮음 | `wagtailcore_pagerevision`이 0행이라 3.0, 4.2의 리비전 이름 변경과 데이터 손실 주의는 이 DB에는 거의 해당하지 않는다(「추측」). | sqlite 조회. 문서(3.0, 4.2 노트). | 데이터 |
| 데이터 | 기준값 | 올린 뒤에도 같아야 할 숫자. 페이지 31(전부 live), 이미지 37, 렌디션 16, 문서 0, 폼 제출 1, 사람 4, 푸터 1, 로케일 1, 리다이렉트 0, 컬렉션 4. 페이지 유형별: 블로그 글 6, 빵 11, 매장 6, 인덱스 페이지 3개(블로그·빵·매장), 홈·일반·갤러리·문의 각 1, 루트 1. | sqlite 읽기 전용 조회. | 데이터 |
| 데이터 | 위험 | `bakerydemodb`는 `.gitignore` 대상이라 git이 지켜 주지 않는다. 기준점은 파일 복사로만 남긴다. `fixtures/bakerydemo.json`은 2.16 스키마 덤프라서 8.1 스키마에 `load_initial_data`로 다시 넣을 수 있는지는 「추측」이다. | `.gitignore` 직접 읽음. `load_initial_data.py`. | 데이터, 재시드 |
| 데이터 | 낮음 | SQLite는 Django 6.0이 3.31.0 이상을 요구한다. 시스템 Python 3.13의 SQLite는 3.50.4라 충족한다. 3.12 환경의 SQLite 버전은 확인하지 못했다(「추측」). | `sqlite3.sqlite_version` 실행. 문서(Django 6.0 databases). | 데이터 |

## 표에서 눈에 띄는 점
- **패키지를 하나씩 올릴 수 없다.** 8.1이 요구하는 범위와 2.16.3의 상한이 서로 반대 방향이라, 새 가상환경에 한꺼번에 설치해야 한다. 이건 "한 번에 올린다"는 방침과 맞다.
- **가장 큰 단독 걸림돌은 `wagtailfontawesome`다.** 최신판도 `wagtail.core`를 가져와서 올려도 해결이 안 된다. 이 패키지를 대체하거나 빼야 하고, 푸터와 브레드크럼 아이콘이 걸려 있다.
- **서버를 못 뜨게 하는 코드 변경**은 세 가지다. `wagtail.core` 임포트, 삭제된 패널 클래스, `modeladmin`이다.
- **`self`는 안전하다.** `notes/keep.md` D-7의 해당 문장은 정정이 필요하다.

## 직접 확인하지 못한 것
- 실제 서버 기동과 응답. 설치하지 않았으니 이 표는 모두 정적 분석이다.
- 8.1이 `wagtail.search.models`에서 `Query`를 다시 내보내는지 여부.
- 마이그레이션이 한 번에 점프로 성공하는지와 검색 데이터가 이어지는지.
- `dj-database-url`, `django-cache-url`(PyPI가 조회를 막음), `django-dotenv`, `wagtail-modeladmin`의 8.1 호환.
