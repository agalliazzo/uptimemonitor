import { HttpInterceptorFn, HttpErrorResponse } from '@angular/common/http';
import { inject } from '@angular/core';
import { catchError, throwError } from 'rxjs';
import { ErrorService } from '../services/error';
import { AuthService } from '../services/auth';
import { Router } from '@angular/router';

export const httpErrorInterceptor: HttpInterceptorFn = (req, next) => {
  const errorService = inject(ErrorService);
  const authService = inject(AuthService);
  const router = inject(Router);

  return next(req).pipe(
    catchError((error: HttpErrorResponse) => {
      let errorMessage = 'Si è verificato un errore imprevisto.';

      if (error.status === 401) {
        // Token scaduto o non valido
        authService.logout();
        router.navigate(['/login']);
        errorMessage = 'Sessione scaduta o non valida. Effettua nuovamente il login.';
      } else if (error.error instanceof ErrorEvent) {
        // Errore lato client
        errorMessage = `Errore: ${error.error.message}`;
      } else {
        // Errore lato server
        if (error.status === 422) {
          // Gestione specifica per errori di validazione FastAPI
          const detail = error.error?.detail;
          if (Array.isArray(detail)) {
            errorMessage = 'Errore di validazione: ' + detail.map(d => `${d.loc.join('.')}: ${d.msg}`).join(', ');
          } else if (typeof detail === 'string') {
            errorMessage = detail;
          } else {
            errorMessage = 'Dati inviati non validi (422).';
          }
        } else if (error.error?.detail) {
          errorMessage = error.error.detail;
        } else {
          errorMessage = `Codice Errore: ${error.status}\nMessaggio: ${error.message}`;
        }
      }

      console.error('HttpErrorInterceptor:', errorMessage);
      errorService.showError(errorMessage);
      return throwError(() => error);
    })
  );
};
