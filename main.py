"""매일 Git 학습 내용을 생성해 Discord 웹후크로 전송한다."""

from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

from cursor_sdk import Agent, AgentOptions, LocalAgentOptions, CursorAgentError

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent
REPORT_PATH = PROJECT_ROOT / "workspace" / "agent_002" / "report.md"
HISTORY_PATH = PROJECT_ROOT / "ReportHistory.md"

def get_options(api_key: str) -> AgentOptions:
    return AgentOptions(
        api_key=api_key,
        model="grok-4.6",
        local=LocalAgentOptions(cwd=str(PROJECT_ROOT)),
    )

def main() -> None:
    load_dotenv(PROJECT_ROOT / ".env")
    api_key = os.getenv("CURSOR_API_KEY")
    if not api_key:
        print("CURSOR_API_KEY is not set in .env", file=sys.stderr)
        sys.exit(1)

    webhook_url = os.getenv("MH_WEBHOOK_URL")
    if not webhook_url:
        print("MH_WEBHOOK_URL is not set in .env", file=sys.stderr)
        sys.exit(1)

    out = REPORT_PATH
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("",encoding="utf-8")
    #(
    #     "# [stub] agent_002 baseline no-op 리포트\n\n"
    #     "이 파일은 stub 이 남긴 더미입니다.\n\n"
    #     "실제 구현은 `agents/agent_002/` 에서 Cursor Agent 로 요약을 작성하고 "
    #     "WEBHOOK_URL 상수로 Discord(민형-웹후크-테스트)에 전송합니다.\n",
    #     encoding="utf-8",
    # )
    print(f"[stub] agent_002: wrote placeholder {out}", file=sys.stderr)

    options = get_options(api_key)
    history = HISTORY_PATH

    if not history.is_file():
        history.write_text("", encoding="utf-8")

    history_content = history.read_text(encoding="utf-8").strip()

    prompt = f"""
    주제: git에서 사용하는 명령어를 하루에 한 개씩 학습
    # 작성내용은 한국어로 작성할 것
    # git을 처음 사용하는 사람이 본다고 생각하고 기초적인 명령어부터 학습을 진행할 것
      명령어와 관련된 주제를 처음 다룰 시, 필요하다면 기초 배경지식을 우선 설명 후 아래 형식에 맞춰 학습을 진행할 것.

    # 만약 한번에 설명하기 힘든 명령어가 있다면 핵심이 되는 주제를 선택하고 해당 주제와 관련된 명령어들을 며칠에 나누어 설명할 것.

    # {history_content}을 참고하여 기존에 학습하지 않은 내용을 학습할 것
      만약 기존에 단계를 나누어 학습중인 단계가 있다면 해당 단계를 이어서 학습할 것
      단계를 나누어 학습중인 내용이 끝났다면 다시 새로운 내용을 학습할 것
      첨부되어있는 URL은 무시 할 것

    # 학습할 명령어와 관련해 추가적인 정보를 알 수 있는 URL이 있다면 링크를 첨부할 것.

    # 학습내용은 Discord에 올릴 예정이므로 모든 내용이 1800자 이하가 되도록 내용을 작성할 것

    # 필수내용
    (아래요소들을 단순 나열하지 말고, 디스코드 마크다운 형식을 사용하여 Header, unordered list, 들여쓰기 와 같은 기능들을 사용하여 가독성이 높아지도록 작성할 것, 코드 블럭사용 시 powershell 형식으로 작성할 것)
      ## n일차: 핵심 명령어 - 기능을 한 단어로 요약

      ## 배경지식 (배경지식: 필요하다면 기초 배경지식을 설명, 이전에 설명했거나 중복된 내용, 간단한 명령어라면 생략)
        - 본문1
          - 본문1-1
        - 본문2
        ...(생략)
        - 본문N

      ## 주제: 학습과 관련된 주제
        - 본문1
      
      ## 명령어: 학습할 명령어
        - 명령어
        - linux 명령어: 리눅스 표현

      ## 설명: 어느 상황에 사용되는가?
        - 본문1
          - 본문1-1
        - 본문2
        ...(생략)
        - 본문N

      ## 예시: 간단한 예시 코드(모든 내용을 코드 블럭 속에 작성할 것)
        ```코드블럭 시작
        1) 예시설명1
        코드1
        코드2
        ...(생략)

        2) 예시설명2
        코드1
        코드2
        ...(생략)
        ```코드블럭 종료

      ##(만약 학습이 며칠에 나누어 이루어 진다면) step: ("현재 진행 단계"/"총 단계")
      
      ##(만약 URL이 첨부되어있다면) 학습 URL: 첨부된 URL

      ## 오늘의 Quiz:(전에 학습한 내용이 있다면 아래 예시와 같은 Discord spoiler 형식을 사용해 이전 학습내용 중 하나에 대한 문제를 낼 것)
          (||git add||)

    결과 텍스트만 작성하여 
    {out}
    파일에 저장할 것
    """

    try:
        result = Agent.prompt(prompt, options)

        if result.status == "error":
            print("run failed", file=sys.stderr)
            print(f"error report: {result.result}", file=sys.stderr)
            sys.exit(1)
        

    except CursorAgentError as err:
        print(f"startup failed: {err.message}", file=sys.stderr)
        sys.exit(1)

    out_content = out.read_text(encoding="utf-8")

    if out_content.strip() == "":
        print("학습내용이 없습니다.", file=sys.stderr)
        sys.exit(1)

    # 웹후크 =========================================================================
    payload = {"content": f"{out_content[:1800]}"}
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        webhook_url,
        data=data,
        headers={
            "Content-Type": "application/json",
            "User-Agent": "hw_003-agent_002/1.0"
            },
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            print("status:", resp.status)
    except urllib.error.HTTPError as err:
        print("HTTP error:", err.code, err.read().decode("utf-8", errors="replace"))
        sys.exit(1)
    # ================================================================================

    # 학습내용 저장 =========================================================================
    append_block = (
        f"\n======================================================\n"
        f"{out_content}\n"
    )
    history.write_text(history_content + append_block, encoding="utf-8")
    # ================================================================================


if __name__ == "__main__":
    main()
