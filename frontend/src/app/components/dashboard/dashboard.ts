import { ChangeDetectorRef, Component, OnDestroy, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterModule } from '@angular/router';
import { TranslateModule } from '@ngx-translate/core';
import { ApiService } from '../../services/api';
import { AuthService } from '../../services/auth';
import { BaseChartDirective } from 'ng2-charts';
import { ChartConfiguration, ChartOptions } from 'chart.js';
import { Subscription } from 'rxjs';

@Component({
  selector: 'app-dashboard',
  standalone: true,
  imports: [CommonModule, RouterModule, BaseChartDirective, TranslateModule],
  templateUrl: './dashboard.html',
  styleUrl: './dashboard.scss'
})
export class DashboardComponent implements OnInit, OnDestroy {
  services: any[] = [];
  isLoggedIn: boolean = false;
  timeRanges = [
    { label: 'DASHBOARD.RANGES.15M', value: '15m' },
    { label: 'DASHBOARD.RANGES.30M', value: '30m' },
    { label: 'DASHBOARD.RANGES.1H', value: '1h' },
    { label: 'DASHBOARD.RANGES.3H', value: '3h' },
    { label: 'DASHBOARD.RANGES.6H', value: '6h' },
    { label: 'DASHBOARD.RANGES.12H', value: '12h' },
    { label: 'DASHBOARD.RANGES.24H', value: '24h' },
    { label: 'DASHBOARD.RANGES.7D', value: '7d' },
    { label: 'DASHBOARD.RANGES.30D', value: '30d' }
  ];
  selectedRange = '24h';
  refreshIntervals = [
    { label: 'DASHBOARD.REFRESH_INTERVALS.OFF', value: 0 },
    { label: 'DASHBOARD.REFRESH_INTERVALS.30S', value: 30000 },
    { label: 'DASHBOARD.REFRESH_INTERVALS.1M', value: 60000 },
    { label: 'DASHBOARD.REFRESH_INTERVALS.5M', value: 300000 },
    { label: 'DASHBOARD.REFRESH_INTERVALS.15M', value: 900000 }
  ];
  selectedRefreshInterval = 60000; // Default 1 minute
  lastUpdate: Date | null = null;
  private refreshTimer: any;
  private authSubscription: Subscription | null = null;

  constructor(
    private apiService: ApiService,
    private authService: AuthService,
    private cdr: ChangeDetectorRef
  ) {}

  ngOnInit() {
    this.authSubscription = this.authService.isLoggedIn$().subscribe(status => {
      this.isLoggedIn = status;
      this.loadServices();
    });
    this.setupAutoRefresh();
  }

  ngOnDestroy() {
    this.clearAutoRefresh();
    if (this.authSubscription) {
      this.authSubscription.unsubscribe();
    }
  }

  setupAutoRefresh() {
    this.clearAutoRefresh();
    if (this.selectedRefreshInterval > 0) {
      this.refreshTimer = setInterval(() => {
        console.log('Dashboard: Auto-refreshing data...');
        this.loadServices();
      }, this.selectedRefreshInterval);
    }
  }

  clearAutoRefresh() {
    if (this.refreshTimer) {
      clearInterval(this.refreshTimer);
      this.refreshTimer = null;
    }
  }

  onRefreshIntervalChange(interval: number) {
    this.selectedRefreshInterval = interval;
    this.setupAutoRefresh();
  }

  loadServices() {
    console.log('Dashboard: Loading services (protected: true if logged in)...');
    this.apiService.getServices(this.isLoggedIn).subscribe({
      next: (data) => {
        console.log('Dashboard: Services received:', data);

        // If there are no services, reset the array
        if (!data || data.length === 0) {
          this.services = [];
          this.lastUpdate = new Date();
          this.cdr.detectChanges();
          return;
        }

        // If the array is empty or length changed, reset everything
        // Otherwise, try to update fields in-place to avoid flash
        if (this.services.length !== data.length) {
          this.services = data.map(s => ({
            ...s,
            chartData: this.getInitialChartData(),
            status: 'unknown'
          }));
        } else {
          // Update only basic data without recreating the entire array
          data.forEach((newService, index) => {
            if (this.services[index].id === newService.id) {
              this.services[index].name = newService.name;
              this.services[index].hostname = newService.hostname;
              this.services[index].port = newService.port;
              this.services[index].protocol = newService.protocol;
              this.services[index].visibility = newService.visibility;
            } else {
              // If order changed or IDs don't match, reset the entire array for safety
              this.services = data.map(s => ({
                ...s,
                chartData: this.getInitialChartData(),
                status: 'unknown'
              }));
            }
          });
        }

        this.lastUpdate = new Date();
        this.cdr.detectChanges();
        this.services.forEach(s => this.loadServiceChecks(s));
      },
      error: (err) => {
        console.error('Dashboard: Failed to load services:', err);
      }
    });
  }

