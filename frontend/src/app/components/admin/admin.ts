import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterModule, Router } from '@angular/router';
import { AuthService } from '../../services/auth';
import { ThemeSwitcherComponent } from '../theme-switcher/theme-switcher';

@Component({
  selector: 'app-admin',
  standalone: true,
  imports: [CommonModule, RouterModule, ThemeSwitcherComponent],
  templateUrl: './admin.html',
  styleUrl: './admin.scss'
})
export class AdminComponent {
  navItems = [
    { label: 'Servizi', path: 'services', icon: 'bi-server' },
    { label: 'Team', path: 'teams', icon: 'bi-microsoft-teams' },
    { label: 'Utenti', path: 'users', icon: 'bi-people' },
    { label: 'Docker Config', path: 'docker', icon: 'bi-docker' }
  ];

  constructor(private authService: AuthService, private router: Router) {}

  logout() {
    this.authService.logout();
    this.router.navigate(['/']);
  }
}
