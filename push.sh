#!/bin/bash
set -e
cd /c/Users/Mahi/Downloads/SmartAI/SmartAI

git config user.email "mahathi2306@gmail.com"
git config user.name "mahathi-arch"

rm -f .git/index.lock

git add .
git commit -m "Initial commit: SmartAI project" || echo "Nothing new to commit"

git remote remove origin 2>/dev/null || true
git remote add origin https://github.com/mahathi-arch/SmartAI.git

git branch -M main
git push -u origin main

echo "DONE: Code pushed successfully!"
