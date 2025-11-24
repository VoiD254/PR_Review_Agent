import httpx
from app.core.schemas import GithubPRDiff


class GithubClient:
    BASE_URL = "https://api.github.com"

    def __init__(self, token: str):
        if not token:
            raise RuntimeError("GitHub token is required but missing.")
        
        self.headers = {
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github.v3+json"
        }

    async def fetch_pr_diff(self, repo: str, pr_number: int) -> GithubPRDiff:
        """
        Fetch PR metadata + diff in SAME AsyncClient session.
        """
        pr_url = f"{self.BASE_URL}/repos/{repo}/pulls/{pr_number}"

        async with httpx.AsyncClient() as client:
            # Fetch PR metadata
            resp = await client.get(pr_url, headers=self.headers)

            if resp.status_code == 404:
                raise RuntimeError("Repo or PR not found.")
            if resp.status_code == 401:
                raise RuntimeError("Invalid GitHub token.")
            if resp.status_code == 403:
                raise RuntimeError("Rate limit exceeded.")
            if resp.status_code >= 500:
                raise RuntimeError("GitHub server error.")

            pr_data = resp.json()
            diff_url = pr_data.get("diff_url")

            if not diff_url:
                raise RuntimeError("PR has no diff_url returned by GitHub.")

            # Fetch actual diff
            diff_resp = await client.get(diff_url, headers=self.headers)

            return GithubPRDiff(
                diff=diff_resp.text,
                source="github"
            )

    async def use_manual_diff(self, diff_text: str) -> GithubPRDiff:
        if not diff_text.strip():
            raise RuntimeError("Manual diff is empty.")
        
        return GithubPRDiff(diff=diff_text, source="manual")
