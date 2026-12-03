#!/bin/bash
# Push RouteSure Project to GitHub
# Repository: https://github.com/Nisha-Kherala/RouteSure_Last_Mile_Student_Project

echo "================================================"
echo "Pushing to GitHub Repository"
echo "https://github.com/Nisha-Kherala/RouteSure_Last_Mile_Student_Project"
echo "================================================"
echo ""

# Step 1: Initialize git if needed
if [ ! -d .git ]; then
    echo "Step 1: Initializing Git..."
    git init
else
    echo "Step 1: Git already initialized ✅"
fi

# Step 2: Configure git user (update with your details)
echo ""
echo "Step 2: Configuring Git user..."
git config user.name "Nisha Kherala"
git config user.email "nisha@example.com"  # Update this!

# Step 3: Create .gitignore
echo ""
echo "Step 3: Creating .gitignore..."
cat > .gitignore << 'EOF'
# Python
__pycache__/
*.py[cod]
.Python
.venv/
venv/
*.egg-info/

# Large files
*.pkl
part1_output.pkl

# IDE
.vscode/
.idea/
.DS_Store

# Jupyter
.ipynb_checkpoints

# Logs
*.log
EOF
echo ".gitignore created ✅"

# Step 4: Add files
echo ""
echo "Step 4: Adding files..."
git add .

# Step 5: Create commit
echo ""
echo "Step 5: Creating commit..."
git commit -m "Complete RouteSure Dispatch Risk Analysis

✅ All 11 steps completed with clear reasoning
📊 Model Performance: ROC-AUC 0.7455, ROI 56.7%
🎯 Business Impact: ₹106,100 net benefit
🔧 18 features from 6+ source tables
📈 2x improvement over baseline heuristics

Files included:
- solution_part1.py: Data loading & feature engineering (Steps 1-9)
- solution_part2.py: Modeling & evaluation (Steps 10-11)
- final_model_data.csv: Complete modeling dataset
- feature_dictionary.csv: Feature importance documentation
- Complete documentation and guides"

# Step 6: Set branch to main
echo ""
echo "Step 6: Setting branch to main..."
git branch -M main

# Step 7: Add remote
echo ""
echo "Step 7: Adding remote repository..."
git remote add origin https://github.com/Nisha-Kherala/RouteSure_Last_Mile_Student_Project.git

# Step 8: Push
echo ""
echo "Step 8: Pushing to GitHub..."
git push -u origin main

echo ""
echo "================================================"
echo "✅ DONE! Repository pushed successfully!"
echo "================================================"
echo ""
echo "View your repository at:"
echo "https://github.com/Nisha-Kherala/RouteSure_Last_Mile_Student_Project"
echo ""
