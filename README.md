# 📋 FormReady - Image Optimizer

**Get your images form-ready in seconds!**

Resize, compress, and optimize images for government forms, job applications, and online portals.

🌐 **Live:** [formready.in](https://formready.in)

---

## ✨ Features

| Feature | Description |
|---------|-------------|
| 📦 **Compress** | Reduce image size for upload limits |
| 📈 **Expand** | Increase size for minimum requirements |
| 📐 **Resize** | Change dimensions (px, cm, inches) |
| 🔄 **Combo** | Resize + Compress in one step |

### Privacy First
- 🔒 **100% client-side** - Images NEVER leave your device
- 🗑️ **No uploads** - Everything processed in your browser
- ❌ **No tracking** - Zero data collection

---

## 🏗️ Architecture

**Pure static website with client-side processing:**

```
formready/
├── frontend/                    # 🎨 The entire application
│   ├── index.html               # Main HTML page
│   ├── css/
│   │   └── styles.css           # Premium design system
│   └── js/
│       ├── app.js               # Main controller
│       ├── ui.js                # UI components
│       ├── imageProcessor.js    # Canvas API processing
│       └── processorFactory.js  # Backend-ready abstraction
```

### Backend-Ready Design

The `processorFactory.js` allows easy switching to server-side processing:

```javascript
// Current: Client-side (free, private)
const USE_SERVER = false;

// Future: Server-side (for advanced features)
const USE_SERVER = true;
```

---

## 🚀 Quick Start

### Option 1: Just Open in Browser
```bash
# Simply open the HTML file!
open frontend/index.html
```

### Option 2: Local Server (for development)
```bash
# Python 3
python -m http.server 8000 --directory frontend
# Visit http://localhost:8000

# Or Node.js
npx serve frontend
# Visit http://localhost:3000
```

---

## ☁️ Deployment

### Free Hosting Options

| Platform | Cost | Setup |
|----------|------|-------|
| **GitHub Pages** | Free | Push to repo, enable Pages |
| **Netlify** | Free | Drag & drop `frontend/` folder |
| **Vercel** | Free | Connect repo |
| **Cloudflare Pages** | Free | Connect repo |

### Deploy to GitHub Pages

```bash
# 1. Create repo on GitHub
# 2. Push code
git add .
git commit -m "Initial commit"
git push origin main

# 3. Go to Settings > Pages > Source: main branch, /frontend folder
```

### Deploy to Netlify

1. Go to [netlify.com](https://netlify.com)
2. Drag & drop the `frontend/` folder
3. Done! Get your URL instantly

---

## 🔮 Future Backend (When Needed)

When you need server-side processing for advanced features:

1. Create `backend/` folder with FastAPI
2. Implement `ServerProcessor` class
3. Set `USE_SERVER = true` in `processorFactory.js`

See `processorFactory.js` for the template.

---

## 📦 Tech Stack

- **Frontend:** Pure HTML, CSS, JavaScript
- **Processing:** Canvas API (browser-native)
- **No Dependencies:** Zero npm packages, no build step
- **Hosting:** Any static file server

---

## 📄 License

MIT License - Feel free to use and modify!

---

**📋 FormReady** — Get your images form-ready in seconds!

🔒 100% Private • ⚡ Instant • 🆓 Free Forever

[formready.in](https://formready.in)
