(function () {
    "use strict";

    function toNumber(value) {
        const parsed = Number.parseFloat(String(value || "").replace(/,/g, ""));
        return Number.isFinite(parsed) ? parsed : 0;
    }

    function formatMoney(value) {
        return Math.round(value).toLocaleString("en-US");
    }

    function cleanNumber(value) {
        const number = toNumber(value);

        if (Number.isInteger(number)) {
            return String(number);
        }

        return String(number).replace(/(?:\.0+|(?:(\.\d*?[1-9]))0+)$/, "$1");
    }

    function bindCleanNumberField(field) {
        if (!field || field.dataset.cleanNumberBound === "true") {
            return;
        }

        field.dataset.cleanNumberBound = "true";
        field.value = cleanNumber(field.value);

        field.addEventListener("focus", function () {
            const currentValue = cleanNumber(field.value);
            const isDefaultZero = currentValue === "0";
            const isDefaultQuantity = (
                field.matches("[data-quantity]")
                && currentValue === "1"
            );

            if (isDefaultZero || isDefaultQuantity) {
                field.dataset.restoreNumber = currentValue;
                field.value = "";
                return;
            }

            window.setTimeout(function () {
                try {
                    field.select();
                } catch (error) {
                    // Number inputs do not support text selection in every browser.
                }
            }, 0);
        });

        field.addEventListener("blur", function () {
            if (!String(field.value || "").trim() && field.dataset.restoreNumber) {
                field.value = field.dataset.restoreNumber;
            } else {
                field.value = cleanNumber(field.value);
            }

            delete field.dataset.restoreNumber;
        });
    }

    document.addEventListener("DOMContentLoaded", function () {
        const editor = document.querySelector("[data-quotation-editor]");
        if (!editor) {
            return;
        }

        const layoutSelect = editor.querySelector("[data-quotation-layout]");
        const linesContainer = editor.querySelector("[data-lines]");
        const addButton = editor.querySelector("[data-add-line]");
        const emptyTemplate = document.getElementById("quotation-empty-line-template");
        const totalFormsInput = document.getElementById("id_items-TOTAL_FORMS");
        const grandTotal = editor.querySelector("[data-grand-total]");
        const currencyInput = document.getElementById("id_currency");
        const currencyLabel = editor.querySelector("[data-currency-label]");

        if (!layoutSelect || !linesContainer || !totalFormsInput) {
            return;
        }

        function isDeleted(line) {
            const deleteInput = line.querySelector("input[name$='-DELETE']");
            return Boolean(deleteInput && deleteInput.checked);
        }

        function lineType(line) {
            const select = line.querySelector("[data-line-type]");
            return select ? select.value : "item";
        }

        function setLineType(line, value) {
            const select = line.querySelector("[data-line-type]");
            if (select) {
                select.value = value;
            }
            line.dataset.lineKind = value;
        }

        function updateLine(line) {
            if (isDeleted(line)) {
                return 0;
            }

            const layout = layoutSelect.value;
            const quantityInput = line.querySelector("[data-quantity]");
            const unitPriceInput = line.querySelector("[data-unit-price]");
            const amountInput = line.querySelector("[data-direct-amount]");
            const totalLabel = line.querySelector("[data-line-total]");

            let type = lineType(line);
            if (layout === "equipment") {
                type = "item";
                setLineType(line, type);
            } else if (layout === "service") {
                type = "service";
                setLineType(line, type);
            } else {
                setLineType(line, type || "item");
            }

            let total = 0;

            if (type === "service") {
                total = toNumber(amountInput && amountInput.value);
                if (quantityInput) {
                    quantityInput.value = "1";
                }
                if (unitPriceInput) {
                    unitPriceInput.value = String(total);
                }
            } else {
                const quantity = toNumber(quantityInput && quantityInput.value);
                const unitPrice = toNumber(unitPriceInput && unitPriceInput.value);
                total = quantity * unitPrice;
                if (amountInput) {
                    amountInput.value = cleanNumber(total);
                }
            }

            if (totalLabel) {
                totalLabel.textContent = formatMoney(total);
            }

            return total;
        }

        function updatePositions() {
            let position = 1;
            linesContainer.querySelectorAll("[data-line-form]").forEach(function (line) {
                if (isDeleted(line)) {
                    return;
                }
                const positionInput = line.querySelector("input[name$='-position']");
                if (positionInput) {
                    positionInput.value = String(position);
                }
                position += 1;
            });
        }

        function updateTotals() {
            let total = 0;
            linesContainer.querySelectorAll("[data-line-form]").forEach(function (line) {
                total += updateLine(line);
            });

            if (grandTotal) {
                grandTotal.textContent = formatMoney(total);
            }

            if (currencyLabel && currencyInput) {
                currencyLabel.textContent = (currencyInput.value || "TZS").toUpperCase();
            }

            updatePositions();
        }

        function applyLayout() {
            const layout = layoutSelect.value || "equipment";
            document.body.dataset.layout = layout;

            linesContainer.querySelectorAll("[data-line-form]").forEach(function (line) {
                if (layout === "equipment") {
                    setLineType(line, "item");
                } else if (layout === "service") {
                    setLineType(line, "service");
                } else {
                    setLineType(line, lineType(line) || "item");
                }
            });

            updateTotals();
        }

        function bindLine(line) {
            line.querySelectorAll("input, select, textarea").forEach(function (field) {
                if (field.matches("[data-clean-number]")) {
                    bindCleanNumberField(field);
                }

                field.addEventListener("input", updateTotals);
                field.addEventListener("change", function () {
                    if (field.matches("[data-line-type]")) {
                        setLineType(line, field.value);
                    }
                    updateTotals();
                });
            });

            const removeButton = line.querySelector("[data-remove-line]");
            if (removeButton) {
                removeButton.addEventListener("click", function () {
                    const deleteInput = line.querySelector("input[name$='-DELETE']");
                    if (deleteInput) {
                        deleteInput.checked = true;
                    }
                    line.classList.add("is-deleted");
                    updateTotals();
                });
            }
        }

        linesContainer.querySelectorAll("[data-line-form]").forEach(bindLine);

        if (addButton && emptyTemplate) {
            addButton.addEventListener("click", function () {
                const index = Number.parseInt(totalFormsInput.value, 10) || 0;
                const html = emptyTemplate.innerHTML.replace(/__prefix__/g, String(index));
                const wrapper = document.createElement("div");
                wrapper.innerHTML = html.trim();
                const line = wrapper.firstElementChild;

                if (!line) {
                    return;
                }

                totalFormsInput.value = String(index + 1);
                linesContainer.appendChild(line);
                bindLine(line);

                const layout = layoutSelect.value;
                if (layout === "service") {
                    setLineType(line, "service");
                } else {
                    setLineType(line, "item");
                }

                const titleInput = line.querySelector("input[name$='-title']");
                if (titleInput) {
                    titleInput.focus();
                }

                updateTotals();
            });
        }

        layoutSelect.addEventListener("change", applyLayout);

        if (currencyInput) {
            currencyInput.addEventListener("input", updateTotals);
        }

        editor.querySelectorAll("[data-clean-number]").forEach(function (field) {
            bindCleanNumberField(field);
        });

        editor.addEventListener("submit", function () {
            updateTotals();
        });

        applyLayout();
    });
})();
