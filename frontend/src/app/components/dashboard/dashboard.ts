import { ChangeDetectorRef, Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterModule } from '@angular/router';
import { ApiService } from '../../services/api';
import { AuthService } from '../../services/auth';
import { ThemeSwitcherComponent } from '../theme-switcher/theme-switcher';
import { BaseChartDirective } from 'ng2-charts';
import { ChartConfiguration, ChartOptions } from 'chart.js';

@Component({
  selector: 'app-dashboard',
  standalone: true,
  imports: [CommonModule, RouterModule, BaseChartDirective, ThemeSwitcherComponent],
  templateUrl: './dashboard.html',
  styleUrl: './dashboard.scss'
})
export class DashboardComponent implements OnInit {
  services: any[] = [];
  timeRanges = [
    { label: 'Ultimi 15 minuti', value: '15m' },
    { label: 'Ultimi 30 minuti', value: '30m' },
    { label: 'Ultima 1 ora', value: '1h' },
    { label: 'Ultime 3 ore', value: '3h' },
    { label: 'Ultime 6 ore', value: '6h' },
    { label: 'Ultime 12 ore', value: '12h' },
    { label: 'Ultime 24 ore', value: '24h' }
  ];
  selectedRange = '1h';

  constructor(
    private apiService: ApiService,
    private authService: AuthService,
    private cdr: ChangeDetectorRef
  ) {}

  get isLoggedIn(): boolean {
    return this.authService.isLoggedIn();
  }

  ngOnInit() {
    this.loadServices();
  }

  loadServices() {
    console.log('Dashboard: Loading services (protected: true if logged in)...');
    this.apiService.getServices(this.isLoggedIn).subscribe({
      next: (data) => {
        console.log('Dashboard: Services received:', data);
        this.services = [...data].map(s => ({
          ...s,
          chartData: this.getInitialChartData(),
          status: 'unknown'
        }));
        this.cdr.detectChanges();
        this.services.forEach(s => this.loadServiceChecks(s));
      },
      error: (err) => {
        console.error('Dashboard: Failed to load services:', err);
      }
    });
  }

  loadServiceChecks(service: any) {
    this.apiService.getServiceChecks(service.id, this.selectedRange, this.isLoggedIn).subscribe(checks => {
      if (checks.length > 0) {
        service.status = checks[checks.length - 1].status === 1 ? 'online' : 'offline';
      }

      service.chartData = {
        labels: checks.map(c => new Date(c.timestamp).toLocaleTimeString()),
        datasets: [
          {
            data: checks.map(c => c.status),
            label: 'Status',
            backgroundColor: checks.map(c => c.status === 1 ? '#2ecc71' : '#e74c3c'),
            borderColor: 'transparent',
            barThickness: 6
          }
        ]
      };
      // Force change detection by updating the service reference in the array
      const index = this.services.findIndex(s => s.id === service.id);
      if (index !== -1) {
        this.services[index] = { ...service };
        this.services = [...this.services];
        this.cdr.detectChanges();
      }
    });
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
    plugins: {
      legend: { display: false },
      tooltip: { enabled: true }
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
