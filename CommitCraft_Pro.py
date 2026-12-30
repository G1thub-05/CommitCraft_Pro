import re
import os
import typer
import random
import requests
import subprocess

from typing import List, Optional
from datetime import datetime, timedelta, time
from dateutil.relativedelta import relativedelta
from rich import box
from rich.rule import Rule
from rich.text import Text
from rich.panel import Panel
from rich.align import Align
from rich.console import Console
from rich.prompt import Prompt, Confirm
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TaskProgressColumn


app = typer.Typer(add_completion=False)
console = Console(emoji=False)

GITHUB_API_URL = "https://api.github.com/users/{}"


# ==================================================
# PERSONA OPTIONS
# ==================================================

CHOICEPERSONAS = {
    "1": "Student",
    "2": "Professional",
    "3": "Hardcore"
}

PERSONA_DESCRIPTIONS = {
    "Student": (
        "Weekdays: 1–6 commits, mostly evening/night; "
        "Weekends: higher activity."
    ),
    "Professional": (
        "Weekdays: 4–8 commits, 9 AM–5 PM; "
        "Weekends: very low activity."
    ),
    "Hardcore": (
        "Weekdays: 8–15 commits, 24-hour activity; "
        "Weekends: 8–15 commits."
    )
}


# ==================================================
# USERNAME DETECTION
# ==================================================


def get_github_username():
    try:
        result = subprocess.run(
            ["gh", "api", "user", "--jq", ".login"],
            capture_output=True,
            text=True,
            timeout=10
        )

        username = result.stdout.strip()

        if result.returncode == 0 and username:
            return username

    except (FileNotFoundError, subprocess.TimeoutExpired):
        pass

    return None

COMMIT_MESSAGES = {
    "feat": [
        "feat(auth): add user registration endpoint", "feat(ui): implement dark mode toggle",
        "feat(api): add pagination to product list", "feat(search): implement fuzzy search",
        "feat(profile): allow users to upload avatar", "feat(cart): add 'save for later' functionality",
        "feat(dashboard): add activity summary widget", "feat(email): integrate SendGrid",
        "feat(api): add support for OAuth2 login", "feat(export): add CSV export for reports",
        "feat(chat): implement real-time message delivery", "feat(settings): add password strength meter",
        "feat(notifications): add push notification support", "feat(map): integrate Google Maps API",
        "feat(filter): add price range filter"
    ],
    "fix": [
        "fix(auth): resolve race condition in token refresh", "fix(ui): fix overflow issue on mobile",
        "fix(api): correct calculation error in tax module", "fix(search): handle empty queries gracefully",
        "fix(db): prevent duplicate user insertion", "fix(cart): resolve state mismatch",
        "fix(deps): update vulnerable library version", "fix(validation): allow special chars in username",
        "fix(api): fix incorrect status code on 404", "fix(css): fix z-index conflict in header",
        "fix(perf): resolve memory leak in data stream", "fix(forms): fix submit button disabled state",
        "fix(i18n): fix broken string interpolation", "fix(route): fix redirect loop after login",
        "fix(logs): suppress sensitive data in console"
    ],
    "refactor": [
        "refactor(auth): move auth logic to middleware", "refactor(db): extract repository layer",
        "refactor(ui): split large component into smaller ones", "refactor(utils): remove unused helper functions",
        "refactor(api): standardize error response format", "refactor(css): migrate to CSS variables",
        "refactor(code): replace hardcoded constants", "refactor(service): improve dependency injection",
        "refactor(model): optimize data structures", "refactor(nav): simplify routing logic"
    ],
    "docs": [
        "docs(readme): add setup instructions", "docs(api): document user endpoints",
        "docs(setup): clarify local environment variables", "docs(license): update copyright year",
        "docs(contrib): add contribution guidelines", "docs(readme): add project badges",
        "docs(config): document environment configuration", "docs(style): fix typos in README",
        "docs(architecture): add component diagram", "docs(changelog): add release notes for v1.2.0"
    ],
    "perf": [
        "perf(api): cache responses for public routes", "perf(ui): lazy load images",
        "perf(db): add index to email column", "perf(code): optimize loops",
        "perf(deps): replace heavy library with lightweight", "perf(bundle): enable tree-shaking",
        "perf(assets): compress static images", "perf(query): reduce database fetch operations",
        "perf(render): memoize expensive components", "perf(network): enable gzip compression"
    ],
    "chore": [
        "chore(deps): bump dependencies", "chore(git): update .gitignore",
        "chore(ci): update build pipeline configuration", "chore(docker): update base image",
        "chore(lint): fix pre-commit hook errors", "chore(build): remove legacy scripts",
        "chore(config): update tailwind.config.js", "chore(husky): add commit-msg linting",
        "chore(deps-dev): update jest to latest", "chore(assets): remove unused icons"
    ],
    "casual": [
        "quick fix", "minor tweaks", "ez patch", "typo", "cleanup", "wip", "updates", "more stuff",
        "just committing", "final touch", "oops", "bug hunting", "polishing"
    ]
}

