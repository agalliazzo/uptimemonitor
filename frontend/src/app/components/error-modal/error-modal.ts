import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { TranslateModule } from '@ngx-translate/core';
import { ErrorService } from '../../services/error';

@Component({
  selector: 'app-error-modal',
  standalone: true,
  imports: [CommonModule, TranslateModule],
  templateUrl: './error-modal.html',
  styleUrl: './error-modal.scss'
})
export class ErrorModalComponent implements OnInit {
  errorMessage: string | null = null;

  constructor(private errorService: ErrorService) {}

  ngOnInit() {
    this.errorService.error$.subscribe(message => {
      this.errorMessage = message;
    });
  }

  clearError() {
    this.errorMessage = null;
  }
}
