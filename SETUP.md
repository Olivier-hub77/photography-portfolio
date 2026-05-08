# 📷 Your Photography Portfolio — Setup Guide

Welcome! This guide walks you through every step to get your portfolio live on the internet.
No coding experience needed — just follow along.

---

## PART 1 — Organise Your Photos

### Step 1 · Create folders for your galleries

Inside the `Photo Website` folder (the same folder as `index.html`), create a folder called `photos`.
Inside `photos`, create one sub-folder for each of your galleries.

Your folder structure should look like this:

```
Photo Website/
├── index.html         ← the website (already done!)
├── SETUP.md           ← this guide
└── photos/
    ├── gallery1/      ← your first gallery
    ├── gallery2/      ← your second gallery
    └── gallery3/      ← your third gallery
```

You can rename `gallery1`, `gallery2`, `gallery3` to anything you like
(e.g. `travel`, `portraits`, `urban`) — just use lowercase letters and no spaces.

---

### Step 2 · Copy your photos into the folders

Copy the photos you want to show into each gallery folder.

**Tips for best results:**
- Rename your photos to simple names like `01.jpg`, `02.jpg`, `03.jpg` … (no spaces)
- Resize to about 2000px on the longest side — large files slow down the page
- Save as JPEG (.jpg) for the smallest file size
- One photo per gallery should be named `cover.jpg` — this is shown on the home page

---

### Step 3 · Edit `index.html` to list your photos

Open `index.html` in a text editor (TextEdit on Mac, or download the free app
**VS Code** from code.visualstudio.com — highly recommended).

Near the top you'll see a section that says:

```
✏️  YOUR PORTFOLIO SETTINGS — EDIT THIS SECTION
```

Change these values to match your galleries and photos:

**Your name and tagline:**
```
name: "Your Name",        ← change to your real name
tagline: "Photography",   ← change to whatever you like
bio: "A short sentence about yourself.",
```

**For each gallery**, update the `id`, `name`, `cover`, `description`, and list your photo files:

```javascript
{
    id: "travel",                         ← short word, no spaces (must match folder name)
    name: "Travel",                       ← shown to visitors
    cover: "photos/travel/cover.jpg",     ← home page thumbnail
    description: "Adventures abroad",    ← subtitle on the home page
    photos: [
        { file: "photos/travel/01.jpg", caption: "" },
        { file: "photos/travel/02.jpg", caption: "Paris at dawn" },
        { file: "photos/travel/03.jpg", caption: "" },
    ]
},
```

**To add a caption**, replace `""` with your text, e.g. `"Golden hour, Iceland"`.
**To add more galleries**, copy an entire `{ id: … }` block and paste it after the last one
(make sure there's a comma between each gallery block).

---

## PART 2 — Preview Your Site Locally

Before publishing, you can preview the site on your own computer.

1. Open the `Photo Website` folder in Finder
2. Double-click `index.html`
3. It will open in your browser

> Note: Cover images and photos won't show until you've added the actual image files
> to the `photos/` folders. Broken images appear as empty grey boxes — that's normal
> until you add the files.

---

## PART 3 — Publish to GitHub Pages

### Step 4 · Sign in to GitHub

Go to [github.com](https://github.com) and sign in to your account.

---

### Step 5 · Create a new repository

1. Click the **+** button in the top-right corner → **New repository**
2. Name it: `photography-portfolio` (or any name you like, no spaces)
3. Set visibility to **Public** (required for free GitHub Pages)
4. Leave all other settings as-is
5. Click **Create repository**

---

### Step 6 · Upload your files

On the new repository page:

1. Click **uploading an existing file** (or the "Upload files" button)
2. Drag your entire `Photo Website` folder contents into the upload area
   — that means `index.html`, `SETUP.md`, and the whole `photos/` folder
3. Scroll down and click **Commit changes**

> ⚠️  GitHub has a file size limit of 25 MB per file via the web uploader.
> If your photos are larger, resize them first (see Step 2).

---

### Step 7 · Enable GitHub Pages

1. In your repository, click **Settings** (top menu)
2. In the left sidebar, click **Pages**
3. Under "Source", choose **Deploy from a branch**
4. Set the branch to `main` and folder to `/ (root)`
5. Click **Save**

GitHub will show a message: *"Your site is live at…"*
It takes about 1–2 minutes. Your site URL will be:

```
https://YOUR-GITHUB-USERNAME.github.io/photography-portfolio/
```

---

## PART 4 — Updating Your Site Later

Whenever you want to add new photos or galleries:

1. Edit `index.html` on your computer (add photo names to the config)
2. Copy new photos into the right `photos/` sub-folder
3. Go to your GitHub repository
4. Upload the changed files (same as Step 6)
5. Changes appear live within a minute or two

---

## Troubleshooting

| Problem | Solution |
|---|---|
| Photos not showing | Check that the file name in `index.html` exactly matches the actual filename (case-sensitive!) |
| Site shows "404 Not Found" | Wait a few minutes after enabling GitHub Pages, then refresh |
| Cover photo not showing | Make sure `cover.jpg` is inside the correct gallery folder |
| Text looks wrong | Make sure you didn't accidentally delete a `"` or `,` while editing |

---

## Need help?

You can always come back to Claude and ask — just describe what's not working
and share the relevant part of your `index.html` config section.

Good luck with your portfolio! 🎉
