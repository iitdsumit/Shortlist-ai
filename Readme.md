# Resume-based experience matching

Students do not enter work history in the dashboard. ShortlistAI reads experience statements and dated roles from uploaded resumes, and compares that evidence with experience requirements extracted from job descriptions. Dated roles are considered only inside a resume experience section; internships and part-time roles receive half weight. When the resume does not provide clear evidence, the experience score stays neutral and does not make the student ineligible. Job cards show the extracted evidence and soft experience fit.

Run the focused checks from `backend` with:

```powershell
python -m unittest test_experience_matching -v
```
for server uvicorn app.main:app --reload
for  job collecton again again -- python -m app.scheduler

Run all tests python -m pytest -v

Generate a detailed report python -m pytest -v --tb=short
for powercell
 to go to file cd "C:\coding vs\sumit_ai\shortlist-ai\backend"
Activate your virtual environment .\venv\Scripts\Activate.ps1

 Execute all tests      .\run_all_tests.ps1