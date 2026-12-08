# -*- coding: utf-8 -*-
"""humanize-korean 시험기 Anim.1 · 질문 열 개 중 다섯이 평서문이 됐고, 셋을 되살렸습니다.

EKS 실습기 ③편(guardrails)의 질문 열 개가 세 장면을 지나며 어떻게 되는지 보여 준다.
  장면 1  원문           질문 10개
  장면 2  다듬은 뒤      5개가 평서문이 됨 (남은 질문 5개)
  장면 3  검토를 거친 뒤  3개를 되살림 (최종 질문 8개)

움직이는 방식과 제약은 scripts/figures/aws-eks/anim01-cost-states.py 머리말과 같다.
SVG 안의 CSS @keyframes 만 쓰고, 움직임을 줄인 독자에게는 장면 3 을 정지 화면으로 보여 준다.

🔴 질문 목록의 출처는 _workspace/2026-12-07-003-e8b6/ 의 01_input.txt(원문)·final_body.md(humanize-korean 출력)·
   after.md(발행본)에서 물음표로 끝나는 문장을 뽑아 대조한 것이다(2026-12-11). 여기서 따로 세지 않는다.

실행:
  python3 scripts/figures/humanize/anim01-questions.py             # 본편
  python3 scripts/figures/humanize/anim01-questions.py --frames D  # 장면별 정지 PNG (검수용)
"""
import io, os, subprocess, sys

W, H = 1120, 560
F = "-apple-system,'Apple SD Gothic Neo','Pretendard','Noto Sans KR',system-ui,sans-serif"
INK, SUB, LINE = "#16202b", "#5a6b7b", "#d9dfe5"
HOT, OFF, OK = "#d13212", "#9aa5b1", "#1d8102"

# (원문 질문, humanize-korean이 평서문으로 바꿨나, 검토에서 되살렸나)
QS = [
    ("이 파일을 잃어버리면 어떻게 될까요?",          False, False),
    ("이 코드의 state는 어디에 둬야 할까요?",        False, False),
    ("왜 굳이 코드로 만들까요?",                     True,  True),
    ("그대로 두면 어떤 일이 벌어질까요?",            False, False),
    ("$10을 넘기 전에는 어떨까요?",                  True,  False),
    ("어떻게 된 일일까요?",                          False, False),
    ("기존 모니터를 지우고 다시 만들어야 할까요?",   True,  True),
    ("왜 하필 $5일까요?",                            True,  False),
    ("가드레일을 만들었으니 이제 안심해도 될까요?",  False, False),
    ("임계값을 더 낮추면 되지 않을까요?",            True,  True),
]
SCENES = [
    (1, "원문",        "질문 10개"),
    (2, "다듬은 뒤",   "5개가 평서문이 됐습니다"),
    (3, "검토한 뒤",   "3개를 되살려 질문 8개"),
]


def count(scene):
    return sum(1 for _, lost, back in QS if scene == 1 or not lost or (scene == 3 and back))


