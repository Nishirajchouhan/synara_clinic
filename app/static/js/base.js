document.addEventListener("DOMContentLoaded", function () {

    const toggleBtn = document.getElementById("menu-toggle");
    const sidebar = document.getElementById("sidebar");
    const menuTexts = document.querySelectorAll(".menu-text");

    const darkToggle = document.getElementById("dark-toggle");

    const notifBtn = document.getElementById("notification-btn");
    const notifDropdown = document.getElementById("notification-dropdown");

    let notifTimer = null;

    /* ================= SIDEBAR ================= */

    if (toggleBtn && sidebar) {
        toggleBtn.addEventListener("click", function () {
            sidebar.classList.toggle("w-64");
            sidebar.classList.toggle("w-20");

            menuTexts.forEach(text => {
                text.classList.toggle("hidden");
            });
        });
    }

    /* ================= DARK MODE ================= */

    // Restore saved mode
    if (localStorage.getItem("darkMode") === "enabled") {
        document.documentElement.classList.add("dark");
    }

    if (darkToggle) {
        darkToggle.addEventListener("click", function () {

            document.documentElement.classList.toggle("dark");

            if (document.documentElement.classList.contains("dark")) {
                localStorage.setItem("darkMode", "enabled");
            } else {
                localStorage.setItem("darkMode", "disabled");
            }

        });
    }

    /* ================= NOTIFICATIONS ================= */

    if (notifBtn && notifDropdown) {

        function openNotification() {
            notifDropdown.classList.remove("hidden");

            setTimeout(() => {
                notifDropdown.classList.add("show");
            }, 10);

            // Clear existing timer
            if (notifTimer) clearTimeout(notifTimer);

            // Auto close after 5 sec
            notifTimer = setTimeout(closeNotification, 5000);
        }

        function closeNotification() {
            if (notifDropdown.classList.contains("show")) {
                notifDropdown.classList.remove("show");

                setTimeout(() => {
                    notifDropdown.classList.add("hidden");
                }, 300);
            }
        }

        // Toggle dropdown
        notifBtn.addEventListener("click", function (e) {
            e.stopPropagation();

            if (notifDropdown.classList.contains("hidden")) {
                openNotification();
            } else {
                closeNotification();
            }
        });

        // Prevent closing when clicking inside dropdown
        notifDropdown.addEventListener("click", function (e) {
            e.stopPropagation();
        });

        // Close when clicking outside
        document.addEventListener("click", function () {
            closeNotification();
        });

        /* ===== Remove Single Notification ===== */

        document.querySelectorAll(".remove-notif").forEach(btn => {
            btn.addEventListener("click", function (e) {
                e.stopPropagation();
                const item = this.closest(".notif-item");
                if (item) item.remove();
            });
        });

        /* ===== Clear All ===== */

        const clearAll = document.getElementById("clear-all");
        if (clearAll) {
            clearAll.addEventListener("click", function (e) {
                e.stopPropagation();
                const list = document.getElementById("notification-list");
                if (list) list.innerHTML = "";
            });
        }
    }

});