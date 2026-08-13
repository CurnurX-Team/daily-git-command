# Daily Git Command

매일 Git 명령어 학습 내용을 생성해 Discord 웹후크로 전송합니다. Cursor Agent 모델은 `grok-4.6`을 사용합니다.

## 최초 설정

```bash
cd /home/ubuntu/projects/curnurx-daily/daily-git-command
python3 -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -r requirements.txt
```

`.env` 파일에 Cursor API 키와 Discord 웹후크 URL을 입력합니다.

```dotenv
CURSOR_API_KEY=your_cursor_api_key
MH_WEBHOOK_URL=https://discord.com/api/webhooks/your_webhook_id/your_webhook_token
```

수동 실행:

```bash
./run_daily.sh
```

실행 로그는 `logs/run_daily.log`에 기록됩니다.

## Cron 등록

실행 권한을 부여한 뒤 crontab을 엽니다.

```bash
chmod +x /home/ubuntu/projects/curnurx-daily/daily-git-command/run_daily.sh
crontab -e
```

아래 항목을 추가하면 서버의 로컬 시간 기준 매일 정오(12:00)에 실행됩니다.

```cron
0 12 * * * /home/ubuntu/projects/curnurx-daily/daily-git-command/run_daily.sh
```
