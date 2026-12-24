const API = window.SHORTLIST_API_URL || "http://127.0.0.1:8000";
const token = localStorage.getItem("access_token");
const applicationStatuses = ["Saved", "Applied", "Interview", "Rejected", "Selected"];
let recommendationData = { recommendations: [], needs_review_recommendations: [] };

if (!token) window.location.href = "login.html";

function escapeHtml(value) {
    return String(value ?? "").replace(/[&<>"']/g, char => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[char]);
}

async function api(path, options = {}) {
    const response = await fetch(`${API}${path}`, {
        ...options,
        headers: { Authorization: `Bearer ${token}`, ...(options.headers || {}) }
    });
    if (response.status === 401) {
        logout();
        throw new Error("Please log in again.");
    }
    if (!response.ok) {
        const body = await response.json().catch(() => ({}));
        throw new Error(body.detail || "Request failed. Please try again.");
    }
    return response.json();
}

async function loadProfile() {
    const student = await api("/students/me");
    document.getElementById("studentName").textContent = student.name || "Student";
    document.getElementById("cgpa").textContent = `CGPA ${student.cgpa ?? "--"}`;
    document.getElementById("branch").textContent = student.branch || "Branch not set";
    document.getElementById("graduationYear").textContent = `Graduation year ${student.graduation_year || "--"}`;
}

function skillList(title, values, className) {
    if (!values?.length) return "";
    return `<div class="skill-row"><span>${title}</span><div class="chips ${className}">${values.map(skill => `<span class="chip">${escapeHtml(skill)}</span>`).join("")}</div></div>`;
}

function safeApplyUrl(value) {
    try {
        const url = new URL(value);
        return ["http:", "https:"].includes(url.protocol) ? url.href : null;
    } catch { return null; }
}

function renderJob(job) {
    const eligibilityClass = job.eligibility === "Eligible" ? "eligible" : job.eligibility === "Needs Review" ? "review" : "ineligible";
    const experienceFit = job.experience_fit || {};
    const applicationUrl = safeApplyUrl(job.application_url);
    const apply = applicationUrl
        ? `<a class="button button-primary" href="${escapeHtml(applicationUrl)}" target="_blank" rel="noopener noreferrer">Apply now &gt;</a>`
        : `<span class="button button-disabled" aria-label="Application link unavailable">Application link unavailable</span>`;
    const saved = job.application_id ? `<span class="saved-label">${escapeHtml(job.application_status)}</span>` : `<button class="button button-outline" onclick="saveJob(${Number(job.job_id)})">Save job</button>`;
    return `<article class="job-card">
      <div class="job-card-top"><div><p class="company-name">${escapeHtml(job.company_name)}</p><h3>${escapeHtml(job.job_title)}</h3><p class="job-meta">${escapeHtml(job.location || "Location not listed")}${job.job_type ? ` | ${escapeHtml(job.job_type)}` : ""}</p></div>
      <div class="match-block"><strong>${Number(job.match_score).toFixed(1)}%</strong><span>${escapeHtml(job.category)}</span></div></div>
      <div class="eligibility ${eligibilityClass}">${escapeHtml(job.eligibility)}${job.eligibility_reasons?.length ? ` | ${escapeHtml(job.eligibility_reasons.join("; "))}` : ""}</div>
      <p class="experience-fit"><strong>Experience:</strong> ${escapeHtml(experienceFit.requirement || "No numeric requirement found")} | ${experienceFit.student_years === null || experienceFit.student_years === undefined ? "No clear experience evidence found in uploaded resumes" : `${Number(experienceFit.student_years).toFixed(1)} years found in resume`} | ${Number(experienceFit.score ?? 50).toFixed(0)}% experience fit</p>
      ${skillList("Required skills matched", job.matched_skills, "matched")}
      ${skillList("Missing required skills", job.missing_skills, "missing")}
      ${job.relevant_projects?.length ? `<div class="project-evidence"><strong>Relevant projects</strong>${job.relevant_projects.map(project => `<p><b>${escapeHtml(project.project_name)}</b> <span>${Number(project.relevance_score).toFixed(0)}% relevance</span>${project.matched_required_skills?.length ? `<small>Uses ${escapeHtml(project.matched_required_skills.join(", "))}</small>` : ""}</p>`).join("")}</div>` : ""}
      ${skillList("Matched preferred skills", job.matched_preferred_skills, "matched")}
      ${job.why_recommended?.length ? `<div class="recommendation-reason"><strong>Why it is recommended</strong><ul>${job.why_recommended.map(reason => `<li>${escapeHtml(reason)}</li>`).join("")}</ul></div>` : ""}
      <div class="job-actions">${saved}${apply}</div>
    </article>`;
}

function populateFilter(id, values) {
    const select = document.getElementById(id);
    const firstOption = select.options[0];
    select.replaceChildren(firstOption);
    [...new Set(values.filter(Boolean))].sort((a, b) => a.localeCompare(b)).forEach(value => select.add(new Option(value, value)));
}

function filteredJobs(jobs) {
    const category = document.getElementById("categoryFilter").value;
    const type = document.getElementById("jobTypeFilter").value;
    const company = document.getElementById("companyFilter").value;
    const location = document.getElementById("locationFilter").value;
    return jobs.filter(job => (!category || job.category === category)
        && (!type || (job.job_type || "Not specified") === type)
        && (!company || job.company_name === company)
        && (!location || (job.location || "Not specified") === location));
}

function renderFilteredRecommendations() {
    const eligible = filteredJobs(recommendationData.recommendations || []);
    const review = filteredJobs(recommendationData.needs_review_recommendations || []);
    document.getElementById("jobContainer").innerHTML = eligible.length
        ? eligible.map(renderJob).join("")
        : `<div class="empty-state">No eligible opportunities match these filters.</div>`;
    document.getElementById("reviewContainer").innerHTML = review.length
        ? review.map(renderJob).join("")
        : `<div class="empty-state">No needs-review opportunities match these filters.</div>`;
}

async function loadRecommendations() {
    const data = await api("/recommendations/");
    recommendationData = data;
    document.getElementById("eligibleCount").textContent = data.total_eligible_jobs ?? 0;
    document.getElementById("excellentCount").textContent = data.excellent_matches ?? 0;
    document.getElementById("strongCount").textContent = data.strong_matches ?? 0;
    document.getElementById("reviewCount").textContent = data.needs_review_count ?? 0;
    document.getElementById("savedCount").textContent = data.saved_jobs ?? 0;
    const allJobs = [...(data.recommendations || []), ...(data.needs_review_recommendations || [])];
    populateFilter("categoryFilter", allJobs.map(job => job.category));
    populateFilter("jobTypeFilter", allJobs.map(job => job.job_type || "Not specified"));
    populateFilter("companyFilter", allJobs.map(job => job.company_name));
    populateFilter("locationFilter", allJobs.map(job => job.location || "Not specified"));
    renderFilteredRecommendations();
}

async function saveJob(jobId) {
    try {
        const result = await api(`/applications/save/${jobId}`, { method: "POST" });
        await Promise.all([loadRecommendations(), loadApplications()]);
        showNotice(result.message || "Job saved.");
    } catch (error) { showNotice(error.message, true); }
}

async function updateStatus(applicationId, status, outcomeNote) {
    try {
        const query = new URLSearchParams({ status });
        if (outcomeNote !== undefined) query.set("outcome_note", outcomeNote);
        await api(`/applications/${applicationId}/status?${query}`, { method: "PUT" });
        await loadApplications();
    } catch (error) { showNotice(error.message, true); }
}

function saveOutcomeNote(applicationId) {
    const field = document.getElementById(`outcome-note-${applicationId}`);
    const statusField = document.getElementById(`application-status-${applicationId}`);
    updateStatus(applicationId, statusField.value, field.value);
}

async function updateInterviewCall(applicationId, received) {
    try {
        await api(`/applications/${applicationId}/interview-call?received=${received}`, { method: "PUT" });
        await loadApplications();
    } catch (error) { showNotice(error.message, true); }
}

async function loadApplications() {
    const applications = await api("/applications/");
    const container = document.getElementById("applicationContainer");
    container.innerHTML = applications.length ? applications.map(app => `<article class="application-row">
      <div class="application-summary"><h3>${escapeHtml(app.job_title)}</h3><p>${escapeHtml(app.company)} | <span class="application-status">${escapeHtml(app.status)}</span></p>
        ${app.submitted_at ? `<p>Marked applied: ${escapeHtml(new Date(app.submitted_at).toLocaleDateString())}</p>` : ""}
        ${app.interview_call_received_at ? `<p>Interview call recorded: ${escapeHtml(new Date(app.interview_call_received_at).toLocaleDateString())}</p>` : ""}
        ${app.outcome_updated_at ? `<p>Outcome updated: ${escapeHtml(new Date(app.outcome_updated_at).toLocaleDateString())}</p>` : ""}
      </div>
      <label class="tracker-field">Status<select id="application-status-${Number(app.application_id)}" onchange="updateStatus(${Number(app.application_id)}, this.value)">${applicationStatuses.map(status => `<option ${status === app.status ? "selected" : ""}>${status}</option>`).join("")}</select></label>
      <label class="interview-toggle"><input type="checkbox" ${app.interview_call_received ? "checked" : ""} onchange="updateInterviewCall(${Number(app.application_id)}, this.checked)"> Interview call received</label>
      <div class="outcome-note"><label for="outcome-note-${Number(app.application_id)}">Outcome notes</label><textarea id="outcome-note-${Number(app.application_id)}" maxlength="2000">${escapeHtml(app.outcome_notes || "")}</textarea><button class="button button-outline" onclick="saveOutcomeNote(${Number(app.application_id)})">Save note</button></div>
    </article>`).join("") : `<div class="empty-state">Saved jobs and application updates will appear here.</div>`;
}

async function loadResumes() {
    const resumes = await api("/resumes/");
    const container = document.getElementById("resumeList");
    container.innerHTML = resumes.length ? resumes.map(resume => `<div class="resume-item"><span class="resume-icon" aria-hidden="true">FILE</span><span class="resume-name">${escapeHtml(resume.file_name)}</span><span class="resume-date">${resume.uploaded_at ? escapeHtml(new Date(resume.uploaded_at).toLocaleDateString()) : ""}</span><button class="resume-delete" onclick="deleteResume(${Number(resume.resume_id)})" aria-label="Delete ${escapeHtml(resume.file_name)}">Delete</button></div>`).join("") : `<p class="resume-empty">No resumes uploaded yet.</p>`;
}

async function deleteResume(resumeId) {
    if (!window.confirm("Delete this resume from your account?")) return;
    try {
        const result = await api(`/resumes/${resumeId}`, { method: "DELETE" });
        await loadResumes();
        showNotice(result.message || "Resume deleted.");
    } catch (error) { showNotice(error.message, true); }
}

async function uploadResumes() {
    const input = document.getElementById("resumeFiles");
    const button = document.getElementById("uploadResumesButton");
    const message = document.getElementById("resumeUploadMessage");
    const files = [...input.files];
    if (!files.length) {
        message.textContent = "Choose at least one PDF or DOCX file.";
        message.className = "upload-message error-text";
        return;
    }
    button.disabled = true;
    message.textContent = `Uploading ${files.length} resume${files.length === 1 ? "" : "s"}...`;
    message.className = "upload-message";
    let uploaded = 0;
    const failures = [];
    try {
        for (const file of files) {
            const form = new FormData();
            form.append("file", file);
            try {
                await api("/resumes/upload", { method: "POST", body: form });
                uploaded += 1;
            } catch (error) {
                failures.push(`${file.name}: ${error.message}`);
            }
        }
        await loadResumes();
        input.value = "";
        message.textContent = failures.length
            ? `${uploaded} uploaded. ${failures.join(" | ")}`
            : `${uploaded} resume${uploaded === 1 ? "" : "s"} uploaded successfully.`;
        message.className = `upload-message${failures.length ? " error-text" : " success-text"}`;
    } finally {
        button.disabled = false;
    }
}

function showNotice(message, isError = false) {
    const notice = document.getElementById("notice");
    notice.textContent = message;
    notice.className = `notice visible${isError ? " error" : ""}`;
    window.setTimeout(() => notice.classList.remove("visible"), 3000);
}

async function loadDashboard() {
    try {
        await Promise.all([loadProfile(), loadRecommendations(), loadApplications(), loadResumes()]);
    } catch (error) {
        document.getElementById("jobContainer").innerHTML = `<div class="empty-state error-text">${escapeHtml(error.message)}</div>`;
    }
}

loadDashboard();

["categoryFilter", "jobTypeFilter", "companyFilter", "locationFilter"].forEach(id => {
    document.getElementById(id).addEventListener("change", renderFilteredRecommendations);
});
