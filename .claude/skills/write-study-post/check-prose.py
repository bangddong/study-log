#!/usr/bin/env python3
"""문장 리듬 측정기 — study-log 발행분을 기준선으로 초안을 채점한다.

왜 이 스크립트가 있나 (2026-10-01):
  writing-style.md 가 "문장 평균 34.7~39.0자"만 적고 **분산을 적지 않아서**,
  평균에 수렴한 단조로운 초안이 규칙을 전부 통과했다. 평균은 리듬을 구분하지 못한다.
  → 기준선을 발행분에서 직접 뽑아 **표준편차까지** 본다.

  ⚠️ 기준은 '공백 포함' 이다. writing-style.md 의 34.7~39.0 은 '공백 제외' 기준이라
     같은 글을 재면 7자쯤 차이가 난다. 기준을 섞어 읽으면 멀쩡한 글을 짧다고 판정한다.

사용:
  python3 check-prose.py <초안.md> [...]                    초안 채점
  python3 check-prose.py --baseline 'contents/posts/**/*.md'  기준선 재계산
  python3 check-prose.py --flow <초안.md> [...]             흐름 프로파일 (문단 기준, EKS 실습기부터) + 셸 블록 검사
  python3 check-prose.py --shell <글.md> [...]              셸 블록만: zsh 에 붙여 넣으면 깨지는 줄
"""
import io, re, sys, glob, statistics as st, collections

# 발행분 4~7장 실측 (2026-10-01, 공백 포함, 산문만)
# 발행분 Agentic Design Patterns 4~7장, 641문장 (2026-10-01 실측)
BASE = {"mean": 41.1, "sd": 28.0, "conj": 3.3, "top_end": 6.3, "short": 13.6, "long": 9.0}
TOL = {"mean": (36.0, 48.0), "sd": (22.0, None), "conj": (None, 4.0), "top_end": (None, 9.0),
       "short": (6.0, 24.0), "long": (5.0, None)}


def prose(path):
    """산문만 남긴다. frontmatter·코드블록·표·불릿·인용·제목 제외."""
    t = io.open(path, encoding="utf-8").read()
    t = re.sub(r"^---\n.*?\n---\n", "", t, flags=re.S)
    out, inblock = [], False
    for line in t.split("\n"):
        if line.strip().startswith("```"):
            inblock = not inblock
            continue
        if inblock:
            continue
        s = line.strip()
        if not s or s[0] in "#|>" or s.startswith("- ") or s.startswith("* "):
            continue
        out.append(s)
    return re.sub(r"[*`\[\]]", "", "\n".join(out))


def measure(text):
    sents = [x.strip() for x in re.split(r"(?<=[.!?])\s+", text) if len(x.strip()) > 3]
    if not sents:
        return None
    ln = [len(x) for x in sents]
    ends = collections.Counter()
    for s in sents:
        m = re.search(r"([가-힣]{2,5})[.!?]$", s)
        ends[m.group(1) if m else "기타"] += 1
    conj = len(re.findall(r"(?:^|[.\n]\s*)(그런데|그래서|그러나|다만|하지만|즉|따라서)", text))
    return {
        "n": len(sents),
        "mean": st.mean(ln),
        "sd": st.pstdev(ln),
        "conj": conj / len(sents) * 100,
        "top_end": ends.most_common(1)[0][1] / len(sents) * 100,
        "short": len([x for x in ln if x <= 20]) / len(sents) * 100,
        "long": len([x for x in ln if x >= 70]) / len(sents) * 100,
        "ends": ends,
        "sents": sents,
    }


def verdict(key, val):
    lo, hi = TOL[key]
    if lo is not None and val < lo:
        return "🔴 낮음"
    if hi is not None and val > hi:
        return "🔴 높음"
    return "✅"


