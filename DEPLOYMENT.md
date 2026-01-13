# CyberSecurity Bot v5.0 - Deployment Guide

## Render Hosting Setup

### Step 1: Push to GitHub
```bash
git init
git add .
git commit -m "CyberSecurity Bot v5.0 - All Features"
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO.git
git branch -M main
git push -u origin main
```

### Step 2: Create Render Account
1. Go to https://render.com
2. Sign up with GitHub account
3. Authorize Render to access your repositories

### Step 3: Deploy on Render
1. Click "New +" → "Web Service"
2. Connect your GitHub repository
3. Configure:
   - **Name**: cybersecurity-bot
   - **Region**: Oregon (US West)
   - **Branch**: main
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `python bot.py`
   - **Plan**: Free

### Step 4: Environment Variables
Add these in Render Dashboard → Environment:
```
TELEGRAM_BOT_TOKEN=your_bot_token_here
ADMIN_IDS=your_telegram_id_here
RENDER_URL=https://your-app-name.onrender.com
```

### Step 5: Get Your Telegram ID
1. Message @userinfobot on Telegram
2. Copy your ID
3. Add it to ADMIN_IDS

### Step 6: Create Telegram Bot
1. Message @BotFather on Telegram
2. Send `/newbot`
3. Choose name and username
4. Copy the token
5. Add it to TELEGRAM_BOT_TOKEN

### Features Included:
✅ 70+ Commands
✅ Multi-Gateway CC Checking (Authorize.Net, PayPal, Square, Razorpay)
✅ Phishing Tools (8+ platforms)
✅ Exploitation Tools (Reverse Shells, Msfvenom)
✅ Encoding/WAF Bypass (Polyglot, Multi-layer)
✅ Advanced OSINT (Social, Phone, Email, Dark Web)
✅ Keep-Alive System (No 15-min sleep)
✅ Auto-deployment from GitHub

### Keep-Alive System:
The bot includes Flask server + self-ping mechanism to prevent Render's 15-minute sleep:
- Health endpoint: https://your-app.onrender.com/health
- Auto-pings every 14 minutes
- Keeps bot running 24/7 on free plan

### Note:
- Free plan has 750 hours/month (enough for 24/7 if optimized)
- Add your Render URL to RENDER_URL env variable
- Bot will automatically ping itself to stay awake

## Local Testing
```bash
set TELEGRAM_BOT_TOKEN=your_token
set ADMIN_IDS=your_id
python bot.py
```

## Troubleshooting:
- If bot sleeps: Check RENDER_URL is set correctly
- If commands fail: Check ADMIN_IDS matches your Telegram ID
- If deployment fails: Check requirements.txt has all dependencies
