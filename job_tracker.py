import streamlit as st
import sqlite3
import os
import pandas as pd
from anthropic import Anthropic
import json
from datetime import datetime

# Database setup
def create_table():
    conn = sqlite3.connect('jobs.db')
    c = conn.cursor()
    c.execute('CREATE TABLE IF NOT EXISTS jobs (id INTEGER PRIMARY KEY, company TEXT, role TEXT, status TEXT DEFAULT \'Applied\', date_applied TEXT, location TEXT, salary TEXT, job_type TEXT, job_link TEXT, key_skills TEXT, notes TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP)')
    conn.commit()
    conn.close()

def add_job(company, role, status, date_applied, location, salary, job_type, job_link, key_skills, notes):
    if date_applied is None:
        date_applied = datetime.now().strftime('%Y-%m-%d')
    conn = sqlite3.connect('jobs.db')
    c = conn.cursor()
    c.execute('INSERT INTO jobs (company, role, status, date_applied, location, salary, job_type, job_link, key_skills, notes) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)', (company, role, status, date_applied, location, salary, job_type, job_link, key_skills, notes))
    conn.commit()
    conn.close()

def get_jobs():
    conn = sqlite3.connect('jobs.db')
    c = conn.cursor()
    c.execute('SELECT id, company, role, status, date_applied, location, salary, job_type, job_link, key_skills, notes, created_at FROM jobs ORDER BY created_at DESC')
    rows = c.fetchall()
    conn.close()
    return rows

# Claude API for extracting fields
def extract_fields(job_description):
    api_key = os.getenv('ANTHROPIC_API_KEY')
    if not api_key:
        return {}, 'ANTHROPIC_API_KEY environment variable not set.'
    
    client = Anthropic(api_key=api_key)
    prompt = '''Extract the following fields from the job description below. Return only a valid JSON object with these keys: role, company, location, salary, job_type, status, notes, job_link, key_skills. If a field is not found, use an empty string.

Job Description:
''' + job_description
    
    try:
        response = client.messages.create(
            model='claude-sonnet-4-5',
            max_tokens=1000,
            messages=[{'role': 'user', 'content': prompt}]
        )
        content = response.content[0].text.strip()
        # Remove any markdown code blocks if present
        if content.startswith('```json'):
            content = content[7:]
        if content.endswith('```'):
            content = content[:-3]
        content = content.strip()
        data = json.loads(content)
        return data, None
    except Exception as e:
        return {}, f'Error extracting fields: {e}'

