"""What a status is called in a sentence the person reads (decision 0027 B2, CR-026 mục I): the data, the API and
statuses.yaml keep the original name ("MY Self-Rated"); only the text changes ("Self Rated"). The same table as
`STATUS_LABEL` in frontend/src/lib/status.ts: change one, change both."""

STATUS_LABEL = {'MY Self-Rated': 'Self Rated', 'MY Manager-Rated': 'Manager Rated', 'MY Completed': 'Mid-Year Completed',
                'YE Self-Rated': 'Year-End Self Rated', 'YE Self-Missing': 'Year-End Self Missing',      # INC-7a: no "YE" either
                'YE Manager-Rated': 'Year-End Manager Rated', 'YE Manager-Missing': 'Year-End Manager Missing'}


def label(status: str) -> str:
    return STATUS_LABEL.get(status, status)
