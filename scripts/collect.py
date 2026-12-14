#!/usr/bin/env python3
"""Сбор и проверка сдач по submissions.csv."""
import argparse
import csv
import hashlib
import re
import shutil
import subprocess
import sys
from pathlib import Path


def run(command, cwd=None, check=True):
    return subprocess.run(command, cwd=cwd, text=True, capture_output=True, check=check)


def mirror(repo, cache):
    name = repo.rstrip("/").split("/")[-1]
    if name.endswith(".git"):
        name = name[:-4]
    digest = hashlib.md5(repo.encode("utf-8")).hexdigest()[:8]
    path = cache / f"{name}-{digest}.git"
    if path.exists():
        run(["git", "-C", str(path), "remote", "update", "--prune"], check=False)
    else:
        run(["git", "clone", "--mirror", repo, str(path)])
    return path


def resolve(mirror_path, ref):
    result = run(["git", "-C", str(mirror_path), "rev-parse", f"{ref}^{{commit}}"], check=False)
    return result.stdout.strip() if result.returncode == 0 else None


def safe_name(value):
    slug = "".join(
        char if char.isascii() and (char.isalnum() or char in "-_") else "_"
        for char in value
    )
    slug = re.sub(r"_+", "_", slug).strip("_") or "student"
    digest = hashlib.md5(value.encode("utf-8")).hexdigest()[:8]
    return f"{slug}-{digest}"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--submissions", default="submissions.csv")
    parser.add_argument("--validator", default="scripts/validate.py")
    parser.add_argument("--history-checker", default="scripts/check_history.py")
    parser.add_argument("--cache", default=".collect/cache")
    parser.add_argument("--work", default=".collect/work")
    parser.add_argument("--report", default="report.md")
    parser.add_argument("--strict", action="store_true", help="считать предупреждения ошибками")
    args = parser.parse_args()

    cache = Path(args.cache)
    cache.mkdir(parents=True, exist_ok=True)
    work = Path(args.work)
    work.mkdir(parents=True, exist_ok=True)
    validator = Path(args.validator).resolve()
    history_checker = Path(args.history_checker).resolve()

    rows = []
    with open(args.submissions, newline="", encoding="utf-8-sig") as handle:
        for row in csv.DictReader(handle):
            if row.get("repo") and row.get("sprint"):
                rows.append(row)

    results = []
    for row in rows:
        student = row.get("student", "").strip()
        repo = row["repo"].strip()
        sprint = row["sprint"].strip()
        tag = (row.get("tag") or f"sprint-{sprint}").strip()
        sha = row.get("sha", "").strip()
        status = "OK"
        details = []
        try:
            mirror_path = mirror(repo, cache)
            resolved = resolve(mirror_path, tag)
            if not resolved:
                status = "ОШИБКА"
                details.append(f"тег {tag} не найден")
            else:
                if sha and sha != resolved:
                    status = "ОШИБКА"
                    details.append(f"SHA не совпадает: в заявке {sha[:8]}, в теге {resolved[:8]}")
                if not sprint.isdigit() or not 1 <= int(sprint) <= 4:
                    status = "ОШИБКА"
                    details.append(f"номер спринта «{sprint}» должен быть целым от 1 до 4")
                else:
                    destination = work / f"{safe_name(student or 'student')}-s{sprint}"
                    if destination.exists():
                        shutil.rmtree(destination, ignore_errors=True)
                    run(["git", "-C", str(mirror_path), "worktree", "add", "--detach", str(destination), resolved])
                    validate_command = [
                        sys.executable,
                        str(validator),
                        "--root",
                        str(destination),
                        "--sprint",
                        sprint,
                    ]
                    if args.strict:
                        validate_command.append("--strict")
                    check = run(validate_command, check=False)
                    if check.returncode != 0:
                        status = "ОШИБКА"
                    details.append(check.stdout.strip())

                    if history_checker.exists():
                        history_command = [
                            sys.executable,
                            str(history_checker),
                            "--repo",
                            str(mirror_path),
                            "--tag",
                            tag,
                            "--sprint",
                            sprint,
                        ]
                        if args.strict:
                            history_command.append("--strict")
                        history = run(history_command, check=False)
                        if history.returncode != 0:
                            status = "ОШИБКА"
                        details.append(history.stdout.strip())
                    else:
                        details.append(f"проверка истории пропущена: нет {history_checker}")
                    run(["git", "-C", str(mirror_path), "worktree", "remove", "--force", str(destination)], check=False)
        except Exception as exc:
            status = "ОШИБКА"
            details.append(str(exc))
        results.append((student, repo, sprint, tag, sha, status, "\n\n".join(details)))

    with open(args.report, "w", encoding="utf-8") as handle:
        handle.write("# Отчёт по сдачам\n\n")
        handle.write("| Студент | Спринт | Тег | SHA | Статус |\n")
        handle.write("|---|---|---|---|---|\n")
        for student, repo, sprint, tag, sha, status, _ in results:
            handle.write(f"| {student} | {sprint} | {tag} | {sha[:8]} | {status} |\n")
        handle.write("\n## Подробности\n\n")
        for student, repo, sprint, tag, sha, status, details in results:
            handle.write(f"### {student}, спринт {sprint}\n\n")
            handle.write(f"Репозиторий: {repo}\n\n")
            handle.write("```\n")
            handle.write(details or "без замечаний")
            handle.write("\n```\n\n")

    errors = sum(1 for item in results if item[5] != "OK")
    print(f"Проверено: {len(results)}, ошибок: {errors}. Отчёт: {args.report}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
