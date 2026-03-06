# Dagger Image Automation

This is a composition module that makes use of the dagger gitclient and envupdate modules to automate the process of
updating image versions in a repository.

```shell
dagger call image-automation apply \
    --repo-url https://github.com/user/repo.git \
    --branch the-branch-to-work-on \
    --git-username the-clone-user \
    --git-pat op://the/secret/reference \
    --env-file-path relative/path/to/.env \
    --update FIRST_KEY=first-value \
    --update SECOND_KEY=second-value \
    --commit-message "the optional message" \
    --author-name "the-commit-username" \
    --author-email "the-commit-email"
```
