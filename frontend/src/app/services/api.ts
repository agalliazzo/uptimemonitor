import { Injectable } from '@angular/core';
import { HttpClient, HttpHeaders } from '@angular/common/http';
import { Observable, catchError, throwError, tap } from 'rxjs';
import { AuthService } from './auth';
import { environment } from '../../environments/environment';

@Injectable({
  providedIn: 'root'
})
export class ApiService {
  private apiUrl = environment.apiUrl;

  constructor(private http: HttpClient, private auth: AuthService) {
    console.log('ApiService: Initialized with API URL', this.apiUrl);
  }

  private getHeaders() {
    const token = this.auth.getToken();
    return new HttpHeaders({
      'Authorization': `Bearer ${token}`
    });
  }

  getServices(protected_route: boolean = false): Observable<any[]> {
    const options = protected_route ? { headers: this.getHeaders() } : {};
    console.log(`Fetching services (protected: ${protected_route})...`);
    return this.http.get<any[]>(`${this.apiUrl}/services`, options).pipe(
      tap(data => console.log('Services received:', data)),
      catchError(err => {
        console.error('Error fetching services:', err);
        return throwError(() => err);
      })
    );
  }

  createService(service: any): Observable<any> {
    console.log('Creating service:', service);
    return this.http.post<any>(`${this.apiUrl}/services`, service, { headers: this.getHeaders() }).pipe(
      tap(res => console.log('Service created:', res)),
      catchError(err => {
        console.error('Error creating service:', err);
        return throwError(() => err);
      })
    );
  }

  updateService(id: number, service: any): Observable<any> {
    console.log(`Updating service ${id}:`, service);
    return this.http.put<any>(`${this.apiUrl}/services/${id}`, service, { headers: this.getHeaders() }).pipe(
      tap(res => console.log('Service updated:', res)),
      catchError(err => {
        console.error(`Error updating service ${id}:`, err);
        return throwError(() => err);
      })
    );
  }

  deleteService(id: number): Observable<any> {
    return this.http.delete<any>(`${this.apiUrl}/services/${id}`, { headers: this.getHeaders() }).pipe(
      catchError(err => {
        console.error(`Error deleting service ${id}:`, err);
        return throwError(() => err);
      })
    );
  }

  getServiceChecks(serviceId: number, range: string, protected_route: boolean = false): Observable<any[]> {
    const options = protected_route ? { headers: this.getHeaders() } : {};
    return this.http.get<any[]>(`${this.apiUrl}/services/${serviceId}/checks?range=${range}`, options).pipe(
      catchError(err => {
        console.error(`Error fetching checks for service ${serviceId}:`, err);
        return throwError(() => err);
      })
    );
  }

  getServiceStats(serviceId: number, range: string, protected_route: boolean = false): Observable<any> {
    const options = protected_route ? { headers: this.getHeaders() } : {};
    return this.http.get<any>(`${this.apiUrl}/services/${serviceId}/stats?range=${range}`, options).pipe(
      catchError(err => {
        console.error(`Error fetching stats for service ${serviceId}:`, err);
        return throwError(() => err);
      })
    );
  }

  getLastOnline(serviceId: number, protected_route: boolean = false): Observable<any> {
    const options = protected_route ? { headers: this.getHeaders() } : {};
    return this.http.get<any>(`${this.apiUrl}/services/${serviceId}/last-online`, options).pipe(
      catchError(err => {
        console.error(`Error fetching last online for service ${serviceId}:`, err);
        return throwError(() => err);
      })
    );
  }

  getConfigurations(): Observable<any[]> {
    console.log('Fetching configurations...');
    return this.http.get<any[]>(`${this.apiUrl}/configurations`, { headers: this.getHeaders() }).pipe(
      tap(data => console.log('Configurations received:', data)),
      catchError(err => {
        console.error('Error fetching configurations:', err);
        return throwError(() => err);
      })
    );
  }

