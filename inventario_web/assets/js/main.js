// assets/js/main.js

document.addEventListener("DOMContentLoaded", function () {
  // --- 1. LÓGICA DO SELETOR DE TEMA (CLARO/ESCURO) ---
  const themeSwitch = document.getElementById("themeSwitch");
  const currentTheme = localStorage.getItem("theme") || "light";
  document.documentElement.setAttribute("data-theme", currentTheme);
  if (currentTheme === "dark") {
    themeSwitch.checked = true;
  }
  themeSwitch.addEventListener("change", function (event) {
    const theme = event.target.checked ? "dark" : "light";
    document.documentElement.setAttribute("data-theme", theme);
    localStorage.setItem("theme", theme);
    // Recarrega os gráficos para aplicar o novo tema
    location.reload();
  });

  // --- 2. LÓGICA DOS GRÁFICOS (APEXCHARTS) ---
  const chartTheme = currentTheme === "dark" ? "dark" : "light";
  const chartOptions = {
    theme: { mode: chartTheme },
    chart: { background: "transparent", animations: { easing: "easeout" } },
    stroke: { show: true, width: 2, colors: ["transparent"] },
    dataLabels: { enabled: false },
    legend: { position: "bottom" },
  };

  // Gráfico de SO
  if (document.querySelector("#so-chart") && soChartData.labels.length > 0) {
    const soChart = new ApexCharts(document.querySelector("#so-chart"), {
      ...chartOptions,
      series: soChartData.series,
      labels: soChartData.labels,
      chart: { ...chartOptions.chart, type: "donut" },
      responsive: [
        { breakpoint: 480, options: { legend: { position: "bottom" } } },
      ],
    });
    soChart.render();
  }

  // Gráfico de Tipo de RAM
  if (
    document.querySelector("#ram-type-chart") &&
    ramTypeChartData.labels.length > 0
  ) {
    const ramTypeChart = new ApexCharts(
      document.querySelector("#ram-type-chart"),
      {
        ...chartOptions,
        series: ramTypeChartData.series,
        labels: ramTypeChartData.labels,
        chart: { ...chartOptions.chart, type: "pie" },
      }
    );
    ramTypeChart.render();
  }

  // Gráfico de GPUs (Top 5)
  if (document.querySelector("#gpu-chart") && gpuChartData.labels.length > 0) {
    const combinedGpu = gpuChartData.labels.map((label, i) => ({
      label,
      value: gpuChartData.series[i],
    }));
    combinedGpu.sort((a, b) => b.value - a.value);
    const top5Gpu = combinedGpu.slice(0, 5);
    const gpuChart = new ApexCharts(document.querySelector("#gpu-chart"), {
      ...chartOptions,
      series: [{ name: "Quantidade", data: top5Gpu.map((item) => item.value) }],
      chart: { ...chartOptions.chart, type: "bar" },
      plotOptions: { bar: { horizontal: true, barHeight: "70%" } },
      xaxis: { categories: top5Gpu.map((item) => item.label) },
    });
    gpuChart.render();
  }

  // --- 3. LÓGICA DA TABELA (DATATABLES) ---
  const table = $("#inventoryTable").DataTable({
    data: computadoresData,
    // ESTRUTURA DE COLUNAS ATUALIZADA
    columns: [
      { data: "usuario_setor", defaultContent: "" },
      { data: "usuario_nome", defaultContent: "" },
      { data: "cpu_modelo", defaultContent: "" },
      {
        data: "ram_info",
        render: function (data, type, row) {
          try {
            const rams = JSON.parse(data);
            if (!rams || rams.length === 0) return "N/A";
            let html = rams
              .map(
                (ram) =>
                  `<span>${ram.tamanho_gb || "?"} GB ${ram.tipo || ""} @ ${
                    ram.frequencia_mhz || "?"
                  } MHz</span>`
              )
              .join("<br>");
            return `<div style="font-size: 0.85rem;">${html}</div>`;
          } catch (e) {
            return "N/A";
          }
        },
      },
      {
        data: "discos_info",
        render: function (data) {
          try {
            const discos = JSON.parse(data);
            if (!discos || discos.length === 0) return "N/A";
            let html = discos
              .map(
                (disco) =>
                  `<span>${disco.tamanho_gb || "?"} GB - <strong>${
                    disco.tipo || "N/A"
                  }</strong></span>`
              )
              .join("<br>");
            return `<div style="font-size: 0.85rem;">${html}</div>`;
          } catch (e) {
            return "N/A";
          }
        },
      },
      {
        data: "gpu_info",
        render: function (data) {
          try {
            const gpus = JSON.parse(data);
            if (!gpus || gpus.length === 0) return "N/A";
            let html = gpus
              .map(
                (gpu) =>
                  `<span>${gpu.modelo || "N/A"} (${
                    gpu.memoria_vram_gb || "?"
                  } GB VRAM)</span>`
              )
              .join("<br>");
            return `<div style="font-size: 0.85rem;">${html}</div>`;
          } catch (e) {
            return "N/A";
          }
        },
      },
    ],
    language: {
      url: "//cdn.datatables.net/plug-ins/1.11.5/i18n/pt-BR.json",
    },
  });

  // --- LÓGICA PARA OS FILTROS PERSONALIZADOS CORRIGIDA ---

  // Filtro de Setor (coluna 0)
  $("#setorFilter").on("change", function () {
    table.column(0).search(this.value).draw();
  });

  // Filtro de Tipo de RAM (coluna 3)
  $("#ramFilter").on("change", function () {
    table.column(3).search(this.value).draw();
  });

  // Filtro de Tipo de Disco (coluna 4)
  $("#diskFilter").on("change", function () {
    table.column(4).search(this.value).draw();
  });
  // --- 4. LÓGICA DO MAPA (LEAFLET.JS) ---
  if (document.getElementById("mapa")) {
    const initialCoords =
      computadoresData.length > 0 && computadoresData[0].lat
        ? [computadoresData[0].lat, computadoresData[0].lon]
        : [-7.22, -35.88]; // Coordenadas de Campina Grande
    const map = L.map("mapa").setView(initialCoords, 13);

    L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
      attribution:
        '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',
    }).addTo(map);

    computadoresData.forEach((comp) => {
      if (comp.lat && comp.lon) {
        const marker = L.marker([comp.lat, comp.lon]).addTo(map);
        marker.bindPopup(
          `<b>Hostname:</b> ${comp.hostname}<br><b>Usuário:</b> ${comp.usuario_nome}<br><b>Setor:</b> ${comp.usuario_setor}`
        );
      }
    });
  }
});
