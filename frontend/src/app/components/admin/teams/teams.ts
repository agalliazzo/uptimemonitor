import { Component, OnInit, ChangeDetectorRef } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import {TranslateModule} from '@ngx-translate/core';
import { ApiService } from '../../../services/api';
import { forkJoin } from 'rxjs';

@Component({
  selector: 'app-teams',
  standalone: true,
  imports: [CommonModule, FormsModule, TranslateModule],
  templateUrl: './teams.html',
  styleUrl: './teams.scss'
})
export class TeamsComponent implements OnInit {
  teams: any[] = [];
  users: any[] = [];
  teamForm = {
    name: ''
  };
  editingTeam: any = null;
  showForm = false;

  constructor(private apiService: ApiService, private cdr: ChangeDetectorRef) {}

  ngOnInit(): void {
    this.loadData();
  }

  loadData(): void {
    forkJoin({
      teams: this.apiService.getTeams(),
      users: this.apiService.getUsers()
    }).subscribe({
      next: (result) => {
        this.teams = result.teams;
        this.users = result.users;
        this.cdr.detectChanges();
      },
      error: (err) => console.error('Error loading data:', err)
    });
  }

  loadTeams(): void {
    this.apiService.getTeams().subscribe({
      next: (data) => {
        this.teams = [...data];
        this.cdr.detectChanges();
      },
      error: (err) => console.error('Error loading teams:', err)
    });
  }

  createTeam(): void {
    if (!this.teamForm.name) return;

    if (this.editingTeam) {
      this.apiService.updateTeam(this.editingTeam.id, this.teamForm).subscribe({
        next: () => {
          this.cancelEdit();
          this.loadTeams();
          this.cdr.detectChanges();
        },
        error: (err) => console.error('Error updating team:', err)
      });
    } else {
      this.apiService.createTeam(this.teamForm).subscribe({
        next: () => {
          this.teamForm = { name: '' };
          this.showForm = false;
          this.loadTeams();
          this.cdr.detectChanges();
        },
        error: (err) => console.error('Error creating team:', err)
      });
    }
  }

  toggleForm(): void {
    this.showForm = !this.showForm;
    if (!this.showForm) {
      this.cancelEdit();
    }
  }

  editTeam(team: any): void {
    this.editingTeam = team;
    this.teamForm = {
      name: team.name
    };
    this.showForm = true;
  }

  cancelEdit(): void {
    this.editingTeam = null;
    this.teamForm = {
      name: ''
    };
    this.showForm = false;
  }

  getTeamMembersCount(teamId: number): number {
    return this.users.filter(u => u.team_id === teamId).length;
  }

  deleteTeam(id: number): void {
    if (confirm('Sei sicuro di voler eliminare questo team?')) {
      this.apiService.deleteTeam(id).subscribe({
        next: () => this.loadTeams(),
        error: (err) => console.error('Error deleting team:', err)
      });
    }
  }
}
