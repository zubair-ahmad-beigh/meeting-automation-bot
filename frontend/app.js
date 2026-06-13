/* ═══════════════════════════════════════════════════════
   app.js — Meeting Automation Frontend Logic
   ═══════════════════════════════════════════════════════ */

const API_BASE = window.location.origin + "/api/v1";

const SAMPLE_TRANSCRIPT = `MEETING TRANSCRIPT
==================
Date: June 10, 2026
Meeting: Q2 Product Planning — Engineering Sync
Attendees: Sarah (PM), Jake (Backend), Priya (Frontend), Tom (DevOps), Aisha (QA)

Sarah: Alright everyone, let's get started. First agenda item — the payment gateway bug.
       Jake, where are we on that?

Jake:  I've identified the root cause. It's a race condition in the order-confirm endpoint.
       I can have a fix ready by Friday.

Sarah: Great. Make it a P1. Priya, while Jake fixes that, can you update the checkout UI
       to show a loading spinner so users know it's processing?

Priya: Sure, I'll have that done by Wednesday.

Sarah: Perfect. Tom, we need to set up staging environment monitoring before we push the
       fix. Can you configure Datadog alerts for the payment service?

Tom:   Yep, I'll set that up by Thursday end of day.

Sarah: Aisha, once the fix is ready, please run a full regression test on the checkout flow.
       Target completion by next Monday.

Aisha: Will do. I'll also document the test cases in Confluence.

Sarah: Good call. Now, second agenda item — mobile app MVP scope. We've decided to cut the
       social sharing feature from the initial release. We'll ship with core booking,
       payments, and profile management only. Target launch is July 15th.

Jake:  Should I start on the mobile API endpoints now?

Sarah: Yes, Jake please scope out the mobile API endpoints and share a tech spec by
       end of next week.

Tom:   I'll also need to provision the mobile CDN infrastructure. I'll have that done by
       June 25th.

Sarah: Perfect. One last thing — we agreed today that all PRs going forward require two
       approvals before merging to main. No exceptions.

[End of transcript]`;

// ─────────────────────────────────────────────────────────────
// DOM helpers
// ─────────────────────────────────────────────────────────────
const $ = (id) => document.getElementById(id);

function setStatus(state, text) {
  const dot  = $("statusDot");
  const span = $("statusText");
  dot.className = `status-dot status-dot--${state}`;
  span.textContent = text;
}

// ─────────────────────────────────────────────────────────────
// Character counter
// ─────────────────────────────────────────────────────────────
$("transcriptInput").addEventListener("input", () => {
  const len = $("transcriptInput").value.length;
  $("charCount").textContent = `${len.toLocaleString()} / 50,000`;
  $("charCount").style.color = len > 45000 ? "#ef4444" : "";
});

// ─────────────────────────────────────────────────────────────
// Load sample
// ─────────────────────────────────────────────────────────────
$("loadSampleBtn").addEventListener("click", () => {
  $("transcriptInput").value = SAMPLE_TRANSCRIPT;
  $("transcriptInput").dispatchEvent(new Event("input"));
  $("transcriptInput").scrollTop = 0;
  setStatus("idle", "Sample loaded — click Run Pipeline");
});

// ─────────────────────────────────────────────────────────────
// Loading animation steps
// ─────────────────────────────────────────────────────────────
function animateLoadingSteps() {
  // Step 1 is already active on show; activate step2 and step3 progressively
  setTimeout(() => {
    const s2 = $("step2");
    s2.classList.remove("pending");
    s2.classList.add("active");
  }, 3000);
  setTimeout(() => {
    const s3 = $("step3");
    s3.classList.remove("pending");
    s3.classList.add("active");
  }, 5500);
}

function markLoadingStepDone(stepId) {
  const step = $(stepId);
  step.classList.remove("active", "pending");
  step.classList.add("done");
}

