// Client-side JavaScript helpers for Student Record Management System

document.addEventListener("DOMContentLoaded", () => {
    // 1. Bootstrap 5 client-side form validation
    const forms = document.querySelectorAll(".needs-validation");
    forms.forEach((form) => {
        form.addEventListener(
            "submit",
            (event) => {
                if (!form.checkValidity()) {
                    event.preventDefault();
                    event.stopPropagation();
                }
                form.classList.add("was-validated");
            },
            false
        );
    });

    // 2. Wire up the shared Delete Confirmation Modal
    const deleteModal = document.getElementById("deleteConfirmModal");
    if (deleteModal) {
        deleteModal.addEventListener("show.bs.modal", (event) => {
            const triggerBtn = event.relatedTarget;
            if (!triggerBtn) return;

            const studentName = triggerBtn.getAttribute("data-student-name");
            const rollNumber = triggerBtn.getAttribute("data-student-roll");
            const deleteUrl = triggerBtn.getAttribute("data-delete-url");

            const nameTarget = document.getElementById("deleteStudentName");
            const rollTarget = document.getElementById("deleteStudentRoll");
            const deleteForm = document.getElementById("deleteStudentForm");

            if (nameTarget) nameTarget.textContent = studentName || "this student";
            if (rollTarget) rollTarget.textContent = rollNumber || "";
            if (deleteForm && deleteUrl) deleteForm.setAttribute("action", deleteUrl);
        });
    }

    // 3. Auto-dismiss flash alerts after 5 seconds
    const alerts = document.querySelectorAll(".alert.auto-dismiss");
    alerts.forEach((alertEl) => {
        setTimeout(() => {
            if (typeof bootstrap !== "undefined" && bootstrap.Alert) {
                const bsAlert = bootstrap.Alert.getOrCreateInstance(alertEl);
                bsAlert.close();
            }
        }, 5000);
    });

    // 4. Auto-uppercase Roll Number field as user types
    const rollInput = document.getElementById("roll_number");
    if (rollInput) {
        rollInput.addEventListener("input", () => {
            rollInput.value = rollInput.value.toUpperCase();
        });
    }
});
