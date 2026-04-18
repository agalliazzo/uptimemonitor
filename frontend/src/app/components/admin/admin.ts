import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterModule, Router } from '@angular/router';
import { FormsModule } from '@angular/forms';
import { AuthService } from '../../services/auth';
import { ApiService } from '../../services/api';
import { ThemeSwitcherComponent } from '../theme-switcher/theme-switcher';

@Component({
  selector: 'app-admin',
  standalone: true,
  imports: [CommonModule, RouterModule, FormsModule, ThemeSwitcherComponent],
  templateUrl: './admin.html',
  styleUrl: './admin.scss'
})
export class AdminComponent {
  navItems = [
    { label: 'Servizi', path: 'services', icon: 'bi-server' },
    { label: 'Team', path: 'teams', icon: 'bi-microsoft-teams' },
    { label: 'Utenti', path: 'users', icon: 'bi-people' },
    { label: 'LDAP', path: 'ldap', icon: 'bi-shield-lock' },
    { label: 'Docker Config', path: 'docker', icon: 'bi-docker' }
  ];

  showPasswordForm = false;
  passwordData = {
    old_password: '',
    new_password: '',
    confirm_password: ''
  };

  constructor(
    private authService: AuthService,
    private apiService: ApiService,
    private router: Router
  ) {}

  logout() {
    this.authService.logout();
    this.router.navigate(['/']);
  }

  togglePasswordForm() {
    this.showPasswordForm = !this.showPasswordForm;
    if (!this.showPasswordForm) {
      this.resetPasswordForm();
    }
  }

  resetPasswordForm() {
    this.passwordData = {
      old_password: '',
      new_password: '',
      confirm_password: ''
    };
  }

  changePassword() {
    if (this.passwordData.new_password !== this.passwordData.confirm_password) {
      alert('Le password non coincidono');
      return;
    }

    this.apiService.changePassword({
      old_password: this.passwordData.old_password,
      new_password: this.passwordData.new_password
    }).subscribe({
      next: () => {
        alert('Password aggiornata con successo');
        this.togglePasswordForm();
      },
      error: (err) => {
        // L'errore viene già gestito dall'interceptor tramite ErrorService
      }
    });
  }
}
