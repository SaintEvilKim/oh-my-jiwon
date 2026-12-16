# fundsetup-wizard (가칭)

소개 문구는 추후 작성합니다. Claude Code에서는 저장소 맨 위 폴더에서 `python install.py`를 실행해 질문에 답하면 스킬 폴더가 `~/.claude/skills/fundsetup-wizard/`로 복사되고 설치 영수증과 동작 증명 결과가 남습니다. claude.ai 업로드용 zip은 `python tools/build_zip.py`로 `dist/`에 만듭니다(HWPX 내보내기 제외). 처음 쓰기 전에 `skills/fundsetup-wizard/references/04_경고문.md`를 읽어 주십시오. 계약 검사: `python -m unittest discover -s tests -v`.
