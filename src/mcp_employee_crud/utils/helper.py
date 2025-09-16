def format_rows(rows: list[dict]) -> str:
    """Convert list of dicts to readable English."""
    output = []
    for row in rows:
        row_desc = ", ".join([f"{k}: {v}" for k, v in row.items()])
        output.append(row_desc)
    return "\n".join(output)
