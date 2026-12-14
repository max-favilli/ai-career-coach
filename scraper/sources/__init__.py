"""Job sources for job_hunter.py.

Each source returns records with the same shape the pipeline uses everywhere:

    job_id       unique across sources (LinkedIn: the numeric id; ATS: "<prefix>-<board>-<id>")
    title, company, location, url
    date         ISO date the posting was published or last updated, when known
    description  plain text (may be empty for sources that need a detail fetch)
    source       "linkedin", "greenhouse", "lever", "ashby" or "workable"
"""
