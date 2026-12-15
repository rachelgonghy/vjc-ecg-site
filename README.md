# ECG @ VJC pages (GitHub Pages)

## How to publish
1. On github.com, create a new **public** repository called `vjc-ecg`.
2. Click **Add file → Upload files**, drag in every file from this folder (including `.nojekyll`), then click **Commit changes**.
3. Go to **Settings → Pages**. Under "Build and deployment", set Source to **Deploy from a branch**, Branch to **main**, folder **/ (root)**, then **Save**.
4. Wait 1–2 minutes. Your pages will be live at the addresses below. Replace YOUR-USERNAME with your GitHub username.

## Embedding in Google Sites
In Google Sites: **Insert → Embed → By URL**, paste the page's address from the table, then resize the box to fill the page.

## Updating a page later
Upload the new file with the **same name** and commit. It replaces the old one, and the address stays the same.

## Page addresses
| Page | File | Address |
|---|---|---|
| Book an ECG Session | book-an-ecg-session.html | https://YOUR-USERNAME.github.io/vjc-ecg/book-an-ecg-session.html |
| ECG Calendar | ecg-calendar.html | https://YOUR-USERNAME.github.io/vjc-ecg/ecg-calendar.html |
| ECG Chatbot | ecg-chatbot.html | https://YOUR-USERNAME.github.io/vjc-ecg/ecg-chatbot.html |
| EdVantage! Fair | edvantage-fair.html | https://YOUR-USERNAME.github.io/vjc-ecg/edvantage-fair.html |
| EU, ANZ & Asia | eu-anz-asia.html | https://YOUR-USERNAME.github.io/vjc-ecg/eu-anz-asia.html |
| Events & Programmes | events-and-programmes.html | https://YOUR-USERNAME.github.io/vjc-ecg/events-and-programmes.html |
| External Links | external-links.html | https://YOUR-USERNAME.github.io/vjc-ecg/external-links.html |
| Get Started Here | get-started-here.html | https://YOUR-USERNAME.github.io/vjc-ecg/get-started-here.html |
| Graduate Employment Survey | graduate-employment-survey.html | https://YOUR-USERNAME.github.io/vjc-ecg/graduate-employment-survey.html |
| H2 Degree Mapping Advisor | h2-degree-mapping-advisor.html | https://YOUR-USERNAME.github.io/vjc-ecg/h2-degree-mapping-advisor.html |
| H2 Subject Eligibility Advisor | h2-subject-eligibility-advisor.html | https://YOUR-USERNAME.github.io/vjc-ecg/h2-subject-eligibility-advisor.html |
| Home | home.html | https://YOUR-USERNAME.github.io/vjc-ecg/home.html |
| Interactive Map | interactive-map.html | https://YOUR-USERNAME.github.io/vjc-ecg/interactive-map.html |
| Interview Processes | interview-processes.html | https://YOUR-USERNAME.github.io/vjc-ecg/interview-processes.html |
| JC1 Work Shadowing Programme | jc1-work-shadowing-programme.html | https://YOUR-USERNAME.github.io/vjc-ecg/jc1-work-shadowing-programme.html |
| Learning Journeys | learning-journeys.html | https://YOUR-USERNAME.github.io/vjc-ecg/learning-journeys.html |
| Local Universities | local-universities.html | https://YOUR-USERNAME.github.io/vjc-ecg/local-universities.html |
| Local University Panel Discussion | local-university-panel-discussion.html | https://YOUR-USERNAME.github.io/vjc-ecg/local-university-panel-discussion.html |
| Meet the Team | meet-the-team.html | https://YOUR-USERNAME.github.io/vjc-ecg/meet-the-team.html |
| New University Courses | new-university-courses.html | https://YOUR-USERNAME.github.io/vjc-ecg/new-university-courses.html |
| Opportunity Search Portal | opportunity-search-portal.html | https://YOUR-USERNAME.github.io/vjc-ecg/opportunity-search-portal.html |
| Overseas Education Portal | overseas-education-portal.html | https://YOUR-USERNAME.github.io/vjc-ecg/overseas-education-portal.html |
| Overseas Universities | overseas-universities.html | https://YOUR-USERNAME.github.io/vjc-ecg/overseas-universities.html |
| Partner Organisations | partner-organisations.html | https://YOUR-USERNAME.github.io/vjc-ecg/partner-organisations.html |
| Pre-U Scholarships | pre-u-scholarships.html | https://YOUR-USERNAME.github.io/vjc-ecg/pre-u-scholarships.html |
| Project EdVantage | project-edvantage.html | https://YOUR-USERNAME.github.io/vjc-ecg/project-edvantage.html |
| Rank Points Calculator | rank-points-calculator.html | https://YOUR-USERNAME.github.io/vjc-ecg/rank-points-calculator.html |
| Scholarships & Interviews | scholarships-and-interviews.html | https://YOUR-USERNAME.github.io/vjc-ecg/scholarships-and-interviews.html |
| Talk Allocation Portal | talk-allocation-portal.html | https://YOUR-USERNAME.github.io/vjc-ecg/talk-allocation-portal.html |
| UK | uk.html | https://YOUR-USERNAME.github.io/vjc-ecg/uk.html |
| Undergraduate Scholarships | undergraduate-scholarships.html | https://YOUR-USERNAME.github.io/vjc-ecg/undergraduate-scholarships.html |
| University Applications | university-applications.html | https://YOUR-USERNAME.github.io/vjc-ecg/university-applications.html |
| US | us.html | https://YOUR-USERNAME.github.io/vjc-ecg/us.html |
| Useful Resources | useful-resources.html | https://YOUR-USERNAME.github.io/vjc-ecg/useful-resources.html |

