import sys
from pathlib import Path


def error_message_detail(error, error_detail=sys):
    tb = getattr(error, "__traceback__", None) or error_detail.exc_info()[2]
    if tb is None:
        return str(error)
    while tb.tb_next:
        tb = tb.tb_next
    filename = Path(tb.tb_frame.f_code.co_filename).name
    return f"{filename}:{tb.tb_lineno} - {error}"


class CustomException(Exception):
    """Add a source location for logs, even when wrapping a nested call."""

    def __init__(self, error, error_details=sys):
        super().__init__(error_message_detail(error, error_details))