// ─────────────────────────────────────────────────────────────
// Main pipeline call
// ─────────────────────────────────────────────────────────────
async function processTranscript() {
  const transcript = $("transcriptInput").value.trim();
  const title      = $("meetingTitle").value.trim();
  const apiKey     = $("apiKeyInput").value.trim();

  // ── Validate ──────────────────────────────────────────────
  if (transcript.length < 50) {
    alert("⚠️ Transcript is too short. Please paste at least 50 characters.");
    return;
  }

  // ── Show loading ──────────────────────────────────────────
  $("loadingOverlay").style.display = "flex";
  $("resultsSection").style.display  = "none";
  $("processBtn").disabled = true;
  setStatus("running", "Processing…");

  // Reset step states
  $("step1").className = "loading-step active";
  $("step2").className = "loading-step pending";
  $("step3").className = "loading-step pending";
  animateLoadingSteps();

  try {
    const response = await fetch(`${API_BASE}/process`, {
      method:  "POST",
      headers: {
        "Content-Type": "application/json",
        "X-API-Key":    apiKey || "dev-secret-key-123",
      },
      body: JSON.stringify({
        transcript:    transcript,
        meeting_title: title || "Untitled Meeting",
        attendees:     [],
      }),
    });

    if (!response.ok) {
      const err = await response.json().catch(() => ({}));
      throw new Error(err.detail || `HTTP ${response.status}`);
    }

    const data = await response.json();

    // Mark steps done
    markLoadingStepDone("step1");
    setTimeout(() => markLoadingStepDone("step2"), 400);
    setTimeout(() => markLoadingStepDone("step3"), 800);

    setTimeout(() => {
      $("loadingOverlay").style.display = "none";
      renderResults(data);
      setStatus("success", "Pipeline complete ✓");
    }, 1200);

  } catch (err) {
    $("loadingOverlay").style.display = "none";
    setStatus("error", "Pipeline failed — " + err.message);
    alert("❌ Error: " + err.message + "\n\nMake sure the backend is running on port 8000.");
    console.error(err);
  } finally {
    $("processBtn").disabled = false;
  }
}

// ─────────────────────────────────────────────────────────────
// Render results
// ─────────────────────────────────────────────────────────────
function renderResults(data) {
  // ── Banner ────────────────────────────────────────────────
  const banner = $("resultBanner");
  banner.className = "result-banner";
  if (data.pipeline_status === "partial") banner.classList.add("partial");
  if (data.pipeline_status === "failed")  banner.classList.add("failed");

  const icons = { success: "✅", partial: "⚠️", failed: "❌" };
  $("bannerIcon").textContent    = icons[data.pipeline_status] || "✅";
  $("bannerTitle").textContent   = `Pipeline ${data.pipeline_status === "success" ? "Complete" : data.pipeline_status.charAt(0).toUpperCase() + data.pipeline_status.slice(1)}!`;
  $("bannerSubtitle").textContent = data.meeting_title;
  $("bannerMeta").textContent     = new Date(data.processed_at).toLocaleString();

  // ── Stats ─────────────────────────────────────────────────
  const created = data.jira_tickets.filter(t => t.status === "created").length;
  $("statActionItems").textContent = data.action_items.length;
  $("statJiraCreated").textContent = created;
  $("statDecisions").textContent   = data.decisions.length;
  $("statSlack").textContent       = data.slack_notification.status === "sent" ? "✅" :
                                     data.slack_notification.status === "skipped" ? "⏭️" : "❌";

  // ── Summary ───────────────────────────────────────────────
  $("summaryText").textContent = data.summary;

  // ── Decisions ─────────────────────────────────────────────
  const decList = $("decisionsList");
  decList.innerHTML = "";
  if (data.decisions.length === 0) {
    $("decisionsCard").style.display = "none";
  } else {
    $("decisionsCard").style.display = "";
    data.decisions.forEach(d => {
      const li = document.createElement("li");
      li.textContent = d;
      decList.appendChild(li);
    });
  }

  // ── Tickets ───────────────────────────────────────────────
  const ticketsList = $("ticketsList");
  ticketsList.innerHTML = "";
  if (data.action_items.length === 0) {
    ticketsList.innerHTML = '<p style="color:var(--text-muted);font-size:.9rem;">No action items found in this transcript.</p>';
  } else {
    data.action_items.forEach((item, i) => {
      const ticket = data.jira_tickets.find(t => t.action_item_id === item.id) || null;
      ticketsList.appendChild(buildTicketCard(item, ticket));
    });
  }

  // ── JSON ──────────────────────────────────────────────────
  $("jsonOutput").textContent = JSON.stringify(data, null, 2);

  // ── Show results ──────────────────────────────────────────
  $("resultsSection").style.display = "block";
  $("resultsSection").scrollIntoView({ behavior: "smooth", block: "start" });
}

