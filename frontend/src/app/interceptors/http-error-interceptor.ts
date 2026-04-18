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
      let errorMessage = 'An unexpected error occurred.';

      if (error.status === 401) {
        // Token expired or invalid
        authService.logout();
        router.navigate(['/login']);
        errorMessage = 'Session expired or invalid. Please login again.';
      } else if (error.error instanceof ErrorEvent) {
        // Client-side error
        errorMessage = `Error: ${error.error.message}`;
      } else {
        // Server-side error
        if (error.status === 422) {
          // Specific handling for FastAPI validation errors
          const detail = error.error?.detail;
          if (Array.isArray(detail)) {
            errorMessage = 'Validation error: ' + detail.map(d => `${d.loc.join('.')}: ${d.msg}`).join(', ');
          } else if (typeof detail === 'string') {
            errorMessage = detail;
          } else {
            errorMessage = 'Invalid data sent (422).';
          }
        } else if (error.error?.detail) {
          errorMessage = error.error.detail;
        } else {
          errorMessage = `Error Code: ${error.status}\nMessage: ${error.message}`;
        }
      }

      console.error('HttpErrorInterceptor:', errorMessage);
      errorService.showError(errorMessage);
      return throwError(() => error);
    })
  );
};
