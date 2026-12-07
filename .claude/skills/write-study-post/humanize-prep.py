#!/usr/bin/env python3
"""humanize-korean 에 넘기기 전후로 글의 '산문 아닌 부분'을 지킨다 (2026-12-04).

im-not-ai 의 Do-NOT list 는 수치·고유명사·직접 인용만 지키고 코드 블록은 지키지 않는다.
윤문이 명령어 한 글자만 바꿔도 따라 하는 독자가 막히므로, 코드 블록·표·그림 줄·인라인 코드를
자리표시(⟦K1⟧)로 바꿔 넘기고 돌아온 글에 원래대로 되돌린다.

사용:
  python3 humanize-prep.py strip   <초안.md> <산문.txt> <보관.json>
  python3 humanize-prep.py restore <윤문.md> <보관.json> <결과.md>

restore 는 자리표시가 하나라도 사라지거나 늘었으면 실패한다(윤문이 코드를 건드렸다는 뜻).
윤문본 끝의 요약 블록(<!-- HUMANIZE-SUMMARY v1.6.1 ... -->)은 restore 가 먼저 떼어 낸다.
요약 표가 자리표시를 다시 인용하므로, 떼지 않으면 멀쩡한 윤문본도 '중복'으로 실패한다
(2026-12-07, ⑦편에서 K67·K89 중복으로 멈췄다. 표지에 버전이 붙어 있어 정확한 문자열로는 못 찾는다).
"""
import io, json, re, sys

FENCE = re.compile(r"^```.*?^```[ \t]*$", re.S | re.M)
LINE = re.compile(r"^(\|.*\||!\[.*|---)[ \t]*$", re.M)   # 표 줄, 그림 줄, 구분선
INLINE = re.compile(r"`[^`\n]+`")
SUMMARY = re.compile(r"\n*<!-- HUMANIZE-SUMMARY.*\Z", re.S)   # 버전 표기가 붙는다


def strip(src, out_txt, out_json):
    text = io.open(src, encoding="utf-8").read()
    keep = []

    def put(m):
        keep.append(m.group(0))
        return f"⟦K{len(keep)}⟧"

    for pat in (FENCE, LINE, INLINE):
        text = pat.sub(put, text)
    io.open(out_txt, "w", encoding="utf-8").write(text)
    json.dump(keep, io.open(out_json, "w", encoding="utf-8"), ensure_ascii=False)
    print(f"보관 {len(keep)}개 → {out_txt}")


def restore(src, in_json, out_md):
    text = io.open(src, encoding="utf-8").read()
    text, cut = SUMMARY.subn("\n", text)
    if cut:
        print("요약 블록을 떼어 냈다")
    keep = json.load(io.open(in_json, encoding="utf-8"))
    found = re.findall(r"⟦K(\d+)⟧", text)
    want = [str(i) for i in range(1, len(keep) + 1)]
    if sorted(found, key=int) != want:
        missing = sorted(set(want) - set(found), key=int)
        extra = [k for k in set(found) if found.count(k) > 1 or k not in want]
        sys.exit(f"🔴 자리표시가 맞지 않는다. 사라짐 {missing[:10]} · 중복/낯섦 {extra[:10]}")
    # 뒤에서부터 되돌려야 ⟦K1⟧ 이 ⟦K12⟧ 를 먹지 않는다
    for i in range(len(keep), 0, -1):
        text = text.replace(f"⟦K{i}⟧", keep[i - 1])
    io.open(out_md, "w", encoding="utf-8").write(text)
    print(f"✅ {len(keep)}개 되돌림 → {out_md}")


if __name__ == "__main__":
    if len(sys.argv) != 5 or sys.argv[1] not in ("strip", "restore"):
        print(__doc__)
        sys.exit(2)
    (strip if sys.argv[1] == "strip" else restore)(*sys.argv[2:])
