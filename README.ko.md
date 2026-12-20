![AxiomWorks · Engineering from First Principles](assets/axiomworks.png)

[English](README.md) · [简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md) · [日本語](README.ja.md) · **한국어** · [Deutsch](README.de.md) · [Français](README.fr.md) · [Español](README.es.md) · [Português (Brasil)](README.pt-BR.md) · [Русский](README.ru.md)

# AxiomWorks

**Engineering from First Principles** · AxiomWorks by FMS · `1.0.0-alpha.1`

AxiomWorks는 Codex에서 소스 코드, 하드웨어 사양, 수업 목표를 바탕으로 독자가 따라 할 수 있고 검토자가 근거를 확인할 수 있는 문서를 만드는 도구입니다. 소프트웨어와 하드웨어 개발, 로봇 교육, API 및 SDK 문서에 활용할 수 있습니다.

이 개발 버전은 로컬 `axiomworks` 소스 디렉터리에서 실행합니다. 오프라인 예제에는 Python 3.11 이상과 표준 라이브러리만 필요합니다. 계정이나 인증 정보는 필요하지 않습니다.

[English PDF](docs/manuals/AxiomWorks-User-Guide-en.pdf) · [简体中文 PDF](docs/manuals/AxiomWorks-User-Guide-zh-CN.pdf) · [English Markdown](docs/guide.en.md) · [简体中文 Markdown](docs/guide.zh-CN.md)

## 저장소에서 사용해 보기

저장소 루트에서 다음 명령을 차례로 실행합니다. 예제에서는 가상의 센서 SDK를 사용합니다.

```sh
python tools/aw.py doctor
python tools/aw.py plan "SDK 빠른 시작 안내에서 첫 측정값을 읽는 절차 검토" --scenario S3 --mode I --research B --technical T2 --writing W2 --scope chapter
python tools/aw.py demo --out output/demo
python tools/aw.py verify
```

`doctor`로 환경을 확인하고 `plan`으로 한 장에 해당하는 작업 계획을 로컬에서 작성합니다. 실제 작업은 계획과 자료를 Codex에 전달하면 시작할 수 있습니다. `demo`를 실행한 후 `output/demo/review.html`을 열어 검토 페이지를 확인하고 `verify`로 저장소를 점검합니다.

`demo`는 항상 [Kestrel 검토 예제](examples/review.json)를 읽습니다. 문제를 선택하고 메모를 추가한 뒤 **결정 내보내기**(导出决策)를 눌러 JSON 파일로 저장합니다.

![오프라인 검토 화면 (중국어)](assets/review.png)

**로컬 예제** · [수신 빈도 실험](plugins/axiomworks/skills/technical-visualization/assets/rate-lab.html) · [이중 언어 구성 요소](plugins/axiomworks/skills/documentation-frontend/assets/components/index.html) · [유지 관리 안내서](CONTRIBUTING.md)

## 작업 유형 선택

| 시나리오 | 새 Codex 작업에 입력할 요청 예시 |
| --- | --- |
| **S1** 새로 작성 | `$axiomworks 모의 센서 사양을 바탕으로 실습 수업을 설계해 주세요. 예상 측정값과 연결 실패 상황을 다루는 연습 문제를 포함해 주세요.` |
| **S2** 제품군 확장 | `$axiomworks 교육용 보드 두 버전을 비교해 공통 절차는 한 번만 쓰고 B 버전에 필요한 어댑터를 따로 설명해 주세요.` |
| **S3** 기존 자료 개선 | `$axiomworks SDK 소스 코드와 빠른 시작 안내를 대조해 첫 측정값을 읽는 부분만 수정하고 변경 근거를 각각 표시해 주세요.` |

SDK 예제만 확인할 때는 `$sdk-documentation-expert 지정한 버전의 소스 코드에서 예제의 가져오기 경로와 반환 형식을 확인하고 실행 검증이 필요한 단계를 정리해 주세요.` 라고 요청할 수 있습니다.

| 항목 | 선택지 |
| --- | --- |
| 협업 방식 | **I** 공동 작성 · **II** 단계별 검토 · **III** 합의한 범위 안에서 자율 진행 |
| 조사 | **A** 필요에 따라 조사 · **B** 대표 자료 조사 · **C** 심층 조사 |
| 기술 근거 | **T1** 문서 · **T2** 소스 코드 · **T3** 산출물 및 승인받은 검증 |
| 집필 | **W1** 서식 정리 · **W2** 문장 다듬기 · **W3** 세부 내용 보강 · **W4** 구조 개편 · **W5** 조사부터 새로 개발 |
| 시각 자료 | **V1** 주석 표시 · **V2** 공학 도면 · **V3** 애니메이션 · **V4** 상호작용 · **V5** 시뮬레이션 |

## 팀의 역할

상위 스킬 `$axiomworks`(CORE)가 6개 그룹의 전문 스킬 18개 중 필요한 스킬을 선택합니다. 총 16개 역할은 총괄 A00과 전문가 A01-A15로 구성됩니다. A14는 독자의 입장에서 절차를 따라 해 보고 A15는 최종 검토를 담당합니다. 동시 실행 수는 호스트 환경에 따라 달라집니다.