PERSONAS = {
    "student": {
        "weekday_weights": [0.6, 0.3, 0.08, 0.02],
        "weekend_weights": [0.1, 0.3, 0.4, 0.2],
        "gap_prob": 0.05,
        "hours": [(18, 23), (0, 2)],
        "ranges": {"light": (1, 2), "normal": (3, 6), "heavy": (10, 20)}
    },
    "professional": {
        "weekday_weights": [0.3, 0.4, 0.2, 0.1],
        "weekend_weights": [0.95, 0.04, 0.01, 0.0],
        "gap_prob": 0.03,
        "hours": [(9, 17)],
        "ranges": {"light": (1, 3), "normal": (4, 8), "heavy": (12, 25)}
    },
    "hardcore": {
        "weekday_weights": [0.1, 0.2, 0.4, 0.3],
        "weekend_weights": [0.2, 0.3, 0.3, 0.2],
        "gap_prob": 0.01,
        "hours": [(0, 23)],
        "ranges": {"light": (2, 5), "normal": (8, 15), "heavy": (30, 60)}
    }
}



# ==================================================
# GITHUB ACCOUNT CREATION DATE
# ==================================================

def get_account_creation_date(username):
    try:
        response = requests.get(
            GITHUB_API_URL.format(username),
            timeout=10,
            headers={
                "Accept": "application/vnd.github+json"
            }
        )

        if response.status_code == 200:

            created_at = response.json().get("created_at")

            if created_at:
                dt = datetime.fromisoformat(created_at.replace("Z", "+00:00")).replace(tzinfo=None)
                return dt.strftime("%d-%m-%Y %H:%M:%S")

    except requests.RequestException:
        pass

    return None


# ==================================================
# INPUT HELPERS
# ==================================================

def ask_change(number, label, value, meaning):

    while True:

        prompt = (
            f"[yellow][{number}][/yellow] "
            f"[cyan]{label:<25}[/cyan] : "
            f"[bold green]{value}[/bold green] "
            f"[dim]({meaning})[/dim] "
            f"[bold yellow]| Change? (Y/N): [/bold yellow]"
        )


        console.print(prompt, end="", soft_wrap=True)
        answer = console.input().strip().lower()

        if answer in ("", "n"):
            return False

        if answer == "y":
            return True

        console.print(
            "[bold red]Invalid input. Enter Y or N.[/bold red]"
        )

def ask_value(label, default=None):
    if default is None:
        return Prompt.ask(
            f"[bold cyan]Enter {label}[/bold cyan]"
        ).strip()

    return Prompt.ask(
        f"[bold cyan]Enter {label}[/bold cyan]",
        default=str(default)
    ).strip()

def ask(label, default=None, minimum=1970, maximum=None):

    while True:

        value = ask_value(label, default)

        try:
            date_value = datetime.strptime(value, "%d-%m-%Y")
            year = date_value.year

            if minimum <= year <= maximum:
                return date_value

        except ValueError:
            pass

        console.print(
            f"[bold red]Enter a number between or Enter date in DD-MM-YYYY format."
            f"{minimum} and {maximum}.[/bold red]"
        )


# ==================================================
# PERSONA SELECTION
# ==================================================

def choose_persona():

    console.print()

    console.print(
        "[bold bright_cyan]PERSONA OPTIONS[/bold bright_cyan]"
    )

    console.print(
        f"[yellow][1][/yellow] Student      = "
        f"{PERSONA_DESCRIPTIONS['Student']}"
    )
    console.print(
        f"[yellow][2][/yellow] Professional = "
        f"{PERSONA_DESCRIPTIONS['Professional']}"
    )
    console.print(
        f"[yellow][3][/yellow] Hardcore     = "
        f"{PERSONA_DESCRIPTIONS['Hardcore']}"
    )

    choice = Prompt.ask(
        "[bold yellow]Select Persona[/bold yellow]",
        choices=["1", "2", "3"],
        default="2"
    )

    console.print()
    return CHOICEPERSONAS[choice]


