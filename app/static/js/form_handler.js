document.addEventListener("DOMContentLoaded", function () {
    const gehaltInput = document.getElementById("gehalt");
    const zeitraumSelect = document.getElementById("gehalt_zeitraum");
    const kvTypSelect = document.getElementById("kv_typ");
    const zusatzbeitragContainer = document.getElementById("zusatzbeitrag_container");
    const form = document.getElementById("steuerform");

    /* --- Tausender-Formatierung für Gehalt --- */
    function parseGehalt(str) {
        return parseInt(String(str).replace(/\./g, ""), 10) || 0;
    }

    function formatGehalt(val) {
        return val.toLocaleString("de-DE", {maximumFractionDigits: 0});
    }

    if (gehaltInput) {
        // Nur Ziffern und Punkte erlauben
        gehaltInput.addEventListener("input", function () {
            const raw = this.value.replace(/[^\d]/g, "");
            const num = parseInt(raw, 10);
            if (!raw) { this.value = ""; return; }
            // Cursor-Position merken
            const pos = this.selectionStart;
            const altLen = this.value.length;
            this.value = formatGehalt(num);
            // Cursor anpassen
            const diff = this.value.length - altLen;
            this.setSelectionRange(pos + diff, pos + diff);
        });
    }

    // Vor Submit: Punkte entfernen
    if (form && gehaltInput) {
        form.addEventListener("submit", function () {
            gehaltInput.value = parseGehalt(gehaltInput.value);
        });
    }

    // Monats/Jahres-Toggle: Wert beim Umschalten umrechnen + Kacheln aktualisieren
    function fmtEur(v) {
        return v.toLocaleString("de-DE", {minimumFractionDigits: 2, maximumFractionDigits: 2}) + " €";
    }

    function updateCards(zeitraum) {
        const els = document.querySelectorAll(".switchable");
        if (!els.length) return;
        const isMonat = zeitraum === "monat";
        const label = isMonat ? " / Monat" : " / Jahr";

        els.forEach(function (el) {
            const jahrVal = parseFloat(el.dataset.valueJahr);
            const val = isMonat ? jahrVal / 12 : jahrVal;
            const formatted = fmtEur(val);

            if (el.classList.contains("combined-total")) {
                const pct = el.dataset.pct;
                if (pct) {
                    el.innerHTML = formatted + label + ' <span class="value-pct">(' + pct + "%)</span>";
                } else {
                    el.textContent = formatted + label;
                }
            } else if (el.classList.contains("netto-value")) {
                const pct = el.dataset.nettoquote;
                el.innerHTML = formatted + ' <span class="value-pct">(' + pct + "%)</span>";
            } else {
                el.textContent = formatted;
            }
        });
    }

    if (zeitraumSelect && gehaltInput) {
        zeitraumSelect.addEventListener("change", function () {
            const wert = parseGehalt(gehaltInput.value);
            if (this.value === "monat") {
                gehaltInput.value = formatGehalt(Math.round(wert / 12));
            } else {
                gehaltInput.value = formatGehalt(Math.round(wert * 12));
            }
            updateCards(this.value);
        });
    }

    // KV-Typ: Zusatzbeitrag nur bei GKV anzeigen
    if (kvTypSelect && zusatzbeitragContainer) {
        function toggleZusatzbeitrag() {
            if (kvTypSelect.value === "pkv") {
                zusatzbeitragContainer.style.display = "none";
            } else {
                zusatzbeitragContainer.style.display = "";
            }
        }
        kvTypSelect.addEventListener("change", toggleZusatzbeitrag);
        toggleZusatzbeitrag();
    }
});
