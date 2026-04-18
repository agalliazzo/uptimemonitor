import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterModule, Router } from '@angular/router';
import { FormsModule } from '@angular/forms';
import { TranslateModule } from '@ngx-translate/core';
import { AuthService } from '../../services/auth';
import { ApiService } from '../../services/api';

@Component({
  selector: 'app-admin',
  standalone: true,
  imports: [CommonModule, RouterModule, FormsModule, TranslateModule],
  templateUrl: './admin.html',
  styleUrl: './admin.scss'
})
export class AdminComponent {
  navItems = [
    { label: 'ADMIN.SERVICES', path: 'services', icon: 'bi-server' },
    { label: 'ADMIN.TEAMS', path: 'teams', icon: 'bi-microsoft-teams' },
    { label: 'ADMIN.USERS', path: 'users', icon: 'bi-people' },
    { label: 'ADMIN.LDAP', path: 'ldap', icon: 'bi-shield-lock' },
    { label: 'ADMIN.DOCKER', path: 'docker', icon: 'bi-docker' },
    { label: 'ADMIN.PREFERENCES', path: 'preferences', icon: 'bi-gear' }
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
      alert('Passwords do not match');
      return;
    }

    this.apiService.changePassword({
      old_password: this.passwordData.old_password,
      new_password: this.passwordData.new_password
    }).subscribe({
      next: () => {
        alert('Password updated successfully');
        this.togglePasswordForm();
      },
      error: (err) => {
        // The error is already handled by the interceptor via ErrorService
      }
    });
  }
}