# ==================================================
# DATE HANDLING
# ==================================================

def parse_start_date(value, creation_date):

    value = value.strip().lower()

    # Example: 2 months after
    match = re.fullmatch(
        r"(\d+)\s+months?\s+after",
        value
    )


    date_object = creation_date

    if isinstance(creation_date, str):
        date_object = datetime.strptime(creation_date, "%d-%m-%Y %H:%M:%S")

    if match:
        return date_object + relativedelta(
            months=int(match.group(1))
        )

    # Example: 30 days after
    match = re.fullmatch(
        r"(\d+)\s+days?\s+after",
        value
    )

    if match:
        return creation_date + timedelta(
            days=int(match.group(1))
        )

    # DD-MM-YYYY
    if re.fullmatch(r"\d{1,2}-\d{1,2}-\d{4}", value):
        return datetime.strptime(value, "%d-%m-%Y")

    # M-YYY -> first day of that month
    if re.fullmatch(r"\d{1,2}-\d{4}", value):
        return datetime.strptime(value, "%m-%Y")

    # YYYY -> 01-01-YYYY
    if re.fullmatch(r"\d{4}", value):
        return datetime.strptime(value, "%Y")



# ==================================================
# REAL GIT HISTORY
# ==================================================


def generate_plan(start_date: datetime, persona_name: str):

    persona_name = persona_name.lower()
    persona = PERSONAS.get(persona_name)

    if persona is None:
        raise ValueError(f"Unknown persona: {persona_name}")

    persona = PERSONAS.get(persona_name, PERSONAS["professional"])
    plan = []
    curr = start_date.date()
    today = datetime.now().date()

    gap = 0
    while curr <= today:
        if gap > 0:
            gap -= 1
            curr += timedelta(days=1)
            continue

        if random.random() < persona["gap_prob"]:
            gap = random.randint(2, 7)
            continue

        weekend = curr.weekday() >= 5
        weights = persona["weekend_weights"] if weekend else persona["weekday_weights"]
        intensity = random.choices(["none", "light", "normal", "heavy"], weights=weights)[0]

        if intensity != "none":
            for _ in range(random.randint(*persona["ranges"][intensity])):
                h_start, h_end = random.choice(persona["hours"])
                if h_end < h_start: h_end += 24

                h = random.randint(h_start, h_end) % 24
                m, s = random.randint(0, 59), random.randint(0, 59)
                plan.append(datetime.combine(curr, time(h, m, s)))

        curr += timedelta(days=1)

    plan.sort()
    return plan

def run_commits(plan: List[datetime], dry: bool, path: str, file: str):
    fpath = os.path.join(path, file)
    with Progress(SpinnerColumn(), TextColumn("[progress.description]{task.description}"), BarColumn(), TaskProgressColumn(), console=console) as prog:
        tid = prog.add_task("[cyan]Committing...", total=len(plan))
        for ts in plan:
            cat = random.choices(list(COMMIT_MESSAGES.keys()), weights=[15, 15, 20, 10, 10, 10, 20])[0]
            msg = random.choice(COMMIT_MESSAGES[cat])

            dstr = ts.isoformat()
            env = os.environ.copy()
            env["GIT_AUTHOR_DATE"] = dstr
            env["GIT_COMMITTER_DATE"] = dstr

            if not dry:
                with open(fpath, "a") as f:
                    f.write(f"{dstr}: {msg}\n")
                subprocess.run(["git", "add", file], cwd=path, capture_output=True)
                subprocess.run(["git", "commit", "-m", msg], cwd=path, env=env, capture_output=True)

            prog.update(tid, advance=1, description=f"[cyan]Committing: {msg[:30]}...")


    # ------------------------------------------------
    # FINAL SUMMARY
    # ------------------------------------------------

