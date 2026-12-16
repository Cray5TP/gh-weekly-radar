<p align="center"><img src="assets/hero.ko.png" alt="끝없는 트렌딩 대신 일주일에 한 페이지: 검색된 480개가 새 16줄이 됐어요." width="100%"></p>

<p align="center"><a href="README.md">🇺🇸 English</a></p>

<h1 align="center">🔭 검색된 480개 중 읽을 16줄,<br>30초 만에.</h1>

<h3 align="center">파이썬 파일 하나가 GitHub 검색을 "만든 지 7~21일 된, 별이 빠르게 붙는 저장소" 주간 마크다운 보고서로 바꿔 줘요.<br>숫자는 2026-12-13에 인증된 <code>gh</code>로 주제 4개를 실제로 돌린 결과예요.</h3>

<br>

<table align="center"><tr>
<td align="center" width="33%"><h2>🔭 480</h2><b>주제 4개에서 검색된 저장소</b><br><sub>나이 7~21일, 별 30개 이상</sub></td>
<td align="center" width="33%"><h2>📄 16</h2><b>처음 보는 새 줄 (중복 없음)</b><br><sub>주제당 상위 5개, <code>_seen.json</code>으로 중복 제거</sub></td>
<td align="center" width="33%"><h2>⚠️ 16개 중 12개</h2><b>설치하면 코드를 실행해요</b><br><sub>"먼저 검토" 표시, 나머지 4개는 문서·데이터뿐</sub></td>
</tr></table>

<p align="center"><a href="#-설치">🚀 설치</a> · <a href="#-결과">📊 결과</a> · <a href="#%EF%B8%8F-작동-방식">⚙️ 작동 방식</a></p>

<p align="center"><img src="assets/results.ko.png" alt="검색된 480개에서 목록 16줄까지 깔때기" width="100%"></p>

<p align="center"><img src="assets/flow.gif" alt="검색, 걸러내기, 점검, 보고서" width="88%"></p>

## 🌱 처음이라면

GitHub는 프로그래머들이 프로젝트를 공유하는 웹사이트예요. 매일 수천 개의 새 프로젝트가 올라오지만 "트렌딩" 페이지에는 이미 유명한 프로젝트가 대부분이에요. gh-weekly-radar는 만든 지 1~3주 됐는데 벌써 별을 모은 프로젝트를 GitHub에 물어봐서, 아직 못 본 것만 모아 일주일에 한 쪽짜리 글로 정리해 줘요. 설치하면 내 컴퓨터에서 코드를 실행할 만한 프로젝트에는 경고도 붙여 줘서 먼저 살펴보게 해요. 아무것도 내려받거나 설치하지 않아요. 스크롤하지 않고 한 주제의 최신 흐름을 따라가고 싶은 개발자에게 맞아요. **480 → 16**은 GitHub가 맞는 프로젝트 480개를 찾았고, 주제마다 위쪽 몇 개만 남기고 중복을 뺐더니 읽을 줄이 16개 남았다는 뜻이에요.

## 전후 비교

<p align="center"><img src="assets/before-after.ko.png" alt="Before and after" width="100%"></p>

왼쪽은 GitHub 검색 API가 repo 하나에 돌려주는 원본 응답, 오른쪽은 `gh_weekly_radar.py`가 두 주제로 만든 실제 보고서 줄이에요. `python analysis/before_after.py`로 다시 만들 수 있어요(로그인된 `gh` 필요).

## 🤔 왜 만들었나요

"트렌딩" 페이지는 오늘 뜨거운 것, 즉 대부분 잡음이거나 이미 유명한 프로젝트를 보여 줘요. 더 쓸모 있는 건 만든 지 1~3주 된 저장소 중 이미 별을 모은 것들이에요. 이 도구는 주제별로 바로 그 기간만 검색하고, 이미 보여 준 건 기억하고, 설치하면 코드를 실행할 저장소에 표시를 달아요. 아무것도 복제하거나 설치하지 않아요. 크론이나 작업 스케줄러로 주 1회 돌리고 한 페이지만 읽으면 돼요.

| 명령 | 하는 일 |
|---|---|
| `python gh_weekly_radar.py` | 7~21일, 별 30개 이상, 기본 주제 11개, `./reports/YYYY-MM-DD.md`에 저장 |
| `--queries my_topics.json` | 내 주제 (`{"이름": "github 검색어"}`) |
| `--days 14 --min-age 7 --min-stars 100 --limit 6` | 기간, 별 하한, 주제당 줄 수 변경 |
| `--ext-dir ~/src` | 내 git 복제본 중 원본에 새 커밋이 있는 것도 알려 줘요 (`git ls-remote`, 내려받기 없음) |
| `--selftest` | 내장 점검 |

