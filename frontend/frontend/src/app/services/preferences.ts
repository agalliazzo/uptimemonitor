import { Injectable } from '@angular/core';
import { TranslateService } from '@ngx-translate/core';
import { CookieService } from 'ngx-cookie-service';
import { BehaviorSubject } from 'rxjs';

@Injectable({
  providedIn: 'root'
})
export class PreferencesService {
  private languageSubject = new BehaviorSubject<string>('en');
  private themeSubject = new BehaviorSubject<string>('dark');

  language$ = this.languageSubject.asObservable();
  theme$ = this.themeSubject.asObservable();

  constructor(
    private translate: TranslateService,
    private cookieService: CookieService
  ) {
    this.initPreferences();
  }

  private initPreferences() {
    const savedLang = this.cookieService.get('user_lang') || 'en';
    const savedTheme = this.cookieService.get('user_theme') || 'dark';

    this.setLanguage(savedLang);
    this.setTheme(savedTheme);
  }

  setLanguage(lang: string) {
    this.cookieService.set('user_lang', lang, 365, '/');
    this.translate.use(lang);
    this.languageSubject.next(lang);
  }

  setTheme(theme: string) {
    this.cookieService.set('user_theme', theme, 365, '/');
    document.documentElement.setAttribute('data-bs-theme', theme);
    this.themeSubject.next(theme);
  }

  getLanguage(): string {
    return this.languageSubject.value;
  }

  getTheme(): string {
    return this.themeSubject.value;
  }
}
