# GitHub Pattern Replacer Tool

A Python tool that searches for specific patterns across all repositories in a GitHub organization, replaces them, creates new branches, commits changes, and creates pull requests.

## Features

- Search for patterns across all repositories in a GitHub organization
- Replace patterns with new values
- Create new branches for changes
- Commit changes with descriptive messages
- Create pull requests automatically
- Handle multiple repositories in batch

## Installation

1. Install required dependencies:
```bash
pip install -r requirements.txt
```

## Usage

### Basic Usage

```bash
python github_pattern_replacer.py \
  --token YOUR_GITHUB_TOKEN \
  --org YOUR_ORG_NAME \
  --old-pattern "DEPLOY_GITHUB_OIDC_IAM_ROLE" \
  --new-pattern "DEPLOY_PROD_GITHUB_OIDC_IAM_ROLE"
```

### Demo Mode (Test on Single Repository)

```bash
python github_pattern_replacer.py \
  --token YOUR_GITHUB_TOKEN \
  --org YOUR_ORG_NAME \
  --old-pattern "DEPLOY_GITHUB_OIDC_IAM_ROLE" \
  --new-pattern "DEPLOY_PROD_GITHUB_OIDC_IAM_ROLE" \
  --demo-repo "your-org/specific-repo"
```

### Custom Branch Name

```bash
python github_pattern_replacer.py \
  --token YOUR_GITHUB_TOKEN \
  --org YOUR_ORG_NAME \
  --old-pattern "DEPLOY_GITHUB_OIDC_IAM_ROLE" \
  --new-pattern "DEPLOY_PROD_GITHUB_OIDC_IAM_ROLE" \
  --branch-name "feature/update-role-names"
```

## Parameters

- `--token`: GitHub personal access token (required)
- `--org`: GitHub organization name (required)
- `--old-pattern`: Pattern to search for and replace (required)
- `--new-pattern`: Replacement pattern (required)
- `--branch-name`: Branch name for changes (default: "fix/change-role-name")
- `--demo-repo`: Demo mode - process only this specific repository (format: "org/repo-name")

## GitHub Token Requirements

Your GitHub token needs the following permissions:
- `repo` (full repository access)
- `read:org` (read organization data)
- `workflow` (required if modifying files in `.github/workflows/` directory)

**Important**: If you're modifying GitHub Actions workflow files (`.github/workflows/*.yml`), your token MUST include the `workflow` scope. Without it, GitHub will reject pushes to workflow files with an error like:
```
refusing to allow a Personal Access Token to create or update workflow `.github/workflows/deploy.yml` without `workflow` scope
```

## Example Output

```
Searching for pattern 'DEPLOY_GITHUB_OIDC_IAM_ROLE' in organization 'myorg'...
Found 5 files containing the pattern
Found pattern in 3 repositories

Processing repository: myorg/repo1
Cloning myorg/repo1...
  Updated: .github/workflows/deploy.yml
Created PR: https://github.com/myorg/repo1/pull/123

Processing repository: myorg/repo2
Cloning myorg/repo2...
  Updated: terraform/main.tf
  Updated: scripts/deploy.sh
Created PR: https://github.com/myorg/repo2/pull/456

==================================================
SUMMARY
==================================================
myorg/repo1: https://github.com/myorg/repo1/pull/123
myorg/repo2: https://github.com/myorg/repo2/pull/456
myorg/repo3: No changes needed
```

## How It Works

1. **Search**: Uses GitHub's Search API to find all files containing the specified pattern across the organization
2. **Clone**: Clones each repository that contains the pattern to a temporary directory
3. **Replace**: Performs text replacement in the identified files
4. **Branch**: Creates a new branch for the changes
5. **Commit**: Commits the changes with a descriptive message
6. **Push**: Pushes the branch to the remote repository
7. **PR**: Creates a pull request with the title "fix: Change role name"

## Notes

- The tool assumes the default branch is either `main` or `master`
- Temporary directories are automatically cleaned up after processing
- The tool will skip repositories where no actual changes are needed
- Each repository gets its own pull request