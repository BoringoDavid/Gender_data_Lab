$(document).ready(function() {
    
    // ================= SIDEBAR COLLAPSE/EXPAND =================
    
    // Select the necessary elements for collapse/expand
    const $sidebar = $('.sidebar');
    const $layout = $('.layout');
    const $closeBtn = $('.close-sidebar-btn');
    const $newReportBtn = $('.new-report-btn'); // The button that acts as the expand trigger when collapsed
    
    // Define the class name used in the CSS for the collapsed state
    const collapsedClass = 'sidebar-collapsed';

    // Function to handle the collapse/expand toggle
    function toggleSidebar() {
        $sidebar.toggleClass(collapsedClass);
        $layout.toggleClass(collapsedClass);
    }

    // 1. Collapse Trigger (Close Button - 'x')
    $closeBtn.on('click', function() {
        toggleSidebar();
    });

    // 2. Expand Trigger (New Report Button - only if the sidebar is currently collapsed)
    $newReportBtn.on('click', function(e) {
        // If the sidebar is collapsed, clicking the button should expand it
        if ($sidebar.hasClass(collapsedClass)) {
            e.preventDefault(); // Stop the button from performing its normal action (e.g., navigating)
            toggleSidebar();
        }
        // If it is already expanded, it will perform its normal function (e.g., creating a new report).
    });


    // ================= SIDEBAR SEARCH =================
    const $searchInput = $("#sidebarSearch");
    const $reportItems = $(".report-item");

    if ($searchInput.length) {
        $searchInput.on("input", () => {
            const query = $searchInput.val().toLowerCase();
            $reportItems.each(function() {
                const $item = $(this);
                const title = $item.text().toLowerCase();
                // Show/hide based on search query
                $item.css("display", title.includes(query) ? "block" : "none");
            });
        });
    }


    // ================= MODAL =================
    const $modal = $("#myModal");
    const $closeModalBtn = $(".modal .close");
    const $viewReportBtn = $("#viewReport"); // Button to open the modal
    
    if ($modal.length) {
        // Close modal on click of the 'x' button
        $closeModalBtn.on("click", () => {
            $modal.css("display", "none");
        });

        // Close modal on outside click
        $(window).on("click", (event) => {
            if (event.target === $modal[0]) { // Compare event target to the native DOM element
                $modal.css("display", "none");
            }
        });
    }

    // Open modal when View Report button is clicked
    if ($viewReportBtn.length) {
        $viewReportBtn.on("click", (e) => {
            e.preventDefault();
            $modal.css("display", "block");
        });
    }


    // ================= CLEAR SELECTION =================
    const $clearBtn = $("#clear"); // Targeting the button with id="clear"
    if ($clearBtn.length) {
        $clearBtn.on("click", (e) => {
            // Check if the button type is "submit"; if so, prevent default form submission
            if ($clearBtn.attr('type') === 'submit') {
                e.preventDefault();
            }

            $("select").each(function() {
                const $sel = $(this);
                // Reset to the first option (or placeholder)
                $sel.prop("selectedIndex", 0); 
                
                // Disable the indicator dropdown if it's the target
                if ($sel.attr("id") === "indicator") {
                    $sel.attr("disabled", true);
                }
                
                // If you are using Select2, you should trigger a change event and update Select2:
                // $sel.trigger('change').trigger('select2:updated');
            });
        });
    }

    // ================= ENABLE/DISABLE INDICATORS =================
    // Bind the loadIndicators function to the survey change event
    $("#survey").on("change", loadIndicators);

    // Run on page load for initial state
    loadIndicators(); 
    
    // // ================= INITIALIZE SELECT2 =================
});

// ================= SIDEPANEL & INDICATOR FUNCTIONS (Vanilla JS) =================


function openNav() {
    document.getElementById("mySidepanel").style.width = "260px";
}

function closeNav() {
    document.getElementById("mySidepanel").style.width = "0";
}

function loadIndicators() {
    const surveySelect = document.getElementById("survey");
    const indicatorSelect = document.getElementById("indicator");

    if (surveySelect && indicatorSelect) {
        if (surveySelect.value) {
            indicatorSelect.removeAttribute("disabled");
        } else {
            indicatorSelect.setAttribute("disabled", true);
            indicatorSelect.selectedIndex = 0;
        }
    }
}