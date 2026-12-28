// Ask before submitting forms that can delete records.
// Kayıt silebilen formlar gönderilmeden önce onay sorar.
document.querySelectorAll("form[data-confirm]").forEach((form) => {
    form.addEventListener("submit", (event) => {
        if (!window.confirm(form.dataset.confirm)) {
            event.preventDefault();
        }
    });
});

// Draw the monthly loan bar chart with the values sent by Flask.
// Flask'ın gönderdiği değerlerle aylık ödünç çubuk grafiğini çizer.
function drawMonthlyLoans(canvas) {
    const labels = JSON.parse(canvas.dataset.labels);
    const values = JSON.parse(canvas.dataset.values);
    const context = canvas.getContext("2d");
    const width = canvas.clientWidth;
    const height = 250;
    const scale = window.devicePixelRatio || 1;

    canvas.width = width * scale;
    canvas.height = height * scale;
    context.scale(scale, scale);
    context.clearRect(0, 0, width, height);

    const left = 36;
    const right = 12;
    const top = 16;
    const bottom = 38;
    const chartHeight = height - top - bottom;
    const chartWidth = width - left - right;
    const highestValue = Math.max(...values, 1);
    const colors = ["#d9784d", "#718b5b", "#b47b45", "#95708f", "#c49b43", "#58765a"];

    // Draw a few light guides so the bar heights are easier to compare.
    // Çubuk yüksekliklerini karşılaştırmak için hafif kılavuz çizgileri çizer.
    context.font = "12px Arial";
    context.textAlign = "right";
    context.fillStyle = "#6e6b65";
    for (let step = 0; step <= 4; step += 1) {
        const y = top + (chartHeight * step) / 4;
        const value = Math.round(highestValue * (4 - step) / 4);
        context.strokeStyle = "#e7e0d6";
        context.beginPath();
        context.moveTo(left, y);
        context.lineTo(width - right, y);
        context.stroke();
        context.fillText(String(value), left - 7, y + 4);
    }

    const slotWidth = chartWidth / Math.max(values.length, 1);
    const monthNames = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
    values.forEach((value, index) => {
        const barWidth = Math.min(42, slotWidth * 0.58);
        const barHeight = (value / highestValue) * chartHeight;
        const x = left + slotWidth * index + (slotWidth - barWidth) / 2;
        const y = top + chartHeight - barHeight;

        context.fillStyle = colors[index % colors.length];
        context.fillRect(x, y, barWidth, barHeight);
        context.textAlign = "center";
        context.fillStyle = "#4d4943";
        const monthIndex = Number(labels[index].slice(5)) - 1;
        context.fillText(monthNames[monthIndex] || labels[index], x + barWidth / 2, height - 13);
    });
}

// Draw a donut chart showing active and returned loans.
// Aktif ve iade edilmiş ödünçleri gösteren halka grafiği çizer.
function drawLoanStatus(canvas) {
    const active = Number(canvas.dataset.active);
    const returned = Number(canvas.dataset.returned);
    const total = active + returned;
    const context = canvas.getContext("2d");
    const width = canvas.clientWidth;
    const height = 250;
    const scale = window.devicePixelRatio || 1;
    const centerX = width / 2;
    const centerY = 118;
    const radius = Math.min(78, width / 3);

    canvas.width = width * scale;
    canvas.height = height * scale;
    context.scale(scale, scale);
    context.clearRect(0, 0, width, height);

    // Use warm orange and green instead of blue for the chart.
    // Grafikte mavi yerine sıcak turuncu ve yeşil kullanır.
    if (total === 0) {
        context.beginPath();
        context.arc(centerX, centerY, radius, 0, Math.PI * 2);
        context.strokeStyle = "#e1d9ce";
        context.lineWidth = 24;
        context.stroke();
    } else {
        const activeAngle = (active / total) * Math.PI * 2;
        context.beginPath();
        context.arc(centerX, centerY, radius, -Math.PI / 2, -Math.PI / 2 + activeAngle);
        context.strokeStyle = "#d9784d";
        context.lineWidth = 24;
        context.stroke();

        context.beginPath();
        context.arc(centerX, centerY, radius, -Math.PI / 2 + activeAngle, Math.PI * 1.5);
        context.strokeStyle = "#718b5b";
        context.lineWidth = 24;
        context.stroke();
    }

    context.textAlign = "center";
    context.fillStyle = "#3d3934";
    context.font = "bold 22px Arial";
    context.fillText(String(total), centerX, centerY + 6);
    context.font = "12px Arial";
    context.fillStyle = "#6e6b65";
    context.fillText("total loans", centerX, centerY + 25);
}

// Redraw the charts when the dashboard opens or changes size.
// Dashboard açıldığında veya boyutu değiştiğinde grafikleri yeniden çizer.
function drawDashboardCharts() {
    const monthlyChart = document.getElementById("monthly-loans-chart");
    const statusChart = document.getElementById("loan-status-chart");

    if (monthlyChart) {
        drawMonthlyLoans(monthlyChart);
    }
    if (statusChart) {
        drawLoanStatus(statusChart);
    }
}

drawDashboardCharts();
window.addEventListener("resize", drawDashboardCharts);
