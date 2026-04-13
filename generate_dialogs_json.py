#!/usr/bin/env python3
"""
Generate a JSON export of all dialogs (commands, agents, skills, examples)
from the jsessler-star/claude-code repository.
"""

import json
import os
import re
import yaml
from pathlib import Path
from datetime import datetime

REPO_ROOT = Path("/home/user/claude-code")


def parse_frontmatter(content: str) -> tuple[dict, str]:
    """Parse YAML frontmatter and body from a markdown file."""
    frontmatter = {}
    body = content

    if content.startswith("---"):
        parts = content.split("---", 2)
        if len(parts) >= 3:
            try:
                frontmatter = yaml.safe_load(parts[1]) or {}
            except yaml.YAMLError:
                # Fallback: simple key-value parsing
                for line in parts[1].strip().split("\n"):
                    if ":" in line:
                        key, _, val = line.partition(":")
                        frontmatter[key.strip()] = val.strip()
            body = parts[2].strip()

    return frontmatter, body


def read_md_file(filepath: Path) -> dict:
    """Read a markdown file and return structured data."""
    try:
        content = filepath.read_text(encoding="utf-8")
    except Exception as e:
        return {"error": str(e), "path": str(filepath)}

    frontmatter, body = parse_frontmatter(content)
    rel_path = str(filepath.relative_to(REPO_ROOT))

    return {
        "file_path": rel_path,
        "frontmatter": frontmatter,
        "body": body,
        "raw_content": content,
    }


def collect_commands() -> list[dict]:
    """Collect all command files."""
    commands = []

    # Root commands
    root_cmd_dir = REPO_ROOT / ".claude" / "commands"
    if root_cmd_dir.exists():
        for f in sorted(root_cmd_dir.glob("**/*.md")):
            data = read_md_file(f)
            data["source"] = "project"
            data["command_name"] = f.stem
            commands.append(data)

    # Plugin commands
    plugins_dir = REPO_ROOT / "plugins"
    if plugins_dir.exists():
        for plugin_dir in sorted(plugins_dir.iterdir()):
            cmd_dir = plugin_dir / "commands"
            if cmd_dir.exists():
                for f in sorted(cmd_dir.glob("**/*.md")):
                    data = read_md_file(f)
                    data["source"] = f"plugin:{plugin_dir.name}"
                    data["plugin"] = plugin_dir.name
                    data["command_name"] = f.stem
                    commands.append(data)

    return commands


def collect_agents() -> list[dict]:
    """Collect all agent definition files."""
    agents = []

    plugins_dir = REPO_ROOT / "plugins"
    if plugins_dir.exists():
        for plugin_dir in sorted(plugins_dir.iterdir()):
            agents_dir = plugin_dir / "agents"
            if agents_dir.exists():
                for f in sorted(agents_dir.glob("**/*.md")):
                    data = read_md_file(f)
                    data["source"] = f"plugin:{plugin_dir.name}"
                    data["plugin"] = plugin_dir.name
                    data["agent_name"] = data.get("frontmatter", {}).get("name", f.stem)
                    agents.append(data)

    return agents


def collect_skills() -> list[dict]:
    """Collect all skill definition files."""
    skills = []

    plugins_dir = REPO_ROOT / "plugins"
    if plugins_dir.exists():
        for plugin_dir in sorted(plugins_dir.iterdir()):
            skills_dir = plugin_dir / "skills"
            if skills_dir.exists():
                for skill_md in sorted(skills_dir.glob("**/SKILL.md")):
                    data = read_md_file(skill_md)
                    data["source"] = f"plugin:{plugin_dir.name}"
                    data["plugin"] = plugin_dir.name
                    data["skill_name"] = data.get("frontmatter", {}).get("name", skill_md.parent.name)

                    # Collect supporting files
                    skill_dir = skill_md.parent
                    supporting_files = []
                    for subdir_name in ["references", "examples", "scripts"]:
                        subdir = skill_dir / subdir_name
                        if subdir.exists():
                            for sf in sorted(subdir.rglob("*")):
                                if sf.is_file():
                                    try:
                                        sf_content = sf.read_text(encoding="utf-8")
                                    except Exception:
                                        sf_content = "<binary or unreadable>"
                                    supporting_files.append({
                                        "path": str(sf.relative_to(REPO_ROOT)),
                                        "type": subdir_name,
                                        "name": sf.name,
                                        "content": sf_content,
                                    })
                    if supporting_files:
                        data["supporting_files"] = supporting_files

                    skills.append(data)

    return skills


