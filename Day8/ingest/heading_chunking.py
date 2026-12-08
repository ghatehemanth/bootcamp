MAX_CHUNK_SIZE = 1500
import re


def is_numbered_heading(line):
    line = line.strip()

    # Ignore table-of-contents dot leaders
    if re.search(r"\.{3,}", line):
        return False

    # Ignore numbered entries that describe durations or materials
    if re.match(r"^\d+\s+(Years?|Months?|Days?|Hours?|USB)\b", line, re.IGNORECASE):
        return False

    pattern = r"^\d+(?:\.\d+)?\s+[A-Z].{5,}"

    return bool(re.match(pattern, line))


STANDALONE_HEADINGS = {
    "membership",
    "library rules",
    "general rules",
    "library timings",
}


def is_standalone_heading(line):
    return line.strip().lower() in STANDALONE_HEADINGS


def is_heading(line):
    return (
        is_numbered_heading(line)
        or is_standalone_heading(line)
    )


MAX_CHUNK_SIZE = 1500


def split_content(content):
    lines = content.splitlines()

    pieces = []
    current_lines = []
    current_size = 0

    for line in lines:
        line_size = len(line) + (1 if current_lines else 0)

        if current_lines and current_size + line_size > MAX_CHUNK_SIZE:
            pieces.append("\n".join(current_lines))
            current_lines = [line]
            current_size = len(line)
        else:
            current_lines.append(line)
            current_size += line_size

    if current_lines:
        pieces.append("\n".join(current_lines))

    return pieces


def heading_based_chunk(pages):
    chunks = []
    current_heading = None
    previous_source = None

    for page in pages:
        if page["source"] != previous_source:
            current_heading = None
            previous_source = page["source"]

        lines = page["text"].splitlines()
        current_content = []

        for line in lines:
            line = line.strip()

            if not line:
                continue

            if is_heading(line):
                if current_content:
                    content = "\n".join(current_content)

                    if len(content) >= 100:
                        for piece in split_content(content):
                            chunks.append({
                                "source": page["source"],
                                "page": page["page"],
                                "heading": current_heading,
                                "content": piece,
                                "chunk_size": len(piece),
                            })

                current_heading = line
                current_content = [line]

            else:
                current_content.append(line)

        if current_content:
            content = "\n".join(current_content)

            if len(content) >= 100:
                for piece in split_content(content):
                    chunks.append({
                        "source": page["source"],
                        "page": page["page"],
                        "heading": current_heading,
                        "content": piece,
                        "chunk_size": len(piece),
                    })

    return chunks



if __name__ == "__main__":
    test_lines = [
        "12 Prohibited Conduct",
        "12.1 Prohibited Conduct",
        "15.9 Overdue Charges, Loss of Books and Identity Card",
        "15.9.1 First 10 days after due date",
        "a. Bringing books into the examination room",
        "1. Student, teaching and non-teaching staff",
        "Membership",
        "LIBRARY RULES",
        "Students and staff of VSKUB are eligible to access the library",
    ]

    for line in test_lines:
        print(f"{is_heading(line)} -> {line}")
        