  trackByServiceId(index: number, service: any): number {
    return service.id;
  }

  loadServiceChecks(service: any) {
    const range = this.selectedRange;

    // Load statistics
    this.apiService.getServiceStats(service.id, range, this.isLoggedIn).subscribe(stats => {
      service.stats = stats;
      this.cdr.detectChanges();
    });

    // Load last online
    this.apiService.getLastOnline(service.id, this.isLoggedIn).subscribe(lastOnline => {
      service.lastOnline = lastOnline ? lastOnline.timestamp : null;
      this.cdr.detectChanges();
    });

    this.apiService.getServiceChecks(service.id, range, this.isLoggedIn).subscribe(checks => {
      if (checks.length > 0) {
        service.status = checks[checks.length - 1].status === 1 ? 'online' : 'offline';
      }

      // Generate fixed labels based on range to avoid stretching
      const labels = this.generateTimeLabels(range);
      const data = this.alignChecksToLabels(checks, labels, range);

      service.chartData = {
        labels: labels,
        datasets: [
          {
            data: data,
            label: 'Status',
            backgroundColor: data.map(v => v === 1 ? '#2ecc71' : v === 0 ? '#e74c3c' : 'transparent'),
            borderColor: 'transparent',
            barThickness: this.getBarThickness(range)
          }
        ]
      };
      this.cdr.detectChanges();
    });
  }


  private generateTimeLabels(range: string): string[] {
    const labels: string[] = [];
    const now = new Date();
    let count = 60; // Default number of bars
    let intervalMs = 0;

    if (range === '15m') intervalMs = (15 * 60 * 1000) / count;
    else if (range === '30m') intervalMs = (30 * 60 * 1000) / count;
    else if (range === '1h') intervalMs = (60 * 60 * 1000) / count;
    else if (range === '3h') intervalMs = (3 * 60 * 60 * 1000) / count;
    else if (range === '6h') intervalMs = (6 * 60 * 60 * 1000) / count;
    else if (range === '12h') intervalMs = (12 * 60 * 60 * 1000) / count;
    else if (range === '24h') intervalMs = (24 * 60 * 60 * 1000) / count;
    else if (range === '7d') { count = 84; intervalMs = (7 * 24 * 60 * 60 * 1000) / count; } // Every 2 hours
    else if (range === '30d') { count = 90; intervalMs = (30 * 24 * 60 * 60 * 1000) / count; } // Every 8 hours

    for (let i = count - 1; i >= 0; i--) {
      const d = new Date(now.getTime() - (i * intervalMs));
      labels.push(d.toISOString());
    }
    return labels;
  }

  private alignChecksToLabels(checks: any[], labels: string[], range: string): (number | null)[] {
    const data: (number | null)[] = new Array(labels.length).fill(null);
    if (checks.length === 0) return data;

    const intervalMs = new Date(labels[1]).getTime() - new Date(labels[0]).getTime();

    checks.forEach(check => {
      const checkTime = new Date(check.timestamp).getTime();
      // Find the closest index
      let minDiff = Infinity;
      let closestIdx = -1;

      for (let i = 0; i < labels.length; i++) {
        const labelTime = new Date(labels[i]).getTime();
        const diff = Math.abs(checkTime - labelTime);
        if (diff < minDiff && diff < intervalMs) {
          minDiff = diff;
          closestIdx = i;
        }
      }

      if (closestIdx !== -1) {
        data[closestIdx] = check.status;
      }
    });

    // Fill the gaps between checks if necessary or leave null for future
    return data;
  }

  private getBarThickness(range: string): number {
    if (range === '7d' || range === '30d') return 4;
    return 6;
  }

  onRangeChange(range: string) {
    this.selectedRange = range;
    this.services.forEach(s => this.loadServiceChecks(s));
  }

  getInitialChartData(): ChartConfiguration['data'] {
    return {
      labels: [],
      datasets: [{ data: [], label: 'Status' }]
    };
  }

  public chartOptions: ChartOptions = {
    responsive: true,
    maintainAspectRatio: false,
    animation: false,
    plugins: {
      legend: { display: false },
      tooltip: {
        enabled: true,
        callbacks: {
          label: (context) => {
            const status = context.raw === 1 ? 'Online' : context.raw === 0 ? 'Offline' : 'Nessun dato';
            const date = new Date(context.label);
            return `${status} (${date.toLocaleString()})`;
          },
          title: () => ''
        }
      }
    },
    scales: {
      x: {
        display: false,
        grid: { color: 'rgba(128, 128, 128, 0.1)' }
      },
      y: {
        display: false,
        min: 0,
        max: 1,
        grid: { color: 'rgba(128, 128, 128, 0.1)' }
      }
    }
  };
}
