from huggingface_hub import list_repo_files

repo_id = "loganf26/tribev2-subcortical"
try:
    files = list_repo_files(repo_id)
    print(f"Files in {repo_id}:")
    for f in files:
        print(f" - {f}")
except Exception as e:
    print(f"Error: {e}")
