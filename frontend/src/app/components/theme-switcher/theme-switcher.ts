import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';
import { ThemeService } from '../../services/theme';

@Component({
  selector: 'app-theme-switcher',
  standalone: true,
  imports: [CommonModule],
  template: `
    <div class="theme-switcher">
      <button class="btn btn-sm btn-outline-secondary d-flex align-items-center gap-2" (click)="toggleTheme()">
        <i class="bi" [ngClass]="themeService.getCurrentTheme() === 'light' ? 'bi-moon-stars-fill' : 'bi-sun-fill'"></i>
        <span class="d-none d-sm-inline">{{ themeService.getCurrentTheme() === 'light' ? 'Dark Mode' : 'Light Mode' }}</span>
      </button>
    </div>
  `,
  styles: [`
    .theme-switcher {
      position: relative;
      z-index: 1000;
    }
  `]
})
export class ThemeSwitcherComponent {
  constructor(public themeService: ThemeService) {}

  toggleTheme() {
    this.themeService.toggleTheme();
  }
}
