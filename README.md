# oh-my-jiwon 📝

### 사업계획서 첫 줄이 막막하다면, 쓰지 말고 답하세요.

> 「예비창업패키지 사업계획서 처음 써보려고 해요」
>
> 이 한 줄로 시작합니다.

정부 지원사업(예비창업패키지 등)에 처음 신청하는 분을 위한 Claude 스킬입니다.
질문에 하나씩, 아는 만큼만 짧게 답하세요. 모르면 「모름」이라고만 쓰면 됩니다.
답이 모이면 **사실 장부**가 되고, 그 장부 하나로 **공고 자격 점검 → 칸별 붙여넣기 문안 → 「떨어졌다면 왜일까」 검수**까지 이어집니다.

그리고 이 스킬의 진짜 무기는 따로 있습니다.

**🚫 지어내지 않습니다.** 내가 말하지 않은 경력, 실적, 고객, 숫자는 문안에 넣지 않습니다. 모르는 자리는 그럴듯한 말로 메우지 않고 빈칸으로 남겨, 무엇을 더 채워야 하는지 보여 드립니다.

---

## 🤔 혹시 이런 상태인가요?

- 공고문은 열었는데, 양식의 첫 칸부터 무엇을 써야 할지 모르겠다.
- 「문제 인식」 칸 앞에서 손이 멈췄다.
- AI가 써 준 문장에 내가 겪지 않은 일이 섞여 있을까 봐 그대로 내기가 불안하다.
- 글자 수 제한은 있는데, 지금 몇 자인지 일일이 세기 귀찮다.

그렇다면 한번 써 보세요. 빈 화면에 문장을 짜내는 대신, 질문에 답하는 것부터 시작합니다.

## ✨ 무엇이 다른가

### 1. 💬 말 한 마디로 시작
쓸 때는 명령어를 외울 필요가 없습니다. 「지원사업」, 「사업계획서」, 「예비창업패키지」처럼 평소 말로 꺼내면 됩니다.

### 2. 🙋 질문 24개, 한 번에 하나씩
사업 소개, 고객과 문제, 해결 방법과 제품, 지금까지 한 일, 경쟁과 차이, 돈 버는 방법, 사람과 협력, 돈과 일정. 여덟 묶음 24개를 번호 순서대로 묻습니다. 한 메시지에 여러 질문을 몰아서 묻지 않습니다. 문장을 다듬지 않아도 됩니다.

### 3. 🤷 「모름」도 답입니다
모르면 「모름」, 짐작이면 「짐작」이라고 붙이면 끝. 모름은 틀린 답이 아닙니다. 그 자리는 문안에서 빈칸으로 남고, 나중에 채울 수 있습니다.

### 4. 📒 답한 사실만 모은 사실 장부
답은 `내사업장부.md`에 항목마다 **값 / 출처·증빙 / 확인 상태**로 쌓입니다. 확인 상태는 `확인`, `추정`, `모름` 딱 세 가지. 이후 모든 문장의 근거가 이 장부입니다.

### 5. ✅ 공고문 문장으로 하는 자격 점검
공고문 텍스트를 주면 조건마다 「지원 가능 / 불가 / 확인 필요」로 알려 드립니다. 근거는 공고문 문장을 줄이거나 바꾸지 않고 그대로 인용합니다. 근거 문장이 없으면 짐작하지 않고 「확인 필요」입니다. 이 결과를 문안보다 먼저 알려 드립니다.

### 6. 📋 칸별 붙여넣기 문안 + 글자 수
양식의 칸 제목을 그대로 따라, 칸마다 복사해 붙여 넣을 글을 만듭니다. 칸마다 제한 글자 수와 현재 글자 수를 함께 보여 드립니다. 현재 글자 수는 눈대중이 아니라 스킬 안의 파이썬 도구가 센 값입니다.

### 7. 🔍 「떨어졌다면 왜일까」부터 가정하는 검수
이 신청서가 떨어졌다고 먼저 가정하고, 거꾸로 그 이유를 찾습니다.
- 가장 큰 약점 딱 1개와, 다시 여쭙는 질문
- 어느 사업계획서에 넣어도 말이 되는 「누구나 쓸 수 있는 문장」
- 장부에 없는 숫자(도구로 대조)
- 아직 남은 빈칸과 그 빈칸을 채울 질문 번호
- 그리고 **이 검수가 못 잡는 것**까지 리포트 끝에 적습니다.

이미 다른 도구로 쓰거나 손으로 쓴 초안이 있다면 검수만 받을 수도 있습니다. 이때도 장부와 대조하므로, 장부가 없으면 인터뷰로 장부부터 만듭니다.

