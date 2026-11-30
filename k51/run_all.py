# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MV2 of Munim, Inc. (mv2@munimtech.com)
# Made with AI agents working in MV2's name. Not yet checked by a human mathematician.
"""Run W driver51 workers in parallel and wait: python run_all.py W OUT_DIR"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    W, out = int(sys.argv[1]), sys.argv[2]
    ps = [subprocess.Popen([sys.executable, os.path.join(HERE, "driver51.py"), "--worker",
                            str(k), "--workers", str(W), "--out", out]) for k in range(W)]
    codes = [p.wait() for p in ps]
    print("worker exit codes:", codes)
    return max(codes)


if __name__ == "__main__":
    sys.exit(main())
