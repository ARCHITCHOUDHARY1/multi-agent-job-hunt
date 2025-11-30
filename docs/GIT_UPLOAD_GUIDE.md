# Git Upload Guide

This guide explains how to upload your local "Multi-Agent Job Hunt System" repository to a remote server like GitHub.

## Prerequisites
*   A GitHub account (or GitLab/Bitbucket).
*   Git installed locally (already verified).

## Steps

### 1. Create a New Repository
1.  Go to [GitHub.com](https://github.com) and log in.
2.  Click the **+** icon in the top right and select **New repository**.
3.  Name it `multi-agent-job-hunt` (or your preferred name).
4.  **Do not** initialize with README, .gitignore, or License (we already have them).
5.  Click **Create repository**.

### 2. Link Local Repository to Remote
Copy the URL of your new repository (e.g., `https://github.com/yourusername/multi-agent-job-hunt.git`).

Run the following commands in your terminal (Git Bash or PowerShell):

```bash
# Remove existing origin if it exists (optional, safe to run)
git remote remove origin

# Add the new remote
git remote add origin https://github.com/YOUR_USERNAME/multi-agent-job-hunt.git

# Verify the remote
git remote -v
```

### 3. Push Code
Push your local commits to the remote repository:

```bash
# Push to the main branch
git push -u origin main
```

*Note: If your default branch is `master`, use `git push -u origin master`.*

## Troubleshooting
*   **Permission Denied**: Ensure you are logged in to Git (`git config --global user.name` and `user.email`). You may need to set up an SSH key or use a Personal Access Token.
*   **Remote Already Exists**: Use `git remote set-url origin <new_url>` to update it.