> 🔎 장부 없이, 다 써 놓은 사업계획서를 심사위원 눈으로 바로 검토받고 싶다면 짝꿍 스킬 **[business-plan-reviewer](https://github.com/SaintEvilKim/business-plan-reviewer)** 를 쓰세요. 공고 평가항목 대조, 출처 없는 숫자·서로 다른 숫자 찾기, 예상 질문까지 봐 줍니다.

### 8. 🔒 개인정보를 받지 않습니다
이름, 성별, 생년월일, 학교 이름, 직장 이름, 주소는 받지 않고 장부에도 적지 않습니다. 답에 섞여 들어오면 빼고 적는다고 알려 드립니다.

### 9. 🧾 설치 영수증과 동작 확인
Claude Code 설치는 항목마다 동의를 받은 뒤 복사하고, 끝나면 설치 영수증을 남깁니다. 설치한 도구가 실제로 도는지 예시 파일로 바로 확인하고, 그 결과도 영수증에 적힙니다.

## 🗺️ 한눈에 보는 흐름

1. 💬 「사업계획서 처음 써보려고 해요」 한 마디
2. 🙋 질문 24개 (한 번에 하나씩, 모르면 「모름」)
3. 📒 사실 장부 `내사업장부.md`
4. ✅ 공고 자격 점검 `자격점검.md` (공고문 텍스트를 주면)
5. 📋 칸별 붙여넣기 문안 `칸별문안.md`
6. 🔍 탈락 가정 검수 리포트 `검수리포트.md`

장부에 없는 사실은 문안에 넣지 않고 `[빈칸: 항목이름]`으로 남깁니다. 이 스킬은 선정을 약속하지 않습니다. 신청서의 내용과 책임은 신청자 본인에게 있습니다. 처음 쓰기 전에 `skills/oh-my-jiwon/references/04_경고문.md`를 꼭 읽어 주세요.

## 🚀 설치

### Claude Code

파이썬 3.8 이상이 필요합니다. 저장소 맨 위 폴더에서 아래 명령을 실행하고, 질문마다 「예」 또는 「아니오」로 답합니다.

```
python install.py
```

스킬 폴더가 `~/.claude/skills/oh-my-jiwon/`로 복사됩니다. 그 폴더에 설치 영수증(`설치영수증.json`)이 남고, 설치한 도구가 제대로 도는지 확인한 결과도 함께 적힙니다. 설치가 끝나면 Claude Code를 다시 시작합니다.

설치 중에 「로컬 전용 HWPX 내보내기(사람 확인 필수)」를 넣을지 묻습니다. 한글 양식 파일(`.hwpx`)에 칸별 문안을 옮겨 넣은 파일을 만드는 선택 기능이며, Node.js가 필요합니다. 만든 파일은 제출 전에 반드시 한글에서 직접 열어 확인해야 합니다. 넣지 않아도 칸별 문안을 양식에 붙여 넣어 쓸 수 있습니다.

### Claude Code 플러그인으로 설치

저장소를 내려받지 않고 Claude Code 안에서 아래 두 줄로도 설치할 수 있습니다.

```
/plugin marketplace add SaintEvilKim/claude-skills
/plugin install oh-my-jiwon@saintevilkim-skills
```

플러그인으로 설치하면 설치 질문과 설치 영수증이 없고, HWPX 내보내기 폴더(`hwpx/`)가 함께 들어갑니다(쓰려면 Node.js 필요, 만든 파일은 한글에서 직접 열어 확인). 위 `python install.py`로 이미 설치했다면 둘 중 하나만 쓰십시오. 같은 스킬 묶음 안내는 [claude-skills](https://github.com/SaintEvilKim/claude-skills)에 있습니다.

### claude.ai

아래 명령으로 `dist/`에 업로드용 zip을 만듭니다. 이 zip에는 HWPX 내보내기가 들어 있지 않으므로, 문안은 양식에 직접 붙여 넣습니다.

```
python tools/build_zip.py
```

## 👀 예시

`examples/`에 가상의 사업으로 만든 장부, 칸별 문안, 검수 리포트 예시가 있습니다. 실제 사업이나 인물과는 관계없습니다. 설치하기 전에 결과물이 어떤 모양인지 먼저 구경해 보세요.

## 🙋 자주 묻는 질문

**Q. 이걸 쓰면 붙나요?**
A. 이 스킬은 선정을 약속하지 않습니다. 하는 일은 내가 답한 사실을 장부로 정리하고, 그 사실만으로 칸을 채우고, 떨어질 이유를 먼저 찾아 보여 드리는 것입니다. 제출 전에 모든 문장을 직접 읽고 확인해 주세요.

**Q. 모르는 게 너무 많은데 써도 되나요?**
A. 됩니다. 모르는 항목은 「모름」으로 두면 문안에 `[빈칸: 항목이름]`으로 남고, 검수 리포트가 그 빈칸을 채울 질문 번호를 알려 드립니다.

**Q. 한글(HWP) 파일로 바로 받을 수 있나요?**
A. 기본은 칸별 문안을 양식에 붙여 넣는 방식입니다. Claude Code에서 설치할 때 「로컬 전용 HWPX 내보내기(사람 확인 필수)」를 고르면 `.hwpx` 양식에 문안을 옮겨 넣은 파일을 만들 수 있습니다(Node.js 필요). 이 파일도 제출 전에 반드시 한글에서 직접 열어 확인해야 합니다. claude.ai 업로드판에는 이 기능이 없고, `.hwp` 파일 내보내기는 어디에도 없습니다.

## 🧪 계약 검사 (개발자용)

```
python -m unittest discover -s tests -v
```

## 📄 라이선스

MIT

## English

A Korean-language Claude skill for first-time applicants to Korean government grant programs (such as the Pre-Startup Package). It asks interview questions one at a time and drafts the business plan field by field from the answers. Facts the user did not provide stay as visible blanks instead of being invented.

- 24 questions in eight groups, asked one at a time; "don't know" is accepted as an answer
- A fact ledger (`내사업장부.md`) that records each answer's value, source, and confirmation status
- An eligibility check that quotes the call notice sentence behind each condition
- Paste-ready text for each form field, with character counts measured by a bundled Python tool
- A review that first assumes the application was rejected and then looks for the reasons

Install as a Claude Code plugin (`/plugin marketplace add SaintEvilKim/claude-skills`, then `/plugin install oh-my-jiwon@saintevilkim-skills`), with `python install.py` for Claude Code, or build a zip for claude.ai with `python tools/build_zip.py`.

The skill instructions and outputs are in Korean. MIT licensed.
