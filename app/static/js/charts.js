// Configuração global do Chart.js para tema dark mode
Chart.defaults.color = '#a0aec0';
Chart.defaults.borderColor = '#2d3748';

// Cores vibrantes para os gráficos
const chartColors = [
    '#ed8936', // Alimentação - laranja
    '#4a9eff', // Transporte - azul
    '#9f7aea', // Moradia - roxo
    '#ec4899', // Lazer - rosa
    '#48bb78', // Saúde - verde
    '#63b3ed', // Educação - azul claro
    '#a0aec0'  // Outros - cinza
];

// Função para carregar dados da API
async function loadChartData() {
    try {
        const response = await fetch('/api/expenses/stats');
        const data = await response.json();
        return data;
    } catch (error) {
        console.error('Erro ao carregar dados dos gráficos:', error);
        return null;
    }
}

// Criar gráfico de pizza (categorias)
function createCategoryChart(data) {
    const ctx = document.getElementById('categoryChart');
    if (!ctx) return;

    if (data.categories.length === 0) {
        ctx.parentElement.innerHTML = '<p style="text-align: center; color: var(--text-secondary); padding: 2rem;">Nenhum dado disponível</p>';
        return;
    }

    new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: data.categories.map(c => c.name),
            datasets: [{
                data: data.categories.map(c => c.total),
                backgroundColor: chartColors,
                borderWidth: 2,
                borderColor: '#1a1f29'
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: {
                        padding: 15,
                        font: {
                            size: 12
                        },
                        color: '#e0e6ed'
                    }
                },
                tooltip: {
                    backgroundColor: '#1a1f29',
                    titleColor: '#e0e6ed',
                    bodyColor: '#a0aec0',
                    borderColor: '#2d3748',
                    borderWidth: 1,
                    padding: 12,
                    callbacks: {
                        label: function(context) {
                            const label = context.label || '';
                            const value = context.parsed || 0;
                            return `${label}: R$ ${value.toFixed(2)}`;
                        }
                    }
                }
            }
        }
    });
}

// Criar gráfico de linha (tendência)
function createTrendChart(data) {
    const ctx = document.getElementById('trendChart');
    if (!ctx) return;

    if (data.daily.length === 0) {
        ctx.parentElement.innerHTML = '<p style="text-align: center; color: var(--text-secondary); padding: 2rem;">Nenhum dado disponível</p>';
        return;
    }

    // Formatar datas para exibição
    const labels = data.daily.map(d => {
        const date = new Date(d.date);
        return date.toLocaleDateString('pt-BR', { day: '2-digit', month: '2-digit' });
    });

    const values = data.daily.map(d => d.total);

    new Chart(ctx, {
        type: 'line',
        data: {
            labels: labels,
            datasets: [{
                label: 'Gastos Diários',
                data: values,
                borderColor: '#4a9eff',
                backgroundColor: 'rgba(74, 158, 255, 0.1)',
                borderWidth: 3,
                fill: true,
                tension: 0.4,
                pointBackgroundColor: '#4a9eff',
                pointBorderColor: '#1a1f29',
                pointBorderWidth: 2,
                pointRadius: 4,
                pointHoverRadius: 6
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    display: false
                },
                tooltip: {
                    backgroundColor: '#1a1f29',
                    titleColor: '#e0e6ed',
                    bodyColor: '#a0aec0',
                    borderColor: '#2d3748',
                    borderWidth: 1,
                    padding: 12,
                    callbacks: {
                        label: function(context) {
                            return `R$ ${context.parsed.y.toFixed(2)}`;
                        }
                    }
                }
            },
            scales: {
                x: {
                    grid: {
                        color: '#2d3748',
                        drawBorder: false
                    },
                    ticks: {
                        color: '#a0aec0'
                    }
                },
                y: {
                    beginAtZero: true,
                    grid: {
                        color: '#2d3748',
                        drawBorder: false
                    },
                    ticks: {
                        color: '#a0aec0',
                        callback: function(value) {
                            return 'R$ ' + value.toFixed(0);
                        }
                    }
                }
            }
        }
    });
}

// Inicializar gráficos quando a página carregar
document.addEventListener('DOMContentLoaded', async function() {
    const data = await loadChartData();

    if (data) {
        createCategoryChart(data);
        createTrendChart(data);
    } else {
        console.error('Falha ao carregar dados dos gráficos');
    }
});
