(function () {
    const canvas = document.querySelector('[data-chart="donut"]');
    if (!canvas) return;

    const palette = ['#5f795f', '#879579', '#a99767', '#54694e', '#b27b68', '#78806a'];
    const values = JSON.parse(canvas.dataset.values);

    function drawChart() {
        const bounds = canvas.getBoundingClientRect();
        const ratio = window.devicePixelRatio || 1;
        const size = Math.max(140, Math.min(bounds.width, bounds.height));
        canvas.width = size * ratio;
        canvas.height = size * ratio;
        const context = canvas.getContext('2d');
        context.scale(ratio, ratio);

        const center = size / 2;
        const outerRadius = size * 0.43;
        const innerRadius = size * 0.30;
        const total = values.reduce(function (sum, item) { return sum + item.value; }, 0);
        let angle = -Math.PI / 2;

        context.lineWidth = outerRadius - innerRadius;
        context.lineCap = 'butt';
        if (total === 0) {
            context.beginPath();
            context.strokeStyle = '#e2e4d9';
            context.arc(center, center, (outerRadius + innerRadius) / 2, 0, Math.PI * 2);
            context.stroke();
            return;
        }

        values.forEach(function (item, index) {
            const endAngle = angle + (item.value / total) * Math.PI * 2;
            context.beginPath();
            context.strokeStyle = palette[index % palette.length];
            context.arc(center, center, (outerRadius + innerRadius) / 2, angle + 0.025, endAngle - 0.025);
            context.stroke();
            angle = endAngle;
        });
    }

    drawChart();
    window.addEventListener('resize', drawChart);
    window.addEventListener('themechange', drawChart);
}());
