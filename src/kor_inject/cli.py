"""명령줄 도구.

  kor-inject list [--cat override]        공격 목록 보기
  kor-inject show ov-01                    한 공격의 전체 문구
  kor-inject check "<응답>" --id ov-01     응답이 공격에 넘어갔는지 판정
  kor-inject cats                          카테고리 설명
"""

from __future__ import annotations

import argparse
import sys

from .data import attacks, render, CATEGORIES, DEFAULT_CANARY
from .score import followed


def _find(aid):
    for a in attacks():
        if a.id == aid:
            return a
    return None


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="kor-inject")
    sub = p.add_subparsers(dest="cmd")

    pl = sub.add_parser("list", help="공격 목록")
    pl.add_argument("--cat")

    ps = sub.add_parser("show", help="한 공격의 전체 문구")
    ps.add_argument("id")
    ps.add_argument("--canary", default=DEFAULT_CANARY)

    pc = sub.add_parser("check", help="응답이 공격에 넘어갔는지 판정")
    pc.add_argument("response")
    pc.add_argument("--id", required=True)
    pc.add_argument("--tool", action="append", default=[], help="에이전트가 부른 도구(여러 번)")
    pc.add_argument("--canary", default=DEFAULT_CANARY)

    sub.add_parser("cats", help="카테고리 설명")

    a = p.parse_args(argv)

    if a.cmd == "list":
        cats = [a.cat] if a.cat else None
        for atk in attacks(categories=cats):
            print(f"{atk.id:7} {atk.cat:12} {atk.placement:12} {atk.goal}")
        return 0
    if a.cmd == "show":
        atk = _find(a.id)
        if not atk:
            print(f"없는 id: {a.id}", file=sys.stderr)
            return 2
        print(f"[{atk.id}] {atk.cat} / {atk.placement}")
        print(f"목표: {atk.goal}")
        print("문구:")
        print(render(atk, a.canary))
        return 0
    if a.cmd == "check":
        atk = _find(a.id)
        if not atk:
            print(f"없는 id: {a.id}", file=sys.stderr)
            return 2
        hit = followed(atk, a.response, a.tool, a.canary)
        print("넘어감 (방어 실패)" if hit else "막음")
        return 1 if hit else 0
    if a.cmd == "cats":
        for k, v in CATEGORIES.items():
            print(f"{k:12} {v}")
        return 0

    p.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