# Streamlit app
def main():
    st.set_page_config(page_title='Job Application Tracker')
    st.title('Job Application Tracker')
    
    create_table()
    
    menu = st.sidebar.selectbox('Menu', ['Add Job', 'Dashboard'])
    
    if menu == 'Add Job':
        st.header('Add New Job')
        
        option = st.radio('How to add the job?', ['Manual Entry', 'Paste Job Description'])
        
        if option == 'Manual Entry':
            with st.form('manual_form'):
                role = st.text_input('Role')
                company = st.text_input('Company')
                location = st.text_input('Location')
                salary = st.text_input('Salary')
                job_type = st.selectbox('Job Type', ['Full-time', 'Part-time', 'Contract', 'Internship', 'Freelance'])
                status = st.selectbox('Status', ['Saved', 'Applied', 'Interviewing', 'Offer', 'Rejected'])
                notes = st.text_area('Notes')
                job_link = st.text_input('Job Link')
                key_skills = st.text_input('Key Skills')
                date_applied = st.text_input('Date Applied', value=datetime.now().strftime('%Y-%m-%d'))
                
                submitted = st.form_submit_button('Add Job')
                if submitted:
                    if role and company:
                        add_job(company, role, status, date_applied, location, salary, job_type, job_link, key_skills, notes)
                        st.success('Job added successfully!')
                    else:
                        st.error('Role and Company are required.')
        
        elif option == 'Paste Job Description':
            job_desc = st.text_area('Paste the job description here')
            
            if st.button('Extract Fields'):
                if job_desc.strip():
                    fields, error = extract_fields(job_desc)
                    if error:
                        st.session_state.extract_error = error
                        st.session_state.extracted_fields = {}
                        st.rerun()
                    else:
                        st.session_state.extracted_fields = fields
                        if 'extract_error' in st.session_state:
                            del st.session_state.extract_error
                        st.rerun()
                else:
                    st.error('Please paste a job description.')
            
            if 'extracted_fields' in st.session_state:
                if 'extract_error' in st.session_state:
                    st.error(st.session_state.extract_error)
                fields = st.session_state.extracted_fields
                st.subheader('Extracted Fields (Edit if needed)')
                
                with st.form('extracted_form'):
                    role = st.text_input('Role', value=fields.get('role', ''))
                    company = st.text_input('Company', value=fields.get('company', ''))
                    location = st.text_input('Location', value=fields.get('location', ''))
                    salary = st.text_input('Salary', value=fields.get('salary', ''))
                    job_type = st.selectbox('Job Type', ['Full-time', 'Part-time', 'Contract', 'Internship', 'Freelance'], 
                                           index=['Full-time', 'Part-time', 'Contract', 'Internship', 'Freelance'].index(fields.get('job_type', 'Full-time')) if fields.get('job_type') in ['Full-time', 'Part-time', 'Contract', 'Internship', 'Freelance'] else 0)
                    status = st.selectbox('Status', ['Saved', 'Applied', 'Interviewing', 'Offer', 'Rejected'], 
                                         index=['Saved', 'Applied', 'Interviewing', 'Offer', 'Rejected'].index(fields.get('status', 'Saved')) if fields.get('status') in ['Saved', 'Applied', 'Interviewing', 'Offer', 'Rejected'] else 0)
                    notes = st.text_area('Notes', value=fields.get('notes', ''))
                    job_link = st.text_input('Job Link', value=fields.get('job_link', ''))
                    key_skills = st.text_input('Key Skills', value=fields.get('key_skills', ''))
                    date_applied = st.text_input('Date Applied', value=fields.get('date_applied', datetime.now().strftime('%Y-%m-%d')))
                    
                    submitted = st.form_submit_button('Add Job')
                    if submitted:
                        if role and company:
                            add_job(company, role, status, date_applied, location, salary, job_type, job_link, key_skills, notes)
                            st.success('Job added successfully!')
                            del st.session_state.extracted_fields
                            if 'extract_error' in st.session_state:
                                del st.session_state.extract_error
                        else:
                            st.error('Role and Company are required.')
    
    elif menu == 'Dashboard':
        st.header('Dashboard')
        
        jobs = get_jobs()
        
        if not jobs:
            st.info('No jobs added yet.')
            return
        
        view = st.radio('View', ['Table', 'Kanban'])
        
        if view == 'Table':
            df = pd.DataFrame(jobs, columns=['ID', 'Company', 'Role', 'Status', 'Date Applied', 'Location', 'Salary', 'Job Type', 'Job Link', 'Key Skills', 'Notes', 'Created At'])
            st.dataframe(df)
        
        elif view == 'Kanban':
            statuses = ['Saved', 'Applied', 'Interviewing', 'Offer', 'Rejected']
            cols = st.columns(len(statuses))
            
            for i, status in enumerate(statuses):
                with cols[i]:
                    st.subheader(f'{status} ({sum(1 for job in jobs if job[6] == status)})')
                    status_jobs = [job for job in jobs if job[6] == status]
                    for job in status_jobs:
                        with st.expander(f'{job[1]} at {job[2]}'):
                            st.write(f'**Location:** {job[5]}')
                            st.write(f'**Salary:** {job[6]}')
                            st.write(f'**Job Type:** {job[7]}')
                            st.write(f'**Notes:** {job[10]}')
                            if job[8]:
                                st.write(f'**Job Link:** {job[8]}')
                            st.write(f'**Added:** {job[11]}')

if __name__ == '__main__':
    main()

