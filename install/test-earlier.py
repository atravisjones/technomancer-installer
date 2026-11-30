"""Setup over a folder an earlier company setup made: one way to Roofr, and nothing lost.

Runs in a scratch home. The section's real fingerprint is swapped for a made-up section's, so no
company's text has to live in this repository.
"""
import hashlib
import os
import sys
import tempfile
from pathlib import Path

home = Path(tempfile.mkdtemp(prefix="earlier-")).resolve()
for name in ("TM_BRIDGE_TOKEN", "TM_BRIDGE_URL"):
    os.environ[name] = ""
os.environ.update(HOME=str(home), USERPROFILE=str(home), ASSISTANT_SKIP_INSTALLS="1", ASSISTANT_SKIP_CHROME="1")
sys.path.insert(0, str(Path(__file__).resolve().parent))
import wizard  # noqa: E402

BODY = "\nRead jobs with the `roofr-api` skill. The key is in `.env`.\n\n"
wizard.OWN_ROOFR_HASH = hashlib.sha256(" ".join(BODY.split()).encode("utf-8")).hexdigest()
ANSWERS = {"assistant": "Ada", "user": "Pat", "role": "Recruiter", "company": "Example Co", "industry": "roofing",
           "crm": "roofr", "crm_name": "Pat Example", "phone": "", "keys": {}, "main": "claude", "tools": ["claude"]}


def folder(body=BODY):
    work = home / "ada"
    if work.exists():
        import shutil
        shutil.rmtree(work)
    (work / ".claude" / "skills" / "roofr-api").mkdir(parents=True)
    (work / ".claude" / "skills" / "roofr-api" / "SKILL.md").write_text("---\nname: roofr-api\n---\n", encoding="utf-8")
    (work / ".env").write_text("ROOFR_EXTERNAL_TOKEN=earlier_key_not_real_000000\n", encoding="utf-8")
    (work / ".assistant-name").write_text("Ada\n", encoding="utf-8")
    (work / "START-HERE.md").write_text("Type `$start`\n", encoding="utf-8")
    (work / "CLAUDE.md").write_text("# ADA\n\n**Name:** Pat\n**Role:** Recruiter at Example Co\n\n---\n\n## Part 3: Example Co Data (Roofr)\n"
                                    + body + "---\n\n## Part 4: Rest\n\nmy rule\n", encoding="utf-8")
    return work


def check(name, good):
    print(("  ok    " if good else "  FAIL  ") + name)
    if not good:
        sys.exit(1)


def skills(work):
    return sorted(p.name for p in (work / ".claude" / "skills").iterdir())


work = folder()
found = wizard.existing_assistants()
check("the page is told about it, without its key", len(found) == 1 and found[0]["ownRoofr"] and found[0]["setup"]["role"] == "Recruiter"
      and found[0]["setup"]["company"] == "Example Co" and found[0]["setup"]["main"] == "codex" and "not_real" not in str(found))
for again in (False, True):
    wizard.write_systems(dict(ANSWERS), work, [])
    text = (work / "CLAUDE.md").read_text(encoding="utf-8")
    check("one way to Roofr, the one it had" + (" (second run)" if again else ""), skills(work) == ["roofr-api"] and text.count("## Part 3") == 1
          and "with no browser" in text and "my rule" in text and "## Part 4" in text)
check("its key is kept", "earlier_key_not_real_000000" in (work / ".env").read_text(encoding="utf-8"))
check("a copy of the old CLAUDE.md is kept", "Example Co Data" in (work / "reports" / "earlier-setup" / "CLAUDE.md").read_text(encoding="utf-8"))

work = folder(BODY + "my edit\n\n")
wizard.write_systems(dict(ANSWERS), work, [])
check("a section edited by hand is left alone", "my edit" in (work / "CLAUDE.md").read_text(encoding="utf-8") and skills(work) == ["roofr-api"])

work = folder()
wizard.BRIDGE_URL, wizard.INSTALLER_TOKEN = "https://bridge.example.com/api", "bridge_not_real_0000000000000"
wizard.write_systems(dict(ANSWERS), work, [])
check("with a data bridge the earlier skill is moved, not deleted", skills(work) == ["connect-crm", "crm-roofr"]
      and (work / "reports" / "earlier-setup" / "roofr-api-claude" / "SKILL.md").exists())
print("All checks passed.")
