#!/usr/bin/env python3
"""
GitHub Pattern Replacer Tool

Searches for specific patterns across repositories in a GitHub organization,
replaces them, creates a new branch, commits changes, and creates a PR.
"""

import os
import sys
import subprocess
import tempfile
import shutil
from pathlib import Path
from typing import List, Dict, Optional
import argparse
import json

try:
    import requests
    from github import Github
except ImportError:
    print("Required packages not installed. Run: pip install PyGithub requests")
    sys.exit(1)


class GitHubPatternReplacer:
    def __init__(self, token: str, org: str):
        self.token = token
        self.org = org
        self.github = Github(token)
        self.session = requests.Session()
        self.session.headers.update({
            'Authorization': f'token {token}',
            'Accept': 'application/vnd.github.v3+json'
        })
    
    def search_pattern_in_org(self, pattern: str) -> List[Dict]:
        """Search for pattern across all repositories in the organization."""
        print(f"Searching for pattern '{pattern}' in organization '{self.org}'...")
        
        # Use GitHub Search API to find files containing the pattern
        search_url = "https://api.github.com/search/code"
        query = f"{pattern} org:{self.org}"
        
        params = {
            'q': query,
            'per_page': 100
        }
        
        results = []
        page = 1
        
        while True:
            params['page'] = page
            response = self.session.get(search_url, params=params)
            
            if response.status_code != 200:
                print(f"Search failed: {response.status_code} - {response.text}")
                break
            
            data = response.json()
            items = data.get('items', [])
            
            if not items:
                break
            
            results.extend(items)
            
            # Check if there are more pages
            if len(items) < 100:
                break
            
            page += 1
        
        print(f"Found {len(results)} files containing the pattern")
        return results
    
    def search_pattern_in_repo(self, pattern: str, repo_name: str) -> List[Dict]:
        """Search for pattern in a specific repository."""
        print(f"Searching for pattern '{pattern}' in repository '{repo_name}'...")
        
        # Use GitHub Search API to find files containing the pattern in specific repo
        search_url = "https://api.github.com/search/code"
        query = f"{pattern} repo:{repo_name}"
        
        params = {
            'q': query,
            'per_page': 100
        }
        
        results = []
        page = 1
        
        while True:
            params['page'] = page
            response = self.session.get(search_url, params=params)
            
            if response.status_code != 200:
                print(f"Search failed: {response.status_code} - {response.text}")
                break
            
            data = response.json()
            items = data.get('items', [])
            
            if not items:
                break
            
            results.extend(items)
            
            # Check if there are more pages
            if len(items) < 100:
                break
            
            page += 1
        
        print(f"Found {len(results)} files containing the pattern in {repo_name}")
        return results
    
    def clone_repo(self, repo_name: str, temp_dir: str) -> str:
        """Clone repository to temporary directory."""
        repo_path = os.path.join(temp_dir, repo_name.split('/')[-1])
        clone_url = f"https://{self.token}@github.com/{repo_name}.git"
        
        print(f"Cloning {repo_name}...")
        result = subprocess.run([
            'git', 'clone', clone_url, repo_path
        ], capture_output=True, text=True)
        
        if result.returncode != 0:
            print(f"Failed to clone {repo_name}: {result.stderr}")
            return None
        
        return repo_path
    
    def replace_pattern_in_file(self, file_path: str, old_pattern: str, new_pattern: str) -> bool:
        """Replace pattern in a single file."""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            if old_pattern not in content:
                return False
            
            new_content = content.replace(old_pattern, new_pattern)
            
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(new_content)
            
            return True
        except Exception as e:
            print(f"Error processing {file_path}: {e}")
            return False
    
    def create_branch_and_commit(self, repo_path: str, branch_name: str, commit_message: str) -> bool:
        """Create new branch and commit changes."""
        try:
            # Check if branch already exists remotely
            check_remote = subprocess.run(
                ['git', 'ls-remote', '--heads', 'origin', branch_name],
                cwd=repo_path, capture_output=True, text=True
            )
            
            if check_remote.stdout.strip():
                print(f"Branch '{branch_name}' already exists remotely - skipping")
                return False
            
            # Create and checkout new branch
            subprocess.run(['git', 'checkout', '-b', branch_name], cwd=repo_path, check=True)
            
            # Add all changes
            subprocess.run(['git', 'add', '.'], cwd=repo_path, check=True)
            
            # Check if there are changes to commit
            result = subprocess.run(['git', 'diff', '--cached', '--quiet'], 
                                  cwd=repo_path, capture_output=True)
            
            if result.returncode == 0:
                print("No changes to commit")
                return False
            
            # Commit changes
            subprocess.run(['git', 'commit', '-m', commit_message], cwd=repo_path, check=True)
            
            # Push branch
            push_result = subprocess.run(['git', 'push', 'origin', branch_name], 
                                       cwd=repo_path, capture_output=True, text=True)
            
            if push_result.returncode != 0:
                error_msg = push_result.stderr
                if "workflow" in error_msg and "scope" in error_msg:
                    print(f"❌ Push failed: GitHub token needs 'workflow' scope to modify .github/workflows/ files")
                    print(f"   Error: {error_msg}")
                    print(f"   Solution: Update your GitHub token to include 'workflow' scope")
                    return False
                else:
                    print(f"Push failed: {error_msg}")
                    return False
            
            return True
        except subprocess.CalledProcessError as e:
            print(f"Git operation failed: {e}")
            return False
    
    def create_pull_request(self, repo_name: str, branch_name: str, title: str) -> Optional[str]:
        """Create pull request."""
        try:
            repo = self.github.get_repo(repo_name)
            
            # Check for existing PRs with the same head branch
            org_name = repo_name.split('/')[0]
            existing_pulls = repo.get_pulls(state='open', head=f"{org_name}:{branch_name}")
            
            if existing_pulls.totalCount > 0:
                existing_pr = existing_pulls[0]
                print(f"PR already exists: {existing_pr.html_url}")
                return existing_pr.html_url
            
            pr = repo.create_pull(
                title=title,
                body="Update actions/checkout to latest version",
                head=branch_name,
                base="main"  # Assuming main branch, could be made configurable
            )
            
            print(f"Created PR: {pr.html_url}")
            return pr.html_url
        except Exception as e:
            print(f"Failed to create PR for {repo_name}: {e}")
            # Try with 'master' branch if 'main' fails
            try:
                repo = self.github.get_repo(repo_name)
                
                # Check for existing PRs with master base
                org_name = repo_name.split('/')[0]
                existing_pulls = repo.get_pulls(state='open', head=f"{org_name}:{branch_name}")
                
                if existing_pulls.totalCount > 0:
                    existing_pr = existing_pulls[0]
                    print(f"PR already exists: {existing_pr.html_url}")
                    return existing_pr.html_url
                
                pr = repo.create_pull(
                    title=title,
                    body="Automated pattern replacement",
                    head=branch_name,
                    base="master"
                )
                print(f"Created PR: {pr.html_url}")
                return pr.html_url
            except Exception as e2:
                print(f"Failed to create PR with master branch: {e2}")
                return None
    
    def process_repositories(self, old_pattern: str, new_pattern: str, 
                           branch_name: str = "fix/change-role-name", 
                           demo_repo: Optional[str] = None) -> Dict[str, str]:
        """Main processing function."""
        if demo_repo:
            # Demo mode: process only the specified repository
            print(f"Demo mode: Processing only repository '{demo_repo}'")
            search_results = self.search_pattern_in_repo(old_pattern, demo_repo)
            if not search_results:
                print(f"No files found containing the pattern in {demo_repo}")
                return {}
            
            repos_to_process = {demo_repo: [item['path'] for item in search_results]}
            print(f"Found {len(search_results)} files with pattern in {demo_repo}")
        else:
            # Normal mode: search across all repositories
            search_results = self.search_pattern_in_org(old_pattern)
            
            if not search_results:
                print("No files found containing the pattern")
                return {}
            
            # Group results by repository
            repos_to_process = {}
            for item in search_results:
                repo_name = item['repository']['full_name']
                if repo_name not in repos_to_process:
                    repos_to_process[repo_name] = []
                repos_to_process[repo_name].append(item['path'])
            
            print(f"Found pattern in {len(repos_to_process)} repositories")
        
        results = {}
        
        with tempfile.TemporaryDirectory() as temp_dir:
            for repo_name, file_paths in repos_to_process.items():
                print(f"\nProcessing repository: {repo_name}")
                
                # Clone repository
                repo_path = self.clone_repo(repo_name, temp_dir)
                if not repo_path:
                    results[repo_name] = "Failed to clone"
                    continue
                
                # Replace patterns in files
                changes_made = False
                for file_path in file_paths:
                    full_path = os.path.join(repo_path, file_path)
                    if os.path.exists(full_path):
                        if self.replace_pattern_in_file(full_path, old_pattern, new_pattern):
                            print(f"  Updated: {file_path}")
                            changes_made = True
                
                if not changes_made:
                    print("  No changes needed")
                    results[repo_name] = "No changes needed"
                    continue
                
                # Create branch and commit
                commit_message = f"fix: Update {old_pattern} to {new_pattern}"
                if self.create_branch_and_commit(repo_path, branch_name, commit_message):
                    # Create PR
                    pr_url = self.create_pull_request(repo_name, branch_name, "fix: Update actions/checkout to latest version")
                    results[repo_name] = pr_url or "PR creation failed"
                else:
                    # Check if it's a workflow scope issue
                    workflow_files = [f for f in file_paths if f.startswith('.github/workflows/')]
                    if workflow_files:
                        results[repo_name] = "❌ Failed: Token needs 'workflow' scope for .github/workflows/ files"
                    else:
                        results[repo_name] = "Failed to commit changes"
        
        return results


def main():
    parser = argparse.ArgumentParser(description='GitHub Pattern Replacer Tool')
    parser.add_argument('--token', required=True, help='GitHub personal access token')
    parser.add_argument('--org', required=True, help='GitHub organization name')
    parser.add_argument('--old-pattern', required=True, help='Pattern to search for')
    parser.add_argument('--new-pattern', required=True, help='Replacement pattern')
    parser.add_argument('--branch-name', default='fix/change-role-name', 
                       help='Branch name for changes (default: fix/change-role-name)')
    parser.add_argument('--demo-repo', 
                       help='Demo mode: process only this specific repository (format: org/repo-name)')
    
    args = parser.parse_args()
    
    replacer = GitHubPatternReplacer(args.token, args.org)
    results = replacer.process_repositories(args.old_pattern, args.new_pattern, args.branch_name, args.demo_repo)
    
    print("\n" + "="*50)
    print("SUMMARY")
    print("="*50)
    
    for repo, result in results.items():
        print(f"{repo}: {result}")


if __name__ == "__main__":
    main()