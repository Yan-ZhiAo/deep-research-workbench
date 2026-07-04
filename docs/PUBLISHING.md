# 发布到 GitHub

本地仓库提交完成后即可发布到 GitHub。

## 新建仓库

```powershell
gh repo create deep-research-workbench --public --source . --remote origin --push
```

## 绑定已有空仓库

```powershell
git remote add origin https://github.com/<your-user>/deep-research-workbench.git
git push -u origin main
```

## 推送前检查

```powershell
git status --ignored -sb
```

确认以下路径已被忽略，且不会进入提交：

- `backend/.env`
- `frontend/.env.local`
- `backend/notes/`
- `logs/`
- `.run/`
- `backend/.venv/`
- `frontend/node_modules/`
- `frontend/dist/`
- `__pycache__/`
