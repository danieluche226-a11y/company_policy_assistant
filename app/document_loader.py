from dataclasses import dataclass
from pathlib import Path
import re


@dataclass
class PolicySection:
    doc_id: str
    section: str
    heading: str
    text: str
    lines: list[str]


def load_policy_sections(directory: str | Path) -> list[PolicySection]:
    """Load Markdown policy files and split them at top-level ## headings."""
    root = Path(directory)
    sections: list[PolicySection] = []

    for path in sorted(root.glob("*.md")):
        content = path.read_text(encoding="utf-8")
        current_number = None
        current_heading = ""
        current_lines: list[str] = []

        def save_current():
            if current_number is not None:
                useful_lines = [
                    line.strip() for line in current_lines
                    if line.strip() and not line.strip().startswith(">")
                ]
                sections.append(PolicySection(
                    doc_id=path.stem,
                    section=current_number,
                    heading=current_heading,
                    text="\n".join(useful_lines),
                    lines=useful_lines,
                ))

        for line in content.splitlines():
            match = re.match(r"^##\s+(\d+)\.\s+(.*)$", line.strip())
            if match:
                save_current()
                current_number = match.group(1)
                current_heading = match.group(2).strip()
                current_lines = []
            elif current_number is not None:
                current_lines.append(line)

        save_current()

    return sections
