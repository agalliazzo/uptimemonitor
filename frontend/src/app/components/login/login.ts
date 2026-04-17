import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { Router, RouterModule } from '@angular/router';
import { AuthService } from '../../services/auth';
import { ThemeSwitcherComponent } from '../theme-switcher/theme-switcher';

@Component({
  selector: 'app-login',
  standalone: true,
  imports: [CommonModule, FormsModule, RouterModule, ThemeSwitcherComponent],
  templateUrl: './login.html',
  styleUrl: './login.scss'
})
export class LoginComponent {
  credentials = { username: '', password: '' };
  error = '';

  constructor(private authService: AuthService, private router: Router) {}

  login() {
    this.authService.login(this.credentials).subscribe({
      next: () => this.router.navigate(['/admin']),
      error: (err) => {
        // L'interceptor mostrerà la modal, ma possiamo anche tenere l'errore locale per il form
        this.error = 'Credenziali non valide';
        console.error('Login error:', err);
      }
    });
  }
}