| 그룹 | 주요 산출물 |
| --- | --- |
| A · 조사 | 버전과 설명별로 출처를 연결한 자료 목록 |
| B · 엔지니어링 | 검토한 함수 시그니처, 인터페이스, 하드웨어 제약 조건 |
| C · 집필 및 교육 | 작업 절차, 실습 문제, 예상 결과 |
| D · 도해 및 프런트엔드 | 주석을 단 그림이나 상호작용이 가능한 설명 페이지 |
| E · 품질 | 독자 관점의 실습 기록과 재검증 항목 |
| F · 지식 관리, 전달 및 보고 | 승인된 파일, 변경 요약, 지식 베이스 등록 기록 |

## Codex에 설치하기

### 샌드박스에서 연습하기

계획에 표시된 경로를 확인하고 별도 디렉터리에 설치한 후 상태를 확인합니다.

```sh
python installer/install.py plan --home .local/sandbox
```

```sh
python installer/install.py install --home .local/sandbox
python installer/install.py status --home .local/sandbox
```

개별 설치가 완료되면 다음과 같이 두 그룹 모두 충돌 건수가 0으로 표시됩니다.

```text
skills version 1.0.0-alpha.1 managed 19 conflicts 0
agents version 1.0.0-alpha.1 managed 15 conflicts 0
```

다음 작업은 각각 따로 실행합니다. 이전 버전으로 되돌리려면 복원할 버전이 있어야 합니다. 버전과 내용이 같으면 `upgrade`를 반복해도 새 복원 지점이 생기지 않습니다.

- `python installer/install.py upgrade --home .local/sandbox`
- `python installer/install.py rollback --home .local/sandbox`
- `python installer/install.py uninstall --home .local/sandbox`

### 개인용 설치

`--home`을 생략하면 현재 사용자의 홈 디렉터리가 대상입니다. 기본 설정에서는 스킬 19개를 `~/.agents/skills/`에, 전문가 역할 15개를 `~/.codex/agents/`에 설치합니다. 계획을 확인한 다음 설치합니다.

```sh
python installer/install.py plan
```

```sh
python installer/install.py install
python installer/install.py status
```

### 로컬 플러그인으로 설치하기

스킬은 개별 설치와 플러그인 설치 중 한 가지 방식을 선택합니다. 플러그인을 지원하는 Codex CLI에서 [로컬 카탈로그](.agents/plugins/marketplace.json)를 등록한 뒤 플러그인을 설치하고 역할을 별도로 추가합니다.

```sh
codex plugin marketplace add .
codex plugin add axiomworks@axiomworks-local
python installer/install.py install --only agents
```

개별 설치 시 `$axiomworks` 또는 `$sdk-documentation-expert`를 사용합니다. 플러그인은 선택 메뉴에서 **AxiomWorks**를 찾거나 `$axiomworks:axiomworks` 또는 `$axiomworks:sdk-documentation-expert`를 입력합니다.

## 첫 작업 시작하기

Codex에서 새 작업을 열고 입력 경로, 제품 버전, 대상 독자, 허용된 변경 범위와 확인할 결과를 적습니다. 다음은 개별 설치한 스킬을 사용하는 예시입니다.

> $axiomworks examples/mica/request.md에 있는 두 버전을 비교해 첫 측정값이 열 배 차이 나는 이유를 설명하고 수정 결과를 확인할 명령을 하나 알려 주세요.

[S1 · Reed](examples/reed/request.md) · [S2 · Mica](examples/mica/request.md) · [S3 · Orbit](examples/orbit/request.md)

## 검수 및 지식 베이스 등록

1. A14에게 초기 환경에서 문서대로 진행하도록 요청하고 항목마다 환경, 예상 결과, 실제 결과, 근거를 기록합니다.
2. A15가 버전 불일치와 미해결 문제를 검토합니다. 수정 후 영향을 받은 예제와 `python tools/aw.py verify`를 다시 실행합니다. 오프라인 연습에는 예제 데이터를 사용하고 실제 장비 테스트는 따로 기록합니다.
3. 승인된 파일과 출처, 검증 기록, 버전을 함께 보관합니다. SiYuan을 사용하는 경우 담당자가 실제 읽기와 쓰기를 활성화하고 대상과 권한을 확인한 후 저장된 내용을 다시 읽어 대조합니다. 쓰기와 게시에는 승인이 필요합니다.

## 업데이트, 복원 및 제거

작업 전에 `status`를 확인합니다. 업데이트하려면 대상 버전의 소스 디렉터리에서 `plan`을 검토한 후 `upgrade`를 실행합니다. 이전 버전으로 복원하려면 `rollback`, 제거하려면 `uninstall`을 사용합니다. 필요한 명령만 실행합니다.

- `python installer/install.py status`
- `python installer/install.py upgrade`
- `python installer/install.py rollback`
- `python installer/install.py uninstall`

변경 후에는 `status`를 다시 확인하고 Codex에서 새 작업을 엽니다. 플러그인은 Codex에서 로컬 소스를 새로 고친 후 다시 설치해 업데이트합니다. 제거 명령은 `codex plugin remove axiomworks@axiomworks-local`입니다. 별도로 설치한 역할을 관리할 때는 `--only agents`를 추가합니다.