def build_final_summary(username, start_date, persona, plan, creation_date, repo, file, dry, push):

    today = datetime.now().date()
    total_days = max(1, (today - start_date.date()).days + 1)
    total_activities = len(plan)
    active_days = len({activity.date() for activity in plan})
    activity_rate = (active_days / total_days) * 100
    console.print()

    console.print(
        Rule(
            "[bold bright_green]FINAL SUMMARY[/bold bright_green]",
            style="bright_green"
        )
    )

    summary = [
        (
            "Username",
            username,
            "GitHub account username"
        ),
        (
            "Account Creation Date",
            creation_date.strftime("%d-%m-%Y"),
            "Account creation date"
        ),
        (
            "Activity Start Date",
            start_date.strftime("%d-%m-%Y"),
            "Activity Starting date"
        ),
        (
            "Persona",
            persona,
            "Selected activity pattern"
        ),
        (
            "Repository",
            repo,
            "Git repository location"
        ),
        (
            "Log Filename",
            file,
            "Activity log file"
        ),
        (
            "Dry Run",
            "ON" if dry else "OFF",
            "Preview mode"
        ),
        (
            "Push",
            "ON" if push else "OFF",
            "Push existing local commits to GitHub"
        ),
        (
        "Total Activities",
        str(total_activities),
        "Total Activities"
        ),

        (
            "Active Days",
            f"{active_days} / {total_days}",
            "Active Days"
        ),
        (
            "Activity Rate",
            f"{activity_rate:.2f}%",
            "Activity Rate"
        )
    ]

    for label, value, meaning in summary:

        console.print(
            f"[bold cyan]{label:<25}[/bold cyan] : "
            f"[bold green]{value}[/bold green] "
            f"[dim]({meaning})[/dim]"
        )


# ==================================================
# MAIN
# ==================================================