`index.html` is a copy of `home.html`, so https://YOUR-USERNAME.github.io/vjc-ecg/ also opens the Home page.

## The ECG Chatbot
GitHub Pages can only host pages, not the chatbot's backend (`_worker.js`). Keep the chatbot on Cloudflare (vjc-ecg-chatbot.pages.dev). The `ecg-chatbot.html` page here still sends questions to the Cloudflare backend.

## Graduate Employment Survey page
The survey explorer is built into `local-universities.html` (its Graduate Employment Survey section) and is also a page of its own, `graduate-employment-survey.html`. Both are built from MOE's survey data on data.gov.sg (`ges/ges.csv`).
When a new year's survey comes out, download the CSV again from
https://data.gov.sg/datasets/d_3c55210de27fcccda2ed0c63fdd2b352/view, save it over `ges/ges.csv`,
then run `python3 ges/build.py` from the repo root, which updates both pages and the chatbot's data (`ges/ges.json`) (or `python3 ges/build.py --download` to fetch it automatically).

If MOE has published a new survey but data.gov.sg has not added it yet, download MOE's six per-university
GES PDFs (moe.gov.sg) and run `python3 ges/add-moe-pdfs.py YEAR NUS.pdf NTU.pdf SMU.pdf SIT.pdf SUSS.pdf SUTD.pdf`
(needs `pip install pdfplumber`), then `python3 ges/build.py`. The 2025 survey was added this way, from:
- NUS: https://www.moe.gov.sg/api/media/a43cdd0b-4f2d-44f8-a98c-7ff48a7670ac/Web-Publication-NUS-GES-2025.pdf
- NTU: https://www.moe.gov.sg/media/files/post-secondary/ges-2025/Web%20Publication%20NTU%20GES%202025.pdf
- SMU: https://www.moe.gov.sg/media/files/post-secondary/ges-2025/093fcc3f-cb3d-4426-abaa-830d4d4f00d1.pdf
- SIT: https://www.moe.gov.sg/api/media/5dc43fac-54f5-4626-99c8-b0963b0b5f8d/Web-Publication-SIT-GES-2025.pdf
- SUSS: https://www.moe.gov.sg/api/media/40ff47c3-10de-4f5d-aea9-e555114ae38a/Web-Publication-SUSS-GES-2025.pdf
- SUTD: https://www.moe.gov.sg/api/media/fec4d7e8-482c-40b1-950d-8936d9a49bc0/Web-Publication-SUTD-GES-2025.pdf
From 2025 MOE reports "secured employment" and "currently employed" separately; "currently employed" has the same
definition as the earlier overall employment rate, so that is what the page shows as "Employed".
`--download` keeps any year that data.gov.sg does not have yet.