  updateConfiguration(key: string, value: string): Observable<any> {
    return this.http.post<any>(`${this.apiUrl}/configurations`, { key, value }, { headers: this.getHeaders() }).pipe(
      catchError(err => {
        console.error('Error updating configuration:', err);
        return throwError(() => err);
      })
    );
  }

  getUsers(): Observable<any[]> {
    console.log('Fetching users...');
    return this.http.get<any[]>(`${this.apiUrl}/users`, { headers: this.getHeaders() }).pipe(
      tap(data => console.log('Users received:', data)),
      catchError(err => {
        console.error('Error fetching users:', err);
        return throwError(() => err);
      })
    );
  }

  createUser(user: any): Observable<any> {
    console.log('Creating user:', user);
    return this.http.post<any>(`${this.apiUrl}/users`, user, { headers: this.getHeaders() }).pipe(
      tap(res => console.log('User created:', res)),
      catchError(err => {
        console.error('Error creating user:', err);
        return throwError(() => err);
      })
    );
  }

  deleteUser(id: number): Observable<any> {
    return this.http.delete<any>(`${this.apiUrl}/users/${id}`, { headers: this.getHeaders() }).pipe(
      catchError(err => {
        console.error(`Error deleting user ${id}:`, err);
        return throwError(() => err);
      })
    );
  }

  updateUser(id: number, user: any): Observable<any> {
    return this.http.put<any>(`${this.apiUrl}/users/${id}`, user, { headers: this.getHeaders() }).pipe(
      catchError(err => {
        console.error(`Error updating user ${id}:`, err);
        return throwError(() => err);
      })
    );
  }

  // Teams
  getTeams(): Observable<any[]> {
    return this.http.get<any[]>(`${this.apiUrl}/teams`, { headers: this.getHeaders() }).pipe(
      catchError(err => {
        console.error('Error fetching teams:', err);
        return throwError(() => err);
      })
    );
  }

  createTeam(team: any): Observable<any> {
    return this.http.post<any>(`${this.apiUrl}/teams`, team, { headers: this.getHeaders() }).pipe(
      catchError(err => {
        console.error('Error creating team:', err);
        return throwError(() => err);
      })
    );
  }

  deleteTeam(id: number): Observable<any> {
    return this.http.delete<any>(`${this.apiUrl}/teams/${id}`, { headers: this.getHeaders() }).pipe(
      catchError(err => {
        console.error(`Error deleting team ${id}:`, err);
        return throwError(() => err);
      })
    );
  }

  updateTeam(id: number, team: any): Observable<any> {
    return this.http.put<any>(`${this.apiUrl}/teams/${id}`, team, { headers: this.getHeaders() }).pipe(
      catchError(err => {
        console.error(`Error updating team ${id}:`, err);
        return throwError(() => err);
      })
    );
  }

  // LDAP
  getLdapConfig(): Observable<any> {
    return this.http.get<any>(`${this.apiUrl}/ldap/config`, { headers: this.getHeaders() });
  }

  updateLdapConfig(config: any): Observable<any> {
    return this.http.put<any>(`${this.apiUrl}/ldap/config`, config, { headers: this.getHeaders() });
  }

  getLdapMappings(): Observable<any[]> {
    return this.http.get<any[]>(`${this.apiUrl}/ldap/mappings`, { headers: this.getHeaders() });
  }

  createLdapMapping(mapping: any): Observable<any> {
    return this.http.post<any>(`${this.apiUrl}/ldap/mappings`, mapping, { headers: this.getHeaders() });
  }

  deleteLdapMapping(id: number): Observable<any> {
    return this.http.delete<any>(`${this.apiUrl}/ldap/mappings/${id}`, { headers: this.getHeaders() });
  }

  changePassword(data: any): Observable<any> {
    return this.http.put<any>(`${this.apiUrl}/users/me/password`, data, { headers: this.getHeaders() }).pipe(
      catchError(err => {
        console.error('Error changing password:', err);
        return throwError(() => err);
      })
    );
  }
}
