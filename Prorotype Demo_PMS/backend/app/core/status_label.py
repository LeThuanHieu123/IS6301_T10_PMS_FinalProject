"""What a status is called in a sentence the person reads (decision 0027 B2, CR-026 mục I): the data, the API and
statuses.yaml keep the original name ("MY Self-Rated"); only the text changes ("Self Rated"). The same table as
`STATUS_LABEL` in frontend/src/lib/status.ts: change one, change both."""

STATUS_LABEL = {'MY Self-Rated': 'Self Rated', 'MY Manager-Rated': 'Manager Rated', 'MY Completed': 'Mid-Year Completed'}


def label(status: str) -> str:
    return STATUS_LABEL.get(status, status)
