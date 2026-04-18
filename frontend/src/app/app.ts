import { Component, OnInit, ChangeDetectorRef } from '@angular/core';
import { RouterOutlet } from '@angular/router';
import { TranslateModule, TranslateService } from '@ngx-translate/core';
import { ErrorModalComponent } from './components/error-modal/error-modal';
import { PreferencesService } from './services/preferences';

@Component({
  selector: 'app-root',
  standalone: true,
  imports: [RouterOutlet, ErrorModalComponent, TranslateModule],
  template: `
    <router-outlet></router-outlet>
    <app-error-modal></app-error-modal>
  `
})
export class App implements OnInit {
  title = 'frontend';
  constructor(
    private preferencesService: PreferencesService,
    private translate: TranslateService,
    private cdr: ChangeDetectorRef
  ) {
    this.translate.setDefaultLang('en');
  }

  ngOnInit() {
    this.preferencesService.init();
    this.cdr.detectChanges();
  }
}