def report(path):
    m = measure(prose(path))
    if not m:
        print(f"{path}: 산문 없음")
        return False
    print(f"\n── {path}  (산문 {m['n']}문장)")
    # 🔴 비율 지표는 표본이 작으면 요동친다. 토막글에 글 전체 기준을 대면 과신이다
    #    (16문장 발췌에서 '70자 이상 37.5%' 가 나왔다. 문장 6개로 만들어진 값이다).
    if m["n"] < 40:
        print(f"   ⚠️ 표본 {m['n']}문장. 비율 지표(짧은/긴/접속부사/최빈어미)는 **참고용**이다.")
        print("      판정은 글 전체(40문장 이상)로 한다. 지금은 평균·표준편차만 신뢰한다.")
    rows = [
        ("문장 평균(공백포함)", m["mean"], BASE["mean"], "자"),
        ("문장 길이 표준편차", m["sd"], BASE["sd"], ""),
        ("접속부사 비율", m["conj"], BASE["conj"], "%"),
        ("최빈 종결어미 비율", m["top_end"], BASE["top_end"], "%"),
    ]
    ok = True
    for label, val, base, unit in rows:
        key = {"문장 평균(공백포함)": "mean", "문장 길이 표준편차": "sd",
               "접속부사 비율": "conj", "최빈 종결어미 비율": "top_end"}[label]
        v = verdict(key, val)
        ok = ok and v == "✅"
        print(f"   {label:<20}{val:>7.1f}{unit:<2}  발행분 {base:>5.1f}{unit:<2} {v}")
    for label, key in (("20자 이하 문장", "short"), ("70자 이상 문장", "long")):
        v = verdict(key, m[key])
        ok = ok and v == "✅"
        print(f"   {label:<20}{m[key]:>7.1f}%   발행분 {BASE[key]:>5.1f}%  {v}")

    # 🔴 처방은 데이터에서 뽑는다. 어느 꼬리가 비었는지 보지 않고 조언하면 틀린다
    #    (첫 구현이 그랬다: 짧은 문장이 이미 많은 초안에 "짧은 문장을 넣어라"를 냈다).
    if m["sd"] < TOL["sd"][0]:
        print("\n   🔴 표준편차가 낮다 = 문장 길이가 한 군데로 몰려 있다.")
        short_short = m["short"] < TOL["short"][0]
        no_long = m["long"] < TOL["long"][0]
        if no_long and not short_short:
            print(f"      빈 쪽은 **긴 문장**이다. 70자 이상이 {m['long']:.1f}% "
                  f"(발행분 {BASE['long']:.1f}%).")
            print("      짧은 문장은 이미 충분하다. 고치는 법은 짧은 문장을 더 넣는 게 아니라,")
            print("      **인접한 짧은 문장 둘을 연결어미로 이어 70자급 한 문장을 만드는 것**이다.")
            print("      `~는데`, `~이고`, `~므로`, `~기 때문에`로 잇고 쉼표·괄호를 함께 쓴다.")
        elif short_short and not no_long:
            print(f"      빈 쪽은 **짧은 문장**이다. 20자 이하가 {m['short']:.1f}% "
                  f"(발행분 {BASE['short']:.1f}%).")
            print("      긴 문장을 쪼개지 말고, 단정하는 한 줄을 문단마다 하나 심는다.")
        else:
            print(f"      양쪽 꼬리가 다 얇다. 짧은 문장 {m['short']:.1f}% / 긴 문장 {m['long']:.1f}%")
            print("      문단마다 '아주 짧은 한 줄 + 길게 흐르는 한 문장'을 짝으로 넣는다.")
        uni = [x for x in m["sents"] if 28 <= len(x) <= 44]
        print(f"      28~44자 구간에 {len(uni)}문장({len(uni)/m['n']*100:.0f}%)이 몰려 있다. 예시 2개:")
        for x in uni[:2]:
            print(f"        [{len(x):>2}] {x[:62]}")
    if m["conj"] > TOL["conj"][1]:
        print("\n   🔴 접속부사가 많다. '그런데/그래서/다만' 을 지우고 문장 자체로 이어라.")
    return ok


def baseline(pattern):
    allsent, alltext = [], ""
    for p in sorted(glob.glob(pattern, recursive=True)):
        t = prose(p)
        alltext += t + "\n"
        allsent += [x for x in re.split(r"(?<=[.!?])\s+", t) if len(x.strip()) > 3]
    m = measure(alltext)
    print(f"기준선 재계산 ({pattern}) — 문장 {m['n']}")
    print(f"  mean {m['mean']:.1f} · sd {m['sd']:.1f} · conj {m['conj']:.1f}% · top_end {m['top_end']:.1f}%")
    print("  → 이 값을 BASE 딕셔너리에 반영할 것")


