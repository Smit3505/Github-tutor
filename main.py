import os
from pathlib import Path

from dotenv import load_dotenv
from crewai import Agent, Task, Crew, Process, LLM
from crewai_tools import DirectoryReadTool, FileReadTool


# 1. Load your Google AI Studio key from the .env file..
load_dotenv()

gemini_api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
if not gemini_api_key:
    raise ValueError(
        "No Gemini key found. Add GEMINI_API_KEY=your_key to a .env file in this folder."
    )
os.environ["GEMINI_API_KEY"] = gemini_api_key


# 2. Set the directory the Repo Auditor will inspect.
PRACTICE_DIR = Path(__file__).with_name("git_practice")
PRACTICE_DIR.mkdir(exist_ok=True)


# 3. Define the shared Gemini LLM.
llm = LLM(model="gemini/gemini-2.5-flash")


def detect_progress(practice_dir: Path) -> dict:
    """Inspect the practice repo so each rerun unlocks the next lesson."""
    git_dir = practice_dir / ".git"
    notes_file = practice_dir / "notes.txt"
    pr_notes_md = practice_dir / "pr_notes.md"
    pr_notes_txt = practice_dir / "pr_notes.txt"

    visible_files = [
        item.name for item in practice_dir.iterdir() if item.name != ".git"
    ]

    head_log = git_dir / "logs" / "HEAD"
    heads_dir = git_dir / "refs" / "heads"
    branch_names = []
    if heads_dir.exists():
        branch_names = sorted(
            str(path.relative_to(heads_dir)).replace("\\", "/")
            for path in heads_dir.rglob("*")
            if path.is_file()
        )

    return {
        "repo_initialized": git_dir.is_dir(),
        "has_files": len(visible_files) > 0,
        "visible_files": visible_files,
        "notes_exists": notes_file.exists(),
        "has_commit": head_log.exists() and head_log.stat().st_size > 0,
        "branch_names": branch_names,
        "has_extra_branch": len(branch_names) >= 2,
        "has_pr_notes": pr_notes_md.exists() or pr_notes_txt.exists(),
    }


def determine_stage(progress: dict) -> str:
    if not progress["repo_initialized"]:
        return "repository"
    if not progress["has_commit"]:
        return "commit"
    if not progress["has_extra_branch"]:
        return "branch"
    if not progress["has_pr_notes"]:
        return "pull_request"
    return "review"


LESSON_GUIDES = {
    "repository": {
        "title": "Repository Basics",
        "milestone": "Create a Git repository in the practice folder.",
        "audit_hint": "Verify that a .git directory exists inside the practice folder.",
    },
    "commit": {
        "title": "First Commit",
        "milestone": "Create notes.txt, stage it, and make your first commit.",
        "audit_hint": (
            "Verify notes.txt exists and inspect .git/logs/HEAD or .git/refs/heads "
            "to confirm at least one commit was created."
        ),
    },
    "branch": {
        "title": "Working With Branches",
        "milestone": "Create a second branch and switch to it.",
        "audit_hint": (
            "Verify that .git/refs/heads contains at least two branch files and mention "
            "their names."
        ),
    },
    "pull_request": {
        "title": "Pull Request Thinking",
        "milestone": "Draft a local PR summary in pr_notes.md or pr_notes.txt.",
        "audit_hint": (
            "Verify that pr_notes.md or pr_notes.txt exists and contains a short title plus "
            "2-3 lines describing the change."
        ),
    },
    "review": {
        "title": "Review And Push",
        "milestone": "Review what was completed and suggest the next GitHub exercise.",
        "audit_hint": (
            "Summarize the repository state and confirm the learner is ready to practice push, "
            "remote setup, and real pull requests on GitHub."
        ),
    },
}


def build_crew(progress: dict, current_stage: str, guide: dict) -> Crew:
    dir_tool = DirectoryReadTool(directory=str(PRACTICE_DIR))
    file_tool = FileReadTool()

    git_sensei = Agent(
        role="Senior DevOps Educator",
        goal=(
            "Teach Git and GitHub in short, practical steps using simple engineering "
            "analogies and one clear action at a time."
        ),
        backstory=(
            "You are Git Sensei, a veteran DevOps educator. You do not dump a full course at "
            "once. You teach one milestone, wait for practice, then unlock the next lesson."
        ),
        llm=llm,
        verbose=True,
    )

    repo_auditor = Agent(
        role="Technical Verification Specialist",
        goal=(
            "Inspect the learner's practice directory and decide whether the current Git "
            "milestone has been completed correctly."
        ),
        backstory=(
            "You are Repo Auditor, a careful technical verifier. You inspect folders and files, "
            "report what is complete, and state exactly what to do next."
        ),
        tools=[dir_tool, file_tool],
        llm=llm,
        verbose=True,
    )

    teach_task = Task(
        description=(
            f"The learner is currently at the '{current_stage}' stage.\n"
            f"Current practice directory: {PRACTICE_DIR}\n"
            f"Observed progress snapshot: {progress}\n\n"
            f"Teach only the next lesson: {guide['title']}.\n"
            f"Milestone: {guide['milestone']}\n\n"
            "Rules for your lesson:\n"
            "- Use simple language for a software developer who is new to GitHub workflows.\n"
            "- Give one short analogy.\n"
            "- Give the exact commands to run now.\n"
            "- Keep it under 180 words.\n"
            "- End with: 'After you finish, press Enter in this terminal to continue.'\n"
            "- Do not teach later stages yet."
        ),
        expected_output=(
            "A short lesson for the current stage with one analogy, exact commands, and a clear "
            "instruction to continue in the same terminal session."
        ),
        agent=git_sensei,
    )

    audit_task = Task(
        description=(
            f"Inspect the directory at: {PRACTICE_DIR}\n"
            f"Current stage to verify: {current_stage}\n"
            f"Verification target: {guide['audit_hint']}\n"
            f"Current progress snapshot from Python: {progress}\n\n"
            "Use the available tools to verify the milestone. Then produce:\n"
            "- PASS or NOT YET\n"
            "- What evidence you found\n"
            "- The exact command or file change needed if something is missing\n"
            "- Which lesson will unlock next\n"
            "Keep the feedback concrete and short."
        ),
        expected_output=(
            "A short verification report with PASS or NOT YET, evidence found, fix steps if needed, "
            "and the next lesson name."
        ),
        agent=repo_auditor,
        context=[teach_task],
    )

    return Crew(
        agents=[git_sensei, repo_auditor],
        tasks=[teach_task, audit_task],
        process=Process.sequential,
        verbose=True,
    )


if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("GitHub Mentor Crew")
    print("=" * 60)

    while True:
        progress = detect_progress(PRACTICE_DIR)
        current_stage = determine_stage(progress)
        guide = LESSON_GUIDES[current_stage]

        print(f"Practice directory: {PRACTICE_DIR}")
        print(f"Current stage: {current_stage}")
        print(f"Known branches: {progress['branch_names'] or ['none yet']}")
        print()

        result = build_crew(progress, current_stage, guide).kickoff()

        print("\n" + "=" * 60)
        print("Final Crew Report")
        print("=" * 60)
        print(result)

        if current_stage == "review":
            print("\nAll planned lessons are complete. You can stop here or extend the curriculum.")
            break

        user_choice = input(
            "\nFinish the commands above, then press Enter to continue. Type 'quit' to stop: "
        ).strip().lower()
        if user_choice in {"q", "quit", "exit"}:
            print("Session ended.")
            break

        print()
