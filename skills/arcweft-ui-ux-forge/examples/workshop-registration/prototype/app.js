(() => {
  "use strict";

  const STORAGE_KEY = "paige-workshop-registration-synthetic-v1";
  const AVAILABLE_ID = "session-available";
  const FULL_ID = "session-full";
  const sessions = [
    { id: AVAILABLE_ID, title: "Designing Trustworthy Forms", startsAt: "2026-10-15T18:00:00Z", status: "available", statusText: "4 synthetic seats available" },
    { id: FULL_ID, title: "State Maps That Survive Reality", startsAt: "2026-10-17T16:00:00Z", status: "full", statusText: "Full — waitlist open" },
    { id: "session-expired", title: "Accessible Interaction Lab", startsAt: "2026-07-10T17:00:00Z", status: "expired", statusText: "Registration closed" }
  ];
  const ids = [
    "device-time-zone", "time-zone-copy", "registration-panel", "registration-heading",
    "state-notice", "registration-form", "error-summary", "error-list", "session-group",
    "session-error", "session-list", "attendee-name", "name-error", "attendee-email",
    "email-error", "accommodation-requested", "accommodation-panel", "accommodation-details",
    "accommodation-error", "reminder-email", "submit-button", "interrupt-button",
    "load-synthetic-button", "clear-draft-button", "draft-status", "interruption-panel",
    "interruption-heading", "resume-button", "confirmation-panel", "confirmation-heading",
    "confirmation-boundary", "confirmation-id", "confirmation-session", "confirmation-time",
    "confirmation-reminder", "confirmation-accommodation", "cancel-registration-button",
    "cancel-confirmation", "cancel-confirmation-heading", "cancel-confirmation-copy",
    "keep-place-button", "confirm-cancellation-button", "cancelled-panel", "cancelled-heading",
    "cancelled-copy", "register-again-button", "self-test-panel", "self-test-results"
  ];
  const elements = {};
  ids.forEach((id) => { elements[id] = document.getElementById(id); });
  let activeConfirmation = null;
  let inMemoryDraft = null;

  function localZone() {
    try { return Intl.DateTimeFormat().resolvedOptions().timeZone || "Device time zone"; }
    catch { return "Device time zone"; }
  }

  function formatLocal(iso) {
    try {
      return new Intl.DateTimeFormat(undefined, {
        weekday: "long", year: "numeric", month: "long", day: "numeric",
        hour: "numeric", minute: "2-digit", timeZoneName: "short"
      }).format(new Date(iso));
    } catch { return iso; }
  }

  function formatUtc(iso) {
    try {
      return new Intl.DateTimeFormat("en", {
        weekday: "short", year: "numeric", month: "short", day: "numeric",
        hour: "2-digit", minute: "2-digit", hour12: false, timeZone: "UTC", timeZoneName: "short"
      }).format(new Date(iso));
    } catch { return iso; }
  }

  function getSession(id) {
    return sessions.find((session) => session.id === id) || null;
  }

  function selectedSessionId() {
    const selected = elements["registration-form"].querySelector('input[name="session"]:checked');
    return selected ? selected.value : "";
  }

  function renderSessions() {
    const list = elements["session-list"];
    list.textContent = "";
    sessions.forEach((session) => {
      const card = document.createElement("div");
      card.className = "session-card " + session.status;
      card.dataset.sessionId = session.id;

      const choice = document.createElement("div");
      choice.className = "session-choice";
      const input = document.createElement("input");
      input.type = "radio";
      input.name = "session";
      input.id = session.id;
      input.value = session.id;
      input.disabled = session.status === "expired";
      input.setAttribute("aria-describedby", session.id + "-status " + session.id + "-local " + session.id + "-utc");

      const label = document.createElement("label");
      label.htmlFor = session.id;
      const title = document.createElement("strong");
      title.className = "session-title";
      title.textContent = session.title;
      const status = document.createElement("span");
      status.id = session.id + "-status";
      status.className = "session-status";
      status.textContent = session.statusText;
      const localTime = document.createElement("time");
      localTime.id = session.id + "-local";
      localTime.className = "session-time";
      localTime.dateTime = session.startsAt;
      localTime.textContent = "Your device: " + formatLocal(session.startsAt);
      const utcTime = document.createElement("p");
      utcTime.id = session.id + "-utc";
      utcTime.className = "session-reference";
      utcTime.textContent = "Reference: " + formatUtc(session.startsAt);

      label.append(title, status, localTime, utcTime);
      choice.append(input, label);
      card.append(choice);

      if (session.status === "expired") {
        const expiredButton = document.createElement("button");
        expiredButton.type = "button";
        expiredButton.className = "link-button";
        expiredButton.id = "explain-expired-button";
        expiredButton.textContent = "Why registration is closed";
        expiredButton.addEventListener("click", () => {
          announce("Accessible Interaction Lab has ended. Registration is closed; choose an available session or the waitlist.", true);
        });
        card.append(expiredButton);
      }

      if (!input.disabled) {
        input.addEventListener("change", () => {
          updateSelectedSession();
          saveCurrentForm("form", true);
        });
      }
      list.append(card);
    });
  }

  function updateTimeContext() {
    const zone = localZone();
    elements["device-time-zone"].textContent = zone;
    elements["time-zone-copy"].textContent =
      "The browser reports " + zone + ". This is a device setting, not a location claim. UTC remains visible beside each synthetic session.";
  }

  function announce(message, moveFocus) {
    elements["state-notice"].textContent = message;
    if (moveFocus) elements["state-notice"].focus();
  }

  function updateSelectedSession() {
    const id = selectedSessionId();
    document.querySelectorAll(".session-card").forEach((card) => {
      card.classList.toggle("selected", card.dataset.sessionId === id);
    });
    const session = getSession(id);
    if (!session) {
      elements["submit-button"].textContent = "Choose a session first";
      return;
    }
    if (session.status === "full") {
      elements["submit-button"].textContent = "Join the synthetic waitlist";
      announce(session.title + " is full. The synthetic waitlist is available.", false);
    } else {
      elements["submit-button"].textContent = "Register for this synthetic session";
      announce(session.title + " has synthetic availability.", false);
    }
    clearFieldError("session-group", "session-error");
  }

  function toggleAccommodation() {
    const requested = elements["accommodation-requested"].checked;
    elements["accommodation-panel"].hidden = !requested;
    elements["accommodation-details"].required = requested;
    if (!requested) clearFieldError("accommodation-details", "accommodation-error");
  }

  function collectDraft(view) {
    return {
      version: 1,
      view: view || "form",
      sessionId: selectedSessionId(),
      attendeeName: elements["attendee-name"].value,
      attendeeEmail: elements["attendee-email"].value,
      accommodationRequested: elements["accommodation-requested"].checked,
      accommodationDetails: elements["accommodation-details"].value,
      reminderEmail: elements["reminder-email"].checked,
      confirmationId: activeConfirmation ? activeConfirmation.confirmationId : null
    };
  }

  function setDraftStatus(message) {
    elements["draft-status"].textContent = message;
  }

  function saveDraft(draft, announceSave) {
    inMemoryDraft = draft;
    try {
      sessionStorage.setItem(STORAGE_KEY, JSON.stringify(draft));
      if (announceSave) setDraftStatus("Synthetic draft saved in this browser tab.");
      return true;
    } catch {
      if (announceSave) setDraftStatus("Session storage is unavailable. The current page still retains the synthetic form.");
      return false;
    }
  }

  function saveCurrentForm(view, announceSave) {
    return saveDraft(collectDraft(view), announceSave);
  }

  function readStoredDraft() {
    try {
      const value = sessionStorage.getItem(STORAGE_KEY);
      return value ? JSON.parse(value) : null;
    } catch { return inMemoryDraft; }
  }

  function removeStoredDraft() {
    inMemoryDraft = null;
    try { sessionStorage.removeItem(STORAGE_KEY); } catch { /* in-memory state is still cleared */ }
  }

  function applyDraft(draft) {
    if (!draft || typeof draft !== "object") return false;
    const session = getSession(draft.sessionId);
    if (session && session.status !== "expired") document.getElementById(session.id).checked = true;
    elements["attendee-name"].value = typeof draft.attendeeName === "string" ? draft.attendeeName : "";
    elements["attendee-email"].value = typeof draft.attendeeEmail === "string" ? draft.attendeeEmail : "";
    elements["accommodation-requested"].checked = draft.accommodationRequested === true;
    elements["accommodation-details"].value = typeof draft.accommodationDetails === "string" ? draft.accommodationDetails : "";
    elements["reminder-email"].checked = draft.reminderEmail === true;
    toggleAccommodation();
    updateSelectedSession();
    return true;
  }

  function restoreDraft() {
    const draft = readStoredDraft();
    if (!applyDraft(draft)) return false;
    if (draft.view === "confirmation" && getSession(draft.sessionId)) {
      showConfirmation(draft, true);
    } else {
      setDraftStatus("Synthetic draft restored from this browser tab.");
      announce("Synthetic draft restored. Review it before continuing.", false);
    }
    return true;
  }

  function setFieldError(targetId, messageId, message) {
    const target = document.getElementById(targetId);
    const messageElement = document.getElementById(messageId);
    target.setAttribute("aria-invalid", "true");
    messageElement.textContent = message;
    messageElement.hidden = false;
  }

  function clearFieldError(targetId, messageId) {
    const target = document.getElementById(targetId);
    const messageElement = document.getElementById(messageId);
    target.removeAttribute("aria-invalid");
    messageElement.textContent = "";
    messageElement.hidden = true;
  }

  function clearAllErrors() {
    clearFieldError("session-group", "session-error");
    clearFieldError("attendee-name", "name-error");
    clearFieldError("attendee-email", "email-error");
    clearFieldError("accommodation-details", "accommodation-error");
    elements["error-list"].textContent = "";
    elements["error-summary"].hidden = true;
  }

  function validateForm() {
    clearAllErrors();
    const errors = [];
    const session = getSession(selectedSessionId());
    const name = elements["attendee-name"].value.trim();
    const email = elements["attendee-email"].value.trim();
    const emailPattern = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

    if (!session || session.status === "expired") {
      errors.push({ targetId: "session-group", messageId: "session-error", message: "Choose an available session or the full session's waitlist." });
    }
    if (!name) {
      errors.push({ targetId: "attendee-name", messageId: "name-error", message: "Enter a synthetic name." });
    }
    if (!emailPattern.test(email)) {
      errors.push({ targetId: "attendee-email", messageId: "email-error", message: "Enter a complete synthetic email address, such as avery@example.invalid." });
    }
    if (elements["accommodation-requested"].checked && !elements["accommodation-details"].value.trim()) {
      errors.push({ targetId: "accommodation-details", messageId: "accommodation-error", message: "Describe a minimal functional access need or turn off the request." });
    }
    errors.forEach((error) => setFieldError(error.targetId, error.messageId, error.message));
    return errors;
  }

  function showErrors(errors) {
    elements["error-list"].textContent = "";
    errors.forEach((error) => {
      const item = document.createElement("li");
      const link = document.createElement("a");
      link.href = "#" + error.targetId;
      link.textContent = error.message;
      link.addEventListener("click", (event) => {
        event.preventDefault();
        document.getElementById(error.targetId).focus();
      });
      item.append(link);
      elements["error-list"].append(item);
    });
    elements["error-summary"].hidden = false;
    elements["error-summary"].focus();
  }

  function showOnly(panel) {
    [elements["registration-panel"], elements["interruption-panel"], elements["confirmation-panel"], elements["cancelled-panel"]]
      .forEach((candidate) => { candidate.hidden = candidate !== panel; });
  }

  function syntheticConfirmationId(session) {
    return session.status === "full" ? "WAIT-SYN-2042" : "REG-SYN-1042";
  }

  function showConfirmation(draft, restored) {
    const session = getSession(draft.sessionId);
    if (!session || session.status === "expired") {
      showOnly(elements["registration-panel"]);
      announce("The saved session is unavailable. Choose another session.", true);
      return;
    }
    const waitlist = session.status === "full";
    activeConfirmation = {
      sessionId: session.id,
      waitlist,
      confirmationId: draft.confirmationId || syntheticConfirmationId(session)
    };
    elements["confirmation-heading"].textContent = waitlist ? "You're on the synthetic waitlist" : "Your synthetic registration is represented";
    elements["confirmation-boundary"].textContent = waitlist ? "No real queue entry or notification was created." : "No real registration, reservation, or notification was created.";
    elements["confirmation-id"].textContent = activeConfirmation.confirmationId;
    elements["confirmation-session"].textContent = session.title;
    elements["confirmation-time"].textContent = formatLocal(session.startsAt);
    elements["confirmation-reminder"].textContent = draft.reminderEmail ? "Opted in for one synthetic email reminder" : "No optional reminder";
    elements["confirmation-accommodation"].textContent = draft.accommodationRequested ? "Minimal synthetic access request included; details remain local to this tab" : "No access request";
    elements["cancel-registration-button"].textContent = waitlist ? "Leave the synthetic waitlist" : "Cancel synthetic registration";
    elements["cancel-confirmation-copy"].textContent = waitlist ? "Leaving removes only the synthetic local waitlist state." : "Cancelling removes only the synthetic local registration state.";
    elements["confirm-cancellation-button"].textContent = waitlist ? "Confirm leaving waitlist" : "Confirm cancellation";
    elements["cancel-confirmation"].hidden = true;
    saveDraft({ ...draft, view: "confirmation", confirmationId: activeConfirmation.confirmationId }, false);
    showOnly(elements["confirmation-panel"]);
    elements["confirmation-heading"].focus();
    if (restored) elements["confirmation-boundary"].textContent += " This synthetic result was restored from this browser tab.";
  }

  function handleSubmit(event) {
    event.preventDefault();
    const errors = validateForm();
    if (errors.length) {
      saveCurrentForm("form", false);
      showErrors(errors);
      return;
    }
    showConfirmation(collectDraft("confirmation"), false);
  }

  function simulateInterruption() {
    saveCurrentForm("form", true);
    showOnly(elements["interruption-panel"]);
    elements["interruption-heading"].focus();
  }

  function resumeRegistration() {
    applyDraft(readStoredDraft() || inMemoryDraft);
    showOnly(elements["registration-panel"]);
    setDraftStatus("Synthetic draft resumed. Review it before continuing.");
    elements["registration-heading"].focus();
  }

  function beginCancellation() {
    elements["cancel-confirmation"].hidden = false;
    elements["cancel-confirmation-heading"].focus();
  }

  function keepPlace() {
    elements["cancel-confirmation"].hidden = true;
    elements["cancel-registration-button"].focus();
  }

  function confirmCancellation() {
    const leftWaitlist = activeConfirmation && activeConfirmation.waitlist;
    removeStoredDraft();
    elements["cancelled-copy"].textContent = leftWaitlist
      ? "The synthetic waitlist state was cleared without staff contact. No real queue changed."
      : "The synthetic registration state was cleared without staff contact. No real system changed.";
    showOnly(elements["cancelled-panel"]);
    elements["cancelled-heading"].focus();
  }

  function resetForm() {
    removeStoredDraft();
    activeConfirmation = null;
    elements["registration-form"].reset();
    toggleAccommodation();
    clearAllErrors();
    updateSelectedSession();
    elements["cancel-confirmation"].hidden = true;
    setDraftStatus("Synthetic draft cleared from this browser tab.");
    announce("Choose an available session to register or a full session to join its waitlist.", false);
  }

  function registerAgain() {
    resetForm();
    showOnly(elements["registration-panel"]);
    elements["registration-heading"].focus();
  }

  function loadSyntheticExample() {
    resetForm();
    document.getElementById(AVAILABLE_ID).checked = true;
    elements["attendee-name"].value = "Avery Example";
    elements["attendee-email"].value = "avery@example.invalid";
    elements["accommodation-requested"].checked = true;
    elements["accommodation-details"].value = "Live captions";
    elements["reminder-email"].checked = true;
    toggleAccommodation();
    updateSelectedSession();
    saveCurrentForm("form", true);
    announce("Synthetic example loaded. Review every field before submitting.", true);
  }

  function handleFormMutation(event) {
    if (event.target === elements["accommodation-requested"]) toggleAccommodation();
    const errorMap = {
      "attendee-name": "name-error",
      "attendee-email": "email-error",
      "accommodation-details": "accommodation-error"
    };
    if (errorMap[event.target.id]) clearFieldError(event.target.id, errorMap[event.target.id]);
    saveCurrentForm("form", true);
  }

  function runSelfTest() {
    const tests = [];
    const record = (name, pass, detail) => tests.push({ name, pass: Boolean(pass), detail });

    resetForm();
    showOnly(elements["registration-panel"]);
    record("local-time-context",
      elements["device-time-zone"].textContent.trim().length > 0 && elements["session-list"].textContent.includes("Reference:"),
      elements["device-time-zone"].textContent);

    document.getElementById("explain-expired-button").click();
    record("expired-session",
      elements["state-notice"].textContent.includes("has ended") && document.activeElement === elements["state-notice"],
      elements["state-notice"].textContent);

    document.getElementById(AVAILABLE_ID).checked = true;
    updateSelectedSession();
    elements["attendee-name"].value = "Avery Example";
    elements["attendee-email"].value = "not-an-email";
    elements["accommodation-requested"].checked = true;
    toggleAccommodation();
    elements["registration-form"].requestSubmit();

    record("validation-preserves-input",
      !elements["error-summary"].hidden && document.activeElement === elements["error-summary"] && elements["attendee-name"].value === "Avery Example",
      "Error summary focused; entered name preserved");
    record("accommodation-privacy-boundary",
      !elements["accommodation-panel"].hidden && elements["accommodation-panel"].textContent.includes("Do not share a diagnosis") && !elements["accommodation-error"].hidden,
      "Conditional field and minimal-disclosure guidance visible");

    elements["attendee-email"].value = "avery@example.invalid";
    elements["accommodation-details"].value = "Live captions";
    elements["reminder-email"].checked = true;
    saveCurrentForm("form", false);
    elements["interrupt-button"].click();

    record("interruption",
      !elements["interruption-panel"].hidden && document.activeElement === elements["interruption-heading"],
      "Interruption view and focus transition observed");

    elements["resume-button"].click();
    record("recovery",
      !elements["registration-panel"].hidden && elements["attendee-email"].value === "avery@example.invalid" &&
      elements["accommodation-details"].value === "Live captions" && document.activeElement === elements["registration-heading"],
      "Synthetic values and focus restored");

    elements["registration-form"].requestSubmit();
    record("available-confirmation",
      !elements["confirmation-panel"].hidden && elements["confirmation-id"].textContent === "REG-SYN-1042" &&
      elements["confirmation-reminder"].textContent.includes("Opted in"),
      "Available session produced synthetic confirmation and reminder state");

    elements["cancel-registration-button"].click();
    record("cancellation-confirmation-focus",
      !elements["cancel-confirmation"].hidden && document.activeElement === elements["cancel-confirmation-heading"],
      "Cancellation confirmation revealed and focused");

    elements["confirm-cancellation-button"].click();
    record("self-service-cancellation",
      !elements["cancelled-panel"].hidden && document.activeElement === elements["cancelled-heading"],
      "Synthetic registration state cleared without staff path");

    elements["register-again-button"].click();
    document.getElementById(FULL_ID).checked = true;
    updateSelectedSession();
    elements["attendee-name"].value = "Riley Sample";
    elements["attendee-email"].value = "riley@example.invalid";
    elements["registration-form"].requestSubmit();

    record("full-session-waitlist",
      !elements["confirmation-panel"].hidden && elements["confirmation-id"].textContent === "WAIT-SYN-2042" &&
      elements["confirmation-heading"].textContent.includes("waitlist"),
      "Full session produced synthetic waitlist state");

    const columns = getComputedStyle(elements["session-list"]).gridTemplateColumns.split(" ").filter(Boolean).length;
    const wide = window.matchMedia("(min-width: 48rem)").matches;
    record("responsive-rule-applied", wide ? columns >= 2 : columns === 1,
      "innerWidth=" + window.innerWidth + "; computed session columns=" + columns);

    const reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    const transitionDuration = getComputedStyle(document.querySelector(".session-card")).transitionDuration;
    record("reduced-motion-rule", !reduced || transitionDuration === "0s",
      "preference=" + reduced + "; transitionDuration=" + transitionDuration);

    const failed = tests.filter((test) => !test.pass);
    const result = {
      selfTestVersion: 1,
      syntheticOnly: true,
      viewport: { width: window.innerWidth, height: window.innerHeight, wide },
      reducedMotionRequested: reduced,
      total: tests.length,
      passed: tests.length - failed.length,
      failed: failed.length,
      tests
    };
    window.__PAIGE_WORKSHOP_SELF_TEST__ = result;
    document.body.dataset.selfTest = failed.length ? "failed" : "passed";
    elements["self-test-results"].textContent = JSON.stringify(result, null, 2);
    elements["self-test-panel"].hidden = false;
  }

  renderSessions();
  updateTimeContext();
  toggleAccommodation();
  updateSelectedSession();

  elements["registration-form"].addEventListener("submit", handleSubmit);
  elements["registration-form"].addEventListener("input", handleFormMutation);
  elements["registration-form"].addEventListener("change", handleFormMutation);
  elements["interrupt-button"].addEventListener("click", simulateInterruption);
  elements["resume-button"].addEventListener("click", resumeRegistration);
  elements["load-synthetic-button"].addEventListener("click", loadSyntheticExample);
  elements["clear-draft-button"].addEventListener("click", resetForm);
  elements["cancel-registration-button"].addEventListener("click", beginCancellation);
  elements["keep-place-button"].addEventListener("click", keepPlace);
  elements["confirm-cancellation-button"].addEventListener("click", confirmCancellation);
  elements["register-again-button"].addEventListener("click", registerAgain);

  if (!restoreDraft()) setDraftStatus("No synthetic draft saved yet.");
  const params = new URLSearchParams(window.location.search);
  if (params.get("selftest") === "1") window.setTimeout(runSelfTest, 0);
})();
