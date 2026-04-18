import { Injectable } from '@angular/core';
import { HttpClient, HttpHeaders, HttpParams } from '@angular/common/http';
import { Observable, tap, of, catchError, map, throwError } from 'rxjs';
import { environment } from '../../environments/environment';

@Injectable({
  providedIn: 'root'
})
export class AuthService {
  private apiUrl = environment.apiUrl;

  constructor(private http: HttpClient) { }

  login(credentials: any): Observable<any> {
    const body = new HttpParams()
      .set('username', credentials.username)
      .set('password', credentials.password);

    const headers = new HttpHeaders({
      'Content-Type': 'application/x-www-form-urlencoded'
    });

    console.log('Attempting login for:', credentials.username);
    return this.http.post<any>(`${this.apiUrl}/login/access-token`, body.toString(), { headers }).pipe(
      tap(response => {
        console.log('Login response:', response);
        if (response.access_token) {
          localStorage.setItem('access_token', response.access_token);
          localStorage.setItem('isLoggedIn', 'true');
        }
      }),
      catchError(err => {
        console.error('Login error:', err);
        return throwError(() => err);
      })
    );
  }

  logout() {
    localStorage.removeItem('access_token');
    localStorage.removeItem('isLoggedIn');
  }

  isLoggedIn(): boolean {
    const token = this.getToken();
    if (!token) return false;

    // Semplice controllo se il token esiste.
    // In produzione si dovrebbe controllare anche la scadenza (JWT decode)
    return true;
  }

  getToken(): string | null {
    return localStorage.getItem('access_token');
  }
}
