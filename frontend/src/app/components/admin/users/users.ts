import {ChangeDetectorRef, Component, OnInit} from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { ApiService } from '../../../services/api';

@Component({
  selector: 'app-admin-users',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './users.html',
  styleUrl: './users.scss'
})
export class UsersComponent implements OnInit {
  users: any[] = [];
  teams: any[] = [];
  newUser: any = { username: '', password: '', team_id: null };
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

  getTeamName(teamId: number): string {
    const team = this.teams.find(t => t.id === teamId);
    return team ? team.name : '-';
  }

  addUser() {
    this.apiService.createUser(this.newUser).subscribe({
      next: () => {
        this.loadUsers();
        this.showAddForm = false;
        //this.resetUserForm();
      },
      error: (err) => {
        console.error('AddUser component error:', err);
      }
    });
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
