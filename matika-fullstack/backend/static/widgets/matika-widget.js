/**
 * Matika AI Widget System
 * Embeddable widgets for any website
 * Usage: <script src="https://your-domain.com/widgets/matika-widget.js"></script>
 */

(function() {
    'use strict';
    
    const MATIKA_API_BASE = 'https://9yhyi3c8l9zg.manus.space/api';
    
    class MatikaWidget {
        constructor(config) {
            this.config = {
                type: 'kpi',
                theme: 'light',
                width: '300px',
                height: '200px',
                refreshInterval: 30000, // 30 seconds
                ...config
            };
            
            this.container = null;
            this.data = null;
            this.refreshTimer = null;
            
            this.init();
        }
        
        init() {
            this.createContainer();
            this.loadData();
            this.startAutoRefresh();
        }
        
        createContainer() {
            const targetElement = document.getElementById(this.config.containerId);
            if (!targetElement) {
                console.error(`Matika Widget: Container ${this.config.containerId} not found`);
                return;
            }
            
            this.container = document.createElement('div');
            this.container.className = `matika-widget matika-widget-${this.config.type} matika-theme-${this.config.theme}`;
            this.container.style.cssText = `
                width: ${this.config.width};
                height: ${this.config.height};
                border: 1px solid #e2e8f0;
                border-radius: 8px;
                padding: 16px;
                background: ${this.config.theme === 'dark' ? '#1a1a1a' : '#ffffff'};
                color: ${this.config.theme === 'dark' ? '#ffffff' : '#000000'};
                font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
                box-shadow: 0 2px 4px rgba(0,0,0,0.1);
                position: relative;
                overflow: hidden;
            `;
            
            targetElement.appendChild(this.container);
        }
        
        async loadData() {
            try {
                this.showLoading();
                
                let url;
                if (this.config.dashboardToken) {
                    url = `${MATIKA_API_BASE}/public/dashboard/${this.config.dashboardToken}`;
                } else if (this.config.widgetId) {
                    url = `${MATIKA_API_BASE}/public/widget-data/${this.config.widgetId}`;
                } else {
                    // Demo data
                    this.data = this.getDemoData();
                    this.render();
                    return;
                }
                
                const response = await fetch(url);
                if (!response.ok) {
                    throw new Error(`HTTP ${response.status}`);
                }
                
                this.data = await response.json();
                this.render();
                
            } catch (error) {
                console.error('Matika Widget: Failed to load data', error);
                this.showError('Failed to load data');
            }
        }
        
        getDemoData() {
            switch (this.config.type) {
                case 'kpi':
                    return {
                        value: '$2.45M',
                        label: 'Total Revenue',
                        change: '+12.5%',
                        trend: 'up'
                    };
                case 'chart':
                    return [
                        { x: 'Jan', y: 85000 },
                        { x: 'Feb', y: 92000 },
                        { x: 'Mar', y: 78000 },
                        { x: 'Apr', y: 105000 },
                        { x: 'May', y: 98000 },
                        { x: 'Jun', y: 112000 }
                    ];
                case 'metric':
                    return {
                        title: 'Active Users',
                        value: '15,420',
                        subtitle: 'Last 30 days'
                    };
                default:
                    return { message: 'Widget data loaded successfully' };
            }
        }
        
        render() {
            if (!this.container || !this.data) return;
            
            switch (this.config.type) {
                case 'kpi':
                    this.renderKPI();
                    break;
                case 'chart':
                    this.renderChart();
                    break;
                case 'metric':
                    this.renderMetric();
                    break;
                case 'table':
                    this.renderTable();
                    break;
                default:
                    this.renderDefault();
            }
            
            this.addBranding();
        }
        
        renderKPI() {
            const trendColor = this.data.trend === 'up' ? '#10b981' : '#ef4444';
            const trendIcon = this.data.trend === 'up' ? '↗' : '↘';
            
            this.container.innerHTML = `
                <div style="text-align: center; height: 100%; display: flex; flex-direction: column; justify-content: center;">
                    <div style="font-size: 12px; color: #6b7280; margin-bottom: 8px; text-transform: uppercase; letter-spacing: 0.5px;">
                        ${this.data.label || 'KPI'}
                    </div>
                    <div style="font-size: 32px; font-weight: bold; margin-bottom: 8px;">
                        ${this.data.value}
                    </div>
                    <div style="font-size: 14px; color: ${trendColor}; font-weight: 500;">
                        <span style="margin-right: 4px;">${trendIcon}</span>
                        ${this.data.change}
                    </div>
                </div>
            `;
        }
        
        renderChart() {
            // Simple SVG chart
            const maxValue = Math.max(...this.data.map(d => d.y));
            const chartHeight = 120;
            const chartWidth = parseInt(this.config.width) - 32;
            const barWidth = chartWidth / this.data.length - 4;
            
            let svg = `<svg width="${chartWidth}" height="${chartHeight + 40}" style="margin-top: 10px;">`;
            
            this.data.forEach((item, index) => {
                const barHeight = (item.y / maxValue) * chartHeight;
                const x = index * (barWidth + 4);
                const y = chartHeight - barHeight;
                
                svg += `
                    <rect x="${x}" y="${y}" width="${barWidth}" height="${barHeight}" 
                          fill="#4f46e5" rx="2"/>
                    <text x="${x + barWidth/2}" y="${chartHeight + 15}" 
                          text-anchor="middle" font-size="10" fill="#6b7280">
                        ${item.x}
                    </text>
                `;
            });
            
            svg += '</svg>';
            
            this.container.innerHTML = `
                <div style="text-align: center;">
                    <div style="font-size: 14px; font-weight: 600; margin-bottom: 10px;">
                        ${this.config.title || 'Chart'}
                    </div>
                    ${svg}
                </div>
            `;
        }
        
        renderMetric() {
            this.container.innerHTML = `
                <div style="padding: 20px; text-align: center;">
                    <div style="font-size: 14px; color: #6b7280; margin-bottom: 8px;">
                        ${this.data.title}
                    </div>
                    <div style="font-size: 28px; font-weight: bold; margin-bottom: 4px;">
                        ${this.data.value}
                    </div>
                    <div style="font-size: 12px; color: #9ca3af;">
                        ${this.data.subtitle}
                    </div>
                </div>
            `;
        }
        
        renderTable() {
            if (!Array.isArray(this.data)) {
                this.showError('Invalid table data');
                return;
            }
            
            const headers = Object.keys(this.data[0] || {});
            
            let tableHTML = `
                <div style="font-size: 14px; font-weight: 600; margin-bottom: 10px; text-align: center;">
                    ${this.config.title || 'Data Table'}
                </div>
                <div style="overflow-y: auto; max-height: ${parseInt(this.config.height) - 60}px;">
                    <table style="width: 100%; font-size: 12px; border-collapse: collapse;">
                        <thead>
                            <tr style="background: #f9fafb;">
            `;
            
            headers.forEach(header => {
                tableHTML += `<th style="padding: 8px 4px; text-align: left; border-bottom: 1px solid #e5e7eb;">${header}</th>`;
            });
            
            tableHTML += '</tr></thead><tbody>';
            
            this.data.slice(0, 10).forEach((row, index) => {
                tableHTML += `<tr style="background: ${index % 2 === 0 ? '#ffffff' : '#f9fafb'};">`;
                headers.forEach(header => {
                    tableHTML += `<td style="padding: 6px 4px; border-bottom: 1px solid #f3f4f6;">${row[header] || ''}</td>`;
                });
                tableHTML += '</tr>';
            });
            
            tableHTML += '</tbody></table></div>';
            this.container.innerHTML = tableHTML;
        }
        
        renderDefault() {
            this.container.innerHTML = `
                <div style="padding: 20px; text-align: center;">
                    <div style="font-size: 16px; font-weight: 600; margin-bottom: 8px;">
                        Matika AI Widget
                    </div>
                    <div style="font-size: 14px; color: #6b7280;">
                        ${JSON.stringify(this.data)}
                    </div>
                </div>
            `;
        }
        
        addBranding() {
            const branding = document.createElement('div');
            branding.style.cssText = `
                position: absolute;
                bottom: 4px;
                right: 6px;
                font-size: 10px;
                color: #9ca3af;
                text-decoration: none;
            `;
            branding.innerHTML = '<a href="https://matika.ai" target="_blank" style="color: inherit; text-decoration: none;">Powered by Matika AI</a>';
            this.container.appendChild(branding);
        }
        
        showLoading() {
            if (!this.container) return;
            
            this.container.innerHTML = `
                <div style="display: flex; align-items: center; justify-content: center; height: 100%;">
                    <div style="width: 20px; height: 20px; border: 2px solid #e5e7eb; border-top: 2px solid #4f46e5; border-radius: 50%; animation: spin 1s linear infinite;"></div>
                </div>
                <style>
                    @keyframes spin {
                        0% { transform: rotate(0deg); }
                        100% { transform: rotate(360deg); }
                    }
                </style>
            `;
        }
        
        showError(message) {
            if (!this.container) return;
            
            this.container.innerHTML = `
                <div style="display: flex; align-items: center; justify-content: center; height: 100%; color: #ef4444; text-align: center; font-size: 12px;">
                    <div>
                        <div style="margin-bottom: 4px;">⚠️</div>
                        <div>${message}</div>
                    </div>
                </div>
            `;
        }
        
        startAutoRefresh() {
            if (this.config.refreshInterval > 0) {
                this.refreshTimer = setInterval(() => {
                    this.loadData();
                }, this.config.refreshInterval);
            }
        }
        
        destroy() {
            if (this.refreshTimer) {
                clearInterval(this.refreshTimer);
            }
            if (this.container && this.container.parentNode) {
                this.container.parentNode.removeChild(this.container);
            }
        }
    }
    
    // Global API
    window.MatikaWidget = MatikaWidget;
    
    // Auto-initialize widgets from data attributes
    document.addEventListener('DOMContentLoaded', function() {
        const widgets = document.querySelectorAll('[data-matika-widget]');
        
        widgets.forEach(element => {
            const config = {
                containerId: element.id,
                type: element.dataset.matikaWidget,
                theme: element.dataset.matikaTheme || 'light',
                width: element.dataset.matikaWidth || '300px',
                height: element.dataset.matikaHeight || '200px',
                title: element.dataset.matikaTitle,
                dashboardToken: element.dataset.matikaDashboard,
                widgetId: element.dataset.matikaWidgetId,
                refreshInterval: parseInt(element.dataset.matikaRefresh) || 30000
            };
            
            new MatikaWidget(config);
        });
    });
    
    // Widget creation helper
    window.createMatikaWidget = function(containerId, config) {
        return new MatikaWidget({
            containerId: containerId,
            ...config
        });
    };
    
})();