function buildTicketCard(item, ticket) {
  const div = document.createElement("div");
  div.className = "ticket-item";

  const bar = document.createElement("div");
  bar.className = `ticket-priority-bar ${item.priority}`;
  div.appendChild(bar);

  const body = document.createElement("div");
  body.className = "ticket-body";

  const top = document.createElement("div");
  top.className = "ticket-top";

  const title = document.createElement("div");
  title.className = "ticket-title";
  title.textContent = item.title;
  top.appendChild(title);

  const badges = document.createElement("div");
  badges.className = "ticket-badges";

  const pBadge = document.createElement("span");
  pBadge.className = `ticket-badge badge-priority-${item.priority}`;
  pBadge.textContent = item.priority;
  badges.appendChild(pBadge);
  top.appendChild(badges);
  body.appendChild(top);

  const meta = document.createElement("div");
  meta.className = "ticket-meta";

  if (item.assignee) {
    const m = document.createElement("span");
    m.className = "ticket-meta-item";
    m.innerHTML = `<span>👤</span> ${item.assignee}`;
    meta.appendChild(m);
  }
  if (item.deadline) {
    const m = document.createElement("span");
    m.className = "ticket-meta-item";
    m.innerHTML = `<span>📅</span> ${item.deadline}`;
    meta.appendChild(m);
  }

  if (ticket) {
    if (ticket.status === "created" && ticket.url) {
      const a = document.createElement("a");
      a.className = "ticket-jira-link";
      a.href = ticket.url;
      a.target = "_blank";
      a.rel = "noopener noreferrer";
      a.textContent = ticket.jira_key;
      meta.appendChild(a);
    } else if (ticket.status === "failed") {
      const s = document.createElement("span");
      s.className = "ticket-status-failed";
      s.textContent = "⚠️ Jira failed";
      meta.appendChild(s);
    } else if (ticket.status === "skipped") {
      const s = document.createElement("span");
      s.className = "ticket-status-skipped";
      s.textContent = "⏭️ Jira not configured";
      meta.appendChild(s);
    }
  }

  body.appendChild(meta);
  div.appendChild(body);
  return div;
}

// ─────────────────────────────────────────────────────────────
// Copy JSON
// ─────────────────────────────────────────────────────────────
function copyJson() {
  const text = $("jsonOutput").textContent;
  navigator.clipboard.writeText(text).then(() => {
    const btn = $("copyJsonBtn");
    btn.textContent = "Copied!";
    btn.style.color = "#6ee7b7";
    setTimeout(() => { btn.textContent = "Copy"; btn.style.color = ""; }, 2000);
  });
}

// ─────────────────────────────────────────────────────────────
// Reset form
// ─────────────────────────────────────────────────────────────
function resetForm() {
  $("resultsSection").style.display = "none";
  $("inputSection").scrollIntoView({ behavior: "smooth" });
  setStatus("idle", "Ready to process");
}

// ─────────────────────────────────────────────────────────────
// History
// ─────────────────────────────────────────────────────────────
$("historyNavBtn").addEventListener("click", async (e) => {
  e.preventDefault();
  const sec = $("historySection");
  if (sec.style.display === "none") {
    sec.style.display = "block";
    sec.scrollIntoView({ behavior: "smooth" });
    await loadHistory();
  } else {
    sec.style.display = "none";
  }
});

async function loadHistory() {
  const apiKey = $("apiKeyInput").value.trim() || "dev-secret-key-123";
  const list   = $("historyList");
  list.innerHTML = '<p style="color:var(--text-muted);font-size:.88rem;">Loading…</p>';

  try {
    const resp = await fetch(`${API_BASE}/meetings`, {
      headers: { "X-API-Key": apiKey },
    });
    if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
    const meetings = await resp.json();

    if (meetings.length === 0) {
      list.innerHTML = '<p style="color:var(--text-muted);font-size:.88rem;">No meetings processed yet.</p>';
      return;
    }

    list.innerHTML = "";
    meetings.forEach(m => {
      const item = document.createElement("div");
      item.className = "history-item";
      item.innerHTML = `
        <div>
          <div class="history-title">${escHtml(m.title)}</div>
          <div class="history-meta">
            ${new Date(m.created_at).toLocaleString()} &nbsp;·&nbsp;
            ${m.action_items} action items &nbsp;·&nbsp;
            ${m.jira_tickets} Jira tickets
          </div>
        </div>
        <div class="history-badges">
          <span class="history-status ${m.pipeline_status}">${m.pipeline_status}</span>
          <span class="history-status ${m.slack_status === 'sent' ? 'success' : 'partial'}">
            Slack: ${m.slack_status}
          </span>
        </div>
      `;
      list.appendChild(item);
    });
  } catch (err) {
    list.innerHTML = `<p style="color:var(--accent-red);font-size:.88rem;">Failed to load: ${err.message}</p>`;
  }
}

function escHtml(str) {
  return str
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

// ─────────────────────────────────────────────────────────────
// Keyboard shortcut: Ctrl+Enter to submit
// ─────────────────────────────────────────────────────────────
$("transcriptInput").addEventListener("keydown", (e) => {
  if ((e.ctrlKey || e.metaKey) && e.key === "Enter") {
    processTranscript();
  }
});
