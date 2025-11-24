from unidiff import PatchSet
from typing import List
from app.core.schemas import FileDiff

class DiffParser:
    # Converts a unified diff text into structured FileDiff objects.

    @staticmethod
    def parse_diff(diff_text: str) -> List[FileDiff]:
        # Parse unified diff text into FileDiff objects.

        if not diff_text or diff_text.strip() == "":
            return []

        patch = PatchSet(diff_text.splitlines(keepends=True))
        parsed_chunks: List[FileDiff] = []

        for patched_file in patch:
            filename = patched_file.path

            for hunk in patched_file:
                hunk_text = "".join([line.value for line in hunk])

                start_line = hunk.target_start or 0
                end_line = start_line + (hunk.target_length or 1) - 1

                additions = [line.value for line in hunk if line.is_added]
                deletions = [line.value for line in hunk if line.is_removed]

                parsed_chunks.append(FileDiff(file_path=filename, start_line=start_line, end_line=end_line, hunk_text=hunk_text, additions=additions, deletions=deletions))

        return parsed_chunks


def parse_diff_to_filediffs(diff_text: str) -> List[FileDiff]:
    """Convenience wrapper used by test utilities/routes."""
    return DiffParser.parse_diff(diff_text)