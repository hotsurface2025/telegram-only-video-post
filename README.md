# ExamWarriors Telegram-Only Video Post Bot

Telegram theke video ba message pathale, ta Gemini diye process kore Blogger e post hobe.
Run hobe GitHub Actions e proti 5 minutee.

## Tumi kivabe use korbe

### Rasta 1: Telegram diye
Telegram Bot ke video ba message pathao.
5 minute er modhye Blog e post hoye jabe.

## GitHub e Setup

1. Notun repo banao: `https://github.com/hotsurface2025/telegram-only-video-post`
2. Ei file gulo upload koro:
   - `bot.py`
   - `.github/workflows/telegram-video-post.yml`
   - `state.json` (khali file, vitore `{}`)
   - `requirements.txt`
   - `README.md`
   - `.gitignore`
3. Repo > Settings > Secrets and variables > Actions > New repository secret - ekhane gulo bosao:
   - `TELEGRAM_BOT_TOKEN` - BotFather theke pawa token
   - `GEMINI_API_KEY` - Google AI Studio er key
   - `BLOG_ID` - Blogger Dashboard > Settings e pabe
   - `BLOGGER_ACCESS_TOKEN` - Google OAuth Playground theke Blogger API v3 scope diye nebe
   - `GOOGLE_CLIENT_ID` - Google Cloud OAuth client ID
   - `GOOGLE_CLIENT_SECRET` - Google Cloud OAuth client secret
   - `GOOGLE_REFRESH_TOKEN` - Google OAuth refresh token (auto-refresh jonno)
4. Variable add koro:
   - `GEMINI_MODEL` - default `gemini-2.0-flash`

## Double post hobe na
- Telegram: `last_update_id` state.json e save thake
- Title duplicate hole skip kore

## File list
- bot.py
- .github/workflows/telegram-video-post.yml
- state.json
- requirements.txt
- .gitignore
- README.md