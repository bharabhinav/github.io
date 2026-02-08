# abhinavbhargava.com — GitHub Pages mirror

This repository contains a static mirror of https://www.abhinavbhargava.com prepared for publishing via GitHub Pages.

Steps to publish:

1. Create a new GitHub repository (e.g., `abhinavbhargava.github.io`) or use an existing one.
2. In this repo's folder, initialize git and push to GitHub:

```bash
git init
git add .
git commit -m "Add site mirror for GitHub Pages"
git branch -M main
git remote add origin git@github.com:YOUR_USERNAME/REPO_NAME.git
git push -u origin main
```

3. On GitHub, open the repository Settings → Pages and enable Pages from the `main` branch (root). If you want to use the custom domain `abhinavbhargava.com`, keep the `CNAME` file (already present).

4. DNS: point your domain to GitHub Pages. Recommended records:
   - A records to GitHub's IPv4 addresses (if using an apex domain):
     - `185.199.108.153`
     - `185.199.109.153`
     - `185.199.110.153`
     - `185.199.111.153`
   - Or create a CNAME for `www` to `YOUR_USERNAME.github.io` and set an apex redirect if desired.

5. Wait for DNS propagation and GitHub Pages to publish (a few minutes to an hour).

Notes & next steps:
- This is a lightweight mirror: images, fonts, and some styles may still point to the original site; to fully host assets here, download them and update paths.
- If you want, I can:
  - Crawl and save site assets (images, CSS) and update paths.
  - Create a CI step to rebuild or sync changes automatically.
