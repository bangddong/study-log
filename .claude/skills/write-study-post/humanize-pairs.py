#!/usr/bin/env python3
"""발행된 글의 윤문 결과를 Notion 바꿔치기 쌍으로 만든다 (2026-12-07, EKS ①③⑦).

이미 발행한 글은 Notion 본문을 통째로 다시 쓰지 않고 바뀐 문장만 바꾼다.
두 마크다운을 줄 단위로 비교해, 바뀐 곳을 문장 경계까지 넓힌 {old_str, new_str} 쌍을 낸다.

사용:
  python3 humanize-pairs.py <발행본.md> <윤문본.md> <쌍.json>

쌍을 그대로 넣지 말고 한 번 걸러야 한다.
- 공백만 다른 쌍은 뺀다(변환기가 만든 빈 줄 차이라 Notion 에는 없다).
- 백틱이 든 쌍은 Notion 쪽 표기와 맞지 않아 실패하기 쉽다. 백틱 없는 한글 구간으로 줄여 손으로 만든다.
- 넣은 뒤 페이지를 fetch 해서 다시 읽는다. ③편에서 자리표시 문자열이 그대로 들어간 적이 있다.
"""
import difflib, io, json, re, sys


def pairs(old_md, new_md):
    a = io.open(old_md, encoding="utf-8").read().split("\n")
    b = io.open(new_md, encoding="utf-8").read().split("\n")
    out = []
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == "equal":
            continue
        o, n = "\n".join(a[i1:i2]), "\n".join(b[j1:j2])
        p = 0                                   # 앞쪽 공통 길이
        while p < min(len(o), len(n)) and o[p] == n[p]:
            p += 1
        s = 0                                   # 뒤쪽 공통 길이
        while s < min(len(o), len(n)) - p and o[-1 - s] == n[-1 - s]:
            s += 1
        # 시작을 문장 머리까지 당긴다
        ps = max(o.rfind(". ", 0, p), o.rfind("? ", 0, p), o.rfind("\n", 0, p))
        ps = 0 if ps < 0 else ps + (1 if o[ps] == "\n" else 2)
        # 끝을 문장 꼬리까지 민다
        se = len(o) - s
        m = re.search(r"[.?](\s|$)", o[se:])
        eo = se + (m.end(0) if m else len(o) - se)
        en = eo - len(o) + len(n)
        out.append({"old_str": o[ps:eo].rstrip(), "new_str": n[ps:en].rstrip()})
    return out


if __name__ == "__main__":
    if len(sys.argv) != 4:
        print(__doc__)
        sys.exit(2)
    out = pairs(sys.argv[1], sys.argv[2])
    json.dump(out, io.open(sys.argv[3], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for x in out:
        print("-", x["old_str"][:90], "\n+", x["new_str"][:90])
    print(f"{len(out)}쌍 → {sys.argv[3]}")
