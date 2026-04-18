import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { RouterLink } from '@angular/router';
import { TranslateModule } from '@ngx-translate/core';
import { PreferencesService } from '../../../services/preferences';

@Component({
  selector: 'app-preferences',
  standalone: true,
  imports: [CommonModule, FormsModule, RouterLink, TranslateModule],
  templateUrl: './preferences.html'
})
export class PreferencesComponent {
  currentLang: string;
  currentTheme: string;

  constructor(private preferencesService: PreferencesService) {
    this.currentLang = this.preferencesService.getLanguage();
    this.currentTheme = this.preferencesService.getTheme();
  }

  onLanguageChange() {
    this.preferencesService.setLanguage(this.currentLang);
  }

  onThemeChange() {
    this.preferencesService.setTheme(this.currentTheme);
  }
}