# ── 흐름 프로파일 (2026-10-07) ─────────────────────────────────────────────
# 위 기준은 **문장** 길이의 분산을 리듬으로 본다. 그 기준을 다 통과한 글이 여전히 딱딱했다.
# 원인은 문장이 아니라 **문단**이었다. 참고 글(kciter.so, 서버 모니터링 분석 가이드, 414문장)과
# 재서 비교하니 문장 표준편차는 참고 글이 오히려 낮고(21.3), 다른 것은 이쪽이었다.
#
#                       참고 글   EKS ①②③ 초판
#   문단당 문장 수        3.9       2.1~2.4      ← 생각 하나를 두 문장 하고 끊었다
#   문단 평균 길이        179자     84~95자
#   20자 이하 문장        7.2%      19~33%       ← 분산을 맞추려고 심은 단정문이 과했다
#   접속어로 시작         14.0%     0~3%         ← 4% 상한이 문장 사이의 논리를 지웠다
#
# 그래서 이 프로파일은 분산을 보지 않고 문단을 본다. 코드나 표를 소개하는 한 줄
# ("확인합니다." 같은 안내문)은 튜토리얼에 꼭 필요하므로 문단 통계에서 뺀다.
FLOW_BASE = {"spp": 3.9, "plen": 179, "short": 7.2, "conj": 14.0, "mean": 45.4}
FLOW_TOL = {"spp": (3.0, None), "plen": (130, None), "short": (None, 12.0), "conj": (5.0, 18.0),
            "mean": (38.0, 52.0), "top_end": (None, 14.0), "mark": (None, 3),
            # 참고 글: 표 0 · 상자 1 · 질문 9 · 그림 1.26/천자. 튜토리얼은 명령 확인용 표가 필요해 표를 0 으로 두지는 않는다
            "tables": (None, 0.6), "boxes": (None, 4), "ask": (3, None), "figs": (0.3, None), "enum": (None, 0),
            # 평균은 다 맞는데 길게 쓴 초안이 통과했다(2026-11, Agentic 9장·EKS ⑤편 초안). 꼬리를 따로 잰다
            "fat": (None, 0), "long": (None, 11.0)}
FLOW_CONJ = ("그런데", "그래서", "하지만", "따라서", "반면", "그리고", "다만", "물론", "즉", "또한", "그러나",
             "그러면", "반대로", "여기서", "이때", "예를 들어", "그다음", "마지막으로", "먼저", "다음으로",
             "대신", "그래도", "결국", "덕분에", "문제는", "참고로")


def flow_paragraphs(path):
    """(문단 텍스트, 안내문 여부) 목록. 안내문 = 바로 뒤에 코드블록·표가 오는 한 문장짜리 문단."""
    t = io.open(path, encoding="utf-8").read()
    t = re.sub(r"^---\n.*?\n---\n", "", t, flags=re.S)
    blocks, inblock = [], False
    for raw in t.split("\n\n"):
        b = raw.strip()
        if not b:
            continue
        fence = b.count("```")
        if inblock:
            if fence % 2 == 1:
                inblock = False
            blocks.append(("other", b))
            continue
        if b.startswith("```"):
            if fence % 2 == 1:
                inblock = True
            blocks.append(("other", b))
        elif b[0] in "#|>" or b.startswith(("- ", "* ", "![", "---")):
            blocks.append(("other", b))
        else:
            blocks.append(("prose", re.sub(r"[*`\[\]]", "", b)))
    out = []
    for i, (kind, b) in enumerate(blocks):
        if kind != "prose":
            continue
        nxt = blocks[i + 1][1] if i + 1 < len(blocks) else ""
        n = len([x for x in re.split(r"(?<=[.!?])\s+", b) if len(x.strip()) > 3])
        out.append((b, n <= 1 and nxt.startswith(("```", "|"))))
    return out