## 🚀 설치

<p align="center"><img src="assets/terminal.gif" alt="자체 점검, 주제 4개 실제 실행, 보고서 첫 줄들" width="88%"></p>

파이썬 3.9 이상(표준 라이브러리만)과 로그인한 [GitHub CLI](https://cli.github.com/)가 필요해요.

```sh
gh auth login
git clone https://github.com/Cray5TP/gh-weekly-radar
cd gh-weekly-radar
python gh_weekly_radar.py --queries analysis/topics.json --limit 5   # 또는 pip install .
```

## 📊 결과

2026-12-13에 `analysis/topics.json`(Claude Code, MCP, Blender, LLM), `--limit 5`, 기간 7-21일, 별 30개 이상으로 한 번 실제 실행한 결과예요. 다시 재현하려면 `python analysis/measure.py`를 실행하세요(`analysis/results.json`, `analysis/sample-report.md` 생성).

- **검색 480개, 목록 16줄.** GitHub가 알려 준 일치 저장소는 480개, 주제별 상위 5개면 최대 20개 후보이고, 그중 처음 본 16개가 남았어요(주제 사이 중복은 제외).
- **처음부터 끝까지 30초.** 검색 호출 4번, 파일 목록 호출 16번, 오류 0번. API 시간은 약 10초이고, 나머지는 예의상 요청마다 넣은 1초 간격이에요.
- **16개 중 12개는 설치 전 검토가 필요해요.** 저장소 루트의 `package.json`, `Makefile` 같은 파일 이름만 보고 판단해요.

<table><tr>
<td width="50%"><img src="assets/fig1.ko.png" alt="그림 1 주제별 검색 수"><br><sub><b>그림 1</b> 주제별 검색된 저장소: Claude Code 253, LLM 143, MCP 51, Blender 33.</sub></td>
<td width="50%"><img src="assets/fig2.ko.png" alt="그림 2 하루 별 수"><br><sub><b>그림 2</b> 새 저장소 16개 중 상위 8개의 하루 평균 별 수.</sub></td>
</tr><tr>
<td><img src="assets/fig3.ko.png" alt="그림 3 설치 위험 표시"><br><sub><b>그림 3</b> 설치 위험 표시: "코드 실행" 12개, 문서·데이터뿐 4개.</sub></td>
<td><img src="assets/fig4.ko.png" alt="그림 4 나이"><br><sub><b>그림 4</b> 목록 저장소의 나이(일).</sub></td>
</tr></table>

그 보고서의 실제 발췌예요(공개 저장소, 앞 5줄. 전체는 [analysis/sample-report.md](analysis/sample-report.md)):

| 주제 | 저장소 | 별 | 하루 별 | 나이 | 설치 위험 |
|---|---|--:|--:|--:|---|
| MCP | [wrong-nebula/sculta](https://github.com/wrong-nebula/sculta) | 22280 | 2025.5 | 11 | runs code - review first |
| LLM | [HKUDS/Game-Anything](https://github.com/HKUDS/Game-Anything) | 6866 | 980.9 | 7 | runs code - review first |
| LLM | [Covex-Code/covex-neuron](https://github.com/Covex-Code/covex-neuron) | 3473 | 434.1 | 8 | runs code - review first |
| LLM | [alesha-pro/llm.asm](https://github.com/alesha-pro/llm.asm) | 7259 | 403.3 | 18 | runs code - review first |
| Claude Code | [nexu-io/opengame](https://github.com/nexu-io/opengame) | 6810 | 378.3 | 18 | runs code - review first |

**좋은 값과 나쁜 값:** 목록이 짧은 게 핵심이에요. 16줄이면 커피 한 잔 마시며 읽기 알맞아요. 하루 별 수가 많을수록 관심이 빨리 모이는 프로젝트지만, 별은 사 올 수도 있어서 참고만 하세요. 위험 칸에서 "runs code - review first"는 조심하라는 표시예요. 설치 전에 프로젝트 페이지를 먼저 읽으세요. "docs/data only"는 더 안전한 쪽이지만 그것도 힌트일 뿐 보안 검사는 아니에요. 오류는 적을수록 좋아요(이번엔 0).

하루 별 수는 거친 열기 지표예요. 일주일에 별이 수천 개 붙은 저장소는 별 조작일 수도 있으니, 이 표는 품질 순위가 아니라 읽을거리 목록으로 봐 주세요.

## ⚙️ 작동 방식

1. 주제마다 `gh api search/repositories`를 `created:<오늘-days>..<오늘-min_age>`와 `stars:>=min_stars` 조건, 별 순 정렬로 호출해요.
2. `<out>/_seen.json`에 있는 저장소는 건너뛰고 새것만 추가해서 저장소마다 한 번만 나와요. `--min-age`보다 어린 저장소는 잃지 않고 다음으로 미뤄요.
3. 저장소 루트 파일 목록을 contents API로 읽어요. `package.json`, `setup.py`, `pyproject.toml`, `Makefile` 등이 있으면 "코드 실행 - 먼저 검토", 문서·데이터뿐이면 낮은 위험으로 표시해요.
4. `--ext-dir`을 주면 그 안의 git 복제본마다 `git ls-remote`로 원본과 비교해요(내려받기 없음).

## 🛠️ 사용자 지정

주제를 JSON 파일에 적고 `--queries`로 넘기세요.

```json
{"MCP servers": "mcp-server OR model-context-protocol in:name,description",
 "Rust CLIs": "language:rust cli in:topics"}
```

테스트: `python -m unittest` (`gh`를 흉내 내고 GitHub에는 접속하지 않아요).

## ⚠️ 한계

- GitHub 검색 API 제한(인증 시 분당 30회)이 적용돼요. 기본 주제 11개는 한참 아래예요.
- 위험 표시는 저장소 루트의 파일 이름만 봐요. 힌트일 뿐 보안 검토가 아니에요.
- 위 숫자는 하루, 한 번, 주제 4개의 결과예요. 새 저장소 수는 매일 달라져요.
- `gh` CLI가 필요하고 비인증 모드는 없어요.

## 📖 용어 풀이

- **GitHub / 저장소(repo)**: GitHub는 코드를 공유하는 웹사이트이고, 저장소는 거기 있는 프로젝트 하나의 파일 폴더예요.
- **별(stars)**: GitHub의 "좋아요" 버튼이에요. 별이 많을수록 많은 사람이 흥미롭게 봤다는 뜻이에요.
- **트렌딩**: 지금 인기 있는 프로젝트를 모아 보여 주는 GitHub 페이지예요.
- **주제(topic)**: "MCP"나 "Blender"처럼 분야를 나타내는 꼬리표이자 검색 범위예요.
- **마크다운 보고서**: 간단한 서식이 들어간 글 문서예요. 여러 뷰어에서 보기 좋게 열려요.
- **`gh` (GitHub CLI)**: GitHub 공식 명령줄 프로그램이에요. `gh auth login`으로 로그인해요.
- **CLI**: 명령을 입력해서 쓰는 도구예요.
- **API / 검색 API / 콘텐츠 API**: 프로그램이 GitHub에 질문하는 통로예요. 프로젝트를 검색하거나 프로젝트의 파일 목록을 가져와요.
- **요청 제한(rate limit)**: GitHub가 1분에 물어보게 해 주는 횟수예요.
- **`_seen.json`**: 이미 보여 준 프로젝트를 기억해 두는 작은 파일이에요.
- **`package.json`, `setup.py`, `pyproject.toml`, `Makefile`**: 있으면 보통 설치 과정이나 코드가 내 컴퓨터에서 돌 수 있다는 뜻인 파일들이에요.
- **업스트림 / `git ls-remote` / 클론 / 페치**: 업스트림은 프로젝트의 원래 온라인 사본, 클론은 내 컴퓨터에 받은 사본이에요. `git ls-remote`는 내려받지 않고 온라인 사본의 최신 버전만 물어봐요.
- **cron / 스케줄러**: 일주일에 한 번처럼 정해진 때에 자동으로 일을 돌려 주는 도구예요.
- **표준 라이브러리**: 파이썬에 처음부터 들어 있는 도구라서 따로 설치할 게 없어요.
- **JSON**: 이름과 값을 글자로 적는 방식이에요.
- **별 장사(star-farmed)**: 인기 있어 보이려고 별을 사거나 조작한 것이에요.
- **자체 시험 / 모의 / unittest**: 내장 점검, 실제 GitHub를 부르지 않도록 `gh`인 척하는 가짜, 그리고 파이썬 표준 테스트 도구예요.
- **MCP / Claude Code / LLM**: 예시 실행에서 따라간 주제예요. MCP는 AI 도우미를 다른 도구와 연결하는 방법, Claude Code는 AI 코딩 도우미, LLM은 챗봇 뒤의 대형 언어 모델이에요.

## ⭐ 도움이 됐다면

저장소에 별을 눌러 다른 사람도 찾게 해 주세요. 어떤 주제를 추적하는지도 알려 주세요.

## 📄 라이선스

MIT
