const form = document.querySelector("#prototype-form");
const input = document.querySelector("#task-input");
const fieldError = document.querySelector("#task-error");
const errorSummary = document.querySelector("#error-summary");
const successState = document.querySelector("#success-state");
const cancelAction = document.querySelector("#cancel-action");
const resetAction = document.querySelector("#reset-action");

function showTask() {
  successState.hidden = true;
  form.hidden = false;
  input.focus();
}

function clearError() {
  input.removeAttribute("aria-invalid");
  fieldError.hidden = true;
  fieldError.textContent = "";
  errorSummary.hidden = true;
  errorSummary.textContent = "";
}

function showError() {
  const message = "Enter the required information before continuing.";
  input.setAttribute("aria-invalid", "true");
  fieldError.textContent = message;
  fieldError.hidden = false;
  errorSummary.textContent = "There is one problem: " + message;
  errorSummary.hidden = false;
  errorSummary.focus();
}

form.addEventListener("submit", (event) => {
  event.preventDefault();
  clearError();
  if (!input.value.trim()) {
    showError();
    return;
  }
  form.hidden = true;
  successState.hidden = false;
  successState.focus();
});

input.addEventListener("input", clearError);
cancelAction.addEventListener("click", () => {
  clearError();
  input.value = "";
  input.focus();
});
resetAction.addEventListener("click", showTask);