def flow_report(path):
    paras = flow_paragraphs(path)
    body = [b for b, lead in paras if not lead]
    split = lambda b: [x.strip() for x in re.split(r"(?<=[.!?])\s+", b) if len(x.strip()) > 3]
    sents = [x for b, _ in paras for x in split(b)]
    if not body or not sents:
        print(f"{path}: 산문 없음")
        return False
    ends = collections.Counter()
    for x in sents:
        m = re.search(r"([가-힣]{2,5})[.!?]$", x)
        ends[m.group(1) if m else "기타"] += 1
    raw = io.open(path, encoding="utf-8").read()
    v = {
        "spp": st.mean(len(split(b)) for b in body),
        "plen": st.mean(len(b) for b in body),
        "short": len([x for x in sents if len(x) <= 20]) / len(sents) * 100,
        "conj": len([x for x in sents if re.match(r"(?:%s)[ ,]" % "|".join(FLOW_CONJ), x)]) / len(sents) * 100,
        "mean": st.mean(len(x) for x in sents),
        "top_end": ends.most_common(1)[0][1] / len(sents) * 100,
        "mark": len(re.findall("🔴|⚠️", raw)),
        "fat": len([b for b in body if len(b) > 250]),
        "long": len([x for x in sents if len(x) > 70]) / len(sents) * 100,
    }
    # 구조: 문단 지표를 다 맞추고도 뼈대가 예전 그대로일 수 있다(2026-10-07, ①편 1차 재작성이 그랬다.
    # 문단은 길어졌는데 표 6개·상자 6개가 설명을 대신하고 있었다). 참고 글은 표 0개, 질문 9번이다.
    chars = sum(len(b) for b in body)
    k = max(chars / 1000, 0.001)
    nocode = re.sub(r"```[\s\S]*?```", "", raw)
    v["tables"] = len(re.findall(r"^\|[-:| ]+\|\s*$", nocode, re.M)) / k
    v["boxes"] = len(re.findall(r"(?:^|\n\n)> ", nocode))
    v["ask"] = sum(b.count("?") for b in body)
    v["figs"] = (nocode.count("![") + len(re.findall(r"```text", raw))) / k
    v["enum"] = len(re.findall(r"첫째로|둘째로|셋째로|첫 번째로|두 번째로", nocode))
    lead = len(paras) - len(body)
    print(f"\n── {path}  [흐름]  문단 {len(body)}개 (+안내문 {lead}) · 문장 {len(sents)}")
    labels = [("spp", "문단당 문장 수", ""), ("plen", "문단 평균 길이", "자"), ("short", "20자 이하 문장", "%"),
              ("conj", "접속어로 시작", "%"), ("mean", "문장 평균", "자"), ("top_end", "최빈 종결어미", "%"),
              ("mark", "경고 표시(🔴⚠️)", "개"), ("tables", "표 (산문 천 자당)", "개"), ("boxes", "인용 상자", "개"),
              ("ask", "독자에게 던진 질문", "번"), ("figs", "그림 (천 자당)", "장"), ("enum", "첫째로·둘째로 나열", "번"),
              ("fat", "250자 넘는 문단", "개"), ("long", "70자 넘는 문장", "%")]
    ok = True
    for key, label, unit in labels:
        lo, hi = FLOW_TOL[key]
        bad = (lo is not None and v[key] < lo) or (hi is not None and v[key] > hi)
        ok = ok and not bad
        base = f"참고 {FLOW_BASE[key]:>5.1f}" if key in FLOW_BASE else " " * 10
        rng = f"{'' if lo is None else lo}~{'' if hi is None else hi}"
        print(f"   {label:<16}{v[key]:>7.1f}{unit:<2} {base}  허용 {rng:<10} {'🔴' if bad else '✅'}")
    thin = sorted((b for b in body if len(split(b)) <= 2), key=len)[:3]
    if v["spp"] < FLOW_TOL["spp"][0] and thin:
        print("   🔴 문단이 얇다. 생각 하나를 서너 문장에 걸쳐 푼다. 가장 얇은 문단:")
        for b in thin:
            print(f"        [{len(b):>3}자] {b[:60]}")
    if v["short"] > FLOW_TOL["short"][1]:
        print("   🔴 짧은 단정문이 많다. 앞뒤 문장에 이어 붙인다. 예:")
        for x in [x for x in sents if len(x) <= 20][:4]:
            print(f"        {x}")
    if v["fat"] > FLOW_TOL["fat"][1] or v["long"] > FLOW_TOL["long"][1]:
        print("   🔴 길게 썼다. 문장을 늘리지 말고 나눈다. 긴 것부터:")
        for b in sorted((b for b in body if len(b) > 250), key=len, reverse=True)[:3]:
            print(f"        [문단 {len(b):>3}자] {b[:50]}")
        for x in sorted((x for x in sents if len(x) > 70), key=len, reverse=True)[:3]:
            print(f"        [문장 {len(x):>3}자] {x[:50]}")
    return ok


