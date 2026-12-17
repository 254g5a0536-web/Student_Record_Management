(function () {
    const root = document.documentElement;
    const themeToggle = document.querySelector('.theme-toggle');
    const savedTheme = window.localStorage.getItem('student-records-theme');
    if (savedTheme === 'dark' || savedTheme === 'light') {
        root.dataset.theme = savedTheme;
    }

    function updateThemeLabel() {
        if (themeToggle) {
            const label = themeToggle.querySelector('.theme-state');
            if (label) label.textContent = root.dataset.theme === 'dark' ? 'Dark' : 'Light';
        }
    }

    updateThemeLabel();
    if (themeToggle) {
        themeToggle.addEventListener('click', function () {
            root.dataset.theme = root.dataset.theme === 'dark' ? 'light' : 'dark';
            window.localStorage.setItem('student-records-theme', root.dataset.theme);
            updateThemeLabel();
            window.dispatchEvent(new Event('themechange'));
        });
    }

    const menuButton = document.querySelector('.mobile-menu');
    const scrim = document.querySelector('.sidebar-scrim');
    function setMenuOpen(open) {
        document.body.classList.toggle('sidebar-open', open);
        if (menuButton) menuButton.setAttribute('aria-expanded', String(open));
    }
    if (menuButton) menuButton.addEventListener('click', function () {
        setMenuOpen(!document.body.classList.contains('sidebar-open'));
    });
    if (scrim) scrim.addEventListener('click', function () { setMenuOpen(false); });
    document.addEventListener('keydown', function (event) {
        if (event.key === 'Escape') setMenuOpen(false);
    });
    window.addEventListener('resize', function () {
        if (window.innerWidth > 900) setMenuOpen(false);
    });

    document.querySelectorAll('.title-word').forEach(function (word) {
        const letters = Array.from(word.textContent);
        const accessibleWord = letters.join('');
        word.setAttribute('aria-label', 'Animate the word ' + accessibleWord);
        word.replaceChildren();

        letters.forEach(function (letter, index) {
            const letterElement = document.createElement('span');
            const offset = index - (letters.length - 1) / 2;
            const direction = offset < 0 ? -1 : 1;
            letterElement.className = 'title-letter';
            letterElement.textContent = letter;
            letterElement.style.setProperty('--split-x', (offset * 6 + direction * 2) + 'px');
            letterElement.style.setProperty('--split-y', ((index % 2 === 0 ? -1 : 1) * (3 + Math.abs(offset))) + 'px');
            letterElement.style.setProperty('--split-rotate', (direction * (7 + Math.abs(offset) * 2)) + 'deg');
            word.append(letterElement);
        });

        word.addEventListener('click', function () {
            word.classList.remove('is-splitting');
            void word.offsetWidth;
            word.classList.add('is-splitting');
        });
        word.addEventListener('animationend', function (event) {
            if (event.target === word.lastElementChild) {
                word.classList.remove('is-splitting');
            }
        });
    });

    const departmentSelect = document.querySelector('[data-department-select]');
    const otherDepartmentField = document.querySelector('.department-other-field');
    if (departmentSelect && otherDepartmentField) {
        const otherDepartmentInput = otherDepartmentField.querySelector('input');
        const updateDepartmentField = function () {
            const showOther = departmentSelect.value === '__other__';
            otherDepartmentField.hidden = !showOther;
            if (otherDepartmentInput) {
                otherDepartmentInput.required = showOther;
                if (!showOther) otherDepartmentInput.value = '';
            }
        };
        departmentSelect.addEventListener('change', updateDepartmentField);
        updateDepartmentField();
    }

    const subjectMarkList = document.getElementById('subject-mark-list');
    const addSubjectButton = document.getElementById('add-subject-row');
    const subjectCatalogData = document.getElementById('subject-catalog-data');
    const initialSubjectMarksData = document.getElementById('initial-subject-marks-data');
    if (subjectMarkList && addSubjectButton && departmentSelect && subjectCatalogData && initialSubjectMarksData) {
        const subjectCatalog = JSON.parse(subjectCatalogData.textContent);
        const initialSubjectMarks = JSON.parse(initialSubjectMarksData.textContent);
        let subjectFieldId = 0;

        function createSubjectRow(subject, marks) {
            const row = document.createElement('div');
            row.className = 'subject-mark-row';
            subjectFieldId += 1;

            const subjectField = document.createElement('div');
            subjectField.className = 'subject-field';
            const subjectLabel = document.createElement('label');
            subjectLabel.htmlFor = 'subject-name-' + subjectFieldId;
            subjectLabel.textContent = 'Subject';
            const subjectInput = document.createElement('input');
            subjectInput.id = subjectLabel.htmlFor;
            subjectInput.type = 'text';
            subjectInput.name = 'subject_name';
            subjectInput.maxLength = 100;
            subjectInput.autocomplete = 'off';
            subjectInput.placeholder = 'e.g. Computer Networks (CN)';
            subjectInput.value = subject || '';
            subjectField.append(subjectLabel, subjectInput);

            const marksField = document.createElement('div');
            marksField.className = 'subject-field';
            const marksLabel = document.createElement('label');
            marksLabel.htmlFor = 'subject-mark-' + subjectFieldId;
            marksLabel.textContent = 'Marks / 100';
            const marksInput = document.createElement('input');
            marksInput.id = marksLabel.htmlFor;
            marksInput.type = 'number';
            marksInput.name = 'subject_mark';
            marksInput.min = '0';
            marksInput.max = '100';
            marksInput.step = '0.01';
            marksInput.placeholder = '0.00';
            marksInput.value = marks || '';
            marksField.append(marksLabel, marksInput);

            const removeButton = document.createElement('button');
            removeButton.className = 'subject-remove';
            removeButton.type = 'button';
            removeButton.textContent = '×';
            removeButton.setAttribute('aria-label', 'Remove ' + (subject || 'subject'));
            removeButton.addEventListener('click', function () {
                row.remove();
                showEmptyState();
            });

            row.append(subjectField, marksField, removeButton);
            return row;
        }

        function showEmptyState() {
            if (subjectMarkList.children.length === 0) {
                const emptyState = document.createElement('p');
                emptyState.className = 'subject-empty';
                emptyState.textContent = 'Add a subject and enter marks out of 100.';
                subjectMarkList.append(emptyState);
            }
        }

        function renderSubjectRows(rows) {
            subjectMarkList.replaceChildren();
            rows.forEach(function (row) {
                subjectMarkList.append(createSubjectRow(row.subject, row.marks));
            });
            showEmptyState();
        }

        function starterSubjects() {
            let department = departmentSelect.value;
            if (department === '__other__' && otherDepartmentField) {
                const customDepartment = otherDepartmentField.querySelector('input');
                if (customDepartment && customDepartment.value.trim()) {
                    department = customDepartment.value.trim();
                }
            }
            return subjectCatalog[department.toLocaleLowerCase()] || [];
        }

        renderSubjectRows(initialSubjectMarks.length ? initialSubjectMarks : starterSubjects().map(function (subject) {
            return { subject: subject, marks: '' };
        }));

        departmentSelect.addEventListener('change', function () {
            renderSubjectRows(starterSubjects().map(function (subject) {
                return { subject: subject, marks: '' };
            }));
        });
        addSubjectButton.addEventListener('click', function () {
            const emptyState = subjectMarkList.querySelector('.subject-empty');
            if (emptyState) emptyState.remove();
            const row = createSubjectRow('', '');
            subjectMarkList.append(row);
            row.querySelector('input').focus();
        });
    }

    const filterForm = document.getElementById('student-filter-form');
    const searchInput = document.querySelector('[data-live-search]');
    if (filterForm) {
        const directory = document.querySelector('.directory-panel');
        const feedback = filterForm.querySelector('.filter-feedback');
        const clearSearch = filterForm.querySelector('.search-clear');
        let searchTimer;
        let activeRequest;

        function updateResults() {
            const params = new URLSearchParams(new FormData(filterForm));
            const url = new URL(filterForm.getAttribute('action') || window.location.pathname, window.location.origin);
            url.search = params.toString();
            if (activeRequest) activeRequest.abort();
            const request = new AbortController();
            activeRequest = request;
            directory.classList.add('is-loading');
            feedback.textContent = 'Updating…';

            fetch(url, {
                headers: { 'X-Requested-With': 'XMLHttpRequest' },
                signal: request.signal
            }).then(function (response) {
                if (!response.ok) throw new Error('Student search failed with status ' + response.status);
                return response.text();
            }).then(function (html) {
                const nextPage = new DOMParser().parseFromString(html, 'text/html');
                const nextSummary = nextPage.querySelector('.directory-summary');
                const nextBody = nextPage.querySelector('.student-table tbody');
                const nextFooter = nextPage.querySelector('.table-footer');
                if (!nextSummary || !nextBody || !nextFooter) {
                    throw new Error('Student search response did not contain the expected results.');
                }
                document.querySelector('.directory-summary').replaceWith(nextSummary);
                document.querySelector('.student-table tbody').replaceWith(nextBody);
                document.querySelector('.table-footer').replaceWith(nextFooter);
                window.history.replaceState(null, '', url.pathname + url.search);
                if (clearSearch) clearSearch.hidden = !searchInput.value;
                feedback.textContent = '';
            }).catch(function (error) {
                if (error.name !== 'AbortError') {
                    console.error(error);
                    feedback.textContent = 'Could not refresh results. Press Enter to retry.';
                }
            }).finally(function () {
                if (activeRequest === request) {
                    directory.classList.remove('is-loading');
                    activeRequest = null;
                }
            });
        }

        filterForm.addEventListener('submit', function (event) {
            event.preventDefault();
            updateResults();
        });
        filterForm.querySelectorAll('select').forEach(function (select) {
            select.addEventListener('change', updateResults);
        });
        if (searchInput) {
            searchInput.addEventListener('input', function () {
                if (clearSearch) clearSearch.hidden = !searchInput.value;
                window.clearTimeout(searchTimer);
                searchTimer = window.setTimeout(updateResults, 300);
            });
        }
        window.addEventListener('popstate', function () {
            const params = new URLSearchParams(window.location.search);
            filterForm.querySelectorAll('[name]').forEach(function (field) {
                field.value = params.get(field.name) || '';
            });
            updateResults();
        });
    }

    document.querySelectorAll('.toast-message').forEach(function (toast) {
        const dismiss = function () {
            toast.classList.add('is-hidden');
            window.setTimeout(function () { toast.remove(); }, 260);
        };
        const closeButton = toast.querySelector('.toast-close');
        if (closeButton) closeButton.addEventListener('click', dismiss);
        window.setTimeout(dismiss, 5000);
    });
}());
