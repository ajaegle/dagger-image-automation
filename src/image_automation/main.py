from typing import Annotated
from urllib.parse import urlparse

from dagger import Secret, dag, function, object_type
from typing_extensions import Doc


def _validate_repo_url(repo_url: str) -> None:
    if not repo_url:
        raise ValueError("repo_url must not be empty")

    parsed = urlparse(repo_url)
    if parsed.scheme != "https":
        raise ValueError("repo_url must use https")
    if parsed.username is not None or parsed.password is not None:
        raise ValueError("repo_url must not contain embedded credentials")
    if not parsed.netloc or not parsed.path:
        raise ValueError("repo_url must be a valid https git URL")


def _validate_non_empty(name: str, value: str) -> None:
    if not value:
        raise ValueError(f"{name} must not be empty")


@object_type
class ImageAutomation:
    @function
    async def update_env_and_push(
        self,
        repo_url: Annotated[
            str,
            Doc("HTTPS Git repo URL, for example https://github.com/ajaegle/example-repo.git"),
        ],
        branch: Annotated[str, Doc("Branch to update")] = "main",
        *,
        git_username: Annotated[str, Doc("Git username for HTTPS auth")],
        git_pat: Annotated[Secret, Doc("Git personal access token")],
        env_file_path: Annotated[str, Doc("Relative path to the target .env file in the repo")],
        update: Annotated[list[str], Doc("Repeated KEY=VALUE entries, same format as envupdate")],
        commit_message: Annotated[str, Doc("Git commit message")] = "chore: update env image versions",
        author_name: Annotated[str, Doc("Git commit author name")],
        author_email: Annotated[str, Doc("Git commit author email")],
    ) -> str:
        """
        Clone an HTTPS repository, update one env file, commit the change, and push it.
        """
        _validate_repo_url(repo_url)
        _validate_non_empty("branch", branch)
        _validate_non_empty("git_username", git_username)
        _validate_non_empty("env_file_path", env_file_path)
        _validate_non_empty("commit_message", commit_message)
        _validate_non_empty("author_name", author_name)
        _validate_non_empty("author_email", author_email)

        repo = dag.gitclient().clone(
            repo=repo_url,
            username=git_username,
            password=git_pat,
            ref=branch,
        )
        updated_worktree = dag.envupdate().update_file(
            directory=repo.worktree(),
            env_file_path=env_file_path,
            update=update,
        )
        committed_repo = (
            repo.update_worktree(updated_worktree)
            .add_all()
            .commit(
                message=commit_message,
                username=author_name,
                email=author_email,
            )
        )
        return await committed_repo.push(branch=branch)
