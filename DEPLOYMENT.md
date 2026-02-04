# Deployment Guide: GitHub + Hugging Face

## Part 1: Push to GitHub

### Step 1: Create GitHub Repository
1. Go to [github.com/new](https://github.com/new)
2. Name: `ai-debate-platform` (or your choice)
3. Set to **Public**
4. Do NOT initialize with README (you already have one)
5. Click **Create repository**

### Step 2: Push Your Code
Open terminal in your project folder and run:

```bash
cd D:\cvr\ai_debate_withFAstAPI

# Initialize git (if not already)
git init

# Add all files
git add .

# Commit
git commit -m "Initial commit: AI Debate Platform"

# Add remote (replace YOUR_USERNAME with your GitHub username)
git remote add origin https://github.com/YOUR_USERNAME/ai-debate-platform.git

# Push
git branch -M main
git push -u origin main
```

### Step 3: Verify
Your code should now be on GitHub at `https://github.com/YOUR_USERNAME/ai-debate-platform`

---

## Part 2: Deploy to Hugging Face Spaces

### Step 1: Create Hugging Face Account
- Sign up at [huggingface.co/join](https://huggingface.co/join) if needed

### Step 2: Create a New Space
1. Go to [huggingface.co/spaces](https://huggingface.co/spaces)
2. Click **Create new Space**
3. Fill in:
   - **Space name:** `ai-debate-platform`
   - **License:** MIT
   - **Select SDK:** **Gradio**
   - **Space hardware:** CPU basic (free)
4. Click **Create Space**

### Step 3: Push Code to Hugging Face
Two options:

**Option A: Push from your local repo (recommended)**
```bash
cd D:\cvr\ai_debate_withFAstAPI

# Add HF as a second remote
git remote add hf https://huggingface.co/spaces/YOUR_HF_USERNAME/ai-debate-platform

# Push to HF (use main branch)
git push hf main
```

**Option B: Clone from GitHub on HF**
1. In your HF Space, click "Files" → "Add file" → "Upload files"
2. Or use HF CLI to clone your GitHub repo and push

### Step 4: Add Groq API Key (Required)
1. In your HF Space, go to **Settings** (gear icon)
2. Scroll to **Repository secrets** or **Variables**
3. Add variable:
   - **Key:** `GROQ_API_KEY`
   - **Value:** Your Groq API key from [console.groq.com](https://console.groq.com)
4. Save

### Step 5: Wait for Build
- HF will automatically build and run your Space
- Check the **Logs** tab for any errors
- Your app will be at: `https://huggingface.co/spaces/YOUR_USERNAME/ai-debate-platform`

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| HF build fails | Check requirements.txt, ensure all deps are pinned |
| "GROQ_API_KEY not configured" | Add it in Space Settings → Variables |
| ModuleNotFoundError | Ensure backend/ and frontend/ folders are in the repo |