SHELL_LANGS = {"bash", "sh", "zsh", "shell", "console"}


def _unquoted(line):
    """따옴표 밖의 글자만 남기고, 따옴표 안은 공백으로 지운다. 위치는 그대로 둔다."""
    out, q = [], None
    for i, ch in enumerate(line):
        if q:
            out.append(" ")
            if ch == q and (q == "'" or line[i - 1] != "\\"):
                q = None
        elif ch in "'\"":
            q = ch
            out.append(" ")
        else:
            out.append(ch)
    return "".join(out)


def shell_issues(path):
    """독자가 macOS 기본 셸(zsh)에 그대로 붙여 넣으면 깨지는 줄을 찾는다 (2026-12-03, ⑭편 QA).

    zsh 는 interactivecomments 가 꺼져 있어, 명령 뒤의 `# 설명` 이 주석이 아니라 인자로 넘어간다.
    따옴표 없는 `<본인 이메일>` 같은 자리표시는 리다이렉트로 읽힌다.
    heredoc 안은 셸이 해석하지 않으므로 건너뛴다.
    """
    issues, lang, end = [], None, None
    for n, line in enumerate(io.open(path, encoding="utf-8"), 1):
        line = line.rstrip("\n")
        fence = re.match(r"^\s*```(\w*)", line)
        if fence and end is None:
            lang = None if lang is not None else (fence.group(1).lower() or "")
            continue
        if lang not in SHELL_LANGS:
            continue
        if end is not None:
            if line.strip() == end:
                end = None
            continue
        if line.lstrip().startswith("#"):
            continue  # 한 줄 전체 주석은 zsh 가 '#: command not found' 만 찍고 넘어간다
        bare = _unquoted(line)
        doc =re.search(r"<<-?\s*'?\"?(\w+)", line)
        if doc:
            end = doc.group(1)
        if re.search(r"\S\s+#", bare):
            issues.append((n, "줄 끝 # 주석", line.strip()))
        for m in re.finditer(r"(?<![<\d])<(?![<(\s])[^<>\n]+>", bare):
            issues.append((n, "따옴표 없는 <자리표시>", m.group(0)))
    return issues


def shell_report(path):
    issues = shell_issues(path)
    if not issues:
        print(f"   ✅ 셸 블록 ({path}): zsh 에 그대로 붙여 넣어도 깨지는 줄 없음")
        return True
    print(f"   🔴 셸 블록: zsh 에 붙여 넣으면 깨지는 줄 {len(issues)}개. 설명은 문단으로, 자리표시는 따옴표 안으로:")
    for n, kind, text in issues:
        print(f"        {path}:{n}  [{kind}]  {text[:70]}")
    return False


if __name__ == "__main__":
    args = sys.argv[1:]
    if not args:
        print(__doc__)
        sys.exit(2)
    if args[0] == "--flow":
        sys.exit(0 if all([flow_report(a) and shell_report(a) for a in args[1:]]) else 1)
    if args[0] == "--shell":
        sys.exit(0 if all([shell_report(a) for a in args[1:]]) else 1)
    if args[0] == "--baseline":
        baseline(args[1])
        sys.exit(0)
    sys.exit(0 if all(report(a) for a in args) else 1)
