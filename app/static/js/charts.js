/**
 * Charts & Interaktions-Logik für die Ergebnisseite.
 * Extrahiert aus ergebnis.html — benötigt ECharts und SortableJS.
 */
(function () {
    'use strict';

    /* ===== Zentrale Farb-Konstanten ===== */
    const FARBEN = {
        netto: '#00eca6', alv: '#1a75ff', rv: '#4da6ff', pv: '#7b61ff',
        kv: '#00d4ff', kist: '#ffa020', soli: '#ff6525', est: '#ff3860',
        grenz: '#ffffff', durchschnitt: '#00d4ff'
    };

    /* ===== Hilfsfunktionen ===== */
    function fmtEur(v) {
        return (+v).toLocaleString('de-DE', {minimumFractionDigits: 0, maximumFractionDigits: 0}) + ' EUR';
    }

    function fmtPct(v) {
        return (+v).toLocaleString('de-DE', {minimumFractionDigits: 1, maximumFractionDigits: 1}) + '%';
    }

    /* ===== Gemeinsame ECharts-Konfiguration ===== */
    const AXIS_STYLE = {
        axisLine: {lineStyle: {color: '#8b95a5'}},
        axisTick: {lineStyle: {color: '#8b95a5'}},
        axisLabel: {color: '#8b95a5'},
        splitLine: {lineStyle: {color: 'rgba(255,255,255,0.08)'}}
    };

    const TOOLTIP_BASE = {
        trigger: 'axis',
        axisPointer: {type: 'cross', crossStyle: {color: 'rgba(255,255,255,0.5)', width: 1.5, type: 'dashed'}},
        backgroundColor: 'rgba(15,17,23,0.92)',
        borderColor: 'rgba(255,255,255,0.15)',
        textStyle: {color: '#e8eaed', fontSize: 13}
    };

    const LEGEND_BASE = {
        textStyle: {color: '#e8eaed', fontSize: 11},
        top: 0, left: 'center',
        itemWidth: 14, itemHeight: 10
    };

    const GRID_BASE = {top: 60, right: 70, bottom: 50, left: 70};

    function makeXAxis(gehaelter) {
        return {
            type: 'category', data: gehaelter, boundaryGap: false,
            axisLine: AXIS_STYLE.axisLine, axisTick: AXIS_STYLE.axisTick,
            axisLabel: {color: '#8b95a5', formatter: function (v) { return (+v).toLocaleString('de-DE'); }},
            splitLine: {show: false},
            name: 'Bruttojahresgehalt (EUR)', nameLocation: 'center', nameGap: 35,
            nameTextStyle: {color: '#8b95a5', fontSize: 12}
        };
    }

    function makePctYAxis(name, maxVal) {
        return {
            type: 'value', name: name, nameTextStyle: {color: '#8b95a5'},
            min: 0, max: maxVal,
            axisLine: AXIS_STYLE.axisLine, axisTick: AXIS_STYLE.axisTick,
            axisLabel: {color: '#8b95a5', formatter: '{value}%'},
            splitLine: AXIS_STYLE.splitLine
        };
    }

    function tooltipDot(color) {
        return '<span style="display:inline-block;width:10px;height:10px;border-radius:50%;background:' + color + ';margin-right:6px;"></span>';
    }

    function tooltipFormatter(params, allPct) {
        const brutto = params[0].axisValue;
        let html = '<b>Brutto: ' + fmtEur(brutto) + '</b><br/>';
        params.forEach(function (p) {
            if (p.seriesName === '_reflines') return;
            if (allPct && (p.value == null || p.value === 0)) return;
            const dot = tooltipDot(p.color);
            if (allPct || p.seriesName === 'Grenzbelastung' || p.seriesName === 'Durchschnittsbelastung') {
                html += dot + p.seriesName + ': <b>' + fmtPct(p.value) + '</b><br/>';
            } else {
                html += dot + p.seriesName + ': <b>' + fmtEur(p.value) + '</b><br/>';
            }
        });
        return html;
    }

    /* ===== Chart 1: Gehaltsspektrum ===== */
    function initChart1(d, nearIdx, gehaltIdx, bbgLines, pctAxisMax) {
        const c1 = echarts.init(document.getElementById('chart1'));

        const areaSerien = [
            {name: 'Netto',           key: 'netto', color: FARBEN.netto},
            {name: 'ALV',             key: 'alv',   color: FARBEN.alv},
            {name: 'RV',              key: 'rv',    color: FARBEN.rv},
            {name: 'PV',              key: 'pv',    color: FARBEN.pv},
            {name: 'KV',              key: 'kv',    color: FARBEN.kv},
            {name: 'Kirchensteuer',   key: 'kist',  color: FARBEN.kist},
            {name: 'Soli',            key: 'soli',  color: FARBEN.soli},
            {name: 'Einkommensteuer', key: 'est',   color: FARBEN.est}
        ];

        const refLines = [
            {xAxis: gehaltIdx, label: {formatter: 'Ihr Gehalt', position: 'insideMiddleTop', color: '#ff0040', fontWeight: 'bold', fontSize: 11, rotate: 0}, lineStyle: {color: '#ff0040', width: 2, type: 'dashed'}}
        ].concat(bbgLines);

        const series = areaSerien.map(function (s) {
            return {
                name: s.name, type: 'line', stack: 'gehalt', areaStyle: {opacity: 0.55},
                symbol: 'none', lineStyle: {width: 0},
                itemStyle: {color: s.color},
                data: d[s.key], yAxisIndex: 1
            };
        });

        series.push({
            name: 'Grenzbelastung', type: 'line', yAxisIndex: 0,
            data: d.grenz, symbol: 'none',
            lineStyle: {width: 2, type: 'dashed', color: FARBEN.grenz},
            itemStyle: {color: FARBEN.grenz}
        });
        series.push({
            name: 'Durchschnittsbelastung', type: 'line', yAxisIndex: 0,
            data: d.durchschnitt, symbol: 'none',
            lineStyle: {width: 2, color: FARBEN.durchschnitt},
            itemStyle: {color: FARBEN.durchschnitt}
        });
        series.push({
            name: '_reflines', type: 'line', symbol: 'none',
            data: [], yAxisIndex: 0,
            markLine: {symbol: 'none', animation: false, data: refLines},
            silent: true
        });

        c1.setOption({
            backgroundColor: 'transparent',
            tooltip: Object.assign({}, TOOLTIP_BASE, {
                formatter: function (params) { return tooltipFormatter(params, false); }
            }),
            legend: Object.assign({
                data: areaSerien.map(function (s) { return s.name; }).concat(['Grenzbelastung', 'Durchschnittsbelastung'])
            }, LEGEND_BASE),
            grid: GRID_BASE,
            xAxis: [makeXAxis(d.gehaelter)],
            yAxis: [
                makePctYAxis('Belastung (%)', pctAxisMax),
                {
                    type: 'value', name: 'EUR / Jahr', nameTextStyle: {color: '#8b95a5'},
                    axisLine: AXIS_STYLE.axisLine, axisTick: AXIS_STYLE.axisTick,
                    axisLabel: {color: '#8b95a5', formatter: function (v) { return v.toLocaleString('de-DE'); }},
                    splitLine: {show: false}
                }
            ],
            series: series
        });

        return c1;
    }

    /* ===== Chart 2: Grenzabgaben-Aufschlüsselung ===== */
    function initChart2(d, nearIdx, gehaltIdx, bbgLines, pctAxisMax) {
        const c2 = echarts.init(document.getElementById('chart2'));

        const kompDef = [
            {name: 'ALV',             color: FARBEN.alv},
            {name: 'RV',              color: FARBEN.rv},
            {name: 'PV',              color: FARBEN.pv},
            {name: 'KV',              color: FARBEN.kv},
            {name: 'Kirchensteuer',   color: FARBEN.kist},
            {name: 'Soli',            color: FARBEN.soli},
            {name: 'Einkommensteuer', color: FARBEN.est}
        ];

        const refLines = [
            {xAxis: gehaltIdx, label: {formatter: 'Ihr Gehalt', position: 'insideMiddleTop', color: '#ff0040', fontWeight: 'bold', fontSize: 11, rotate: 0}, lineStyle: {color: '#ff0040', width: 2, type: 'dashed'}}
        ].concat(bbgLines);

        const series = [{
            name: 'Einkommensverteilung', type: 'bar', yAxisIndex: 1,
            data: d.einkommensverteilung,
            itemStyle: {color: 'rgba(255,255,255,0.28)'},
            barGap: '-100%', barCategoryGap: '0%', z: 0
        }];

        kompDef.forEach(function (k) {
            series.push({
                name: k.name, type: 'line', stack: 'grenz', areaStyle: {opacity: 0.55},
                symbol: 'none', lineStyle: {width: 0},
                itemStyle: {color: k.color},
                data: d.grenz_komponenten[k.name]
            });
        });

        series.push({
            name: 'Grenzbelastung', type: 'line',
            data: d.grenz, symbol: 'none',
            lineStyle: {width: 2, type: 'dashed', color: FARBEN.grenz},
            itemStyle: {color: FARBEN.grenz}
        });
        series.push({
            name: 'Durchschnittsbelastung', type: 'line',
            data: d.durchschnitt, symbol: 'none',
            lineStyle: {width: 2, color: FARBEN.durchschnitt},
            itemStyle: {color: FARBEN.durchschnitt}
        });
        series.push({
            name: '_reflines', type: 'line', symbol: 'none',
            data: [], yAxisIndex: 0,
            markLine: {symbol: 'none', animation: false, data: refLines},
            silent: true
        });

        c2.setOption({
            backgroundColor: 'transparent',
            tooltip: Object.assign({}, TOOLTIP_BASE, {
                formatter: function (params) { return tooltipFormatter(params, true); }
            }),
            legend: Object.assign({
                data: ['Einkommensverteilung'].concat(kompDef.map(function (k) { return k.name; })).concat(['Grenzbelastung', 'Durchschnittsbelastung'])
            }, LEGEND_BASE),
            grid: GRID_BASE,
            xAxis: [makeXAxis(d.gehaelter)],
            yAxis: [
                makePctYAxis('Belastung (%)', pctAxisMax),
                {
                    type: 'value', name: 'Beschäftigte (%)', nameTextStyle: {color: '#8b95a5'},
                    axisLine: AXIS_STYLE.axisLine, axisTick: AXIS_STYLE.axisTick,
                    axisLabel: {color: '#8b95a5', formatter: '{value}%'},
                    splitLine: {show: false}
                }
            ],
            series: series
        });

        return c2;
    }

    /* ===== Formular Auto-Submit ===== */
    function initFormAutoSubmit() {
        const form = document.getElementById('steuerform');
        if (!form) return;

        const hiddenInput = document.getElementById('steuerklasse');
        const buttons = document.querySelectorAll('.stk-btn');

        buttons.forEach(function (btn) {
            btn.addEventListener('click', function () {
                buttons.forEach(function (b) { b.classList.remove('active'); });
                btn.classList.add('active');
                hiddenInput.value = btn.getAttribute('data-value');
                form.submit();
            });
        });

        form.querySelectorAll('input, select').forEach(function (el) {
            if (el.type === 'hidden') return;
            if (el.id === 'gehalt_zeitraum') return;
            const event = (el.tagName === 'SELECT' || el.type === 'checkbox') ? 'change' : 'change';
            el.addEventListener(event, function () { form.submit(); });
        });
    }

    /* ===== Drag & Drop (SortableJS) ===== */
    function initSortable(c1, c2) {
        const sortContainer = document.getElementById('sortable-sections');
        if (!sortContainer) return;

        const STORAGE_KEY = 'steuerrechner-section-order';

        function saveOrder() {
            const ids = [];
            sortContainer.querySelectorAll('[data-id]').forEach(function (el) {
                ids.push(el.getAttribute('data-id'));
            });
            localStorage.setItem(STORAGE_KEY, JSON.stringify(ids));
        }

        function restoreOrder() {
            const saved = localStorage.getItem(STORAGE_KEY);
            if (!saved) return;
            try {
                const ids = JSON.parse(saved);
                ids.forEach(function (id) {
                    const el = sortContainer.querySelector('[data-id="' + id + '"]');
                    if (el) sortContainer.appendChild(el);
                });
            } catch (e) { /* ignore */ }
        }

        restoreOrder();

        Sortable.create(sortContainer, {
            handle: '.drag-handle',
            animation: 200,
            ghostClass: 'sortable-ghost',
            chosenClass: 'sortable-chosen',
            onEnd: function () {
                c1.resize();
                c2.resize();
                saveOrder();
            }
        });
    }

    /* ===== Hauptfunktion ===== */
    window.initCharts = function (d) {
        const step = d.gehaelter[1] - d.gehaelter[0];
        function nearIdx(val) {
            return Math.min(Math.max(Math.round(val / step), 0), d.gehaelter.length - 1);
        }

        var maxPct = Math.max.apply(null, d.grenz.concat(d.durchschnitt).filter(function (v) { return v != null; }));
        var pctAxisMax = Math.ceil(maxPct / 5) * 5 + 5;

        const gehaltIdx = nearIdx(d.bruttojahresgehalt);
        const bbgLines = [
            {xAxis: nearIdx(d.bbg_kv_pv), label: {formatter: 'BBG KV/PV', position: 'insideEndTop', color: '#8b95a5', fontSize: 10}, lineStyle: {color: '#8b95a5', width: 1, type: 'dashed'}},
            {xAxis: nearIdx(d.bbg_rv_alv), label: {formatter: 'BBG RV/ALV', position: 'insideEndTop', color: '#8b95a5', fontSize: 10}, lineStyle: {color: '#8b95a5', width: 1, type: 'dashed'}}
        ];

        const c1 = initChart1(d, nearIdx, gehaltIdx, bbgLines, pctAxisMax);
        const c2 = initChart2(d, nearIdx, gehaltIdx, bbgLines, pctAxisMax);

        window.addEventListener('resize', function () {
            c1.resize();
            c2.resize();
        });

        initFormAutoSubmit();
        initSortable(c1, c2);
    };
})();
