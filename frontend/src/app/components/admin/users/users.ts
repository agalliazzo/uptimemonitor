import {ChangeDetectorRef, Component, OnInit} from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import {TranslateModule} from '@ngx-translate/core';
import { ApiService } from '../../../services/api';

@Component({
  selector: 'app-admin-users',
  standalone: true,
  imports: [CommonModule, FormsModule, TranslateModule],
  templateUrl: './users.html',
  styleUrl: './users.scss'
})
export class UsersComponent implements OnInit {
  users: any[] = [];
  teams: any[] = [];
  userForm: any = { username: '', password: '', team_ids: [], is_active: true };
  editingUser: any = null;
  showAddForm = false;

  constructor(private apiService: ApiService, private cdr: ChangeDetectorRef) {}

  ngOnInit() {
    this.loadUsers();
    this.loadTeams();
  }

  loadUsers() {
    console.log('UsersComponent: Requesting users load...');
    this.apiService.getUsers().subscribe({
      next: (data) => {
        console.log('UsersComponent: Data received:', data);
        this.users = [...data]; // Force new reference
        this.cdr.detectChanges();
      },
      error: (err) => {
        console.error('UsersComponent: Failed to load users:', err);
      }
    });
  }

  loadTeams() {
    this.apiService.getTeams().subscribe({
      next: (data) => {
        this.teams = [...data];
        this.cdr.detectChanges();
      },
      error: (err) => console.error('Error loading teams:', err)
    });
  }

  getTeamNames(user: any): string {
    if (!user.teams || user.teams.length === 0) return '-';
    return user.teams.map((t: any) => t.name).join(', ');
  }

  addUser() {
    this.apiService.createUser(this.userForm).subscribe({
      next: () => {
        this.loadUsers();
        this.showAddForm = false;
        this.resetUserForm();
      },
      error: (err) => {
        console.error('AddUser component error:', err);
      }
    });
  }

  editUser(user: any) {
    this.editingUser = { ...user };
    this.userForm = {
      username: user.username,
      password: '',
      team_ids: user.teams ? user.teams.map((t: any) => t.id) : [],
      is_active: user.is_active
    };
    this.showAddForm = false;
  }

  cancelEdit() {
    this.editingUser = null;
    this.resetUserForm();
  }

  updateUser() {
    if (!this.editingUser) return;

    const id = this.editingUser.id;
    const updateData = {
      username: this.userForm.username,
      team_ids: this.userForm.team_ids,
      is_active: this.userForm.is_active
    };

    this.apiService.updateUser(id, updateData).subscribe({
      next: () => {
        this.loadUsers();
        this.editingUser = null;
      },
      error: (err) => {
        console.error('UpdateUser component error:', err);
      }
    });
  }

  resetUserForm() {
    this.userForm = { username: '', password: '', team_ids: [], is_active: true };
  }

  deleteUser(id: number) {
    if (confirm('Sei sicuro di voler eliminare questo utente?')) {
      this.apiService.deleteUser(id).subscribe({
        next: () => this.loadUsers(),
        error: (err) => console.error('DeleteUser component error:', err)
      });
    }
  }
}
