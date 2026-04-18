import { Component } from '@angular/core';
import { RouterOutlet } from '@angular/router';
import { ErrorModalComponent } from './components/error-modal/error-modal';
import { PreferencesService } from './services/preferences';

@Component({
  selector: 'app-root',
  standalone: true,
  imports: [RouterOutlet, ErrorModalComponent],
  template: `
    <router-outlet></router-outlet>
    <app-error-modal></app-error-modal>
  `
})
export class App {
  title = 'frontend';
  constructor(private preferencesService: PreferencesService) {}
}
