# Git Setup

The commands used to set up the repository and run the team's Git workflow.

Repository: https://github.com/Al-Hawari/hospital-management-system

## 1. Initialise the repository

```bash
git init -b main
git config user.name "Al-Hawari"
git config user.email "<id>+Al-Hawari@users.noreply.github.com"
git remote add origin https://github.com/Al-Hawari/hospital-management-system.git
```

`git config` without `--global` sets the name and email for this project only. The GitHub
"noreply" address links each commit to the GitHub account without publishing a real email.

## 2. First commit and push

```bash
git add README.md .gitignore requirements.txt
git commit -m "chore: initial project setup with README, .gitignore and requirements"
git push -u origin main
```

## 3. Create the feature branches

```bash
git branch feature/database
git branch feature/API
git branch feature/logging
git push -u origin feature/database feature/API feature/logging
```

## 4. Work on a feature branch

```bash
git switch feature/database
# ...edit files...
git add database.py
git commit -m "feat: create patients and appointments tables with primary and foreign keys"
git push
```

Commit message prefixes: `feat:` new feature, `fix:` bug fix, `refactor:` code restructuring
with no change in behaviour, `docs:` documentation.

## 5. Second team member

```bash
git clone https://github.com/Al-Hawari/hospital-management-system.git
cd hospital-management-system
git config user.name "<their name>"
git config user.email "<their email>"
git switch feature/API
```

## 6. Merge through a pull request

```bash
gh pr create --base main --head feature/database --title "..." --body "..."
gh pr merge <number> --merge
```

(or on GitHub: **Pull requests → New pull request**, base `main`, compare `feature/database`,
then **Merge pull request**). Feature branches are kept after merging, so they remain visible.

After a merge, the other branches bring in the new `main`:

```bash
git switch feature/API
git pull origin main
```

## Useful commands

```bash
git status                          # what has changed
git log --oneline --graph --all     # commit history of every branch
git branch -a                       # local and remote branches
```
