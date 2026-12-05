
import json

from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable

from pydantic import ValidationError

from .models import Conversation


@dataclass
class RejectedRecord:
    line_number: int
    call_id: str | None
    reason: str


@dataclass
class IngestionReport:
    accepted: list[Conversation] = field(default_factory=list)
    rejected: list[RejectedRecord] = field(default_factory=list)
    blank_lines: int = 0

    @property
    def total_seen(self) -> int:
        return len(self.accepted) + len(self.rejected) + self.blank_lines


def ingest_records(lines: Iterable[str]) -> IngestionReport:
    """
    Validate JSONL conversation records.

    The first valid occurrence of a call_id is accepted.
    Later occurrences are rejected as duplicates.
    """

    report = IngestionReport()
    seen_call_ids: set[str] = set()

    for line_number, line in enumerate(lines, start=1):

        # Ignore empty lines
        if not line.strip():
            report.blank_lines += 1
            continue

        # Convert JSON text into a Python object
        try:
            raw_data = json.loads(line)

        except json.JSONDecodeError as exc:
            report.rejected.append(
                RejectedRecord(
                    line_number=line_number,
                    call_id=None,
                    reason=f"Invalid JSON: {exc.msg}",
                )
            )
            continue

        # Validate conversation structure
        try:
            conversation = Conversation.model_validate(raw_data)

        except ValidationError as exc:
            safe_errors = exc.errors(
                include_input=False,
                include_url=False,
            )

            details = "; ".join(
                f"{'.'.join(map(str, error['loc']))}: {error['msg']}"
                for error in safe_errors
            )

            report.rejected.append(
                RejectedRecord(
                    line_number=line_number,
                    call_id=(
                        raw_data.get("call_id")
                        if isinstance(raw_data, dict)
                        and isinstance(raw_data.get("call_id"), str)
                        else None
                    ),
                    reason=f"Validation failed: {details}",
                )
            )
            continue

        # Reject duplicate call IDs
        if conversation.call_id in seen_call_ids:
            report.rejected.append(
                RejectedRecord(
                    line_number=line_number,
                    call_id=conversation.call_id,
                    reason="Duplicate call ID",
                )
            )
            continue

        # Accept valid conversation
        seen_call_ids.add(conversation.call_id)
        report.accepted.append(conversation)

    return report


def load_jsonl(file_path: str | Path) -> IngestionReport:
    """
    Read conversations from a JSON Lines (.jsonl) file.
    """

    path = Path(file_path)

    with path.open("r", encoding="utf-8") as file:
        return ingest_records(file)
