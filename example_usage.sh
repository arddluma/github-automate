#!/bin/bash

# Example usage script for GitHub Pattern Replacer Tool

# Set your GitHub token (you can also set this as an environment variable)
# export GITHUB_TOKEN="your_token_here"

# Example 1: Replace DEPLOY_GITHUB_OIDC_IAM_ROLE with DEPLOY_PROD_GITHUB_OIDC_IAM_ROLE
python github_pattern_replacer.py \
  --token "${GITHUB_TOKEN}" \
  --org "your-org-name" \
  --old-pattern "DEPLOY_GITHUB_OIDC_IAM_ROLE" \
  --new-pattern "DEPLOY_PROD_GITHUB_OIDC_IAM_ROLE"

# Example 2: Demo mode - test on single repository first
# python github_pattern_replacer.py \
#   --token "${GITHUB_TOKEN}" \
#   --org "your-org-name" \
#   --old-pattern "DEPLOY_GITHUB_OIDC_IAM_ROLE" \
#   --new-pattern "DEPLOY_PROD_GITHUB_OIDC_IAM_ROLE" \
#   --demo-repo "your-org-name/test-repo"

# Example 3: Custom branch name
# python github_pattern_replacer.py \
#   --token "${GITHUB_TOKEN}" \
#   --org "your-org-name" \
#   --old-pattern "OLD_ROLE_NAME" \
#   --new-pattern "NEW_ROLE_NAME" \
#   --branch-name "feature/update-iam-roles"

# Example 4: Replace environment variables
# python github_pattern_replacer.py \
#   --token "${GITHUB_TOKEN}" \
#   --org "your-org-name" \
#   --old-pattern "STAGING_DB_HOST" \
#   --new-pattern "PROD_DB_HOST" \
#   --branch-name "fix/update-db-config"