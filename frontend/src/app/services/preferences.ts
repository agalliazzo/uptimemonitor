import { Injectable } from '@angular/core';
import { TranslateService } from '@ngx-translate/core';
import { CookieService } from 'ngx-cookie-service';

@Injectable({
  providedIn: 'root'
})
export class PreferencesService {
  private readonly LANG_KEY = 'user_lang';
  private readonly THEME_KEY = 'user_theme';

  constructor(
    private translate: TranslateService,
    private cookieService: CookieService
  ) {
    this.init();
  }

  private init() {
    const lang = this.getLanguage();
    this.translate.setDefaultLang('en');
    this.translate.use(lang);

    const theme = this.getTheme();
    this.applyTheme(theme);
  }

  getLanguage(): string {
    return this.cookieService.get(this.LANG_KEY) || 'en';
  }

  setLanguage(lang: string) {
    this.cookieService.set(this.LANG_KEY, lang, 365, '/');
    this.translate.use(lang);
  }

  getTheme(): string {
    return this.cookieService.get(this.THEME_KEY) || 'dark';
  }

  setTheme(theme: string) {
    this.cookieService.set(this.THEME_KEY, theme, 365, '/');
    this.applyTheme(theme);
  }

  private applyTheme(theme: string) {
    document.documentElement.setAttribute('data-bs-theme', theme);
  }
}
