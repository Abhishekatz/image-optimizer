# 🚀 Deploying FormReady

Complete guide to deploy FormReady to various free hosting platforms.

---

## Architecture

FormReady is a **100% static website** with client-side image processing.

```
┌─────────────────────────────────────────────────────┐
│                    Browser                           │
│   ┌─────────────────────────────────────────────┐   │
│   │              FormReady App                   │   │
│   │   ┌─────────────┐  ┌─────────────────────┐  │   │
│   │   │  index.html │  │  imageProcessor.js  │  │   │
│   │   │  styles.css │  │  (Canvas API)       │  │   │
│   │   │  app.js     │  │                     │  │   │
│   │   └─────────────┘  └─────────────────────┘  │   │
│   │                                              │   │
│   │         ⚡ All processing happens here       │   │
│   └─────────────────────────────────────────────┘   │
│                                                      │
│   Images NEVER leave the device - 100% private!     │
└─────────────────────────────────────────────────────┘
```

**No server required!** Just static file hosting.

---

## Free Hosting Options

| Platform | Cost | CDN | Custom Domain | SSL |
|----------|------|-----|---------------|-----|
| **GitHub Pages** | Free | ✅ | ✅ | ✅ |
| **Netlify** | Free | ✅ | ✅ | ✅ |
| **Vercel** | Free | ✅ | ✅ | ✅ |
| **Cloudflare Pages** | Free | ✅ | ✅ | ✅ |

---

## Deploy to GitHub Pages

### Step 1: Create Repository

```bash
cd d:\antigravity\project1

# Initialize git (if not done)
git init
git add .
git commit -m "Initial commit"

# Create repo on GitHub, then:
git remote add origin https://github.com/YOUR_USERNAME/formready.git
git push -u origin main
```

### Step 2: Enable GitHub Pages

1. Go to repository **Settings**
2. Click **Pages** in sidebar
3. Source: **Deploy from a branch**
4. Branch: **main** / **/frontend**
5. Click **Save**

### Step 3: Access Your Site

Your site will be live at:
`https://YOUR_USERNAME.github.io/formready`

---

## Deploy to Netlify (Easiest!)

### Option A: Drag & Drop

1. Go to [netlify.com](https://app.netlify.com/drop)
2. Drag the `frontend/` folder to the page
3. Done! Get instant URL

### Option B: Git Integration

1. Go to [netlify.com](https://netlify.com)
2. Click **Add new site** → **Import an existing project**
3. Connect GitHub and select repo
4. Build settings:
   - **Publish directory:** `frontend`
5. Click **Deploy**

---

## Deploy to Vercel

1. Go to [vercel.com](https://vercel.com/new)
2. Import your GitHub repository
3. Configure:
   - **Root Directory:** `frontend`
4. Click **Deploy**

---

## Custom Domain (formready.in)

### With Netlify

1. Go to **Site settings** → **Domain management**
2. Click **Add custom domain**
3. Enter `formready.in`
4. Add DNS records in GoDaddy:

| Type | Name | Value |
|------|------|-------|
| A | @ | `75.2.60.5` |
| CNAME | www | `YOUR-SITE.netlify.app` |

### With GitHub Pages

1. Go to repository **Settings** → **Pages**
2. Add custom domain: `formready.in`
3. Add DNS records in GoDaddy:

| Type | Name | Value |
|------|------|-------|
| A | @ | `185.199.108.153` |
| A | @ | `185.199.109.153` |
| A | @ | `185.199.110.153` |
| A | @ | `185.199.111.153` |
| CNAME | www | `YOUR_USERNAME.github.io` |

---

## Local Development

### Simple Python Server
```bash
cd d:\antigravity\project1
python -m http.server 8000 --directory frontend
# Visit http://localhost:8000
```

### Node.js
```bash
npx serve frontend
# Visit http://localhost:3000
```

### Just Open File
```bash
# Simply double-click frontend/index.html
# Works in most browsers!
```

---

## Future: Adding Backend

When you need server-side processing:

### 1. Create Backend Folder
```
project1/
├── frontend/          ← Existing
├── backend/           ← NEW
│   ├── main.py
│   └── services/
```

### 2. Implement ServerProcessor
See template in `frontend/js/processorFactory.js`

### 3. Switch to Server Mode
```javascript
// In processorFactory.js
const USE_SERVER = true;
```

### 4. Deploy Backend to Cloud Run
```bash
gcloud run deploy formready-api --source backend
```

---

## Troubleshooting

### Images Not Loading
- Make sure CORS is not blocking resources
- Use a local server instead of file:// protocol

### Processing Slow
- Large images (5MB+) may take a few seconds
- This is normal for client-side processing

### Format Not Supported
- Ensure image is PNG, JPEG, or WEBP
- Other formats need conversion first

---

**📋 FormReady** — formready.in
