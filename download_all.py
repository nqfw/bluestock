import os
import subprocess

links = [
    "1SY1wVj6aU3coZcPVE5DuWxUOj5mtUP4T",
    "1NoQEbNNZyenLShtBM4CRjrh6c5lhx5Qy",
    "1M-OqSJBEz-so0Q69PzMZBq10ON_WaI17",
    "1rgkdnDbv0GcjZgfdczqr7kkVB7cGBz4s",
    "1N65c5EcrgYQmDJUAs8cxyZnp9WV10izk",
    "1zRk1hIJ1gF2vmmYbXFuKmpaFDzTiFIFj",
    "1O2cXuQhc8SMOcYY38fCJF7IErOqaP6iv",
    "13VZkUoJlyXADh3M9kbaXLi9cVEJs_76s"
]

os.makedirs("data/raw", exist_ok=True)

for file_id in links:
    print(f"Downloading file with ID: {file_id}")
    subprocess.run(["gdown", file_id], cwd="data/raw", check=True)
    
print("All remaining files downloaded.")
