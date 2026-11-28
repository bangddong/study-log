# -*- coding: utf-8 -*-
"""AWS EKS 실습기 ⑭편 Anim.12.

Anim.12  지우는 순서는 만든 순서의 반대입니다   (쿠버네티스 → 2-cluster → 1-network → 0-bootstrap → 청구서)

상자 사슬은 anim06-08.py 의 chain() 을 그대로 쓴다. 움직이는 방식과 제약은 anim01-cost-states.py 의 머리말과 같다.

실행:
  python3 scripts/figures/aws-eks/anim12.py             # 본편
  python3 scripts/figures/aws-eks/anim12.py --frames D  # 다 그려진 상태의 정지 PNG
"""
import importlib.util, io, os, subprocess, sys

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("anim0608", os.path.join(_here, "anim06-08.py"))
_base = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_base)
chain, INK, OK, HOT, W = _base.chain, _base.INK, _base.OK, _base.HOT, _base.W


def anim12(static=False):
    steps = [
        ("쿠버네티스를 비웁니다", "Ingress·PVC 를 먼저 지웁니다", INK),
        ("2-cluster를 부숩니다", "실습 때마다 하던 그 destroy 입니다", INK),
        ("1-network를 부숩니다", "무료라서 남겨 둔 VPC 를 이제 지웁니다", INK),
        ("0-bootstrap을 부숩니다", "막아 둔 디스크와 state 버킷을 풉니다", HOT),
        ("청구서로 확인합니다", "이틀 뒤 하루 사용액이 0 인지 봅니다", OK),
    ]
    return chain(steps,
                 "쿠버네티스 쪽을 비우고 2-cluster, 1-network, 0-bootstrap 순서로 부순 뒤 청구서로 확인합니다",
                 "지우는 순서는 만든 순서의 반대입니다",
                 "오래 살게 만든 층일수록 나중에, 손이 더 가게 지워집니다",
                 "넷째 칸은 일부러 지우기 어렵게 만든 층입니다. 다섯째 칸은 명령이 아니라 날짜가 지나야 끝납니다.",
                 static)


if __name__ == "__main__":
    base = "static/images/aws-eks/"
    jobs = (("anim12-teardown-order", anim12),)
    if "--frames" in sys.argv:
        out = sys.argv[sys.argv.index("--frames") + 1]
        for name, fn in jobs:
            p = f"{out}/{name}.svg"
            io.open(p, "w", encoding="utf-8").write(fn(static=True))
            subprocess.run(["rsvg-convert", "-w", str(W), p, "-o", p.replace(".svg", ".png")], check=True)
    else:
        for name, fn in jobs:
            io.open(base + name + ".svg", "w", encoding="utf-8").write(fn())
    print("done")
