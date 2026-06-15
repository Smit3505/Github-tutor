# Git Practice Agent

A lightweight, interactive Git learning assistant built around a local practice repository. This project uses an LLM-backed multi-agent workflow to teach Git fundamentals step-by-step, verify learner progress, and guide users through creating a repository, making commits, branching, and drafting a pull request summary.

## 🚀 What this project does

- Detects Git practice progress based on `.git` metadata and local files
- Unlocks the next lesson only when the current milestone is complete
- Uses a Senior DevOps Educator agent to teach the next Git step
- Uses a Technical Verification Specialist agent to inspect the practice folder and confirm completion
- Provides exact commands to run, concrete feedback, and next-stage guidance

## ⭐ Impressive functionalities

- **Stage-aware learning path**: automatically moves through repository setup, commit creation, branch creation, pull request drafting, and review readiness
- **Git repo auditing**: detects `.git/HEAD`, branch refs, and practice file presence
- **LLM-driven lesson and audit pairing**: one agent teaches, another verifies
- **Dynamic progress snapshot**: inspects branch names, visible files, and PR notes files
- **Simple local practice workflow**: keeps the learning experience focused in `git_practice`
- **Gemini / Google AI Studio integration**: configurable via `.env` using `GEMINI_API_KEY`

## 🧠 Additional functionalities included

- Lesson descriptions and audit hints are defined in a centralized `LESSON_GUIDES` map
- Progress detection supports both Markdown and text PR notes files
- Uses `crewai` and `crewai_tools` for structured agent orchestration and safe directory/file inspection
- Encourages compact, developer-friendly instruction output under 180 words
- Supports a future-ready review stage for push/remote and GitHub workflow recommendations

## 🛠️ Requirements

- Python 3.10+
- `python-dotenv`
- `crewai`
- `crewai_tools`
- A Gemini API key from Google AI Studio

## ⚙️ Setup

1. Create a `.env` file in the project folder.
2. Add your API key:

```bash
GEMINI_API_KEY=your_key_here
```

3. Install dependencies:

```bash
pip install python-dotenv crewai crewai_tools
```

## ▶️ Usage

Run the project from the repository root:

```bash
python main.py
```

Follow the generated lesson output and complete the next Git milestone in the `git_practice` folder. After finishing the task, press Enter in the terminal to continue.

## 🎬 Demo

A typical run starts by launching the tutor and ends with the AI confirming your progress.

```bash
python main.py
```

Expected flow:
- The system loads your Gemini API credentials
- It inspects `git_practice` and determines your current stage
- It teaches one Git milestone with exact commands
- It audits your repo state and reports PASS or NOT YET

## 🧾 Example transcript

```text
> python main.py

[Git Sensei] Stage: repository
Create a Git repository in the `git_practice` folder, then run:
  git init
  echo "hello, git sensei!" > notes.txt
  git add notes.txt
  git commit -m "Add practice notes"

After you finish, press Enter in this terminal to continue.

[Repo Auditor] PASS: .git found, notes.txt exists, HEAD contains a commit.
Next lesson: Working With Branches.
```

## 🏗️ Architecture

This project is built around a small, reusable learning pipeline:

- `main.py` acts as the entry point and creates the lesson workflow
- `branch.py` detects repo progress, defines stage metadata, and builds the agent Crew
- `crewai` agents run the teaching and auditing tasks
- `crewai_tools` provides secure file and directory inspection
- `git_practice` is the sandbox directory where users make commits, create branches, and draft PR notes

## 📚 How it works

1. `main.py` loads API credentials from `.env`.
2. It inspects the local `git_practice` directory and `.git` metadata.
3. It determines the current learning stage:
   - repository
   - commit
   - branch
   - pull_request
   - review
4. It builds a Crew with teaching and audit tasks.
5. Two agents cooperate to teach the next step and verify the repository state.

## 💡 Suggested enhancements

- Add remote GitHub push and pull request creation support
- Include commit message quality checks and branch naming guidance
- Add an interactive CLI menu for jumping between lessons
- Support richer progress visualization and audit reports
- Add automated unit tests for progress detection

## 📄 Project structure

- `main.py` — Primary application and lesson workflow
- `branch.py` — Git practice progress detection and agent configuration
- `hello.py` — Example placeholder module
- `notes.txt` / `pr_notes.md` — practice learning artifacts

## 🌟 Final note

This project is a practical Git tutor that blends local repository practice with AI-driven guidance. It is designed to help learners build confidence with Git commands, branch workflows, and pull request thinking before moving to remote repositories and real GitHub collaboration.