def build(static=None):
    o = []; e = o.append
    e(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
      f'font-family="{F}" role="img" aria-label="질문 열 개 중 다섯 개를 humanize-korean이 평서문으로 바꿨고, 검토에서 세 개를 되살려 여덟 개가 남았습니다">')
    css = []
    if static is None:
        css.append("""
.s1,.s2,.s3,.q,.d,.g{animation-duration:12s;animation-iteration-count:infinite;animation-timing-function:ease-in-out}
@keyframes show1{0%,30%{opacity:1}36%,96%{opacity:0}100%{opacity:1}}
@keyframes show2{0%,30%{opacity:0}36%,63%{opacity:1}69%,100%{opacity:0}}
@keyframes show3{0%,63%{opacity:0}69%,96%{opacity:1}100%{opacity:0}}
@keyframes lostkept{0%,30%{opacity:1}36%,96%{opacity:0}100%{opacity:1}}
@keyframes lostback{0%,30%{opacity:1}36%,63%{opacity:0}69%,96%{opacity:1}100%{opacity:1}}
@keyframes dimkept{0%,30%{opacity:0}36%,96%{opacity:1}100%{opacity:0}}
@keyframes dimback{0%,30%{opacity:0}36%,63%{opacity:1}69%,100%{opacity:0}}
@keyframes green{0%,63%{opacity:0}69%,96%{opacity:1}100%{opacity:0}}
.s1{animation-name:show1}.s2{animation-name:show2;opacity:0}.s3{animation-name:show3;opacity:0}
.q.lk{animation-name:lostkept}.q.lb{animation-name:lostback}
.d.lk{animation-name:dimkept;opacity:0}.d.lb{animation-name:dimback;opacity:0}
.g{animation-name:green;opacity:0}
/* 움직임을 줄인 독자에게는 최종 상태인 장면 3 을 보여 준다 */
@media (prefers-reduced-motion:reduce){
  .s1,.s2,.s3,.q,.d,.g{animation:none}
  .s1,.s2{opacity:0}.s3{opacity:1}.q.lk{opacity:0}.d.lk{opacity:1}.q.lb{opacity:1}.d.lb{opacity:0}.g{opacity:1}
}""")
    else:
        css.append("".join(f".s{n}{{opacity:{1 if n == static else 0}}}" for n in (1, 2, 3)))
        lk_lost = static >= 2
        lb_lost = static == 2
        css.append(f".q.lk{{opacity:{0 if lk_lost else 1}}}.d.lk{{opacity:{1 if lk_lost else 0}}}")
        css.append(f".q.lb{{opacity:{0 if lb_lost else 1}}}.d.lb{{opacity:{1 if lb_lost else 0}}}")
        css.append(f".g{{opacity:{1 if static == 3 else 0}}}")
    e("<style>" + "".join(css) + "</style>")
    e(f'<rect width="{W}" height="{H}" rx="14" fill="#fff"/>')
    e(f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="14" fill="none" stroke="{LINE}"/>')
    e(f'<text x="44" y="62" font-size="25" font-weight="700" fill="{INK}">humanize-korean은 질문 다섯 개를 평서문으로 바꿨습니다</text>')
    e(f'<text x="44" y="92" font-size="14" fill="{SUB}">EKS 실습기 ③편의 질문 열 개입니다. 검토에서 셋은 되살리고, 평서문으로 읽어도 괜찮은 둘은 그대로 두었습니다</text>')

    # 장면 표시
    for n, label, _ in SCENES:
        x = 44 + (n - 1) * 190
        e(f'<rect x="{x}" y="118" width="176" height="34" rx="17" fill="#fff" stroke="{LINE}"/>')
        e(f'<text x="{x + 88}" y="140" font-size="14" fill="{SUB}" text-anchor="middle">{n}. {label}</text>')
        e(f'<g class="s{n}"><rect x="{x}" y="118" width="176" height="34" rx="17" fill="{INK}"/>'
          f'<text x="{x + 88}" y="140" font-size="14" font-weight="700" fill="#fff" text-anchor="middle">{n}. {label}</text></g>')

    # 질문 목록 (두 줄 다섯 칸)
    for i, (q, lost, back) in enumerate(QS):
        col, row = divmod(i, 5)
        x, y = 44 + col * 520, 182 + row * 58
        e(f'<rect x="{x}" y="{y}" width="500" height="46" rx="10" fill="#f6f8fa" stroke="{LINE}"/>')
        q_esc = q
        if not lost:
            e(f'<circle cx="{x + 24}" cy="{y + 23}" r="12" fill="{INK}"/>'
              f'<text x="{x + 24}" y="{y + 28}" font-size="15" font-weight="700" fill="#fff" text-anchor="middle">?</text>'
              f'<text x="{x + 48}" y="{y + 29}" font-size="16" fill="{INK}">{q_esc}</text>')
            continue
        cls = "lb" if back else "lk"
        # 질문으로 남아 있는 모습
        color = OK if back else INK
        e(f'<g class="q {cls}"><circle cx="{x + 24}" cy="{y + 23}" r="12" fill="{INK}"/>'
          f'<text x="{x + 24}" y="{y + 28}" font-size="15" font-weight="700" fill="#fff" text-anchor="middle">?</text>'
          f'<text x="{x + 48}" y="{y + 29}" font-size="16" fill="{INK}">{q_esc}</text></g>')
        if back:  # 되살린 표시 (장면 3)
            e(f'<g class="g"><rect x="{x}" y="{y}" width="500" height="46" rx="10" fill="none" stroke="{OK}" stroke-width="2"/>'
              f'<circle cx="{x + 24}" cy="{y + 23}" r="12" fill="{OK}"/>'
              f'<text x="{x + 24}" y="{y + 28}" font-size="15" font-weight="700" fill="#fff" text-anchor="middle">?</text>'
              f'<text x="{x + 488}" y="{y + 29}" font-size="13" font-weight="700" fill="{OK}" text-anchor="end">되살림</text></g>')
        # 평서문이 된 모습
        e(f'<g class="d {cls}"><circle cx="{x + 24}" cy="{y + 23}" r="12" fill="{OFF}"/>'
          f'<text x="{x + 24}" y="{y + 28}" font-size="15" font-weight="700" fill="#fff" text-anchor="middle">.</text>'
          f'<text x="{x + 48}" y="{y + 29}" font-size="16" fill="{OFF}" text-decoration="line-through">{q_esc}</text>'
          f'<text x="{x + 488}" y="{y + 29}" font-size="13" font-weight="700" fill="{HOT if back else OFF}" text-anchor="end">평서문</text></g>')

    # 아래 숫자
    for n, _, note in SCENES:
        e(f'<g class="s{n}"><text x="44" y="502" font-size="22" font-weight="700" fill="{INK}">남은 질문 {count(n)}개</text>'
          f'<text x="214" y="502" font-size="15" fill="{SUB}">{note}</text></g>')
    e(f'<text x="{W - 44}" y="538" font-size="11" fill="{SUB}" text-anchor="end">'
      f'질문 목록은 실제 원문·수정 결과·발행본에서 뽑았고, 작도는 AI가 코드로 했습니다.</text>')
    e("</svg>")
    return "\n".join(o)


if __name__ == "__main__":
    name = "anim01-questions"
    if "--frames" in sys.argv:
        out = sys.argv[sys.argv.index("--frames") + 1]
        os.makedirs(out, exist_ok=True)
        for n in (1, 2, 3):
            p = f"{out}/{name}-{n}.svg"
            io.open(p, "w", encoding="utf-8").write(build(static=n))
            subprocess.run(["rsvg-convert", "-w", str(W), p, "-o", p.replace(".svg", ".png")], check=True)
    else:
        io.open(f"static/images/humanize/{name}.svg", "w", encoding="utf-8").write(build())
    print("done")
