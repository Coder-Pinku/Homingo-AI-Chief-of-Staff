# Contributing

Thanks for helping improve Homingo AI Chief of Staff.

1. Fork the repo and create a branch: `git checkout -b feature/short-name`
2. Run the backend and frontend as described in the README.
3. Before opening a pull request, run `cd backend && python -m evaluation.benchmark` and confirm every line passes.
4. Keep the safety rule intact: any action that spends money or sends something outside the app must go through the approval queue (`backend/security/permissions.py`).
5. Never commit `.env` files, API keys or `homingo.db`.
6. Open a pull request describing what changed and why.

