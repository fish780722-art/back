# 部署成公開網址

目標：讓任何電腦、手機、平板只要打開網址就能使用，不需要安裝 Python。

## 推薦方案：Streamlit Community Cloud

這個專案是 Streamlit app，最短部署路線是 Streamlit Community Cloud。

### 需要準備

- GitHub 帳號
- Streamlit Community Cloud 帳號
- 一個 GitHub repository，內容包含：
  - `app.py`
  - `requirements.txt`
  - `.streamlit/config.toml`
  - `runtime.txt`

### 步驟

1. 把本專案上傳到 GitHub repository。
2. 打開 Streamlit Community Cloud：

```text
https://share.streamlit.io/
```

3. 使用 GitHub 登入。
4. 選 `New app`。
5. Repository 選你的 GitHub repository。
6. Branch 選 `main`。
7. Main file path 填：

```text
app.py
```

8. 按 Deploy。

部署完成後會得到類似下面的網址：

```text
https://你的-app-name.streamlit.app
```

之後任何電腦只要打開這個網址就能使用。

## 備用方案：Render

Render 適合用 Docker 部署，本專案已包含：

- `Dockerfile`
- `render.yaml`

### 步驟

1. 把本專案上傳到 GitHub repository。
2. 打開 Render：

```text
https://render.com/
```

3. 選 `New Web Service`。
4. 連接 GitHub repository。
5. Environment 選 `Docker`。
6. 部署完成後，Render 會提供公開網址。

## 重要注意

### 啟用參數方案同步

1. 在 Supabase SQL Editor 執行 `sql/backtest_presets.sql` 一次。
2. 建立專用 PostgreSQL 登入角色，授予 `backtest_presets_app` 群組角色。部署連線請使用這個受限帳號。不要使用資料表擁有者、`postgres` 或可略過 RLS 的帳號。

   ```sql
   CREATE ROLE backtest_presets_login LOGIN PASSWORD 'REPLACE_WITH_RANDOM_PASSWORD'
       NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS;
   GRANT backtest_presets_app TO backtest_presets_login;
   ```

3. 在 Google Auth Platform 建立 Web OAuth 用戶端，將 App 的完整網址加上 `/oauth2callback` 登錄為授權回呼 URI。
4. 將下列設定填入 Streamlit Community Cloud 的 App Settings → Secrets。本機則填入 Git 已忽略的 `.streamlit/secrets.toml`。

```toml
[auth]
redirect_uri = "https://YOUR-APP.streamlit.app/oauth2callback"
cookie_secret = "REPLACE_WITH_RANDOM_SECRET"
client_id = "GOOGLE_CLIENT_ID"
client_secret = "GOOGLE_CLIENT_SECRET"
server_metadata_url = "https://accounts.google.com/.well-known/openid-configuration"

[presets]
dsn = "host=DB_HOST port=5432 dbname=postgres user=APP_LOGIN password=APP_PASSWORD sslmode=require"
```

可使用 Supabase 的 Session pooler 連線資訊，並將帳號換成專用登入角色對應的 pooler 帳號。App 以 Google 帳號識別碼隔離方案。手機與電腦使用同一帳號時，重新開啟頁面即可取得最新清單。載入後需手動執行回測。尚未配置 Secrets 時，一般回測仍可使用。

- yfinance 需要連線 Yahoo Finance，部署平台必須允許外部網路。
- 免費平台可能會休眠，第一次打開可能需要等幾十秒。
- GitHub Pages 不能直接部署 Streamlit，因為 Streamlit 需要 Python server。

