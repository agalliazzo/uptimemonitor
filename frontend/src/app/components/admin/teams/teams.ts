import { Component, OnInit, ChangeDetectorRef } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { ApiService } from '../../../services/api';

@Component({
  selector: 'app-teams',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './teams.html',
  styleUrl: './teams.scss'
})
export class TeamsComponent implements OnInit {
  teams: any[] = [];
  newTeam = {
    name: ''
  };

  constructor(private apiService: ApiService, private cdr: ChangeDetectorRef) {}

  ngOnInit(): void {
    this.loadTeams();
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

  deleteTeam(id: number): void {
    if (confirm('Sei sicuro di voler eliminare questo team?')) {
      this.apiService.deleteTeam(id).subscribe({
        next: () => this.loadTeams(),
        error: (err) => console.error('Error deleting team:', err)
      });
    }
  }
}
