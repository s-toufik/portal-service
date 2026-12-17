class ScreenshotNotFound(LookupError):
    def __init__(self, issue_id: str) -> None:
        super().__init__(f"Issue {issue_id} has no screenshot")
        self.issue_id = issue_id