def collect_examples() -> list[dict]:
    """Collect hookify example files."""
    examples = []

    examples_dir = REPO_ROOT / "plugins" / "hookify" / "examples"
    if examples_dir.exists():
        for f in sorted(examples_dir.glob("*.md")):
            data = read_md_file(f)
            data["source"] = "plugin:hookify"
            data["example_name"] = f.stem
            examples.append(data)

    return examples


def collect_hooks_config() -> list[dict]:
    """Collect hooks.json configuration files from plugins."""
    hooks = []

    plugins_dir = REPO_ROOT / "plugins"
    if plugins_dir.exists():
        for plugin_dir in sorted(plugins_dir.iterdir()):
            hooks_file = plugin_dir / "hooks" / "hooks.json"
            if hooks_file.exists():
                try:
                    content = json.loads(hooks_file.read_text(encoding="utf-8"))
                    hooks.append({
                        "file_path": str(hooks_file.relative_to(REPO_ROOT)),
                        "plugin": plugin_dir.name,
                        "config": content,
                    })
                except json.JSONDecodeError:
                    hooks.append({
                        "file_path": str(hooks_file.relative_to(REPO_ROOT)),
                        "plugin": plugin_dir.name,
                        "error": "Invalid JSON",
                    })

    return hooks


def collect_plugin_manifests() -> list[dict]:
    """Collect plugin.json manifest files."""
    manifests = []

    plugins_dir = REPO_ROOT / "plugins"
    if plugins_dir.exists():
        for plugin_dir in sorted(plugins_dir.iterdir()):
            manifest = plugin_dir / ".claude-plugin" / "plugin.json"
            if manifest.exists():
                try:
                    content = json.loads(manifest.read_text(encoding="utf-8"))
                    manifests.append({
                        "file_path": str(manifest.relative_to(REPO_ROOT)),
                        "plugin": plugin_dir.name,
                        "manifest": content,
                    })
                except json.JSONDecodeError:
                    pass

    return manifests


def main():
    commands = collect_commands()
    agents = collect_agents()
    skills = collect_skills()
    examples = collect_examples()
    hooks = collect_hooks_config()
    manifests = collect_plugin_manifests()

    export = {
        "meta": {
            "account": {
                "login": "jsessler-star",
                "name": "Jens Seßler",
                "email": "j.sessler@akayou.de",
                "profile_url": "https://github.com/jsessler-star",
                "created_at": "2025-07-27T23:16:17Z",
            },
            "repository": "jsessler-star/claude-code",
            "exported_at": datetime.now().isoformat(),
            "description": "Export aller Dialoge (Commands, Agents, Skills, Examples, Hooks) aus dem Repository",
        },
        "summary": {
            "total_items": len(commands) + len(agents) + len(skills) + len(examples) + len(hooks),
            "commands_count": len(commands),
            "agents_count": len(agents),
            "skills_count": len(skills),
            "examples_count": len(examples),
            "hooks_configs_count": len(hooks),
            "plugins_count": len(manifests),
        },
        "plugins": manifests,
        "dialogs": {
            "commands": commands,
            "agents": agents,
            "skills": skills,
            "examples": examples,
            "hooks_configs": hooks,
        },
    }

    output_path = REPO_ROOT / "dialogs_export.json"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(export, f, indent=2, ensure_ascii=False, default=str)

    print(f"Export complete: {output_path}")
    print(f"  Commands: {len(commands)}")
    print(f"  Agents:   {len(agents)}")
    print(f"  Skills:   {len(skills)}")
    print(f"  Examples: {len(examples)}")
    print(f"  Hooks:    {len(hooks)}")
    print(f"  Plugins:  {len(manifests)}")
    print(f"  Total:    {export['summary']['total_items']} items")


if __name__ == "__main__":
    main()
