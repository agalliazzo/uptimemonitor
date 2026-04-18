import { Routes } from '@angular/router';
import { DashboardComponent } from './components/dashboard/dashboard';
import { LoginComponent } from './components/login/login';
import { AdminComponent } from './components/admin/admin';
import { UsersComponent } from './components/admin/users/users';
import { ServicesComponent } from './components/admin/services/services';
import { DockerConfigComponent } from './components/admin/docker-config/docker-config';
import { TeamsComponent } from './components/admin/teams/teams';
import { LdapComponent } from './components/admin/ldap/ldap';
import { authGuard } from './auth.guard';

export const routes: Routes = [
  { path: '', component: DashboardComponent },
  { path: 'login', component: LoginComponent },
  {
    path: 'admin',
    component: AdminComponent,
    canActivate: [authGuard],
    children: [
      { path: 'users', component: UsersComponent },
      { path: 'services', component: ServicesComponent },
      { path: 'teams', component: TeamsComponent },
      { path: 'docker', component: DockerConfigComponent },
      { path: 'ldap', component: LdapComponent },
      { path: '', redirectTo: 'services', pathMatch: 'full' }
    ]
  },
  { path: '**', redirectTo: '' }
];
