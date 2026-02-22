document.addEventListener('DOMContentLoaded', function () {

    const alerts = document.querySelectorAll('.alert.alert-dismissible');
    alerts.forEach(function (alert) {
        setTimeout(function () {
            const closeBtn = alert.querySelector('.btn-close');
            if (closeBtn) {
                closeBtn.click();
            }
        }, 4000);
    });

});


document.addEventListener('DOMContentLoaded', function () {

    document.querySelectorAll('a[href*="/check/"]').forEach(function (link) {
        link.addEventListener('click', function (e) {
            const confirmed = confirm(
                'This will scrape the university website now.\n' +
                'It may take a few seconds. Continue?'
            );
            if (!confirmed) {
                e.preventDefault();
            }
        });
    });

    const scrapeAllBtn = document.querySelector('a[href*="check-all"]');
    if (scrapeAllBtn) {
        scrapeAllBtn.addEventListener('click', function (e) {
            const confirmed = confirm(
                'Scrape ALL universities now?\n' +
                'This may take 30-60 seconds. Continue?'
            );
            if (!confirmed) {
                e.preventDefault();
            }
        });
    }

});


document.addEventListener('DOMContentLoaded', function () {

    const searchInput = document.getElementById('searchInput');
    const oppTable    = document.getElementById('oppTable');

    if (!searchInput || !oppTable) return;

    searchInput.addEventListener('input', function () {
        const query = this.value.toLowerCase().trim();
        const rows  = oppTable.querySelectorAll('tbody tr');

        rows.forEach(function (row) {
            const text = row.innerText.toLowerCase();
            if (query === '' || text.includes(query)) {
                row.style.display = '';
            } else {
                row.style.display = 'none';
            }
        });

        // Update the result counter
        const visibleRows = Array.from(rows).filter(r => r.style.display !== 'none');
        const counter = document.querySelector('.badge.bg-dark');
        if (counter) {
            counter.textContent = visibleRows.length + ' results';
        }
    });

});


document.addEventListener('DOMContentLoaded', function () {
    const tooltipEls = document.querySelectorAll('[data-bs-toggle="tooltip"]');
    tooltipEls.forEach(function (el) {
        new bootstrap.Tooltip(el);
    });
});


document.addEventListener('DOMContentLoaded', function () {
    const cards = document.querySelectorAll('.card');
    cards.forEach(function (card, index) {
        card.style.opacity = '0';
        card.style.transform = 'translateY(10px)';
        card.style.transition = 'opacity 0.3s ease, transform 0.3s ease';

        setTimeout(function () {
            card.style.opacity = '1';
            card.style.transform = 'translateY(0)';
        }, index * 40);
    });
});