@app.command()
def main(
    username: Optional[str] = typer.Option(None, "--username", "-u"),
    start: Optional[str] = typer.Option(None, "--start", "-s"),
    persona: str = typer.Option("professional", "--persona", "-p"),
    repo: str = typer.Option(".", "--repo", "-r"),
    file: str = typer.Option("Contribution-log.txt", "--file", "-f"),
    dry: bool = typer.Option(False, "--dry"),
    push: bool = typer.Option(False, "--push")
):


    # ------------------------------------------------
    # HEADER
    # ------------------------------------------------

    console.print()
    header = Text(justify="center")
    header.append("COMMITE CRAFT PRO\n",style="bold bright_green")
    header.append("GITHUB CONTRIBUTION TOOL BY DIGESHWAR",style="bold white")
    console.print(
        Align.center(
            Panel(
                Align.center(
                    header,
                    vertical="middle"
                ),
                border_style="bright_cyan",
                box=box.ROUNDED,
                padding=(2, 4),
                expand=False
            )
        )
    )

    # ------------------------------------------------
    # ABOUT
    # ------------------------------------------------

    console.print()
    console.print("[bold yellow]ABOUT:[/bold yellow]")
    console.print(
        "[white]Configure Git repository settings "
        "and activity preferences.[/white]"
    )

    console.print(
        "[bold green]Y = Change | N = Keep current value | "
        "ENTER = Keep current value[/bold green]"
    )

    # ------------------------------------------------
    # DEFAULT VALUES
    # ------------------------------------------------

    if not username:
        username = get_github_username() or "Not detected"

    start = start or "1 months after"
    creation_date = get_account_creation_date(username)
    persona = persona.capitalize()
    repo = repo or "."
    file = file or "Contribution-log.txt"
    dry = bool(dry)

    # ------------------------------------------------
    # CONFIGURATION HEADER
    # ------------------------------------------------

    console.print()

    console.print(
        Rule(
            "[bold bright_cyan]CONFIGURATION[/bold bright_cyan]",
            style="bright_cyan"
        )
    )

    # ------------------------------------------------
    # 1. USERNAME
    # ------------------------------------------------

    if ask_change(
        1,
        "Username",
        username,
        "GitHub account username"
    ):

        username = ask_value(
            "GitHub account username",
        )

    # ------------------------------------------------
    # GITHUB API LOOKUP
    # ------------------------------------------------

    creation_date = None
    if username != "Not detected":
        with console.status("[bold cyan]Checking your GitHub account...[/bold cyan]"):
            creation_date = get_account_creation_date(username)



    # ------------------------------------------------
    # 2. CREATION YEAR
    # ------------------------------------------------

    creation_date = (
        creation_date
        if creation_date
        else (datetime.now() - relativedelta(years=1)).strftime("%d-%m-%Y %H:%M:%S")
    )

    if ask_change(
        2,
        "Account Creation Date",
        creation_date,
        "Found GitHub account creation date"
    ):

        creation_date = ask(
            "account creation date in DD-MM-YYYY format",
            minimum=1970,
            maximum=datetime.now().year
        )


    # ------------------------------------------------
    # 3. START DATE
    # ------------------------------------------------

    # Display the exact date with the relative period, while keeping
    # the original start value for date parsing.
    try:
        parsed_default_start = parse_start_date(start, creation_date)
        relative_label = start.lower()
        start_display = (
            f"{parsed_default_start.strftime('%d-%m-%Y')} "
            f"({relative_label})"
        )
    except ValueError:
        start_display = start

    if ask_change(
        3,
        "Activity Start Date",
        start_display,
        "Starting date for selected period"
    ):

        start = ask_value(
            "start date in DD-MM-YYYY formate",
        )

    # ------------------------------------------------
    # EFFECTIVE CREATION DATE
    # ------------------------------------------------

    try:

        creation_date

    except ValueError:

        console.print(
            "[bold red]Invalid account creation date.[/bold red]"
        )

        raise typer.Exit(1)

    # ------------------------------------------------
    # 5. PERSONA
    # ------------------------------------------------

    if ask_change(
        5,
        "Persona",
        persona,
        PERSONA_DESCRIPTIONS.get(persona, "Selected activity pattern")
    ):

        persona = choose_persona()

    # ------------------------------------------------
    # 6. REPOSITORY
    # ------------------------------------------------

    if ask_change(
        6,
        "Repository",
        repo,
        "Git repository location"
    ):

        repo = ask_value(
            "repository path",
            repo
        )

    # ------------------------------------------------
    # 7. LOG FILENAME
    # ------------------------------------------------

    if ask_change(
        7,
        "Log Filename",
        file,
        "Activity log file"
    ):

        file = ask_value(
            "log filename with .txt",
            file
        )

    # ------------------------------------------------
    # 8. DRY RUN
    # ------------------------------------------------

    dry_value = "ON" if dry else "OFF"

    if ask_change(
        8,
        "Dry Run",
        dry_value,
        "Preview without saving report"
    ):
        dry = not dry

    # ------------------------------------------------
    # 9. PUSH
    # ------------------------------------------------

    push = False

    if ask_change(
        9,
        "Push",
        "OFF",
        "Push existing local commits to GitHub"
    ):
        push = True

    # ------------------------------------------------
    # VALIDATION
    # ------------------------------------------------

    if username == "Not detected" or not username:

        username = ask_value(
            "GitHub username",
            ""
        )

    if not username:

        console.print(
            "[bold red]Username is required.[/bold red]"
        )

        raise typer.Exit(1)

    if not os.path.isdir(repo):

        console.print(
            f"[bold red]Repository path does not exist: "
            f"{repo}[/bold red]"
        )

        raise typer.Exit(1)

    try:

        start_date = parse_start_date(start, creation_date)

        if start_date > datetime.now():

            raise ValueError(
                "Start date cannot be in the future."
            )

    except ValueError as error:

        console.print(
            f"[bold red]Date error: {error}[/bold red]"
        )

        raise typer.Exit(1)

    # Apply effective creation date boundary

    if isinstance(creation_date, str):
        creation_date = creation_date.split()[0]
        creation_date = datetime.strptime(creation_date, "%d-%m-%Y")

    if start_date < creation_date:

        console.print(
            "[bold yellow]Start date is before the "
            "selected account creation date. "
            "Adjusting start date.[/bold yellow]"
        )

        start_date = creation_date

        # Update configuration display
        start_display = start_date.strftime("%d-%m-%Y")
        console.print(
            f"[bold cyan]Effective Start Date:[/bold cyan] "
            f"[bold green]{start_display}[/bold green]"
        )


    # ------------------------------------------------
    # READ ACTUAL GIT HISTORY
    # ------------------------------------------------

    try:

        plan = generate_plan(start_date, persona.lower())

        build_final_summary(
            username,
            start_date,
            persona,
            plan,
            creation_date,
            repo,
            file,
            dry,
            push
        )
        if not dry and not Confirm.ask("[bold yellow]Proceed with commits?[/bold yellow]"):
            return

        run_commits(plan, dry, repo, file)

        if not dry:
            if push or Confirm.ask("[bold cyan]Push to GitHub now?[/bold cyan]", default=False):
                console.print("[bold cyan] Pushing...[/bold cyan]")
                try:
                    subprocess.run(["git", "push"], cwd=repo, check=True)
                    console.print("[bold green]✓ PUSH SUCCESSFUL! Your repository is now up to date with GitHub.[/bold green]")
                except:
                    console.print("[red] Push failed. Do it manually.[/red]")

    except (RuntimeError, OSError) as error:

        console.print(
            f"[bold red]Git error: {error}[/bold red]"
        )

        raise typer.Exit(1)

if __name__ == "__main__":
    app()
