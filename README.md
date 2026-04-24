# Job Application Tracker

A simple job application tracker built with Streamlit, SQLite, and Anthropic Claude API.

## Features

- Add jobs manually or by pasting job descriptions (auto-filled using Claude)
- Dashboard with table and kanban views
- Track job title, company, location, salary, job type, status, notes, URL

## Setup

1. Install dependencies:
   pip install -r requirements.txt

2. Set your Anthropic API key:
   export ANTHROPIC_API_KEY=your_api_key_here

3. Run the app:
   streamlit run job_tracker.py

## Usage

- Use the sidebar to navigate between Add Job and Dashboard.
- For adding jobs, choose manual entry or paste a job description to auto-extract fields.
- View jobs in table or kanban format on the dashboard.

The database (jobs.db) will be created automatically in the same folder.
