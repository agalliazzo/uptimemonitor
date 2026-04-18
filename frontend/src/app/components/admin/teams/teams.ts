import { Component, OnInit, ChangeDetectorRef } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { ApiService } from '../../../services/api';
import { forkJoin } from 'rxjs';

@Component({
  selector: 'app-teams',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './teams.html',
  styleUrl: './teams.scss'
})
export class TeamsComponent implements OnInit {
  teams: any[] = [];
  users: any[] = [];
  newTeam = {
    name: ''
  };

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
    if (!this.newTeam.name) return;

    this.apiService.createTeam(this.newTeam).subscribe({
      next: () => {
        this.newTeam = { name: '' };
        this.loadTeams();
      },
      error: (err) => console.error('Error creating team:', err)
    });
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
